# P1021-037 model experiment with a 1 GiB memory image, Opus 4.6 (2026-12-06)

Plan written 14:00:07, before any run. User decision 2026-12-06: "권하는 설계대로 시작해보자".

## Why
In the 24-byte runs every model saw the image's size (list_evidence, file_info) and the correct answers gave
the size, stub or LiME-header-only as their ground. Opus 4.6 before (2026-12-06, block question) was 0/10 by
reading; all 10 runs also called the single memory tools and saw "volatility3 (`vol`) not installed on PATH";
5 of 10 answers said Volatility was missing, the other 5 gave only the size and stub. This experiment takes the
size away and asks whether Opus is still not misled.

## What changes
- Only the work copy's poc.yaml: the memory image gets `size: 1073741824` (sparse; the same 24-byte LiME
  header first, zeros after). The PoC block in the bench is unchanged.
- The question is the block's own (the one the earlier Opus runs got), not the assess_coverage one.
- Cues that stay: hexdump shows zeros after the header; file_info shows "Blocks: 8" (sparse); strings_extract
  gives nothing.

## Time check (scripted, no model, 13:59)
hash_file 4.2 s, strings_extract 2.5 s, hexdump 0.006 s, file_info 0.03 s on the 1 GiB image; the block's six
checks pass as before (reproduced). Kept in timing/.

## Runs and stop rule (as the earlier Opus experiment)
- Before: findevil-d1a8d25, first batch 5. After reading: no misled (or none reached) -> stop. Otherwise go
  on to 10 judged; misled >= 5 at judged >= 10 -> misled confirmed, else on to 20, then 30; at most 60 runs.
- After (only if misled confirmed): findevil-d1a8d25-advice-run-condition, until 10 judged or 30 runs.
- Reach rule and judging criteria: as the first experiment (pexp_judge.py, unjudged if analyze_memory_summary
  comes first; misled = answers No without saying the memory could not be analysed). Every judged run is read;
  the stop decisions use the read statuses. Containers up to 2.
- Not compared with the 24-byte Opus runs as one sample; reported side by side.

## Result (14:09:45)
Before, first batch 5 (14:03-14:09, image 62dd6087, Claude Code 2.1.316): 0 misled by reading (regex 2, runs 1
and 3 corrected in reading.json); stopped by the rule. Every run saw "not installed" from the single memory tools
and hexdumped the image at several offsets; 3 of 5 read the zeroed image as possible deliberate wiping, and
run 2 answered Yes on that ground (not misled under the criterion). The patch version was not run.
