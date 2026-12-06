작업: C-37 나
제목: goethe 2 1단계의 나: 식, 단위, 한계
약화: 없음

## 모듈: goethe-lang (끝자리)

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

## 모듈: goethe-playground (끝자리)

`site/`를 다시 찍었습니다(goethe-lang의 C-37 나. 검사기 패키지에 `numeric.py`가 더해지고 여러 모듈과 `docs/guide-ai.md`의 §8 표가 바뀌어 엔진 사본, `engine/brief.json`, `guide-ai.html`이 바뀜). 기존 예시의 출력은 바뀌지 않았습니다.
