작업: C-54 나
제목: goethe 2 2단계의 나. 결정표(`decision` 파일의 `check`와 결정 부르기)
약화: 없음

## 모듈: goethe-lang (끝자리)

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

## 모듈: goethe-playground (끝자리)

C-54 나의 검사기(새 모듈 `decision.py`와 고친 `check.py`, `evidence.py`, `function.py`, `numeric.py`, `registry.py`, `syntax.py`)와 고친 `docs/guide-ai.md`로 `site/`를 다시 찍었습니다. playground의 자료와 글은 고치지 않았습니다.
