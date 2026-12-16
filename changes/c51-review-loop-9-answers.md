작업: C-51
제목: 평가 반복 9바퀴의 소유자의 답(9-1, 9-2, 장부의 음수, 예제 셋)
약화: 없음
상태: C-51 완료

## 모듈: goethe-lang (끝자리)

소유자가 2026-12-16에 평가 반복 9바퀴의 설계 변경 9-1, 9-2와 8바퀴의 반영 PR #186의 남은 질문 3, 예제 셋에 답한 것을 넣었습니다(결정 250~253. 넷 모두 소유자가 직접 정함). C-50(PR #188)이 병합된 `main`의 `5d0646d` 위에서 했습니다. 처리는 `docs/reviews/2026-12-16-review-loop-9.md`의 머리의 덧붙임과 4절에 있습니다.

판정이 바뀐 것입니다.

- 9-1 (가)(결정 250): `monitor`와 `test`의 무작위 실행이 결정 247의 `Model.uncapped()`로 상한 없이 실제 횟수로 셉니다. `test`의 전수 대조(탐색한 상태마다 한 걸음)는 탐색처럼 상한 3으로 걷습니다. 그래서 포화된 횟수 때문에 나던 `monitor`의 거짓 위반과 `test`의 무작위 실행의 거짓 불일치가 나지 않습니다. C-50의 고정 자료에서 `c50-test-saturated`(불일치, 종료 코드 1), `c50-monitor-saturated`(`발견` 넷, 1), `c50-monitor-deadline-saturated`(기한 위반, 1), `c50-monitor-guard-saturated`(로그를 해석하지 못함, 2)가 모두 종료 코드 0이 되었습니다. 시험만 쓰는 고정 자료 `count-five`의 `monitor`도 `발견` 둘(1)에서 위반 없음(0)이 되었습니다. 거꾸로 상한 3에 가려 보이지 않던 것이 보입니다. `at most 4 in total`의 가정을 실제로 깨는 로그가 이제 "가정 A1 이(가) 깨진 것이 관측되었습니다"입니다(예전에는 포화된 횟수로 "진술이 요구한 출력이 없습니다", 종료 코드는 둘 다 1). 상한 없이 걸어 탐색이 닿지 않은 상태에서 진술이 다음 상태를 정하지 못하는 걸음(담는 자리의 한계 밖의 값, 조건이 정확히 하나만 성립하지 않음)에 닿으면, `test`는 그 걸음을 예전처럼 견주지 않고 건너뛰되 그 수와 처음 시나리오를 `saturated`의 꼴 `walk`의 주의로 알립니다(독립 검토가 찾음. 판정은 그대로, `c51-test-walk-undefined`). `c50-test-saturated`에도 이 주의가 붙습니다(실제 횟수로는 값 6이 한계 밖). `monitor`는 그런 걸음의 로그 줄에서 예전처럼 `log-syntax`의 `undefined`(종료 코드 2)로 멈춥니다. 그래서 C-50의 `counter-impl`의 진술에 실제 횟수로는 값 6이 되는 로그를 넣으면 포화의 알림이 붙은 `발견` 둘(종료 코드 1)이던 것이 그 줄의 오류(종료 코드 2)가 됩니다(`c51-monitor-undefined`).
- 9-2 (가)(결정 251): 다섯이 읽을 때의 오류(종료 코드 2)가 되었습니다. `resting:`의 쉼표 앞뒤의 빈 항목(`unknown-state`의 꼴 `resting-empty`. 예전에는 버리고 통과), 빈 `resting:`(꼴 `resting-blank`. 예전에는 머무는 상태가 없는 표로 읽어 닫힘 검사와 탐색의 오류, 종료 코드 1), 콜론 없는 `resting Active`(`row-form`의 조각 `resting-colon`. 예전에는 빈 목록과 같음), `observes`의 `state` 줄의 어휘에 없는 엔티티와 필드와 `<엔티티>.<필드>`가 아닌 이름(새 오류 `state-undeclared`. 예전에는 보지 않음), 어휘에 없는 사건의 `count of`(새 오류 `count-undeclared`. 예전에는 주의 `count-unknown-event`)입니다. 글은 in 칸의 오류에 맞췄습니다. 어휘에 있고 `observes`에 없는 사건의 `count of`는 주의 그대로입니다. 답이 다루지 않은 머리줄에 `resting`이 아예 없는 것도 가장 좁게 `row-form`의 조각 `resting-missing`(종료 코드 2. 예전에는 빈 목록과 같음)으로 두었고, 머무는 상태가 없는 lifecycle 표를 적는 꼴은 들이지 않았습니다(둘 다 PR의 남은 질문). `state : none`, `observes`의 `emitted`에만 적은 사건의 `count of`, `received`, `emitted`, `state` 줄의 빈 항목과 빈 `state :`는 예전 그대로입니다(PR의 남은 질문).
- 186-3 (가)(결정 252): 장부의 `tested_impl`에 적힌 음수의 `walks`와 `length`가 위 한계 2001과 같은 길의 `ledger-syntax`(조각 `tested_min`. "기능 PlaceOrder 의 tested_impl 의 walks -5 이(가) 0 보다 작습니다(test 의 --walks 는 음수를 받지 않습니다)", 종료 코드 2)입니다. 예전에는 장부를 읽고 감사가 tested 증거를 무효로 처리했습니다(종료 코드 1). C-50이 남긴 감사의 글 "(--walks -5 --length …)"(지시가 적은 재현에서는 `--length 10`, 저장소의 장부 고정 자료로는 `--length 3`)은 나지 않습니다. 0은 예전처럼 받습니다.

