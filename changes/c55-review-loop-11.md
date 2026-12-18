작업: C-55
제목: 평가 반복 11바퀴의 반영(오류 셋, 11-1, 11-2, 11-3, PR #191의 남은 질문 4, 예제 넷)
약화: 없음
상태: C-55 완료

## 모듈: goethe-lang (끝자리)

평가 반복 11바퀴(`main`의 `3a7a3ed`를 프로젝트 세션이 평가)의 오류 1, 2, 4와, 소유자가 2026-12-18에 답한 설계 변경 11-1, 11-2, 11-3(평가의 오류 3)과 PR #191의 남은 질문 4, 예제 넷을 넣었습니다(결정 264~268. 다섯 모두 소유자가 직접 정함). 묶음 PR #193(goethe-lang 0.3.3)이 병합된 `main`의 `28863ef` 위에서 했고, 발견은 모두 먼저 그 사본에서 다시 냈습니다(모두 그대로 났음). 그 뒤 C-53의 PR #192가 먼저 병합되어 그 `main`(`e7cae07`)으로 옮기고 상태 표의 행과 결정 번호의 범위를 맞췄습니다. #192는 문서만 고쳐 검사기와 판정은 `28863ef`와 같습니다. 처리는 짧은 기록 `docs/reviews/2026-12-18-review-loop-11.md`에 있습니다.

판정이나 종료 코드가 바뀐 것입니다. 전에 받던 글의 종료 코드가 바뀌는 것은 결정 264와 266의 둘입니다.

- 결정 264(11-1의 답 (가)): `grammar: 2`의 진술에서 가정과 타이머의 콜론 앞의 사건은 `observes`의 `received`에, `only after` 뒤의 사건은 `received`나 `emitted`에 있어야 합니다. 그 밖의 이름과 콜론 앞의 쉼표 앞뒤의 빈 항목은 읽을 때의 오류 `assumption-event`(꼴 없음, `after`, `empty`. 종료 코드 2)입니다. 예전에는 받아서, 모르는 사건이나 받지 않는 사건의 횟수를 늘 0으로 셌습니다. 그래서 구독 일시정지(예제 56)의 A1을 `Resume, Goo`, `Resume, :`, `Halted: …`로 적은 글은 통과(종료 코드 0)하던 것이, 주문 접수의 가정에 `PaymentDecline`을 적은 글은 4행과 10행의 `impossible`이 도달한다는 엉뚱한 오류(종료 코드 1)를 내던 것이, `only after` 뒤의 오타는 5, 9, 11행이 공허하다는 오류와 예시 E2의 어긋남(종료 코드 1)을 내던 것이 모두 종료 코드 2가 됩니다. 같은 이름을 두 번 적은 것(`Resume, Resume`)과 `opaque` 가정은 예전 그대로 받습니다. 답이 말하지 않은 둘은 가장 좁게 두었습니다(결정 264의 6. PR의 남은 질문). `observes` 절이 없는 진술은 콜론 앞의 빈 항목만 보고(그 절이 없으면 모든 이름이 모르는 이름이 되므로, 예전처럼 닫힘 검사나 예시의 `example-trace`가 알리게 둠), `emitted`의 `none`과 `nothing`은 어느 행이나 `if broken`도 내보내지 않으면 닫힘 검사처럼 사건 이름으로 보지 않습니다. 그래서 `emitted : none`인 기능의 `only after none`은 닫힘 검사의 `emitted-none`과 그 가정이 막는 사건을 받는 행의 공허함(종료 코드 1) 대신 이 오류(종료 코드 2)입니다. 어휘에 선언한 받는 사건 `none`과 행이나 `if broken`이 내보내는 `none`은 예전처럼 사건 이름이라 그런 기능은 그대로 통과합니다. 글은 결정 251과 256의 이웃 글에 맞췄고, `check`, `test`, `questions`, `diff`, `monitor`가 같은 오류를 냅니다. 저장소의 진술과 goethe-playground의 자료에서 판정이 바뀐 것은 없습니다.
- 결정 266(11-3의 답 (가), 평가의 오류 3): `observes`의 `state` 줄은 줄 전체가 `none`일 때만 `none`을 받습니다. `none, Counter.value`, `Counter.value, none`, `none, none`처럼 `none`을 적었으나 줄 전체가 `none` 하나가 아니면 `state-undeclared`의 꼴 `none`(종료 코드 2)입니다. `none, none`은 11-3의 "줄 전체가 `none`일 때만"을 글자대로 읽은 것입니다(결정 266의 4. PR의 남은 질문). 예전에는 말없이 통과했습니다(종료 코드 0). `state : none`은 그대로 받습니다. 저장소의 진술에는 이런 줄이 없습니다.

판정은 그대로이고 글이나 진단이 바뀐 것입니다.

- 오류 1: `reactions` 표의 행의 `unknown-received`가 "lifecycle #9: …"라고 하던 것을 표의 이름으로 "reactions #9: observes 에 없는 수신 사건 Zap"이라고 합니다. `--json`의 `params`에 `table`이 늘 붙습니다(lifecycle 표에도).
- 오류 2(PR #191의 남은 질문 7): `monitor`가 `drop` 없는 가정의 `if broken` 경보를 기대에 넣어 판정한 걸음(`impossible` 행이나 행이 없는 칸)에서, 주의가 "아무 일도 일으키지 않았습니다 … 판정에 넣지 않았습니다"라고 하던 것을 "상태는 그대로이고 가정의 경보 AssumptionAlert(o1) 만 판정했습니다"라고 합니다(`log-impossible-row`와 `log-no-row`의 새 꼴 `alert`, `lifecycle-alert`). 경보가 없는 걸음의 글은 그대로입니다.
- 오류 4: `assumption-form`의 글에 받는 꼴을 덧붙입니다. 가정은 "가정은 '<사건>, <사건>: only after <사건>, at most <n> in total'(콜론 앞의 사건은 하나 이상, n 은 0 이상의 정수)이나 'opaque: <글>' 로 적습니다"를, 타이머는 새 꼴 `timer`로 타이머의 꼴(`opaque`는 가정에만)을 덧붙입니다. 종료 코드 2는 그대로입니다.
- 결정 267(PR #191의 남은 질문 4의 답): 탐색이 하나도 닿지 않은 `handled by` 행에도 결정 254의 주의 `unreached-cells`를 같은 글로 내고, `audit`이 '이 단위가 기대는 것'의 "닿지 않은 칸"(`--json`의 `reliance.unreached_cells`)에 적습니다. 예전에는 일부 칸만 닿는 행만 알렸습니다. 저장소에서 주의가 붙은 것은 셋입니다(`tests/fixtures/booking/`과 goethe-playground의 `research/generalized-examples/booking/`의 `rr_missing` 9행, `tests/fixtures/c52/delivery/`의 `kitchen_flow` 5행). 결정 254는 `채택(일부 대체됨)`이 되었습니다.
- 결정 265(11-2의 답 (다)): 가정의 고정된 꼴은 그대로 두고, `guide-ai.md`의 "가정은 줄인다"와 언어 안내서 9장에 한쪽만 뜻할 때 적는 법(다른 쪽에 그 기능에서 참인 값을 적고, 모르면 보고에 질문으로 올림)을 적었습니다. 두 부분을 따로 받는 것은 3단계의 타이머 꼴을 만들 때 다시 봅니다.

예제입니다(결정 268). 소유자가 2026-12-18에 수 타입의 한계와 범위의 값을 원고 그대로 확인한 예제 52(주차 정산기, `paystation/`), 54(재시도 횟수 제한, `retry/`), 55(환율 표시, `fxboard/`), 56(구독 일시정지의 고친 꼴, `plan/`)을 `docs/proposals/goethe-2-examples/`에 넣었습니다. 줄 맞춤과 머리 주석만 다듬었고, `check`가 지시의 수(상태·전이 24/192, 39/156, 22/154, 212/736)로 통과합니다. 주차 정산기의 I3, 환율 표시의 I1, 구독 일시정지의 I2는 읽을 때의 lint의 주의를, 재시도 횟수 제한의 `GaveUp`, 환율 표시의 `SetRate`와 `Unchanged`, 구독 일시정지의 `Charged`, `Pause`, `PauseDenied`는 포화의 주의를 냅니다. 구독 일시정지는 `assumes`를 쓰는 첫 새 꼴 예시라, A1의 `at most 2 in total`이 꼴을 채우는 수가 아니라 참인 수(멈춤이 두 번까지이고 재개는 멈춘 구독에만 온다고 둠. A1은 멈추지 않은 구독에 온 `Resume`도 세므로 2는 그 가정 아래 참인 수)이고 `only after Pause`가 멈춤이 한 번이라도 있은 뒤라는 뜻임을 어휘의 머리 주석과 `README.md`에 적었습니다. 예제 53과 57은 `next` 칸의 `same`이 없어 넣지 않았습니다.

문서입니다.

- `docs/decisions.md`: 결정 264~268과 그 묶음의 제목, 색인, 결정 번호의 범위(264~268을 이 PR이 넣었다는 문장, 제안 문서의 머리도), 결정 254의 상태(`채택(일부 대체됨)`)와 대체 관계.
- `guide-ai.md`의 세 자리의 문장(`observes`의 `state` 줄의 `none`, 가정과 타이머의 사건, "가정은 줄인다"의 한쪽만 뜻할 때)과 §8의 생성 구간(새 코드 `assumption-event`, 결정 267로 넓힌 `vacuous`의 뜻 글). 줄 수는 그대로입니다.
- 언어 안내서 5장의 `state` 줄의 문장, 9장 2절의 두 문단과 8절의 표의 칸과 9절의 요약(상자와 표의 칸의 수는 그대로), 치트북(`docs/cheatsheet.md`)의 `assumes` 행과 `observes`의 `state` 행.
- `docs/proposals/goethe-2-examples/README.md`의 제목과 표와 수(예제 넷), `goethe-2-core-grammar.md`의 상태 줄의 예시 수(서른넷).
- 짧은 기록 `docs/reviews/2026-12-18-review-loop-11.md`(새로).

시험입니다. `tests/test_c55_review_fixes.py`(시험 서른다섯)와 적합성 사례 `c55-*` 스물(고정 자료 `tests/fixtures/c55/`)입니다. `28863ef`의 검사기에 이 반영의 문서, 예제, 고정 자료를 얹으면 시험은 열여덟이 실패하고(부분 시험으로 서른넷), 그대로인 동작을 지키는 여덟과 문서와 예제를 보는 아홉이 통과합니다. 사례는 열여섯이 실패하고 예제 넷이 통과합니다. 기대 출력이 바뀐 기존 사례는 일곱입니다(종료 코드는 모두 그대로. `c01-guard-overlap`, `c03-json-closure`, `c03-json-form-errors`, `c20-f13-line-forms`, `c52-delivery-check`, `c52-monitor-impossible-alert`, `c52-monitor-no-row-alert`). 기존 시험 `test_c51_review_answers.py`의 둘(예시가 서른넷)과 `test_c52_review_fixes.py`의 하나(결정 267로 5행이 더해짐)를 고쳤습니다.

이전 평가의 실험을 다시 돌린 것입니다. 적합성 사례 `c52-*`와 `tests/test_c52_review_fixes.py`를 이 반영 위에서 돌렸습니다(모두 통과).

- 닫힘: 11바퀴의 오류 1, 2, 4, 11-1, 11-2, 11-3(오류 3), PR #191의 남은 질문 4, 6(반응 표의 "lifecycle #"), 7(경보를 판정한 걸음의 글), 예제 넷.
- 열림: PR #191의 남은 질문 8과 9, 10바퀴가 열어 둔 9바퀴의 오류 1의 a, b와 오류 2. 오류 1과 같은 꼴의 글 셋(`unknown-emitted`, `unknown-basis`, `impossible-reached`도 reactions 표의 행에 "lifecycle #"라고 함)은 지시 밖이라 그대로입니다.

## 모듈: goethe-playground (끝자리)

goethe-lang의 C-55에 맞춰 `site/`를 다시 찍었습니다. 연습의 글(말, 물음, 풀이)과 채점, 틀의 견본과 그 종료 코드, 승인된 글과 승인 기록, `frames/`와 `manuscript/`의 글은 그대로입니다. 판정과 종료 코드가 바뀐 것은 없습니다.

- 검사기 패키지의 모듈 여섯(`closure.py`, `explore.py`, `monitor.py`, `registry.py`, `syntax.py`, `table.py`)이 바뀌어 엔진 사본(`engine/goethe_lang/*.py.txt`의 해시 이름)과 `engine/manifest.json`, 판권(`colophon.html`)의 해시가 바뀌었습니다.
- 원고 `guide-ai.md`(세 자리의 문장과 §8의 생성 구간), 언어 안내서(5장, 9장)와 치트북(`cheatsheet.md`)의 바뀐 글이 그 쪽(`guide-ai.html`, `language/05-lifecycle.html`, `language/09-assumptions.html`, `cheatsheet.html`)과 청탁서에 싣는 전문 `engine/brief.json`에 들어갔습니다. 줄 수와 칸의 수는 그대로입니다.
- 오류 4의 글이 놀이터의 기대 출력에 들어갔습니다. `engine/selftest.json`의 11장 도판 11-9의 견본 "at most 1 each"와 "산문으로 쓴 가정"의 `check`, `engine/proofs.json`의 연습 `ex09-loosened-assumption`의 같은 두 견본(9-1)의 표준 출력입니다. 종료 코드 2는 그대로입니다.
- 결정 267의 주의가 놀이터의 기대 출력 둘에 붙었습니다. `engine/selftest.json`의 11장 도판 11-7의 견본 "재고 A 1개"와 도판 11-9의 견본 "at most 0"의 교정지에 8행(`Paid`의 `Cancel`을 넘김)의 주의 한 줄입니다(둘 다 독자가 자리를 바꾼 뒤의 교정지이고 원고의 글은 그 줄을 말하지 않음).

## 문서: goethe-lang/docs/work/claude-code.md

§3의 상태 표에 C-55의 행을, §4에 C-55 절을, §5.3에 C-55의 맡는 파일의 행을 더하고, §5.5의 단계 0에 C-55를 넣었다.

## 문서: goethe-lang/docs/work/project-session.md

§6.1의 단계 표의 단계 0에 C-55를 넣었다.
