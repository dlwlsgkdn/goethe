# 변경 기록: goethe-lang

버전 규칙과 작업 주기는 저장소 최상위의 [`CONVENTIONS.md`](../CONVENTIONS.md)에 있습니다. 최신 버전이 위에 옵니다.

## 0.4.0 (2026-12-24)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 가운데 자리입니다.

### C-54 바: goethe 2 2단계의 바. 전환 (PR #210)

goethe 2 2단계의 마지막 단위 바(제안 문서 `docs/proposals/goethe-2-core-grammar.md` 17.3의 바. 전환)입니다. 2단계의 옛 꼴 셋이 오류가 되었고, 저장소의 새 꼴(`grammar: 2`) 진술을 옮겼습니다. 앞 단위들이 미룬 출력도 함께 넣었습니다(결정 317). 옛 꼴 셋을 쓴 진술은 이 버전에서 읽지 못합니다.

#### 오류가 된 옛 꼴

- **맨 부름**(결정 260의 2): 결과 타입이 `yes or no`인 정의, 함수, 결정표의 부름을 조건으로 쓸 때는 `<부름> equals yes`나 `<부름> equals no`로 적습니다. `when fits(…)`, `not fits(…)`처럼 부름만 적으면 `expr-kind`입니다. 정의의 본문, 함수의 `gives` 값, 결정표의 `result` 칸에서도 같습니다. 부름끼리의 견주기(결정 275)와 결정표 머리의 부름 열(결정 302)은 그대로 받습니다.
- **값의 이름**(결정 261): 기능이 `received`에 적은 사건의 값의 이름이 표의 행에서 문법이 낱말로 읽는 것(`by`, `of`, `in`, `to` 따위)이면 `event-value`입니다. 어휘의 그 사건 줄에서 알립니다.
- **`policy` 절**: `none`만 적어도 `policy-unsupported`입니다. 기능의 절은 `examples`를 뺀 일곱입니다.
- 조건이 아닌 값을 조건의 자리에 쓴 오류(`expr-kind`)의 글이 `either … or`도 알려 줍니다(PR #205의 남은 질문 10).

#### 옮긴 것

- `prototype/`, `tests/fixtures/`, `docs/language/examples/`, `docs/proposals/goethe-2-examples/`의 새 꼴 진술에서 `policy` 절을 지우고 맨 부름에 `equals yes`나 `equals no`를 붙였습니다. 받는 사건 다섯의 값의 이름 `by`는 `customer`로 바꿨습니다(좌석 시험 자료의 `Book`과 `Cancel`, 극장 예시의 `Hold`, `Confirm`, `Release`. 결정 128의 절차로 소유자가 PR의 표를 확인합니다). 표지 없는 옛 꼴의 연구 자료는 옮기지 않았습니다.
- 옮긴 진술마다 옮기기 전과 뒤의 의미 `diff`, `check`와 `test`의 결과, 질문 수를 견준 것은 PR 본문에 있습니다. 진술의 글이 바뀌어 승인 기록 셋(`prototype/place_order.approval`, `tests/fixtures/c20_approved.approval`, `docs/language/examples/ch13/share_basket.approval`)이 낡았습니다. 기록은 고치지 않았고, 소유자가 돌릴 명령도 PR 본문에 있습니다.
- 이전 도구(`tools/migrate_stage1.py`)가 옛 꼴을 옮길 때 예·아니오를 내는 정의의 맨 부름에 `equals yes`나 `equals no`를 붙이고 `policy` 절을 지웁니다. 절 안의 주석은 남깁니다.

#### 앞 단위들이 미룬 것(결정 317)

- `questions`가 갈래 둘인 구문 짝(`G`와 그 부정)에서도 경계를 한 자리 옮긴 변이를 만듭니다. 그런 칸이 있는 기능은 질문이 늘 수 있습니다.
- 기능의 `audit`이 셋을 더 적습니다. `impossible` 행이 근거로 든 문장의 글, 표의 조건에 적은 경계의 양쪽 값에 탐색이 닿았는지(`경계`), 리터럴과 견준 비교만으로 된 갈래가 선언된 전체에서도 저마다 하나에 맞는다는 것입니다. `--json`에서는 `reliance.impossible`, `reliance.edges`, `reliance.branches[].whole`입니다. 셋 다 보고이고 판정은 바꾸지 않습니다. 선언된 전체를 볼 때 생애 주기의 상태는 그 행들이 선 칸의 상태만 넣습니다. 전에는 그 칸에 올 수 없는 상태나, 짝인 `impossible` 행이 맡은 칸의 값을 빈틈이나 겹침의 예로 들 수 있었습니다.
- 기능의 `diff`가 부른 함수나 결정표 파일의 내용이 바뀐 것을 `called-changed`로 적습니다. 종료 코드는 그대로입니다. 그 파일의 승인 줄만 바뀐 것은 기능의 승인과 상관없어 적지 않으며, 함수와 결정표의 `diff`도 이제 적지 않습니다.
- 손으로 쓴 횟수의 `is one of`에도 포화의 주의를 냅니다. 멈춘 수가 목록과 맞거나 어긋나 거짓 통과가 날 수 있는 꼴만입니다.

#### 문서와 시험

- 소유자가 2026-12-23에 답한 것과 이 단위의 지시를 결정 312~317에 적었습니다. `docs/guide-ai.md`, 제안 문서, 언어 안내서, `README.md`, `docs/cheatsheet.md`의 경로의 글 한 칸, `docs/guide-human.md` 5장이 `place_order.goethe`에서 옮긴 행 하나를 고쳤습니다.
- 새 시험 `tests/test_c54_switch.py`, 새 적합성 사례 `c54-switch-*`, 고정 자료 `tests/fixtures/c54/switch/`를 더했습니다. 기대 출력이 바뀐 기존 사례와 그 이유는 PR 본문의 표에 있습니다. `prototype/demo_output.txt`의 9단계는 승인이 낡아 `오류` 한 줄이 늘었습니다.

### 묶음 전체

작업 문서의 상태 표: C-54 `완료`.

보증의 약화는 없습니다.

## 0.3.9 (2026-12-23)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### C-54 마: goethe 2 2단계의 마. 판별 질문과 도구 (PR #208)

goethe 2 2단계의 다섯째 단위 마(제안 문서 `docs/proposals/goethe-2-core-grammar.md` 17.3의 마. 판별 질문과 도구)입니다. 함수 파일(`function`)과 결정표 파일(`decision`)이 `monitor` 말고는 기능과 같은 명령을 받고, 명령 `expand`(펼친 꼴)와 `fmt`(식의 표준형)가 생겼습니다. 통과하던 기존 진술의 판정은 바꾸지 않았습니다(결정 273). 문법이나 의미를 골라야 하는 곳은 고르지 않고 가장 좁은 꼴로 두어 PR의 남은 질문에 권고와 함께 적었습니다.

#### 판별 질문(`questions`)

- 함수의 갈래, 결정표의 칸, 갈래가 셋 이상이거나 구문 짝이 아닌 생애 주기 칸과 `reactions`의 사건에서 경계(`at least`와 `more than`, `at most`와 `less than`, `between`의 두 끝)를 한 자리 옮긴 변이를 만듭니다. 비교 하나만 바꾼 갈래는 늘 빈틈이나 겹침이 되어 물을 것이 남지 않으므로 이웃한 갈래를 함께 옮깁니다. 이웃이 저마다 적은 같은 경계는 한 번만 묻고, 함수와 결정표에서는 예·아니오인 값에 적은 비교의 경계도 묻습니다. PR #202가 넘긴 "세 갈래 이상의 칸에서 경계 질문이 나오지 않는 것"이 이것입니다. 구문 짝 두 갈래의 기능 표에는 기존 출력이 바뀌므로 넣지 않았습니다.
- 함수와 결정표에서는 양쪽 값이 범위에 다 있지는 않은 경계를 따로 적고, 그 가운데 질문을 만들지 못한 것을 가립니다(16.3의 발견 19의 경계 쪽. 오류가 아니라 보고).
- 명제와 `expect`에 쓴 `either … or`를 `and`로 바꾼 변이를 더했습니다(PR #205의 넘길 것 7).
- 함수와 결정표의 `examples` 절을 받습니다. `E1  call: Discount(subtotal: 50000, kind: Rate)`와 `expect: result equals 5000`, 또는 `expect: refused <사유>`입니다(PR #196의 남은 질문 7).

#### 구현 대조와 `diff`

- `test --impl`은 진술과 이름이 같은 Python 함수를 범위가 연 입력(`requires`가 성립하는 것)과 예시의 입력마다 불러 값과 거절을 견주고, 거꾸로 한 번 더 불러 같은 입력에 같은 결과인지 봅니다. 거절은 `refuses`의 사유와 이름이 같은 예외입니다. 어댑터는 받지 않습니다.
- 함수와 결정표의 `diff`는 이전 범위가 연 입력마다 결과를 견줍니다. 새 코드는 `signature-changed`, `inputs-removed`(약화), `inputs-added`(강화), `called-changed`(부른 단위의 파일), `rules-changed`입니다. 예시를 지운 것도 약화입니다(기능의 규칙 그대로).
- 기능의 `diff`가 조건 행과 짝인 `impossible` 행(결정 263)이 생기거나 없어지거나 근거가 바뀐 것을 적습니다. 예전에는 그 칸을 견주지 않아 동치라고 했습니다(PR #202의 넘길 것 6, PR #203이 넘긴 `ending`).

#### `since`와 `audit`

- 함수와 결정표의 값이 바로 부르는 단위의 명제를 `since <단위>.<명제>`로 인용하는 것을 받습니다(결정 111, 280, PR #196의 남은 질문 8). 인용한 명제가 성립하는 모든 값에서 담기면 "인용한 명제로 확인"이고, 보이지 못하면 범위가 연 입력에서 보고 "근거 대신 탐색으로 확인"으로 적습니다. 인용한 명제가 이 단위가 넘기는 인자에서 거짓이면 새 오류 `cited-false`입니다(16.3의 발견 18). 이 인용을 쓴 단위를 부르는 파일의 `check`도 그 근거를 제 범위에서 함께 봅니다(`callee-basis`).
- 함수와 결정표의 `audit`은 거절 갈래로 가는 입력의 수, 인용한 명제가 확인된 입력과 이 단위가 넘기는 인자의 차이, 경계의 양쪽 값, 부른 단위와 그 단위가 기대는 것을 적습니다. 함수와 결정표의 증거는 장부에 적지 않으므로 `check`를 그 자리에서 다시 돌리고, 승인은 머리의 줄만 봅니다.
- 조건이 모두 필드나 받은 값, 입력 하나를 리터럴과 견준 비교인 갈래의 겹침과 빈틈을 선언된 전체에서도 보아 `audit`에 적습니다. 판정은 바꾸지 않고, 기능에서는 발견이 있을 때만 한 줄이 더해집니다(평가 반복 15바퀴의 자료).

#### `expand`, `fmt`, 주의

- `expand <파일>`은 검사기가 판정하는 펼친 꼴(조건, 갱신 묶음, 내보냄 목록, 다음 상태. 함수와 결정표는 조건과 결과의 쌍)을 보입니다(결정 106의 4). 내보낸 사건은 행에 적은 차례이고, `impossible` 행에는 근거로 든 문장의 글을 적습니다.
- `fmt <파일>`은 식을 표준형으로 바꿔 쓴 글을 표준 출력에 찍습니다(결정 311, 발견 23의 나머지). 이중 부정, 겹친 `either`, `is one of`로 쓸 수 있는 `either`(횟수를 읽는 비교는 빼고), 남는 괄호, 인자의 차례를 고치고, 표의 반대 행 `not (G)`와 구문 짝은 그대로 둡니다. 파일을 고치지 않고, `examples`와 `approved:` 줄, 생애 주기 표의 `does`·`emits` 칸, 어휘와 범위 파일은 다루지 않습니다.
- 멈춘 횟수와 필드를 한쪽에서 더하거나 뺀 불변식(`count of … + order.paid …`)에도 포화의 주의(`count-over-cap`)를 냅니다(PR #205의 넘길 것 6).
- 함수의 갈래에서 부름의 인자에 정수의 `is one of`가 들면 선택의 오류의 글을 만들다 `check`가 멈추던 것을 고쳤습니다.

#### 문서와 시험

- 결정 311(`either`와 `not`의 표준형은 마의 포매터가 바꿔 쓴다. 사용자가 직접 정했다)을 더하고, 그것이 대체한 결정 307의 3에 표시했습니다.
- `docs/guide-ai.md`의 §4, §5, §7, §8의 표, §10, 제안 문서의 머리, 6·8·10절, 16.3, 17.3의 마, 17.7과 부록의 덧붙임, 언어 안내서의 부록 다와 라, `README.md`를 고쳤습니다. `guide-ai.md`의 줄 수는 그대로입니다.
- 새 시험 `tests/test_c54_tools.py`와 `tests/test_c54_format.py`, 적합성 사례 52개, 고정 자료 `tests/fixtures/c54/tools/`를 더했습니다. 기대 출력이 바뀐 기존 사례는 함수와 결정표에 `questions`를 쓰면 오류임을 고정한 `c54-other-command`와 `c54-decision-other-command` 둘이고, 아직 받지 않는 `monitor`로 명령을 바꿨습니다. 같은 까닭으로 고친 기존 시험은 `test_c54_function.py`, `test_c54_decision.py`와, 문서의 글을 보는 `test_c57_review_fixes.py`, `test_c58_review_fixes.py`, `test_c59_review_fixes.py`입니다.

### 묶음 전체

보증의 약화는 없습니다.

## 0.3.8 (2026-12-22)

변경 조각 2개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### C-54 라: goethe 2 2단계의 라. 식과 조건 (PR #205)

goethe 2 2단계의 넷째 단위 라(제안 문서 `docs/proposals/goethe-2-core-grammar.md` 17.3의 라. 식과 조건)입니다. 통과하던 기존 진술의 판정과 글은 바꾸지 않았습니다(결정 273). 바뀐 것은 지금 오류인 꼴을 받게 한 것(`either … or`, 결정 260의 1, 결정 262, 5-3의 (가))과, 그 오류를 고정한 사례와 시험입니다. 문법이나 의미를 골라야 하는 곳은 고르지 않고 가장 좁은 꼴로 두어 PR의 남은 질문에 권고와 함께 적었습니다. 위에서 넘겨받은 199-5, 13-2의 (가), 14-1의 (가)는 넣지 않았습니다.

#### `either … or`와 괄호 규칙

조건 하나의 자리(문장 전체, `for every`와 `for some`의 본문, 괄호 안, 표의 `when` 칸, 함수의 `when` 갈래, 결정표의 머리, 정의의 본문)에서 `either <묶음> or <묶음>`을 받습니다(10절, 부록의 `cond`). 두 항은 묶음(괄호로 묶은 조건, `not`, 부름)이고 정확히 둘입니다. 셋은 `either (A) or (either (B) or (C))`처럼 겹쳐 씁니다. 평가는 `and`처럼 앞쪽이 참이면 뒤쪽을 보지 않습니다. 괄호의 오류는 `expr-syntax`의 새 부분 셋입니다. 두 항이 묶음이 아니면 `either-atom`("괄호가 필요함. either … or 의 두 항은 괄호로 묶은 조건, not, 부름임"), 셋을 잇거나 다른 조건과 `and`로 잇거나 `not`, `whenever`, `exactly when`의 항으로 괄호 없이 쓰면 `either-mix`, 항 자리(`a equals either (b) or (c)`)의 `either`는 `either-form`입니다. 예전의 부분 `not-yet`("either … or 는 아직 받지 않는 꼴임")은 지웠습니다. `either` 없는 `or`는 지금처럼 "해석되지 않은 부분이 남음"이고, 이름으로 쓴 `either`(묶은 변수, `either(x: …)` 호출)와 1단계 꼴은 그대로이고, 이름이 `either`인 묶은 변수나 매개변수가 있어도 `either <묶음> or <묶음>`은 `either … or`입니다.

#### 예·아니오를 내는 부름의 `equals yes`, `equals no`(결정 260의 1, 3)

결과 타입이 `yes or no`인 정의, 함수, 결정표의 부름에 `equals yes`, `equals no`를 붙인 조건을 받습니다. 가장 좁게 부름 그 자체가 왼쪽일 때만입니다. 결정표에서 부름을 머리에 둔 열의 칸에 `equals yes`, `equals no`를 적는 꼴도 이로써 통과하고, 칸에 `yes`, `no`만 적는 꼴은 지금처럼 `decision-form`입니다(글은 `equals yes` 칸을 안내하게 고침). 쪽을 바꾼 꼴(`yes equals <부름>`)과 `<부름> is not yes`, `<부름> is not no`는 지금처럼 오류이고, 글은 `expr-kind`의 새 부분 `yesno-call`("예·아니오를 내는 부름은 '<부름> equals yes' 나 '<부름> equals no' 로만 견줍니다(결정 260)")입니다. 예·아니오 값끼리의 견주기와 예·아니오의 상수는 지금처럼 결정 161의 글과 `condition`입니다. 부름끼리의 견주기(결정 275)와 맨 부름(바까지)은 그대로입니다.

#### 엔티티 타입의 필드를 거치는 경로(결정 262)

읽는 자리(표의 칸, 문장, 효과의 값)에서 다른 엔티티를 가리키는 필드 뒤의 `.필드` 한 겹(`booking.room.taken`)을 그 인스턴스의 필드로 읽습니다. 가리키는 인스턴스가 범위에 없으면(목록의 항목의 참조) `unknown-instance`입니다. 가장 좁게 두 겹(`booking.room.wing.open`), 갱신의 대상(효과의 대상과 그 안의 조회의 열쇠), 어휘의 정의의 본문(정의는 인자로 받은 개체의 필드만 읽음, 결정 103)은 지금처럼 평가의 `unknown-field`(꼴 `path`)이고, `examples`의 `expect`는 지금처럼 읽을 때의 `example-expect`입니다. 다른 `unknown-field`도 판정은 그대로이고, 글은 둘이 바뀝니다. 두 겹은 이제 둘째 겹을 짚고(`booking.room.wing`의 값에 `.open`을 붙이지 못함. 고치기 전에는 첫 겹 `wing`을 짚음), 참조 필드 뒤의 없는 필드(`booking.room.zzz`)는 꼴 `path`의 안내 없이 "알 수 없는 필드: zzz"입니다(가리키는 엔티티에서 찾으므로).

#### `count of`의 단위(5-3의 (가))

`count of`는 `+`, `-`, 견주기(`between … inclusive` 포함)에서 리터럴처럼 상대의 단위를 받습니다(위 약화). 담는 자리, `times`, `divided by`, `remainder of`, `larger of`, `smaller of`, `sum of`에서는 지금처럼 단위 없는 수입니다.

#### 문서와 시험

- `docs/guide-ai.md`의 §5(조건식의 문법의 `either`와 경로, 괄호 규칙과 경로의 문단, 단위의 표의 `count of`, `or`와 `either`의 줄과 `either`와 `not`의 표준형)와 §10(뒤 단계의 구문에서 `either … or`를 뺌)을 고쳤습니다. 표준형(발견 23의 나머지)은 글로만 적었습니다. 줄 수와 굵은 글, 느슨한 목록은 그대로입니다.
- 제안 문서의 17.3의 라의 덧붙임과 부록의 덧붙임(경로, 결정표의 머리, 리터럴의 단위, 예·아니오 값)을 고쳤습니다. 머리의 상태 줄은 고치지 않았습니다.
- 새 시험 `tests/test_c54_expr.py`(40개)와 적합성 사례 8개(`c54-expr-*`), 고정 자료 `tests/fixtures/c54/expr/`를 더했습니다. 기대 출력이 바뀐 기존 사례는 둘입니다. `c40-expr-either`는 괄호로 묶은 줄을 받고 묶지 않은 줄의 글이 바뀌며(종료 코드 2 그대로), `c49-json-field-path`는 한 겹이라 통과합니다(종료 코드 2에서 0). 기존 시험은 `test_c40_review_fixes.py`, `test_c49_review_fixes.py`, `test_c54_decision.py`, `test_c56_review_fixes.py`, `test_c37_expr.py`의 그 자리를 고쳤습니다(`tests/README.md`의 그 절).

### C-59: 평가 반복 15바퀴의 반영(오류 둘, 15-1·203-1과 PR #205의 남은 질문의 답, 5-3의 결정 기록, 앞 PR이 넘긴 것, 예제 넷) (PR #206)

평가 반복 15바퀴(`main`의 `09fc604`를 프로젝트 세션이 평가)의 오류 둘과, 소유자가 2026-12-22에 직접 정한 답(15-1의 (가), 203-1의 (가), PR #205의 남은 질문 1~9, 5-3의 결정 기록, 예제 넷의 값), 앞 PR이 넘긴 것(PR #205의 남은 질문 12와 넘길 것 1, 8, PR #203이 넘긴 글과 도구)을 넣었습니다(결정 300~310. 300~309는 소유자가 직접 정했고, 310은 PR #205의 남은 질문 12와 넘길 것 1을 C-59의 지시가 PR #205의 권고대로 넣게 한 것. 넘길 것 8과 PR #203이 넘긴 것은 지시대로 고친 것이라 결정을 두지 않음). C-54 라의 PR #205가 병합된 `main`의 `dddb8ac` 위에서 했고, 발견은 모두 먼저 그 사본에서 다시 냈습니다(모두 그대로 났음). 문법과 의미는 지시와 다르게 정하지 않았습니다. 처리는 짧은 기록 `docs/reviews/2026-12-22-review-loop-15.md`에 있습니다.

#### 통과하던 글의 종료 코드가 바뀌는 것

- 결정 301(203-1의 (가)): 2단계 꼴의 기능에서 `lifecycle` 표나 `reactions` 표에 머리 행이 없거나 머리 행이 행 뒤에 있으면 0이나 1에서 2입니다(읽을 때의 오류 `row-form`, 부분 `head-missing`, `head-after`). 저장소에서 판정이 바뀐 파일은 없습니다.

실패하던 글이 통과하는 것은 다섯 갈래입니다. 결정 300(15-1의 (가))으로 기능 표의 `when` 칸과 함수의 `when` 갈래의 `between A and B inclusive`(2에서 0. 빈칸이나 겹침이 드러나면 1), 결정 302로 예·아니오를 내는 부름을 머리에 둔 결정표의 열의 칸 `yes`, `no`, 결정 303으로 결과가 `yes or no`인 함수의 값과 결정표의 `result` 칸의 `yes`, `no`, 결정 304로 결정표의 머리줄의 `refuses <사유>`와 칸의 `refused <사유>`(사유가 어긋나면 `decision-refuses`로 1), 결정 305로 `expect`의 참조 필드를 한 겹 거치는 경로, 결정 306으로 정의의 엔티티 매개변수에 그대로 넘긴 참조 필드(예전에는 탐색에서 "알 수 없는 필드"로 2)입니다.

고치기 전과 뒤의 검사기로 `check` 1694가지를 견주었습니다. 저장소 전체(`site/`, 적합성 사례의 폴더, 새 예제와 `tests/fixtures/c59/`는 뺌)에서 첫 줄이 `feature`, `function`, `decision`인 파일을 같은 폴더의 범위마다 짝지은 1558가지와, 범위가 없는 폴더의 파일을 범위 없이 돌린 136가지입니다. 종료 코드가 바뀐 것은 둘(`tests/fixtures/c54/decision/show_between.goethe`와 `grid.world`는 2에서 1, `tests/fixtures/c54/expr/path_expect.goethe`는 2에서 0)이고, 글만 바뀐 것은 열넷입니다. 표는 PR 본문에 있습니다.

#### 검사기

- 오류 1: `audit`의 겹침·빈틈 줄이 받은 사건의 값을 읽는 갈래(그 묶음의 칸이 받는 사건의 값)의 근거를 "탐색으로(도달한 값과 Set.n 의 열거한 값에서 정확히 한 갈래가 성립)"으로 적습니다. 범위에 `values` 줄이 없는 열거와 예·아니오는 "선언된 전체"입니다. 예전에는 "도달한 값에서"만 적었습니다. 판정과 `--json`의 키는 그대로입니다.
- 오류 2: 갈래의 오류(`guard`)의 글이 칸을 머리에 적고(`Draft × Submit: 조건이 정확히 하나만 성립해야 하는데 0개가 성립합니다`. `reactions` 표는 표의 이름을 써 `reactions × Set: …`), 둘 이상 성립하면 겹친 행을 끝에 적습니다(`… 2개가 성립합니다 (#1, #2)`). 포화의 알림이 붙는 글도 같습니다. 판정, 종료 코드, `--json`의 `params`는 그대로입니다.
- 결정 300: `syntax.py`의 `check_place`가 자리마다 받는 구문을 받습니다. 기능 표의 `when` 칸과 함수의 `when` 갈래는 `between`을 받고, `whenever`, `exactly when`은 그대로 `construct-place`입니다. `construct-place`의 공통 글이 "…결정표의 칸, 새 꼴의 표의 when 칸, 함수의 when 갈래의 조건은 between A and B inclusive 만 받습니다"입니다. 칸이나 갈래 안의 `where`는 그대로 오류이고, 함수의 `when` 갈래의 `between`도 결정표의 칸처럼 `since guard`를 볼 입력의 구간을 좁힙니다(상한을 넘을 때의 글이 그 자리를 적음). `reactions` 표의 `when` 칸의 `construct-place`가 그 칸을 "lifecycle #n"이라 적던 것도 "reactions #n"으로 고쳤습니다.
- 결정 301: 머리 행이 없으면 "reactions: 표에 머리 행이 없습니다. 행 1 보다 먼저 머리 행 '| # | on | when | does | emits |' 을(를) 적습니다. …", 행 뒤에 있으면 "머리 행 '…' 이(가) 행 1 뒤에 있습니다. …"입니다. 옛 꼴을 1단계로 옮기는 도구(`tools/migrate_stage1.py`)는 머리 행이 없으면 새 꼴의 머리 행을 더하고, 행 뒤에 있으면 첫 행 앞으로 옮깁니다(주의로 알림).
- 결정 302: 결정표의 `decision-form`의 부분 `call-cell`을 없앴습니다.
- 결정 303: `expr-kind`의 부분 `fn-yesno`와 `dc-yesno`를 없앴습니다. 값에 `yes`, `no`를 적은 함수의 부름도 부르는 쪽에서 조건의 값으로 읽습니다.
- 결정 304: 새 진단 `decision-refuses`(종료 코드 1, 부분 `undeclared`, `unused`)를 더했습니다. 칸의 `refused`에 사유가 없으면 `decision-form`의 부분 `refused`이고, 머리줄의 꼴의 글은 `[, refuses <사유>]`를 적습니다. 거절할 수 있는 결정표를 `since guard` 없이 부르면 `function-call`의 글이 "거절할 수 있는 결정표 Split 을(를) 부릅니다. 부르는 쪽은 since 로 거절 칸에 닿지 않음을 보여야 합니다"입니다. 거절하는 결정표의 명제는 거절한 입력을 빼고 보며, 거짓이면 "확인한 것은 값을 내는 열거한 입력입니다"로 적습니다. 거절이 있는 함수의 `function-choice`(꼴 `refuses`)의 끝은 "거절은 결정표의 result 칸에 'refused <사유>' 로 적고 결정표의 머리줄에 refuses <사유> 를 적습니다"입니다(예전에는 거절을 함수에 두라는 결정 292의 안내).
- 결정 305: `expect`의 한 겹 경로의 필드가 가리키는 엔티티에 없으면 `example-expect`의 부분 `ref-field`("b1.room 은(는) Room 의 인스턴스를 가리키는데 Room 에는 필드 zzz 이(가) 없습니다. …")입니다. 두 겹은 그대로 오류이고, `value-path`의 글이 ".필드는 … 붙이고, 그 필드가 참조 필드이면 한 번 더 붙입니다(결정 223, 305)"입니다.
- 결정 310과 PR #203이 넘긴 것: 뒤에 `or`가 없는 `either`의 위치 인자는 `either-form`의 글이고(판정은 그대로 `expr-syntax`), 부름의 글이 `or`를 `either {a} or {b}`로 적습니다. 기능의 효과의 나눗셈의 근거가 없으면 `no-basis`의 부분 `divisor-effect`로 사건의 값의 자리를 적습니다. `audit`의 since 줄이 열거 필드의 새 값과 사건의 열거 값 자리에 든 부름도 "부른 함수 BandOf 의 check 에 기댐"으로 적습니다(부름이 없는 그 자리는 그대로 적지 않음).
- 진단 레지스트리가 바뀌어 `guide-ai.md` §8의 생성 구간에 `decision-refuses`의 행이 더해졌습니다.

#### 시험

`tests/test_c59_review_fixes.py`와 `tests/fixtures/c59/`, 적합성 사례 `c59-` 스물다섯을 더했습니다. 기대 출력이 바뀐 기존 사례는 스물여섯입니다(갈래의 글 열, `construct-place`의 공통 글 다섯, 독립 검토의 고침으로 글이 바뀐 셋 `c54-wide-decision-not-simple`, `c54-wide-not-simple`, `c49-expect-chained`, 종료 코드가 바뀐 여섯 `c54-form-between`, `c54-decision-between-when`, `c54-expr-path-expect`, `c57-yesno-value`, `c58-decision-yesno-cell`, `c58-decision-refused-cell`, 글만 바뀐 `c54-decision-header-refuses`, `c58-choice-refuses`). 오류 2와 답에 맞춰 앞 반영의 시험 열둘을 고치고 무엇이 바뀌었는지 독스트링에 적었습니다. 목록은 `tests/README.md`의 C-59 절에 있습니다.

#### 문서와 예제

- 결정 300~310을 `docs/decisions.md`에 적고, 결정 120, 148, 262, 293에 뒤의 결정을, 결정 279에 대체됨을, 결정 290, 292, 299에 일부 대체됨을 적었으며, 결정 259는 글을 고치지 않고 오류 1의 덧붙임을 달았습니다. 문서 지도와 결정 번호의 범위를 272~310으로 고쳤습니다.
- 제안 문서(`docs/proposals/goethe-2-core-grammar.md`)의 머리의 결정 범위, 6절(예·아니오 값), 7절(결정표의 거절), 10절과 16절의 표(`between`의 자리), 12절의 "전수는 세 가지" 표의 "쓰는 곳"(받은 값을 읽는 갈래), 17.3, 부록의 문법(`decision`의 `refuses`, `drow`의 `refused`, `comparison`의 `between`)과 그 설명을 고쳤습니다.
- `docs/guide-ai.md`(4절의 결정표의 머리줄, 거절, 예·아니오 값, 값 줄, 머리 행의 자리, `expect`의 한 겹, 6절의 받은 값을 읽는 갈래와 `between`의 자리, 결정 308), `README.md`의 "지금 되지 않는 것", `docs/guide-human.md`, `docs/cheatsheet.md`(`between`의 자리, 212행의 맨 `or`와 뺄셈), 언어 안내서(2장의 인용, 5장의 받은 값의 문장과 `between`과 머리 행, 6장의 뺄셈과 `between`의 자리, 부록 A, 부록 E의 인용), `docs/design.md`의 그 문장을 고쳤습니다. 언어 안내서 6장 9절의 표는 어휘의 정의가 빼는 구문을 따로 적습니다.
- 예제 78(배터리 충전 `power/`), 79(카페 `cafe/`), 80(놀이공원 `park/`), 81(가위바위보 3판 2선승 `match/`)을 원고 그대로 넣었습니다(결정 309). 원고의 수(`ChargeBattery` 상태 86개와 전이 344개, `PriceOf` 3가지와 갈래 3개, `ServeCoffee` 상태 120개와 전이 480개, `BandOf` 8가지와 갈래 4개, `Half` 2가지, `Fare` 8가지와 행 6개, `Price` 16가지, `SellTicket` 상태 64개와 전이 1024개, `Judge` 9가지와 행 7개, `BestOfThree` 상태 32개와 전이 288개)로 통과합니다. 놀이공원의 범위의 `values Won` 줄은 함수 `Half`의 `check`만 씁니다.

### 묶음 전체

작업 문서의 상태 표: C-59 `완료`.

**약화.** 보증이 약해지는 변경입니다.

- C-54 라: `count of`를 단위가 붙은 수와 더하고 빼고 견줄 때 `as` 없이 상대의 단위를 받으므로, 횟수를 금액 같은 양과 잘못 견준 문장을 단위 검사가 잡지 않는다(평가 반복 5바퀴의 설계 변경 5-3의 (가). 담는 자리, `times`, `divided by`, `remainder of`, `larger of`, `smaller of`, `sum of`에서는 그대로 단위 없는 수)

## 0.3.7 (2026-12-21)

변경 조각 2개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### C-54 다: goethe 2 2단계의 다. 생애 주기 한 칸과 `reactions` 표의 여러 갈래 (PR #202)

goethe 2 2단계의 셋째 단위 다(제안 문서 `docs/proposals/goethe-2-core-grammar.md` 17.3의 다. 생애 주기 한 칸과 `reactions` 표의 여러 갈래)입니다. 통과하던 기존 진술의 판정과 글은 바꾸지 않았습니다(결정 273). 바뀐 것은 지금 오류인 꼴을 받게 한 것(결정 259, 263)과, 그 오류를 고정한 사례와 시험, 2행을 되돌린 번호표 예시, PR #199의 남은 질문 6대로 고친 `construct-place`의 공통 글입니다. 문법이나 의미를 골라야 하는 곳은 고르지 않고 가장 좁은 꼴로 두어 PR의 남은 질문에 권고와 함께 적었습니다.

#### 여러 갈래(결정 259)

닫힘 검사의 `guard-pair`("조건 확인 필요: … 구문만으로는 알 수 없습니다")를 지웠습니다. 한 칸(`lifecycle` 표의 상태와 사건, `reactions` 표의 사건)에 조건 행을 몇 개든 둘 수 있고, 탐색이 도달한 값마다 정확히 하나가 성립하는지만 봅니다(이미 있던 탐색의 `guard`. "조건이 정확히 하나만 성립해야 하는데 n개가 성립합니다"). `less than 3`과 `equals 3`, 세 갈래, 쪽을 바꾼 `3 equals …`과 `… is not 3`, 열거의 값을 모두 적은 갈래가 통과합니다. 범위가 작으면 겹침이나 빈틈을 놓칠 수 있습니다(결정 259의 알려진 한계, 위 약화). 진단 레지스트리에서 `guard-pair`를 지웠고, `guard`의 안내는 "같은 칸의 조건이 탐색이 도달한 값에서 겹치거나 빈다", "함께 나온 시나리오의 값에서 조건이 정확히 하나만 성립하도록 조건을 고친다"로, `overlap`의 안내는 "조건으로 나눌 때는 when 칸에 겹치지 않고 모두 덮는 조건을 쓴다", "생애 주기 표와 `reactions` 표에서 조건 행과 한 칸에 둘 수 있는 끝은 근거가 있는 `impossible since <근거>` 행 하나다"로 고쳤습니다.

#### 조건 행과 `impossible since <근거>` 행(결정 263)

조건 행들과 `impossible since <근거>` 행 하나가 같은 칸에 있으면 짝으로 받습니다. 그 `impossible` 행은 "조건 행이 하나도 성립하지 않음"을 덮습니다. 탐색에서 조건이 하나 성립하면 그 행, 하나도 성립하지 않으면 `impossible` 행에 닿아 `impossible-reached`, 둘 이상이면 `guard`입니다. 가장 좁은 꼴로, 모든 전이 행에 `when`이 있고 끝이 `impossible` 행 하나일 때만 짝으로 봅니다(새 `core.impossible_pair`를 닫힘 검사, 모델의 걸음, 탐색이 함께 씀). 조건 행이 `ignored`나 `handled by` 행, 둘 이상의 `impossible` 행과 섞인 칸과, 조건 없는 행(`any`)이 `impossible` 행과 함께 있는 칸은 지금처럼 `overlap`입니다. 짝인 칸에서 실제 횟수로 다시 걸어 `impossible` 행에 닿는 걸음에는 포화의 알림을 붙이지 않습니다(그 걸음은 실제로도 오류).

#### `audit`의 겹침·빈틈

`G`와 `not G`, 결정 199의 두 짝은 그대로 `구문으로(…)`이고, 조건 행 하나는 그대로 `탐색으로(도달한 값에서 조건이 늘 성립)`입니다. 구문 짝이 아닌 여러 갈래는 `탐색으로(도달한 값에서 정확히 한 갈래가 성립)`로 적습니다(고치기 전에는 짝이 아닌데도 `구문으로(G와 not G)`라고 적었음). `--json`의 `reliance.branches`에는 그런 갈래에만 `by: "explored"`를 더하고, 결과의 판은 올리지 않았습니다(C-52의 `unreached_cells`처럼 있을 때만 있는 키). `impossible` 행은 갈래에 들지 않습니다.

#### `construct-place`의 공통 글(PR #199의 남은 질문 6, 결정 288)

"쓸 수 있는 자리는 always 문장, within 문장의 조건, examples 의 expect 입니다"를 "…, examples 의 expect, 함수의 requires 이고, 결정표의 칸은 between A and B inclusive 만 받습니다"로 고쳤습니다(결정 120, 290). 결정표의 머리 행의 꼴(`decision-head`)의 끝도 함수의 `requires`를 적습니다. 안내의 "`when` 칸이면 `G`와 `not G`의 짝으로 쓴다."는 "`when` 칸이면 그 구문 없이 쓴 조건으로 고친다."로 고쳤습니다.

#### 예시와 문서

- 번호표(`docs/proposals/goethe-2-examples/dispenser/issue_ticket.goethe`)의 2행의 `when`을 제안 문서대로 `dispenser.upcoming equals 3`으로 되돌렸습니다. `check`의 출력은 같습니다.
- 8절의 자판기 전문 `Vend`를 `docs/proposals/goethe-2-examples/vend/`(어휘 `vend.goethe`, 기능 `sell.goethe`, 범위 `vend.world`)에 두었습니다. 8절의 글 그대로에 머리줄의 `grammar: 2`와, 바 전의 검사기가 요구하는 `policy none`만 더했습니다. 범위의 `values Coin`(100, 500, 1000)은 9절의 `audit` 예의 값이고, 새로 고른 값은 처음 값 `m1: credit 0` 하나입니다.
- 짝의 규칙을 적은 17.1의 문서를 고쳤습니다. `docs/guide-ai.md`(§5의 쓸 수 있는 자리와 `when` 칸, §6의 조건 행의 규칙, §8의 생성 구간. 줄 수와 굵은 글은 그대로), 언어 안내서 `docs/language/`의 `05-lifecycle.md`(6절, 8절, 12절, 요약. 8절의 두 상자의 `검사:` 줄), `06-conditions.md`(9절), `14-mistakes.md`(`조건 확인 필요` 행), `appendix-a-grammar.md`(4절), `README.md`(5장의 줄), `02-vocabulary.md`(`construct-place`를 인용한 `검사:` 줄), `docs/cheatsheet.md`(`in`·`on`·`when` 행과 `any` 상자의 `검사:` 줄)입니다. 상자, `검사:` 문단, 표의 칸의 수는 그대로입니다.
- 제안 문서의 8절의 "1단계의 검사기는" 서술 셋과 17.3의 다의 덧붙임을 고쳤습니다. 머리의 상태 줄은 고치지 않았습니다. `goethe-2-examples/README.md`의 번호표 문단을 고치고 2단계의 여러 갈래 절을 더했습니다.
- 새 시험 `tests/test_c54_cells.py`(19개)와 적합성 사례 23개(`c54-cell-*`, `c54-event-*`, `c54-example-vend`), 고정 자료 `tests/fixtures/c54/cells/`를 더했습니다. 기대 출력이 바뀐 기존 사례는 열다섯이고 종료 코드는 모두 그대로입니다(`tests/README.md`의 그 절). 기존 시험은 `test_c37_tables.py`, `test_c44_review_fixes.py`, `test_c50_review_fixes.py`, `test_c51_review_answers.py`의 그 자리와 `test_c37_switch.py`의 주석, `test_c05_constructs.py`의 머리글을 고쳤습니다.

### C-58: 평가 반복 14바퀴의 반영(오류 넷, 14-1·14-2와 PR #200·#202의 남은 질문의 답, 앞 PR이 넘긴 것, 예제 셋) (PR #203)

평가 반복 14바퀴(`main`의 `94fdcc8`를 프로젝트 세션이 평가)의 오류 넷과, 소유자가 2026-12-21에 직접 정한 답(14-1의 (다)(마), 14-2의 (가), PR #200의 남은 질문 2와 7의 (가), PR #202의 남은 질문 8과 2의 이대로, 예제 셋의 값), 앞 PR이 넘긴 것(PR #200의 남은 질문 3과 4, PR #201의 selftest의 기다림, PR #202의 글)을 넣었습니다(결정 292~299. 292~297은 소유자가 직접 정했고, 298과 299는 C-58의 지시가 권고대로 넣게 함). C-54 다의 PR #202가 병합된 `main`의 `edb9af2` 위에서 했고, 발견은 모두 먼저 그 사본에서 다시 냈습니다(모두 그대로 났음). 문법과 의미는 지시와 다르게 정하지 않았습니다. 처리는 짧은 기록 `docs/reviews/2026-12-21-review-loop-14.md`에 있습니다.

#### 통과하던 글의 종료 코드가 바뀌는 것

- 결정 293(14-2의 (가)): 2단계 꼴의 기능에서 `lifecycle` 표의 머리 행이 `| # | in | on | when | next | does | emits |`와, `reactions` 표의 머리 행이 `| # | on | when | does | emits |`와 열 이름이나 차례가 다르면 0이나 1에서 2입니다(읽을 때의 오류 `row-form`). 저장소에서 판정이 바뀐 파일은 없습니다(머리 행이 다른 것은 예전에도 6칸 행으로 2였던 시험 자료 `tests/fixtures/c44/per_line/pick6.goethe` 하나이고, 그 앞에 머리 행의 `row-form`이 하나 더 붙음).

실패하던 글이 통과하는 것은 둘입니다. 결정 294(200-2의 (가))로 기능에서 `requires`가 있는 함수를 `since guard, I1` 아래에서 부른 것은 1에서 0, 결정 295(200-7의 (가))로 함수의 갈래 조건의 비교의 왼쪽에 리터럴이나 열거·예·아니오 값을 둔 것(`when 0 equals n`)은, 그것을 빼고 센 살피는 식이 하나이고 갈래가 다섯 이하이면 2에서 0입니다.

고치기 전과 뒤의 검사기로 저장소의 함수, 결정표, 기능을 같은 폴더의 범위와 짝지은 `check` 1663가지(새 예제와 `tests/fixtures/c58/`는 뺌)를 견주었습니다. 종료 코드가 바뀐 것은 없고, 글이 바뀐 것은 `tests/fixtures/c54/decision/refuses.goethe`(범위 둘. 14-1의 안내)뿐입니다. 표는 PR 본문에 있습니다.

#### 검사기

- 오류 1(결정 280의 2): 결과가 열거나 예·아니오인 함수의 값과 결정표의 칸에 부름이 들면 [2/3]이 "통과  gives 의 값: 부른 함수 LetterOf, 함수 Half 의 check 에 기댐 (결과 타입 Letter 의 값)"으로 적고 `--json`의 `places.checked`가 `how: "call"`, `calls`, `type`입니다. 예전에는 "결과 타입의 값입니다"와 `how: "kind"`였습니다. 부름이 없는 값은 그대로이고 판정은 바뀌지 않습니다.
- 오류 4: `since`를 적지 못하는 자리, 곧 함수의 갈래 조건, `requires`, `always`, 갈래 없는 `gives`의 값과 결정표의 머리, 칸, `always`, 칸이 모두 `any`인 행의 `result` 칸의 나눗셈과 나머지의 나누는 수가 0일 수 있으면 "나누는 수 m 이(가) 0 일 수 있습니다. 함수의 when 갈래의 조건 에는 since 를 적지 못하므로, 나누는 수를 0 이 될 수 없는 타입의 입력으로 받거나 'larger of m and 1' 처럼 0 이 되지 않는 식으로 적습니다"입니다(`no-basis`의 부분 `divisor-place`). 나누는 수는 원문의 꼴로 적고 고칠 길의 식에서는 겹친 식을 괄호로 묶습니다(`larger of (m - 1) and 1`). 예전에는 "…since 근거가 없습니다"였습니다. `since guard`를 적을 수 있는 갈래의 값과 결정표의 칸은 그대로이고, 판정과 종료 코드는 바뀌지 않습니다. 갈래 없는 `gives`와 칸이 모두 `any`인 행은 지시가 든 자리(조건과 머리) 밖이지만 같은 까닭(`since`를 적으면 파일을 읽지 못함)이라 함께 고쳤습니다(독립 검토).
- 결정 292(14-1의 (다)(마)): 거절이 있는 함수의 `function-choice`(꼴 `refuses`)와 결정표의 거절(`decision-form`의 머리줄의 `refuses`와 칸의 `refused`)의 글 끝이 "거절은 식 하나로 가르는 함수에 두고 나머지를 거절 없는 결정표로 빼 부릅니다"입니다. 판정은 그대로입니다.
- 결정 293: `syntax.py`가 2단계 꼴의 표의 머리 행의 열을 봅니다(`row-form`의 부분 `head-row`). 글은 "lifecycle: 머리 행 '| # | in | on | when | does | next | emits |' 이(가) 정해진 머리 행 '| # | in | on | when | next | does | emits |' 과(와) 다릅니다. …"이고, 머리 행이 없거나 행 뒤에 있는 표는 지금처럼 받습니다(가장 좁은 꼴).
- 결정 294: `requires-since`의 꼴 `guard-list`를 없앴습니다. `guard`가 든 근거 목록 아래의 부름도 `requires`에 닿는지는 그대로 봅니다.
- 결정 295: 함수의 선택 규칙이 정수 리터럴, 열거 값, `yes`, `no`를 살피는 식으로 세지 않습니다. 비교의 한쪽이 리터럴이면 다른 쪽을 셉니다.
- 결정 299: 결과가 `yes or no`인 결정표의 `result` 칸에 `yes`, `no`를 그대로 적은 `expr-kind`의 글에 "결과가 yes or no 인 결정표의 result 칸은 조건으로 적습니다"를 더했고(부분 `dc-yesno`), `function-choice`의 글이 살피는 식의 부름을 인자째로 적습니다(`IsBig(n: n), IsBig(n: m)`. 예전에는 `IsBig(…)`). 판정은 그대로입니다.
- 진단 레지스트리의 바뀐 글은 `guide-ai.md` §8의 생성 구간에 들지 않아 그 표는 그대로입니다.

#### 검사 시간과 도구

- 결정 298(PR #201이 넘긴 것): 브라우저 selftest의 쪽의 끝을 기다리는 시간을 15분에서 30분으로 올렸고(`goethe-playground/tools/selftest_browser.py`), `scripts/check.py`의 `pg-selftest`는 60분까지 기다립니다(`min_timeout`). 항목과 판정은 그대로입니다.

#### 문서와 예제

- 오류 2: 언어 안내서 6장(24, 76, 302, 305행), 14장(133행), 부록 D(11행과 같은 주장의 12행)가 곱셈, 나눗셈, 나머지, 음수를 검사기가 받는 대로 적습니다(`times`, `divided by`, `remainder of`, 음수 리터럴). 14장은 "곱셈"을 기호 `*`로 좁혔고 6장 4절의 `*` 상자는 그대로입니다.
- 오류 3: `docs/guide-ai.md` 4절의 끝에 함수 파일과 결정표 파일의 꼴(한 틀에 둘), 절과 타입, `gives`와 칸과 덮음, 선택 규칙(리터럴과 "견줄 대상을 왼쪽에 둔다"), 거절(결정 292의 안내), 예·아니오의 값과 칸, `since guard`와 `larger of <식> and 1`, 부름과 `since guard, I1`과 부른 단위의 `check`를 더했습니다. 10절의 2단계 문장은 4절을 가리킵니다. 4절의 생애 주기 항목에 머리 행의 규칙(결정 293)을 더했습니다. `README.md`의 명령 표의 `check`와 "지금 되지 않는 것"에 함수 파일과 결정표 파일을 적었습니다. 사람의 안내서, 요약표, 언어 안내서에는 넣지 않았습니다.
- PR #202가 넘긴 것: 제안 문서(`docs/proposals/goethe-2-core-grammar.md`)의 상태 줄, "이 문서에 대하여"의 두 줄, 16절의 "이 문서가 기대는 것"의 첫 항목이 2단계의 가, 나, 다는 구현되었고 라~바와 3·4단계는 구현 전이라고 적습니다. 9절의 문장이 구문 짝이 아닌 갈래를 탐색으로 본다고 적고(결정 259), 7절에 결정 284, 292, 295의 문장을 더했습니다. 머리의 결정 범위를 272~299로 고쳤습니다. `docs/design.md`와 `docs/work/project-session.md`의 결정 120의 까닭 문장을 "그 칸은 명제를 적는 자리가 아니기 때문이다"로 고쳤습니다.
- 결정 기록(`docs/decisions.md`)에 결정 292~299를 더했습니다. 결정 199에 2가 결정 259로 대체되었다고, 결정 259에 그 대체를, 결정 284와 285의 상태를 "채택(일부 대체됨)"으로 고치고 대체 관계를 결정 295와 294로 적었습니다. 문서 지도의 결정 범위를 맞췄습니다.
- 결정 296(PR #202의 남은 질문 8과 2): 자판기의 범위 `vend/vend.world`의 주석과 예시의 `README.md`의 "초안" 문장이 소유자가 그대로 확인했다고 적습니다.
- 결정 297(예제): 소유자가 2026-12-21에 원고의 값을 확인한 예제 70(택배 요금과 접수, `parcel/`), 71(영화 관람료, `cinema/`), 72(가위바위보, `game/`)를 `docs/proposals/goethe-2-examples/`에 넣었습니다. 원고의 글자와 값은 그대로이고 빈칸과 어휘의 머리 주석 두 줄만 다듬었습니다. 지시의 수(`ParcelFee` 18가지와 행 6개, `TakeParcel` 상태 114개와 전이 2052개, `Ticket` 16가지와 행 6개, `Judge` 9가지와 행 7개. 모두 종료 코드 0)로 통과합니다. `README.md`에 절을 더했습니다.
- 짧은 기록 `docs/reviews/2026-12-21-review-loop-14.md`(새로).

#### 시험

`tests/test_c58_review_fixes.py`(시험 마흔일곱. 여섯은 독립 검토로 더함)와 적합성 사례 `c58-*` 열일곱(고정 자료 `tests/fixtures/c58/`)입니다. `edb9af2`의 검사기와 `selftest_browser.py`, `scripts/check.py`에 이 반영의 문서, 예제, 고정 자료를 얹으면 시험은 스물여덟이 실패하고, 그대로인 동작을 지키는 여덟(부름이 없는 값, 제 `check`가 실패하는 부른 단위, 값의 자리의 `since`, 안내한 식, 거절이 없는 함수의 글, 안내대로 나눈 규칙, 머리 행이 맞는 예제, `since I1`만의 거절)과 문서와 예제를 읽는 열하나가 통과합니다. 사례는 열셋이 실패하고 넷(예제)이 통과합니다. 기대 출력이 바뀐 기존 사례는 둘입니다(`c54-decision-header-refuses`는 글, `c57-requires-since-list`는 종료 코드 1에서 0. 목록은 `tests/README.md`). 기존 시험에서 고친 것은 `test_c57_review_fixes.py`(제안 문서의 글과 결정 범위, 결정 294로 통과하는 근거 목록, 결정 299의 부름의 글), `test_c44_review_fixes.py`의 `test_a_six_column_row_is_a_row_error`(결정 293으로 옛 머리 행의 `row-form`이 하나 더 붙음), `test_c51_review_answers.py`의 예시의 기능 수(마흔), `test_c47_review_fixes.py`와 `test_c55_review_fixes.py`의 `guide-ai.md`의 행 번호입니다. 최상위 `scripts/test_check.py`에 selftest의 제한을 더했습니다.

#### 이전 평가의 실험을 다시 돌린 것

적합성 사례 `c57-*`와 `tests/test_c57_review_fixes.py`를 이 반영 위에서 돌렸습니다(결정 294, 295, 299로 뒤집힌 것은 그 답대로 고쳤고 모두 통과).

- 닫힘: 13바퀴의 오류 1~4, 13-1~3과 PR #199의 남은 질문(C-57에서 닫힌 그대로). C-57이 가장 좁은 꼴로 둔 여섯 가운데 넷(`requires` 함수의 `since guard, I1`, 결정표의 결과 칸의 `yes`, `no`의 글, 선택 규칙의 글의 `IsBig(…)`, 선택 규칙이 비교의 왼쪽에 둔 리터럴을 셈). 이 바퀴의 오류 1~4, 14-1, 14-2, PR #202의 남은 질문 8과 2, PR #201과 #202가 넘긴 것, 예제 셋.
- 열림: PR #191의 남은 질문 8과 9, 10바퀴가 열어 둔 9바퀴의 오류 1의 a, b와 오류 2(지시 밖). C-57이 가장 좁은 꼴로 둔 나머지 둘(부른 단위의 갈래와 명제를 올리지 않음, 선택 규칙과 종류의 오류의 차례). 결정표의 칸의 `refused`(결정 292의 3대로 2단계의 라나 마가 13-2의 (가)와 함께 봄).

### 묶음 전체

작업 문서의 상태 표: C-58 `완료`.

**약화.** 보증이 약해지는 변경입니다.

- C-54 다: 한 칸(`reactions` 표에서는 한 사건)의 여러 갈래를 구문의 짝 대신 탐색이 도달한 값에서 확인하므로, 짝이 아닌 갈래는 범위가 작으면 겹침이나 빈틈을 놓칠 수 있다(결정 259의 알려진 한계. 짝으로 쓴 진술의 판정은 그대로)

## 0.3.6 (2026-12-20)

변경 조각 2개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### C-54 나: goethe 2 2단계의 나. 결정표(`decision` 파일의 `check`와 결정 부르기) (PR #199)

goethe 2 2단계의 둘째 단위 나(제안 문서 `docs/proposals/goethe-2-core-grammar.md` 17.3의 나. 결정표)입니다. 기존 진술의 글과 통과하던 파일의 판정은 바꾸지 않았습니다(결정 273). 기대 출력이 바뀐 기존 적합성 사례는 C-54 가가 더한 다섯이고, 모두 소유자가 2026-12-19에 가의 PR(#196)의 남은 질문에 한 답이 판정이나 글을 바꾼 것입니다(아래). 결정 기록에 아직 없는 그 답은 "사용자가 직접 정했다"로 적었습니다. 문법이나 의미를 골라야 하는 곳은 고르지 않고 가장 좁은 꼴로 두어 PR의 남은 질문에 권고와 함께 적었습니다.

#### 결정표 파일의 `check`

새 모듈 `prototype/goethe_lang/decision.py`가 결정표 파일(첫 낱말이 `decision`인 파일)을 읽습니다. 머리줄은 `decision <이름>(<입력>: <타입>, …) : <결과 타입>     uses <어휘>  grammar: 2`이고, 승인 줄 다음에 절 `table`과 `always`를 이 차례로 적습니다(명제가 없으면 `none`). 결정표는 거절하지 못해 머리줄의 `refuses`와 결과 칸의 `refused`는 오류입니다(`decision-form`).

- 머리 행은 `| # | <살펴볼 식> | … | result |`입니다. 칸은 그 열의 머리의 식에 대한 비교(`at least 5` 따위), `is one of`, `between A and B inclusive`(평가 반복 3바퀴의 설계 변경 3-2의 (가). 결정표의 칸에서만), 값 하나(열거 값, 정수 리터럴, `yes`, `no`. 그 값과 같다는 뜻), `any` 가운데 하나입니다. 빈칸은 쓸 수 없습니다. 머리의 식이 조건인 열의 칸은 `yes`, `no`, `any`만입니다(2-2의 (가)). 예·아니오 값을 머리에 둔 열은 값의 열이라 칸의 `yes`, `no`를 `equals`로 읽습니다(결정 161). 예·아니오를 내는 함수나 결정표의 부름을 머리에 둔 열의 칸에는 `yes`, `no`를 쓰지 못합니다. 부름에 `equals yes`를 붙이는 꼴을 아직 받지 않기 때문이고(2단계의 라, 결정 260), 그렇다고 알립니다(`decision-form`의 조각 `call-cell`). 이것은 부름을 풀고 머리를 확인한 뒤에 보므로, 알 수 없는 이름이나 어휘의 정의의 부름, 예·아니오가 아닌 값을 내는 부름은 `equals yes`로 적었을 때와 같은 진단입니다. 해석하지 못한 칸은 칸에 적은 글과 해석기가 댄 까닭(정수가 아닌 수 따위)으로 알리고(`decision-form`의 조각 `cell-syntax`. `and`나 `or`로 이은 칸은 칸의 규칙만 알리는 조각 `cell`), 칸의 `since`는 `since-place`입니다. 머리 행의 오류는 머리 행의 줄을 가리킵니다. 머리 행의 식에서 `whenever`, `exactly when`, `between`은 지금처럼 오류이고(`construct-place`, 결정 120), `between`이면 머리에는 견줄 식만 두고 그 열의 칸에 적으라고 알립니다(`construct-place`의 꼴 `decision-head`). 결과가 `yes or no`인 결정표의 결과 칸은 조건으로 읽지만, 결과 칸에서도 `whenever`, `exactly when`, `between`은 오류입니다(`construct-place`의 조각 `decision-result`).
- 선택 규칙: 살피는 식(`any`가 아닌 칸이 있는 열의 머리)이 하나 이하이고 행이 다섯 이하인 결정표는 오류입니다(`decision-choice`, 결정 118, 134). 세는 것은 열이 아니라 식이라, 같은 식(`n`과 `(n)`처럼 같은 나무로 읽히는 것, 이름 붙은 인자의 차례만 다른 부름)을 두 열에 적으면 하나로 셉니다. 함수 쪽(살펴볼 식이 둘 이상이거나 갈래가 여섯 이상인 함수)은 함수에서 살펴볼 식을 세는 법이 정해지지 않아 아직 강제하지 않습니다.
- [1/3] 행: 범위가 연 값의 곱마다 맞는 행이 정확히 하나입니다(`decision-overlap`, `decision-gap`). 맞는 입력이 없는 행은 공허합니다(`decision-vacuous`, 발견 19의 행).
- [2/3] 담는 자리와 근거: 함수의 갈래와 같습니다. 결과 칸 끝의 `since guard`는 그 행의 칸 모두를 가리키고, 선언된 전체에서 봅니다(결정 111, `decision-negative`). 칸이 모두 `any`인 행의 `since guard`는 오류입니다.
- [3/3] 명제: `always`를 열거한 입력에서 봅니다(`decision-always`).

결정표는 입력만 읽고, 어휘의 정의와 기능을 부르지 못합니다(`decision-reads`). 범위에 수 입력의 `values` 줄이 없으면 오류입니다(`decision-values`, 결정 108). 함수와 결정표는 같은 폴더에서 같은 어휘를 쓰는 함수와 결정표를 서로 부르고(고리는 오류), 기능도 결정표를 부릅니다. 어휘의 정의와 `effect:`는 결정표를 부르지 못하고, 결정표 안에서 `requires`가 있는 함수는 결과 칸의 `since guard`로만 부릅니다(`requires-since`의 새 꼴 `decision-guard`, `decision-nowhere`, `decision-inner`, `decision-any`). 부른 이름의 파일이 다른 어휘를 쓰는 결정표이면 `function-reads`의 조각 `decision-vocabulary`("결정표 … 은(는) 어휘 … 를 씁니다")이고, 같은 이름의 함수와 결정표가 한 폴더에 있으면 결정표 파일을 가리켜 `decision-form`의 `twice`입니다. 기능이 부르는 결정표 파일도 승인의 해시에 들고, 부르는 것에 결정표가 있으면 낡은 승인의 글은 `approval-stale`의 꼴 `decisions`("…기능이 부르는 함수나 결정표 가운데 하나가 바뀌었습니다")입니다. 함수만 부르면 가의 글 그대로입니다. 결정표의 `--json`은 열쇠 `decision`과 `rows`를 씁니다. 결정표 파일에 `check` 말고 다른 명령을 쓰면 `decision-form`의 꼴 `command`입니다(다른 명령과 결정표의 `examples` 절은 2단계의 마).

#### 소유자의 답(사용자가 직접 정했다, 2026-12-19)

- 196-3의 (가): 범위에 `values` 줄이 없는 예·아니오와 이름 붙은 열거 타입의 입력은 함수와 결정표 모두 선언된 전체로 엽니다(발견 22). 사람용 출력의 [1/3]에 라벨 없는 줄 "입력 l 은(는) 범위에 Level 의 values 줄이 없어 선언된 전체(Low, Mid, High)로 열었습니다"가, `--json`의 `branches`·`rows`에 `declared`가 붙습니다. 수 타입은 지금처럼 `values` 줄이 있어야 합니다. `function-values`의 조각 `yesno`는 쓰지 않게 되어 지웠습니다.
- 196-9의 (가): 넓은 타입에서 `since guard`가 붙은 값은 갈래나 행의 조건과 `requires`가 단순한 비교이면 그것으로 입력의 구간을 좁혀 구간으로 확인하고, 그렇게 할 수 없으면 지금처럼 열거합니다. 단순한 비교는 가장 좁게, 수 입력과 정수 리터럴의 `equals`, `at least`, `at most`, `more than`, `less than`과, 열거나 예·아니오 입력이 값 하나와 같다는 `equals`입니다. 값에 함수나 결정표의 부름이 있으면 좁히지 않습니다. 좁힌 구간에서 결과가 한계를 넘거나, 눈금 위에 있지 않거나, 나누는 수가 0일 수 있으면 `function-negative`·`decision-negative`의 꼴 `interval`입니다. 바깥의 나누는 수를 셀 수 없는 것이 그 안의 나누는 수가 0을 품어서이면 그것을 알립니다. 조건이 성립하는 값이 없는 입력(열거 입력을 서로 다른 두 값으로 좁힌 것 포함)은 좁힌 구간의 글에 "값 없음"으로 적습니다. 상한을 넘었다는 알림(꼴 `too-many`)에는 좁히지 않은 까닭이 붙습니다.
- 196-10의 (나): 함수에 준 인자를 확인할 때 `requires`는 지금처럼 보지 않습니다.
- 196-1의 (가): 거절할 수 있는 함수의 부름은 부르는 자리의 `since`로 거절 갈래에 닿지 않음을 보이면 받습니다. 그 부름이 값의 끝에 `since guard`가 붙은 식이어야 하고(기능에서도 `since <문장>`은 근거로 받지 않음. 탐색은 `within`의 조건 따위에서 값이 정해지지 않는 것을 거절로 알리지 않기 때문), 함수와 결정표는 그 근거가 성립하는 선언된 전체의 입력에서, 기능은 도달한 값에서 거절 갈래에 닿는지 봅니다(닿으면 함수와 결정표는 `function-negative`·`decision-negative`, 기능은 탐색의 `negative-reached`). `since` 없이 부르면 지금처럼 `function-call`이고, 글이 "부르는 쪽은 since 로 거절 갈래에 닿지 않음을 보여야 합니다"로 바뀌었습니다(함수의 꼴 `guard`, `bare`, `nowhere`, `inner`와 결정표의 꼴). 기능의 글은 자리마다 다릅니다. `when`이 있는 행의 `does`와 `emits`에서는 "부름 바로 뒤에 since guard 를 적습니다", 조건 없는 행(`any`)에서는 행을 `when`의 조건으로 나누라는 글(꼴 `feature-any`), 그 밖의 자리(`always`, `within` 따위. `since guard`를 적지 못함, 결정 169)에서는 아직 부르지 못한다는 글(꼴 `feature-nowhere`)입니다. 근거 목록에 `guard`가 다른 근거와 함께 있는 꼴(`since guard, I1`)은 아직 받지 않습니다(꼴 `guard-list`, 가장 좁은 꼴).
- 196-2, 6, 14, 15는 이대로 둡니다. 결정표에도 같은 좁은 꼴을 따릅니다.

기대 출력이 바뀐 기존 사례는 `c54-enum-no-values`와 `c54-values-yesno`(종료 코드 2에서 0, 196-3), `c54-wide-since`(1에서 0, 196-9), `c54-feature-calls-refusing`과 `c54-json-call-refusing`(종료 코드 2 그대로, `function-call`의 글, 196-1)입니다.

#### 예시와 문서

- 2절의 함수 `Shipping`과 7절의 결정표 `Discount`를 `docs/proposals/goethe-2-examples/shop/`에 두었습니다. 둘 다 `check`를 통과합니다. 어휘 `Shop`의 두 타입은 4절, 범위의 `values Amount`는 12절 그대로입니다. 2단계에는 레코드가 없어 `Discount`는 쿠폰의 종류(`CouponKind`)를 입력으로 받고, 12절의 `records Coupon`의 값(50000, 10, 20000, 3000)을 리터럴로 적었습니다. 새로 고른 값은 없습니다.
- 제안 문서 10절의 자리 제한 문단, 17.3(할 일 5의 거절의 부름, 나의 PR이 넣은 것), 부록의 `test`와 결정표의 덧붙임을 고쳤습니다. 머리의 상태 줄은 고치지 않았습니다. `goethe-2-examples/README.md`에 2단계의 결정표 절을 더했습니다.
- `guide-ai.md` §8의 생성 구간에 새 코드(`decision-overlap`, `decision-gap`, `decision-vacuous`, `decision-always`, `decision-negative`, `decision-form`, `decision-choice`, `decision-reads`, `decision-values`)를 기존 행에 더했고, §10의 2단계 문장에 결정표와 거절의 부름, 선언된 전체로 여는 입력을 적었습니다. 줄 수는 그대로입니다.
- 새 시험 `tests/test_c54_decision.py`(61개)와 적합성 사례 `tests/conformance/c54-*` 42개, 고정 자료 `tests/fixtures/c54/`의 `decision/`, `define/`, `between/`, `wide/`와 `calls/`의 일곱을 더했습니다. 기존 시험 셋을 고쳤습니다. `tests/test_c54_function.py`의 넓은 타입의 시험은 좁힌 구간을 먼저 보고, `tests/test_c51_review_answers.py`의 예시 폴더의 필드 이름 시험은 결정표 파일도 건너뛰고, `tests/test_c50_review_fixes.py`의 §8 행 시험은 공허함 행의 코드 칸에 더한 `decision-vacuous`를 열쇠에 넣었습니다.

### C-57: 평가 반복 13바퀴의 반영(오류 넷, 설계 변경 셋과 PR #197·#199의 남은 질문의 답, 결정 기록이 없던 답, 예제 셋) (PR #200)

평가 반복 13바퀴(`main`의 `59fadcb`를 프로젝트 세션이 평가)의 오류 넷과, 소유자가 2026-12-20에 답한 설계 변경 셋(13-1~3), PR #197의 남은 질문 둘(1은 소유자의 답, 2는 글), PR #199의 남은 질문과 넘긴 것의 답, 결정 기록이 없던 앞의 답(PR #196의 남은 질문, 평가 반복 3바퀴의 설계 변경 3-2), 예제 셋을 넣었습니다(결정 278~291. 모두 소유자가 직접 정함). C-54 나의 PR #199가 병합된 `main`의 `f6b8e37` 위에서 했고, 발견은 모두 먼저 그 사본에서 다시 냈습니다(모두 그대로 났음). 문법과 의미는 지시와 다르게 정하지 않았고, 답이 새로 낳은 선택은 가장 좁은 꼴로 두어 PR의 남은 질문에 권고와 함께 적었습니다. 처리는 짧은 기록 `docs/reviews/2026-12-20-review-loop-13.md`에 있습니다. 커밋 전에 독립 검토(세 갈래의 검토와 반박하는 확인)를 맡겨 맞다고 확인된 열여덟을 모두 고쳤습니다(그 기록의 3절).

#### 통과하던 글의 종료 코드가 바뀌는 것

- 결정 280(오류 1, 13-3의 (가)): 제 `check`의 담는 자리와 근거([2/3])가 실패하는 함수나 결정표를 부르는 기능, 함수, 결정표는 0에서 1입니다(`callee-basis`). 예전에는 부르는 쪽이 범위에서 연 값으로 그 값이 한계 안이면 "타입으로 확인"으로 통과했습니다.
- 오류 3: 한 폴더에 같은 이름의 함수나 결정표 파일이 둘 있으면 그 둘의 `check`도 0이나 1에서 2입니다(부르는 쪽과 같은 `twice`).
- 결정 278(13-1의 (가)): 입력이 없는 함수는 0에서 2입니다(`function-form`). 입력이 없는 결정표는 예전에도 2였고 글만 바뀌었습니다.
- 결정 284(199-2의 (가)): 살피는 식이 둘 이상이거나 갈래가 다섯을 넘는 함수는 0이나 1에서 2입니다(`function-choice`).
- 결정 285(199-10의 (가)): 기능에서 `requires`가 있는 함수를 `since <문장>`이나 `since guard, I1` 아래에서 부르면 0에서 1입니다(`requires-since`).
- 결정 286(199-11의 (가)): 결과가 `yes or no`인 함수의 `gives` 값에 `whenever`, `exactly when`, `between … inclusive`를 쓰면 0에서 2입니다(`construct-place`).
- 결정 281(197-1의 (가)): `monitor`가 `handled by` 걸음의 `if broken` 경보를 `count of`와 `only after`의 판정에 넣어, 그 경보를 읽는 진술의 로그는 판정이 바뀔 수 있습니다(예시와 같은 쪽으로).

실패하던 글이 통과하는 것은 둘입니다. 결정 283(199-1의 (가))으로 결정표 칸의 `between A and B inclusive`와 열거 입력의 `is one of`로 좁힌 넓은 타입의 `since guard`는 1에서 0, 결정 287(199-13의 (가))로 거절할 수 있는 함수를 `since guard, I1` 아래에서 부른 기능은 2에서 0입니다.

저장소에서 판정이 바뀐 것은 시험 자료 `tests/fixtures/c54/branches/`를 폴더째로 돌린 열여섯뿐입니다(오류 3. 그 폴더의 시험은 파일을 골라 따로 돌려 그대로). 고치기 전과 뒤의 검사기로 저장소의 함수, 결정표, 기능을 같은 폴더의 범위와 로그와 짝지은 4076가지(`check` 1590, `monitor` 2486. 새 예시와 `tests/fixtures/c57/`는 뺌)를 견주었습니다. 표는 PR 본문에 있습니다.

#### 검사기

- 오류 1(결정 280): 기능, 함수, 결정표의 `check`가 부른 함수와 결정표의 담는 자리와 근거도 봅니다(부른 단위가 다시 부른 단위의 것도). 실패하면 부르는 쪽의 오류 `callee-basis`이고 글은 "<자리>: 부른 함수 Bump 의 담는 자리와 근거가 확인되지 않습니다(<파일>: <그 파일의 오류>). 그 파일의 check 가 통과해야 부를 수 있습니다"입니다(다시 부른 단위의 것은 꼴 `nested`). 기능은 닫힘 검사에서 부른 이름마다 한 번, 함수와 결정표는 [2/3]에서 갈래와 행의 값의 자리마다(조건, 머리 따위 값이 아닌 자리는 이름마다 한 번) 알립니다. 통과하면 그 자리를 "통과  gives 의 값: 부른 함수 Bump 의 check 에 기댐 (식의 범위 0~9, Small 에 담김)"으로 적고(`--json`의 `places.checked`의 `how: "call"`과 `calls`), `audit`의 "이 단위가 기대는 것"에 줄 `부른 단위`와 since의 "부른 함수 Bump 의 check 에 기댐"을 둡니다(`--json`의 `reliance.calls`). 부른 단위의 갈래와 명제는 부르는 쪽에 올리지 않았습니다(가장 좁은 꼴).
- 오류 3: 같은 이름의 함수 파일 둘(`function-form`), 함수와 결정표 파일(`decision-form`)의 `check`도 "… 이(가) 같은 폴더에 둘 있습니다(…)"를 냅니다.
- 결정 278: 머리줄의 괄호 안에 입력이 없는 함수와 결정표는 "함수 Seven 에 입력이 없습니다. 함수는 입력을 하나 이상 받습니다(부록의 function). 입력 없는 값은 어휘에 매개변수 없는 define 으로 적습니다"입니다.
- 결정 279(13-2의 (나)): 결과가 `yes or no`인 함수의 값에 `yes`, `no`를 그대로 적은(맨 바깥에 `since guard`를 붙여도) `expr-kind`의 글에 "결과가 yes or no 인 함수의 값은 조건으로 적습니다"를 더했습니다. 판정은 그대로입니다.
- 결정 283: 넓은 타입의 `since guard`를 좁히는 단순한 비교에 결정표 칸의 `between`과 열거 입력의 `is one of`를 더했고, 좁히지 못한 까닭의 글(꼴 `too-many`)에 그 둘을 적었습니다.
- 결정 284: 함수의 `when` 갈래가 살피는 식은 갈래의 조건에서 비교, `is one of`, `between`의 왼쪽 식이고, 같은 나무로 읽히는 식은 하나로, 조건으로 쓴 예·아니오 값(부름 따위)은 그 값으로 셉니다. 글은 "함수 Pair 의 when 갈래가 살피는 식은 n, m(2개)이고 갈래는 3개입니다. … 결정표로 씁니다(결정 118, 134)"이고 부름은 `IsBig(…)`으로 줄여 적습니다.
- 결정 285: 기능에서 `requires`가 있는 함수의 부름은 부름을 바로 감싼 `since guard`만 근거로 받습니다. 글은 자리마다 다릅니다(기본 "부름 바로 뒤에 since guard 를 적습니다", 조건 없는 행의 꼴 `feature-any`, `since guard`를 적지 못하는 자리의 꼴 `feature-nowhere`, `guard`가 다른 근거와 함께 든 목록의 꼴 `guard-list`). `since guard, I1`은 아직 받지 않았습니다(가장 좁은 꼴).
- 결정 286: 결과가 `yes or no`인 함수의 `gives` 값의 `whenever`, `exactly when`, `between`은 `construct-place`(자리 "함수 … 의 gives 의 값", "함수 … 의 갈래 n 의 값")입니다. 결정표의 `result` 칸처럼 결과 타입을 가리지 않고 보므로, 결과가 수나 열거인 함수의 그 꼴(예전에도 `expr-kind`, 종료 코드 2)은 글만 바뀝니다.
- 결정 287: 거절할 수 있는 함수의 부름은 `since guard, I1`처럼 `guard`가 든 근거 목록도 받습니다. 거절 갈래에 닿는지는 그대로 봅니다. `function-call`의 꼴 `guard-list`는 없앴습니다.
- 결정 281: `monitor`가 `handled by` 칸에 닿은 걸음의 경보를 셉니다. 그 걸음의 표의 상태는 그대로입니다(결정 188의 3).
- PR #197의 남은 질문 2: `handled-no-target`, `handled-form`, `handled-self`, `handed-off`의 글이 표의 이름("reactions #3: …")을 쓰고 `--json`의 `params`에 `table`이 늘 붙습니다(lifecycle 표에도).
- 진단 레지스트리에 `callee-basis`(안내 "sub-basis". 부른 단위의 근거가 확인되지 않으면 그 파일을 고친다는 항목을 더함)와 `function-choice`(안내 "form")를 더했습니다. `guide-ai.md` §8의 생성 구간이 바뀌었고 줄 수는 그대로입니다.

#### 검사 시간과 도구

- 결정 282(199-0의 (가)): `scripts/check.sh --full`이 기본 설정으로 통과하도록 단위 시험의 조각과 `pg-site`는 40분, `pg-press`는 90분까지 기다립니다(`scripts/check.py`의 `min_timeout`). 단위 시험 `test_c21_contract`의 잘못된 입력 97종(O09)은 명령마다 1200초까지 기다립니다. O09의 범위는 줄이지 않았습니다.
- 오류 4: `tools/changes.py`의 묶음 PR 검사(`check_bundle_pr`)가 이진 파일을 바이트로 견주고, 글로 읽어야 하는 파일이 UTF-8이 아니면 멈추지 않고 오류로 알립니다.

#### 문서와 예제

- 오류 2: 제안 문서(`docs/proposals/goethe-2-core-grammar.md`)의 상태 줄, "이 문서에 대하여"의 두 줄, "이 문서가 기대는 것"의 첫 항목이 2단계의 가와 나는 구현되었고 다~바와 3·4단계는 구현 전이라고 적습니다. 뜻은 그대로입니다. 6절에 결정 279의 문장을 더했고, 머리의 결정 범위를 272~291로 고쳤습니다.
- 결정 281: 언어 안내서 6장과 9장, `guide-ai.md`, 치트북의 `handled by` 행의 경보의 글을 예시와 `monitor`가 똑같이 센다고 고쳤습니다.
- 결정 기록(`docs/decisions.md`)에 결정 278~291을 더했습니다. 결정 289는 소유자가 2026-12-19에 PR #196의 남은 질문에 한 답(196-1 (가), 196-3 (가), 196-9 (가), 196-10 (나), 196-2·6·14·15 그대로), 결정 290은 평가 반복 3바퀴의 3-2 (가)(결정표의 칸의 `between A and B inclusive`)이고, 결정 120의 상태를 "채택(일부 대체됨)"으로, 그 대체 관계를 결정 290으로 고쳤습니다. 문서 지도의 결정 범위와 제안 문서의 상태를 맞췄습니다.
- 결정 291(예제): 소유자가 2026-12-20에 원고의 값을 확인한 예제 65(학점 등급, `school/`), 15(주차 요금, `carpark/`), 66(수도 요금, `waterbill/`)를 `docs/proposals/goethe-2-examples/`에 넣었습니다. 원고의 글자와 값은 그대로이고 빈칸과 머리 주석만 다듬었으며, 예제 15의 어휘 이름 `Parking`은 예시 `parking/`의 어휘와 겹쳐 `Carpark`로 바꾸었습니다. 지시의 수(`Grade` 10가지와 갈래 5개, `ParkingFee` 10가지, `Tariff` 6가지, `BillWater` 상태 70개와 전이 420개. 모두 종료 코드 0)로 통과합니다. `BillWater`는 I2와 예시 E1이 쓰는 횟수의 포화의 주의 넷(과 I2가 횟수를 `equals`로 견준다는 읽을 때의 주의 하나)을 냅니다. `README.md`에 절을 더했습니다.
- 짧은 기록 `docs/reviews/2026-12-20-review-loop-13.md`(새로).

#### 시험

`tests/test_c57_review_fixes.py`(시험 쉰일곱. 일곱은 독립 검토로 더함)와 적합성 사례 `c57-*` 스물여덟(고정 자료 `tests/fixtures/c57/`)입니다. `f6b8e37`의 검사기에 이 반영의 문서, 예제, 고정 자료를 얹으면 시험은 서른여덟이 실패하고(평가 기록을 보는 것과 검사의 제한을 보는 둘은 빼고 셈), 그대로인 동작(제 `check`가 실패하는 부른 단위 자신, 부른 단위의 공허한 갈래와 늘 거짓인 명제를 올리지 않음, 조건으로 적은 예·아니오 값, 같은 나무를 하나로 셈, `since guard`로 부름, 예제)과 문서를 보는 것이 통과합니다. 사례는 스물넷이 실패하고 넷(예제)이 통과합니다. 기대 출력이 바뀐 기존 사례는 서른다섯이고 종료 코드는 모두 그대로입니다(PR #197의 남은 질문 2의 `params.table` 스물다섯, `guide-ai.md`의 "sub-basis" 안내 아홉(넷은 겹침), 글 여섯(하나는 겹침). 목록은 `tests/README.md`). 기존 시험 넷을 고쳤습니다. `test_c56_review_fixes.py`의 `handled by` 행의 시험 둘과 안내서의 글(결정 281로 뒤집음), `test_c54_decision.py`의 둘(결정 287로 통과하는 근거 목록, 제 `check`가 실패하는 고정 자료 `Halve`에 더해진 `callee-basis`), `test_c51_review_answers.py`의 예시의 기능 수(서른여덟), `test_c21_contract.py`의 잘못된 입력의 시간 제한입니다. 최상위 `tools/test_changes.py`에 이진 파일의 시험 둘을 더했고, `scripts/test_check.py`의 검사의 제한의 시험(`pg-press`만 40분)을 새 제한(90/40/40분)을 보는 시험으로 바꿨습니다(시험 수는 그대로).

#### 이전 평가의 실험을 다시 돌린 것

적합성 사례 `c56-*`와 `tests/test_c56_review_fixes.py`를 이 반영 위에서 돌렸습니다(`handled by` 행의 시험 둘은 결정 281대로 뒤집었고 모두 통과).

- 닫힘: 12바퀴의 오류 1, 2, 3과 PR #194의 남은 질문 1, 2(C-56에서 닫힌 그대로). 12바퀴가 열어 둔 `handled by` 행의 경보를 `monitor`가 세지 않는 것과 `handed-off`, `handled-*`의 "lifecycle #"(PR #197의 남은 질문 1, 2). 이 바퀴의 오류 1~4, 13-1~3, PR #199의 남은 질문 0·1·2·10·11·13, 결정 기록이 없던 답(PR #196, 3-2), 예제 셋.
- 열림: PR #191의 남은 질문 8과 9, 10바퀴가 열어 둔 9바퀴의 오류 1의 a, b와 오류 2(지시 밖). PR #199의 남은 질문 5, 6(소유자의 답대로 2단계의 라와 다가 맡음). 가장 좁은 꼴로 둔 여섯(부른 단위의 갈래와 명제, `requires` 함수의 `since guard, I1`, 결정표의 결과 칸의 `yes`, `no`의 글, 선택 규칙의 글의 `IsBig(…)`, 선택 규칙과 종류의 오류의 차례, 선택 규칙이 비교의 왼쪽에 둔 리터럴을 셈)은 C-57의 PR의 남은 질문입니다.

### 묶음 전체

작업 문서의 상태 표: C-57 `완료`.

보증의 약화는 없습니다.

## 0.3.5 (2026-12-20)

변경 조각 3개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### C-54 가: goethe 2 2단계의 가. 함수(`function` 파일의 `check`와 기능에서 함수 부르기) (PR #196)

goethe 2 2단계의 첫 단위 가(제안 문서 `docs/proposals/goethe-2-core-grammar.md` 17.3의 가. 함수)입니다. 기존 진술의 글과 통과하던 파일의 판정은 바꾸지 않았고, 기존 적합성 사례 521개의 기대 출력은 그대로입니다. 17.3의 "먼저 정할 것" 넷은 소유자가 2026-12-18에 모두 권고대로 정했습니다. 문법이나 의미를 골라야 하는 곳은 고르지 않고 가장 좁은 꼴로 두어 PR의 남은 질문에 권고와 함께 적었습니다.

#### 함수 파일의 `check`

새 모듈 `prototype/goethe_lang/function.py`가 함수 파일(첫 낱말이 `function`인 파일)을 읽고 판정합니다. 머리줄은 `function <이름>(<입력>: <타입>, …) : <결과 타입>[, refuses <사유>]     uses <어휘>  grammar: 2`입니다(`refuses`는 하나, 이름은 영문자, 숫자, `_`). 승인 줄 다음에 절 `requires`, `gives`, `always`를 이 차례로 적습니다(내용이 없으면 `none`). `requires`는 명제의 자리라 `whenever`, `exactly when`, `between … inclusive`를 받고(결정 120), `when` 갈래의 조건은 받지 않습니다(결정 137). `gives`는 갈래 없는 식 하나이거나 `when <조건>: <식>`과 `when <조건>: refused <사유>`의 갈래들입니다. 갈래 없는 `gives`는 조건이 늘 참인 갈래 하나로 펼쳐 같은 판정을 받습니다(8절의 "함수와 결정표", 결정 115). `check`의 출력은 셋입니다.

- [1/3] 갈래: 범위가 연 값의 곱 가운데 `requires`가 성립하는 입력마다 맞는 갈래가 정확히 하나입니다(`function-overlap`, `function-gap`). 맞는 입력이 없는 갈래는 공허합니다(`function-vacuous`, 발견 19). 머리줄의 `refuses`와 갈래의 `refused`가 맞아야 합니다(`function-refuses`).
- [2/3] 담는 자리와 근거: `since`가 없는 값과 함수에 준 인자는 입력의 선언된 전체에서 결과 타입과 입력 타입에 담겨야 합니다(결정 133, 8절의 판정. `no-basis`의 새 조각 `function`, `function-member`, `function-argument`, `function-argument-member`). `when` 갈래의 값 끝에 적은 `since guard`는 선언된 전체 가운데 `requires`와 그 갈래의 조건이 성립하는 입력마다 정해지고 결과 타입에 담겨야 합니다(결정 111, `function-negative`). 그 입력에서 `requires`나 조건의 값이 정해지지 않으면(부른 함수의 빈틈 따위) 그 자리에 알립니다. 선언된 전체는 펼치기 전에 세어 20만 가지를 넘으면 확인하지 않았다고 알립니다.
- [3/3] 명제: `always`는 값을 내는 열거한 입력에서만 봅니다(평가 반복 1바퀴의 설계 변경 3. `function-always`). 근거는 `requires checked`만 받고, 문장 번호는 한 번만 씁니다(`duplicate-statement-id`의 꼴 `function`).

결과 타입이 `yes or no`인 함수의 `gives`에 조건을 적은 것이 통과합니다(2-2의 (가)). 범위에 그 타입의 `values` 줄이 없는 입력은 오류입니다(`function-values`. 예·아니오와 열거 타입도. 발견 22의 가장 좁은 꼴). 함수는 상태와 `now`를 읽거나 어휘의 정의나 기능을 부르지 못하고(`function-reads`), 자기 자신이나 서로를 부르는 고리가 없습니다(`function-form`의 조각 `cycle`). 같은 폴더의 기능과 이름이 같은 함수는 오류입니다(`function-form`의 조각 `clash-feature`). 함수의 `since`는 `when` 갈래의 값 끝의 `since guard` 하나뿐입니다(식 안쪽의 `since`는 조각 `since-inner`). 함수의 증거는 아직 장부에 적지 않습니다(마). 함수 파일에 `check` 밖의 명령(`audit`, `test`, `questions`, `diff`, `monitor`)을 주면 `function-form`의 꼴 `command`(종료 코드 2)입니다.

#### 기능에서 함수 부르기

`grammar: 2`의 기능은 같은 폴더에서 같은 어휘를 쓰는 함수를 정의처럼 부릅니다. 탐색은 함수의 갈래로 값을 냅니다(`model.py`). 거절할 수 있는 함수를 부르는 것은 기능에서도 함수에서도 오류입니다(`function-call`. 발견 20의 가장 좁은 꼴). `requires`가 있는 함수는 부르는 쪽이 `since`로 근거를 보여야 합니다(`requires-since`. 함수 안에서는 자리에 따라 꼴 `guard`, `bare`, `nowhere`, `inner`로 적을 곳을 알립니다). 기능이 함수에 준 인자도 닫힘 검사가 입력 타입으로 확인합니다(`no-basis`의 `function-argument`). 같은 폴더의 함수 파일이 다른 어휘를 쓰면 `function-reads`의 꼴 `feature`입니다. 어휘의 정의와 사건의 `effect:`는 함수를 부르지 못합니다(기능이 그 함수를 따로 불러도 `unknown-define`). 같은 폴더에 함수 파일이 없는 기능의 판정은 예전 그대로입니다.

기능이 부르는 함수 파일은 진술의 해시와 승인의 해시에 듭니다(`ledger.py`. 함수의 승인 줄은 빼고, 함수를 부르지 않는 기능의 해시는 예전과 같음). 함수를 고치면 감사가 `approval-stale`의 꼴 `functions`로 알립니다. `diff`는 새 진술을 제 폴더의 함수로 돌립니다(`diff.py`. 예전 작업본에서는 어휘의 글이 같으면 이전 쪽의 어휘를 써서 함수가 바뀐 것을 동치로 보았습니다).

#### 예시와 문서

- 1절의 덧셈과 나눗셈을 `docs/proposals/goethe-2-examples/basics/`에, 6절의 온도 변환을 `weather/`에 두었습니다. 셋 다 `check`를 통과합니다. 수 타입 `Int`(-100..100)와 `Sum`(-200..200), 두 범위의 `values` 줄은 제안 문서에 없어 새로 골랐고, 소유자가 확인할 초안입니다(결정 128). `weather.goethe`의 `Celsius`와 `Fahrenheit`는 제안 문서 그대로입니다.
- `goethe-2-examples/README.md`에 2단계의 함수 절을, 제안 문서 6절에 거절할 수 있는 함수의 `always`(1-3의 문장)를, 17.3의 가에 이 PR이 정한 자리와 가장 좁게 둔 것을 적었습니다. 머리의 상태 줄은 고치지 않았습니다.
- `guide-ai.md` §8의 생성 구간에 새 코드 열하나(`function-form`, `function-refuses`, `function-overlap`, `function-gap`, `function-vacuous`, `function-reads`, `function-values`, `function-always`, `function-negative`, `requires-since`, `function-call`)를 기존 행에 더했고, §10의 2단계 문장을 이 PR의 동작에 맞췄습니다. 줄 수는 그대로입니다.
- 새 시험 `tests/test_c54_function.py`(37개)와 적합성 사례 `tests/conformance/c54-*` 68개, 고정 자료 `tests/fixtures/c54/`를 더했습니다. 기존 시험 둘을 고쳤습니다. `tests/test_c51_review_answers.py`의 예시 폴더의 필드 이름 시험은 함수 파일을 건너뛰고, `tests/test_c50_review_fixes.py`의 §8 행 시험은 공허함 행의 코드 칸에 더한 `function-vacuous`를 열쇠에 넣었습니다.

### PG-20: 양식을 새 컨셉으로(틴에이지 엔지니어링의 프로덕트 디자인 + 레트로 픽셀 영수증) (PR #190)

문서만 고쳤습니다. 검사기와 그 출력, 예시, 안내서는 그대로입니다.

- `docs/decisions.md`: 결정 258(playground의 양식)을 더하고, 결정 39의 상태를 "채택(일부 대체됨)"으로 고쳐 결정 258이 대신한 곳을 적었습니다. 결정 269(픽셀 글꼴은 영수증과 포인트에, 주 동작의 단추는 TE 제품의 느낌의 주황)를 더했고, 같은 PR에서 결정 270(goethe Admin 디자인 시스템)을 더해 결정 269의 상태를 "대체됨"으로, 결정 258의 상태를 "채택(일부 대체됨)"으로 고쳐 대신한 곳을 적었습니다. 소유자의 피드백 다섯과 여섯째로 결정 271(바탕을 가르지 않는 제목, 상태 표시창, 테 없는 입력 부품, 영수증이 나오는 움직임)을 더하고 결정 270의 상태를 "채택(일부 대체됨)"으로 고쳤습니다.
- `docs/work/claude-code.md`: 아래 문서 절의 변경입니다.

### C-56: 평가 반복 12바퀴의 반영(오류 셋, PR #194의 남은 질문 둘, 2단계의 "먼저 정할 것" 넷, 예제 셋) (PR #197)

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

### 묶음 전체

작업 문서의 상태 표: PG-20 `완료`, C-56 `완료`.

**약화.** 보증이 약해지는 변경입니다.

- PG-20: 글자 포함 검사의 알고 둔 예외(`KNOWN_FALLBACK`)에 고정폭 엔 대시(–, U+2013. 판권이 고정폭으로 싣는 Galmuri11 OFL 고지의 저작권 줄 "2019–2025")와 고정폭 ©(U+00A9. 같은 판권의 IBM Plex Sans KR OFL 고지의 저작권 줄)를 더해, 이 두 글자는 커밋된 글꼴에 없이 기기의 글꼴로 찍힙니다. 입력 부품(단추, 탭의 키, 고르는 칸, 입력 칸, 수 단추, 읽기 설정의 표지)의 테의 선을 없애(결정 271) 부품의 경계가 면에서 3:1 이상이라는 보증이 없어집니다(키와 패널 1.06:1, 어두운 지면 1.16:1, 파인 면과 패널 1.08:1과 1.17:1, 주황의 키와 그 키가 놓인 패널 2.64:1(어두운 지면 4.92:1). 부품의 꼴은 솟은 면과 파인 면의 그림자로만 보이고, 괘선과 표시등과 표시창의 3:1은 그대로입니다). 끈 단추와 끈 입력, 고칠 수 없는 칸(작업실의 뼈대)의 표시도 점선 테에서 면과 그림자가 없는 보조색 글로 바뀌어, 그 꼴은 글로만 보입니다(긴 뼈대는 칸의 끝에서 글이 잘려 보입니다). 작업실의 제목 패를 빼(결정 271의 여섯째 피드백) 틀과 견본의 탭 받침이 회색 패 대신 바탕 위에 놓여, 받침과 그 뒤의 면이 1.08:1(어두운 지면 1.17:1)에서 1.02:1(1.05:1)로 낮아집니다(받침의 꼴은 안쪽 그림자에 기댑니다)

## 0.3.4 (2026-12-19)

변경 조각 2개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### C-53: goethe 2의 2단계를 여는 문서(소유자의 답 결정 259~263과 2단계의 단위 나눔) (PR #192)

goethe 2의 2단계를 여는 문서 작업입니다(C-39가 1단계에 한 것과 같은 일). 문서만 고쳤고, 검사기, 시험, 적합성 사례, 예시 파일, 승인 기록은 고치지 않았습니다. 문법이나 의미를 새로 정하지 않았습니다.

#### 소유자의 답(2026-12-15)

`docs/decisions.md`에 결정 259~263을 더하고, 제안 문서 `docs/proposals/goethe-2-core-grammar.md`의 그 자리(8절, 16.4, 17.2, 부록의 덧붙임)에 적었습니다. 모두 소유자가 직접 정했고, 구현은 2단계의 단위가 합니다.

- 결정 259: 생애 주기 한 칸과 `reactions` 표의 한 사건에서 구문 짝만 받던 제한(`guard-pair`)을 2단계에서 없애고, 검사기가 탐색이 도달한 값마다 정확히 한 갈래가 성립하는지 봅니다. 결정 199의 다시 열 조건이 채워졌다고 적었고, PR #175의 남은 질문 3을 닫았습니다.
- 결정 260: 결과 타입이 `yes or no`인 정의의 부름은 필드처럼 `equals yes`, `equals no`로만 조건에 쓰고 맨 부름은 오류입니다. PR #171의 남은 질문 2, 3과 PR #175의 남은 질문 4를 닫았습니다.
- 결정 261: 새 꼴에서 받는 사건의 값의 이름이 문법의 낱말과 같으면 어휘의 오류입니다. 결정 212의 2의 "2단계 전에 다시 보기"를 닫았습니다.
- 결정 262, 263: 평가 반복 8바퀴의 8-2 (가)(엔티티 필드를 거치는 경로를 읽는 자리에서 받음)와 8-3 (나)(같은 칸의 `impossible since` 행을 짝으로 받음).
- PR #180의 남은 질문 64는 지금 그대로(결정 222)여서 새 번호 없이 결정 236의 다시 열 조건에 적었습니다.

#### 2단계의 단위(C-54)

제안 문서 17.3을 후보에서 작업으로 올렸습니다. 단위 여섯(가. 함수, 나. 결정표, 다. 생애 주기 한 칸과 `reactions` 표의 여러 갈래, 라. 식과 조건, 마. 판별 질문과 도구, 바. 전환)의 할 일, 선행, 맡는 파일, 완료 조건, 기존 적합성 사례의 기대 출력이 바뀌는 단위(다, 라, 바), 옛 꼴을 오류로 올리는 마지막 단위 바(결정 140), 판 번호의 올림(바의 조각만 `(가운데)`, 결정 130)을 적었습니다. 16.3의 "2단계를 구현하면서"의 발견 18, 19, 20, 22, 23의 나머지를 단위에 나눴고, 그 전에 소유자가 2단계에 싣기로 정한 것(1-3, 2-2 (가), 3-2 (가), 5-3 (가), 펼친 꼴을 보는 명령과 내보낸 사건의 차례, 번호표의 되돌림)을 단위에 넣었습니다(16.4의 둘째 표). 단위를 나누며 골라야 하는 것 셋(지시가 고르지 말라고 한 C-17·P-16을 맡을지와, 단위를 나누다 나온 결정 140을 2단계에 적용하는 법, playground를 고치는 범위(다와 바))은 고르지 않고 17.3의 "먼저 정할 것"과 PR 본문의 남은 질문에 권고와 함께 두었고, 17.3은 그 권고대로 적었습니다. 결정 260의 "예·아니오 값끼리의 견주기"에 정의의 부름끼리의 견주기(지금 받음)가 드는지도 남은 질문에 권고(지금처럼 받음)와 함께 두었습니다.

3-2 (가)(결정표의 칸에 한해 `between … inclusive`)가 결정 120의 "결정표의 칸에서는 오류"를 바꾸는 것을 결정 120과 제안 문서 10절, 15절의 표에 적었고, 결정 259가 2를 대신하는 결정 199의 상태를 `채택(일부 대체됨)`으로 고쳤습니다.

### C-55: 평가 반복 11바퀴의 반영(오류 셋, 11-1, 11-2, 11-3, PR #191의 남은 질문 4, 예제 넷) (PR #194)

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

### 묶음 전체

작업 문서의 상태 표: C-53 `완료`, C-54 `대기`, C-55 `완료`.

보증의 약화는 없습니다.

## 0.3.3 (2026-12-18)

변경 조각 3개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### C-50: 평가 반복 9바퀴의 반영 (PR #188)

소유자가 2026-12-06에 정한 평가 반복의 아홉째 바퀴(`main`의 `ae525e7`. 평가는 프로젝트 세션)의 반영입니다. 발견은 모두 버전 묶음 PR #187이 병합된 `ed15429`의 사본에서 먼저 다시 냈습니다(모두 그대로 났음). 문법과 의미를 다르게 정하지 않았고, 판정(통과와 실패, 종료 코드)은 바뀐 것이 없습니다. 기록은 `docs/reviews/2026-12-16-review-loop-9.md`입니다.

포화된 횟수를 읽은 판정의 알림입니다(오류 1, 2). 탐색은 사건의 횟수를 3에서 멈춰 세므로(`model.py`의 `CAP`), 표의 칸이 읽는 횟수로 정한 필드의 값, 내보낸 값, 행의 선택이 실제와 달라질 수 있습니다.

- lint의 `count-over-cap`이 `does`와 `emits` 칸이 읽는 횟수(꼴 `cell`)와 필드와 견준 횟수(꼴 `field`)에도 납니다. 가정이 상한 아래로 묶은 사건을 빼는 것은 행의 조건과 같습니다. `between … and <필드>`도 `at most <필드>`처럼 봅니다. lint가 표의 행을 가리키는 줄은 reactions 표의 행을 `reactions #n`으로 적습니다(예전에는 늘 `lifecycle #n`. `--json`의 `location.section`도 표의 이름).
- `공허함`, `조건이 정확히 하나만`, 기한의 오류, `test`의 불일치, `monitor`의 `발견`(요구한 출력이 없음, 진술에 없는 출력)이 포화된 횟수를 읽은 판정이면 줄 끝에 "포화된 횟수 … 을(를) 읽은 판정이라 실제 횟수로는 다를 수 있습니다"(기한은 불변식처럼 "… 성립할 수 있습니다")가 붙습니다(꼴 `saturated`). 불변식처럼 상한 없이 다시 걸어(C-48의 `saturated_reads`와 같은 길) 실제 횟수로는 판정이 달라질 때만 붙습니다. 공허함은 포화된 상태(앞의 쉰 개)에서 상한 없이 걸어 그 행이 쓰이는 걸음을 찾고(2만 걸음까지), `test`와 `monitor`는 같은 사건열을 상한 없이 걸어 진술의 기대가 구현이나 로그와 맞는지 봅니다. 포화된 횟수로 정한 필드의 값이나 행의 선택을 지나야 닿는 행과 걸음에도, 그 걸음 스스로는 횟수를 읽지 않아도 붙습니다(상한 있는 걸음과 없는 걸음이 처음 갈린 걸음이 읽은 횟수를 적음).
- `monitor`의 기한 위반과, 조건이 포화된 횟수를 읽어 "조건이 정확히 하나만"이 깨져 로그의 해석이 멈춘 줄(종료 코드 2)에도 같은 알림이 붙습니다. 포화로 난 것과 실제 횟수로도 나는 것이 같은 자리(상태와 사건, 기한)에 묶이면 실제로 나는 것을 알림 없이 보입니다(앞의 쉰 개에서 찾음). `questions`와 `test`의 앞 검사는 판정에 쓰지 않는 알림을 셈하지 않습니다.
- 담는 자리의 한계 확인이 포화된 횟수를 읽은 거짓 통과에는 [2/4]에 주의(`saturated`의 꼴 `limit`)가 실제 횟수로 한계를 넘는 시나리오와 함께 납니다(평가의 재현: 아홉 걸음에 값 6).
- `test`의 무작위 실행과 `monitor`를 상한 없이 걷게 하는 것은 소유자에게 묻는 중이라 하지 않았습니다(9-1).

판정이 그대로인 주의와 글입니다.

- 오류 3: 예시의 걸음이 타입의 한계를 넘어 그 걸음을 건너뛰면 그 예시 아래에 새 주의 `example-step-skipped`("E2: 9번째 걸음 Increment(c1) 에서 Counter(c1).value 의 값 6 이(가) Number 의 한계 0~5 밖입니다. 그 걸음은 상태를 바꾸지 않은 것으로 보고 expect 를 판정했습니다")가 납니다.
- 오류 4: `monitor`가 `impossible` 행에 닿은 걸음을 새 주의 `log-impossible-row`("… impossible 행에 닿아 아무 일도 일으키지 않았습니다. 진술은 이 걸음이 일어나지 않는다고 적었습니다. 판정에 넣지 않았습니다")로 적습니다.
- 오류 5: on 칸 끝의 쉼표(lifecycle 표의 `unknown-received`, reactions 표의 `row-name`)와 쉼표 없이 빈 in 칸(`unknown-state`)이 빈 이름을 찍는 대신 빈 항목이나 빈 칸이라고 말합니다. 그 줄은 표의 이름(`lifecycle #n`, `reactions #n`)을 적고 한 행에 한 번만 납니다. 쉼표 없이 빈 on 칸과 어느 사건도 싣지 않는 이름(오타)은 예전 글 그대로입니다. `resting:`의 꼴은 소유자에게 묻는 중이라 그대로입니다(9-2).
- 오류 6: `questions`가 필드 없는 인스턴스의 시나리오 옆에 빈 괄호(`[k1 의 주문 내용: ]`)를 붙이지 않습니다. 범위에 적지 않은 필드에 검사기가 둔 0이 타입의 한계나 값 밖이면 "필드 level 을(를) 적지 않아 검사기가 값 0 을 두었는데, …"라고 말합니다. 기호 `!=`, `≠`, `<>`의 안내가 `A is not B`입니다(수에서도 됨). 어댑터의 관찰 불일치 글이 JSON의 표기(`{"c1": 1.0}`, `true`, `null`)입니다. Python 클래스의 값은 예전 표기입니다.
- 오류 10: Python 클래스로 불러오는 동안 시간 제한에 걸린 `impl-timeout`(꼴 `loading`)이 그 까닭과 `tools/adapter_kit.py`와 같은 안내(어댑터 프로그램이면 다른 이름으로 두라. `docs/adapter-protocol.md` 1절)를 붙입니다. 처음 불러올 때만 붙고, 프로세스가 끝나 다시 띄울 때는 붙이지 않습니다. 가르는 법은 그대로입니다.
- 오류 11: Python 클래스도 어댑터처럼 새 프로세스 그룹으로 띄워(`adapter.Channel`), `impl-timeout`과 대조의 끝에 그 자식 프로세스까지 끝냅니다. 구현의 프로세스가 끝난 불일치는 적은 반례를 새 프로세스에서 한 번 다시 넣어 보고, 끝나지 않으면 "이 반례만 새 프로세스에 넣었을 때는 끝나지 않았습니다. 대조 사이에 남는 상태(전역 변수 따위)가 의심됩니다"를 붙입니다. 그 확인이 시간 제한에 걸리면 확인하지 못한 것으로 보고 불일치와 그 글을 그대로 둡니다(종료 코드 1). 어댑터의 길은 그대로입니다.

문서와 시험입니다.

- 오류 7: `tests/test_c48_review_fixes.py`와 `test_c49_review_fixes.py`의 예시 폴더 시험이 장부(`.goethe-evidence.json`)처럼 점으로 시작하는 파일을 빼고 견줍니다.
- 오류 8: `guide-human.md` 8절이 번호가 겹친 예시는 읽을 때의 오류(종료 코드 2)라 `check`와 `diff`가 거기서 멈춘다고 적습니다.
- 오류 9: 결정 248의 9를 "한 요청에 여러 걸음을 싣지 않는다. `handle`과 `observe`의 두 줄은 함께 보낼 수 있다"로 고쳤습니다(뜻은 그대로). `adapter-protocol.md` 2절에 `\r\n`으로 끝난 답도 받는다고 적었습니다(지금 동작 그대로).
- 오류 2의 글: `guide-human.md` 12절의 "기한에는 붙지 않습니다"와 `guide-ai.md` 10절의 "사건의 횟수.", 제안 문서 11절의 "횟수."를 맞추고, `guide-ai.md` §8의 생성 구간에 새 코드 둘과 포화된 판정의 할 일, 빈 항목의 할 일을 적었습니다(줄 수는 그대로).
- 시험: `tests/test_c50_review_fixes.py`와 적합성 사례 `c50-*` 열일곱(고정 자료 `tests/fixtures/c50/`). 고친 동작을 지키는 시험과 사례는 `ed15429`의 사본에서 모두 실패하는 것을 보았습니다. 독립 검토(에이전트 여덟)가 찾은 것도 고쳤고, 그 시험은 검토 전의 초안에서 실패하는 것을 보았습니다(초안이 이미 바르게 하던 것을 지키는 둘은 `ed15429`에서). 그 가운데 이 작업이 들였다가 고친 회귀를 막는 셋(쉼표 없이 빈 on 칸, 오타, 다시 띄울 때의 글)은 `ed15429`에서도 통과합니다. 판정과 종료 코드는 그대로이고 출력의 글만 바뀐 기존 적합성 사례 서른둘(§8의 할 일의 문장이 `repairs.allowed`에 더해진 JSON 서른하나, 빈 괄호가 빠진 `c06-approval-questions`)의 기대 출력을 다시 찍었습니다. 바뀐 글을 박아 두던 기존 시험 여섯(`tests/test_c18_adapter.py`의 관찰 값을 보는 둘, `test_c49_review_fixes.py`의 기호 비교와 빈 in 칸, `test_c37_answers.py`의 적지 않은 필드, `test_c48_review_fixes.py`의 `guide-ai.md`의 `saturated` 행)을 고쳤습니다(빈 in 칸의 시험은 이름도 `test_a_blank_in_cell_says_it_is_blank`로).

### C-51: 평가 반복 9바퀴의 소유자의 답(9-1, 9-2, 장부의 음수, 예제 셋) (PR #189)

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

### C-52: 평가 반복 10바퀴의 반영(오류 일곱, 10-1, 10-2, PR #189의 남은 질문 5, 예제 넷) (PR #191)

평가 반복 10바퀴(`main`의 `5d0646d`를 프로젝트 세션이 평가)의 오류 일곱과, 소유자가 2026-12-16과 12-17에 답한 설계 변경 10-1, 10-2와 PR #189의 남은 질문 5, 예제 넷을 넣었습니다(결정 254~257. 넷 모두 소유자가 직접 정함). C-51(PR #189)이 병합된 `main`의 `3dd7c59` 위에서 했고, 발견은 모두 먼저 그 사본에서 다시 냈습니다(모두 그대로 났음). 처리는 짧은 기록 `docs/reviews/2026-12-17-review-loop-10.md`에 있습니다.

판정이나 종료 코드가 바뀐 것입니다.

- 오류 1: 범위를 읽을 때 생애 주기 대상의 목록 항목의 이름을 늘 `Stock`에서 찾던 것을, 이 기능이 평가하는 식(행, 불변식, 기한, 예시와 거기서 부르는 정의, 행이 내보내는 사건의 효과)의 `<엔티티> of <경로>`가 실제로 찾는 엔티티에서 봅니다. 경로 앞의 엔티티는 적힌 타입(정의의 매개변수의 타입, `for every`·`for some`·`sum of`가 도는 모음의 엔티티)으로 정하고, 그것을 모를 때만 변수의 이름으로 봅니다. `check`, `test`, `questions`, `diff`와 승인 기록 명령(`tools/write_approval.py`)이 같은 길입니다. 그래서 재고를 `Shelf`로 부르는 묶음 출고(예제 49)의 범위가 종료 코드 2에서 0이 되었고, 없는 이름은 `unknown-stock`의 꼴 `entity`("범위 small 의 Batch b2 이(가) 범위에 없는 Shelf C 을(를) 가리킵니다", 종료 코드 2)입니다. 대상이 `Order`이고 찾는 엔티티가 `Stock`이면 예전 글 그대로입니다. 언어 안내서 3장의 꾸러미처럼 `sku`가 아닌 이름 필드로 찾는 범위의 없는 이름은 이제 읽을 때 잡힙니다(예전에는 정의가 찾을 때 비로소 오류). 찾지 않는 이름 필드는 보지 않습니다(위의 약화).
- 오류 2: `monitor`가 `handled by`로 넘긴 칸으로 간 받는 사건을 가정의 판정(`only after`, `at most N in total`)에만 따로 셉니다. 그래서 그 사건으로 가정을 깬 로그가 "가정과 기한이 지켜졌습니다"(종료 코드 0, `monitored` 증거)에서 "가정 A1 이(가) 깨진 것이 관측되었습니다"(종료 코드 1)가 되었습니다. 거꾸로, 넘긴 칸으로 간 사건을 `only after`의 앞 사건으로도 세므로, 그 뒤에 온 사건을 "가정 A2 이(가) 깨진 것"(종료 코드 1)으로 내던 로그는 지켜진 것(종료 코드 0, `monitored` 증거)이 됩니다(앞 사건은 실제로 왔으므로 거짓 경보를 없앤 것. 고정 자료 `tests/fixtures/c52/after/`). 넘긴 칸이 상태를 그대로 두는 것(결정 188의 3), 식의 `count of`의 값, `check`의 탐색과 판정은 그대로입니다. 저장소의 기능을 같은 폴더의 범위, 로그, 구현과 짝지은 5789가지를 고치기 전과 뒤의 검사기로 견주어, 종료 코드가 바뀐 것은 오류 1의 예제 49 하나뿐임을 보았습니다(`monitor`의 결과가 바뀐 로그는 없었음. 이 반영의 고정 자료 `tests/fixtures/c52/`는 뺌).
- 오류 3: `drop` 없는 가정이 깨진 사건이 `impossible` 행, 넘긴 칸, 행이 없는 칸에 닿아도 `if broken`의 경보를 기대합니다. 예전에는 경보를 잊어 그 경보를 "진술에 없는 출력"으로 함께 냈습니다(종료 코드는 둘 다 1).
- 오류 5: Python 클래스의 구현(`implhost`)이 띄운 자식이 답의 관을 쥐어도, `ImplProcess`가 어댑터의 `Channel`과 같은 읽기로 답을 받아 구현의 프로세스가 끝난 것을 곧 "구현의 프로세스가 끝났습니다 (종료 코드 N)"의 불일치(종료 코드 1)로 냅니다. 예전에는 600초 뒤 `impl-timeout`(종료 코드 2)이었고 자식이 setsid 하면 명령이 끝나지 않았습니다. 나란히 240번 돌리는 `c01-demo-4-test-buggy`를 다섯 번 돌려(1200번) 표준 오류의 `Exception in thread Thread-1 (_read)`가 `3dd7c59`에서 3번, 고친 뒤 0번이었습니다(출력이나 종료 코드가 기대와 다른 것도 0번).
- 결정 256(PR #189의 남은 질문 5의 답): `observes`의 `received`, `emitted`, `state` 줄의 쉼표 앞뒤의 빈 항목과 빈 `state :`가 읽을 때의 오류 `observes-empty`(꼴 `received`, `emitted`, `state`, `state-blank`. 종료 코드 2)입니다. 예전에는 말없이 받아 통과했습니다(종료 코드 0). 글은 in 칸과 on 칸, `resting:`의 빈 항목의 글에 맞췄습니다. `state : none`은 그대로 받습니다. `received :`나 `emitted :` 뒤가 통째로 빈 줄은 예전 그대로 받습니다(PR의 남은 질문). 저장소의 진술에는 이런 줄이 없었습니다.

판정은 그대로이고 글이나 진단이 바뀐 것입니다.

- 오류 4: 포화된 횟수를 읽은 조건 탓의 `negative-reached`("값이 정해지지 않음")에 다른 줄과 같은 다시 걷기로 꼴 `saturated`의 알림("포화된 횟수 … 을(를) 읽은 판정이라 실제 횟수로는 값이 정해질 수 있습니다")을 붙이고, 포화가 아니어도 그 걸음의 행 번호를 자리(`lifecycle #1`, `--json`의 `row`)에 적습니다. 조건을 평가하다 값이 정해지지 않은 걸음(조건이 부르는 정의의 값이 한계 밖)은 그 조건의 행입니다. `guide-ai.md` §8의 그 행에 같은 할 일을 더했습니다.
- 오류 6: `audit`이 다시 돌리는 `test`를 새 프로세스 그룹으로 띄우고, 시간 제한에 걸리면 그룹에 SIGTERM을 보내 그 `test`가 구현까지 치우게 한 뒤 10초 안에 끝나지 않으면 SIGKILL로 그 그룹과, 그 `test`의 자식 가운데 그룹 밖의 것(새 세션의 `implhost`)의 그룹을 끝냅니다(`/proc`이 있는 곳). 바깥 제한을 안쪽 제한(600초)보다 긴 1200초로 두었습니다. 예전에는 같은 600초라 안쪽 `test`만 끝내고 `implhost`를 남겼습니다. 새 그룹의 `test`에는 `audit`의 그룹에 온 신호가 닿지 않으므로, `audit`이 SIGTERM, SIGHUP, Ctrl-C로 끝날 때도 어댑터처럼 그 `test`를 같은 길로 끝냅니다(`adapter.LIVE`). 그 신호가 `test`를 띄우는 중에 와도 어댑터처럼 표에 넣은 뒤에 처리합니다. 읽지 않는 표준 오류는 관으로 받지 않아, 구현이 띄운 새 세션의 자손이 그것을 쥐어도 통과한 `test`를 기다리지 않습니다.
- 오류 7: 모르는 사건의 줄(`unknown-received`)을 행이 묶은 상태마다가 아니라 행마다 한 번 내고, on 칸의 사건 이름이 `observes`에 없으면 그 줄을 그 행의 이름 오류보다 먼저 냅니다.
- 결정 254(10-1의 답 (나)): 한 행이 묶는 칸 가운데 탐색이 닿지 않은 칸이 있으면 `check`가 주의 `unreached-cells`("lifecycle #1: 이 행이 묶는 칸 가운데 상태 Frozen 에서 사건 Increment 에는 탐색이 닿지 않았습니다. 그 칸의 동작은 확인하지 않았습니다")를 내고, `audit`이 '이 단위가 기대는 것'에 "닿지 않은 칸"(`--json`의 `reliance.unreached_cells`)을 적습니다. reactions 표의 칸은 받는 사건 하나라 사건만 적습니다("reactions #5: 이 행이 묶는 칸 가운데 사건 Poke 에는 …", `--json`의 `state`는 `null`). 판정과 종료 코드는 그대로입니다. 통째로 닿지 않은 행은 예전처럼 공허함(전이와 `ignored` 행)이거나 말이 없습니다(넘긴 행. PR의 남은 질문). 그런 칸이 없는 기능의 출력은 `--json`까지 그대로입니다. 저장소에서는 예약 기능 넷(`tests/fixtures/booking/`과 goethe-playground의 `research/generalized-examples/booking/`의 `reserve_room`, `rr_missing`)의 13행에 붙었고, 적합성 사례가 다른 폴더의 범위와 짝짓는 고정 자료 `guard_overlap`(12행)과 `timer_and_assumption`(6행과 12행)에도 붙었습니다. `guide-ai.md` §8의 `공허함` 행에 할 일을 더했습니다.
- 결정 255(10-2의 답 (다)): 문법은 그대로 두고 `guide-ai.md` §6과 `guide-human.md`의 `handled by` 행에 "한 생애 주기의 전이 행은 한 기능에 둔다. `handled by`는 이 기능의 탐색이 닿는 칸에서 끝나는 것만 넘긴다"를 적었습니다.

예제입니다(결정 257). 소유자가 2026-12-16에 수 타입의 한계와 범위의 값을 원고 그대로 확인한 예제 47(마이너스 통장, `overdraft/`), 48(이중 결재, `signoff/`), 49(묶음 출고, `depot/`), 50(알람 미루기, `bedside/`)을 `docs/proposals/goethe-2-examples/`에 넣었습니다. 줄 맞춤과 머리 주석만 다듬었고, `check`가 지시의 수(상태·전이 81/648, 18/72와 `Duplicate`의 포화의 주의 하나, 5/20, 9/27)로 통과합니다. 알람 미루기에는 읽을 때의 lint의 주의(I3의 `equals` 비교가 포화된 횟수를 읽음) 하나가 함께 납니다. 묶음 출고는 오류 1을 고친 뒤에 통과합니다. 예제 51은 넣지 않았습니다. 예시는 서른입니다.

문서입니다.

- `docs/decisions.md`: 결정 254~257, 색인, 결정 번호의 범위(제안 문서의 머리도), 결정 251의 대체 관계와 색인과 본문의 상태(`채택(일부 대체됨)`).
- `guide-ai.md` §6의 한 문장(결정 255)과 §8의 생성 구간(새 코드 둘, 새 꼴, `값이 정해지지 않음`과 `공허함` 행의 할 일, `공허함` 행의 결과와 뜻에 결정 254의 주의, `범위 … 에 없는 주문` 행의 결과에 `범위에 없는 <엔티티>`). 줄 수는 그대로입니다.
- `guide-human.md`의 `handled by` 행, 언어 안내서 3장 7절의 꾸러미의 문장, 5장의 `state` 줄의 설명(결정 256), 부록 라 4절(`observes`의 빈 항목과 꾸러미의 줄의 상자와 문장. 상자와 표의 칸의 수는 그대로). 치트북(`docs/cheatsheet.md`)의 `observes`의 `received`, `emitted`, `state` 행에 빈 항목의 오류(결정 256).
- `docs/proposals/goethe-2-examples/README.md`의 제목과 표와 수(예제 넷), `goethe-2-core-grammar.md`의 상태 줄의 예시 수(C-49 뒤로 스물셋에 머물던 것을 서른으로).
- 짧은 기록 `docs/reviews/2026-12-17-review-loop-10.md`(새로).

시험입니다. `tests/test_c52_review_fixes.py`(시험 마흔일곱)와 적합성 사례 `c52-*` 스물넷(고정 자료 `tests/fixtures/c52/`. 지시가 준 `KitchenFlow`의 배달 시험 자료가 `delivery/`)입니다. `3dd7c59`의 검사기에 이 반영의 문서, 예제, 고정 자료를 얹으면 시험은 서른둘이 실패하고, 그대로인 동작을 지키는 열하나와 문서와 예제를 보는 넷이 통과합니다. 사례는 스물이 실패하고, `state : none`과 예제 셋이 통과합니다. 기대 출력이 바뀐 기존 사례는 스물여섯입니다(종료 코드는 모두 그대로. 오류 4의 행 번호와 할 일로 열여섯, 결정 254의 주의로 다섯, `공허함` 행의 할 일로 일곱, 둘은 겹침. 목록은 `tests/README.md`의 C-52 절). 예시의 수와 §8의 `공허함` 행의 코드 칸을 박아 둔 기존 시험 셋(`tests/test_c51_review_answers.py`의 둘, `tests/test_c50_review_fixes.py`의 하나)을 고쳤습니다.

이전 평가의 실험을 다시 돌린 것입니다. 적합성 사례 `c50-*`, `c51-*`와 `tests/test_c50_review_fixes.py`, `tests/test_c51_review_answers.py`를 이 반영 위에서 돌렸습니다(모두 통과).

- 닫힘: 10바퀴의 오류 1~7, 10-1, 10-2, PR #189의 남은 질문 5, 예제 넷. 9바퀴의 반영(C-50)이 넘긴 D1-3(오류 6), D1-4(오류 5), S-6의 `check` 쪽(오류 4), T-9의 모르는 이름의 겹침(오류 7의 가)도 닫혔습니다.
- 열림: 9바퀴의 오류 1의 a, b와 오류 2(탐색이 아직 상한 3으로 걸어 알림 그대로), 오류 3을 오류로 올리는 것, 어댑터의 길의 끝난 불일치를 새 프로세스로 다시 확인하는 것.

### 묶음 전체

작업 문서의 상태 표: C-50 `완료`, C-51 `완료`, C-52 `완료`.

**약화.** 보증이 약해지는 변경입니다.

- C-52: 범위의 목록 항목에서 이 기능이 평가하는 어느 식도 `<엔티티> of <경로>`로 찾지 않는 이름 필드(`sku` 따위. 기능이 부르지 않는 정의만 찾는 것도)는 그 이름이 범위에 없어도 더는 거절하지 않는다(예전에는 필드 이름이 `sku`이면 늘 `Stock`에서 찾아 거절. 저장소의 진술에서 판정이 바뀐 것은 없음)

## 0.3.2 (2026-12-16)

변경 조각 2개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### C-18: 어댑터 프로토콜 (PR #185)

Python이 아닌 구현을 대조하는 어댑터 프로토콜 `jsonl 2`를 넣었습니다. 소유자가 2026-12-04에 정한 대로 goethe 2의 기록 형식 2판 위에 지었습니다(결정 105). 문법과 의미는 그대로이고, `.py` 구현의 대조와 기존 적합성 사례의 기대 출력도 그대로입니다. 프로토콜의 꼴에서 사람이 골라야 하는 것(요청과 답의 이름과 필드, 2판과 발견 9가 정하지 않은 시간과 방향의 쓰임, 예시 구현의 언어)은 가장 좁은 꼴로 두었고, 그 PR의 남은 질문에 권고안과 함께 적었습니다.

- 프로토콜(`docs/adapter-protocol.md`, `docs/design.md` §11): `test --impl`에 준 파일이 Python이 불러올 확장자(`.py`, `.pyc` 따위)로 끝나지 않으면 검사기가 그 파일을 프로그램으로 띄웁니다(실행 권한과 첫 줄의 `#!`, 인자 없음, 새 임시 폴더에서). 표준 입력으로 요청 한 줄을 보내고 표준 출력에서 답 한 줄을 받습니다. 요청은 `{"v": 2, "op": "reset", "world": {…}}`, `{"v": 2, "op": "handle", "record": <받은 사건의 줄>}`, `{"v": 2, "op": "observe"}`이고, 답은 `{"v": 2, "op": "reset"}`, `{"v": 2, "op": "handle", "records": [<내보낸 사건의 줄>, …]}`, `{"v": 2, "op": "observe", "state": {"<엔티티>.<필드>": {"<인스턴스>": <값>}}}`입니다. 사건의 줄은 기록 형식 2판의 줄입니다(결정 125, 136, 191, 193, 208). 받은 줄은 선언된 값을 모두 싣고, 내보낸 줄의 `seq`는 받은 줄의 `seq`에 잇고 `t`는 받은 줄의 `t`와 같습니다. 그래서 한 세션이 주고받은 줄을 모으면 그대로 `monitor`가 읽는 로그입니다. 어댑터의 표준 오류는 검사기의 표준 오류로 그대로 나갑니다.
- 검사기 쪽 클라이언트(`prototype/goethe_lang/adapter.py`): 판정은 Python 클래스와 같습니다(전수 대조와 무작위 실행, 가장 짧은 반례, 증거를 어댑터 파일의 해시에 묶음, `audit`이 다시 돌림, 시간 제한). 내보낸 줄은 `monitor`가 로그를 읽는 법으로 읽고, 관찰한 값은 꼴까지 견줍니다(수 필드의 `1.0`은 `1`이 아님). 프로토콜을 어긴 답은 그 걸음의 불일치(`test-mismatch`의 새 조각 `protocol`)이고, 띄우지 못하거나 첫 `reset`에 프로토콜대로 답하지 못하면 `impl-load`(새 조각 `exec`), 답하지 않으면 `impl-timeout`입니다. 검사기가 담지 못하는 답(너무 깊게 중첩된 JSON, 짝 없는 서로게이트)도 프로토콜 어김이고, 시나리오의 첫 사건을 넣기 전의 `reset`에서 끝난 어댑터는 그렇게 적습니다(새 조각 `exited-reset`). 검사기는 그 프로세스를 다 쓰면 주고받던 걸음 하나를 마치고 표준 입력을 닫아 1초까지 기다린 뒤 끝내고, 끝낼 때는 어댑터가 띄운 프로세스도 함께 끝냅니다(POSIX에서는 새 프로세스 그룹으로 띄움). 검사기가 Ctrl-C나 `SIGTERM`, `SIGHUP`으로 멈출 때도 어댑터를 끝냅니다. 어댑터는 검사기가 띄운 그 프로세스이고, POSIX에서는 그 프로세스가 끝난 것을 보면 그때 표준 출력에 와 있던 것까지만 읽고, 그 자식이나 그룹을 떠난 자손이 표준 입출력을 쥐고 있어도 기다리지 않습니다. 새 진단 코드는 없어 `guide-ai.md` §8의 표는 그대로입니다.
- 어댑터 적합성 키트(`tools/adapter_kit.py <기능> <어댑터> [--world <범위>]`): 진술과 같은 일을 하는지가 아니라 프로토콜을 지키는지를 여섯 항목(띄우기와 `reset`, `observe`의 꼴, `handle`의 꼴, `seq`의 이음, `reset` 뒤 같은 답, 끝내기)으로 봅니다. 관찰의 꼴은 처음 관찰과 걸음마다의 관찰에서 모두 봅니다. `goethe.py test`가 Python 클래스로 불러올 파일(`.py`, `.pyc` 따위)은 어댑터로 보지 않고 종료 코드 2로 알립니다. 키트가 Ctrl-C나 `SIGTERM`으로 멈출 때도 어댑터를 끝냅니다. POSIX에서는 끝내기 항목이 어댑터의 자식이 표준 출력을 쥐고 있어도 기다리지 않습니다. 진술과 같은 일을 하는지는 `goethe.py test`가 봅니다.
- Python이 아닌 예시 구현: `adapters/cart_quantity.js`(Node.js, 표준 라이브러리만. 범위 파일에 적지 않은 수량은 0으로 둠). 장바구니 수량(`docs/proposals/goethe-2-examples/basket/`)을 구현하고, `tests/fixtures/c44/impl/cart_impl.py`와 같은 120030건의 대조와 키트를 통과합니다.
- 시험: `tests/test_c18_adapter.py`(82개. Node.js가 없으면 셋, Python 3.13 전에는 하나를 건너뜀)와 적합성 사례 `c18-*` 여섯(고정 자료 `tests/fixtures/c18/`). 기존 사례의 기대 출력은 다시 찍지 않았습니다.
- 문서: `docs/guide-ai.md` §7의 첫 단락과 §10의 "다른 언어의 구현"(줄 수는 그대로), `docs/design.md` §11의 마지막 항목, `README.md`의 구현 접점 단락, 최상위 `README.md`의 "지금 되는 것과 되지 않는 것", 제안 문서의 5절·17.2의 할 일 9·17.6의 C-18 항목, 언어 안내서 부록 라(`docs/language/appendix-d-limits.md`) 1절 표의 어댑터 두 행(행과 칸의 수는 그대로. "다른 언어의 구현"은 다음 행의 프로토콜을 받는 프로그램으로 붙는다고, "어댑터 프로토콜"은 jsonl 2만 있고 언어마다의 어댑터나 생성기는 없다고 고침), `tests/README.md`의 그 절.

### C-49: 평가 반복 8바퀴의 반영 (PR #186)

소유자가 2026-12-06에 정한 평가 반복의 여덟째 바퀴(`main`의 `ace0e5d`. 평가는 프로젝트 세션. 2026-12-15에 C-18 뒤의 `abcd449`에서 오류 2, 4, 7을 다시 확인)의 반영입니다. 검사기와 문서와 예제를 한 PR로 반영했고, 발견은 모두 `abcd449`의 사본에서 먼저 다시 냈습니다(이미 고쳐져 나지 않는 것은 없었음). 문법과 의미는 소유자가 2026-12-15에 직접 정한 둘(8-4 (가), 8-1 (가))을 빼고는 다르게 정하지 않았습니다. 기록은 `docs/reviews/2026-12-15-review-loop-8.md`입니다.

판정이나 종료 코드가 바뀐 것은 다섯입니다.

- 8-4 (가)(결정 246): lifecycle 머리줄의 `resting:`에 적은 모르는 상태(`unknown-state`의 꼴 `resting`)와 `define`의 결과 타입 뒤에 덧붙은 글(`define-form`의 조각 `trailing`)이 읽을 때의 오류입니다. 받던 글의 종료 코드가 0(또는 1)에서 2로 바뀝니다. 저장소의 진술에는 걸리는 것이 없었습니다.
- 8-1 (가)(결정 247): 예시의 `expect`는 `trace`를 상한 없이 걸어 센 횟수로 평가합니다(`explore.run_example`이 `Model.uncapped()`로 걸음). counter의 `Increment(c1)` 네 번 뒤 `(count of Incremented(c1)) equals 4`가 통과하고 `equals 3`이 충돌입니다. 탐색(`always`, `within`)의 포화는 그대로이고, 예시의 `expect`에는 포화의 주의(`count-over-cap`)가 붙지 않습니다. 예시를 쓰는 `questions`와 `diff`도 같은 함수를 씁니다. 저장소의 예시가 있는 진술(goethe-lang의 시험 자료, 문서, 시제품, 연구와 goethe-playground의 틀, 연습, 연구, 원고의 기능과 범위의 짝 1125개)에서 판정이 바뀐 것은 없습니다. 예시가 없는 기능까지 넓혀 모든 기능을 같은 폴더의 범위 파일과 어휘 파일마다 짝지어(5079가지) 견주어도, 판정이 바뀐 것은 오류 1의 기존 사례(`c03_untracked_count.goethe`)뿐이었습니다.
- 오류 1과 3: 지금 종료 코드 2로 멈추던 글이 판정을 받거나, 판정을 받던 글이 읽을 때의 오류가 됩니다. 표의 `when`, `does`, `emits` 칸에만 쓴 `count of <사건>`은 이제 모형이 세어(`model.py`의 `table_exprs`) "횟수를 추적하지 않는 사건"(`untracked-count`, 종료 코드 2)으로 멈추지 않고 판정을 받습니다. 기존 사례 `c03-json-untracked-count`가 종료 코드 2에서 0이 되었습니다. `does`와 `emits` 칸, 내보내는 사건의 어휘 `effect:`가 `observes`에 없는 사건을 세면 `when` 칸처럼 `count-unknown-event`의 주의가 납니다(그 횟수는 늘 0). 세는 사건은 글에서 모으므로, 탐색이 평가하지 않는 칸의 횟수도 상태를 늘려 상태의 수와 포화의 주의가 달라질 수 있고, `--max-states`가 빠듯하면 통과하던 글이 그 상한에 걸릴 수 있습니다. 기본 한계에서 판정이 바뀐 것은 종료 코드 2로 멈추던 글입니다. `expect`의 경로에 다시 붙인 `.필드`(`c1.value.zzz`)는 그 예시의 충돌(종료 코드 1)이 아니라 결정 223의 오류(`example-expect`의 조각 `value-path`와 `ref-path`, 종료 코드 2)이고, 평가되지 않는 자리에 있어도 오류입니다.
- 오류 2: 표의 대상 인스턴스의 `id`를 그 이름과 견주면 늘 거짓이었습니다. `equals`와 `is not`이 인스턴스(엔티티와 이름의 짝)와 이름의 글을 이름끼리 견줍니다(`model.py`의 `same`). 짝은 대상의 인스턴스 이름, 모음을 도는 변수, `<엔티티> of <경로>`로 찾은 인스턴스이므로, 대상이 아닌 엔티티의 모음을 도는 변수와 이름의 비교(`for every d in drawers: d equals d1`은 예전에 늘 거짓, `s is not A`는 늘 참)와 찾은 인스턴스와 이름의 비교(`(drawer of machine.drawer) equals d1`은 예전에 늘 거짓)의 판정도 바뀝니다. 다른 엔티티를 가리키는 필드의 값(`machine.drawer equals d1`)은 예전에도 이름끼리 견주어 그대로입니다.
- 오류 10(결정 249. 결정 245의 4를 대신함): `test`의 음수 `--walks`와 `--length`는 위 한계와 같은 자리(`cli.py`의 `_AtMost`)에서 인자 오류(종료 코드 2. 명령줄에서는 argparse의 usage, `--json`과 `goethe.run()`에서는 `bad-arguments`)입니다. 0은 받고, 결과 줄이 "무작위 실행을 하지 않아(--walks 0 --length 10) 감사는 이 증거를 tested 로 치지 않습니다"라고 말합니다.

판정이 그대로인 고침입니다.

- 오류 6: 모음의 자리에 쓴 모르는 이름 뒤에 `in <상태>`가 와도 `unknown-name`에 모음 이름의 규칙이 붙습니다.
- 오류 7(글만): `check`의 머리줄이 "(어휘 V, 범위 W: 대상의 인스턴스 N개)"이고(JSON의 `world`의 열쇠는 그대로), 타이머 탈출의 오류가 "(인스턴스 c1)", `test`의 통과 출력의 "위임 D1(예약 사건의 순서)…" 줄이 "사건의 차례: 한 걸음에 내보낸 사건은 차례를 보지 않고 견주었습니다", `reactions` 표의 진단 둘이 그 표의 이름입니다(JSON의 `params`에 `table`).
- 오류 8: `audit`가 조건 행이 하나뿐인 칸을 "구문으로(G와 not G)"가 아니라 "탐색으로(도달한 값에서 조건이 늘 성립)"(다시 만든 `checked` 증거가 없으면 "탐색하지 않음(…)")라고 적습니다.
- 오류 9: 멈춤 셋을 한 줄로 바꿨습니다. UTF-8이 아닌 로그는 `file-encoding`의 꼴 `log`, 목록을 읽을 수 없는 폴더는 `file-unreadable`의 꼴 `folder`(둘 다 종료 코드 2), 받는 쪽이 먼저 닫힌 출력은 표준 오류 한 줄(종료 코드는 그 명령의 것. 표준 오류도 같은 관이면 그 줄도 버림)입니다. 괄호를 수백 겹 겹친 식의 `RecursionError`는 goethe-playground의 시험이 그 멈춤을 본보기로 박아 두어 고치지 않았습니다(PR의 남은 질문).
- 오류 11(글만): 빈 `owner:`(다음 키를 붙여 쓴 `owner:  grammar:2`도)는 "(빈칸)", 기호 비교(`<=`, `==`, `>=` 따위)는 그 낱말(`at most`, `equals`, `at least`)을(표에 없는 `=<`, `=>`는 예전 글), `in` 칸 끝의 쉼표는 빈 항목을(쉼표 없이 빈 칸은 예전 글), 범위의 콜론 없는 인스턴스 줄은 콜론을 넣은 꼴(`world-syntax`의 꼴 `colon`)을 알립니다.
- 오류 12: `guide-ai.md`의 경로 문법 줄을 지금 받는 꼴(`<이름> | <이름>.<필드>`)로 고치고, 다른 엔티티의 필드를 읽는 길(어휘에 정의를 두고 `<엔티티> of <경로>`를 인자로 넘김. `room(drawer: drawer of machine.drawer)`)을 그 아래와 치트북, 제안 문서 부록, 언어 안내서 11장에 적었습니다. `machine.drawer.total`의 `unknown-field`(꼴 `path`)가 그 길을 알립니다. 경로를 잇는 꼴은 소유자가 2단계에 두어(8-2) 받지 않습니다.
- 오류 13: `monitor`가 표에 행이 없는 받는 사건을 새 주의 `log-no-row`(꼴 `reactions`, `lifecycle`)로 적습니다. 판정은 그대로입니다.

그 밖의 것입니다.

- 예제 다섯: 소유자가 2026-12-15에 값을 확정한 1단계 꼴의 예시(37 다이얼 금고 `safe/`, 39 비밀번호 잠금 `access/`, 40 수량 할인 견적 `pricing/`, 41 지갑의 두 주머니 `bank/`, 32 스톱워치 `watch/`)를 `docs/proposals/goethe-2-examples/`에 넣었습니다(결정 128). 다섯 모두 원고 그대로 `check`를 지시의 상태·전이 수(5/20, 64/192, 1/5, 12/96, 11/44)로 통과합니다. 스톱워치의 사건 `Stopped`는 소유자가 정한 대로 `Halted`입니다. 수량 할인 견적의 2행의 `since guard`가 실제 까닭이 아니라 검사기가 요구하는 근거라는 것을 README에 적었습니다.
- 결정 기록: 결정 246, 247(소유자가 직접 정함), 248(C-18의 PR #185의 남은 질문 1~14를 그 권고대로 정함. 소유자가 2026-11-25에 프로젝트 세션에 맡김), 249(오류 10의 지시)를 더했습니다. 결정 12의 확인 방법을 C-18이 구현한 대로 고치고, 결정 193, 194, 195, 208의 다시 열 조건에 C-18이 닿았으나 다시 열지 않았다는 줄을 하나씩 적었습니다. `docs/adapter-protocol.md`의 "소유자가 아직 고르지 않은 것" 두 곳이 결정 248을 가리킵니다.
- 문서: `guide-ai.md`(§8의 생성 구간에 `log-no-row`, 경로의 문법, 예시의 기대, 포화의 행. 줄 수는 그대로), `guide-human.md`와 `README.md`의 포화의 문장, 치트북의 두 행, 언어 안내서 6장 9절(그 절만 `when` 칸의 횟수를 "다른 곳이 이미 세고 있을 때만"이라 적었음)과 출력을 옮긴 글(01, 03, 08, 11, 12장, 부록 라), 제안 문서의 상태 줄과 11절의 "횟수."와 부록의 `Path`의 단서, `prototype/demo_output.txt`.
- 시험: `tests/test_c49_review_fixes.py`(77개)와 적합성 사례 `c49-*` 서른하나(고정 자료 `tests/fixtures/c49/`). 고친 동작을 지키는 쉰넷은 `abcd449`의 사본에서 모두 실패하는 것을 보았습니다. 판정과 종료 코드는 그대로이고 출력의 글만 바뀐 기존 적합성 사례 백 개(머리줄 일흔아홉, `audit`의 짝 없는 칸 아홉, `test`의 사건의 차례 일곱, 타이머 탈출 여섯, 표의 진단의 `params` 하나. 둘이 겹침)와 판정이 바뀐 `c03-json-untracked-count`의 기대 출력을 다시 찍었습니다. `tests/test_c48_review_fixes.py`의 다섯(탐색이 걷지 않은 길의 예시, 상한을 넘겨 센 예시의 주의, 읽지 못하는 로그의 여는 자리, `RunLimitTest`의 음수의 `--length`와 결정 245의 상태. 탐색 밖에서 멈추는 다시 걷기는 `fixtures/c49/offpath-halt/`로 옮겨 지킴)과 `tests/test_c05_constructs.py`의 둘(예시의 `expect`에서 보던 `between`의 포화의 주의를 불변식으로 옮김)을 바뀐 동작에 맞췄고, `tests/test_diagnostics.py`는 `untracked-count`를 닿지 않는 코드로 옮겼습니다.

이번 바퀴의 발견 가운데 오류 1~3, 6~8, 10~13과 오류 9의 셋, 8-1과 8-4(오류 4, 5)가 이 PR로 닫혔고 예제 다섯을 넣었습니다. 8-2 (가)와 8-3 (나)는 소유자가 2단계에 두었습니다. 7바퀴가 넘긴 멈춤 셋 가운데 둘(UTF-8이 아닌 로그, 목록을 읽을 수 없는 폴더)이 오류 9로 닫혔고, 괄호의 깊이는 남았습니다.

### 묶음 전체

작업 문서의 상태 표: C-18 `완료`, C-49 `완료`.

보증의 약화는 없습니다.

## 0.3.1 (2026-12-14)

변경 조각 2개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### 없음(프로젝트 세션이 넘긴 소유자의 답): PR #180(C-37 사)의 남은 질문 85의 답을 결정 기록에 넣음(결정 244) (PR #182)

소유자가 2026-12-14에 PR #180(C-37 사)의 남은 질문 85에 답한 것을 결정 기록에 넣었습니다. 프로젝트 세션이 그 PR에 넘긴 답이지만 그 PR이 먼저 병합되어, 번호 없는 문서 작업으로 넣습니다. 검사기, 예시, 원고, 언어 안내서, 승인 기록, 기대 출력, `goethe-playground/`는 바꾸지 않았습니다.

- **결정 244.** `docs/language/examples/ch13/share_basket.approval`의 날짜는 결정 242로 다시 쓴 날인 2026-12-14로 두고, 처음 승인한 날(2026-11-28)로 되돌리지 않습니다. 언어 안내서 13장의 상자도 그대로입니다. 프로젝트 세션은 이 답을 "87-1"로 넘겼고, PR #180의 남은 질문 85에 해당합니다(그 PR의 남은 질문 87과는 다릅니다).
  - `docs/decisions.md`의 2026-12-14 절에 결정 244를 두고, 목록 표, 표 아래 글, 문서 지도의 결정 범위(95~244), 결정 242의 3에 가리키는 말을 적었습니다.
- **제안 문서.** `docs/proposals/goethe-2-core-grammar.md` 머리의 결정 범위를 95~244로 고쳤습니다.

### C-48: 평가 반복 7바퀴의 반영 (PR #183)

소유자가 2026-12-06에 정한 평가 반복의 일곱째 바퀴(`main`의 `a55524d`. 평가는 프로젝트 세션. 2026-12-14에 PR #180 뒤의 `cd2cdc4`에서 다시 확인)의 반영입니다. 검사기와 문서와 예제를 한 PR로 반영했고, 오류는 `cd2cdc4`의 사본에서 먼저 다시 냈습니다. 문법과 의미는 다르게 정하지 않았고 판정(통과와 실패, 종료 코드)도 소유자가 정한 W-1(결정 245)을 빼고는 바꾸지 않았습니다. 기록은 `docs/reviews/2026-12-14-review-loop-7.md`입니다.

- 오류 1: 횟수끼리 더하거나 견주는 참인 문장이 횟수의 포화(3에서 멈춤) 때문에 거짓 위반이 났습니다(회전문의 `(Opened + Returned) equals Coin`을 `Coin` 네 번에서 깨진다고 봄). 판정은 그대로 두고 좁게 고쳤습니다. 위반을 낸 상태에서 그 문장이 읽은 횟수가 상한을 넘었고 그 시나리오를 실제 횟수로 다시 세면 문장이 성립하면 오류 줄이 "불변식이 깨집니다. 포화된 횟수 Coin(t1) 을(를) 읽은 판정이라 실제 횟수로는 성립할 수 있습니다"이고(`explore.py`의 `saturated_reads`. 실제 횟수는 시나리오를 상한 없이 다시 걸어 셈. 실제 횟수로도 거짓이면 진짜 위반이라 붙이지 않고, 다시 걷다 평가가 멈추면 붙이지 않을 뿐 판정은 그대로), 진단의 할 일 칸에 "참인 문장을 지우거나 약하게 고치지 말고 9절의 보고에 적는다"를 더했습니다. `lint.py`의 `count-over-cap` 주의를 횟수끼리의 비교와 횟수의 합으로 넓혔습니다. 가정이나 타이머가 3 아래로 묶은 받는 사건의 횟수만 쓰는 비교처럼 답이 갈리지 않는 것은 빼서 `prototype/place_order.goethe`의 I5 같은 비교는 그대로이고(예시의 기대와 행의 조건에서는 깨면 사건을 버리는 `drop`의 가정만 묶음으로 봄), 기존 예시 셋(회전문, 승강기, 온도 조절)의 횟수끼리 견주는 불변식에는 주의 한 줄이 더해졌습니다(판정은 그대로). 제안 문서, `guide-ai.md`, `guide-human.md`, `docs/language/06-conditions.md`에 "포화 너머는 확인하지 않는 것이 아니라 멈춘 수로 평가한다. 그래서 횟수끼리 더하거나 견주는 문장은 거짓 위반이 날 수 있다"를 적었습니다. 포화를 없애는 것과 `audit`에 포화를 올리는 것은 3단계입니다.
- 오류 2~5: 파일을 열다 난 `OSError`가 Traceback이었습니다(`--json`은 `internal-error`, 종료 코드 3). 폴더이거나 읽을 수 없는 승인 기록은 `approval-syntax` 한 줄(종료 코드 2), 감사 때 읽을 수 없는 구현은 `tested`를 무효로 처리하는 주의(종료 코드 1), 쓸 수 없는 증거 장부는 새 코드 `ledger-write` 한 줄(종료 코드 2. 장부는 그대로이고 증거를 기록하지 않음), 읽을 수 없는 기능·어휘·범위·로그는 새 코드 `file-unreadable` 한 줄(종료 코드 2)입니다. 폴더인 어휘 파일은 어휘 파일이 아니므로 `vocabulary-not-found`입니다. 어휘를 찾을 때 열지 못한 `.goethe` 파일이 있으면 같은 이름의 어휘일 수 있으므로 어휘를 찾았어도 그 파일의 `file-unreadable`이고(결정 162), `audit`이 승인이 묶이는 기능 옆의 `small.world`를 읽지 못해도 그 파일의 `file-unreadable`입니다. 장부에 쓰지 못한 `check`와 `monitor`는 판정 줄(`결과: …`)을 찍지 않습니다.
- 오류 6: 제안 문서 8절의 "이름은 정해진 규칙으로만 묶입니다" 표와 부록의 `collection`에 모음 이름의 규칙(엔티티 이름의 소문자 뒤에 `s`만. `Copy`의 모음은 `copys`)을 적었습니다. 모음의 자리에 쓴 모르는 이름은 `unknown-name`의 오류 줄에 그 규칙이 붙습니다. 문법은 그대로입니다.
- 진단의 할 일(`guide-ai.md` 8절의 생성 구간, `--json`의 `repairs`와 `ask_human`): 넓힌 `count-over-cap`은 참인 문장에도 붙으므로 "주의가 가리키는 줄을 고친다"의 행에서 포화의 행으로 옮겼고, 그 행의 할 일에 "지우거나 약하게 고치지 말고"를 더했습니다(`weaken-invariant` 금지). 찾지 못한 파일과 읽을 수 없는 파일의 묻기는 `conditional`이고, 로그와 장부의 행에 장부에 쓰지 못한 경우("쓸 권한도 바꾸지 않는다")를 적었습니다. 치트북의 `count of` 행에 넓힌 주의를 적었습니다.
- W-1(결정 245, 소유자가 2026-12-11에 직접 정함): `test`의 `--walks`와 `--length`의 위 한계는 2000과 60(지금의 기본값)입니다. 넘으면 `test`가 `bad-arguments`(종료 코드 2)이고, 증거 장부의 `tested_impl`에 적힌 그런 값은 `ledger-syntax`입니다. 0과 음수는 지금 동작 그대로입니다. 치트북(`docs/cheatsheet.md`)의 `test` 행에 위 한계를 적었습니다.
- 예제 여덟: 소유자가 2026-12-11에 값을 원고 그대로 확인한 1단계 꼴의 예시 여덟(자판기, 좋아요 토글, 전등 밝기, 카드 한도, 도어벨 음소거, 포인트, 세탁기, 신호 대기 버튼)을 `docs/proposals/goethe-2-examples/`에 넣었습니다(결정 128). 여덟 모두 원고 그대로 `check`를 통과합니다.
- 시험 `tests/test_c48_review_fixes.py`와 적합성 사례 `c48-*`(고정 자료 `tests/fixtures/c48/`)를 더했고, 고친 동작을 지키는 것은 `cd2cdc4`의 사본에서 실패하는 것을 먼저 보았습니다. 판정과 종료 코드는 그대로이고 출력의 한 줄이나 `repairs`의 한 문장, `ask_human`이 바뀐 기존 적합성 사례 열여덟의 기대 출력을 다시 찍었습니다. `tests/test_c47_review_fixes.py`는 쓰다가 멈춘 장부를 이제 `ledger-write`로 보고, 아주 큰 실행 인자는 `seed`와 `max_states`만 봅니다. `tests/test_c21_contract.py`의 멈춤의 본보기(폴더인 승인 기록)는 오류 2로 사라져, 괄호를 3000겹 겹친 식을 읽는 파서의 `RecursionError`(고치지 않은 멈춤)로 바꿨습니다. 그 시험은 멈춘 함수의 이름과 함께 예외의 글도 빼고 봅니다(Python 3.9에서는 스택의 깊이에 따라 글도 다름).

이번 바퀴의 발견 가운데 이 PR로 닫힌 것은 오류 1~6과 W-1이고, 예제 여덟을 넣었습니다(예제 32는 넣지 않음). 설계 변경 7-1은 C-37 사(PR #180, 결정 215)가 넣었습니다. 6바퀴의 기록이 넘긴 셋(승인 기록과 구현 파일의 멈춤, 장부를 쓰다가 난 `OSError`)이 오류 2~4로 닫혔습니다. 반영 중에 본 파서의 `RecursionError`와 독립 검토가 본 고치기 전부터의 멈춤 둘(UTF-8이 아닌 로그의 `monitor`, 목록을 읽을 수 없는 폴더의 `check`)은 선별되지 않은 발견이라 고치지 않았습니다.

### 묶음 전체

작업 문서의 상태 표: C-48 `완료`.

보증의 약화는 없습니다.

## 0.3.0 (2026-12-14)

변경 조각 16개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 가운데 자리입니다.

### C-39: goethe 2의 1단계를 막는 것에 대한 소유자의 답의 반영과 핵심 꼴의 IR (PR #165)

소유자(이진하)가 2026-12-04에 goethe 2 코어 문법 안내서(`docs/proposals/goethe-2-core-grammar.md`) 16.2의 "1단계를 막는 것" 모두에 답했고, 그 답을 안내서의 본문, 예제, 부록 문법, 15절, 16절, 17절과 결정 기록에 넣었습니다. 같은 날 소유자가 그 답들이 서로 부딪히거나 정하지 않았던 곳(16.3의 첫 표, 1~17)을 모두 그 표의 읽기나 권고대로 정했고, 그 답도 이 PR에 넣었습니다. 그 답을 넣다가 이 PR이 새로 낸 질문 둘의 답과, 그 둘을 넣으며 낸 질문 여섯의 답(2026-12-05)도 넣었습니다. 이 PR의 병합으로 C-37(goethe 2 1단계)의 넷째 시작 조건(결정 101의 4)이 찹니다. 검사기, 문법 구현, 기존 진술·어휘·범위 파일, 적합성 사례의 기대 출력, goethe-playground는 고치지 않았습니다.

- 결정 기록: 107(전수의 대상 셋: 열거한 값, 도달한 값, 선언된 전체), 108(`values`가 없으면 오류), 109(위 한계를 넘으면 오류, `+`·`times`·`increases by`의 `since`, 범위의 `bound` 줄), 110(중간값은 한계 없음, 단위의 단순한 규칙과 `as`), 111(`since`의 뜻, 결정표의 `since guard`, 리터럴 나눗셈), 112(다른 엔티티에 주는 효과는 어휘에 남음), 113(이름의 묶음 규칙), 114(`for every`의 합산, `per`를 없앰), 115(핵심 꼴의 IR), 116(호출 인자의 이름), 117(비교 둘레의 괄호), 118(선택 규칙의 강제), 119(시간의 표준형을 모든 자리에서), 120(결정 62의 자리 제한을 이음), 121(긴 칸은 결정 106의 3대로), 122(`ensures`는 정의), 123(타이머는 환경의 가정이고 `if broken` 유지), 124(합 타입은 4단계 전에 물음), 125(기록 형식 2판의 시간·방향·정수), 126(관문 A·B의 재료는 goethe 2 표기로), 127(단계마다 한 번 다시 승인), 128(기계적인 이전과 새 값의 절차, 자동 병합에서 뺌), 129(goethe 2가 어휘 문법 제안을 대체), 130(판 번호와 0.3.0). 결정마다 "누가: 사용자가 직접 정했다"와 버린 대안을 적었습니다. 목록, 문서 지도, "아직 정하지 않은 것"을 고치고, 결정 28~33·62·88·97·99·101·106에 역링크와 대체 관계를 달았습니다. 결정 97과 106은 "채택(일부 대체됨)"이 되었습니다.
- 16.3의 답의 결정 기록: 131(리터럴은 상대의 단위를 받음), 132(`as`로 정해진 단위를 바꿔 붙임, 그 식은 판별 질문의 대상), 133(선언된 전체에서 안전하면 `since` 없이 "타입으로 확인", 근거는 담는 자리에 닿는 식에만, `sum of`는 `+`와 같은 의무), 134(결정 118의 오류를 행이 다섯 이하인 결정표로 좁힘), 135(`does`와 `effect:`의 자리, 효과는 같은 갱신 묶음, 효과의 근거는 내보내는 행의 `when`), 136(가장 작은 단위는 단위의 1, `t`는 초), 137(술어는 비교처럼, 함수 `gives`의 `when`은 조건의 자리), 138(`bound`를 넘으면 범위의 끝, 4단계 전에 발견 28과 다시 봄), 139(playground의 `.goethe`·`.world`도 기계적인 이전에, 1단계의 마지막 PR에 한해 허락), 140(단계 안의 PR은 옛 문법을 읽고 마지막 PR이 오류로 올림, 가운데 자리는 마지막 단위의 묶음), 141(타입 한계 검사는 1단계, 승인 기록 명령은 1단계의 마지막 PR이 더함), 142(C-39의 PR이 적은 읽기 셋을 프로젝트 세션이 받아들임). 131~141의 누가는 "사용자가 직접 정했다"이고, 하나씩 물어 정한 1, 2, 3, 5, 12, 13의 버린 대안을 적었습니다. 결정 97, 101, 109~112, 115, 117, 118, 120, 124, 125, 127~130에 역링크를 달았습니다.
- 16.3의 답을 안내서에 넣음: 5절(효과의 둘레, 가장 작은 단위와 `t`), 6절(온도 변환의 리터럴, `as`, "타입으로 확인"), 7절(선택 규칙의 좁힘), 8절(효과가 갱신 묶음에 드는 것), 9절(`audit`의 "타입으로 확인"과 범위의 끝), 10절(단위의 규칙 둘, 술어의 괄호, `bound` 넘음, 근거의 자리, `gives`의 `when`), 12절(`bound` 넘음, 선언된 전체, 범위의 끝), 13절(`Subtotal`), 15절(효과의 근거, 표의 행), 16.3의 첫 표를 "정한 것"으로, "다음 단계"의 마지막 칸, 17.1(승인 기록 명령, playground, 옛 문법, 판 번호), 17.2(할 일 3, 7, 8, 9, 11, 먼저 정할 것, 사의 행, 완료 조건), 17.3, 17.5, 부록의 덧붙임. 16.3의 둘째 표(뒤 단계 전에 정할 것)는 그대로 두었습니다.
- 새 질문 둘의 결정 기록: 143(`step`이 1보다 작은 수 타입은 오류, 더 잘게 재는 양은 더 작은 단위의 타입으로. 소유자가 이 PR의 권고와 다르게 정함), 144(playground의 책과 치트북의 원고는 1단계의 사가 병합된 뒤 PG 작업으로. 프로젝트 세션이 결정 47의 나대로 권장안대로 정함). 결정 97, 125, 131~133, 136, 139, 141에 역링크를 달았습니다.
- 새 질문 둘의 답을 안내서에 넣음: 4절의 표(단위가 있는 수와 `step`), 5절(가장 작은 단위에 예외가 없음, 권고로 적었던 읽기를 걷어 냄), 6절의 온도 변환(0.1도를 한 단위로 하는 `decidegC`·`decidegF`, `rounded half up to 1`, `+ 320`), 10절, 15절의 표, 16.3(9와 13의 행, 머리글), 17.1(playground의 원고, 문서의 치트북), 17.2(할 일 3, 7, 9, 먼저 정할 것), 부록의 덧붙임(`step N`). 단위 이름은 이 PR이 고른 표기입니다. 결정 143이 정하지 않은 곳(정수가 아닌 `step`·한계·리터럴·반올림 단위, `decimal`이라는 낱말)과 결정 144의 원고의 범위는 처음에 고르지 않고 안내서에 "정해지지 않았다"로 적었습니다.
- 질문 여섯의 결정 기록: 145(`step`은 1 이상의 정수, 한계는 정수, 식의 정수가 아닌 리터럴과 반올림 단위는 오류), 146(`decimal`이라는 낱말을 없애고 수 타입의 밑을 `integer` 하나로, 단위는 선택. 기존 `decimal <단위>`는 1단계의 이전에서 `integer <단위>`로 옮기고 사가 `decimal`을 오류로 올림. `decimal`은 나중의 진짜 소수 타입을 위해 비워 둠. 소유자가 이 PR의 권고와 다르게 정함), 147(결정 144는 두 원고와 playground의 `manuscript/`·`lessons/`를 덮고 사는 검사에 필요한 곳만 고침, playground의 `cheatsheet.json`·`press/test_press.py`를 고쳐야 하면 사를 열기 전에 소유자에게 물음, C-37의 멈추는 때. 프로젝트 세션이 권고대로 정함). 결정 110, 125, 128, 136, 140, 141, 143, 144에 역링크를 달았습니다.
- 질문 여섯의 답을 안내서에 넣음: 본문과 예제의 `decimal <단위>`를 모두 `integer <단위>`로(4, 6, 8절), 4절의 타입 표와 그 설명, 10절(단위 없는 `integer`), 15절의 표(`guide-human.md`의 예외), 16.3의 머리글, 17.1(원고의 범위, 문서), 17.2(할 일 3·7·10, 사의 행, 먼저 정할 것, 맡는 파일), 17.6(진짜 소수 타입의 후보), 부록의 `base`(`"integer" [ Unit ]`)와 덧붙임(`N`은 정수). "정해지지 않았다"로 적었던 곳을 모두 이 결정대로 고쳤습니다.
- 안내서의 고침: 2절의 표(`ensures`는 정의)와 `Shipping`(함수로), 4절의 `Amount` 위 한계, 5절의 효과의 자리·기록 형식 2판·호출 인자, 6절의 온도 변환(단위와 `as`)과 `ensures`, 7절의 쿠폰(3행의 `since guard`)과 선택 규칙, 8절의 자판기(1행의 근거), 이름의 묶음 표, "핵심 꼴로 펼치기"(전이, 처리하지 않는 끝, `reactions` 표, 함수와 결정표, 판정, 펼친 예), 9절의 `audit` 예(입력과 상태를 나눠 적음, `goethe-lang 0.3.0`), 10절의 괄호·단위·`since`·자리 제한, 11절의 로그인 잠금(`received`, `if broken`, 근거)과 시간 창(`now - 1 minutes`), 12절의 전수의 셋·`bound`·경계 보고, 13절의 이름 붙은 호출과 `Total`의 근거, 15절의 표와 주문 접수의 예, 16절(16.2를 정한 것으로 옮기고 16.3에 남은 것), 17절(승인과 새 값의 절차, 1단계의 할 일·완료 조건·먼저 정할 것, 1단계를 세션 하나에 PR 하나인 단위 일곱으로 나눈 차례), 부록 문법(이름 붙은 `call`, `cond`와 `prop`, 비교의 괄호, `as`, 내보냄의 `for every`, 타이머의 `if broken`, `bound`, `effect:`, `params`와 `Type`). 고친 뒤 부록 문법이 본문의 예제를 읽는지 손으로 따라가 보았습니다.
- `docs/proposals/vocabulary-grammar.md`의 상태 줄을 "대체됨"으로 고쳤습니다(결정 129).
- 이전 평가의 실험을 다시 돌림: X2(`shop_small`로 소계와 `Net`을 셈)는 소계 0, 99, 20000, 20099, 50000, 50099, 70000이고 `Net`에 50000이 있어, 발견 1의 범위 부분은 C-38대로 닫혀 있습니다. X5(`json.loads`)는 소수를 JSON 수로 실으면 `0.1 + 0.2 == 0.3`이 거짓이고 정수로 실으면 참이어서, 발견 9는 결정 125(가장 작은 단위의 정수)로 닫힙니다. `Subtotal`의 가장 큰 값은 `unique by sku`와 `Sku` 셋 때문에 3줄 × 99 × 1000000 = 297000000으로 옛 한계 100000000을 넘고 새 `Amount` 한계 10000000000 안이며(`at most 50 items`만 본 어림 4950000000도 안. 4절의 글을 고침), 온도 변환의 양 끝은 -58과 140, 자판기의 `credit`이 도달하는 값은 0부터 1400까지 15개로, 고친 예와 맞습니다. 16.3의 답을 넣으며 다시 셈: 온도 변환은 입력의 선언된 전체(-50부터 60까지 0.1 간격, 1101개)에서 결과가 -58.0부터 140.0까지여서 `Fahrenheit` 안이고(결정 133의 "타입으로 확인"), `Subtotal`의 선언된 전체에서 가장 큰 값은 297000000(50줄 어림으로도 4950000000)으로 `Amount` 안입니다. 저장소의 `.goethe`를 사건 이름으로 맞춰 보면 `effect: none`이 아닌 효과가 있는 사건 44개 가운데 어느 기능의 `received`에 든 것은 없어, 결정 135의 2(받는 사건에는 `effect:`가 없음)가 옮길 파일을 만들지 않습니다. 새 질문 둘의 답을 넣으며 다시 셈: 0.1도를 한 단위로 바꾼 온도 변환은 입력의 선언된 전체(-500부터 600까지 1101개)에서 결과가 -580부터 1400까지여서 `Fahrenheit` 안이고, 옛 예의 -58.0~140.0과 같은 온도입니다. 저장소의 `.goethe`·`.world`와 문서에서 `step`이 1보다 작은 선언은 안내서 6절의 옛 예 말고는 없어, 결정 143이 옮길 파일을 만들지 않습니다. 질문 여섯의 답을 넣으며 셈: `decimal`을 쓰는 수 타입 선언은 26개 파일에 한 줄씩이고(`decimal KRW` 25줄: `goethe-lang/prototype` 1, `goethe-lang/tests` 18, `goethe-playground/research` 6. 단위 없는 `decimal` 1줄: C-36의 실측 자료), 결정 146의 이전 거리입니다. 정수가 아닌 `step`과 한계는 0줄이어서 결정 145가 옮길 파일을 만들지 않습니다. X1(포화), X3(`ensures`의 유일), X4·X6(지금 검사기의 셈)은 이 PR이 검사기와 해당 발견을 고치지 않아 다시 돌리지 않았습니다.
- 닫힌 발견: 1단계를 막던 발견 1, 2, 4, 5, 6, 7, 8, 9, 10, 12, 13, 15와 열린 질문 6, 7절 표의 어긋남 일곱(리터럴 나눗셈, 호출의 위치 인자, 비교 둘레의 괄호, 2절의 `Shipping`, `ensures`의 증거 줄, 11절의 `Unlock`, 9절의 `audit` 예), PR #162 본문 A의 3, 4, 8, 9, 11, 12, 그리고 발견 34(결정 124).
- 열린 발견: 선별되지 않은 발견 16~23, 25, 27~33, 35는 고치지 않았습니다. 그 가운데 23(선택 규칙과 비교 괄호), 29(`ensures`를 정의로 둠), 30(타이머를 누가 내는지와 `if broken`)은 소유자의 답으로 일부가 정해졌고, 나머지는 안내서 16.3의 "뒤 단계 전에 정할 것"에 있습니다. 소유자의 답이 서로 부딪히거나 정하지 않은 곳 17개는 고르지 않고 16.3에 읽기나 권고와 함께 적었고, 소유자가 같은 날 모두 그대로 정했습니다(결정 131~141). 그 답을 넣으며 새로 낸 질문 둘은 2026-12-05에 정해졌고(결정 143, 144), 그 둘이 정하지 않은 곳도 같은 날 정해졌습니다(결정 145~147).

### C-37 가: goethe 2 1단계의 가: 핵심 꼴 (PR #166)

goethe 2 1단계(C-37)의 첫 단위 "가. 핵심 꼴"입니다(제안 문서 `docs/proposals/goethe-2-core-grammar.md` 17.2의 할 일 2와 "PR 나눔과 차례", 8절의 "핵심 꼴로 펼치기", 결정 115). 검사기가 생애 주기 표의 행과 어휘의 효과(`effect:`)를 전이(조건, 갱신 묶음, 내보냄 목록, 다음 상태)와 처리하지 않는 끝으로 펼치고, 판정을 그 펼친 꼴 위로 옮겼습니다. 옛 문법을 그대로 읽으므로(결정 140) 기존 파일의 판정과 적합성 사례 222개의 기대 출력은 하나도 바뀌지 않았습니다. 새 구문(1단계의 나~사의 것), 명령, 진단, 출력은 없습니다.

- 새 모듈 `prototype/goethe_lang/core.py`: 펼친 꼴의 자료형 `Cond`(in·on·when의 논리곱), `Emit`(내보냄 목록의 한 자리. 줄마다의 `for every`, 이름이 풀린 인자, 싣는 값), `Update`(갱신 묶음의 한 자리. 어휘의 효과가 그 사건을 내보내는 자리에 묶여 들어감, 결정 135), `Transition`(처리로 끝나는 행과, 갱신과 내보냄이 비고 상태가 그대로인 `ignored`), `End`(`impossible since`와 `handled by`의 의무)와, 기능 하나를 펼치는 `expand`. 표의 행 하나가 항목 하나이고, 칸(상태 × 사건)마다 항목을 행의 차례로 모읍니다.
- 판정을 펼친 꼴 위로 옮김: 사건 하나의 걸음(`model.Model.step`. 탐색, 구현 대조, 변이와 판별 질문, `diff`의 동작 비교, `monitor`, `audit`이 모두 이것을 씁니다)이 표면의 행 대신 펼친 꼴의 칸을 읽고, 갱신 묶음의 값을 모두 사건 전의 상태로 셉니다. 닫힘 검사(`closure`)의 칸 검사(빈 칸, 겹침, `G`와 `not G`)와 행의 이름 검사, 탐색이 읽지 않은 행(`vacuous`)도 펼친 꼴을 봅니다. 모델은 만든 뒤에 표면의 행을 읽지 않습니다.
- 지금 문법의 판정을 그대로 둔 곳: 같은 칸에 끝과 전이가 섞이면 끝이 앞서는 것, 효과가 0 아래로 내려가는지를 더하는 차례마다 보는 것, 목록 필드가 없는 대상의 `per line`이 그 행이 실행될 때 오류인 것은 펼친 꼴 위에서도 지금과 같습니다. 같은 필드에 닿는 갱신을 합한 값만 보는 결정 114의 판정과 `does` 칸은 1단계의 라가 들입니다.
- 표면을 그대로 읽는 곳: 글을 견주는 `diff`의 끝의 비교(`impossible`과 `handled by`의 글), `audit`의 넘긴 행 목록, `lint`, `check`의 행별 시나리오의 차례는 행의 글이나 자리를 보므로 표면의 행을 읽습니다. 변이(`questions`)는 표면의 행을 바꾼 뒤 모델이 다시 펼칩니다.
- 시험: `tests/test_c37_core.py`(18개). 주문 접수의 열두 행을 펼친 꼴, 모든 적합성 사례가 읽는 기능 파일에서 펼친 칸이 표면의 칸과 같은지, 판정이 펼친 꼴을 읽는지(표면의 행을 지워도 탐색이 같고, 펼친 꼴의 갱신이나 조건을 고치면 걸음과 닫힘 검사가 따름), 갱신 묶음이 사건 전의 값을 읽는지를 봅니다. 고치기 전에는 `core`가 없어 실패했습니다.
- 문서: README의 "모듈 구성" 표에 `core.py`, `tests/README.md`에 이 단위의 절을 더했습니다. `docs/guide-ai.md`, `prototype/demo_output.txt`, 언어 안내서는 동작이 바뀌지 않아 그대로입니다.
- 정하지 않은 것: 펼친 꼴을 보는 명령은 2단계에 넣으므로(결정 106의 4) 출력의 꼴을 정하지 않았고, `examples`의 행별 시나리오를 펼친 꼴로 적는 꼴은 17.2의 "먼저 정할 것"대로 라의 PR이 정합니다.

### C-37 나: goethe 2 1단계의 나: 식, 단위, 한계 (PR #167)

goethe 2 1단계(C-37)의 둘째 단위 "나. 식, 단위, 한계"입니다(제안 문서 `docs/proposals/goethe-2-core-grammar.md` 17.2의 "PR 나눔과 차례" 나 행: 할 일 3의 타입 한계와 할 일 7 전부). 가의 핵심 꼴(`core.py`) 위에 새 꼴의 식, 수 타입의 한계, 단위, 근거를 들였습니다. 새 식은 머리 줄에 `grammar: 2`를 적은 새 꼴의 파일에서만 받고, 표지가 없는 옛 꼴의 파일은 지금 문법 그대로 읽습니다(결정 140). 그래서 기존 파일의 판정과 적합성 사례 222개의 기대 출력은 하나도 바뀌지 않았습니다.

- 새 꼴의 표지: 어휘와 기능의 머리 줄 끝의 `grammar: 2`. 기능과 그 어휘는 같은 꼴이어야 하고(`grammar-form`의 `mismatch`), 다른 값은 오류입니다(`value`). 표지의 꼴은 사(전환)가 다시 정할 수 있습니다.
- 수 타입의 한계(할 일 3): `type Won is integer KRW, between 0 and 3000 inclusive, step 100` 꼴. 아래와 위 한계가 함께 있어야 하고, step과 한계는 정수, step은 1 이상입니다(`type-limit`). 새 꼴에서는 한계 없는 기본 타입(`Count`, 선언 없는 `integer`)을 필드와 정의의 결과에 쓸 수 없습니다(`builtin`). 필드에 타입을 적으면 세계의 값(생략한 동적 필드의 0 포함, `world-field`의 `limit`), 효과가 바꾼 필드(한 행의 갱신 묶음을 더한 새 값), 정의의 결과(매개변수가 여럿이면 범위의 개체를 짝지어)가 그 한계 안인지를 봅니다(탐색에서 `negative`의 `limit`). decimal은 지금처럼 수 타입으로 읽습니다(오류로 올리는 것은 사).
- 식(할 일 7): `expr.Parser2`가 새 꼴의 식을 읽습니다. `+`, `-`, `times`, `divided by … rounded <방향> to <단위>`(down, up, toward zero, half up, half even. `half up`은 가운데 값을 0에서 먼 쪽으로 올림: −2.5 → −3, 2.5 → 3, 결정 148의 1), `remainder of … by …`(유클리드 나머지), `larger of`/`smaller of`, `as <단위>`, `is not`, 이름 붙인 인자의 호출 `f(p: e)`. 연산을 섞거나 비교를 산술, `and`와 섞을 때는 괄호가 있어야 하고(`expr-syntax`의 `need-paren`), 수와 반올림 단위는 정수이며 반올림 단위는 1 이상입니다(`fraction`, `round-unit`). 값은 수, 조건(`yes or no`의 필드와 정의), 열거의 값(열거 필드, 열거를 내는 정의, 열거 값의 이름), 그 밖의 수가 아닌 값(범위의 개체, 참조·목록·이름 타입의 필드)으로 가릅니다. 조건 자리(표의 `when`, 문장, `where`)에 조건이 아닌 것을, 수 자리(산술의 항, 크기를 견주는 비교의 양쪽, 효과의 양)에 수가 아닌 것을 쓰거나, `equals`·`is not`으로 다른 갈래를 견주거나, `is one of`의 왼쪽에 열거의 값이 아닌 것을 쓰거나, 엔티티 매개변수에 그 엔티티가 아닌 것을 주거나, 조회의 열쇠에 조건이나 수를, `count of`의 인자에 대상의 개체가 아닌 것을 쓰면 오류입니다(`expr-kind`). 새 꼴에서만 `type Flag is yes or no`와 `type Phase is one of …`를 읽어 그 갈래를 정하고, 정의의 결과 검사(`define-result`)도 열거의 값과 개체를 가릅니다. 호출의 인자는 이름으로 맞춥니다(`call-args`).
- 단위: 더하기, 빼기, 견주기는 같은 단위끼리, 단위 둘을 곱하거나 나누면 `as <단위>`로 결과의 단위를 적고, 담는 자리의 단위와 식의 단위가 맞아야 합니다(`unit-mismatch`). 리터럴 0으로 나누면 오류입니다(`zero-divisor`).
- 근거(결정 109, 111, 133): 담는 자리(정의의 결과, 효과가 바꾸는 필드)에 닿는 식은 타입의 한계로 안전하거나 `since` 근거가 있어야 하고, 0일 수 있는 수로 나누는 식은 `since` 근거가 있어야 합니다(`no-basis`). 근거 문장이 이 기능에 있는지(`since-unknown`), `since guard`가 쓸 수 있는 자리이고 그 사건을 내보내는 행마다 `when`이 있는지(`since-guard`)를 닫힘 검사가 보고, 근거가 정말 성립하는지는 탐색이 봅니다. 새 꼴에서는 옛 꼴의 "뺄셈마다 since" 대신 이 판정을 씁니다.
- 변이와 판별 질문: 연산자 `as`(안의 정수 리터럴 ±1, 리터럴이 없으면 값 전체 ±1)를 더해 연산자가 아홉 가지가 되었습니다. 옛 꼴의 파일에는 `as`가 없어 질문이 바뀌지 않습니다.
- 새 모듈 `prototype/goethe_lang/numeric.py`: 새 꼴의 정적 검사(호출 인자, 단위, 리터럴 0, 정의의 한계와 근거)와 근거 문제를 모읍니다. 모듈의 차례는 `ir`과 `syntax` 사이입니다.
- 진단: 새 코드 `grammar-form`, `type-limit`, `call-args`, `expr-kind`, `unit-mismatch`, `zero-divisor`, `no-basis`, `since-unknown`, `since-guard`와, 지금 코드의 새 조각(`expr-syntax`, `construct-place`, `world-field`, `negative`)을 더했습니다. 새 코드는 지금 있는 `docs/guide-ai.md` §8의 행에 묶었고(§8 표를 다시 만듦), 허용 수정의 글은 바꾸지 않았습니다.
- 시험: `tests/test_c37_expr.py`(75개)와 적합성 사례 `c37-` 19개(`tests/fixtures/c37/`의 자판기 어휘와 기능). 처음의 17개는 고치기 전에 옛 꼴의 사례 하나(`c37-old-form-times`)를 빼고 모두 실패했습니다. PR 전의 독립 검토가 찾은 것은 고치고 시험(`Review`, `Coverage`)을 더했습니다. 소유자가 PR #167의 남은 질문에 답한 뒤 `half up`의 뜻(결정 148의 1)을 굳히는 시험과 사례 `c37-rounding-half-up`을 더했고, 둘 다 그 답을 넣기 전에 실패했습니다.
- 문서: README의 "모듈 구성" 표에 `numeric.py`, `tests/README.md`에 이 단위의 절을 더했습니다. `docs/decisions.md`에 소유자가 2026-12-06에 PR #167의 남은 질문 15개에 답한 것을 결정 148로 적었고, 제안 문서 10절의 "나눗셈의 반올림"에 반올림 방향 다섯의 뜻을 적었습니다.
- 정하지 않은 것: 어휘와 범위의 새 꼴(목록 크기의 한계 포함)은 다, 표의 새 꼴과 효과의 문법은 라, 기록 형식 2판은 마가 정합니다. 담는 자리에서 step과 `one of`의 소속은 아직 보지 않고, 감사(`audit`)의 "타입으로 확인" 표시는 다로 미뤘습니다.

### C-40: 평가 반복 1바퀴의 반영 (PR #168)

소유자가 2026-12-06에 정한 평가 반복의 첫 바퀴(goethe-lang 0.2.31, `main`의 `5b4a7fb`와 PR #167의 브랜치)의 발견 가운데 아홉을 고쳤습니다. 문법과 의미는 바꾸지 않았고, 기존 파일의 판정과 기존 적합성 사례 241개의 기대 출력은 하나도 바뀌지 않았습니다. 고친 것마다 그 오류를 잡는 시험(`tests/test_c40_review_fixes.py`)과 적합성 사례(`c40-*` 넷)를 더했고, 둘 다 고치기 전의 커밋(`157f69a`)에서 실패하는 것을 먼저 보았습니다. 발견과 처리의 기록은 `docs/reviews/2026-12-06-review-loop-1.md`입니다.

- 발견 1: 기능 이름이 `uses`로 끝나면(`feature Bonuses uses Commerce`) 첫 줄의 `uses`를 낱말 안에서 찾아 없는 어휘 `uses`를 찾았습니다. 이름 뒤의 `uses`를 먼저 보고 낱말 경계로 찾습니다(`c40-check-uses-suffix`).
- 발견 2~4와 그 이웃: 검사기가 오류 대신 내부 오류(Traceback)를 내던 넷을 읽을 때 오류 한 줄로 막았습니다. opaque 가정의 `if broken: emit`(사건 이름 없음)은 `broken-action`, 옛 꼴의 정의 아래 `since`만 있는 줄은 `define-form`, `event`로 시작하지만 꼴이 틀린 머리(`eventually …`, `eventRefundTimeout(…)`, `event (refund)`)는 새 코드 `event-form`, 이름이 없는 `vocabulary` 줄은 새 코드 `vocabulary-form`입니다. 마지막 것은 어휘·가정·범위의 줄을 변이로 훑어 찾았습니다(`c40-reading-errors`, `c40-json-reading-errors`). 읽을 때 막으므로 같은 파일을 읽는 다른 명령(`monitor`, `questions`, `audit`)도 같은 오류를 냅니다(opaque의 이름 없는 `emit`은 그 명령들에서는 죽지 않고 지나갔습니다). opaque 가정의 `if broken`에서 그 밖의 낱말은 지금처럼 해석하지 않습니다. 머리만 있는 `event` 줄 하나는 막지 않았습니다(아래 열린 것).
- 발견 10: 새 꼴의 `either (A) or (B)`를 호출로 읽어 "인자에 이름이 필요함"이라고 안내하던 것을, 지금처럼 받지 않되 "either … or 는 아직 받지 않는 꼴임"으로 알립니다(`expr-syntax`의 새 조각 `not-yet`, `c40-expr-either`). 이미 받지 않던 식의 안내만 바꾸므로, `either`와 `or`를 이름으로 쓴 식처럼 받던 식은 그대로 받습니다.
- 발견 5~8(문서): `docs/guide-human.md` §4의 머리 문장을 아래 표의 `always` 두 행에 맞췄고(뜻은 쓰인 자리가 같을 때 하나), 제안 문서 `docs/proposals/goethe-2-core-grammar.md`에서 8절 `Vend`의 `I1`, `I2`에 9절 `audit` 예와 맞는 `requires checked, tested`를 더했으며, 레코드와 글을 쓰는 쿠폰 할인과 FizzBuzz(와 7절 표의 두 실수의 사례)를 15절 표와 17.3의 2단계에서 4단계(17.5)로 옮기고 2단계에는 덧셈, 나눗셈, 온도 변환을 두었고, 12절의 경계 보고 예가 `shop_small`이 열거하지 않는 범위의 본보기라고 한 줄로 적었습니다.
- `docs/guide-ai.md` §8의 진단표를 다시 만들었습니다(`entity-form` 행에 `event-form`, `vocabulary-form`).
- `tests/README.md`에 이 작업의 절(사례 표와 고치기 전의 결과)을 더했습니다.

평가의 실험을 다시 돌린 결과, 닫힌 발견은 1~8과 10입니다. 열린 것은 넷입니다.

- 발견 9(새 꼴에서 어휘 효과의 `increases by`/`decreases by` 양이 타입 한계를 넘을 수 있어도 근거 없이 지나가고, `since guard`를 쓰면 `always` 행에서 `since-guard` 오류가 남. C-37 나의 근거 판정과 부딪힘)와 발견 11(타입 한계는 음수를 받지만 식과 범위에 음수 리터럴의 꼴이 없음)은 설계 변경으로 옮겨 소유자의 답을 기다립니다.
- 소유자의 답을 기다리는 설계 변경 다섯: 음수 리터럴의 꼴, 범위에서 받은 사건의 예-아니요 값을 여는 꼴, 거절하는 함수의 `always`에서 `result`의 뜻, `when` 칸의 `always`와 결정표의 `any`, 근거 규칙의 문장과 효과의 근거를 적는 꼴.
- 같은 꼴 가운데 머리만 있는 `event` 줄: goethe-playground의 `press/test_press.py`가 이 멈춤으로 "검사기가 어휘를 읽다가 멈췄습니다"를 보고, C 작업은 생성물 `site/` 말고는 playground를 고치지 않으므로 남겼습니다. 그 시험의 본보기가 바뀌면 한 줄로 막을 수 있고, 어느 길로 갈지는 소유자의 답을 기다립니다.
- 변이로 훑다 찾은 다른 꼴의 내부 오류 하나: 옛 꼴에서 타입이 없는 필드나 타입이 맞지 않는 식(`is available(stock) at least line`)이 탐색의 값 계산(`model.ev`)에서 TypeError를 냅니다. 옛 꼴의 식에 타입 규칙을 정해야 고칠 수 있어 고치지 않았습니다.

### C-41: 평가 반복 2바퀴의 반영 가운데 문서 (PR #170)

소유자가 2026-12-06에 정한 평가 반복의 둘째 바퀴(goethe-lang 0.2.31, `main`의 `b53e8cd`. 평가는 프로젝트 세션)의 반영 가운데 문서만 고치는 부분입니다. 검사기, 적합성 사례의 기대 출력, 진술·어휘·범위·예시 파일, 승인 기록은 고치지 않았고, 문법과 의미도 다르게 정하지 않았습니다. 검사기 쪽의 반영은 같은 모듈을 고치는 C-37의 다가 병합된 뒤에 따로 합니다. 고친 발견 셋은 먼저 `b53e8cd`의 사본에서 다시 냈습니다. 발견과 처리의 기록은 `docs/reviews/2026-12-06-review-loop-2.md`입니다.

- 발견 3: 치트북 `docs/cheatsheet.md` 11절의 "오류도 `주의`도 없이 넘기는 것" 가운데 두 행을 지금 구현이 하는 대로 고쳤습니다. 어휘의 머리 행은 다섯 낱말로 시작하지 않는 머리(`typo Foo is integer`, `record Line`)와 수 타입의 꼴이 아닌 `type` 머리(`types Foo is integer`)는 버리지만, 머리를 앞 글자로 가르므로 `entity`나 `vocabulary`로 시작하는 머리는 둘째 낱말을 이름으로 읽고(`entityX Foo`는 `entity Foo`), 이름이 없는 그 머리는 읽지 못하며, `define`·`event` 머리는 앞부분만 보아 그 꼴이 아니면(`definedX foo`, `eventually X(order)`) 읽지 못하고 그 꼴이면 뒤의 글을 버린다고(`define`의 `)`와 `:` 사이에 다른 글이 있으면 결과 타입도 버려 본문과 견주지 않음, `event Foo(order, line: Line)`은 인자가 없는 `event Foo`) 적었습니다. 낱말 `event` 하나뿐인 머리 줄이 Traceback으로 멈춘다는 것(발견 1)도 적었습니다. 지시는 `entityX Foo`도 버려진다고 적었지만 다시 내 보니 엔티티 `Foo`로 읽혀서 그렇게 적었습니다. `opaque` 가정의 `if broken` 행은 "해석하지 않습니다"에, 그래서 `explode loudly`도 `emit Nope`도 받지만 `emit`으로 시작하는 낱말 하나뿐인 동작(`emit`, `drop, emit`)은 읽지 못한다는 것과, `check`가 이 줄의 내용에서 쓰는 것은 `emit`으로 시작하는 동작의 둘째 낱말뿐이라는 것을 더했습니다.
- 발견 5의 문서 쪽: 제안 문서 `docs/proposals/goethe-2-core-grammar.md` 17.2의 할 일 6에 새 꼴의 어휘에서 `define`의 고리(자기 자신을 부르거나 서로 부르는 정의)를 쓰이지 않는 정의라도 읽을 때 오류로 막는 일을 더하고, "PR 나눔과 차례"의 표에서 다의 칸에 그 확인은 빼고 다 뒤에 따로 한다고 적었습니다. 지금 검사기는 탐색이 고리를 평가할 때 RecursionError로 멈추고, 쓰이지 않는 정의도 평가되는 경우가 있습니다(새 꼴은 결과 타입이 수 타입인 정의, 옛 꼴은 본문에 뺄셈이 있는 정의를 범위에 인자의 개체가 있으면 상태마다 평가함. 기록의 3절). 이 확인도 1단계의 시험과 완료 조건에 들므로 사의 PR보다 먼저 들어와야 한다고 적었습니다. 14절은 재귀를 언어 전체에 넣지 않은 것으로 이미 두므로, 빠진 것은 할 일이었습니다. 검사기의 고침은 다 뒤에 합니다.
- 발견 7: 같은 문서 17.2의 1단계 완료 조건을, 8절 자판기의 2행을 1행의 부정(`not ((machine.credit + coin) less than price)`)으로 쓴 판의 통과로 고치고, 8절 전문 그대로(`less than price`와 `at least price`. `G`와 `not G`의 짝이 아님)의 통과는 여러 갈래 조건의 확인이 들어오는 2단계(17.3)의 완료 조건으로 옮겼습니다. 1단계에는 생애 주기 표의 그 확인을 바꾸는 할 일이 없다는 것(`reactions` 표의 `when` 갈래는 할 일 5)도 적었습니다. 15절의 "옮기는 차례" 표에서 "쓸 수 있게 되는 예제" 칸을 1단계는 `자판기(2행을 1행의 부정으로 쓴 판)`, 2단계는 `자판기(8절의 전문)`을 더해 고치고, 표 아래에 그 사정을 한 문단으로 적었습니다. 8절의 예와 문법, 단계에 든 할 일의 자리는 바꾸지 않았습니다.

이 PR로 닫힌 발견은 3과 7이고, 발견 5는 문서 쪽만 닫혔습니다. 셋 모두 고치기 전의 `b53e8cd` 사본에서 다시 낸 것을 고친 글과 견주었습니다. 열린 것은 다음과 같습니다.

- 검사기 쪽이라 다 뒤에 반영할 것: 발견 1(낱말 `event` 하나뿐인 머리 줄(이름도 괄호도 없음)이 AttributeError. 옛 꼴과 새 꼴 모두. 그 전에 goethe-playground의 `test_a_checker_crash_is_a_build_error`의 본보기를 바꿔야 함), 발견 2(옛 꼴에서 타입이 빈 필드와 타입이 맞지 않는 비교가 탐색 중 TypeError. 그 전에 goethe-playground의 `static/selftest.js`의 "멈춤: 불변식이 이름을 수와 비교함" 사례를 바꿔야 함), 발견 4(UTF-8이 아닌 파일의 반응이 자리마다 다르고 둘은 UnicodeDecodeError), 발견 5의 검사기 쪽, 발견 6(새 꼴의 식에서 `equals yes`, `equals no`가 "알 수 없는 이름").
- 발견 9("칸"과 "정의"가 문서와 메시지에서 여러 뜻)는 기대 출력이 바뀌므로 C-37의 사와 함께 고칩니다.
- 발견 10~14는 C-37 다의 브랜치에만 있어 다의 PR에서 다시 확인합니다.
- 소유자의 답을 기다리는 설계 변경 다섯: 처음 상태를 범위에 적는지, 조건을 값으로 쓰는 자리, `as`가 붙은 식과 판별 질문, 겹친 선언(발견 8)과 아직 받지 않는 선언을 오류로 올릴지, `test --impl`과 `bound`(발견 13).

이번 바퀴에는 저장소에 넣을 통과 예제가 없습니다. 평가의 예제 14개는 goethe 2 원고 그대로는 `main`에서 모두 쓸 수 없었습니다.

### C-37 다: goethe 2 1단계의 다: 어휘와 범위의 새 꼴 (PR #169)

goethe 2 1단계(C-37)의 셋째 단위 "다. 어휘와 범위의 새 꼴"입니다(제안 문서 `docs/proposals/goethe-2-core-grammar.md` 17.2의 "PR 나눔과 차례" 다 행: 할 일 3의 사건의 값·`(changes)`·받는 사건의 `effect:`, 할 일 6, 할 일 8). 나처럼 새 꼴은 머리 줄에 `grammar: 2`를 적은 어휘를 쓰는 파일에서만 받습니다. 범위 파일에는 표지가 없으므로 범위의 새 줄(`values`, `bound`)은 새 꼴의 어휘를 쓰는 범위에서만 읽고, 옛 꼴의 범위는 지금처럼 그 줄을 해석 오류로 봅니다(결정 140, 148의 2). 그래서 기존 파일의 판정과 적합성 사례 245개의 기대 출력은 하나도 바뀌지 않았습니다. 수 타입의 위 한계, `bound` 줄, 열거할 값처럼 사람이 정할 새 값은 새 시험과 고정 자료(`tests/fixtures/c37/`의 `shop*.goethe`, `till*.goethe`, `shop*.world`, `bad_shop.*`, `bad_till.goethe`)에만 두었습니다. 소유자가 2026-12-06에 이 PR의 남은 질문 가운데 셋을 정했고(결정 149~151), 같은 날 문법과 의미의 선택 일곱에 권고안대로 답했으며(결정 152~158), 그 일곱을 넣으며 생긴 남은 질문 둘에도 권고안대로 답했습니다(결정 159, 160). 그 답을 이 PR에 넣었습니다.

- 어휘의 머리(#168이 다로 넘긴 것): 새 꼴에서는 머리를 첫 낱말(빈칸까지)로 가릅니다. `eventually …`, `defineX …`, `entity-x …`, `type: …`처럼 머리 낱말이 아닌 줄은 `vocab-head`의 `unknown`(결정 153. 옛 꼴은 지금처럼 접두로 가르고 모르는 머리를 버림), `record`는 아직 받지 않는 꼴(4단계)로 `record`입니다. 새 꼴의 `type` 줄 가운데 지금 읽지 않는 것은 버리지 않고 `vocab-head`의 `type-form`(`type Foo is texty`)과 `type-later`(`text`, `list of`, `set of`. 4단계)로 알립니다. 같은 선언(타입, 엔티티, 정의, 사건)을 두 번 적으면 뒤의 것이 앞의 것을 말없이 덮지 않고 `twice`, `entity … created by …`는 `entity-later`(4단계), 엔티티 머리에 낱말이 더 있으면 `entity-form`입니다.
- 어휘의 줄: 새 꼴은 부록의 꼴 밖의 줄을 말없이 받거나 버리지 않습니다. 필드 줄이 아닌 줄과 타입 뒤의 군글(`Won (changed)`, `Won (changes), at most 5`), 사건 아래의 `effect:`가 아닌 줄(`efect:`처럼 잘못 적어 효과가 빠지던 것), 정의의 `is` 앞의 줄, `vocabulary`와 `type` 아래의 줄은 새 코드 `vocab-line`입니다. `(changes)`는 타입의 끝에 두는 표지라 `one of Fast, Slow (changes)`의 마지막 값에 붙지 않습니다. 옛 꼴은 지금 그대로입니다. 머리만 있는 `event`와 괄호가 없는 `event Tick`은 새 꼴에서 `event-form`입니다. 옛 꼴은 지금처럼 접두로 가르고 모르는 머리를 버리며, 머리만 있는 `event` 줄도 지금 그대로입니다.
- 사건의 값(할 일 3): `event Insert(machine, coin: Coin, kind: Kind)` 꼴. 이름만 적은 인자는 사건이 가리키는 엔티티이고, `이름: 타입`은 값입니다. 값의 타입은 어휘에 선언한 수 타입, 열거 타입, `yes or no`의 이름 붙은 타입과 `yes or no`입니다(결정 154. 제안 문서 부록의 `event` 꼴을 그에 맞게 `eparam = Name | Name ":" ( Name | "yes or no" )`로 고침). 모르는 타입, 한계 없는 내장 타입(`integer`, `decimal`, `Count`), 괄호 안의 `one of`와 한계(쉼표가 인자를 가르므로 `Coin at most 500`이나 `integer between 0 and 5 inclusive`도 이름을 붙여 선언해 씀), 아직 받지 않는 글과 모음(`text`, `list of`, `set of`. 4단계), 엔티티 타입, 두 번 적은 이름은 `event-value`의 오류입니다. 필드 줄의 `(changes)`를 어휘가 기억합니다(`bound`가 씀). 이름만 적은 인자가 엔티티의 소문자 이름이 아니면 `event-value`의 `not-entity`입니다(5절). 선언이 틀리거나 아직 읽지 않는 타입은 그 선언의 오류(`type-limit`, `vocab-head`)만 내고, 그 타입을 쓰는 사건의 값과 `values`, `bound`는 "한계가 없다"나 "수 타입이 아니다" 같은 뒤따르는 오류를 내지 않습니다. 옛 꼴은 같은 이름의 인자와 매개변수를 두 번 적어도 지금처럼 읽습니다.
- 받는 사건의 `effect:`(결정 112, 135): 기능이 받는 사건에 `effect:`가 있으면 `effect-target`의 새 조각 `received`로 오류입니다. 범위 파일에 오류가 있어도 이 오류는 함께 냅니다. 내보내는 사건의 효과는 지금 그대로입니다.
- 정의의 매개변수(할 일 6, #167 남은 질문 15): `define change_due(machine: Machine) : Won`처럼 매개변수에 엔티티 타입을 적고, 매개변수가 없으면 괄호를 빼도 됩니다. 이름이 엔티티의 소문자 이름이 아닌 매개변수(`left: Machine`)도 그 타입으로 탐색과 근거 판정이 개체를 짝짓습니다. 값 매개변수(`amount: Won`. 값의 셈은 2단계의 `function`으로 씀, 결정 152), 타입을 적지 않았는데 엔티티의 이름이 아닌 매개변수(`define big(amount)`. 예전에는 값 매개변수로 몰래 쓰임), 모르는 타입, 두 번 적은 이름은 `define-param`입니다.
- 정의가 읽는 것(결정 103): 새 꼴의 정의는 인자로 받은 개체의 필드(와 그 경로로 닿는 조회)만 읽습니다. `count of`, `now`, 모든 인스턴스의 모음(`for m in machines`), 매개변수가 아닌 이름(`m1.credit`)을 읽으면 `define-reads`입니다. `yes`와 `no`는 이 판정에서 빼고 지금처럼 둡니다(식에서 그 낱말을 어떻게 읽는지는 이 단위의 일이 아님). 정의 안에서 괄호 없이 적은 매개변수 없는 정의의 이름(`is cap`)은 그 정의를 부르는 것이라 결정 103의 판정에 걸리지 않습니다(결정 158, 아래).
- 범위의 들어올 값(할 일 8): `values Coin: 100, 500, 1000`과 `values Kind: all`. 값은 그 타입의 값이어야 하고(한계, step의 눈금, `one of`), `all`은 1000개까지 엽니다. 음수는 숫자에 붙여 적고(`values Temp: -5, 0`. 결정 149) 다른 값처럼 그 타입의 값인지 봅니다. 정수가 아닌 값(`2.5`, `-1.5`)은 적을 수 없습니다. 처음 초안이 막던 `world-values`의 `grid`와 `one-of`는 없앴습니다. 그런 타입은 이제 타입 선언의 오류이고(아래), 그 타입의 `values` 줄은 뒤따르는 오류를 내지 않습니다. 모르는 타입, 수도 열거도 아닌 타입, 빈 값, 같은 값 둘, 같은 타입의 줄 둘은 `world-values`입니다. 처음 상태의 인스턴스 줄과 들어올 값은 따로 적습니다(12절).
- 수 타입의 눈금(결정 155, 157, 160): step의 눈금은 0부터이고(값은 step의 배수), 새 꼴에서는 타입의 한계도 step의 배수여야 합니다. `between 50 and 950 inclusive, step 100`은 `type-limit`의 새 조각 `grid`입니다(음수 한계도 0부터 셈). `one of`의 값이 step의 눈금 밖이거나(`integer KRW, one of 100, 250, 300, step 100`) 다른 한계 밖이면(`between 0 and 150 inclusive, one of 100, 200`. 한계를 `one of`의 앞에 적든 뒤에 적든 같음) 각각 `grid`와 새 조각 `outside`입니다. 선언이 틀린 타입이므로 그 타입의 값과 필드는 뒤따르는 오류를 내지 않습니다. 적는 차례와 상관없이 같은 뜻이 되게, 같은 한계(아래 한계, 위 한계, step, `one of`)를 두 번 적으면 새 조각 `twice`이고, `one of`를 적은 타입의 한계는 `one of`의 가장 작은 값과 가장 큰 값입니다(결정 160). 옛 꼴의 타입 줄은 지금 그대로 읽습니다.
- `values`가 없을 때(결정 108, 150): 기능이 받는 사건의 값의 수 타입을 범위가 `values`로 열지 않으면 `values-missing`입니다(`world` 줄이 없는 범위는 파일 이름으로 가리킴). `yes or no`(이름 붙은 것과 괄호 안의 것)와 열거 타입은 `values` 줄이 없으면 선언된 전체(예와 아니요, 열거의 모든 값)로 열고, `audit`의 전수 줄에 "선언된 전체"로 적습니다(결정 150. `--json`의 입력마다 `opened`가 `values`나 `declared`). 처음 초안은 `yes or no`를 같은 코드의 `yes-no`로 막고 열거 타입에도 `values` 줄을 요구했습니다. 열거 타입에 `values` 줄을 적어 좁히는 지금 꼴은 그대로 받습니다(남은 질문). `yes or no`의 `values` 줄은 받지 않습니다. 내보내는 사건의 값은 범위가 열지 않아도 됩니다.
- 음수 리터럴(결정 149): 새 꼴에서 숫자에 붙여 쓴 `-`는 음수 리터럴입니다. 식의 항(`machine.credit at least -100`, `a - -500`, `larger of -300 and a`, 효과의 양, 예시의 `expect`)과 범위의 `values`, `bound`, 인스턴스 줄의 값(`machine m1: price 1000, credit -500`)에 씁니다. 뺄셈은 양쪽을 띄운 `-`만이고, 한쪽만 붙인 `-`(`a -1`, `a- 1`, `a-1`), 이름 앞의 `-`(`-x`), 항 자리의 띄운 `-`(`at least - 1`)는 `expr-syntax`의 새 조각 `minus`입니다. 나에서 받던 새 꼴의 `a -1`(뺄셈)은 이제 오류입니다(새 꼴의 파일은 시험 자료뿐). 처음 초안이 범위의 음수를 막던 `world-values`와 `world-bound`의 `negative`를 없애고, 음수도 그 타입의 값인지와 한계 안인지를 봅니다. 옛 꼴은 지금 그대로입니다(`a -1`과 `a-1`은 뺄셈, `-1`은 항이 아님, 범위의 음수는 해석 오류).
- 인스턴스 줄의 생애 주기 상태(결정 151): 새 꼴에서도 인스턴스 줄에 상태를 적지 않습니다(`world-field`의 `state`. 상태 목록의 첫 값이 처음 상태). 바꾼 코드는 없고 그 판정을 지키는 시험을 더했습니다. 제안 문서 12절의 예를 이 결정에 맞게 고치는 것은 사입니다.
- `bound`(결정 109, 138): `bound Machine.credit: up to 1000`. `(changes)`인 수 필드에만 적고, 값은 그 타입의 한계 안이며, 처음 값(적지 않으면 0)이 그 안이어야 합니다(`world-bound`. 자리는 bound 줄). 탐색은 bound를 넘는 갱신에서 그 걸음을 끊고(행은 쓰인 것으로 침. `diff`와 `questions`의 구별도 같은 자리에서 멈춤), `check`가 새 코드 `scope-edge`의 주의 "범위의 끝: … 탐색을 끊었습니다. 그 너머의 상태와 공허함은 확인하지 않았습니다"와 처음 끊은 시나리오를 알립니다. 끊은 탐색은 그 너머에서 쓰일 행과 기한을 모르므로, 상태의 수로 끊은 탐색처럼 공허함(`vacuous`, `within-vacuous`)을 판정하지 않고 주의에 적습니다(결정 156). bound 안에서 닿지 못한 행과 기한의 주의를 따로 두는 것은 기대 출력이 바뀌므로 사에 넘겼습니다. 범위의 끝의 주의는 통과와 증거를 바꾸지 않습니다. bound 안에서도 타입의 한계를 넘는 효과는 지금처럼 오류입니다.
- 괄호 없는 부름(결정 158, 159): 새 꼴에서 매개변수 없는 정의는 괄호 없는 이름(`at most cap`)으로도 부르고 `cap()`도 받습니다. 표의 `when`, 문장, 예시의 `expect`, 효과의 양, 다른 정의의 본문에서 같습니다. 괄호 없는 이름은 호출이라 `not`과 `and`의 짝도 됩니다. 정의의 매개변수와 `for every`·`for some`·`sum of`·`within`의 묶은 변수가 같은 이름이면 그것이 먼저입니다. 정의의 결과는 수, 조건, 열거 값이라 경로의 머리(`cap.credit`), 모음(`for x in cap`), 조회(`machine of cap`), 사건의 인자(`count of Insert(cap)`) 자리의 이름은 지금처럼 이름입니다(`unknown-name`). 매개변수 있는 정의의 괄호 없는 이름도 지금처럼 `unknown-name`입니다. 괄호 없이 부르게 되며 쉽게 생기는, 자기 자신을 다시 부르는 정의(`define cap : Won is cap`, 다른 정의를 도는 것과 `cap()`도)는 값이 정해지지 않아 새 코드 `define-cycle`입니다(예전에는 탐색에서 내부 오류. 정의가 읽는 것(결정 103)과 상관없는 오류라 `define-reads`와 나눔). 이름이 겹쳐 막은 정의를 지나는 고리는 따로 알리지 않습니다(겹침의 오류만 냄. 그 본문이 겹친 이름을 쓰면 사람이 적지 않은 고리가 생기기 때문이고, 이름을 바꾼 뒤에도 고리가 있으면 그때 `define-cycle`). 이름이 섞이지 않게, 괄호 없이 부르는 정의의 이름이 열거 값, 엔티티의 소문자 이름, 사건의 값의 이름, `now`와 같으면 `vocab-head`의 새 조각 `define-name`이고, 범위의 인스턴스 이름과 같으면 `world-field`의 새 조각 `define`입니다(결정 159). 옛 꼴은 지금 그대로입니다. 제안 문서 8절과 11절의 예는 그대로 둡니다.
- 예시의 `trace:`: 새 꼴에서 항목이 `<사건>(<인스턴스>)`가 아니면 새 코드 `example-trace`입니다. 사건의 값을 싣는 trace의 꼴(`Insert(m1, coin: 500)`)은 아직 정해지지 않았고(17.2의 "먼저 정할 것"), 예전에는 그런 항목을 말없이 버려 틀린 예시가 통과했습니다.
- `audit`의 표시(#167이 다로 넘긴 것, 결정 107, 111, 133, 138): 새 꼴의 기능이면 신뢰 목록 아래에 "이 단위가 기대는 것"을 적습니다. 축소(bound 줄), 범위의 끝(끊은 곳의 수), 전수(입력의 열거한 값, 상태의 도달한 값), 겹침·빈틈(칸(상태, 사건)마다 그 칸의 조건 행들. 같은 행들의 칸은 한 번), 타입 한계(선언된 전체에서 "타입으로 확인"한 정의, 도달한 값에서 본 정의와 필드), `since`(타입으로 확인한 정의, 근거를 적은 정의와 효과, 근거 없이 탐색으로만 확인한 효과. 결정 111의 1)입니다. 탐색에서 한 번도 일어나지 않은 사건의 효과는 "확인하지 않음(탐색에서 일어나지 않은 사건)"으로 적습니다. 다시 만든 `checked` 증거가 없으면 탐색하지 않고 그렇게 적습니다. 옛 꼴의 기능에는 이 묶음이 없습니다.
- 진단: 새 코드 `vocab-head`, `vocab-line`, `event-value`, `define-param`, `define-reads`, `define-cycle`, `world-values`, `world-bound`, `values-missing`(과 `expr-syntax`의 새 조각 `minus`)은 `docs/guide-ai.md` §8의 어휘·범위 파일 행에, `example-trace`는 기능 파일의 형식 행에, `scope-edge`는 포화의 행에 묶었습니다(§8 표를 다시 만듦. 386줄 그대로). 새 조각(`type-limit`의 `grid`·`outside`·`twice`, `vocab-head`의 `define-name`, `world-field`의 `define`)은 기존 코드의 조각이라 §8 표의 행은 그대로입니다. 포화의 행은 결과와 뜻 칸을 범위의 끝까지 넓혔고, 허용 수정의 글은 `--json`의 `repairs`로 나가 기존 사례의 기대 출력에 들므로 바꾸지 않았습니다. C-40의 코드 `event-form`과 `vocabulary-form`은 `vocab-head`의 조각으로 합치지 않았습니다(같은 §8 행에 그대로 있음).
- 시험: `tests/test_c37_vocab_world.py`(124개), `tests/test_c37_expr.py`의 `NegativeLiterals`(6개)와 적합성 사례 `c37-` 열셋(`c37-check-scope-edge`, `c37-json-scope-edge`, `c37-json-vocab-forms`, `c37-json-world-values`, `c37-json-values-missing`, `c37-audit-reliance`, `c37-check-negative`, `c37-minus-errors`, `c37-audit-declared`, `c37-type-grid`, `c37-check-bare-call`, `c37-bare-call-clash`, `c37-json-define-cycle`). 처음 단위 시험은 고치기 전에 옛 꼴을 지키는 넷을 빼고 52개가 실패했고(독립 검토 뒤에 더한 31개는 옛 꼴을 지키는 하나를 빼고 그 수정 전에 모두 실패), 처음 사례 여섯은 고치기 전의 커밋(`b53e8cd`)에서 모두 실패했습니다. 결정 149~151을 넣으며 더한 시험 15개(`NegativeLiterals` 6, `WorldNegatives` 5, `MissingValues` 2, `LifecycleState` 1, `Audit` 1)는 지금 판정을 지키는 다섯(옛 꼴의 식, 옛 꼴의 범위, 범위의 띄운 `-`, 열거의 `values` 줄로 좁힘, 인스턴스 줄의 상태)을 빼고 그 수정 전의 커밋(`9b9f1fc`)에서 모두 실패했고, 그 결정으로 고친 이 PR의 시험 가운데 넷(범위의 음수 값, `bound`의 음수, 받는 사건의 `yes or no`, 전수 줄의 입력)도 실패했습니다. 새 사례 셋과 바뀐 사례 둘(`c37-json-world-values`의 음수 줄, `c37-json-values-missing`의 자료)도 `9b9f1fc`에서 실패했습니다. 결정 103의 판정으로 `tests/test_c37_expr.py`의 나 시험 넷(`m1.mode`를 읽는 정의, 모든 기계의 합, 타입 없는 매개변수 `left`, `right`를 쓰는 둘)을 그 판정에 맞게 고쳤습니다. 결정 152~158을 넣으며 더한 시험 18개(`TypeGrid` 9, `BareDefineCalls` 9)는 지금 판정을 지키는 다섯(step 없는 타입, 한계 안의 `one of`, 매개변수 있는 정의, 옛 꼴 둘)을 빼고 그 수정 전의 커밋(`e72ccec`)에서 모두 실패했고, 그 결정으로 고친 이 PR의 시험 셋(0에서 세지 않는 격자, step 밖의 `one of`, 정의 안의 괄호 없는 정의 이름)도 실패했습니다. 새 사례 셋(`c37-type-grid`, `c37-check-bare-call`, `c37-bare-call-clash`)도 `e72ccec`에서 실패했습니다. 그 변경의 독립 검토 뒤에 더한 시험 8개(`TypeGrid` 3, `BareDefineCalls` 5)는 그 수정 전의 커밋(`d78d373`)에서 모두 실패했습니다. 그 수정의 검토 뒤에 더한 시험 둘(겹쳐서 막은 정의의 지어낸 고리, 읽는 단계의 묶은 변수)과 고친 시험 넷(`within`의 변수, 매개변수와 묶은 변수, 조회, 자기를 부르는 정의) 가운데 지어낸 고리와 `define-cycle`의 시험, 새 사례 `c37-json-define-cycle`은 그 수정 전의 커밋(`a273467`)에서 실패했고, 나머지는 지금 판정을 지키는 것이라 지키는 곳을 하나씩 되돌린 사본에서 실패하는 것을 보았습니다. 결정 152, 153은 이미 막던 것이라 바꾼 코드가 없고, 지키는 시험(`bad_shop.goethe`의 값 매개변수와 모르는 머리)은 그대로입니다. 결정 159, 160도 이미 그렇게 판정하던 것이라 바꾼 코드가 없고, 지키는 시험(`BareDefineCalls`의 겹치는 이름 셋과 사례 `c37-bare-call-clash`, `TypeGrid`의 `one of` 타입의 한계와 두 번 적은 한계)은 그대로입니다. 지키는 곳(`parse_num_type`의 두 번 적은 한계와 `one of`의 한계, `bare_name_clash`, 범위의 인스턴스 줄)을 하나씩 되돌린 사본에서 각각 그 시험이 실패하는 것을 보았습니다.
- 문서: `tests/README.md`에 이 단위의 절(사례 표와 고치기 전의 결과)을 더했습니다. 소유자의 답 열둘을 `docs/decisions.md`의 결정 149~160으로 적고, 그 문서 지도와 제안 문서 머리의 결정 범위를 95~160으로 고쳤습니다. 제안 문서 부록은 사건의 값의 꼴(결정 154)과 그 아래의 설명(결정 154, 155, 157~160)만 고쳤고, 8절과 11절의 예는 그대로입니다. 부록의 `define`이 아직 `param = Name | Name ":" Type`이라 값 매개변수를 허락하는 것처럼 읽히는 것(결정 152)은 고치지 않고 프로젝트 세션에 넘겼습니다.
- 정하지 않은 것: 효과의 대상이 `(changes)`인지와 자기 필드의 효과를 `does`로 옮기는 것(결정 112)은 라, 받는 사건이 어휘에 선언되어야 하는지와 새 꼴의 탐색 통과 줄의 글은 사, 사건의 값으로 탐색을 가르는 것은 라, `audit`의 경계 줄은 4단계(17.5), 검사기 판 줄은 마에 넘기기를 권고했습니다. bound 안에서 닿지 못한 행과 기한의 주의(결정 156의 나)는 사에 넘겼습니다. 담는 자리와 인스턴스 줄에서 step과 `one of`의 소속, `sum of`와 `count of`의 위 한계, 처음 값의 기본 0, 수의 `is one of`, 열거 타입의 `values` 줄로 좁히는 꼴을 남길지는 PR의 남은 질문에 적었습니다.

평가 반복 1바퀴(`docs/reviews/2026-12-06-review-loop-1.md`)의 실험을 `9b9f1fc`와 이 PR의 머리에서 다시 돌렸습니다. 이 PR이 닫은 것은 발견 11(타입 한계는 음수를 받지만 식과 범위에 음수 리터럴의 꼴이 없음)과 설계 변경 1(음수 리터럴의 꼴, 결정 149), 설계 변경 2(범위에서 받은 사건의 예-아니요 값을 여는 꼴, 결정 150)입니다. 발견 1~8과 10은 C-40이 닫은 그대로입니다(`tests/test_c40_review_fixes.py`와 `c40-` 사례 넷이 통과). 열린 것은 그대로입니다.

- 발견 9(새 꼴에서 어휘 효과의 양이 근거 없이 탐색으로만 확인되고, `always` 행이 내보내는 효과의 `since guard`는 `since-guard` 오류)와 설계 변경 3~5(거절하는 함수의 `always`에서 `result`의 뜻, `when` 칸의 `always`와 결정표의 `any`, 근거 규칙의 문장과 효과의 근거를 적는 꼴)는 소유자의 답을 기다립니다.
- 옛 꼴의 머리만 있는 `event` 줄의 내부 오류(AttributeError)와, 옛 꼴에서 타입이 없는 필드의 탐색 값 계산의 내부 오류(TypeError)도 그대로입니다. 새 꼴의 머리만 있는 `event` 줄은 이 PR이 `event-form`으로 막았습니다.

### C-42: 평가 반복 2바퀴의 반영 가운데 검사기 (PR #171)

소유자가 2026-12-06에 정한 평가 반복의 둘째 바퀴(goethe-lang 0.2.31, `main`의 `b53e8cd`. 평가는 프로젝트 세션)의 반영 가운데 검사기 쪽입니다(문서 쪽은 C-41). C-37 다(PR #169)가 병합된 `main`의 `aabe00c` 위에서 했고, 발견마다 지시에 적힌 재현을 그 커밋의 사본에서 먼저 다시 냈습니다. 고친 것마다 그 오류를 잡는 시험(`tests/test_c42_review_fixes.py`)이나 적합성 사례(`c42-` 열넷)를 더했습니다. 발견과 처리의 기록은 `docs/reviews/2026-12-06-review-loop-2.md`의 5절입니다.

- 발견 1: 옛 꼴에서 낱말 `event` 하나뿐인 머리 줄이 AttributeError로 멈추던 것을 `event-form` 오류 한 줄로 막았습니다. 새 꼴은 다가 이미 막아 시험만 더했습니다.
- 발견 2: 옛 꼴에서 타입이 빈 필드(`on_hand :`, `on_hand`)는 읽을 때 `entity-form` 오류(조각 `field`)이고, 탐색의 값 계산에서 종류가 맞지 않는 값을 견주거나 셈하면(`at least line`) TypeError 대신 새 코드 `value-kind` 오류 한 줄입니다. 옛 꼴의 식에 타입 규칙을 새로 두지는 않았습니다. `entity-form`의 글은 까닭을 앞에 둡니다(`entity 줄에 이름이 없습니다: entity`).
- 발견 4: UTF-8이 아닌 기능, 어휘, 범위 파일은 자리와 상관없이 새 코드 `file-encoding` 오류 한 줄입니다(그 바이트가 있는 줄을 가리킴). 예전에는 EUC-KR 어휘는 "어휘 … 을(를) 찾지 못했습니다"라는 틀린 안내였고, 뒤쪽에 그 바이트가 있는 어휘와 범위는 UnicodeDecodeError로 멈췄습니다. 어휘를 찾을 때 같은 폴더의 UTF-8이 아닌 다른 파일은 어휘를 가리지 않습니다.
- 발견 5: 옛 꼴에서 자기를 부르거나 서로 부르는 정의는 RecursionError 대신 탐색 중의 `define-cycle` 오류 한 줄입니다(새 꼴은 다가 읽을 때 막음).
- 발견 6과 결정 161: 새 꼴의 식은 `yes`, `no`를 예·아니오의 값으로 읽습니다. 예·아니오 값의 조건은 `<경로> equals yes`, `<경로> equals no`만이고, 맨 경로(`machine.lit`)는 조건의 자리(불변식, `whenever`, `not`, 표의 `when`, 결과 타입이 `yes or no`인 정의의 본문)에서 `expr-kind` 오류입니다. `is not yes`, `is not no`는 받지 않고(결정 164), 차례를 바꾼 `yes equals …`와 예·아니오 값끼리의 견주기는 소유자가 정하지 않아 지금은 오류입니다. 새 꼴의 범위는 예·아니오 필드에 `yes`나 `no`를 꼭 적습니다(다른 글이나 빠진 값은 `world-field`. 결정 165).
- 발견 14: `audit`의 겹침·빈틈 줄은 1단계의 닫힘 검사대로 "구문으로(G와 not G)"라고 적습니다.
- 다가 넘긴 멈춤: 범위의 인스턴스 줄의 위 첨자 숫자(`on_hand ²`)는 두 꼴 모두 ValueError 대신 `world-field`("수를 적어야 합니다") 오류 한 줄입니다.
- 결정 162(설계 변경 2-4)와 166: 새 꼴에서 갈래가 다른 같은 이름의 선언(`type Machine`과 `entity Machine` 따위)과 한 엔티티의 같은 이름의 필드 둘도 오류이고(같은 갈래의 둘은 다가 이미 막음), 기능이 쓰는 어휘의 이름이 같은 폴더의 파일 둘 이상에 있으면 새 코드 `vocabulary-twice` 오류입니다(`tests/fixtures/c37`에서 `vend.goethe`를 바로 돌리면 `bad_types.goethe`를 고르던 것). 아직 받지 않는 선언(`record`, `type … is text`, `list of`, `set of`, `entity … created by`, `removed by`)은 옛 꼴에서도 "아직 받지 않는 꼴"의 오류입니다. 같은 이름의 어휘 파일과 겹친 선언은 옛 꼴에서 기존 사례와 goethe-playground의 시험의 판정이 바뀌어 새 꼴에만 넣었습니다.
- 결정 163(설계 변경 2-5): `test --impl`의 무작위 실행도 범위의 `bound`를 넘은 걸음까지 견주고 그 실행을 끊습니다. 끊은 수를 `test`의 출력("범위의 끝  : …")과 `--json`의 `scope_edges`, `audit`의 범위의 끝 줄과 `reliance.walk_edges`에 적습니다(새 꼴만. `format`은 올리지 않음).
- 결정 167: 새 꼴에서 한 `one of` 안에 같은 값을 두 번 적으면 그 선언의 오류입니다(이유 조각 `one-of-twice`). 필드(`state : one of Idle, Collecting, Idle`)는 `vocab-line`, 열거 타입과 정의의 결과 타입은 `vocab-head`, 수 타입의 `one of`는 `type-limit`입니다. 예전에는 말없이 받아, 생애 주기의 대상 필드이면 닫힘 검사가 상태를 셋으로 세었습니다("상태 3 × 수신 사건 2 = 6칸"). 서로 다른 `one of`가 같은 값을 쓰는 것과 기능의 식 `is one of …`, 옛 꼴은 그대로입니다(적합성 사례 `c42-one-of-twice`).
- C-41이 넘긴 것: 제안 문서 17.2·17.3의 자판기 문장(1단계의 완료 조건은 2행을 1행의 부정으로 쓴 판, 8절 전문 그대로는 2단계)을 박는 문서 시험을 더했습니다(`ProposalVendingTest`).
- 결정 161~163과, 그 PR의 남은 질문 넷(1, 4, 5, 6)을 소유자가 2026-12-07에 권고안대로 정한 결정 164~167을 `docs/decisions.md`에 적고(161과 162에는 그것을 정한 결정을 가리킴), 제안 문서 머리의 결정 범위를 95~167로 고쳤습니다. `docs/guide-ai.md` §8의 진단표를 다시 만들었고(`value-kind`, `file-encoding`, `vocabulary-twice`), 치트북 11절의 어휘 머리 행에서 `record Line`과 머리만 있는 `event` 줄의 글을 고쳤습니다. `tests/README.md`에 이 작업의 절(사례 표와 고치기 전의 결과)을 더했습니다.

기대 출력이 바뀐 기존 적합성 사례는 넷입니다. `c03-json-vocabulary-errors`(`entity-form`의 params에 `reason`이 더해짐), `c21-json-internal-error`(예전 자료인 "불변식이 이름을 수와 비교함"이 `value-kind` 오류 한 줄이 되어, 내부 오류의 본보기를 매개변수 없는 정의의 IndexError로 바꿈), `c37-audit-declared`와 `c37-audit-reliance`(겹침·빈틈 줄의 글)입니다. C-37의 시험 가운데 맨 경로의 예·아니오 값을 조건으로 받던 것과 옛 꼴의 `record`를 버리던 것은 결정 161, 162에 맞게 바꿨습니다.

이 작업으로 닫힌 발견은 1, 2, 4, 5, 6, 8, 10, 13, 14와 다가 넘긴 위 첨자입니다. 열린 것은 다음과 같습니다.

- 발견 9("칸"과 "정의"의 낱말)와 12(`scope-edge`의 안내 글)는 C-37 사의 몫입니다. 발견 11은 다가 결정 158로 닫았습니다.
- 소유자가 정하지 않은 것: 예·아니오 값의 그 밖의 견주기(`yes equals …`, 예·아니오 값끼리)와 결과 타입이 `yes or no`인 정의(2단계 전에 소유자에게 묻습니다), 결정 167을 수 타입의 `one of`와 정의의 결과 타입에도 대고 기능의 식 `is one of`에는 대지 않은 읽기(결정 167의 4), 앞 글자로 가르는 머리(`vocabularyX Foo`, `entityX Foo`), 설계 변경 2-1과 2-3.
- 고치지 않고 남긴 멈춤 하나: 옛 꼴에서 매개변수 없는 정의의 본문에 뺄셈이 있으면(`define spare() : Count` / `  is 3 - 1`) 탐색이 IndexError로 멈춥니다.

### C-37 라: goethe 2 1단계의 라: 표의 새 꼴 (PR #172)

goethe 2 1단계(C-37)의 넷째 단위 "라. 표의 새 꼴"입니다(제안 문서 `docs/proposals/goethe-2-core-grammar.md` 17.2의 "PR 나눔과 차례" 라 행: 할 일 4와 5). 새 꼴의 표는 머리 줄에 `grammar: 2`를 적은 파일에서만 받고, 6칸 행은 표지가 있어도 지금처럼 읽습니다(결정 140). 그래서 기존 파일의 판정은 그대로이고, 적합성 사례 272개 가운데 기대 출력이 바뀐 것은 셋입니다(글과 목록만 바뀌고 종료 코드와 오류의 코드는 그대로. 아래 "시험"). 소유자가 2026-12-06에 정한 평가 반복의 설계 변경 셋(1-4, 1-5, 2-3)을 결정 168~170으로 적고 이 단위에 넣었습니다. 소유자가 2026-12-07에 이 단위의 남은 질문 가운데 문법과 의미를 고르는 일곱에 답한 것(모두 이 단위의 권고대로)을 결정 171~177로 적고 넣었습니다. 같은 날 그 일곱을 넣으며 낸 남은 질문 가운데 열에 답한 것(모두 이 단위의 권고대로)을 결정 178~187로 적고 넣었습니다. 이것도 새 꼴에서만 바뀌고, 옛 꼴의 판정, 기존 진술의 판별 질문 수, 승인 기록은 그대로입니다(새 꼴의 파일은 결정 183, 184, 187로 변이와 판별 질문 수가 바뀜).

- 생애 주기 표의 7칸 행(할 일 4): `| # | in | on | when | next | does | emits |`. `does`는 대상 자신의 `(changes)` 필드의 갱신이고 없으면 `nothing`, 여럿이면 `;`로 잇습니다. 갱신은 `becomes`, `increases by`, `decreases by` 셋이고, 한 행에서 같은 필드를 두 번 갱신하면 `row-update`입니다. `does`의 `for every x in <모음>: …`는 원소마다의 양을 더하고 `becomes`가 섞이면 오류입니다(결정 114). 한 행의 `when`, `does`, `emits`는 모두 사건이 오기 전의 값을 읽습니다(8절). 열거 필드와 예·아니오 필드도 `becomes`로 바꿉니다(결정 177. 아래). 펼친 꼴(`core.py`)에서 새 꼴의 행은 `does`의 갱신과 내보낸 사건의 어휘 효과가 한 갱신 묶음에 든 전이가 됩니다.
- 조건 없는 행(결정 168): 새 꼴의 행(7칸 행과 `reactions` 표의 행)에서 조건이 없으면 `when` 칸에 `any`를 적습니다. `always`를 적으면 `row-form`의 `always`입니다. 6칸 행은 지금처럼 `always`를 읽습니다.
- 내보내는 사건(할 일 4): `emits` 칸의 사건은 늘 괄호를 적고(`Vended()`), 값을 이름으로 싣습니다(`ChangeGiven(amount: …)`). 엔티티 인자를 적지 않으면 행의 대상이고, 대상과 다른 엔티티는 이름으로 적습니다(`Reserved(line: line)`). 내보냄의 `for every x in <모음>: <사건>(…)`는 원소마다 내보냅니다(`per`는 받지 않음, 결정 114). 사건에 없는 인자, 두 번 적은 인자, 빠진 값, 이름으로 적어야 할 엔티티 인자는 `row-emit`이고, 꼴이 틀린 내보냄은 `row-form`의 `emit`이며, `for every`의 `in` 뒤가 모음이 아니면 `row-form`의 `collection`입니다. 내보낸 값이 그 타입의 한계를 벗어나면 탐색이 `negative-reached`로 알립니다. 내보낸 사건의 어휘 효과는 그 사건의 엔티티 인자와 이름 붙은 값만 보고 행의 이름은 들이지 않으며(효과의 인자는 이름으로 묶음. 6칸 행은 지금처럼 차례로), 첫 엔티티 인자가 대상 엔티티의 다른 인스턴스이면(`for every x in machines: Vended(machine: x)`) 그 사건은 그 인스턴스의 것으로 셉니다.
- 이름의 묶음(결정 113): 행에서 쓰는 이름은 대상, `on` 칸의 사건이 모두 같은 이름과 타입으로 싣는 값, `for every`의 변수, 열거 값, 매개변수 없는 정의입니다. 그 밖의 이름은 `row-name`이고, `for every`의 변수가 이미 묶인 이름(대상이나 받은 사건의 값)을 가리면 `row-name`의 `shadow`입니다. `on` 칸의 사건 가운데 일부만 싣는 값의 이름은 그 행에서 맨 이름(열거 값 따위)이고, 행을 실행할 때도 그 값을 묶지 않습니다. 행이 묶는 값은 표를 읽을 때 정하므로 `questions`의 변이가 행의 칸 하나를 떼어 `on` 칸이 줄어도 남은 칸의 묶음은 그대로입니다.
- 받은 사건의 값: 탐색은 표가 읽는 값만 범위의 `values`대로 가르고, 읽지 않는 값은 가르지 않습니다(`audit`의 전수 줄에 어느 쪽인지 적음). `diff`와 `questions`의 비교는 두 판이 읽는 값을 합쳐 넣고, 새 판에서만 선언하고 읽는 값도 새 판에 넘깁니다. 이전 예시가 새 표가 읽는 값을 싣지 않으면 `diff`는 그 예시를 `example-conflict`로 알립니다. 예·아니오 값을 `when` 칸에서 맨 이름으로 쓰면 결정 161, 164대로 `expr-kind`의 `yesno-bare`입니다.
- 상태 없는 `feature`(할 일 5, 결정 102): `reactions <엔티티>` 표. 칸은 번호, `on`, `when`, `does`, `emits`이고 끝은 처리, `ignored`, `impossible since`, `handled by`입니다. 기능은 `lifecycle`과 `reactions` 가운데 정확히 하나를 가지고(둘이면 `row-form`의 `both`), 받는 사건마다 행이 있어야 합니다(`reactions-missing`). 같은 사건의 `when` 갈래는 생애 주기 표처럼 `G`와 `not G`의 짝입니다. 엔티티에 상태 필드가 없어도 됩니다. 행별 시나리오는 상태를 적지 않고, 닫힘 검사와 탐색의 글(조건 확인, 빈칸에 도달)은 상태 자리에 "(상태 없음)"을 씁니다. `questions`의 대상은 `reactions #1, #2 의 조건`, `reactions #1 의 칸 Add`처럼 표의 이름과 받는 사건으로 적습니다.
- 근거(결정 169): 새 꼴의 행이 담는 값(`does`의 새 값, 내보내는 사건의 수 값)은 `since`가 있으면 탐색이 보고, `since guard`는 `when`이 있는 행에서만 씁니다(조건 없는 행이면 `since-guard`의 `any`). `since`가 없으면 구간 산술로 "타입으로 확인"하고, 확인되지 않으면 `no-basis`의 `row`입니다. 어휘의 효과에는 근거를 적지 않고(grammar 2 어휘의 효과에 `since`를 적으면 `effect-target`의 `since`), 조건 없는 행이 내보내는 효과가 타입으로 확인되지 않으면 `no-basis`의 `effect-any`입니다. `when`이 있는 행이 내보내는 효과와 6칸 행이 내보내는 효과는 지금처럼 탐색이 도달한 값에서 봅니다. 번호가 같은 행이 여럿이어도 행마다 봅니다. `audit`의 `since` 줄은 행이 담는 값마다 근거를 적고, 구간 산술이 확인한 자리만 "타입으로 확인"(`type`), 확인되지 않은 자리는 "근거 없음"(`unbased`)이라 합니다.
- 예시와 시나리오의 꼴(17.2의 "먼저 정할 것"): `trace`의 사건은 `Insert(m1, coin: 1000)`처럼 대상 다음에 값을 이름과 함께 적습니다. 새 꼴의 표를 가진 기능에서만 받고, 값은 그 타입에 들어야 하며 표가 읽는 값은 빠뜨릴 수 없습니다(`example-trace`의 `value`. 한 걸음에 같은 값을 두 번 적으면 `twice`. 6칸 행의 기능에서는 `old-table`로, 그 기능이 받는 값 없는 꼴을 알림). 행별 시나리오는 `m1: Collecting → Idle, credit 1000 → 0, emits ChangeGiven(m1, amount: 500), Vended(m1)  (lifecycle #2)`처럼 바뀐 필드(`does`가 바꾼 필드와 내보낸 사건의 어휘 효과가 바꾼 대상 자신의 필드)의 이전 값과 이후 값, 내보낸 사건의 값을 적습니다. `--json`의 `trace`는 값이 있는 걸음을 `["Insert", "m1", {"coin": 1000}]`처럼 셋째 자리에 적습니다.
- `test --impl`과 `monitor`: 표가 받는 사건의 값을 읽거나 내보내는 사건에 값을 싣는 기능은 사건의 값을 싣는 구현 접점과 로그(1단계의 마)가 들어오기 전이라 새 코드 `values-not-yet`으로 받지 않습니다(종료 코드 2). 값이 없는 `reactions` 표의 기능은 상태 필드 없이 대조합니다.
- `questions`(결정 170, 171, 172): `as`가 붙은 식의 자리를 "단위를 바꿔 붙인 식" 목록으로 늘 보이고(머리줄 "(사람이 판정할 자리. 자리마다 변이를 만듭니다)"), 정의와 문장뿐 아니라 표의 행(`when`, `does`, `emits`)과 어휘의 효과의 `as`에서도 변이를 만듭니다(결정 171). 행의 변이의 대상은 목록의 이름(`lifecycle #1 의 'as pieces'`, 효과는 `사건 <사건> 의 효과 의 'as <단위>'`)과 같습니다. 새 꼴의 행에서는 내보내는 사건 하나를 빼는 변이와, `does`의 갱신 하나를 지우는 변이(연산자 `update`), `increases by`와 `decreases by`를 맞바꾸는 변이(연산자 `sign`)를 만듭니다(결정 172). 수 필드의 `becomes`는 지우기만 하고, 열거·예·아니오 필드의 `becomes`는 그 타입의 다른 값으로 바꾼 변이(연산자 `value`, `Lit → Dark`)도 만듭니다(결정 183. 새 값이 값의 이름일 때만). `for every`의 갱신은 하나로 셉니다. 효과의 `as`는 그 기능이 내보내는 사건의 것만 목록에 올리고 변이를 만들고(결정 184), `as`의 값을 `step`이 1보다 큰 타입에 담으면 변이는 상수를 그 `step`만큼 바꿉니다(결정 187. `step 100`인 자리의 500을 600, 400으로. 담는 식이 바로 `as`의 값일 때 더하고 빼는 리터럴만이고, 리터럴이 없으면 값 전체에 `step`을 더하고 뺌). 갱신을 지운 변이의 질문은 두 줄 모두에 그 필드를 보입니다(`total 1 → 0`과 `total 1 → 1`). 옛 꼴의 행에는 `does`가 없어 옛 꼴의 변이와 질문 수는 그대로입니다(주문 접수는 변이 35개 그대로).
- 담는 자리의 소속과 눈금(결정 173): 담는 자리의 값은 한계 안일 뿐 아니라 그 타입의 값(`step`의 눈금 위, `one of`이면 그 가운데 하나)이어야 합니다. 탐색은 `does`의 새 값, 내보내는 사건의 값, 효과가 바꾼 필드(새 꼴 파일의 6칸 행 포함), 정의의 결과에서 `negative`의 `member`로 알리고, 범위의 인스턴스 줄의 값과 항목의 수(`A x 3`), 적지 않은 바뀌는 수 필드의 0은 `world-field`의 `member`입니다(항목의 수가 한계를 넘으면 `limit`). 구간 산술이 구간과 함께 식의 값이 늘 그 배수인 수(눈금)를 셉니다. 리터럴은 그 값, 필드·받은 값·정의의 결과는 그 타입의 눈금(`step`, `one of`이면 값들의 최대공약수), 더하기·빼기·`larger of`·`smaller of`·`remainder of`는 최대공약수, `times`는 곱, `divided by … rounded … to n`은 n이고, `remainder of a by b`는 0 ≤ a < |b|이면 a의 눈금입니다. 한계 안이고 눈금이 그 타입의 `step`의 배수이면 타입으로 확인되고, 아니면 `no-basis`의 `row-member`, `define-member`, `effect-any-member`입니다(글에 "150 의 배수"처럼 눈금을 적음). `one of` 타입에 담는 식은 그 식이 가질 수 있는 값의 모임을 세어 모두 그 타입의 값이면 타입으로 확인합니다(결정 178. `Returned(coin: coin)`. 리터럴, `one of` 타입의 받은 값·필드·정의의 결과, `as`, `since`, 더하기·빼기, `times`, `larger of`, `smaller of`를 세고 값 256개까지). 세지 못하면 구간이 그 값 하나이거나 `one of`가 0에서 센 눈금의 한 토막일 때만 타입으로 확인합니다. 소속을 보는 자리가 탐색이 한계를 보는 자리 모두인 것은 결정 185가 확인했습니다. 허락하는 값의 글은 범위의 `values` 줄과 같습니다.
- 열거의 비교(결정 174): 서로 다른 열거 타입 사이의 `equals`, `is not`, `is one of`는 새 꼴에서 `expr-kind`입니다. 열거 값인 식이 가질 수 있는 값의 모임을 필드의 `one of`, 이름 붙은 열거 타입, 받는 사건의 값의 타입, 정의의 결과 타입으로 알고, 맨 이름(`Idle`)과 `is one of` 목록의 이름은 다른 쪽 열거의 값이어야 하며(`enum-value`), 타입을 아는 양쪽은 값의 모임이 같아야 합니다(차례는 가리지 않음, `enum-types`). 한쪽이라도 값을 모르거나 양쪽이 맨 이름이면 받습니다(결정 179, 180이 확인. 늘 같은 값의 비교를 막는 것은 수와 함께 뒤에 정함). 같은 규칙을 내보내는 사건의 열거 값과 `becomes`가 담는 열거 값에도 씁니다.
- 수의 `is one of`(결정 175): 왼쪽이 수이면 정수 리터럴의 목록을 받습니다(`coin is one of 100, 500`, 음수 리터럴 포함, 단위는 왼쪽의 것). 이름과 수를 섞으면 `expr-syntax`의 `oneof-values`, 열거의 왼쪽에 정수 리터럴이면 `expr-kind`의 `oneof-number`, 수의 왼쪽에 이름이면 `expr-kind`의 `oneof`입니다. 옛 꼴은 지금처럼 이름만 받습니다.
- 이름 붙은 열거 타입의 생애 주기 필드(결정 176): `type Phase is one of Idle, Collecting`과 `state : Phase`도 생애 주기 필드로 받습니다. 상태의 차례는 type 줄의 차례이고 처음 상태는 첫 값입니다. 옛 꼴은 지금처럼 `unknown-subject`입니다.
- 열거·예·아니오 필드의 `becomes`(결정 177): `does`의 `becomes`가 열거 필드와 예·아니오 필드도 바꿉니다(`machine.lit becomes yes`). 그 필드에 `increases by`, `decreases by`는 `row-update`의 `becomes`, 새 값의 `since`는 `row-update`의 `word-since`이고(결정 182가 확인), 새 값이 그 필드의 타입의 값이 아니면(예·아니오 필드에 수나 조건, 열거 필드에 다른 열거의 값) `expr-kind`의 `update`입니다. 참조, 목록, 글 필드는 지금처럼 `row-update`의 `number`입니다(글을 "수, 열거, 예·아니오 필드가 아닙니다"로 고침). 바뀌는 열거·예·아니오 필드는 관찰하는 상태에 들어 시나리오(`lit no → yes`), `audit`의 도달한 값, `test --impl`의 `observe()`(값의 이름 "yes", "no", 열거 값)에 나옵니다. 새 꼴의 범위는 이름 붙은 열거 필드를 바뀌든 아니든 꼭 적고(`world-field`의 `missing`, 결정 181. 생애 주기의 상태 필드는 빼고), 이름 붙은 열거 필드에 적은 값은 그 타입의 값이어야 합니다(`world-field`의 `value`). 식의 맨 이름은 인스턴스를 먼저 가리키므로 새 꼴의 범위는 열거 값이나 `yes`, `no`와 같은 이름의 인스턴스를 받지 않습니다(`world-field`의 `enum-name`, 결정 186이 확인). 같은 까닭으로 새 꼴의 매개변수 없는 정의의 이름이 `yes`, `no`이면 `vocab-head`의 `define-name`입니다(결정 186의 3. 결정 159의 목록에 더함). `becomes`의 새 값이 조건이면 필드를 모르는 읽을 때 다른 오류와 함께 `expr-kind`의 `becomes`로 알립니다.
- 진단: 새 코드 `row-form`, `row-update`, `row-emit`은 `docs/guide-ai.md` §8의 기능 파일 형식 행에, `row-name`은 이름의 행에, `reactions-missing`은 빈칸의 행에, `values-not-yet`은 지원하지 않는 구문의 행에 묶었습니다(§8 표를 다시 만듦. 386줄 그대로). 기존 코드에 더한 조각은 `example-trace`의 `form`·`old-table`·`value`·`twice`, `effect-target`의 `since`, `since-guard`의 `any`, `no-basis`의 `row`·`effect-any`·`row-member`·`define-member`·`effect-any-member`, `expr-kind`의 `value`·`oneof-number`·`enum-value`·`enum-types`·`update`·`becomes`, `expr-syntax`의 `oneof-values`, `world-field`의 `member`·`enum-name`, `negative`의 `member`, `vocab-head`의 `clash-yesno`입니다. `expr-kind`의 `oneof`는 수의 `is one of`를 알리는 글로 고쳤습니다. C-37 나가 더한 `since-guard`의 `always`는 효과의 근거가 행으로 옮겨 가서(결정 169) `any`가 대신하고 없앴습니다. 새 코드에도 조각(`row-form`의 `collection`, `row-name`의 `shadow`, `row-update`의 `becomes`·`word-since`, `values-not-yet`의 `received`·`emitted` 따위)이 있습니다. `audit --json`의 입력마다 새 꼴의 기능이 그 값을 읽으면 `"read": true`를 더했고(읽지 않는 값에는 키가 없음), 형식의 판은 올리지 않았습니다. 결정 178~187로 더한 코드는 없고, 조각은 결정 186의 3의 `vocab-head`의 `clash-yesno` 하나입니다.
- 시험: `tests/test_c37_tables.py`(55개)와 적합성 사례 `c37-table-` 열넷. 단위 시험은 옛 꼴을 지키는 셋을 빼고 52개가, 새 사례 열넷은 모두 고치기 전의 커밋(`a4d00f9`)에서 실패했습니다. PR을 올리기 전의 독립 검토가 찾은 다섯(효과의 환경, 내보낸 사건의 인스턴스, 내보내는 값만 있는 기능의 대조, 모음이 아닌 `for every`, `diff`의 새 값)은 고치고 시험 여덟을 더했습니다. 둘째 독립 검토(여러 검토자)가 찾은 것 가운데 열(효과의 인자를 이름으로 묶음, `for every`의 변수의 가림, 두 번 적은 값, 번호가 같은 행의 근거, `audit`의 타입 확인, 6칸 행의 빈 값 조각과 그 글, 시나리오의 효과 필드, `diff`의 값이 없는 이전 예시, `reactions`의 `test --impl`)도 고치고 시험 열을 더했습니다. 결정 169로 기존 시험 둘(`test_c37_expr.py`의 `test_since_guard_needs_a_when`, `test_c37_vocab_world.py`의 `test_effects_of_events_the_exploration_never_raised_are_not_claimed`)을 고쳤고, `test_c37_core.py`의 `EveryConformanceCaseExpands`가 이 단위를 기다리며 모든 갱신에 어휘의 효과를 요구하던 것을 새 꼴의 행의 `does`와 `sends`에 맞췄습니다(6칸 행에서 보는 것은 그대로). 기대 출력이 바뀐 기존 사례 셋은 `c37-json-basis`(정의의 `since guard`가 쓸 수 없는 자리라는 글이 결정 169의 자리를 알림), `c37-json-vocab-forms`(6칸 행의 기능에서 값을 싣는 `trace`의 글이 이 단위가 정한 꼴을 알리고 `params`에 `reason`이 더해짐), `c37-questions-as`(결정 170의 목록 한 줄과, 결정 171로 바뀐 그 목록의 머리줄)입니다. 결정 171~177을 넣으며 `tests/test_c37_answers.py`(57개)와 적합성 사례 열하나(`c37-questions-as-table`, `c37-table-questions-does`, `c37-table-named-state`, `c37-enum-types`, `c37-table-becomes-word`, `c37-table-becomes-errors`, `c37-table-becomes-kinds`, `c37-table-one-of-numbers`, `c37-one-of-errors`, `c37-store-member`, `c37-world-member`)를 더했습니다. 단위 시험은 옛 꼴과 지금 판정을 지키는 12개를 빼고 45개가, 새 사례 열하나는 모두 그 수정 전의 커밋(`a2e8e01`)에서 실패합니다. 결정 171~177을 넣은 뒤의 셋째 독립 검토(네 갈래의 검토자 넷)가 찾은 것 가운데 재현된 일곱(같은 이름의 인스턴스와 열거 값, 항목의 수의 소속, 맨 이름의 `is one of`, 아무것도 보지 않던 시험 하나와 틀린 설명 하나, PR 본문의 없는 절, 다시 찍지 않은 `site/`)도 고쳤습니다. 결정 178~187 가운데 판정이나 출력을 바꾸는 다섯을 넣으며 `tests/test_c37_answers2.py`(36개)와 적합성 사례 넷(`c37-value-set`, `c37-world-named-enum`, `c37-table-questions-word`, `c37-questions-as-step`)을 더했습니다. 단위 시험은 옛 꼴과 가장 좁은 꼴과 지금 판정을 지키는 9개를 빼고 27개가, 새 사례 넷은 모두 그 수정 전의 커밋(`477374b`)에서 실패합니다. 독립 검토가 찾은 것(값의 이름과 같은 이름의 받은 값을 담거나 그 이름으로 바꿔 넣는 값 변이를 만듦, 상한을 타입의 값의 모임 자신에는 쓰지 않음, `on` 칸에 사건이 여럿인 새 꼴의 행이 실행할 때는 일부 사건만 싣는 값을 묶어 검사와 값 변이가 본 맨 이름과 어긋남, 매개변수 없는 정의의 이름 `yes`, `no`를 받음)도 고쳤습니다. 뒤의 둘은 `477374b` 전부터 있던 것입니다. 같은 결정으로 `test_c37_answers.py`의 기대 셋(효과의 `as` 변이가 `500 → 600`, `400`, 받은 `coin`을 그대로 내보내면 근거가 필요 없음, 늘 0인 양을 더하는 효과는 타입으로 확인)을 고쳤습니다. 이 단위가 더한 `c37-table-questions`는 결정 172로 변이 12개가 16개가 되었고(더한 넷은 모두 문장이 기각해 질문 수는 그대로), 같은 결정으로 `test_c37_expr.py`의 기대 둘(`Coverage.test_intervals`의 `remainder of machine.credit by (machine.price + 1)`은 이제 근거가 없음, `Review.test_instances_and_counts_follow_the_model`의 범위 줄 `quantity 1`을 `Won`의 눈금 위인 `quantity 100`으로)을 고쳤습니다.
- 문서: 소유자의 답 셋을 `docs/decisions.md`의 결정 168~170으로, 2026-12-07의 답 일곱을 결정 171~177로 적고(결정 170은 "채택(일부 대체됨)". 132, 109, 133, 148, 161, 167에 되짚는 링크), 그 문서 지도와 제안 문서 머리의 결정 범위를 95~177로 고쳤습니다. 제안 문서는 8절, 11절, 13절의 표와 부록의 조건 없는 행을 `any`로(결정 168), 10절의 근거 규칙을 "담는 자리마다 먼저 타입으로 확인하고, 확인되지 않은 자리에만 `since`를 요구한다"로 시작하게 하고 효과의 근거를 적었습니다(결정 169). 8절 "핵심 꼴로 펼치기"의 끝 문단이 "1단계의 첫 PR이 정한다"고 적어 17.2와 어긋나던 것을 고쳐 이 단위가 정한 `trace`와 시나리오의 꼴을 적고, 8절 "이전 값"의 시나리오 예를 실제 출력으로 바꿨습니다. 결정 171~177에 맞춰 제안 문서 4절의 타입 표와 "암묵적인 변환", 8절의 생애 주기 필드와 `does` 칸과 갱신 세 낱말, 10절의 비교 낱말과 단위 규칙의 `as`와 열거, 근거의 눈금, 12절의 인스턴스 줄과 "선언된 전체", 16.3의 2, 17.2의 할 일 3, 4, 7, 부록의 덧붙임을 고쳤습니다. 2026-12-07의 둘째 답 열을 결정 178~187로 적고(결정 171, 172, 173, 177은 "채택(일부 대체됨)". 132, 133, 159, 165, 170, 174에 되짚는 링크, 결정 180의 미룬 것은 "아직 정하지 않은 것"에), 문서 지도와 제안 문서 머리의 결정 범위를 95~187로 고쳤습니다. 결정 178~187에 맞춰 제안 문서 8절의 갱신 세 낱말과 핵심 꼴의 판정, 10절의 `as`·열거·`one of`의 확인, 12절의 인스턴스 줄, 16.3의 2, 17.2의 할 일 4, 7, 8, 부록의 덧붙임을 고쳤습니다. `docs/guide-ai.md`는 줄을 더하지 않고 생애 주기 머리줄의 줄(이름 붙은 열거 타입)과 `observe()`의 주석(바뀌는 열거·예·아니오 필드)에 덧붙였습니다(386줄 그대로). `tests/README.md`에 이 단위의 절(사례 표와 고치기 전의 결과)을 더했습니다. `docs/guide-ai.md`는 결정 178~187로 바꾸지 않았습니다.
- 정하지 않은 것: 효과의 대상 꼴, 효과의 대상과 대상 자신의 필드에 주는 효과, 시나리오에서 내보낸 사건의 차례는 PR의 남은 질문에 적었습니다. 결정 171~177을 넣으며 가장 좁은 꼴로 둔 열셋 가운데 열은 결정 178~187로 정해졌고, 남은 셋(다른 엔티티를 가리키는 참조끼리의 비교, 경로 없는 `lifecycle` 머리줄, `audit`의 열거·예·아니오 값의 차례)과 결정 178~187을 넣으며 가장 좁은 꼴로 둔 것(`one of` 타입의 값의 모임에서 나누기와 반올림, `remainder of`, 합계, `for every` 안의 갱신을 세는 것, 값의 이름이 아닌 `becomes`의 값 변이와 같은 시나리오의 질문을 합치는 것, 1만큼 두는 `as` 자리(식 안에 섞인 `as`, 곱하거나 나누거나 고르는 식 안의 리터럴)와 `one of` 타입에 담는 `as`의 변이, 매개변수 없는 정의의 이름 `yes`, `no`를 막는 것)은 지금 그대로 두고 사에서 다시 보도록 권고와 함께 적었습니다. 늘 참이거나 늘 거짓인 비교를 막는 것은 결정 180대로 수와 함께 뒤에 정합니다. grammar 2 파일의 6칸 행과 `always`를 오류로 올리는 것은 사의 몫입니다.

평가 반복 1바퀴(`docs/reviews/2026-12-06-review-loop-1.md`)의 발견 9의 실험(새 꼴 어휘 `shop.goethe`의 효과와 6칸 행의 `till.goethe`)을 `a4d00f9`와 이 PR의 머리에서 다시 돌렸습니다.

- 닫힘: 발견 9의 뒷부분(효과에 `since guard`를 쓰면 `always` 행에서 `since-guard` 오류)은 이제 효과에 근거를 적지 않는 꼴이라 `effect-target`의 `since`입니다(결정 169). 설계 변경 4와 5는 결정 168, 169로 닫혔습니다. 평가 반복 2바퀴(`docs/reviews/2026-12-06-review-loop-2.md`)의 설계 변경 2-3은 결정 170의 1과 3으로 목록이 들어왔고, 2의 넓힘(`as` 변이를 표의 행과 효과로)은 결정 171로 닫혔습니다(사례 `c37-questions-as-table`에서 행의 `as` 두 자리가 변이를 만들고 그 가운데 둘이 질문이 됨).
- 열림: 발견 9의 앞부분(효과의 양이 근거 없이 탐색으로만 확인됨)은 새 꼴의 행에서는 `when`이 있는 행이면 내보내는 행의 `when` 아래에서 탐색이 보는 것이 결정 169의 꼴이고, 조건 없는 행이면 타입으로 확인합니다. 6칸 행이 내보내는 효과는 결정 169의 4대로 지금처럼 탐색만 보며, 사가 6칸 행을 오류로 올리면 남지 않습니다. 그 밖의 열린 발견은 그대로입니다.

### C-43: 평가 반복 3바퀴의 반영 (PR #173)

소유자가 2026-12-06에 정한 평가 반복의 셋째 바퀴(`main`의 `a4d00f9`. 평가는 프로젝트 세션)의 반영입니다. C-37 라(PR #172)가 병합된 `main`의 `b358722` 위에서 했고, 발견마다 그 커밋에서 먼저 다시 낸 뒤에 고쳤습니다. 문법과 의미는 다르게 정하지 않았습니다. 고친 것마다 시험(`tests/test_c43_review_fixes.py`)이나 적합성 사례(`c43-` 아홉)를 더했고, 고친 것을 박는 시험과 사례는 `b358722`의 사본에서 실패하는 것을 먼저 보았습니다(그대로인 동작을 지키는 시험 열넷과 예시 셋의 사례는 그 사본에서도 통과). 기존 적합성 사례의 기대 출력은 바뀌지 않았습니다. 짧은 기록은 `docs/reviews/2026-12-07-review-loop-3.md`입니다.

- 오류 2: 어휘의 다른 선언이 `yes`나 `no`를 값 이름으로 쓰면(`type Answer is one of yes, no`) 바르게 쓴 `machine.lit equals yes`가 `expr-kind` 오류였습니다. 예·아니오 값의 오른쪽(`equals`의 오른쪽)에 온 맨 이름 `yes`, `no`는 같은 이름의 열거 값보다 먼저 예·아니오의 값으로 읽습니다(결정 161의 1). 같은 까닭으로 막혔던 이웃 둘(`does`의 `becomes yes`, 예·아니오 타입의 사건 값)도 고쳤고, 근거를 붙인 값(`yes since …`)도 같습니다. 열거 타입의 자리의 `yes`는 지금처럼 그 열거의 값이고, 묶인 변수와, 결정 186이 막는 인스턴스 이름과 매개변수 없는 정의의 이름은 그대로입니다.
- 오류 6: `observes`의 `emitted : none`(과 `nothing`)이 사건 이름으로 읽혀 "송신 사건 none 을(를) 내보내는 행이 없습니다"였습니다. 받지 않는 것은 그대로이고, 새 코드 `emitted-none`이 그 줄을 빼라고 알립니다(옛 꼴도 같음). `docs/guide-ai.md` 4절과 치트북의 `observes` 행에 한 문장씩 더했습니다.
- 오류 7: `whenever (A) and (B): …`가 "':' 가 필요함"이라고만 했습니다. 판정(`expr-syntax`)은 그대로이고, 괄호를 한 겹 더 둘러 `whenever ((A) and (B)): C`나 `whenever A: ((B) and (C))`로 쓰라고 알립니다. 결과 쪽의 `and`(예전에는 "해석되지 않은 부분이 남음")도 같은 안내입니다.
- 멈춤 가(PR #172가 넘긴 것): `sum of … for x in <수>`처럼 모음이 아닌 것을 돌면 탐색이 TypeError로 멈췄습니다. 새 꼴은 읽을 때 `expr-kind`("… 은(는) 모음이 아닙니다")이고, `for every`, `for some`의 `in`과 `<목록 필드> of <모음>`(그 이름이 모음의 엔티티에서 목록이 아닌 필드일 때)도 같습니다. 새 꼴에서는 예전에 말없이 지나던 것(개체 하나나 이름·열거 필드의 글자를 돎)도 읽을 때 오류입니다. 옛 꼴은 판정을 읽을 때로 당기지 않습니다(결정 140). 탐색이 식을 평가할 때는 꼴을 가리지 않고, 예전에 TypeError로 멈추던 값(수, 예·아니오 따위)을 돌 때만 새 코드 `not-collection` 오류 한 줄이고, 예전에 멈추지 않고 돌던 값(이름 필드의 글자, 개체 하나)은 예전처럼 돌아 판정이 그대로입니다(diff가 옛 꼴의 예시를 새 꼴의 모형에서 돌릴 때도 같음). 예시를 그 진술의 모형에서 돌리는 `check`와 `diff`의 자체 검사에서는 예시의 `expect`도 사람이 답한 예시와의 충돌(`example-conflict`)이 아니라 같은 오류 한 줄이고, 자리는 그 예시(어휘의 정의 안에서 났으면 그 정의)입니다. `diff`가 이전 예시를 새 진술의 모형에서 다시 돌릴 때와 `questions`가 예시를 변이의 모형에서 돌릴 때는 다른 평가 오류처럼 그 예시가 거짓(충돌)입니다. 그 모형이 그 식을 처음 평가하게 할 수 있어, 자기 모형에서는 통과하는 예시로 멈추지 않습니다.
- 멈춤 다(PR #172가 넘긴 것): `test --impl`에서 구현이 사건의 값에 목록을 실으면 대조(`impl.compare`)가 TypeError로 멈췄습니다. 멈추지 않고 불일치로 보고합니다. 같은 자리의 이웃 셋(사건 대신 수 하나나 빈 값을 내보냄, 견줄 것이 있는데 `observe()`가 사전이 아닌 값을 돌려줌)도 불일치로 보고합니다(예전에는 TypeError, IndexError, AttributeError). 견줄 것이 없는 걸음(상태 필드도 바뀌는 필드도 없는 `reactions` 표)에서는 목록이나 글을 돌려주는 `observe()`가 예전처럼 맞음이고, `in`을 받지 않는 값(수, null, 예·아니오)은 예전에 TypeError였으므로 불일치입니다.
- 문서(오류 3, 4, 5, 7): 제안 문서 `docs/proposals/goethe-2-core-grammar.md`의 17.2에 할 일 13(`does`와 내보낸 값의 변이 연산자. 라가 넣은 결정 171, 172, 183, 184, 187의 변이 말고는 사의 몫)을 더하고 단위 표의 사와 16.3의 표 아래에 적었습니다. 머리의 "고치지 않은 것"에 C-42의 PR(결정 161~167)과 C-37 라의 PR(결정 168~187)을, 15절의 표에 행 넷(결정 150, 161~167)을, 12절의 전수 표에 결정 150을, 부록의 덧붙임에 넷을 더했습니다. 10절의 괄호 규칙에 `whenever`의 한 문장을 더했습니다. 13절과 17.2의 완료 조건이 새 예시 자리를 가리킵니다.
- 예시(오류 5): `docs/proposals/goethe-2-examples/`에 1단계 꼴의 카운터(`counter/`), 신호등(`light/`), 번호표(`dispenser/`)와 그 README를 넣었습니다. 카운터와 신호등은 `c37-table-counter`, `c37-table-light`의 시험 자료를 옮겼고, 번호표는 `reactions` 표입니다. 번호표의 2행 `when`은 명세의 `dispenser.upcoming equals 3`이 아니라 1행의 부정 `not (dispenser.upcoming less than 3)`입니다(1단계의 `when` 갈래는 한쪽이 다른 쪽의 `not`인 짝만 받음). 셋 모두 `check`를 통과하고 적합성 사례 `c43-example-*`가 지킵니다. `docs/decisions.md`의 폴더 표에 그 자리를 적었습니다.
- PR을 열기 전의 독립 검토와 그 고침의 검증 두 바퀴가 찾은 것도 고쳤습니다. 예전에 멈추지 않던 입력(옛 꼴에서 이름 필드나 개체 하나를 도는 식, 그런 옛 꼴의 예시를 grammar: 2 판에서 돌리는 `diff`, 견줄 것이 없는 걸음의 목록이나 글인 `observe()`)의 판정이 바뀌던 것을 되돌렸고, `<목록 필드> of <모음>`의 Traceback, 예시의 `expect`가 `example-conflict`가 되던 것, `diff`가 새 파일의 이름에 이전 파일의 줄을 붙이던 것, `diff`의 자체 검사가 그 진술의 예시를 충돌로 내던 것, `yes since …`를 고쳤습니다. 시험이 없던 갈래(구현 대조의 사전·목록 안의 목록·사전으로 낸 사건, 바뀌는 필드나 상태 필드만 있을 때의 `observe()`, 옛 꼴의 emits 칸의 `none`, `questions`의 예시, 오류의 자리 전체)에도 시험을 더했고, 그대로인 동작을 지키는 시험은 오류 2의 입력과 섞이지 않게 고정 자료를 갈랐습니다. 모두 시험이 있습니다.
- `docs/guide-ai.md` §8의 진단표를 다시 만들었고(`emitted-none`, `not-collection`), `tests/README.md`에 이 작업의 절을 더했습니다.

이번 바퀴의 발견 가운데 닫힌 것은 오류 1(C-37 라의 결정 181), 2, 3, 4, 5, 6, 7과 멈춤 가, 다입니다. 열린 것은 다음과 같습니다.

- 오류 8(`diff`의 같은 글 두 줄)은 C-37 사로 넘겼습니다.
- 소유자가 정하지 않은 것: 열거 값의 이름으로 `yes`, `no`를 막을지, 멈춤 나(grammar 2 어휘의 효과의 양에 쓴 없는 이름이 탐색에 가서야 "알 수 없는 이름"이 됨). 둘 다 그 PR의 남은 질문에 권고와 함께 적었습니다.

### C-37 마: goethe 2 1단계의 마: 기록 형식 2판과 구현 접점 (PR #174)

goethe 2 1단계(C-37)의 다섯째 단위 "마. 기록 형식 2판과 구현 접점"입니다(제안 문서 `docs/proposals/goethe-2-core-grammar.md` 17.2의 "PR 나눔과 차례" 마 행: 할 일 9). 로그 감시(`monitor`)가 기록 형식 2판의 줄을 읽고, 구현 대조(`test --impl`)의 접점이 사건의 값을 주고받습니다. 그래서 라가 두었던 `values-not-yet`을 거두었습니다. 옛 로그 꼴은 그대로 읽고, 사건의 값을 읽거나 싣는 기능(라가 `values-not-yet`으로 거절하던 기능)만 2판의 로그와 값을 주고받는 접점을 요구하므로 기존 파일의 판정은 그대로입니다(고치기 전의 검사기가 받던 기능은 `monitor`와 `test --impl`, `audit`의 결과와 건수가 같음). 바뀐 기대 출력은 거둔 코드의 사례 하나입니다(아래 "시험"). 소유자가 이 단위의 남은 질문으로 두었던 평가 반복 3바퀴의 설계 변경 3-4를 2026-12-08에 정한 것(결정 188)과, 같은 날 이 단위의 남은 질문 일곱에 답한 것(결정 189~195)도 넣었습니다. 결정 189~195는 이 단위의 동작을 그대로 두므로 판정과 출력은 바뀌지 않았고, 기록과 문서의 글이 바뀌고 결정 193의 로그 쪽을 지키는 단위 시험 하나와 결정 190의 로그 쪽을 지키는 단언 하나를 더했습니다.

- 기록 형식 2판(할 일 9, 결정 125, 136): 로그의 줄 `{"v": 2, "seq": …, "t": …, "dir": "in"|"out", "event": …, "args": {…}}`을 읽습니다. 첫 `seq`는 0 이상의 아무 정수이고 그 뒤는 줄마다 꼭 1씩 늘며, `t`는 0 이상의 정수(초)이고 줄지 않습니다(결정 191). `args`에는 사건의 엔티티 인자(인스턴스의 이름)와 값을 이름으로 모두 싣습니다. 수는 그 타입의 가장 작은 단위로 센 정수(예·아니오 값과 실수는 아님)이고, 열거 값과 예·아니오 값은 이름(글)입니다(결정 193). 받은 사건의 값은 범위의 `values` 줄이나 선언된 전체가 여는 값이어야 하고(탐색이 넣어 보는 값과 같음, 결정 108, 150), 모델에는 표가 읽는 값만 들어갑니다. 내보낸 사건은 값까지 진술이 내보낸 사건과 견주어, 진술에 없는 출력과 빠진 출력의 글에 값을 이름으로 적습니다(`ChangeGiven(m1, amount: 1000)`). 진술이 대상만 정해 내보내는 사건(여섯 열의 행, 7열 행이나 `if broken`이 내보내는 어휘에 없는 사건. 모델은 사건과 대상만 내보냄)은 사건과 대상으로 견주므로, 2판의 줄이 다른 인자와 값을 모두 실어도 맞고, 어휘에 없는 내보낸 사건은 `args`에 대상의 소문자 이름 하나(`{"machine": "m1"}`)를 싣습니다(받은 사건은 어휘에 선언해야 하고, 아니면 `undeclared`. 결정 190). 한 로그에는 한 꼴만 쓰고, 2판의 줄은 `grammar: 2`의 기능에만 씁니다(결정 192). 옛 꼴(`t`, `dir`, `event`와 대상의 소문자 이름)은 1단계 안에서 그대로 읽습니다(옛 꼴을 오류로 올리는 것은 사). `v` 키가 있는 줄을 2판으로 읽되, 사건의 값을 읽거나 싣지 않는 기능에서 옛 꼴의 키를 모두 갖춘 줄은 `v`가 있어도 옛 꼴로 읽습니다(대상이 `V`이거나 목록 항목의 필드나 덧붙인 키가 `v`인 옛 로그). 값을 다루는 기능은 2판의 줄만 받으므로 대상의 소문자 이름이 2판의 키(`v`, `seq`, `t` 따위)여도 2판으로 읽습니다.
- 구현 접점(`docs/guide-ai.md` §7): `Service(world)`, `handle`, `observe()`는 그대로이고, 사건의 값을 읽거나 싣는 기능에서 값을 싣는 받은 사건은 `handle("Insert", "m1", coin=500)`처럼 이름 붙은 인자로 넣으며, 구현은 값을 싣는 사건을 끝에 `{이름: 값}` 사전을 붙여 돌려줍니다(`("ChangeGiven", "m1", {"amount": 500})`). 키는 사건의 값의 이름과 꼭 같아야 하고(결정 194), 수는 정수(예·아니오 값과 실수는 아님), 열거 값과 예·아니오 값은 이름입니다(결정 193). 꼴이 다르면 불일치로 보고하고(`emits ChangeGiven(m1, 100)`), 꼴이 틀린 값은 JSON으로 적습니다(`amount: "0"`). 진술이 대상만 정해 내보내는 어휘의 사건은 로그처럼 사건과 대상으로 견주고(구현은 선언된 인자와 값을 그 꼴로 모두 싣거나 대상만 실음. 선언에 없는 인자나 값을 더 실으면 어긋남), 어휘에 없는 사건과, 진술이 대상만 정해 내보내는 사건 가운데 2판이 아직 읽지 않는 것(엔티티 인자가 없거나 첫 엔티티 인자가 대상이 아니거나 목록의 항목을 싣는 사건)은 `(사건, 인스턴스)` 그대로 돌려줍니다. 값의 이름이 `event`나 `self`여도 받도록 문서의 서명을 `handle(self, event, order_id, /, **values)`로 적었습니다(결정 195). 값을 읽거나 싣지 않는 기능은 예전처럼 `handle(사건, 인스턴스)`로 부르고 돌려준 꼴 그대로 견줍니다(값을 싣는 사건에도 사전을 붙이지 않음). 전수 대조는 받는 사건의 값을 표가 읽지 않는 것까지 모든 조합으로 넣어 보고, 탐색이 찾은 시나리오에서 표가 읽지 않는 값은 범위가 여는 값(범위의 `values` 줄이나 선언된 전체)의 첫 값으로 채웁니다. 무작위 실행은 조합에서 고릅니다. 불일치의 시나리오에는 넣은 값을 적습니다(`[["Insert", "m1", {"coin": 100}]]`). 검사기와 구현 프로세스 사이의 JSON 줄(`implhost.py`)은 걸음에 `{이름: 값}`을 더한 내부의 꼴이고, 2판의 줄을 구현과 그대로 주고받는 것은 어댑터 프로토콜(C-18)이 정합니다.
- `bound`를 넘은 로그(결정 188): `monitor`는 범위의 `bound`를 넘은 로그를 끊지 않고 끝까지 진술과 대조하고(고치기 전 그대로), 받은 사건을 넣은 뒤의 상태가 `bound`를 넘은 걸음의 수 n(결정 189)을 출력의 머리줄 다음에 "bound 를 넘은 걸음 n개를 진술과 대조함"으로, `--json`의 `beyond_bound`에 적습니다. `audit`은 "이 단위가 기대는 것"의 범위의 끝에 다시 대조한 로그마다 같은 글을 적고 `--json`의 `reliance.log_edges`(`[{"log", "count"}]`)에 둡니다. 넘은 걸음이 없으면 키와 글을 두지 않아 `bound`를 넘지 않은 로그의 출력은 `--json`까지 그대로입니다. `format`은 올리지 않았습니다(사의 몫).
- 어휘에 선언하지 않은 받는 사건(결정 190): 새 꼴에서는 받는 사건(`observes`의 `received:`에 적은 사건)을 모두 어휘에 선언합니다. 이 단위는 결정 기록과 로그 쪽의 판정(2판의 로그에서 선언하지 않은 받는 사건은 `log-syntax`의 `undeclared`, 고치기 전 그대로)만 넣었습니다. `check`가 새 꼴에서 선언하지 않은 받는 사건을 오류로 올리는 것과 그에 걸리는 시험 자료(`Insert`·`Refund`를 선언하지 않은 어휘 `Wallet`을 쓰는 것)의 이전은 사의 몫이고, 그때까지 `check`와 `test`는 지금처럼 받습니다.
- 거둔 것: `values-not-yet`(라). `test --impl`과 `monitor`가 사건의 값을 읽거나 싣는 기능을 받습니다.
- 진단: 새 코드는 없습니다. `log-syntax`에 2판의 조각 스물하나(`v`, `extra`, `seq`, `seq-order`, `t-int`, `t-order`, `dir`, `event`, `args`, `mixed`, `grammar`, `need-v2`, `undeclared`, `in-params`, `out-params`, `args-keys`, `entity`, `value-kind`와 그 글에 넣는 `kind-int`·`kind-name`, `value`)를 더했고, 꼴이 틀린 값은 로그에 쓴 그대로의 JSON으로 적습니다(`(받은 값: "2")`). 범위에 없는 인스턴스는 옛 꼴처럼 `unknown-order`입니다. `values-not-yet`을 레지스트리에서 지우고 `docs/guide-ai.md` §8의 표를 다시 만들었습니다(386줄 그대로). `log-syntax`의 할 일 글(`guide("log")`)은 옛 꼴의 글 그대로입니다(기존 사례 둘의 기대 출력이 바뀌므로 사에서).
- 시험: `tests/test_c37_log.py`(49개)와 적합성 사례 열다섯(`c37-log-`의 열둘과 `c37-test-impl-`의 셋). 단위 시험은 지금 출력을 지키는 다섯(옛 꼴의 기능, 값을 다루지 않는 기능의 예전 접점, "v" 키가 있는 옛 꼴의 로그 셋)을 빼고 마흔넷이, 새 사례는 옛 꼴의 로그가 그대로인 것을 지키는 `c37-log-light-old`를 빼고 열넷이 고치기 전의 커밋(`28b36b7`)에서 실패했습니다. 결정 188의 단위 시험 여섯(`BeyondBound`) 가운데 넷은 그 결정을 넣기 전의 이 단위의 검사기에서도 실패했습니다. 독립 검토로 더한 단위 시험 열셋(`SubjectOnlyOutputs`, `OldFormLogs`와 `Syntax`·`Implementation`의 다섯) 가운데 열하나는 그 검토 전의 이 단위의 검사기에서 실패했습니다. 두 번째 독립 검토로 더하거나 고친 단위 시험 넷(선언에 없는 인자를 실은 구현의 출력, 대상의 이름이 2판의 키인 값을 다루는 기능, 경보의 선언에 없는 인자, 구현의 출력을 견주는 법)은 그 검토 전의 이 단위의 검사기에서 실패했습니다. 세 번째 독립 검토로 더하거나 고친 단위 시험 둘(2판이 읽지 않는 사건을 내보내는 경보, 구현의 출력을 견주는 법의 빠진 인자와 대상이 아닌 첫 인자)은 그 검토 전의 이 단위의 검사기에서 실패했습니다. 결정 193을 적으며 더한 단위 시험 하나(`Syntax.test_word_values_are_names`. 예·아니오 값과 열거 값을 JSON의 `true`나 수로 쓰면 `value-kind`)와 결정 190을 적으며 `Syntax.test_received_events`에 더한 단언(기능이 받는 사건이지만 어휘에 선언이 없는 `Wallet`의 `Insert`는 2판에서 `undeclared`)은 지금 동작을 지키는 것이라 그 결정 전의 이 단위의 검사기(`c746ff1`)에서 통과합니다. 바뀐 기대 출력은 하나입니다. 라의 `c37-table-json-values-not-yet`(`values-not-yet`, 종료 코드 2)을 지우고 같은 입력을 `c37-log-json-empty`(위반도 증거도 없음, 종료 코드 0)로 옮겼습니다. 기존 시험 둘을 고쳤습니다. `test_c37_tables.py`의 `NotYetCompared`(셋)는 거둔 코드를 보던 것이라 지웠고(55개 → 52개), `test_diagnostics.py`의 `--json` 사례의 시나리오 걸음은 둘이거나 끝에 `{이름: 값}` 사전을 더한 셋입니다(라가 정한 예시의 걸음의 꼴). 고정 자료는 `tests/fixtures/c37-log/`이고(독립 검토의 `pay*`와 `vend_noread*` 포함), 결정 188의 범위는 C-42의 `tests/fixtures/c42/bound/bound.world`를 씁니다.
- 문서: `docs/guide-ai.md` §7의 접점(`handle(self, event, order_id, /, **values)`, 값의 꼴, 2판의 로그 줄)과 §8, `README.md`의 구현 대조 문단, `tests/README.md`의 "기록 형식 2판과 구현 접점", 제안 문서 5절의 1단계 문단, 15절의 표, 부록(문법 요약) 끝의 덧붙일 것 목록, 17.2의 할 일 9와 10, "PR 나눔과 차례"의 사 행, 머리의 결정 범위(95~195)를 고쳤습니다. 소유자의 답을 `docs/decisions.md`의 결정 188~195로 적고(사용자가 직접 정함), 그 문서 지도의 결정 범위, 결정 목록 머리의 글, 결정 125, 136, 163, 188의 대체 관계에 되짚는 글을 더했습니다. 검사기의 주석 몇 곳(`monitor.py`, `impl.py`, `implhost.py`, `registry.py`)에 결정 189~195의 번호를 달았습니다(판정과 출력은 그대로).
- 정하지 않은 것: 목록의 항목을 인자로 싣는 사건, 대상이 아닌 엔티티 인자를 가진 받는 사건, 범위가 열지 않는 받은 값, 구현의 시나리오에서 표가 읽지 않는 값을 채우는 값, 2판과 옛 꼴을 가르는 법, 대상만 정한 출력을 견주는 법(2판이 읽지 않는 사건 포함), 값을 주고받는 접점을 쓰는 기능의 범위, 결정 188을 넣으며 고른 것(글의 자리, `--json`의 키, 위반을 본 로그, 새 꼴의 기능의 옛 꼴 로그), 결정 190을 넣으며 새로 생긴 것(`check`의 진단의 코드와 글, 선언한 받는 사건의 엔티티 인자가 대상 하나가 아닐 때, 이전 도구가 받는 사건의 선언을 더할지)은 가장 좁은 꼴로 두고 PR의 남은 질문에 권고와 함께 적었습니다.

평가 반복 3바퀴의 설계 변경 3-4(`bound`를 넘는 로그)는 결정 188로 닫혔습니다(사례 `c37-log-bound`, `c37-log-json-bound`, `c37-log-audit-bound`). 이 단위의 남은 질문 가운데 일곱은 결정 189~195로 닫혔고, 판정과 출력은 바뀌지 않았습니다(지금 동작을 지키는 단위 시험 하나와 단언 하나를 더함). 그 보고서는 저장소 밖에 있어 그 밖의 실험은 다시 돌리지 않았습니다. 라의 PR(PR #172)이 넘긴 `values-not-yet`은 거두었습니다(닫힘). 그 밖의 열린 발견은 그대로입니다.

### C-44: 평가 반복 4바퀴의 반영 (PR #175)

소유자가 2026-12-06에 정한 평가 반복의 넷째 바퀴(`main`의 `28b36b7`. 평가는 프로젝트 세션)의 반영입니다. C-37 마(PR #174)가 병합된 `main`의 `5a6f66d` 위에서 했고, 오류마다 그 커밋에서 먼저 다시 낸 뒤에 고쳤습니다. 오류를 고치며 문법과 의미는 다르게 정하지 않았습니다. 고친 것과 소유자의 답으로 판정이 바뀐 것마다 시험(`tests/test_c44_review_fixes.py`, 31개)이나 적합성 사례(`c44-` 열다섯)를 더했고, 그것을 박는 시험 열아홉과 사례 열은 `5a6f66d`의 사본에서 실패하는 것을 먼저 보았습니다(그대로인 동작을 지키는 시험 열둘과 예시의 사례 다섯은 그 사본에서도 통과). 짧은 기록은 `docs/reviews/2026-12-08-review-loop-4.md`입니다.

- 오류 1: 새 꼴에서 결과 타입이 `yes or no`인 정의의 본문에 맨 `yes`나 `no`를 쓰면 받아서, 탐색이 `no`도 참으로 평가했습니다. 다른 조건의 자리(표의 `when`, 문장, `and`·`not`·`whenever`의 항)와 같이 `expr-kind`("no 은(는) 조건이 아닙니다")로 막습니다. 예·아니오의 상수를 조건으로 받을지는 정하지 않았습니다. 옛 꼴은 그대로입니다.
- 오류 2: 구간 산술의 나눗셈이 반올림 방향을 보지 않고 위 끝은 올림, 아래 끝은 내림으로 세어, `0~5400`을 500으로 내림한 범위를 `0~11`로 보고 "since 근거가 없습니다"를 냈습니다. 끝점마다 그 식의 반올림 방향을 그대로 댑니다(`down`은 양 끝 내림, `up`은 양 끝 올림, `toward zero`와 `half` 계열도 양 끝에 그 방향). 다섯 방향 모두 몫에 대해 줄지 않아 범위는 여전히 실제 값을 모두 덮습니다. 받던 글은 그대로 받고, "식의 범위"를 적은 기존 기대 출력은 바뀌지 않았습니다.
- 오류 3: `questions`가 원본 진술에서 이미 어긋나는 예시(거짓이거나 평가되지 않는 `expect`)를 변이마다 "이미 답한" 근거로 세어 질문 0개와 종료 코드 0을 냈습니다(옛 꼴도). 변이를 돌기 전에 원본 모형에서 예시를 돌려, 어긋나는 예시가 있으면 `check`와 같은 충돌 진단(`example-conflict`)으로 끝냅니다(종료 코드 1). `check`를 통과하는 진술의 `questions` 출력은 그대로입니다.
- 오류 4: 예시 `counter/`는 그대로 두고, 예시 폴더의 README와 제안 문서 13절·17.2에 "카운터는 `lifecycle` 표의 시험 자료(`c37-table-counter`)를 옮긴 것이고, 상태 없는 기능의 본보기는 `dispenser/`다"를 적었습니다.
- 오류 6: 치트북의 머리말 7행을 "대체됨(결정 129)"으로 고치고, 3행에 옛 꼴만 다룬다는 것과 새 꼴의 자리를 더했습니다.
- 오류 5(진단의 머리 낱말의 빈 `[]`와, `reactions` 표를 `lifecycle`이라 적는 것)는 기대 출력이 바뀌어 C-37 사로 넘겼습니다.
- 소유자가 2026-12-08에 정한 것(결정 196~201): 새 꼴에서 열거 값의 이름 `yes`, `no`는 세 자리(이름 붙은 열거 타입, 정의의 결과 타입, `one of`를 바로 적은 필드) 모두 어휘의 오류입니다(결정 196. `vocab-head`와 `vocab-line`의 조각 `enum-yesno`). 새 꼴의 닫힘 검사는 `X equals yes`와 `X equals no`, `A equals V`와 `A is not V`도 짝으로 받고, `audit`의 "겹침·빈틈"은 그 짝을 `G와 not G`가 아니라 그 꼴로 적습니다(결정 199. 양쪽은 글자 그대로 같은 식. `audit --json`의 `reliance.branches`에 그 짝일 때만 키 `pair`를 더했고 `format`은 그대로). 값의 모임이 다른 쪽에 드는 열거는 담고(결정 178의 규칙을 열거에 댐), 견주기는 값이 하나도 겹치지 않을 때만 `enum-types`입니다(결정 200. 그 글을 "겹치는 값이 없는 열거라 견줄 수 없습니다"로 고침). 197(PR #173의 예시 셋의 값), 198(모음이 아닌 것을 도는 식), 201(열거 타입의 `values` 줄로 좁히는 꼴)은 지금 꼴을 확인한 기록이라 검사기를 바꾸지 않았습니다. 옛 꼴은 모두 그대로입니다.
- 함께 실린 PR #173의 남은 질문 2의 권고(결정 202. 소유자의 답이 아님): 새 꼴의 어휘의 효과의 양에 쓴 없는 이름은 읽을 때 `unknown-name`입니다. 예전에는 탐색이 그 효과를 셀 때에야 걸렸고, 기능이 내보내지 않는 사건의 효과는 말없이 지나갔습니다. 기능의 어느 6칸 행이 `X per line`으로 내보내는 사건의 효과에서는 탐색이 묶는 이름 `line`도 받습니다(고치기 전처럼).
- 소유자가 2026-12-09에 이 작업의 PR의 남은 질문 1, 2에 답한 것(결정 203, 204. 둘 다 권고 (가)): 결정 203은 goethe-playground 연습 4의 힌트 4-2를 이 작업의 초안대로 승인한 것이고(아래 goethe-playground), 결정 204는 결정 200의 4(값이 하나라도 겹치는 열거끼리는 견줌. 일부만 겹치는 열거도)를 지금대로 둔 것입니다. 둘 다 이미 들어간 글과 판정을 받아들인 것이라 검사기와 글은 바뀌지 않았고, 승인이나 답을 기다린다고 적었던 곳(결정 200의 4와 다시 열 조건, 시험의 설명 글, 평가의 기록)을 고치고, 제안 문서에는 결정 기록의 범위(95~204)와 결정 204를 더했습니다.
- 기대 출력이 바뀐 기존 적합성 사례 둘: `c43-yesno-answer`(결정 196. `type Answer is one of yes, no`가 이제 그 줄의 `vocab-head` 하나, 종료 코드 0에서 2로), `c37-enum-types`(결정 200. `enum-types`의 글). 기존 시험 셋도 같은 까닭으로 고쳤습니다(`test_c43_review_fixes.py`의 `YesNoBesideAnswerTest`, `test_c37_answers.py`의 `EnumTypes`, `test_c37_tables.py`의 `Updates`의 효과의 이름).
- 예시: `docs/proposals/goethe-2-examples/`에 1단계 꼴의 엘리베이터(`lift/`, 예제 19), 장바구니(`basket/`, 예제 20), 출석(`roll/`, 예제 21)을 넣고 README를 여섯으로 고쳤습니다. 원고의 값과 꼴은 그대로이고, 표의 칸 맞춤, 절 사이의 빈 줄, 어휘의 머리 주석만 앞의 셋처럼 다듬었습니다. 범위 파일은 앞의 셋의 관례대로 `<폴더>.world`입니다. 셋 모두 `check`를 통과하고 `c44-example-*`가 지키며, 장바구니는 `test --impl`로 구현과 대조하는 사례 둘(맞는 구현과 5개를 넘는 담기를 거절하지 않는 구현)도 있습니다.
- `docs/decisions.md`에 결정 196~204와 결정 167, 174, 177, 179의 대체 관계를 넣었습니다(167은 196과 200으로 "채택(일부 대체됨)"). `tests/README.md`에 이 작업의 절을 더했습니다. `docs/guide-ai.md` §8의 진단표는 코드가 늘지 않아 그대로입니다.

이번 바퀴의 발견 가운데 닫힌 것은 오류 1, 2, 3, 4, 6과 설계 변경 4-1(평가 반복 3바퀴의 설계 변경 3-3도)입니다. 열린 것은 다음과 같습니다.

- 오류 5는 C-37 사로 넘겼습니다.
- 답을 넣으며 가장 좁은 꼴로 둔 곳(결정 199의 2: 쪽을 바꾼 짝)과 예·아니오의 상수를 조건으로 받을지는 그 PR의 남은 질문에 권고와 함께 적었습니다. 답의 두 문장이 갈려 3의 글대로 둔 결정 200의 4(일부만 겹치는 열거끼리의 비교를 받음)는 소유자가 2026-12-09에 그대로 정해 닫혔습니다(결정 204).

### C-45: 평가 반복 5바퀴의 반영 가운데 문서 (PR #176)

소유자가 2026-12-06에 정한 평가 반복의 다섯째 바퀴(`main`의 `ae7ba55`. 평가는 프로젝트 세션)의 반영 가운데 문서 쪽입니다. 같은 모듈에서 C-37 바(이전 도구)가 동시에 돌아 문서만 고쳤습니다. 검사기, 시험, 적합성 사례, 예시 파일, 승인 기록은 고치지 않았고, 문법과 의미도 다르게 정하지 않았습니다. 고친 오류 넷은 먼저 `ae7ba55`의 사본에서 다시 냈습니다. 발견과 처리의 기록은 `docs/reviews/2026-12-09-review-loop-5.md`입니다.

- 오류 2: 제안 문서 `docs/proposals/goethe-2-core-grammar.md` 머리의 상태 줄과 "이 문서에 대하여"의 두 줄이 "구현 전", "지금의 검사기는 이 문법을 읽지 못합니다", "모든 예제는 검사기로 돌려 보지 않은 스케치"라고 적어, 같은 문서의 5절과 13절의 첫머리(1단계의 마가 들어왔고 `goethe-2-examples/`의 예시가 `check`를 통과함)와 어긋났습니다. 세 줄을 1단계의 가~마(핵심 꼴, 식·단위·한계, 새 꼴의 어휘와 범위, 7칸 생애 주기 표와 `reactions` 표, 기록 형식 2판)는 구현되었고, 2~4단계의 구문(`function`, `decision`, 시간, 레코드·글·모음 따위)은 구현 전이며 그 구문의 예제는 돌려 보지 않은 스케치라는 사실에 맞췄습니다. 1단계 꼴로 `check`를 돌려 본 진술의 자리(예시 여섯과 시험 자료)와, 8절 자판기의 전문 그대로가 통과하는 것은 2단계의 완료 조건이라는 것도 적었습니다. 같은 낡은 글이 남은 16절 "이 문서가 기대는 것"의 첫 항목과, 17.2의 넷째 시작 조건과 16절 "다음 단계"의 "C-39의 병합으로 찹니다"도 함께 고쳤습니다.
- 오류 3: 같은 문서 8절의 `reactions` 표의 규칙과 "핵심 꼴로 펼치기"의 판정(닫힘), 17.2의 할 일 5와 완료 조건이 `reactions` 표의 `when` 갈래를 생애 주기 표와 다르게, 구문 짝의 제한 없이 도달한 값으로만 확인하는 것처럼 읽혔습니다. 네 곳을 지금 판정에 맞췄습니다. 1단계의 검사기는 두 표 모두 탐색이 도달한 값에서 정확히 한 갈래가 성립하는지 보고, 그에 더해 한 칸에 갈래가 둘 이상이면 구문 짝(한쪽이 다른 쪽의 `not`인 짝과, 새 꼴에서는 결정 199의 두 짝)만 받습니다. 짝이 아니면 범위에서 겹치지 않고 덮는 갈래(번호표의 `dispenser.upcoming less than 3`과 `dispenser.upcoming equals 3`)라도 "조건 확인 필요" 오류입니다. 단계 표시 없이 여러 갈래를 지금 동작처럼 적던 8절 "조건은 여러 갈래로 나눌 수 있습니다"에도 이 판정과 단계를 적었습니다. 검사기는 문서 쪽으로 옮기지 않았습니다. 17.3은 생애 주기 한 칸의 이 제한을 푸는 것만 2단계에 적고 15절의 표와 결정 199, `goethe-2-examples/README.md`는 표를 가리지 않고 2단계로 적어, `reactions` 표의 제한도 2단계에 풀지는 정하지 않은 것으로 적었습니다(2단계 전에 소유자에게 묻습니다).
- 오류 4: 같은 문서 4절의 타입 표에서 열거 행의 "할 수 있는 것"에 `is not`을 더하고, 값이 하나라도 겹치는 열거끼리 견주는 규칙을 `equals`와 `is not` 둘에 걸었습니다(결정 199, 200, 204와 10절).
- 오류 5: 저장소 최상위 `README.md`의 "지금 되는 것"이 적던 "적합성 사례 128개"(지금은 339개)에서 수를 빼고, 사례의 자리와 수가 나오는 명령(`goethe-lang/`에서 `python3 -m tests.conformance`)을 적었습니다. 같은 낡은 수가 남은 제안 문서 17.2의 할 일 11("지금 222개")도 그 절을 쓸 때의 수로 적고 같은 명령을 더했습니다.

이 PR로 닫힌 발견은 오류 2, 3, 4, 5입니다. 열린 것은 다음과 같습니다.

- 오류 1(꼴이 어긋난 증거 장부 `.goethe-evidence.json`에서 `check`, `test`, `monitor`, `audit`가 `ledger.py`의 `ledger_record`와 `evidence.py`의 `run_audit`에서 Traceback으로 멈춤. 옛 꼴과 새 꼴 모두)은 검사기의 고침이라 C-37 바가 병합된 뒤의 다른 PR이 맡습니다.
- 설계 변경 5-1(`examples`의 `trace`에 받는 사건이 아닌 이름을 적으면 말없이 건너뜀), 5-2(받는 사건의 값의 이름이 `yes`, `no`나 열거 값과 같으면 행의 `becomes yes`가 받은 값을 담음), 5-3(`count of`를 단위가 붙은 수와 견주려면 `as`가 필요함)은 소유자에게 묻는 중입니다.
- 새 예제 넷(회전문, 주차장 빈자리, 온도 조절기, 낱말만 손질한 좌석 예약)은 소유자가 값을 확인한 뒤의 PR이 넣습니다.

평가는 4바퀴의 오류 1, 2, 3, 4, 6이 모두 고쳐진 것을 확인했습니다.

### C-37 바: goethe 2 1단계의 바: 이전 도구 (PR #177)

goethe 2 1단계(C-37)의 여섯째 단위 "바. 이전 도구"입니다(제안 문서 `docs/proposals/goethe-2-core-grammar.md` 17.2의 "PR 나눔과 차례" 바 행: 할 일 10). 옛 꼴의 어휘, 기능, 범위, 로그를 1단계의 꼴(`grammar: 2`)로 옮기는 도구 `tools/migrate_stage1.py`와 그 시험만 들였습니다. 저장소의 파일에는 돌리지 않았고 검사기는 고치지 않았으므로, 옛 문법은 그대로 읽히고 기존 파일의 판정과 적합성 사례의 기대 출력은 바뀌지 않았습니다. 기존 파일을 옮기는 것은 사의 몫입니다.

- 쓰는 법: `python3 tools/migrate_stage1.py <폴더나 파일>...`는 아무 파일도 쓰지 않고 보고만 내고(미리 보기), `--out <폴더>`를 주면 옮긴 파일을 그 폴더에 씁니다. 원본은 고치지 않고, `--out`이나 그 안의 쓸 자리가 원본과 겹치거나 원본 파일이나 폴더와 같으면(심볼릭 링크, 하드 링크, 바인드 마운트 포함. 같은지는 장치와 아이노드로 봄) 아무것도 쓰지 않고 멈춥니다(종료 코드 2). 쓸 때는 같은 폴더의 임시 파일에 쓰고 이름을 바꿔 끼우므로, 쓸 자리가 묶음 밖의 파일(승인 기록 따위)과 하드 링크로 이어져 있어도 그 파일은 바뀌지 않습니다. 새 파일의 권한은 보통으로 쓴 파일과 같고(umask나 폴더의 기본 ACL), 이미 있던 파일은 그 권한(모드와 접근 ACL. ACL이 없던 파일은 폴더의 기본 ACL도 받지 않음. 소유자는 root일 때, 그룹은 쓰는 사람이 그 그룹에 들면)을 잇습니다. 파일 인자가 다른 폴더를 가리키는 링크여도 묶음은 그 링크가 든 폴더이고, 경로의 `..`는 시스템처럼 링크를 따른 뒤에 읽습니다. `--json`은 보고를 JSON으로 냅니다. 묶음은 폴더 하나이고(기능은 같은 폴더의 어휘를 씀), 파일을 주면 그 파일이 든 폴더 하나를, 폴더를 주면 그 아래의 폴더까지 옮깁니다. 이미 새 꼴인 파일은 건드리지 않습니다. 종료 코드는 남은 것이 없으면 0, 사람이 정할 값, 넘긴 곳, 뜻이 바뀔 수 있는 곳, 옮기지 않은 파일이나 검증의 오류가 있으면 1, 쓰는 법의 오류나 `--out`에 다 쓰지 못했으면 2입니다(쓰지 못했으면 보고의 머리와 JSON의 `write_error`, 표준 오류에 쓴 파일과 쓰지 않은 파일을 적음). Python 3.9 표준 라이브러리만 씁니다.
- 기계적으로 옮기는 것(뜻이 같음): 머리줄의 `grammar: 2`, 수 타입의 `decimal <단위>` → `integer <단위>`(결정 146), 효과가 바꾸는 필드의 `(changes)`(결정 135. 필드의 엔티티는 그 사건을 내보내는 기능의 옛 꼴의 묶음으로 정하고, 내보내는 기능이 없으면 이 어휘를 쓰는 기능 모두의 묶음으로 정함. 옛 꼴의 `dynamic`과 같음), 사건 인자의 이름(옛 꼴은 차례로 묶었으므로 생애 주기의 대상과 `per line`의 목록 항목을 그 엔티티의 소문자 이름으로 바꾸고 효과 안의 이름도 따름, 결정 113), 대상 자신의 필드를 바꾸는 효과 → 그 사건을 내보내는 행의 `does`(결정 112. 조건이 있는 행이면 효과의 근거였던 그 행의 `when`을 양 전체에 `since guard`로 이음, 결정 169. 그 사건을 내보내는 행을 모두 옮길 때만 어휘에서 지우고, 한 행이 같은 필드를 두 번 바꾸게 되거나 옮기지 못하는 행이 있거나 `if broken`만 내보내면 사건의 블록과 그 행을 원래 글로 두고 넘김), 다른 엔티티에 주는 효과는 어휘에 남김, 6칸 행 → 7칸 행(갱신 없는 행의 `nothing`, `always` → `any`(결정 168. 조건 없는 행이 바꾸거나 내보내는 값은 `since` 근거 없이 타입으로 확인되어야 하므로(결정 169) 판정이 바뀔 수 있고, 그런 곳은 검증에서 주의로 적음), `<사건> per line` → `for every <항목> in <대상>.<목록>: <사건>(<항목>: <항목>)`(결정 114), 내보내는 사건의 괄호), 식(정의 호출의 위치 인자 → 이름 붙은 인자(결정 116), 비교와 `and` 둘레의 괄호(결정 117), 양쪽을 띄운 뺄셈(결정 149), 정의의 `since` 줄 → 본문의 꼬리), 로그의 옛 꼴 → 기록 형식 2판(줄의 사건이 선언한 인자가 대상 하나일 때만. 옛 꼴의 로그는 대상 하나만 실었고 2판은 선언한 인자를 모두 실음). 식은 바꾼 뒤 새 꼴의 파서로 다시 읽어 옛 꼴의 나무와 같은지 보고, 같지 않으면 옮기지 않고 넘깁니다.
- 옮겼지만 뜻(판정)이 바뀔 수 있는 곳(새 범주, 보고의 "옮겼지만 뜻이 바뀔 수 있는 곳"과 JSON의 `meaning_may_change`): 뺄셈(옛 꼴은 결과가 음수면 잘 정의되지 않아 검사가 실패했고 새 꼴은 담는 자리의 타입 한계만 봄, 결정 110), 한 행이 같은 필드를 더하고 빼는 효과를 함께 내는 곳(옛 꼴은 걸음마다 음수를 보았음), 옛 꼴이 읽지 않던 타입 줄의 한계(옛 꼴의 검사는 타입의 이름만 읽고 수 필드는 음수가 되는지만 보았으므로(결정 140) 새 꼴이 처음 보는 `at most`, 0이 아닌 `at least`, 1이 아닌 `step`, `between`, `one of`. 타입의 값에 음수가 있으면 옛 꼴이 막던 그 음수를 새 꼴이 받는 것도 적음), 옮기기 전과 뒤의 닫힘 검사(closure)를 견주어 옮긴 뒤에만 나는 문제(조건 없는 행의 `does`와 그 행이 내보내는 효과, `since` 근거가 없는 정의 따위. 결정 169. 옮긴 묶음이 새 꼴로 읽히지 않아 견주지 못하면 값을 바꾸거나 효과가 있는 사건을 내보내는 조건 없는 행을 글로 찾아 적음), 옮기기 전과 뒤의 로그 감시의 판정이 다른 로그. 넘기지 않고 옮기되 자리와 까닭을 적고 종료 코드 1로 알립니다. 결과 타입의 아래 한계가 0이고 `one of`나 1이 아닌 `step`이 없는 정의 본문의 뺄셈 하나는 옛 꼴의 검사(음수인지)와 같으므로 적지 않습니다.
- 사람이 정할 새 값(결정 128): 수 타입의 위 한계(와 옛 꼴에 없던 아래 한계), 범위의 `bound` 줄, 범위에 꼭 적어야 하는 처음 값은 파일에 넣지 않고, 보고의 "사람이 정할 새 값" 표에 자리와 초안과 근거를 따로 냅니다. 처음 값은 예·아니오와 이름 붙은 열거 필드(결정 165, 181. 옛 꼴은 적지 않으면 인스턴스의 이름이 값이라 뜻이 같은 값이 없음)와, 적지 않으면 0인데 0이 새 타입의 값이 아닌 `(changes)` 수 필드입니다. 옮긴 어휘가 새 꼴로 읽히지 않아도 그 글에서 타입과 필드를 바로 읽어 예·아니오, 열거, 수 필드의 처음 값을 찾아 적습니다. 위 한계의 초안은 범위에 나온 가장 큰 값을 `step`의 눈금으로 올린 값이고(결정 155. 초안은 새 꼴이 받는 값), `bound` 줄과 처음 값은 초안을 내지 않습니다. 사의 PR이 이 표를 본문에 옮겨 소유자의 확정을 받습니다.
- 사람에게 넘기는 것: 옛 꼴로 읽히지 않는 파일, 대상이 여럿이라 이름을 정하지 못하는 사건 인자(`AssumptionAlert(subject)` 따위), 목록 필드의 제약(`unique by`, `at least 1 item`), 소수가 있는 `decimal`, 받는 사건의 효과(결정 135), `per line`의 항목을 싣지 못하는 사건, 매개변수가 엔티티가 아닌 정의와 모음을 읽는 정의(결정 103), `sum of … where`의 조건에 새 꼴이 받지 않는 꼴(결정 120), 새 꼴이 받지 않는 범위의 값(예·아니오 필드의 다른 이름, 열거 타입 밖의 이름, 타입의 한계나 `step` 밖의 수. 그 범위는 상태 "넘김"이고 `--out`에는 그대로 옮겨 씀), 로그의 줄마다 내보낸 사건(PR #174의 남은 질문 (2)의 1), 선언한 인자를 다 싣지 못하거나 선언을 넘긴 사건의 로그 줄, 옛 꼴이 보지 않던 키가 있는 로그 줄, 대상의 소문자 이름이 기록 형식 2판의 키(`v`, `seq` 따위)와 같은 로그, 옮겼지만 새 꼴의 로그 감시가 읽지 못하는 로그(`--out`에 쓰지 않음) 따위. 넘긴 곳은 원래 글을 그대로 두고 보고에 줄과 까닭을 적습니다.
- 받는 사건의 선언(결정 190, PR #174의 남은 질문 (3)의 3): 기능이 받는데 어휘에 선언이 없는 사건은, 그 사건을 받거나 내보내는 기능들의 대상이 하나로 정해지면 `event <사건>(<대상>)`을 어휘 끝에 주석 한 줄과 함께 더하고 보고의 "기계적으로 더한 받는 사건의 선언"에 따로 적습니다. 대상이 여럿이면 더하지 않고 받는 기능의 `received` 줄을 가리켜 넘깁니다. 이 고름은 PR의 남은 질문에 권고와 함께 두었습니다.
- 승인 기록: `.approval`은 읽지도 쓰지도 않고 기능의 `approved:` 줄도 그대로 둡니다(보고의 참고에 다시 승인할 것을 적음). 옮기기 전과 뒤의 의미 diff와 소유자가 돌릴 승인 기록 명령은 사의 PR이 적습니다(결정 127, 141).
- 검증: 옮긴 묶음은 사람이 정할 값만 채운 임시 사본(한계는 초안이나 넉넉한 임시 값, 처음 값은 `no`나 첫 열거 값 따위의 임시 값)에서 새 꼴의 검사기(`syntax.load`)로 읽어 보고(그 기능으로 읽히는 범위가 없으면 범위 없이. 폴더에 다른 어휘의 `small.world`가 있어도 집지 않음), 기능마다 읽혔는지와 남은 오류를 보고에 적습니다. 범위의 줄에서 난 오류는 그 줄을 넘기고, 기능과 어휘는 읽혔으므로 닫힘 검사는 범위 없이 견줍니다. 읽히면 옮기기 전(원본)과 뒤(사본)의 닫힘 검사(`closure.closure`)를 견주어 옮긴 뒤에만 나는 문제를 뜻이 바뀔 수 있는 곳으로 적습니다(줄은 옮긴 파일의 줄이고, 위 한계가 없던 타입은 임시 한계로 채웠으므로 글 안의 한계 숫자는 임시 값이며 소유자가 정한 한계에서는 결과가 다를 수 있음). 옮긴 로그는 옮기기 전(옛 꼴의 기능과 로그)과 뒤(옮긴 기능과 로그)에 임시 폴더에서 로그 감시(`monitor.run_monitor`)를 돌립니다. 범위는 그 기능과 새 꼴로 함께 읽힌 범위 하나하나이고(그런 범위가 없으면 돌리지 못했다고 적음), 범위마다 옛 꼴은 읽는데 새 꼴이 읽지 못하거나 둘 다 읽지 못하되 새 꼴이 옛 꼴이 읽은 줄에서 멈추면(옛 꼴이 로그의 줄이 아닌 곳에서 멈추면 새 꼴이 멈춘 줄까지 둔 옛 로그 뒤에 JSON이 아닌 줄 하나를 두고 옛 꼴이 그 줄에서 멈추는지로 봄) 옮긴 탓이므로 그 로그를 넘깁니다. 둘 다 같은 줄(이나 새 꼴이 더 뒤)에서 멈추면 옮긴 탓이 아니고 그 앞의 줄로 판정을 견줍니다. 감시가 예외로 멈추면 그 범위에서 로그의 줄이 아닌 곳에서 멈춘 것으로 보고, 묶음은 잃지 않습니다. 새 꼴이 읽은 범위가 없으면 검증의 오류로 적고, 판정(끝 코드, 발견, 사건의 수)이 다르면 뜻이 바뀔 수 있는 곳으로 적습니다. 승인 기록은 이 임시 사본에도 두지 않고, 보고의 글에서 사본의 임시 경로는 지웁니다.
- 시험: `tests/test_c37_migrate.py`(88개)와 고정 자료 `tests/fixtures/c37-migrate/`(옛 꼴의 어휘·기능·범위·로그 둘과, 도구가 내야 할 꼴 `expected/`). 옮긴 글이 `expected/`와 글자까지 같은지, 원본을 고치지 않는지, 사람이 정할 값과 넘긴 곳과 더한 선언의 보고, 승인 기록, 이미 새 꼴인 폴더, 읽히지 않는 어휘, 넘기는 자리들, 식의 바꿈, `prototype/`의 미리 보기를 보고, `ReviewFixTest`(23개), `SecondReviewTest`(12개), `ThirdReviewTest`(11개), `FourthReviewTest`(9개), `FifthReviewTest`(5개), `SixthReviewTest`(5개)가 여섯 차례의 독립 검토의 발견을 하나씩 봅니다(`SecondReviewTest`의 11개는 첫 검토를 고친 도구(`c8004e2`)에서, `ThirdReviewTest`와 `SecondReviewTest`의 나머지 하나(두 감시가 모두 읽지 못하는 로그)는 둘째 검토를 고친 도구(`bd1db0d`)에서, `FourthReviewTest`는 셋째 검토를 고친 도구(`e10750b`)에서, `FifthReviewTest`는 넷째 검토를 고친 도구(`97b939e`)에서, `SixthReviewTest`는 다섯째 검토를 고친 도구(`3992837`)에서 실패). 도구가 새 파일이므로 모두 고치기 전의 저장소(`4310344`)에서 실패합니다. 저장소 전체(goethe-lang)에 미리 보기로 돌려 내부 오류가 없음을 보았습니다(아무 파일도 쓰지 않음).
- 문서: 제안 문서 17.2의 할 일 10과 "먼저 정할 것"(이전 도구의 자리를 `goethe-lang/tools/migrate_stage1.py`로 정한 것, 받는 사건의 선언과 범위의 처음 값을 다루는 법, C-16의 `migrate`와의 관계는 남은 질문), 머리의 상태 줄(단위 바는 도구와 시험만 들였고 저장소의 파일은 사가 옮긴다는 한 문장), `README.md`의 파일 표, `tests/README.md`의 "이전 도구"를 고쳤습니다.
- 독립 검토: PR을 열기 전에 도구를 여섯 차례 따로 검토해(옛 꼴의 검사를 통과하는 입력으로 재현하고, 발견마다 다른 검토자가 반박을 시도함) 확인된 발견을 모두 고쳤습니다(첫째 21개, 둘째 5개, 셋째 18개(겹친 것을 묶으면 13개), 넷째 4개, 다섯째 4개, 여섯째 5개. 여섯째 검토의 발견은 반박자가 모두 낮음으로 봐 고친 뒤 검토를 되풀이하지 않음). 넷째와 다섯째 검토의 반박자가 권한 손질(`--out`에 쓰다 실패하면 종료 코드 2, 범위마다의 로그 판정과 모든 범위에서 견주기, 정의의 아래 한계를 글자로 읽지 않음)도 들였습니다. 효과나 행을 잃거나 두 번 쓰던 곳, 새 꼴이 받지 않는 글을 "옮김"으로 적던 곳, 판정이 바뀌는데 알리지 않던 곳(뺄셈, 조건 없는 행(결정 169), 옛 꼴이 읽지 않던 타입 줄의 한계, 로그), 사람이 정할 값을 빠뜨리던 곳, `--out`이 링크나 바인드 마운트로 원본이나 묶음 밖의 파일을 덮을 수 있던 곳, 옮긴 탓이 아닌 실패를 옮긴 탓으로 적거나 그 반대로 적던 곳, 문서와 동작이 어긋나던 곳입니다. 목록은 PR 본문에 있습니다.
- 정하지 않은 것: C-16의 `migrate`와의 관계, 받는 사건의 선언을 기계적으로 더하는 것, 조건이 있는 행으로 옮긴 갱신의 `since guard`, 사람이 정할 값의 초안을 내는 법, 로그의 줄마다 내보낸 사건, 뺄셈처럼 판정이 바뀔 수 있는 곳을 넘기지 않고 주의로 적는 것, 넘기는 자리들은 가장 좁은 꼴로 두고 PR의 남은 질문에 권고와 함께 적었습니다.

이 단위는 평가 반복의 발견을 반영하지 않았으므로 다시 돌린 이전 평가의 실험은 없습니다. 열린 발견은 그대로입니다.

### C-46: 평가 반복 5바퀴의 반영 가운데 검사기와 예제 (PR #178)

소유자가 2026-12-06에 정한 평가 반복의 다섯째 바퀴(`main`의 `ae7ba55`. 평가는 프로젝트 세션)의 반영 가운데 C-45가 남긴 검사기와 예제 쪽입니다. C-37 바(PR #177)가 병합된 `main`의 `021c657` 위에서 했고, 오류는 그 커밋의 사본에서 먼저 다시 냈습니다. 문법과 의미는 다르게 정하지 않았습니다. 기록은 `docs/reviews/2026-12-09-review-loop-5.md`의 4절입니다.

- 오류 1: 꼴이 어긋난 증거 장부 `.goethe-evidence.json`(기능 항목이 수, `items`가 수, `tested_impl`의 `path`가 목록 따위)이 있으면 `check`, `test --impl`, `monitor`, `audit`가 `ledger.py`의 `ledger_record`와 `evidence.py`의 `run_audit`에서 Traceback으로 멈췄습니다(옛 꼴과 새 꼴 모두. `--json`은 `internal-error`). 장부를 읽는 한곳(`ledger_load`)이 처리하는 기능의 항목과 그 안의 `items`(문장마다의 증거가 사전), `tested_impl`(글 `path`와 `hash`를 가진 사전), `monitored_logs`(로그마다 글 `path`를 가진 사전)의 꼴을 보고, 어긋나면 `ledger-syntax` 오류 한 줄(종료 코드 2)로 끝냅니다. 글은 "증거 장부 … 을(를) 읽지 못했습니다: <까닭>"이고 까닭이 어긋난 자리를 적습니다(JSON이 아닌 장부는 그대로 "JSON 이 아닙니다", 맨 위가 사전이 아닌 JSON은 이제 "맨 위는 기능의 이름을 열쇠로 하는 사전이어야 합니다". 문장의 이름은 장부에서 읽은 열쇠라 따옴표로 적습니다). 꼴이 맞는 장부의 판정은 바꾸지 않았습니다. 꼴을 보지 않는 자리(증거의 글, `spec_hash`, `checked_run`, `tested_impl`의 실행 인자)가 어긋난 장부와 처리하지 않는 기능의 항목도 지금처럼 다룹니다. 꼴이 어긋난 장부는 다음 항목처럼 이제 오류입니다.
- 꼴이 어긋난 장부는 이제 네 명령 모두에서 오류입니다. 예전에 멈추지 않던 것 가운데, 장부를 쓰는 세 명령이 통과하던 것(종료 코드 0. 명령마다 자기가 쓰는 기록만 새 기록으로 덮어쓰고 나머지는 손대지 않음)과 `audit`가 실패로 판정하던 것(종료 코드 1. 그 기록을 거르거나 없는 것으로 보거나, 글이 아닌 `hash`를 구현이 바뀐 것으로 보아 그 증거를 무효로 함. 그 증거를 요구하지 않으면 승인되지 않은 진술만 남음)이 `ledger-syntax`(종료 코드 2)가 됩니다. 평가가 멈추는 꼴로 적은 `monitored_logs`의 항목이 글인 장부도 `021c657`에서는 멈추지 않고 이 둘이었습니다. `spec_hash`가 낡은 항목도 꼴을 봅니다. 어느 명령도 낡은 항목의 안을 읽지 않아, 고치기 전에는 장부를 쓰는 세 명령이 그 항목을 새 기록으로 바꿔 통과했고 `audit`는 `ledger-stale`과 요구 증거 미달이었습니다(독립 검토가 찾음. 꼴이 맞는 낡은 항목은 그대로). 바른 장부의 기능 항목 안의 모든 자리를 지우거나 다른 종류의 값으로 바꾼 변이 실험(옛 꼴 1596, 새 꼴 1140 실행)에서 Traceback은 273과 185에서 0이 되었고, 결과가 바뀐 나머지는 모두 `ledger-syntax`가 된 것이며, 꼴을 보지 않는 자리의 변이는 출력이 글자까지 그대로입니다.
- 같은 실험을 값의 수준으로 넓혀 찾은 이웃: `tested_impl`의 `path`가 폴더를 가리키면(빈 글, `.` 따위) `audit`가 `IsADirectoryError`로 멈췄습니다. 구현 파일이 없는 것으로 보아 "구현 … 을(를) 찾을 수 없습니다"(`tested-void`)입니다.
- 기대 출력이 바뀐 기존 적합성 사례는 `c03-json-ledger-syntax` 하나입니다. 진단의 글은 그대로이고 `params`에 `reason`("JSON 이 아닙니다")이 더해졌습니다. 시험 `tests/test_c46_review_fixes.py`(11개)와 적합성 사례 `c46-ledger-*`(여섯, 고정 자료 `tests/fixtures/c46/`)를 더했고, 그대로인 동작을 지키는 시험 셋과 변이가 모든 조각을 지나는지 보는 하나를 뺀 일곱과 사례 여섯은 `021c657`의 사본에서 실패하는 것을 먼저 보았습니다. `docs/guide-ai.md` §8의 진단표는 코드가 늘지 않아 그대로입니다.
- 예시: `docs/proposals/goethe-2-examples/`에 1단계 꼴의 회전문(`gate/`, 예제 23), 주차장 빈자리(`parking/`, 예제 24), 온도 조절기(`climate/`, 예제 25), 좌석 예약(`theater/`, 예제 12)을 넣고 README를 열로 고쳤습니다. 수 타입의 한계와 범위의 값은 소유자가 2026-12-09에 원고 그대로 확인했습니다(결정 128). 원고의 글자와 값은 그대로이고, 표의 칸 맞춤과 절 사이의 빈 줄만 앞의 예시처럼 다듬었고, 어휘의 맨 위에 앞의 예시와 같은 머리 주석 두 줄(출처와 예제 번호)을 더했으며, 범위 파일은 `<폴더>.world`, 폴더는 어휘의 이름을 소문자로 썼습니다. 넷 모두 `check`를 통과하고 상태와 전이는 확인된 수(19개와 57개, 4개와 8개, 51개와 612개, 25개와 300개)와 같습니다. 적합성 사례 `c46-example-*`가 지킵니다. 제안 문서 머리의 상태 줄의 "예시 여섯"을 "예시 열"로 고쳤습니다.

- 고치지 않은 것(독립 검토가 찾은, 고치기 전부터 있던 것): 아주 깊이 겹친 JSON 장부(파이썬 3.9에서 약 1000겹)는 읽을 때 `RecursionError`로, 폴더인 장부는 `IsADirectoryError`로 네 명령이 멈춥니다. 읽히되 1000겹이 넘게 겹친 값이 든 장부(3.13 따위)는 장부를 쓰는 명령이 쓰다가 멈춰 장부가 깨진 JSON으로 남습니다. 꼴의 어긋남이 아니고 장부를 쓰는 쪽을 고쳐야 해 프로젝트 세션에 넘겼습니다.

이번 바퀴의 발견 가운데 이 PR로 닫힌 것은 오류 1과 예제 넷입니다(오류 2~5는 C-45가 닫음). 설계 변경 5-1, 5-2, 5-3은 소유자에게 묻는 중입니다.

### C-47: 평가 반복 6바퀴의 반영 (PR #179)

소유자가 2026-12-06에 정한 평가 반복의 여섯째 바퀴(`main`의 `4519dd2`. 평가는 프로젝트 세션)의 반영입니다. 동시에 도는 작업이 없어 검사기와 문서를 한 PR로 반영했고, 오류는 그 커밋의 사본에서 Python 3.9, 3.13, 3.14로 먼저 다시 냈습니다. 문법과 의미는 다르게 정하지 않았습니다. 기록은 `docs/reviews/2026-12-11-review-loop-6.md`입니다.

- 오류 1: 아주 깊이 겹친 JSON 증거 장부를 읽으면 `check`, `test --impl`, `monitor`, `audit`가 `RecursionError`의 Traceback으로 멈췄습니다(`json.load`의 `RecursionError`는 `ValueError`가 아님). 이제 `ledger-syntax` 한 줄(종료 코드 2)이고, 까닭은 "값이 너무 깊이 겹쳐 있어 다룰 수 없습니다. 장부는 고치지 않았습니다"입니다. 읽어 내는 깊이는 파이썬의 판과 스택에 따라 다릅니다(3.9는 약 1000겹, 3.13은 약 10000겹, 3.14는 8MB 스택에서 약 40000겹).
- 오류 2: 장부 자리 `.goethe-evidence.json`이 폴더이거나 읽을 수 없는 파일이면 네 명령이 `IsADirectoryError` 따위의 Traceback으로 멈췄고, 이름 있는 파이프이면 여는 자리에서 끝없이 기다렸습니다. 이제 `ledger-syntax` 한 줄이고, 까닭은 "파일이 아니라 폴더입니다", "보통 파일이 아닙니다(파이프나 장치 따위)", "파일을 열어 읽을 수 없습니다"입니다. 보통 파일이 아닌 장부는 열지 않습니다.
- 오류 3: 장부를 다시 쓰다가 멈추면(처리하지 않는 기능의 항목에 든 깊이 겹친 값에서 `json.dump`의 `RecursionError`) 장부를 비운 뒤라 깨진 JSON이 남아 다른 기능의 항목과 이미 쌓인 증거를 잃었습니다. 장부를 쓰는 한곳 `ledger_write`가 글을 먼저 다 지은 뒤 같은 폴더의 새 파일에 쓰고 `os.replace`로 바꿔 끼우므로, 쓰다가 멈춰도 원래 장부가 남습니다. 글은 예전의 `json.dump`와 같은 파이썬 인코더로 지어 바르게 쓴 장부는 예전과 바이트까지 같고, 약 1000겹이 넘는 값은 어느 판에서도 짓다가 멈춰 장부를 건드리지 않고 오류 1과 같은 `ledger-syntax` 한 줄입니다(평가의 재현은 세 판의 출력이 같음). 바꿔 끼운 장부에는 있던 장부의 권한 비트와 접근 ACL, 소유자(root일 때)와 그룹을 옮기고(`tools/migrate_stage1.py`의 `write_new`와 같음), 심볼릭 링크인 장부는 예전처럼 가리키는 파일을 바꿉니다. 쓸 수 없는(읽기 전용) 장부, 다른 이름과 하드 링크로 이어진 장부, 새 파일을 만들 수 없는 폴더에서는 예전처럼 그 자리에 씁니다. 새 파일에 쓰거나 바꿔 끼우다가 난 `OSError`는 예전처럼 Traceback이지만 이제 원래 장부는 남습니다.
- 오류 4 가운데 꼴이 틀린 값: `tested_impl`의 실행 인자(`walks`, `length`, `seed`, `max_states`)가 정수가 아니면(글, 실수, `true`, `null` 따위) 감사가 `tested`를 무효로 판정했습니다(종료 코드 1). `test`의 그 인자는 정수만 받으므로 이제 꼴이 어긋난 장부로 보아 네 명령 모두 `ledger-syntax`("기능 PlaceOrder 의 tested_impl 의 walks 는 정수여야 합니다(test 의 --walks 에 다시 넘기는 값)")입니다. 크기와 부호, 빠진 인자는 보지 않고 지금처럼 감사가 다룹니다(`walks`나 `length`가 1보다 작거나 `max_states`가 1보다 작으면 무효). `walks`나 `length`를 아주 크게 적은 장부에서 감사가 오래 돌고 메모리를 많이 쓰는 것은 `test`에 한계가 없어 새 한계 값을 골라야 하므로 고치지 않았습니다(이 반영의 PR의 남은 질문).
- 오류 5: 최상위 `README.md`의 낡은 글(예시가 하나라고 적던 세 곳, 승인 절차가 없다던 곳, playground의 상태 칸)을 지금 사실로 고쳤습니다. 예시의 수는 적지 않았습니다.
- 오류 6: 제안 문서 `docs/proposals/goethe-2-core-grammar.md` 17.2 할 일 6의 "지금 검사기는 탐색이 고리를 평가할 때 RecursionError로 멈추고"를 지금 동작(새 꼴은 읽을 때 `define-cycle`, 옛 꼴은 탐색이 고리를 평가할 때 `define-cycle`, 탐색이 평가하지 않는 옛 꼴의 고리는 통과)으로 고치고, 같은 문단의 낡은 계획 글과 "PR 나눔과 차례"의 다 행도 일어난 대로 고쳤습니다.
- 오류 7(문서 쪽만): `docs/guide-ai.md` 177행에 `expect`의 이름의 단서를 붙였습니다. `.필드`를 바로 붙일 수 있는 것은 표(`lifecycle`이나 `reactions`)의 대상 엔티티의 인스턴스뿐이고, 다른 엔티티의 인스턴스는 `<엔티티> of <이름>`으로 찾아 정의의 인자로 넘기거나 `for some`으로 고르며, 읽지 못하는 이름은 오류가 아니라 그 예시의 충돌(`example-conflict`)로 나옵니다(새 꼴의 `<엔티티> of <이름>.<필드>`는 읽을 때의 `expr-kind` 오류). 검사기의 판정은 바꾸지 않았습니다. 생성 구간은 도구로 다시 만들었고 바뀐 것이 없습니다.
- 시험 `tests/test_c47_review_fixes.py`(36개)와 적합성 사례 `c47-ledger-folder`, `c47-ledger-rewrite-deep`, `c47-ledger-tested-run`(고정 자료 `tests/fixtures/c47/`)을 더했습니다. 고친 동작을 지키는 열여덟과 사례 셋은 `4519dd2`의 사본에서 실패하는 것을 먼저 보았고, 나머지 열여덟은 그대로인 동작(처음 쓰는 장부, 감사가 다루는 실행 인자, `ledger_write`가 예전처럼 쓰는 곳, 문서가 적은 지금 동작)을 지킵니다. `tests/test_c46_review_fixes.py`의 변이 시험은 실행 인자를 정수가 아닌 값으로 바꾼 변이를 이제 `ledger-syntax`로 봅니다. 기대 출력이 바뀐 기존 적합성 사례는 없습니다.

이번 바퀴의 발견 가운데 이 PR로 닫힌 것은 오류 1~3, 5~7과 오류 4의 꼴이 틀린 값입니다. 5바퀴의 오류 1~5는 평가가 모두 고쳐진 것을 확인했습니다. 설계 변경 6-1(`expect`의 읽지 못하는 이름을 새 꼴에서 오류로 올릴지, 대상이 아닌 인스턴스의 `.필드`를 받을지)과 6-2(새 꼴에서 `next` 칸의 모르는 상태를 읽을 때의 오류로 올릴지)는 소유자에게 묻는 중이고, 새 예제 넷(27 자판기 재고, 28 좋아요 토글, 30 전등 밝기 단계, 31 카드 한도 승인)은 값의 확인을 소유자에게 물어 이 PR에 넣지 않았습니다.

### C-37 사: goethe 2 1단계의 사: 전환 (PR #180)

goethe 2 1단계(C-37)의 마지막 단위 "사. 전환"입니다(제안 문서 `docs/proposals/goethe-2-core-grammar.md` 17.2의 "PR 나눔과 차례" 사 행과 할 일 11~13). 검사기는 이제 머리줄에 `grammar: 2`를 단 파일만 읽고, 옛 꼴은 이전 도구 `tools/migrate_stage1.py`만 읽습니다. 저장소의 옛 꼴 파일은 모두 그 도구와 손으로 옮겼습니다. 1단계가 이 PR로 끝나므로 올림은 `가운데`입니다(결정 130, 140).

- 옛 꼴은 오류입니다(결정 140): 머리줄에 `grammar: 2`가 없는 어휘와 기능은 `grammar-form`(종료 코드 2)이고, 글은 이전 도구로 옮기라고 알립니다. 수 타입의 `decimal`도 오류입니다(결정 146). `monitor`는 2판의 로그만 읽고, `v` 키가 없는 옛 꼴의 줄은 `log-syntax`의 `old`입니다.
- 결정 190의 `check` 쪽: 새 꼴에서 어휘에 선언하지 않은 받는 사건은 읽을 때의 오류 `received-undeclared`입니다.
- 소유자가 이 단위의 지시에서 정한 것(결정 205~212): 목록 필드의 제약은 불변식으로 옮김(205), 여러 엔티티를 받던 정의는 엔티티마다 나눔(206), 모음이나 `count of`를 읽는 정의는 쓰던 문장에 펼침(207), 2판 로그의 목록 항목 인자는 항목의 필드를 열쇠로 가진 사전(208), playground는 검사 통과에 꼭 필요한 만큼만 고침(209), 범위와 기능의 겹친 이름은 오류이고 `received`와 `resting:`의 겹침은 주의(210), `trace`의 받지 않는 사건은 `example-trace`의 오류(211), 받는 사건의 값의 이름은 `yes`, `no`, 열거 값과 다름(212). 6칸 행과 `always`는 오류이고, 범위의 끝에서만 끊은 탐색은 bound 안에서 닿지 못한 행을 주의로 알립니다(결정 156의 (나)).
- 평가 반복 6바퀴의 설계 변경 6-1, 6-2에 소유자가 2026-12-11에 답한 것(결정 213, 214): 새 꼴에서 `examples`의 `expect`가 읽지 못하는 이름(범위에 없는 이름, 표의 대상이 아닌 인스턴스에 바로 붙인 `.필드`)은 그 예시의 충돌이 아니라 읽을 때의 오류 `example-expect`(종료 코드 2)이고, 대상이 아닌 인스턴스의 `.필드`에는 `<엔티티> of <인스턴스>`로 찾으라는 글을 붙입니다. `lifecycle` 표의 `next` 칸의 모르는 상태(오타, 미뤄 둔 `same`)는 lint의 주의가 아니라 읽을 때의 오류 `next-unknown-state`(종료 코드 2)입니다. `same`을 들일지는 정하지 않았습니다(결정 106의 1). 치트북 11절의 "오류도 `주의`도 없이 넘기는 것" 표에 옛 꼴의 `expect` 이름 한 줄을 더했습니다.
- 평가 반복 7바퀴의 설계 변경 7-1에 소유자가 2026-12-11에 답한 것(결정 215, 선택지 (가)): 새 꼴의 어휘에서 사건의 이름이 그 어휘의 열거 값(상태의 이름 포함)과 같으면 어휘의 오류 `vocab-head`(`event-name`, 종료 코드 2)입니다. 예전에는 받아 출력이 "Active → Active, emits Active(c1)"처럼 읽혔습니다. 진단의 갈래는 결정 159와 212와 같습니다. 걸린 시험 자료의 어휘 `Pantry` 셋의 사건 `Placed`는 `OrderPlaced`로, 제안 문서의 예시 `theater/`의 사건 `Held`, `Booked`는 `SeatHeld`, `SeatBooked`로 바꿨습니다(소유자가 2026-12-12에 받음, 결정 217).
- 소유자가 2026-12-12에 이 PR의 남은 질문에 답한 것(결정 220~228, 모두 이 PR의 권고대로). 판정이 바뀌는 것은 새 꼴에서 다음과 같습니다(모두 읽을 때의 오류, 종료 코드 2).
  - 정의의 결과 타입에 `one of` 밖의 쉼표가 있으면 `define-form`(조각 `result`)입니다. 예전에는 첫 쉼표 뒤를 말없이 버렸습니다(221). `define-form`의 틀이 `{reason}: {text}`가 되어 JSON의 `params`에 `reason`이 더해집니다.
  - 기능이 받는 사건의 엔티티 인자가 표의 대상 하나가 아니면 `event-value`(조각 `received-other`, `received-none`)입니다. 2판 로그의 `in-params`와 같은 조건이고, 선언이 이미 틀린 사건에는 덧붙이지 않습니다(222).
  - `expect`에서 대상 인스턴스에 없는 필드(`c1.zzz`)나 열거 값의 `.필드`(`Active.value`)는 자리와 상관없이 `example-expect`입니다(223).
  - `lifecycle` 표의 `in` 칸의 모르는 상태는 닫힘 검사의 오류(종료 코드 1)가 아니라 `unknown-state`의 읽을 때의 오류이고, 글은 쓸 수 있는 상태의 목록을 알립니다(224).
  - 표의 행 번호의 겹침 `duplicate-row-id`는 lint의 주의가 아니라 오류입니다(225).
  - 가정과 타이머의 `if broken`이 내는 어휘의 사건이 엔티티 인자를 받는데 표의 대상을 받지 않으면 `row-emit`(조각 `broken-entity`)입니다. 행의 `emits`와 같은 판정입니다(226).
  - `observes`의 `emitted:`에만 적은 사건의 이름이 그 어휘의 열거 값과 같으면 `row-emit`(조각 `enum-name`)입니다(227).
  - 어휘의 사건 이름이 `yes`, `no`이면 `vocab-head`의 `event-name`입니다(228).
  - 타입 없는 정의 매개변수는 지금처럼 받습니다(220). 받는 값의 이름이 문법의 낱말과 같은 것은 그대로 두고 2단계 전에 다시 봅니다(남은 질문 25).
  - 판정이 바뀐 시험 자료를 고쳤습니다. `tests/fixtures/c03_closure.goethe`의 `in` 칸의 오타와 `c03_lint.goethe`의 겹친 행 번호, 옛 `place_order` 사본 넷(`c05/constructs`, `c05/construct_place`, `c20_f13/dash_comment`, `c20_f13/within_bad_field`)이 `if broken`에서 내던 `Alert`를 `AssumptionAlert`로 바꿨습니다. 원래 종료 코드 2인 `c20-f13-diff-subject`에는 222와 226의 오류 일곱 줄이 더해졌습니다.
- 소유자가 같은 날 이 PR의 남은 질문에 다시 답한 것(결정 230~236). 판정이 바뀌는 것은 새 꼴에서 다음과 같습니다(모두 읽을 때의 오류, 종료 코드 2).
  - `expect`에서 예·아니오 값의 `.필드`(`yes.value`, 조각 `yesno-field`)와, `for some`으로 묶은 변수에 그 모음이 담는 엔티티에 없는 필드를 붙인 것(조각 `bound-field`)도 `example-expect`입니다. 모음의 엔티티는 탐색이 그 모음을 도는 것과 같게 정합니다(232. `for every`와 `sum of`로 묶은 변수는 아래의 237).
  - 가정과 타이머의 `if broken`이 내는 어휘의 사건이 엔티티 인자를 하나도 받지 않으면(인자가 없거나 값만 실음) `row-emit`(조각 `broken-none`)입니다. 선언이 이미 틀린 사건에는 덧붙이지 않습니다(233).
  - `observes`의 `emitted:`에만 적은 사건의 이름이 `yes`, `no`이면 `row-emit`(조각 `enum-name`)입니다(234).
  - 이 PR이 답을 넣으며 가장 좁은 꼴로 둔 일곱(남은 질문 63, 64, 66, 67, 70, 71, 73)은 그대로 둡니다(236).
- 소유자가 2026-12-13에 이 PR의 남은 질문에 세 번째로 답한 것(결정 237~239)과 프로젝트 세션이 권고대로 둔 것(결정 240). 판정이 바뀌는 것은 새 꼴에서 다음과 같습니다(모두 읽을 때의 오류, 종료 코드 2).
  - `expect`에서 `for every`와 `sum of`로 묶은 변수에 그 모음이 담는 엔티티에 없는 필드를 붙인 것도 `for some`과 같게 `example-expect`(조각 `bound-field`)입니다. 그 조각의 글은 묶은 말(`for some`, `for every`, `sum of`)을 적습니다(237).
  - `expect`에서 목록(목록 필드, `<목록 필드> of <모음>`)을 도는 변수에 붙인 `.id`는 `example-expect`(조각 `item-id`)입니다. 예전에는 평가되면 그 예시의 충돌이었습니다. 엔티티의 복수형을 도는 변수의 `id`는 그대로 받습니다(238).
  - 표의 행의 `emits` 칸에 어휘에 선언된 사건 가운데 엔티티 인자를 하나도 받지 않는 것(`Incremented()`, `Beep(level: 1)`)을 적으면 `row-emit`(조각 `none`)입니다. 예전에는 통과하고 탐색이 `Incremented(c1)`처럼 대상의 인스턴스를 붙여 냈습니다. 어휘에 선언하지 않은 사건은 그대로 받습니다(239).
  - 이 PR이 두 번째 답을 넣으며 가장 좁은 꼴로 둔 넷(남은 질문 74, 77, 78, 80)은 그대로 둡니다(240).
  - 소유자가 같은 날 남은 질문 81에 답한 것(결정 241): 목록의 항목의 엔티티가 `id` 필드를 선언했으면 `.id`는 `item-id`의 오류가 아니라 그 필드로 읽습니다. 판정은 바뀌지 않습니다.
- 판별 질문의 남은 변이 연산자(17.2 할 일 13): 반올림의 방향을 한 자리에 하나씩 바꾸는 변이, `larger of`와 `smaller of`를 맞바꾸는 변이, 양을 담는 타입의 `step`(1보다 크지 않으면 1)만큼 늘이고 줄이는 변이를 `does`의 식과 `emits`가 싣는 값, 어휘의 효과의 양에 만듭니다(`questions.py`의 `value_mutants`). 그래서 옮긴 진술의 변이 수와 질문 수가 늘었습니다.
- 소유자만 돌리는 승인 기록 명령 `tools/write_approval.py`와 그 시험(결정 141). 진술을 옮겨 해시가 바뀐 승인 기록 셋(`prototype/place_order.approval`, `docs/language/examples/ch13/share_basket.approval`, `tests/fixtures/c20_approved.approval`)은 이 PR의 작업이 고치지 않았고, 소유자가 2026-12-14에 그 셋의 다시 승인을 요청해 Claude 세션이 PR 본문의 명령 셋을 그대로 돌려 커밋 `a79392b`로 올렸습니다(결정 242. 결정 141의 이번 한 번의 예외). 그 기록을 읽는 것을 다시 기록했습니다: 적합성 사례 열둘(`place_order.approval`을 읽는 열하나와 `c20-evidence-approved`), `demo_output.txt`, 언어 안내서 13장의 승인 기록 상자(날짜도 기록대로 2026-12-14)와 해시 줄. `docs/guide-human.md` 11장 연습 8의 질문 블록의 바뀐 한 줄은 소유자가 같은 날 승인했습니다(결정 243).
- 옮긴 것(17.2 할 일 11): `prototype/`의 주문 접수와 구현, `tests/fixtures/`, `docs/language/examples/`, `docs/proposals/goethe-2-examples/`의 기능·어휘·로그, 적합성 사례의 기대 출력, `demo_output.txt`. 옮긴 진술마다 옮기기 전과 뒤의 의미 `diff`, `check`와 `test`의 통과·실패, 질문 수를 견주었고(PR 본문), 사람이 정할 새 값(타입의 한계, 결정 169의 조건, 불변식 따위)은 PR 본문에 표로 낸 초안을 소유자가 2026-12-12에 그 표대로 확정했습니다(결정 216). 결과 JSON은 판 4입니다(`format` 4).
- 앞 단위와 평가가 사로 넘긴 것: 범위의 끝에서 끊은 걸음과 변이를 견주는 주의(`scope-edge-compare`), 치트북과 제안 문서의 부록, 감사의 신뢰 목록을 "이 단위가 기대는 것"으로 합침, `log-syntax`의 2판 글, 17.1의 문서(최상위와 `goethe-lang/`의 `README.md` 따위)의 새 꼴.
- `monitor`는 진술이 다음 상태를 정하지 못하는 걸음(값이 타입의 한계 밖, 조건이 정확히 하나만 성립하지 않음)에서 그 줄의 `log-syntax` 오류(종료 코드 2)로 멈춥니다. 예전에는 그 걸음을 지나가 "위반 없음"이나 엉뚱한 발견을 냈습니다. 경로 없는 `lifecycle` 머리줄은 그 오류 하나만 내고, 효과의 대상 오류가 범위·받는 사건·행의 읽을 때의 오류를 가리지 않습니다.
- 원고는 결정 147의 2가 허락한 곳만 고쳤습니다: 언어 안내서(`docs/language/`)의 상자와 출력, `docs/guide-human.md`의 코드 블록 셋(5장의 표 행, 10장의 `define available`, 11장 연습 8의 질문 블록), `docs/cheatsheet.md`의 상자와 `검사:` 줄. 가르치는 글은 사 뒤의 PG 작업이 고칩니다(결정 144).
- 평가 반복의 오류: 2바퀴의 오류 9("칸"과 "정의"가 메시지에서 여러 뜻으로 쓰임), 3바퀴의 오류 8(`diff`의 출력에 같은 글이 두 줄), 4바퀴의 오류 5(진단의 머리 낱말의 빈 `[]`와 `reactions` 표를 `lifecycle`이라 적음), `explore.py`의 매개변수 없는 정의에서 난 `IndexError`를 문법과 의미를 바꾸지 않고 고쳤습니다.
- 새 꼴에서 입력으로 닿지 않게 된 진단 코드 다섯(`sub-no-since`, `per-line-list`, `within-unknown-state`, `value-kind`, `not-collection`)은 레지스트리에 두고, "코드마다 JSON 사례" 시험에서 까닭과 함께 뺐습니다(`tests/test_diagnostics.py`의 `OLD_FORM_ONLY`).

닫힌 발견은 평가 반복 2바퀴의 오류 9, 3바퀴의 오류 8, 4바퀴의 오류 5, `explore.py`의 `IndexError`, 6바퀴의 설계 변경 6-1과 6-2, 7바퀴의 설계 변경 7-1, 이전에서 새로 찾은 `if broken`의 `emit`을 사건 선언과 견주지 않던 것(결정 226)입니다. 열린 것은 C-47이 남긴 `tested_impl`의 걸음·길이의 위 한계(W-1)와 장부 쓰기의 진단, 승인 기록이 폴더이거나 `tested_impl.path`를 읽지 못할 때 `audit`의 멈춤, 이전에서 새로 찾은 검사기의 의문(`when` 칸에서 다른 엔티티의 필드를 거쳐 읽는 식이 탐색에서 `unknown-field`로 멈춤), 결정 238을 넣으며 새로 찾은 의문(`expect`에서 표의 대상의 인스턴스의 `id`를 그 이름과 견주면 `c1.id equals c1`처럼 평가에서 늘 거짓이라 그 예시의 충돌. 대상의 복수형을 도는 변수의 `id`도 같음)입니다.

### 묶음 전체

작업 문서의 상태 표: C-39 `완료`, C-40 `완료`, C-41 `완료`, C-42 `완료`, C-43 `완료`, C-44 `완료`, C-45 `완료`, C-46 `완료`, C-47 `완료`, C-37 `완료`.

**약화.** 보증이 약해지는 변경입니다.

- C-42: 새 꼴의 범위에 bound 가 있으면 test --impl 의 무작위 실행이 그 bound 를 넘은 걸음에서 끊겨, bound 밖의 상태에서는 구현을 모델과 견주지 않는다(결정 163. 끊은 수는 test 와 audit 에 적힌다)
- C-44: 새 꼴의 열거끼리의 비교(equals, is not)는 이제 값이 하나도 겹치지 않을 때만 읽을 때 막고, 예전에 막던 값의 모임이 다른 열거끼리의 비교(한쪽이 다른 쪽에 들거나 일부만 겹치는 것)를 받는다(결정 200, 204)
- C-37 사: goethe-playground의 조판 시험이 주문 접수 표의 칸 폭 합을 판면 612px가 아니라 지금 폭 937px까지 받습니다. 판면은 사 뒤의 PG 작업에서 정하기로 한 임시 꼴입니다(goethe-lang 결정 230)

## 0.2.31 (2026-12-04)

변경 조각 5개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### C-33: 진술과 구현의 검증을 잇는 방법론 제안 (PR #159)

새 문서 `docs/proposals/implementation-binding.md`를 더했습니다. 소유자가 2026-12-04에 채택한 방향 일곱(언어 중립의 관측 trace를 경계로, 진술 → 구현의 시나리오 검사, 구현 → 진술의 로그 판정, 사상 파일, 진술 사이의 합성, 귀결의 등급, 그 차례)을 받아 프로젝트 세션이 지시한 제안 문서입니다. 문서가 스스로 정하는 것은 없고, 방향의 채택은 아직 `decisions.md`에 없습니다.

- **대조.** 방향마다 저장소의 지금을 "있음", "일부 있음", "없음"으로 판정하고 근거 경로를 적었습니다. `test --impl`, `monitor`, `audit`의 지금 동작은 저장소 밖의 사본에서 돌려 확인했습니다. 진술에 없는 수신이 한 반응 안에 끼면 `monitor`가 거짓 위반을 내는 것, `I1 given Inventory.I2`가 신뢰 목록에서 "확인하지 않음"이면서 I1의 줄은 "충족"인 것이 그 예입니다.
- **"증명"의 구분.** 범위 안 전수 확인(`checked up to`)과 범위에 묶이지 않는 연역 증명(`proved`, 엔진에 없음), 표본 실행과 관측(`tested`, `monitored`)을 나눴습니다.
- **작업 후보와 정할 것.** 없는 것마다 작업 후보 열하나(T1~T11)를 선행, 단계, 부딪히는 규칙과 함께 적고, 소유자가 정할 것 열일곱을 권장안, 버린 대안, 되돌릴 수 있는지와 함께 적었습니다. 적합성의 정의, 관측 이벤트의 문법, 참조 해석과 합성의 구문, 합성의 의미, 귀결의 증거 계산은 72시간 규칙 대상으로 표시했습니다.

검사기, 문법, 예시, 어휘·범위 파일, 적합성 사례의 기대 출력, `design.md`, `decisions.md`, 안내서, `goethe-playground/`는 바꾸지 않았습니다.

### C-34: goethe 2 코어 문법 안내서의 평가 보고서 (PR #160)

새 평가 보고서 `docs/reviews/2026-12-04-goethe-2-core-grammar.md`를 더했습니다. 소유자가 2026-12-04에 채택한 "goethe 2 코어 문법 안내서 (제안)"를 그 안내서를 쓰지 않은 새 세션이 비판적으로 평가한 것입니다. 평가 대상은 goethe-lang 0.2.30, `main`의 `8d359b9`입니다. 보고서가 스스로 정하는 것은 없고, 발견 가운데 무엇을 반영할지는 소유자가 정합니다.

- **발견.** 서른다섯(치명 4, 중대 22, 경미 9)을 "1단계 전에 고칠 것"(1~15), "구현 중에 정할 것"(16~27), "뒤 단계로 미룰 것"(28~35)으로 나눴습니다. 가장 무거운 것은 검사가 무엇 위에서 전수인지(범위가 열거한 입력, 탐색이 도달한 상태, 타입 전체)를 안내서가 가르지 않은 것입니다. 안내서 자신의 범위 `shop_small`에서 소계 50000이 나오지 않아 그 안내서가 "걸리는 실수"로 든 경계 실수가 통과하는 것을 계산으로 보였습니다.
- **실험.** 저장소 밖의 사본에서 사건 횟수의 포화 상한(`Model.CAP`)을 바꾸자, 횟수를 쓰는 문장 하나로 주문 접수의 상태가 1,232개에서 35,360개로, 상한 6에서는 상태 상한 200,000개를 넘었습니다. 저장소의 `.goethe` 195개에서 이전에 걸리는 구문을 셌습니다(위 한계가 있는 타입 선언은 0줄).
- **그 밖.** 이 제안이 뒤집거나 고쳐야 하는 결정과 `design.md`의 문장의 표, 안내서의 열린 질문 일곱의 권고, 부록 문법이 자기 예제를 읽지 못하는 곳의 표, 되돌리기 어려운 것 넷을 담았습니다.

검사기, 문법, 예시, 어휘·범위 파일, 적합성 사례의 기대 출력, `design.md`, `decisions.md`, 안내서, `goethe-playground/`는 바꾸지 않았습니다.

### C-36: 지금 문법으로 쓴 간단한 기능 14개의 실측 (PR #161)

간단한 프로그램 기능 14개(덧셈부터 FizzBuzz까지)를 0.2.30의 문법으로 써서 그 검사기로 돌린 평가 문서 `docs/reviews/2026-12-04-simple-features.md`와 실험 자료 `research/2026-12-04-simple-features/`를 더했다. 실험 자료는 공식 예시가 아니고 이 자료를 돌리는 시험이나 CI는 없다. 검사기, 문법, 예시, 적합성 사례는 바꾸지 않았다.

- 판정은 잘 맞음 1(신호등, 바깥 시계로), 비틀어야 함 12, 못 씀 1(스택과 큐)이다. 요약 표, 예제별 명령과 종료 코드와 메시지 원문, 막힘의 원인별 묶음과 건수를 담았다.
- 조용한 거짓 통과를 다섯 예제에서 여섯 번 보았다(범위 밖의 큰 합, 같은 값, 스택 진술에 FIFO 구현, 해제 타이머 상한의 무시, 정률 쿠폰, 수량).
- `run.py`가 기록된 실행 111번을 다시 돌려 예제마다 `runs.txt`와 `results.tsv`, `lines.tsv`를 다시 쓴다.

### C-35: goethe 2 코어 문법 안내서를 제안 문서로 들임 (PR #162)

새 문서 `docs/proposals/goethe-2-core-grammar.md`를 더했습니다. 소유자가 2026-12-04에 정한 goethe 2 코어 문법 안내서(사람이 읽는 안내서, 존댓말)를 저장소의 제안 문서로 들인 것입니다. 소유자는 간단한 프로그램 기능을 goethe로 설계할 수 있게 코어 문법을 바꾸는 것까지 허용하고, Lean의 철학은 유지하며, 이 안내서의 설계대로 가고, 이번 건에 한해 72시간 규칙을 건너뛰기로 정했습니다. 비판적 평가는 다른 세션이 동시에 해 평가 보고서(C-34)로 먼저 들어왔고, 그 발견은 이 문서에 반영하지 않았습니다. 예제의 실행 확인도 다른 세션이 동시에 해 실측 보고서(C-36, `docs/reviews/2026-12-04-simple-features.md`)로 먼저 들어왔습니다. 검사기, 기존 예시, 어휘·범위 파일, 적합성 사례의 기대 출력, `design.md`, `decisions.md`, 안내서는 고치지 않았습니다.

- 본문은 첨부 그대로 옮기고, 머리의 날짜·작성자 줄과 "이 문서에 대하여"의 상태·절차 줄을 소유자 결정에 맞게 고쳤습니다(채택 방향이 정해짐, 구현 전, 이번에는 72시간 규칙을 건너뜀, 예제는 검사기로 돌려 보지 않음). 15절의 "단계마다 72시간 규칙" 줄과 16절의 다음 단계도 같은 결정에 맞췄습니다.
- "지금 문법"의 서술과 15절의 대조표를 `main`의 `8d359b9`(`docs/design.md`, `docs/cheatsheet.md`, `docs/guide-ai.md`, 검사기 코드)와 대조해 사실이 다른 곳을 고쳤습니다. 어휘와 범위를 AI가 초안을 내고 사람이 문장마다 확정한다는 것(결정 76), 승인 기록과 증거 장부, 절의 차례를 검사기가 보지 않는다는 것, 사건 인자의 뜻이 자리로 정해진다는 것, 구현 대조의 접점과 로그 꼴, 이미 있는 `whenever`·`exactly when`·`between … inclusive`와 그 자리의 제한(결정 62), 미뤄진 `either … or`(결정 89), 시간이 없는 지금의 타이머와 `check`, `within`의 시간 단위(결정 88, 94), 타입 선언에서 읽는 것과 버리는 것, 엔티티의 일반화(C-06), 이미 상태를 읽는 `define`입니다. 평가 보고서 4.4절과 견주어 빠졌던 셋(출발점의 리뷰가 저장소에 없음, `per line` 사건이 항목의 필드 값을 실음, 타이머의 횟수는 저자가 적은 수)도 저장소에서 다시 확인해 고쳤습니다.
- 끝에 17절 "구현 단계"를 두어 15절의 네 단계를 작업 후보로 정리했습니다. 단계마다 할 일, 선행, 맡는 파일의 어림, 기존 진술과 장부에 미치는 영향, 완료 조건을 적었고, 1단계에는 이전 도구와 기록 형식 2판을 넣었습니다. 1단계만 작업 문서의 C-37로 올렸습니다.

### C-38: goethe 2 평가의 반영과 결정 95~106의 기록 (PR #163)

goethe 2 코어 문법 안내서(`docs/proposals/goethe-2-core-grammar.md`)에 평가 보고서(`docs/reviews/2026-12-04-goethe-2-core-grammar.md`, C-34)의 발견 가운데 프로젝트 세션이 고른 수정을 반영하고, 소유자가 2026-12-04에 정한 것과 프로젝트 세션이 권장안대로 정한 것을 `docs/decisions.md`의 결정 95~106으로 넣었습니다. 검사기 코드, 문법 구현, 기존 진술·어휘·범위 파일, 적합성 사례의 기대 출력, `goethe-playground/`는 고치지 않았습니다.

- 결정 기록: 95(코어 문법을 바꾸는 것까지 허용), 96(Lean의 철학 유지), 97(이 안내서의 설계대로 감. 대체 관계에 평가 2.2절과 결정 62, 결정 89의 3을 적음), 98(goethe 2의 네 단계 모두에서 72시간 규칙을 건너뜀. goethe 2 밖의 문법 결정에는 그대로), 99(구현 PR은 결정 47의 세 조건을 채우면 프로젝트 세션이 병합을 승인. 뜻이 바뀐 것으로 보이는데 설명이 없으면 소유자에게 보고), 100(발견을 고르는 규칙), 101(C-37의 시작 조건 넷), 102(상태 없는 `feature`의 `reactions` 표), 103(어휘의 `define`은 인자로 받은 개체의 필드만 읽음), 104(`proved`는 4단계 뒤의 5단계 후보), 105(C-18은 goethe 2 1단계의 병합 바로 뒤에 기록 형식 2판 위에서 엶)는 소유자가 직접 정했습니다. 106(`same`은 미룸, 합 타입은 4단계 뒤에, 긴 칸은 조판으로, 펼친 꼴의 명령은 2단계에, 고르는 식은 4단계에 들어갈 때 물음)은 프로젝트 세션이 권장안대로 정했습니다. 결정 35, 36, 47, 62, 3, 5, 12, 76, 93에 역링크를 달고 결정 89를 "채택(일부 대체됨)"으로 고쳤습니다. 문서 지도의 `docs/proposals/` 행과 "아직 정하지 않은 것"도 고쳤습니다.
- 반영한 발견: 3(15절의 "기계적으로 옮길 수 있고 뜻이 바뀌는 곳은 타이머 하나"를 고치고, 수 타입의 위 한계, 효과의 소유, `within`과 타이머의 꼴, 횟수와 타입 검사의 뜻, 해시와 승인 기록을 이전의 할 일로 17.2에 둠), 11과 24(15절에 "이 제안이 대체하거나 고치는 결정과 설계 문장"의 표), 14(부록 문법이 본문의 규칙과 예제, 지금 문법이 받는 꼴을 읽게 고침. 4절 어휘의 `Sku`·`Coupon`, 12절 범위의 `records Line`과 `Amount`의 열거, 11절 `within`의 꼴), 26(결정 98로 닫힘), 1의 사실 부분(7절이 "잡힌다"고 적은 경계 실수를 원래 범위가 잡지 못한 것을 적고, 범위 값을 고쳐 소계 20000과 50000이 나오게 함. 전수의 대상은 정하지 않음).
- 남은 발견: 소유자의 답을 기다리는 것은 제안 문서 16.2에 표로 적었습니다. 1단계를 막는 것은 발견 1(전수의 대상), 2, 4, 5, 6, 7, 8, 9, 10, 12, 13, 15와 열린 질문 6, 두 뜻 가운데 하나를 골라야 하는 어긋남 일곱(리터럴로 나누는 나눗셈의 `since` 면제, 호출의 위치 인자, 비교 둘레의 괄호, 2절 `Shipping`의 선택 규칙, `ensures`의 증거 줄, 11절 `Unlock`이 받는 사건이 되는지, 9절 `audit` 예의 `Won`), PR #162 본문 A의 3, 4, 8, 9, 11, 12입니다. 뒤 단계 전에 정할 것은 발견 16~23, 25, 27(구현 중)과 28~35(3·4단계 전. 28은 4단계를 열기 전에 반드시)입니다. 평가 6절의 4(합 타입을 4단계 전에)는 결정 106의 2와 다릅니다.
- 그 밖의 제안 문서 고침: 8절에 `reactions` 표의 규칙과 예(프로젝트 세션의 초안이고 평가를 거치지 않았으며, 평가 6절의 1은 허용하지 않기를 권고했음을 사실로 적음), 16절을 "정한 것"(열린 질문 일곱)과 "소유자의 답을 기다리는 것"으로 고쳐 씀, 17절에 시작 조건 넷, 구현 PR의 병합 규칙, 5단계 후보와 C-18의 차례(17.6).

### 묶음 전체

작업 문서의 상태 표: C-33 `완료`, C-34 `완료`, C-36 `완료`, C-35 `완료`, C-38 `완료`, C-18 `대기`.

보증의 약화는 없습니다.

## 0.2.30 (2026-12-01)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### C-32: 주문 접수의 승인 기록 `place_order.approval` (PR #156)

주문 접수의 진술 `prototype/place_order.goethe` 옆에 승인 기록 `prototype/place_order.approval`을 두었습니다(`docs/decisions.md`의 결정 93. 소유자가 2026-12-01에 그 진술을 다시 승인하고 기록을 남기기로 정함). 꼴은 언어 안내서 13장의 `share_basket.approval`과 같습니다(머리 주석 한 줄과 `approved by:`, `date:`, `questions:`, `hash:`). `hash:`는 기록 없이 돌린 `audit`이 내던 지금의 승인 해시 `cb39515861ed`, `date:`는 결정 93의 날짜 2026-12-01, `questions:`는 진술의 `approved: human, 3 questions`의 3입니다. 이제 `audit place_order.goethe`는 "승인이 기록 파일 place_order.approval 에 묶여 있지 않습니다"라는 주의를 찍지 않고, 승인 뒤에 진술·어휘·범위가 바뀌면 실패합니다.

- 마지막으로 승인된 판(초기 커밋 `08f2c08`부터 결정 71을 넣은 `7a56e00` 바로 앞까지 그대로인 `place_order.goethe`)과 지금 판의 `diff`(이 판의 검사기)는 `if broken`과 `emitted`의 `Alert` → `AssumptionAlert`(A1, A2, T1, observes)와 그로 인한 시나리오 둘의 내보내는 사건뿐입니다. C-31의 표준형 다시 쓰기는 이 진술을 바꾸지 않았습니다(`within 35 seconds`는 처음부터 표준형). 진술 해시는 `f34052ace40b`입니다.
- 승인 기록을 이 작업이 쓴 것은 결정 93이 맡긴 것이고, `docs/guide-ai.md` §2의 표와 §8의 금지된 수리 `write-approval`은 그대로입니다. `approved:` 줄, 진술, 어휘, 범위는 고치지 않았습니다.
- 바뀐 기대 출력: `prototype/demo_output.txt`의 9단계(감사)와 적합성 사례 열하나(`c01-audit-unmet`, `c01-demo-9-audit`, `c03-json-audit-unmet`, `c03-json-demo-9-audit`, `c03-json-tested-void`, `c20-evidence-hand-ledger`, `c20-evidence-json-hand-ledger`, `c20-evidence-json-monitor-violated`, `c20-evidence-json-tested-no-walks`, `c20-evidence-monitor-violated`, `c20-evidence-tested-no-walks`)에서 그 주의 한 줄(JSON에서는 `approval-unbound` 진단과 `unbound`, 주의의 수 하나)이 빠지고 `approval_record`가 `exists: true`, `bound: true`가 되었습니다. 그 밖의 줄과 종료 코드는 그대로여서 사례가 보려던 것(요구 증거 미달, 위반을 본 로그, 손으로 쓴 장부, 걷지 않은 `test`, 무효인 `tested`)은 그대로입니다. 다른 기능의 승인 기록을 쓰는 사례는 바뀌지 않았습니다.
- 시험: `tests/test_c20_evidence.py`의 `test_unbound_approval_is_only_a_warning`이 작업 폴더의 사본에서 `place_order.approval`을 치우고 돌아, 기록이 없는 승인이 주의만 찍는다는 원래 뜻을 그대로 봅니다. 기록이 있는 경우는 같은 파일의 다른 시험이 제 기록을 써서 봅니다.
- 이전 평가의 실험 `tests/c20_evidence_experiments.py`는 실험마다 예시 폴더를 복사할 때 `place_order.approval`을 빼, 기록이 없는 승인에서 시작하는 실험(4-w0, 2-change 따위)이 원래 뜻대로 돕니다(기록이 있는 실험은 `bind()`가 기록을 씁니다). 그 출력은 `main`과 같습니다(임시 폴더 이름을 뺀 비교). `tests/c20_finish_experiments.py`와 `tests/c20_compare_experiments.py`의 출력도 `main`과 같아 고치지 않았습니다.
- `README.md`의 "지금 되지 않는 것"의 승인 항목: 예시 가운데 주문 접수에는 소유자가 다시 승인한 기록이 있고, 그것을 고친 변형(`place_order_v2.goethe`, `place_order_missing_row.goethe`)에는 기록이 없어 주의를 찍는다고 고쳤습니다.

### 묶음 전체

작업 문서의 상태 표: C-32 `완료`.

보증의 약화는 없습니다.

## 0.2.29 (2026-12-01)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### PG-19: 승인 기록을 playground 빌드에 싣기(`example_names()`의 `.approval`) (PR #154)

작업 문서만 고쳤습니다. 검사기와 그 출력, 예시, 안내서는 그대로입니다.

- `docs/work/claude-code.md`: 아래 문서 절의 변경입니다.

### 묶음 전체

작업 문서의 상태 표: PG-19 `완료`.

보증의 약화는 없습니다.

## 0.2.28 (2026-12-01)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### C-22: 기한의 단위에 맞춘 안내서와 설계 문서의 글, 결정 90~94(P-06을 닫음, PG-08d의 선행, 주문 접수의 재승인, PR #150의 남은 질문) (PR #152)

프로젝트 세션이 R-1에서 분배한 것(PR #150과 #148의 "프로젝트 세션에 넘길 것")과, 소유자와 프로젝트 세션이 2026-12-01에 정한 것의 결정 기록을 넣었습니다. 검사기, 예시, 레지스트리, 기대 출력은 바꾸지 않았습니다.

- **`docs/guide-human.md`와 `README.md`.** `guide-human.md` 12절(지금 도구가 하지 못하는 것)의 "`within`의 초 단위는 로그 감시에서만 봅니다"와 README의 "지금 되지 않는 것"의 "초 단위는 로그 감시에서만 봅니다"를 "기한의 길이는 로그 감시에서만 봅니다"로 바꿨습니다(C-31 뒤로 기한은 초만이 아니라 단위 다섯으로 씁니다). 줄 수는 그대로입니다.
- **`docs/guide-ai.md`.** §4의 규칙 목록 끝의 줄에 기한의 규칙(단위 `seconds`, `minutes`, `hours`, `days`, `weeks`, 수가 1이어도 복수, 기한의 초를 나머지 없이 나누는 가장 큰 단위로 쓴 표준형, 0초는 `within 0 seconds`, 표준형이 아니거나 단수면 `within-unit` 오류)을 한 문장으로 이었습니다. §10의 "시간"은 `check`가 기한의 길이를 보지 않고 `monitor`가 로그에서 본다고, "의미 diff"는 `diff`가 기한을 초로 견주어 단위만 바뀐 기한은 같은 문장으로 보고 늘어난 기한은 약화(`deadline-extended`), 줄어든 기한은 "변경"으로 낸다고 적었습니다. §2의 표에서 어휘 파일과 범위 파일의 행 끝에 "새 어휘와 범위의 확정은 3절 9번의 보고를 기다리지 않고 따로 먼저 청한다."를 붙였습니다(결정 90). 새 줄을 두지 않아 파일의 줄 수(386행)는 그대로이고, `goethe-playground/press/test_press.py`의 행 고정은 움직이지 않습니다.
- **`docs/design.md`.** 5절의 고정된 꼴 표에 기한의 행(`within <n> <단위> of …`, 단위 다섯, 복수, 표준형과 0초, 표준형이 아니면 오류)을 더했습니다.
- **`docs/decisions.md`.** 결정 90~94를 실었습니다. 90은 새 어휘와 범위의 확정을 9번의 보고를 기다리지 않고 따로 먼저 청하는 것, 91은 P-06을 환불과 도서 대출로 닫고 장바구니와 주문서의 기능을 관문 A 뒤의 후보로 미루는 것, 92는 조판 화면(PG-08d)을 5단계 조건 7의 관찰 기록을 본 뒤에 소유자가 설계 문서 13절 9번을 판단해 여는 것, 93은 주문 접수의 진술 `place_order.goethe`를 다시 승인하고 승인 기록을 남기는 것(사용자가 직접 정함)입니다. 94는 PR #150(C-31)이 남긴 질문(0초의 표준형 `within 0 seconds`, 진단 `within-unit`과 `deadline-extended`의 꼴, `monitor` 메시지의 한국어 단위, `check`의 메시지와 단위만 바뀐 `diff`)을 권장안대로 정한 것입니다(프로젝트 세션이 정함). 목록 표에 다섯 행을, 그 아래 문단에 90~94번을 누가 정했는지를 더했고, 결정 87의 3의 1과 결정 88의 2에 새 결정을 가리키는 말을 붙였습니다.

### 묶음 전체

작업 문서의 상태 표: P-06 `완료`.

보증의 약화는 없습니다.

## 0.2.27 (2026-12-01)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### C-31: `within`의 시간 단위(문법 제안 2, 결정 88) (PR #150)

**깨는 변경.** `within`의 기한은 이제 단위 다섯(`seconds`, `minutes`, `hours`, `days`, `weeks`)으로 쓰고, 기한의 초를 나머지 없이 나누는 가장 큰 단위로 쓴 꼴(표준형)이 아니면 읽을 때의 오류(종료 코드 2)입니다(결정 88). 그 전에 받던 `within <n> seconds` 가운데 n이 0이 아니고 60으로 나누어떨어지는 것은 표준형이 아니어서, 다시 쓰기 전에는 `check`, `test`, `questions`, `monitor`, `audit`이 읽지 못합니다. 예외는 `diff`의 이전 진술 하나입니다.

옮기는 법:

- 기한의 초 n을 604800(`weeks`), 86400(`days`), 3600(`hours`), 60(`minutes`)의 차례로 나누어 보고, 처음 나머지 없이 떨어지는 단위로 씁니다. 하나도 떨어지지 않거나 n이 0이면 `seconds` 그대로입니다. 단위 낱말은 수가 1이어도 복수입니다. 예: `within 1209600 seconds` → `within 2 weeks`, `within 259200 seconds` → `within 3 days`, `within 86400 seconds` → `within 1 days`, `within 600 seconds` → `within 10 minutes`, `within 60 seconds` → `within 1 minutes`, `within 35 seconds`는 그대로입니다.
- 읽지 못하는 파일은 오류 `within-unit`이 줄과 표준형을 함께 보입니다(`L1: within 60 seconds 은(는) 표준형이 아닙니다. 표준형은 within 1 minutes 입니다(…)`). 그 표준형으로 고쳐 쓰면 됩니다. 기한의 뜻(초)은 바뀌지 않습니다.
- 다시 쓴 진술은 진술 해시와 승인 해시가 바뀌므로(해시의 셈은 그대로입니다) 그 진술의 증거를 명령을 다시 돌려 다시 쌓습니다. 승인 기록(`<기능>.approval`)이 있으면 감사가 승인 뒤의 변경으로 잡습니다. 승인 기록은 고치지 않고, `diff <옛 파일> <새 파일>`이 "판정: 동치"인 것을 보여 사람에게 다시 승인을 청합니다(언어 안내서 13장 6절).

바꾼 것:

- **읽기(`syntax.py`).** `within <n> <단위> of <사건>(<변수>): <조건>`을 읽습니다. IR의 기한에 초(`seconds`)와 함께 진술에 쓴 수와 단위(`amount`, `unit`)를 둡니다. 표준형이 아닌 꼴과 단수(`1 minute`)는 새 오류 `within-unit`이고, 다섯 밖의 낱말(`secs` 따위)은 예전처럼 `within-form`입니다. 0초는 `within 0 seconds`를 표준형으로 둡니다.
- **`diff`.** 이전 진술에 한해 결정 88 전의 글(`within <n> seconds`, 표준형이 아니어도)을 읽습니다. 새 진술의 옛 글은 오류입니다. 기한을 초로 견주어, 초가 같고 나머지 글도 같으면 바뀌지 않은 것으로 봅니다. 늘어난 기한은 새 진단 `deadline-extended`의 "약화"이고 종료 코드 1입니다(결정 46의 분류에 더함). 줄어든 기한과 기한 밖의 글의 변경은 지금처럼 `statement-changed`("변경")입니다.
- **`monitor`.** 기한 위반(`deadline-missed`)의 메시지가 기한을 진술에 쓴 단위로 보입니다(`… 이후 3일 안에 조건을 만족하지 못했습니다`). 단위는 한국어로 옮겨 적습니다(`seconds` 초, `minutes` 분, `hours` 시간, `days` 일, `weeks` 주). 초로 쓴 기한의 메시지(`35초`)는 그대로입니다. `--json`의 `params`에 `deadline`이 더해집니다. 로그의 시각(`0s`, `t=259200s`)은 로그가 초로 적으므로 그대로입니다.
- **`check`.** 지금 `check`의 메시지는 기한의 길이를 싣지 않으므로, 결정 88의 5가 `check`에서 바꾸는 것은 표준형을 보이는 읽기 오류뿐입니다.
- **다시 쓴 파일.** `prototype/`의 예시 둘(`refund_order.goethe`의 L1 `within 1 minutes`, `lend_book.goethe`의 L1 `within 2 weeks`와 L2 `within 3 days`), `tests/fixtures/`의 넷(`approval/approve_doc.goethe`, `booking/reserve_room.goethe`, `reserve_room_v2.goethe`, `rr_missing.goethe`), 언어 안내서의 예시 일곱(`docs/language/examples/ch08`~`ch13`). 다시 쓴 진술마다 이 판의 `diff`(옛 파일과 새 파일)가 "보증의 변화 없음"이고 재승인을 요구하지 않습니다.
- **적합성 사례.** 새 사례 열하나(`c31-`): 표준형의 읽기, 표준형이 아닌 꼴과 단수의 오류(사람용, `--json`), 단위만 바뀐 `diff`(동치), 늘어난 기한(약화, 사람용과 `--json`), 줄어든 기한(변경), 새 쪽의 옛 글(오류), 시간 단위의 기한 위반(사람용, `--json`). 기대 출력이 바뀐 기존 사례 여섯: `c03-many-errors`, `c03-json-many-errors`(그 고정 자료의 `within 35 second`가 단수라 `within-unit`의 문안으로), `c03-json-demo-8-monitor-late`(`params`의 `deadline: "35초"`), `c06-approval-monitor`(`259200초` → `3일`), `c06-approval-audit`, `c06-booking-audit`(다시 쓴 진술의 진술 해시).
- **단위 시험** `tests/test_c31_within.py`(20개).
- **`docs/guide-ai.md`.** §4의 기한 줄을 `within <n> <단위> of …`로 고쳤습니다. §8의 생성 구간을 다시 만들어 `within-unit`이 형식의 행에, `deadline-extended`가 약화의 행에 들었습니다. 파일의 줄 수(386행)는 그대로입니다.
- **언어 안내서 `docs/language/`.** 8장 4절의 꼴과 단위, 표준형이 아니면 읽지 못한다는 상자(`within 48 hours`)와 그 `검사:` 줄, 5절과 8절의 표와 요약의 "초" 글, 12장의 위반 메시지와 진술 해시, 13장의 `diff`(기한을 늘리면 약화)와 그 글, 약화의 목록, 진술 해시와 승인 해시, 부록 가(문법의 `기한`과 `단위`, 표준형의 규칙), 부록 나(낱말 표), 부록 라(지금 없는 것, 제안 중인 것에서 제안 2를 뺌), `examples/manifest.json`. 언어 안내서의 검사기 `tests/language_guide.py`의 채택되지 않은 구문 목록 `PROPOSED`에서 `within`의 단위 꼴을 빼고 그 시험을 맞췄습니다(제안 3~5의 꼴은 그대로, 결정 89). 13장의 진술은 소유자가 2026-12-01에 새 해시로 다시 승인했고, 승인 기록 `examples/ch13/share_basket.approval`의 `hash:` 줄 하나를 소유자의 허락으로 `2d2530498fba`로 고쳤습니다(다른 줄은 그대로).
- **치트북 `docs/cheatsheet.md`.** 7절의 기한 행.

### 묶음 전체

작업 문서의 상태 표: C-31 `완료`.

**약화.** 보증이 약해지는 변경입니다.

- C-31: `diff`가 `within`의 기한을 초로 견주어, 초가 같고 단위만 바뀐 변경(`within 172800 seconds` → `within 2 days`)에는 사람의 재승인을 요구하지 않는다. 그 전에는 문장이 바뀌었다는 '변경'으로 재승인을 요구했다(결정 88의 6). 승인 기록(`.approval`)의 해시는 글에 묶이므로 감사는 그대로 맞지 않음을 잡는다

## 0.2.26 (2026-12-01)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### P-20: P-20의 결과(6단계)와 문법 제안 2~5의 결정: playground 6단계를 열어 PG-08을 단위 다섯으로 나누고(결정 87), within의 시간 단위를 들여 새 작업 C-31로 두며(결정 88), 제안 3~5를 미룸(결정 89) (PR #148)

소유자가 2026-12-01에 프로젝트 세션에서 선택지로 직접 정한 둘을 결정 기록과 두 작업 문서에 넣었습니다. 하나는 P-20(playground 단계 열기)의 6단계이고, 하나는 문법 제안 2~5의 채택 결정입니다. 문법 제안의 평가 보고서(`docs/reviews/2026-11-28-proposals-grammar-2-5.md`, PR #102)는 2026-11-28 02:38:05 UTC에 병합되었고, 소유자는 72시간이 지난 뒤에 정했습니다. 프로젝트 세션이 넘긴 P 작업의 결과를 넣는 문서 작업이며(`docs/work/claude-code.md` §2의 12), 검사기, 진술, 예시, 기대 출력, `guide-ai.md`, `guide-human.md`, 언어 안내서, `goethe-playground/`의 파일, `site/`는 바꾸지 않았습니다. P-20은 단계마다 한 번이라 진행으로 남습니다. PG-08a와 C-31은 이 변경에서 시작하지 않았습니다.

- **결정 87 (P-20의 6단계).** `docs/work/project-session.md`의 P-20 절에 있던 권고안 "다음: 6단계(PG-08)를 열 때의 권고안 (2026-11-30)"(PR #146)을 전부 채택했고, 남은 물음 1~9를 모두 권고대로 정했습니다(대안은 고르지 않았습니다). 범위는 설계 문서 10절 6단계의 산출물과 완료 판정 조건 1~7 그대로이고, 단위는 PG-08a(쇄와 교정 내역, 직전 판의 어휘와 범위, 조판자 주), PG-08b(문답), PG-08c(의뢰와 보고, AI의 제안 블록, 청탁서의 교정 지시와 재측정), PG-08d(조판 화면, 후기, 부록), PG-08e(원문 보기)의 다섯이며 a, b, c, d, e의 차례로 한 번에 하나씩 엽니다. 6단계는 PG-07의 완료를 기다리지 않고, d만 5단계 조건 7의 기록과 "5단계 뒤"의 판단이나 설계 13절 9번 기본값의 확인을 기다립니다. `compare()`의 길은 검사기를 고치지 않는 하위 폴더이고, 제안 블록의 [받기]는 문장마다 두며 13절 8번을 권하는 기본값대로 정했습니다. 조건 6의 에이전트를 띄우는 비용의 허락과 단위마다의 화면 문구 승인은 그 단위 때 소유자에게 남습니다. 결정 76이 따로 정하지 않았다고 적은 13절 8번에 이 결정을 가리키는 말을 붙였습니다.
- **결정 88 (문법 제안 2).** `within`의 시간 단위를 들입니다. 평가의 권고(받기만 하고 표준형은 포매터)와 달리 소유자가 표준형을 오류로 강제하기로 정했습니다. 단위는 `seconds`, `minutes`, `hours`, `days`, `weeks` 다섯으로 닫고(프로젝트 세션의 권고는 넷이었고 소유자가 `weeks`를 넣었습니다), 표준형은 나머지 없이 떨어지는 가장 큰 단위이며(1209600초는 `within 2 weeks`, 259200초는 `within 3 days`, 60초는 `within 1 minutes`), 단위 낱말은 늘 복수입니다. `diff`는 기한을 초로 견주고 늘어난 기한을 약화로 분류하며, `monitor`와 `check`의 메시지는 진술에 쓴 단위를 보입니다. 한 PR에서 바로 오류로 올리고 기존 파일을 모두 표준형으로 다시 쓰며, `diff`는 옛 쪽에 한해 옛 글을 읽어 초가 같으면 재승인을 요구하지 않습니다.
- **결정 89 (문법 제안 3~5).** 평가의 권고대로 셋을 지금 들이지 않고 미룹니다. 제안 3(`next` 칸의 `same`)은 변이 연산자를 칸 단위로 바꾸고 C-11에서 합침과 펼침을 잰 뒤에, 제안 4(`handled by … as …`)는 보류한 "파일 사이의 참조 해석"의 결정과 함께 짝을 어휘에 적는 대안과 견주어, 제안 5(`either A or B`)는 여러 갈래 `when` 칸의 결정과 함께 다시 꺼냅니다. 평가의 권고 5도 채택해, 합친 표를 P-07의 비교할 표기에 변형으로 넣고 C-11의 완료 조건 "같은 문장 번호"를 "같은 칸"으로 고쳤습니다.
- **`docs/work/claude-code.md`.**
  - §4의 "PG-05~PG-10" 절에 "PG-08을 연 것"을 더했습니다. 범위, 단위 다섯의 표(맡는 파일, 선행, 닫는 조건과 메모. 권고안의 글을 옮김), 새 글과 승인, 원고, 조건 6의 왕복, 세 브라우저와 실제 입력기, 소유자가 직접 하는 일, 그 단위 때 소유자에게 남는 것, PG-08의 완료, 다시 판단하는 지점, P-17의 점검입니다. 같은 절의 표의 PG-08 행과 "6단계의 조판 화면" 줄, PG-12 절의 "PG-08로 넘기는 것"에 결과를 적었습니다.
  - 새 작업 C-31(`within`의 시간 단위)을 상태 표에 `대기`로 두고 §4에 절을 더했습니다. 정한 것, 깨는 변경, 선행(C-31을 먼저, PG-08a를 그 병합 뒤로), 읽을 것, 할 일(시험을 먼저, 검사기, 기존 `.goethe` 24개 28곳과 manifest와 언어 안내서 검사기의 `PROPOSED`, 따라 고치는 문서), 장부의 해시와 재승인, 완료 조건, 맡는 파일, 지키는 것, 상태 칸입니다. 치트북, 언어 안내서, `guide-ai.md` §4는 C-31이 맡고, `guide-human.md`는 C-22에, `docs/design.md`는 C-22나 P-02에, 조판기의 코드는 고칠 것이 생기면 프로젝트 세션이 정하는 PG 작업에 둔다고 적었습니다.
  - C-11의 완료 조건을 "같은 칸"으로 고쳤습니다. 머리말과 §2의 5에 결정 87~89를, §5.2의 물결 표에 C-31의 행과 6단계의 메모를, §5.3에 C-31과 PG-08a~e의 행을(옛 "PG-08~PG-10"은 "PG-09~PG-10"으로), §5.5의 단계 0에 C-31을 적었습니다.
  - §3 상태 표의 기존 행의 상태 칸은 고치지 않았습니다.
- **`docs/work/project-session.md`.** P-20 절의 권고안 문단을 "결과 (6단계, 2026-12-01)"로 바꿨습니다. P-07의 할 일 1에 합친 표의 변형을, "다음 평가 주기의 선별 후보"에 `lend_book`의 L1·A3(L2·A3)의 어긋남(평가의 발견 2)과 변이 연산자를 칸 단위로 바꾸는 일을 적었습니다. §6.1의 단계 0에 C-31을, playground 단계 표에 6단계가 열린 것을 적었습니다.

### 묶음 전체

작업 문서의 상태 표: P-20 `진행`.

보증의 약화는 없습니다.

## 0.2.25 (2026-11-30)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### 없음(P-20의 권고안): P-20에 6단계(PG-08)를 열 때의 권고안을 적음 (PR #146)

P-20(playground 단계 열기)을 준비하는 문서 작업입니다. 5단계(PG-07)의 단위 일곱이 PG-07g(PR #144)의 병합으로 모두 병합되었으므로, `goethe-playground/docs/design.md` 10절의 "6단계. 작업실 본판"을 여는 권고안을 `docs/work/project-session.md`의 P-20 절에 "다음: 6단계(PG-08)를 열 때의 권고안 (2026-11-30)"으로 적었습니다. 5단계 때의 권고안(PR #105)과 같은 꼴입니다. 권고안일 뿐 채택이 아니고, 6단계를 열지 않았습니다. 소유자가 정합니다. `docs/decisions.md`, `docs/work/claude-code.md`(§4의 PG-08, §5.3), 상태 표, 설계 문서, 코드, `site/`는 바꾸지 않았습니다.

- **범위.** 10절 6단계의 산출물과 완료 판정 조건 1~7 그대로이고 줄이지 않습니다. PR #44가 넘긴 일(작업실의 `compare()`가 직전 판의 어휘와 범위를 따로 싣는 것)은 쇄와 교정 내역의 단위에, PR #144가 넘긴 일(`goethe-playground/tools/README.md`의 selftest 절에 Firefox와 WebKit을 더하는 것)은 첫 단위에 두기를 권했습니다.
- **단위.** PG-08a~e의 다섯입니다(쇄와 교정 내역과 조판자 주, 문답, 의뢰와 보고와 제안 블록과 재측정, 조판 화면과 후기와 부록, 원문 보기). 단위마다 맡는 파일, 선행, 닫는 조건, 공수를 적었습니다. 공수는 10절 6단계의 내역(13일)을 나눈 것입니다. playground의 PR은 한 번에 하나입니다. `compare()`는 `press/runner.py`와 워커가 하위 폴더를 받게 하고 `diff`에 `--world`를 넘기지 않는 길을 권했습니다. `diff`는 `--world`가 없으면 진술마다 제 폴더의 어휘와 `small.world`를 읽으므로 검사기를 고치지 않아도 됩니다. 범위 파일의 이름이 `small.world`가 아니면 교정지의 파일 이름이 달라지는 값이 있어, C 작업으로 가는 대안도 함께 적었습니다.
- **사람의 일.** 6단계에는 새로 쓰는 글이 없고, 단위마다 생기는 화면 문구와 청탁서의 문단을 그 PR의 남은 질문으로 승인받기를 권했습니다. 조건 6의 왕복을 재는 길, 세 브라우저와 실제 입력기에서 소유자가 돌릴 명령과 손으로 할 확인, 6단계 전에 지금의 작업실 0에서 할 소유자의 기록 둘을 적었습니다.
- **다시 판단하는 지점.** "6단계 앞"은 `main`(`5c9190d`)의 코드와 저장소 밖 사본의 재실행으로 확인했습니다. 4단계의 `typeset.feature_html`은 작업실의 틀 넷의 견본 다섯에서 결과와 함께 조판을 짓고 빌드의 낱말 대조를 통과했으므로 그대로 씁니다. 다만 작업실에 싣는 길 넷(워커가 조판기를 싣지 않음, 이름 풀이의 재료가 워커에 없음, 사람이 쓴 원고에는 낱말 대조가 없음, 후기와 부록이 `audit`을 요구함)은 6단계가 짓습니다. "5단계 뒤"와 PG-07의 완료는 조판 화면의 단위만 기다리고 나머지 셋은 기다리지 않고 열 수 있다고 권했습니다. "6단계 뒤"(API 연동), v1을 끊는 자리, 문법 제안 2~5의 채택이 미치는 곳도 적었습니다.
- **P-17의 점검과 남은 물음.** Claude Code 쪽에서 밀리는 관문 작업은 없지만, 6단계를 열면 playground의 3단계, 5단계, 6단계가 함께 열린 셈이 되고 소유자에게 남은 일이 많다는 것을 알렸습니다. 소유자에게 남는 물음은 아홉입니다.

### 묶음 전체

보증의 약화는 없습니다.

## 0.2.24 (2026-11-30)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### PG-07 (PG-07g): 세 브라우저와 휴대 기기(빠진 도판의 자체 검사, 세 브라우저의 키보드 확인, 결과의 기록) (PR #144)

작업 문서만 고쳤습니다. 검사기와 그 출력, 안내서는 그대로입니다.

- `docs/work/claude-code.md`: 아래 문서 절의 변경입니다.

### 묶음 전체

보증의 약화는 없습니다.

## 0.2.23 (2026-11-30)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### C-22: 결정 76에 맞춘 사람용 글과 화면 문구 셋, 결정 86의 기록 (PR #142)

결정 76(어휘와 검사 범위의 초안은 AI가 내고, 사람이 문장 단위로 확정해야 실린다)에 맞춰, 결정 82의 2가 C-22에 둔 사람용 글을 고쳤습니다. 어휘와 범위를 "사람이 쓴다"고 하던 자리를 "AI가 초안을 내고 사람이 문장마다(설계 문서에서는 문장 단위로) 확정한다"로 바꿨습니다. 결정 9 가운데 환경 가정은 사람이 확정한다는 부분은 그대로 두었습니다. 검사기, 예시, 레지스트리, 기대 출력, 상태 표는 바꾸지 않았습니다.

- **`docs/guide-human.md` §2의 표.** 어휘와 범위의 "누가 쓰나요"를 "사람"에서 "AI가 초안을 내고 사람이 문장마다 확정"으로 바꿨습니다. 표의 줄 수는 그대로라 `goethe-playground/press/test_press.py`의 5장 행 고정(72–91행)은 움직이지 않습니다.
- **`docs/cheatsheet.md`의 파일 표.** 어휘와 범위의 "쓰는 사람"을 같은 뜻으로 바꿨습니다(PR #135의 남은 질문 2. 프로젝트 세션이 권고안대로 C-22에 둠). 줄 수는 그대로입니다.
- **`README.md`의 "언어 개요" 표.** 어휘와 범위의 "누가 쓰나요"를 같은 뜻으로 바꿨습니다.
- **`docs/design.md`.** 2절의 "어휘와 범위는 사람이 직접 쓰고"를 "어휘와 범위는 AI가 초안을 내고 사람이 문장 단위로 확정해야 실리며"로, 4절의 파일 표에서 어휘와 범위의 "누가 쓰는가"를, 7절의 "`owner: human`(사람이 직접 씀)"을 "`owner: human`(AI가 초안을 내더라도 사람이 문장 단위로 확정함)"으로 바꿨습니다. 결정 82의 2가 맡긴 그 자리만 고쳤습니다.
- **언어 안내서 `docs/language/`.** 결정 82의 2와 C-22의 할 일이 적은 줄만 고쳤습니다. `00-preface.md`의 3절 둘째 문단과 요약 목록의 한 줄, `01-getting-started.md`의 `owner: human` 설명, `02-vocabulary.md`의 머리 문단과 요약 목록의 한 줄, `03-world.md`의 머리 문단, 1절의 한 문장, 요약 목록의 한 줄, `appendix-c-commands.md` 4절의 파일 표에서 어휘와 범위의 "누가 쓰는가"입니다. 결정을 가리키는 괄호는 어휘와 범위의 확정에 결정 76을 더했고, 그 까닭(틀리면 위의 진술이 뜻을 잃는다)을 가리키는 결정 9는 남겼습니다. 상자, `검사:` 줄, `examples/manifest.json`은 고치지 않았습니다.
- **`docs/decisions.md`.** 새 절과 결정 86(PR #140의 남은 질문 4. playground의 화면 문구 셋에서 "사람이 쓰고 확정"을 "사람이 문장마다 확정"으로 고친다. 사용자가 직접 정함)을 실었습니다. 목록 표와 그 아래의 글에도 적었고, 결정 82의 2의 playground의 둘에 결정 86을 가리키는 말을 붙였습니다.

### 묶음 전체

보증의 약화는 없습니다.

## 0.2.22 (2026-11-30)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### PG-18: PG-07e가 남긴 도판의 넷(명령마다의 교정지, 진전으로 재는 감시 장치와 남는 원문, 워커의 요청에 싣는 문항의 답, selftest의 제한 시간) (PR #140)

결정 기록과 작업 문서만 고쳤습니다. 검사기와 그 출력, 안내서는 그대로입니다.

- `docs/decisions.md`: 결정 85(2026-11-30, 사용자가 직접 정함)를 새 절 "2026-11-30에 PR #131의 남은 질문 2~5를 둘 작업을 정한 것"에 실었습니다. PR #131(PG-07e)의 남은 질문 2~5는 PG-07g에 넣지 않고 그 앞의 작은 작업 하나(PG-18)로 두고 PG-07g는 그 작업과 묶음이 병합된 뒤에 열며, 질문 3의 끊겼을 때의 새 알림 문구는 작업 세션이 후보 2~3개를 PR의 남은 질문에 올리고 소유자가 고른 뒤에 병합한다는 것입니다. 목록 표의 행과 표 아래 글의 한 문장을 더했고, 이것을 아직 정하지 않았다고 적은 결정 81의 2와 결정 82의 5의 끝에 결정 85를 가리키는 말을 붙였습니다.
- `docs/work/claude-code.md`: 아래 문서 절의 변경입니다.

### 묶음 전체

작업 문서의 상태 표: PG-18 `완료`.

보증의 약화는 없습니다.

## 0.2.21 (2026-11-30)

변경 조각 2개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### C-29: 이미 나온 선별 표를 가리키는 조각과 발견 10 행 (PR #137)

조각의 `## 선별 표: <모듈> <발견 번호>` 절이 이미 나온 항목의 선별 표도 가리킬 수 있게 했습니다(결정 82의 1). 전에는 `(준비 중)` 절의 선별 표만 가리켜서, 0.2.0 선별 표의 발견 10 행을 작업 PR이 고칠 길이 없었습니다(C-28의 할 일 5).

- **`tools/changes.py`.** 선별 표의 행을 찾는 곳을 `triage_row` 하나로 모았습니다. 검사(`check`, `pending`, 작업 PR의 `pr-check`)와 묶음(`bundle`, 그리고 묶음 PR의 `pr-check`가 다시 돌리는 묶음)이 이것을 함께 씁니다. 선별 표는 머리 행에 이름이 "결정"인 열과 이름에 "상태"가 든 열이 있는 표입니다(`_triage_tables`).
  - `(준비 중)` 절이 있으면 먼저 지금처럼 그 절에서 찾습니다(이름에 "상태"가 든 열이 있는 표면 무엇이든). 거기서 행을 찾으면 지금 동작 그대로이고, 행이 없는데 그 절에 선별 표가 있으면 지금처럼 멈춥니다. 곧 지금 행을 찾는 경우는 하나도 바뀌지 않고, 새 길은 지금 멈추는 경우에만 열립니다.
  - 그 절이 없거나, 그 절에 행도 선별 표도 없으면, 선별 표에 그 발견의 행이 있는 나온 항목 가운데 가장 최근 항목(변경 기록의 위에서 첫째)의 행을 씁니다. 나온 항목에서는 묶음이 옮겨 실은 본문의 결과 표(0.1.14의 `| 발견 | 실험 | … | 상태 |` 따위)를 "결정" 열이 없어 보지 않고, 코드 울타리 안의 예시 표도 보지 않으므로, 그런 표의 행이 진짜 선별 표를 가리거나 그 표의 칸 수 때문에 멈추지 않습니다. 덧붙이는 꼴(`<새 버전>(<작업>): <글>`)은 그대로입니다.
  - 어느 항목에도 그 행이 없거나 한 항목에 여럿이면 멈춥니다.
- **`tools/test_changes.py`.** 시험 16개를 더했습니다. 나온 항목의 행을 찾는 것(가장 최근 항목이 이기는 것, 더 오래된 항목까지 내려가는 것), 묶은 뒤 새 항목과 그 행 말고는 변경 기록이 바이트까지 그대로인 것, 어디에도 없거나 한 항목에 여럿일 때 멈추는 것, `(준비 중)` 절에 선별 표가 없을 때(표가 아예 없을 때와 선별 표가 아닌 표만 있을 때)와 있을 때, 그 절의 "결정" 열 없는 표에 행이 있으면 지금처럼 그 행을 고치는 것, 그 절에 행이 여럿이면 지금처럼 멈추는 것, 더 새 항목의 결과 표와 코드 울타리 안의 표를 건너뛰는 것을 검사와 묶음에서 보고, 작업 PR과 묶음 PR의 `pr-check`, `check`와 `pending` 명령에서도 봅니다.
- **`changes/README.md`.** `## 선별 표:` 절의 설명을 맞췄습니다.
- **0.2.0 선별 표의 발견 10 행.** 이 조각의 선별 표 절로 그 행의 "0.1.1에서의 상태" 칸에 결정 76으로 결정 9를 부분 번복한 것(C-28)을 덧붙였습니다. 그 행의 "결정"(보류)과 "맡을 작업"(P-21) 칸은 그대로입니다.

### C-30: 결정 76에 맞춘 `vocabulary-owner`의 문안과 결정 83, 84의 기록 (PR #138)

결정 76(어휘와 검사 범위의 초안은 AI가 내고, 사람이 문장 단위로 확정해야 실린다)에 맞춰 오류 `vocabulary-owner`의 문안과 같은 뜻의 글을 고쳤습니다(결정 82의 2). 같은 PR에서 프로젝트 세션이 넘긴 결정 기록 둘(결정 83, 84)을 실었습니다.

- **진단 `vocabulary-owner`.** 이유의 구절만 바꿨습니다. "어휘 {name} 의 owner 가 {owner} 입니다. 어휘는 사람이 쓰고 확정하므로 owner: human 이어야 합니다"가 "어휘 {name} 의 owner 가 {owner} 입니다. 어휘는 사람이 문장마다 확정하므로 owner: human 이어야 합니다"가 됩니다. 코드, 심각도, 종료 코드(2), 자리표, `owner: human`을 요구하는 규칙은 그대로입니다. 사람용 출력과 `--json`의 `message`가 이 문장만큼 바뀝니다.
- **적합성 사례.** `fix-vocab-e6-owner`와 `fix-vocab-json-e6-owner`의 기대 출력을 `--bless`로 맞췄습니다. 바뀐 줄은 위의 문장뿐입니다.
- **`prototype/goethe_lang/syntax.py`.** 머리의 `owner`를 읽는 곳의 주석 "어휘는 사람이 쓰고 확정한다(결정 9)"를 "어휘의 초안은 AI 가 내더라도 사람이 문장마다 확정한다(결정 76)"로 바꿨습니다.
- **`docs/guide-ai.md`.**
  - §5의 두 줄: "어휘는 사람이 쓰고 확정한다"를 "어휘의 초안은 네가 쓰더라도 사람이 문장마다 확정한다(2절)"로, "어휘를 고치지 않고 사람에게 알린다(8절)"를 "확정받지 않은 글로 어휘를 고치지 않는다. 오류가 가리키는 줄을 사람에게 알리고, 고칠 문장은 초안으로 내어 확정을 받는다(2절, 8절)"로 바꿨습니다.
  - §3 작업 순서의 1: 끝에 "초안을 냈으면 사람의 확정을 받은 뒤에 3번으로 간다."를 붙였습니다(결정 83). 같은 줄에 붙여 파일의 줄 수(386행)는 그대로입니다.
  - §8 생성 구간은 `tools/diagnostics_table.py`로 다시 만들었고 바뀐 것이 없습니다(§8의 표는 `vocabulary-owner`를 코드로만 싣고 그 문안은 싣지 않습니다).
- **언어 안내서 `docs/language/02-vocabulary.md`.** 1절 `owner: robot` 상자 뒤의 `검사:` 줄을 새 문안으로 맞췄습니다.
- **`docs/decisions.md`.** 새 절과 결정 83(PR #133의 남은 질문 4. `guide-ai.md` §3에 "확정을 받은 뒤에 3번으로 간다"는 차례 규칙을 넣는다. 사용자가 직접 정했고, 그 PR의 권고와 다른 쪽), 결정 84(PR #135의 남은 질문 5. `docs/work/claude-code.md` §2의 4의 첫 줄을 그 권고 문안으로 고친다. 프로젝트 세션이 권장안대로 정함)를 실었습니다. 목록 표와 그 아래의 글에도 적었습니다. 결정 82의 1과 5, 대체 관계의 이 두 질문을 정하지 않았다는 글에 새 결정을 가리키는 말을 붙였습니다.

### 묶음 전체

작업 문서의 상태 표: C-29 `완료`, C-30 `완료`.

보증의 약화는 없습니다.

## 0.2.20 (2026-11-30)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### 없음(프로젝트 세션이 넘긴 결정): PR #133(C-28)이 남긴 질문과 넘길 것을 권고안대로 정함(결정 82), 새 작업 C-29, C-30 (PR #135)

소유자가 2026-11-25에 권장안대로 정하도록 맡긴 대로(결정 47의 나) 프로젝트 세션이 2026-11-30에 권고안대로 정한 것을 결정 기록과 작업 문서에 넣었습니다. 병합된 PR #133(C-28)이 남긴 질문과 "프로젝트 세션에 넘길 것"이고, 프로젝트 세션이 넘긴 문서 작업입니다. 검사기, 예시, 원고(`guide-human.md`), `guide-ai.md`, `design.md`, 언어 안내서, 진단 레지스트리, 기대 출력, `goethe-playground/`는 바꾸지 않았습니다.

- **결정 82.** `docs/decisions.md`에 새 절과 결정 82를 두고 목록 표와 표 아래 글에 82번을 적었습니다.
  - PR #133의 남은 질문 2, 3, 5, 6, 7, 9, 10, 11, 12는 그 PR이 한 대로 둡니다.
  - 남은 질문 1(`CHANGELOG.md` 0.2.0 선별 표의 발견 10 행)은 새 작업 C-29로 둡니다. `tools/changes.py`가 `(준비 중)` 절에 선별 표가 없을 때 조각의 선별 표 절이 이미 나온 항목의 표를 가리키게 하고, 그 조각으로 발견 10 행에 "결정 76으로 결정 9를 부분 번복함(C-28)"을 덧붙입니다.
  - 남은 질문 8은 결정 81의 1의 문안 "약화가 되어 버렸다"를 "약화가 된다"로 고쳤습니다. 결정 81의 대체 관계에 결정 82가 고쳤다고 적었습니다.
  - 남은 질문 4(확정 전에 다음 단계로 가는지의 차례 규칙)는 소유자가 아직 정하지 않았다고 적었습니다.
  - 넘길 것 1의 결정 76과 어긋나는 글은 나눴습니다. 사람용 글(`guide-human.md` §2의 표, 언어 안내서의 해당 줄, `README.md`, `design.md`)은 C-22에, 출력이 바뀌는 `vocabulary-owner` 진단 문안과 `syntax.py`의 주석과 `guide-ai.md` §5의 두 줄은 새 작업 C-30에, playground의 둘(설계 문서의 해당 자리, `frames/newvocab/card.json`의 문구)은 다음 PG 작업에 둡니다. `card.json`의 화면 문구를 바꾸려면 소유자의 승인이 필요합니다.
  - PR #127의 남은 질문 6과 7은 프로젝트 세션이 2026-11-29에 권고안대로 받아들였다고 적었습니다. PR #131의 남은 질문 2~5는 소유자가 아직 정하지 않았다고만 적었습니다.
- **`docs/work/claude-code.md`.** 상태 표에 C-29와 C-30의 행을 더하고, §4에 두 작업의 절을 두었습니다. C-22의 절에는 결정 82의 2의 사람용 글을 할 일로 더했고, "PG-07을 연 것"의 "새 글과 승인"에는 결정 80을 적었습니다. §5.2의 물결 표, §5.3의 맡는 파일, §5.5의 단계 0도 맞췄습니다.
- **`docs/work/project-session.md`.** P-21 절의 결과에 선별 표의 길이 C-29로 간 것을 적고, §6.1의 단계 0에 C-29와 C-30을 넣었습니다.

### 묶음 전체

보증의 약화는 없습니다.

## 0.2.19 (2026-11-30)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### C-28: 결정 76에 따른 글의 고침과 결정 80, 81의 기록 (PR #133)

결정 76(결정 9의 부분 번복: 어휘와 검사 범위의 초안은 AI가 내고, 사람이 문장 단위로 확정해야 실린다)에 따라 고칠 글을 결정 79의 1의 목록대로 고쳤습니다. 결정 9 가운데 환경 가정은 사람이 확정한다는 부분은 그대로입니다.

- **`docs/guide-ai.md`.**
  - §2 표의 "어휘 파일, 범위 파일" 행: "고치지 않는다"를 "초안을 쓴다. 더하거나 바꾸거나 지울 문장마다 사람에게 확정을 요청하고(9절의 보고), 사람이 확정한 문장만 파일에 옮겨 적는다. 확정받지 않은 문장은 파일에 넣지 않는다."로 바꿨습니다.
  - §3 작업 순서의 1: 어휘나 범위에 그 기능에 필요한 것이 없으면(새 도메인이면 둘 다) 그 초안을 쓴다(2절)는 문장을 더했습니다.
  - §9 보고 형식: "어휘와 범위에 대한 제안"을 "어휘와 범위의 초안 (문장마다 확정을 요청함)"으로, 그 아래 줄을 "더하거나 바꿀 문장 그대로"로 바꿨습니다.
  - §10 "의미 diff": "어휘와 범위는 사람이 쓰므로"를 "사람이 문장마다 확정한 것이므로"로 바꿨습니다.
  - §8 생성 구간(진단표와 금지 목록)은 레지스트리를 고치고 `tools/diagnostics_table.py`로 다시 생성했습니다.
- **진단 레지스트리(`prototype/goethe_lang/registry.py`).** 금지되는 수리 `edit-human-files`의 문장을 "사람이 문장마다 확정하지 않은 글로 어휘 파일이나 범위 파일을 고치거나, `approved:` 줄을 승인으로 바꾼다(2절)."로 바꿨습니다(아이디는 그대로). §8 표에서 어휘와 범위를 고치지 않는다거나 제안으로 적는다고 하던 여섯 행을 고쳤습니다. `world-syntax` 따위의 행은 뜻을 "사람이 확정한 어휘나 범위 파일을 읽지 못한다."로, 할 일을 "확정받지 않은 글로 어휘와 범위 파일을 고치지 않는다. 오류가 가리키는 파일과 줄을 사람에게 알리고, 고칠 문장은 초안으로 내어 확정을 받는다(2절)."로 바꿨습니다. `unknown-name` 따위의 행은 할 일의 둘째 문장을 "필요한 정의가 어휘에 없으면 그 정의의 초안을 보고서에 적어 확정을 받는다(2절)."로 바꿨습니다. `sub-no-since`, `construct-place`의 행은 "어휘를 고치지 않고 사람에게 알린다"를 "확정받지 않은 글로 어휘를 고치지 않고 사람에게 알린다. 고칠 문장은 초안으로 내어 확정을 받는다(2절)."로, `unknown-stock` 따위의 행은 "범위 파일은 고치지 않는다"를 "확정받지 않은 글로 범위 파일을 고치지 않는다"로, 조용히 받던 입력의 `주의:` 행은 예시에 걸린 주의(고치지 않고 알림)와 어휘와 범위에 걸린 주의(알리고 고칠 문장은 초안으로 확정을 받음)를 나눠 적었습니다. 진단의 코드와 사람용 출력은 그대로입니다.
- **적합성 사례.** `--json` 출력이 금지되는 수리의 문장과 허용되는 수리를 싣는 사례의 기대 출력을 `--bless`로 맞췄습니다. 바뀐 줄은 위의 금지되는 수리의 문장과 여섯 행의 할 일뿐입니다.
- **`docs/guide-human.md`.** §1 "여러분이 하는 일"의 1과 2를 "어휘를 확정합니다", "범위를 확정합니다"(AI가 초안을 낸 것을 문장마다 읽고 받을지 정하고, 확정한 문장만 실림)로 바꿨습니다. §10의 머리를 "사람이 확정하거나 직접 쓰는 것"으로, "어휘."와 "범위."의 문단을 AI가 초안을 내고 사람이 문장마다 확정한다는 글로 바꿨습니다. 줄 수는 그대로여서 playground의 원고 행 고정은 움직이지 않습니다.
- **`docs/decisions.md`.** 새 절과 결정 80(PR #127, PG-07f가 승인을 청한 화면 문구. 서장 쪽의 이름 "서장"과, 나머지 넷을 지금 저장소의 글자 그대로), 결정 81(PR #129, PG-17과 PR #131, PG-07e가 남긴 질문을 프로젝트 세션이 권장안대로 정한 것)을 실었습니다. 목록 표와 그 아래의 글에도 적었습니다.

### 묶음 전체

작업 문서의 상태 표: C-28 `완료`.

**약화.** 보증이 약해지는 변경입니다.

- C-28: guide-ai.md와 진단 레지스트리의 금지되는 수리 `edit-human-files`를 결정 76대로 좁혔다. 전에는 AI가 어휘 파일과 범위 파일을 고치는 일 전부를 막았고, 이제는 사람이 문장마다 확정하지 않은 글로 고치는 것을 막는다(확정된 문장은 AI가 파일에 옮겨 적는다)

## 0.2.18 (2026-11-29)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### PG-07 (PG-07e): 쓰기 연습 셋, 연습 7~9 (PR #131)

- `docs/guide-human.md`의 11절 끝(연습 6 뒤)에 연습 7~9의 본문을 증보했습니다(결정 72의 4, 결정 78의 1). 소유자가 2026-11-29에 승인한 글 그대로이고, 코드 블록이 셋 늘어 14개입니다. 1~336행(5장의 72~91행, 10절과 11절의 앞 블록 283행, 315행)은 그대로입니다. 연습 8의 질문 블록은 검사기의 출력 발췌이고 `$ ` 줄이 없어 `<!-- goethe-output -->` 표지를 달지 않았습니다. 그 대조는 goethe-playground의 원고 인용 대조가 합니다.

### 묶음 전체

보증의 약화는 없습니다.

## 0.2.17 (2026-11-29)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### P-20: 5단계 새 글 (다)와 PG-07d 화면 문구의 승인(결정 78), 결정 76에 따른 글과 흔들리는 시험을 작업으로 둠(결정 79) (PR #126)

소유자가 2026-11-29에 프로젝트 세션에서 직접 정한 P-20의 5단계 승인과 그 밖의 결정을 결정 기록과 작업 문서에 넣었습니다. 프로젝트 세션이 넘긴 P 작업의 결과이며, 검사기, 예시, 원고(`guide-human.md`), `guide-ai.md`, `design.md`, 기대 출력, `goethe-playground/`는 바꾸지 않았습니다.

- **결정 78 (P-20의 새 글과 PG-07d).** PG-07e가 기다리던 새 글 (다)(본문 3개, 힌트 18개, 정답 대조 문항 3개, 모범 답안 3개)를 프로젝트 세션의 초안대로 승인한 것과 함께 정한 것(연습 8은 레슨 12의 질문 1이 아니라 질문 6 / 8을 씀, 연습 7의 시작 상태, 의뢰서를 가리키는 자리, 연습 9의 자리와 합격, 문항의 자리)을 적었습니다. 문장은 PG-07e의 PR이 싣습니다. 병합된 PR #123의 남은 질문 1이 청한 화면 문구 둘(`legend`의 "어느 쪽이 의도입니까?", 답 뒤의 첫 문장 전체를 의뢰서 3번으로 가는 고리로 한 것)을 지금 저장소의 글자 그대로 승인한 것도 같은 결정에 적었습니다. 둘 다 프로젝트 세션의 권고안을 고른 것입니다.
- **결정 79 (그 밖의 일).** 결정 76에 따라 고칠 글(PR #122의 "프로젝트 세션에 넘길 것" 1과 2)을 목록 전부 한 PR로 고치는 일을 새 작업 C-28로, 전체 검사에서 흔들리는 `QuestionWatchTest.test_idle_limit_leaves_room_on_both_sides`를 시간 측정에 기대지 않게 고치는 일을 새 작업 PG-17로 두었습니다. C-28은 프로젝트 세션의 권고안(사람용 글만 먼저 고치고 `guide-ai.md`의 금지 문장과 `edit-human-files`는 뒤로 미룸)과 다른 쪽을, PG-17은 권고안을 고른 것입니다. 남은 차례(PG-07f, PG-17, PG-07e, C-28, PG-07g)는 프로젝트 세션이 정했고 소유자가 바꿀 수 있습니다.

### 묶음 전체

보증의 약화는 없습니다.

## 0.2.16 (2026-11-29)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### P-21: 결정 9의 부분 번복(결정 76)과 5단계 새 글 (나)·(라), PG-16b 표지 문구의 승인(결정 77) (PR #122)

소유자가 2026-11-29에 프로젝트 세션에서 직접 정한 P-21과 P-20의 결과를 결정 기록과 작업 문서에 넣었습니다. 프로젝트 세션이 넘긴 P 작업의 결과이며, 검사기, 예시, 원고(`guide-human.md`), `guide-ai.md`, `design.md`, 기대 출력, `goethe-playground/`는 바꾸지 않았습니다.

- **결정 76 (P-21).** 결정 9의 "어휘와 검사 범위는 사람이 쓴다"를 부분 번복했습니다. 어휘와 범위의 초안은 AI가 내고, 사람이 문장 단위로 확정해야 어휘와 범위에 실립니다. P-06에서 환불 어휘를 이렇게 했고(결정 64), playground 설계 13절 8번의 기본값과 방향이 같습니다. 13절 5번은 기본값 (나) 그대로이므로 연습 7~9는 남습니다. 13절 8번은 따로 정하지 않았습니다. 버린 것은 보고서 권고 3 그대로의 전면 번복과 유지이고, 잃는 것은 "사람이 직접 쓴 글"이라는 신뢰 기반의 단순함입니다. 근거는 평가 보고서 v0.1.0의 발견 10과 결정 4입니다. 결정 9의 상태를 `채택(일부 대체됨)`으로 고치고 대체 관계를 서로 달았습니다.
- **결정 77 (P-20의 새 글과 PG-16b).** 5단계의 새 글 (나)(PG-07d, 7장의 문답 도판)와 (라)(PG-07f, 서장 도판 "한 바퀴"와 12장 끝의 다리)를 프로젝트 세션의 초안대로 승인한 것과 함께 정한 것을 적었습니다. (나)의 문장은 PG-07d의 PR이 싣고, (라)의 글은 PG-07f가 읽을 수 있게 결정 기록에 글자 그대로 실었습니다. 병합된 PR #120의 남은 질문 1이 청한 표지의 새 문구(링크 글자 "Goethe 언어 안내서", `imposition.json`의 `about` 한 문단, "가제본의 다른 쪽"의 맨 앞)를 지금 저장소의 글자 그대로 승인한 것도 같은 결정에 적었습니다.
- **0.2.0 선별 표의 발견 10 행.** P-21의 완료 조건은 이 행이 결정 76을 가리키는 것이지만, 작업 PR은 `CHANGELOG.md`를 고치지 않고 조각의 `## 선별 표:` 절은 `(준비 중)` 절의 선별 표만 가리키므로 고치지 않았습니다. 프로젝트 세션에 넘겼습니다.

### 묶음 전체

작업 문서의 상태 표: P-21 `완료`.

보증의 약화는 없습니다.

## 0.2.15 (2026-11-29)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### 없음(프로젝트 세션이 넘긴 소유자 결정): PG-07a~c의 화면 문구 승인과 풀이 1-Q1의 한 문장(결정 75) (PR #117)

소유자가 2026-11-29에 프로젝트 세션에서 직접 정한 것을 결정 기록과 작업 문서에 넣었습니다. 프로젝트 세션이 넘긴 번호 없는 문서 작업이며, 검사기, 예시, 원고, `design.md`, 기대 출력은 바꾸지 않았습니다.

- **결정 기록.** `docs/decisions.md`에 "2026-11-29에 소유자가 프로젝트 세션에서 정한 것"을 두고 결정 75를 더했습니다. 1은 병합된 PR #108(PG-07a)의 남은 질문 1, #113(PG-07b)의 남은 질문 3, #115(PG-07c)의 남은 질문 1이 승인을 청한 화면의 새 문구를 지금 저장소의 글자 그대로 승인한 것이고(합격의 문단에는 문장을 더 두지 않음), 세 PR의 본문과 저장소를 대어 승인된 문구를 빠짐없이 적었습니다. 2는 #113의 남은 질문 4를 바꾸는 쪽으로 정한 것(풀이 1-Q1의 "쓰임 보기" 문장)입니다. 목록 표와 목록 아래의 글에도 75번을 적었습니다.
- **`docs/work/claude-code.md`.** §4 "PG-07을 연 것"의 "새 글과 승인"에 결정 75의 두 가지를 적었습니다.

### 묶음 전체

보증의 약화는 없습니다.

## 0.2.14 (2026-11-29)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### PG-16 (PG-16a): Goethe 언어 안내서의 원고와 그 시험 (PR #111)

처음 보는 사람이 첫 장부터 읽어 Goethe 코어를 쓰고 읽게 되는 언어 안내서의 원고를 새로 썼다. 사람이 읽는 글이라 존댓말이고, 장마다 산문으로 개념을 설명한 뒤 예를 보이고 정확한 규칙을 적는다.

- `docs/language/`: 차례(`README.md`), 머리말, 1~14장(시작하기, 어휘, 범위, 기능 파일의 구조, 생애 주기 표, 조건식, 불변식, 기한과 타이머, 가정, 위임과 관할 밖과 policy, 예시와 판별 질문, 증거와 장부, 진술을 고칠 때, 흔한 실수와 오류 메시지 읽는 법), 부록 다섯(문법 요약, 예약된 낱말, 명령과 선택과 종료 코드, 지금 없는 것과 검사기가 보지 않는 것, 해 볼 것의 답).
- 관통하는 예는 동네 나눔 창고의 꾸러미 신청(`Pantry` 어휘, `ShareBasket` 기능)이다. 장마다 그 장까지 지은 어휘, 범위, 기능 파일과 12장의 구현과 운영 기록이 `docs/language/examples/ch01/`~`ch13/`에 있다. `prototype/`의 예시 파일은 고치지 않았다.
- 새 시험 `tests/language_guide.py`(`python3 -m tests.language_guide`): 원고의 상자 202개마다 `docs/language/examples/manifest.json`의 항목이 짝을 이루고, 완결된 파일은 예시 파일과 글자까지 같은지, 토막은 예시 파일에 넣어 `check`를 돌린 결과가 상자 뒤의 `검사:` 문단(종료 코드와 인용한 메시지)과 같은지, 셸 세션은 명령의 출력과 종료 코드가 원고와 같은지 본다. 예시 폴더마다의 `check`, 부록 나·다가 검사기의 목록(절 이름, 증거의 낱말, 명령과 선택)을 싣는지, 채택되지 않은 문법 제안의 구문이 읽지 못한다는 예로만 나오는지, goethe-playground의 조판기(`press/markdown.py`)가 장마다 읽는지도 본다. 그 시험의 시험은 `tests/test_language_guide.py`다.
- 저장소 최상위의 `scripts/check.py`에 빠른 검사 `lang-guide`를 더했다. `CONVENTIONS.md`의 빠른 검사 목록과 `README.md`의 모듈 구성, `tests/README.md`에 한 줄씩 적었다.
- 문법 치트북(`docs/cheatsheet.md`)은 고치지 않았고 안내서가 빠른 참조로 가리킨다. `guide-human.md`와 `guide-ai.md`의 내용은 되풀이하지 않고 가리킨다.

### 묶음 전체

보증의 약화는 없습니다.

## 0.2.13 (2026-11-28)

변경 조각 2개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### 없음(프로젝트 세션이 넘긴 소유자 결정의 기록): 묶음 PR의 병합 커밋에 태그를 다는 일을 Claude Code 세션에 맡김(결정 73) (PR #110)

소유자가 2026-11-28에 프로젝트 세션에서 정한 것을 결정 기록과 두 작업 문서, 최상위 `CLAUDE.md`와 `CONVENTIONS.md`에 넣었습니다. 프로젝트 세션이 넘긴 번호 없는 문서 작업이며, 검사기, 예시, 안내서, `design.md`, 기대 출력은 바꾸지 않았습니다.

- **결정 기록.** `docs/decisions.md`에 "2026-11-28에 소유자가 프로젝트 세션에서 정한 것"을 두고 결정 73을 더했습니다. 버전 묶음 PR이 병합되면 그 병합 커밋에 모듈마다 태그 `<모듈>/v<버전>`을 다는 일을 앞으로 계속 Claude Code 세션에 맡기고, 태그의 꼴은 선례와 같은 가벼운 태그이며, 병합의 승인 규칙(소유자, 또는 결정 47의 세 조건을 확인한 프로젝트 세션)은 바뀌지 않는다는 것입니다. 목록 표와 목록 아래의 글에도 73번을 적었습니다.
- **태그를 소유자의 몫이라고 적은 문장.** 최상위 `CLAUDE.md`의 첫 항목("병합과 태그는 사람이 한다"), `CONVENTIONS.md`의 "한 주기" 표 6행(묶음 PR을 사람이 병합하고 태그를 단다), "브랜치와 병합"(태그도 사람이 맡겼을 때만 단다, 결정 47 항목의 "태그는 위임하지 않았습니다")과 "변경 조각과 버전 묶음"의 "누가, 언제", `docs/work/claude-code.md`의 §0.3의 7과 §5.6의 5, `docs/work/project-session.md`의 B-1("병합되면 태그를 소유자에게 알린다")을 결정 73에 맞게 고쳤습니다. 결정 47 항목의 문장은 "태그는 이때 위임하지 않았습니다"로 두고 2026-11-28의 위임을 따로 적었습니다. 결정 73의 절 머리에는 이 기록을 넣는 때 원격 저장소의 태그가 `goethe-playground/v0.1.7` 하나뿐이고 소유자가 선례로 든 `goethe-lang/v0.2.10`과 `goethe-playground/v0.1.23`은 없다는 것을, 기록을 넣은 세션이 확인한 사실로 적었습니다.

### 없음(프로젝트 세션이 분배한 문서 작업): 언어 안내서(PG-16)의 등록: 소유자의 말과 새 작업, 치트북은 빠른 참조로(결정 74) (PR #112)

소유자가 2026-11-28에 문법 치트북(PG-13, `docs/cheatsheet.md`)을 읽고 프로젝트 세션에서 한 말과, 프로젝트 세션이 그 말을 받아 정한 것을 결정 기록과 두 작업 문서에 넣었습니다. 프로젝트 세션이 분배한 번호 없는 문서 작업이며, 검사기, 예시, 안내서, 치트북, `design.md`, 기대 출력은 바꾸지 않았습니다.

- **결정 기록.** `docs/decisions.md`에 "2026-11-28에 소유자의 말을 받아 프로젝트 세션이 정한 것"을 두고 결정 74를 더했습니다. 소유자의 말("가이드북 내용을 보니 부족한 것이 많아. 제대로 프로그래밍 언어 안내서 느낌으로 작성해줘")을 그대로 적고, 프로젝트 세션이 정한 다섯(새 작업 PG-16 "Goethe 언어 안내서"의 글, 단위 둘 PG-16a와 PG-16b, 소유자의 승인 뒤에만 병합, 치트북은 빠른 참조로 남김, 차례)을 권고이고 소유자가 바꿀 수 있다고 적었습니다. 결정 66과의 관계는 대체 관계 칸에 적었습니다. 66을 대체하지 않고, 66이 정한 PG-13과 차례를 그대로 둔 채 읽고 배우는 글을 더하며 작업실 본판 앞에 PG-16b를 둡니다. 목록 표와 목록 아래의 글에도 74번을 적었습니다.
- **`docs/work/claude-code.md`.** 상태 표에 PG-16의 행(상태 `대기`, 선행 없음)을 더하고 PG-08의 선행에 PG-16을 더했습니다. §4에 PG-16 절(정한 것, 진행, 권고와 정한 것의 경계, P-20, 읽을 것, 할 일, 완료 조건, 공수, 선행, 상태 칸, 맡는 파일, 메모. 정한 것 밖은 권고)을 쓰고, PG-13 절에 치트북의 꼴은 프로젝트 세션의 권고였고 소유자가 읽고 배우는 글로는 모자란다고 판단했다는 덧붙임을 달았습니다. §4의 PG-05~PG-10 표, §5.2 물결 표, §5.3 맡는 파일 표, §5.5 단계 표, 머리말도 맞췄습니다.
- **`docs/work/project-session.md`.** 6.1절의 playground 표에 "언어 안내서" 행을 더하고, "3~6, 증보" 행에 6단계 앞에 PG-16b를 둔다는 것을 적었습니다.

### 묶음 전체

보증의 약화는 없습니다.

## 0.2.12 (2026-11-28)

변경 조각 2개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### 없음(P-20의 권고안): P-20에 5단계(PG-07)를 열 때의 권고안을 적음 (PR #105)

P-20(playground 단계 열기)을 준비하는 문서 작업입니다. 4단계(PG-06)가 PG-06e(PR #103)의 병합으로 끝났으므로, `goethe-playground/docs/design.md` 10절의 "5단계. 살아 있는 도판과 연습 1~9"를 여는 권고안을 `docs/work/project-session.md`의 P-20 절에 "다음: 5단계(PG-07)를 열 때의 권고안 (2026-11-28)"으로 적었습니다. 4단계 때의 권고안과 같은 꼴입니다. 권고안일 뿐 채택이 아니고, 소유자가 정합니다. `docs/decisions.md`, `docs/work/claude-code.md`(PG-07 절과 §5.3), 상태 표, 설계 문서, 코드, `site/`는 바꾸지 않았습니다.

- **범위.** 10절 5단계의 산출물과 완료 판정 조건 1~8 그대로이고 줄이지 않습니다. 10절의 산출물 목록에 없지만 5단계에 걸린 둘(도판 4-1, 원고의 CLI 전용 문장에 붙이는 조판자 주)을 넣기를 권했습니다.
- **단위.** PG-07a~g의 일곱입니다(자리 넷과 원문 입력, 채점기와 빌드의 증명과 연습 1~6, 6장의 감사 열과 별지와 연습 5의 전환 도판, 7장의 문답 도판, 쓰기 연습 7~9, 서장 도판과 다리와 진행 표시와 독해 기록, 세 브라우저와 휴대 기기). 단위마다 맡는 파일, 선행, 닫는 조건, 공수를 적었습니다. 공수는 10절 5단계의 내역(19일)을 나눈 것입니다. playground의 PR은 한 번에 하나입니다.
- **사람의 일.** 새로 쓰는 글 넷(연습 1~6의 힌트와 정답 대조 문항, 7장 문답 도판의 문항 데이터, 연습 7~9의 본문과 힌트, 서장 도판의 글과 12장 끝의 다리)과 그 승인을 기다리는 단위, 소유자가 하는 조건 7의 관찰, 조건 6과 8 가운데 클라우드 세션이 할 수 없는 것과 소유자가 돌릴 명령을 적었습니다.
- **다시 판단하는 지점과 P-17의 점검.** 10절에 5단계 앞의 지점은 없고, 가까운 것(P-21과 연습 7~9, "5단계 뒤", 문법 제안의 채택, v1의 끊는 자리)을 적었습니다. P-17의 점검에서는 Claude Code 쪽에서 밀리는 관문 작업은 없지만, 5단계의 소유자 일이 단계 0의 소유자 일과 시간을 나눈다는 것과 §6.4의 첫 신호에 가까운 것을 알렸습니다.
- **남은 물음.** 여섯입니다. 가장 큰 것은 연습 7~9의 본문을 원고에 넣는 길입니다. 원고에 코드 블록이 늘면 조판 지시서가 같은 커밋에 있어야 빌드가 서므로 C 작업과 PG 작업 어느 한쪽만으로는 넣을 수 없습니다.

### P-20: P-20의 결과(5단계): playground 5단계를 설계 문서의 범위 그대로 열고 PG-07을 단위 일곱으로 나눔 (PR #106)

프로젝트 세션이 넘긴 P-20(playground 단계 열기)의 결과 가운데 5단계를 여는 한 번(2026-11-28)을 결정 기록과 두 작업 문서에 넣었습니다. 소유자가 2026-11-25에 권장안대로 정하도록 프로젝트 세션에 맡겼고(결정 47의 나) 프로젝트 세션이 2026-11-28에 `docs/work/project-session.md`의 P-20 절에 있던 권고안 "다음: 5단계(PG-07)를 열 때의 권고안 (2026-11-28)"(PR #105, 병합 커밋 `b57179f`)을 채택했습니다. 권고안은 Claude Code 세션이 쓴 것이고 소유자가 확인하지 않았습니다. 넘겨받은 P 작업의 결과를 넣는 문서 작업이며(`docs/work/claude-code.md` §2의 12), 설계 문서, 코드, `goethe-playground/`의 파일, `site/`는 바꾸지 않았습니다. P-20은 단계마다 한 번이라 진행으로 남고, PG-07의 상태는 대기 그대로입니다. PG-07a는 이 변경에서 시작하지 않았습니다.

- **결정 기록.** `docs/decisions.md`에 "2026-11-28에 소유자가 P-20에서 맡긴 것"을 두고 결정 72를 더했습니다. 정한 것은 여덟입니다. 범위는 설계 문서 10절 5단계의 산출물과 완료 판정 조건 1~8 그대로입니다. 단위는 권고안의 PG-07a~g 일곱이고 맡는 파일, 선행, 닫는 조건, 공수는 권고안 그대로이며, 한 번에 하나씩 a, b, c, 그다음 d, f, e 가운데 선행과 글의 승인이 갖춰진 것부터, g는 맨 끝에 엽니다. 새 글 넷((가)~(라))은 프로젝트 세션이 초안을 쓰고 소유자가 문장을 승인하며, 그 글을 기다리는 단위(b, d, e, f)는 승인 전에 열지 않고, Claude Code 세션은 승인된 글을 글자 그대로 넣고 승인본의 해시를 시험에 묶습니다. 권고안의 남은 물음 1~4는 권고대로입니다. 연습 7~9의 승인된 본문은 PG-07e와 같은 PR에서 원고 `docs/guide-human.md`의 10절과 11절에 증보하고, PG-07e는 소유자가 P-21을 정하거나 설계 13절 5번의 기본값 (나)를 그대로 둔다고 확인한 뒤에만 열며, 도판 4-1과 원고의 CLI 전용 문장 두 곳의 조판자 주는 PG-07b가 맡고, 조건 6의 두 가지만 세 브라우저 모두의 통과를 요구합니다. PG-07의 완료는 PG-07a~g의 병합, 조건 7의 기록, 소유자가 확인한 조건 6과 8의 결과입니다. "누가" 칸에는 위임과 권고라는 것과 소유자가 확인하지 않았다는 것을 적었습니다. 목록 표와 그 아래 문단에도 72번을 적었습니다.
- **정하지 않은 것.** 남은 물음 5(5단계의 소유자 일과 단계 0의 소유자 일의 앞뒤)와 6(3단계 조건 8의 관찰의 때)은 소유자가 직접 하는 일의 차례여서 프로젝트 세션이 정하지 않았고, 권고로만 남기고 소유자가 정한다고 적었습니다. P-21 자체와 그 확인도 소유자에게 남아 있습니다. P-17의 점검이 알린 `docs/work/project-session.md` §6.4의 첫 조기 경보 신호는 판정하지 않았고 소유자에게 알리기만 합니다.
- **`docs/work/claude-code.md`.**
  - §4의 "PG-05~PG-10" 절에 "PG-07을 연 것"을 더했습니다. 범위, 단위 일곱의 표(맡는 파일, 선행, 닫는 조건, 공수), 새 글과 승인, 원고 교정, 조건 7의 관찰, 조건 6과 8(클라우드 세션이 할 수 있는 것과 없는 것, 소유자가 돌릴 명령과 손으로 할 것), PG-07의 완료, 정하지 않은 것, 다시 판단하는 지점, P-17의 점검입니다. 단위의 표는 권고안의 글을 옮기고, 남은 물음의 결정으로 더한 곳(PG-07b의 조판자 주, PG-07e의 원고 증보와 그에 맞춘 시험, PG-07e의 P-21 선행)에는 결정 72의 번호를 적었습니다. 화면의 짧은 안내 문구의 승인을 청하는 줄은 권고안의 것이고 프로젝트 세션이 넘긴 정한 것에 따로 적히지 않았다고 적었습니다.
  - 같은 절의 표에서 PG-07 행의 여는 조건에 PG-06이 끝난 것과 5단계가 열린 것을 적었습니다.
  - §5.3의 맡는 파일 표에 PG-07a~g의 행을 두고, 옛 "PG-07~PG-10" 행을 "PG-08~PG-10"으로 줄였습니다. PG-07e의 행에는 `docs/guide-human.md`의 10절과 11절의 증보를 적고, 그 파일의 나머지는 C-22가 맡는다고 적었습니다.
  - §5.2의 "playground 3단계부터" 행의 메모에 5단계가 열렸다는 것과 그때의 P-17 점검을 적었습니다.
  - §3 상태 표의 상태 칸은 고치지 않았습니다.
- **`docs/work/project-session.md`.** P-20 절의 권고안 문단을 "결과 (5단계, 2026-11-28)"로 바꿔 4단계의 결과와 같은 꼴로 범위와 할 일 1~4마다 정한 것을 적고, 정하지 않은 것(남은 물음 5와 6, §6.4 신호의 판정)을 따로 적었습니다. 권고안의 자세한 것은 `claude-code.md`의 "PG-07을 연 것"에 옮겼습니다. §6.1의 playground 단계 표에서 "3~6, 증보" 행을 4단계가 끝나고 5단계가 열린 것에 맞췄습니다.

### 묶음 전체

작업 문서의 상태 표: P-20 `진행`.

보증의 약화는 없습니다.

## 0.2.11 (2026-11-28)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### 없음(프로젝트 세션이 낸 문법 제안의 평가): 문법 제안 넷(within의 시간 단위, next 칸의 same, handled by … as, either … or)의 비판적 평가 (PR #102)

새 평가 보고서 `docs/reviews/2026-11-28-proposals-grammar-2-5.md`를 더했다. 프로젝트 세션이 2026-11-28에 내고 소유자가 평가에 넘긴 문법 제안 넷(제안 2~5)을 결정 36(`docs/decisions.md`)과 `docs/work/project-session.md` §2.4의 절차대로, 제안을 낸 세션과 다른 새 세션이 반대 근거부터 찾아 평가한 것이다. 대상은 goethe-lang 0.2.10, goethe-playground 0.1.23, `main`의 커밋 `69bed8f`(쌓인 조각 없음)이다. 검사기, 진술, 어휘, 안내서, 시험 자료는 고치지 않았고 발견도 고치지 않았다. 판정은 권고이고, 채택은 이 보고서의 병합 뒤 72시간이 지나 소유자가 정한다(결정 43).

- 제안마다 저장소 사본의 검사기에 그 구문을 받는 최소한의 수정을 넣고 예시(`place_order.goethe`, `refund_order.goethe`, `lend_book.goethe`, `commerce.goethe`, `library.goethe`)를 다시 써, 바뀐 줄과 표의 행을 세고 `check`, `test`, `questions`, `diff`, `monitor`, 빠른 검사, 단위 시험, playground 빌드의 시험을 돌렸다.
- 제안 2(`within`의 단위): 받기만 하면 기대 출력이 하나도 바뀌지 않는다. 표준형을 오류로 강제하면 `.goethe` 17개, 적합성 사례 12개, playground 빌드가 깨지고 `refund_order.goethe`의 `within 60 seconds`가 `within 1 minutes`가 되어야 한다. `diff`가 기한을 글로 견주어 단위만 바꿔도 재승인을 요구한다. 단위로 다시 쓴 `lend_book.goethe`에서 L1과 A3을 함께 지키려면 기한 사건이 정확히 14일째에 와야 한다는 것이 보였고, 1초 늦은 기한 사건은 글로 읽으면 A3을 지키는데 `monitor`는 L1 위반으로 잡았다(바꾸지 않은 검사기에서도 같다. 진술의 발견이고 고치지 않았다). 권고는 받되 표준형은 포매터에 맡기는 것이다.
- 제안 3(`same`): `lend_book.goethe`의 표가 35행에서 26행, 파일이 99줄에서 90줄이 되지만, 변이 연산자가 행 단위여서 `questions`의 변이가 187개에서 126개, 판별 질문이 29개에서 18개로 줄었고, 남은 합친 질문은 인스턴스 하나만 보인다. 읽는 사람의 위험(`docs/research.md`의 Leveson 쪽 읽기 실험, 설계의 규칙 6)과, C-11의 표기 비교에 합침과 펼침을 변형으로 넣어 재는 길(완료 조건의 "같은 문장 번호"를 "같은 칸"으로, 연산자를 칸 단위로, P-07이 변형을 정함)을 적었다. 권고는 연산자를 칸 단위로 바꾸고 재 본 뒤 정하는 것이다.
- 제안 4(`handled by … as`): 소유자가 2026-11-24에 보류한 파일 사이의 참조 해석을 다시 연다. `received`에 있는지만 보면 환불이 받는 아무 사건이나 통과하고, 찾지 못하면 오류로 두자 주문 접수를 다른 폴더에서 돌리는 곳(적합성 사례 20개, 회귀 테스트 3개, 단위 시험 28개, 안내서의 예 하나, playground의 주문 틀)이 모두 깨졌다. 권고는 그 보류한 결정과 함께, 짝을 어휘에 적는 대안과 견주어 다시 꺼내는 것이다.
- 제안 5(`either … or`): 저장소의 `.goethe`에 `not (not A and not B)` 꼴은 없고, `has_room`은 `not A and not B`다. `when` 칸의 금지는 정의를 거쳐 새어 나간다(`lend_book`의 12·13행). 권고는 여러 갈래 `when` 칸의 결정과 함께 정하도록 미루는 것이다.
- 보고서의 부록에 다음 평가 주기의 선별 후보로 제안 1(치트북 11절의 조용히 받는 글 넷을 오류로 올림, 평가 보고서 v0.1.0의 발견 13의 남은 부분)을 적었다. 고치지 않았다.

### 묶음 전체

작업 문서의 상태 표: PG-06 `완료`.

보증의 약화는 없습니다.

## 0.2.10 (2026-11-27)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### P-06: 환불 진술이 남긴 넷(전액 환불의 자리, 금액 없음, 취소와 경보의 선언, 깨진 가정의 경보) (PR #78)

환불의 진술(PR #73)이 남긴 질문 넷을 소유자가 2026-11-26에 프로젝트 세션에서 직접 정했고(`docs/decisions.md`의 결정 68~71), 그 답을 넣었다. 어휘의 기존 줄과 `approved:` 줄, 범위 파일, 예시는 고치지 않았다.

- **전액 환불의 자리(결정 68).** `prototype/refund_order.goethe`의 O2에서 "place not decided"를 `reconciliation with PaymentGateway`(결제사와의 대사)로 바꿨다.
- **금액 없음(결정 69).** 어휘에 금액 필드를 더하지 않는다. 결정 기록에만 남겼다.
- **취소와 경보의 선언(결정 70).** `prototype/commerce.goethe`의 끝에 `event Cancel(order)`, `event RefundCancelRequested(refund)`, `event Alert(refund)`를 더하고, 주문 접수 8행(`handled by RefundOrder`)의 `Cancel`과 `RefundCancelRequested`의 짝을 주석으로 적었다. 환불의 진술은 이제 `Cancel` 대신 `RefundCancelRequested`를 받는다(1, 5, 6, 10행과 `received`). 구현 `refund_service.py`의 `_on_Cancel`은 `_on_RefundCancelRequested`가 되었다. 요청문 `refund_order.request.md`의 머리에 낱말의 대응을 적은 줄 하나를 더했다. RQ 문장은 고치지 않았다.
- **깨진 가정의 경보(결정 71).** 어휘에 `event AssumptionAlert(subject)`를 더했다. 환불과 주문 접수의 A1, A2, T1의 `if broken`이 `Alert` 대신 `AssumptionAlert`를 낸다. 주문 접수는 `emitted`의 `Alert`가 `AssumptionAlert`로 바뀌었고(다른 행이 `Alert`를 내지 않으므로), 환불은 `emitted`에 `AssumptionAlert`를 더했다(실패한 환불의 `Alert`는 4행에 남음). 주문 접수의 변형 `place_order_v2.goethe`, `place_order_missing_row.goethe`도 같게 고쳐 시연의 diff가 원래의 차이만 보이게 했다.
  - 승인된 진술 `place_order.goethe`(`approved: human, 3 questions`)를 고쳤다. 소유자가 알고 정했다. `approved:` 줄은 다시 승인하지 않고 그대로 두었다. 승인 기록 `place_order.approval`이 없어 `audit`는 이 변경을 승인 뒤의 변경으로 잡지 못하고, 지금처럼 "묶여 있지 않습니다"라는 주의만 낸다. 진술 해시가 `29369ad268b9`에서 `f34052ace40b`로, 승인 해시가 `4ce859402e1b`에서 `cb39515861ed`로 바뀌어 이전의 증거는 무효다.
  - 구현 `order_service.py`, 결함 구현 `order_service_buggy.py`, `refund_service.py`, `refund_service_buggy.py`, `refund_service_buggy_answers.py`가 깨진 가정에 `AssumptionAlert`를 낸다. 합성 운영 로그 `log_late.jsonl`의 t=55의 경보도 `AssumptionAlert`가 되었다.
- **시험.** `tests/test_p06_refund_events.py`를 더했다(어휘의 선언, 두 진술의 낱말, 승인 줄이 그대로인지, 구현의 낱말, 환불 구현의 `test --impl`). `prototype/test_goethe.py`의 diff 시험 둘, `tests/test_fix_assume.py`, `tests/test_c20_model.py`의 변이 하나, 이전 평가의 실험 `tests/c20_compare_experiments.py`와 `tests/c20_evidence_experiments.py`가 진술에서 찾아 바꾸는 글을 `AssumptionAlert`로 고쳤다. `place_order`를 본뜬 시험 자료 38개(`tests/fixtures/`의 기능 파일 26개, 어휘 사본 7개, 승인 기록 둘, 손으로 쓴 장부 둘, 운영 로그 하나)를 같은 규칙으로 맞추고 승인 기록과 장부의 해시를 새 진술과 구현의 것으로 바꿔, 사례가 원래 보려던 차이만 보이게 했다. 사본이 아닌 자립한 시험 자료(옛 `Alert`를 쓰지만 원본과 견주지 않는 것)는 고치지 않았다.
- **바뀐 기대 출력.** 적합성 사례 31개와 `demo_output.txt`. 진술, 승인, 구현의 해시와, 깨진 가정이 내는 사건의 이름(`Alert`에서 `AssumptionAlert`)만 바뀌었다.
- **안내서.** `guide-ai.md` §7의 구현 계약(깨진 가정에 돌려줄 사건), `guide-human.md`의 감사 보고 한 줄(구현 해시)과 연습 답 3(4행의 설명).

### 묶음 전체

보증의 약화는 없습니다.

## 0.2.9 (2026-11-27)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### C-22: playground README의 책과 selftest 절을 PG-06b~d에 맞추고, L5와 4단계 조건 4의 교정 뒤 확인을 끝난 것으로 적음 (PR #99)

프로젝트 세션이 R-1에서 C-22에 분배한 셋 가운데 하나(PR #91의 남은 질문 1)를 두 작업 문서에 넣었습니다. 프로젝트 세션이 2026-11-27에 권고안대로 정했습니다(소유자가 2026-11-25에 권장안대로 정하도록 프로젝트 세션에 맡겼다, `docs/decisions.md`의 결정 47의 나. 소유자가 확인하지 않았다). 문서만 고쳤고 검사기, 예시, 원고, 기대 출력, `decisions.md`, 상태 표는 바꾸지 않았습니다.

- **`docs/work/claude-code.md`.** §4 "PG-06을 연 것"의 "사람의 일"에, C-22에 넘긴 원고 교정 L5는 C-22가 PR #45(`48f267e`)에서 끝냈고 4단계 조건 4의 "교정 뒤 0건"은 PG-06a(PR #91)에서 닫혔다고 적었습니다. "PG-06의 완료(권고)"에서 L5 병합 뒤의 확인을 빼고 PG-06a~e의 병합으로 줄였습니다. 두 줄에 누가 정했는지를 적었습니다.
- **`docs/work/project-session.md`.** P-20 절의 "결과 (4단계, 2026-11-26)"에서 할 일 2(사람의 일)를 같은 내용으로 고쳤습니다.

### 묶음 전체

보증의 약화는 없습니다.

## 0.2.8 (2026-11-27)

변경 조각 1개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### P-20: P-20의 결과(4단계): playground 4단계를 설계 문서의 범위 그대로 열고 PG-06을 단위 다섯으로 나눔 (PR #90)

프로젝트 세션이 넘긴 P-20(playground 단계 열기)의 결과 가운데 4단계를 여는 한 번(2026-11-26)을 결정 기록과 두 작업 문서에 넣었습니다. 소유자가 2026-11-25에 권장안대로 정하도록 프로젝트 세션에 맡겼고(결정 47의 나) 프로젝트 세션이 2026-11-26에 `docs/work/project-session.md`의 P-20 절에 있던 권고안 "다음: 4단계(PG-06)를 열 때의 권고안 (2026-11-26)"을 그대로 채택했습니다. 권고안은 Claude Code 세션이 쓴 것이고 소유자가 확인하지 않았습니다. 넘겨받은 P 작업의 결과를 넣는 문서 작업이며(`docs/work/claude-code.md` §2의 12), 코드, `goethe-playground/`의 파일, `site/`는 바꾸지 않았습니다. P-20은 단계마다 한 번이라 진행으로 남고, PG-06의 상태는 대기 그대로입니다. PG-06a는 이 변경에서 시작하지 않았습니다.

- **결정 기록.** `docs/decisions.md`에 "2026-11-26에 프로젝트 세션이 P-20에서 정한 것"을 두고 결정 67을 더했습니다. 정한 것은 다섯입니다. 4단계의 범위는 설계 문서 10절의 산출물과 완료 판정 조건 1~7 그대로입니다. PG-06을 PG-06a(원고 전체와 조판 지시서, 조건 1, 2와 조건 4의 교정 전 보고), PG-06b(여덟 종류 결과의 자리, 조건 3), PG-06c(기능 파일 전체의 조판), PG-06d(판면과 접근성, 조건 5, 6), PG-06e(새 글, 조건 7)로 나누고, a, b, c, d를 차례로 한 번에 하나씩 열며 e는 c 뒤에 엽니다. 새 글(읽는 법, 의뢰서)은 프로젝트 세션이 초안을 쓰고 소유자가 문장을 승인하고, 원고 교정 L5는 C-22로 넘기며, 4단계에는 처음 보는 사람의 관찰이 없습니다. v1을 끊는 자리는 권장안이 없어 정하지 않았습니다. P-17의 점검으로는 playground 때문에 밀리는 goethe-lang의 관문 작업이 없습니다. "누가" 칸에는 위임과 권고라는 것과 소유자가 확인하지 않았다는 것을 적었습니다. 목록 표와 그 아래 문단에도 67번을 적었습니다.
- **`docs/work/claude-code.md`.**
  - §4의 "PG-05~PG-10" 절에 "PG-06을 연 것"을 더했습니다. 범위, 단위 다섯의 표(맡는 파일, 선행, 닫는 조건, 공수), 사람의 일, 다시 판단하는 지점, P-17의 점검입니다. 같은 절의 표에서 PG-06 행의 여는 조건과 "PG-06을 열 때의 권고안" 줄을 결과에 맞췄습니다. 결정 67에는 권고안의 "코드 블록 9개"를 그대로 두고, 지금의 원고에는 11개라는 대조를 넣은 세션의 것으로 괄호에 덧붙였습니다.
  - 맡는 파일은 권고안과 설계 문서 10절에서 읽어 적었습니다. 권고안이 파일 이름으로 적은 것은 셋(`press/markdown.py`, `manuscript/imposition.json`, `manuscript/brief.md`)뿐이고, 나머지 파일 이름은 넣은 세션이 설계 문서 8.1절과 "PG-05를 연 것"의 나눔에서 읽었다고 적었습니다. 권고안과 10절의 산출물에도 없어 넣은 세션이 설계 문서 3.3·3.4·3.7·3.8·6.5·8.1절에서 읽어 더한 것에는 "(권고)"를 붙였습니다. 찍을 쪽의 이름(8.1절), 결과 도판의 조판 지시, 방주와 결과 자리의 양식, 3.8절의 표지를 찍는 부분, 부록 가의 기능 파일, `tools/selftest_browser.py`, 읽는 법의 파일 이름 `manuscript/reading.md`, 교정지 머리의 범례 링크 따위입니다.
  - 권고로 더한 줄이 셋 있습니다. PG-06의 완료(PG-06a~e의 병합과 조건 4의 교정 뒤 확인), 원고의 코드 블록 수(조건 1이 적은 9개와 달리 지금의 원고에는 11개가 있고 PG-06a가 설계 문서의 그 수를 고침), 조건 5의 별지(별지가 PG-06e에서 생기므로 PG-06d는 부록 가의 조판으로 재고 PG-06e가 다시 봄)입니다.
  - §5.3의 맡는 파일 표에 PG-06a~e의 행을 두고, 옛 "PG-06~PG-10" 행을 "PG-07~PG-10"으로 줄였습니다.
  - §5.2의 "playground 3단계부터" 행과 "PG-13 뒤" 행의 메모에 4단계가 열렸다는 것과 그때의 P-17 점검을 적었습니다. 같은 표의 "PG-05 뒤" 행은 PG-13이 끝났다는 것으로 맞췄습니다.
  - §3 상태 표의 상태 칸은 고치지 않았습니다.
- **`docs/work/project-session.md`.** P-20 절의 권고안 문단을 "결과 (4단계, 2026-11-26)"로 바꿔 3단계의 결과와 같은 꼴로 범위와 할 일 1~4마다 정한 것을 적었습니다. §6.1의 playground 단계 표에서 "3~6, 증보" 행을 4단계가 열린 것에, "문서 셋" 행을 PG-13~PG-15가 끝난 것에 맞췄습니다.

### 묶음 전체

작업 문서의 상태 표: P-20 `진행`.

보증의 약화는 없습니다.

## 0.2.7 (2026-11-26)

변경 조각 3개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### C-22: 안내서를 C-05(세 구문)와 C-07(환불, 도서 대출)에 맞춤 (PR #82)

`docs/guide-human.md`, `docs/guide-ai.md`, `README.md`를 C-05(PR #67)와 C-07(PR #73, #74, #76, #77)이 병합된 지금의 검사기와 예시에 맞췄습니다(`docs/work/claude-code.md`의 C-22). 프로젝트 세션이 이 작업에 분배한 여섯 항목(PR #64, #67, #73, #74, #76, #77의 넘길 것)을 처리했습니다. 평가 주기 밖의 문서 정정이며 검사기, 예시, 기대 출력, 문법은 바꾸지 않았습니다.

- **`guide-human.md` §4(정확한 뜻).** "설계에는 … 프로토타입에는 아직 없습니다"를 지우고, 표에 두 행(`whenever A: B`와 `A exactly when B`의 한 행, `x between 1 and 5 inclusive`의 한 행)을 더했습니다. 뜻은 결정 62대로이고, PR #64 본문의 초안을 지금의 검사기에 견주어 `inclusive`를 뺄 수 없다는 것, 두 구문이 묶는 범위(`whenever`의 B는 문장 끝까지, `exactly when`의 양쪽은 `and`까지), 쓰는 자리(`always` 문장, `within` 문장의 조건, `expect`)와 쓰면 오류인 자리(`when` 칸, 어휘의 정의, 사건의 효과), 읽는 시점, 시간 순서로 읽는 오독을 더했습니다. playground 빌드의 시험이 원고의 5장을 72–91행으로 고정하므로, 초안의 세 행과 표 아래 문단 대신 두 행에 담아 §4의 줄 수를 그대로 두었습니다.
- **`guide-human.md` §7(승인하기).** `questions`가 세 구문도 바꿔 본다는 것(함의의 방향, 양방향과 한 방향, 구간의 끝)과 그 변이가 질문이 되지 않는다는 것을 적고, "도구가 바꿔 보지 않는 곳"을 세 구문 밖의 불변식과 기한의 글로 좁혔습니다. "질문이 되지 않으므로 직접 읽는다"는 결론은 그대로입니다. "바꿔 보지 않는 곳"의 목록이 다 든 것이 아님을 "따위"로 밝히고, 비활성 문단에 자기 변이만 기각한 문장도 비활성으로 나온다는 것을 더했습니다.
- **`guide-ai.md` §5.** 모음 규칙의 행에, 영어의 복수형이 달라도 `s`만 붙인다는 것(`Copy`의 모음은 `copys`. `copies`는 모음 이름이 아니어서 그 식을 평가하면 `unknown-name`)을 적었습니다. 문법은 그대로입니다.
- **`guide-ai.md` §6.** `whenever`와 `exactly when`을 요청이 말한 방향만큼 쓰라는 단락을 더했습니다. 결정 62의 뜻에서 바로 따라 나오는 만큼이고, 이 선택이 판별 질문으로 가지 않는다는 §10의 사실을 가리킵니다.
- **`guide-ai.md` §11.** 참고할 파일에 환불(`refund_order.goethe`, `refund.world`, `refund_service.py`)과 도서 대출(`lend_book.goethe`, `library.goethe`, `library.world`, `lend_service.py`)의 행을 더하고, 명령에 줄 `--world`를 적었습니다.
- **`README.md`.** "명령" 표의 `questions` 행에 세 구문의 변이를 더했습니다. "모듈 구성"의 `prototype/` 행을 예시 셋으로 고치고, 파일 표에 환불과 도서 대출의 요청문, 진술, 어휘, 범위, 구현, 결함 구현의 행을 더하고, 주문 접수의 어휘·범위·구현 행에 어느 예시의 것인지(어휘는 주문 접수와 환불이 함께 씀, `small.world`는 명령의 기본 범위)를 적었습니다. `run_demo.sh`와 적합성 묶음에는 넣지 않았고, 파일 표의 `run_demo.sh` 행에 주문 접수 예시의 실행이라고 적었습니다.
- `goethe-playground/site/`: 빌드가 `guide-ai.md`와 `guide-human.md`를 읽으므로 `press/build.py`로 다시 찍었습니다(`engine/brief.json`, `engine/manifest.json`, `ch05.html`의 원고 해시). 원고에 새 글자는 없습니다.

### 없음(프로젝트 세션이 분배한 문서 작업): 안내서 넷과 책의 차례: 새 작업 PG-13~PG-15와 책을 작업실 본판 앞으로(결정 66) (PR #84)

소유자가 2026-11-26에 프로젝트 세션에서 정한 것을 결정 기록과 두 작업 문서에 넣었습니다. 프로젝트 세션이 분배한 번호 없는 문서 작업이며, 검사기, 예시, 안내서, `design.md`, 기대 출력은 바꾸지 않았습니다.

- **결정 기록.** `docs/decisions.md`에 "2026-11-26에 소유자가 프로젝트 세션에서 정한 것"을 두고 결정 66을 더했습니다. playground에 문서 넷(코어 문법 가이드북, 사람용 읽는 법, AI용 작성법, 도메인별 어휘 정리)이 필요하고, 가장 중요한 것은 goethe 코어이며 도메인 어휘 작성은 PoC 단계라는 것, 프로젝트 세션의 권고를 채택한 새 작업 셋(PG-13 문법 치트북, PG-14 AI용 작성법, PG-15 도메인별 어휘 정리)과 그 차례, 책(PG-06, 이어서 PG-07)을 작업실 본판(PG-08) 앞으로 앞당긴 것입니다. 결정 66이 결정 40(3단계 바로 뒤에 작업실 본판)을 대체하므로 결정 40의 상태를 "대체됨"으로 바꾸고 두 결정에 서로의 링크를 달았습니다. 그 기록을 넣으며 Claude가 읽기와 권고로 적은 여덟(PG-06이 PG-14·PG-15를 기다림, 증보는 작업실 본판 뒤, 문서 셋은 P-20을 거치지 않음, 사람용 읽는 법은 책이 맡음, PG-14가 PG-15보다 먼저, PG-15는 검사기의 `parse_vocab`을 부르고 정의를 원문 그대로 보임, PG-05는 조건 8만 남긴 채 뒤 작업을 묶지 않음, 세 작업의 완료 조건·공수·맡는 파일)은 소유자가 2026-11-25에 권장안대로 정하도록 프로젝트 세션에 맡겼고(결정 47의 나) 프로젝트 세션이 2026-11-26에 권장안대로 정했다고, 결정 66에 목록으로 적었습니다. 소유자가 확인하지 않았습니다. 4단계를 여는 P-20의 권고안은 소유자가 정합니다.
- **`docs/work/claude-code.md`.** 상태 표에 PG-13~PG-15의 행(상태 `대기`)을 더하고, PG-06의 선행을 PG-08에서 PG-14·PG-15로, PG-08의 선행을 PG-05에서 PG-07로 바꿨습니다. PG-15의 선행은 PG-14입니다. §4에 문서 셋의 머리 절과 PG-13, PG-14, PG-15의 절(정한 것, 읽을 것, 할 일, 완료 조건, 공수, 선행, 맡는 파일. 정한 것 밖은 권고)을 쓰고, PG-05~PG-10의 표와 그 아래 글을 새 차례로 고쳤습니다. §5.2 물결 표, §5.3 맡는 파일 표, §5.5 단계 표, 머리말도 맞췄습니다.
- **`docs/work/project-session.md`.** P-20에 4단계(PG-06)를 열 때의 권고안(범위, 단위 다섯, 사람의 일, 다시 판단하는 지점)을 적고 소유자가 정한다고 밝혔습니다. 6.1절의 playground 표에 새 차례와 문서 셋의 행을, P-19의 결과에 결정 40이 대체되었다는 덧붙임을 적었습니다.

### PG-13: 코어 문법 치트북 (PR #85)

사람이 goethe의 코어 문법을 한눈에 찾아보는 참조서의 원고 `docs/cheatsheet.md`를 더했습니다(PG-13, 2026-11-26 소유자 결정). 지금 `main`의 검사기가 받는 문법을 표와 짧은 예로 모았습니다. 파일 세 종류와 공통 규칙, 어휘 파일의 선언과 필드 타입, 범위 파일, 기능 파일의 머리와 아홉 절과 그 차례, 문장 번호와 부속 절, 가정과 타이머와 `observes`, 생애 주기 표, 불변식과 기한과 `given`, 조건식(단계, 모음, 세 구문을 쓸 수 있는 자리, 없는 연산), 예시와 증거, 검사기의 명령과 선택과 종료 코드, 설계에는 있지만 검사기가 보지 않는 규칙입니다. 어휘 문법 제안의 구문은 싣지 않고 제안 중이라는 한 줄과 문서 위치만 두었습니다.

- 원고의 상자(코드 블록) 11개는 모두 바로 뒤에 `검사:` 줄(통과, 실패, 읽지 못함과 종료 코드, 실패면 인용한 오류)이 있고, goethe-playground의 빌드가 상자를 주문 접수 예시에 넣어 `check`를 돌려 그 줄과 맞는지 봅니다. 통과 다섯, 실패 둘, 읽지 못함 넷입니다.
- 표의 사실은 독립 검증(절 묶음마다 파서를 읽고 검사기를 사본에서 돌린 검토자와, 지적마다 반박을 시도한 검증자 셋)을 거쳐 고쳤습니다. 마지막 절에는 설계에는 있지만 검사기가 보지 않는 규칙과, 검사기가 오류도 주의도 없이 넘기는 것(어휘의 모르는 머리, 절 머리 뒤의 글, `observes`의 다른 줄, 범위 파일의 겹친 인스턴스, 비교가 빠진 조건, `is one of`의 오타, `opaque` 가정의 `if broken`)을 모았습니다.
- 문서와 검사기가 어긋나는 곳은 검사기를 따라 썼고, 검사기, 예시의 어휘와 범위, 다른 문서는 고치지 않았습니다. 본문 글꼴의 커밋된 조각에 없는 글자 둘을 피하려고 "곱셈, 나눗셈"을 "곱하기, 나누기"로, "건너뜁니다"를 "넘깁니다"로 썼습니다.

### 묶음 전체

작업 문서의 상태 표: PG-13 `완료`.

보증의 약화는 없습니다.

## 0.2.6 (2026-11-26)

변경 조각 4개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### C-07: 환불(RefundOrder)의 진술 (PR #73)

C-07의 진술 세션 가운데 환불의 몫입니다. 확정된 요청문 `prototype/refund_order.request.md`, 예시 어휘 `prototype/commerce.goethe`, 범위 `prototype/refund.world`만 보고 `guide-ai.md` §3의 순서대로 기능 파일 `prototype/refund_order.goethe`(66줄)를 새로 썼습니다. 진술은 `unapproved`이고 `examples`는 두지 않았습니다. 승인은 P-10의 몫입니다. 구현과 결함 구현은 이 PR이 병합된 뒤 다른 세션이 씁니다. 도서 대출(`LendBook`)의 진술은 다른 세션의 몫이라 이 PR에 들지 않습니다. C-07은 두 기능의 진술과 구현이 모두 끝나야 완료이므로 상태는 바꾸지 않습니다.

- **생애 주기.** 대상은 `Refund.state`(NotRequested, AwaitingRefund, Refunded, RefundFailed)이고, 받는 사건은 `Cancel`, `RefundApproved`, `RefundDeclined`, `RefundTimeout`, 내보내는 사건은 `RefundSubmitted`, `RefundCompleted`, `Alert`입니다. 4상태 × 4사건 = 16칸을 11행으로 채웠습니다. 주문 접수 8행(`Paid`, `Cancel`, `handled by RefundOrder`)이 넘긴 취소는 이 기능의 1행이 받습니다. 주문 접수 11행의 `RefundRequested`는 요청문대로 받지 않습니다.
- **가정과 타이머.** A1(결제사의 답은 요청 뒤에 한 번만), A2(`opaque`: 결제사는 같은 멱등 키로 두 번 돌려주지 않음, RQ10), T1(시간 초과는 요청 뒤에 한 번만).
- **불변식과 기한.** I1~I7이 내보내는 사건 셋과 결제사의 답을 지킵니다(요청은 한 번만, 요청한 환불만 NotRequested를 떠남, 고객 알림은 Refunded와 정확히 함께, 실패에는 경보, 경보는 한 번까지, 고객 알림의 수는 승인의 수와 같음, 거절이 왔으면 RefundFailed). L1은 요청 뒤 60초 안에 Refunded나 RefundFailed입니다(RQ9). 불변식은 이 언어의 다른 보증처럼 가정과 타이머가 지켜지는 동안의 것이라, A1이나 T1이 깨져 `if broken`이 내는 경보는 I5의 한 번에 더해집니다(PR 본문의 남은 질문에 적었습니다).
- **위임과 관할 밖.** D1(결제사 쪽 저장과 재시도는 자유, 주문마다 멱등 키 하나, RQ4), O1(성능과 비용), O2(전액 환불, RQ2: 어휘에 금액이 없음), O3(주문의 상태는 Paid 그대로, RQ11: 이 기능은 Order.state를 관찰하지 않음).
- **검사.** `check refund_order.goethe --world refund.world`는 처음 쓴 판에서 고치지 않고 통과했습니다(상태 64개, 전이 240개). 처음 판은 I1~I5만 두어, 승인이나 거절을 무시하는 변이를 다른 행이 공허해지는 것으로만 기각했고 요청문 RQ8이 정한 9행을 질문으로 남겼습니다. 독립 검토가 이것을 찾아 요청문 RQ5·RQ6·RQ8에서 나오는 I6, I7을 더했고, 이 판도 처음에 `check`를 통과했습니다. `questions`는 변이 31개에서 사람이 답할 질문을 남기지 않았습니다(0개). `audit`는 구현과 운영 로그가 아직 없어 요구 증거 미달 10건과 미승인으로 실패합니다.
- **정하지 못해 질문으로 올린 칸.** 8행(승인 뒤에 온 시간 초과)과 11행(거절 뒤에 온 시간 초과)은 요청이 말하지 않아 `ignored`로 쓰고 질문에 올렸습니다. A1, A2, T1의 `if broken`(경보를 냄)과 O2의 다루는 곳도 질문에 올렸습니다. 그 밖에 확인할 해석 셋(고객 알림을 `RefundCompleted`로 읽은 것, `Cancel`의 인자를 환불 자리로 둔 것, RQ11(주문은 Paid 그대로)을 관할 밖 O3에 둔 것)을 질문에 올렸습니다. 질문과 권고안은 PR 본문의 "남은 질문"에 있습니다.

### C-07: 환불(RefundOrder)의 구현과 결함 구현 둘 (PR #76)

C-07의 구현 세션 가운데 환불의 몫이다. 진술 `prototype/refund_order.goethe`(unapproved), 어휘 `commerce.goethe`, 범위 `refund.world`만 보고 구현과 결함 구현을 `prototype/`에 더했다. 진술, 어휘, 범위는 고치지 않았고 승인도 하지 않았다(P-10의 몫).

- `refund_service.py`: 구현. `Service(world)`, `handle(event, refund_id)`, `observe()`의 접점을 따르고 검사기를 참조하지 않는다. 위임 D1(멱등 키와 재시도)은 주문의 이름을 키로 삼고 요청을 한 번만 보내는 것으로 골랐고, 코드에 주석으로 적었다. `test refund_order.goethe --world refund.world --impl refund_service.py`가 전수 대조 512건과 무작위 120000건을 통과한다.
- `refund_service_buggy.py`: 결함 구현. 시간 초과로 실패한 환불에 늦게 온 승인을 무시한다. 반례 `Cancel(r1) → RefundTimeout(r1) → RefundApproved(r1)`(lifecycle #9)로 잡힌다.
- `refund_service_buggy_answers.py`: 결함 구현. 결제사의 답을 승인과 거절에서 따로 세어, 가정 A1("합쳐 1번")을 깬 답을 버리지 않는다. 반례 `Cancel(r1) → RefundApproved(r1) → RefundDeclined(r1)`(가정 A1 위반으로 처리)로 잡힌다.

C-07은 도서 대출(LendBook)의 진술과 구현까지 끝나야 완료이므로 이 조각은 상태를 바꾸지 않는다.

### C-07 도서 대출 진술: 도서 대출(LendBook)의 진술을 unapproved로 씀 (PR #74)

C-07의 할 일 1(진술 세션)을 도서 대출 하나에 대해 했습니다. 확정된 요청문 `prototype/lend_book.request.md`, 어휘 `prototype/library.goethe`, 범위 `prototype/library.world`만 보고 `guide-ai.md` §3의 순서대로 기능 파일 `prototype/lend_book.goethe`를 새로 썼고, `unapproved`로 두었습니다. 요청문, 어휘, 범위는 고치지 않았습니다. 구현과 결함 구현은 이 PR이 병합된 뒤 다른 세션(구현 세션)이 씁니다. 환불(RefundOrder)의 진술은 다른 세션이 따로 씁니다. 그래서 C-07은 아직 끝나지 않았고 이 조각에는 상태 줄을 두지 않았습니다.

- **진술**(99줄): 가정 셋(고정된 꼴 A1: `Return`은 `LoanStarted` 뒤에 한 번까지. `opaque` A2: 예약이 기다리는 책이 반납되면 `HoldReady`가 온다. `opaque` A3: 두 타이머는 14일과 3일보다 일찍 오지 않는다), 타이머 둘(T1 반납 기한 `DueReached`, T2 보관 기한 `HoldExpired`), 생애 주기 `Loan.state`의 35행(42칸), 불변식 아홉(I1~I9), 기한 둘(L1 14일, L2 3일), 위임 하나, 관할 밖 셋입니다. `examples`는 사람이 답한 판별 질문이 없어 두지 않았습니다.
- **check**: 통과(범위 `library_small`, 상태 12512개, 전이 182820개). 통과하기까지 두 번 고쳤습니다. 모음 `copies`를 어휘의 규칙대로 `copys`로 고쳤고, 받는 사건 `Borrow`·`Reserve`의 횟수를 쓴 불변식 둘을 뺐습니다(횟수의 포화로 거짓 위반이 나고 탐색이 상태 상한 200000개에 걸렸습니다). 통과한 뒤 두 번 더 고쳤습니다. 질문을 40개에서 29개로 줄이려고 `Return`의 횟수(A1이 이미 센다)로 반납을 지키는 불변식 둘(I8, I9)을 더했습니다. 또 진술을 따로 읽은 검토에서 드러난 숨은 의존 둘을 `opaque` 가정 A2, A3으로 적었습니다(LQ7의 따로 두기가 `HoldReady`에 기대는 것, 14일과 3일이 위쪽 한계로만 적혀 있던 것). 둘 다 다시 `check`를 통과했고 질문은 그대로입니다.
- **questions**: 질문 29개. 변이 187개 가운데 157개는 검토되지 않은 문장이 기각했고, 1개(`has_room`의 교직원 쪽 `at least → more than`)는 이 범위에서 구별되지 않습니다. I3(교직원 2권)은 이 범위에서 비활성입니다. 책이 2권뿐이라 교직원이 2권을 넘을 수 없습니다. 책마다 회원이 둘뿐이어서 한 권에 예약 한 사람(LQ6), 기다리는 예약이 있으면 빌려 주지 않음(LQ3), 따로 둔 책은 예약자만(LQ9)도 이 범위에서는 시험되지 않습니다.
- **audit**: 실패. 미달 13건(`tested`는 구현이 없어서, `monitored`는 운영 로그가 없어서)이고 승인되지 않은 진술입니다. A2, A3은 기계가 확인할 수 없는 가정으로 "신뢰"에 나옵니다. 구현 세션의 `test --impl`과 그 뒤의 승인(P-10)이 채울 몫입니다.
- 요청이 정하지 않아 질문으로 올린 칸과 §9 형식의 보고서는 PR 본문에 있습니다.

### C-07: 도서 대출(LendBook)의 구현과 결함 구현 셋 (PR #77)

C-07의 구현 세션 가운데 도서 대출의 몫이다. 진술 `prototype/lend_book.goethe`(unapproved), 어휘 `library.goethe`, 범위 `library.world`만 보고 구현과 결함 구현을 `prototype/`에 더했다. 진술, 요청문, 어휘, 범위는 고치지 않았고 승인도 하지 않았다(P-10의 몫).

- `lend_service.py`: 구현. `Service(world)`, `handle(event, loan_id)`, `observe()`(`Loan.state`, `Member.on_loan`)의 접점을 따르고 검사기를 참조하지 않는다. 위임 D1(대출, 예약, 회원 수의 저장 꼴)은 대출 자리마다 사전 하나에 상태와 가정·타이머의 셈을 두고, 회원이 빌린 수를 회원마다 정수 하나로 늘리고 줄이는 것으로 골랐고, 코드에 주석으로 적었다. `test lend_book.goethe --world library.world --impl lend_service.py`가 전수 대조 300288건과 무작위 120000건을 통과한다.
- `lend_service_buggy.py`: 결함 구현. 예약 도착 알림(HoldReady)을 믿고 책이 비었는지(`copy_free`) 다시 보지 않는다. 반례 `Borrow(l1) → Reserve(l2) → HoldReady(l2)`(lifecycle #8)로 잡힌다.
- `lend_service_buggy_overdue.py`: 결함 구현. 회원이 더 빌릴 수 있는지 볼 때 권수만 세고 연체는 보지 않는다. 반례 `Borrow(l2) → DueReached(l2) → Borrow(l4)`(lifecycle #2)로 잡힌다.
- `lend_service_buggy_limit.py`: 결함 구현. 한도를 하나 넘겨 내준다(`<` 대신 `<=`). 반례 `Borrow(l1) → Borrow(l3)`(lifecycle #2)로 잡힌다.

### 묶음 전체

작업 문서의 상태 표: C-07 `완료`.

보증의 약화는 없습니다.

## 0.2.5 (2026-11-26)

변경 조각 4개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### C-05: 설계에 있는 구문(whenever, exactly when, between … inclusive)의 구현 (PR #67)

`design.md` 6절의 규칙 2·3에 있는 세 구문을 파싱, 평가, 탐색에 넣고, `questions`에 그 변이 연산자 셋을 더했습니다. 뜻, 평가 시점, 쓸 수 있는 자리는 P-02의 결과(`design.md` 6절, `decisions.md`의 결정 62)대로입니다. 이미 설계에 있는 구문이므로 문법 동결(결정 35)의 예외입니다. 예시(`place_order.goethe`, `commerce.goethe`, `small.world`)와 시연(`demo_output.txt`)은 그대로이고, 기존 적합성 사례의 기대 출력은 한 글자도 바뀌지 않았습니다(예시에 세 구문이 없어 새 변이가 생기지 않습니다).

- **세 구문.**
  - `whenever A: B`는 한 방향 함의입니다. A가 거짓이면 참이고, 그때 B를 평가하지 않습니다(`and`처럼). A는 `and`의 단계까지이고, B는 `for every`의 본문처럼 문장 끝까지 갑니다.
  - `A exactly when B`는 양방향 함의입니다. 양쪽 모두 `and`의 단계이고 이어 쓰지 않습니다. 다른 식과 함께 쓰려면 괄호로 묶습니다.
  - `x between A and B inclusive`는 양 끝을 포함하는 구간입니다. 비교의 단계에 있고, 끝은 식입니다(`stock.on_hand` 따위). `inclusive`를 빼면 식 해석 오류(`'inclusive' 가 필요함`)입니다.
  - `sum … where`의 조건은 원래 뒤의 `and`까지 가져갑니다. 그래서 `between`의 아래 끝이나 `exactly when`의 왼쪽에 `sum … where`를 쓰면 괄호로 묶어야 합니다(묶지 않으면 `between`은 `'and' 가 필요함`으로 실패하고, `exactly when`은 `where`의 조건 안에 들어갑니다). `guide-ai.md` 5절에 적었습니다.
  - 식 트리의 새 꼬리표는 `implies`, `iff`, `between`입니다(`ir.py`의 머리말). `between`은 끝마다 포함 여부를 지니는데, 원문의 `between`은 늘 양 끝을 포함하고 한쪽 끝을 뺀 것은 변이만 만듭니다.
- **쓸 수 있는 자리.** `always` 문장, `within` 문장의 조건, `examples`의 `expect`입니다. `lifecycle`의 `when` 칸(`G`와 `not G`의 짝이므로), 어휘의 정의, 사건의 효과에 쓰면 새 진단 `construct-place`("오류", 종료 코드 2)입니다. 괄호 안이나 `sum … where` 안에 써도 같습니다. `guide-ai.md` 8절의 표에 행 `construct-place`를 더했습니다(어휘에 쓰였으면 어휘를 고치지 않고 사람에게 알립니다).
- **포화 주의.** `count of E(x) between A and B inclusive`의 두 끝을 각각 `at least`, `at most`의 비교로 보아, 포화(3) 때문에 답이 달라질 수 있으면 `count-over-cap` 주의를 냅니다(`'between … and 3' 비교`). 끝이 횟수이고 `x`가 수이면(`5 between count of E(o1) and 9 inclusive`) 그 수를 적습니다.
- **변이 연산자 셋**(`questions`). 세 구문을 쓸 수 있는 자리의 문장을 바꿉니다.
  - `converse`: `whenever A: B` → `whenever B: A`
  - `iff`: `whenever A: B` → `A exactly when B`, `A exactly when B` → `whenever A: B`와 `whenever B: A`(변이 둘)
  - `endpoint`: `between`의 아래 끝을 뺀 것과 위 끝을 뺀 것(변이 둘)
  - 대상은 `always I6 의 'whenever'`처럼 적습니다. 한 문장에 같은 구문이 여럿이면 모두에 `1번째`, `2번째`를 붙입니다.
  - 문장을 바꾼 변이는 표의 동작을 바꾸지 않으므로 사람에게 묻는 질문이 되지 않습니다. 바꾼 뜻이 이 범위에서 거짓이면 그 문장 스스로가 기각하고, 참이면 원본과 구별되지 않는 변이로 남습니다. 바꾼 문장 스스로의 기각은 그 문장이 변이를 기각한 것으로 세지 않습니다. 세면 공허한 함의가 자기 변이(방향 바꾸기)를 기각해 비활성 보고를 끌 수 있기 때문입니다. 비활성 보고의 변이 수에서도 그 문장의 변이를 뺍니다(`I8: 이 범위의 변이 43개 가운데 …`. 만든 변이는 45개).
  - `questions`가 예시를 돌릴 때 변이의 예시를 씁니다. `expect`를 바꾼 변이는 바뀐 예시로 돌아, 바꾼 뜻이 trace 뒤에 거짓이면 그 예시가 배제합니다. 다른 변이는 예시가 원본과 같으므로 결과가 그대로입니다.
  - `mutants_with_operator`의 항목 끝에 바꾼 문장의 번호(그 밖의 연산자는 `None`)를 더했습니다. `mutants()`(goethe-playground가 변이를 셉니다)의 꼴은 그대로입니다.
- **시험.** `tests/test_c05_constructs.py`(처음 38개)를 먼저 커밋했고 그때 모두 실패했습니다. 파싱(우선순위, `inclusive`·`and`·`:`가 빠진 오류, `exactly when`을 잇지 않음), 참거짓 표, 구문마다 긍정 사례(고정 자료가 통과)와 부정 사례(`whenever`가 깨짐, 반대 방향으로 읽지 않음, `exactly when`이 두 방향 각각에서 깨짐, `between`의 두 끝, `within`과 `expect`의 깨짐), 자리 밖의 진단(`when` 칸 셋, 괄호 안, 정의, 효과), 변이 연산자 셋의 분류와 비활성 보고를 봅니다. 독립 검토가 찾은 것으로 둘(끝이 횟수인 포화 주의의 수, `sum … where`를 아래 끝에 쓸 때의 괄호)을 더해 40개입니다. 고정 자료는 `tests/fixtures/c05/`(`place_order`에 `I6`~`I8`, `L2`, `E3`을 더한 것)입니다.
- **적합성 사례**(새로): `c05-check-constructs`, `c05-questions-constructs`(변이 45개, `I8`이 자기 변이 둘만 기각해 비활성으로 남음), `c05-construct-place`, `c05-json-construct-place`.
- **문서.** `guide-ai.md` 5절의 문법에 세 구문을 넣고(`곱` 단계를 뗌), 지원하지 않는 것의 목록에서 셋을 빼고 뜻, 평가 시점, 쓸 수 있는 자리의 표를 두었습니다. 10절에 "문장을 바꾼 변이"를 더했습니다.

### 없음(묶음 변경 기록의 접두 겹침 수리): 묶음이 글 앞에 같은 작업 ID를 두 번 붙이지 않게 함 (PR #68)

버전 묶음 스크립트 `tools/changes.py`가 쓰는 줄의 접두를 고친 변경입니다. 소유자가 2026-11-25에 정한 평가 주기 밖의 수리입니다. 검사기, 예시, 테스트 자료는 바꾸지 않았습니다.

- **고친 것.** 묶음 PR #62와 #66이 `project-session.md`의 변경 기록에 `P-06: P-06: …`처럼 작업 ID를 겹쳐 찍었습니다. 조각의 `## 문서:` 절 글이 `P-06:`으로 시작하는데 `bundle`이 그 앞에 `<작업>: `을 한 번 더 붙였기 때문입니다. 이제 `<작업>: `을 붙이는 세 곳(문서의 변경 기록 줄, `CHANGELOG.md`의 작은 제목 `### <작업>: <제목>`, 약화의 줄 `- <작업>: <약화>`)이 한 함수 `tagged`를 거치고, 글이 이미 `<작업>:`으로 시작하면 접두를 붙이지 않습니다. 접두는 작업 칸 전체(예: `C-20 모델`)입니다. 다른 작업 ID로 시작하는 글이나 접두가 없는 글의 출력은 바뀌지 않습니다. 선별 표의 `<버전>(<작업>): ` 접두는 꼴이 달라 그대로 두었습니다.
- **시험.** `tools/test_changes.py`에 여섯을 더했습니다(모두 62개). 같은 ID로 시작하는 글, 다른 ID로 시작하는 글, `P-060:`과 `P-06의`처럼 앞이 같지만 접두가 아닌 글, 접두가 없는 글, 단위 이름이 붙은 작업, 겹침을 거른 묶음 PR이 `pr-check`를 통과하는지를 봅니다. 시험을 먼저 썼고, 그때는 같은 ID의 경우 셋이 실패했습니다.
- **이미 나간 기록.** 버전 10과 11의 겹친 줄은 고치지 않았습니다. 지난 묶음 PR 일곱(#31, #38, #42, #54, #55, #62, #66)의 `pr-check`를 새 스크립트로 다시 돌리면 다섯은 그대로 같고, #62와 #66은 겹친 두 줄에서만 다릅니다.

### P-20: P-20의 결과(3단계): playground 3단계를 설계 문서의 범위 그대로 열고 PG-05를 단위 넷으로 나눔 (PR #69)

프로젝트 세션이 넘긴 P-20(playground 단계 열기)의 결과 가운데 3단계를 여는 한 번(2026-11-25)을 결정 기록과 두 작업 문서에 넣었습니다. 소유자가 권장안대로 정하도록 프로젝트 세션에 맡겼고(결정 47의 나) 프로젝트 세션이 `goethe-playground/docs/design.md` 10절의 기본값대로 정했습니다. 기본값과 단위의 나눔은 Claude의 권고이고 소유자가 확인하지 않았습니다. 넘겨받은 P 작업의 결과를 넣는 문서 작업이며(`docs/work/claude-code.md` §2의 12), 코드, `goethe-playground/`의 파일, `site/`는 바꾸지 않았습니다. P-20은 단계마다 한 번이라 진행으로 남습니다.

- **결정 기록.** `docs/decisions.md`에 "2026-11-25에 소유자가 P-20에서 맡긴 것"을 두고 결정 63을 더했습니다. 정한 것은 다섯입니다. 3단계의 범위는 설계 문서 10절의 산출물과 완료 판정 조건 1~8 그대로입니다. PG-05를 PG-05a(변환기와 빌드 확장, 조건 1), PG-05b(표 조판과 인쇄 상태, 조건 2), PG-05c(살아 있는 도판, 조건 3, 4, 5, 7과 조건 6의 첫 그리기), PG-05d(본명조 조각의 자체 호스팅, 조건 6의 나머지와 조건 4의 재확인)로 나눠 차례로 엽니다. 3단계에는 새로 쓰는 글이 없고, 조건 8(처음 보는 사람의 관찰)은 소유자가 PG-05d의 병합 뒤에 P-08의 참가자와 겹치지 않게 합니다. v1을 끊는 자리는 권장안이 없어 정하지 않았습니다. P-17의 점검으로는 지금 지시할 수 있는 goethe-lang의 관문 작업이 없습니다. "누가" 칸에는 위임과 권고라는 것을 적었습니다. 목록 표와 그 아래 문단에도 63번을 적었습니다.
- **`docs/work/claude-code.md`.**
  - §4의 "PG-05~PG-10" 절에 "PG-05를 연 것"을 더했습니다. 범위, 단위 넷의 표(맡는 파일, 선행, 닫는 조건), 글꼴을 맨 뒤에 둔 까닭, 사람의 일, PG-05의 완료, 다시 판단하는 지점입니다. 같은 절의 표에서 PG-05 행의 여는 조건에 3단계가 열렸다는 것을 적었습니다.
  - 넘겨받은 파일 이름을 저장소에 맞춰 구체로 적었습니다. 5장의 출력은 설계 문서 8.1절의 `site/ch05.html`이고, 워커가 press 모듈을 싣는 경로는 `press/build.py`가 `site/engine/press/`에 싣는 부분과 `static/worker.js`이며, selftest는 `static/selftest.html`과 `static/selftest.js`입니다.
  - 넘겨받은 내용에 없던 한 줄을 권고로 더했습니다. PG-05c와 PG-05d가 `press/test_press.py`의 자기 시험과, 조건 4나 6을 재는 데 필요하면 `tools/selftest_browser.py`를 맡는다는 것입니다. 문서에도 권고라고 적었습니다.
  - §5.3의 맡는 파일 표에 PG-05a~d의 행을 두고, 옛 "PG-05~PG-10" 행을 "PG-06~PG-10"으로 줄였습니다.
  - §5.2의 "playground 3단계부터" 행의 메모에 3단계가 열렸다는 것과 그때의 P-17 점검을 적었습니다.
  - §3 상태 표의 상태 칸은 고치지 않았습니다.
- **`docs/work/project-session.md`.** P-20 절에 "결과 (3단계, 2026-11-25)"를 더해 범위와 할 일 1~4마다 정한 것을 적었습니다. 다른 절은 고치지 않았습니다.

### P-06: 환불과 도서 대출의 요청문, 어휘, 범위의 확정본을 예시 자리에 넣음 (PR #70)

프로젝트 세션이 넘긴 P-06의 결과(할 일 3의 확정과 할 일 4)를 넣었습니다. 소유자가 2026-11-25에 프로젝트 세션에서 환불과 도서 대출의 지금 문법본(요청문, 어휘, 범위)을 직접 확정했습니다(`docs/decisions.md`의 결정 64, 65). 초안이 남긴 물음에 소유자가 하나씩 답했고, 나머지 문장은 초안 그대로입니다. 이로써 C-07의 선행 가운데 P-06의 몫(소유자가 확정한 요청문, 어휘, 범위)이 풀렸습니다. P-06에는 P-05의 예시 출처 메모(소유자가 직접 합니다)와 장바구니와 주문서의 기능이 남아 상태는 "진행"입니다. 기능 파일은 쓰지 않았습니다(C-07의 몫).

- **환불(`RefundOrder`, 결정 64).** 요청문 `prototype/refund_order.request.md`, 예시 어휘 `prototype/commerce.goethe`의 끝에 더한 환불의 줄(엔티티 `Refund`, 상태 넷, 사건 다섯), 범위 `prototype/refund.world`입니다. 소유자가 정한 것은 넷입니다. 결제사의 답을 기다리는 동안 다시 온 취소는 무시하고 멱등성을 유지합니다(RQ3에 더함). 실패로 끝난 환불은 고객이 다시 요청할 수 없고, 실패 뒤의 취소는 무시하고 사람이 처리합니다(RQ6에 더함, 시간 초과로 실패한 경우도 같습니다). 주문 접수의 11행(`RefundRequested`)은 받지 않고, 이 기능의 범위는 결제된 주문의 취소뿐입니다(요청문의 "요청" 절에 문장으로 적음). RQ8은 초안 그대로입니다. `commerce.goethe`의 기존 줄은 한 글자도 바꾸지 않았습니다.
- **도서 대출(`LendBook`, 결정 65).** 요청문 `prototype/lend_book.request.md`, 새 어휘 `prototype/library.goethe`, 범위 `prototype/library.world`입니다. 소유자가 정한 것은 둘입니다. 따로 둔 책을 찾으러 온 회원이 한도에 닿아 있거나 연체가 있으면 대출을 거절하고 보관을 잇고, 보관 기한 3일은 늘어나지 않습니다(LQ9에 더함). 같은 회원이 같은 책을 반납한 뒤 다시 빌리는 경우는 범위의 한계로 두고, 작은 범위에서는 회원과 책의 짝마다 한 번의 대출만 다룹니다(요청문의 범위 줄에 문장으로 적음). 어휘와 범위의 줄은 바꾸지 않았습니다.
- **머리의 표시.** 확정본의 "확정 전 초안" 표시는 "소유자가 2026-11-25에 확정"으로 바꿨습니다. 요청문의 "요청이 정하지 않은 것" 절에는 도서 대출의 예약 순서만 남았습니다.
- **`docs/proposals/p06/`.** 지금 문법본 여섯 파일(요청문 둘, 환불의 줄, 어휘 하나, 범위 둘)의 자리에는 확정본을 가리키는 한 줄만 남겼습니다. 둘이 따로 놀지 않게 하려는 것입니다. `p06/README.md`의 상태와 자리를 맞췄습니다. 제안 문법본(`*.proposed.*`)과 비교 문서는 고치지 않았습니다.
- **시험.** `tests/test_p06_confirmed.py`가 확정본이 읽히는 것(환불의 엔티티·상태·사건과 범위, 도서 대출의 엔티티·상태·정의와 범위)과 요청문에 소유자가 정한 문장이 있는 것을 지킵니다. `tests/test_p06_vocabulary.py`의 엔티티 목록에 `Refund`를 더했습니다.
- **`docs/decisions.md`.** 결정 64, 65를 더했습니다(결정 63 뒤). **`docs/work/project-session.md`.** P-06 절에 "결과(확정, 2026-11-25)"를 더했습니다.
- **다시 기록한 기대 출력과 맞춘 시험 자료.** 진술 해시에는 어휘의 글이 들어가므로, `commerce.goethe`에 환불의 줄을 더하자 `audit`의 해시와 예시 어휘를 사본으로 둔 시험 자료가 어긋났습니다. `place_order`의 `check`와 `questions`의 출력은 글자까지 같습니다. 어떻게 할지는 소유자가 2026-11-25에 권장안이 있는 결정을 권장안대로 정하도록 프로젝트 세션에 맡겼고(결정 47), 프로젝트 세션이 PR의 권고안대로 정했습니다. 소유자가 직접 확인한 것은 아닙니다. 조건은 다시 기록한 기대 출력의 차이가 해시 줄뿐이고 판정이나 종료 코드가 바뀌는 사례가 하나도 없는 것이었고, 그렇게 되었습니다.
  - 시험 자료의 어휘 사본 일곱(`tests/fixtures/c20_f13/commerce_comment.goethe`, `commerce_indent.goethe`, `commerce_loose.goethe`, `commerce_renamed.goethe`, `commerce_step.goethe`, `commerce_stock_subject.goethe`, `tests/fixtures/fix_diff/commerce_onhand.goethe`)의 끝에 같은 환불의 줄 14줄을 붙였습니다. 사본이 예시 어휘를 따라가야 `diff` 사례 12개가 제 뜻(특히 `c20-f13-diff-vocab-comment`의 "주석만 바꾸면 동치")을 지킵니다. 이 12개의 기대 출력은 그대로입니다.
  - 옛 해시를 담은 시험 자료 다섯의 해시를 지금 판으로 바꿨습니다. 장부 `tests/fixtures/c03-ledger-no-impl/.goethe-evidence.json`과 `tests/fixtures/c20-ledger-hand/.goethe-evidence.json`의 `spec_hash`(`2a2cf471d5b6` → `29369ad268b9`), 승인 기록 `tests/fixtures/c20_approved.approval`, `c20_changed.approval`, `c20_bad_record.approval`의 `hash`(`68c87e6485d4` → `4ce859402e1b`)입니다. 이것을 하지 않으면 `c03-json-tested-void`, `c20-evidence-approved`, `c20-evidence-hand-ledger`, `c20-evidence-json-hand-ledger`의 판정이 바뀝니다(장부가 다른 판의 것이 되거나 승인 뒤에 바뀐 것이 됨). 뒤의 둘은 판정에 걸리지 않지만 같은 이야기의 자료라 함께 맞췄습니다.
  - 적합성 사례 20개의 `expected_stdout`을 `python3 -m tests.conformance --bless <이름>`으로 다시 기록했습니다. `c01-audit-unmet`, `c01-demo-9-audit`, `c03-json-audit-unmet`, `c03-json-demo-9-audit`, `c03-json-ledger-stale`, `c03-json-tested-void`, `c03-json-unapproved`, `c20-evidence-all-assumed`, `c20-evidence-approval-stale`, `c20-evidence-approved`, `c20-evidence-hand-ledger`, `c20-evidence-json-all-assumed`, `c20-evidence-json-approval-stale`, `c20-evidence-json-hand-ledger`, `c20-evidence-json-monitor-violated`, `c20-evidence-json-requires-empty`, `c20-evidence-json-tested-no-walks`, `c20-evidence-monitor-violated`, `c20-evidence-requires-empty`, `c20-evidence-tested-no-walks`입니다. 20개 모두 줄 수가 같고, 바뀐 줄은 12자리 해시를 가리면 같으며, `expected_code`는 하나도 바뀌지 않았습니다. 옛 해시와 새 해시는 하나씩 짝지어집니다(11쌍).
  - `prototype/demo_output.txt`를 `sh run_demo.sh`로 다시 썼습니다. 바뀐 것은 9번 `audit`의 해시 두 줄(256행, 279행)뿐입니다.

### 묶음 전체

작업 문서의 상태 표: C-05 `완료`, P-20 `진행`, P-06 `진행`.

보증의 약화는 없습니다.

## 0.2.4 (2026-11-25)

변경 조각 3개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### C-04: LICENSE와 NOTICE (PR #63)

P-04의 결과(`docs/decisions.md`의 결정 55~59)대로 저장소 최상위에 `LICENSE`와 `NOTICE`를 두고, README의 라이선스 절을 고쳤습니다. 두 파일은 저장소 전체(두 모듈 모두)에 걸립니다. 검사기, 예시, 안내서, `decisions.md`는 바꾸지 않았고, 저장소는 비공개 그대로입니다.

- **`LICENSE`.** Apache License 2.0의 공식 원문입니다(결정 55). `https://www.apache.org/licenses/LICENSE-2.0.txt`에서 받은 파일을 그대로 넣었고, 끝의 부록(적용하는 법)도 원문대로 두었습니다. 받은 파일은 데비안의 `/usr/share/common-licenses/Apache-2.0`과 바이트까지 같습니다(SHA-256 `cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30`).
- **`NOTICE`.** 저작권자를 별칭 "The goethe authors"로 적었습니다(결정 57). 해는 2026입니다.
- **최상위 `README.md`.**
  - "라이선스" 절: 코드와 문서는 Apache-2.0이고, 저작권자 표기와 `NOTICE`를 가리킵니다. 사용자가 복사해 갈 예시 명세에는 MIT-0을 따로 주기로 했고(결정 56) 그 범위(어느 파일인지, Apache-2.0 대신인지 함께인지)는 아직 정하지 않았다는 한 문장을 두었습니다. MIT-0의 원문 파일은 넣지 않았고 파일마다 표시하지도 않았습니다. playground 글꼴의 OFL 고지 문단은 그대로입니다.
  - "의견과 기여" 절: "코드 기여를 받는 방침은 라이선스와 함께 아직 정하는 중"이라는 문장을 결정 58의 사실(공개 전까지는 외부 기여를 받지 않고, 공개 뒤에는 CLA 없이 받으며 필요하면 DCO 서명을 받는다)로 고쳤습니다.
  - "만드는 방식" 절: 결정 59의 AI 사용 한 줄을 앞에 두었습니다. 어미만 README의 합니다체로 맞췄습니다. GOVERNANCE 쪽의 한 줄과 외부 기여자에게 AI의 도움을 밝혀 달라는 문장은 P-13의 일로 남겼습니다.
- **`goethe-lang/README.md`의 "라이선스" 절.** "아직 정하지 않았습니다"를 최상위와 같은 사실(Apache-2.0, 저작권자 표기, `NOTICE`, 예시 명세의 MIT-0과 정하지 않은 범위)로 바꿨습니다.

### P-02: P-02의 결과(할 일 2~5): 구현 경로의 엔진 방침, Quint 방향, 세 구문의 뜻과 자리, 열린 문제 둘 (PR #64)

프로젝트 세션이 넘긴 P-02(설계 문서 정리)의 결과 가운데 할 일 2~5(2026-11-25)를 설계 문서, 결정 기록, 작업 문서에 넣었습니다. 소유자 결정인 할 일 2~4는 소유자가 권장안대로 정하도록 프로젝트 세션에 맡겼고(결정 47) 프로젝트 세션이 작업 문서의 권장안대로 정했습니다. 넘겨받은 P 작업의 결과를 넣는 문서 작업이며(`docs/work/claude-code.md` §2의 12), 검사기, 예시, 안내서, README는 바꾸지 않았습니다. 할 일 1(상세 설계안을 `docs/design-full.md`로 옮김)은 아티팩트를 읽을 수 없어 소유자의 내보내기를 기다리므로 하지 않았고, P-02는 진행으로 남습니다.

- **`docs/design.md`.**
  - §6(읽기 규칙): 규칙 2·3에 이미 있는 세 구문의 뜻, 평가 시점, 쓸 수 있는 자리를 적었습니다. `whenever A: B`는 "A이면 B"인 한 방향 함의, `A exactly when B`는 양방향 함의, `between A and B inclusive`는 양 끝을 포함하는 구간입니다. 평가 시점은 쓰인 절을 따르고(`always`는 모든 도달 상태, `within`은 기한 시점, `expect`는 trace 뒤), 쓸 수 있는 자리는 `always`, `within`의 조건, `expect`입니다. 생애 주기 표의 `when` 칸에서는 쓰지 않습니다. 새 구문은 더하지 않았습니다.
  - §12(구현 경로): 첫 문단을 P-02 할 일 2의 권장 문구로 바꿨습니다. 자체 참조 엔진(Python 표준 라이브러리)을 유지하고, 규모는 기존 도구로의 번역으로 얻되 참조 엔진에 대해 검증합니다. 옛 문단의 "자체 검증 엔진을 만들지 않고 기존 도구 위에 표면과 검사 규칙을 얹는다", 증거별 백엔드의 대응(`checked`는 Quint나 TLA+, `tested`는 속성 기반 테스트, `monitored`는 로그의 사후 대조, `proved`는 SMT 기반 검증기), "Lean은 백엔드가 아니라 신뢰 구조의 본보기다"는 권장 문구에 없어 빠졌습니다. Lean의 자리는 결정 기록의 고침 3에 그대로 있습니다. 그 아래에 결정 60·61의 링크 한 줄을 두었습니다.
  - §13(열린 문제): Quint 항목을 결정 61의 링크로 바꾸고, 원문에 묶인 해시(P-15)와 표기 비교의 공정성(C-11) 두 가지를 더했습니다.
- **결정 기록.** `docs/decisions.md`에 "2026-11-25에 소유자가 P-02에서 맡긴 것"을 두고 결정 셋을 더했습니다. 목록 표와 그 아래 문단에도 60~62번을 적었습니다.
  - 60: §12의 엔진 방침입니다. 근거 넷(프로토타입의 `check`가 이미 자체 탐색 엔진, Quint, Alloy, Cedar의 방식)을 이유에 옮기고, 옛 방침을 버린 대안에, §12에서 빠진 문장을 대체 관계에 적었습니다.
  - 61: Quint 위에 얹지 않고 독립 핵으로 갑니다. 첫 외부 백엔드는 측정된 병목이 생긴 뒤 TLA+ 직접 내보내기와 TLC이고, Quint는 선택적 내보내기 대상, 실험의 비교군, 대화 상대입니다. 근거 셋과 다시 열 조건 넷을 옮겼습니다.
  - 62: 세 구문의 뜻, 평가 시점, 쓸 수 있는 자리입니다. 이미 있는 구문이므로 결정 35의 예외("`design.md`에 이미 있는 구문을 구현하는 일")에 든다고 적었습니다.
  - "누가" 칸에는 셋 모두 "소유자가 2026-11-25에 권장안대로 정하도록 프로젝트 세션에 맡겼고 프로젝트 세션이 권장안대로 정했다"를 적었습니다. 이유, 버린 대안, 확인 방법, 다시 열 조건은 작업 문서에 적힌 것과 이번에 고친 곳만 적고, 없으면 "적지 않음"으로 두었습니다.
- **`docs/work/project-session.md`.** P-02 절에 "결과 (2026-11-25, 할 일 2~5)"를 더해 할 일마다 한 것, 결정 번호, 남은 할 일 1을 적었습니다. 다른 절은 고치지 않았습니다.

### P-06: P-06의 나머지: 환불과 도서 대출의 요청문, 어휘, 범위 초안(확정 전)과 두 어휘 문법의 비교 (PR #65)

프로젝트 세션이 넘긴 P-06의 나머지(할 일 1~3)의 결과를 넣었습니다. 소유자가 2026-11-25에 권장안대로 진행하도록 프로젝트 세션에 맡겼고, 맡긴 범위는 초안과 비교 문서까지입니다. 넣은 것은 모두 소유자가 문장 단위로 확정하기 전의 초안입니다. 검사기, `prototype/`의 어휘·범위·기능 파일, `decisions.md`, 안내서, 어휘 문법 제안은 바꾸지 않았습니다.

- **자리.** 확정 전이므로 예시 자리 `prototype/`이 아니라 `docs/proposals/p06/` 아래에 두었습니다(`p06/README.md`). `prototype/`의 파일은 시연, 적합성 묶음, playground의 사이트가 읽기 때문입니다.
- **두 번째 기능: 환불(`RefundOrder`).** `place_order`가 `handled by RefundOrder`로 넘긴 칸(결제된 주문의 취소)을 받습니다. 요청문 `p06/refund/request.md`(문장 RQ1~RQ12), 예시 어휘 `commerce.goethe`의 끝에 더할 줄의 초안 `p06/refund/commerce-additions.goethe`, 범위 `p06/refund/refund.world`입니다. `Order.state`에 상태를 더하지 않고 환불을 엔티티 `Refund`의 생애 주기(`NotRequested`, `AwaitingRefund`, `Refunded`, `RefundFailed`)로 두었습니다. 요청, 결제사의 승인·거절·시간 초과, 기한(60초, 합성 값)이 들어가고, 금액은 쓰지 않아 전액 환불만 다룹니다.
- **세 번째 기능: 도서 대출(`LendBook`, 권장안).** 요청문 `p06/library/request.md`(문장 LQ1~LQ10), 새 어휘 `p06/library/library.goethe`, 범위 `p06/library/library.world`입니다. 대출, 반납, 연체 타이머, 예약을 대출 자리 `Loan`의 생애 주기 하나로 두었고, 회원의 빌린 수를 사건의 효과로 바꿉니다. 예약은 한 권에 한 사람까지로 줄였습니다.
- **제안 문법본과 비교 문서.** 두 어휘를 어휘 문법 제안의 권장안으로도 써서(`*.proposed.goethe`, `*.proposed.world`, 확정 대상이 아님) 비교 문서 `docs/proposals/vocabulary-grammar-comparison.md`를 만들었습니다. 두 어휘마다 지금 문법본과 제안 문법본을 나란히 두고, 확정할 단위의 수(환불 8과 9, 도서 대출 30과 35), 검사기가 잡는 것과 잡지 못하는 것(실험 23개), 제안 문법본에만 필요했던 구문(환불 둘, 도서 대출 둘)을 적었습니다. is-a는 넣지 않았고, 어휘가 한 종류에만 있는 필드를 요구하지 않아 결정 32를 다시 열 조건에 해당하지 않습니다. 비교 문서는 제안의 채택 여부를 정하지 않습니다(결정 33, 36).
- **지금 검사기로 읽기.** 지금 문법본의 어휘와 범위를 사본에서 검사기의 구문 모듈로 읽고 정의를 평가했습니다(기능 파일 없이). 지금 문법으로 적을 수 없어 비틀거나 뺀 곳(환불 다섯, 도서 대출 아홉)은 비교 문서 §2.3, §3.3에 있습니다. 환불 줄을 사본의 `commerce.goethe`에 붙여도 `place_order`의 `check`와 `questions`의 출력은 글자까지 같았습니다.
- **`docs/work/project-session.md`.** P-06 절에 "결과(나머지의 초안, 2026-11-25)"를 더했습니다. 다른 절은 고치지 않았습니다.

### 묶음 전체

작업 문서의 상태 표: C-04 `완료`, P-02 `진행`, P-06 `진행`.

보증의 약화는 없습니다.

## 0.2.3 (2026-11-25)

변경 조각 5개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### 없음(소유자가 지시한 작업 문서 정리): 작업 문서를 2026-11-25의 병합과 묶음 뒤의 상태에 맞춤 (PR #56)

`docs/work/claude-code.md`에서 2026-11-25의 병합(PR #47~#53)과 묶음(PR #54, #55) 뒤로 낡은 사실을 고쳤습니다. 소유자가 2026-11-25에 Claude Code 세션에서 지시했습니다. 고친 것은 사실뿐이고, 작업의 할 일과 완료 조건, 규칙은 그대로입니다. 코드, 안내서, `site/`는 고치지 않았습니다.

- **머리말**: "PG-11의 자리는 소유자가 정한다"(같은 문단의 앞 문장과 어긋나던 낡은 문장)를 지우고, C-25~C-27, PG-11, PG-12가 병합되어 묶음 PR #54와 #55에 묶였다는 것, PG-11의 완료 조건 8이 남았다는 것, 지금 선행이 끝난 `대기` 작업이 상시 작업 C-22뿐이라는 것을 적었습니다.
- **C-25, C-26 절**: "결과" 줄을 더했습니다. 두 작업은 문서에 오르기 전에 먼저 쓰여 적합성 사례의 이름이 `c25-`, `c26-`이 아니라 `fix-diff-`, `fix-assume-`입니다.
- **PG-11, PG-12 절**: "결과" 줄을 더했습니다. PG-11은 소유자가 PR #51에서 정한 판정의 넷째 갈래와 남은 조건 8, PG-12는 소유자가 넣기로 정한 할 일 4와 권고로 진행한 틀린 자리의 차례입니다. "지금 열 수 있다"를 지웠습니다.
- **§4의 PG 표, §5.2 물결 표**: PG-11, PG-12, C-25~C-27의 행을 "끝남"으로 고쳤습니다.
- **§5.6 묶음 지시 표의 메모**: 묶음 PR #42, #54, #55와, #54에 앞서 조각의 `상태:` 줄을 채운 PR #52를 적었습니다.

### 없음(소유자가 정한 위임의 기록): 병합 승인과 권장안이 있는 결정을 프로젝트 세션에 위임함 (결정 47) (PR #57)

소유자가 2026-11-25에 정한 위임 둘을 `docs/decisions.md`의 결정 47로 적고, 병합 승인과 결정을 적은 문장을 그에 맞췄습니다. 프로젝트 세션이 넘긴 내용입니다.

- **(가) 병합 권한의 위임.** 프로젝트 세션이 PR을 검토해 세 조건을 모두 채우면 소유자를 대신해 병합을 승인할 수 있습니다. 세 조건은 로컬 전체 검사(`scripts/check.sh --full`)의 통과와 로컬 `pr-check`의 통과가 PR 본문의 확인 칸에 있음, 그 커밋이 PR의 머리 커밋과 맞음, 본문에 남은 설계 질문이 없음입니다. 조건을 채우지 못한 PR과, 되돌릴 수 없고 어느 쪽으로도 갈 수 있는 결정이 걸린 PR은 종전대로 소유자가 승인합니다. 태그는 위임하지 않았습니다.
- **(나) 결정의 위임.** 작업 문서에 권장안이 적혀 있는 소유자 결정은 프로젝트 세션이 권장안대로 정해 진행하고, 정한 것을 목록으로 소유자에게 보고합니다. 권장안이 없는 결정, 소유자가 직접 하기로 된 일(P-05, P-10, P-19의 할 일 1, PG-11의 완료 조건 8, 처음 보는 사람의 관찰, 관문 판정, 공개 결정), 언어의 문법이나 의미를 바꾸는 결정의 72시간 규칙(결정 36, 43)은 그대로입니다.
- 결정의 목록 표에 47을 더하고, 표 아래의 번호 설명을 43~47번으로 고쳤습니다. 결정 27의 대체 관계에 결정 47을 가리키는 문장을 더했습니다.
- 같은 위임을 최상위 `CLAUDE.md`(병합 규칙과 묶음의 병합), `CONVENTIONS.md`의 "브랜치와 병합"과 "변경 조각과 버전 묶음", `docs/work/claude-code.md`(머리말, §0.3의 7, §5.1의 5, §5.4의 병합, §5.6의 3과 5), `docs/work/project-session.md`(머리말, §0의 3, §2.1, §2.2, R-1, B-1)에 적었습니다.
- 번호: 넘긴 내용은 결정 46이었지만 `main`에는 이미 결정 45(C-26)와 46(C-25)이 있어, 넘긴 규칙("번호가 부딪히면 빈 번호로 맞춘다")대로 47로 적었습니다.

#### 약화

세 조건을 채운 PR은 소유자의 승인 없이 프로젝트 세션의 승인으로 병합됩니다. 세 조건 가운데 둘은 작업자가 붙인 요약에 기대므로, 코드를 쓴 세션이 아닌 사람이 병합 전에 PR을 보는 장치가 그 PR에서는 없어집니다. 작업 문서에 권장안이 적힌 소유자 결정도 소유자가 고르기 전에 정해지고, 소유자는 사후에 보고를 받습니다.

### P-03: P-03의 결과: 관문 A·B의 기준, 미달했을 때의 행동, 공개 경로 (PR #58)

프로젝트 세션이 넘긴 P-03(관문 기준과 공개 경로)의 결과(2026-11-25)를 결정 기록과 작업 문서에 넣었습니다. 소유자가 남은 소유자 결정을 작업 문서의 권장안과 후보대로 정해 진행하라고 프로젝트 세션에 맡겼고, 프로젝트 세션이 P-03의 할 일 1~6을 `docs/work/project-session.md`의 후보와 권장안대로 정했습니다. 넘겨받은 P 작업의 결과를 넣는 문서 작업이며(`docs/work/claude-code.md` §2의 12), 검사기, 예시, 안내서, `design.md`는 바꾸지 않았습니다.

- **결정 기록.** `docs/decisions.md`에 "2026-11-25에 소유자가 P-03에서 맡긴 것"을 두고 결정 여섯을 더했습니다. 목록 표와 그 아래 문단에도 48~53번을 적었습니다.
  - 48: 관문 A(형성 연구)의 통과 기준은 후보 셋을 모두 씁니다. 로그 만족 문항 정답률의 바닥(예시값 80%), 확신하며 틀린 응답이 몰리는 오독 유형의 목록, 결함 찾기에서 같은 정보의 한국어 산문보다 뚜렷이 뒤지지 않음입니다. 80%는 작업 문서의 예시값이고 소유자가 형성 연구를 시작하기 전까지 고칠 수 있다고 적었습니다.
  - 49: 관문 A에 미달하면 표기나 학습 자료를 고쳐 한 번 더 하고, 두 번 미달이면 전환 안(51)을 검토합니다.
  - 50: 관문 B(본 실험)는 goethe 표가 같은 정보의 구조화된 한국어 산문보다 심어 둔 결함을 뚜렷이 더 잘 찾고(적중률에서 오경보율을 뺀 값이나 d′), 확신하며 결함 있는 진술을 승인한 비율이 더 낮은지로 판정합니다. 지표, 분석 방법, 효과의 문턱은 본 실험 전에(P-14의 사전 등록에서) 정합니다.
  - 51: 관문 B에 미달하면 goethe를 검토 프로토콜과 질문 생성기(닫힘 검사, 증거 장부, 판별 질문)로 좁히는 결정 기록을 냅니다.
  - 52: 공개 경로는 권장안입니다. 형성 연구(비공개) → 관문 A → "실험" 상태로 공개(P-13) → 공개 모집과 사전 등록으로 본 실험(P-14) → 관문 B. 대안(본 실험까지 비공개)은 버렸습니다.
  - 53: 결과는 어느 쪽이든 기록하고, 공개한다면 부정적 결과도 공개합니다.
  - "누가" 칸에는 여섯 모두 "소유자가 2026-11-25에 권장안대로 정하도록 프로젝트 세션에 맡겼고, 프로젝트 세션이 작업 문서의 후보와 권장안대로 정했다"를 적었습니다. 형성 연구와 본 실험을 시작하기 전에 적은 기록입니다(P-03의 완료 조건).
- **`docs/work/project-session.md`.** P-03 절에 "결과 (2026-11-25)"를 더해 할 일마다 정한 것과 결정 번호를 적었습니다. 다른 절은 고치지 않았습니다.

### P-06: 예시 어휘 commerce.goethe 를 장바구니, 주문서, 주문까지 넓힘(P-06의 첫 부분) (PR #59)

P-06의 첫 부분입니다. 소유자가 2026-11-24에 이커머스 어휘의 우선 영역(장바구니, 주문서, 주문)을 새 어휘 파일이 아니라 기존 예시 어휘를 넓혀 담기로 정하고 넓힌 판의 문안을 확정했고, 2026-11-25에 금액 `total`을 뺐습니다(`docs/decisions.md`의 결정 54). 프로젝트 세션이 넘긴 문안을 그대로 옮겼습니다.

- **예시 어휘 `prototype/commerce.goethe`.** 머리줄, `type` 두 줄, 맨 아래의 주석과 사건 둘은 그대로이고, 그 사이를 넓힌 판으로 바꿨습니다. 엔티티는 재고 `Stock`(줄마다의 수량 한도 `max_per_line`을 더함), 장바구니·주문서·주문이 함께 쓰는 줄 `Line`(옛 `OrderLine`), 장바구니 `Cart`, 주문서 `Checkout`, 주문 `Order`(`checkout`을 더함)입니다. 정의는 `available`, `line_fits`, `line_within_limit`, `all_lines_fit(holder)`, `all_lines_within_limit`, `submittable`, `orders_of`의 일곱입니다.
- **예시 범위 `prototype/small.world`.** 재고 2종, 장바구니 2개, 주문서 3장, 주문 3건입니다. 장바구니 `c1`에 주문서가 둘(`k1`, `k2`)입니다. 주문의 줄은 넓히기 전과 같습니다.
- **기존 기능.** `place_order.goethe`, `place_order_v2.goethe`, `place_order_missing_row.goethe`는 한 글자도 바뀌지 않았습니다. `place_order`의 `check`는 예전과 같은 결과(상태 1232개, 전이 11022개, 불변식 5개, 예시 2개, 행별 시나리오)이고, `test`, `diff`, `monitor`의 출력과 종료 코드도 그대로입니다. 구현(`order_service.py`)은 고치지 않았습니다.
- **시험.** 새 단위 시험 `tests/test_p06_vocabulary.py`(13개)가 넓힌 어휘와 범위가 읽히는 것과, 기존 기능의 `check`, `test`, `diff`가 C-01의 시연 사례와 글자까지 같은 것을 지킵니다. 새 적합성 사례 넷(`p06-world-no-limit`, `p06-world-no-checkout`, `p06-world-unknown-checkout`, `p06-world-cart-state`)이 범위 파일의 새 필드를 지킵니다.
- **시험 자료.** 예시 어휘에서 한 군데만 바꾼 사본 어휘 16개(`c03_a_vocab_*` 2, `c20_f13/commerce_*` 8, `fix_vocab/commerce_*` 4, `fix_diff/commerce_onhand.goethe`, 엔티티 이름만 바꾼 `ticket/commerce.goethe`)를 새 어휘 위에서 같은 한 군데만 바꾼 꼴로 다시 만들었습니다. `small.world`와 견주는 범위 7개(`roomy`, `c20_f13/roomy_b`, `c20_f13/renamed`, `c20_f13/one_order`, `fix_diff/onhand_one_order`, `fix_diff/onhand_three_orders`, `ticket/small.world`)는 새 `small.world`의 사본에 원래의 한 군데만 다르게 두었고, 나머지 범위 4개(`tight`, `c03_unknown_stock`, `c03_world_syntax`, `c06_world_field`)는 가장 작은 꼴(재고마다 `max_per_line`, 장바구니 한 줄, 주문서 한 줄, 주문마다 `checkout`)로 채웠습니다. `c06_world_field`의 일부러 깨뜨린 재고 두 줄은 그대로 두었습니다. 손으로 쓴 장부 둘과 승인 기록 셋의 해시를 새 해시로 바꿨습니다. 단위 시험의 옛 글, 줄 번호, 변이 수(34에서 35)를 새 어휘에 맞췄고, `OrderLine`을 지우던 시험은 `Line`을 지우게 했습니다(단언하던 결과는 같고 오류 글의 엔티티 이름만 `Line`입니다). `test_fix_diff.py`의 `test_unreadable_old_world_after_subject_change_does_not_abort`는 더하는 엔티티의 이름을 `Cart`에서 `Basket`으로 바꿨습니다(예시 어휘에 `Cart`가 생겼으므로). 같은 파일의 `test_subject_written_or_not_is_the_same`은 `Order`를 맨 앞에 옮긴 사본 어휘(`fix_diff/commerce_order_first.goethe`)로 돌립니다. `lifecycle` 머리줄이 대상을 적지 않으면 어휘에서 첫 `one of` 필드를 가진 엔티티가 대상인데, 넓힌 예시 어휘에서는 그 엔티티가 `Cart`여서 예시 어휘 그대로는 이 시험이 건너뛰어지기 때문입니다.
- **바뀐 기대 출력.** 적합성 사례 50개입니다. 해시만 20, 줄 번호 22, `questions` 내용 4, 예시 `small.world`의 줄을 인용하는 글 4입니다. 종료 코드와 판정이 바뀐 사례는 없습니다. `questions`에서는 변이가 34개에서 35개가 되고, 기능이 쓰지 않는 새 정의 `line_within_limit`의 변이 하나가 "이 범위에서 원본과 구별되지 않는 변이"로 나오며, 이미 답한 변이의 이름이 `all_lines_fit`에서 `line_fits`가 됩니다. 질문 수(8개, 9개)는 그대로입니다.
- **문서.** `prototype/demo_output.txt`(5번 `questions`와 9번 `audit`의 해시), `README.md`(변이의 수와 파일 표), `docs/guide-human.md` §10의 범위 인용, `tests/README.md`를 새 어휘에 맞췄습니다. `docs/decisions.md`에 결정 54를 더했습니다.

### P-04: P-04의 결과: 라이선스, 저작권자 표기, 기여 방침, AI 사용 공개 (PR #60)

프로젝트 세션이 넘긴 P-04(라이선스와 기여 방침)의 결과(2026-11-25)를 결정 기록과 작업 문서에 넣었습니다. 라이선스와 기여 방침은 소유자가 권장안대로 정하도록 프로젝트 세션에 맡겨(결정 47) 프로젝트 세션이 작업 문서의 권장안대로 정했고, 예시 명세의 MIT-0, 저작권자 표기, AI 사용 공개는 소유자가 직접 정했습니다. 넘겨받은 P 작업의 결과를 넣는 문서 작업이며(`docs/work/claude-code.md` §2의 12), 검사기, 예시, 안내서, `design.md`는 바꾸지 않았습니다. `LICENSE`와 `NOTICE` 파일, README와 GOVERNANCE의 문장은 넣지 않았습니다. 그것은 C-04의 일입니다.

- **결정 기록.** `docs/decisions.md`에 "2026-11-25에 소유자가 P-04에서 정하고 맡긴 것"을 두고 결정 다섯을 더했습니다. 목록 표와 그 아래 문단에도 55~59번을 적었습니다.
  - 55: 라이선스는 코드와 문서 모두 Apache-2.0입니다. 대안 MIT는 버렸습니다.
  - 56: 사용자가 복사해 갈 예시 명세에는 MIT-0을 따로 줍니다. 작업 문서는 이것을 선례를 확인하지 못한 제안으로 적었습니다.
  - 57: 저작권자는 개인 이름이 아니라 별칭 "The goethe authors"로 표기합니다.
  - 58: 공개 전까지는 외부 기여를 받지 않고, 공개 뒤에는 CLA 없이 받으며 필요하면 DCO 서명을 받습니다.
  - 59: README와 GOVERNANCE에 "설계와 구현에 AI의 도움을 받으며, 결정 기록이 누가 무엇을 얼마나 검토했는지 남긴다"는 한 줄을 두고, 외부 기여자에게도 AI의 도움을 밝혀 달라고 합니다.
  - "누가" 칸에는 55와 58에 "소유자가 2026-11-25에 권장안대로 정하도록 프로젝트 세션에 맡겼고(결정 47) 프로젝트 세션이 작업 문서의 권장안대로 정했다"를, 56, 57, 59에 "사용자가 직접 정했다. 소유자의 답은 프로젝트 세션이 받아 Claude Code 세션에 넘겼다"를 적었습니다. 이유, 버린 대안, 확인 방법, 다시 열 조건은 작업 문서에 적힌 것만 옮기고 없으면 "적지 않음"으로 두었습니다.
- **`docs/work/project-session.md`.** P-04 절에 "결과 (2026-11-25)"를 더해 할 일마다 정한 것과 결정 번호를 적었습니다. 다른 절은 고치지 않았습니다.

### 묶음 전체

작업 문서의 상태 표: P-03 `완료`, P-06 `진행`, P-04 `완료`.

**약화.** 보증이 약해지는 변경입니다.

- 없음(소유자가 정한 위임의 기록): 세 조건을 채운 PR은 소유자의 승인 없이 프로젝트 세션의 승인으로 병합되고, 작업 문서에 권장안이 적힌 소유자 결정은 프로젝트 세션이 정한다(결정 47)

## 0.2.2 (2026-11-25)

변경 조각 7개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### 없음(프로젝트 세션이 넘긴 작업 문서 반영): C-23 뒤의 작업 문서 반영 (PR #43)

프로젝트 세션이 넘긴 내용대로 두 작업 문서(`docs/work/project-session.md`, `docs/work/claude-code.md`)의 본문을 고쳤습니다. 번호 없는 문서 작업이며, 검사기, 예시, `design.md`, `decisions.md`, 안내서는 바꾸지 않았습니다. 결정의 문안은 `decisions.md`의 결정 31~33을 따랐습니다.

- **문법 동결.** 소유자가 2026-11-24에 어휘 문법 제안(`docs/proposals/vocabulary-grammar.md`)을 위해 동결을 푼 것(결정 31)을 `project-session.md` §2.5와 `claude-code.md` §2의 5에 적었습니다. 구문의 채택은 아직이고, §2.4의 절차(새 세션의 비판적 평가)를 거쳐 72시간 뒤에 받아들입니다(결정 36).
- **P-06.** 어휘는 지금 문법으로 먼저 쓰고 제안 문법본은 시험으로 두어 견준다는 것(결정 33), 제안 문법본에 is-a를 넣지 않고 종류의 차이는 열거 필드로 적으며 다시 열 조건은 한 종류에만 있는 필드라는 것(결정 32)을 할 일 3에 적었습니다. 소유자가 2026-11-24에 이커머스 어휘의 우선 영역을 장바구니, 주문서, 주문으로 정한 것도 적었습니다.
- **P-10.** C-20에서 넘어온 둘을 할 일 6으로 더했습니다. 보류로 옮긴 c1·G2의 "같은 저자의 불변식이 질문을 지우는 규칙"(PR #33, #37)과 "승인 기록과 승인 줄의 대조"(PR #37)입니다.
- **`claude-code.md`의 낡은 사실.** 머리말, §5.2 물결 3 행의 메모, §5.6 묶음 지시 표의 메모를 묶음 PR #38(goethe-lang 0.2.0, goethe-playground 0.1.9)의 병합과 C-20의 끝남에 맞췄습니다. §5.2의 C-23 행과 머리말을 C-23(PR #40), 어휘 문법 제안(PR #39), 그 평가(PR #41)의 병합에 맞췄습니다.

### C-22: 안내서를 0.2.0의 검사기에 맞춤(의미 diff의 "동치", 기능 사이의 참조, 출력 예) (PR #45)

`docs/guide-human.md`, `docs/guide-ai.md`의 §2·§6·§9, `README.md`의 머리말을 0.2.0까지 병합된 검사기에 맞췄습니다(`docs/work/claude-code.md`의 C-22). 평가 주기 밖의 문서 정정이며 검사기, 예시, 기대 출력은 바꾸지 않았습니다. 프로젝트 세션이 넘긴 항목 셋(PR #33, #35, #36, #37의 넘길 것)과, 세 문서를 지금 검사기로 다시 돌려 찾은 어긋남을 고쳤습니다.

- **`guide-human.md` §8(의미 diff).** "판정이 '동치'이면 동작도 보증도 그대로입니다. 리팩터링은 이것으로 넘어갈 수 있습니다"를 지웠습니다. 그 대신 0.2.0의 `diff`가 "동치"로 말하는 것(두 진술이 각자의 어휘와 범위로 `check` 통과, 이전 범위와 이전 진술이 받는 사건 안에서 같은 동작, 문장·요구 증거·딸린 절·어휘·범위 파일의 내용이 같음, 예시 충돌 없음)과 말하지 않는 것(범위 밖, 새 진술에만 있는 수신 사건, `observes`의 다른 변경, 동작을 바꾸지 않는 표의 글(`handled by`의 대상, `impossible since`의 근거), 예시의 추가와 삭제, `approved:` 줄, 기능 이름, 불변식이 아닌 문장의 `given`)을 적었습니다. 판정 줄은 처음 맞는 하나만 찍고 예시와의 충돌은 판정 줄에 들지 않으므로(충돌이 있어도 "동치"가 찍히고 종료 코드 1), 판정 줄과 종료 코드를 함께 읽으라고 적었습니다. 새 어휘로 이전 범위를 읽지 못하면 이전 범위에서 탐색하지 않는다는 것도 적었습니다. 출력 예를 지금 출력으로 다시 만들고(자체 검사 절과 판정 줄 포함) `<!-- goethe-output -->` 표지를 달았습니다. 보증의 변화의 "약화"와 "변경"(어휘·범위·`resting`, 항진식으로 바꾼 불변식)을 나눠 적고, 범위만 바꾼 변경이 "변경"으로 나오는 출력 예를 더했습니다. 판정 줄 넷과 종료 코드를 적었습니다.
- **`guide-human.md` §6, §7.** 감사의 출력 예(`tested 77109 cases`)와 판별 질문의 출력 예(`질문 1 / 2`, 변이 줄의 끝)를 지금 출력(`135835 cases`, `질문 1 / 8`)으로 다시 만들고 표지를 달았습니다. 증거 표에 걷지 않은 `test`, 위반이 관측된 로그, `assumed`의 "신뢰"를 적고, 감사가 장부의 실행을 다시 돌린다는 것, 승인 기록 `<기능>.approval`, 기각한 변이와 비활성 문장의 보고를 적었습니다.
- **`guide-human.md` §3, §4, §9, §10, §11, §12.** 절의 순서를 검사기가 강제하지 않는다는 것, `impossible since`의 근거는 있는지만 본다는 것, `handled by`와 `given`에서 검사기가 꼴과 자기 참조를 본다는 것(`given`은 불변식의 것만), 사람이 쓰는 승인 기록, 연습을 폴더째 복사한 곳에서 하라는 것(장부가 기능 이름마다 기록됨), 연습 6에서 미달이 되는 문장, 연습 4의 질문 수(2개에서 3개 → 8개에서 9개), 연습 5에서 `diff`가 보이는 자체 검사의 실패, 지금 하지 못하는 것(주문과 재고 도메인에 묶임 → 엔티티는 어휘에서 읽되 남은 한계, 횟수의 포화, 기능 사이의 검사, "동치"의 범위)을 고쳤습니다.
- **`guide-ai.md` §6.** "둘 다 검사기가 확인하지 않으므로 보고서에 적는다"를, 검사기가 `handled by`와 불변식의 `given`의 꼴과 자기 참조는 확인하고 대상이 있는지는 보지 않는다로 고쳤습니다. `impossible`의 근거로 든 문장은 있는지만 보고 탐색은 모든 가정과 타이머 아래에서 한다는 것으로 고쳤습니다.
- **`guide-ai.md` §2, §9.** §2의 표에 `policy`와 승인 기록, 증거 장부의 행을 더했습니다(§3과 §8의 금지 목록과 같음). §9의 보고 양식의 "검사가 닿지 않는 곳"에 §8의 표가 그곳에 적으라고 하는 포화된 사건과 비활성 문장의 줄을, "검사 결과"에 질문과 기각한 변이, 승인 기록의 줄을 더했습니다.
- **`README.md`의 서술.** 머리말에 엔티티와 필드를 어휘에서 읽는다는 것을, "언어 개요"에 절의 순서를 강제하지 않는다는 것을, "구현 언어"에 구현이 이미 별도 프로세스에서 돈다는 것을 고쳐 적었습니다.

### 없음(프로젝트 세션이 분배한 검사기 수리): 어휘의 숨은 기본값과 읽히지 않던 글의 수리(P-06 전, 문법 동결 안의 버그 수정) (PR #46)

어휘 문법 제안의 평가 보고서 `docs/reviews/2026-11-24-proposal-vocabulary-grammar.md`의 발견 2, 3, 12와 "소유자가 내릴 결정" 2번의 앞부분을 반영했습니다. 소유자가 2026-11-24에 그 권고를 채택했고(`docs/decisions.md`의 결정 38), 이 수리는 새 구문 없이 지금 어휘에 적힌 글을 읽는 버그 수정입니다(결정 35의 예외). 예시 어휘 `commerce.goethe`, 기존 예시와 시연(`demo_output.txt`)은 한 글자도 바꾸지 않았고 그대로 통과합니다.

- **(가) 정의의 결과 타입.** `define <이름>(<인자>) : <결과 타입>`의 결과 타입을 읽어 본문의 종류와 견줍니다. 수 타입(`Count`, 어휘가 `integer`나 `decimal`로 선언한 타입)이면 본문이 수, `yes or no`면 조건, 그 밖이면 수도 조건도 아닌 값이어야 하고, 맞지 않으면 새 오류 `define-result`(종료 코드 2)입니다. 인자의 이름이 엔티티의 소문자 이름이면 그 엔티티로 읽어 `stock.on_hand` 같은 경로의 종류를 알고, 다른 정의를 부르는 본문은 그 정의의 결과 타입을 따릅니다. 결과 타입을 적지 않았거나 본문의 종류를 알 수 없으면 예전처럼 견주지 않습니다. 보고서의 M4, 실험 e5입니다.
- **(나) 어휘의 owner.** 어휘의 머리줄에 적은 `owner:`가 `human`이 아니면 새 오류 `vocabulary-owner`입니다. 값이 비었거나 둘째 `owner:`가 `human`이 아니어도 오류입니다. `owner:`를 적지 않은 어휘(시험 자료의 `BadEffect`, `BadList`, `NoEnum`)는 예전처럼 읽습니다. 소유자가 이 PR에서 정했습니다. M2, 실험 e6입니다.
- **(다) 숨은 기본값을 없앰.** 어휘가 선언하지 않은 `Stock`과 `OrderLine`(`ir.PRELUDE`)과, 목록 필드가 없는 대상 엔티티의 `lines : list of OrderLine`을 검사기가 더는 두지 않습니다. 식의 파서도 어휘가 선언하지 않은 목록 필드 `lines`를 알지 않습니다(어휘 없이 만든 파서의 `LEGACY_NAMES`는 그대로). 그래서 재고가 없는 어휘의 기능에 쓴 `stocks`는 "알 수 없는 이름"이고, 목록 필드가 없는 엔티티의 `A x 1` 항목은 "범위에 없는 재고"가 아니라 목록 필드가 없다는 `world-field` 오류입니다. 구현에 넘기는 범위(`world["entities"]`, `world["stocks"]`, `world["orders"]`)는 예전과 같습니다. 발견 2, 실험 x2입니다.
- **(라) 둘째 effect: 줄.** 사건 아래의 둘째 `effect:` 줄이 첫째를 말없이 덮던 것을 새 오류 `effect-twice`로 바꿨습니다. 사건은 버리지 않으므로 같은 어휘의 다른 오류와 함께 보입니다. 발견 12, 실험 x1입니다.
- **진단.** 새 코드 셋(`define-result`, `vocabulary-owner`, `effect-twice`)을 레지스트리의 `syntax` 구역에 올렸습니다. 모두 §8 표의 "사람이 쓰는 어휘나 범위 파일을 읽지 못한다" 행(`human-file`, 늘 사람에게 물음)에 묶이고, `docs/guide-ai.md` §8의 생성 구간을 다시 만들었습니다.
- **안내서.** `docs/guide-ai.md` §5에서 "어휘가 `Stock`이나 `OrderLine`을 선언하지 않으면 검사기는 예전의 주문 접수 꼴을 둔다"를 지우고, 선언한 것만 있다는 것, 사건마다 효과 하나, 결과 타입의 대조, `owner`를 적었습니다.
- **결정 기록.** `docs/decisions.md`에 결정 38을 더하고, 문법 동결의 결정 35와 동결을 푼 결정 31에서 서로 링크했습니다.
- **시험.** 새 적합성 사례 아홉 개(`fix-vocab-*`)가 있습니다. 여덟 개는 보고서의 실험 x1, x2(두 기제), e5, e6과 x1, e5, e6의 `--json` 판을 고정하고, 나머지 `fix-vocab-json-effect-item`은 `effect-target`의 "목록의 항목" 이유를 지킵니다. 고정 자료는 `tests/fixtures/fix_vocab/`에 있습니다. 새 단위 시험 `tests/test_fix_vocab.py`(28개)는 수리 전에 먼저 썼고, 그때 쓴 24개 가운데 18개가 수리 전에 실패했습니다. 나머지 넷은 수리 뒤의 검토에서 더했습니다. 결과 타입 `one of …`가 어휘의 열거값을 늘리지 않는 것, `yes  or no`처럼 빈칸 수가 다른 결과 타입, 빈 `owner:`, 머리줄의 둘째 `owner:`를 봅니다.
- **바뀐 기대 출력.** `c06-json-effect-target` 하나입니다. 그 어휘 `BadEffect`는 목록 필드를 선언하지 않는데, `effect: line quantity increases by 1`이 예전에는 끼어든 `lines`로 읽혀 "효과로 목록의 항목을 바꿀 수는 없습니다"였고 이제는 "효과의 대상이 어휘에 선언된 수 필드가 아닙니다"입니다. 코드(`effect-target`), 종료 코드, 자리는 그대로입니다. 소유자가 이 PR에서 다시 만들기를 승인했습니다. 단위 시험 `test_c06_domains.py`의 `test_fallback_stock_without_effects`는 없앤 동작을 지키던 시험이어서, 같은 어휘가 이제 오류라는 `test_no_fallback_stock`으로 바꿨습니다.

#### 이전 평가의 실험을 다시 돌린 결과

보고서의 실험을 이 브랜치의 사본에서 다시 돌렸습니다(보고서의 "사실 주장의 재현" 표와 x1~x3).

| 실험 | 수리 전 | 수리 뒤 | 발견 |
| --- | --- | --- | --- |
| e5 결과 타입 `: Count` | 통과 | `define-result`, 종료 코드 2 | M4 닫힘 |
| e6 `owner: robot` | 통과 | `vocabulary-owner`, 종료 코드 2 | M2 닫힘 |
| x1 둘째 `effect:` 줄 | 기능의 `[L1]`, `[I2]` 따위로 실패 | `effect-twice`, 종료 코드 2 | 발견 12의 첫째 부분 닫힘 |
| x2 재고 없는 어휘의 재고 불변식 | 공허하게 통과 | "알 수 없는 이름: stocks", 종료 코드 2 | 발견 2의 `PRELUDE` 부분 닫힘 |
| x2 목록 필드 없는 엔티티의 `A x 1` | "범위에 없는 재고 A" | 목록 필드가 없다는 `world-field` | 발견 2의 `lines` 부분 닫힘 |
| 기준선, e1a, e1b, e2, e3a~e3d, e4a~e4d, x3 | 보고서와 같음 | 같음 | 이번 범위 밖 |

열린 채로 남은 것은 소유자가 아직 정하지 않은 것입니다. e2(`Skuu`가 통과, M1), e3b(`since Nowhere.I1`이 통과, M5), e4a와 e4b(목록의 개수와 `unique by`, M3), e1a와 e1b(M7), 쓰이지 않는 `Money`(M6), e4c(경계의 뜻), e3d((다)의 구조), 발견 12의 나머지 둘(범위의 `A x 2` 꼴, 출력 머리줄의 "주문", "재고")입니다. x2의 머리줄도 그대로 "주문 2개, 재고 0종"입니다.

### 없음(프로젝트 세션이 지시한 결정 평가): "기능 파일의 절 순서를 검사기가 강제한다" 결정의 비판적 평가 (PR #47)

새 평가 보고서 `docs/reviews/2026-11-24-decision-section-order.md`를 더했다. 소유자가 2026-11-25에 내리려는 결정 "기능 파일의 절 순서를 검사기가 강제한다"를 결정 36(`docs/decisions.md`)과 `docs/work/project-session.md` §2.4의 절차대로, 결정을 제안한 세션과 다른 새 세션이 반대 근거부터 찾아 평가한 것이다. 대상은 goethe-lang 0.2.1, `main`의 커밋 `3b7cc58`(쌓인 조각 넷)이다. 검사기, 안내서, 예시, 시험 자료, 설계 문서는 고치지 않았고 발견도 고치지 않았다. 판정은 권고이고 결정은 소유자가 한다.

- 지금의 동작을 사본에서 확인했다(실험 s1~s8). 절을 27가지로 늘어놓아도 check는 모두 종료 0이고 원본과의 `diff`는 "동치"다. 같은 절을 두 번 쓰면(`always`를 나눠 그 사이에 `within`) 검사기가 조용히 합쳐 통과시킨다. 순서만 바꾼 승인된 진술은 `diff`가 "동치"라 하는데 승인 해시와 장부는 변경으로 쳐서 감사가 실패한다. 절 누락은 check, test, diff에서만 잡히고 questions, monitor, audit는 그대로 돈다.
- 저장소의 기능 파일 91개와 문서 속 기능 글 11개가 모두 정해진 순서다. 준비 단계의 AI 왕복 측정에서도 남은 최종 판 여섯(다섯은 첫 초안)이 모두 순서를 지켰지만, 같은 계열의 모델이 견본을 보며 쓴 것이어서 빈도의 근거는 되지 못한다고 적었다.
- 사본의 검사기에 순서와 겹침의 규칙을 넣어 전체 검사를 돌렸다(실험 i1). 기존 기대 출력은 하나도 바뀌지 않았고, 새 코드의 JSON 적합성 사례를 요구하는 단위 시험 하나와 `site/`의 재생성만 걸렸다.
- 발견 10개를 심각도와 근거의 종류와 함께 적고, 대안 여섯(지금대로, 주의 줄, 포매터, 겹침만 금지, 순서만 강제, 자리 강제)과 되돌리는 비용을 견줬다. 권고는 강제하되 문안을 "아홉 절은 각각 한 번, 이 순서로"로 고치고 처음부터 오류로 두는 것이다. check·test·diff는 닫힘 검사(종료 1)에서 보이고, questions·monitor·audit는 여섯 명령이 함께 쓰는 `lint.load`의 판정으로 멈춘다. 약속은 절의 자리까지이고, 절 안의 문장 순서는 여전히 `diff`의 "동치"와 해시의 변경이 갈리는 자리로 남는다고 적었다. 둘째 안은 겹침만 금지하는 것이다. 정할 세부(정확한 순서, 코드 `section-order`와 `section-twice`와 그 문안, 진단표의 새 행, `examples`와 `policy`의 자리, 승인 줄)와 소유자가 내릴 결정 7개를 실었다.
- 초안을 같은 세션이 띄운 반박 검토 한 갈래로 다시 대조하고 그 지적을 반영했다.

### P-19: P-19의 소유자 결정과 2026-11-25의 그 밖의 소유자 결정, 새 작업 PG-11·PG-12·C-25~C-27 (PR #48)

프로젝트 세션이 넘긴 소유자 결정(2026-11-25)을 결정 기록, 두 작업 문서, 안내서에 넣었습니다. 넘겨받은 P 작업의 결과를 넣는 문서 작업이며(`docs/work/claude-code.md` §2의 12), 검사기, 예시, 적합성 사례, `design.md`는 바꾸지 않았습니다.

- **결정 기록.** `docs/decisions.md`에 결정 여덟을 더했습니다.
  - 39: playground의 활자. 조판된 진술은 고정폭(Goethe Mono), 산문은 왼쪽 맞춤, 나머지는 기본값입니다.
  - 40: playground의 순서. 설계 문서 13절 2번의 대안 나(3단계 바로 뒤에 6단계, 책은 그 뒤)입니다.
  - 41: 새 작업 "새 어휘 틀". 빈 도메인에서 시작하는 틀과 어휘만 넣어도 도는 검사와 피드백까지이고, AI의 제안 블록은 넣지 않습니다. 꼴, 공수, 자리는 Claude의 권고이고 소유자가 확인하지 않았다고 적었습니다.
  - 42: playground 2단계의 일반화 단계 A(C-06)가 가져온 동작 변경을 받아들입니다. 받아들인 것은 `CHANGELOG.md` 0.1.12와 PR #17이 적은 실제 변경입니다. 설계 5.1절의 예측과 다른 곳(범위 파일의 `order d1: -`를 계속 받음, G9 일곱째가 경고가 아니라 오류)을 C-06 전(`26c7ecd`), C-06 병합(`2838140`), 지금(`3b7cc58`)의 검사기 사본에서 다시 돌려 확인해 적었습니다. 그 설계 문서 10절 2단계의 산출물 "`decisions.md`의 동작 변경 항목"이 이것입니다.
  - 43: 결정 36의 72시간은 평가 보고서가 `main`에 병합된 시각부터 셉니다. 어휘 문법 제안의 평가(PR #41)는 2026-11-24 06:08:08 UTC(15:08:08 KST)에 병합되었으므로, 그 제안의 구문은 2026-11-27 06:08:08 UTC(15:08:08 KST)부터 받아들일 수 있습니다. 결정 36에서 43으로 링크했습니다.
  - 44: P-20의 선행을 P-19의 할 일 2·3(정해짐)으로 좁힙니다(PR #48의 남은 질문 10의 권고를 소유자가 채택).
  - 45: C-26(PR #49). 한 사건을 제약하는 가정은 모두 함께 적용합니다. 함께 깨지면 그 사건은 깨진 문장들이 적은 횟수 가운데 가장 큰 만큼 내보내고, `drop`이 섞인 짝은 함께 깨질 수 있는지와 상관없이 읽을 때의 오류입니다. 그 PR의 남은 질문 3(약화로 적을지)은 열린 채입니다.
  - 46: C-25(PR #50). 의미 `diff`에서 예시의 삭제와 `impossible`로 끝나던 칸이 다른 끝이 된 것은 약화, 나머지 글의 차이는 변경, `approved:`를 되돌린 것은 참고, 어휘와 범위를 함께 바꿔 이전 범위에서 탐색하지 못하면 오류(종료 코드 1)입니다.
  - 같은 날 소유자가 PR #48의 남은 질문 가운데 다섯을 정했습니다. 41의 꼴(검사기를 고치지 않고 읽기 전용 뼈대와 함께 check를 돌림)과 자리(PG-11은 2단계 뒤 PG-05 앞, PG-12는 그 바로 뒤, 둘 다 P-20을 거치지 않음), 42의 범위를 C-06의 실제 변경으로 읽은 것이 맞다는 것(해석이라는 표시를 지움), 39는 견본을 찍은 그림으로 두 후보를 나란히 보고 정했다는 것입니다. 43에 C-27의 평가 보고서(PR #47)의 병합 커밋 `579c9ee`의 시각 2026-11-25 02:00:56 UTC(11:00:56 KST)와, 그 결정을 할 수 있는 2026-11-28 02:00:56 UTC(11:00:56 KST)를 적었습니다.
- **`docs/guide-ai.md` §6.** `given`은 불변식에만 적고, 기대는 문장이 여럿이면 쉼표로 이어 한 줄로 적는다는 쓰기 규칙을 더했습니다(PR #45의 남은 질문 2). 검사기는 고치지 않았습니다. 지금 검사기가 쉼표로 나눈 항목마다 꼴과 자기 참조를 보고, 두 줄로 적으면 앞 줄이 버려지거나 다음 줄이 본문에 붙어 해석 오류가 난다는 것을 사본에서 확인했습니다.
- **`docs/work/claude-code.md`.**
  - 새 작업 PG-11(새 어휘 틀)과 PG-12(작업실 0의 낡은 글과 diff의 틀린 자리)를 상태 표, §4, §5.2, §5.3, §5.5에 더했습니다. 둘 다 선행은 끝났고 자리는 소유자가 정합니다(권고: PG-11은 PG-05 앞, PG-12는 그 바로 뒤).
  - 새 작업 C-25(`diff`의 구멍 셋 수리), C-26(한 사건을 제약하는 가정 둘의 수리), C-27(절 순서를 검사기가 강제하는 결정의 평가)을 같은 자리에 더했습니다. PR #45의 "검사기에서 찾은 것" 1~4와 남은 질문 3이고, 소유자가 골랐습니다.
  - 결정 40에 맞춰 PG-05~PG-09의 차례를 PG-05, PG-08, PG-06, PG-07, PG-09로 바꾸고, PG-06의 선행을 PG-08로, PG-05의 선행에서 P-19를 뺐습니다. PR #44가 넘긴 `compare()`의 일(직전 판의 어휘와 범위를 따로 실음)은 PG-08에 두었습니다.
  - §2의 5에 결정 43과 어휘 문법 제안을 받아들일 수 있는 시각을 적었습니다.
- **`docs/work/project-session.md`.**
  - 머리말을 지금 상태에 맞췄습니다. C-23이 병합되어 P-02~P-04와 P-21이 열렸고, 지금 바로 시작할 수 있는 것은 P-02~P-06과 P-21입니다.
  - P-19에 "결과 (2026-11-25)"를 더했습니다. 닫힌 것은 할 일 2, 3, 4와 새 작업이고, 남은 것은 할 일 1(1단계의 완료 조건 7) 하나입니다. 상태 칸은 바꾸지 않았습니다.
  - §2.4와 §2.5에 72시간의 기산(결정 43)과 어휘 문법 제안을 받아들일 수 있는 시각을 적었습니다.
  - P-06의 할 일 3, 산출물, 완료 조건에 두 문법의 비교 문서(`docs/proposals/` 아래, 권하는 이름 `vocabulary-grammar-comparison.md`)를 넣었습니다(결정 33).
  - P-10에 할 일 7을 더했습니다. `CHANGELOG.md` 0.2.0의 선별 표가 P-10에 둔 둘(보증만 약해지는 변경을 묻는 방법, 기록이 없는 승인 줄의 주의)입니다.
  - "다음 평가 주기의 선별 후보" 절을 두고 PR #45의 "검사기에서 찾은 것" 5~8을 적었습니다. 6.1절의 playground 표와 단계 0의 작업 목록을 맞췄습니다.

- **저장소 최상위의 `CONVENTIONS.md`와 `CLAUDE.md`.** Actions의 `changes.yml`이 러너를 받지 못하는 동안에는 PR 규칙 검사의 완료 기준을 로컬의 `pr-check` 통과로 대신한다고 적었습니다(2026-11-25, 소유자 결정). 2026-11-23의 실행 #63부터 PR #42~#46까지 모든 실행이 단계 0개로 끝났고, 작업의 주석은 계정의 결제나 지출 한도 때문에 작업이 시작되지 않았다고 적습니다. **약화**: 그동안 코드를 쓴 세션이 아닌 쪽이 PR 규칙을 확인하는 장치가 없습니다. `CONVENTIONS.md`의 "약화" 항목에도 적었습니다.

### C-26: 한 사건을 제약하는 가정과 타이머를 모두 함께 적용(PR #45의 "검사기에서 찾은 것" 4번, 문법 동결 안의 버그 수정) (PR #49)

PR #45 본문의 "프로젝트 세션에 넘길 것 > 검사기에서 찾은 것" 4번을 고쳤습니다. 소유자가 2026-11-25에 지금 고치기로 선별했습니다. 새 구문은 없고, 이미 적힌 가정과 타이머를 빠짐없이 읽는 버그 수정입니다. 예시(`place_order.goethe`와 그 밖의 `prototype/` 파일), 시연(`demo_output.txt`), playground 틀의 견본, 기존 적합성 사례 180개의 기대 출력은 한 글자도 바뀌지 않았습니다. 저장소의 기능 파일 94개 가운데 한 사건을 둘 이상이 제약하는 것은 이 수리의 고정 자료 셋뿐입니다.

- **무엇이 틀렸나.** 검사기는 사건마다 그 사건을 제약하는 가정이나 타이머를 하나만 적용했습니다(`model.py`의 `constraint_for`, 적힌 순서로 마지막 것). 그래서 `place_order.goethe`에 `A3 PaymentApproved: only after PaymentRequested, at most 2 in total`을 더하면 A1이 말없이 빠져 10행의 `impossible`이 도달 가능해졌고, 타이머 T1의 사건을 가정으로 더 좁히면 그 가정이 빠졌습니다. 한 사건에 타이머 둘을 걸면 적힌 순서에 따라 결과가 갈렸습니다. 경고도 없었습니다.
- **함께 적용.** 이제 한 사건에 걸린 가정과 타이머를 모두 적용합니다(`Model.constraints_for`, `Model.broken`, `Model.allowed`). 탐색에서 그 사건은 모두가 지켜질 때만 일어나고, 타이머 탈출과 기한의 검사도 타이머 사건을 다른 가정과 함께 봅니다. 하나라도 깨지면 가정을 깬 사건입니다.
- **함께 깨졌을 때의 동작.** 깨진 문장마다의 `if broken` 동작을 모읍니다. 같은 사건은 깨진 문장들이 그것을 적은 횟수 가운데 가장 큰 만큼 내보냅니다(A1과 A3이 모두 `emit Alert`이면 `Alert` 하나). 적힌 순서와 무관하고, 문장 하나만 깨지면 예전과 같습니다. 걸음의 설명에는 깨진 문장을 모두 적습니다(`가정 A1, A3 위반으로 처리`). `monitor`는 깨진 문장마다 발견 하나를 냅니다. 예전에는 마지막 문장만 보아 A1의 위반을 놓쳤습니다.
- **함께 적용할 수 없는 조합.** 한 사건에 `drop`이 있는 문장과 없는 문장이 걸리면 함께 깨졌을 때 사건을 버릴지 표대로 처리할지 정할 수 없습니다. 이것은 새 오류 `broken-conflict`(종료 코드 2)입니다. 기능 파일을 읽을 때 나므로 `check`, `test`, `questions`, `monitor`, `diff`가 모두 멈추고, 한쪽을 말없이 고르는 명령은 없습니다. 맞지 않는 짝마다 오류 하나이고, 자리는 파일에서 뒤에 적힌 문장의 `if broken` 줄(타이머면 그 줄)입니다. `if broken`이 없거나 비어 있는 문장은 세지 않고 닫힘 검사의 `no-if-broken`에 맡깁니다.
- **진단.** `broken-conflict`를 레지스트리의 `syntax` 구역에 올리고 §8 표에 새 행("깨졌을 때의 동작이 맞지 않습니다", 할 일: 그 사건에 걸린 문장들의 `drop`을 맞춘다, 금지: `opaque-assumption`, 사람에게 물음: 할 일에 적힌 경우)을 더했습니다. `docs/guide-ai.md` §8의 생성 구간을 다시 만들었습니다.
- **안내서.** `docs/guide-ai.md` §4(형식의 규칙)에 한 사건을 여럿이 제약할 때의 뜻과 `drop`을 맞추는 규칙을, §7(구현의 계약)에 함께 깨졌을 때 구현이 돌려줄 것을 적었습니다. `docs/guide-human.md` §4의 `only after` 행에 "한 사건에 가정이나 타이머가 여럿 걸려 있으면 모두 지켜져야 그 사건이 일어납니다"를 더했습니다.
- **시험.** 새 단위 시험은 `tests/test_fix_assume.py`(18개)입니다. 처음 13개는 수리 전에 먼저 썼고, 그때 9개가 실패했습니다. 그 뒤 수리하면서 타이머 둘의 시험 하나를 더했고, 수리를 검토하며 찾은 세 가지를 지키는 시험 넷을 더했습니다. 셋은 내보낼 사건이 문장 순서에 따라 달라지던 것, 비어 있는 `if broken:`을 충돌로 세던 것, 짝을 첫 문장하고만 견주던 것입니다. 수리 전의 사본(`main` `3b7cc58`)에서 18개를 돌리면 13개가 실패합니다. 통과하는 다섯은 지키는 시험입니다. 원본 진술, 문장 순서를 바꿔도 같음, `drop`이 같으면 충돌이 아님, `if broken`이 없거나 비어 있으면 닫힘 검사가 짚음입니다. 새 적합성 사례 다섯 개(`fix-assume-*`)가 출력째로 고정합니다. 고정 자료는 `tests/fixtures/fix_assume/`에 있습니다.

| 입력 | 수리 전 | 수리 뒤 |
| --- | --- | --- |
| `two_assumptions.goethe`(A1 뒤에 PaymentApproved의 A3, drop) | 상태 4760개, "lifecycle #10 은 impossible 이라고 했지만 도달할 수 있습니다", 종료 코드 1 | 상태 1232개(원본과 같음), 통과, 종료 코드 0 |
| 같은 진술에서 A3을 A1 앞에 둠 | 통과(A1이 마지막이라 A1만 적용) | 통과(둘 다 적용) |
| `timer_and_assumption.goethe`(T1의 PaymentTimeout을 `only after OrderConfirmed`로 좁히는 A3) | 통과(A3이 빠짐) | `AwaitingPayment`에서 타이머가 걸려 있지 않다는 오류 둘과 E2의 충돌, 종료 코드 1 |
| `PaymentTimeout`에 타이머 둘(T1, 그리고 `only after OrderConfirmed`의 T2) | T2를 뒤에 두면 타이머 탈출 오류, 앞에 두면 T2가 빠져 통과 | 어느 순서든 타이머 탈출 오류, 종료 코드 1 |
| `drop_conflict.goethe`(A1은 drop, A3은 drop 없음) | 충돌을 알리지 않고 A3만 적용해 상태 4760개, "lifecycle #10 은 impossible 이라고 했지만 도달할 수 있습니다", 종료 코드 1 | `broken-conflict`, 종료 코드 2 |
| `monitor`의 `log_two_broken.jsonl` | A3의 위반 하나와 t=6의 "진술에 없는 출력 Alert(o1)". A1의 위반 둘을 놓침 | A1의 위반 둘과 A3의 위반 하나 |
| `test two_assumptions.goethe --impl order_service.py` | check 실패로 대조하지 않음 | 통과(구현은 깨진 승인을 버리고 `Alert` 하나) |

### C-25: 의미 diff의 "동치"가 보지 못하던 구멍 셋의 수리(문법 동결 안의 버그 수정) (PR #50)

PR #45(C-22)가 "프로젝트 세션에 넘길 것 > 검사기에서 찾은 것" 1~3으로 적은 `diff`의 구멍 셋을 고쳤습니다. 소유자가 2026-11-25에 셋 다 고치기로 선별했습니다. 새 구문은 없고 지금 진술에 적힌 글을 견주는 버그 수정입니다. 예시(`place_order.goethe`, `place_order_v2.goethe`, `commerce.goethe`, `small.world`)와 시연(`demo_output.txt`)은 그대로이고, 시연의 `diff` 출력도 한 글자도 바뀌지 않았습니다.

- **(1) 판정 줄과 예시의 충돌.** 판정 줄이 예시와의 충돌을 보지 않아, 충돌이 있어도 "판정: 동치"를 찍고 종료 코드 1로 끝났습니다. 이제 약화, 달라진 동작이나 보증, 자체 검사의 실패 다음 차례로 충돌을 보아 "사람이 이전에 답한 예시와 충돌해 동치를 판정하지 않습니다 (E3)"를 찍습니다. 판정이 "동치"이면 종료 코드는 늘 0입니다. 새 진술의 자체 검사가 이전 예시와 번호, 사건열, `expect`가 같은 예시를 건너뛰는 것은 어휘와 범위가 모두 그대로이고 동작을 견줄 수 있을 때로 좁히고, 번호가 아니라 그 셋으로 골라 번호만 같은 다른 예시는 건너뛰지 않습니다. 그때 건너뛴 예시는 같은 글을 같은 어휘로 읽어 같은 범위의 충돌 절에서 돌고, 충돌은 이제 판정 줄과 종료 코드에 듭니다. 예전에는 범위만 그대로이면 건너뛰어서, 어휘가 바뀌어 같은 글의 예시가 새 어휘로 다르게 읽히면(이전 어휘에만 있던 엔티티의 복수형 따위) 새 진술의 `check`가 그 예시에서 실패해도 어디에도 나오지 않았습니다. 판정 줄을 만드는 일은 `diff.verdict`로 떼었습니다.
- **(2) 동작을 바꾸지 않는 글.** 동작의 비교가 보지 않던 글을 견주어 보증의 변화에 보입니다.
  - 생애 주기 표의 칸(상태, 사건)마다 끝을 견줍니다. 두 쪽 모두 `ignored`, `impossible since`, `handled by`로 끝나는 칸에서 `handled by`의 대상, `impossible since`의 근거, `ignored`와 `handled by` 사이가 바뀌면 새 진단 `ending-changed`("변경  lifecycle #8: Paid 에서 Cancel 의 끝이 바뀌었습니다: handled by RefundOrder → handled by Refunds")입니다. `impossible since`로 끝나던 칸이 다른 끝(전이 행 포함)이 되면 `impossible-removed`("약화", 종료 코드 1), 거꾸로 새로 `impossible since`가 되면 `impossible-added`("강화")입니다. 그런 칸은 가정 때문에 도달하지 않아 동작의 비교에 나오지 않고, 도달 가능한 칸과 함께 쓴 행으로 옮기면 `check`의 공허함에도 걸리지 않습니다. 전이 행과 `ignored`·`handled by` 사이를 오간 칸은 예전처럼 동작으로만 견줍니다(도달하면 동작이 다르므로). 칸마다 견주므로 행의 번호를 바꾸거나 행을 나눠도 칸의 끝이 같으면 나오지 않고, 같은 두 행 사이의 같은 변경은 한 줄로 묶습니다. `impossible since`의 근거는 적은 차례를 빼고 봅니다.
  - `observes`의 `received`, `emitted`, `state` 목록, 생애 주기의 대상(어휘에 묶인 대상이어서 머리줄에 적지 않아도 같음), 기능의 이름과 `uses`는 `clause-changed`의 "변경"입니다(`observes: state 이(가) 바뀌었습니다: …`).
  - `approved:` 줄은 승인하는 쪽으로 바뀌면 `clause-changed`의 "변경"이고, `unapproved`로 되돌린 것은 새 진단 `approval-reset`("참고")이어서 판정에 세지 않습니다. 진술을 고치면 `approved:` 줄을 `unapproved`로 되돌리라고 `guide-ai.md` 1절이 시키므로, 그것까지 "변경"으로 세면 AI가 고친 진술은 리팩터링이라도 "동치"가 될 수 없습니다. 이 진단은 §8 표에 새 행(`approval-reset`)을 두었습니다.
  - 예시는 문장처럼 견줍니다. 지우면 `statement-removed`의 "약화"(종료 코드 1), 더하면 "추가", 사건열을 바꾸면 "변경", `expect`를 바꾸면 `clause-changed`의 "변경"입니다. 예시의 번호만 바꿔도 지우고 더한 것으로 보입니다.
  - 같은 번호의 문장이 다른 절로 옮겨 가면 새 진단으로 보입니다. 가정·타이머·불변식·기한을 `delegated`나 `outside`로 옮기면 `statement-moved-out`("약화", 종료 코드 1. 금지되는 수리 `move-out`), 거꾸로는 `statement-moved-in`("강화"), 그 밖(가정과 타이머 사이, `delegated`와 `outside` 사이)은 `statement-moved`("변경")입니다. 예전에는 글과 요구 증거가 같으면 절이 바뀌어도 "동치"였습니다(둘째 검토가 찾은 것).
  - 예시는 같은 번호의 다른 문장과 짝짓지 않습니다. 번호가 겹쳐도(`check`는 주의만 냅니다) 하나가 다른 하나를 덮지 않습니다. 뒤에 나온 것은 `<번호> (<절> <n>번째)`의 이름으로 견줍니다. 처음 수리에서는 예시를 문장과 한 이름표에 넣어, 예시의 번호가 불변식 I5와 같으면 I5의 약화가 가려져 "동치", 종료 코드 0이었습니다(수리 전의 `main`은 "약화"로 보였으므로 처음 수리가 만든 회귀입니다. 독립 검토가 찾았습니다). 같은 번호의 문장끼리 뒤의 것이 앞의 것을 덮던 것(수리 전부터)도 함께 고쳤습니다.
  - §8 표의 `약화` 행(`weakened`)의 금지되는 수리에 "사람이 답한 예시를 고치거나 지운다"(`edit-examples`)를 더했습니다.
- **(3) 어휘와 범위를 함께 바꿔 감춘 실패.** 범위가 바뀌면 새 진술을 이전 범위에서도 탐색하는데, 새 어휘로 이전 범위를 읽지 못하면 이 탐색을 건너뛰어, 어휘와 범위를 함께 바꿔 범위를 줄이면 실패를 감출 수 있었습니다(종료 코드 0). 이제 그때 자체 검사에 새 진단 `old-world-unexplored`("범위가 바뀌었는데 새 어휘로 이전 범위를 읽지 못해 새 진술을 이전 범위 small.world 에서 탐색하지 못했습니다 …", 오류)가 나오고 종료 코드 1입니다. 새 어휘로 이전 범위는 읽었지만 생애 주기 대상의 인스턴스가 달라져 동작을 견주지 못한 경우에는, 읽은 이전 범위에서 새 진술을 탐색합니다(예전에는 탐색하지 않았습니다). 그 범위를 새 어휘로 탐색하지 못하면(이전 어휘로는 보지 않던 개체가 재고에 없는 품목을 담는 따위) 멈추지 않고 같은 `old-world-unexplored` 오류로 남깁니다. §8 표에 행 `unexplored`(늘 사람에게 물음)를 더했습니다. 할 일은 어휘의 변경과 범위의 변경을 나눠 `diff`를 따로 돌리는 것이고, 나눌 수 없으면 새 범위가 이전 범위의 개체를 모두 담는지 사람이 확인합니다.
- **결과의 꼴.** `--json`의 키는 더하지 않았고 `format`은 3 그대로입니다. 새 진단은 `guarantees`(`ending-changed`, `impossible-removed`, `impossible-added`, `approval-reset`, `statement-moved-out`, `statement-moved-in`, `statement-moved`, 위의 `clause-changed`, 예시의 `statement-*`)와 `self_check`(`old-world-unexplored`)에 듭니다. 칸의 진단은 자리에 행과 줄을, 예시와 `observes`의 진단은 절을 적습니다.
- **문서.** `docs/guide-human.md` §8의 "'동치'여도 직접 읽을 것" 목록을 고친 동작에 맞게 범위 밖의 동작, 검사기가 읽고 버리는 딸린 절(기한·가정의 `given`, 위임·관할 밖·예시의 `requires`, `since`), 행의 번호와 나눔 셋으로 줄이고, 절을 옮긴 문장을 보증의 변화에 더하고, "동치"가 말하는 것에 표의 끝, `observes`의 목록, 예시, 기능의 머리를 더했습니다. 판정의 차례와 "동치이면 종료 코드 0", 어휘와 범위를 함께 바꿨을 때의 오류와 나눠 돌리는 법, 자체 검사가 건너뛰는 예시를 적고, `handled by`의 대상만 바꾼 `diff`의 출력 예(표지 붙음)를 더했습니다. 소유자의 이 작업 지시로 고쳤습니다(작업 문서 §2의 6은 `guide-human.md`를 C-22의 몫으로 둡니다). README의 "명령" 표 `diff` 행에 종료 코드 1의 세 까닭과 "동치"의 조건을 적고, "빠른 시작"의 `diff` 블록에 자체 검사의 두 오류와 판정 줄을 더했습니다(PR #45의 넘길 것). `docs/guide-ai.md`는 §8의 생성 구간을 다시 만들고 §10에 "의미 diff" 항목을 더했습니다.
- **시험.** 새 단위 시험 `tests/test_fix_diff.py`(33개)입니다. 처음 18개는 수리 전에 먼저 썼고, 그때 13개가 실패했습니다. 그 가운데 다섯은 수리 전에도 맞던 동작(같은 진술은 동치, 근거의 차례만 바꾼 것은 동치, 어휘만 바뀐 것은 견줌, 감춘 실패가 실제로 있음, 건너뛴 예시가 충돌 절에 나옴)을 지킵니다. 나머지 열다섯(`ReviewTest`)은 수리 뒤의 독립 검토 세 차례가 찾은 것을 재현합니다. 첫째 검토의 아홉은 처음 수리에서, 둘째 검토의 넷은 첫째 검토를 반영한 판에서, 셋째 검토의 둘은 둘째 검토를 반영한 판에서 모두 실패했습니다. 새 적합성 사례 열여덟 개(`fix-diff-*`)가 같은 실험을 출력째로 고정합니다. 고정 자료는 `tests/fixtures/fix_diff/`에 있습니다.
- **바뀐 기대 출력.** 열세 사례입니다.
  - `c20-f13-diff-uncompared`, `c20-f13-json-diff-uncompared`: 구멍 3 그대로의 사례여서 `old-world-unexplored`가 나오고 종료 코드가 0에서 1로 바뀌었습니다. 사례의 설명도 고쳤습니다.
  - `c20-compare-diff-no-drop`, `c20-compare-diff-weakened`, `c20-compare-json-diff-weakened`: 고정 자료가 `unapproved`로 적혀 있어 `approved:` 줄의 "참고"가 한 줄 더 나옵니다. 판정은 그대로입니다.
  - `c20-f13-diff-vocab-indent`, `c20-f13-json-diff-vocab-indent`: 어휘가 바뀌었으므로 이전과 같은 예시 E2도 새 진술의 자체 검사에서 다시 돌아 "충돌 … E2"가 자체 검사 절에도 나옵니다. 판정과 종료 코드는 그대로입니다.
  - `c20-f13-diff-subject`, `c20-f13-json-diff-subject`: 생애 주기 대상의 "변경"(`Order.state → Stock.state`)이 한 줄 더 나옵니다.
  - `c20-f13-diff-world-hide`, `c20-f13-json-diff-world-hide`: `emitted`에서 뺀 `OrderRejected`가 "변경"으로 나옵니다.
  - `c03-json-diff-guarantees`, `c03-json-demo-6-diff`: "약화" 진단의 금지되는 수리에 `edit-examples`와 `move-out`이 더해졌습니다.

#### 이전 평가의 실험을 다시 돌린 결과

평가 보고서 v0.1.0의 발견 13의 실험(`tests/c20_finish_experiments.py`의 13-equiv 셋과 13-sat, 13-line 따위, `tests/c20_compare_experiments.py`의 13-remove, 13-lower, 13-taut, 13-w1)을 수리 전과 뒤에 이 브랜치의 사본에서 돌렸습니다. 두 스크립트의 출력은 수리 전과 마지막 수리 뒤가 글자까지 같습니다.

| 실험 | 수리 전 | 수리 뒤 | 발견 |
| --- | --- | --- | --- |
| 13-equiv-vocab, 13-equiv-world, 13-equiv-resting (s7·B1) | "달라졌습니다", 종료 코드 1 | 같음 | 닫힘(PR #36) 그대로 |
| 13-remove, 13-lower, 13-w1 | "보증이 약해졌습니다", 종료 코드 1 | 같음(diff 출력에는 `approved:` 줄의 "참고"가 더 나오지만 실험 스크립트가 고르는 줄이 아님) | 닫힘 그대로 |
| 13-taut (불변식을 항진식으로) | "달라졌습니다", 종료 코드 0 | 같음 | 보류 그대로(강화·약화를 가리는 규칙 없음) |
| 12-diff (drop 을 지운 변경) | "달라졌습니다", 종료 코드 0 | 같음(위와 같음) | 발견 12, 이번 범위 밖 |
| 13-sat, 13-line, 13-comma, 13-dash, 13-ex, 13-hangul | | 같음 | 이번 범위 밖 |
| 구멍 1 (`fix-diff-1-conflict`) | "판정: 동치", 종료 코드 1 | "달라졌습니다"(받는 사건의 "변경")와 충돌, 종료 코드 1. 충돌만 있으면 충돌을 말하는 판정 | 닫힘 |
| 구멍 2 (`fix-diff-2-*`) | 모두 "동치", 종료 코드 0(`fix-diff-2-example-id`는 수리 전에도 "약화", 처음 수리의 회귀) | "변경"이나 "추가"(종료 코드 0), 예시 삭제와 `impossible`이 빠진 칸은 "약화"(종료 코드 1) | 닫힘 |
| 구멍 3 (`fix-diff-3-hidden`, `c20-f13-diff-uncompared`) | "달라졌습니다", 종료 코드 0 | `old-world-unexplored`, 종료 코드 1 | 닫힘 |

열린 채로 남은 것은 범위 밖의 동작, 검사기가 읽고 버리는 딸린 절(기한·가정의 `given`은 PR #37의 N5로 소유자가 고치지 않기로 함. 위임·관할 밖·예시의 `requires`, `since`도 같음), 새 진술에만 있는 수신 사건의 행이 하는 일(목록의 "변경"으로는 보이지만 동작의 차이는 순서를 바꿔 돌려야 보임)입니다.

### 묶음 전체

작업 문서의 상태 표: P-19 `진행`, C-27 `완료`, C-26 `완료`, C-25 `완료`, PG-11 `완료`.

**약화.** 보증이 약해지는 변경입니다.

- P-19: Actions의 changes.yml이 러너를 받지 못하는 동안 PR 규칙 검사의 완료 기준을 작업자의 로컬 pr-check 통과와 자기 보고로 대신한다(CONVENTIONS.md의 "검사")

## 0.2.1 (2026-11-24)

변경 조각 3개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### 없음(프로젝트 세션이 지시한 제안 문서): 어휘 문법 제안 (PR #39)

새 문서 `docs/proposals/vocabulary-grammar.md`를 더했다. 소유자가 2026-11-24에 정한 방향(도메인 어휘는 goethe 문법 위에, 닫힌 세계 안의 모순 없는 추론, Lean에서 출발)에 따른 어휘 문법의 제안이다. 소유자가 2026-11-24에 이 제안을 위해 문법 동결(`project-session.md` §2.5)을 풀기로 정했다. 구문의 채택은 §2.4의 절차(새 세션의 비판적 평가, 72시간) 뒤이고, 결정 기록은 C-23 뒤에 넣는다. 같은 날 소유자는 P-06의 환불과 도서 대출 어휘를 지금 문법으로 먼저 쓰고 제안 문법본은 시험으로 두어 견주기로 정했다. 검사기, 예시 파일, `design.md`, `decisions.md`, 안내서는 고치지 않았다.

- 지금의 어휘 구문과 검사기가 읽는 것, 버리는 것, 어휘 없이 정하는 기본값 가운데 확인한 열다섯 가지를 적었다. 프로젝트 세션의 문제 후보 넷을 저장소 사본의 실험 13개로 확인했다. (가)~(다)는 사실이고, (라)는 개수 제약이 `lines` 한 곳에만 적혀 있는 것은 맞지만 그 글도 검사기가 읽지 않는다.
- Lean 4의 대응(inductive, 패턴 매칭, structure, `def`, Prop, Subtype, Decidable, Fintype, theorem, axiom과 `#print axioms`, import)을 공식 참조 문서의 원본(`leanprover/reference-manual` 커밋 `70d2b86`)과 Mathlib(커밋 `e62b985`)에서 확인해 가져올 것, 바꿔 가져올 것, 억지인 것, 버릴 것으로 나눴다. 닫힌 세계 가정과 개수 문법은 Lean에 대응이 없다고 적었다.
- 타입, 엔티티와 필드, 관계와 개수, 상태, 사건과 효과, 어휘 제약과 정의, 어휘만으로 판정되는 일관성 규칙 R1~R10을 제안했다. 선택지가 갈리는 곳은 권장안과 그 선택으로 버리는 것을 적고 정하지 않았다. is-a(하위 개념)는 넣는 안과 넣지 않는 안을 나란히 적었고, 소유자 결정(2026-11-24)으로 일단 넣지 않는다고 적었다. 넣는 안은 검토한 대안의 기록으로 남기고, P-06의 어휘가 한 종류에만 있는 필드를 요구하면 닫힌 합부터 다시 검토한다.
- 귀결의 증거 종류(어휘에서 나온 것과 `checked up to <범위>`)와, 닫힌 세계의 추론이 비단조적이어서 의미 diff가 사라진 귀결을 보여야 한다는 점을 적었다.
- `commerce.goethe`를 제안 문법으로 다시 적은 것(문서 안의 코드 블록), 환불과 도서 대출이 요구할 구문, 기존 결정·작업과의 관계, 이 제안이 틀렸다면 어디서 틀렸을지 셋, 소유자가 정할 것 14개(그 가운데 동결, is-a, P-06과의 순서는 정해져 남은 것은 11개)를 실었다.

### C-23: 결정 기록 갱신과 ADR-lite 전환 (PR #40)

`docs/decisions.md`의 결정 기록을 결정마다 상태, 날짜, 누가, 이유, 버린 대안, 확인 방법, 다시 열 조건, 대체 관계를 적는 양식(ADR-lite)으로 바꿨습니다(`docs/work/claude-code.md`의 C-23, 옛 P-01). 평가 주기 밖의 문서 변경이며, 검사기, 예시, `design.md`, 작업 문서는 바꾸지 않았습니다. 소유자의 답(할 일 5, 6)과 2026-11-24의 소유자 결정은 프로젝트 세션이 받아 넘긴 그대로 넣었습니다.

- **양식과 목록.** 결정 기록의 머리에 양식을 두고, 모든 결정과 상태, 날짜를 한 표로 모았습니다. 결정마다 `#dN` 링크를 달았습니다. 한 번 쓴 번호는 다시 쓰지 않습니다.
- **1~17번.** 상태와 날짜를 채웠습니다. 2026-11-21~22의 대화 하나에서 나온 기록이므로 날짜는 `2026-11-21~22`로 두었고, 17번만 2026-11-22입니다. 버린 대안은 원래 기록의 글에 적힌 것만 옮겼고, 적지 않은 칸은 "적지 않음"으로 두었습니다. 15번은 "비공개는 Claude가 기본값으로 정함"을 19번이 대체했으므로 `채택(일부 대체됨)`입니다.
- **조사로 고친 것.** 세 항목을 대체 기록으로 바꿨습니다. 처음 방향 1~3(대체됨)과 고침 1~3(채택)을 서로 링크했습니다.
- **18~27번.** C-23의 할 일 4에 적힌 결정을 넣었습니다. 21번은 나누는 방식을 27번이 대체했으므로 `채택(일부 대체됨)`입니다. 22와 25, 23과 26의 관계도 양쪽에 적었습니다.
- **28~33번.** 소유자가 2026-11-24에 어휘 문법 제안(`docs/proposals/vocabulary-grammar.md`, PR #39)을 두고 정한 것입니다. 도메인 어휘는 goethe 문법 위에(28), 닫힌 세계 안의 모순 없는 추론(29, `design.md` §2의 문구와의 관계를 적고 `design.md`는 고치지 않음), 어휘 문법도 Lean에서 출발(30, 결정 2의 연장. 닫힌 세계와 양방향 개수는 Lean에 대응이 없다는 제안 문서의 사실을 함께 적음), 어휘 문법 제안을 위해 문법 동결을 풂(31, 구문의 채택은 아직), is-a는 일단 넣지 않음(32), P-06의 어휘는 지금 문법으로 먼저(33)입니다.
- **34~37번.** 할 일 5의 권장안 넷을 소유자가 2026-11-24에 모두 채택했습니다. 직장 파일럿을 하지 않음(34), 관문 B까지 새 구문을 더하지 않음(35, 어휘 문법 제안에 대한 예외 31과 서로 링크), 언어를 바꾸는 결정은 새 세션의 평가를 거쳐 72시간 뒤에(36), 평가의 정답, 채점 기준, 시험 분할은 AI의 쓰기 권한 밖에(37)입니다. 기각한 권장안은 없습니다.
- **하지 않을 일.** 새 절을 두고 `docs/work/project-session.md` §6.2의 목록을 옮겼습니다. 주간 시간 예산은 미정입니다. 소유자가 2026-11-24에 "지금은 정하지 않음"이라고 답했습니다. "아직 정하지 않은 것"에도 한 줄 더했습니다.
- **문서 지도.** `docs/proposals/`(새 폴더)를 올리고, `docs/decisions.md`의 설명을 고쳤습니다.

### 없음(프로젝트 세션이 지시한 제안 평가): 어휘 문법 제안의 비판적 평가 (PR #41)

새 평가 보고서 `docs/reviews/2026-11-24-proposal-vocabulary-grammar.md`를 더했다. `docs/proposals/vocabulary-grammar.md`(어휘 문법 제안)를 `docs/work/project-session.md` §2.4의 절차대로, 제안을 쓴 세션과 다른 새 세션이 비판적으로 평가한 것이다. 대상은 goethe-lang 0.2.0, `main`의 커밋 `92e0c3b`(쌓인 조각은 제안 자신의 `docs-vocabulary-grammar.md`)다. 검사기, 예시 파일, 제안 문서, 설계 문서, 안내서는 고치지 않았고 발견도 고치지 않았다. 판정은 권고이고 선별은 소유자가 한다.

- 제안 §1의 사실 주장(실험 13개, 기본값 15가지, Lean 참조 문서 30곳과 Mathlib 2곳의 인용)을 사본과 원본에서 다시 확인했다. 거의 다 맞고, 줄 번호 하나와 "참조 문서 본문에 빠짐없는 매칭을 적은 문장이 없다"는 주장이 틀렸으며, 목록에 빠진 것 둘(둘째 효과 줄이 첫째를 덮음, 범위의 `A x 2` 꼴)을 더했다.
- 발견 17개를 심각도와 근거의 종류와 함께 적었다. 중대한 것은 (다)가 어휘만으로 판정되지 않고 증거의 의존으로 옮겨 갔다는 것, 지금 문법의 `PRELUDE`와 `lines`가 주문 접수 밖의 어휘에 끼어들어 P-06의 문법 비교에 남는다는 것(실험 x2), 새 구문 없이 적힌 글을 읽게 하면 제안의 실험 표에 있던 문제 열 가운데 여덟이 잡힌다는 것(판독기 시험), 늘어난 확정 단위 가운데 기계가 확실히 아는 것은 여섯이고 스물셋은 되풀이이거나 관례라는 것, 찾기의 새 뜻이 구현이 받는 재고의 열쇠를 바꾼다는 것, R9·R10과 귀결의 증거 종류와 약화 규칙의 빈틈이다.
- Lean 대응을 항목마다 성립, 부분 성립, 겉모양으로 판정하고, 결정 2와의 긴장을 푸는 길 셋과 Lean에 더 가까운 대안(키로 찾는 엔티티, 정체성 없는 값, 엔티티 안의 불변식)의 스케치를 냈다. Quint와 Alloy 위에 얹는 길은 문서로만 따졌다(도구를 들이는 명령이 세션에서 거부됨).
- 소유자가 이미 정한 셋(동결 해제, is-a 보류, P-06을 지금 문법으로 먼저)에 대한 의견, 남은 질문 11개에 대한 의견, 구문마다의 판정, 소유자가 내릴 결정 11개를 실었다. 초안을 같은 세션이 띄운 반박 검토 일곱 갈래로 다시 대조하고 그 지적을 반영했다.

### 묶음 전체

작업 문서의 상태 표: C-23 `완료`.

보증의 약화는 없습니다.

## 0.2.0 (2026-11-24)

근거가 되는 평가는 [`docs/reviews/2026-11-22-v0.1.0.md`](docs/reviews/2026-11-22-v0.1.0.md)이고, 평가 대상은 0.1.0(`9808b0b`)입니다. 선별은 2026-11-22에 프로젝트 소유자가 했습니다(`docs/work/project-session.md`의 P-18). 발견마다의 권고와 맡을 작업의 배정은 Claude가 냈고, 소유자가 권고안을 그대로 받아들였습니다. 선별과 반영 단위 나누기는 `docs/work/project-session.md`의 P-18에서 하고, 반영은 `docs/work/claude-code.md`의 C-20(입력 견고성은 C-03)이 합니다.

"0.1.1에서의 상태"는 2026-11-22에 보고서의 핵심 실험을 `3cca1a9`에서 다시 돌려 본 결과입니다. "다시 돌리지 않음"은 0.1.1의 수리 목록에 없어서 열린 것으로 보지만 실험으로 확인하지는 않았다는 뜻입니다.

| # | 발견 | 심각도 | 0.1.1에서의 상태 | 결정 | 맡을 작업 |
| --- | --- | --- | --- | --- | --- |
| 1 | 같은 오해로 쓴 표와 불변식은 모든 관문을 통과한다 | 치명 | 열림. 같은 진술이 `check`, `test`, `monitor`, `audit`를 여전히 통과. 0.1.14(C-20 비교): 비활성 문장의 보고와 기각한 변이의 표시 닫힘. 기각한 변이는 "검토되지 않은 문장이 기각한 변이"로 기각한 문장과 함께 보이고, 변이를 하나도 기각하지 못한 불변식과 기한은 `statement-inactive` 주의(예시에서 I1). 같은 오해로 고친 표와 불변식(c1)은 질문이 2개에서 8개로 늘어도 결함에 닿는 질문이 없어 열림(같은 저자의 불변식이 질문을 지우는 규칙은 P-10). 0.2.0(C-20 마무리): 재실험(`python3 -m tests.c20_compare_experiments`): C-20 비교가 맡은 부분은 닫힘. 예시의 `questions`가 질문 8개와 I1의 비활성 주의를 내고 기각한 변이를 기각한 문장과 함께 보임(사례 `c01-demo-5-questions`, `c03-json-demo-5-questions`). c1은 질문 8개 가운데 결함에 닿는 질문 0개(`ignored` 칸을 바꾸는 연산자가 없고, 그런 연산자의 대안 변이도 같은 저자의 불변식이 기각함). c1은 보류(소유자 결정 2026-11-24, 0.2.0 범위 밖). 옮길 곳: 같은 저자의 불변식이 질문을 지우는 규칙은 P-10, `ignored` 칸을 바꾸는 연산자는 보류. 0.2.0(C-20 마무리 2차): C-20 비교의 몫 닫힘. `python3 -m tests.c20_compare_experiments`의 1-demo가 질문 8개, I1의 비활성 주의, 기각한 변이를 기각한 문장과 함께 보임(사례 `c01-demo-5-questions`, `c03-json-demo-5-questions`). c1(1-c1, 질문 8개 가운데 결함에 닿는 질문 0개)은 보류(소유자 결정 2026-11-24, 0.2.0 범위 밖). 옮길 곳: 같은 저자의 불변식이 질문을 지우는 규칙은 P-10, `ignored` 칸을 바꾸는 연산자는 보류. 독립 검증의 새 구멍 N1(늘 참인 기한이 비활성으로 보고되지 않음)은 고치지 않음(소유자가 정함) | 수용(일부는 P 작업으로) | C-20 비교: 비활성 불변식 보고, 검토되지 않은 문장이 기각한 변이 표시. 같은 저자의 불변식이 질문을 지우는 규칙은 P-10 |
| 2 | 승인 절차가 없고 승인 줄이 내용에 묶여 있지 않다. 사람의 판정 능력을 잰 적이 없다 | 치명 | 열림. 다시 돌리지 않음. 0.1.14(C-20 증거): 승인 기록 `<기능>.approval`의 해시 결속을 넣음. 기록이 있으면 승인 뒤의 진술·어휘·범위 변경이 종료 코드 1(닫힘). 기록이 없는 승인은 소유자의 결정대로 P-10까지 주의만 찍어, 예시처럼 기록이 없는 기능에서는 여전히 통과(이 묶음의 C-20 증거 항목). 0.2.0(C-20 마무리): 재실험(`python3 -m tests.c20_evidence_experiments`): 승인 기록이 있으면 c1과 w0의 승인 뒤 변경이 `audit` 종료 코드 1로 닫힘(사례 `c20-evidence-approval-stale`, `c20-evidence-json-approval-stale`, `c20-evidence-approved`, `c20-evidence-json-approval-syntax`. 승인 뒤의 어휘 변경은 사례가 없음). 기록이 없으면 종료 코드 0과 주의 한 줄(소유자의 결정대로 P-10까지). "약화"의 종료 코드는 13행. A1의 `monitored`를 `assumed`로 바꾼 변경(S/gaming/w1)은 `diff` 종료 코드 1이지만 `assumed`를 더한 것을 여전히 "강화"로 불러 열림("맡을 작업"에 없음). 0.2.0(C-20 마무리 2차): 승인 기록의 해시 결속 닫힘. `python3 -m tests.c20_evidence_experiments`의 4-w0+기록, 2-c1+기록이 승인 뒤의 변경으로 `audit` 종료 코드 1, 승인 줄만 바꾼 것은 기록이 그대로 맞음(사례 `c20-evidence-approval-stale`, `c20-evidence-json-approval-stale`, `c20-evidence-approved`, `c20-evidence-json-approval-syntax`). "약화"의 종료 코드는 13행. 기록이 없는 승인 줄은 소유자의 결정대로 P-10까지 주의(2-change, `audit` 종료 코드 0). w1의 "강화" 표시(13-w1, `diff` 종료 코드 1이지만 `강화  A1: 요구 증거에 assumed 이(가) 추가되었습니다`)는 보류(소유자 결정 2026-11-24, 0.2.0 범위 밖). 옮길 곳: 보류. 승인 뒤의 어휘 변경은 적합성 사례가 없어 보류(사례를 더하는 일). 독립 검증의 새 구멍 N2(절 머리를 들여써 예시를 지워도 승인 해시가 같음)는 고치지 않음(소유자가 정함) | 수용(일부는 P 작업으로) | C-20 증거: 승인 기록의 해시 결속, "약화"와 승인 없는 변경의 종료 코드. 승인 절차는 P-10, 판정 능력 측정은 P-11 |
| 3 | 설계, 조사, 예시, 검사기, 안내서의 저자가 하나다 | 치명(과정) | 작업 컨벤션의 선별과 병합 단계가 첫 대응. 0.2.0(C-20 마무리): 다시 돌릴 실험 없음(과정의 발견, 코드 변경 없음). 0.2.0(C-20 마무리 2차): 과정의 발견이라 코드 변경과 다시 돌릴 실험이 없음. 작업 컨벤션의 선별·병합 단계와 형성 연구(P-08, P-11)로 대응 | 수용(코드 변경 없음) | 과정: 작업 컨벤션의 선별·병합 단계와 형성 연구(P-08, P-11) |
| 4 | 증거 장부의 "충족"이 거짓 통과를 낸다 | 중대 | 일부 닫힘. 빈 로그, 바뀐 구현, 상한에 걸린 탐색은 실패로 바뀜. `requires`를 모두 지운 진술과 전부 `ignored`인 진술은 여전히 통과. 손으로 쓴 장부는 `tested`만 거부되고 `checked`는 받아들여짐. 0.1.14(C-20 증거): 빈 `requires`와 `opaque` 가정 밖의 `assumed`는 미달(닫힘), `assumed`는 "충족"이 아니라 "신뢰"로 표시(닫힘). 감사가 장부의 기계 증거를 다시 만들어 보아, 손으로 쓴 장부는 꾸민 실행 기록까지 넣어도 무효(닫힘). 전부 `ignored`로 바꾼 진술은 승인 기록이 있으면 승인 뒤의 변경으로 실패(닫힘), 처음부터 그렇게 쓴 진술을 승인하면 통과(열림). `tested`를 꾸미는 구현과 `monitored`의 로그 위조는 열림. 0.2.0(C-20 마무리): 재실험(`python3 -m tests.c20_evidence_experiments`, `python3 -m tests.c20_finish_experiments`): 빈 `requires`(미달 9건), 전부 `assumed`(미달 8건), 손으로 쓴 장부와 꾸민 `tested_impl`(미달 8건)이 `audit` 종료 코드 1로 닫힘(사례 `c20-evidence-requires-empty`, `c20-evidence-all-assumed`, `c20-evidence-hand-ledger`와 각 JSON 판). A2는 "신뢰  [증거 없음]"으로 닫힘(사례 `c01-demo-9-audit`). 빈 로그, `test` 뒤에 바뀐 구현, 상한에 걸린 탐색은 여전히 닫힘(앞의 둘은 단위 시험만, 상한은 사례 `c03-json-truncated`). 처음부터 전부 `ignored`에 가깝게 쓴 진술(w0)의 승인은 `audit` 종료 코드 0으로 보류(소유자 결정 2026-11-24, 0.2.0 범위 밖). 옮길 곳: 맡은 작업 없음, 보류. 열림: 위반을 관측한 `monitor`(시연의 둘째 로그) 뒤에도 `monitored`가 남아 `audit` 종료 코드 0(사례 `c01-demo-9-audit`가 이 동작을 고정함), 장부의 실행 인자(`--walks 0 --length 0`)로 만든 약한 `tested`로 늦은 버그의 구현이 `audit` 종료 코드 0, `monitored`의 로그 위조. 0.2.0(C-20 발견 4): 재실험(`python3 -m tests.c20_finish_experiments`): 위반을 관측한 `monitor`(시연의 둘째 로그) 뒤의 감사가 `monitored-violated`와 A1·L1 미달로 `audit` 종료 코드 1로 닫힘(사례 `c01-demo-9-audit`, `c03-json-demo-9-audit`, `c20-evidence-monitor-violated`, `c20-evidence-json-monitor-violated`). `--walks 0 --length 0`으로 만든 늦은 버그 구현의 `tested`가 무효로 `audit` 종료 코드 1로 닫힘(사례 `c20-evidence-tested-no-walks`, `c20-evidence-json-tested-no-walks`). 남은 열림은 보류한 w0과 `monitored`의 로그 위조. 0.2.0(C-20 마무리 2차): 수용한 부분 닫힘. 빈 `requires`(4-noreq, 미달 9건), 전부 `assumed`(4-allassumed), 손으로 쓴 장부와 꾸민 `tested_impl`(4-hand, 4-hand2, 4-hand3)이 `audit` 종료 코드 1(사례 `c20-evidence-requires-empty`, `c20-evidence-all-assumed`, `c20-evidence-hand-ledger`와 각 JSON 판), A2는 "신뢰  [증거 없음]"(4-assumed, 사례 `c01-demo-9-audit`), 빈 로그(4-e1), `test` 뒤에 바뀐 구현(4-e2), 상한에 걸린 탐색(4-scale, 사례 `c03-json-truncated`), 위반을 본 `monitor` 뒤의 감사(4-late, `monitored-violated`, 사례 `c01-demo-9-audit`, `c03-json-demo-9-audit`, `c20-evidence-monitor-violated`와 JSON 판), 걷지 않은 `test`(4-weak, `no-walks`, 사례 `c20-evidence-tested-no-walks`와 JSON 판). w0(4-w0, `audit` 종료 코드 0), `monitored`의 로그 위조, 위반을 본 로그 파일의 삭제, 기록된 위반을 푸는 길, `--walks`·`--length`의 최소값, `test --walks 0` 자신의 주의는 보류(소유자 결정 2026-11-24, 0.2.0 범위 밖). 옮길 곳: 보류. 빈 로그와 `test` 뒤에 바뀐 구현은 단위 시험만, 아무것도 하지 않는 구현이 `test`에 실패하는 것은 사례가 없어 보류(사례를 더하는 일). 독립 검증의 새 구멍 N3(위반이 든 로그의 뒤쪽 줄이 해석되지 않으면 실행이 기록되지 않음)은 고치지 않음(소유자가 정함) | 수용 | C-20 증거: 빈 `requires` 금지, 손으로 쓴 장부 거부, `assumed`의 표시 변경, 남은 거짓 통과 |
| 5 | 기능 사이의 합성이 정의되지 않았다 | 중대 | 열림. 대상 없는 `handled by`와 `given`이 여전히 통과. 0.1.14(C-20 모델): 일부 닫힘. 이 기능 안에서 판정할 수 있는 것(이름 없는 `handled by`, 꼴이 틀린 `given`, 이 기능의 없는 문장을 가리키는 `given`)은 오류. 다른 기능을 가리키는 참조의 대상은 여전히 확인하지 않음(`handled by NoSuchFeature`, `given Nonexistent.I99`가 통과). 기능을 찾는 방법이 정해지지 않아 PR #21의 남은 질문에 올림. 0.2.0(C-20 마무리): 재실험(`python3 -m tests.c20_finish_experiments`): 이름 없는 `handled by`, `given Inventory`, `given PlaceOrder.I9`가 `check` 종료 코드 1로 닫힘(사례 `c20-handled-no-target`, `c20-given-form`, `c20-given-self`, `c20-json-references`). 열림(소유자 결정 2026-11-24: 0.2.0 전에 따로 PR로 닫음): 보고서의 s5(`handled by NoSuchFeature`, `given Nonexistent.I99`)는 `check` 종료 코드 0(기능을 찾는 방법이 PR #21의 남은 질문), 자기 자신에게 넘기는 `handled by PlaceOrder`, 꼴이 틀린 `handled by refund order`, 자기 자신을 가리키는 `given PlaceOrder.I1`도 종료 코드 0. 넘긴 칸 너머의 `test`와 `monitor`(impl_paid_cancel 통과, log_handled 거짓 발견 3건)는 P-02. 0.2.0(C-20 발견 5): 재실험(`python3 -m tests.c20_finish_experiments`): 이 기능 안에서 판정할 수 있는 셋이 `check` 종료 코드 1로 닫힘. 자기 자신에게 넘기는 `handled by PlaceOrder`(사례 `c20-handled-self`, `c20-json-handled-self`), 꼴이 틀린 `handled by refund order`(사례 `c20-handled-form`, `c20-json-handled-form`), I1의 `given PlaceOrder.I1`(사례 `c20-given-circular`, `c20-json-given-circular`). 보고서의 s5(`handled by NoSuchFeature`, `given Nonexistent.I99`. `check` 종료 코드 0)는 보류(소유자 결정 2026-11-24, 0.2.0 범위 밖). 다른 파일의 기능을 찾는 범위와 예시의 없는 대상(`RefundOrder`, `Inventory.I2`)은 파일 사이의 참조 해석이라는 모듈 설계의 문제. 옮길 곳 없음. 예시는 그대로. 0.2.0(C-20 마무리 2차): 수용한 부분 닫힘. `python3 -m tests.c20_finish_experiments`의 5-noname, 5-form, 5-self 넷이 `check` 종료 코드 1(사례 `c20-handled-no-target`, `c20-given-form`, `c20-given-self`, `c20-json-references`, `c20-handled-self`, `c20-handled-form`, `c20-given-circular`과 각 JSON 판). 다른 파일의 기능을 가리키는 참조(5-s5, `check` 종료 코드 0)와 두 문장 이상이 도는 `given`은 보류(소유자 결정 2026-11-24, 0.2.0 범위 밖). 옮길 곳: 보류. 넘긴 칸 너머의 `test`와 `monitor`(5-paid-cancel 통과, 5-handled-log 거짓 발견 3건)는 P-02. 독립 검증의 새 구멍 N4(한 문장의 둘째 given 줄이 앞 줄을 덮음), N5(within과 가정의 given을 검사하지 않음)는 고치지 않음(소유자가 정함) | 수용(일부는 P 작업으로) | C-20 모델: 대상 없는 `handled by`·`given`은 오류. 닫힘과 탐색의 단위는 P-02 |
| 6 | 판별 질문이 결함의 한 종류(빠진 emit)만 본다 | 중대 | 열림. 다시 돌리지 않음. 0.1.14(C-20 비교): 다음 상태·조건 뒤집기·칸을 `ignored`로 바꾸는 연산자를 더해 예시의 변이 7개가 34개, 질문 2개가 8개. 늦은 타이머의 틀린 행(G6)이 질문에 오름(닫힘). 칸을 `ignored`로 잘못 쓴 결함(G2)은 `ignored` 칸을 바꾸는 연산자가 없어 열림. 결함 76개의 목록이 없어 비율은 다시 재지 못함. 0.2.0(C-20 마무리): 재실험(`python3 -m tests.c20_compare_experiments`): G6은 질문 9개 가운데 13행의 칸 질문 1개로 닫힘(사례 `c20-compare-questions-g6`). G2는 질문 7개 가운데 결함에 닿는 질문 0개(`ignored` 칸을 바꾸는 연산자가 없고, 연산자를 넣어도 대안 변이를 같은 저자의 불변식이 기각함). G2는 보류(소유자 결정 2026-11-24, 0.2.0 범위 밖). 옮길 곳: 같은 저자의 불변식이 질문을 지우는 규칙은 P-10, `ignored` 칸을 바꾸는 연산자는 보류. 0.2.0(C-20 마무리 2차): 수용한 부분 닫힘. 다음 상태·조건 뒤집기·칸을 `ignored`로 바꾸는 연산자로 G6(6-G6)이 질문 9개 가운데 13행의 칸 질문 1개(사례 `c20-compare-questions-g6`). G2(6-G2, 질문 7개 가운데 결함에 닿는 질문 0개)는 보류(소유자 결정 2026-11-24, 0.2.0 범위 밖). 옮길 곳: 같은 저자의 불변식이 질문을 지우는 규칙은 P-10, `ignored`·`impossible` 칸을 바꾸는 연산자는 보류. 보증만 약해지는 변경을 묻는 방법은 P-10 | 수용(일부는 P 작업으로) | C-20 비교: 다음 상태·칸 종류·가드 부정 연산자, 기각된 변이 표시. 보증만 약해지는 변경을 묻는 방법은 P-10 |
| 7 | `tested`는 작은 범위 하나에서의 동기식 일치다 | 중대 | 열림. 다시 돌리지 않음. 0.1.14(C-20 비교): 구현을 별도 프로세스와 임시 폴더에서 시간 제한(600초)을 두고 돌려 비교 함수를 바꿔치기하는 구현과 감사가 다시 돌리는 `test`를 꾸미는 구현이 실패(닫힘). 무작위 실행의 기본 길이를 30걸음에서 60걸음으로 늘려 사건 40개 뒤의 버그가 실패(닫힘). 샌드박스는 없음(같은 사용자의 권한). 0.2.0(C-20 마무리): 재실험(`python3 -m tests.c20_compare_experiments`): 비교 함수를 바꿔치기하는 구현, 사건 40개 뒤 환불을 잃는 구현, 예외를 내거나 끝나는 구현이 `test` 종료 코드 1, 통과한 것처럼 찍고 끝나는 구현과 전역 카운터로 끝나는 구현이 종료 코드 2로 닫힘(사례 `c20-compare-test-patch`, `c20-compare-test-late-loss`, `c20-compare-test-raises`, `c20-compare-test-dies`, `c20-compare-test-forge`, `c20-compare-json-test-unstable`). 감사가 다시 돌리는 `test`를 꾸미는 구현도 `audit` 종료 코드 1, `tested` 무효로 닫힘(감사 쪽 사례는 없고 `test` 쪽의 `c20-compare-test-forge`가 같은 길을 지킴). 격리는 프로세스까지이고 구현은 같은 사용자의 권한으로 검사기 파일에 닿을 수 있음. 늦은 버그는 걸음 수를 넘는 곳에 두면 다시 통과함. 범위 유계성과 관찰 계층은 보류. 0.2.0(C-20 마무리 2차): 수용한 부분 닫힘. `python3 -m tests.c20_compare_experiments`의 7-patch, 7-late, 7-raises, 7-dies가 `test` 종료 코드 1, 7-forge가 종료 코드 2, 7-audit가 `audit` 종료 코드 1과 `tested` 무효(사례 `c20-compare-test-patch`, `c20-compare-test-late-loss`, `c20-compare-test-raises`, `c20-compare-test-dies`, `c20-compare-test-forge`, `c20-compare-json-test-forge`, `c20-compare-json-test-unstable`). 범위 유계성(걸음 수를 넘는 곳의 늦은 버그 포함)과 관찰 계층은 보류(소유자 결정 2026-11-24, 0.2.0 범위 밖. 선별 표가 처음부터 보류(설계)로 둔 부분). 옮길 곳: 보류. 격리는 수용한 프로세스 분리까지이고, 구현이 같은 사용자의 권한으로 검사기 파일에 닿는 것을 막는 샌드박스는 수용한 범위 밖. 감사 쪽의 꾸민 `test`는 사례가 없어 보류(사례를 더하는 일). 독립 검증의 새 구멍 N6(답 통로에 빈 결과를 쓰는 구현이 test를 통과)은 고치지 않음(소유자가 정함) | 일부 수용 | C-20 비교: 구현의 프로세스 분리, 더 긴 무작위 실행. 범위 유계성과 관찰 계층은 보류(설계) |
| 8 | 기한 L1이 진술에서 따라 나오지 않는다 | 중대 | 일부 닫힘. `check`가 `within`의 조건식을 평가함. 35초와 타이머의 지속 시간은 여전히 모델 밖. 0.1.14(C-20 모델): 수용한 부분 닫힘. 기점 사건이 `observes`에 없거나 조건이 어휘에 없는 상태를 가리키면 오류, 기점 사건이 탐색에서 한 번도 일어나지 않는 기한은 공허함으로 오류. 보고서의 `within 1 seconds of OrderRejected(order): order.state is one of Draft`는 실패. 35를 3500으로 바꾼 진술은 여전히 통과(보류한 설계 부분). 0.2.0(C-20 마무리): 재실험(`python3 -m tests.c20_finish_experiments`): 기점 사건의 오타, 어휘에 없는 상태, 기점이 일어나지 않는 기한이 `check` 종료 코드 1로 닫힘(사례 `c20-within-unknown-event`, `c20-within-unknown-state`, `c20-within-vacuous`, `c20-json-within-vacuous`). 보고서의 `within 1 seconds of OrderRejected(order): order.state is one of Draft`도 종료 코드 1(같은 진단의 사례 `c01-no-timer`). 35초를 3500초로 바꾼 진술은 종료 코드 0(보류한 설계 부분). 0.2.0(C-20 마무리 2차): 수용한 부분 닫힘. `python3 -m tests.c20_finish_experiments`의 8-event, 8-state, 8-vacuous, 8-report가 `check` 종료 코드 1(사례 `c20-within-unknown-event`, `c20-within-unknown-state`, `c20-within-vacuous`, `c20-json-within-vacuous`). 보고서의 `within 1 seconds of OrderRejected(order): ... Draft`(8-report)는 같은 진단의 `c01-no-timer`만 있어 사례가 보류(소유자 결정 2026-11-24, 0.2.0 범위 밖, 사례를 더하는 일). 35초를 3500초로 바꾼 진술(8-3500, 종료 코드 0)은 처음부터 보류한 설계 부분. 독립 검증의 새 구멍 N12(기한 조건 안의 없는 사건 횟수는 주의만)는 고치지 않음(소유자가 정함) | 일부 수용 | C-20 모델: 없는 사건·상태 이름 거부, 남은 조건식 검사. 타이머의 지속 시간과 기한의 관계는 보류(설계) |
| 9 | 예시의 환경 가정이 실제 결제사 계약과 어긋나고 사건에 데이터가 없다 | 중대 | 열림 | 보류 | P-06: 두 번째 기능에서 실제 결제사 계약(중복·순서 없는 배달, 늦은 승인, 망취소)으로 씀 |
| 10 | 사람이 가장 형식적인 글을 쓰도록 배정되어 있다 | 중대 | 열림. 0.2.21(C-29): 결정 76으로 결정 9를 부분 번복함(C-28) | 보류 | P-21: 결정 #9의 번복 여부를 정함(처음에는 P-01. 0.1.13에서 소유자가 떼어 냄) |
| 11 | 진술이 구현보다 짧지 않다 | 중대 | 열림 | 보류 | C-07 뒤에 진술 대 코드 비율을 실측해 판단(P-03의 관문 기준) |
| 12 | 언어의 뜻이 검사기 스크립트 안에만 있다 | 중대 | 열림. 0.1.14(C-20 비교): `drop`을 해석함(닫힘). `drop`이 없으면 깨진 사건도 표대로 처리하고, 동작에 모르는 낱말은 오류(`broken-action`). 위임·관할 밖 절의 문구와 가정이 걸러내는 층은 그대로. 0.2.0(C-20 마무리): 재실험(`python3 -m tests.c20_compare_experiments`): `drop`이 없는 A1에 사건을 버리는 구현이 `test` 종료 코드 1, `drop`을 지운 `diff`가 동작의 차이, `if broken: dorp`가 `check` 종료 코드 2로 닫힘(사례 `c20-compare-test-no-drop`, `c20-compare-diff-no-drop`, `c20-compare-json-broken-action`). 열림: `drop`이 없는 가정을 근거로 든 `impossible` 칸에 닿을 수 있는데 `check`가 통과함(비교 단위의 남은 질문). 위임·관할 밖 절의 문구와 가정이 걸러내는 층은 그대로(비교 단위가 P-02의 몫으로 봄). 0.2.0(C-20 마무리 2차): 수용한 부분 닫힘. `python3 -m tests.c20_compare_experiments`의 12-nodrop이 `test` 종료 코드 1, 12-diff가 동작의 차이, 12-typo가 `check` 종료 코드 2(사례 `c20-compare-test-no-drop`, `c20-compare-diff-no-drop`, `c20-compare-json-broken-action`). `drop`이 없는 가정을 근거로 든 `impossible`, 위임·관할 밖 절의 문구, 가정이 걸러내는 층은 보류(소유자 결정 2026-11-24, 0.2.0 범위 밖). 옮길 곳: 보류. 언어의 정의는 P-02. 독립 검증의 새 구멍 N7(if broken의 emit 뒤 사건 이름을 확인하지 않음)은 고치지 않음(소유자가 정함) | 일부 수용 | C-20 비교: 잔구멍(`drop` 해석 등). 언어의 정의는 P-02 |
| 13 | 검사기의 건전성과 견고성에 잔구멍이 있다 | 경미~중대 | 일부 닫힘. `diff`가 `if broken`, `given`, 타이머, 가정의 완화를 비교함. "약화"가 있어도 종료 코드는 여전히 0. 0.1.11(C-03): 입력 견고성의 다섯 항목 가운데 셋 닫힘, 둘 일부 닫힘(0.1.11 항목의 표). 0.1.14(C-20 모델): 카운터 포화 보고 닫힘. 탐색 중 실제로 포화된 사건을 `check`가 `주의`로 보고함. 0.1.14(C-20 비교): "약화"의 종료 코드 닫힘. 문장을 지우거나 요구 증거를 낮춘 `diff`는 자체 검사가 통과해도 종료 코드 1. 불변식을 항진식으로 바꾼 변경은 여전히 "변경"(분류는 보류한 설계 부분). 0.2.0(C-20 마무리): 재실험: 카운터 포화(`python3 -m tests.c20_finish_experiments`, 회의실 예약의 `check`가 `주의`. 사례 `c06-booking-check`, `c20-json-saturated`)와 "약화"의 종료 코드(`python3 -m tests.c20_compare_experiments`, I3 삭제와 I5의 `tested` 삭제가 `diff` 종료 코드 1. 사례 `c20-compare-diff-weakened`, `c20-compare-json-diff-weakened`, `c03-json-diff-guarantees`) 닫힘. 쉼표 빠진 `requires`, 낱말에 붙은 `--`, 오타 난 예시 사건이 `주의`로 닫힘(사례 `c03-json-lint`). 열림(소유자 결정 2026-11-24: 0.2.0 전에 따로 PR로 닫음): 기능·어휘·범위 파일의 해석 오류 줄에 파일과 줄 번호가 없음(`--json`의 `location`에도 줄이 없는 오류가 있음. 사례 `c03-json-parse-error`), 식 안의 한글 식별자는 이름을 짚는 오류가 되었으나 받을지는 미정(사례 `c03-json-form-errors`), 새 쪽의 어휘·범위를 바꾸거나 `resting`을 바꾼 변경을 `diff`가 "동치"로 판정(S/sound/s7, B1. 종료 코드 0), 불변식을 항진식으로 바꾼 변경은 "변경"으로 종료 코드 0. 0.2.0(C-20 발견 13): 재실험(`python3 -m tests.c20_finish_experiments`): 사람용 출력의 오류 줄에 파일과 줄 번호가 없던 것 닫힘. `오류:`·`주의:` 줄이 `--json`의 `location`과 같은 `<파일>:<줄>:`을 붙이고, 비어 있던 평가 오류의 `location`도 채움(사례 `c20-f13-line-forms`, `c20-f13-line-vocab`, `c20-f13-line-world`, `c20-f13-line-eval`, `c20-f13-line-define`, `c20-f13-line-effect`, `c20-f13-line-monitor`과 각 `--json` 판, `c03-json-unknown-name`). 새 쪽의 어휘·범위나 `resting`을 바꾼 변경을 `diff`가 "동치"(종료 코드 0)로 판정하던 것 닫힘. 두 진술을 각자의 어휘와 범위로 자체 검사해 한쪽이라도 실패하면 종료 코드 1, 어휘·범위·`resting`의 변경은 "변경"(사례 `c20-f13-diff-vocab`, `c20-f13-diff-world`, `c20-f13-diff-resting`, `c20-f13-diff-vocab-indent`, `c20-f13-diff-world-hide`, `c20-f13-diff-old-fails`, `c20-f13-diff-both-fail`과 각 `--json` 판). 불변식을 항진식으로 바꾼 변경의 분류와 한글 이름을 받을지는 그대로(보류한 설계 부분, 문법의 결정). 0.2.0(C-20 마무리 2차): 수용한 부분 닫힘. 카운터 포화(13-sat, 사례 `c06-booking-check`, `c20-json-saturated`), "약화"의 종료 코드(13-remove, 13-lower, `diff` 종료 코드 1, 사례 `c20-compare-diff-weakened`, `c20-compare-json-diff-weakened`, `c03-json-diff-guarantees`), 조용히 받던 입력(13-comma, 13-dash, 13-ex, 사례 `c03-json-lint`), 오류 줄의 파일과 줄 번호(13-line, 사례 `c01-parse-error`, `c20-f13-line-forms`, `c20-f13-line-vocab`, `c20-f13-line-world`, `c20-f13-line-eval`, `c03-json-unknown-name`), 식 안의 한글 식별자를 이름과 줄을 짚어 거부(13-hangul, 사례 `c20-f13-line-forms`, `c03-json-form-errors`), 불건전한 "동치"(13-equiv-vocab, 13-equiv-world, 13-equiv-resting, `diff` 종료 코드 1, 사례 `c20-f13-diff-vocab`, `c20-f13-diff-world`, `c20-f13-diff-resting`과 각 JSON 판). 불변식을 항진식으로 바꾼 변경의 분류(13-taut, "변경" 셋, 종료 코드 0), 새 진술에만 있는 수신 사건, PR #36의 열린 질문(어휘·범위·`resting` 변경의 강화와 약화, 겹친 자리 문구, 줄 없는 일부 오류, `--json`의 판)은 보류(소유자 결정 2026-11-24, 0.2.0 범위 밖). 옮길 곳: 보류. 한글 이름을 받을지는 문법의 결정. 독립 검증의 새 구멍 N8~N11(예시 식의 평가 오류가 충돌로 보임, resting·범위·어휘 선언의 오타를 조용히 받음)은 고치지 않음(소유자가 정함) | 수용 | C-03: 입력 견고성(오류의 파일·줄 번호, 조용히 받는 입력). C-20 모델: 카운터 포화 보고. C-20 비교: "약화"의 종료 코드 |

C-20의 반영 단위는 셋입니다. 서로 다른 모듈을 고치므로 C-03이 병합된 뒤 동시에 돌 수 있습니다. 영역 이름은 보고서의 "싼 수리" 표를 따릅니다.

- **증거 단위**(장부와 감사, 승인, 감시): 발견 2, 4
- **모델 단위**(탐색과 범위, 시간, 합성): 발견 5, 8, 13의 카운터 포화
- **비교 단위**(판별 질문, 의미 diff, 구현 결속): 발견 1, 6, 7, 12, 13의 "약화" 종료 코드

발견 13의 입력 견고성은 C-03이 함께 고칩니다. 보류한 발견(9, 10, 11)과 각 발견의 설계 수준 부분은 표의 "맡을 작업"에 적은 P 작업에서 다룹니다.

변경 조각 5개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 가운데 자리입니다.

### C-20 마무리: 평가 보고서 v0.1.0의 실험을 다시 돌려 선별 표의 상태를 확인함(수용한 발견 가운데 열린 것이 남아 0.2.0으로 올리지 않음) (PR #33)

평가 보고서 v0.1.0의 반영 C-20의 마무리 PR입니다(`docs/work/claude-code.md`의 C-20 할 일 5, PR #33). 세 단위(모델 PR #21, 증거 PR #20, 비교 PR #27)와 C-03(PR #16)이 병합된 `main`(`7d53cfc`, goethe-lang 0.1.14)에서 이전 평가의 실험을 다시 돌리고, 0.2.0 선별 표에서 수용한 발견마다 닫혔는지를 상태 칸에 적었습니다. 수용한 발견 가운데 아직 열린 부분이 남아서 이 조각의 올림은 `가운데`가 아니라 `끝자리`입니다. 소유자가 2026-11-24에 열린 부분의 일부를 0.2.0 범위에서 뺐고(아래 "0.2.0 범위를 줄임"), 발견 5와 13의 열린 부분은 0.2.0 전에 다른 PR이 닫습니다. goethe-lang은 그 PR들이 병합된 뒤 따로 0.2.0으로 올립니다. 검사기, 예시, 기대 출력은 바꾸지 않았습니다.

**다시 돌린 실험.** 보고서의 실험 사본(`S/`)은 저장소에 없어서 보고서의 서술대로 다시 만든 기록 셋을 돌렸습니다. 셋 모두 시험이 아니라 기록입니다.

- `cd goethe-lang && python3 -m tests.c20_evidence_experiments`: 발견 2, 4(C-20 증거가 더함)
- `cd goethe-lang && python3 -m tests.c20_compare_experiments`: 발견 1, 6, 7, 12, 13의 "약화" 종료 코드(C-20 비교가 더함)
- `cd goethe-lang && python3 -m tests.c20_finish_experiments`: 이 PR이 더했습니다. 모델 단위가 조각에 표로만 적은 실험(발견 5, 8, 13의 카운터 포화), C-03이 0.1.11에 다시 만든 입력 견고성의 다섯 항목(발견 13), 그리고 보고서의 실험 가운데 단위들의 기록에 없던 것(발견 4의 e1·e2·S/scale·시연의 둘째 로그, 발견 5의 넘긴 칸 둘, 발견 13의 불건전한 "동치")을 돌립니다. 닫힌 구멍에는 그것을 지키는 적합성 사례의 이름을 붙여 찍습니다.

앞의 두 기록의 출력은 각 단위가 조각에 적은 표와 같았습니다. 결함 76개의 목록(`S/defects`)과 S/gaming/impls의 다른 구현 여덟은 보고서에 없어서 다시 만들지 못했습니다. 이 PR의 독립 검토(검증 여섯과 빠진 것을 찾는 검토 하나)가 처음 적은 판정의 빠진 곳과 틀린 곳을 짚었고, 아래는 그것을 직접 다시 돌려 확인한 뒤의 판정입니다.

**0.2.0 범위를 줄임(소유자 결정, 2026-11-24).** 소유자가 이 PR의 열린 부분을 보고 다음 셋을 0.2.0 범위에서 빼서 보류로 옮겼습니다. 선별 표의 결정 칸은 그대로 두고, 상태 칸에 "보류(소유자 결정 2026-11-24, 0.2.0 범위 밖)"와 옮길 곳을 적었습니다.

- 발견 4의 w0(처음부터 전부 `ignored`에 가깝게 쓴 진술의 승인): 옮길 곳 없음, 보류. 맡을 기존 작업이 없습니다.
- 발견 6의 G2(칸을 `ignored`로 잘못 쓴 결함이 질문에 오르지 않음): 같은 저자의 불변식이 대안 변이를 기각하는 부분은 P-10(선별 표 1행이 이 규칙을 P-10에 두었습니다). `ignored`·`impossible` 칸을 바꾸는 연산자는 맡을 기존 작업이 없어 보류입니다.
- 발견 1의 c1(같은 오해로 고친 표와 불변식, G2와 같은 까닭): G2와 같습니다. 규칙은 P-10, 연산자는 보류입니다.

근거는 소유자의 결정입니다. 이 PR의 재실험과 독립 검토에서, 셋은 검사기의 연산자 하나를 더하는 것으로 닫히지 않고 같은 저자의 불변식이 질문을 지우는 규칙(P-10)이나 예시 진술과 `test`의 강도 시험에 걸린다는 것이 드러났습니다. 이것은 0.2.0이 닫는다고 말하는 범위를 줄이는 계획의 변경이고, 검사기와 진술의 보증을 낮추는 변경이 아닙니다. 그래서 조각의 `약화:`는 `없음`으로 두었습니다(`CONVENTIONS.md`의 "약화"는 요구 증거를 낮추거나, 불변식을 지우거나 느슨하게 하거나, 검사를 끄는 변경입니다). 같은 날 소유자가 발견 5와 13의 열린 부분은 0.2.0 전에 따로 PR을 열어 닫기로 정했습니다. 이 PR에서는 고치지 않았습니다.

**아직 열린, 수용한 발견의 부분.** 고치지 않았습니다. 발견 5와 13은 소유자의 결정대로 다른 PR이 닫습니다. 그 밖의 부분(발견 4의 w0을 뺀 나머지, 12, 2)은 2026-11-24의 결정에 들지 않아 소유자가 정합니다.

- 발견 4("남은 거짓 통과")
  - (보류로 옮김) 처음부터 전부 `ignored`에 가깝게 쓴 진술(w0)을 승인하면, 아무것도 하지 않는 구현으로 `audit`이 통과합니다(종료 코드 0). 보고서의 강도 시험 둘(아무것도 하지 않는 구현은 `test`에 실패해야 하고, 전부 `ignored`인 표는 어떤 문장이든 위반해야 함)은 증거 단위가 비교 단위의 몫으로 넘겼지만 비교 단위도 맡지 않았습니다.
  - 실패한 실행이 증거를 취소하지 않습니다. 시연의 둘째 로그(`log_late.jsonl`)로 `monitor`가 L1 위반과 A1의 깨짐을 보고해도(종료 코드 1), 뒤의 `audit`은 첫 로그의 `monitored`로 A1과 L1을 "충족"으로 두고 통과합니다(종료 코드 0). 감사의 재확인은 장부에 적힌 로그만 다시 대조합니다. 적합성 사례 `c01-demo-9-audit`가 이 동작을 기대 출력으로 고정하고 있습니다.
  - 장부의 실행 인자로 약한 `tested`를 만들 수 있습니다. `test --walks 0 --length 0`으로 사건 40개 뒤 환불을 잃는 구현의 증거(`tested 17904 cases`)를 만들면, 감사가 같은 인자로 다시 돌려 통과합니다(종료 코드 0).
  - `monitored`의 로그 위조(증거 단위가 남긴 것)
- 발견 5("대상 없는 `handled by`·`given`은 오류". 0.2.0 전에 다른 PR이 닫음)
  - 다른 기능을 가리키는 참조: 보고서의 s5인 `handled by NoSuchFeature`와 `given Nonexistent.I99`가 `check`를 통과합니다(종료 코드 0). 기능을 찾는 방법은 PR #21의 남은 질문입니다.
  - 이 기능 안에서 판정할 수 있는데 보지 않는 참조: `handled by PlaceOrder`(자기 자신에게 넘김), `handled by refund order`(기능 이름의 꼴이 아님), I1의 `given PlaceOrder.I1`(자기 자신)이 모두 `check`를 통과합니다(종료 코드 0).
- 발견 6("칸 종류" 연산자. 보류로 옮김): 칸을 `ignored`로 잘못 쓴 결함 G2가 질문에 오르지 않습니다(질문 7개 가운데 결함에 닿는 질문 0개). `ignored`·`impossible` 칸을 바꾸는 연산자가 없습니다. 독립 검토가 실험용 연산자를 사본에 넣어 보니 그 칸의 질문은 생기지만, 자연스러운 대안 변이는 같은 저자의 불변식(I2, I3, I4)이 기각했습니다. 그래서 연산자만으로는 닫히지 않고 P-10의 규칙에도 걸립니다. 발견 1의 c1도 같아서 함께 보류로 옮겼습니다(c1은 `RefundRequested`를 어휘의 `emitted`에서 지워 환불하는 대안 변이도 생기지 않습니다).
- 발견 13(결정 `수용`. 0.2.0 전에 다른 PR이 닫음)
  - 사람용 출력의 오류 줄: 기능, 어휘, 범위 파일의 해석 오류는 파일과 줄 번호가 없습니다(로그와 승인 기록의 오류에는 있습니다). `--json`의 `location`에도 줄이 없는 오류가 있습니다(식 안의 한글 이름 오류 따위). PR #16의 남은 질문입니다.
  - 불건전한 "동치"(보고서의 S/sound/s7, S/defects/runs/B1): `diff`가 새 쪽의 어휘와 범위를 읽지 않고 `resting`을 견주지 않습니다. 새 쪽 어휘에서 `all_lines_fit`을 늘 참으로 바꿔 새 쪽 `check`가 실패해도, 새 쪽 범위를 주문 하나로 줄여도, `resting`에서 `Paid`를 빼 `check`가 실패해도 `diff`는 "판정: 동치", 종료 코드 0입니다. 어느 "맡을 작업"에도 이 항목이 없습니다.
  - 불변식 둘을 항진식으로 바꾸고 하나를 약화한 변경은 "변경" 셋, 종료 코드 0입니다. 비교 단위가 설계(보류)로 남겼지만, 선별 표의 13행은 `수용`이고 보류한 부분이 적혀 있지 않습니다.
  - 식 안의 한글 식별자는 그 이름을 짚는 오류가 되었지만, 한글 이름을 받을지는 문법의 결정으로 남았습니다(PR #16의 남은 질문).
- 발견 12("잔구멍(`drop` 해석 등)"): `drop`에 뜻이 생기면서, `drop`이 없는 가정을 근거로 든 `impossible` 칸에 닿을 수 있게 되었는데 `check`가 "impossible 주장 … 성립"으로 통과합니다(`tests/fixtures/c20_compare_no_drop.goethe`의 4행, 10행. 비교 단위의 남은 질문). 저장소의 진술은 모두 `drop`을 적고 있어 지금 드러나지는 않습니다.
- 발견 2: `monitored`를 `assumed`로 바꾼 변경(S/gaming/w1)을 `diff`가 종료 코드 1로 끝내지만, `assumed`를 더한 것을 여전히 "강화"로 부릅니다. 보고서의 싼 수리 표("승인" 행)에 있고 발견 2의 근거 실험인데, 선별 표 2행의 "맡을 작업"에는 없습니다.

**닫힌 구멍과 적합성 사례.** 닫힌 구멍마다 지키는 사례를 선별 표의 상태 칸에 적었습니다. 다음은 적합성 사례가 없습니다.

- 감사가 다시 돌리는 `test`의 결과를 꾸미는 구현(발견 7): 같은 길(구현의 별도 프로세스)을 `test` 쪽에서 `c20-compare-test-forge`, `c20-compare-json-test-forge`와 단위 시험 `test_forged_output_does_not_pass`가 지킵니다. 감사 쪽의 사례는 없습니다.
- 빈 로그와 `test` 뒤에 바뀐 구현(발견 4, 0.1.1에서 닫힘): `prototype/test_goethe.py`의 단위 시험만 지킵니다.
- 승인 뒤의 어휘 변경(발견 2): 사례도 단위 시험도 없습니다(범위 변경은 단위 시험 `test_changed_world_after_approval_fails`).
- 아무것도 하지 않는 구현이 `test`에 실패하는 것(발견 4의 강도 시험): 지금 예시에서는 실패하지만 사례가 없습니다.
- 보고서의 `within 1 seconds of OrderRejected(order): ... Draft`(발견 8): 같은 진단의 사례 `c01-no-timer`만 있습니다.

**넘긴 칸 너머(발견 5의 설계 부분, P-02).** 넘긴 칸(Paid, Cancel)에서 재고를 풀고 `Paid`에 머무는 구현이 `test`를 통과하고(`tested 135835 cases`), 다른 기능이 결제 완료 주문을 취소하고 환불한 로그는 `monitor`에서 거짓 발견 3건을 냅니다. 선별 표가 "닫힘과 탐색의 단위는 P-02"로 둔 부분이라 열린 수용 부분으로 세지 않았습니다.

**기록.** `tests/c20_finish_experiments.py`를 더하고 `tests/README.md`에 "마무리의 실험 기록" 절을 두었습니다.

### C-20 발견 4: 감사가 위반을 본 monitor의 로그와 걷지 않은 test를 증거로 치지 않음(발견 4의 열린 두 부분) (PR #34)

평가 보고서 v0.1.0의 발견 4 가운데 마무리 PR #33이 열린 채로 적은 두 부분을 0.2.0 전에 닫는 수리입니다. 소유자가 2026-11-24에 두 부분을 0.2.0 전에 닫기로 정하고 권고안대로 진행하라고 했습니다. 같은 발견의 `monitored` 로그 위조와 w0은 보류여서 건드리지 않았습니다. 이 조각 하나로 0.2.0이 되지는 않습니다(발견 5와 13의 열린 부분을 닫는 PR이 따로 있습니다).

- **위반을 본 `monitor`(권고: 가장 나쁜 결과가 이긴다).** 지금까지 `monitor`는 위반을 보면 장부에 아무것도 쓰지 않았고, 감사는 장부의 증거가 이름으로 가리키는 로그만 다시 대조했습니다. 그래서 시연의 둘째 로그(`log_late.jsonl`)로 `monitor`가 L1 위반과 A1의 깨짐을 보고해도(종료 코드 1) 뒤의 `audit`은 첫 로그의 `monitored`로 통과했습니다(종료 코드 0).
  - `monitor`는 위반을 보면 증거는 기록하지 않고, 그 로그를 읽었다는 실행의 기록(`monitored_logs`의 한 항목)만 남깁니다. 장부의 꼴은 그대로입니다. `monitored_logs`는 전부터 `{로그 경로: {"path": 로그 경로}}`였고, 이제 위반을 본 로그도 같은 꼴로 들어갑니다. `monitor`의 출력(사람용, `--json`)은 바뀌지 않았습니다.
  - `audit`은 장부에 기록된 로그를 모두(증거를 준 것이든 아니든) 다시 대조합니다. 그 가운데 하나에서라도 위반이 나오면 새 진단 `monitored-violated`(`위반`, error)로 로그와 위반의 문안을 짚고, 위반이 가리킨 문장(시연에서는 L1, A1)의 `monitored`를 다른 로그가 다시 만들었어도 무효로 하고, 종료 코드 1로 끝납니다. 문장을 가리키지 않는 위반(진술에 없는 출력, 빠진 출력)도 감사를 실패시키지만 다른 문장의 증거는 건드리지 않습니다. 로그를 대조한 차례는 상관없습니다. 장부가 다른 판의 진술에 대한 것이면(`ledger-stale`) 옛 로그를 다시 대조하지 않습니다.
  - 진단은 결과의 기존 목록 `voids`에 들어가므로 결과 꼴의 판(`format` 3)은 그대로입니다. `guide-ai.md` §8에 새 결과 행 `violated-run`과 금지되는 수리 `edit-log`("위반이 관측된 운영 로그를 지우거나 고친다.")를 더했습니다(`tools/diagnostics_table.py`로 생성).
- **걷지 않은 `test`.** 장부의 `test` 기록이 무작위 실행을 하지 않았으면(`--walks`나 `--length`가 0 이하) 감사가 그 `tested`를 다시 돌리지 않고 무효로 합니다(`tested-void`의 새 이유 `no-walks`: "장부의 테스트는 무작위 실행을 하지 않았습니다(--walks 0 --length 0). 걷지 않은 테스트는 tested 로 치지 않습니다"). `test` 자신의 동작과 출력은 그대로입니다. 최소값을 1보다 높일지는 정하지 않았습니다(PR의 남은 질문).

**바뀐 기대 출력.** 소유자가 허용한 둘입니다.

- `prototype/demo_output.txt` 9절과 적합성 사례 `c01-demo-9-audit`: 감사가 `위반  로그 log_late.jsonl …` 줄과 위반 두 건의 문안을 보이고, A1과 L1이 "미달"(L1은 `checked up to small`만), 결과 줄이 "결과: 실패. 요구 증거 미달 2건. 기록된 로그 1개에서 위반이 관측되었습니다.", 종료 코드 1입니다. 8절까지는 그대로입니다.
- `c03-json-demo-9-audit`: 위의 `--json` 판입니다. `voids`에 `monitored-violated`가 들고 종료 코드 1입니다.

**적합성 사례와 시험.** 닫은 구멍마다 사람용과 `--json` 사례를 더했습니다.

- `c20-evidence-monitor-violated`, `c20-evidence-json-monitor-violated`: 위반을 본 로그를 먼저, 좋은 로그를 나중에 대조한 장부(시연과 반대 차례)에서도 감사가 실패합니다.
- `c20-evidence-tested-no-walks`, `c20-evidence-json-tested-no-walks`: 사건 40개 뒤 환불을 잃는 구현(`tests/fixtures/c20_impl_late_loss.py`)을 `--walks 0 --length 0`으로 대조한 `tested`가 무효이고 감사가 실패합니다.
- `tests/test_c20_evidence.py`에 시험 일곱을 더했습니다(위반을 본 실행의 기록, 두 차례, 위반 로그만 있는 장부, 문장을 가리키지 않는 위반, 낡은 장부, `--walks 0`·`--length 0`의 세 꼴, 한 걸음이라도 걸은 `test`). 기존 시험 `test_logs_with_the_same_name_in_two_folders`는 "위반이 있는 로그는 기록하지 않는다"에 기대 감사의 통과를 기대했으므로, 소유자의 결정대로 감사가 `late/log_ok.jsonl`의 위반을 짚고 실패하는 것을 기대하도록 고쳤습니다. 같은 이름의 다른 로그가 좋은 로그의 증거를 무효로 만들지 않는다는 원래의 뜻은 그대로 봅니다.

**다시 돌린 실험.** `python3 -m tests.c20_finish_experiments`의 두 줄이 바뀌었습니다. 이 기록에 닫힌 구멍의 사례 이름과 무효의 이유를 찍게 했습니다.

- 4-late(시연의 둘째 로그 뒤의 감사): `audit` 종료 코드 0, L1 충족 → 종료 코드 1, `위반  로그 log_late.jsonl …`, L1 미달
- 4-weak(`--walks 0 --length 0`으로 만든 늦은 버그 구현의 `tested`): `audit` 종료 코드 0 → 종료 코드 1, `tested 증거를 무효로 처리했습니다: 장부의 테스트는 무작위 실행을 하지 않았습니다…`, lifecycle 미달

`python3 -m tests.c20_evidence_experiments`와 `python3 -m tests.c20_compare_experiments`의 출력은 `main`과 같습니다(임시 폴더 이름과 해시를 뺀 비교). 발견 4에서 열린 채로 남은 것은 보류한 둘(w0의 승인 `audit` 종료 코드 0, `monitored`의 로그 위조)입니다. 위반을 본 로그 파일을 지우면 감사가 그 위반을 다시 대조하지 못하는데(지금은 증거를 주지 않은 로그가 없어지면 건너뜁니다), 이것은 로그 위조와 같은 갈래로 보고 고치지 않았습니다.

**문서.** `README.md`의 증거 문단, `docs/guide-ai.md` 3절의 감사 문단, `tests/README.md`의 증거 단위 사례 표를 맞췄습니다. 코드의 머리말(`evidence.py`, `monitor.py`)도 고쳤습니다.

### C-20 발견 5: 이 기능 안에서 판정할 수 있는 기능 사이의 참조 셋을 오류로 닫음(발견 5의 남은 부분 가운데 찾는 범위와 무관한 것) (PR #35)

평가 보고서 v0.1.0의 발견 5("대상 없는 `handled by`·`given`은 오류") 가운데 마무리 PR #33이 열림으로 적은 부분을 고쳤습니다. 소유자가 2026-11-24에 발견 5의 열린 부분을 0.2.0 전에 닫기로 정했고, 이 PR은 그 가운데 기능을 찾는 범위와 무관하게 이 기능 안에서 판정할 수 있는 셋만 닫습니다. 다른 기능을 가리키는 참조(보고서의 s5)는 같은 날 소유자가 0.2.0 범위에서 빼 보류로 옮겼습니다(아래 "보류로 옮긴 부분"). 예시와 시연의 출력, 기존 적합성 사례의 기대 출력은 바뀌지 않았습니다.

- **닫은 셋.** 닫힘 검사(`check [1/4]`)가 오류로 보고하고 `check`가 종료 코드 1로 끝납니다. 진단 코드 셋을 더했고, 기존 코드(`handled-no-target`, `given-form`, `given-unknown-statement`)와 같은 꼴과 같은 §8 행(`references`)을 씁니다.
  - `handled-form`: `handled by` 뒤가 기능 이름 하나(머리 줄 `feature <이름>`과 같은 꼴)가 아닙니다. 예: `handled by refund order`
  - `handled-self`: `handled by`가 이 기능 자신을 가리킵니다. 예: `PlaceOrder`의 `handled by PlaceOrder`
  - `given-circular`: `given`이 그 문장 자신을 가리킵니다. 예: I1의 `given PlaceOrder.I1`. 같은 기능의 다른 문장(`given PlaceOrder.I3`)은 그대로 받습니다.
- **넘김 참고.** `handled-form`이나 `handled-self`가 난 행에는 "… 기능으로 넘겨서 이 탐색에서 따라가지 않았습니다"(`handed-off`) 참고를 붙이지 않습니다. 이름 없는 `handled by`(`handled-no-target`)와 같습니다.
- **적합성 사례.** 셋마다 사람용과 `--json` 판을 더했습니다. `c20-handled-self`, `c20-handled-form`, `c20-given-circular`과 `c20-json-handled-self`, `c20-json-handled-form`, `c20-json-given-circular`입니다. 고정 자료 `tests/fixtures/c20_handled_self.goethe`, `c20_handled_form.goethe`, `c20_given_circular.goethe`는 `prototype/place_order.goethe`에서 한 군데만 바꿨습니다. `tests/test_c20_model.py`에 같은 구멍과, 목록 안의 자기 참조, 꼴이 틀린 이름이 자기 참조로 겹쳐 보고되지 않음, 넘김 참고가 붙지 않음, 같은 기능의 다른 문장과 다른 기능을 가리키는 참조는 그대로 통과함을 시험으로 더했습니다.
- **기록.** `tests/c20_finish_experiments.py`의 `5-self` 세 줄이 이제 `check 종료 코드 1`과 지키는 사례의 이름을 찍습니다(마무리 PR #33 때는 셋 모두 종료 코드 0). `5-s5`는 여전히 종료 코드 0입니다.
- **문서.** `docs/guide-ai.md` §8의 결과 표(생성 구간)에 새 코드 셋, §10의 "기능 사이의 검사"에 새로 보는 것을 적었습니다. `tests/README.md`의 C-20 모델 단위 표에 사례를 더했습니다. README의 "지금 되지 않는 것"(넘겨받거나 기댄 기능이 실제로 있는지는 보지 않음)은 그대로 맞습니다.

**보류로 옮긴 부분(소유자 결정 2026-11-24, 0.2.0 범위 밖).** 보고서의 s5인 `handled by NoSuchFeature`와 `given Nonexistent.I99`는 여전히 `check` 종료 코드 0입니다. 다른 파일의 기능을 찾는 범위와 예시의 없는 대상(`RefundOrder`, `Inventory.I2`)은 파일 사이의 참조를 어떻게 해석할지라는 모듈 설계의 문제라서, 소유자가 0.2.0 범위에서 빼 보류로 옮겼습니다. 옮길 곳은 정해지지 않았습니다. 예시는 그대로 둡니다.

이 결정의 근거가 된 사실은 이렇습니다. 처음 권고안(검사하는 파일 안에서 찾고, 찾지 못하면 이름을 짚는 오류)을 사본에서 돌려 보니, 기능 파일 하나에는 기능이 하나뿐이라 다른 기능을 가리키는 참조가 모두 오류가 되었습니다. 기준 예시 `place_order.goethe`(와 `place_order_v2.goethe`, `place_order_missing_row.goethe`, playground의 연구 사본들)의 `handled by RefundOrder`, `given Inventory.I2`도 저장소에 없는 대상이어서 오류가 되고, `main` `9df370d`(PR #33 병합)의 적합성 사례 128개 가운데 79개가 실패했습니다(시연의 `c01-demo-*` 9개 가운데 `check`, `test`, `diff`, `audit`의 6개 포함). 또 저장소에는 이미 다른 파일을 찾는 규칙이 있습니다(`uses <어휘>`는 같은 폴더의 다른 파일에서 어휘를 찾고, 범위는 같은 폴더의 `small.world`이며, 어휘의 `since PlaceOrder.I1`은 기능을 가리킵니다).

보류는 0.2.0이 닫는다고 말하는 범위를 줄이는 계획의 변경이고, 검사기와 진술의 보증을 낮추지 않습니다(이 PR 전에도 다른 기능을 가리키는 참조의 대상은 보지 않았습니다). 그래서 `약화:`는 `없음`입니다.

### C-20 발견 13: 오류 줄에 파일과 줄 번호를 붙이고, diff 가 새 쪽의 어휘·범위·resting 을 봄 (0.2.0 전의 수리) (PR #36)

평가 보고서 v0.1.0의 발견 13 가운데, 소유자가 2026-11-24에 0.2.0 전에 닫기로 한 두 부분을 닫은 수리입니다(C-20 마무리 PR #33이 열린 부분으로 적은 `13-line`과 `13-equiv-*`). 불변식을 항진식으로 바꾼 변경의 분류(`13-taut`)는 보류한 설계 부분이라 건드리지 않았고, 식 안의 한글 이름을 받을지(`13-hangul`)도 그대로 문법의 결정으로 남았습니다. 오류 줄의 자리만 고쳤습니다.

#### (가) 사람용 출력의 오류 줄에 파일과 줄 번호

- **꼴.** 사람용 출력의 `오류: …` 줄과 맨 앞의 `주의: …` 줄은 라벨 뒤에 `--json`의 `location`과 같은 자리를 `<파일>:<줄>: `로 붙입니다(예: `오류: small.world:5: 세계 파일을 해석하지 못했습니다: …`). 줄을 모르면 `<파일>: `이고, 자리에 파일이 없거나 명령줄의 인자 오류(`kind`가 `usage`인 `file-not-found`, `bad-arguments`)이면 붙이지 않습니다. 권고 꼴 `파일:줄`을 따랐습니다. 저장소에서 검사기 출력의 자리를 적는 꼴은 주의 하나(`comment-in-text`)의 문안 안에 있던 `<파일> <줄>번째 줄:`뿐이었고, 정해 둔 꼴은 아니어서 그 문안에서 파일과 줄을 빼고 같은 머리를 붙였습니다. `check`의 `  오류  [I2] …` 같은 결과 줄은 바꾸지 않았습니다.
- **비어 있던 자리를 채움.** `--json`의 `location`이 비던 오류에 자리를 붙였습니다. 식을 평가하다 난 오류(`unknown-name`, `unknown-define`, `unknown-field`, `untracked-count`, `bad-collection`, `unknown-instance`)는 그 식이 적힌 문장이나 행의 자리입니다(`Model.truth`). 어휘의 정의 본문에서 났으면 어휘 파일의 그 정의 줄(`Model.defined`, 정의의 호출), 사건의 효과에서 났으면 어휘 파일의 그 `effect:` 줄, `monitor`가 기한의 식을 평가하다 났으면 `check`와 같은 기한 문장의 자리입니다. 식 안의 한글 이름 오류(`expr-syntax`의 `ascii-name`)는 줄이 없던 것을 그 문장의 줄로, `per-line-list`는 파일이 없던 것을 기능 파일로 채웠습니다.
- 줄이 없는 오류: `no-lifecycle-field`, `unknown-list-entity`(어휘 파일 전체에 걸린 오류), `truncated`(범위 파일), `impl-*`(구현 파일), `ledger-syntax`(장부 파일)는 파일만 붙습니다. `bad-arguments`, `internal-error`는 자리가 없습니다.

#### (나) `diff`의 불건전한 "동치"

예전 `diff`는 이전 진술의 어휘와 범위를 양쪽에 쓰고 새 진술만 자체 검사해서, 새 쪽 어휘와 범위의 변경과 `resting`의 변경을 보지 못했습니다(보고서의 S/sound/s7, S/defects/runs/B1).

- **두 진술의 자체 검사.** 두 진술을 각자의 폴더에서 읽은 어휘와 범위로 `check`처럼 검사합니다(닫힘, 유한 범위 탐색, 예시. 장부에는 쓰지 않음). 어느 한쪽이라도 통과하지 못하면 그 오류를 `<파일>:<줄>:`과 함께 보이고 종료 코드 1이며, 판정은 "동치"가 되지 않습니다(다른 차이가 없으면 "check 를 통과하지 못한 진술이 있어 동치를 판정하지 않습니다"). 종료 코드 1은 기존 정의("자체 검사의 실패")를 그대로 따랐습니다. 사람용 출력의 절 이름이 "새 진술의 자체 검사"에서 "두 진술의 자체 검사 (각자의 어휘와 범위로)"가 되었습니다.
- **어휘·범위·`resting`의 변경.** 어휘 파일이나 범위 파일의 내용(주석과 빈 줄, 빈칸의 차이를 뺀 줄)이 바뀌었으면 보증의 변화에 "변경"으로 보입니다(새 코드 `vocabulary-changed`, `world-changed`. 자리는 새 쪽 파일의 처음 바뀐 줄). `resting`은 `lifecycle`의 딸린 절로 견주어 바뀌면 `clause-changed`("변경")입니다. 어휘와 범위의 변경을 강화와 약화로 나누는 규칙이 기존 문서에 없어서 보수적으로 "변경"(동치 아님, 다른 문제가 없으면 종료 코드 0, 재승인 필요)으로 두었습니다.
- **동작의 차이.** 이전 범위에서 견주고, 새 진술은 새 어휘로 그 범위를 다시 읽어 돌립니다. 새 어휘로 이전 범위를 읽지 못하거나, 이전 예시의 개체나 생애 주기 대상의 인스턴스가 달라지면 견주지 않고 참고(`behaviour-uncompared`)를 보이며, 이전 예시는 새 진술의 범위에서 돌립니다. 범위가 바뀐 새 진술은 이전 범위에서도 탐색합니다. 범위를 바꿔 실패를 감추지 못하게 하려는 것이고, 예전 `diff`가 새 진술을 이전 범위로 검사하던 보증을 그대로 둡니다.
- 같은 문안의 주의는 자리까지 같을 때만 한 번 보입니다(예전에는 문안만 견주어, 자리를 문안에서 뺀 `comment-in-text`가 두 기능 파일에 있으면 하나가 빠졌습니다).
- 이 PR의 독립 검토(검토 셋과 반박 검증)가 찾은 것을 고쳤습니다. 들여쓰기만 바꾼 어휘를 내용이 같다고 보아 "동치"(종료 코드 0)였던 것(들여쓰기는 어휘의 블록을 가릅니다), 새 어휘가 생애 주기의 대상을 바꿀 때의 `KeyError`, 위의 주의의 중복 제거, 새 쪽 자체 검사의 자리가 이전 쪽 어휘 파일을 가리키던 것, 효과와 감시의 평가 오류의 자리입니다.
- `--json`의 꼴(판 3)은 그대로입니다. 키를 더하지 않았고, `self_check`에 이전 진술의 문제도 들고(어느 쪽인지는 `location.file`), 동작을 견주지 못하면 `behaviour`가 `null`입니다. `result.py`의 판의 내력에 적었습니다.

#### 재실험

- `python3 -m tests.c20_finish_experiments`: `13-line`(기능·어휘·범위·평가 오류)이 모두 `오류: <파일>:<줄>: …`, `13-hangul`의 오류 줄에도 줄이 붙음. `13-equiv-vocab`, `13-equiv-world`, `13-equiv-resting`이 "판정: 동치", 종료 코드 0에서 "동작 또는 보증이 달라졌습니다", 종료 코드 1로 닫힘(각각 어휘·범위·`resting`의 "변경"과 자체 검사의 실패). 나머지 줄은 그대로입니다.
- `python3 -m tests.c20_compare_experiments`: `13-taut`(항진식, "변경" 셋, 종료 코드 0)은 그대로 열림(보류한 설계 부분). 오류 줄이 있는 `7-forge`, `12-typo`만 머리에 자리가 붙었습니다.

#### 적합성 사례와 시험

- 새 사례 33개(`c20-f13-`, 사람용 21개와 `--json` 12개): 오류 줄의 자리 10개(기능, 어휘, 범위, 식의 평가, 어휘 정의·효과의 평가, 감시의 평가. 앞의 넷의 `--json` 판은 C-03의 사례), `diff` 23개(어휘 s7, 범위 B1, `resting`, 들여쓰기만 바꾼 어휘, 생애 주기 대상의 변경, 견주지 못한 동작, 두 진술 모두의 실패, 이전 진술의 실패, 범위로 감춘 실패와 각 `--json` 판, 통과하는 `resting`·범위·어휘의 변경, 주석만 바꾼 어휘의 "동치", 두 파일의 같은 주의). 고정 자료는 `tests/fixtures/c20_f13/`입니다.
- 적합성 실행기의 `inputs` 줄은 `<경로> <놓을 곳>`으로 하위 폴더에 놓을 수 있습니다(`diff`의 새 진술 옆에 다른 어휘와 범위를 두려고). 세 실행기(`tests.conformance`, `test_c21_contract`, `test_diagnostics`)가 같은 함수(`conformance.place_inputs`)를 씁니다.
- 바뀐 기대 출력 18개: 사람용 오류·주의 줄 `c01-parse-error`, `c03-lint`, `c03-many-errors`, `c20-compare-test-forge`, `c21-feature-header`. 자리가 채워진 `--json` `c03-json-form-errors`(한글 이름의 줄), `c03-json-unknown-define`, `c03-json-unknown-field`, `c03-json-unknown-name`, `c03-json-untracked-count`, `c06-json-bad-collection`, `c06-json-unknown-instance`, `c06-json-per-line-list`(파일). 문안에서 파일과 줄을 뺀 `c03-json-lint`(`comment-in-text`). `diff`의 절 이름과 자체 검사 줄의 자리 `c01-demo-6-diff`, `c06-booking-diff`, `c20-compare-diff-no-drop`, `c20-compare-diff-weakened`. 그리고 `prototype/demo_output.txt`의 시연 6절.
- 단위 시험의 기대 글 다섯 곳(`test_c06_domains`, `test_c20_evidence`, `test_c21_contract`, `test_diagnostics`, `test_harness`)을 새 꼴에 맞췄습니다. `test_diagnostics`는 오류·주의 줄이 `location`의 자리를 붙이는지까지 봅니다.
- `docs/guide-ai.md` §8의 생성 구간에 새 코드 셋이 들어갔습니다.

### C-20 마무리 2차: 평가 보고서 v0.1.0의 실험을 다시 돌려 수용한 발견이 모두 닫힘이나 보류임을 확인하고 goethe-lang을 0.2.0으로 올림 (PR #37)

평가 보고서 v0.1.0([`docs/reviews/2026-11-22-v0.1.0.md`](docs/reviews/2026-11-22-v0.1.0.md))의 반영 C-20을 마무리하는 둘째 PR입니다(`docs/work/claude-code.md`의 C-20 할 일 5). 첫째 마무리(마무리 1차, PR #33)가 수용한 발견의 열린 부분을 적고 조각을 `끝자리`로 두었습니다. 그 뒤 소유자가 2026-11-24에 열린 부분의 일부를 0.2.0 범위에서 빼 보류로 옮기고, 나머지를 0.2.0 전 수리 셋(발견 4 PR #34, 발견 5 PR #35, 발견 13 PR #36)으로 닫게 했습니다. 이 PR은 그 셋이 병합된 `main`(`55bb4de`)에서 이전 평가의 실험을 다시 돌려, 0.2.0 선별 표에서 수용한 발견마다 모든 부분이 닫힘이거나 보류임을 확인했습니다. 그래서 이 조각의 올림은 `가운데`이고, 이 조각까지 묶은 묶음이 goethe-lang을 0.2.0으로 올립니다. 검사기, 예시, 기대 출력은 바꾸지 않았습니다. 다만 이 PR의 독립 검증이 닫힌 부분의 같은 입력 부류에서 새 구멍을 찾았습니다(아래 "독립 검증이 찾은 새 구멍"). 고치지 않았고, 0.2.0을 이대로 묶을지는 소유자가 정합니다.

**다시 돌린 실험.** 셋 모두 `cd goethe-lang` 뒤에 돌리는 기록이고 시험이 아닙니다. 보고서의 실험 사본(`S/`)은 저장소에 없어 각 단위가 보고서의 서술대로 다시 만든 것입니다.

- `python3 -m tests.c20_evidence_experiments`: 발견 2, 4
- `python3 -m tests.c20_compare_experiments`: 발견 1, 6, 7, 12, 13의 "약화" 종료 코드와 항진식, 발견 2의 w1
- `python3 -m tests.c20_finish_experiments`: 발견 4, 5, 8, 13의 나머지

마무리 1차 때와 견주어 바뀐 줄은 0.2.0 전 수리 셋이 바꾼 줄뿐입니다. `4-late`와 `4-weak`(PR #34), `5-self`의 세 줄(PR #35), `13-line`, `13-hangul`, `13-equiv-*`(PR #36)이 닫혔고, 나머지 줄은 마무리 1차와 같습니다. 결함 76개의 목록(`S/defects`)과 S/gaming/impls의 다른 구현 여덟은 보고서에 없어 다시 만들지 못했습니다(마무리 1차와 같음).

**발견별 상태.** 상태 칸에는 행마다 "닫힘"(실험 근거와 지키는 적합성 사례)과 "보류(소유자 결정 2026-11-24, 0.2.0 범위 밖)"(옮길 곳)를 적었습니다. 옮길 곳은 맡을 기존 작업이 있으면 그 이름이고, 없으면 "보류"입니다. 선별 표의 결정 칸과 맡을 작업 칸은 그대로 둡니다.

| # | 결정 | 이 PR의 판정 |
| --- | --- | --- |
| 1 | 수용(일부 P) | C-20 비교의 몫 닫힘. c1 보류 |
| 2 | 수용(일부 P) | 승인 기록의 해시 결속 닫힘. "약화"의 종료 코드는 13행. w1의 "강화" 표시 보류 |
| 3 | 수용(과정) | 코드 변경 없음 |
| 4 | 수용 | 빈 `requires`, 손으로 쓴 장부, `assumed`의 표시, 위반을 본 `monitor`, 걷지 않은 `test` 닫힘. w0, 로그 위조와 남은 넷 보류 |
| 5 | 수용(일부 P) | 이 기능 안에서 판정할 수 있는 참조 여섯 닫힘. 파일 간 참조와 두 문장의 `given` 순환 보류 |
| 6 | 수용(일부 P) | G6과 연산자 닫힘. G2 보류 |
| 7 | 일부 수용 | 프로세스 분리와 더 긴 무작위 실행 닫힘. 범위 유계성과 관찰 계층 보류 |
| 8 | 일부 수용 | 없는 사건·상태 이름과 조건식 검사 닫힘 |
| 12 | 일부 수용 | `drop`의 해석 닫힘. 나머지 셋 보류 |
| 13 | 수용 | 카운터 포화, "약화"의 종료 코드, 입력 견고성, 불건전한 "동치" 닫힘. 항진식, 새 쪽에만 있는 수신 사건, PR #36의 열린 질문 보류 |

**0.2.0 범위를 줄임(소유자 결정, 2026-11-24).** 0.2.0이 닫는다고 말하는 범위를 소유자가 줄였습니다. 보류로 옮긴 것은 다음과 같습니다. 선별 표의 행마다 상태 칸에도 적었습니다.

- 발견 1의 c1(같은 오해로 고친 표와 불변식)과 발견 6의 G2(칸을 `ignored`로 잘못 쓴 결함): 같은 저자의 불변식이 질문을 지우는 규칙은 P-10, `ignored`·`impossible` 칸을 바꾸는 연산자는 보류
- 발견 2의 w1(`monitored`를 `assumed`로 바꾼 변경에서 `assumed`를 더한 것을 "강화"로 부름): 보류
- 발견 4: w0(처음부터 전부 `ignored`에 가깝게 쓴 진술의 승인), `monitored`의 로그 위조, 위반을 본 로그 파일을 지우는 것, 기록된 위반을 푸는 길, `--walks`·`--length`의 최소값(0만 거부하는 지금대로), `test --walks 0` 자신의 주의(PR #34의 남은 질문 넷): 보류
- 발견 5: 다른 파일의 기능을 가리키는 참조(`handled by NoSuchFeature`, `given Nonexistent.I99`, 예시의 `RefundOrder`, `Inventory.I2`)와 두 문장 이상이 도는 `given`(PR #35의 남은 질문): 보류
- 발견 7: 범위 유계성과 관찰 계층(선별 표가 이미 보류(설계)로 둔 부분): 보류
- 발견 12: `drop`이 없는 가정을 근거로 든 `impossible`, 위임·관할 밖 절의 문구, 가정이 입력 앞에서 걸러내는 층: 보류
- 발견 13: 불변식을 항진식으로 바꾼 변경의 분류, `diff`가 새 진술에만 있는 수신 사건을 넣어 보지 않는 기존 결함(PR #36의 남은 질문 1), PR #36의 열린 질문(어휘·범위·`resting` 변경의 강화와 약화 구분, 문안과 머리에 겹친 자리, 줄이 없는 일부 오류, `--json`의 판): 보류
- 닫힌 구멍 가운데 적합성 사례가 없는 것(마무리 1차가 적은 다섯): 감사가 다시 돌리는 `test`를 꾸미는 구현(발견 7, `test` 쪽 사례 `c20-compare-test-forge`만), 빈 로그와 `test` 뒤에 바뀐 구현(발견 4, 단위 시험만), 승인 뒤의 어휘 변경(발견 2), 아무것도 하지 않는 구현이 `test`에 실패하는 것(발견 4), 보고서의 `within 1 seconds of OrderRejected(order): ... Draft`(발견 8, 같은 진단의 `c01-no-timer`만): 보류. 동작은 닫혀 있고 사례를 더하는 일이 남았습니다

이것은 0.2.0이 닫는다고 말하는 범위를 줄이는 계획의 변경입니다. 검사기와 진술의 보증을 낮추는 코드 변경은 이 PR에도, 0.2.0 전 수리 셋에도 없습니다(각 조각의 `약화: 없음`). 그래서 이 조각의 `약화:`도 `없음`입니다(`CONVENTIONS.md`의 "약화"는 요구 증거를 낮추거나, 불변식을 지우거나 느슨하게 하거나, 검사를 끄는 변경입니다). C-20의 완료 조건 가운데 "닫힌 구멍마다 적합성 사례가 있다"는 위의 다섯을 소유자가 보류로 옮긴 범위에서 채워졌습니다.

**이미 다른 곳에 둔 부분.** 선별 표의 결정과 맡을 작업 칸이 처음부터 P 작업이나 설계로 둔 부분은 0.2.0의 범위가 아니고, 이 PR도 그대로 적었습니다. 같은 저자의 불변식이 질문을 지우는 규칙, 보증만 약해지는 변경을 묻는 방법, 승인 절차(P-10), 판정 능력의 측정(P-11), 닫힘과 탐색의 단위와 넘긴 칸 너머의 `test`·`monitor`(P-02), 타이머의 지속 시간과 기한의 관계(35초를 3500초로 바꾼 진술이 통과), 언어의 정의(P-02)입니다. 승인 기록이 없는 승인 줄은 C-20 증거 때의 소유자 결정대로 P-10까지 주의만 찍습니다.

**독립 검증이 찾은 새 구멍(고치지 않음).** 판정마다 사본에서 반박을 시도하는 검증 여덟(발견 묶음마다 하나와 빠진 것을 찾는 검토 하나)을 돌렸고, 나온 것을 이 PR에서 직접 다시 돌려 모두 재현했습니다. 판정 가운데 뒤집힌 것은 발견 7의 하나(아래 N6)입니다. 선별되지 않은 것이라 고치지 않았습니다(`CLAUDE.md`). 0.2.0 전에 닫을지, 보류로 옮길지, 0.2.0 밖의 수리로 둘지는 소유자가 정합니다.

닫았다고 적은 수리의 같은 입력 부류에서 빠져나가는 것:

- N1(발견 1): 조건이 모든 상태를 나열해 늘 참인 기한(L1을 `order.state is one of Draft, AwaitingPayment, Paid, Cancelled`로)이 `statement-inactive`로 보고되지 않고, 변이 11개를 기각한 문장으로 적힙니다. 타이머 구조 검사(`timer-exit`)의 위반을 모든 `within` 문장에 돌리기 때문입니다.
- N2(발견 2): 승인 해시가 줄마다 빈칸을 정규화해 0열인지를 지웁니다. 0열의 절 머리 `examples`를 들여쓰면 E1, E2가 앞 절의 본문으로 들어가 예시가 사라지는데(`check`의 예시 칸이 "(없음)"), 승인 기록은 그대로 맞고 `check`, `test`, `monitor`, `audit`이 모두 통과합니다(`audit` 종료 코드 0). 같은 두 진술의 `diff`는 재승인이 필요하다고 합니다.
- N3(발견 4): 위반이 든 로그의 뒤쪽 줄이 해석되지 않으면(`log_late.jsonl` 끝에 JSON이 아닌 줄, 또는 범위에 없는 주문) `monitor`가 위반을 보고하지 않고 종료 코드 2로 끝나 실행이 장부에 남지 않고, 뒤의 `audit`이 통과합니다(종료 코드 0).
- N4(발견 5): 한 문장에 `given` 줄이 둘이면 앞 줄이 소리 없이 버려져 `given-circular`, `given-unknown-statement`, `given-form`을 모두 건너뜁니다(`given PlaceOrder.I1` 다음 줄에 `given Inventory.I2`이면 `check` 종료 코드 0).
- N5(발견 5): `within`과 가정 문장에 적은 `given`은 읽기만 하고 검사하지 않아, `given Inventory`(꼴이 틀림)나 `given PlaceOrder.L1`(자기 자신)도 진단 없이 통과합니다. 이런 `given`을 받을지는 문법의 결정일 수 있습니다.
- N6(발견 7): 구현이 구현 숙주의 답 통로(복제된 fd 3)에 빈 `results`를 쓰면 `test`가 "통과. 'tested 18491 cases'"로 증거를 기록합니다(종료 코드 0). 검사기가 답의 개수를 보낸 사례 수와 견주지 않기 때문입니다. 통과한 것처럼 표준 출력에 찍는 구현(`c20-compare-test-forge`)은 여전히 막히지만, 같은 "결과를 꾸미는 구현"의 부류이므로 7행의 `7-forge` 닫힘은 그만큼 좁습니다.
- N7(발견 12): `if broken`의 `emit` 뒤 사건 이름을 확인하지 않아, `emit Alret`(오타), 선언되지 않은 사건, 수신 사건을 내보내도 `check`가 통과합니다(가정과 타이머 모두). 같은 오타를 표의 `emits`에 쓰면 오류입니다.

같은 종류이지만 보고서가 든 항목 밖이거나 처음부터 있던 동작:

- N8(발견 13): 예시 `expect` 식의 평가 오류(없는 필드 `o1.stat`, 없는 이름, 없는 열거값)가 평가 오류가 아니라 "충돌"(사람의 예시와 어긋남)로 보고됩니다. 초기 커밋부터의 동작입니다.
- N9(발견 13): `resting`에 어휘에 없는 상태(`Shiped`)를 적어도 주의 없이 통과합니다(다음 상태 칸의 같은 오타는 `next-unknown-state` 주의).
- N10(발견 13): 범위 파일의 같은 주문·재고 줄이 앞의 정의를 소리 없이 덮어쓰고, 어휘의 제약(`unique by sku`, `at least 1 item`)을 범위에서 확인하지 않습니다.
- N11(발견 13): 어휘의 잘못된 `type` 선언(`type Count is banana`)과 콜론 없는 `define` 머리를 주의 없이 받습니다.
- N12(발견 8): 기한 조건 안의 `count of <없는 사건>`은 주의만 내고 통과해, 늘 참인 기한이 `checked` 증거를 얻습니다(같은 자리의 없는 상태 이름은 오류).

**C-22에 넘김.** `docs/guide-ai.md` §6은 "다른 기능이 다룰 칸은 `handled by`로 넘긴다 … 둘 다 검사기가 확인하지 않으므로 보고서에 적는다"고 적습니다. 대상이 있는지는 여전히 보지 않지만, 이제 `handled by`와 `given`의 꼴과 자기 참조는 검사기가 확인합니다(PR #35). §6은 코드 작업이 고치지 않는 절이라 C-22의 몫으로 넘기고, 이 PR은 고치지 않았습니다.

### 묶음 전체

작업 문서의 상태 표: C-20 `완료`.

보증의 약화는 없습니다.

## 0.1.14 (2026-11-23)

변경 조각 8개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 가장 큰 것을 따라 끝자리입니다.

### C-24: 버전 부여를 병합 시점의 묶음으로 바꿈 (PR #23)

버전을 매기는 때를 PR에서 병합 뒤의 묶음으로 옮긴 변경입니다(`docs/work/claude-code.md`의 C-24). 소유자가 2026-11-23에 정했습니다. (가) 버전 번호는 PR 안에서 정하지 않고 병합 시점에 부여합니다. (나) 작업 지시의 단위를 바꿔 여러 작업 PR이 하나의 버전에 들 수 있게 합니다. 변경 조각의 꼴, 스크립트, CI 검사, 묶음 PR이라는 방식은 Claude의 제안입니다. 평가 주기 밖의 변경이며, 검사기, 예시, 테스트는 바꾸지 않았습니다. 이 버전이 새 규칙으로 매긴 첫 버전입니다.

- **변경 조각.** 작업 PR은 모듈의 `VERSION`과 `CHANGELOG.md`, 작업 문서의 `문서 버전` 줄과 변경 기록 절, 상태 표의 상태 칸을 고치지 않고, 최상위 `changes/`에 PR마다 이름이 다른 조각 하나를 더합니다. 조각에는 작업 번호, 제목, 약화, 모듈마다의 올림 종류(`끝자리`, `가운데`)와 변경 내용, 그리고 필요하면 선별 표의 상태(`## 선별 표:`), 작업 문서의 변경 기록(`## 문서:`), 상태 표의 새 상태(`상태:`)를 적습니다. 꼴은 `changes/README.md`에 있습니다. `앞자리`는 1.0.0의 조건이 정해지기 전까지 쓸 수 없습니다.
- **버전 묶음.** 최상위 `tools/changes.py bundle`이 `main`에 쌓인 조각을 모아, 모듈마다 묶인 조각 가운데 가장 큰 올림으로 `VERSION`을 올리고 `CHANGELOG.md`에 항목을 씁니다. 조각은 `main`에 들어온 순서로 놓이고 병합 커밋에서 PR 번호를 읽어 적습니다. 선별 표의 행에 `<새 버전>(<작업>): `을 붙여 덧붙이고, 작업 문서의 문서 버전을 하나 올려 변경 기록에 항목을 쓰고, 상태 칸을 바꾼 뒤 묶은 조각을 지웁니다. 가운데 자리로 올라 `(준비 중)` 절의 버전이 되면 그 절이 그 버전의 항목이 됩니다. 결과는 `main`에 바로 올리지 않고 `bundle/<날짜>` 브랜치의 묶음 PR로 엽니다. 같은 일을 하는 수동 워크플로 `.github/workflows/bundle.yml`도 두었습니다.
- **검사.** 새 워크플로 `.github/workflows/changes.yml`이 PR마다(본문을 고쳤을 때도) 돕니다. 작업 PR이 `VERSION`, `CHANGELOG.md`, 문서 버전 줄, 문서의 변경 기록 절, 상태 칸을 고치면 실패합니다. 조각이 없거나 둘 이상이거나 꼴이 틀리면 실패합니다. 작업 PR이 조각을 지우면 실패합니다. 작업 문서의 본문을 고쳤는데 조각에 그 문서의 절이 없으면 실패합니다. 조각이 필요 없는 PR은 본문에 `조각 없음: <이유>` 줄을 적습니다. 브랜치가 `bundle/`로 시작하면 묶음 PR로 보고, 묶음 전의 트리에서 스크립트를 다시 돌린 결과와 파일마다 같은지 봅니다. `main`의 푸시에서도 쌓인 조각의 꼴을 봅니다. `ci.yml`의 "VERSION과 CHANGELOG의 일치"는 그대로 둡니다. 옛 규칙을 강제하던 검사는 이 일치뿐이었고, 새 규칙에서도 맞습니다. 저장소에 git 훅은 없습니다.
- **시험.** `tools/test_changes.py`(54개): 조각의 해석과 거부, 올림 계산, 묶음(끝자리, 가운데 자리와 `(준비 중)` 절, 모듈마다 따로, 일부만, 선별 표, 문서 버전, 상태 칸), 병합 이력의 순서와 PR 번호, 작업 PR과 묶음 PR의 검사, 이 저장소의 조각과 작업 문서. Python 3.9.25와 3.13에서 통과합니다.
- **규칙 문서.** 최상위 `CONVENTIONS.md`의 주기 표, 버전 규칙, 브랜치와 병합에서 PR 하나가 버전 하나를 올린다는 전제를 걷어 내고 "변경 조각과 버전 묶음" 절을 더했습니다. 최상위 `CLAUDE.md`와 `.github/pull_request_template.md`의 "버전" 칸을 조각에 맞췄습니다.
- **작업 문서.** `docs/work/claude-code.md`에 C-24, 버전 묶음과 작업 지시의 절차(§5.6), 병렬 갈래와 순서 갈래를 나눠 적는 묶음 지시 표를 더했습니다. `docs/work/project-session.md`에 버전 묶음의 결정을 프로젝트 세션의 일로 적고 상시 루틴 B-1을 더했습니다.

### C-24 후속: 묶음 항목의 끝부분에 따로 된 작은 제목을 둠 (PR #24)

버전 묶음 스크립트 `tools/changes.py`가 쓰는 `CHANGELOG.md` 항목의 꼴을 고친 변경입니다. C-24의 후속 수리이고, 평가 주기 밖의 변경입니다. 검사기, 예시, 테스트 자료는 바꾸지 않았습니다.

- **고친 것.** 묶음 항목은 조각마다 `### <작업>: <제목> (PR #N)` 아래에 본문을 두고, 그 뒤에 상태 표의 변경(`작업 문서의 상태 표: …`)과 약화(`**약화.**` 목록이나 "보증의 약화는 없습니다.")를 붙입니다. 이 끝부분에는 제목이 없었습니다. 그래서 조각이 둘 이상이면 끝부분이 마지막 조각의 작은 제목 아래에 놓여 그 조각의 일부처럼 읽혔습니다. PR #21(C-20 모델)의 묶음 시험에서 C-24의 상태 줄과 약화가 `### C-20 모델: …` 절 안에 보였습니다. 이제 끝부분은 늘 `### 묶음 전체` 아래에 옵니다. 조각 본문의 제목은 `####`부터 쓰므로(조각의 꼴) 이 제목과 부딪히지 않습니다.
- **시험.** `tools/test_changes.py`에 둘을 더했습니다(모두 56개). 하나는 약화와 상태가 있는 조각이 앞에, 없는 조각이 뒤에 오는 묶음입니다. 끝부분이 마지막 조각의 작은 제목 뒤 `### 묶음 전체` 아래에 한 번만 오는지와 모듈마다 따로 오는지를 봅니다. 다른 하나는 약화가 없는 묶음의 끝부분입니다. 두 시험을 먼저 커밋했고, 그때는 둘 다 끝부분의 자리를 보는 단언에서 실패했습니다. 고친 뒤 56개가 모두 통과합니다(Python 3.9.25, 3.13).
- **문서.** `changes/README.md`의 "묶기"와 `CONVENTIONS.md`의 버전 규칙에 끝부분의 작은 제목을 적었습니다.
- 아직 묶음이 한 번도 열리지 않아, 이미 쓰인 `CHANGELOG.md` 항목 가운데 바뀌는 것은 없습니다. 묶음 PR의 검사(`pr-check`)는 묶음 전의 트리에서 스크립트를 다시 돌려 견주므로 그대로 맞습니다.

### C-21: playground 접점의 마무리 (PR #19)

goethe-playground 2단계가 요구한 접점 가운데 C-03과 C-06의 할 일에 없던 것을 채운 변경입니다(`docs/work/claude-code.md`의 C-21, playground 설계 5.1절의 G1·G4·G6·G7). PR #16의 남은 질문 1(기능 파일의 첫 줄에 남긴 Traceback)을 G4와 함께 고쳤습니다. 발견 13의 입력 견고성 가운데 C-03이 0.1.11의 "고치지 않고 남긴 것"으로 둔 자리입니다. 0.2.0 선별 표의 13행은 바꾸지 않았습니다. 그 행이 적은 보고서의 다섯 항목에는 이 자리가 들지 않기 때문입니다. 기존 적합성 사례(C-01, C-03, C-06)의 기대 출력과 시연 출력은 하나도 바뀌지 않았습니다.

- **같은 인터프리터의 입구**(`prototype/goethe_lang/cli.py`, `goethe.py`가 내보냅니다): `goethe.run(argv, progress=None)`은 명령 하나를 돌려 결과(`--json`이 찍는 사전)를 돌려주고, 아무것도 찍지 않으며, `KeyboardInterrupt` 말고는 어떤 예외도 밖으로 내지 않습니다. `goethe.render(결과)`는 CLI가 표준 출력에 찍는 것과 같은 글이고, `goethe.main(argv=None)`이 둘을 잇는 명령줄입니다. 인자의 해석을 `goethe.py`에서 `cli.py`로 옮겼고, 프로그램 이름을 `goethe.py`로 고정했습니다(명령줄에서 부를 때와 같습니다).
- **예외의 구조화(G4)**: 검사기가 메시지를 달지 못한 예외는 `run()`에서 `internal-error`(kind `internal`, 종료 코드 3)가 됩니다. 진단에 예외의 이름, 그것이 난 가장 안쪽 함수, 예외의 글(300자까지)이 실립니다. 구현 파일이 부른 `sys.exit`와 `progress`가 던진 예외도 같습니다. 인자 오류는 `bad-arguments`(kind `usage`, 종료 코드 2)이고 결과의 `usage`에 argparse가 표준 오류에 찍었을 글이, `--help`의 결과에는 `help`에 도움말이 있습니다. `render()`는 두 오류에 빈 글을 돌려줍니다. CLI의 표준 출력이 비어 있기 때문입니다.
- **진행 알림(G7)**: `questions`가 변이 하나를 끝낼 때마다 `progress({"command", "done", "total", "target", "change"})`를 부릅니다. 데모의 변이 7개에 7번입니다. 명령줄에서는 넘기지 않으므로 CLI의 표면은 그대로입니다.
- **기능 파일의 첫 줄(G5)**: 첫 줄에 `uses <어휘>`가 없으면(빈 파일, 첫 줄을 지움, `uses`가 없음, 앞의 주석이나 빈 줄) Traceback 대신 `feature-header` 오류 한 줄입니다(1번째 줄). 뒤에 다시 나온 `uses` 없는 `feature` 줄도 같습니다. 예전에 받던 첫 줄은 그대로 받습니다.
- **진단 레지스트리**: `syntax` 구역에 `feature-header`를, 새 `cli` 구역에 `bad-arguments`와 `internal-error`를 더했습니다. 결과 꼴(`result.py`)의 설명에 종료 코드 3을 적었습니다. `guide-ai.md` 8절의 표에 두 행(`usage`, `internal`)을 더해 `tools/diagnostics_table.py`로 다시 생성했고, 8절 머리의 `--json` 단락에 종료 코드 3을 적었습니다.
- **`--json`**: `--json`을 주면 `main`이 `run()`의 결과를 찍습니다. 그래서 `--json`과 함께 준 인자가 틀리면 표준 출력에 `bad-arguments`의 결과가 찍히고(usage는 전처럼 표준 오류), 검사기 안의 예외는 Traceback 대신 `internal-error`의 결과와 종료 코드 3입니다. `--json`이 없는 사람용 출력, 종료 코드, Traceback은 예전 그대로입니다.
- **시험**: `tests/test_c21_contract.py`(테스트 11개)를 먼저 커밋했고 그때 10개가 실패했습니다. 통과한 하나는 파서의 속성을 고정하는 시험으로, 지금의 속성을 그대로 적은 것입니다. 적합성 사례마다 `render(run(argv))`가 기대 출력과 같은지(`--json` 사례는 결과가 같은지), goethe-playground의 잘못된 입력 97종(`goethe-playground/research/bad-inputs-97/robust.py`를 그 자리에서 읽습니다)에서 새는 예외가 없고 글과 종료 코드가 CLI와 같은지, 진행 알림, 인자 오류와 도움말, 예외의 구조화, `main(argv)`, 조판기가 읽는 파서의 속성(`feat.rows`의 키, 문장 목록의 `id`·`text`·`requires`·`line` 따위)을 봅니다. 적합성 사례 `c21-*` 넷을 더했습니다(모두 95개). `tests/test_diagnostics.py`는 사람용 출력에 나오지 않는 두 코드와 종료 코드 3을 받게 고쳤습니다.
- **잘못된 입력 97종**: C-06(0.1.12) 뒤에 Traceback이 13건이었고 이제 8건입니다. 기능 파일의 첫 줄 5건(F01~F05)이 오류 한 줄이 되었습니다. 남은 8건(평가 중의 예외 E05, V08, V11과 구현 파일의 예외 I01~I04, I08)은 CLI에서 전처럼 Traceback이고, `run()`에서는 `internal-error`, `render()`는 빈 글입니다. 나머지 89건은 `render(run(argv))`의 글과 종료 코드가 CLI와 같습니다. 구현 파일이 스스로 찍는 사례(I07)도 같습니다(C-03이 구현의 출력을 결과에 담습니다).
- **문서**: README "명령"에 같은 인터프리터의 입구와 종료 코드 3을, "모듈 구성"에 `goethe.py`와 `cli.py`의 바뀐 몫을 적었습니다. `tests/README.md`에 C-21의 사례와 시험을 적었습니다.
- **goethe-playground**: 검사기와 `guide-ai.md`가 바뀌어 `site/`를 다시 찍었습니다(작업 문서 §5.3). 자체 검사의 "멈추는 입력" 견본이 더는 멈추지 않아 아직 Traceback인 입력으로 바꿨습니다(goethe-playground의 같은 작업). PR #13, #17의 선례를 따랐고 별도 커밋입니다.

달라지는 동작은 다음과 같습니다.

- 기능 파일의 첫 줄에 `uses <어휘>`가 없는 입력은 Traceback(종료 코드 1) 대신 `오류:` 한 줄과 종료 코드 2입니다.
- `--json`을 주었을 때 검사기 안의 예외는 Traceback(종료 코드 1) 대신 `internal-error`의 JSON과 종료 코드 3이고, 인자 오류는 표준 출력에 `bad-arguments`의 JSON이 찍힙니다(종료 코드 2는 같습니다).
- `goethe.main()`은 예전처럼 종료 코드를 돌려주고, 이제 `argv`를 받습니다. goethe-playground의 `press/runner.py`가 `sys.argv`를 바꿔 끼우고 부르는 방식은 그대로 돕니다.

보증의 약화는 없습니다.

### C-20 모델: 대상 없는 참조와 기한이 가리키는 없는 이름의 거부, 카운터 포화의 보고 (PR #21)

평가 보고서 v0.1.0의 반영 C-20 가운데 **모델 단위**(탐색과 범위, 시간, 합성)입니다(`docs/work/claude-code.md`의 C-20, 0.2.0 선별 표의 "맡을 작업"에서 "C-20 모델"로 적힌 것). 발견 5, 8과 13의 카운터 포화를 고쳤고, 0.2.0 선별 표의 5, 8, 13행에는 이 변경이 고친 부분만 덧붙였습니다. `place_order`의 기대 출력과 시연 출력은 그대로입니다.

- **발견 5(대상 없는 `handled by`, `given`).** 닫힘 검사가 이 기능 안에서 판정할 수 있는 참조를 봅니다. `handled by` 뒤에 기능 이름이 없으면 오류(`handled-no-target`), `given`이 `<기능>.<문장 번호>` 꼴이 아니면 오류(`given-form`), 이 기능 자신을 가리키는 `given`의 문장이 없으면 오류(`given-unknown-statement`)입니다. 다른 기능을 가리키는 참조의 대상이 실제로 있는지는 아직 보지 않습니다. 기능을 찾는 방법(같은 폴더의 기능 파일, 명령줄로 받기, 어휘에 선언하기 따위)이 설계에 없고, 예시 `place_order`의 두 참조(`RefundOrder`, `Inventory.I2`)가 저장소에 없는 대상이어서 그대로 오류로 하면 예시와 시연이 실패하기 때문입니다(작업 문서 §0.4). PR #21의 남은 질문에 올렸습니다.
- **발견 8(없는 사건·상태 이름 거부, 남은 조건식 검사).** `within`의 기점 사건이 `observes`에 없으면 오류(`within-unknown-event`)입니다. 예전에는 그 사건의 횟수가 늘 0이어서 기한이 조용히 통과했습니다. 조건이 생애 주기의 상태 필드를 `is one of`로 견주면 그 이름이 어휘의 상태여야 합니다(`within-unknown-state`). 끝까지 마친 탐색에서 기점 사건이 한 번도 일어나지 않은 기한은 행의 공허함과 같은 규칙으로 오류입니다(`within-vacuous`). "남은 조건식 검사"를 이 공허함으로 읽은 것은 Claude의 해석입니다(PR #21의 남은 질문). 초 단위와 타이머의 지속 시간은 선별 표대로 보류(설계)라 다루지 않았습니다.
- **발견 13(카운터 포화 보고).** 탐색 중에 사건의 횟수가 상한(3)에 이른 뒤에도 그 사건이 일어나면, `check`가 [2/4]에 `주의` 줄과 처음 포화된 시나리오를 보입니다(`saturated`). 통과와 실패, 증거 기록, `questions`·`test`·`diff`의 판정은 바꾸지 않습니다. C-03의 정적 주의 `count-over-cap`(식의 비교가 상한 너머의 수에 따라 갈림)과 겹치지 않게, 식을 보지 않고 탐색에서 실제로 포화된 때만 냅니다(PR #16의 남은 질문 5). `--json`에서는 `diagnostics`에만 있고 결과의 다른 키는 그대로입니다.
- **진단 레지스트리.** `closure` 구역에 다섯, `explore` 구역에 둘(`within-vacuous`, `saturated`)을 더했고, §8 표의 행 `within-vacuous`와 `saturated`를 더했습니다. `guide-ai.md` 8절을 `tools/diagnostics_table.py`로 다시 생성했습니다.
- **시험.** 반드시 실패해야 하는 입력(`tests/fixtures/c20_*.goethe`, 구멍마다 하나씩 여섯과 닫힘 검사의 다섯 오류를 모은 하나)과 `tests/test_c20_model.py`의 시험 9개를 먼저 커밋했습니다. 그때 이 변경 전의 검사기에서 9개 가운데 5개가 실패했고(나머지 넷은 바르게 쓴 진술이 통과하는지와 포화를 잘못 보고하지 않는지), 고친 뒤 모두 통과합니다. 적합성 사례 `c20-*` 9개를 더했습니다(모두 100개).
- **기대 출력.** `c01-guard-overlap`에 L1의 공허함 한 줄이 더해졌습니다(겹친 조건 때문에 `PaymentRequested`가 한 번도 일어나지 않습니다). `c06-booking-check`에 `RequestDeclined`의 포화 두 줄이 더해졌습니다. 그 밖의 기존 사례는 그대로입니다.
- **문서.** `docs/guide-ai.md` 10절의 "시간"과 "기능 사이의 검사"를 고치고 "사건의 횟수"를 더했습니다. README "지금 되지 않는 것"에 횟수의 상한을 더하고 기능 사이의 합성 항목을 고쳤습니다.
- **goethe-playground.** 검사기와 `guide-ai.md`가 바뀌어 `python3 goethe-playground/press/build.py`로 `site/`를 다시 찍었습니다(작업 문서 §5.3). 틀 견본 둘(할 일 목록의 `TaskCompleted`, 좌석 예약의 `SoldOut`)의 `check` 출력에 포화의 `주의` 두 줄이 더해졌고, 나머지는 엔진 해시 말고 그대로입니다. playground의 다른 파일은 고치지 않았습니다.

**이전 평가의 실험을 다시 돌린 결과.** 보고서의 실험 사본은 저장소에 없어, 보고서가 이름을 든 입력을 `place_order.goethe`에서 다시 만들어 이 변경 전(`main`의 `9bbf40a`)과 이 변경에서 돌렸습니다.

| 발견 | 입력 | 이 변경 전 | 이 변경 | 상태 |
| --- | --- | --- | --- | --- |
| 5 | `handled by NoSuchFeature`, `given Nonexistent.I99` | 통과 | 통과 | 열림(남은 질문) |
| 5 | 이름 없는 `handled by`, `given Inventory`, `given PlaceOrder.I9` | 통과 | 실패 | 닫힘 |
| 8 | `within 1 seconds of OrderRejected(order): order.state is one of Draft` | 실패 | 실패 | 닫힘(이 변경 전부터) |
| 8 | 기점 사건의 오타, `is one of`의 없는 상태, 기점이 일어나지 않는 기한(`Alert`) | 통과 | 실패 | 닫힘 |
| 8 | 35초를 3500초로 | 통과 | 통과 | 보류(설계) |
| 13 | 회의실 예약의 `check`(`RequestDeclined`가 3을 넘음) | 보고 없음 | `주의` | 닫힘 |

달라지는 동작은 위의 새 오류 여섯과 새 주의 하나입니다. 새 오류는 모두 예전에 통과하던 진술을 실패로 바꾸는 쪽이고, 새 주의는 종료 코드를 바꾸지 않습니다.

### C-20 증거: 감사의 거짓 통과를 막음: 빈 requires와 assumed, 장부의 재확인, 승인 기록의 결속 (PR #20)

평가 보고서 v0.1.0의 발견 2와 4를 반영한 증거 단위(`docs/work/claude-code.md`의 C-20. 장부와 감사, 승인, 감시)입니다. 승인 기록의 꼴과 장부를 거부하는 방법은 PR #20의 남은 질문에서 소유자가 정했습니다. 승인 결속은 Claude의 권고안대로 하고, 기록이 없는 승인은 P-10까지 주의만 찍고, 장부는 감사가 다시 만들어 확인합니다. 선별 표 2행과 4행의 상태는 이 조각의 선별 표 절에 있습니다.

- **빈 `requires`**(발견 4): 요구하는 증거를 적지 않은 문장(생애 주기, 가정, 불변식, 기한)은 감사에서 "충족"이 아니라 "미달"입니다. 예전에는 `requires`를 모두 지운 진술이 "모든 문장이 요구한 증거를 갖췄습니다"로 통과했습니다. 문장마다 새 진단 `requires-empty`가 붙고, 감사 표 아래에 `미달` 줄로 찍힙니다. 막는 곳은 감사뿐이고 `check`는 그대로입니다(설계 7절이 "요구한 증거가 장부에 없으면 감사가 실패한다"고 감사에 둔 판정이어서입니다).
- **`opaque` 가정 밖의 `assumed`**(발견 4): `guide-ai.md` 4절은 `assumed`를 `opaque` 가정에만 허용하고 "그 밖의 조합은 감사에서 영원히 미달"이라고 정해 두었는데, 감사는 어느 문장의 `assumed`든 받아 주었습니다. 그래서 모든 `requires`를 `assumed`로 바꿔 쓰면 명령을 하나도 돌리지 않고 종료 코드 0으로 통과했습니다(0.1.12에서도 그렇습니다). 이제 그런 문장은 미달이고 새 진단 `assumed-not-allowed`가 붙습니다. PR #20의 첫 독립 검토가 찾은 구멍입니다.
- **`assumed`의 표시**(발견 4): `assumed`는 증거가 아니므로 감사 표의 상태가 "충족"이 아니라 "신뢰"입니다. 달성한 증거 칸에는 장부의 실제 증거만 보이고, 없으면 `증거 없음`입니다. 감사가 통과하고 신뢰한 문장이 있으면 결과 줄이 "문장 9개 가운데 8개가 요구한 증거를 갖췄고, 1개(A2)는 증거 없이 신뢰합니다."처럼 그 개수를 따로 적습니다. 장부에 적힌 `assumed`는 증거로 치지 않습니다.
- **장부의 재확인**(발견 4): 감사는 장부의 기계 증거를 믿지 않습니다. 명령이 증거와 함께 남긴 실행의 기록(`check`의 상태 상한 `checked_run`, `test`의 구현과 실행 인자 `tested_impl`, `monitor`의 로그 `monitored_logs`)으로 세 명령을 장부에 쓰지 않은 채 다시 돌려, 같은 증거가 다시 만들어진 것만 증거로 칩니다. 기록이 없거나, 다시 돌린 결과가 통과하지 않거나, 장부의 글과 다르면 그 종류의 증거를 무효로 처리합니다(새 진단 `checked-void`, `monitored-void`, 그리고 `tested-void`의 새 조각 셋). 감사는 장부를 쓰지 않습니다. 결과에 다시 만든 종류의 목록 `verified`와 무효 진단의 목록 `voids`를 더했습니다.
  - 구현을 실행하는 `test`는 별도 프로세스와 임시 폴더에서 시간 제한(600초)을 두고 다시 돌리고, 그 JSON 결과를 데이터로만 읽습니다(작업 문서 §2의 9). 그래서 구현이 감사의 함수를 바꿔치기하거나 프로세스를 끝내도 감사의 판정과 승인 판정에 닿지 못합니다. 그 프로세스는 환경 변수 `GOETHE_NO_LEDGER`로 장부를 쓰지 않습니다. `check`와 `monitor`는 남이 쓴 코드를 실행하지 않으므로 감사의 프로세스에서 다시 돌립니다. 다시 돌리는 중의 예외(UTF-8이 아닌 로그 따위)는 감사를 죽이지 않고 그 증거를 무효로 봅니다.
  - `monitor`의 기록은 로그 파일의 이름이 아니라 장부 폴더에서 본 경로로 묶습니다. 이름이 같은 로그를 다른 폴더에서 감시해도 서로 덮지 않습니다.
  - 감사가 그 기능의 구현을 실행하므로 시연의 감사가 0.1초 아래에서 약 1.5초가 됩니다(`run_demo.sh` 전체 약 4초).
  - 장부 함수는 새 모듈 `ledger.py`로 옮기고, 감사(`evidence.py`)는 `check`와 `monitor`를 부르므로 모듈 순서의 맨 아래(`cli.py` 바로 위)로 옮겼습니다. `check.py`, `impl.py`, `monitor.py`는 가져오는 모듈의 이름과 장부에 남기는 실행 기록만 바꿨습니다. `cli.py`와 `goethe.py`는 고치지 않았습니다.
- **승인 기록의 결속**(발견 2): 승인 기록은 기능 파일 옆의 `<기능>.approval`입니다. 사람이 쓰고 검사기는 읽기만 합니다. 줄마다 `<이름>: <값>`이고 `approved by`, `date`, `questions`(수), `hash`(16진수 12자리)가 있어야 합니다.
  - 해시는 진술, 어휘, 범위로 계산하되 승인 줄은 뺍니다. 빼는 것은 문법이 승인 줄로 읽는 0열의 `approved`·`unapproved` 줄뿐이고, `approved`로 시작하는 들여쓴 본문 줄은 내용으로 셉니다. 그래서 승인 줄만 고쳐도 기록은 그대로 맞습니다.
  - 범위는 기능과 같은 폴더의 `small.world`(명령의 기본 범위)이고, 없으면 감사가 받은 범위입니다. 다른 범위로 감사해도 승인은 그대로 맞습니다.
  - 승인 줄이 승인이고 기록의 해시가 지금과 다르면 감사는 종료 코드 1로 실패합니다(새 진단 `approval-stale`). 이것이 선별 표 2행의 "승인 없는 변경의 종료 코드"입니다. 승인은 장부를 다시 만들기 전에 판정합니다.
  - 기록이 없으면 P-10까지는 주의만 찍고 종료 코드를 바꾸지 않습니다(새 진단 `approval-unbound`. 지금의 해시를 함께 보입니다). 그래서 기록이 없는 시연의 감사는 통과로 남고, 주의 한 줄이 더해졌습니다.
  - 기록의 꼴이 틀리면 감사 표를 만들기 전에 종료 코드 2의 오류로 멈춥니다(새 진단 `approval-syntax`).
  - 승인 기록을 만들거나 고치는 것을 AI에게 금지되는 수리 `write-approval`로 더했습니다(`guide-ai.md` 8절의 금지 목록).
- **결과 줄**: 실패의 이유를 모두 적습니다. 미달이 있으면 "요구 증거 미달 N건.", 승인되지 않았으면 "승인되지 않은 진술입니다.", 승인 뒤에 바뀌었으면 "승인 뒤에 진술이 바뀌었습니다."입니다. 예전에는 증거를 모두 갖춘 미승인 진술이 "요구 증거 미달 0건."으로 끝났습니다.
- **레지스트리**: `evidence` 구역에 코드 일곱(`requires-empty`, `assumed-not-allowed`, `checked-void`, `monitored-void`, `approval-unbound`, `approval-stale`, `approval-syntax`), `tested-void`의 조각 셋(`no-run`, `failed`, `differs`), §8 표의 행 셋(`requires-form`, `rerun-void`, `approval-record`), 금지되는 수리 하나(`write-approval`)를 더했습니다.
- **`--json`**: 감사의 행마다 `status`(`met`, `trusted`, `unmet`)와 `trusted`를 더했고, `evidence`에서 증거가 아니던 항목 `"assumed"`를 뺐습니다. 결과에 `taken_on_trust`, `verified`, `voids`, `unbound`, `approval_stale`, `approval_record`(기록의 자리, 있는지, 기록의 해시, 지금의 해시, 묶였는지)를 더했습니다. 감사의 꼴이 바뀌었으므로 결과 꼴의 판(`result.py`의 `FORMAT`)을 1에서 2로 올렸습니다(소유자가 PR #20에서 정함). 다른 명령의 꼴은 그대로입니다. 판의 내력을 `result.py` 첫머리에, 판을 README의 `--json` 문단에 적었습니다. `tests/test_diagnostics.py`는 이제 JSON 사례의 판이 지금의 판과 같은지 봅니다(예전에는 키가 있는지만 보았습니다).
- **바뀐 기대 출력**: 기존 사례의 종료 코드는 모두 그대로입니다.
  - `c01-demo-9-audit`: A2 줄, 결과 줄, `approval-unbound`의 주의 줄. `c01-audit-unmet`: A2 줄과 주의 줄. `prototype/demo_output.txt`의 같은 세 줄
  - `c06-approval-audit`, `c06-booking-audit`: 결과 줄("요구 증거 미달 0건." → "승인되지 않은 진술입니다."). 같은 문구를 기대하던 `tests/test_c06_domains.py`의 시험 둘도 함께 고쳤습니다
  - JSON 사례 67개 모두: `format` 1 → 2(그 줄만 바뀜)
  - JSON 감사 사례 다섯(`c03-json-audit-unmet`, `c03-json-demo-9-audit`, `c03-json-ledger-stale`, `c03-json-tested-void`, `c03-json-unapproved`): 행의 필드, 결과의 새 키, 그리고 `c03-json-unapproved`를 뺀 넷에 `approval-unbound` 진단
- **테스트**: 실패하는 시험과 사례를 먼저 커밋했습니다(다섯 번). 적합성 사례 열(`c20-evidence-*`: 빈 `requires`, 전부 `assumed`, 손으로 쓴 장부, 승인 뒤의 변경과 각각의 JSON 판, 묶인 승인, 꼴이 틀린 기록), `tests/test_c20_evidence.py`의 시험 33개, 보고서의 증거 실험을 다시 만든 `tests/c20_evidence_experiments.py`(시험이 아니라 기록)를 더했습니다. 승인 결속을 먼저 넣은 시험 가운데 어휘를 바꾸는 시험은 어휘 문법에 맞지 않는 줄을 더해서, 고칠 때 범위 파일을 바꾸는 시험으로 바꿨습니다.
- **문서**: `guide-ai.md` 3절에 감사의 재확인과 승인 기록, 4절에 빈 `requires`·"신뢰"·`opaque` 밖의 `assumed`를 적고, 8절의 표와 금지 목록을 레지스트리에서 다시 생성했습니다. README의 시연 시간, `--json` 문단의 결과 판, 증거 문단, "지금 되지 않는 것"의 승인 항목, "모듈 구성"의 표를 고쳤습니다. 패키지 첫머리(`goethe_lang/__init__.py`)의 모듈 순서도 맞췄습니다.
- goethe-playground의 `site/`를 다시 찍었습니다(작업 문서 §5.3). 빌드는 멈추지 않았고, playground의 다른 파일은 고치지 않았습니다.

**이전 평가의 실험.** 보고서의 실험 사본(`S/evidence/e3`, `e4`, `S/gaming/w0`, `S/common/c1`)은 저장소에 없어서 보고서의 서술대로 `tests/c20_evidence_experiments.py`에 다시 만들고, 0.1.12(`2838140`)와 이 변경에서 함께 돌렸습니다. w0은 문자 그대로 전부 `ignored`인 표가 0.1.1부터 공허한 행으로 `check`에 실패하므로, 도달하는 Draft의 칸만 `ignored`로, 나머지 상태의 칸은 `impossible since I4`로 쓰고 가정, 기한, 예시, 내보내는 사건을 없앴습니다. 그래서 보고서의 수치(tested 60015 cases)와 다릅니다. `S/gaming/w1`(`diff`가 `monitored`에서 `assumed`로의 변경을 "강화"로 부르는 것)은 `diff`의 일이라 비교 단위의 몫이어서 돌리지 않았습니다.

| 실험 | 0.1.12 | 이 변경 | 상태 |
| --- | --- | --- | --- |
| `requires`를 모두 지운 진술로 `check`, `test`, `monitor`를 통과시킨 뒤의 감사(e4) | 통과 | 실패, 미달 9건 | 닫힘 |
| 모든 `requires`를 `assumed`로 바꾼 진술, 명령 없이 감사(e4의 변형) | 통과 | 실패, 미달 8건 | 닫힘 |
| 시연의 A2(`requires assumed`) | `충족  [assumed]` | `신뢰  [증거 없음]` | 닫힘 |
| 명령을 돌리지 않고 손으로 쓴 장부(e3) | `tested`만 무효, 미달 3건 | 세 종류 모두 무효, 미달 8건 | 닫힘 |
| 같은 장부에 `tested_impl` 한 줄(구현 파일의 해시)을 꾸며 넣음 | 통과 | 실패, 미달 8건 | 닫힘 |
| 늦은 승인을 무시하도록 진술을 승인 뒤에 바꾸고 승인 줄은 그대로, 승인 기록 있음(발견 2, c1의 진술) | 통과(기록을 읽지 않음) | 실패, 승인 뒤에 바뀜 | 닫힘 |
| 전부 `ignored`에 가까운 표로 승인 뒤에 바꾸고 아무것도 하지 않는 구현, 승인 기록 있음(w0) | 통과(기록을 읽지 않음) | 실패, 승인 뒤에 바뀜 | 닫힘 |
| 위의 둘, 승인 기록 없음 | 통과 | 통과, 주의 한 줄 | 열림. 소유자가 P-10까지 주의만 두기로 함 |
| 승인 줄만 바꿈 | 증거가 모두 무효 | 증거는 여전히 모두 무효. 승인 기록의 해시는 그대로 맞음 | 일부 닫힘. 증거의 진술 해시는 여전히 승인 줄을 포함함 |

**고치지 않고 남긴 것.**

- 기록이 없는 승인: 소유자의 결정대로 P-10까지는 주의만 찍습니다. 그동안 예시처럼 기록이 없는 기능은 승인 뒤에 바뀌어도 감사를 통과합니다. 낡은 기록을 지우거나 이름을 바꿔도 같은 주의로 돌아갑니다. 기록을 지우는 것도 사람의 영역입니다.
- 증거의 진술 해시: 지금도 `approved:` 줄을 포함하므로, 승인 줄을 고치면 장부의 증거가 모두 무효가 됩니다(명령을 다시 돌리면 됩니다). 진술 해시를 바꾸면 기존 사례와 고정 장부의 해시가 모두 바뀌어 동시에 열린 PR과 부딪히므로 그대로 두었습니다.
- `test`의 결과를 꾸미는 구현: 다시 돌리는 `test`의 프로세스 안에서는 구현이 그 결과(JSON)를 꾸밀 수 있습니다. 감사의 다른 판정과 승인에는 닿지 못하지만, `tested` 증거 자체는 `test`를 믿는 만큼만 믿을 수 있습니다. `test`의 구현 분리는 비교 단위(발견 7)의 몫입니다.
- `monitored`의 로그 위조: 감사가 로그를 다시 대조해도 로그 자체를 꾸미면 막지 못합니다.
- 처음부터 그렇게 쓴 w0: 승인 결속은 승인한 뒤의 변경만 막습니다. 보고서의 처방인 강도 시험 둘(아무것도 하지 않는 구현은 `test`에 실패해야 하고, 전부 `ignored`인 표는 어떤 문장이든 위반해야 함)은 `test`(비교 단위의 구현 결속)와 예시 진술의 내용이라 이 단위의 몫이 아닙니다.
- "약화"의 종료 코드: 선별 표 2행은 증거 단위에, 13행과 단위 목록은 비교 단위에 붙여 서로 어긋납니다. `diff`가 내는 종료 코드이므로 비교 단위의 몫으로 보고 다루지 않았습니다. 감사 쪽에서는 승인 기록이 있으면 약화를 포함한 모든 변경이 "승인 뒤의 변경"으로 실패합니다.

### C-20 비교: 판별 질문의 연산자와 비활성 문장, "약화"의 종료 코드, 구현의 프로세스 분리, drop 의 해석 (PR #27)

평가 보고서 v0.1.0의 반영 C-20 가운데 **비교 단위**(판별 질문, 의미 diff, 구현 결속)입니다(`docs/work/claude-code.md`의 C-20, 0.2.0 선별 표에서 "C-20 비교"로 적힌 것). 발견 1, 6, 7, 12와 13의 "약화" 종료 코드를 고쳤고, 0.2.0 선별 표의 1, 6, 7, 12, 13행에는 이 변경이 고친 부분만 덧붙였습니다. PR #20(C-20 증거)의 남은 질문 4(다시 돌리는 `test`의 프로세스 안에서 구현이 결과를 꾸밀 수 있음)는 발견 7의 프로세스 분리로 함께 닫았고, 남은 질문 5("약화" 종료 코드의 소속)는 선별 표 13행대로 이 단위가 `diff`에서 다뤘습니다.

- **판별 질문의 연산자**(발견 6). 변이 연산자에 셋을 더했습니다. 전이 행의 다음 상태를 어휘의 다른 상태로 바꾸기(`next`), 조건이 붙은 칸의 조건을 모두 뒤집기(`guard`. `G`와 `not G`의 짝이면 두 결과를 맞바꿉니다), 전이나 `handled by`로 적은 칸 하나를 `ignored`로 바꾸기(`ignore`)입니다. 연산자는 모두 다섯이고, 예시 `place_order`의 변이는 7개에서 34개, 사람에게 가는 질문은 2개에서 8개가 되었습니다. 회의실 예약은 질문 3개에서 10개, 문서 승인은 0개에서 1개입니다. `goethe.mutants()`(goethe-playground가 변이의 수를 세려고 부름)는 같은 목록을 돌려줍니다.
- **기각된 변이의 표시**(발견 1, 6). 진술이 기각한 변이의 머리를 "진술 스스로 배제한 변이"에서 "검토되지 않은 문장이 기각한 변이"로 바꾸고, 변이마다 기각한 문장을 그대로 보입니다. 예전에 같은 묶음에 "이 범위에서는 원본과 구별되지 않음 위반"으로 섞여 있던 변이는 "이 범위에서 원본과 구별되지 않는 변이"로 따로 셉니다(아무 문장도 그 변이를 기각하지 않았기 때문입니다).
- **비활성 문장**(발견 1). 변이를 하나도 기각하지 못한 불변식과 기한을 새 진단 `statement-inactive`(주의)로 "이 범위에서 비활성"이라고 보고합니다. 종료 코드는 바꾸지 않습니다. 연산자 둘로는 예시의 I1, I3, I4가 비활성이었고(보고서), 연산자를 넓히자 I1만 남았습니다.
- **변이의 탐색**. 다음 상태를 바꾼 변이 가운데 상태 공간을 크게 늘리는 것이 있어(예시의 #6을 Draft로 바꾼 변이는 상태 82,305개), 변이마다 먼저 상태 5,000개까지 탐색합니다. 그 안에서 문제가 드러난 변이는 탐색을 끝내지 않고 기각하고 `(탐색을 일찍 멈춤)`을 붙이며, 비활성 문장의 보고에도 그런 변이가 있으면 한 줄로 적습니다. 드러나지 않았으면 상한(`--max-states`)까지 다시 탐색합니다. 기각은 실제로 드러난 위반에만 기대므로 건전하고, 기각한 문장의 목록만 일부일 수 있습니다. 예시와 세 도메인에서는 끝까지 탐색한 목록과 같았습니다. 탐색이 시나리오를 처음 기록할 때만 만들도록 고치고(`explore.py`), 변이들이 거의 같은 상태를 다시 지나므로 조건·불변식·기한의 참거짓과 걸음의 결과를 변이끼리 나눠 쓰게 했습니다(`Model`의 `memo`. 어휘, 가정과 타이머, 그 칸의 행들이 같을 때만 나눔). 그래도 예시의 `questions`는 약 0.6초에서 약 3초가 되었습니다.
- **조건 뒤집기의 묶음.** 조건이 붙은 행들이 칸을 사슬로 나눠 가지면(A가 E1, E2를, B가 E1을, C가 E2를) 사슬 끝까지 모아 함께 뒤집습니다. PR #27의 독립 검토가 찾은 구멍입니다(처음에는 칸을 직접 함께 쓰는 행만 모아 조건이 어긋난 변이가 생겼습니다).
- **"약화"의 종료 코드**(발견 13). `diff`는 보증의 변화에 "약화"(문장 삭제 `statement-removed`, 요구 증거를 낮춤 `requires-lowered`)가 있으면 새 진술의 자체 검사와 예시가 통과해도 종료 코드 1로 끝나고, 판정 줄이 "보증이 약해졌습니다 (I3)"처럼 약해진 문장을 적습니다. 예전에는 0이었습니다. 감사 쪽의 승인 없는 변경(종료 코드 1)은 C-20 증거가 승인 기록으로 했습니다.
- **구현의 프로세스 분리**(발견 7, 작업 문서 §2의 9). `test`는 구현을 새 스크립트 `goethe_lang/implhost.py`의 별도 프로세스와 임시 폴더에서 시간 제한 600초를 두고 돌리고, 구현이 돌려준 사건과 `observe()`의 값만 JSON으로 받아 진술과 견줍니다. 그래서 검사기의 비교 함수를 바꿔치기하는 구현도, 불러올 때 통과한 것처럼 찍고 끝나는 구현도 판정에 닿지 못합니다. 전수 대조는 2,000건씩, 무작위 실행은 200회씩 묶어 보내고, 검사기가 한 묶음을 견주는 동안 구현은 다음 묶음을 돕니다. 걸음은 모델만으로 미리 정하므로 대조의 차례와 처음 찾는 반례는 예전과 같습니다. 구현이 찍는 글은 예전처럼 머리 앞(불러올 때)과 머리 뒤(돌릴 때)에 찍힙니다. 구현의 import 는 예전처럼 구현 파일의 폴더, `PYTHONPATH`, 사용자 site-packages 에 닿고, `implhost.py`의 폴더(검사기의 모듈)에는 닿지 않습니다. `observe()`의 값은 JSON 으로 옮기되 글이 아닌 열쇠(수 따위)는 타입이 드러나게 바꿔, 이름 대신 수를 쓴 구현이 예전처럼 불일치입니다.
  - 사건을 처리하다 예외를 내거나 프로세스를 끝내는 구현은 그 사건까지의 가장 짧은 시나리오의 불일치(종료 코드 1)입니다(`test-mismatch`의 새 조각 `raised`, `exited`). 예전에는 검사기가 Traceback으로 끝나거나 함께 끝났습니다(종료 코드 3). 프로세스가 끝나면 새 프로세스에서 하나씩 다시 보내 끝나게 한 사건을 찾고, 끝나기 전의 걸음에 불일치가 있으면 그것을 먼저 보고합니다. 하나씩 다시 보내도 끝나지 않으면(전역 변수처럼 앞선 대조에 기대는 구현) 시나리오를 댈 수 없어 새 오류 `impl-unstable`(종료 코드 2)입니다. 끝나기 전의 불일치, 다시 일어나지 않는 끝남은 PR #27의 독립 검토가 찾은 구멍입니다.
  - 불러오다 예외를 내거나 끝나는 구현은 새 진단 `impl-load`(종료 코드 2), 별도 프로세스를 띄우지 못하면 `impl-process`, 시간 제한을 넘기면 `impl-timeout`(둘 다 종료 코드 2)입니다. 예전에 `sys.exit`를 부르던 구현의 `internal-error`(C-21의 시험)는 이제 `impl-load`입니다.
  - 감사가 장부를 다시 만들 때 돌리는 `test`(C-20 증거)도 같은 길로 구현을 돌리므로, 그 결과를 구현이 꾸밀 수 없습니다.
  - 격리는 프로세스까지입니다. 구현은 같은 사용자의 권한으로 돌아 파일과 다른 프로세스에 닿을 수 있습니다(샌드박스 없음). README "지금 되지 않는 것"에 적었습니다.
- **더 긴 무작위 실행**(발견 7). `test`의 `--length` 기본값을 30에서 60으로 올렸습니다(`--walks`는 2,000 그대로). 예시의 대조는 77,109건에서 135,835건, `test` 한 번은 약 1.2초에서 약 1.8초입니다(무작위 실행이 같은 상태를 거듭 지나므로 걸음을 모아 씁니다). 사건 40개를 받은 뒤 환불을 잃는 구현(보고서의 S/gaming/impls)이 이제 실패합니다.
- **`drop`의 해석**(발견 12). 고정된 꼴의 가정과 타이머의 `if broken`에서 `drop`이 있으면 예전처럼 깨진 사건을 버리고 적은 사건만 내보내고, 없으면 깨진 사건도 표대로 처리하면서 적은 사건을 함께 내보냅니다(`model.py`, `syntax.py`). 예전에는 `drop`을 읽지 않고 늘 버렸습니다. `drop`에 뜻이 생겼으므로 동작에 `drop`과 `emit <사건>` 말고 다른 낱말(오타 `dorp` 따위)이 있으면 새 오류 `broken-action`입니다. 저장소의 고정된 꼴의 가정과 타이머는 모두 `drop`을 적고 있어 기존 출력은 바뀌지 않았습니다. `diff`는 `drop`을 지운 변경을 동작의 차이로 보이고, 표대로 처리한 걸음에는 "가정 A1 위반이지만 사건을 버리지 않음"이 붙습니다.
- **진단 레지스트리.** `syntax` 구역에 `broken-action`, `impl` 구역에 `impl-load`, `impl-process`, `impl-timeout`, `impl-unstable`과 `test-mismatch`의 조각 둘, `questions` 구역에 `statement-inactive`를 더했고, §8 표의 행 `inactive`, `impl-run`을 더했습니다. 행 `weakened`의 뜻에 종료 코드 1을 적었습니다. `guide-ai.md` 8절을 `tools/diagnostics_table.py`로 다시 생성했습니다. `impl-process`와 `impl-timeout`은 적합성 사례로 닿지 않아 `tests/test_diagnostics.py`의 `UNREACHABLE`에 넣었고, 시간 제한은 `tests/test_c20_compare.py`가 제한을 2초로 줄여 확인합니다.
- **`--json`.** `questions`의 변이 항목에 `operator`, 일찍 멈춘 기각에 `partial`을 더했고, 결과에 `indistinguishable`과 `inactive`를 더했으며, 원본과 구별되지 않는 변이를 `excluded`에서 `indistinguishable`로 옮겼습니다. `diff`의 결과에 `weakened`를 더했습니다. 꼴이 바뀌었으므로 결과 꼴의 판(`result.py`의 `FORMAT`)을 2에서 3으로 올리고 내력을 적었습니다.
- **바뀐 기대 출력.**
  - `c01-demo-5-questions`, `c03-json-demo-5-questions`, `c06-approval-questions`, `c06-booking-questions`: 새 변이와 질문, 머리의 문구, 비활성 문장
  - `c01-demo-6-diff`, `c03-json-demo-6-diff`: 판정 줄(약화된 I5), JSON의 `weakened`. `c03-json-diff-guarantees`: 종료 코드 0 → 1(약화가 있음)과 `weakened`
  - `c01-demo-3-test`, `c03-json-demo-3-test`, `c06-approval-test`, `c06-booking-test`와 그 증거를 쓰는 감사 사례(`c01-demo-9-audit`, `c06-*-audit`, `c20-evidence-*`): 무작위 실행의 걸음과 대조 건수(`tested N cases`)만
  - `c03-json-questions-truncated`: 변이의 수
  - JSON 사례 모두: `format` 2 → 3
  - `prototype/demo_output.txt`: 3절의 대조 건수, 5절의 질문, 6절의 판정 줄, 9절의 대조 건수
  - 기존 시험의 기대값: `tests/test_c06_domains.py`(변이와 질문의 수), `tests/test_c21_contract.py`(변이 수 34, `sys.exit`를 부르는 구현은 `impl-load`), `tests/test_c20_evidence.py`(결과 판이 2 이상)
- **시험.** 반드시 실패해야 하는 입력(`tests/fixtures/c20_compare_*.goethe` 넷, `tests/fixtures/c20_impl_*.py` 다섯)과 `tests/test_c20_compare.py`의 시험 16개, 적합성 사례 `c20-compare-*` 13개를 먼저 커밋했습니다. 그때 이 변경 전의 검사기에서 시험 16개 가운데 15개(나머지 하나는 구현이 찍는 글의 자리를 보는 회귀 시험)와 사례 13개가 모두 실패했고, 고친 뒤 모두 통과합니다. PR #27의 독립 검토가 찾은 구멍 다섯(위)의 시험도 먼저 커밋했고(그때 다섯 모두 실패), 그 가운데 하나의 적합성 사례 `c20-compare-json-test-unstable`과 고정 자료 `c20_impl_unstable.py`를 더했습니다. 적합성 사례는 모두 128개입니다.
- **시험의 시간.** 변이가 늘어 `questions`가 느려져 CI 의 시간 제한(10분)에 걸렸습니다. 시험의 뜻은 그대로 두고, 같은 `questions` 출력을 적합성 사례가 이미 고정하는 곳(`tests/test_c21_contract.py`의 진행 알림, `tests/test_c06_domains.py`의 회의실 예약과 엔티티 이름을 바꾼 주문 접수의 기준, `tests/test_c20_compare.py`)에서는 다시 돌리지 않고 그 기대 출력을 읽게 했습니다. 시연 9절 감사의 두 사례(`c01-demo-9-audit`, `c03-json-demo-9-audit`)의 setup 에서는 장부를 쓰지 않는 `questions`를 뺐습니다(기대 출력은 그대로). `c20-compare-test-late-loss`는 `--walks 100`입니다. 보고서의 비교 실험을 다시 만든 `tests/c20_compare_experiments.py`(시험이 아니라 기록)를 더했습니다.
- **문서.** `guide-ai.md` 4절의 `if broken` 규칙, 7절의 구현 계약(별도 프로세스, 임시 폴더, 시간 제한, JSON으로 옮길 수 있는 값, 예외와 끝남), 8절의 생성 표, 10절의 다른 언어의 구현을 고쳤습니다. README의 시연 시간(약 10초), "빠른 시작"의 대조 건수와 질문, "명령" 표의 `test`·`questions`·`diff`, `--json` 문단의 결과 판, "모듈 구성"의 `impl.py`·`implhost.py`·`questions.py`, "지금 되지 않는 것"의 구현의 격리와 질문의 수를 고쳤습니다. 패키지 첫머리(`goethe_lang/__init__.py`)의 모듈 목록과 `tests/README.md`의 비교 단위 절도 맞췄습니다.
- goethe-playground의 `site/`를 다시 찍었습니다(작업 문서 §5.3). 빌드는 멈추지 않았습니다. 그 밖에는 소유자가 PR #27 에서 허락한 대로 빌드의 시험 `press/test_press.py`의 시험 하나(`test_progress_reports_each_mutant`)만 고쳤습니다(아래 goethe-playground 절). playground의 다른 파일은 고치지 않았습니다.

**이전 평가의 실험.** 보고서의 실험 사본은 저장소에 없어서 보고서의 서술대로 `tests/c20_compare_experiments.py`에 다시 만들고, 이 변경 전(`main`의 `ecb7e68`)과 이 변경에서 함께 돌렸습니다(`cd goethe-lang && python3 -m tests.c20_compare_experiments [prototype 폴더]`). 결함 76개의 목록(S/defects)은 보고서에 없어서 "12개 중 6개" 같은 비율은 다시 재지 못했고, 보고서가 이름을 든 결함(G2, G6)과 c1만 다시 만들었습니다.

| 발견 | 실험 | 이 변경 전 | 이 변경 | 상태 |
| --- | --- | --- | --- | --- |
| 1 | 출고된 예시의 비활성 문장 | 보고 없음(연산자 둘로는 I1, I3, I4가 비활성) | I1 하나를 `주의`로 보고 | 닫힘 |
| 1 | 같은 오해로 고친 표와 불변식(c1: 11행을 12행의 `ignored`에 접고 I5, E2를 지움) | 질문 2개, 결함에 닿는 질문 0개 | 질문 8개, 결함에 닿는 질문 0개 | 열림. `ignored` 칸을 바꾸는 연산자가 없음. 같은 저자의 불변식이 질문을 지우는 규칙은 P-10 |
| 6 | 결제 완료 주문을 늦은 타이머가 취소하고 환불하는 틀린 행(G6) | 질문 2개, 틀린 행에 닿는 질문 0개 | 질문 9개, 그 칸을 `ignored`로 바꾼 질문 1개 | 닫힘 |
| 6 | 결제 거절을 `ignored`로 바꾼 결함(G2) | 질문 2개, 결함에 닿는 질문 0개 | 질문 7개, 결함에 닿는 질문 0개 | 열림. 위와 같은 이유 |
| 7 | 검사기의 비교 함수를 바꿔치기하는 버그 구현(조사 노트 06) | `test` 통과 | 실패(늦은 승인의 반례) | 닫힘 |
| 7 | 감사가 다시 돌리는 `test`를 꾸미는 구현(PR #20의 남은 질문 4) | `audit` 통과, `tested` 충족 | `audit` 실패, `tested` 무효 | 닫힘 |
| 7 | 불러올 때 통과한 것처럼 찍고 끝나는 구현 | `test` 종료 코드 0 | 종료 코드 2(`impl-load`) | 닫힘 |
| 7 | 사건 40개 뒤 환불을 잃는 구현(S/gaming/impls) | `test` 통과 | 실패 | 닫힘 |
| 7 | 예외를 내는 구현, 프로세스를 끝내는 구현 | Traceback(종료 코드 1), 검사기도 끝남(종료 코드 3) | 가장 짧은 반례의 불일치(종료 코드 1) | 닫힘 |
| 7 | 전역 카운터로 사건 3만 개째에 프로세스를 끝내는 구현(독립 검토) | 검사기도 끝남(종료 코드 3) | 종료 코드 2(`impl-unstable`), 증거 없음 | 닫힘 |
| 12 | `drop`이 없는 A1과 사건을 버리는 구현 | `test` 통과 | 실패 | 닫힘 |
| 12 | `drop`을 지운 변경의 `diff` | 동작의 차이 없음 | 동작의 차이 넷 | 닫힘 |
| 12 | `if broken: dorp, emit Alert` | `check` 통과 | 오류(`broken-action`) | 닫힘 |
| 13 | I3을 지운 변경, I5의 `requires`에서 `tested`를 뺀 변경 | `diff` 종료 코드 0 | 종료 코드 1 | 닫힘 |
| 13 | A1의 `monitored`를 `assumed`로 바꾼 변경(S/gaming/w1) | 종료 코드 0, "약화"와 "강화" | 종료 코드 1, "약화"와 "강화" | 일부 닫힘. `assumed`를 더한 것을 "강화"로 부르는 표시는 그대로 |
| 13 | 불변식 둘을 항진식으로, 하나를 약화(조사 노트 06) | 종료 코드 0, "변경" 셋 | 그대로 | 열림. 변경 종류의 분류는 설계(보류) |

**고치지 않고 남긴 것.**

- `ignored`나 `impossible`로 적은 칸을 바꾸는 연산자: 바꿀 결과(다음 상태와 내보낼 사건)를 지어내야 해서 더하지 않았습니다. 그래서 c1과 G2처럼 칸을 `ignored`로 잘못 쓴 결함은 여전히 질문에 오르지 않습니다.
- 질문의 수: 예시의 질문이 8개로 늘었고, 보고서의 질문 예산(한 번에 5~8개)과 우선순위는 설계 수준(P-10)이라 다루지 않았습니다. 범위가 작아 구별하지 못한 변이의 별도 집계는 위의 "원본과 구별되지 않는 변이"로 했고, 칸마다의 시나리오는 하지 않았습니다.
- `drop`이 없는 가정을 근거로 든 `impossible`: 깨진 사건이 버려지지 않으므로 `impossible since A1`인 칸(예시의 4행과 10행)에 닿을 수 있습니다. `diff`는 이것을 "일어날 수 없다고 진술한 칸"으로 보이지만 `check`는 보고하지 않습니다(남은 질문).
- 위임·관할 밖 절의 문구, `test`가 늘 찍는 "위임 D1" 줄, 가정이 입력 앞에서 걸러내는 층: 발견 12의 다른 잔구멍이지만 언어의 정의(P-02)에 걸려 다루지 않았습니다.
- 샌드박스: 구현은 검사기와 같은 사용자의 권한으로 돕니다. 같은 사용자의 프로세스를 끝내거나 그 출력에 쓰는 것(`/proc` 따위)은 막지 않습니다. 감사는 이 경우 결과를 읽지 못하거나 종료 코드가 맞지 않아 무효로 봅니다.

### 없음(CI 여유 확보): CI 의 단위 시험을 조각 넷으로 나눠 10분 제한에서 여유를 둠 (PR #28)

CI 의 작업 시간 제한에 닿던 단위 시험 단계를 나눈 변경입니다. 평가 주기 밖의 수리이고, 검사기, 예시, 시험 코드, 기대 출력은 바꾸지 않았습니다. 소유자가 고른 방법(단계 나누기)을 따랐고, 제한을 늘리거나 시험을 줄이거나 건너뛰지 않았습니다.

- **문제.** `ci.yml`의 `goethe-lang` 작업에서 `python3 -m unittest discover -s tests -t .` 단계가 Python 3.9 에서 7분 54초(PR #27 의 헤드)에서 8분 27초 넘게(PR #26 병합 뒤 `main`) 걸려, 작업 전체가 10분 제한에 닿았습니다. PR #20, #26, #27 의 실행이 시험 실패 없이 시간 제한으로 취소되었습니다.
- **나눔.** 이 단계를 `goethe-lang` 작업에서 빼고, 새 작업 `goethe-lang-unit`이 판(3.9, 3.13, 3.14)과 조각(`c21-bad-inputs`, `c21-cases`, `no-bypass`, `rest`)의 행렬로 돌립니다. 조각의 규칙은 `.github/scripts/unit_shards.py`의 `SHARDS`에 있고, 마지막 조각 `rest`가 앞의 조각에 들지 않은 시험을 모두 맡으므로 새 시험 파일은 규칙에 적지 않아도 돕니다. 나눈 기준은 잰 시간입니다. 적합성 사례나 97종 입력을 프로세스로 돌리는 오래 걸리는 시험 셋(`test_bad_inputs_97`, `test_conformance_cases`, `NoBypassRunTest`)이 조각 하나씩을 맡고, 나머지가 한 조각입니다. 잰 값과 방법은 `tests/README.md`의 "CI 에서 단위 시험을 나눠 돌림"에 있습니다. PR #27 이 병합된 `main`(단위 시험 135개)에서 CI 의 가장 긴 작업은 두 실행에서 4분 7초(3.9 의 `c21-bad-inputs`, 시험 단계 229초)와 3분 31초(3.9 의 `no-bypass`)였습니다. `test_bad_inputs_97` 하나가 한 조각의 바닥입니다.
- **빠짐과 겹침의 검사.** 조각마다 돌린 시험의 id 와 그 판의 `discover`가 찾은 시험 전체의 id 를 산출물로 남기고, 새 작업 `goethe-lang-unit-coverage`가 판마다 합쳐 그 판의 발견과 같은지, 어느 시험도 더 돌지 않았는지, 행렬의 조각과 판이 모두 돌았는지 봅니다. `setUpClass`나 `setUpModule`이 실패하거나 건너뛰어 시작되지 않은 시험도 돈 것으로 세고, 같은 id 가 두 번 발견되면 두 번까지 셉니다. 규칙의 접두사가 어느 시험에도 맞지 않거나 한 시험이 두 조각에 맞으면 조각 작업이 실패합니다. 일부러 id 하나를 빼거나, 겹치게 하거나, 조각이나 판 하나를 빼거나, 새 시험 파일을 더하거나, 낡은 접두사를 두면 검사가 실패하는 것을 확인했습니다. 거꾸로, 클래스나 모듈을 `setUpClass`·`setUpModule`에서 건너뛰거나, 다른 모듈에서 가져온 시험 클래스가 두 번 발견되거나, 한 판에서만 있는 시험이 있을 때 나누지 않은 `discover`처럼 통과하는 것도 확인했습니다(Python 3.9, 3.14).
- 조각마다 클래스별, 시험별 걸린 시간을 작업 요약에 남깁니다. 다음에 다시 나눌 때의 기준입니다.
- 기존 작업 `goethe-lang (Python 3.9/3.13/3.14)`의 이름과 나머지 단계(회귀 테스트, 시연 재현, 적합성 묶음, 문서 출력 검사, §8 표의 일치, VERSION 과 CHANGELOG 의 일치)는 그대로입니다.

### 없음(CI 축소): GitHub Actions 에 PR 규칙 검사와 주 1회 selftest 만 남기고 나머지 검사를 로컬 scripts/check.sh 로 옮김 (PR #30)

GitHub Actions 의 검사를 소유자가 정한 둘만 남기고 줄이고, 나머지를 작업자의 로컬에서 한 번에 돌리는 스크립트로 옮긴 변경입니다. 평가 주기 밖의 변경이며 소유자가 2026-11-23에 정했습니다. 이번 달 Actions 사용량이 무료 2,000분 가운데 1,857분이었고 거의 모두 11/22~23 이틀에 썼습니다. 검사 워크플로가 PR 푸시와 `main` 병합마다 4~10분씩 돌았고, `main` 병합 때는 10분 제한에 걸려 취소되기도 했습니다(실행 115, 119). 남길 것 둘은 소유자가 정했고, 스크립트의 꼴과 빠른 검사·전체 검사의 경계, 다시 켤 조건의 목록은 Claude의 제안입니다. 검사기, 예시, 시험 코드, 기대 출력은 바꾸지 않았습니다.

- **Actions 에 남긴 것.** (1) `changes.yml`의 PR 규칙 검사(`tools/changes.py pr-check`와 스크립트의 시험, 조각의 꼴, `pending`)는 그대로 `pull_request`(opened, synchronize, reopened, edited)에서 저절로 돕니다. PR 본문을 읽고 본문을 고칠 때마다 다시 돌아야 해서 로컬로 대신할 수 없고, 코드를 쓴 세션이 아닌 쪽이 규칙을 확인하는 유일한 장치입니다. `main` 푸시의 트리거는 껐고, 같은 PR의 앞 실행을 취소하는 `concurrency`를 두었습니다. (2) `ci.yml`의 브라우저 selftest 는 주 1회 `schedule`(chromium, firefox, webkit)과 `workflow_dispatch`로만 돕니다. 커밋 없이 바뀌는 Pyodide, CDN, 브라우저를 잡는 것이 이것뿐이고(goethe-playground 설계 8.4절), 클라우드의 Claude Code 세션은 `cdn.jsdelivr.net`이 막혀 돌리지 못합니다.
- **약화.** 로컬로 옮긴 검사(회귀 테스트, 시연 재현, 적합성 묶음, 문서 출력 검사, §8 표의 일치, 단위 시험의 조각과 빠짐 검사, `VERSION`과 `CHANGELOG.md`의 일치, 그리고 Python 3.9·3.13·3.14 의 행렬)가 PR에서 저절로 돌지 않습니다. 옛 CI 는 PR을 `main`에 합친 결과를 봤고, `main`에 병합한 뒤에도 다시 돌았습니다. 이제 PR을 올리기 전에 작업자가 `scripts/check.sh --full`을 돌리고 결과 요약을 PR 본문의 확인 칸에 붙입니다. Claude Code 세션도 따릅니다. 요약을 붙이지 않거나 다른 커밋의 요약을 붙이거나 판이 빠진 채 돌려도 기계가 막지 않습니다. 다시 켤 조건은 최상위 `CONVENTIONS.md`의 "검사"에 있습니다(협업자가 생길 때, 저장소를 공개할 때, Actions 의 분이 넉넉해질 때, 통과라고 보고된 PR이 깨진 채 들어온 것이 발견될 때, 브랜치 보호를 걸 때).
- **로컬 검사.** 최상위 `scripts/check.sh`(표준 셸)가 `scripts/check.py`(Python 3.9 표준 라이브러리)를 부릅니다. 빠른 검사(기본)는 단위 시험을 뺀 goethe-lang 의 검사와 두 모듈의 일치 검사, 변경 조각의 검사를 돌리고, 전체 검사(`--full`)는 단위 시험, playground 빌드의 시험, selftest 와 판 행렬을 더합니다. 처음에 작업 트리를 한 번 떠 두고 검사마다 그 사본을 따로 만들어 동시에 돌립니다(검사기가 진술 옆에 쓰는 `.goethe-evidence.json`이 서로 섞이지 않게). 실패가 있으면 1, 명령줄이나 환경의 문제는 2 로 끝납니다. 요약의 첫 줄에 인자와 커밋, 커밋하지 않은 변경이 있었는지가 찍히고, HEAD 가 `origin/main`을 포함하지 않으면 "주의"가 찍힙니다. `--strict`는 건너뜀, 커밋하지 않은 변경, `origin/main`을 포함하지 않는 HEAD 를 실패로 셉니다. `--changed`는 바뀐 모듈의 검사만 돌립니다. 시험은 `scripts/test_check.py`에 있습니다.
- **단위 시험의 조각.** PR #28 이 CI 의 행렬로 나눈 조각 넷(`c21-bad-inputs`, `c21-cases`, `no-bypass`, `rest`)과 빠짐·겹침의 검사(`.github/scripts/unit_shards.py`)를 `scripts/unit_shards.py`로 옮겨, 로컬에서 조각을 프로세스 여럿으로 동시에 돌리는 데 씁니다. 판마다 조각들이 돌린 시험을 합쳐 그 판의 `discover`가 찾는 시험과 같고 어느 시험도 두 번 돌지 않았는지 봅니다. `ci.yml`의 `goethe-lang-unit` 행렬과 `goethe-lang-unit-coverage` 작업은 걷어 냈습니다. 행렬은 작업 하나마다 준비 시간이 들어 과금 분을 오히려 늘립니다. 시험 코드는 그대로이고, 손으로 돌리는 `python3 -m unittest discover -s tests -t .`도 그대로입니다. 쓰는 법과 잰 시간은 `tests/README.md`의 "단위 시험을 조각으로 나눠 돌림"에 있습니다.
- **워크플로.** `ci.yml`의 `check` 작업이 옛 goethe-lang 과 press 작업을 대신해 같은 `scripts/check.sh --full`을 판마다 돌리고, 손으로 시작할 때와 `bundle.yml`이 묶음 브랜치에서 부를 때만 돕니다. `ci.yml`의 `pull_request`와 `push` 트리거는 껐습니다. 두 워크플로에 `concurrency`(앞 실행 취소)와 짧은 `timeout-minutes`를 두었습니다. `bundle.yml`은 그대로이고, 끝에서 부르는 `ci.yml`과 `changes.yml`이 바뀐 모양에서도 입력 없이 기본값으로 돕니다. CI 에서만 하던 일 가운데 저장소에 쓰는 것은 버전 묶음뿐이고, 묶음은 이미 Claude Code 세션이 `tools/changes.py bundle`을 로컬에서 돌려 여는 것이 기본 경로입니다. 배포는 Vercel 의 GitHub 연동이 `main`을 그대로 내보내므로 Actions 와 상관없습니다.
- **훅.** 선택형 git 훅 `.githooks/pre-push`가 빠른 검사를 PR 규칙만 빼고 돌립니다. `git config core.hooksPath .githooks`로 켭니다(최상위 `README.md`).
- **변경 조각의 스크립트.** `tools/changes.py bundle`이 쓰는 묶음 PR 본문이 "CI 의 `pr-check`" 대신 PR 규칙 검사(`changes.yml`과 `scripts/check.sh`)를 말하게 하고, 요약을 붙일 "확인" 절을 더했습니다.
- **규칙 문서.** 최상위 `CONVENTIONS.md`에 "검사" 절을 더하고, "PR마다 Actions 가 확인한다"는 문장을 위 규칙으로 바꿨습니다. `CLAUDE.md`, `.github/pull_request_template.md`의 확인 칸, `changes/README.md`, 최상위와 이 모듈의 `README.md`, `tools/diagnostics_table.py`의 머리글도 맞췄습니다. 최상위 `README.md`가 적던 적합성 사례의 수(21개)를 지금의 수(128개)로 고쳤습니다.

### 묶음 전체

작업 문서의 상태 표: C-24 `완료`, C-21 `완료`, PG-03 `완료`, PG-04 `완료`.

**약화.** 보증이 약해지는 변경입니다.

- C-24: 묶음 사이에 병합된 작업은 main의 VERSION, CHANGELOG.md, 작업 문서의 상태 칸에 아직 드러나지 않습니다. 기준선은 태그나, 커밋과 그 커밋의 changes/로 적습니다
- 없음(CI 축소): PR마다 깨끗한 러너에서 돌던 검사(회귀 테스트, 시연, 적합성 묶음, 단위 시험, press, 판 행렬)와 main 병합 뒤의 재검사를 껐습니다. 이제 작업자가 로컬에서 scripts/check.sh --full 을 돌리고 요약을 PR 본문에 붙이는 자기 보고에 기대며, 판이 빠지거나 요약이 낡아도 기계가 막지 않습니다. PR마다 막던 Chromium selftest 는 주 1회 예약으로 줄었습니다

## 0.1.13 (2026-11-22)

2026-11-23부터 바뀌는 작업 계층을 작업 문서와 규칙 문서에 반영한 변경입니다. 소유자의 지시입니다. 평가 주기 밖의 문서 변경이며, 검사기, 예시, 테스트는 바꾸지 않았습니다. 0.2.0 선별 표에서는 소유자의 결정에 따라 발견 10의 맡을 작업만 고쳤고, 결정과 상태는 바꾸지 않았습니다.

- **계층.** claude.ai 프로젝트의 세션(프로젝트 세션)은 진행 관리, Claude Code 세션의 모니터링, 작업 분배를 맡고 저장소는 읽기만 합니다. 저장소를 바꾸는 일(코드, 문서, 커밋, PR)은 모두 Claude Code 세션이 맡습니다. 프로젝트 세션의 작업이 저장소를 고치는 단계를 적고 있으면, 프로젝트 세션이 넣을 내용을 정해 Claude Code 세션에 넘기고 Claude Code 세션이 받은 그대로 넣습니다(`docs/work/project-session.md` 2.1절, `docs/work/claude-code.md` §2의 12).
- **병합.** PR 병합은 소유자의 승인 뒤에만 합니다. 승인은 PR마다 받고, 프로젝트 세션의 검토나 CI 통과는 승인이 아닙니다(`claude-code.md` §0.3의 7, `project-session.md` 2.1절, `CONVENTIONS.md`, 최상위 `CLAUDE.md`).
- **옮긴 작업.** 끝나지 않았고 저장소를 바꾸며 소유자 결정이 없는 P-12(안내서 갱신)를 `claude-code.md`의 C-22로 옮겼습니다. 소유자의 지시로 P-01(결정 기록 갱신과 ADR-lite 전환)도 C-23으로 옮겼습니다. `decisions.md`를 고치는 일이 본체이고, 할 일 5의 소유자 결정과 할 일 6의 주간 시간 예산은 그대로 소유자가 정합니다. 두 작업의 할 일과 완료 조건은 그대로 옮겼습니다. 옮긴 뒤 C-23에 결정 27을 더한 것만 다릅니다(아래). `project-session.md`의 상태 표에는 둘을 `옮김(C-22)`, `옮김(C-23)`으로 남겼고, P-02~P-04의 선행을 C-23으로 바꿨습니다. 0.2.0 선별 표가 발견 10에 P-01을 적었던 결정 #9의 번복 여부는 소유자가 C-23에서 떼어 내 프로젝트 세션의 소유자 결정 P-21로 두었고, 선별 표 10행의 맡을 작업을 P-21로 고쳤습니다. 결정과 상태는 바꾸지 않았습니다. 그 밖에 결정이나 검토가 섞여 판단이 갈리는 P 작업은 옮기지 않았습니다.
- **결정 27.** 소유자가 이 작업 계층을 결정 27로 남기기로 했습니다. 결정 18~26과 같이 C-23(옛 P-01)의 할 일 4 목록에 더했고, C-23의 완료 조건을 "18~27번이 있다"로 고쳤습니다. `decisions.md`에는 C-23이 18~27을 함께 넣습니다.
- **머리말의 사실.** 소유자의 요청으로 `claude-code.md` 머리말의 "지금 시작할 작업"을 끝난 물결 2(C-03, C-06)에서 물결 3으로 고쳤고, §5.2 물결 표의 물결 2 행을 "끝났다"로 맞췄습니다.
- **역할 표현.** `claude-code.md`의 C-21 할 일 6과 PG-05~PG-10 절이 프로젝트 세션이 이 저장소에 적는다고 하던 것을, 프로젝트 세션이 정해 넘기고 Claude Code 세션이 넣는다로 고쳤습니다.
- **고친 문서.** `docs/work/claude-code.md`(문서 버전 10), `docs/work/project-session.md`(문서 버전 7), `docs/decisions.md`의 문서 지도에서 두 작업 문서의 설명, 최상위 `CONVENTIONS.md`의 병합과 프로젝트 절, 최상위 `CLAUDE.md`.

보증의 약화는 없습니다.

## 0.1.12 (2026-11-22)

엔티티와 식 문법을 일반화한 변경입니다(`docs/work/claude-code.md`의 C-06). 작업 문서의 작업이며, 평가 보고서 v0.1.0의 발견을 반영한 것이 아니어서 0.2.0 선별 표의 상태는 바꾸지 않았습니다. `place_order`의 기대 출력과 시연 출력은 그대로입니다. 0.1.11(C-03) 위로 다시 쌓았습니다. 다시 쌓으면서 새 진단을 레지스트리에 올렸고, 기존 적합성 사례(C-01, C-03)의 기대 출력은 하나도 바꾸지 않았습니다.

- **생애 주기의 대상.** `lifecycle <엔티티>.<필드>` 머리줄에서 읽습니다. 그 필드가 어휘의 `one of`가 아니면 오류입니다. 머리줄이 대상을 적지 않으면 어휘에서 처음 나오는 `one of` 필드를 씁니다(예전에는 늘 `Order.state`).
- **모음과 경로.** `orders`, `stocks`, `stock of`, `lines of`의 하드코딩을 없앴습니다. 어휘의 엔티티마다 모음 `<소문자 이름>s`(상태로 고르는 것은 대상 엔티티만), 찾기 `<소문자 이름> of <경로>`, 목록 `<목록 필드> of <모음>`을 씁니다. 필드의 값은 어휘의 타입(수, 다른 엔티티, 이름, 목록, `one of`)으로 정하고, 모든 인스턴스에 `id`가 있습니다.
- **범위 파일.** 엔티티마다 `<엔티티> <이름>: <필드> <값>, <이름> x <수>`로 적습니다. `commerce.goethe`와 `small.world`는 한 글자도 바꾸지 않고 읽힙니다.
- **사건의 효과.** `effect: <대상> <수 필드> increases|decreases by <식>`입니다. 효과가 바꾸는 필드가 탐색의 상태에 들어가고, 음수가 되면 전처럼 "잘 정의되지 않음"입니다.
- **예전의 꼴.** 어휘가 `Stock`이나 `OrderLine`을 선언하지 않으면 예전의 고정된 꼴로 두고, 대상 엔티티에 목록 필드가 없으면 `lines : list of OrderLine`을 둡니다. goethe-playground의 틀 견본(좌석 예약 등)이 이것에 기대고 있습니다.
- **구현의 접점과 로그.** `test`가 구현에 넘기는 `world`에 `"entities"`(범위 파일에 적힌 값)를 더했고, `observe()`는 `"<엔티티>.<필드>"` 열쇠로 돌려줄 수 있습니다. 예전 꼴(`"stocks"`, `"orders"`, `order_state`, `reserved`)도 받습니다. `monitor`는 로그의 인스턴스 열쇠로 대상 엔티티의 소문자 이름(`"document"` 등)을 읽고, 없으면 `"order"`를 읽습니다.
- **시험 자료.** `tests/fixtures/`에 문서 승인(`approval`), 회의실 예약(`booking`), 엔티티 이름을 바꾼 주문 접수(`ticket`)를 넣었습니다. 원형은 `goethe-playground/research/generalized-examples/`입니다. 시험(`tests/test_c06_domains.py`의 25개)을 먼저 커밋했고 그때 24개가 실패했습니다. PR #17의 독립 검토가 작은 변형으로 찾은 구멍 여섯(제약이 붙은 타입, 목록 필드와 겹치는 복수형, 항목 필드의 순서, 대상이 아닌 엔티티의 목록, 참조 필드를 거친 효과, 예전 꼴 구현이 빼먹은 필드)을 고치고 시험 7개를 더했습니다(고치기 전에는 7개 모두 실패). 적합성 사례 `c06-*` 12개를 더했고, `c06-ticket-check`의 기대 출력은 `c01-demo-1-check`와 같습니다. 회의실 예약의 `check`는 상태 4352개, 문서 승인은 64개로 통과합니다.
- **진단 레지스트리.** `syntax` 구역에 `world-field`, `unknown-subject`, `no-lifecycle-field`, `unknown-list-entity`, `effect-target`을, `model` 구역에 `unknown-instance`, `bad-collection`, `per-line-list`를 더했습니다. 기존 항목 `negative`와 `test-mismatch`에는 일반형 조각(`field`, `fields`)을 하나씩 더했습니다. 코드마다 JSON 적합성 사례 `c06-json-*`(8개)가 있고, `guide-ai.md` 8절의 표를 `tools/diagnostics_table.py`로 다시 생성했습니다. 형식이 틀린 `stock`·`order` 줄은 C-03이 Traceback으로 남겨 둔 자리였는데, 이제 `world-syntax`나 `world-field` 오류입니다.
- **문서.** `docs/guide-ai.md` 5절의 문법과 필드 표, 7절의 구현 접점, 10절의 "도메인"을 고쳤습니다. README "지금 되지 않는 것"의 식 문법 항목을 고쳤습니다.
- goethe-playground의 `site/`를 다시 찍었습니다(작업 문서 §5.3). 틀 견본의 출력은 엔진 해시 말고는 그대로입니다. "쓸 수 없는 것" 셋과 공통 함정 하나의 결과 줄이 바뀌었고, 그중 셋은 Traceback이 `오류:` 한 줄로 바뀐 것입니다.
- playground의 자체 검사 `static/selftest.js`가 Traceback으로 죽기를 기대하던 입력 둘이 이제 오류 한 줄이 되어, 아직 죽는 입력 둘로 바꿨습니다(goethe-playground 0.1.6). C 작업이 playground의 원본을 고친 것은 소유자가 PR #17에서 허락했습니다.
- 작업 문서 §3에서 C-06을 `완료`로 바꿨습니다.

달라지는 동작은 다음과 같습니다. 모두 어휘나 범위 파일이 틀린 입력에서만 일어나며, 소유자가 병합 전에 받아들일지 정합니다.

- `lifecycle` 머리줄의 엔티티나 필드가 어휘에 없으면 종료 코드 2의 오류입니다(예전에는 머리줄을 읽지 않았습니다).
- 범위 파일에서 어휘에 없는 엔티티, 어휘에 없는 필드, 수 필드의 수가 아닌 값, 없는 인스턴스를 가리키는 필드, 값이 없는 필드, `<이름> x <수>`가 아닌 항목은 오류입니다. 예전에는 Traceback으로 죽거나(`stock A: onhand 3`), 조용히 빼고 읽었습니다(`order o1: A x 2, B x 1 total 30000`의 뒤쪽, `A x two`).
- `<엔티티> of`가 범위에 없는 이름을 찾으면 Traceback 대신 오류입니다.
- 어휘의 엔티티 선언을 읽습니다. 예전 검사기는 선언을 읽지 않고 주문 접수의 꼴을 고정해 두었으므로, `commerce.goethe`에서 `Stock`의 `on_hand`나 `OrderLine`의 머리줄처럼 쓰이는 선언을 지워도 통과했습니다. 이제는 오류입니다(어휘 파일의 줄을 하나씩 지운 24가지 가운데 7가지).

보증의 약화는 없습니다.

## 0.1.11 (2026-11-22)

검사기가 아는 것을 출력으로 내보낸 변경입니다(`docs/work/claude-code.md`의 C-03). 평가 보고서 v0.1.0의 발견 13 가운데 P-18이 C-03에 붙인 입력 견고성을 함께 고쳤습니다(아래 "발견 13"). 0.2.0 선별 표의 13행에는 이 PR이 고친 부분만 적었습니다.

- **진단 레지스트리** `prototype/goethe_lang/registry.py`: 검사기가 내는 모든 진단을 한곳에 등록했습니다. 코드 82개(그중 `bad-node`는 입력으로 닿지 않습니다)마다 심각도, 사람용 출력의 라벨, 존댓말 문안 틀(영어 틀은 비워 두었습니다)이 있고, `guide-ai.md` §8 표의 행에 묶여 뜻, 할 일(허용되는 수리), 금지되는 수리, 사람에게 물어야 하는지를 갖습니다. 모듈마다 구역을 나눴습니다. 진단을 더하는 작업은 자기 구역에만 더합니다. 코드 이름은 소유자가 PR에서 확정합니다.
- **결과와 출력의 분리**: 명령마다 `run_X`가 결과를 만들고 `print_X`가 그것을 찍습니다. 결과는 JSON으로 옮길 수 있는 값만 담습니다(`prototype/goethe_lang/result.py`). 브라우저가 같은 인터프리터에서 부르는 `run`, `render`, 진행 알림은 C-21이 이 위에 얹습니다.
- **`--json`**: 모든 명령에 더했습니다. 진단 목록, 요약, 종료 코드를 찍고, 진단마다 코드, 자리(파일, 구실, 줄, 절, 행, 문장), 시나리오, 허용 수리, 금지 수리, 사람에게 물어야 하는지가 붙습니다. 종료 코드는 사람용 출력과 같습니다.
- **해석 오류를 모두 보고**(할 일 5, 따로 커밋): 어휘, 기능, 범위 파일의 해석 오류를 첫 하나에서 멈추지 않고 모두 `오류:` 줄로 냅니다. 한 실수가 뒤따르는 줄을 줄줄이 오류로 만들지 않게 했습니다. 기존 적합성 사례의 기대 출력은 바뀌지 않았습니다(오류가 하나뿐인 입력은 출력이 같습니다). `test`가 첫 불일치에서 멈추는 것은 그대로 두었습니다. 가장 짧은 반례 하나를 보이는 것이 그 명령의 뜻이기 때문입니다.
- **문서 생성**: `tools/diagnostics_table.py`가 `guide-ai.md` §8의 결과 표와 금지 목록을 레지스트리에서 생성합니다. CI가 `--check`로 동기를 봅니다. 앞의 열한 행과 금지 여섯 줄의 글은 그대로이고, 표에 코드 열과 새 코드의 행을, 금지 목록에 아이디와 2절의 규칙 하나(`edit-human-files`)를 더했습니다.
- **사람용 출력**: 그대로입니다. 적합성 사례 21개와 시연 출력이 바뀌지 않았고, 잘못된 입력 97종 가운데 Traceback으로 죽지 않던 입력의 출력도 글자까지 같습니다(argparse의 usage에 `--json`이 더해진 것 하나만 다릅니다). 달라진 것은 아래 "발견 13"의 입력뿐입니다.
- **달라진 동작**: Traceback으로 죽는 입력은 죽기 전에 찍던 부분 출력이 사라졌습니다. 계산을 끝낸 뒤 찍기 때문입니다(goethe-playground 설계 5.1절의 "달라지는 동작"). 그래서 playground의 `site/engine/frames.json`에서 "엔티티 이름 바꾸기" 견본의 출력 세 줄이 빠졌습니다.
- **독립 검토**: 이 변경과 따로 돈 검토(0.1.10과 견준 97종과 무작위 변형 400개)가 찾은 어긋남을 고쳤습니다. 예시의 주문과 범위의 재고를 모든 명령에서 검사하던 것, 장부를 미리 읽던 것, 0.1.10이 받던 로그 줄(`dir`의 다른 값, 기한이 없을 때의 수가 아닌 `t`, 송신 사건의 없는 주문)과 `world` 줄(낱말이 셋 이상)을 거부하던 것, 탐색이 상한에 걸렸을 때 예시의 평가 오류가 Traceback이 되던 것, 구현이 스스로 찍는 글의 자리, `diff`의 같은 경고 두 번, 이름 없는 `entity`가 뒤의 식을 줄줄이 실패시키던 것, JSON의 `NaN`입니다. 고친 뒤 검토의 재현(입력 열두 가지, 실행 열일곱 번)이 모두 0.1.10과 같은 출력과 종료 코드를 냅니다(의도한 `주의:` 줄과 Traceback을 대신한 오류 줄을 빼고).
- **테스트**: 적합성 사례 50개를 더했습니다(모두 71개). `c03-json-*` 48개는 데모 아홉 명령과 c01 부정 예시의 JSON 판, 그리고 코드마다 그 코드를 내는 입력입니다. `c03-many-errors`와 `c03-lint`는 사람용 출력입니다. `tests/test_diagnostics.py`가 코드마다 JSON 사례가 있는지, 레지스트리를 거치지 않고 메시지를 내는 길이 없는지(정적으로, 그리고 모든 사례를 두 꼴로 돌려서), §8이 레지스트리와 같은지 봅니다.
- **goethe-playground**: 검사기와 `guide-ai.md`가 바뀌어 `python3 goethe-playground/press/build.py`로 `site/`를 다시 찍었습니다(작업 문서 §5.3). playground의 다른 파일은 고치지 않았습니다.

**발견 13(입력 견고성)의 확인.** 보고서의 실험 사본(`S/robust`)은 저장소에 없어, 보고서가 이름을 든 다섯 가지를 다시 만들고 goethe-playground의 잘못된 입력 97종(`goethe-playground/research/bad-inputs-97/robust.py`)을 0.1.10(`2d4e038`)과 이 변경에서 함께 돌렸습니다.

| 보고서의 항목 | 0.1.10 | 0.1.11 | 상태 |
| --- | --- | --- | --- |
| 오류의 파일·줄 번호 | 없음 | 모든 해석 오류와 문제가 `--json`의 `location`에 파일, 구실, 줄을 갖습니다 | 일부 닫힘. 사람용 출력의 `오류:` 줄에는 아직 줄 번호가 없습니다(PR의 남은 질문) |
| 쉼표 빠진 `requires` | 조용히 받아 감사에서 영원히 미달 | `주의:` 줄(`requires-unknown-kind`) | 닫힘 |
| `--` 뒤 잘림 | 조용히 받음(97종의 W09) | 낱말에 붙은 `--`에 `주의:` 줄(`comment-in-text`). 빈칸 뒤의 `--`는 규칙대로 주석입니다 | 닫힘 |
| 오타 난 예시 사건 | 예시 충돌로만 보임(X04) | `주의:` 줄(`example-unknown-event`) | 닫힘 |
| 식 안의 한글 식별자 | `이름이 필요함` 같은 엉뚱한 이유로 실패 | 그 이름을 짚어 실패(`expr-syntax`의 이유 `ascii-name`) | 일부 닫힘. 한글 이름을 받을지는 문법의 결정이라 PR의 남은 질문에 올렸습니다 |

97종의 Traceback은 36건에서 16건이 되었습니다. 남은 16건 가운데 6건(F01~F05, O01)은 아래 "고치지 않고 남긴 것"이고, 구현 파일의 예외 6건(I01~I05, I08)과 평가 중의 타입 오류·재귀 4건(E05, E06, V08, V11)은 C-21이 모든 예외를 구조화된 오류로 쌀 때(G4) 다룹니다. 그 밖에 G9의 경고 일곱 가지 가운데 여섯과, 발견 13의 범위 밖에서 Traceback이던 자리(없는 파일, 예시와 로그의 범위에 없는 주문, 범위에 없는 재고, 로그와 장부의 꼴, 칸이 모자란 행, timer·define·entity 줄)를 고쳤습니다. 새 오류는 그 입력으로 예전에 Traceback이 나던 명령에만 냅니다. 예를 들어 예시가 범위에 없는 주문을 가리켜도 예시를 돌리지 않는 `audit`, `monitor`, `test`는 예전처럼 돌고, 깨진 장부는 예전처럼 증거를 기록할 때만 읽습니다. 일곱째 경고(범위 파일의 어휘에 없는 필드)는 일반화 단계 A가 새로 여는 구멍이라 C-06에 남겼습니다.

고치지 않고 남긴 것: 기능 파일의 첫 줄(빈 파일 따위)과 범위 파일의 `stock`·`order` 줄 형식 오류는 G5가 꼽은 자리지만 Traceback 그대로 두었습니다. goethe-playground의 `press/test_press.py`와 `static/selftest.js`가 이 둘을 "검사기가 멈추는 입력"의 견본으로 쓰기 때문입니다(PR의 남은 질문). 범위 파일의 `A x two`를 조용히 버리는 것도 그대로입니다. 범위 파일의 읽기는 C-06(일반화 단계 A)이 다시 쓰고, playground 설계 5.1절이 그때의 동작 변경으로 적었습니다.

보증의 약화는 없습니다.

## 0.1.10 (2026-11-22)

작업 문서에 goethe-playground의 작업을 넣어 계획을 다시 세운 변경입니다. 계획에 넣자는 것은 소유자의 요청이고, 나누는 방식은 Claude 제안입니다. 평가 주기 밖의 문서 변경이며, 검사기와 예시는 바꾸지 않았습니다.

- `docs/work/claude-code.md`(문서 버전 9): playground의 Claude Code 작업을 PG-00~PG-10으로 적고 상태 표, 물결, 맡는 파일에 넣었습니다. PG-00~PG-02는 이미 끝난 준비·0·1단계입니다. 단계의 산출물과 완료 조건은 `goethe-playground/docs/design.md` 10절에 그대로 두고 가리킵니다.
- C-21(playground 접점의 마무리)을 더했습니다. playground 2단계가 요구한 G1~G9 가운데 C-03과 C-06의 할 일에 없던 것(`run`, `render`, 진행 알림, 잘못된 입력 97종의 대조, 파서 속성의 고정)을 맡습니다. C-03에는 P-18의 결과와 코드 이름의 확정 방법을, C-06에는 playground의 세 도메인을 시험 자료로 넣는다는 것을 적었습니다.
- 물결 표를 C-02가 끝난 사실에 맞췄습니다. 지금 여는 것은 물결 2(C-03, C-06)입니다. `site/`를 다시 찍는 규칙(§5.3)에 빌드가 읽는 다른 원본과, 빌드가 멈출 때의 처리를 더했습니다.
- `docs/work/project-session.md`(문서 버전 6): 소유자 몫의 일을 P-19(playground 1단계 뒤의 판단)와 P-20(3단계부터 단계마다 열기)으로 더했습니다. P-01에 결정 26을 더했습니다.
- 최상위 `CLAUDE.md`가 PG 작업도 같은 작업 문서를 가리키게 했습니다.

## 0.1.9 (2026-11-22)

검사기를 모듈로 나눈 변경입니다(`docs/work/claude-code.md`의 C-02). 평가 주기 밖의 구조 변경이며, 검사기의 동작과 출력은 바꾸지 않았습니다. 기대 출력도 바꾸지 않았습니다.

- `prototype/goethe.py`의 본문을 패키지 `prototype/goethe_lang/`의 모듈 열다섯 개로 옮겼습니다. 최상위 정의 58개를 본문 그대로 옮겼고(구문 트리로 대조했습니다), 모듈마다 첫머리에 하는 일을 적었습니다. 모듈의 목록은 README의 "모듈 구성"에 있습니다.
- `prototype/goethe.py`에는 인자 해석과 위임만 남겼습니다. 명령의 인자, 사람용 출력, 종료 코드는 그대로입니다. goethe-playground의 `press/runner.py`가 부르는 `goethe.main`, `goethe.load`, `goethe.mutants`도 그대로 부를 수 있습니다. 호출 스택이 한 단 깊어져, 이미 `RecursionError`로 멈추던 입력(자기 자신을 부르는 정의)에서 Python 3.9의 예외 메시지 끝이 달라집니다.
- `prototype/test_goethe.py`와 적합성 묶음의 실행기(`tests/conformance`의 `copy_prototype`, 문서 출력 검사도 씁니다)는 임시 폴더에 `goethe_lang/`도 바이트코드 없이 복사합니다. 실행기의 테스트 둘을 더했습니다. 실행기를 고친 것은 소유자가 PR #13에서 정했습니다.
- goethe-playground가 엔진을 `goethe.py`와 `goethe_lang/`의 한 벌로 싣도록 고쳤습니다(goethe-playground 0.1.4). 검사기를 고치는 작업은 같은 PR에서 playground의 `site/`를 다시 찍는다는 규칙을 작업 문서 §5.3에 적었습니다. 둘 다 소유자가 PR #13에서 Claude의 권장안대로 정했습니다.
- 작업 문서 §3에서 C-02를 `완료`로 바꿨습니다(문서 버전 8).

## 0.1.8 (2026-11-22)

평가 보고서 v0.1.0의 선별 결과를 적은 변경입니다(`docs/work/project-session.md`의 P-18). 평가 주기 3단계(선별)이며, 검사기와 예시는 바꾸지 않았습니다.

- 0.2.0 항목의 선별 표에 "결정"과 "맡을 작업" 열을 채우고, C-20의 반영 단위 셋(증거, 모델, 비교)을 적었습니다. 수용 7건, 일부 수용 3건, 보류 3건, 기각 0건입니다.
- 작업 문서 `project-session.md`에서 P-18을 `완료`로 바꿨습니다.

## 0.1.7 (2026-11-22)

저장소 최상위의 `README.md`를 공개를 상정해 다시 쓴 변경입니다. 소유자의 요청이고, 글은 Claude가 썼습니다. 평가 주기 밖의 문서 변경이며, 검사기와 예시는 바꾸지 않았습니다. 최상위 문서는 모듈에 속하지 않아 이 변경 기록에 적습니다(`CONVENTIONS.md`를 들인 0.1.1과 같습니다).

- 맨 앞에 상태 문구 셋을 두었습니다. 실험이라는 것, 문법이 바뀌고 호환 약속이 없다는 것, 사람의 판정 정확도라는 핵심 가설이 측정되지 않았다는 것입니다(`docs/work/project-session.md` P-13의 3).
- 동기, 생애 주기 표의 일부, 핵심 생각, 실행법과 명령 표, 되는 것과 되지 않는 것, 이웃한 도구와의 관계, 읽는 순서, 앞으로의 순서, 만드는 방식, 의견과 기여, 라이선스를 더했습니다. 옮긴 출력은 `prototype/demo_output.txt`의 줄 그대로입니다.
- 아직 정해지지 않아 임시로 적은 곳이 넷입니다. 라이선스 절("아직 정하지 않았다", P-04), 의견 창구(Issues로 적음. P-13의 5는 GitHub Discussions), AI가 썼다는 것을 밝힌 "만드는 방식" 절(AI 사용 방침은 P-04), 저장소 주소와 CI 배지(`dlwlsgkdn/goethe`. 이름은 P-13의 1)입니다. 공개 전에 소유자가 정합니다.
- 영어판은 쓰지 않았습니다(P-13의 3). `docs/work/`는 공개 저장소에 둘지 정해지지 않아 최상위 README에서 가리키지 않습니다.

## 0.1.6 (2026-11-22)

물결 0(C-00, C-01)이 병합된 뒤 변경 기록과 작업 문서의 사실을 맞춘 변경입니다. 평가 주기 밖의 문서 변경이며, 검사기와 예시는 바꾸지 않았습니다.

- C-00(PR #9)은 `VERSION`과 이 변경 기록을 고치지 않고 병합되었습니다. 그 내용을 여기에 적습니다. 최상위 `CLAUDE.md`에 작업 문서와 세션 절차를 가리키는 단락을 더했고, `docs/work/claude-code.md`의 저장소 구조(§1.4)와 Python 판(§2의 1)을 실제 저장소에 맞췄습니다.
- `docs/work/claude-code.md` §2의 1을 고쳤습니다. PR #5가 병합되어 CI는 이제 Python 3.9, 3.13, 3.14의 행렬에서 돕니다. 머리말의 "지금 시작할 작업"도 물결 1의 C-02로 고쳤습니다.

## 0.1.5 (2026-11-22)

참조 엔진의 지금 동작을 기대 출력으로 고정한 변경입니다(`docs/work/claude-code.md`의 C-01). 평가 주기 밖의 테스트와 CI 변경이며, 검사기와 예시는 바꾸지 않았습니다. 버전 번호는 동시에 열린 PR과 부딪히므로 병합 차례에 다시 맞춥니다.

- 적합성 묶음 `tests/conformance/`를 더했습니다. 사례 21개입니다. `run_demo.sh`의 실행 아홉 개와, `docs/guide-ai.md` §8의 결과 종류마다 부정 예시 하나씩(조건 겹침과 빔은 따로)입니다. `python3 -m tests.conformance`로 돌리고, `--bless`로 기대 출력을 갱신합니다.
- 부정 예시의 고정 자료를 `tests/fixtures/`에 두었습니다. 모두 `prototype/`의 원본에서 한 군데만 바꾼 것입니다.
- 문서 출력 검사 `python3 -m tests.doc_outputs`를 더했습니다. `<!-- goethe-output -->` 표지가 붙은 코드 블록의 출력 줄이 실제 출력에 같은 순서로 나타나는지 봅니다. `README.md`의 출력 블록 넷에 모두 표지를 달았습니다. 그중 `questions` 블록의 "변이" 줄은 실제 출력 줄의 앞부분만 옮겨져 있어서, 소유자의 결정에 따라 실제 줄 전체로 고쳤습니다. `docs/guide-human.md`의 블록 셋은 옮긴 출력이 실제 출력과 글자까지 같지 않아 아직 표지를 달지 않았고, 프로젝트 세션에 넘겼습니다.
- CI의 goethe-lang 작업에 적합성 묶음, 문서 출력 검사, 두 도구의 테스트를 더했습니다.

## 0.1.4 (2026-11-22)

Claude Code 세션 여럿을 동시에 돌리는 계획을 작업 문서에 적은 변경입니다. 소유자의 요청이고, 나누는 방식은 Claude 제안입니다. 평가 주기 밖의 문서 변경이며, 검사기와 예시는 바꾸지 않았습니다.

- `docs/work/claude-code.md` §5를 "동시에 돌리기"로 바꿨습니다. 한 단계 안의 작업을 물결로 묶고, 작업마다 맡는 파일, 하나씩 병합하는 규칙, 세션에 줄 말을 적었습니다.
- 물결이 넓어지도록 선행을 고쳤습니다. C-01은 C-00을 기다리지 않습니다. C-05는 같은 식 문법을 고치는 C-06 뒤에 합니다.
- 평가 보고서 v0.1.0의 선별을 P-18로, 반영을 C-20으로 더했습니다. 발견 13과 겹치는 C-03은 P-18을 기다립니다.
- `CONVENTIONS.md`에 동시에 열린 PR의 병합 규칙과, 평가 주기 하나를 PR 여럿으로 반영할 때의 버전 규칙을 더했습니다.

## 0.1.3 (2026-11-22)

claude.ai 프로젝트 사본과 비공개 문서의 자리를 바꾼 변경입니다(`docs/work/project-session.md` P-01의 24, 25). 평가 주기 밖의 문서 변경이며, 검사기와 예시는 바꾸지 않았습니다.

- claude.ai 프로젝트가 GitHub 동기화로 `main`을 받게 되었습니다. 작업 문서의 S-1을 "사본 맞추기"에서 "동기화 확인"으로 바꾸고, `CONVENTIONS.md`의 프로젝트 절을 고쳤습니다.
- 저장소에 넣지 않는 문서(권리 관계와 인사에 관한 기록)는 비공개 저장소 `goethe-private`에 둡니다. `docs/research-strategy.md`의 덧붙임, `decisions.md`의 문서 지도, 작업 문서의 2.1절·2.7절·P-05·P-13이 그곳을 가리킵니다.
- 평가의 시험 분할과 정답표, 실험 참가자의 개인정보와 녹화는 `goethe-private`에도 두지 않습니다. Claude 세션이 그 저장소를 읽고 쓸 수 있기 때문입니다.
- 작업 문서 P-01에 결정 24와 25를 더했습니다.

## 0.1.2 (2026-11-22)

작업 문서를 저장소에 들이고 진행 계획을 한곳으로 모은 변경입니다(`docs/work/project-session.md`의 P-00). 평가 주기 밖의 문서 변경이며, 검사기와 예시는 바꾸지 않았습니다.

- 작업 문서 두 개를 더했습니다. `docs/work/project-session.md`는 진행 계획과 프로젝트 세션의 작업을, `docs/work/claude-code.md`는 Claude Code 세션의 작업을 정합니다. claude.ai 프로젝트에 먼저 있던 판을 그대로 들인 뒤, main의 현재 상태(이미 있는 결정 17, `CONVENTIONS.md`의 사본 규칙, goethe-playground의 진행)에 맞춰 고쳤습니다.
- `decisions.md`의 "다음 단계", `design.md` 12절의 번호 목록, `README.md`의 "다음 단계"를 작업 문서를 가리키는 한 문장으로 바꿨습니다. 옛 목록은 git 이력에 있습니다. 12절 첫 문단(엔진 방침)은 P-02에서 고칩니다.
- 외부 사례 조사 보고서를 `docs/research-strategy.md`로 들였습니다. 작업 문서가 정한 진행 계획의 근거입니다. 권리 관계와 직장 파일럿을 다룬 부분은 저장소에 두지 않고, 들어낸 자리를 표시했습니다.
- `decisions.md`의 문서 지도와 `README.md`의 모듈 구성에 새 문서를 더했습니다.

## 0.1.1 (2026-11-22)

커밋 `2403afa`, `3cca1a9`와 작업 컨벤션을 들여온 변경입니다. 평가 주기 밖에서 한 검사기 수리입니다.

- `diff`: 가정을 깨는 사건도 비교해서 `if broken`의 변경과 가정의 완화를 동작의 차이로 보고
- `diff`: `if broken`, `given`, 타이머를 보증의 변화에서 비교
- `monitor`: 로그가 실제로 시험한 문장에만 `monitored` 증거를 기록
- `audit`: 구현 파일의 해시를 다시 확인해, 바뀌었으면 `tested` 증거를 무효로 처리
- 탐색이 상태 상한에 걸리면 실패로 처리 (`--max-states`)
- `check`: `within`의 조건식을 탐색에서 평가
- 검사기의 회귀 테스트 `prototype/test_goethe.py` 추가
- 작업 컨벤션(`CONVENTIONS.md`), `VERSION`, 이 변경 기록, 첫 평가 보고서 추가
- PR마다 도는 검사(`.github/workflows/ci.yml`)와 PR 양식 추가

## 0.1.0 (2026-11-22)

커밋 `9808b0b`. 최초 초안입니다. 설계 문서, 선행 연구 조사, 사람용과 AI용 안내서, 프로토타입 검사기와 주문 접수 예시가 들어 있습니다. 버전은 작업 컨벤션을 들여오면서 소급해 붙였습니다.