받던 글 가운데 이제 오류인 것은 저장소의 모든 기능을 범위, 구현, 로그와 짝지은 2183가지를 두 검사기로 견주어 찾았습니다. 예제 폴더와 goethe-playground의 진술 파일은 판정이 바뀐 것이 없습니다(견본에 오타를 넣어 돌리는 goethe-playground의 함정 하나는 아래 그 모듈의 절). 언어 안내서의 상자 둘(6장 10절의 `count of Thanks`, 부록 라 4절의 `state : Basket.colour, Room.size`)은 종료 코드 0에서 2가 되어 상자와 글을 새 판정에 맞췄습니다(6장은 종료 코드 2의 상자로, 부록 라는 아직 말없이 버리는 `state` 줄의 빈 항목으로. 상자와 표의 칸의 수는 그대로). 시험 자료에서는 `tests/fixtures/c03_lint.goethe`의 I4가 `count of PaymentRequest`라는 오타로 어휘에 없는 사건을 세어(종료 코드 0이 2로) 결정 214, 225의 선례대로 `PaymentRequested`로 고쳤습니다(`c03-lint`의 주의 넷이 셋). 이미 종료 코드 2인 조합에는 오류 줄이 더해졌습니다(`c20-f13-diff-subject`와 그 JSON 사례의 `Order.state`).

지운 알림과 남긴 알림입니다.

- 9-1로 필요 없어진 C-50의 알림을 지웠습니다. `missing-output`, `unexpected-output`, `deadline-missed`의 꼴 `saturated`, `log-syntax`의 조각 `guard-count-saturated`, 안내 `observed`의 포화의 문장(JSON의 `repairs.allowed`)입니다. `monitor`는 lint의 `count-over-cap`을 더는 내지 않습니다.
- 포화된 횟수를 아직 읽는 자리의 알림은 그대로입니다. 탐색의 판정(공허함, 조건이 정확히 하나만, 불변식, 기한, 담는 자리의 한계)과 `check`의 lint, `test`의 전수 대조의 불일치("포화된 횟수 … 을(를) 읽은 판정이라 실제 횟수로는 다를 수 있습니다". 무작위 실행에서 난 불일치에는 붙지 않음)입니다.

예제입니다(결정 253). 소유자가 2026-12-16에 수 타입의 한계와 범위의 값을 원고 그대로 확인한 예제 43(구독 요금제, `billing/`), 44(물탱크와 펌프, `water/`), 46(별점 평균, `review/`)을 `docs/proposals/goethe-2-examples/`에 넣었습니다. 줄 맞춤과 머리 주석만 다듬었고, `check`가 지시의 수(상태·전이 7/42, 20/160, 28/140)로 주의 없이 통과합니다. 예제 42와 45는 넣지 않았습니다. 예시는 스물여섯입니다.

문서입니다.

- `docs/decisions.md`: 결정 250~253, 색인과 문서 지도, 결정 번호의 범위(제안 문서의 머리도), 결정 246(5)·247(6)·249(4)의 대체 관계(셋 모두 `채택(일부 대체됨)`).
- `guide-ai.md` §8의 생성 구간(새 코드 둘, `monitor`의 `발견` 행)과 10절의 "사건의 횟수.", `guide-human.md` 12절, `README.md`, 언어 안내서 6장, 제안 문서 11절의 포화의 문장이 상한 없이 세는 자리(예시, `test`의 무작위 실행, `monitor`)와 건너뛴 걸음의 주의를 적습니다. 줄 수는 모두 그대로입니다.
- 언어 안내서 5장(`observes`의 `state` 줄의 설명과 표의 칸), 6장 10절의 상자, 부록 가(lifecycle 머리줄의 문법에서 `resting:`의 대괄호를 뺌), 부록 라(4절의 상자와 머리줄의 문장). 상자 203개와 표의 칸 968개는 그대로입니다.
- `docs/cheatsheet.md`의 네 행(`observes`의 `state`, 머리줄, `count of`, 절의 머리 줄), `docs/adapter-protocol.md` 7절의 한 행(결정 250).
- 평가 기록 `docs/reviews/2026-12-16-review-loop-9.md`에 머리의 덧붙임과 4절을 더했습니다(본문은 그대로).

