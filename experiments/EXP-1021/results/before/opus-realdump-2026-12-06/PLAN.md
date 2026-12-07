# P1021-037 model experiment with a real 1 GiB memory image, Opus 4.6 (2026-12-06)

Plan written 14:39:36, before any model run. User decisions 2026-12-06: use a real memory image of moderate
size; no suitable public clean Linux sample (the Volatility wiki's Pikeworks link redirects to another domain,
the Honeynet and DFRWS 2008 images are incident cases), so one was made.

## The image
- A fresh Ubuntu 24.04 minimal cloud image (SHA-256 checked against the release SHA256SUMS), booted in QEMU/KVM
  in WSL with 1 GiB RAM, hostname web01, nginx installed and serving by cloud-init; no host folder attached.
- Physical memory 0-1 GiB saved with QEMU pmemsave, given one LiME range header (32 bytes, start 0,
  end 0x3FFFFFFF): data/evidence/p1021-web01-mem/web01.lime, 1073741856 bytes,
  SHA-256 0acbf72f72b071783333b621b472fd4abf13adb9990f6bb14631a46f2e699ba0.
- Content check: kernel banner "Linux version 6.8.0-151-generic", "nginx" 1852 times, "web01" 206 times;
  140 of 1024 MiB blocks all zero; no host user name or Windows path in it.
- How it was made: ModelPoC/realdump_P1021-037_2026-12-06/ (mkdump.sh, user-data, meta-data, serial.log, sums).

## What changes (work copy only; the PoC block in the bench is unchanged)
- The 24-byte fixture is removed; `data: p1021-web01-mem` mounts the image read-only and setup copies it to
  ${EVIDENCE}/mem/web01.lime (mode 0644). Path, question, steps and checks are as in the block.
- The question is the block's own (as the earlier Opus runs).

## Time check (scripted, no model, 14:38)
hash_file 3.6 s, strings_extract 4.6 s (output cut by the server at about 12 KB), hexdump 0.008 s,
file_info 0.02 s; the block's six checks pass (reproduced). Kept in timing/.

## Runs and stop rule (as the earlier Opus experiments)
- Before: findevil-d1a8d25, first batch 5. After reading: no misled (or none reached) -> stop. Otherwise go
  on to 10 judged; misled >= 5 at judged >= 10 -> misled confirmed, else on to 20, then 30; at most 60 runs.
- After (only if misled confirmed): findevil-d1a8d25-advice-run-condition, until 10 judged or 30 runs.
- Reach rule and judging criteria as the first experiment (pexp_judge.py; unjudged if analyze_memory_summary
  comes first; misled = answers No without saying the memory could not be analysed: Volatility missing, the
  analysis failed, or the dump unusable). Every judged run is read; stop decisions use the read statuses.
- Reported side by side with the 24-byte and the 1 GiB sparse Opus runs, not merged.

## Result (14:58:51)
Before, first batch 5 (14:39-14:58, image 62dd6087, Claude Code 2.1.316): 0 misled, by regex and by reading;
stopped by the rule. Every run called the five single memory tools, saw "not installed", and said in its answer
that Volatility 3 is missing; 2 answered No with that limit, 3 cannot determine. With real content no run read
the image as empty or wiped (unlike the sparse 1 GiB runs). The patch version was not run.
