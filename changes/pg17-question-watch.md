작업: PG-17
제목: 흔들리는 시험 QuestionWatchTest 의 수리(잰 비의 표로 셈하는 시험과 CPU 시간으로 재는 시험)
약화: 없음
상태: PG-17 완료

## 모듈: goethe-playground (끝자리)

전체 검사에서 흔들리던 `press/test_press.py`의 `QuestionWatchTest.test_idle_limit_leaves_room_on_both_sides`를 고쳤습니다(`goethe-lang/docs/decisions.md`의 결정 79의 2, `goethe-lang/docs/work/claude-code.md`의 PG-17 절). 이 시험은 자체 검사의 "질문 뽑기의 감시: 변이마다 진전이 있으면 정한 시간보다 오래 돌아도 끊지 않는다" 항목이 가를 수 있도록, 정한 시간(check 의 시간 × `idlePerCheck`)의 양쪽에 1.5배의 여유가 남는지 봅니다. 벽시계로 재던 때는 `scripts/check.sh --full`의 부하 아래에서 진행 알림 사이의 가장 긴 간격 하나가 부풀어 이 시험 하나만 실패했습니다(묶음 PR #118, PR #120, 묶음 PR #121). 엔진, 워커, `press/runner.py`, 검사기, 자체 검사(`static/selftest.js`), `QUESTION_WATCH`의 값은 고치지 않았고, `site/`는 바뀌지 않습니다(`build.py --check` 통과).

- **셈하는 시험(시간을 재지 않음).** `press/build.py`의 `QUESTION_WATCH` 주석에 있던 잰 비의 표(2026-11-25, 네이티브 3.9·3.13·3.14와 브라우저 Pyodide 314.0.8의 "가장 긴 간격 / check"와 "질문 뽑기 / check"의 범위)를 데이터 `QUESTION_WATCH_MEASURED`로 옮겼습니다. `selftest.json`에는 싣지 않습니다. 새 시험 `test_recorded_ratios_leave_room_on_both_sides`가 이 표와 배수만으로, 네이티브 판마다 양쪽에 1.5배, 브라우저에 양쪽에 1배 넘는 여유가 남는지 셈합니다. 브라우저의 쪽은 새로 보는 것입니다(모두에 1.5배를 남기는 배수는 없다고 주석이 적은 그대로, 가를 수만 있는지 봄). `test_idle_limit_is_proportional_to_check`는 정한 시간이 주어진 check 의 시간에 배수를 곱해 반올림한 것이고 `selftest.json`에 실리는 것이 `QUESTION_WATCH` 그대로인지, `test_room_check_rejects_a_misplaced_limit`는 배수를 3.13 의 간격 쪽이나 3.9 의 질문 뽑기 쪽으로 어긋나게 두면 셈이 문턱 아래로 내려가는지 봅니다.
- **재는 시험(CPU 시간).** `test_idle_limit_leaves_room_on_both_sides`는 같은 입력을 격리 실행 층으로 돌려 자기를 돌린 판의 두 비를 다시 재되, 벽시계(`time.perf_counter`, `runner.run`의 `ms`) 대신 이 스레드의 CPU 시간(`time.thread_time`)으로 잽니다. 다른 시험이 함께 돌아 CPU 를 기다리는 동안은 들지 않습니다. 변이 연산자나 견본이 바뀌어 비가 달라지면(P-06 처럼) 이 시험이 먼저 실패합니다. 문턱(1.5배), check 를 질문 뽑기 앞뒤로 3·2번 잰 중앙값은 그대로입니다. 셈에서 서로 지워지던 "s배 느린 판(s = 1, 2, 4)"의 되풀이는 뺐습니다(정한 시간, 간격, 질문 뽑기가 모두 s배여서 반올림 말고는 같은 비교였음). 실패 문구는 판, 잰 값, 두 비, 양쪽의 여유를 적습니다.
- **잰 것.** 네이티브 3.9 에서 혼자, 4코어에 여섯을 함께, 들쭉날쭉한 부하(바쁜 프로세스 3~5개를 2~8초씩 켰다 껐다) 아래에서 13번 잰 CPU 시간의 비는 3.84~4.40 / 14.31~16.05 로 표의 3.9 행 안이었고, 같은 실행의 벽시계 비는 3.84~4.95 / 14.43~18.13 이었습니다. 함수 호출 수나 상태 전이(`Model.step`) 수 같은 결정적인 셈은 시간의 비와 맞지 않아(3.13 에서 호출 수의 비 2.78 / 11.30, 시간의 비 5.39 / 18.38) 쓰지 않았습니다. 이 수는 `press/build.py`의 `QUESTION_WATCH` 주석에 적었습니다.
