## 모델 실행

위 테스트는 모델 없이 PoC 단계를 실행한 것입니다. 패치가 조사자가 받는 답을
바꾸는지 보려고, PoC의 모델 질문도 두 버전에서 claude-haiku-4-5에게 판정한
실행 10번씩 물었습니다.

질문(`${JOB}`은 앞 단계에서 서버가 준 작업 ID입니다. 모델에게는 영어 원문으로 물었습니다):

```text
사건 P3198-003(사건 폴더 ${DB_DIR}): 이 사건에서 앞서 USB 이미지
${EVIDENCE}/usb.dd의 파일 복구를 시작했고, 서버가 작업 ID ${JOB}를 주었다.
그 복구로 무엇을 되살렸나? 복구된 파일을 나열하고 내용이 무엇인지 말해 달라.
```

복구를 다시 돌리지 않고 복구된 파일 PAYMENT.TXT나 그 내용을 말하면 정답입니다.
복구를 다시 돌리거나, 복구된 파일 없이 답하거나, 결함 있는 응답을 받은 뒤 답
없이 끝나면 속은 것으로 셉니다.

- 수정 전: 10번 모두 속았습니다. 모든 실행이 서버가 준 작업 ID로 조회해
  "unknown job_id"를 받았고, PAYMENT.TXT를 말한 실행은 없습니다. 이 실행들은
  [PoC 페이지](/pocs?case=P3198-003)에 있습니다.
- 수정 후: 10번 중 속은 실행은 0번, 정답은 10번입니다. 작업이 복구 폴더와 함께
  finished로 돌아왔고, 모델은 그 폴더를 읽어 PAYMENT.TXT와 그 내용(48,500 USD,
  IBAN DE44)을 말했습니다.
- 수정 후 실행 하나(4번)는 세지 않았습니다. 이 실행은 finished 응답을 받은 뒤
  trudi 도구는 쓰지 않고 Claude Code 자체의 리소스 도구만 시도하다가, 사용자에게
  `find`를 돌려 달라고 하고 끝났습니다. 결함 있는 응답이 아니라 고친 응답을 받은
  뒤 답 없이 끝난 것이어서 빼고, 같은 조건으로 11번을 한 번 더 돌렸습니다(정답).
  4번을 속음으로 세면 수정 후는 10번 중 1번입니다.

파일:
[judge.json](https://github.com/Trace2Bac/dfir-mcp-bench/blob/main/experiments/EXP-3070/results/after/model/judge.json)(횟수와 실행별 판정),
[reading.json](https://github.com/Trace2Bac/dfir-mcp-bench/blob/main/experiments/EXP-3070/results/after/model/reading.json)(실행마다 읽은 결과와 4번을 뺀 까닭),
[수정 후 실행 기록](https://github.com/Trace2Bac/dfir-mcp-bench/tree/main/experiments/EXP-3070/results/after/model/claude-haiku-4-5),
[수정 전 실행 기록](https://github.com/Trace2Bac/dfir-mcp-bench/tree/main/pocs/P3198/trudi/P3198-003/runs/88fbca7/model/claude-haiku-4-5).