시험입니다. `tests/test_c51_review_answers.py`(시험 마흔셋)와 적합성 사례 `c51-*` 스물(고정 자료 `tests/fixtures/c51/`)입니다. `5d0646d`의 검사기에 이 반영의 문서와 고정 자료를 얹으면 시험은 스물넷이 실패하고, 그대로인 동작을 지키는 열셋과 문서와 예제를 보는 여섯이 통과합니다. 사례는 열다섯이 실패하고, 그대로인 동작을 지키는 다섯(전수 대조의 알림, 어휘에만 있는 사건의 주의, 예제 셋)이 통과합니다. 기대 출력이 바뀐 기존 사례는 열다섯입니다(위의 `c50` 넷, `count-over-cap`이 빠진 `c50-monitor-impossible`과 그 JSON 사례, 안내 `observed`의 문장이 빠진 JSON 다섯, 고정 자료를 고친 `c03-lint`와 `c03-json-lint`, 오류 한 줄이 더해진 `c20-f13-diff-subject`와 그 JSON 사례). 바뀐 판정을 박아 두던 기존 시험 열(`tests/test_c50_review_fixes.py`의 여섯, `test_c47_review_fixes.py`의 하나, `test_c49_review_fixes.py`의 셋)을 고쳤습니다.

이전 평가의 실험을 다시 돌린 것입니다. C-50의 재현(적합성 사례 `c50-*` 열일곱과 `tests/test_c50_review_fixes.py`)을 이 반영 위에서 돌렸습니다.

- 닫힘: 9바퀴의 9-1, 9-2, 장부, 예제. 오류 1의 c(표를 옮긴 구현의 `test`, 바른 로그의 `monitor`)와 독립 검토의 S-1(`count-five`의 `monitor`), S-3, S-6의 `monitor` 쪽은 거짓 불일치와 거짓 위반이 나지 않게 되어 닫혔습니다. 8바퀴의 반영 PR #186의 남은 질문 2(`resting:`의 빈 항목과 빈 목록)와 3(장부의 음수)도 닫혔습니다.
- 열림: 오류 1의 a, b와 오류 2(탐색이 아직 상한 3으로 걸어 알림 그대로), 오류 3을 오류로 올리는 것, 어댑터의 길의 끝난 불일치를 새 프로세스로 다시 확인하는 것, C-50이 넘긴 D1-3, D1-4, S-6의 `check` 쪽, T-9의 모르는 이름의 겹침. 오류 4~11은 C-51이 건드리지 않았고 닫힌 그대로입니다.

## 모듈: goethe-playground (끝자리)

goethe-lang의 C-51에 맞춰 `site/`를 다시 찍었습니다. 연습의 글(말, 물음, 풀이)과 채점, 틀의 견본과 그 종료 코드, 승인된 글과 승인 기록, `frames/`의 글은 그대로입니다.

- 검사기 패키지의 모듈 여섯(`impl.py`, `ledger.py`, `monitor.py`, `registry.py`, `syntax.py`, `table.py`)이 바뀌어 엔진 사본(`engine/goethe_lang/*.py.txt`의 해시 이름)과 `engine/manifest.json`, 판권(`colophon.html`)의 해시가 바뀌었습니다.
- 원고 `guide-ai.md`(§8의 생성 구간과 10절), `guide-human.md`(12절), 치트북, 언어 안내서(5장, 6장, 부록 가, 부록 라)의 바뀐 글이 그 쪽(`guide-ai.html`, `ch12.html`, `cheatsheet.html`, `language/05-lifecycle.html`, `language/06-conditions.html`, `language/appendix-a-grammar.html`, `language/appendix-d-limits.html`)과 청탁서에 싣는 전문 `engine/brief.json`에 들어갔고, `guide-human.md`를 싣는 쪽마다 원고의 해시 줄이 바뀌었습니다. 줄 수와 칸의 수는 그대로입니다.
- `engine/frames.json`에서 함께 쓰는 함정 `count-unknown-event`("없는 사건의 횟수")를 견본에 넣어 돌린 결과가 통과(종료 코드 0)에서 `count-undeclared`의 오류(종료 코드 2)로 바뀌었습니다(goethe-lang의 9-2). 함정의 글("… 알리지 않습니다. 철자가 틀린 불변식이 그대로 통과합니다")은 `frames/common.json`의 글이라 고치지 않았습니다. 같은 사정의 함정 `example-unknown-event`와 `duplicate-number`처럼 PG 작업이 고칠 몫입니다(PR의 남은 질문).

## 문서: goethe-lang/docs/work/claude-code.md

§3의 상태 표에 C-51의 행을, §4에 C-51 절을, §5.3에 C-51의 맡는 파일의 행을 더하고, §5.5의 단계 0에 C-51을 넣었다.

## 문서: goethe-lang/docs/work/project-session.md

§6.1의 단계 표의 단계 0에 C-51을 넣었다.
