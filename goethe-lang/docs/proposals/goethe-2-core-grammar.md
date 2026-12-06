# goethe 2 코어 문법 안내서 (제안)

> **상태: 채택 방향이 정해진 제안, 구현 전.** 소유자가 2026-12-04에 이 문서의 설계대로 가기로 정했습니다. 간단한 프로그램 기능을 goethe로 설계할 수 있게 코어 문법을 바꾸는 것까지 허용하고, Lean의 철학은 유지합니다. 72시간 규칙은 goethe 2의 네 단계 모두에서 건너뜁니다. 비판적 평가(C-34)와 예제의 실행 확인(C-36)은 다른 세션이 동시에 했습니다. 구현은 17절의 단계대로 하고, 1단계(C-37)는 17.2의 시작 조건 넷이 채워진 뒤에 엽니다. 넷째 조건(16.2의 "1단계를 막는 것"이 소유자의 답으로 닫힘)은 C-39의 병합으로 찹니다. 그 답들이 정하지 않았던 곳(16.3의 첫 표)도 같은 날 소유자가 답했습니다. 결정 기록은 `docs/decisions.md`의 결정 95~170입니다.

- 날짜: 2026-12-04
- 원문: 같은 날 프로젝트 세션이 넘긴 첨부 문서. C-35(`docs/work/claude-code.md`)가 저장소에 들였습니다.
- 대조한 저장소: goethe-lang 0.2.30, `main`의 커밋 `8d359b9`(쌓인 변경 조각 없음). 저장소에 들이면서 "지금 문법"의 서술을 그 커밋의 `docs/design.md`, `docs/cheatsheet.md`, `docs/guide-ai.md`, 검사기 코드(`prototype/goethe_lang/`)와 대조해 사실이 다른 곳을 고쳤습니다. 설계(goethe 2의 문법과 의미)는 고치지 않았습니다. 그 뒤 C-33의 제안 문서(`docs/proposals/implementation-binding.md`), C-34의 평가 보고서, C-36의 실측 보고서와 실험 자료를 더한 `e6bf7ae` 위로 다시 쌓았고, 그 사이의 커밋은 문법과 검사기를 바꾸지 않았습니다.
- 평가: 같은 날 다른 세션이 쓴 평가 보고서 `docs/reviews/2026-12-04-goethe-2-core-grammar.md`(C-34)가 이 문서보다 먼저 `main`에 들어왔습니다. 이 문서는 그 발견을 반영하지 않았고, 무엇을 반영할지는 사람이 정합니다. 다만 그 보고서 4.4절("지금 문법" 서술의 대조)과 견주어, 이 문서의 대조에서 빠졌던 사실 셋(출발점의 리뷰가 저장소에 없는 것, `per line` 사건이 항목의 필드 값을 싣는 것, 타이머의 횟수가 저자가 적은 수인 것)을 저장소에서 다시 확인해 고쳤습니다.
- 반영: 같은 날 소유자가 정한 선별 규칙(결정 100)대로, 그 평가의 발견 가운데 모순, 사실 오류, 이 문서가 자기 문법 요약이나 자기 규칙을 어기는 곳의 수정을 프로젝트 세션이 골랐고 C-38이 반영했습니다. 반영한 것은 발견 3(15절 첫 문장과 17절의 이전 계획), 11과 24(15절의 "이 제안이 대체하거나 고치는 결정과 설계 문장"), 14(부록 문법과 4·11·12절 예제의 실수. 두 뜻 가운데 하나를 골라야 하는 곳은 빼고 16.2에 적음), 26(15절 끝의 72시간 규칙), 그리고 발견 1의 사실 부분(7절과 12절)입니다. 같은 날 소유자가 정한 것(결정 95~105)과 프로젝트 세션이 권장안대로 정한 것(결정 106)도 함께 넣었습니다(8절의 `reactions` 표, 16.1, 17절). 문법이나 의미를 다르게 정하는 발견은 고치지 않고 16.2에 소유자의 답을 기다리는 것으로 적었습니다(그 답은 C-39가 넣었습니다).
- 소유자의 답: 같은 날 소유자(이진하)가 16.2의 "1단계를 막는 것" 모두에 답했고, C-39가 그 답을 본문, 예제, 부록 문법, 15절, 16절, 17절에 넣었습니다(결정 107~130). 평가의 권고대로 정한 것, 권고와 다르게 정한 것, 평가가 권고를 내지 않아 소유자가 정한 것이 섞여 있고, 결정마다 버린 대안을 적었습니다. 핵심 꼴의 IR(평가의 발견 10)은 8절 끝의 "핵심 꼴로 펼치기"에 적었습니다. 답들이 서로 부딪히거나 답으로 정해지지 않는 곳은 고르지 않고 16.3에 적었고, 같은 날 소유자가 그 열일곱을 모두 16.3의 읽기나 권고대로 정했습니다(결정 131~141). C-39의 PR이 이어서 그 답을 본문, 예제, 부록, 16절, 17절에 넣었고, 그 PR 본문이 적은 읽기 셋은 프로젝트 세션이 받아들였습니다(결정 142). 그 답을 넣다가 새로 생긴 질문 둘도 2026-12-05에 정해졌습니다. `step`이 1보다 작은 수 타입은 오류이고(결정 143, 소유자가 C-39의 PR의 권고와 다르게 정함), playground의 책과 치트북의 원고는 1단계의 사가 병합된 뒤 PG 작업으로 고칩니다(결정 144). 그 둘이 정하지 않은 곳도 같은 날 정해졌습니다. 수 타입의 `step`과 한계, 식의 리터럴과 반올림 단위는 정수이고(결정 145), `decimal`이라는 낱말을 없애 수 타입의 밑을 `integer` 하나로 하고 단위는 `integer` 뒤에 선택으로 붙입니다(결정 146, 소유자가 C-39의 PR의 권고와 다르게 정함). 원고의 범위와 C-37의 멈추는 때는 프로젝트 세션이 그 PR의 권고대로 정했습니다(결정 147).
- 고치지 않은 것: 검사기, 예시, 어휘·범위 파일, 적합성 사례의 기대 출력, `design.md`, 안내서, 평가가 선별하지 않은 발견(16~23, 25, 27~33, 35). `decisions.md`에는 C-38이 결정 95~106을, C-39가 결정 107~147을 넣었습니다. C-37 나의 PR(PR #167)이 그 PR의 남은 질문에 대한 소유자의 답을 결정 148로, C-37 다의 PR(PR #169)이 결정 149~160으로 넣었습니다.

## 이 문서에 대하여

goethe 2는 goethe 코어 문법을 다시 설계한 제안입니다. 소유자가 이 설계대로 가기로 정했지만 아직 구현 전이어서, 지금의 검사기는 이 문법을 읽지 못합니다.

- **상태**: 채택 방향이 정해졌고 구현 전입니다. 이 문서의 모든 예제는 검사기로 돌려 보지 않은 스케치입니다.
- **절차**: 문법과 의미를 바꾸는 결정은 새 세션의 비판적 평가와 72시간 규칙을 거치는 것이 관례입니다(`docs/decisions.md`의 결정 36, 43). 소유자가 2026-12-04에 goethe 2의 네 단계 모두에서 72시간 규칙을 건너뛰기로 정했고(결정 98. goethe 2 밖의 문법 결정에는 그대로 적용합니다), 비판적 평가와 예제의 실행 확인은 다른 세션이 동시에 했습니다.
- **출발점**: 덧셈, 나눗셈, 카운터, 자판기, 쿠폰 할인 같은 간단한 기능 14개를 지금 문법으로 써 본 리뷰입니다. 3개만 잘 맞았고 4개는 쓸 수 없었습니다. (이 리뷰는 저장소에 없습니다. 간단한 기능 14개를 지금 검사기로 써서 돌린 실측은 이 문서보다 먼저 `docs/reviews/2026-12-04-simple-features.md`(C-36)로 들어왔고, 그 판정은 잘 맞음 1, 비틀어야 함 12, 못 씀 1이며 덧셈의 진술은 기능·어휘·범위를 합쳐 52줄입니다. 이 문서의 본문은 그 결과에 맞춰 고치지 않았습니다.)
- **조건**: Lean에서 가져온 철학은 그대로 지킵니다. 2절에 그 원칙과 문법에서의 자리를 적었습니다.

1절과 2절이 큰 그림이고, 3절부터 12절이 문법, 13절이 예제입니다. 16절은 정한 것과 뒤 단계 전에 정할 것이고, 17절은 구현의 단계를 작업 후보로 정리한 것입니다. 급하시면 1절, 2절, 13절만 읽으셔도 됩니다.

## 1. 한눈에 보기

goethe 2는 "모든 기능은 엔티티 하나의 생애 주기"라는 틀을 풀고, 사건이 값을 싣게 합니다. 지금 문법에서는 두 수의 덧셈 하나를 쓰려고 가짜 엔티티와 상태를 만들어 20줄을 넘겼습니다.

바뀌는 것은 다섯 가지입니다.

1. **단위가 셋이 됩니다.** 계산은 `function`, 조건에 따른 결정은 `decision`, 상태와 사건은 `feature`로 씁니다.
2. **사건이 값을 싣습니다.** `Insert(coin: 500)`처럼 씁니다. 돌려주는 값은 내보낸 사건에 실립니다.
3. **상태를 표의 행에서 갱신합니다.** 생애 주기 표에 `does` 칸이 생기고 `credit becomes 0`처럼 적습니다.
4. **검사기가 타입을 실제로 검사합니다.** 입력으로 들어올 값은 범위 파일이 하나하나 열거합니다. 전수가 무엇을 덮는지는 입력이면 "열거한 값", 상태면 "도달한 값", 타입이면 "선언된 전체"로 이름을 붙여 구별합니다(12절).
5. **탐색의 편의가 뜻에 섞이지 않습니다.** 횟수가 3에서 멈추는 것 같은 근사는 사라지고, 줄여서 검사하려면 범위 파일에 사람이 선언합니다.

바뀌지 않는 것도 적어 둡니다. 닫힌 표와 네 가지 끝, 기본값과 `else`가 없는 것, `at least` 같은 낱말 한계, 문장 번호와 `since`, 증거 등급, 그리고 어휘·범위·가정을 사람이 소유한다는 역할 나눔은 그대로입니다.

가장 작은 예는 나눗셈입니다. 0으로 나누는 경우를 빠뜨릴 수 없고, 반올림 방향을 생략할 수 없습니다.

```
function Divide(a: Int, b: Int) : Int, refuses DivisionByZero     uses Basics
unapproved

requires
  none
gives
  when b equals 0: refused DivisionByZero
  when b is not 0: a divided by b rounded toward zero to 1 since guard
always
  none
```

`gives`의 두 갈래는 서로 겹치지 않고 모든 입력을 덮어야 합니다. 검사기가 범위 파일이 열거한 값으로 그것을 확인하고, `audit`는 이 확인이 "열거한 값"에 대한 것이라고 적습니다(12절). `since guard`는 "나누는 수가 0이 아닌 근거는 같은 줄의 조건"이라는 뜻입니다.

## 2. Lean에서 지키는 것

goethe 2는 Lean의 신뢰 구조 여섯 가지를 그대로 지키고, 문법의 자리마다 그 원칙이 드러나게 했습니다.

| 원칙 | Lean에서 | goethe 2에서 |
| --- | --- | --- |
| 저자를 믿지 않습니다 | 전술과 자동화가 만든 증명을 작은 커널이 다시 검사합니다 | AI가 쓴 단위를 검사기가 다시 판정합니다. 타입 검사도 여기에 듭니다 |
| 사람은 진술만 읽습니다 | 사람은 정리의 문장을 읽고, 증명은 읽지 않습니다 | 사람은 단위의 진술을 읽고 판별 질문에 답합니다. 구현은 읽지 않습니다 |
| 정의와 명제를 가릅니다 | `def`는 계산하는 것이고 `theorem`은 성립해야 하는 것입니다 | `gives`, `ensures`, 결정표, 생애 주기 표는 정의입니다. `ensures`는 결과를 성질로 정하는 정의이고 증거 줄이 없습니다(결정 122). `always`와 `within`은 명제이고 증거를 요구합니다 |
| 모든 정의는 전체입니다 | 함수는 모든 입력에 값을 냅니다. 부분성은 타입에 드러납니다 | 표는 모든 칸을 채웁니다. 함수의 거절은 `refuses`로 머리줄에 드러나고, 위험한 연산은 `since`로 정당화합니다 |
| 표면은 넓어도 핵은 작습니다 | 풍부한 표기가 작은 핵심 언어로 풀립니다 | 결정표와 `when` 갈래와 표의 행은 모두 몇 가지 핵심 꼴로 펼쳐지고, 검사기는 펼친 꼴만 판정합니다 |
| 믿는 것은 계산해서 나열합니다 | `#print axioms`가 정리가 기대는 공리를 모두 보여 줍니다. `sorry`도 거기에 나옵니다 | `audit`가 문장마다 기대는 가정, 위임, 축소, 범위의 끝을 계산해서 나열합니다. 스스로 선언한 등급은 없습니다 |

Lean과 다른 점도 분명히 해 둡니다. goethe에는 아직 증명이 없습니다. 가장 강한 증거는 범위 파일이 정한 유한한 세계의 전수 확인이고, Lean으로 치면 유한한 명제를 계산으로 판정하는 `decide`에 가깝습니다. 범위 밖은 아무것도 보증하지 않으며, `audit`는 그 사실을 문장마다 적습니다.

다섯째 원칙의 예를 하나 듭니다. 아래 함수의 `when` 갈래 둘은 검사기에게 "조건 하나와 그때의 결과 하나"인 쌍 둘로 펼쳐집니다. 결정표의 행도 같은 쌍으로 펼쳐지고, 생애 주기 표의 행은 같은 꼴에 상태와 사건이 더해진 것입니다(8절의 "핵심 꼴로 펼치기").

```
function Shipping(net: Amount) : Amount     uses Shop
unapproved

requires
  none
gives
  when net less than 50000: 3000
  when net at least 50000: 0
always
  I1  result at most 3000
      requires checked
  I2  whenever net at least 50000: result equals 0
      requires checked
```

```
갈래 1   조건  net less than 50000    결과  3000
갈래 2   조건  net at least 50000     결과  0
```

처음 원문은 이 자리에 같은 규칙을 결정표와 함수로 나란히 적어 두 표기가 검사기에게 같다고 보였습니다. 소유자가 2026-12-04에 7절의 선택 규칙을 강제하기로 정해(결정 118) 식 하나만 살피고 행이 다섯 이하인 결정표는 오류가 되었으므로(결정 134가 좁힘), 갈래가 둘인 이 규칙은 함수로만 씁니다. `I1`과 `I2`는 13절의 `Total`이 덧셈의 근거로 인용합니다.

사람이 읽는 꼴은 종류마다 하나로 정해져 있고, 기계가 판정하는 꼴은 그보다 적습니다. 새 표기를 더할 때는 핵을 늘리지 않고 펼치는 규칙만 더합니다.

## 3. 파일과 단위

파일은 여전히 세 종류이고, 달라지는 것은 AI가 쓰는 파일에 단위가 셋 생긴다는 점입니다.

| 파일 | 담는 것 | 누가 씁니까 |
| --- | --- | --- |
| 어휘 `vocabulary` | 타입, 레코드, 엔티티, 사건, 이름 붙은 정의 | AI가 초안을 내고 사람이 문장마다 확정 |
| 범위 `world` | 검사가 전수로 훑는 유한한 세계 | AI가 초안을 내고 사람이 문장마다 확정 |
| 단위 `function`, `decision`, `feature` | 진술 | AI가 쓰고 사람이 승인 |

어휘와 범위의 "누가 씁니까"는 지금 규칙(`docs/decisions.md`의 결정 76, 2026-11-29)대로 적었습니다. 어휘와 범위를 사람이 소유한다는 것은 그대로이고, 초안은 AI가 내도 사람이 문장마다 확정해야 실립니다. 지금 문법에는 이 셋 말고도 사람이 쓰는 승인 기록(`<기능>.approval`, 예: `prototype/place_order.approval`)과 도구가 쓰는 증거 장부가 있습니다. 이 안내서는 둘을 따로 다루지 않습니다.

단위는 쓰려는 것의 모양으로 고릅니다.

| 단위 | 언제 씁니까 | 절 (차례 고정) |
| --- | --- | --- |
| `function` | 같은 입력에 늘 같은 결과가 나오는 계산 | `requires`, `gives` 또는 `ensures`, `always`, `examples` |
| `decision` | 조건의 조합이 결과를 정하는 규칙 | `table`, `always`, `examples` |
| `feature` | 사건이 오고 상태가 바뀌는 것 | `assumes`, `observes`, `lifecycle` 또는 `reactions`(8절), `always`, `within`, `delegated`, `outside`, `examples` |

- 절의 차례는 단위마다 하나로 정해져 있습니다. `examples`를 뺀 절은 모두 적고, 내용이 없으면 `none`이라고 적습니다. 지금 문법도 차례를 정해 두었지만 검사기는 차례를 보지 않습니다. 강제할지는 평가(`docs/reviews/2026-11-24-decision-section-order.md`, C-27) 뒤에도 정해지지 않았습니다.
- 지금의 `policy` 절은 없어지고 `decision` 단위가 그 자리를 맡습니다.
- `feature`는 `function`과 `decision`을 불러 쓸 수 있습니다. 반대 방향은 안 됩니다. 계산은 상태를 읽지 못합니다.
- 크기 기준(본문 20줄에서 100줄 사이)은 `feature`에만 적용합니다. `function`은 다섯 줄이어도 됩니다. 지금 기준은 "60줄 안팎, 100줄을 넘기지 않고 20줄 아래로 나누지 않음"(`docs/design.md`의 규칙 9, 잠정값)이고, 검사기는 줄 수를 세지 않습니다.

모든 단위는 같은 머리로 시작합니다.

```
function ToFahrenheit(c: Celsius) : Fahrenheit     uses Weather
approved: human, 2 questions
```

첫 줄은 단위의 종류, 이름, 입력과 결과의 타입, 쓰는 어휘입니다. 둘째 줄은 출처이고, 사람이 판별 질문에 답해 승인하기 전에는 `unapproved`입니다.

## 4. 값과 타입

모든 값에는 타입이 있고, 모든 타입에는 한계가 있습니다. 한계 없는 정수나 길이 제한 없는 글은 선언할 수 없습니다.

```
vocabulary Shop                              owner: human

type Amount     is integer KRW, between 0 and 10000000000 inclusive, step 1
type Price      is integer KRW, between 1 and 1000000 inclusive, step 1
type Qty        is integer, between 1 and 99 inclusive
type CouponKind is one of NoCoupon, Rate, Fixed
type Coin       is integer KRW, one of 100, 500, 1000
type Title      is text, length between 1 and 100 inclusive
type Sku        is one of A, B, C
type Percent    is integer, between 1 and 100 inclusive

record Line
  sku        : Sku
  unit_price : Price
  quantity   : Qty

type Lines is list of Line, at most 50 items, unique by sku

record Coupon
  kind    : CouponKind
  rate    : Percent
  amount  : Amount
  minimum : Amount
```

`Sku`, `Percent`, `Coupon`의 선언은 저장소에 들일 때(C-38) 더했습니다. 처음 원문은 `Line`의 `sku : Sku`와 7절·12절의 `Coupon`을 선언하지 않은 채 썼습니다. `Coupon`의 필드는 7절의 결정표와 12절의 `records Coupon`이 쓰는 넷이고, 정률 할인의 `rate`는 1부터 100까지로 적었습니다(평가 `docs/reviews/2026-12-04-goethe-2-core-grammar.md`의 6절 4는 `rate`에 한계가 없으면 7절의 `I1`이 100을 넘는 값에서 깨진다고 적었습니다). `Amount`의 위 한계는 C-39가 100000000에서 10000000000으로 올렸습니다. 위 한계를 넘는 것이 오류가 되었으므로(결정 109), 13절의 `Subtotal`이 낼 수 있는 가장 큰 값을 결과 타입이 담아야 하기 때문입니다(평가의 1.4절). `Lines`는 `unique by sku`이고 `Sku`의 값은 셋이므로 줄은 셋까지이고, 가장 큰 소계는 3줄 × 99개 × 1000000원 = 297000000원으로 옛 한계 100000000을 넘습니다. `at most 50 items`만 보고 센 어림(50줄 × 99개 × 1000000원 = 4950000000원)도 새 한계 안입니다. C-39가 처음 쓴 글은 그 어림만 적었고, 16.3의 답을 넣을 때 고쳤습니다.

| 타입 | 선언 | 할 수 있는 것 |
| --- | --- | --- |
| 정수 | `integer`, 선택으로 단위(`integer KRW`), 한계, `step` | 덧셈, 뺄셈, 곱셈, 나눗셈, 나머지, 비교. 단위가 붙으면 10절의 단위 규칙을 따르고, 단위가 없으면 단위 없는 수입니다. `step`과 한계는 정수이고 `step`은 1 이상입니다. 단위의 1보다 잘게 재는 양은 더 작은 단위의 타입으로 선언합니다(결정 143, 145, 146, 6절의 온도). 소수와 이진 부동소수는 없습니다 |
| 예·아니오 | `yes or no` | `equals yes`, `equals no` |
| 열거 | `one of A, B, C` | `equals`, `is one of` |
| 글 | `text`와 길이 한계 | 길이, 포함 여부, 문자 종류 여부, 시작 글자. 이어 붙이기는 없습니다 |
| 레코드 | `record` | 필드 읽기. 값이므로 바뀌지 않습니다 |
| 모음 | `list of T`, `set of T`와 크기 한계 | 크기, 포함, 처음과 끝, 더하기와 빼기, 합, 정렬 여부 |

수 타입의 밑은 `integer` 하나이고, 단위는 `integer` 뒤에 선택으로 붙입니다(결정 146). 처음 원문은 단위가 있는 수를 `decimal <단위>`로 적었습니다. 소유자가 2026-12-05에 "`decimal`은 소수점 포함일 것 같다"며, 낱말이 읽는 사람의 기대와 어긋나므로 `decimal`을 없애고 `integer <단위>`로 적게 정했습니다. `decimal`이라는 낱말은 나중의 진짜 소수(고정소수점) 타입을 위해 비워 두고, 그 타입은 네 단계 뒤의 후보입니다(17.6). 낱말을 그대로 두는 대안(C-39의 PR의 권고), 지금 `decimal`을 `step 0.01` 같은 진짜 소수로 되살리는 대안(결정 143을 뒤집음), `amount`·`quantity`·`number` 같은 다른 낱말은 버렸습니다.

규칙은 세 가지입니다.

- **암묵적인 변환이 없습니다.** `Price`와 `Amount`를 섞어 쓰려면 식의 결과 타입이 그 값을 담을 수 있어야 하고, 검사기가 그것을 확인합니다. 식 중간의 값에는 한계가 없고, 한계는 값을 담는 자리(필드, 내보낸 값, 결과, 인자)에서만 봅니다. 단위는 10절의 단순한 규칙으로 검사합니다(결정 110).
- **글과 모음은 묻는 것 위주입니다.** "길이가 12 이상인가", "숫자가 들어 있는가", "정렬되어 있는가"는 쓸 수 있습니다. 글을 잘라 붙이거나 모음을 돌며 계산하는 일반 연산은 없습니다.
- **입력으로 들어올 값은 범위 파일이 열거합니다.** 타입은 값이 될 수 있는 것의 한계를 정하고, 범위 파일은 그 가운데 검사에 쓸 값을 정합니다(12절).

## 5. 사건

사건은 어휘에 선언하고, 값을 실을 수 있습니다. 받는 사건의 값이 입력이고 내보내는 사건의 값이 출력입니다.

```
event Insert(machine, coin: Coin)
event Refund(machine)
event Vended(machine)
event ChangeGiven(machine, amount: Won)
```

- 괄호 안의 `machine`은 그 사건이 가리키는 엔티티입니다. 이름만 적습니다.
- `coin: Coin`은 사건이 싣는 값입니다. 이름과 타입을 함께 적습니다.
- 사건을 쓸 때 값에는 늘 이름을 붙입니다. `Insert(coin: 500)`이라고 쓰고 `Insert(500)`이라고 쓰지 않습니다. 순서로 뜻이 정해지는 인자는 없습니다. `function`, `decision`, 어휘의 `define`을 부를 때도 같습니다. `Discount(subtotal: Subtotal(lines: lines), coupon: coupon)`처럼 인자마다 이름을 적습니다(결정 116). 타입이 다를 때만 위치 인자를 허락하거나 호출에서 위치 인자를 허락하는 대안은 버렸습니다.
- "반환값"이라는 개념은 따로 없습니다. 자판기가 돌려주는 거스름돈은 `ChangeGiven(amount: 500)`이라는 내보낸 사건입니다.

지금 문법의 사건은 인스턴스의 이름만 인자로 받고, 인자의 뜻은 자리로 정해집니다. 첫 인자는 생애 주기 대상의 인스턴스이고, `per line` 사건의 둘째 인자는 대상의 목록 항목입니다(`event StockReserved(order, line)`). 인자에 타입을 적는 자리는 없습니다. 다만 `per line` 사건은 모델과 로그에서 그 항목의 필드 값을 함께 싣습니다(주문 접수에서 모델은 `sku`와 `quantity`를 내고, 로그 `prototype/log_ok.jsonl`은 `sku`와 `qty` 키를 씁니다. `prototype/goethe_lang/model.py`, `monitor.py`).

지금 문법에서 어휘의 사건 아래에 적던 `effect:` 줄은 남지만, 그 자리에는 내보낸 사건이 다른 엔티티에 주는 효과만 적습니다. 생애 주기 대상 자신의 `(changes)` 필드를 바꾸는 갱신은 표의 행(`does` 칸)에 적습니다(8절). 같은 받는 사건이라도 대상의 상태에 따라 하는 일이 다를 수 있기 때문입니다. 주문 접수의 재고 예약(`event StockReserved(order, line)` 아래의 `effect: stock of line.sku reserved increases by line.quantity`)은 재고라는 다른 엔티티에 주는 효과이고 바깥에 대한 사실을 기록하므로 어휘에 남습니다(15절). 소유자가 2026-12-04에 평가의 권고대로 정했고(결정 112), 모든 효과를 `does`로 옮기고 "이 사건을 내보내는 모든 행이 이 갱신을 한다"를 검사기가 확인하는 대안은 버렸습니다. 소유자는 같은 날 그 둘레도 정했습니다(결정 135). `does`는 대상의 `(changes)` 필드만 갱신하고, `effect:`는 내보내는 사건에만 붙으며(받는 사건에는 붙지 않습니다), 한 전이에서 같은 필드를 `does`와 어휘의 효과가 함께 바꾸면 오류입니다.

사건은 구현과 주고받는 기록에도 같은 모양으로 실립니다. 검사기가 구현에 넣는 것과 구현이 돌려주는 것이 모두 이 꼴입니다.

```
{"v": 2, "seq": 7, "t": 30, "dir": "in",  "event": "Insert",      "args": {"machine": "m1", "coin": 500}}
{"v": 2, "seq": 8, "t": 30, "dir": "out", "event": "ChangeGiven", "args": {"machine": "m1", "amount": 0}}
```

소유자가 2026-12-04에 기록 형식 2판이 시간(`t`)과 방향(`dir`, 받는 사건은 `in`, 내보내는 사건은 `out`)을 싣고, 수는 그 타입의 가장 작은 단위로 센 정수로 싣는다고 정했습니다(결정 125). 지금 운영 로그가 이미 `t`와 `dir`을 싣고 있어서 로그 감시가 2판을 그대로 읽을 수 있습니다. 수를 글로 싣는 대안과, 시간과 방향을 3단계의 3판에서 더하는 대안은 버렸습니다. `t`는 지금 운영 로그처럼 초를 센 정수이고, "가장 작은 단위"는 그 타입의 단위의 1이며 `step`과 상관없이 셉니다(결정 136). 8절의 `Won`은 `step 100`이지만 500원은 500으로 싣고, `step`이 없는 `Coin`도 같습니다. 소유자가 2026-12-05에 `step`이 1보다 작은 수 타입을 오류로 정했으므로(결정 143) 이 셈에는 예외가 없습니다. 단위의 1보다 잘게 재는 양은 더 작은 단위의 타입으로 선언하고, 6절의 온도는 0.1도를 한 단위로 하는 `decidegC`이므로 21.5도를 215로 싣습니다. `step`이 1보다 작은 타입에서는 그 `step`을 가장 작은 단위로 세는 대안(C-39의 PR이 처음 낸 권고)과, 그런 타입만 십진수 글로 싣는 대안은 버렸습니다.

`function`과 `decision`을 구현과 대조할 때도 같은 기록을 씁니다. 호출이 사건 하나이고, 결과나 거절이 그 답으로 오는 사건 하나입니다.

지금은 이 두 자리가 따로 놀고, 어느 쪽에도 판 표시가 없습니다. 구현 대조(`test --impl`)는 Python 클래스의 접점(`Service(world)`, `handle(사건, 인스턴스)`, `observe()`. `docs/guide-ai.md` §7)으로 구현을 부르고, 검사기와 구현을 띄운 별도 프로세스 사이의 JSON 줄은 내부의 꼴입니다(`prototype/goethe_lang/implhost.py`). 로그 감시(`monitor`)가 읽는 운영 로그는 줄마다 `t`, `dir`, `event`와 대상의 소문자 이름(`order`) 키를 가진 JSON이고, 그 밖의 값은 키를 펼쳐 싣습니다. `per line` 사건이면 항목 엔티티의 필드 이름을 키로 쓰고, 예전 꼴의 `sku`·`qty`도 받습니다(`prototype/log_ok.jsonl`의 `{"t": 0, "dir": "out", "event": "StockReserved", "order": "o1", "sku": "B", "qty": 1}`). 17절에서 "기록 형식 2판"이라 부르는 것은 이 로그 꼴의 다음 판이자 구현 대조에도 쓰는 꼴입니다.

## 6. function: 순수한 계산

`function`은 같은 입력에 늘 같은 결과를 내는 계산이고, 상태를 읽지 못합니다. 결과를 정하는 방법은 `gives`(식으로 정의)와 `ensures`(성질로 정의) 가운데 정확히 하나입니다.

### gives: 식으로 정의합니다

```
vocabulary Weather                           owner: human

type Celsius    is integer decidegC, between -500 and 600 inclusive
type Fahrenheit is integer decidegF, between -580 and 1400 inclusive
```

```
function ToFahrenheit(c: Celsius) : Fahrenheit     uses Weather
unapproved

requires
  none
gives
  (((c times 9) divided by 5 rounded half up to 1) + 320) as decidegF
always
  none
```

두 타입은 0.1도를 한 단위로 셉니다. `decidegC`는 섭씨 0.1도, `decidegF`는 화씨 0.1도이고, `c`가 215이면 21.5도입니다. `step`이 1보다 작은 수 타입은 오류이므로(결정 143), 0.1도까지 재는 온도는 `step 0.1`이 아니라 더 작은 단위의 타입으로 선언합니다. 그래서 반올림도 단위의 1(`rounded half up to 1`)로 하고, 화씨의 32도는 320입니다.

단위는 10절의 규칙(결정 110)으로 읽습니다. `c times 9`와 그것을 5로 나눈 값은 한쪽이 단위 없는 리터럴이므로 `c`의 단위 `decidegC`를 이어받습니다. `+ 320`의 320은 더하는 상대의 단위 `decidegC`를 받으므로(결정 131) `as` 앞의 식은 `decidegC`이고, `as decidegF`가 그 단위를 화씨로 바꿔 붙입니다(결정 132). 처음 원문은 두 타입의 선언을 싣지 않았고, C-39가 위 어휘와 `as`를 더했습니다. 결과의 범위는 입력의 양 끝(-500, 600)에서 -580과 1400(화씨 -58.0도와 140.0도)이 됩니다.

C-39가 처음 쓴 예는 두 타입을 `degC`와 `degF`의 `step 0.1`로 선언하고 `rounded half up to 0.1`과 `+ 32`를 썼습니다. 소유자가 2026-12-05에 `step`이 1보다 작은 수 타입을 오류로 정해(결정 143), 그 답을 넣을 때 지금 꼴로 고쳤습니다. 단위 이름 `decidegC`·`decidegF`(SI의 데시 접두어)는 그때 C-39의 PR이 고른 표기이고, 소유자가 바꿀 수 있습니다. 밑의 낱말은 결정 146으로 `decimal`에서 `integer`가 되었습니다.

C-39가 처음 이 예를 고칠 때 정해지지 않았던 셋은 소유자가 2026-12-04에 정했습니다(그때의 예는 `+ 32`와 `degC`였고, 결정 143으로 지금의 꼴이 되었습니다). `+ 320`의 320은 단위 없는 리터럴이어서 더하는 상대의 단위 `decidegC`를 받습니다(결정 131). `as decidegF`는 이미 정해진 단위 `decidegC`를 바꿔 붙이는 것이고, 그래서 이 식은 판별 질문의 대상이 됩니다(결정 132). 단위를 바꾸는 곳은 사람이 판정할 자리입니다. `+`의 결과는 입력의 "선언된 전체"(-500부터 600까지 1101개)에서 `Fahrenheit`의 한계 안에 있으므로 `since`를 적지 않아도 되고, `audit`가 이 연산에 "타입으로 확인"이라고 적습니다(결정 133). 타입으로 확인한다는 것을 `since type`처럼 진술에 적는 대안은 버렸습니다.

입력에 따라 식이 달라지면 `when` 갈래로 나눕니다. 갈래는 서로 겹치지 않고 모든 입력을 덮어야 하며, 검사기가 범위가 열거한 값으로 확인합니다(12절의 "열거한 값"). "그 밖의 경우"를 뜻하는 갈래는 없습니다.

### refuses: 거절은 머리줄에 드러납니다

결과를 낼 수 없는 입력이 있으면 머리줄에 `refuses <사유>`를 적고, 그 갈래에 `refused <사유>`를 적습니다. 1절의 나눗셈이 그 예입니다. 머리줄에 `refuses`가 없는 함수는 모든 입력에 값을 냅니다.

### requires: 부를 수 있는 조건입니다

`requires`는 이 함수를 불러도 되는 입력의 조건입니다. `none`이면 타입에 맞는 모든 값으로 부를 수 있습니다. 조건이 있으면 부르는 쪽이 `since`로 그 조건이 성립하는 근거를 대야 합니다.

거절과 `requires`는 다릅니다. 거절은 "이 입력이 올 수 있고, 오면 거절한다"는 약속입니다. `requires`는 "이 입력으로는 부르지 않는다"는 약속이고, 지키는 책임이 부르는 쪽에 있습니다.

### ensures: 성질로 정의합니다

식으로 쓰면 알고리즘이 되어 버리는 계산은 결과가 가져야 할 성질로 정합니다. 정렬이 그 예입니다.

```
function Sort(xs: Ints) : Ints     uses Basics
unapproved

requires
  none
ensures
  (result is sorted ascending) and (result is a permutation of xs)
always
  none
```

`ensures`는 결과를 성질로 정하는 정의이고, 명제가 아니므로 증거 줄(`requires`)이 없습니다(결정 122. 평가의 발견 29에서 2절의 표가 `ensures`를 명제에 넣은 것을 고쳤습니다). `ensures`에는 검사기가 확인하는 의무가 둘 붙습니다.

- **존재**: 범위의 모든 입력에 대해 그 성질을 만족하는 결과가 있어야 합니다.
- **유일**: 그런 결과가 정확히 하나여야 합니다. 둘 이상이면 성질이 너무 약하다는 뜻이고, 오류입니다.

유일해야 하는 이유는 Lean의 구분과 같습니다. 정의는 값 하나를 정해야 합니다. 값 여럿을 허락하는 문장은 정의가 아니라 느슨한 약속이고, 틀린 구현도 통과시킵니다.

### always: 결과에 대한 명제입니다

`always`에는 정의에서 따라 나와야 하는 성질을 적습니다. 다른 단위가 `since`로 인용할 수 있는 근거가 됩니다.

```
always
  I1  result at most subtotal
      requires checked
```

함수에는 재귀가 없습니다. 다른 `function`과 `decision`을 부를 수는 있지만 자기 자신을 부르는 고리는 만들 수 없습니다. 그래서 모든 함수는 끝납니다.

## 7. decision: 결정표

`decision`은 조건의 조합마다 결과를 정하는 표이고, 모든 입력이 정확히 한 행에 걸려야 합니다. 쿠폰 할인이 그 예입니다.

```
decision Discount(subtotal: Amount, coupon: Coupon) : Amount     uses Shop
unapproved

table
  | # | coupon.kind | subtotal                 | result                                                        |
  | 1 | NoCoupon    | any                      | 0                                                             |
  | 2 | Rate        | less than coupon.minimum | 0                                                             |
  | 3 | Rate        | at least coupon.minimum  | (subtotal times coupon.rate) divided by 100 rounded down to 1 since guard |
  | 4 | Fixed       | less than coupon.minimum | 0                                                             |
  | 5 | Fixed       | at least coupon.minimum  | smaller of coupon.amount and subtotal                         |
always
  I1  result at most subtotal
      requires checked
```

읽는 법은 이렇습니다.

- 열의 머리는 살펴볼 식이고, 칸은 그 식에 대한 조건입니다. 2행은 "쿠폰이 정률이고 소계가 최소 주문 금액보다 작으면 할인은 0"입니다.
- `any`는 "이 열은 보지 않는다"는 뜻입니다. 빈칸은 쓸 수 없습니다.
- 행의 차례에는 뜻이 없습니다. 위에서부터 처음 맞는 행을 고르는 표가 아닙니다.
- "그 밖의 경우" 행은 없습니다. 모든 경우를 적어야 합니다.
- 3행의 결과는 담는 자리(결과)에 닿는 식이므로 위 한계를 넘지 않는 근거가 필요하고(결정 109, 133), 안쪽의 `subtotal times coupon.rate`는 중간값이어서 따로 한계를 보지 않습니다(결정 110, 133). `since guard`는 그 행의 칸 모두(`coupon.kind`가 `Rate`이고 소계가 최소 금액 이상)를 가리킵니다(결정 111). 근거가 성립하는 모든 값에서 결과는 소계 이하이므로 `Amount`에 담깁니다. `rate`는 100 이하(`Percent`)이므로 결과는 "선언된 전체"에서도 소계 이하이고, `since guard` 없이 "타입으로 확인"으로 둘 수도 있습니다(결정 133). 예는 근거를 보이려고 적었습니다. 100으로 나누는 것은 0이 아닌 리터럴로 나누므로 근거가 필요 없습니다(결정 111). 단위는 `KRW`와 단위 없는 `Percent`의 곱이므로 `KRW`입니다(결정 110).

검사기는 범위가 열거한 입력 조합(12절의 "열거한 값")으로 두 가지를 확인합니다.

| 검사 | 뜻 | 걸리는 실수 |
| --- | --- | --- |
| 겹침 | 두 행에 함께 걸리는 입력이 없습니다 | 2행을 `at most`로, 3행을 `at least`로 쓴 경우. 소계가 최소 금액과 같을 때 두 행이 모두 맞습니다 |
| 빈틈 | 어느 행에도 걸리지 않는 입력이 없습니다 | 2행을 `less than`으로, 3행을 `more than`으로 쓴 경우. 같을 때 맞는 행이 없습니다 |

두 실수가 걸리려면 소계가 최소 주문 금액과 같은 값(정률 쿠폰은 50000)이 범위에 있어야 합니다. 처음 원문의 범위 `shop_small`(12절)에서는 소계 50000이 나오지 않아(줄 두 개까지의 소계는 52가지이고 50000과 49999가 없습니다. 평가의 발견 1과 실험 X2), 쿠폰 표를 장바구니가 셈한 소계 위에서 확인한다고 읽으면 이 두 실수가 그 범위에서 걸리지 않았습니다. 저장소에 들일 때(C-38) 12절의 범위에 `Amount`의 값, `records Line` 줄, `Price`의 값 둘을 더해, 결정표를 따로 확인하든 장바구니의 소계 위에서 확인하든 소계 50000과 20000이 범위에 있게 했습니다. 소유자가 2026-12-04에 전수의 대상을 셋으로 이름 붙여 가르기로 정했습니다(결정 107). 결정표의 겹침과 빈틈은 "열거한 값"에서 확인하고, `audit`가 그렇게 적습니다. 경계 보고는 진술의 상수뿐 아니라 비교의 반대편에 오는 범위의 레코드 값(`coupon.minimum`의 50000과 20000)도 대조합니다(12절).

이 예에서 사람이 판정할 것은 표에 그대로 드러나 있습니다. 최소 주문 금액은 "이상"인지 "초과"인지, 정률 할인의 원 미만은 버리는지, 정액 쿠폰이 소계보다 크면 어떻게 되는지입니다. 판별 질문은 이 경계를 한 군데씩 바꾼 변이에서 나옵니다.

`when` 갈래가 여럿인 `function`과 결정표는 같은 핵심 꼴로 펼쳐지지만, 어느 쪽으로 쓰는지는 규칙으로 정해져 있고 검사기가 강제합니다(결정 118). 살펴볼 식이 둘 이상이거나 갈래가 다섯을 넘으면 결정표로 쓰고, 식 하나만 살피고 행이 다섯 이하인 결정표는 오류입니다. 처음 원문은 이 규칙을 권고처럼 적었고, 권고로만 두거나 두 표기를 모두 허락하는 대안은 버렸습니다. 처음 정한 대로("식 하나만 살피는 결정표는 오류")라면 식 하나에 갈래가 여섯 이상인 규칙은 두 문장이 부딪혀 어느 쪽으로도 쓸 수 없었으므로, 소유자가 오류를 행이 다섯 이하인 것으로 좁혔습니다(결정 134). 그런 규칙은 결정표로 씁니다. "다섯을 넘으면 결정표" 규칙을 없애는 대안은 버렸습니다.

## 8. feature: 상태와 사건

`feature`는 사건이 오면 상태가 어떻게 바뀌고 무엇을 내보내는지를 닫힌 표로 적습니다. 지금 문법의 생애 주기 표에 `does` 칸 하나가 더해진 모습입니다.

### 엔티티와 변하는 필드

```
vocabulary Vending                           owner: human

type Won  is integer KRW, between 0 and 5000 inclusive, step 100
type Coin is integer KRW, one of 100, 500, 1000

define price : Won
  is 1500

entity Machine
  state  : one of Idle, Collecting
  credit : Won (changes)
```

`(changes)`가 붙은 필드만 바뀔 수 있습니다. 표시가 없는 필드는 처음 값 그대로입니다.

### 생애 주기 표

```
feature Vend                                 uses Vending
unapproved

assumes
  none
observes
  received : Insert, Refund
  emitted  : Vended, ChangeGiven
  state    : Machine.state, Machine.credit
lifecycle Machine.state                      resting: Idle, Collecting
  | # | in               | on     | when                                    | next       | does                                         | emits                               |
  | 1 | Idle, Collecting | Insert | (machine.credit + coin) less than price | Collecting | machine.credit increases by coin since guard | nothing                             |
  | 2 | Idle, Collecting | Insert | (machine.credit + coin) at least price  | Idle       | machine.credit becomes 0                     | Vended(), ChangeGiven(amount: (machine.credit + coin) - price since guard) |
  | 3 | Collecting       | Refund | any                                     | Idle       | machine.credit becomes 0                     | ChangeGiven(amount: machine.credit) |
  | 4 | Idle             | Refund | ignored |
  requires checked, tested
always
  I1  for every machine in machines:
        whenever machine.state equals Idle: machine.credit equals 0
      requires checked, tested
  I2  for every machine in machines: machine.credit less than price
      requires checked, tested
within
  none
delegated
  none
outside
  none
```

칸은 번호 칸과 아래 여섯 칸이고, 차례가 고정되어 있습니다.

| 칸 | 뜻 |
| --- | --- |
| `in` | 사건이 올 때의 상태 |
| `on` | 받은 사건 |
| `when` | 이 행이 적용되는 조건. 조건이 없으면 `any`(결정 168. 결정표의 `any`와 같은 낱말이고, `always`는 문장의 낱말로 남습니다) |
| `next` | 다음 상태 |
| `does` | 대상 자신의 `(changes)` 필드의 갱신. 없으면 `nothing` |
| `emits` | 내보내는 사건과 그 값. 없으면 `nothing` |

1행의 `increases by`는 `credit`과 `coin`의 타입만으로는 `Won`의 위 한계를 넘지 않는다고 확인되지 않으므로 근거가 필요하고(결정 109, 169), `since guard`는 그 행의 `when`입니다. `when`의 `machine.credit + coin`은 담는 자리가 없는 중간값이어서 한계를 보지 않습니다(결정 110).

`I1`과 `I2`의 `requires` 줄은 9절의 `audit` 예(`checked up to small, tested`)에 맞춰 평가 반복 1바퀴의 반영(C-40)이 더했습니다. 그 전의 이 예에는 두 문장에 증거 줄이 없었습니다.

### 이름은 정해진 규칙으로만 묶입니다

소유자가 2026-12-04에 이름의 암묵 묶음을 문법 규칙으로 적고, 그 밖의 꼴은 오류로 두기로 정했습니다(결정 113). 규칙은 다음과 같습니다(평가의 1.6절이 짚은 자리).

| 자리 | 규칙 | 예 |
| --- | --- | --- |
| 행의 대상 | 표의 대상 엔티티를 소문자로 쓴 이름은 받은 사건이 가리키는 그 개체입니다 | `machine.credit` |
| 받은 사건의 값 | `on` 칸 사건이 싣는 값의 이름을 그 행의 `when`, `does`, `emits`에서 씁니다. `on` 칸에 사건이 여럿이면 모든 사건이 같은 이름과 같은 타입으로 싣는 값만 쓸 수 있습니다 | `coin` |
| 내보내는 사건의 엔티티 인자 | 적지 않으면 행의 대상입니다. 대상과 다른 엔티티를 가리키면 이름으로 적어야 합니다 | `Vended()`, `StockReserved(line: line)` |
| 반복 변수 | `for every x in <모음>:`의 `x`는 그 뒤의 식 하나에서만 씁니다 | `for every line in order.lines: …` |
| 타이머 | 타이머가 내는 사건은 기점 사건이 가리키는 개체를 가리킵니다 | `Unlock fires 15 minutes after LockedOut` |
| 기한 | `within … of <사건>(<변수>)`의 변수는 기점 사건이 가리키는 개체입니다(지금 문법) | `of LockedOut(account)` |
| 함수와 결정표 | 머리줄의 입력 이름을 본문의 식에서 쓰고, `result`는 `always`와 `ensures`에서 씁니다 | `net`, `result` |

### 네 가지 끝

한 칸의 끝은 지금과 같은 넷입니다. 상태와 사건의 모든 조합이 이 넷 가운데 하나로 끝나야 합니다.

| 끝 | 뜻 |
| --- | --- |
| 다음 상태, 갱신, 내보냄 | 받아서 처리합니다 |
| `ignored` | 올 수 있지만 아무 일도 하지 않습니다 |
| `impossible since <문장>` | 올 수 없습니다. 근거 문장 아래에서 정말 올 수 없는지 검사기가 확인합니다 |
| `handled by <기능>` | 다른 기능이 처리합니다 |

### 갱신은 세 낱말입니다

| 낱말 | 뜻 | 예 |
| --- | --- | --- |
| `becomes` | 새 값으로 바꿉니다 | `machine.credit becomes 0` |
| `increases by` | 그만큼 늘립니다. 한계 위로 넘지 않는 근거가 필요합니다(결정 109) | `machine.credit increases by coin since guard` |
| `decreases by` | 그만큼 줄입니다. 한계 아래로 내려가지 않는 근거가 필요합니다 | `counter.value decreases by 1 since guard` |

한 행에서 여러 필드를 갱신하면 `;`로 나열합니다. 같은 필드를 한 행에서 두 번 갱신하면 오류입니다. 다만 `for every` 안의 갱신이 같은 필드에 여러 번 닿으면 `increases by`와 `decreases by`끼리일 때만 양을 더하고, `becomes`가 섞이면 오류입니다(결정 114).

### 한 행의 식은 모두 "이전" 값을 읽습니다

이 문법에서 가장 조심해서 읽어야 할 규칙입니다. 한 행의 `when`, `does`, `emits`에 나오는 필드는 모두 그 사건이 오기 **전**의 값입니다. 갱신은 한꺼번에 일어나고 차례가 없습니다.

그래서 2행은 `credit`을 0으로 바꾸면서도 거스름돈을 `(machine.credit + coin) - price`로 적을 수 있습니다. 여기서 `machine.credit`은 0이 아니라 바꾸기 전의 값입니다. 검사기의 행별 시나리오는 이전 값과 이후 값을 나란히 보여 줍니다.

```
  #2  Insert(m1, coin: 1000) → Insert(m1, coin: 1000)
       ⇒ m1: Collecting → Idle, credit 1000 → 0, emits ChangeGiven(m1, amount: 500), Vended(m1)  (lifecycle #2)
```

위 출력은 C-37 라가 정한 꼴로, 범위가 넣는 동전을 1000 하나로 둔 적합성 사례 `c37-table-prior-value`의 것입니다(이 절 끝의 "핵심 꼴로 펼치기"). 처음 이 자리에는 `#2  Insert(coin: 1000)  credit 1000 → 0   내보냄: Vended(), ChangeGiven(amount: 500)`이라는 초안이 있었습니다.

### 조건은 여러 갈래로 나눌 수 있습니다

같은 상태와 사건에 행을 셋 이상 둘 수 있습니다. 지금 문법의 "`G`와 `not G` 둘까지"라는 제한은 없어집니다. 대신 검사기가 범위의 모든 값으로 **정확히 한 행**만 맞는지 확인합니다. 겹치면 오류이고, 어느 행도 맞지 않는 값이 있어도 오류입니다.

### 개체가 생기고 없어지는 경우

실행 중에 생기는 개체는 엔티티 선언에 적습니다.

```
entity Todo created by Add, removed by Delete
  state : one of Open, Done
  title : Title (changes)
```

생기는 행은 `in` 칸에 `new`를, 없어지는 행은 `next` 칸에 `gone`을 적습니다.

```
  | 1 | new        | Add    | any    | Open | todo.title becomes title | Added(title: title) |
  | 7 | Open, Done | Delete | any    | gone | nothing                  | nothing             |
```

범위 파일은 한 번에 있을 수 있는 개체의 수를 `slots Todo: 3`처럼 정합니다. 자리가 다 찼을 때의 `Add`는 진술의 일부가 아니라 범위의 끝입니다. 검사기는 그 자리에서 탐색을 끊고, 끊었다는 사실을 `audit`에 올립니다(12절).

### 상태 없는 feature: reactions 표

소유자가 2026-12-04에 상태 없는 `feature`를 허용하기로 정했습니다(결정 102. 처음 원문 16절의 열린 질문 1, 16.1). `feature`는 `lifecycle <엔티티>.<상태 필드>` 표와 `reactions <엔티티>` 표 가운데 정확히 하나를 가집니다. 1단계에 들어갑니다(17.2).

- `reactions` 표의 칸은 번호, `on`, `when`, `does`, `emits`입니다. `in` 칸과 `next` 칸이 없고, 머리줄에 `resting`이 없습니다.
- 한 칸의 끝은 생애 주기 표와 같은 넷입니다. 처리(`does`와 `emits`), `ignored`, `impossible since <문장>`, `handled by <기능>`.
- 받는 사건마다 행이 있어야 합니다. 같은 사건의 `when` 갈래는 서로 겹치지 않고 전체를 덮어야 합니다.
- 그 엔티티에는 상태 필드가 없어도 됩니다.

13절의 스택을 이 꼴로 쓰면 이렇습니다(저장소에 들일 때 13절의 예에서 옮겨 적은 것이고, 검사기로 돌려 보지 않았습니다).

```
entity Stack
  items : Items (changes)
```

```
reactions Stack
  | # | on   | when                     | does                                                     | emits                                         |
  | 1 | Push | any                      | stack.items becomes stack.items with item added at end   | nothing                                       |
  | 2 | Pop  | stack.items is not empty | stack.items becomes stack.items without last since guard | Popped(item: last of stack.items since guard) |
  | 3 | Pop  | stack.items is empty     | nothing                                                  | WasEmpty()                                    |
  requires checked, tested
```

표 아래의 증거 줄(`requires`)은 결정 102에 적혀 있지 않습니다. 생애 주기 표와 같게 둔 것은 저장소에 들인 세션(C-38)의 읽기입니다.

이 구문은 프로젝트 세션의 초안이고, 새 세션의 평가를 거치지 않았습니다. 평가 보고서(`docs/reviews/2026-12-04-goethe-2-core-grammar.md`)의 6절 1은 이 질문에 "지금은 바꾸지 않고 상태 하나(`Ready`)를 적는 의례를 남기라"고 권고했습니다. 표의 꼴이 둘이 되고 닫힘 검사의 "상태 × 사건"이 특별한 경우를 갖는다는 것이 그 까닭이었습니다. 소유자는 결정 102를 그대로 두었고, C-39에서 이것을 다시 묻지 않았습니다.

### 핵심 꼴로 펼치기

소유자가 2026-12-04에 핵심 꼴의 IR을 지금 이 문서에 적기로 정했습니다(결정 115. 평가의 발견 10). 2절의 "표면은 넓어도 핵은 작습니다"가 말하는 핵이 이것이고, 검사기는 표면의 표기를 이 꼴로 펼친 뒤에만 판정합니다. 아래는 효과의 자리(결정 112), 이름의 묶음(결정 113), `for every`의 합산(결정 114)에 기대어 적었습니다. 아래의 표기는 설명을 위한 것이고 표면 문법이 아닙니다.

**전이.** 생애 주기 표에서 처리로 끝나는 행 하나는 전이 하나로 펼쳐집니다. 전이는 네 부분입니다.

| 부분 | 무엇입니까 | 표면에서 오는 곳 |
| --- | --- | --- |
| 조건 | 이전 상태와 받은 사건의 값을 읽는 조건 하나 | `in` 칸(상태 필드가 그 상태들 가운데 하나), `on` 칸(받은 사건이 그 사건들 가운데 하나), `when` 칸의 논리곱. `any`(옛 꼴의 `always`)는 참입니다 |
| 갱신 묶음 | 필드마다 새 값을 하나씩 정하는 동시 갱신의 모음 | `does` 칸의 갱신과, `emits`의 사건마다 어휘의 `effect:`에 적힌 효과. 모든 새 값은 이전 상태에서 셈합니다 |
| 내보냄 목록 | 차례가 있는 사건과 값의 목록 | `emits` 칸. 값은 이전 상태에서 셈하고, `for every`는 모음의 차례대로 펼칩니다 |
| 다음 상태 | 상태 필드의 새 값 | `next` 칸. `gone`이면 개체가 없어집니다 |

- 갱신 묶음 안에서 한 필드는 한 번만 나옵니다. `for every`가 같은 필드에 여러 번 닿으면 `increases by`와 `decreases by`의 양을 모두 더한 갱신 하나가 되고, `becomes`가 섞이면 펼치는 단계에서 오류입니다(결정 114). 내보낸 사건마다 붙는 어휘의 효과도 같은 규칙으로 더합니다.
- `increases by e`와 `decreases by e`는 "새 값 = 이전 값 + e", "새 값 = 이전 값 − e"로 펼쳐지고, 붙은 `since`는 새 값이 그 필드의 타입 한계 안에 있다는 의무가 됩니다(결정 109). `since`가 없으면 그 의무를 타입으로 확인합니다(결정 133, 169).
- 이름은 이 절의 규칙(결정 113)대로 풀린 뒤에 들어옵니다. 펼친 꼴에는 적히지 않은 묶음이 없고, 내보내는 사건의 엔티티 인자도 채워져 있습니다.
- `in` 칸의 `new`는 조건에 "자리가 남음"을 더하고 개체를 하나 만드는 전이이고, `next` 칸의 `gone`은 개체를 없애는 전이입니다.
- 어휘의 효과는 `does`와 같은 갱신 묶음에 들어가 이전 상태를 읽습니다. 한 전이에서 같은 필드를 `does`와 어휘의 효과가 함께 바꾸면 펼치는 단계에서 오류입니다. 효과에 쓰인 `increases by`와 `decreases by`의 한계 의무는 그 사건을 내보내는 행마다 지고, 그 행의 `when`을 근거로 봅니다(결정 135). 근거는 어휘에 적지 않고(효과에 `since`를 적으면 오류), 조건 없는 행(`any`)이 내보내면 그 효과는 타입으로 확인되어야 합니다(결정 169).

**처리하지 않는 끝.** `ignored`는 갱신 묶음과 내보냄 목록이 비고 다음 상태가 이전 상태인 전이입니다. `impossible since <문장>`에는 전이가 없고, 인용한 문장이 성립하는 모든 상태에서 그 칸의 조건이 거짓이라는 의무가 됩니다. `handled by <기능>`도 이 기능 안에는 전이가 없고, 그 기능이 같은 칸을 처리한다는 의무가 됩니다.

**reactions 표.** `reactions` 표의 행은 같은 전이에서 상태 필드를 뺀 것입니다. 조건은 `on`과 `when`의 논리곱이고 다음 상태가 없습니다.

**함수와 결정표.** `function`의 `when` 갈래와 결정표의 행은 전이에서 상태와 사건을 뺀 것입니다. 조건은 입력만 읽고(결정표에서는 그 행의 칸 모두의 논리곱), 갱신 묶음과 내보냄 목록 대신 결과 하나나 거절 하나가 있습니다. 갈래 없는 `gives`는 조건이 참인 갈래 하나입니다. `ensures`는 조건과 결과의 쌍이 아니라 결과에 대한 성질 하나로 남고, 존재와 유일의 의무를 집니다(6절).

**판정.** 검사기는 펼친 꼴 위에서 다음을 봅니다.

- 닫힘: 칸마다 조건이 정확히 하나 참입니다. 생애 주기와 `reactions` 표는 "도달한 값"에서, 함수와 결정표는 "열거한 값"에서 봅니다(결정 107).
- 담는 자리의 한계: 갱신 묶음의 새 값, 내보냄 목록의 값, 결과, 호출의 인자가 타입의 한계 안에 있습니다(결정 109, 110). `since`가 붙은 연산은 인용한 문장이 성립하는 모든 값에서 안전한지 봅니다(결정 111).
- 명제: `always`와 `within`은 펼친 전이로 만든 상태 공간에서 봅니다.

8절 `Vend`의 2행을 펼치면 이렇습니다. 식의 `machine.credit`은 모두 이전 값입니다.

```
전이 Vend#2
  조건      (machine.state is one of Idle, Collecting) and (사건 is Insert)
            and ((machine.credit + coin) at least price)
  갱신 묶음  machine.credit := 0
  내보냄    1. Vended(machine: machine)
            2. ChangeGiven(machine: machine, amount: (machine.credit + coin) - price)
  다음 상태  machine.state := Idle
```

15절의 주문 접수 1행이면 갱신 묶음에 `StockReserved`의 어휘 효과가 줄마다 들어갑니다. `unique by sku` 덕분에 줄마다 다른 재고에 닿지만, 두 줄이 같은 재고에 닿는 도메인이라면 두 `increases by`가 하나로 더해집니다.

`examples`의 `trace`에서 값을 싣는 사건을 어떻게 적을지와 펼친 꼴의 시나리오를 어떻게 적을지는 그것을 쓰는 단위인 C-37 라의 PR이 정했습니다(17.2의 "먼저 정할 것"). 이 절을 처음 쓸 때는 "1단계의 첫 PR이 정한다"고 적어 17.2와 어긋났습니다.

- **`trace`의 사건.** 사건 이름, 대상, 그 사건이 싣는 값을 이름과 함께 적습니다(`Insert(m1, coin: 1000)`). 값은 그 타입에 들어야 하고(범위의 `values`가 아니라 타입이 정합니다), 표가 읽는 값은 빠뜨릴 수 없으며, 표가 읽지 않는 값은 적지 않아도 됩니다. 이 꼴은 새 꼴의 표를 가진 `feature`에서만 받고, 어기면 `example-trace`입니다. 지금 꼴의 `trace`(`Insert(m1)`)는 그대로입니다.
- **행별 시나리오.** `[3/4]`의 행마다 그 행이 쓰이는 가장 짧은 `trace`를 위의 꼴로 적고, 그 아래에 대상, 이전 상태 → 다음 상태, 바뀐 필드마다 이전 값 → 이후 값, 내보낸 사건과 그 값을 한 줄에 적은 뒤 표와 행 번호를 붙입니다(위 "한 행의 식은 모두 이전 값을 읽습니다"의 예, `reactions` 표면 `t1: total 0 → 1, emits Added(t1, total: 1)  (reactions #1)`). 내보낸 사건은 지금 출력처럼 글의 차례로 보입니다. `--json`의 `trace`는 값이 있는 걸음을 `["Insert", "m1", {"coin": 1000}]`처럼 셋째 자리에 적습니다.
- 펼친 꼴 그대로(조건, 갱신 묶음, 내보냄 목록, 다음 상태)를 보는 명령은 2단계에 넣기로 정했고(결정 106의 4), 그 출력 꼴은 그 단계가 정합니다.

## 9. 명제와 증거

정의는 무엇이 일어나는지를 정하고, 명제는 그 결과로 무엇이 늘 성립해야 하는지를 말합니다. 명제마다 번호가 있고, 요구하는 증거를 `requires`로 적습니다.

| 명제가 놓이는 자리 | 말하는 것 | 번호 |
| --- | --- | --- |
| `always` (`feature`) | 어느 시점에도 성립하는 불변식 | `I1`, `I2` |
| `always` (`function`, `decision`) | 결과가 늘 갖는 성질 | `I1`, `I2` |
| `within` | 기한이 있는 진행 조건 | `L1` |
| `assumes` | 환경이 지켜 주리라 기대하는 것 | `A1` |
| `examples` | 사람이 판별 질문에 답한 기록 | `E1` |

좋은 명제는 표를 다시 적지 않습니다. 자판기의 `I1`("대기 상태면 잔액은 0")은 2행이나 3행에서 `credit becomes 0`을 빠뜨리면 깨집니다. 정의의 실수를 잡는 것이 명제의 일입니다.

### 증거는 다섯 가지입니다

| 증거 | 무엇을 했습니까 | 여전히 믿어야 하는 것 |
| --- | --- | --- |
| `proved` | 모든 입력과 모든 사건열에 대해 증명 | 검사기, 어휘, 가정. 아직 없습니다 |
| `checked` | 범위 파일의 세계를 전수로 확인 | 범위 밖의 동작 |
| `tested` | 진술에서 만든 사례로 구현을 실행 | 표본에 없는 사례, 어댑터 |
| `monitored` | 운영 중의 사건 기록을 진술과 대조 | 위반은 일어난 뒤에 압니다 |
| `assumed` | 아무것도 하지 않음. 사람이 책임 | 전부 |

`function`과 `decision`의 `checked`는 범위 파일이 연 입력 조합(12절의 "열거한 값")을 모두 넣어 보았다는 뜻입니다. FizzBuzz처럼 입력이 1부터 100까지뿐이면 그것이 곧 전부입니다. 입력이 글이면 열거한 몇 개만 본 것이고, `audit`가 그렇게 적습니다.

### audit는 믿는 것을 계산해서 나열합니다

달성한 증거는 단위 파일에 적지 않습니다. 도구가 장부에 기록하고, `audit`가 문장마다 그 문장이 기대는 것을 모아 보여 줍니다. 아래는 제안하는 보고의 꼴입니다.

```
Vend.I1    checked up to small, tested          충족
Vend.I2    checked up to small, tested          충족

이 단위가 기대는 것
  가정      없음
  위임      없음
  축소      없음
  범위의 끝  없음
  전수      입력 Insert.coin: 열거한 값 100, 500, 1000
            상태 Machine.credit: 도달한 값 0부터 1400까지 100 간격 15개
  겹침·빈틈  #1·#2: 도달한 값에서
  타입 한계  도달한 값과 열거한 값에서
  since     #1, #2: 근거(guard)가 성립하는 모든 값에서
  경계      상수 price 1500: credit + coin 이 1400, 1500, 1600 인 경우에 도달함
  검사기    goethe-lang 0.3.0, 어댑터 jsonl 2
```

처음 원문의 이 예는 경계 줄에 `Won: 0, 1400, 1500, 1600, 5000 열거됨`이라고 적었습니다. `credit`은 범위가 열거하는 입력이 아니라 탐색이 도달하는 `(changes)` 필드이므로, C-39가 전수의 셋(결정 107)대로 입력의 열거한 값과 상태의 도달한 값을 나눠 적고, 겹침·빈틈, 타입 한계, `since`가 무엇 위에서 확인되었는지 문장마다 적게 고쳤습니다. 검사기의 판은 결정 130대로 1단계가 병합되는 묶음의 판(0.3.0)으로 적었습니다. 이 예에서는 근거가 필요한 연산마다 `since`가 붙어 있습니다. 근거 없이 "선언된 전체"에서 안전해 `since`를 적지 않은 연산이 있으면 `since` 줄에 그 연산과 "타입으로 확인"을 적습니다(결정 133). `bound`로 줄인 한계에서 끊긴 탐색은 `범위의 끝` 줄에 오릅니다(결정 138).

다음 여덟 가지는 스스로 숨을 수 없습니다. 어느 단위가 이것에 기대면, 그 단위를 쓰는 모든 단위의 보고에 따라 올라옵니다.

- `assumed`를 요구한 문장과 `opaque` 가정
- `delegated`에 적은 위임
- 범위 파일의 `scale` 축소 선언(11절)
- 범위의 끝에서 끊긴 탐색(12절)
- 범위가 열거하지 않은 경계값
- `unapproved`인 단위
- 범위 파일의 `bound` 선언(12절. 결정 109)
- 인용한 근거 대신 탐색으로 확인한 `since`(결정 111)

한 문장의 증거는 그 문장이 기대는 것보다 강할 수 없습니다. 장바구니 기능이 `Discount`를 부르면, 장바구니의 명제는 `Discount`의 증거와 범위를 그대로 물려받습니다.

## 10. 산술과 논리의 낱말

연산은 기호가 아니라 낱말로 쓰고, 연산 사이에 우선순위가 없습니다. 순서를 머릿속으로 정해야 하는 식은 쓸 수 없습니다.

| 갈래 | 낱말 |
| --- | --- |
| 비교 | `equals`, `is not`, `at least`, `at most`, `more than`, `less than`, `between A and B inclusive`, `is one of A, B` |
| 산술 | `+`, `-`, `times`, `divided by … rounded <방향> to <단위>`, `remainder of A by B`, `larger of A and B`, `smaller of A and B` |
| 반올림 방향 | `down`, `up`, `toward zero`, `half up`, `half even` |
| 논리 | `and`, `either A or B`, `not`, `whenever A: B`(한 방향), `A exactly when B`(양방향) |
| 모두와 어떤 | `for every x in <모음>: …`, `for some x in <모음>: …` |
| 합과 횟수 | `sum of <식> for x in <모음>`, `count of <사건>` |
| 모음 | `size of`, `contains`, `is empty`, `is not empty`, `first of`, `last of`, `with x added at end`, `without first`, `without last`, `is sorted ascending`, `is a permutation of` |
| 글 | `length of`, `contains a character of <digit, uppercase, lowercase, whitespace, symbol>`, `starts with`, `text of <정수>` |

### 괄호 규칙

- `+`와 `-`만 이어 쓰는 식은 괄호 없이 씁니다. `a + b - c`는 됩니다.
- 다른 연산을 섞으면 괄호가 필수입니다. `a + b times c`는 오류이고, `a + (b times c)`라고 씁니다.
- `and`와 `either … or`를 섞을 때도 괄호가 필수입니다.
- 비교도 다른 연산입니다. 산술과 비교를 섞거나 비교와 `and`·`either … or`를 섞으면 괄호가 필수이고, 없으면 오류입니다(결정 117). `a + b less than c`와 `a less than b and c less than d`는 오류이고, `(a + b) less than c`, `(a less than b) and (c less than d)`라고 씁니다. 비교 하나만 있는 조건(`net less than 50000`)에는 괄호가 필요 없습니다. `is empty`, `contains`, `starts with`, `is one of` 같은 술어와 명제 자리의 `between … inclusive`도 이 규칙에서 비교처럼 다룹니다(결정 137).
- 남는 괄호는 포매터가 지웁니다. 같은 식은 한 가지로만 적힙니다.

### 식의 타입과 단위

소유자가 2026-12-04에 식의 중간값과 단위를 이렇게 정했습니다(결정 110). 평가의 1.4절은 단위를 이름표로 둘지 검사할지만 물었고, 아래 단순한 규칙은 소유자가 정한 것입니다.

- **중간값에는 한계가 없습니다.** 한계는 값을 담는 자리, 곧 필드, 내보낸 값, 결과, 인자에서만 봅니다. `(machine.credit + coin) less than price`의 `machine.credit + coin`은 담는 자리가 없으므로 `Won`의 한계를 보지 않습니다.
- **더하기, 빼기, 비교는 같은 단위끼리만 합니다.** `KRW`와 `decidegC`를 더하면 오류입니다.
- **곱하기와 나누기는 한쪽에 단위가 없으면 다른 쪽의 단위를 이어받습니다.** 단위 없는 쪽은 리터럴이거나 개수입니다. 단위가 붙지 않은 `integer` 타입(`Qty`)의 값은 단위 없는 수입니다(결정 146). `line.unit_price times line.quantity`는 `KRW`입니다.
- **같은 단위끼리 나누면 단위 없는 수가 됩니다.**
- **그 밖의 조합은 결과의 단위를 `as <단위>`로 적어야 합니다.**
- **단위 없는 리터럴은 상대의 단위를 받습니다.** 더하고 빼고 견주고 담을 때 리터럴은 그 상대의 단위를 받습니다(결정 131). `net less than 50000`의 50000은 `KRW`이고, `credit becomes 0`의 0은 `credit`의 단위입니다. 곱하고 나눌 때 리터럴은 위의 "단위 없는 쪽"입니다. 리터럴에도 늘 단위를 적는 대안과, 0만 빼고 단위를 적는 대안은 버렸습니다.
- **`as`는 이미 정해진 단위를 바꿔 붙일 수 있습니다.** 6절의 `as decidegF`는 `decidegC`인 식에 붙습니다. 단위를 바꾸는 곳은 사람이 판정할 자리이므로 `as`가 붙은 식은 판별 질문의 대상입니다(결정 132). 금지하는 대안은 버렸습니다.

단위를 이름표로만 두는 대안과, 원 × 원 같은 복합 단위를 계산하는 대안은 버렸습니다(결정 110).

### 생략할 수 없는 것

- **나눗셈의 반올림.** `divided by`에는 방향과 단위가 늘 붙습니다. "원 미만 버림"은 `rounded down to 1`입니다. 기본 반올림은 없습니다. 방향 다섯의 뜻은 이렇습니다. `down`은 아래로(바닥), `up`은 위로(천장), `toward zero`는 0 쪽으로 자르고, `half up`은 가운데 값을 0에서 먼 쪽으로(−2.5 → −3, 2.5 → 3. Java `BigDecimal`과 Python `decimal`의 `HALF_UP`과 같은 뜻), `half even`은 가운데 값을 짝수 쪽으로(−2.5 → −2, 2.5 → 2) 맞춥니다. 가운데가 아닌 값은 `half up`과 `half even` 모두 가까운 쪽입니다(결정 148의 1).
- **위험한 연산의 근거.** 담는 자리마다 먼저 타입으로 확인하고, 확인되지 않은 자리에만 `since`를 요구합니다(결정 169). 연산에 든 변수의 선언된 전체(12절)에서 아래 표의 조건이 늘 성립하면 그 연산은 "타입으로 확인"되어 `since`가 필요 없고(결정 133), 그렇지 않은 아래 연산에는 `since`로 근거를 붙입니다. 검사기는 그 근거가 정말 성립하는지 확인합니다.

| 연산 | 근거가 보여야 하는 것 |
| --- | --- |
| 뺄셈, `decreases by` | 결과가 타입의 한계 아래로 내려가지 않습니다 |
| `+`, `times`, `increases by` | 결과가 타입의 한계 위로 넘지 않습니다(결정 109) |
| `divided by`, `remainder of` | 나누는 수가 0이 아닙니다. 0이 아닌 리터럴로 나누면 근거가 필요 없고, 리터럴 0으로 나누면 오류입니다(결정 111) |
| `first of`, `last of`, `without first`, `without last` | 모음이 비어 있지 않습니다 |
| `requires`가 있는 함수의 호출 | 그 조건이 성립합니다 |

근거는 문장 번호(`since I1`, `since Discount.I1`)이거나, 같은 행이나 같은 갈래의 조건을 가리키는 `since guard`입니다. 소유자가 2026-12-04에 그 뜻을 이렇게 정했습니다(결정 111).

- `since X`는 X가 성립하는 모든 값(연산에 든 변수의 타입 위에서)에서 그 연산이 안전하다는 뜻입니다. 검사기가 인용한 문장으로 그것을 보이지 못하고 탐색으로 대신 확인하면, `audit`가 그 연산에 "근거 대신 탐색으로 확인"이라고 적습니다.
- `since guard`는 생애 주기와 `reactions` 표에서는 그 행의 `when`, 함수에서는 그 갈래의 `when`, 결정표에서는 그 행의 칸 모두입니다. `when`이 없거나 조건 없는 자리(새 꼴의 표에서 `any`인 행, 지금 꼴에서 `always`인 행)의 `since guard`는 오류입니다(결정 168).
- 어휘의 효과에는 근거를 적지 않습니다. 그 사건을 내보내는 행의 `when`이 근거이고, 조건 없는 행(`any`)이 내보내면 그 효과는 타입으로 확인되어야 합니다. 효과에 `since`를 적으면 오류입니다(결정 135, 169).
- 타입의 위 한계를 넘는 것은 오류입니다(결정 109). 범위의 끝으로 보고 탐색을 끊거나 구현의 자유로 두는 대안은 평가가 든 다른 길이었고, 고르지 않았습니다. 범위의 `bound` 줄이 줄인 한계를 넘는 것은 이와 다르며, 범위의 끝으로 봅니다(12절, 결정 138).
- 연산에 든 변수의 "선언된 전체"(12절)에서 안전한 연산에는 `since`를 적지 않아도 되고, `audit`가 그 연산에 "타입으로 확인"이라고 적습니다(결정 133). 6절의 온도 변환과 13절의 `Subtotal`이 그 예입니다.

결정 109의 "`+`에는 근거"와 결정 110의 "중간값에는 한계가 없음"은 이렇게 함께 읽습니다(결정 133). 근거(`since`나 "타입으로 확인")는 담는 자리에 닿는 식에만 필요하고, 담는 자리에 닿지 않는 중간의 `+`와 `times`(`when` 칸의 `machine.credit + coin`)에는 필요 없습니다. `sum of`는 `+`와 같은 의무를 집니다.

지금 문법에 없던 `either … or`가 들어오면서 `not (not A and not B)` 같은 이중 부정을 쓸 일이 없어집니다.

위 표의 낱말 가운데 지금 문법에 이미 있는 것과 없는 것은 이렇습니다(`main`의 `8d359b9` 기준).

- 이미 있습니다: 비교의 `equals`, `at least`, `at most`, `more than`, `less than`, `between A and B inclusive`, `is one of`, 산술의 `+`와 `-`, 논리의 `and`, `not`, `whenever A: B`, `A exactly when B`, 그리고 `for every`, `for some`, `sum of … for … in …`(뒤에 `where <조건>`을 붙일 수 있음), `count of <사건>(<식>)`. `whenever`, `exactly when`, `between`은 C-05가 들였고, 쓸 수 있는 자리가 `always` 문장, `within`의 조건, `examples`의 `expect`로 묶여 있습니다(`docs/decisions.md`의 결정 62). `when` 칸, 어휘의 정의와 효과에서는 오류입니다. 소유자가 2026-12-04에 goethe 2도 이 자리의 제한을 잇기로 정했습니다(결정 120). 이 셋은 명제를 적는 자리(`feature`·`function`·`decision`의 `always`, `within`의 조건, `examples`의 `expect`, 함수의 `requires`)에만 오고, 표의 `when` 칸, 결정표의 칸, `define`과 어휘의 `effect:`에서는 오류입니다(`effect:`는 지금의 제한을 그대로 이은 것입니다). 함수 `gives`의 `when` 갈래는 표의 `when` 칸과 같은 조건의 자리이고, 그 자리에서도 셋은 오류입니다(결정 137).
- 없습니다: `is not`, `times`, `divided by … rounded`(반올림 방향의 낱말 포함), `remainder of`, `larger of`, `smaller of`, 그리고 표의 모음과 글 칸의 낱말 전부. `either A or B`는 2026-11-28의 문법 제안 5로 평가되었고 소유자가 2026-12-01에 미뤘습니다(결정 89).
- 지금의 식은 `+`와 `-`만 우선순위 없이 이어 쓰고, `and`는 `not`보다 느슨하게 묶습니다. 산술 연산이 둘뿐이어서 괄호 규칙이 따로 없습니다.

## 11. 시간과 횟수

횟수는 정확하게 세고, 타이머는 걸릴 때마다 다시 걸립니다. 지금 검사기가 탐색을 줄이려고 둔 두 가지 근사(횟수가 3에서 멈춤, 타이머는 개체마다 합쳐 한 번)는 없어집니다.

위에서 두 근사라고 한 것(횟수의 포화와 타이머)을 지금 검사기에 대어 정확히 적으면 이렇습니다(`main`의 `8d359b9` 기준).

- **횟수.** 탐색은 사건의 횟수를 3에서 포화시킵니다(`prototype/goethe_lang/model.py`의 `CAP = 3`). 포화 때문에 실제 횟수와 답이 갈릴 수 있는 비교(`at least 4`, `more than 3`, `at most 3`, `equals 3` 따위)에는 `주의`가 나오고, 탐색 중에 실제로 포화된 사건도 `주의`로 보고합니다.
- **타이머와 시간.** 지금의 타이머에는 시간이 없습니다. `timer T1 : PaymentTimeout: only after PaymentRequested, at most 1 in total; if broken: …`처럼 가정과 같은 꼴로, "기점 사건 뒤에만, 개체마다 모두 합쳐 n번까지 일어날 수 있는 사건"을 적습니다. 그러니 "개체마다 합쳐 한 번"은 검사기가 둔 근사가 아니라 진술의 저자가 적은 수입니다. 저장소의 타이머 줄은 하나(playground의 연구 자료 `research/frames/blocked/h2-resubmit/approve_doc.goethe`, `at most 3`)와 C-36의 실측 자료(`research/2026-12-04-simple-features/`)에서 일부러 다른 수를 써 본 것을 빼면 모두 `at most 1`을 씁니다. 검사(`check`)의 모델에는 시계가 없어서 `within`의 기한(`within 35 seconds of PaymentRequested(order): …`)의 길이는 보지 않고, 기점 사건 뒤 조건이 서지 않은 모든 상태에서 그 조건을 세우는 타이머 사건이 일어날 수 있는지만 봅니다. 기한을 실제 시각에 대어 판정하는 것은 로그 감시(`monitor`)뿐입니다(`diff`는 기한의 초를 견주어 늘어난 기한을 약화로 분류할 뿐입니다). `within`의 시간 단위(`seconds`부터 `weeks`까지, 나머지 없이 떨어지는 가장 큰 단위가 표준형)는 C-31이 들였습니다(결정 88, 94).

로그인 잠금이 두 가지를 모두 씁니다. 다섯 번 틀리면 잠기고 15분 뒤에 풀립니다.

```
type Failures is integer, between 0 and 4 inclusive

entity Account
  state    : one of Open, Locked
  failures : Failures (changes)

event Login(account, correct: yes or no)
event Unlock(account)
event AssumptionAlert(account)
```

```
observes
  received : Login, Unlock
  emitted  : LoggedIn, Rejected, LockedOut, AssumptionAlert
  state    : Account.state, Account.failures
  timer T1 : Unlock fires 15 minutes after LockedOut; disarmed by nothing; if broken: drop, emit AssumptionAlert
lifecycle Account.state                      resting: Open
  | # | in     | on     | when                                                   | next   | does                                        | emits       |
  | 1 | Open   | Login  | correct equals yes                                     | Open   | account.failures becomes 0                  | LoggedIn()  |
  | 2 | Open   | Login  | (correct equals no) and (account.failures less than 4) | Open   | account.failures increases by 1 since guard | Rejected()  |
  | 3 | Open   | Login  | (correct equals no) and (account.failures equals 4)    | Locked | account.failures becomes 0                  | LockedOut() |
  | 4 | Locked | Login  | any                                                    | Locked | nothing                                     | Rejected()  |
  | 5 | Locked | Unlock | any                                                    | Open   | nothing                                     | nothing     |
  | 6 | Open   | Unlock | impossible since T1 |
within
  L1  within 15 minutes of LockedOut(account): account.state equals Open
      requires checked, monitored
```

C-39가 소유자의 답대로 세 곳을 고쳤습니다. 타이머가 내는 `Unlock`을 `received`에 두고 타이머 줄에 `if broken`을 적었으며(결정 123. 처음 원문은 `Unlock`을 `received`에 두지 않으면서 5행의 `on`에 두었습니다), 2행의 `increases by`에 근거를 붙였습니다(결정 109). `AssumptionAlert`는 `if broken`이 내보내는 사건이고, 지금 주문 접수의 타이머(`place_order.goethe`의 `T1`)와 같은 동작을 적었습니다.

`L1`은 지금 문법의 기한 꼴(`within <n> <단위> of <사건>(<변수>): <조건>`, 결정 88)로 적었습니다. 처음 원문은 `within 15 minutes after LockedOut`이라고 써서 부록 끝의 "`within`의 꼴은 지금과 같다"는 문장과 어긋났고, 저장소에 들일 때(C-38) 부록과 결정 88대로 고쳤습니다.

### 타이머

`timer T1 : Unlock fires 15 minutes after LockedOut; disarmed by nothing; if broken: drop, emit AssumptionAlert`는 네 가지를 말합니다.

- `LockedOut`이 나갈 때마다 타이머가 걸립니다. 두 번째 잠금에도 다시 걸립니다.
- 한 번 걸린 타이머는 15분 뒤에 `Unlock`을 한 번 냅니다. 이것은 구현이 시계를 맞춰 내야 하는 의무가 아니라, 환경이 그 시각에 그 사건을 넣어 준다는 가정입니다(결정 123). 그래서 `Unlock`은 `received`에 있습니다.
- `disarmed by`는 타이머를 거두는 사건입니다. 없으면 `nothing`이라고 적습니다.
- `if broken`은 환경이 그 가정을 어겼을 때(걸리지 않은 타이머의 사건이 오는 따위)의 동작입니다. 다른 가정처럼 깨졌을 때의 동작을 함께 적는다는 설계 규칙(`design.md` §3, §8)을 그대로 지킵니다. 처음 원문은 `if broken`을 없앴고, 결정 97이 그것을 따랐지만 소유자가 되돌렸습니다.

같은 시각에 오는 사건과 기한의 평가 차례, `audit`에 시간의 눈금과 끝을 올리는 것은 3단계 전에 정합니다(16.3).

`Locked`는 `resting`에 없습니다. 머물러도 되는 상태가 아니므로, 거기서 나오게 해 주는 타이머와 `within` 문장이 있어야 합니다. 이 규칙은 지금과 같습니다.

상태의 여러 갈래는 "도달한 값"에서 확인하므로(결정 107), 2행과 3행은 `failures`가 도달하는 0부터 4까지를 덮으면 됩니다. `Failures`의 한계를 10으로 적어도 2행과 3행 때문에 5 이상에는 도달하지 않으므로 빈틈으로 보고되지 않습니다. 처음 원문은 이때 빈틈으로 보고된다고 적었는데, 상태를 타입 전체 위에서 본다고 읽은 것이었습니다(평가의 발견 1). 이 경우 2행의 `since guard`는 `failures`가 4보다 작을 때 1을 더하므로 한계 10 안에 있음을 보입니다.

### 시간 창 안의 횟수

"최근 1분 동안 허용한 요청 수"는 창의 끝을 낱말로 적습니다.

```
count of Allowed(client) at time more than (now - 1 minutes)
```

`more than`이므로 정확히 1분 전의 요청은 세지 않습니다. 포함하려면 `at least`라고 씁니다. 창의 끝이 어느 쪽인지 읽는 사람이 추측할 자리를 남기지 않습니다. 처음 원문은 `now - 60 seconds`라고 적었습니다. 소유자가 2026-12-04에 시간의 표준형(나머지 없이 떨어지는 가장 큰 단위, 결정 88의 2)을 시간을 적는 모든 자리, 곧 `within`, 타이머의 `fires`, 범위의 `time step`과 `horizon`, 시간 창에서 강제하기로 정해(결정 119) `now - 1 minutes`로 고쳤고, 산술과 비교가 섞이므로 괄호를 둘렀습니다(결정 117).

### 큰 수는 줄여서 검사하고, 줄였다고 적습니다

"1분에 100회"를 전수로 탐색할 수는 없습니다. 그래서 어휘에는 진짜 값을 적고, 범위 파일에서 사람이 줄여서 검사한다고 선언합니다.

```
define limit : Count
  is 100
```

```
world small
  time step 10 seconds, horizon 150 seconds
  scale limit: 3 instead of 100 because "한도의 크기는 행의 모양을 바꾸지 않고 창의 끝만 문제가 된다"
```

이 선언은 검사기가 확인할 수 없는 사람의 판단입니다. 그래서 `audit`는 이 기능의 모든 `checked`에 "한도를 3으로 줄여 확인함"을 붙여 보고합니다. Lean에서 증명하지 않고 둔 자리가 목록에 남는 것과 같은 자리입니다.

## 12. 범위 파일

범위 파일은 검사가 전수로 훑는 세계를 정하고, goethe 2에서는 "처음 상태"와 "들어올 수 있는 값" 두 가지를 따로 적습니다. 지금은 둘이 인스턴스의 필드에 섞여 있습니다.

```
world shop_small
  -- 들어올 수 있는 값
  values  Amount: 0, 1, 19999, 20000, 49999, 50000, 10000000000
  values  Price: 1, 9999, 10000, 25000, 30000
  values  Qty: 1, 2, 99
  values  N: all
  texts   Title: "a", "buy milk"
  records Line: {sku: A, unit_price: 1, quantity: 99},
                {sku: B, unit_price: 10000, quantity: 2},
                {sku: C, unit_price: 25000, quantity: 2}
  records Coupon: {kind: NoCoupon, rate: 1, amount: 0, minimum: 0},
                  {kind: Rate, rate: 10, amount: 0, minimum: 50000},
                  {kind: Fixed, rate: 1, amount: 3000, minimum: 20000}
  lists   Lines: length up to 2 over records Line

  -- 세계의 크기
  slots Todo: 3
  time step 10 seconds, horizon 150 seconds
  scale limit: 3 instead of 100 because "…"

  -- 처음 상태
  cart c1: state Shopping, lines [], coupon {kind: NoCoupon, rate: 1, amount: 0, minimum: 0}
```

| 줄 | 정하는 것 |
| --- | --- |
| `values` | 숫자와 열거 타입에서 검사에 쓸 값. 값이 1000개 이하면 `all`로 전부를 열 수 있습니다 |
| `texts` | 글 타입에서 검사에 쓸 값 |
| `records` | 레코드 타입에서 검사에 쓸 값 |
| `lists` | 모음의 최대 길이와 원소의 출처 |
| `slots` | 한 번에 있을 수 있는 개체의 수 |
| `time` | 시간의 눈금과 탐색할 길이 |
| `scale` | 큰 상수를 줄여 검사한다는 선언과 그 이유 |
| `bound` | `(changes)` 수 필드의 위 한계를 범위에서 줄이는 선언(결정 109). `bound Account.failures: up to 4`처럼 적고, `scale`처럼 사람의 가정으로 `audit`에 오릅니다 |
| 인스턴스 줄 | 처음부터 있는 개체와 그 필드의 처음 값 |

`values Amount`, `records Line`과 `Price`의 값 10000, 25000은 저장소에 들일 때(C-38) 더했습니다. 처음 원문은 `lists Lines … over records Line`이 가리키는 `records Line` 줄이 없었고, `Discount`와 `Shipping`의 입력 `Amount`를 열거하지 않았으며, 그 범위에서는 소계 50000이 나오지 않았습니다(7절). 더한 `Line` 세 개로 줄 두 개까지 담으면 소계는 0, 99, 20000, 20099, 50000, 50099, 70000입니다. `Amount`의 마지막 값은 C-39가 4절의 위 한계에 맞춰 10000000000으로 고쳤습니다. 소유자가 2026-12-04에, 함수, 결정표, 받는 사건의 값이 쓰는 타입에 `values`(또는 `records`, `texts`, `lists`)가 없으면 오류로 정했습니다(결정 108). 경고로 두는 대안은 버렸습니다.

`bound`는 1단계가 들이는 `(changes)` 수 필드를 위해 있습니다. 어휘에서 `failures`의 타입을 `between 0 and 100000000 inclusive`로 적었다면, 탐색은 개체마다 1억 개의 값을 지나야 끝납니다. 범위에서 `bound Account.failures: up to 4`로 줄이면 그 위로는 탐색하지 않고, `audit`가 이 기능의 모든 `checked`에 그 선언을 붙여 보고합니다. 탐색이 줄인 한계를 넘는 값에 닿으면 그것을 범위의 끝(아래 "범위가 작아서 생기는 두 가지")으로 보고, 그 자리에서 탐색을 끊고 `audit`에 올립니다(결정 138). 진술의 오류가 아니고, 가정이 깨진 것으로 보고 실패로 보고하는 대안은 버렸습니다. 타입의 위 한계를 넘는 것은 여전히 진술의 오류입니다(결정 109). 이 뜻은 평가의 발견 28(범위의 끝이 내는 거짓 통과)과 함께 4단계 전에 다시 봅니다.

### 전수는 세 가지입니다

검사가 "전부 확인했다"고 말할 때 그 전부는 셋 가운데 하나입니다. 소유자가 2026-12-04에 셋에 이름을 붙여 가르기로 정했습니다(결정 107. 평가의 발견 1).

| 이름 | 무엇 위의 전부입니까 | 쓰는 곳 |
| --- | --- | --- |
| 열거한 값 | 범위의 `values`, `records`, `texts`, `lists`가 연 값의 곱 | 받는 사건의 값, 함수의 갈래와 결정표 행의 겹침과 빈틈 |
| 도달한 값 | 처음 상태에서 탐색이 도달한 상태 | 생애 주기와 `reactions` 표의 여러 갈래, `(changes)` 필드 |
| 선언된 전체 | 타입 선언이 허락하는 값 전부 | `since`의 근거(결정 111)를 볼 때, 연산에 든 변수의 타입 위에서. 근거 없이 타입의 한계만으로 안전한 연산의 "타입으로 확인"(결정 133) |

`audit`는 문장마다 겹침과 빈틈, 타입의 한계, `since`가 이 가운데 무엇 위에서 확인되었는지 적습니다(9절의 예). 셋이 섞이면 같은 "전수"라는 말이 문장마다 다른 것을 보증합니다.

### 검사기는 값을 지어내지 않습니다

경계값을 고르는 것은 사람의 일입니다. 검사기는 타입의 한계와 진술에 나온 상수를 보고, 그 바로 앞뒤의 값이 범위에 있는지 대조해 빠진 것을 보고할 뿐입니다.

아래 두 줄은 `values Amount`가 19999, 20000, 49999, 50000을 열거하지 않는 범위에서 나올 보고의 본보기입니다. 위 `shop_small`은 C-38이 더한 `values Amount`가 그 넷을 열거하므로 이 두 줄이 나오지 않습니다.

```
경계  Amount: 49999, 50000 이 범위에 없습니다 (Shipping #1, #2 의 상수 50000)
경계  Amount: 19999, 20000 이 범위에 없습니다 (Discount #4, #5 의 coupon.minimum, records Coupon 의 셋째 값 20000)
```

대조하는 것은 진술에 나온 상수와, 비교의 반대편에 오는 범위의 레코드 값입니다(결정 107). 둘째 줄의 `coupon.minimum`은 진술의 상수가 아니라 범위의 레코드 값이어서 처음 원문의 경계 보고로는 짚지 못했습니다(평가의 1.1절). 이 보고를 보고 값을 더할지는 범위의 소유자가 정합니다.

### 범위가 작아서 생기는 두 가지

범위는 유한하므로 진술의 잘못이 아닌데도 탐색이 막히는 자리가 생깁니다. 검사기는 이것을 진술의 오류와 구별해서 보고합니다.

| 이름 | 언제 생깁니까 | 보고 |
| --- | --- | --- |
| 범위의 끝 (scope edge) | 길이 상한까지 찬 모음에 더하기, 자리가 다 찬 때의 개체 생성, `bound`로 줄인 한계를 넘는 갱신(결정 138) | 그 자리에서 탐색을 끊고 `audit`에 곳의 수를 적습니다 |
| 범위 부족 | `ensures`의 진짜 결과가 범위의 값에 없을 때 | "결과가 없음"이 아니라 "범위가 모자람"으로 보고합니다 |

스택에 "꽉 참"이라는 행을 지어 넣지 않는 것이 그 예입니다. 요구에 없는 동작을 범위의 사정 때문에 진술에 더하지 않습니다.

### 범위의 크기

측정하지 않은 어림입니다. 타입마다 값은 양 끝, 0 근처, 진술의 상수와 그 앞뒤로 5개에서 9개를 권합니다. 모음의 길이는 3에서 4, 개체의 자리는 2에서 3, 탐색할 시간은 가장 긴 기한의 두세 배가 출발점입니다.

## 13. 예제로 읽기

출발점이었던 간단한 기능 14개는 goethe 2로 모두 쓸 수 있습니다. 다만 쓸 수 있다는 것과 쓸 가치가 있다는 것은 다르고, 아래 표의 마지막 열이 그 판정입니다.

| # | 예제 | 단위 | 진술 | 구현 | 판정 |
| --- | --- | --- | --- | --- | --- |
| 1 | 두 수의 덧셈 | function | 4줄 | 1줄 | 쓸 수 있으나 얻는 것이 없습니다 |
| 2 | 나눗셈 | function | 6줄 | 3줄 | 자연스럽습니다 |
| 3 | 최댓값, 정렬 | function | 5줄씩 | 3줄, 15줄 | 자연스럽습니다. 길이 4까지만 확인합니다 |
| 4 | 비밀번호 규칙 | function | 6줄 | 8줄 | 가능합니다. 열거한 글 몇 개만 확인하므로 증거가 약합니다 |
| 5 | 온도 변환 | function | 5줄 | 1줄 | 자연스럽습니다. 가치는 반올림 질문에 있습니다 |
| 6 | 카운터 | feature | 12줄 | 10줄 | 자연스럽습니다 |
| 7 | 신호등 | feature | 6줄 | 10줄 | 자연스럽습니다 |
| 8 | 스택, 큐 | feature | 9줄 | 15줄 | 자연스럽습니다 |
| 9 | 로그인 잠금 | feature | 16줄 | 30줄 | 자연스럽습니다 |
| 10 | 자판기 | feature | 9줄 | 25줄 | 자연스럽습니다 |
| 11 | 장바구니 합계와 쿠폰 | 셋 모두 | 약 80줄 | 80\~120줄 | 가치가 가장 큽니다. 문법 보강 두 건이 남았습니다 |
| 12 | 할 일 목록 | feature | 14줄 | 50줄 | 가능합니다 |
| 13 | 요청 한도 제한 | feature | 8줄 | 30줄 | 가능합니다. 축소는 사람의 가정입니다 |
| 14 | FizzBuzz | decision | 7줄 | 7줄 | 자연스럽습니다. 1부터 100까지 전부 확인합니다 |

줄 수는 손으로 센 어림입니다. 나눗셈은 1절, 온도 변환과 정렬은 6절, 쿠폰 할인은 7절, 자판기는 8절, 로그인 잠금은 11절에 전문이 있습니다. 여기서는 세 가지를 더 봅니다.

### FizzBuzz: 결정표 하나

```
decision FizzBuzz(n: N) : Word     uses Basics
unapproved

table
  | # | remainder of n by 3 | remainder of n by 5 | result     |
  | 1 | equals 0            | equals 0            | "FizzBuzz" |
  | 2 | equals 0            | more than 0         | "Fizz"     |
  | 3 | more than 0         | equals 0            | "Buzz"     |
  | 4 | more than 0         | more than 0         | text of n  |
always
  none
```

프로그램으로 쓰면 `if`의 차례를 틀리기 쉬운 문제입니다. 표에는 차례가 없고, 네 경우가 겹치지 않고 전부를 덮는다는 것을 검사기가 확인합니다.

### 스택: 값을 싣는 사건과 모음

```
entity Stack
  state : one of Ready
  items : Items (changes)

event Push(stack, item: Item)
event Pop(stack)
event Popped(stack, item: Item)
event WasEmpty(stack)
```

```
lifecycle Stack.state                        resting: Ready
  | # | in    | on   | when                        | next  | does                                                           | emits                             |
  | 1 | Ready | Push | any                         | Ready | stack.items becomes stack.items with item added at end         | nothing                           |
  | 2 | Ready | Pop  | stack.items is not empty    | Ready | stack.items becomes stack.items without last since guard       | Popped(item: last of stack.items since guard) |
  | 3 | Ready | Pop  | stack.items is empty        | Ready | nothing                                                        | WasEmpty()                        |
```

빈 스택에서 꺼내는 경우를 빠뜨릴 수 없습니다. 3행이 없으면 빈틈이고, 2행에 `since guard`가 없으면 `last of`의 근거가 없어 오류입니다. 상태가 `Ready` 하나뿐인 것은 어색한 점이어서 처음 원문은 16절에 열린 질문으로 남겼고, 소유자가 상태 없는 `feature`를 허용했습니다(결정 102). 같은 스택을 상태 없이 쓴 꼴은 8절의 `reactions` 표에 있습니다.

### 장바구니 합계: 세 단위가 함께 일합니다

계산은 `function`, 규칙은 `decision`, 담고 빼고 결제로 넘어가는 흐름은 `feature`가 맡습니다.

```
function Subtotal(lines: Lines) : Amount     uses Shop
gives
  sum of (line.unit_price times line.quantity) for line in lines

function Net(lines: Lines, coupon: Coupon) : Amount     uses Shop
gives
  Subtotal(lines: lines) - Discount(subtotal: Subtotal(lines: lines), coupon: coupon) since Discount.I1

function Total(lines: Lines, coupon: Coupon) : Amount     uses Shop
gives
  Net(lines: lines, coupon: coupon) + Shipping(net: Net(lines: lines, coupon: coupon)) since Shipping.I1, Shipping.I2
```

절을 줄여 적은 발췌입니다. 호출의 인자에는 모두 이름을 붙였습니다(결정 116. 처음 원문은 위치로 적었습니다). `Net`의 뺄셈이 음수가 되지 않는 근거는 7절의 `Discount.I1`("할인은 소계를 넘지 않는다")입니다. `Total`의 덧셈이 `Amount`의 위 한계를 넘지 않는 근거는 2절의 `Shipping.I1`(배송비는 3000 이하)과 `Shipping.I2`(순액이 50000 이상이면 배송비는 0)입니다(결정 109). `Subtotal`의 `sum of`는 `+`와 같은 의무를 지지만, 4절에서 `Amount`의 위 한계를 올린 덕분에 입력의 "선언된 전체"에서 넘치지 않으므로 `since`를 적지 않고 `audit`가 "타입으로 확인"이라고 적습니다(결정 133). 단위는 `Price`의 `KRW`와 개수 `Qty`의 곱이므로 `KRW`입니다(결정 110). 한 단위의 명제가 다른 단위의 근거가 되고, `audit`는 이 의존을 따라가 `Total`이 기대는 것을 모두 나열합니다.

이 예제가 드러내는 판정 지점은 이커머스에서 실제로 사고가 나는 자리입니다. 배송비 무료 기준은 할인 전 금액인지 할인 후 금액인지, 최소 주문 금액은 이상인지 초과인지, 원 미만은 어느 쪽으로 정리하는지입니다.

## 14. 넣지 않은 것과 goethe로 쓰지 않는 것

goethe 2는 범용 프로그래밍 언어가 아니라 명세 언어입니다. 아래는 일부러 넣지 않았습니다.

| 넣지 않은 것 | 이유 |
| --- | --- |
| `else`, `otherwise`, "그 밖의 경우" 행 | 빠뜨린 경우를 조용히 삼킵니다. 닫힌 세계의 반대입니다 |
| 처음 맞는 행을 고르는 표, 우선순위 표 | 행의 겹침을 차례로 숨깁니다 |
| 연산자 우선순위 | 읽는 사람이 머릿속으로 추론해야 합니다 |
| 순서로 뜻이 정해지는 인자 | `Transfer(100, 200)`의 어느 쪽이 무엇인지 글에 없습니다 |
| 재귀, 반복문 | 알고리즘을 적게 됩니다. 끝남도 보장되지 않습니다 |
| 글 이어 붙이기, 정규식, 부분 문자열 | 값의 세계가 걷잡을 수 없이 커지고 진술이 구현보다 길어집니다 |
| 사전(map), 위치로 원소를 짚는 산술 | 같은 이유입니다 |
| 이진 부동소수 | 같은 식이 기계마다 다른 값을 낼 수 있습니다 |
| 경계값 자동 생성 | 검사기가 지어낸 값은 사람이 정한 범위가 아닙니다 |
| 값 여럿을 허락하는 느슨한 정의 | 정의는 값 하나를 정해야 합니다 |

### goethe로 쓰지 않는 것

쓸 수 있다고 해서 써야 하는 것은 아닙니다. 진술은 구현보다 짧거나, 구현에 없는 판정을 드러낼 때만 값을 합니다.

- **구현이 한 줄인 계산.** 두 수의 덧셈은 네 줄로 쓸 수 있지만 사람이 판정할 것이 없습니다. 반올림이나 거절처럼 정할 것이 있을 때만 씁니다.
- **알고리즘.** 정렬이 무엇인지는 쓰지만 어떻게 정렬하는지는 쓰지 않습니다.
- **성능, 비용, 지연.** 지금처럼 `outside`에 적고 측정으로 관리합니다.
- **화면에 보이는 글의 모양.** 문구, 서식, 지역화는 진술하지 않습니다.
- **범위를 넘는 크기의 동작.** 정렬을 길이 4까지 확인했다면 길이 1000에 대해서는 아무 말도 하지 않은 것입니다.

## 15. 지금 문법에서 달라지는 것

기존 진술은 기계적으로 옮길 수 없습니다. 처음 원문은 "기계적으로 옮길 수 있고, 뜻이 바뀌는 곳은 타이머 하나"라고 적었지만, 저장소에 들일 때(C-38) 평가의 발견 3대로 사실에 맞게 고쳤습니다. 사람이 정하거나 다시 승인해야 하는 것과 뜻이 바뀌는 것은 다음과 같습니다.

- **수 타입의 위 한계.** 이 문서는 모든 타입에 한계를 두게 하지만(4절), 저장소의 수 타입 선언(`type … is integer`·`decimal`) 64줄(39개 파일)에는 위 한계가 있는 줄이 하나도 없습니다(평가 4.3절). 어휘는 AI가 초안을 내고 사람이 문장마다 확정하므로(결정 76), 위 한계는 이전 도구가 채우지 않고 사람이 문장마다 확정합니다. 소유자가 2026-12-04에 정한 절차(결정 128)대로, 사람이 정해야 하는 새 값(수의 위 한계, `bound` 줄, 열거할 값)은 세션이 PR 본문에 표로 초안을 내고 소유자가 확인한 뒤에만 파일에 들어갑니다.
- **효과의 자리.** 사건의 효과(`effect:` 줄)는 지금 사람이 확정하는 어휘에 있습니다. 소유자가 내보낸 사건이 다른 엔티티에 주는 효과는 어휘에 남기고, 생애 주기 대상 자신의 `(changes)` 필드를 바꾸는 갱신만 기능 파일의 행(`does` 칸)으로 옮기기로 정했습니다(결정 112). 그래서 다른 엔티티를 바꾸는 효과는 사람이 소유하는 어휘에 그대로 남습니다. 어휘 44개 파일의 `effect:` 107줄(평가 4.3절, 9절의 2) 가운데 어느 줄이 대상 자신의 필드를 바꾸는지 가르는 것은 1단계의 이전이 맡습니다(17.2).
- **`within`과 타이머의 꼴.** 타이머는 시간이 없는 사건 제약(`only after …, at most <n> in total; if broken: …`)에서 `fires <시간> after <사건>; disarmed by …; if broken: …`로 바뀝니다. 타이머는 환경이 그 시각에 사건을 넣어 준다는 가정이고, `if broken`은 남으며 타이머가 내는 사건은 `received`에 둡니다(결정 123). 지금 타이머에는 시간이 없어서 `fires` 뒤의 시간은 옮겨 올 수 없고 진술마다 사람이 정합니다(아래 "주문 접수를 옮기면"). `within`은 지금 꼴 그대로이지만(결정 88. 11절의 `L1`), 3단계부터 `check`가 그 기한을 시간으로 판정하므로 지금 통과하는 진술이 실패할 수 있습니다(17.4).
- **횟수와 타입 검사의 뜻.** 아래 표대로 횟수의 포화(3에서 멈춤)가 없어지고 타입과 한계를 검사하므로, 포화나 버려진 한계에 기대던 문장의 판정이 바뀔 수 있습니다(평가 1.13절, 4.4절).
- **해시와 승인 기록.** 진술의 글이 바뀌므로 진술 해시와 승인 해시가 바뀌고, 증거 장부는 모두 다시 만들어야 합니다. 지금 맞는 승인 기록(`prototype/place_order.approval`. 결정 93)은 무효가 되어 소유자가 다시 승인해야 합니다. 소유자가 2026-12-04에 단계마다 한 번 다시 승인하기로 정했습니다(결정 127, 17.1). 이전 PR은 이전 앞뒤의 의미 diff와 소유자가 돌릴 승인 기록 명령을 싣고, 소유자가 다시 승인하기 전까지 그 기능은 승인되지 않은 것으로 보입니다.

| 지금 | goethe 2 |
| --- | --- |
| 모든 기능이 `feature`이고 생애 주기가 하나 | `function`, `decision`, `feature` 셋. `feature`는 생애 주기 표와 `reactions` 표 가운데 하나(8절, 결정 102) |
| 사건의 인자는 인스턴스 이름뿐이고 자리로 뜻이 정해짐(첫 인자는 생애 주기 대상, `per line` 사건의 둘째는 목록 항목) | 사건이 이름 붙은 값을 실음. 적지 않은 엔티티 인자의 묶음은 문법 규칙(결정 113) |
| 정의와 함수의 호출은 위치로 인자를 줌(`all_lines_fit(order)`) | 인자에 늘 이름을 붙임(`all_lines_fit(holder: order)`, 결정 116) |
| 내보냄의 반복은 `<사건> per line` | `for every <x> in <모음>: <사건>(…)` 한 꼴. `per`는 없앰(결정 114) |
| 효과는 어휘의 사건 아래 `effect:` 한 줄(`increases by`, `decreases by`) | 다른 엔티티에 주는 효과는 그대로 어휘의 `effect:`. 대상 자신의 `(changes)` 필드는 표의 `does` 칸(결정 112) |
| 변하는 것은 상태와 증감하는 수 | `(changes)` 필드와 `becomes` |
| `policy` 절(`none`만 가능) | `decision` 단위 |
| 같은 칸의 조건은 `G`와 `not G` 둘까지 | 여러 갈래. 겹침과 빈틈을 검사 |
| `or`, 곱셈, 나눗셈, 소수 없음. `either … or`는 문법 제안 5로 평가되었고 미뤄짐(결정 89) | `either … or`, `times`, `divided by … rounded` |
| 산술이 `+`와 `-`뿐이어서 괄호 규칙이 없음 | 다른 연산을 섞으면 괄호 필수. 비교도 다른 연산(결정 117) |
| `whenever`, `exactly when`, `between … inclusive`는 있음(C-05). 쓸 수 있는 자리는 `always`, `within`의 조건, `expect`뿐(결정 62) | 10절의 낱말에 그대로 있고 자리의 제한도 이음(결정 120) |
| 횟수가 3에서 멈춤 | 정확히 셈. 줄이려면 `scale` 선언 |
| 타이머는 시간이 없는 사건 제약(`only after <사건>, at most <n> in total`)이고 개체마다 합쳐 n번. `check`의 모델에는 시계가 없음 | 걸릴 때마다 한 번. `fires <시간> after <사건>; disarmed by …; if broken: …`. 환경이 넣는 사건의 가정(결정 123) |
| 기한은 `within <n> <단위> of <사건>(<변수>): <조건>`. 단위는 `seconds`~`weeks`이고 표준형을 강제함(C-31, 결정 88, 94) | 꼴은 그대로(11절의 `L1`, 부록). 시간 창, 타이머, 범위의 `time`에도 단위를 쓰고 모든 자리에서 표준형을 강제함(결정 119) |
| 수 타입 선언(`type … is integer`·`decimal`)에서는 이름만 수로 등록하고 단위와 쉼표 뒤의 한계(`at least`, `step`)는 버림. `integer`·`decimal`이 아닌 `type` 줄은 통째로 버림. 필드의 타입에서는 종류(수, `one of`, `list of`, 엔티티 참조, 그 밖의 이름)만 읽고 쉼표 뒤(개수, `unique by`)는 버림. `decimal`도 정수로 다룸 | 타입과 한계를 검사. 위 한계를 넘으면 오류(결정 109). 중간값은 한계 없음, 단위는 단순한 규칙으로 검사(결정 110). 수 타입의 밑은 `integer` 하나이고 단위는 선택(`integer KRW`). `decimal`은 없애고, 1단계의 이전이 `decimal <단위>`를 `integer <단위>`로 옮기며 사가 오류로 올림(결정 146) |
| 엔티티 여럿과 다른 엔티티를 가리키는 필드는 있음(C-06). 개체는 범위 파일에 처음부터 있는 것만 | `created by`, `removed by`, `slots` |

### 주문 접수를 옮기면

지금의 `place_order`에서 바뀌는 줄은 열두 줄 안팎입니다. 재고 예약의 효과는 재고라는 다른 엔티티에 주는 효과이므로 어휘에 남습니다(결정 112). 행에서 바뀌는 것은 `does` 칸(`nothing`), 내보냄의 반복(`per line` 대신 `for every`, 결정 114), 정의 호출의 인자 이름(결정 116)입니다.

```
지금   event StockReserved(order, line)
         effect: stock of line.sku reserved increases by line.quantity

       | 1 | Draft | Submit | all_lines_fit(order) | AwaitingPayment | StockReserved per line, PaymentRequested |

이후   event StockReserved(order, line)
         effect: stock of line.sku reserved increases by line.quantity

       | 1 | Draft | Submit | all_lines_fit(holder: order) | AwaitingPayment | nothing | for every line in order.lines: StockReserved(line: line), PaymentRequested() |
```

`for every`가 덮는 것은 바로 뒤의 사건 하나이고, `PaymentRequested()`는 한 번 나갑니다(부록의 `emit`). `StockReserved`의 엔티티 인자 `order`는 행의 대상이어서 적지 않고, `line`은 대상과 다른 엔티티이므로 이름으로 적습니다(결정 113). 어휘의 효과에 쓰인 `increases by`는 goethe 2에서 근거를 요구합니다(결정 109). 그 의무는 펼친 꼴에서 `StockReserved`를 내보내는 행마다 지고, 그 행의 `when`(여기서는 1행의 `all_lines_fit(holder: order)`)을 근거로 봅니다(결정 135). 받는 사건에는 `effect:`가 붙지 않습니다.

그 밖에 `policy` 절이 빠지고, 갱신이 없는 행에 `nothing`이 들어가고, 타이머 `T1`을 새 꼴로 다시 적습니다. 타이머의 `if broken: drop, emit AssumptionAlert`는 그대로 남습니다(결정 123). 타이머는 뜻이 바뀌는 곳이므로 의미 diff로 귀결이 같은지 확인해야 합니다. 지금의 `T1`에는 시간이 없으므로(11절) 새 꼴의 `fires` 뒤에 올 시간은 기존 진술에서 옮겨 올 수 없습니다. 지금 진술에 있는 시간은 `L1`의 `within 35 seconds of PaymentRequested(order)` 하나입니다. 1행의 `all_lines_fit(order)`는 어휘의 정의가 주문의 줄과 재고의 필드를 읽는 것입니다. 처음 원문은 16절에 "`define`이 상태를 읽어도 되는가"를 열어 두었고, 소유자가 어휘의 `define`은 지금과 같이 인자로 받은 개체의 필드만 읽고 사건 횟수(`count of`)와 시간(`now`)은 읽지 못한다고 정했습니다(결정 103).

### 이 제안이 대체하거나 고치는 결정과 설계 문장

평가 보고서의 2.2절(발견 11)과 발견 24가 짚은 것을 옮기고, 결정 기록에서 어떻게 적었는지를 더했습니다. 결정 기록에는 결정 97의 "대체 관계"에 같은 목록이 있습니다. C-39가 소유자의 답(결정 107~130)으로 마지막 열을 고치고 행 넷을 더했고, 16.3의 답(결정 131~141)으로 행 둘을 고치고 행 하나를 더했습니다. 2026-12-05의 답(결정 144, 147)으로 `docs/work/claude-code.md` §0.4·§5.3의 행을 고치고 §2의 6의 행을 더했습니다. `docs/design.md`의 문장은 C-38이 고치지 않았고(C-22나 구현 단계가 맡습니다), 그 단계가 구현될 때 이 표대로 대체됩니다.

| 결정이나 설계 문장 | 지금 | goethe 2 | 단계 | 결정 기록 |
| --- | --- | --- | --- | --- |
| `design.md` §2 비목표 "범용 프로그래밍 언어를 대체하지 않는다. 엔티티의 생애 주기, 불변식, 정책 규칙이 대상이다" | 대상이 셋 | 계산(`function`)과 상태 없는 `feature`가 대상에 듦 | 1, 2 | 결정 97이 대체(허용은 결정 95, 상태 없는 `feature`는 결정 102) |
| `design.md` §2 비목표 "구현을 유일하게 결정하지 않는다", 결정 5(버린 대안: 구현을 유일하게 결정하는 강한 완결성) | 관찰 가능한 동작의 닫힘 | `gives`와 `ensures`의 유일 의무가 함수의 입출력을 하나로 정함. `feature`는 `delegated`로 자유를 둠 | 2, 4 | 결정 97이 함수와 결정표에서 고침. `feature`의 닫힘은 그대로 |
| `design.md` §3의 표 "사건이 다른 상태에 주는 효과는 어휘에 선언한다", §4 어휘의 "사건의 효과", §5 "사건의 효과: 어휘의 `event` 선언 아래 `effect:` 한 줄" | 어휘 | 대상 자신의 `(changes)` 필드만 행의 `does`. 다른 엔티티에 주는 효과는 어휘에 남음 | 1 | 결정 97이 대체했고 결정 112가 좁힘. 모두 `does`로 옮기는 대안은 버림 |
| 결정 9·76(어휘는 사람이 문장마다 확정) | 효과가 그 안에 있음 | 대상 자신의 필드 갱신만 기능 파일의 행으로. 다른 엔티티에 주는 효과는 어휘에 | 1 | 결정 97이 효과의 자리를 고쳤고 결정 112가 좁힘. 어휘와 범위를 사람이 문장마다 확정한다는 결정 76은 그대로. 사람이 정할 새 값의 절차는 결정 128 |
| `design.md` §3 "모든 가정은 그것이 깨졌을 때의 동작을 함께 적는다", §8 "모든 가정과 타이머에 `if broken`이 있다", §5의 타이머 꼴 | 타이머는 가정과 같은 꼴 | 시간이 있는 타이머. 환경이 그 시각에 사건을 넣는다는 가정이고 `if broken`이 남음(11절) | 3 | 결정 97의 대체를 결정 123이 되돌림. 이 설계 문장은 그대로 |
| `design.md` §6 규칙 4 "음수가 될 수 있는 뺄셈과 0이 될 수 있는 나눗셈에는 `since`" | 될 수 있는 것만 | 모든 뺄셈, 모든 나눗셈, 그리고 `+`, `times`, `increases by`(10절). 0이 아닌 리터럴로 나누면 근거가 필요 없음 | 1 | 결정 97이 대체. `+`·`times`·`increases by`는 결정 109, 리터럴 나눗셈은 결정 111 |
| `design.md` §6 규칙 6 "기능 파일에는 매크로와 별칭이 없다. 정의는 어휘에만 둔다" | 정의는 어휘 | `function`과 `decision`이 AI가 쓰는 정의 | 2 | 결정 97이 고침. 어휘의 `define`이 읽는 것은 결정 103 |
| `design.md` §6 규칙 9, 결정 3(크기) | 모든 기능 20~100줄 | `function`, `decision`은 예외(3절) | 2 | 결정 97이 고침 |
| `design.md` §13 "진술이 구현보다 뚜렷이 짧지 않은 기능에는 이 언어가 맞지 않는다" | 짧음 | "짧거나 구현에 없는 판정을 드러냄"(14절) | 2 | 결정 97이 고침 |
| 결정 62(`when` 칸에서 `whenever`, `exactly when`을 쓰지 않음. 까닭은 `G`와 `not G`의 짝) | 금지 | 자리의 제한을 이음. 표의 `when` 칸, 결정표의 칸, `define`에서 오류(10절, 부록의 `cond`와 `prop`) | 1, 2 | 결정 97이 다시 열었고 결정 120이 제한을 이음 |
| 결정 89의 3(`either A or B`는 여러 갈래 `when` 칸의 결정과 함께 다시 꺼냄) | 미룸 | 2단계에 여러 갈래와 함께 들임 | 2 | 결정 97이 대체 |
| 결정 89의 1(`next` 칸의 `same`은 변이 연산자를 칸 단위로 바꾸고 C-11에서 잰 뒤) | 미룸 | 열린 질문으로 남김 | - | 어긋나지 않음. 결정 106의 1이 합친 행의 읽기 위험을 잰 뒤로 다시 미룸 |
| `design.md` §5의 기한 꼴 `within <n> <단위> of …`, 결정 88 | `of <사건>(<변수>)`. 표준형은 `within`에서 강제 | 꼴은 그대로. 표준형을 시간을 적는 모든 자리(타이머, 범위의 `time`, 시간 창)에서 강제 | 1, 3 | 결정 119가 결정 88의 2를 넓힘(처음 원문의 11절 `after` 꼴은 C-38이 고침) |
| 결정 12(어댑터는 프로토콜 하나), C-18(조건부 보류) | 보류 | 기록 형식 2판이 검사기와 구현이 주고받는 꼴이 됨(5절) | 1 | 결정 105: C-18은 1단계가 병합된 바로 뒤에 2판 위에서 엶. 2판은 시간과 방향을 싣고 수는 가장 작은 단위의 정수(결정 125) |
| C-15·C-16(포매터, 정규 IR 해시, `migrate`, 단계 4), `design.md` §13의 "해시가 원문에 묶여 있어 문법을 바꾸면 장부 전체가 무효(P-15)" | 단계 4 | 1단계가 이전 도구와, 남는 괄호를 지우는 포매터(10절)를 요구함 | 1 | 이전의 몫과 승인 절차는 결정 127·128. 도구와 포매터의 자리는 17.2의 "먼저 정할 것" |
| C-17(`policy` 결정표, 단계 4, 선행 P-16) | 단계 4 | 2단계의 `decision`이 대신함 | 2 | 정하지 않음(17.3의 선행) |
| 결정 35(관문 B까지 동결) | 동결 | 코어 문법을 바꿈 | 1~4 | 결정 95가 예외를 둠 |
| 결정 36·43(새 세션의 평가 뒤 72시간) | 72시간 | goethe 2의 네 단계 모두에서 건너뜀 | 1~4 | 결정 98이 예외를 둠. goethe 2 밖의 문법 결정에는 그대로 |
| 결정 48~51(관문 A·B의 기준), P-07·C-11(표기 비교), 결정 89의 4 | 잴 자극이 지금 표기 | 잴 표기가 바뀜 | 2 뒤 | 결정 126: 관문 A·B의 재료(P-07, C-11, P-11)는 goethe 2 표기가 자리 잡은 뒤(적어도 2단계 뒤) 그 표기로 만듦 |
| 결정 93(주문 접수의 재승인) | 승인 기록 `place_order.approval` | 진술의 글이 바뀌어 해시가 무효, 다시 승인 | 1~4 | 결정 127: 단계마다 한 번 다시 승인. 이전 PR이 의미 diff와 승인 기록 명령을 실음. 단계 안의 PR은 옛 문법을 읽고 마지막 PR이 옛 꼴을 오류로 올림(결정 140). 승인 기록 명령은 1단계의 마지막 PR이 더하고 소유자만 돌림(결정 141) |
| 결정 99(goethe 2 구현 PR의 자동 승인) | 조건을 채운 구현 PR은 자동 병합 | 사람이 정할 새 값(수의 위 한계, `bound` 줄, 열거할 값)을 넣는 PR은 제외하고 소유자가 승인 | 1~4 | 결정 128 |
| `docs/work/claude-code.md` §0.4·§5.3(C 작업은 `site/` 말고는 playground를 고치지 않음) | playground의 `.goethe`·`.world`는 PG 작업이 고침 | 1단계의 마지막 PR(17.2의 사)에 한해 C-37이 playground의 `.goethe` 45개와 `.world` 26개를 기계적으로 옮김 | 1 | 결정 139. 책과 치트북의 원고는 들지 않고, 사의 병합 뒤 PG 작업이 고침(결정 144). 사는 검사에 필요한 곳만 고치고, playground의 `cheatsheet.json`이나 `press/test_press.py`를 고쳐야 하면 사를 열기 전에 소유자에게 물음(결정 147) |
| `docs/work/claude-code.md` §2의 6(`docs/guide-human.md`는 C-22나 P 작업이 맡음) | `guide-human.md`는 C-22나 P 작업이 고침 | 1단계의 마지막 PR(17.2의 사)이 문서 출력 검사에 필요한 `guide-human.md`의 출력 블록만 고침. 그 밖은 사 뒤의 PG 작업 | 1 | 결정 147 |
| 결정 28~33(어휘 문법 제안 `docs/proposals/vocabulary-grammar.md`) | 제안 | goethe 2가 대체. 겹치는 구문은 goethe 2를 따르고, goethe 2에 없는 것은 네 단계 뒤의 후보 | 1~4 | 결정 129. 그 제안 문서는 "대체됨" |
| 결정 106의 2(합 타입은 4단계 뒤) | 4단계 뒤 | 4단계에 들어가기 전에 발견 28·33·35와 함께 소유자에게 물음 | 4 전 | 결정 124가 고침 |
| 판 번호(`goethe-lang 2.0.0` 같은 예) | - | "goethe 2"는 문법 개정의 이름이고 판 번호와 따로임. 1단계를 병합하는 묶음이 0.3.0 | 1 | 결정 130. 1단계를 여러 PR로 나누면 마지막 단위(사)의 묶음(결정 140) |

결정 69(예시 어휘 `commerce.goethe`에 금액 필드를 두지 않음)는 이 문서의 `Shop` 어휘가 따로 있으므로 부딪히지 않습니다. 장바구니 예(13절)를 `commerce.goethe`의 대신으로 들인다면 부딪힙니다(평가 2.2절).

### 옮기는 차례

한 번에 바꾸지 않고 네 단계로 나눕니다. 첫 단계가 기존 진술을 가장 많이 건드리므로, 옮겨 주는 도구를 그 단계에서 함께 만듭니다.

| 단계 | 들어가는 것 | 쓸 수 있게 되는 예제 | 기존 진술 |
| --- | --- | --- | --- |
| 1 | 값을 싣는 사건, 범위의 `values`, `(changes)`, `does` 칸, 상태 없는 `feature`의 `reactions` 표(결정 102), 낱말 산술과 반올림, 기록 형식 2판, 위 한계와 단위의 검사와 `bound` 줄(결정 109, 110, 131~133, 138, 141), 이름의 묶음과 이름 붙은 인자(결정 113, 116), `for every` 내보냄(결정 114), 핵심 꼴(결정 115, 135), 승인 기록 명령(결정 141) | 카운터, 신호등, 자판기(2행을 1행의 부정으로 쓴 판) | 모두 옮기고 다시 검사(playground의 `.goethe`·`.world` 포함, 결정 139) |
| 2 | `function`, `decision`, `refuses`, 여러 갈래 조건, `either … or`, 펼친 꼴을 보는 명령(결정 106) | 덧셈, 나눗셈, 온도 변환, 자판기(8절의 전문) | `policy` 줄 삭제 |
| 3 | 시간, 시간 창의 횟수, 다시 걸리는 타이머, 포화 제거와 `scale` | 로그인 잠금, 요청 한도 | 타이머 다시 작성 |
| 4 | 레코드, 모음, 글의 술어, `ensures`, 개체의 생성과 삭제 | 최댓값과 정렬, 비밀번호, 스택, 장바구니 전체, 할 일 목록, FizzBuzz, 쿠폰 할인의 계산 | 추가만 있음 |

FizzBuzz와 쿠폰 할인의 계산은 처음에 2단계 줄에 있었고, 평가 반복 1바퀴의 반영(C-40)이 4단계 줄로 옮겼습니다. 쿠폰 할인(7절)은 레코드(`record Coupon`과 범위의 `records`)를, FizzBuzz(13절)는 글 타입(`Word`)과 `text of n`을 써서, 둘 다 4단계(17.5)의 할 일에 기대기 때문입니다. 문법은 바꾸지 않았습니다.

자판기는 처음에 1단계 줄에만 있었고, 평가 반복 2바퀴의 반영(C-41)이 8절의 전문 그대로를 2단계 줄로 옮기고 1단계 줄에는 8절 표의 2행의 `when`을 1행의 부정으로 쓴 판을 두었습니다. 8절의 1행과 2행의 조건(`less than price`와 `at least price`)이 `G`와 `not G`의 짝이 아니어서, 생애 주기 한 칸의 여러 갈래 조건을 확인하는 2단계에 통과하기 때문입니다(17.2와 17.3의 완료 조건). 8절의 예와 문법, 단계에 든 할 일의 자리는 바꾸지 않았습니다.

네 단계 모두 문법과 의미를 바꿉니다. 72시간 규칙은 네 단계 모두에서 건너뜁니다(결정 98. goethe 2 밖의 문법 결정에는 그대로 적용합니다). 처음 원문은 "단계마다 평가와 72시간 규칙을 거칩니다"였고, C-35가 "거칠지는 소유자가 정합니다"로 적었던 것을 이 결정에 맞췄습니다(평가의 발견 26). 구현 PR의 병합은 결정 99를 따릅니다. 단계마다의 작업 후보와, 1단계 뒤의 어댑터 프로토콜(C-18. 결정 105)과 4단계 뒤의 5단계 후보(증명 도구로의 번역. 결정 104)는 17절에 있습니다.

## 16. 정한 것과 뒤 단계 전에 정할 것

처음 원문은 열린 질문 일곱을 정하지 않은 채로 남겼습니다. 2026-12-04에 그 일곱이 정해졌고(16.1), 평가 보고서(`docs/reviews/2026-12-04-goethe-2-core-grammar.md`, C-34)의 발견 가운데 문법이나 의미를 다르게 정하는 것으로 1단계를 막던 것은 같은 날 소유자의 답으로 닫혔습니다(16.2). 그 답들이 서로 부딪히거나 답으로 정해지지 않았던 곳은 같은 날 소유자가 정했고(16.3의 첫 표), 뒤 단계 전에 정할 것은 16.3의 둘째 표에 있습니다. "발견 n"은 그 보고서의 번호이고, "A의 n"은 PR #162 본문의 질문 번호입니다.

### 16.1 정한 것: 열린 질문 일곱

(가)와 (나)는 소유자가 직접 정했고, 나머지 다섯은 소유자가 2026-11-25에 권장안대로 정하도록 프로젝트 세션에 맡겼고(결정 47의 나) 프로젝트 세션이 권장안대로 정했습니다. 그 가운데 합 타입은 소유자가 2026-12-04에 고쳤고(결정 124), 긴 칸은 소유자가 그대로 두었습니다(결정 121).

| 열린 질문 | 처음 원문이 적은 까닭 | 정한 것 | 결정 | 평가 6절의 권고와의 관계 |
| --- | --- | --- | --- | --- |
| 상태가 하나뿐인 생애 주기 | 카운터와 스택의 `Ready`는 뜻이 없는 의례입니다 | (가) 상태 없는 `feature`를 허용합니다. `lifecycle` 표와 `reactions` 표 가운데 정확히 하나를 가지고, 1단계에 넣습니다(8절) | 102 | 다릅니다. 6절의 1은 지금은 바꾸지 않기를 권고했습니다. `reactions` 표는 프로젝트 세션의 초안이고 평가를 거치지 않았습니다. C-39에서 다시 묻지 않았습니다 |
| `next` 칸의 `same` | "있던 상태 그대로"를 한 행으로 쓰려면 필요합니다. 합친 행이 읽기에 더 위험한지 재 본 적이 없습니다 | 합친 행의 읽기 위험을 잰 뒤로 미룹니다 | 106의 1 | 같은 쪽입니다(6절의 2는 결정 89의 1대로 미루기를 권고) |
| `define`이 상태를 읽어도 되는가 | 요청 한도의 창 횟수 식이 두 행에 똑같이 나옵니다. 지금 문법의 `define`은 이미 엔티티의 필드를 읽습니다(`available(stock)`, `all_lines_fit(holder)`) | (나) 어휘의 `define`은 인자로 받은 개체의 필드만 읽습니다(지금과 같습니다). 사건 횟수(`count of`)와 시간(`now`)은 읽지 못합니다 | 103 | 일부 다릅니다. 6절의 3은 `define`이 지금처럼 상태를 읽게 두되, 시간 창의 횟수를 매개변수를 받는 어휘의 `define`으로 이름 붙이기를 권고했습니다 |
| 합 타입 | 쿠폰이 정률이면 정액 금액 필드는 쓰이지 않는데도 값을 채워야 합니다 | 4단계에 들어가기 전에 발견 28·33·35와 함께 소유자에게 묻습니다. 처음에는 4단계 뒤에 검토하기로 정했습니다 | 106의 2, 124 | 가까워졌습니다. 6절의 4는 4단계(레코드) 전에 정하기를 권고했고, 결정 124가 묻는 때를 4단계 전으로 옮겼습니다 |
| 모음에서 하나를 고르는 식 | 장바구니에서 특정 상품의 줄을 빼려면 "조건에 맞는 유일한 원소"를 가리키는 식이 필요합니다 | 4단계에 들어갈 때 소유자에게 묻습니다 | 106의 5 | 6절의 5는 4단계에서 고르는 식보다 거르는 식을 먼저 두고, 고르는 식이 꼭 필요하면 `since`로 존재와 유일을 보이게 하기를 권고했습니다 |
| 긴 칸의 줄바꿈 | 값을 여럿 싣는 `emits` 칸은 한 줄에 담기지 않습니다 | 문법을 바꾸지 않습니다. 행은 한 줄을 유지하고, 조판과 포매터가 접어 보입니다 | 106의 3, 121 | 다릅니다. 6절의 6과 발견 15는 1단계 전에 칸 안의 줄바꿈 규칙을 정하기를 권고했고, 소유자가 그 권고를 버렸습니다(결정 121) |
| 펼친 꼴을 보는 명령 | 2절의 다섯째 원칙을 사람이 확인하려면 검사기가 판정하는 핵심 꼴을 보여 주는 명령이 있어야 합니다 | 2단계에 넣습니다 | 106의 4 | 명령은 같은 쪽입니다(6절의 7은 명령을 2단계에). 핵의 IR은 발견 10의 권고대로 8절에 적었습니다(결정 115) |

### 16.2 정한 것: 1단계를 막던 것

소유자(이진하)가 2026-12-04에 아래 모두에 답했고, C-39가 그 답을 이 문서에 넣었습니다. "1단계를 막는 것"이 소유자의 답으로 닫히는 것이 1단계(C-37)의 넷째 시작 조건이고(결정 101, 17.2), C-39의 병합으로 찹니다. "평가의 권고와의 관계" 열의 "권고대로"는 평가 보고서의 권고(A)를 그대로 따랐다는 뜻입니다. 버린 대안은 결정 기록마다 적었습니다.

| 항목 | 정한 것 | 평가의 권고와의 관계 | 결정 |
| --- | --- | --- | --- |
| 발견 1 | 전수의 대상을 "열거한 값"(입력), "도달한 값"(상태), "선언된 전체"(타입)로 이름 붙여 가르고, 겹침·빈틈, 타입의 한계, `since`가 어느 위에서인지를 `audit`가 문장마다 적습니다. 경계 보고를 범위의 레코드 값(`coupon.minimum`)까지 넓힙니다. 9절 `audit`의 예의 `Won` 줄을 고쳤습니다(7, 9, 12절) | 권고대로 | 107 |
| 발견 2 | 위 한계를 넘는 것은 오류이고, `+`, `times`, `increases by`에도 `since`가 필요합니다. 범위의 `bound <엔티티>.<필드>: up to <n>` 줄이 `(changes)` 수 필드를 줄이고, 사람의 가정으로 `audit`에 오릅니다(10, 12절) | 권고대로 | 109 |
| 발견 4 | 내보낸 사건이 다른 엔티티에 주는 효과는 어휘에 남고, 대상 자신의 `(changes)` 필드만 `does`로 갑니다(5, 8, 15절) | 권고대로. 모든 효과를 `does`에 두고 검사기가 확인하는 대안은 버림 | 112 |
| 발견 5 | 이름의 암묵 묶음을 문법 규칙으로 적고, 그 밖의 꼴은 오류입니다(8절의 표) | 권고대로 | 113 |
| 발견 6 | `since`는 인용한 문장이 성립하는 모든 값에서 연산이 안전하다는 뜻이고, 탐색으로 대신하면 `audit`가 그렇게 적습니다. 결정표의 `since guard`는 그 행의 칸 모두이고, `when`이 없거나 `always`인 자리에서는 오류입니다(10절) | 권고대로 | 111 |
| 발견 7 | 중간값에는 한계가 없고, 한계는 담는 자리(필드, 내보낸 값, 결과, 인자)에서만 봅니다. 단위는 단순한 규칙으로 검사합니다. 같은 단위끼리만 더하고 빼고 견주고, 곱하고 나눌 때 한쪽(리터럴이나 개수)에 단위가 없으면 다른 쪽의 단위를 이어받고, 같은 단위끼리 나누면 단위 없는 수가 되며, 그 밖의 조합은 `as <단위>`로 결과의 단위를 적습니다. 6절의 온도와 7절의 쿠폰 예를 이 규칙으로 고쳤습니다(4, 6, 7, 10절) | 중간값은 권고대로. 단위의 규칙은 평가가 정하지 않은 것을 소유자가 정함. 단위를 이름표로만 두는 대안과 복합 단위를 계산하는 대안은 버림 | 110 |
| 발견 8 | `for every`가 같은 필드에 여러 번 닿으면 `increases by`와 `decreases by`끼리만 더하고, `becomes`가 섞이면 오류입니다. 반복은 `for every` 한 꼴이고 `per`는 없앱니다. 내보냄은 `for every line in order.lines: StockReserved(line: line)`으로 적습니다(8, 15절, 부록) | 권고대로. `per`만 두는 대안과 두 꼴을 다 두는 대안은 버림 | 114 |
| 발견 9 | 기록 형식 2판은 시간(`t`)과 방향(`dir`)을 싣고, 수는 가장 작은 단위로 센 정수로 싣습니다(5절) | 권고대로(단위 정수 쪽). 수를 글로 싣는 대안과 시간·방향을 3단계의 3판에 미루는 대안은 버림 | 125 |
| 발견 10 | 핵심 꼴의 IR을 지금 이 문서에 적었습니다(8절의 "핵심 꼴로 펼치기"). 행 하나가 "이전 상태를 읽는 조건 하나, 동시에 일어나는 갱신의 묶음, 이전 상태로 셈한 내보냄의 목록, 다음 상태"로 펼쳐지고, `reactions` 표와 `for every`의 펼침도 적었습니다 | 권고대로 | 115 |
| 발견 12 | 관문 A·B의 재료(표기 비교 P-07·C-11, 형성 연구 P-11)는 goethe 2 표기가 자리 잡은 뒤(적어도 2단계 뒤) 그 표기로 만듭니다. 작업 문서의 세 작업에 선행으로 적었습니다 | 평가는 권고하지 않고 소유자에게 넘김 | 126 |
| 발견 13 | 함수, 결정표, 받는 사건의 값이 쓰는 타입에 `values`(또는 `records`, `texts`, `lists`)가 없으면 오류입니다(12절) | 권고대로. 경고로 두는 대안은 버림 | 108 |
| 발견 15와 열린 질문 6 | 결정 106의 3을 유지합니다. 행은 한 줄이고 조판과 포매터가 접어 보이며, 문법에 줄바꿈을 두지 않습니다 | 권고와 다름. 칸 안의 줄바꿈 규칙은 버림 | 121 |
| 7절 표: `ensures`의 증거 줄(발견 29) | `ensures`는 증거 줄이 없는 정의입니다. 2절의 표를 고쳤습니다(2, 6절) | 권고대로(정의로 둠). 발견 29의 나머지(후보 공간과 "범위 부족")는 4단계 전(16.3) | 122 |
| 7절 표: 11절 로그인의 `Unlock`(발견 30) | 타이머는 환경이 그 시각에 사건을 넣는다는 가정이고, `if broken`을 유지하며 타이머의 사건은 `received`에 둡니다. 11절의 예를 고쳤습니다 | 권고대로. 발견 30의 나머지(같은 시각의 차례, 눈금)는 3단계 전(16.3) | 123 |
| 7절 표: 리터럴로 나누는 나눗셈 | 0이 아닌 리터럴로 나누면 `since`가 필요 없고, 리터럴 0으로 나누면 오류입니다(10절) | 평가는 어긋남만 적음 | 111 |
| 7절 표: 호출의 위치 인자 | 함수와 어휘 정의의 호출에서도 인자에 늘 이름을 붙이고, 위치 인자는 없습니다. 본문의 예와 부록 문법을 고쳤고, 지금 어휘의 호출을 옮기는 일을 1단계의 이전에 넣었습니다(17.2) | 평가는 어긋남만 적음. 타입이 다를 때만 위치를 허락하는 대안과 호출에서 위치를 허락하는 대안은 버림 | 116 |
| 7절 표: 비교 둘레의 괄호 | 비교도 "다른 연산"입니다. 산술과 비교, 비교와 `and`·`either … or`를 섞으면 괄호가 필수이고, 없으면 오류입니다(10절) | 발견 23(표준형이 하나가 아님) 가운데 이 부분을 정함 | 117 |
| 7절 표: 2절의 `Shipping` | 결정표와 함수의 선택 규칙을 강제합니다. 식 하나만 살피는 결정표는 오류이고, 2절의 `Shipping`을 함수로 고쳤습니다(2, 7절) | 발견 23 가운데 선택 규칙 부분을 정함. 권고로만 두는 대안과 두 표기를 다 허락하는 대안은 버림 | 118 |
| 7절 표: 9절 `audit`의 예 | 발견 1의 답대로 입력의 열거한 값과 상태의 도달한 값을 나눠 적었습니다(9절) | 발견 1 | 107 |
| A의 3 | 결정 88의 2의 표준형을 시간을 적는 모든 자리(`within`, 타이머의 `fires`, 범위의 `time step`·`horizon`, 시간 창)에서 강제합니다. `now - 60 seconds`를 `now - 1 minutes`로 고쳤습니다(11절) | 평가 밖 | 119 |
| A의 4 | 결정 62의 자리 제한을 잇습니다. `whenever`, `exactly when`, `between`은 명제를 적는 자리(`always`, `within`의 조건, `expect`, `requires`)에만 오고, 표의 `when` 칸, 결정표의 칸, `define`에서는 오류입니다(10절, 부록) | 평가 밖 | 120 |
| A의 8 | 이전 PR은 이전 앞뒤의 의미 diff와 소유자가 돌릴 승인 기록 명령을 싣습니다. 소유자는 단계마다 한 번 다시 승인하고, 그 전까지 기능은 승인되지 않은 것으로 보입니다(15절, 17.1) | 평가 밖. 네 단계 뒤에 한 번 승인하는 대안과 동치이면 도구가 해시를 옮기는 대안은 버림 | 127 |
| A의 9 | 뜻이 같은 기계적인 이전은 어휘·범위·예시 파일을 포함해 세션이 합니다. 사람이 정할 새 값(수의 위 한계, `bound` 줄, 열거할 값)은 도구가 채우지 않고, 세션이 PR 본문에 표로 초안을 내며 소유자가 확인한 뒤에만 파일에 들어갑니다. 그런 PR은 결정 99의 자동 병합에서 빠지고 소유자가 승인합니다(15절, 17.1, 17.2) | 평가 밖. 발견 3과 9절의 1은 위 한계를 이전 도구가 채우지 말라고 적었고, 그대로입니다 | 128 |
| A의 11 | goethe 2가 어휘 문법 제안(`docs/proposals/vocabulary-grammar.md`, 결정 28~33)을 대체합니다. 겹치는 구문은 goethe 2를 따르고, 그 제안 문서는 "대체됨"이 되며, goethe 2에 없는 것은 네 단계 뒤의 후보로 남습니다 | 평가 밖 | 129 |
| A의 12 | "goethe 2"는 문법 개정의 이름이고 판 번호와 따로입니다. 1단계를 병합하는 묶음이 가운데 자리를 올려 0.3.0이 되고, 뒤의 깨는 변경도 가운데 자리를 올립니다. 9절의 `goethe-lang 2.0.0`을 고쳤고, 기록 형식 2판의 `"v": 2`는 형식의 번호이므로 그대로입니다 | 평가 밖 | 130 |

### 16.3 답이 정하지 않았던 것과 뒤 단계 전에 정할 것

**정한 것: 소유자의 답으로 정해지지 않았던 것.** 16.2의 답들이 서로 부딪히거나 답이 정하지 않았던 곳입니다. C-39는 고르지 않고 "읽기나 권고"를 적어 두었고, 소유자(이진하)가 2026-12-04 19시 40분쯤(KST) 프로젝트 세션의 대화에서 선택지로 직접 답해 열일곱 모두를 그 읽기나 권고대로 정했습니다(결정 131~141). 1, 2, 3, 5, 12, 13은 하나씩 물어 정했고 버린 대안은 결정 기록에 있으며, 나머지는 묶어서 물었습니다. 이 열일곱 가운데 권고와 다르게 정한 것은 없습니다. 1단계(C-37)는 이 표대로 구현합니다. 표의 6절 온도 예(`+ 32`, `degC`)는 그 뒤 결정 143으로 0.1도를 한 단위로 하는 타입으로 바뀌어, 지금은 `+ 320`과 `decidegC`입니다. 표를 넣은 C-39의 PR이 새로 낸 질문 둘은 2026-12-05에 정해졌고 9와 13의 행에 적었습니다. 9에 걸린 `step`이 1보다 작은 타입은 소유자가 그 PR의 권고와 다르게 오류로 정했고(결정 143), 13에 걸린 책과 치트북의 원고는 소유자가 2026-11-25에 맡긴 대로 프로젝트 세션이 권고대로 정했습니다(결정 144). 그 둘을 넣으며 그 PR이 낸 질문 여섯도 같은 날 정해졌습니다. 정수가 아닌 `step`·한계·리터럴·반올림 단위는 오류이고(결정 145), `decimal`은 없애 `integer <단위>`로 적으며(결정 146, 권고와 다르게 정함), 원고의 범위와 C-37의 멈추는 때는 권고대로입니다(결정 147).

| # | 정해지지 않았던 것 | 정한 것 | 결정 |
| --- | --- | --- | --- |
| 1 | 단위 없는 리터럴을 단위 있는 값에 더하거나 견주거나 담는 경우(`net less than 50000`, `credit becomes 0`, 6절의 `+ 32`). 결정 110은 더하기·빼기·비교를 같은 단위끼리로 정했고, 리터럴의 단위는 정하지 않았습니다 | 리터럴은 더하고 빼고 견주고 담는 상대의 단위를 받습니다. 곱하고 나눌 때 리터럴은 "단위 없는 쪽"입니다 | 131 |
| 2 | `as`가 이미 정해진 단위(6절의 `degC`)를 다른 단위로 바꿔 붙여도 되는지 | 허락합니다. `as`가 붙은 식은 판별 질문의 대상입니다(단위를 바꾸는 곳은 사람이 판정할 자리입니다) | 132 |
| 3 | 타입의 한계만으로 안전한 연산의 근거를 무엇으로 적는지(13절 `Subtotal`의 `sum of`, 6절 온도의 `+`). 결정 109는 근거를 요구하고, 결정 111의 뜻("인용한 문장이 성립하는 모든 값에서 안전")으로는 인용할 문장이 없습니다 | "선언된 전체"에서 안전하면 `since`를 적지 않아도 되고, `audit`가 "타입으로 확인"이라고 적습니다 | 133 |
| 4 | 결정 109와 110을 함께 읽는 법. 담는 자리에 닿지 않는 중간의 `+`·`times`(`when` 칸의 `machine.credit + coin`)에 근거가 필요한지, `sum of`가 `+`와 같은 의무를 지는지 | 근거는 담는 자리에 닿는 식에만 필요하고(10절), `sum of`는 `+`와 같은 의무를 집니다 | 133 |
| 5 | 선택 규칙의 부딪힘. "갈래가 다섯을 넘으면 결정표"와 "식 하나만 살피는 결정표는 오류"(결정 118)가 함께 서면, 식 하나에 갈래가 여섯 이상인 규칙은 어느 쪽으로도 쓸 수 없습니다 | 오류를 "식 하나만 살피고 행이 다섯 이하인 결정표"로 좁힙니다. 식 하나에 갈래가 여섯 이상인 규칙은 결정표로 씁니다 | 134 |
| 6 | `does`가 대상 밖의 필드를 갱신할 수 있는지, 받는 사건에 어휘의 `effect:`가 붙을 수 있는지, 같은 필드를 `does`와 어휘의 효과가 함께 바꿀 때. 결정 112는 내보낸 사건의 효과와 대상 자신의 필드만 정했습니다 | `does`는 대상의 `(changes)` 필드만, 어휘의 `effect:`는 내보내는 사건에만 두고, 한 전이에서 같은 필드를 둘이 함께 바꾸면 오류입니다 | 135 |
| 7 | 어휘의 효과가 `does`와 같은 갱신 묶음에 들어가 이전 상태를 읽는지(8절의 "핵심 꼴로 펼치기") | 들어가고 이전 상태를 읽습니다. 지금 검사기도 효과를 행의 처리와 함께 적용합니다 | 135 |
| 8 | 어휘의 효과에 쓰인 `increases by`(15절의 재고 예약)가 무엇을 근거로 인용하는지. 결정 109는 근거를 요구하지만 어휘의 효과에는 행의 `guard`가 없습니다 | 효과의 한계 의무는 펼친 꼴에서 그 사건을 내보내는 행마다 지고, 그 행의 `when`을 근거로 봅니다 | 135 |
| 9 | `step`이 1이 아닌 타입(8절 `Won`의 `step 100`)과 `step` 없는 타입(`Coin`)의 "가장 작은 단위", 그리고 2판의 `t`의 단위(결정 125) | 단위의 1(원)을 가장 작은 단위로 하고 `step`과 상관없이 셉니다. `t`는 지금 운영 로그처럼 초입니다. `step`이 1보다 작은 수 타입은 결정 136이 적지 않았고, 2026-12-05에 오류로 정해졌습니다(결정 143, 5절). `step`은 1 이상의 정수입니다(결정 145) | 136, 143, 145 |
| 10 | `is empty`, `contains`, `is one of`, `between` 같은 술어를 괄호 규칙(결정 117)에서 비교처럼 다루는지 | 비교처럼 다룹니다. 부록은 이대로 적었습니다 | 137 |
| 11 | 함수 `gives`의 `when` 갈래가 결정 120의 어느 쪽인지(명제를 적는 자리인지, 표의 `when` 칸과 같은지) | 표의 `when` 칸과 같이 `whenever`, `exactly when`, `between`을 오류로 둡니다 | 137 |
| 12 | `bound`로 줄인 한계를 탐색이 넘을 때의 뜻(결정 109는 줄을 두는 것만 정함) | 범위의 끝으로 보고 그 자리에서 탐색을 끊고 `audit`에 올립니다. 발견 28(범위의 끝이 내는 거짓 통과)과 함께 4단계 전에 다시 봅니다 | 138 |
| 13 | goethe-playground의 `.goethe` 45개와 `.world` 26개를 결정 128의 "세션이 하는 기계적인 이전"에 넣는지. C 작업은 `site/` 말고는 playground를 고치지 않고(작업 문서 §0.4), playground의 PR과 함께 열지 않습니다(§5.1의 7) | 넣습니다. 1단계의 마지막 PR(17.2의 사)에 한해 소유자가 C 작업이 playground의 이 파일들을 고치는 것을 허락합니다(C-31 때의 결정 88의 6처럼). 책과 치트북의 원고는 이 결정이 다루지 않았고, 2026-12-05에 1단계의 사가 병합된 뒤 PG 작업으로 고친다고 정해졌습니다(결정 144, 17.1). 사는 검사에 필요한 곳(`docs/guide-human.md`의 출력 블록, `docs/cheatsheet.md`의 상자와 `검사:` 줄)만 고치고, playground의 `cheatsheet.json`이나 `press/test_press.py`를 고쳐야 하면 사를 열기 전에 소유자에게 묻습니다(결정 147) | 139, 144, 147 |
| 14 | 한 단계 안에서 옛 문법을 계속 읽는지 | 한 단계 안의 PR들은 옛 문법을 계속 읽고 기존 파일의 판정을 바꾸지 않으며, 단계의 마지막 PR이 옛 꼴을 오류로 올립니다(17.2의 PR 나눔) | 140 |
| 15 | 타입의 한계를 읽고 검사하는 일을 1단계에 넣는지(15절 표에 없음) | 결정 109(위 한계를 넘으면 오류)와 결정 128(위 한계를 소유자가 확인)이 1단계의 이전에 걸리므로 1단계에 넣습니다 | 141 |
| 16 | 결정 127의 "승인 기록 명령". 지금 검사기에는 승인 기록을 쓰는 명령이 없고, 승인 기록은 사람이 손으로 씁니다(`docs/guide-human.md` 7절) | 1단계의 마지막 PR(17.2의 사)이 소유자만 돌리는 명령(승인한 사람과 답한 질문 수를 받아 지금 해시로 기록을 쓰는 것)을 더하고, 세션은 그 명령을 돌리지 않습니다(`docs/guide-ai.md` §8의 금지된 수리 `write-approval`) | 141 |
| 17 | 1단계를 여러 PR로 나눌 때(17.2의 "PR 나눔과 차례") 결정 130의 "1단계를 병합하는 묶음"이 어느 묶음인지. 앞 단위들이 따로 묶이면 0.3.0 전에 끝자리 판이 나옵니다 | 기존 파일의 판정을 바꾸는 마지막 단위(사)의 조각만 `(가운데)`로 적고, 앞 단위는 `(끝자리)`로 적습니다. 프로젝트 세션이 앞 단위들을 묶지 않고 사와 함께 묶을 수도 있습니다 | 140 |

**뒤 단계 전에 정할 것.** 평가 8절의 나눔을 따릅니다. 평가가 선별하지 않은 발견(16~23, 25, 27~33, 35)은 C-39가 고치지 않았습니다. 다만 소유자가 "7절 표의 어긋남"에 답하면서 발견 23, 29, 30의 일부가 정해졌습니다(16.2).

| 언제 | 발견 | 평가의 권고 |
| --- | --- | --- |
| 1단계를 구현하면서 | 16(새 구문의 변이 연산자와 경계값이 범위에 없을 때 사라지는 질문), 17("이전 값" 행의 질문), 21(`audit`의 목록에서 빠지는 것 가운데 수 필드 상한과 정량의 구분. 정량의 이름은 결정 107이, 수 필드를 줄이는 줄은 결정 109가 정함) | `does`와 내보낸 값의 변이 연산자를 1단계에, 질문의 입력을 타입에서 찾고, 질문이 가지 않은 칸을 보고합니다(5절) |
| 2단계를 구현하면서 | 18(다른 단위의 명제 인용), 19(결정표와 갈래의 공허함), 20(거절의 전파와 `requires`의 두 뜻), 22(작은 타입은 전체를 쓸지), 23의 나머지(선택 규칙과 비교 둘레의 괄호는 결정 117·118이 정함) | 보고서 1.9절, 1.16절, 8절 |
| 단계와 상관없이 | 25(범위의 경계값 후보를 검사기가 초안으로 내는 길), 27(핵 평가기와 차분 시험) | 보고서 8절 |
| 3단계 전 | 30의 나머지(같은 시각에 오는 사건과 기한의 평가 차례, 시간의 눈금과 끝을 `audit`에 올리는 것. 누가 내는지와 `if broken`은 결정 123이 정함), 31(포화 제거), 32(`scale`의 건전성) | 보고서 1.12~1.14절 |
| 4단계 전 | 28(범위의 끝이 내는 거짓 통과. 치명이므로 4단계를 열기 전에 반드시), 29의 나머지(`ensures`의 후보 공간과 "범위 부족". 정의로 둔다는 것은 결정 122가 정함), 33(개체의 생성과 삭제), 34(합 타입. 결정 124대로 28·33·35와 함께 소유자에게 물음), 35(고르는 식) | 보고서 1.10절, 1.11절, 1.15절, 6절 |

발견 24와 26은 결정 97과 98로, 발견 3, 11, 14는 C-38의 고침으로, 1단계를 막던 발견 1, 2, 4~10, 12, 13, 15와 7절 표의 어긋남 일곱은 C-39가 넣은 소유자의 답(결정 107~130)으로 닫혔습니다.

### 이 문서가 기대는 것

이 문서도 스스로의 신뢰 목록을 적어 둡니다.

- 예제와 문법은 검사기로 돌려 보지 않았습니다. 줄 수는 손으로 센 어림입니다.
- "지금 문법"의 서술은 처음에 프로젝트에 동기화된 문서를 보고 썼고, 저장소에 들이면서 `main`의 `8d359b9`(`docs/design.md`, `docs/cheatsheet.md`, `docs/guide-ai.md`, 검사기 코드)와 대조해 고쳤습니다. `whenever`, `exactly when`, `between … inclusive`(C-05)와 `within`의 시간 단위(C-31)는 이미 들어가 있고, `either … or`는 미뤄져 있습니다(결정 89). 대조는 글을 읽어서 했고, 검사기로 돌려 본 것은 아닙니다.
- 낱말 연산자가 AI의 작성 정확도를 높인다는 직접 근거는 찾지 못했습니다. 찾은 근거는 타입 검사와 오류 피드백이 더 큰 변수라는 쪽입니다.
- 한 행의 식이 이전 값을 읽는다는 규칙을 사람이 얼마나 자주 잘못 읽는지는 재 본 적이 없습니다.
- 작은 범위의 전수 확인이 결함 대부분을 잡는다는 근거는 자료 구조 실험에서 나왔습니다. 시간 창이나 이커머스 규칙에 그대로 옮겨진다는 보장은 없습니다.

### 다음 단계

- [x] 새 세션이 이 제안을 비판적으로 평가했습니다. 2026-12-04의 소유자 결정으로 72시간 규칙은 건너뛰고, 평가는 이 문서를 들이는 일과 동시에 했습니다. 보고서는 `docs/reviews/2026-12-04-goethe-2-core-grammar.md`(C-34)이고, 첨부된 원문(917줄)을 평가했습니다. 그 발견 가운데 오류를 고치는 것은 프로젝트 세션이 고르고 소유자의 결정과 함께 C-38이 반영했습니다(이 문서 머리의 "반영", 결정 95~106). 문법이나 의미를 다르게 정하는 발견은 16.2에 소유자의 답이 있습니다.
- [x] 예제 14개를 지금 검사기로 돌려 막히는 곳을 실제 오류 메시지로 확인했습니다. 다른 세션이 동시에 했고, 보고서는 `docs/reviews/2026-12-04-simple-features.md`(C-36)입니다.
- [x] 소유자가 이 설계대로 가기로 정했습니다(2026-12-04, 결정 95~97). 처음 원문의 열린 질문 일곱은 16.1대로 정해졌습니다.
- [x] 이 문서를 저장소의 제안 문서로 옮기고(C-35), 첫 단계의 작업을 작업 문서(`docs/work/claude-code.md`의 상태 표)에 올렸습니다(C-37). 단계마다의 작업 후보는 17절에 있습니다.
- [x] 소유자가 16.2의 "1단계를 막는 것"에 답했고(2026-12-04), C-39가 그 답과 핵심 꼴의 IR을 이 문서에 넣었습니다(결정 107~130). 1단계(C-37)의 넷째 시작 조건이 C-39의 병합으로 찹니다.
- [x] 소유자가 16.3의 "소유자의 답으로 정해지지 않은 것" 열일곱을 그 읽기나 권고대로 정했고(2026-12-04), C-39의 PR이 이어서 그 답을 이 문서에 넣었습니다(결정 131~141). 그 PR이 적은 읽기 셋은 프로젝트 세션이 받아들였습니다(결정 142). 그 PR이 새로 낸 질문 둘(결정 143, 144)과 그 둘을 넣으며 낸 질문 여섯(결정 145~147)도 2026-12-05에 정해졌습니다.

## 17. 구현 단계 (작업 후보)

15절의 네 단계를 작업 후보로 정리했습니다. 저장소에 들일 때(C-35) 덧붙인 절이고, 설계는 바꾸지 않았습니다. 평가를 반영할 때(C-38) 소유자의 결정(결정 99, 101~105)과 프로젝트 세션이 정한 것(결정 106)을 단계에 넣었고, 4단계 뒤의 5단계 후보와 어댑터 프로토콜의 차례(17.6)를 더했습니다. 소유자의 답을 넣을 때(C-39) 결정 107~130을 단계에 넣고, 1단계를 세션 하나에 PR 하나인 단위로 나눠 차례를 정했습니다(17.2의 "PR 나눔과 차례"). 같은 PR이 이어서 16.3의 답(결정 131~141)을 넣었습니다. 작업 문서(`docs/work/claude-code.md`)의 상태 표에는 1단계만 C-37로 올렸고, 2~4단계는 번호 없는 후보입니다. 파일의 수는 `main`의 `8d359b9`에서 센 어림입니다. "읽기"라고 적은 것은 이 절을 쓴 세션의 읽기이고 정해진 것이 아닙니다.

### 17.1 네 단계에 공통인 것

- **기존 진술과 장부.** 진술 해시와 승인 해시는 파일의 글로 셉니다(`prototype/goethe_lang/ledger.py`). 그래서 글을 옮겨 쓰는 단계마다 두 해시가 바뀌고, 그 진술에 쌓인 증거는 무효가 되어 `check`, `test`, `monitor`를 다시 돌려 다시 얻어야 합니다. 지금 맞는 승인 기록 셋(`prototype/place_order.approval`, `docs/language/examples/ch13/share_basket.approval`, 시험 자료 `tests/fixtures/c20_approved.approval`)은 맞지 않게 됩니다. 시험 자료 `c20_changed.approval`(낡은 승인)과 `c20_bad_record.approval`(꼴이 틀린 기록)은 처음부터 맞지 않게 만든 것이므로, 옮긴 뒤에도 같은 실패가 나는지 확인합니다. 사람이 쓰는 기록이므로 세션이 고치지 않고 다시 승인을 청합니다(`docs/guide-ai.md` §8의 금지된 수리 `write-approval`). 결정 93의 승인 기록도 단계마다 맞지 않게 되므로 소유자가 다시 승인해야 합니다(15절 첫머리).
- **다시 승인하는 절차(결정 127).** 소유자는 단계마다 한 번 다시 승인합니다. 기존 진술을 옮기는 PR은 진술마다 이전 앞뒤의 의미 diff와, 소유자가 돌릴 승인 기록 명령을 본문에 싣습니다. 소유자가 다시 승인하기 전까지 그 기능은 `audit`에서 승인되지 않은 것으로 보입니다. 뜻이 같다는 이유로 도구가 해시를 옮기지 않습니다. 지금은 승인 기록을 쓰는 명령이 없으므로, 1단계의 마지막 PR(17.2의 사)이 소유자만 돌리는 명령을 더합니다. 승인한 사람과 답한 판별 질문의 수를 받아 지금 해시로 승인 기록을 쓰는 명령이고, 세션은 그 명령을 돌리지 않습니다(결정 141, `docs/guide-ai.md` §8의 `write-approval`).
- **구현 PR의 병합.** goethe 2의 구현 PR(검사기·문법 PR과 기존 진술을 옮기는 PR을 포함)은 결정 47의 세 조건을 채우면 프로젝트 세션이 소유자에게 묻지 않고 병합을 승인합니다. 다만 기존 진술의 뜻이 바뀐 것으로 보이는데(뜻의 `diff`가 동치가 아님) 본문에 설명이 없으면 병합하지 않고 소유자에게 보고합니다(결정 99). 사람이 정할 새 값(수의 위 한계, `bound` 줄, 열거할 값)을 파일에 넣는 PR은 자동 병합에서 빠지고 소유자가 승인합니다(결정 128).
- **사람의 영역.** 예시의 어휘·범위 파일과 기능 파일의 `examples`·`approved:` 줄은 작업 문서 §2의 4가 세션이 고치지 않는 자리로 둡니다. 어휘와 범위는 AI가 초안을 내고 사람이 문장마다 확정합니다(결정 76). 소유자가 2026-12-04에, 뜻이 같은 기계적인 이전은 어휘·범위·예시 파일을 포함해 세션이 한다고 정했습니다(결정 128). 이것이 goethe 2의 이전에서 작업 문서 §2의 4에 대한 예외입니다. 사람이 정할 새 값(수의 위 한계, `bound` 줄, 열거할 값)은 도구가 채우지 않고, 세션이 PR 본문에 표로 초안을 내며 소유자가 확인한 뒤에만 파일에 들어갑니다. 승인 기록과 `approved:` 줄은 여전히 소유자가 씁니다(결정 127).
- **goethe-playground.** 빌드가 검사기의 원본을 복사해 쓰고, 틀 견본(`goethe-playground/frames/`)과 연구 자료(`goethe-playground/research/`)에 `.goethe` 45개와 `.world` 26개가 있으며, 책과 치트북의 원고가 지금 문법을 가르칩니다. C 작업은 `site/`를 다시 찍는 것 말고는 playground를 고치지 않으므로(작업 문서 §0.4, §5.3), 단계마다 짝이 되는 PG 작업을 두거나 C-31 때처럼(결정 88의 6) 소유자가 범위를 허락해야 합니다. 소유자가 2026-12-04에 playground의 `.goethe` 45개와 `.world` 26개를 결정 128의 기계적인 이전에 넣고, 1단계의 마지막 PR(17.2의 사)에 한해 C-37이 그 파일들을 고치는 것을 허락했습니다(결정 139). 1단계를 병합한 뒤 따로 PG 작업으로 옮기는 대안은 버렸습니다. 책과 치트북의 원고는 이 허락에 들지 않고, 1단계의 사가 병합된 뒤 PG 작업으로 고칩니다(결정 144). 소유자가 2026-11-25에 맡긴 대로 프로젝트 세션이 2026-12-05에 C-39의 PR의 권장안대로 정했고, 2단계 뒤로 미루는 대안은 버렸습니다. 책의 원고는 goethe-lang의 `docs/guide-human.md`이고 치트북의 원고는 `docs/cheatsheet.md`입니다. playground의 `manuscript/`에는 그 둘을 찍는 조판 지시서(`imposition.json`, `cheatsheet.json`)와 책의 새 글(`frontmatter.md`, `reading.md`, `brief.md`, `workshop.md`), 문답 도판의 데이터(`qa.json`)가 있고, `lessons/`의 `lesson.json`은 예제 진술에 거는 치환을 갖습니다. 사의 PR도 `scripts/check.sh --full`이 통과해야 합니다(17.2의 완료 조건). 그런데 문서 출력 검사는 `docs/guide-human.md`의 출력 블록을 `prototype/`에서 돌려 보고, playground의 빌드는 치트북의 상자마다 주문 접수 예시에 넣고 `check`를 돌려 상자 뒤의 `검사:` 줄과 견주며 다르면 멈춥니다. 그래서 사가 옛 꼴을 오류로 올리고 예시를 옮기면 이 둘이 맞지 않게 될 수 있습니다. 그래서 프로젝트 세션이 2026-12-05에 C-39의 PR의 권고대로 정했습니다(결정 147). 결정 144는 goethe-lang의 두 원고와 playground의 `manuscript/`·`lessons/`를 모두 덮고, 1단계에서는 치트북도 사 뒤의 PG 작업이 고칩니다. 사의 PR은 원고에서 검사를 통과시키는 데 꼭 필요한 곳(`docs/guide-human.md`의 출력 블록, 치트북의 상자와 `검사:` 줄)만 고치고, 가르치는 글을 고쳐 쓰는 일은 사 뒤의 PG 작업이 합니다. 그러다 playground의 파일(`manuscript/cheatsheet.json`, `press/test_press.py`의 행 고정)을 고쳐야 하면 결정 139의 허락 밖이므로, 사의 PR을 열기 전에 소유자에게 묻습니다. playground의 PR과는 함께 열지 않습니다(작업 문서 §5.1의 7).
- **문서.** 동작을 바꾼 단계가 함께 고치는 문서는 `docs/guide-ai.md`(§4, §5, §7, §8의 생성 구간, §10), README, `prototype/demo_output.txt`, 치트북 `docs/cheatsheet.md`, 언어 안내서 `docs/language/`(빠른 검사의 `lang-guide`가 예를 검사기로 돌립니다)입니다. 다만 1단계에서 치트북은 결정 144의 "치트북의 원고"이므로 사 뒤의 PG 작업이 고치고, 사는 검사에 필요한 상자와 `검사:` 줄만 고칩니다(결정 147, 위 goethe-playground). `docs/design.md`, `docs/guide-human.md`, `docs/decisions.md`는 C-22나 P 작업이 맡습니다(작업 문서 §2의 6). 다만 `docs/guide-human.md`는 결정 144의 "책의 원고"이므로 1단계에서는 사 뒤의 PG 작업이 goethe 2로 고치고, 사는 문서 출력 검사에 필요한 출력 블록만 고칩니다(결정 147. 작업 문서 §2의 6에 대한 사의 예외).
- **옛 문법(결정 140).** 한 단계 안의 PR들은 옛 문법을 계속 읽고 기존 파일의 판정을 바꾸지 않으며, 단계의 마지막 PR이 옛 꼴을 오류로 올립니다(17.2의 "PR 나눔과 차례"). 결정 127(단계마다 한 번 다시 승인)에 맞춘 것입니다.
- **판 번호(결정 130).** "goethe 2"는 문법 개정의 이름이고 판 번호와 따로입니다. 1단계를 병합하는 묶음이 가운데 자리를 올려 goethe-lang 0.3.0이 되고, 뒤 단계의 깨는 변경도 가운데 자리를 올립니다. 단계를 여러 PR로 나누면 기존 파일의 판정을 바꾸는 마지막 PR의 조각만 `## 모듈: goethe-lang (가운데)`로 적고, 앞 PR들은 `(끝자리)`로 적습니다. 프로젝트 세션은 앞 PR들을 따로 묶지 않고 마지막 PR과 함께 묶을 수도 있습니다(결정 140).

### 17.2 1단계: 값을 싣는 사건과 `does` 칸 (C-37)

- **할 일.**
  1. 시험을 먼저 씁니다. 아래 2~9의 구문과 진단을 단위 시험과 적합성 사례(이름은 `c37-`로 시작)로 고정하고, 고치기 전에 실패하는 것을 봅니다.
  2. 핵심 꼴: 8절의 "핵심 꼴로 펼치기"대로 전이(조건, 갱신 묶음, 내보냄 목록, 다음 상태)의 IR을 먼저 짓고, 1단계의 모델을 그 위에 짓습니다(결정 115). 지금 문법의 표와 효과도 이 IR로 펼쳐 지금과 같은 판정을 내게 합니다.
  3. 어휘: 사건의 이름 붙은 값(`event Insert(machine, coin: Coin)`), 필드의 `(changes)`, 사건 아래 `effect:` 줄을 내보낸 사건이 다른 엔티티에 주는 효과로 좁힘(결정 112). `does`는 대상의 `(changes)` 필드만 갱신하고, `effect:`는 내보내는 사건에만 붙으며, 한 전이에서 같은 필드를 `does`와 효과가 함께 바꾸면 오류입니다(결정 135). 타입의 한계를 읽고 검사합니다. 위 한계를 넘는 것은 오류이고(결정 109), `step`이 1보다 작은 수 타입도 오류입니다(결정 143). `step`과 한계는 정수이고, 정수가 아닌 `step`(`step 2.5`)과 한계(`between 0.5 and 10`)는 오류입니다(결정 145). 수 타입의 밑은 `integer` 하나이고 단위는 그 뒤에 선택으로 붙습니다(`integer KRW`, 결정 146). `decimal`은 단계 안에서는 지금처럼 읽고, 사가 오류로 올립니다(결정 140, 146). 15절 표에는 한계를 읽는 단계가 없었지만, 결정 109와 결정 128이 위 한계를 1단계의 이전에 두므로 1단계에 넣습니다(결정 141).
  4. 생애 주기 표의 `does` 칸(7칸), 갱신 세 낱말(`becomes`, `increases by`, `decreases by`), 한 행의 식은 모두 이전 값을 읽는다는 규칙, 같은 필드를 한 행에서 두 번 갱신하면 오류, `for every` 안의 합산(결정 114). `emits` 칸에서 사건의 값을 이름으로 싣는 것(`ChangeGiven(amount: …)`)과 내보냄의 `for every`(`per`는 없앰, 결정 114). 이름의 묶음 규칙과 그 밖의 묶음의 오류(결정 113).
  5. 상태 없는 `feature`의 `reactions` 표(결정 102, 8절): `feature`가 `lifecycle` 표와 `reactions` 표 가운데 정확히 하나를 가지는지, `reactions` 표의 칸(번호, `on`, `when`, `does`, `emits`), 네 끝(처리, `ignored`, `impossible since`, `handled by`), 받는 사건마다 행이 있는지, `when` 갈래의 겹침과 빈틈, 상태 필드가 없는 엔티티. 이 구문은 프로젝트 세션의 초안이고 평가를 거치지 않았습니다.
  6. 어휘의 `define`이 인자로 받은 개체의 필드만 읽는지의 확인. `count of`와 `now`를 읽으면 오류입니다(결정 103). 그리고 새 꼴의 어휘에서 `define`의 고리(자기 자신을 부르거나 서로 부르는 정의)를 읽을 때 오류로 막습니다. 쓰이지 않는 정의의 고리도 막습니다. 14절은 재귀를 넣지 않은 것으로 두고 6절은 `function`에 재귀가 없다고 적지만, 이 할 일에는 어휘의 `define`의 고리를 확인하는 일이 없었고, 지금 검사기는 탐색이 고리를 평가할 때 RecursionError로 멈추고, 쓰이지 않는 정의도 탐색이 평가하는 경우가 있습니다(언제 멈추는지는 `docs/reviews/2026-12-06-review-loop-2.md`의 3절). 이 확인은 평가 반복 2바퀴의 반영(C-41)이 더했고, 아래 "PR 나눔과 차례"의 다에는 들지 않으며, 다가 병합된 뒤 검사기 쪽 반영으로 따로 합니다. 이 확인도 위 1의 시험과 아래 완료 조건에 들므로, 1단계를 마치는 사의 PR보다 먼저 들어와야 합니다.
  7. 식: 낱말 산술과 반올림(`times`, `divided by … rounded <방향> to <단위>`, `remainder of`, `larger of`, `smaller of`, 단위가 붙은 `integer`와 `step`), 10절의 괄호 규칙과 비교 둘레의 괄호(결정 117), 단위의 규칙과 `as`(결정 110), 리터럴이 상대의 단위를 받는 것(결정 131), `as`로 단위를 바꿔 붙이는 것과 그 식을 판별 질문의 대상으로 삼는 것(결정 132), 식 안의 정수가 아닌 리터럴(`times 1.8`)과 정수가 아닌 반올림 단위(`rounded half up to 0.1`)를 오류로 보고 분수 배는 정수 곱과 리터럴 나눗셈으로 적는 것(결정 145), 단위의 규칙이 단위가 붙은 `integer`에 그대로 적용되고 단위가 없는 `integer`는 단위 없는 수인 것(결정 146), 중간값은 한계 없이 담는 자리에서만 한계를 보는 것(결정 110), 위험한 연산의 `since`와 `+`·`times`·`increases by`·`sum of`의 근거(결정 109, 133), 어휘의 효과의 근거를 내보내는 행의 `when`으로 보는 것(결정 135), 선언된 전체에서 안전한 연산의 "타입으로 확인"(결정 133), `since`의 뜻과 `since guard`, 리터럴 나눗셈(결정 111), 호출 인자의 이름(결정 116), 시간의 표준형을 지금 시간을 적는 자리에서 강제하는 것(결정 119. 타이머와 시간 창은 3단계), 자리 제한(결정 120, 137), 술어를 괄호 규칙에서 비교처럼 다루는 것(결정 137).
  8. 범위 파일: `values`(와 `all`), 처음 상태의 인스턴스 줄과 들어올 값의 분리, `values`가 없을 때의 오류(결정 108), `bound` 줄과 그 `audit` 표시(결정 109), `bound`로 줄인 한계를 넘는 탐색을 범위의 끝으로 끊고 `audit`에 올리는 것(결정 138). `audit`가 문장마다 전수의 셋(열거한 값, 도달한 값, 선언된 전체)을 적는 것(결정 107, 9절의 예), 근거 없이 타입으로 확인한 연산을 "타입으로 확인"으로 적는 것(결정 133), 경계 보고를 범위의 레코드 값까지 넓히는 것.
  9. 기록 형식 2판: `{"v": 2, "seq": …, "t": …, "dir": …, "event": …, "args": {…}}`. 수는 가장 작은 단위로 센 정수입니다(결정 125). 가장 작은 단위는 단위의 1이고 `step`과 상관없이 세며, `t`는 초입니다(결정 136). `step`이 1보다 작은 수 타입은 오류이므로(결정 143) 예외가 없습니다. 어댑터 프로토콜(C-18)이 이 2판 위에서 1단계 병합 바로 뒤에 열립니다(결정 105). `monitor`가 이 꼴을 읽고, 구현 대조(`test --impl`)의 접점(지금은 `docs/guide-ai.md` §7의 `handle(사건, 인스턴스)`)이 사건의 값을 받게 합니다. 지금 로그 꼴(`t`, `dir`, `event`, 대상 이름)도 17.1의 "옛 문법"(결정 140)대로 1단계 안에서는 계속 읽고, 마지막 단위(사)가 옛 꼴을 오류로 올립니다.
  10. 이전 도구: 지금 문법의 어휘, 기능, 범위, 로그를 1단계의 꼴로 옮기는 도구(자리의 권고는 `goethe-lang/tools/`)와 그 시험. 기계적으로 옮기는 것은 대상 자신의 필드를 바꾸는 `effect:` → 행의 `does`(다른 엔티티에 주는 효과는 어휘에 남김, 결정 112), 사건 인자의 이름, 효과가 바꾸는 필드의 `(changes)`, 갱신 없는 행의 `nothing`, `per line` → `for every`(결정 114), 정의 호출의 위치 인자 → 이름 붙은 인자(결정 116), 비교 둘레의 괄호(결정 117), 수 타입의 `decimal <단위>` → `integer <단위>`(결정 146), 범위 파일의 `values`와 처음 상태, 로그의 키입니다. 도구가 옮길 수 없는 것은 지어내지 않고 멈춰 사람에게 넘깁니다. 4단계 C-16의 `migrate`와의 관계는 정해지지 않았습니다. 기계적으로 옮겨지지 않아 할 일로 따로 두는 것은 다음과 같습니다(15절 첫머리).
     - 사람이 정할 새 값: 수 타입 선언의 위 한계(지금 어휘의 수 타입 선언 64줄에는 위 한계가 없습니다), `bound` 줄, 새로 열거할 값. 도구가 채우지 않고, 세션이 PR 본문에 표로 초안을 내고 소유자가 확인한 뒤에만 파일에 넣습니다. 그 PR은 결정 99의 자동 병합에서 빠집니다(결정 128).
     - 효과의 자리: 다른 엔티티에 주는 효과는 어휘에 남고, 대상 자신의 필드를 바꾸는 효과만 행으로 옮겨 갑니다(결정 112). 어느 쪽인지 도구가 가르지 못하는 줄은 사람에게 넘깁니다.
     - `within`과 타이머의 꼴: `within`은 꼴이 그대로이고(11절), 타이머는 3단계에 시간을 얻으므로 그때 사람이 진술마다 시간을 정합니다(17.4). 1단계에서는 타이머와 `count of`를 지금 꼴 그대로 둡니다.
     - 횟수와 타입 검사의 뜻: 횟수 포화가 없어지고(3단계) 타입의 한계를 검사하면, 지금 통과하는 진술이 실패할 수 있습니다. 옮기기 전과 뒤의 `check` 결과를 진술마다 대조합니다.
     - 해시와 승인 기록: 글이 바뀌므로 진술 해시와 승인 해시, 결정 93의 승인 기록이 무효가 되고, 소유자가 단계마다 한 번 다시 승인합니다(결정 127, 17.1).
  11. 기존 파일을 옮깁니다. `.goethe` 195개(goethe-lang 150, playground 45), `.world` 66개(playground 26 포함. playground의 두 가지는 결정 139대로 사의 PR에서만), `.jsonl` 18개, 구현(`prototype/`의 `*_service*.py` 아홉, `tests/fixtures/`와 `docs/language/examples/`의 구현), `demo_output.txt`. 어휘의 정의 호출을 이름 붙은 인자로 옮기는 일이 여기에 듭니다(결정 116). 바뀐 적합성 사례(지금 222개)의 기대 출력을 `--bless`로 맞추고 사례마다 이유를 적습니다. 기록인 글(`CHANGELOG.md`, `docs/reviews/`, `decisions.md`, 측정 기록)은 옮기지 않습니다.
  12. 17.1의 문서를 고칩니다.
- **선행(시작 조건 넷, 결정 101).** 넷이 모두 채워진 뒤에 엽니다.
  1. PR #162(C-35, 이 문서를 들인 PR)의 병합. 채워졌습니다.
  2. PR #160의 병합. 채워졌습니다.
  3. 이 평가를 반영한 PR(C-38)의 병합. 채워졌습니다.
  4. 평가의 "1단계 전에 고칠 것" 가운데 소유자에게 남긴 설계 변경의 발견이 소유자의 답으로 닫힌 것(16.2). 소유자가 2026-12-04에 답했고, C-39의 병합으로 찹니다.

  playground의 PR(지금 열린 PG-08a, PR #158 따위)과 함께 열지 않습니다.
- **먼저 정할 것.** 16.2의 "1단계를 막는 것"은 소유자의 답으로 닫혔고, 16.3의 "소유자의 답으로 정해지지 않은 것"(1~17)도 소유자가 정했습니다(결정 131~141). 남은 것은 이 절을 쓸 때 적은 것 가운데 둘입니다. 이전 도구의 자리(C-16의 `migrate`와의 관계)와, `examples`의 `trace`에서 값을 싣는 사건과 펼친 꼴의 시나리오를 어떻게 적을지(부록은 `examples`의 꼴이 지금과 같다고 적습니다)입니다. 둘은 그것을 쓰는 단위(바와 라)의 PR이 정해 본문에 적습니다. 뒤의 것은 라의 PR이 정했고 8절 "핵심 꼴로 펼치기"의 끝에 적었습니다. C-39의 PR이 새로 낸 질문 둘은 2026-12-05에 정해졌고(결정 143, 144), 그 둘이 정하지 않은 곳(정수가 아닌 `step`·한계·리터럴·반올림 단위, `decimal`이라는 낱말, 결정 144의 원고의 범위, C-37의 멈추는 때)도 같은 날 정해졌습니다(결정 145~147). 그래서 가의 PR은 C-39의 병합 뒤에 열 수 있습니다.
- **PR 나눔과 차례.** 1단계는 크므로 세션 하나가 PR 하나를 맡는 단위 일곱으로 나눕니다. 다시 승인은 단계마다 한 번이므로(결정 127, 140), 가부터 바까지는 옛 문법을 계속 읽고 기존 파일의 판정과 적합성 사례의 기대 출력을 바꾸지 않습니다. 기존 진술의 글과 판정이 바뀌는 것은 마지막 사뿐입니다. 차례는 가부터 사까지이고, 다와 라는 나를 함께 기대므로 나 뒤에 갑니다.

  | 단위 | 들어가는 것 | 기존 파일 |
  | --- | --- | --- |
  | 가. 핵심 꼴 | 위 2. 지금 문법을 IR로 펼쳐 판정을 그 위로 옮김. 출력은 바뀌지 않음 | 그대로 |
  | 나. 식, 단위, 한계 | 위 3의 타입 한계, 7. 새 식은 새 꼴의 파일에서만 받음 | 그대로 |
  | 다. 어휘와 범위의 새 꼴 | 위 3, 6, 8. 6의 `define` 고리 확인은 빼고 다 뒤에 따로 | 그대로 |
  | 라. 표의 새 꼴 | 위 4, 5. 이름의 묶음, `does`, 내보냄의 값과 `for every`, `reactions` | 그대로 |
  | 마. 기록 형식 2판과 구현 접점 | 위 9 | 그대로(옛 로그도 읽음) |
  | 바. 이전 도구 | 위 10. 도구와 그 시험만 들이고 저장소의 파일에는 돌리지 않음 | 그대로 |
  | 사. 전환 | 옛 꼴을 오류로 올림(결정 140. `decimal`도 오류로 올림, 결정 146), 위 11과 12, 소유자가 확인한 새 값, 이전 앞뒤의 의미 diff, 소유자만 돌리는 승인 기록 명령과 그 시험(결정 141), playground의 `.goethe`·`.world`의 이전(결정 139), `site/` 다시 찍기, 조각 `## 모듈: goethe-lang (가운데)`(0.3.0, 결정 130, 140)와 `## 모듈: goethe-playground` | 모두 옮김(playground 포함). 결정 99의 자동 병합에서 빠짐(결정 128) |

  사가 너무 크면 어휘와 범위의 새 값(소유자의 확인이 필요한 것)을 먼저 PR로 내고 확인을 받은 뒤 전환을 내는 둘로 나눌 수 있습니다. 그때도 다시 승인은 마지막 PR 한 번이고, playground의 `.goethe`·`.world`의 고침(새 값 포함)과 승인 기록 명령은 결정 139와 141의 "마지막 PR"대로 전환을 내는 마지막 PR에만 둡니다(읽기).
- **맡는 파일의 어림.** 검사기 `prototype/goethe_lang/`의 거의 전부(`syntax.py`, `ir.py`, `expr.py`, `model.py`, `closure.py`, `explore.py`, `impl.py`, `implhost.py`, `monitor.py`, `diff.py`, `questions.py`, `lint.py`, `fmt.py`, `registry.py`의 goethe-lang 구역), `tests/`의 새 시험과 지금 문법을 박은 시험, `tests/conformance/`, `tests/fixtures/`, `prototype/`의 예시와 구현과 시연, `docs/language/`의 예시와 원고와 `examples/manifest.json`, `goethe-lang/tools/`의 이전 도구, 17.1의 문서, 다시 찍은 `goethe-playground/site/`, 사의 PR에서만 playground의 `.goethe`(`frames/`, `research/`)와 `.world`(결정 139), 사의 PR에서만 검사에 필요한 `docs/guide-human.md`의 출력 블록과 `docs/cheatsheet.md`의 상자와 `검사:` 줄(결정 147).
- **기존 진술과 장부.** 저장소의 모든 진술의 글이 바뀌므로 17.1대로 증거가 무효가 되고 지금 맞는 승인 기록 셋이 맞지 않게 됩니다. 옮기기 전과 뒤의 진술마다 `diff`가 동치로 보는지(그러려면 `diff`가 옛 쪽을 읽어야 합니다)와 `check`, `test`의 통과와 실패가 그대로인지를 사의 PR에 적습니다. 판별 질문의 수가 바뀌면 그것도 적습니다(승인의 몫이 바뀌는 일이므로). `policy` 절은 2단계에서 지우게 되어 있지만 그때 해시가 다시 바뀌므로, 1단계에서 함께 지우면 다시 승인하는 일을 한 번으로 줄일 수 있습니다(읽기).
- **완료 조건.**
  - 위 1의 시험이 고치기 전에는 실패하고 고친 뒤에는 통과합니다.
  - 펼친 꼴의 단위 시험이 있고, 가의 PR에서 지금 문법의 모든 적합성 사례가 IR 위에서 같은 출력을 냅니다.
  - 13절의 카운터와 신호등, 그리고 8절의 자판기에서 2행의 `when`을 1행의 부정(`not ((machine.credit + coin) less than price)`)으로 바꾼 판을 1단계 꼴로 쓴 진술이 `check`를 통과하고, 8절의 "이전 값" 규칙을 보이는 행별 시나리오가 적합성 사례에 있습니다. 8절의 전문 그대로는 1행과 2행의 조건(`less than price`와 `at least price`)이 `G`와 `not G`의 짝이 아니어서, 여러 갈래 조건의 확인이 들어오는 2단계의 완료 조건(17.3)으로 옮겼습니다(평가 반복 2바퀴의 반영, C-41). 1단계에는 생애 주기 표의 이 확인을 바꾸는 할 일이 없어(`reactions` 표의 `when` 갈래는 위 5), 생애 주기 표의 닫힘 검사는 지금처럼 한쪽이 다른 쪽의 `not`인 짝만 받습니다.
  - 이전 도구를 저장소의 지금 파일에 돌리면 커밋한 새 파일이 나오고, 사람이 손댄 차이는 PR에 목록으로 있습니다.
  - 저장소의 진술, 범위, 로그가 1단계 꼴입니다(기록인 글은 뺍니다). 옮긴 진술마다 위 "기존 진술과 장부"의 대조가 PR에 있습니다.
  - 사람이 정할 새 값의 표와 소유자의 확인이 PR에 있습니다(결정 128). 이전 앞뒤의 의미 diff와 소유자가 돌릴 승인 기록 명령이 PR에 있고, 그 명령은 사의 PR이 더한 것입니다(결정 127, 141).
  - playground의 `.goethe`·`.world`가 1단계 꼴이고, 그 고침은 사의 PR에만 있습니다(결정 139).
  - 바뀐 기대 출력과 그 이유, 다시 승인할 기록이 PR에 있습니다. 문서 출력 검사, `guide-ai.md` §8의 표와 레지스트리의 일치, 언어 안내서의 검사, `scripts/check.sh --full`이 통과합니다.

### 17.3 2단계: `function`, `decision`, 여러 갈래 (후보)

- **할 일.** `function`(`requires`, `gives`, `when` 갈래, `refuses`, `always`)과 `decision`(결정표, `any`)을 읽고 펼친 핵심 꼴로 판정하기(2절의 다섯째 원칙). 범위가 열거한 값으로 갈래와 행의 겹침과 빈틈을 확인하기(7절, 결정 107). 결정표와 함수의 선택 규칙의 강제(식 하나만 살피고 행이 다섯 이하인 결정표는 오류, 결정 118, 134). 함수 호출의 `requires`와 `since` 확인, 재귀가 없는지 확인. `feature`가 함수와 결정을 부르는 것(반대 방향은 오류). 생애 주기 한 칸의 여러 갈래(`G`와 `not G` 제한을 풀고 정확히 한 행만 맞는지 확인). `either … or`와 괄호 규칙. 경계를 한 군데씩 바꾸는 변이 연산자(`at most`와 `at least` 따위)로 판별 질문 뽑기. `test --impl`, `diff`, `audit`이 새 단위를 다루게 하기. 기존 진술의 `policy` 줄 지우기.
- **선행.** 1단계의 병합. `policy` 결정표의 C-17과 그 사양 P-16(지금 단계 4)과 겹치므로 둘을 이 단계가 맡을지 정해야 합니다.
- **맡는 파일의 어림.** 검사기의 구문, IR, 평가, 닫힘, 판별 질문, 구현 대조, `diff`, 감사, 레지스트리와 새 단위의 모듈. 새 예시(덧셈, 나눗셈, 온도 변환)의 자리(`prototype/`이나 다른 폴더)는 정해지지 않았습니다. 17.1의 문서.
- **기존 진술과 장부.** `policy` 줄만 지웁니다(1단계에서 함께 지웠으면 없음). 지우면 해시가 바뀌어 17.1의 일이 다시 생깁니다.
- **완료 조건.** 2단계까지의 구문만 씁니다. 예제와 사례가 쓰는 어휘와 범위에도 레코드와 글(`record`, 글 타입, 범위의 `records`·`texts`)을 두지 않습니다. 1절의 나눗셈과 6절의 온도 변환이 `check`를 통과합니다. 레코드와 글이 없는 결정표의 겹침과 빈틈, 그리고 `refused` 갈래를 빠뜨린 것을 검사기가 잡는 적합성 사례가 있습니다. 8절의 자판기 전문 그대로(1행과 2행의 조건이 `less than price`와 `at least price`)가 `check`를 통과합니다. 2절의 함수 `Shipping`이 `check`를 통과하고, 같은 규칙을 식 하나만 살피는 결정표로 쓰면 오류로 잡는 적합성 사례가 있습니다(결정 118). 식 하나에 갈래가 여섯인 규칙을 결정표로 쓰면 통과하는 적합성 사례도 있습니다(결정 134). `scripts/check.sh --full`이 통과합니다. 7절의 쿠폰 할인과 13절의 FizzBuzz, 7절 표의 두 실수의 사례는 레코드나 글을 쓰므로 4단계의 완료 조건으로 옮겼습니다(평가 반복 1바퀴의 반영, C-40). 8절의 자판기 전문은 처음에 1단계의 완료 조건에 있었고, 두 조건이 `G`와 `not G`의 짝이 아니어서 평가 반복 2바퀴의 반영(C-41)이 이 단계로 옮겼습니다(17.2의 완료 조건).

### 17.4 3단계: 시간, 다시 걸리는 타이머, 포화 제거 (후보)

- **할 일.** 탐색 모델에 시계 두기(범위의 `time step`, `horizon`). 새 타이머(`fires <시간> after <사건>; disarmed by …; if broken: …`, 걸릴 때마다 다시 걸림). 타이머는 환경이 그 시각에 사건을 넣는다는 가정이고 그 사건은 `received`에 둡니다(결정 123). 시간의 표준형을 타이머, 범위의 `time`, 시간 창에서 강제하기(결정 119). `check`가 `within`의 기한을 시간으로 판정하기(지금은 `monitor`만 봅니다). 시간 창의 횟수(`count of … at time …`). 횟수 포화(`CAP = 3`)를 없애고 범위의 `scale` 선언과 그 `audit` 표시. `monitor`와 `diff`를 새 타이머에 맞추기.
- **선행.** 2단계의 병합(15절의 차례). 16.3의 "뒤 단계 전에 정할 것" 가운데 3단계 전의 것(같은 시각의 차례, 눈금).
- **맡는 파일의 어림.** `model.py`, `explore.py`, `monitor.py`, `diff.py`, `syntax.py`, `evidence.py`, `registry.py`, 범위 파일의 읽기, 17.1의 문서.
- **기존 진술과 장부.** 타이머가 있는 진술은 모두 타이머를 다시 씁니다. 지금 타이머에는 시간이 없어서 `fires` 뒤의 시간을 기존 진술에서 옮겨 올 수 없으므로, 진술마다 사람이 시간을 정해야 합니다(15절 첫머리. 처음 원문의 "기계적으로 옮길 수 있다"는 C-38이 고쳤습니다). 포화가 없어지고 `check`가 기한을 시간으로 보면, 지금 통과하는 진술이 실패할 수 있습니다(예: 평가 `docs/reviews/2026-11-28-proposals-grammar-2-5.md`의 발견 2, `lend_book`의 L1과 A3). 탐색할 상태가 크게 늘 수 있으니 시간을 재어 PR에 적습니다. 17.1의 재승인이 다시 생깁니다.
- **완료 조건.** 11절의 로그인 잠금과 13절의 요청 한도가 `check`를 통과합니다. 두 번째 잠금에 타이머가 다시 걸리는 사례, 창의 끝(`more than`과 `at least`)이 갈리는 사례, `scale`이 `audit`에 올라오는 사례가 있습니다. 옮긴 진술마다 `diff`의 결과를 사람이 검토한 기록이 PR에 있습니다. `scripts/check.sh --full`이 통과합니다.

### 17.5 4단계: 레코드, 모음, 글, `ensures`, 개체의 생성과 삭제 (후보)

- **할 일.** `record`, 크기 한계가 있는 `list of`·`set of`, 모음과 글의 낱말(10절), `ensures`와 존재·유일의 의무, "범위 부족" 보고, `created by`·`removed by`와 `new`·`gone` 행, 범위의 `texts`·`records`·`lists`·`slots`, 범위의 끝(scope edge)과 그 `audit` 표시, 범위가 열거하지 않은 경계값의 보고(12절).
- **선행.** 3단계의 병합. 16.3의 "뒤 단계 전에 정할 것" 가운데 4단계 전의 것(발견 28은 4단계를 열기 전에 반드시). 모음에서 조건에 맞는 유일한 원소를 고르는 식은 4단계에 들어갈 때 소유자에게 묻습니다(결정 106의 5). 합 타입은 4단계에 들어가기 전에 발견 28·33·35와 함께 소유자에게 묻습니다(결정 124가 결정 106의 2의 "4단계 뒤"를 고쳤습니다). `bound`로 줄인 한계를 넘는 탐색을 범위의 끝으로 보는 것(결정 138)도 그때 발견 28과 함께 다시 봅니다.
- **맡는 파일의 어림.** 검사기의 구문, IR, 평가, 탐색, 감사, 레지스트리, 범위 파일의 읽기, 17.1의 문서.
- **기존 진술과 장부.** 15절은 "추가만 있음"이라고 적습니다. 다만 지금 어휘는 목록의 항목을 엔티티로 적으므로(`entity Line`과 `lines : list of Line, at least 1 item, unique by sku`), 이것을 `record`로 바꿀지에 따라 어휘가 바뀔 수 있습니다(읽기).
- **완료 조건.** 6절의 정렬, 13절의 최댓값, 비밀번호 규칙, 스택, 할 일 목록, 장바구니 전체, 7절의 쿠폰 할인, 13절의 FizzBuzz가 `check`를 통과합니다. 7절 표의 두 실수(겹침과 빈틈)를 검사기가 잡는 적합성 사례가 있습니다. `ensures`의 성질이 약해 결과가 둘 이상인 것과 범위가 모자란 것을 구별해 보고하는 사례, 범위의 끝이 `audit`에 올라오는 사례가 있습니다. `scripts/check.sh --full`이 통과합니다.

### 17.6 네 단계 뒤와 바깥의 차례

- **어댑터 프로토콜(C-18).** goethe 2의 1단계가 병합된 바로 뒤에, 기록 형식 2판 위에서 엽니다(결정 105). 이 결정이 C-18의 시작 조건을 채웁니다. 2단계와 동시에 갈 수 있는지는 정하지 않았습니다.
- **5단계 후보: 증명 도구로의 번역.** 4단계 뒤에 `proved`를 위해 진술을 증명 도구(SMT나 Lean)로 옮기는 일을 5단계 후보로 둡니다(결정 104). 그때까지 가장 강한 증거는 `checked`입니다. 상태 표에 행이 없습니다.
- **관문 A·B의 재료.** 표기 비교(P-07, C-11)와 형성 연구(P-11)의 재료는 goethe 2 표기가 자리 잡은 뒤(적어도 2단계 뒤) 그 표기로 만듭니다(결정 126). 작업 문서의 세 작업에 선행으로 적었습니다.
- **어휘 문법 제안.** goethe 2가 대체했습니다(결정 129). `docs/proposals/vocabulary-grammar.md`는 "대체됨"이고, 겹치는 구문은 goethe 2를 따르며, goethe 2에 없는 것은 네 단계 뒤의 후보입니다.
- **진짜 소수 타입(후보).** 소수점이 있는 값(고정소수점)을 담는 타입을 네 단계 뒤의 후보로 둡니다. `decimal`이라는 낱말은 이 타입을 위해 비워 두었습니다(결정 146). 그때까지 단위의 1보다 잘게 재는 양은 더 작은 단위의 `integer` 타입으로 선언합니다(결정 143). 상태 표에 행이 없습니다.
- **72시간 규칙.** goethe 2의 네 단계 모두에서 건너뜁니다. goethe 2 밖의 문법 결정에는 그대로 적용됩니다(결정 98).

### 17.7 네 단계 어디에도 적혀 있지 않은 것

9절의 `audit` 보고의 꼴(문장마다 기대는 가정, 위임, 축소, 범위의 끝, 경계, 검사기를 모으고 단위 사이의 의존을 따라 올리는 것)은 15절의 네 단계 가운데 어디에 드는지 적혀 있지 않습니다. "펼친 꼴을 보는 명령"은 2단계에 넣기로 정했습니다(결정 106의 4, 15절 표). 의존의 전파가 처음 필요한 곳은 단위가 서로를 `since`로 인용하는 2단계이고, 축소와 범위의 끝은 3·4단계에 생깁니다(읽기).

## 부록: 문법 요약

본문의 문법을 한곳에 모은 요약이고, 검사기에서 뽑은 것이 아니라 손으로 쓴 것입니다. `{ }`는 0번 이상 반복, `[ ]`는 생략 가능, `|`는 둘 중 하나입니다. 따옴표 안의 `|`는 표의 칸 구분자입니다.

처음 원문의 요약은 본문의 예제 여럿과 지금 진술 대부분을 읽지 못했습니다(평가의 발견 14와 7절의 표). 저장소에 들일 때(C-38) 본문의 규칙과 예제, 지금 문법이 이미 받는 꼴을 읽도록 고쳤습니다. 고친 곳은 끝이 `when` 칸 없이 오는 행, 뺄셈과 `first of`·`last of`·`without`에 붙는 `since`, `count of <사건>(<인자>)`와 기간, `<엔티티> of <경로>` 조회, 근거가 여럿인 `impossible since`, `sum of … where`, 모음, 결정표와 생애 주기 표의 머리 행, 값만 쓴 결정표 칸, 타입 한계의 `one of`, 상태 없는 `feature`의 `reactions` 표(결정 102)입니다. 두 뜻 가운데 하나를 골라야 고칠 수 있는 것(리터럴로 나누는 나눗셈의 `since` 면제, 호출의 위치 인자, 비교 둘레의 괄호, `ensures`의 증거 줄)은 고치지 않았고 16.2에 남겼습니다.

소유자의 답을 넣을 때(C-39) 그 넷과 함께 다음을 고쳤습니다. 호출의 인자는 모두 이름을 붙이고(`call`, 결정 116), 조건(`cond`)과 명제(`prop`)를 갈라 `whenever`, `exactly when`, `between`이 명제를 적는 자리에만 오게 했으며(결정 120), 비교는 항(`term`)끼리만 견주고 `and`·`either … or`의 짝은 괄호나 호출이어야 하게 했습니다(결정 117). 식 뒤의 `as <단위>`(결정 110), 내보냄의 `for every`와 `per`의 제거(결정 114), 타이머의 `if broken`(결정 123), 범위의 `bound` 줄(결정 109), 사건 아래의 `effect:` 줄(결정 112)을 더했고, 처음 요약이 쓰고 정의하지 않은 `params`와 `Type`을 적었습니다. 고친 뒤 본문의 예제(1·2·4~8·11~13·15절의 코드 블록)를 이 요약으로 손으로 읽어 보았습니다. 16.3의 답(결정 131~141)은 술어와 함수의 `when` 갈래(결정 137)를 빼면 문법이 아니라 검사기의 규칙이어서 이 요약을 바꾸지 않았습니다. `step`이 1보다 작은 수 타입을 오류로 본 결정 143과 수를 정수로 둔 결정 145는 검사기의 규칙이어서 `limit`의 `"step" N`을 그대로 두었습니다. 수 타입의 밑을 `integer` 하나로 한 결정 146(2026-12-05)으로 `base`의 `"decimal" Unit`을 `"integer" [ Unit ]`으로 고쳤습니다. 사건의 값의 타입을 이름 붙은 타입과 `yes or no`로 좁힌 결정 154(2026-12-06)로 사건의 인자를 정의의 `param`과 갈라 `eparam`으로 적었습니다(C-37 다). 8절의 "핵심 꼴로 펼치기"의 표기는 설명을 위한 것이어서 읽지 않습니다.

```
-- 파일
file       = vocabulary | world | function | decision | feature

-- 어휘
vocabulary = "vocabulary" Name "owner: human" { typedecl | record | entity | event | define }
typedecl   = "type" Name "is" base { "," limit }
base       = "integer" [ Unit ] | "yes or no" | "one of" Value { "," Value }
           | "text" | "list of" Name | "set of" Name
limit      = "at least" N | "at most" N | "between" N "and" N "inclusive" | "step" N
           | "one of" Value { "," Value }
           | "length between" N "and" N "inclusive" | "at most" N "items" | "unique by" Name
Type       = Name | base
record     = "record" Name { Name ":" Type }
entity     = "entity" Name [ "created by" Name "," "removed by" Name ]
             { Name ":" Type [ "(changes)" ] }
event      = "event" Name "(" [ eparams ] ")" [ "effect:" update ]
eparams    = eparam { "," eparam }
eparam     = Name | Name ":" ( Name | "yes or no" )
params     = param { "," param }
param      = Name | Name ":" Type
define     = "define" Name [ "(" params ")" ] ":" Type "is" ( expr | cond )

-- 범위
world      = "world" Name { wline }
wline      = "values" Name ":" ( Value { "," Value } | "all" )
           | "texts" Name ":" String { "," String }
           | "records" Name ":" Record { "," Record }
           | "lists" Name ":" "length up to" N "over" ( "values" | "records" ) Name
           | "slots" Name ":" N
           | "time step" Duration "," "horizon" Duration
           | "scale" Name ":" Value "instead of" Value "because" String
           | "bound" Path ":" "up to" N
           | Name Name ":" fieldvalues

-- 단위의 머리
header     = "uses" Name ( "approved: human," N "questions" | "unapproved" )

-- function
function   = "function" Name "(" params ")" ":" Type [ "," "refuses" Name ] header
             "requires" ( prop | "none" )
             ( "gives" gbody | "ensures" cond )
             "always" ( statements | "none" )
             [ examples ]
gbody      = expr | { "when" cond ":" ( expr | "refused" Name ) }

-- decision
decision   = "decision" Name "(" params ")" ":" Type header
             "table" dhead drow { drow }
             "always" ( statements | "none" )
             [ examples ]
dhead      = "| # |" expr { "|" expr } "| result |"
drow       = "|" N { "|" ( test | "any" ) } "|" expr "|"
test       = compare term | "is one of" Value { "," Value } | Value

-- feature
feature    = "feature" Name header
             assumes observes ( lifecycle | reactions ) always within delegated outside [ examples ]
lifecycle  = "lifecycle" Path "resting:" states lhead { row } "requires" evidence
lhead      = "| # | in | on | when | next | does | emits |"
row        = "|" N "|" ( states | "new" ) "|" events "|" ( step | terminal ) "|"
step       = ( cond | "any" ) "|" ( State | "gone" ) "|" does "|" emits
reactions  = "reactions" Name rhead { rrow } "requires" evidence
rhead      = "| # | on | when | does | emits |"
rrow       = "|" N "|" events "|" ( rstep | terminal ) "|"
rstep      = ( cond | "any" ) "|" does "|" emits
terminal   = "ignored" | "impossible since" refs | "handled by" Name
states     = State { "," State }
events     = Name { "," Name }
does       = "nothing" | update { ";" update }
update     = target ( "becomes" | "increases by" | "decreases by" ) expr
           | "for every" Name "in" collection ":" update
target     = Path | Name "of" Path Name
emits      = "nothing" | emit { "," emit }
emit       = call | "for every" Name "in" collection ":" call
timer      = "timer" Id ":" Name "fires" Duration "after" Name ";" "disarmed by" ( Name | "nothing" )
             ";" "if broken:" broken
broken     = "drop" [ "," "emit" Name ] | "emit" Name

-- 명제
statements = { Id prop [ "requires" evidence ] }
evidence   = ( "proved" | "checked" | "tested" | "monitored" | "assumed" ) { "," ... }
refs       = ref { "," ref }
ref        = "guard" | Id | Name "." Id

-- 식
expr       = arith [ "as" Unit ] [ "since" refs ]
arith      = term { ( "+" | "-" ) term }
           | term "times" term
           | term "divided by" term "rounded" direction "to" N
           | "remainder of" term "by" term
           | ( "larger of" | "smaller of" ) term "and" term
           | "sum of" term "for" Name "in" collection [ "where" cond ]
           | "count of" Name [ "(" Name { "," Name } ")" ] [ "at time" compare term ]
           | term "with" term "added at" ( "end" | "front" )
           | term "without" ( "first" | "last" )
           | ( "first of" | "last of" | "size of" | "length of" | "text of" ) term
term       = Value | Path | Duration | "now" | "result" | call
           | Name "of" Path | "(" expr ")"
call       = Name "(" [ Name ":" expr { "," Name ":" expr } ] ")"
Duration   = N ( "seconds" | "minutes" | "hours" | "days" | "weeks" )
collection = Name [ "in" states ] | Name "of" Name [ "in" states ] | Path
direction  = "down" | "up" | "toward zero" | "half up" | "half even"

-- 조건(표의 when 칸, 함수의 when 갈래, 결정표, define, ensures, where)
cond       = simple
           | atom "and" atom { "and" atom }
           | "either" atom "or" atom
           | ( "for every" | "for some" ) Name "in" collection ":" cond
simple     = comparison | "not" atom | call
atom       = "(" cond ")" | "not" atom | call
comparison = term compare term
           | term "is one of" Value { "," Value }
           | term "contains" ( term | "a character of" CharClass ) | term "starts with" term
           | term ( "is empty" | "is not empty" | "is sorted ascending" )
           | term "is a permutation of" term
compare    = "equals" | "is not" | "at least" | "at most" | "more than" | "less than"

-- 명제(always, within의 조건, expect, function의 requires)
prop       = cond
           | "whenever" pitem ":" pitem
           | pitem "exactly when" pitem
           | term "between" term "and" term "inclusive"
           | ( "for every" | "for some" ) Name "in" collection ":" prop
           | patom "and" patom { "and" patom } | "either" patom "or" patom
pitem      = simple | patom | ( "for every" | "for some" ) Name "in" collection ":" prop
patom      = "(" prop ")" | "not" patom | call
```

`assumes`, `observes`, `within`, `delegated`, `outside`, `examples`의 꼴은 타이머 줄을 빼면 지금 문법과 같아서 여기에 다시 적지 않았습니다. 다만 `observes`의 `received`에는 타이머가 내는 사건도 적습니다(결정 123). `within`은 `within <n> <단위> of <사건>(<변수>): <조건>`입니다(결정 88. 11절의 `L1`). 처음 원문의 11절은 `after <사건>`을 쓰고 변수를 적지 않아 이 문장과 어긋났고, 저장소에 들일 때(C-38) 11절을 고쳤습니다. `examples`의 `trace`에서 값을 싣는 사건은 대상 다음에 값을 이름과 함께 적습니다(`Insert(m1, coin: 1000)`. C-37 라가 정했고 8절 "핵심 꼴로 펼치기"의 끝에 적었습니다). 표의 조건 없는 행은 `any`이고(결정 168), 지금 꼴의 6칸 행은 `always`를 그대로 읽습니다(결정 140).

요약을 읽는 데 덧붙일 것은 다음과 같습니다.

- `since`는 식 전체에 붙고, 그 식 안의 위험한 연산(10절)의 근거입니다. 뺄셈(`(machine.credit + coin) - price since guard`), `last of`(`last of stack.items since guard`), `without`(`stack.items without last since guard`), 덧셈(`Net(…) + Shipping(…) since Shipping.I1, Shipping.I2`), 곱하고 나눈 결과(7절의 3행), `increases by`(8절의 1행)가 그 예입니다. `as`는 `since`보다 앞에 옵니다. 처음 원문은 `since`를 `divided by`와 `remainder of`에만, 갱신에는 따로 붙였습니다. 갱신의 `since`는 식의 `since`로 읽힙니다.
- 끝이 `ignored`, `impossible since`, `handled by`인 행에는 `when` 칸이 없습니다(8절 자판기의 4행, 지금 문법). `reactions` 표의 행도 같게 두었고, 이것은 결정 102에 적혀 있지 않은 저장소에 들인 세션(C-38)의 읽기입니다.
- 갱신의 대상과 조회의 `<엔티티> of <경로>`(`stock of line.sku`)는 지금 문법이 받는 꼴입니다. 대상에서는 뒤에 필드 이름이 옵니다(`stock of line.sku reserved increases by line.quantity`).
- 결정표의 머리 행은 번호 칸, 살펴볼 식의 칸들, `result` 칸입니다. 값만 쓴 칸(`NoCoupon`)은 머리의 식이 그 값과 같다는 뜻입니다(7절 쿠폰).
- `define`의 식은 인자로 받은 개체의 필드만 읽고 `count of`와 `now`를 쓰지 못합니다(결정 103). 처음 원문의 `define … [ "since" refs ]`는 식의 `since`로 옮겼습니다.
- 호출(`call`)의 인자에는 늘 이름이 붙습니다(결정 116). 사건을 내보낼 때(`ChangeGiven(amount: …)`), 함수와 결정을 부를 때(`Discount(subtotal: …, coupon: coupon)`), 어휘의 `define`을 부를 때(`all_lines_fit(holder: order)`)가 모두 같은 꼴입니다. 내보내는 사건의 엔티티 인자를 적지 않는 것은 8절의 묶음 규칙(결정 113)입니다.
- `count of <사건>(<변수>)`와 `within … of <사건>(<변수>)`의 괄호 안은 호출의 인자가 아니라 그 사건이 가리키는 개체의 변수입니다(지금 문법과 같음). 이 둘을 결정 116의 "호출"에 넣지 않은 것은 C-39의 읽기입니다.
- 내보냄의 `for every`가 덮는 것은 바로 뒤의 사건 하나입니다. `for every line in order.lines: StockReserved(line: line), PaymentRequested()`에서 `PaymentRequested()`는 한 번 나갑니다(15절).
- 비교와 같은 자리의 술어(`is empty`, `contains`, `is one of`)는 비교처럼 `comparison`에 넣어 괄호 규칙을 같게 읽습니다(결정 137). 함수의 `when` 갈래는 표의 `when` 칸과 같은 조건의 자리이므로 `cond`이고, `whenever`, `exactly when`, `between`은 그 자리에서 오류입니다(결정 137).
- 단위 없는 리터럴이 상대의 단위를 받는 것(결정 131), `as`로 정해진 단위를 바꿔 붙이는 것(결정 132), 선언된 전체에서 안전한 연산에 `since`를 생략하는 것(결정 133)은 검사기의 규칙이어서 요약에는 드러나지 않습니다. `as`와 `since`는 `expr`에서 생략할 수 있게 적혀 있습니다.
- 시간(`Duration`)은 나머지 없이 떨어지는 가장 큰 단위로 적습니다(결정 119). 문법이 아니라 검사기의 규칙이어서 요약에는 드러나지 않습니다.
- 사건의 값의 타입은 어휘에 선언한 이름 붙은 타입과 `yes or no`만입니다(결정 154). 괄호 안의 `integer KRW`, `one of A, B`, `text`는 쓰지 않고, 타입을 선언해 그 이름으로 적습니다. 범위의 `values` 줄이 타입의 이름으로 열고(결정 108), 괄호 안의 쉼표가 인자를 가르기 때문입니다.
- 매개변수 없는 정의는 괄호 없는 이름(`price`)으로도 부르고 `price()`도 받습니다(결정 158). `term`에서 `Path`가 이름 하나인 꼴이 이것이고, 뜻은 `call`이라 `not`과 `and`의 짝(`atom`)도 됩니다. 매개변수와 묶은 변수(`for every`, `for some`, `sum of`, `within … of <사건>(<변수>)`)가 정의보다 먼저입니다. 8절의 `less than price`가 그 예입니다. 그 정의의 이름이 열거 값, 엔티티의 소문자 이름, 사건의 값의 이름, `now`와 같으면 어휘의, 범위의 인스턴스 이름과 같으면 범위의 선언 오류입니다(결정 159).
- 요약의 `N`은 정수입니다. `step`과 한계의 N, 반올림의 `to N`, 식의 수 리터럴이 정수가 아니면 오류이고(결정 145), `step N`의 N이 1보다 작아도 오류입니다(결정 143). 분수 배는 정수 곱과 리터럴 나눗셈으로 적습니다(6절의 `times 9`, `divided by 5 rounded half up to 1`). 단위의 1보다 잘게 재는 양은 더 작은 단위의 타입으로 선언합니다(6절의 `decidegC`). `step N`의 눈금은 0에서 세므로 타입의 한계는 N의 배수이고(결정 155), `one of`의 값은 N의 눈금 위에 있고 다른 한계 안이어야 합니다(결정 157). 어긋나면 타입 선언의 오류입니다. `one of`를 적은 타입의 한계는 적는 차례와 상관없이 `one of`의 가장 작은 값과 가장 큰 값이고, 같은 한계(아래 한계, 위 한계, `step`, `one of`)를 두 번 적으면 타입 선언의 오류입니다(결정 160). 검사기의 규칙이어서 `limit`의 꼴은 그대로 두었습니다.
- 수 타입의 밑은 `integer` 하나이고 `Unit`은 선택입니다(결정 146). 단위가 붙은 `integer`에는 10절의 단위 규칙(결정 110, 131, 132)이 그대로 적용되고, 단위가 없는 `integer`는 단위 없는 수입니다. `decimal`이라는 낱말은 1단계의 마지막 PR(사)이 오류로 올리고, 나중의 진짜 소수 타입을 위해 비워 둡니다(17.6).
