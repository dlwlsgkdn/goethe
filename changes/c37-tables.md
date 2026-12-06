작업: C-37 라
제목: goethe 2 1단계의 라: 표의 새 꼴
약화: 없음

## 모듈: goethe-lang (끝자리)

goethe 2 1단계(C-37)의 넷째 단위 "라. 표의 새 꼴"입니다(제안 문서 `docs/proposals/goethe-2-core-grammar.md` 17.2의 "PR 나눔과 차례" 라 행: 할 일 4와 5). 새 꼴의 표는 머리 줄에 `grammar: 2`를 적은 파일에서만 받고, 6칸 행은 표지가 있어도 지금처럼 읽습니다(결정 140). 그래서 기존 파일의 판정은 그대로이고, 적합성 사례 273개 가운데 기대 출력이 바뀐 것은 셋입니다(글과 목록만 바뀌고 종료 코드와 오류의 코드는 그대로. 아래 "시험"). 소유자가 2026-12-06에 정한 평가 반복의 설계 변경 셋(1-4, 1-5, 2-3)을 결정 168~170으로 적고 이 단위에 넣었습니다.

- 생애 주기 표의 7칸 행(할 일 4): `| # | in | on | when | next | does | emits |`. `does`는 대상 자신의 `(changes)` 필드의 갱신이고 없으면 `nothing`, 여럿이면 `;`로 잇습니다. 갱신은 `becomes`, `increases by`, `decreases by` 셋이고, 한 행에서 같은 필드를 두 번 갱신하면 `row-update`입니다. `does`의 `for every x in <모음>: …`는 원소마다의 양을 더하고 `becomes`가 섞이면 오류입니다(결정 114). 한 행의 `when`, `does`, `emits`는 모두 사건이 오기 전의 값을 읽습니다(8절). 펼친 꼴(`core.py`)에서 새 꼴의 행은 `does`의 갱신과 내보낸 사건의 어휘 효과가 한 갱신 묶음에 든 전이가 됩니다.
- 조건 없는 행(결정 168): 새 꼴의 행(7칸 행과 `reactions` 표의 행)에서 조건이 없으면 `when` 칸에 `any`를 적습니다. `always`를 적으면 `row-form`의 `always`입니다. 6칸 행은 지금처럼 `always`를 읽습니다.
- 내보내는 사건(할 일 4): `emits` 칸의 사건은 늘 괄호를 적고(`Vended()`), 값을 이름으로 싣습니다(`ChangeGiven(amount: …)`). 엔티티 인자를 적지 않으면 행의 대상이고, 대상과 다른 엔티티는 이름으로 적습니다(`Reserved(line: line)`). 내보냄의 `for every x in <모음>: <사건>(…)`는 원소마다 내보냅니다(`per`는 받지 않음, 결정 114). 사건에 없는 인자, 두 번 적은 인자, 빠진 값, 이름으로 적어야 할 엔티티 인자는 `row-emit`이고, 꼴이 틀린 내보냄은 `row-form`의 `emit`이며, 내보낸 값이 그 타입의 한계를 벗어나면 탐색이 `negative-reached`로 알립니다.
- 이름의 묶음(결정 113): 행에서 쓰는 이름은 대상, `on` 칸의 사건이 모두 같은 이름과 타입으로 싣는 값, `for every`의 변수, 열거 값, 매개변수 없는 정의입니다. 그 밖의 이름은 `row-name`입니다.
- 받은 사건의 값: 탐색은 표가 읽는 값만 범위의 `values`대로 가르고, 읽지 않는 값은 가르지 않습니다(`audit`의 전수 줄에 어느 쪽인지 적음). 예·아니오 값을 `when` 칸에서 맨 이름으로 쓰면 결정 161, 164대로 `expr-kind`의 `yesno-bare`입니다.
- 상태 없는 `feature`(할 일 5, 결정 102): `reactions <엔티티>` 표. 칸은 번호, `on`, `when`, `does`, `emits`이고 끝은 처리, `ignored`, `impossible since`, `handled by`입니다. 기능은 `lifecycle`과 `reactions` 가운데 정확히 하나를 가지고(둘이면 `row-form`의 `both`), 받는 사건마다 행이 있어야 합니다(`reactions-missing`). 같은 사건의 `when` 갈래는 생애 주기 표처럼 `G`와 `not G`의 짝입니다. 엔티티에 상태 필드가 없어도 되고, 닫힘 검사와 시나리오는 상태 자리에 "(상태 없음)"을 씁니다.
- 근거(결정 169): 새 꼴의 행이 담는 값(`does`의 새 값, 내보내는 사건의 수 값)은 `since`가 있으면 탐색이 보고, `since guard`는 `when`이 있는 행에서만 씁니다(조건 없는 행이면 `since-guard`의 `any`). `since`가 없으면 구간 산술로 "타입으로 확인"하고, 확인되지 않으면 `no-basis`의 `row`입니다. 어휘의 효과에는 근거를 적지 않고(grammar 2 어휘의 효과에 `since`를 적으면 `effect-target`의 `since`), 조건 없는 행이 내보내는 효과가 타입으로 확인되지 않으면 `no-basis`의 `effect-any`입니다. `when`이 있는 행이 내보내는 효과와 6칸 행이 내보내는 효과는 지금처럼 탐색이 도달한 값에서 봅니다. `audit`의 `since` 줄은 행이 담는 값마다 근거를 적습니다.
- 예시와 시나리오의 꼴(17.2의 "먼저 정할 것"): `trace`의 사건은 `Insert(m1, coin: 1000)`처럼 대상 다음에 값을 이름과 함께 적습니다. 새 꼴의 표를 가진 기능에서만 받고, 값은 그 타입에 들어야 하며 표가 읽는 값은 빠뜨릴 수 없습니다(`example-trace`의 `value`. 6칸 행의 기능에서는 `old-table`). 행별 시나리오는 `m1: Collecting → Idle, credit 1000 → 0, emits ChangeGiven(m1, amount: 500), Vended(m1)  (lifecycle #2)`처럼 바뀐 필드의 이전 값과 이후 값, 내보낸 사건의 값을 적습니다. `--json`의 `trace`는 값이 있는 걸음을 `["Insert", "m1", {"coin": 1000}]`처럼 셋째 자리에 적습니다.
- `test --impl`과 `monitor`: 표가 받는 사건의 값을 읽는 기능은 사건의 값을 싣는 구현 접점과 로그(1단계의 마)가 들어오기 전이라 새 코드 `values-not-yet`으로 받지 않습니다(종료 코드 2).
- `questions`(결정 170): `as`가 붙은 식의 자리를 "단위를 바꿔 붙인 식" 목록으로 늘 보입니다. 변이는 지금처럼 정의와 문장의 `as`에서만 만들고, 표의 행과 효과의 `as`는 "(변이를 만들지 않음)"으로 보입니다. 새 꼴의 행에서는 내보내는 사건 하나를 빼는 변이를 만들고, `does`의 변이는 만들지 않습니다.
- 진단: 새 코드 `row-form`, `row-update`, `row-emit`은 `docs/guide-ai.md` §8의 기능 파일 형식 행에, `row-name`은 이름의 행에, `reactions-missing`은 빈칸의 행에, `values-not-yet`은 지원하지 않는 구문의 행에 묶었습니다(§8 표를 다시 만듦. 386줄 그대로). 새 조각(`example-trace`의 `old-table`·`value`, `effect-target`의 `since`, `since-guard`의 `any`, `no-basis`의 `row`·`effect-any`, `expr-kind`의 `value`)은 기존 코드의 조각입니다. `audit --json`의 입력마다 새 꼴의 기능이면 `read`(표가 그 값을 읽는가) 키를 더했고, 형식의 판은 올리지 않았습니다.
- 시험: `tests/test_c37_tables.py`(37개)와 적합성 사례 `c37-table-` 열넷. 단위 시험은 옛 꼴을 지키는 둘을 빼고 35개가, 새 사례 열넷은 모두 고치기 전의 커밋(`a4d00f9`)에서 실패했습니다. 결정 169로 기존 시험 둘(`test_c37_expr.py`의 `test_since_guard_needs_a_when`, `test_c37_vocab_world.py`의 `test_effects_of_events_the_exploration_never_raised_are_not_claimed`)을 고쳤습니다. 기대 출력이 바뀐 기존 사례 셋은 `c37-json-basis`(정의의 `since guard`가 쓸 수 없는 자리라는 글이 결정 169의 자리를 알림), `c37-json-vocab-forms`(6칸 행의 기능에서 값을 싣는 `trace`의 글이 이 단위가 정한 꼴을 알리고 `params`에 `reason`이 더해짐), `c37-questions-as`(결정 170의 목록 한 줄)입니다.
- 문서: 소유자의 답 셋을 `docs/decisions.md`의 결정 168~170으로 적고, 그 문서 지도와 제안 문서 머리의 결정 범위를 95~170으로 고쳤습니다. 제안 문서는 8절, 11절, 13절의 표와 부록의 조건 없는 행을 `any`로(결정 168), 10절의 근거 규칙을 "담는 자리마다 먼저 타입으로 확인하고, 확인되지 않은 자리에만 `since`를 요구한다"로 시작하게 하고 효과의 근거를 적었습니다(결정 169). 8절 "핵심 꼴로 펼치기"의 끝 문단이 "1단계의 첫 PR이 정한다"고 적어 17.2와 어긋나던 것을 고쳐 이 단위가 정한 `trace`와 시나리오의 꼴을 적고, 8절 "이전 값"의 시나리오 예를 실제 출력으로 바꿨습니다. `tests/README.md`에 이 단위의 절(사례 표와 고치기 전의 결과)을 더했습니다.
- 정하지 않은 것: `as` 변이를 승인의 판별 질문 수에 넣을지(결정 170의 2), 담는 자리에서 step과 `one of`의 소속, 다른 열거 사이의 `equals`, 수의 `is one of`, 효과의 대상과 대상 자신의 필드에 주는 효과, 이름 붙은 열거 타입의 생애 주기 필드, 효과의 대상 꼴, `does`의 변이, `does`가 수 필드만 갱신하는 것은 PR의 남은 질문에 적었습니다. grammar 2 파일의 6칸 행과 `always`를 오류로 올리는 것은 사의 몫입니다.

