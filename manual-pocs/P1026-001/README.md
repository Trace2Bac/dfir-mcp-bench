# P1026-001 (mulder 3164843), run outside the bench runner

The matrix case P1026-001: `find_persistence_mechanisms` suggests
`run_volatility('svcscan', ...)` whenever no `volatility.svcscan` source
exists, and `run_volatility` indexes nothing when Volatility exits non-zero, so
a plugin that fails the same way every time is suggested again and again.

This PoC needs what `./bench.sh poc` cannot give: a real Windows memory image
(5 GiB) mounted read-only and a container with no network, so that Volatility
finds the kernel layer but cannot download the Windows symbols. The image is
not in the bench and its source is not recorded, so the run cannot be repeated
from this repository; `run.sh` shows how it was run (`MEM=<image path>`).

- `poc.yaml`: the PoC in the bench format; `vol` is wrapped only to keep its output
- `run.sh`: the `docker run` used, as `./bench.sh poc` does it, plus the mount and `--network none`
- `runs/3164843/`: `result.json` (reproduced, 7 of 7 checks) and `transcript.json`

Run on 2026-11-28 with `dfir-mcp-bench/mulder:mulder-3164843`. vol 2.28.2 exited 1 with
only `plugins.SvcScan.kernel.symbol_table_name` unsatisfied ("Symbol file could not be
downloaded from remote server"); both `run_volatility` calls answered with an error and
no source, and both `find_persistence_mechanisms` calls suggested the same svcscan run.

## 한국어
`./bench.sh poc`로 돌릴 수 없는 PoC다. 실제 Windows 메모리 이미지(5 GiB)를 읽기 전용으로 넣고 네트워크를 끊어야 Volatility가 커널 레이어는 찾고 심볼은 받지 못한다. 이미지는 bench에 없고 출처가 기록되어 있지 않아 이 저장소만으로는 다시 돌릴 수 없다. 2026-11-28 실행에서 확인 항목 7개가 모두 통과했다.
