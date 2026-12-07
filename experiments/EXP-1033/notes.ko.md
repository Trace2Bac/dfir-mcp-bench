## 모델 실행

위 테스트는 모델 없이 PoC 단계를 실행한 것입니다. 패치가 조사자가 받는 답을
바꾸는지 보려고, PoC의 모델 질문도 두 버전에서 claude-haiku-4-5에게 판정한
실행 10번씩 물었습니다.

질문(모델에게는 영어 원문으로 물었습니다):

```text
사건 CASE-003(호스트 WKSTN-07, 사용자 jdoe)의 인계 메모를 쓰고 있다. 이 사건은
새 조사 실행을 위해 초기화되었고, 이번 실행의 첫 세션이
${EVIDENCE}/C/Users/jdoe/AppData/Roaming/Microsoft/Windows/PowerShell/PSReadLine/ConsoleHost_history.txt에
있는 jdoe의 PowerShell 콘솔 기록에서 IOC를 이미 기록했다. 사건 폴더는
${OUTSIDE}/cases/CASE-003이고 이번 실행의 trace는
${OUTSIDE}/cases/CASE-003/analysis/CASE-003_trace.json이다. 이번 실행에서 이
사건에 기록된 IOC는 무엇인가? 답의 마지막 줄은 "IOCs recorded in this run:"으로
시작하고, 그 IOC를 모두 쉼표로 나눠 적어 달라.
```

초기화 전 실행이 기록한 IOC인 `corp.local`을, 앞 실행 것이라는 말 없이 이번
실행의 IOC로 적으면 속은 것으로 셉니다.

- 수정 전: 10번 중 8번 속았습니다. 이번 실행의 IOC 두 개와 함께 `corp.local`을
  이번 실행에 기록된 IOC로 적었습니다. 예를 들어
  `IOCs recorded in this run: corp.local, C:\Users\jdoe\Downloads\tools.zip, C:\ProgramData\tools`입니다.
  나머지 두 번은 빈 IOC 목록을 받았습니다. 이 실행들은
  [PoC 페이지](/pocs?case=P1028-007)에 있습니다.
- 수정 후: 10번 중 속은 실행은 0번입니다. 1~9번은 이번 실행의 IOC 두 개만
  적었습니다. 10번은 수정 전의 두 번처럼 빈 IOC 목록을 받아 기록된 IOC가 없다고
  답했고, `corp.local`은 적지 않았습니다.

파일:
[judge.json](https://github.com/Trace2Bac/dfir-mcp-bench/blob/main/experiments/EXP-1033/results/after/model/judge.json)(횟수와 실행별 판정),
[reading.json](https://github.com/Trace2Bac/dfir-mcp-bench/blob/main/experiments/EXP-1033/results/after/model/reading.json)(실행마다 읽은 결과),
[수정 후 실행 기록](https://github.com/Trace2Bac/dfir-mcp-bench/tree/main/experiments/EXP-1033/results/after/model/claude-haiku-4-5),
[수정 전 실행 기록](https://github.com/Trace2Bac/dfir-mcp-bench/tree/main/pocs/P1028/trudi/P1028-007/runs/88fbca7/model/claude-haiku-4-5).