평가 반복 1바퀴(`docs/reviews/2026-12-06-review-loop-1.md`)의 발견 9의 실험(새 꼴 어휘 `shop.goethe`의 효과와 6칸 행의 `till.goethe`)을 `a4d00f9`와 이 PR의 머리에서 다시 돌렸습니다.

- 닫힘: 발견 9의 뒷부분(효과에 `since guard`를 쓰면 `always` 행에서 `since-guard` 오류)은 이제 효과에 근거를 적지 않는 꼴이라 `effect-target`의 `since`입니다(결정 169). 설계 변경 4와 5는 결정 168, 169로 닫혔습니다. 평가 반복 2바퀴(`docs/reviews/2026-12-06-review-loop-2.md`)의 설계 변경 2-3은 결정 170의 1과 3으로 목록이 들어왔고, 2의 넓힘은 열려 있습니다.
- 열림: 발견 9의 앞부분(효과의 양이 근거 없이 탐색으로만 확인됨)은 새 꼴의 행에서는 `when`이 있는 행이면 내보내는 행의 `when` 아래에서 탐색이 보는 것이 결정 169의 꼴이고, 조건 없는 행이면 타입으로 확인합니다. 6칸 행이 내보내는 효과는 결정 169의 4대로 지금처럼 탐색만 보며, 사가 6칸 행을 오류로 올리면 남지 않습니다. 그 밖의 열린 발견은 그대로입니다.

## 모듈: goethe-playground (끝자리)

`site/`를 다시 찍었습니다(goethe-lang의 C-37 라. 검사기 패키지의 열다섯 모듈이 바뀌고 `table.py`가 더해졌으며 `docs/guide-ai.md`의 §8 표가 바뀌어 엔진 사본, `engine/manifest.json`, `engine/brief.json`, `guide-ai.html`, 판권의 검사기 패키지 해시가 바뀜). 기존 예시의 출력은 바뀌지 않았습니다.
