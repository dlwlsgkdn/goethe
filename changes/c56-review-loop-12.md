작업: C-56
제목: 평가 반복 12바퀴의 반영(오류 셋, PR #194의 남은 질문 둘, 2단계의 "먼저 정할 것" 넷, 예제 셋)
약화: 없음
상태: C-56 완료

## 모듈: goethe-lang (끝자리)

평가 반복 12바퀴(`main`의 `bde8543`을 프로젝트 세션이 평가)의 오류 셋과, C-55의 PR #194가 넘긴 남은 질문 둘(1은 글, 2는 소유자가 2026-12-19에 답함), 소유자가 2026-12-18에 넷 모두 권고대로 답한 2단계의 "먼저 정할 것" 넷, 예제 셋을 넣었습니다(결정 272~277. 여섯 모두 소유자가 직접 정함). C-54 가의 PR #196이 병합된 `main`의 `1e2118e` 위에서 했고, 발견은 모두 먼저 그 사본에서 다시 냈습니다(모두 그대로 났음). 문법과 의미, 판정과 종료 코드는 다르게 정하지 않았습니다. 처리는 짧은 기록 `docs/reviews/2026-12-19-review-loop-12.md`에 있습니다. 독립 검토의 발견 열넷을 반영했고(하나는 남은 질문), 그 반영을 다시 본 둘째 독립 검토의 발견 넷도 반영했습니다.

판정과 종료 코드가 바뀐 것은 없습니다. 고치기 전과 뒤의 검사기로 저장소의 기능을 같은 폴더의 범위와 로그와 짝지은 3812가지(`check` 1354, `monitor` 2458. 새 예시와 `tests/fixtures/c56/`는 뺌)를 견주었을 때 종료 코드가 바뀐 것은 없고, 진단이 바뀐 것은 goethe-playground의 `research/frames/blocked/h2-resubmit/approve_doc.goethe`의 `impossible-reached`에 `params`의 `table`이 붙은 것 하나입니다(글은 그대로).

글이나 진단이 바뀐 것입니다.

- 오류 2: `test`가 무작위 실행에서 찾은 반례를 "가장 짧은 반례"라고 하던 것을 "불일치 발견  (무작위 실행에서 찾은 반례, 사건 N개)"라고 합니다(`test-mismatch`의 새 꼴 `walk`. `--json`의 `params.form`). 전수 대조에서 찾은 반례는 그대로 "가장 짧은 반례"입니다. 반례를 줄이는 일은 더하지 않았습니다. 종료 코드 1은 그대로입니다.
- PR #194의 남은 질문 1: `unknown-emitted`, `unknown-basis`, `impossible-reached`의 글이 reactions 표의 행에도 "lifecycle #N"이라고 하던 것을 표의 이름으로 "reactions #3: observes 에 없는 송신 사건 MissedReport"처럼 합니다. `--json`의 `params`에 `table`이 늘 붙습니다(lifecycle 표에도).
- 결정 276(PR #194의 남은 질문 2의 답): 가정과 타이머의 콜론 앞에 같은 이름을 겹쳐 적으면(`PaymentApproved, PaymentApproved`) 읽을 때의 주의 `assumption-twice`를 냅니다. 글은 "가정 A1 의 콜론 앞에 PaymentApproved 을(를) 2번 적었습니다. PaymentApproved 은(는) 한 번 일어날 때마다 at most 1 in total 의 셈에 2번 들어갑니다. 그렇게 셀 뜻이 아니면 한 번만 적습니다"입니다(타이머는 "타이머 T1 의 …"). 판정과 셈은 그대로입니다. 저장소의 진술에는 이런 줄이 없습니다.

문서입니다.

- 오류 1: 받은 사건이 지난 길(처리로 끝나는 행, `ignored` 행, 가정이나 타이머를 깨고 `drop`으로 버림, 깨졌지만 `drop`이 없음, `impossible` 행, 행이 없는 칸, `handled by` 행)마다 `count of`와 가정·타이머의 `at most`의 셈에 드는지를 언어 안내서 6장과 9장, `guide-ai.md` 5절, 치트북(`docs/cheatsheet.md`)의 `assumes`와 `count of`의 행에 같은 규칙으로 적었습니다. 셈은 바꾸지 않았습니다. `handled by` 행에 닿아 `drop` 없는 가정이나 타이머를 깬 걸음의 `if broken` 사건은 예시가 세지만 `monitor`는 기대에 넣어 판정할 뿐 `count of`에도, 그 사건을 `only after` 뒤에 적은 가정과 타이머의 판정에도 넣지 않는 것(그래서 같은 사건열에서 예시와 `monitor`의 판정이 갈릴 수 있음)도 지금의 셈대로 6장과 9장, `guide-ai.md`, 치트북에 적었습니다(독립 검토가 짚음. 맞출지는 C-56의 PR의 남은 질문). 예제 56의 `README.md`의 문단과 결정 268의 3은 "버려지지 않은 `Resume`을 모두"로 좁혔습니다. 평가의 재현 E2, E3은 예시 파일에 넣지 않고 시험 자료(`tests/fixtures/c56/plan/`)로만 씁니다.
- 오류 2: 언어 안내서 12장과 `docs/adapter-protocol.md`의 그 자리(불일치의 행, 프로세스가 끝난 행, 6절의 `reset`의 문단)를 무작위 실행의 반례와 전수 대조의 가장 짧은 반례로 갈랐습니다. 전수 대조의 반례는 탐색한 상태마다 그곳에 이르는 가장 짧은 사건열에 한 걸음을 더한 것 가운데 가장 짧은 것이라고 적었습니다(구현이 진술에 없는 것을 따로 기억하면 다른 길로만 닿는 더 짧은 반례가 있을 수 있음).
- 오류 3: 제안 문서 10절의 단위의 규칙을 구현된 만큼 `guide-ai.md` 5절에 옮겼습니다(리터럴과 리터럴만으로 된 식, 더하기·빼기·견주기·`larger of`·`smaller of`, 나누는 수만 단위 없는 수일 수 있는 `remainder of`, 한쪽이 단위 없는 수인 곱하기·나누기, 같은 단위끼리의 나누기, 그 밖의 곱하기·나누기, `as`, 담는 자리(함수에 준 인자도)의 표). 규칙마다 `1e2118e`의 검사기로 돌려 보았습니다. 수 타입의 칸에 단위의 꼴(`type Won is integer KRW, between 0 and 3000 inclusive`)을 더했습니다. `guide-ai.md`는 411줄이 되었고 §8의 생성 구간에 `assumption-twice`가 들었습니다.
- 결정 272~275(2단계의 "먼저 정할 것" 넷의 답): `policy` 결정표의 C-17과 P-16은 2단계가 맡지 않고 관문 B 때 다시 봄, 결정 140은 새 표지 없이 적용하고 넓히는 것은 다와 라, 조이는 셋은 바가 넣음, 다는 playground의 두 곳만 좁게 고치고 바는 결정 139, 147, 209의 범위를 고치며 바꿀 값의 이름은 소유자가 확인함, 결과가 `yes or no`인 정의의 부름끼리의 견주기는 지금처럼 받음. 제안 문서(`docs/proposals/goethe-2-core-grammar.md`)의 17.3과 15절 표의 C-17 행과 16.4의 그 문장, 결정 260의 3, `decisions.md`의 "아직 정하지 않은 것"을 답으로 고치고, 결정 264의 다시 열 조건에 결정 276을 잇고, 제안 문서의 머리와 `decisions.md`의 문서 지도의 결정 범위에 272~277을 더했습니다. 단위의 차례와 할 일은 그대로입니다.
- 결정 277(예제): 소유자가 2026-12-19에 수 타입의 한계와 범위의 값을 원고 그대로 확인한 예제 58(일회용 인증 코드, `otp/`), 61(차량 5부제, `rota/`), 62(한 차로 다리, `span/`)를 `docs/proposals/goethe-2-examples/`에 넣었습니다. 원고의 글자와 값은 그대로이고 줄 안의 겹친 빈칸과 머리 주석만 다듬었습니다. `check`가 지시의 수(상태·전이 11/49, 128/640, 96/864. 모두 종료 코드 0)로 통과합니다. 일회용 인증 코드는 8행의 닿지 않은 칸(`Expired`×`Expire`. 결정 254)의 주의를, 차량 5부제와 한 차로 다리의 I2는 읽을 때의 lint의 주의를, 차량 5부제의 `Admitted`, `DayChanged`, `NextDay`, `TurnedAway`와 한 차로 다리의 `Held`는 포화의 주의를 냅니다. 차량 5부제의 `as days` 두 곳은 `questions`가 사람이 판정할 자리로 올립니다(결정 170). `README.md`의 제목과 표와 수(서른일곱), 제안 문서의 상태 줄의 예시 수를 맞췄습니다.
- 짧은 기록 `docs/reviews/2026-12-19-review-loop-12.md`(새로).

시험입니다. `tests/test_c56_review_fixes.py`(시험 서른아홉)와 적합성 사례 `c56-*` 스물(고정 자료 `tests/fixtures/c56/`)입니다. `1e2118e`의 검사기에 이 반영의 문서, 예제, 고정 자료를 얹으면 시험은 다섯이 실패하고(부분 시험으로 아홉), 그대로인 동작(셈, 단위, lifecycle 표의 글, `--walks 0`, 전수 대조의 가장 짧은 반례)을 지키는 것과 문서와 예제를 보는 서른넷이 통과합니다. 사례는 아홉이 실패하고(무작위 실행의 반례 둘, 표의 이름 넷, 겹친 이름 셋) 열하나가 통과합니다(셈 일곱, `--walks 0`, 예제 셋). 기대 출력이 바뀐 기존 사례는 넷입니다(종료 코드는 모두 그대로. `c03-json-closure`, `c03-json-impossible-reachable`, `c03-json-no-timer`는 `params`의 `table`, `c20-compare-test-late-loss`는 무작위 실행의 반례). 기존 시험 `test_c51_review_answers.py`(예시가 서른일곱)와 `test_c55_review_fixes.py`(예시가 서른일곱, `guide-ai.md`가 411줄)를 고쳤습니다.

이전 평가의 실험을 다시 돌린 것입니다. 적합성 사례 `c55-*`와 `tests/test_c55_review_fixes.py`를 이 반영 위에서 돌렸습니다(모두 통과).

- 닫힘: 12바퀴의 오류 1, 2, 3, PR #194의 남은 질문 1(`unknown-emitted`, `unknown-basis`, `impossible-reached`의 "lifecycle #")과 2, 제안 문서 17.3의 "먼저 정할 것" 넷, 예제 셋.
- 열림: PR #191의 남은 질문 8과 9, 10바퀴가 열어 둔 9바퀴의 오류 1의 a, b와 오류 2. `handed-off`, `handled-self`, `handled-no-target`, `handled-form`의 글도 reactions 표의 행에 "lifecycle #"라고 하는 것은 지시 밖이라 그대로입니다. `handled by` 행의 `if broken` 사건을 예시는 세고 `monitor`는 `count of`에 넣지 않는 것은 셈을 바꾸지 않으려고 그대로 두고 남은 질문에 적었습니다.

## 모듈: goethe-playground (끝자리)

goethe-lang의 C-56에 맞춰 `site/`를 다시 찍었습니다. 연습의 글과 채점, 틀의 견본과 그 종료 코드, 승인된 글과 승인 기록, `frames/`와 `manuscript/`의 글은 그대로입니다. 판정과 종료 코드가 바뀐 것은 없습니다.

- 검사기 패키지의 모듈 다섯(`closure.py`, `explore.py`, `impl.py`, `lint.py`, `registry.py`)이 바뀌어 엔진 사본과 `engine/manifest.json`, 판권의 해시가 바뀌었습니다.
- 원고 `guide-ai.md`(5절의 셈과 단위의 항목, 수 타입의 칸, §8의 생성 구간), 언어 안내서(6장, 9장, 12장)와 치트북의 바뀐 글이 그 쪽과 청탁서에 싣는 전문 `engine/brief.json`에 들어갔습니다.
- `press/test_press.py`가 박은 `guide-ai.md`의 줄 번호(5절의 느슨한 목록의 끝, 오류의 줄 셋)와 언어 안내서의 표의 칸의 수를 맞췄습니다(C-56의 지시).

## 문서: goethe-lang/docs/work/claude-code.md

§3의 상태 표에 C-56의 행을, §4에 C-56 절을, §5.3에 C-56의 맡는 파일의 행을 더하고, §5.5의 단계 0에 C-56을 넣었다. 제안 문서 17.3의 "먼저 정할 것" 넷이 정해져(결정 272~275) C-54의 행의 선행 칸과 C-17 절의 겹침, C-54 절의 선행과 지키는 것, §5.2 물결 표의 'C-53 뒤' 행(C-54)을 답으로 고쳤다.

## 문서: goethe-lang/docs/work/project-session.md

§6.1의 단계 표의 단계 0에 C-56을 넣었다.
