# 어휘 문법 제안

> **상태: 대체됨.** 소유자가 2026-12-04에 goethe 2(`docs/proposals/goethe-2-core-grammar.md`)가 이 제안을 대체한다고 정했다(`docs/decisions.md`의 결정 129). 이 제안과 겹치는 구문은 goethe 2를 따르고, goethe 2에 없는 것은 goethe 2의 네 단계 뒤의 후보로 남는다. 이 문서를 두고 정한 결정 28~33에는 결정 129의 링크가 있다. 아래는 대체되기 전의 상태 줄이고, 고치지 않았다.
>
> (대체 전) **상태: 제안.** 소유자가 2026-11-24에 동결(`docs/work/project-session.md` §2.5)을 풀기로 정했다. 구문의 채택은 §2.4의 절차 뒤다. 결정 기록은 C-23 뒤에 넣는다. 동결을 푼다는 것은 이 제안의 구문을 검토하고 들일 길을 연다는 뜻이고, 어느 구문도 아직 채택되지 않았다. 구문을 받아들이는 결정은 문법을 바꾸는 결정이므로 §2.4대로 새 세션의 AI가 한 번 더 비판적으로 평가한 뒤 72시간 뒤에 받아들인다. 이 문서가 스스로 정하는 것은 없다. 소유자가 이 문서의 선택지 가운데 정한 것은 셋(2026-11-24)이다. 동결을 푼다(§8의 1), is-a는 일단 넣지 않는다(§3.7, §8의 8), P-06은 지금 문법으로 먼저 쓴다(§8의 12). 그 자리마다 그렇게 적었다.

- 날짜: 2026-11-24
- 대상: goethe-lang 0.2.0, `main`의 커밋 `553a527`(쌓인 변경 조각 없음)
- 쓴 것: Claude Code 세션. 프로젝트 세션이 지시한 번호 없는 문서 작업이다.
- 고치지 않은 것: 검사기(`prototype/goethe.py`와 `prototype/goethe_lang/`), `prototype/`의 어휘·범위·기능 파일, `design.md`, `decisions.md`, 안내서. 실험은 저장소 사본에서 했다(§1.3).

## 0. 출발점과 요약

소유자가 2026-11-24에 정한 방향은 셋이다.

1. 도메인 어휘는 goethe 문법 위에 올린다. OWL 같은 별도 형식을 옆에 두지 않는다.
2. 닫힌 세계 원칙은 유지하되, 그 세계 안에서 논리적 모순이 없는 추론은 가능해야 한다. 문장의 뜻은 적힌 그대로이고, 귀결은 기계가 끌어내서 보여 준다.
3. 아이디어의 출발은 Lean이다(결정 2). 어휘 문법도 Lean에서 출발해 설계한다.

이 문서의 요지는 다섯이다.

- 지금의 어휘 파일은 검사기가 글의 일부만 읽는다. 타입의 제약, 목록의 개수와 유일성, 정의의 결과 타입, `owner`는 읽히지 않고 버려진다. 그 대신 검사기 안에 주문 접수의 규칙이 박혀 있다(§1).
- 프로젝트 세션의 문제 후보 넷 가운데 셋은 사실이고, (라)는 절반만 맞다. 개수 제약은 `lines` 한 곳에 적혀 있지만, 그 한 곳도 검사기가 읽지 않는다(§1.3).
- Lean에서 가져올 것은 "선언한 것만 있다"(inductive), "필드마다 투영이 있다"(structure), "제약은 값에 붙는 의무다"(Subtype), "유한하고 술어가 판정 가능하면 판정할 수 있다"(Decidable, Fintype), "무엇에 기댔는지 뽑는다"(`#print axioms`), "가져오는 방향은 하나다"(import)이다. 버릴 것은 작성자를 돕는 추론(`autoImplicit`, 강제 변환, 인스턴스 해소)이다. "범위 파일이 나열한 것이 세계의 전부다"라는 가정과 양방향 개수 문법은 Lean에 대응이 없다(§2).
- 제안 문법은 모든 이름의 선언, 필드마다 변하는 방식과 이름·엔티티 필드의 역방향 개수의 명시, 어휘 안에서만 참조하는 어휘 제약, 이름 있는 인자의 사건 선언을 더한다(§3).
- 귀결은 증거 종류를 붙여 보이고, 닫힌 세계의 추론은 사실이 늘면 귀결이 사라질 수 있으므로 의미 diff가 사라진 귀결을 따로 보인다(§4).

선택지가 갈리는 곳은 선택지, 권장안, 근거, 그 선택으로 버리는 것을 적었지만 정하지 않았다. 그 가운데 셋은 소유자가 2026-11-24에 정했다. 동결을 풀고(§8의 1), is-a는 일단 넣지 않고(§3.7), P-06은 지금 문법으로 먼저 쓴다(§8의 12). 소유자가 정할 것은 §8에 모았고, 본문에서 권장안을 적지 못한 것은 §8에서 적었다.

## 1. 지금의 어휘 구문

### 1.1 검사기가 받는 구문

`prototype/commerce.goethe`에 나오는 구문과, 검사기(`prototype/goethe_lang/syntax.py`의 `parse_vocab`, `field_kind`)가 그 가운데 무엇을 읽는지다. 줄 번호는 커밋 `553a527` 기준이다.

| 구문 | 예 | 검사기가 읽는 것 | 읽지 않고 버리는 것 |
| --- | --- | --- | --- |
| 머리 | `vocabulary Commerce  owner: human` | 이름(`syntax.py:180`) | `owner: human` |
| 수 타입 | `type Money is decimal KRW, at least 0, step 1` | 이름을 수 타입으로 등록(`syntax.py:182`) | 단위 `KRW`, `at least 0`, `step 1`, `decimal`과 `integer`의 구분 |
| 엔티티와 필드 | `entity Order` 아래 `state : one of Draft, ...` | 필드 타입의 첫 쉼표 앞(`syntax.py:261-275`). `one of`는 열거, `list of X`는 목록, 수 타입은 수, 엔티티 이름은 참조, 그 밖은 모두 이름 타입 | 첫 쉼표 뒤(`at least 1 item, unique by sku`) |
| 정의 | `define available(stock) : Count` `is ...` `since PlaceOrder.I1` | 이름, 인자, 본문, `since`(`syntax.py:198-211`) | 결과 타입(`: Count`, `: yes or no`) |
| 사건과 효과 | `event StockReserved(order, line)` `effect: stock of line.sku reserved increases by line.quantity` | 사건 이름, 인자, `increases`·`decreases`의 효과(`syntax.py:213-219`, `236-257`) | 인자의 타입. 인자의 이름은 효과의 식에서 변수로 쓰지만, 첫 인자는 생애 주기 대상, 둘째는 목록 항목으로 자리만 보고 묶는다. 인자 이름과 상관없이 `line`과 대상의 소문자 이름(`order`)도 늘 묶인다(`syntax.py:309-313`, `model.py:363-368`) |
| 주석 | `-- ...` | 없음 | 전부 |

어휘에는 상태를 따로 선언하는 구문이 없다. 생애 주기의 상태 집합은 엔티티 필드의 `one of`가 겸하고, 어느 필드가 생애 주기인지는 기능 파일의 `lifecycle Order.state` 머리줄이 정하고, 머리줄이 대상을 적지 않으면 어휘의 첫 `one of` 필드가 된다. 사건도 효과가 있는 둘(`StockReserved`, `StockReleased`)만 어휘에 있고, 나머지 열은 기능의 `observes`에만 있다.

### 1.2 검사기가 어휘 없이 정하는 것

어휘에 적히지 않았는데 검사기가 정하는 것이 있다. 대부분은 `guide-ai.md` §5와 §8에 적혀 있으므로 아주 숨은 규칙은 아니지만(`lines`가 늘 알려진 목록 이름이라는 것, 효과 결과의 음수 금지, 찾기 낱말의 규칙은 적혀 있지 않다), 어휘를 읽는 사람에게는 보이지 않는 기본값이다. 아래 열다섯 가지는 확인한 것이고, 빠짐없는 목록이라고 장담하지 않는다. `design.md` §6의 규칙 1(기본값 없음)이 기능 파일에는 지켜지고 어휘에는 지켜지지 않는 자리다.

| 정하는 것 | 자리 |
| --- | --- |
| 어휘가 `Stock`이나 `OrderLine`을 선언하지 않으면 주문 접수의 꼴(`sku`, `on_hand`, `reserved`, `quantity`)을 둔다 | `ir.py:28` `PRELUDE`, `syntax.py:220` |
| 생애 주기 대상에 목록 필드가 없으면 `lines : list of OrderLine`을 둔다 | `syntax.py:293-295` |
| `Count`는 `type` 선언이 없어도 수다 | `ir.py:30` |
| 모든 수는 음수가 되면 안 된다. 타입의 `at least 0`과 상관없이 뺄셈과 효과에 박혀 있다 | `model.py:36-37`, `model.py:384-385` |
| `lifecycle` 머리줄이 대상을 적지 않으면 어휘의 첫 `one of` 필드가 생애 주기다 | `syntax.py:226-228` |
| 생애 주기의 처음 상태는 `one of`의 첫 값이다 | `model.py:148` |
| 효과가 바꾸는 수 필드는 범위에 적지 않으면 0에서 시작한다 | `syntax.py:154-155`, `model.py:149` |
| `PRELUDE`가 둔 엔티티의 수 필드는 범위에 적지 않으면 0이다 | `syntax.py:154`, `model.py:196-197`, `syntax.py:106` |
| 이름 타입의 필드(`Stock`의 `sku`)를 범위에 적지 않으면 인스턴스의 이름이다 | `model.py:198-199` |
| 모든 인스턴스의 `id`는 인스턴스의 이름이다 | `model.py:198` |
| 효과 안에서 `line`과 대상의 소문자 이름은 사건 인자의 이름과 상관없이 묶인다 | `syntax.py:309`, `model.py:366` |
| 찾기(`stock of`)의 낱말은 엔티티 이름의 소문자다 | `ir.py:60` |
| 모음의 이름은 엔티티 이름의 소문자 뒤에 `s`를 붙인 것이다 | `ir.py:61` |
| 목록 필드의 이름으로 `lines`는 늘 알려져 있다 | `ir.py:62` |
| 주문의 항목이 가리키는 `sku`가 재고의 인스턴스 이름에 없으면 오류다. 엔티티 이름 `Stock`과 필드 이름 `sku`, `on_hand`를 검사기가 안다 | `lint.py:29-36`, `syntax.py:106`, `syntax.py:111` |

### 1.3 문제 후보의 확인

프로젝트 세션이 본 후보 넷은 다음과 같다.

- (가) `stock of line.sku`가 "SKU마다 재고 하나"라는 관계를 식 문법에 박아 두었다.
- (나) `Sku` 타입의 선언이 어휘에 없다.
- (다) `define available`이 `since PlaceOrder.I1`로 기능에 기대고, I1은 `given Inventory.I2`인데 그 기능이 저장소에 없다. 어휘가 기능에 의존한다.
- (라) 개수 제약이 `lines`의 `at least 1 item, unique by sku` 한 곳에만 있다.

이것을 저장소에서 확인했다. 실험은 `prototype/`를 사본으로 떠서 한 곳씩 바꾸고 `python3 goethe.py check place_order.goethe`를 돌린 것이다. 기준선(사본 그대로)은 통과다.

| 실험 | 바꾼 것 | 결과 |
| --- | --- | --- |
| e1a | 재고의 인스턴스 이름을 `s1`, `s2`로 하고 `sku A`, `sku B`를 적음 | 오류(종료 2): "주문 o1 이(가) 범위에 없는 재고 A 을(를) 가리킵니다" 네 줄 |
| e1b | `sku A`인 재고 `A2`를 하나 더 둠 | 실패(종료 1): 기능의 `[I2] 불변식이 깨집니다`, 시나리오 `Submit(o1)` |
| e2 | `OrderLine`의 `sku : Sku`를 `sku : Skuu`로 잘못 적음 | 통과 |
| e3a | `since PlaceOrder.I1`을 `since PlaceOrder.I9`로 | 실패: "정의 available: 근거 PlaceOrder.I9 이(가) 없습니다" |
| e3b | `since PlaceOrder.I1`을 `since Nowhere.I1`로 | 통과 |
| e3c | `since` 줄을 지움 | 실패: "정의 available: 뺄셈에 since 근거가 없습니다" |
| e3d | 어휘는 그대로 두고 기능에서 I1을 지움 | 실패: "정의 available: 근거 PlaceOrder.I1 이(가) 없습니다" |
| e4a | 줄이 없는 주문 `order o4: -`를 더함 | 통과 |
| e4b | `o3`을 `A x 1, A x 1`로 | 실패(종료 1): `[lifecycle] 잘 정의되지 않음: 뺄셈 결과가 음수입니다 (3 - 4)`, `[I1] 불변식이 깨집니다`, `[define available] 뺄셈 결과가 음수입니다 (3 - 4)` |
| e4c | `type Count`에서 `at least 0`을 지움 | 통과(출력 같음) |
| e4d | `type Money` 줄을 지움 | 통과(출력 같음) |
| e5 | `all_lines_fit`의 결과 타입을 `: Count`로 | 통과 |
| e6 | `owner: human`을 `owner: robot`으로 | 통과 |

판정은 다음과 같다.

**(가) 사실이다. 다만 관계가 박힌 곳은 식 문법 하나가 아니라 셋이다.** `stock of line.sku`는 "경로의 값을 이름으로 가진 인스턴스"를 찾는다(`model.py:171-175`). 재고의 `sku` 필드가 아니라 인스턴스 이름으로 찾으므로, "SKU마다 재고 하나"는 "재고의 인스턴스 이름이 곧 SKU다"라는 꼴로 들어 있다. 이것을 받치는 것이 1.2의 두 규칙(`sku`를 적지 않으면 인스턴스 이름이라는 기본값, 범위에 없는 재고의 오류)이다. e1a처럼 인스턴스 이름과 `sku`를 다르게 적으면 범위가 틀렸다는 오류가 난다. 같은 관계를 기능의 I2는 `line.sku equals stock.sku`(필드의 같음)로 말한다. 한 관계를 두 가지 결합으로 말하고, 둘이 갈리면 e1b처럼 어휘의 문제가 기능 문장의 위반으로 보고된다. 어휘에는 그 관계가 한 글자도 없다.

**(나) 사실이다. 그리고 `Sku` 하나의 문제가 아니다.** `field_kind`는 수 타입도 엔티티도 아닌 이름을 모두 이름 타입으로 받는다(`syntax.py:270-275`). e2처럼 `Skuu`로 잘못 적어도 통과한다. 선언되지 않은 이름이 조용히 무엇인가로 읽히는 꼴은 Lean의 `autoImplicit`과 같은 종류의 누수다(§2.2).

**(다) 사실이다.** `define available`은 `since PlaceOrder.I1`로 기능의 문장을 근거로 삼고, I1은 `given Inventory.I2`다. `Inventory` 기능은 저장소 어디에도 없다. `given Inventory.I2`라는 줄은 `prototype/`의 기능 변형, `tests/`의 자료와 적합성 묶음, `goethe-playground/`의 사본과 사이트 자료가 복사해 두었을 뿐이다. 평가 v0.1.0도 이 참조에 대상이 없다고 적었다. 실험이 보인 것은 셋이다.

- 어휘가 기능에 의존한다. e3d처럼 기능에서 I1을 지우면 어휘의 정의가 실패한다.
- `since`는 근거의 이름표일 뿐이다. 검사기는 그 이름이 지금 검사하는 기능의 문장인지만 보고(`closure.py:94-102`), 다른 기능을 가리키면 보지 않는다(e3b 통과). 뺄셈이 음수가 아닌지는 `since`와 상관없이 탐색이 모든 상태에서 본다.
- 그래서 같은 어휘를 쓰는 두 번째 기능(P-06의 환불)을 검사하면 `since PlaceOrder.I1`은 e3b의 경로로 확인 없이 지나간다.

**(라) 절반만 맞다.** 개수 제약의 글(`at least 1 item, unique by sku`)이 `lines` 한 곳에만 있는 것은 맞다. 그러나 그 글도 검사기가 읽지 않는다(`syntax.py:268`). e4a에서 줄 없는 주문이 통과하고, e4b에서 같은 SKU를 두 줄로 나눈 주문은 유일성 위반이 아니라 재고 초과로 드러난다. `all_lines_fit`가 줄마다 따로 재고를 보므로 두 줄의 합이 재고를 넘어도 통과시키기 때문이다. `unique by sku`가 막으려던 바로 그 경우다. 이때 어휘의 `available` 자신도 음수가 된다고 보고된다. 수의 범위 제약(`at least 0`)도 `Count`와 `Money`에 적혀 있지만 읽히지 않고(e4c), 음수 금지는 검사기에 박혀 있다. 재고와 SKU 사이의 개수("SKU마다 재고 정확히 하나")는 어디에도 적혀 있지 않다. (가)와 뿌리가 같다.

### 1.4 더 본 것

- 정의의 결과 타입은 읽히지 않는다(e5). `yes or no`는 타입 이름이 아니라 결과 타입 자리에만 쓰는 글이다.
- 사건의 인자는 타입이 아니라 자리로 묶인다. `event StockReserved(order, line)`의 `order`를 `x`로 바꿔도 첫 인자는 생애 주기 대상이다. 인자 이름을 무엇으로 쓰든 효과의 식에서 `line`도 쓸 수 있다.
- `type Money`는 어디서도 쓰이지 않는데(e4d) 검사기가 말하지 않는다.
- 모음의 이름 규칙(소문자 + `s`)은 `Category` 같은 이름에서 `categorys`가 된다. 영어 복수형을 기계가 추측하지 않으려면 이름을 적어야 한다.
- 어휘가 사건의 일부만 선언하므로, 닫힘 검사가 "어휘에 아예 없는 사건"을 찾지 못한다는 한계(`design.md` §8 끝, §13)가 사건 쪽에서 그대로 남아 있다.

## 2. Lean에서 가져올 것과 버릴 것

### 2.1 출처를 읽은 방법

이 세션의 네트워크 정책이 `lean-lang.org`와 `leanprover-community.github.io`를 막았다. 그래서 공식 문서 사이트 대신, 그 사이트를 만드는 원본 저장소를 받아 읽었다.

- Lean Language Reference의 원본: `leanprover/reference-manual`, 커밋 `70d2b86`(2026-11-20, 도구 사슬 `leanprover/lean4:v4.37.0-rc1`). 아래 표의 [R: 파일:줄]은 `https://github.com/leanprover/reference-manual/blob/70d2b86e0a962c0765dc9bf5d33879b8a9ca9218/<파일>#L<줄>`이다. 게시본은 `https://lean-lang.org/doc/reference/latest/`이다.
- Mathlib의 `Fintype`: `leanprover-community/mathlib4`, 커밋 `e62b985`(2026-11-24). [M: 파일:줄]은 `https://github.com/leanprover-community/mathlib4/blob/e62b985f6c61653ebb17cb81d85565022fb1103d/<파일>#L<줄>`이다.

게시본의 주소가 원본의 절과 맞는지는 확인하지 못했다. 소유자는 `lean-lang.org`에 닿는 환경에서 게시본을 열어 대조할 수 있다.

### 2.2 대응 표

판정은 넷이다. **가져옴**은 뜻을 그대로 가져온다. **바꿔 가져옴**은 생각만 가져오고 모양은 goethe에 맞춘다. **억지**는 이름은 닮았지만 뜻이 다르다. **버림**은 가져오지 않는다.

| Lean | 공식 문서가 말하는 것 | goethe의 대응 | 판정 |
| --- | --- | --- | --- |
| inductive 타입 | "Inductive types are specified by their type constructors and their constructors; their other properties are derived from these." [R: Manual/Language/InductiveTypes.lean:30]. 생성자 없는 타입도 된다 [같은 파일:72] | 열거 타입(`one of`)의 값은 나열한 것뿐이다. 값의 닫힘 | 가져옴 |
| 빠짐없는 패턴 매칭 | 빠진 경우가 있는 `match`는 `error: Missing cases:`로 거부된다. 참조 문서의 본문에는 이를 적은 문장이 없고, 게시본에 보이지 않는 검사 블록(`lean -show`)에 그 오류가 나오는 예가 있을 뿐이다 [R: Manual/Terms.lean:1321, 1370] | 생애 주기 표의 닫힘 검사(이미 있음). 어휘로 넓히면, 열거값으로 나누는 정의와 사건의 선언도 빠짐없어야 한다 | 가져옴 |
| structure | "Structures are inductive types that have only a single constructor and no indices." 필드마다 투영 함수가 생긴다 [R: Manual/Language/InductiveTypes/Structures.lean:37-38] | 엔티티와 필드. 필드마다 이름으로 읽는 투영이 있다는 생각을 가져온다 | 바꿔 가져옴. Lean의 필드는 `List`나 `Option`을 비롯해 어떤 타입이든 되지만, goethe는 없을 수 있는 필드(`Option`)를 두지 않고, 목록·참조·이름 필드에 개수를 붙이게 한다(§3.3) |
| structure의 `extends` | 부모의 필드를 모두 갖고, 겹치는 필드는 타입이 같아야 한다 [R: Manual/Language/InductiveTypes/Structures.lean:426-428]. "There is no subtyping relation between a parent structure type and its children." 자식에서 부모로는 투영(`toParent`)으로만 간다 [같은 파일:527, 531] | is-a. §3.7에 넣는 안과 넣지 않는 안을 나란히 두었고, 소유자가 일단 넣지 않기로 정했다 | 억지다. §3.7의 is-a는 자식의 인스턴스가 부모의 인스턴스이기도 하다는 포함 관계인데, Lean의 `extends`는 필드를 복사할 뿐 포함 관계를 만들지 않는다. 포함 관계는 Lean에서 가져올 수 없다 |
| `def`의 펼침 | 정의는 이름이 가리키는 항으로 δ-환원될 수 있다 [R: Manual/Defs.lean:489]. `def`는 semireducible, `abbrev`는 reducible이다 [같은 파일:503, 531] | `define`은 이름 붙은 식이고 뜻은 펼친 것과 같다. 의미 diff와 증거의 결속은 펼친 뒤를 본다 | 생각은 가져옴. reducibility의 단계는 버림. goethe의 정의는 늘 펼칠 수 있는 하나뿐이다 |
| Prop 값 술어 | "All propositions are classified by Prop." 술어는 명제를 돌려주는 함수다 [R: Manual/Types.lean:146, 232] | `yes or no`를 돌려주는 정의와 관계 | 바꿔 가져옴. goethe의 식 문법은 모든 원자가 계산 가능하고 모음이 유한하므로 모든 술어가 판정된다. 그래서 Lean의 `Prop`과 `Bool`의 구분이 필요 없다 |
| Subtype | "Subtype represents the elements of a type that satisfy some predicate", "elements of the base type with associated proof obligations" [R: Manual/BasicTypes/Subtype.lean:27, 32] | 제약이 붙은 수 타입(`Count is integer, at least 0`)과 목록의 개수·유일성. 제약은 값이 지켜야 할 의무다 | 바꿔 가져옴. Lean은 의무를 값을 만드는 자리마다 증명 항으로 갚게 하고, goethe는 범위 위의 평가와 기능의 탐색으로 확인한다. 그래서 증거는 증명이 아니라 `checked up to`다. research.md가 권한 Event-B의 well-definedness 의무와 같은 쪽이다. 양방향 개수는 여기에 들지 않는다(§2.3) |
| Decidable와 `decide` | "The Decidable type class allows a decision procedure for a proposition to be found automatically by Lean" [R: Manual/Classes.lean:64]. 자유 변수가 없으면 인스턴스 해소만으로 참이 서고, `decide`가 그렇게 한다 [같은 파일:326] | 유한 범위 안의 판정. 범위의 모든 상태에서 식을 평가한다 | 생각은 가져옴. "자동으로 찾는다"는 버림. goethe는 판정 방법을 찾지 않고 하나(전수 평가)만 둔다. 식의 모든 원자가 계산 가능하므로 판정 가능성의 조건이 늘 선다 |
| Fintype | Mathlib에 정의되어 있다. `elems : Finset α`와 `complete : ∀ x : α, x ∈ elems` [M: Mathlib/Data/Fintype/Defs.lean:57-61]. `Fintype` 위의 `∀`는 술어가 판정 가능하면(`DecidablePred p`) 판정 가능하다(`decidableForallFintype`) [같은 파일:208-210] | 범위 파일이 `elems`와 닮았다 | 억지가 섞인다. Lean의 `complete`는 한 타입이 유한하고 `elems`가 그 원소를 빠짐없이 담음을 보이는 필드이고, goethe의 닫힌 세계는 범위가 세계의 전부라고 사람이 선언하는 가정이다. `checked up to <범위>`의 한계는 이와 또 다르다. 한 범위에서 보인 것이 어휘가 허락하는 다른 범위에서도 서는지 모른다는 것이고, Lean으로 말하면 특정 타입 하나에 대한 증명과 조건을 만족하는 모든 타입에 대한 증명의 차이다 |
| theorem | 문장은 명제여야 하고, 머리(문장)가 몸(증명)보다 먼저 완전히 확정된다. 정리는 기본으로 irreducible이다 [R: Manual/Defs.lean:582-587] | 기계가 끌어낸 귀결(§4). 읽는 것은 귀결의 문장이고 근거는 증거 종류로만 남는다 | 바꿔 가져옴. 방향이 반대다. Lean은 사람이 문장을 적고 증명을 찾지만, goethe의 귀결은 기계가 문장까지 찾아 보인다 |
| axiom과 `#print axioms` | "Axioms are postulated constants." "Lean automatically tracks the axioms that each proof depends on so that they can be audited." [R: Manual/Axioms.lean:26, 34]. `#print axioms`는 전이적으로 기댄 공리를 모두 보인다 [같은 파일:234]. `sorry`도 `sorryAx`로 드러난다 [같은 파일:199]. "Lean cannot check whether new axioms are consistent" [같은 파일:61] | 가정과 증거 장부(이미 있음). 새로 가져올 것은 귀결마다 기댄 어휘 문장, 범위, 가정을 뽑는 것과, 어휘 제약의 일관성을 검사하는 것이다. Lean에서는 사람이 모형을 지어 일관성을 보여야 하고 Lean이 스스로 검사하지 못하지만, goethe는 범위 하나를 증인으로 내세워 기계적으로 보일 수 있다(§3.8) | 가져옴 |
| import의 방향 | "Module headers list the modules that should be elaborated prior to the current module." 가져오면 전이적으로 가져온 것까지 보인다 [R: Manual/SourceFiles.lean:215, 249]. 참조 문서의 이 장에서 순환을 금하는 문장은 찾지 못했다(Lake 명령의 설명에 "import cycle"을 피한다는 말이 있다) | 층의 방향: 범위 → 어휘 ← 기능. 어휘는 기능에 기대지 않는다 | 가져옴. "먼저 확정된 것만 참조한다"를 가져온다 |
| 증명 검증의 대조(comparator) | 도전 파일과 풀이의 문장이 "match exactly, including all transitively used definitions", 표기를 바꾼 속임도 잡힌다 [R: Manual/ValidatingProofs.lean:199-200] | 승인과 증거는 펼친 정의까지, 곧 어휘 전체의 해시에 묶인다(이미 있음) | 가져옴(이미 있음) |
| 자동 암묵 인자 | "By default, otherwise-unbound names that occur in signatures are converted into implicit parameters when possible" [R: Manual/Defs.lean:256] | 없음. 선언되지 않은 이름은 오류다. 지금 검사기가 `Skuu`를 이름 타입으로 받는 것(§1.3의 (나))이 이 꼴이다 | 버림 |
| 강제 변환 | 타입이 맞지 않으면 "it attempts to automatically insert a coercion" [R: Manual/Coercions.lean:65] | 없음. 타입이 다르면 오류다 | 버림 |
| 인스턴스 해소 | 후보가 여럿이면 "declared priorities and order of declaration are used as tiebreakers". 먼저 우선순위로 가르고, 우선순위가 같으면 나중에 선언한 것이 이긴다 [R: Manual/Classes/InstanceSynth.lean:28] | 없음. 지금 검사기의 `PRELUDE`(어휘가 선언하지 않으면 두는 엔티티)가 기본 인스턴스와 닮았다 | 버림 |

research.md의 "누수 셋"이 든 함정(`autoImplicit`의 조용한 바인딩, 잘리는 자연수 뺄셈, 부분 함수의 junk 값, 같게 찍히지만 다른 인스턴스)은 모두 작성자를 돕는 기능에서 나온다. 위의 "버림" 가운데 자동 암묵 인자와 인스턴스 해소는 그 목록의 첫째와 넷째에 해당하고, 강제 변환은 같은 종류로 더한 것이다. 잘리는 뺄셈과 junk 값은 goethe가 이미 버렸다. 뺄셈이 음수가 되면 탐색이 "잘 정의되지 않음"으로 보고한다.

### 2.3 Lean에 대응이 없는 것

두 가지는 Lean에서 출발할 수 없다. 출처를 따로 적는다.

- **범위가 세계의 전부라는 가정.** Lean에서도 inductive 타입과 inductive 술어는 생성자로 선언한 값과 사실만 가지므로, 선언한 것 안에서는 닫혀 있다(§2.2의 inductive). 선언되지 않은 사실은 경우 나누기로 거짓임을 증명할 수 있다. Lean에 대응이 없는 것은 "어휘 밖의 범위 파일이 나열한 인스턴스와 관계가 세계의 전부다"라는 가정이다. 범위의 인스턴스는 어휘에 선언한 값이 아니라 따로 가정한 유한한 세계다. 이것은 데이터베이스와 Alloy 쪽의 생각이다.
- **개수 문법.** §3.3의 `each Sku: exactly 1 Stock` 같은 양방향 개수는 Lean의 타입에서 오지 않는다. Alloy의 다중도(`one`, `lone`, `some`, `set`)와 개체 관계 모형에서 왔다. Lean으로 쓰면 함수와 단사성 증명 같은 여러 조각으로 흩어진다.

## 3. 어휘 문법 제안

### 3.1 원칙

아래 2와 3은 `design.md` §6의 규칙 1과 3을, 5는 §2의 "같은 뜻은 한 가지로만 쓴다"를 어휘로 옮긴 것이다. 1과 4는 Lean에서 왔다(§2.2의 inductive와 import). 3은 §6의 낱말에 `exactly`, `no lower bound`, `no upper bound`를 더하므로 그 자체가 새 구문이다.

1. **선언한 것만 있다.** 타입, 엔티티, 필드, 사건, 정의, 제약의 이름은 모두 어휘에 선언되어 있다. 선언되지 않은 이름은 오류다(inductive, `autoImplicit`의 반대).
2. **기본값 없음.** 1.2의 표에 있는 것을 검사기가 정하지 않는다. 처음 상태, 처음 값, 바뀌는지, 개수, 복수형을 어휘가 적는다.
3. **한계는 단어로.** 개수와 범위는 `exactly`, `at least`, `at most`, `between A and B inclusive`로 적는다. `between`은 C-05가 식 문법에 넣을 낱말과 같지만, 어휘의 개수 자리는 P-02가 정할 자리 밖이다(§6의 C-05).
4. **층은 한 방향이다.** 어휘는 어휘 안의 이름만 참조한다. 범위는 어휘만, 기능은 어휘와 다른 기능의 문장(`given`, `handled by`)을 참조한다.
5. **같은 뜻은 한 가지로.** 같은 관계를 인스턴스 이름과 필드 값, 두 가지로 말하지 않는다.

아래 절마다 꼴, 뜻, 검사기가 확인할 것, 읽는 사람이 묻게 될 질문을 적는다. 검사기는 지금 이것을 하나도 하지 않는다. 받아들이면 C 작업이 구현한다.

**머리.** `vocabulary <이름>` 다음 줄에 `owner: human`을 적는다. 검사기는 owner가 `human`인지 보고, 다른 값이면 오류를 낸다. 결정 9를 글로 확인하는 자리다. P-21의 결과에 따라 값이 늘 수 있다.

### 3.2 타입

```
type Count is integer, at least 0, no upper bound
type Sku is name
type OrderState is one of Draft, AwaitingPayment, Paid, Cancelled
```

| | 내용 |
| --- | --- |
| 꼴 | `type <이름> is integer, <아래 경계>, <위 경계>`. 아래 경계는 `at least <n>`이나 `no lower bound`, 위 경계는 `at most <n>`이나 `no upper bound`다. `type <이름> is name`. `type <이름> is one of <값>, <값>` |
| 뜻 | 수 타입은 경계 안의 정수다. 이름 타입의 값은 범위 파일이 나열한 이름뿐이다. 열거 타입의 값은 나열한 것뿐이다 |
| 검사기가 확인할 것 | 경계 둘이 모두 적혀 있다. 수 타입의 값(범위의 값, 효과의 결과, 정의의 결과)이 경계 안에 있다. 이름 타입의 값이 범위에 나열되어 있다. 열거값이 어휘 전체에서 겹치지 않는다(지금은 모든 `one of` 값이 한 주머니에 들어간다) |
| 읽는 사람의 질문 | "이 수가 음수가 될 수 있나?" "SKU는 몇 개나 있나?" "주문의 상태는 이것뿐인가?" |

`decimal`, 단위(`KRW`), `step`은 넣지 않는다. 지금 아무도 쓰지 않고(`Money`는 쓰이지 않는다), 넣으면 곱셈과 반올림의 의미를 정해야 한다. 돈이 필요한 환불 어휘(§5.2)가 오면 그때 정한다.

**선택지 A: 경계를 적지 않으면 경계가 없다.** 지금 검사기의 "모든 수는 음수 금지"를 버린다. 짧지만, 적지 않은 것이 뜻을 갖는다.
**선택지 B: 경계 둘을 모두 적는다.** 위의 꼴이다. `no upper bound`처럼 없다는 것도 적는다.
**권장: B.** 근거는 기본값 없음이다. 읽는 사람이 "음수가 될 수 있나?"를 늘 글에서 답할 수 있다. 버리는 것은 짧음이다. 수 타입마다 몇 낱말이 는다.

**열거 타입의 자리.** 지금은 필드 안에 `state : one of ...`로 적는다.
**선택지 A: 이름 있는 열거 타입만 쓴다.** 위의 `OrderState`다. 필드는 `state : OrderState`다.
**선택지 B: 필드 안의 `one of`도 허용한다.**
**권장: A.** 같은 뜻을 한 가지로 쓰고, 열거값의 겹침을 타입 단위로 검사할 수 있다. Lean의 inductive와 모양도 같다. 버리는 것은 한 번만 쓰는 열거에도 이름을 지어야 하는 수고다.

### 3.3 엔티티와 필드, 관계와 개수

```
entity Stock (singular: stock, plural: stocks)
  sku      : Sku, each Sku: exactly 1 Stock, fixed
  on_hand  : Count, fixed
  reserved : Count, starts at 0, changed by StockReserved, StockReleased
```

| | 내용 |
| --- | --- |
| 꼴 | `entity <이름> (singular: <찾기 낱말>, plural: <복수형>)`. 필드는 `<필드> : <타입>, <역방향 개수>, <변하는 방식>`. 역방향 개수는 필드의 타입이 이름 타입이나 엔티티일 때만 적고(열거와 수에는 적지 않는다), `each <타입>: <개수> <이 엔티티>`다. 목록 필드는 아래 "목록"의 꼴이다. 개수는 `exactly <n>`, `at least <n>`, `at most <n>`, `between <n> and <m> inclusive`다. 변하는 방식은 `fixed`이거나 `starts at <값>, changed by <사건>, <사건>`이거나 `starts at <값>, changed by lifecycle`이다 |
| 뜻 | 필드는 늘 값 하나다(structure의 필드). 역방향 개수는 그 타입의 값 하나를 이 필드 값으로 가진 인스턴스의 수다. `fixed`는 범위 파일이 값을 정하고 바뀌지 않는다는 뜻이다. `changed by`는 적은 사건의 효과만이 값을 바꾼다는 뜻이다 |
| 검사기가 확인할 것 | 모든 필드에 타입과 변하는 방식이 있다. 이름·엔티티 타입의 필드에 역방향 개수가 있다. 범위가 역방향 개수를 지킨다. `changed by`에 적은 사건마다 그 필드를 바꾸는 효과가 있고, 그 필드를 바꾸는 효과의 사건은 모두 `changed by`에 있다(양쪽 일치). `fixed` 필드는 범위에 값이 적혀 있다 |
| 읽는 사람의 질문 | "한 SKU에 재고가 둘일 수 있나?" "이 값은 누가 바꾸나?" "처음에는 얼마인가?" |

**`<찾기 낱말> of <경로>`의 뜻이 바뀐다.** 지금은 인스턴스 이름으로 찾는다. 제안에서는 "그 찾기 낱말(`singular:`)의 엔티티 가운데, 경로의 값을 필드 값으로 가진 단 하나의 인스턴스"다. 그 엔티티에 경로의 타입을 가진 필드가 하나뿐이고 그 필드의 역방향 개수가 `exactly 1`일 때만 쓸 수 있다. `at most 1`이면 정의되지 않는 자리가 생기므로 쓸 수 없다. 이렇게 하면 (가)의 관계가 어휘의 한 줄(`each Sku: exactly 1 Stock`)로 올라오고, 식 문법은 그 줄을 쓰기만 한다. 기능의 `stock of line.sku`와 `line.sku equals stock.sku`가 같은 관계를 말하게 된다.

**목록.** `Order`의 `lines`를 어떻게 적을지가 갈린다.

선택지 A는 목록 필드를 두고 개수와 유일성을 문법으로 만든다. 꼴은 `<필드> : list of <엔티티>, <항목 개수> item, unique by <필드>`(또는 `duplicates allowed`)`, <변하는 방식>`이다. 목록의 항목은 그 주인 하나에만 속한다. 이것은 `list of`의 뜻이고(부분과 전체), 항목이 주인 여럿에 속해야 하면 목록이 아니라 참조 필드와 역방향 개수로 적는다.

```
entity Order (singular: order, plural: orders)
  state : OrderState, starts at Draft, changed by lifecycle
  lines : list of OrderLine, at least 1 item, unique by sku, fixed
```

선택지 B는 목록을 없애고 항목이 주인을 가리키게 한다.

```
entity OrderLine (singular: order_line, plural: order_lines)
  order    : Order, each Order: at least 1 OrderLine, fixed
  sku      : Sku, each Sku: at least 0 OrderLine, fixed
  quantity : Count, fixed
  unique   : order, sku
```

**권장: A.** "주문은 줄을 하나 이상 가진다"가 주문의 선언 안에서 읽힌다. B는 개수를 한 꼴로 고르게 하지만, 줄마다 인스턴스 이름이 생겨 범위의 `A x 2` 꼴을 다시 정해야 한다. 지금의 식(`order.lines`, `lines of orders`, `per line`)과 범위의 `A x 2` 꼴이 그대로 남는다. 버리는 것은 개수 표기의 균일함이다. 목록에는 `at least 1 item`, 참조 필드에는 `each Order: ...`로 두 꼴이 생긴다. A를 고르면 `unique by`도 기본값 없음에 따라 적어야 한다. 겹쳐도 되면 `duplicates allowed`로 적는다. 목록의 순서에 뜻이 있는지도 묻게 될 것이다. 제안은 "뜻이 없다"이고 §8에 질문으로 남긴다.

**찾기 낱말과 복수형.** `(singular: stock, plural: stocks)`를 적는다. 식에서 `stock of line.sku`의 `stock`과 `for every stock in stocks`의 `stocks`가 이 두 낱말이다. 1.4의 `categorys` 문제를 없애고, 기계가 영어 형태를 추측하지 않으며, 엔티티 이름의 소문자를 기계가 만들지 않는다. 버리는 것은 엔티티마다의 몇 낱말이다.

### 3.4 상태

```
type OrderState is one of Draft, AwaitingPayment, Paid, Cancelled
entity Order (singular: order, plural: orders)
  state : OrderState, starts at Draft, changed by lifecycle
```

| | 내용 |
| --- | --- |
| 꼴 | 열거 타입의 필드에 `starts at <값>, changed by lifecycle` |
| 뜻 | 이 필드는 기능의 생애 주기 표만이 바꾼다. 처음 값은 적은 값이다. 어휘는 어느 기능의 표인지 적지 않는다(층의 방향) |
| 검사기가 확인할 것 | `lifecycle <엔티티>.<필드>` 머리줄은 `changed by lifecycle`인 필드에만 쓸 수 있다. 처음 값이 열거값이다. 지금의 "첫 값이 처음 상태" 규칙을 없앤다 |
| 읽는 사람의 질문 | "주문은 어떤 상태로 시작하나?" "상태를 바꾸는 기능이 둘이면?" |

마지막 질문은 이 제안이 풀지 않는다. 한 필드의 생애 주기를 두 기능이 나눠 가지는 것은 기능 사이의 합성(`design.md` §13)의 문제다. 지금처럼 `handled by`로 칸을 넘기는 데까지만 둔다.

### 3.5 사건과 효과

```
event Submit(order : Order)
  effect: none
event StockReserved(order : Order, line : OrderLine)
  effect: stock of line.sku reserved increases by line.quantity
```

| | 내용 |
| --- | --- |
| 꼴 | `event <이름>(<인자> : <타입>, ...)`과 그 아래 `effect: none`이나 `effect: <대상> <필드> increases by <식>`(`decreases by`). 효과는 여러 줄 쓸 수 있다 |
| 뜻 | 기능이 쓸 수 있는 사건은 어휘가 선언한 것뿐이다. 인자는 이름과 타입으로 묶인다. 효과는 그 사건이 관찰 가능한 상태에 주는 변화의 전부다 |
| 검사기가 확인할 것 | 기능의 `observes`에 나온 사건은 모두 어휘에 있다. 효과의 대상 필드가 수 타입이고 `changed by`에 이 사건이 있다. 효과가 수 타입의 경계를 넘지 않는지는 그 사건을 내보내는 기능의 탐색이 의무로 확인한다(아래 3.6) |
| 읽는 사람의 질문 | "이 사건은 무엇을 바꾸나?" "아무것도 바꾸지 않나?" |

모든 사건을 어휘에 선언하면 어휘가 길어진다. 주문 접수는 사건 열두 개가 모두 어휘로 온다(§5.1). 그 대가로 "어휘에 없는 사건은 닫힘 검사가 못 찾는다"는 한계가 사건 쪽에서는 "사건 목록이 어휘에 닫혀 있다"로 바뀐다. 어휘 자체에서 빠진 사건은 여전히 찾지 못한다.

도서 대출의 예약처럼 관계 자체를 더하고 빼는 효과(`adds`, `removes`)와 인스턴스를 만드는 효과는 이 제안에 넣지 않는다. §5.2에서 짚는다.

### 3.6 어휘 제약과 정의

(다)를 푸는 자리다. `available`의 뺄셈에는 "예약이 재고를 넘지 않는다"는 근거가 필요하다. 그 근거를 기능에서 빌려 오지 않으려면 어휘 안에 두어야 한다.

```
constraint V1  for every stock in stocks: stock.reserved at most stock.on_hand

define available(stock : Stock) : Count
  is stock.on_hand - stock.reserved
  since V1
```

| | 내용 |
| --- | --- |
| 꼴 | `constraint V<번호>  <조건식>`. `define <이름>(<인자> : <타입>, ...) : <결과 타입>`, `is <식>`, 필요하면 `since <어휘 제약>` |
| 뜻 | 어휘 제약은 이 어휘를 쓰는 모든 세계에서 성립해야 하는 사실이다. `fixed` 필드만 쓰는 제약은 범위가 지킨다. 바뀌는 필드를 쓰는 제약은 이 어휘를 쓰는 모든 기능이 지켜야 하는 의무다. 정의는 이름 붙은 식이고 뜻은 펼친 것과 같다. 결과 타입은 `yes or no`이거나 선언된 타입이다 |
| 검사기가 확인할 것 | `since`는 같은 어휘의 `V` 문장만 가리킨다. `<기능>.<문장>` 꼴은 어휘에서 오류다. 정의가 서로를 부르는 고리가 없다(펼침이 끝난다). 본문의 타입이 결과 타입과 맞고, 수 타입이면 `since`의 제약 아래에서 결과가 경계 안에 있다. 범위가 정적 제약을 지킨다. 모든 제약을 함께 만족하는 세계가 있다(§3.8). 각 기능의 탐색은 동적 제약을 모든 도달 상태에서 본다 |
| 읽는 사람의 질문 | "이 정의는 언제 뜻이 있나?" "이 제약은 누가 지키나?" |

`since V1`은 어휘만 보고 판정된다. 펼치면 `stock.on_hand - stock.reserved`이고, V1 아래에서 0 이상이다. 이 판정을 기호로 할지 범위 위의 전수 평가로 할지는 §8에 남긴다. 단순한 선형 부등식이면 Python 참조 엔진 안의 규칙으로도 기호 판정이 된다. SMT 같은 외부 엔진을 들이는 것은 측정된 병목 뒤에 한다는 규칙(`claude-code.md` §1.3)이 있다. 기호 판정이 없는 동안 이 판정은 범위 위의 평가이고, 그 증거는 `checked up to`다(§4.2).

(다)에는 다른 길도 있다. 선택지를 셋 둔다.

**선택지 1: 어휘 제약.** 위의 꼴이다. 근거가 어휘 안에 있고, 동적 제약은 기능마다의 의무가 된다. 기능의 I1(`for every stock in stocks: stock.reserved at most stock.on_hand`)은 V1과 같은 말이 되므로, 남길지는 C-07이나 기능의 주인이 정한다.
**선택지 2: 정의할 수 있는 조건.** `define available(stock : Stock) : Count` 아래에 `defined when stock.reserved at most stock.on_hand`를 적는다. 정의를 부르는 자리마다 검사기가 그 조건을 의무로 만든다. Lean에서 증명을 인자로 받는 함수, Event-B의 well-definedness 의무와 같다.
**선택지 3: 뺄셈을 0에서 자른다.** Lean의 자연수 뺄셈이다. research.md가 누수로 든 것이므로 넣지 않는다.

**권장: 1.** "예약은 재고를 넘지 않는다"는 정의 하나의 사정이 아니라 재고라는 개념의 법칙이고, 어휘의 주인(사람)이 적을 문장이다. 2는 같은 조건을 정의마다 되풀이하게 한다. 버리는 것은 기능의 자유다. 어휘 제약을 어기는 기능은 그 기능의 표가 옳더라도 쓸 수 없다. 그리고 1은 §7의 둘째 위험(기능마다 따로 확인되는 의무)을 진다. 진짜로 부분적인 정의가 생기면 2를 그때 더한다.

### 3.7 is-a(하위 개념)

도서 대출에서 "학생 회원"과 "교직원 회원"처럼 하위 개념이 필요해질 수 있다. 넣는 안과 넣지 않는 안을 나란히 두었다. 소유자는 2026-11-24에 일단 넣지 않기로 정했다(이 절의 끝). 넣는 안의 글은 검토한 대안의 기록으로 남긴다.

**넣는 안.** 두 꼴이 있고, Lean에도 둘이 있다.

```
entity Member (singular: member, plural: members)
  kinds: StudentMember, StaffMember, exactly 1      -- 닫힌 합(inductive의 생성자와 닮았다)

entity StudentMember is a Member (singular: student_member, plural: student_members)
  student_no : StudentNo, each StudentNo: exactly 1 StudentMember, fixed
```

- 뜻: `StudentMember`의 인스턴스는 모두 `Member`의 인스턴스이고, `Member`의 필드를 모두 갖는다. `members`에는 학생 회원도 든다. `kinds:`가 있으면 모든 회원은 나열한 하위 개념 가운데 정확히 하나에 속한다(닫힌 합). 없으면 하위 개념에 속하지 않는 회원도 있을 수 있다(열린 확장). Lean의 `extends`는 필드를 복사할 뿐 포함 관계를 만들지 않으므로(§2.2), 열린 확장도 Lean의 `extends`와는 뜻이 다르다.
- 검사기가 확인할 것: 하위 관계에 고리가 없다. 부모는 하나다(다중 상속을 막아, 무엇이 어디서 오는지의 순서를 정할 일을 없앤다). 겹치는 필드 이름이 없다. 범위의 인스턴스가 `kinds:`를 지킨다. 부모에 생애 주기가 있으면 하위 개념의 인스턴스도 같은 표를 따른다.
- 읽는 사람의 질문: "`members`에 학생 회원도 드나?" "회원이 학생이면서 교직원일 수 있나?" "학생 회원에게만 있는 상태가 있나?"

**넣지 않는 안.** 하위 개념 대신 열거 필드를 둔다.

```
type MemberKind is one of Student, Staff
entity Member (singular: member, plural: members)
  kind : MemberKind, fixed
```

- 뜻: 회원은 모두 같은 필드를 갖고, 종류는 값 하나다. 종류에 따른 차이는 정의와 기능의 조건(`member.kind is one of Student`)으로 적는다.
- 잃는 것: 한 종류에만 있는 필드(학번)를 적을 수 없다. 모든 회원에게 두고 뜻 없는 값을 채우거나, 별도 엔티티와 개수로 적어야 한다.

**소유자 결정(2026-11-24): 일단 넣지 않는다.** 소유자가 직접 정했다. 아래는 이 문서가 권장안으로 냈던 근거 셋이다. 지금 저장소에 하위 개념이 필요한 어휘가 없다. 하위 개념은 "부모의 무엇이 자식에게 오는가"(필드, 생애 주기, 개수, 어휘 제약)라는 규칙을 들이고, 그 규칙은 Lean에서 가져올 수 없다(§2.2의 `extends`). 넣지 않는 안은 제안 문법의 열거만으로 된다. 버리는 것은 종류마다 다른 필드를 바로 적는 길이다. 다시 여는 조건: P-06의 어휘가 한 종류에만 있는 필드를 요구하면 넣는 안의 닫힌 합(`kinds:`)부터 검토한다.

### 3.8 어휘만으로 판정되는 일관성 규칙

R1~R9는 어휘 파일 하나와 범위 파일 하나만 보고 판정한다. 기능 파일은 읽지 않는다. R10만은 이 어휘를 쓰는 기능까지 보아야 한다. 지금 `check`는 기능 하나를 받으므로, 이 규칙은 기능 검사의 첫 단계로 두거나 어휘만 받는 명령으로 둘 수 있다. 새 명령은 구문이 아니므로, 작업이 정한 것이면 동결과 상관없이 만들 수 있다(`claude-code.md` §2의 5). 어디에 둘지는 §8에 남긴다.

| # | 규칙 | 어기면 |
| --- | --- | --- |
| R1 | 모든 이름이 선언되었다. 같은 이름이 두 번 선언되지 않았다 | 오류 |
| R2 | 어휘는 기능의 문장을 참조하지 않는다. `since`, 제약, 정의, 효과의 식에 `<기능>.<문장>` 꼴이 없다 | 오류 |
| R3 | 정의 사이에 고리가 없다 | 오류 |
| R4 | 모든 필드에 타입과 변하는 방식이 있다. 이름·엔티티 타입의 단일 필드에 역방향 개수가 있다. 목록 필드에 항목 개수와 `unique by`나 `duplicates allowed`가 있다. 수 타입에 경계 둘이 있다. 엔티티에 찾기 낱말과 복수형이 있다 | 오류 |
| R5 | `<찾기 낱말> of <경로>`는 역방향 개수가 `exactly 1`인 필드로만 찾는다 | 오류 |
| R6 | 정의의 결과 타입과 본문이 맞고, 뺄셈이 `since`의 제약 아래에서 결과 타입의 경계를 지킨다 | 오류 |
| R7 | `changed by`와 효과가 양쪽으로 일치한다 | 오류 |
| R8 | 범위가 타입의 경계, 이름 타입의 값 목록, 역방향 개수, 목록의 개수와 유일성, 정적 제약을 지킨다 | 오류(범위의 자리) |
| R9 | 모든 제약과 개수를 함께 만족하는 세계가 있다. 적어도 주어진 범위가 그런 세계다 | 오류 |
| R10 | 이 어휘를 쓰는 기능까지 보아도 쓰이지 않는 타입, 필드, 정의, 사건이 있다. 기능 파일을 읽으므로 기능 검사의 단계에서 본다 | 주의 |

R9가 소유자 방향 2의 "논리적 모순이 없는"을 지키는 규칙이다. 모순된 어휘에서는 모든 귀결이 공허하게 참이 된다. Lean 문서도 일관되지 않은 공리가 "undermine the very foundations of proofs"라고 경고하고, Lean은 그것을 검사하지 못한다고 적는다([R: Manual/Axioms.lean:33, 61]). goethe는 범위 하나를 증인으로 내세워, 정적 제약과 개수가 함께 만족됨을 기계적으로 보일 수 있다. 증인이 하나 있으면 정적 제약의 집합은 모순이 없다. 다만 증인 범위가 보이는 것은 거기까지다. 동적 제약(V1 따위)이 모든 기능의 모든 도달 상태에서 지켜지는지는 기능마다의 탐색이 따로 확인한다(§7의 2).

## 4. 귀결의 규칙

### 4.1 귀결이란

귀결은 어휘와 범위에서 기계가 끌어낸 문장이다. 사람이 쓰지 않는다. 문장의 뜻은 적힌 그대로이고(소유자 방향 2), 귀결은 적힌 문장에 뜻을 더하지 않는다. 귀결은 적힌 것에서 따라 나온 것을 보여 줄 뿐이다. 귀결이 읽는 사람을 놀라게 하면, 고칠 것은 귀결이 아니라 적힌 문장이다.

귀결은 기능 파일에도 어휘 파일에도 쓰이지 않는다. 도구의 출력과 장부에만 있다. 증거가 진술 파일에 적히지 않고 장부에 기록되는 것(`design.md` §7)과 같은 자리다.

### 4.2 증거 종류

| 종류 | 뜻 | 예 |
| --- | --- | --- |
| 어휘에서 | 어휘의 선언만으로, 규칙으로 따진다. R8을 지키는 어떤 범위에서도 성립한다 | `stock of line.sku`는 모든 줄에서 정의된다(`each Sku: exactly 1 Stock`에서). 줄이 없는 주문은 없다(`at least 1 item`에서) |
| `checked up to <범위>` | 그 범위의 모든 인스턴스와 도달 상태에서 성립한다. 다른 범위에서는 아무것도 말하지 않는다 | small에서 모든 주문의 줄마다 수량은 그 줄의 SKU를 가진 재고의 on_hand를 넘지 않는다. small에서 재고 B를 예약하는 주문은 o1뿐이다. 기호 판정이 없는 동안 `available(stock)`이 0 이상이라는 것도 여기에 든다(V1이 동적 제약이므로 V1을 지킨 기능의 탐색 범위가 의존 목록에 함께 찍힌다) |

이름을 정하지 않았다. 앞의 것은 `follows from vocabulary`, `derived` 따위를 생각할 수 있고, 뒤의 것은 지금의 `checked up to`를 쓴다. 앞의 것은 `design.md` §7의 증거 다섯 종류에 없는 새 종류이거나 `proved`의 한 경우다. 어느 쪽인지 정해야 하고, 그 자체가 의미의 변경이다(§6). 두 종류를 같은 낱말로 쓰지 않는 것만 제안한다. 앞의 것은 범위가 바뀌어도 그대로이고, 뒤의 것은 범위를 하나 바꾸면 사라질 수 있다. 같은 낱말이면 읽는 사람이 범위의 귀결을 어휘의 사실로 읽는다. research.md의 "등급은 선언이 아니라 의존 원뿔로 계산한다"를 따라, 귀결마다 기댄 문장(어휘의 필드·제약 번호, 범위 이름, 가정)을 `#print axioms`처럼 함께 찍는다. 그 목록에 범위가 들어 있으면 그 귀결은 `checked up to`다.

어휘에서 나온 귀결을 어떻게 판정하는지가 남는다. 개수의 합성(`exactly 1`과 `exactly 1`은 `exactly 1`)처럼 규칙으로 따지는 것은 범위 없이 된다. 제약의 함의처럼 식을 따져야 하는 것은 기호 판정이 필요하다. 그 엔진이 없으면 범위 위의 전수 평가만 할 수 있고, 그 결과는 `checked up to`다. 기호 판정이 없는 동안 "어휘에서" 귀결은 규칙으로 따지는 꼴에 한정하는 것을 제안한다.

### 4.3 무엇을 보이나

귀결을 모두 보이면 소음이다. 끌어낼 꼴을 정해 둔다. 아래는 첫 목록의 제안이다.

1. 찾기가 정의되는지(R5가 허락한 `<찾기 낱말> of`마다)
2. 개수의 합성과 그 결과의 경계(한 주문이 예약할 수 있는 재고의 수 따위)
3. 동적 필드가 가질 수 있는 값의 범위(`reserved`는 0에서 `on_hand`까지)
4. 비어 있을 수 있는 모음(`each Sku: at least 0 OrderLine`이면 "주문되지 않는 SKU가 있을 수 있다")
5. 놀라운 귀결(`design.md` §10): 상식에 어긋나 보이는 극단값. "모든 재고의 on_hand가 0이어도 어휘는 모순이 아니다" 따위
6. 열거 타입의 값의 닫힘("모든 주문은 네 상태 가운데 하나다"). 이 꼴이 있어야 §4.4의 첫째 예가 어휘의 diff에 드러난다

1~4와 6은 어휘가 무엇을 허락하는지의 요약이고, 5만이 `design.md` §10의 "놀라운 귀결"을 어휘로 옮긴 것이다.

보이는 자리는 셋을 생각할 수 있다. `check`의 첫 단계(어휘 검사)의 한 절, `audit`의 감사 표 옆의 목록, 별도 명령이다. 권장은 `check`의 어휘 단계에서 개수만 찍고 목록은 `--json`과 `audit`에 두는 것이다. 근거는 읽는 사람의 주의다. 기능을 검사할 때마다 같은 귀결 목록이 길게 나오면 읽지 않게 된다. 버리는 것은 첫 화면에서 귀결을 보는 것이다.

### 4.4 닫힌 세계의 추론은 비단조적이다

열린 세계의 논리에서는 사실을 더하면 귀결이 늘기만 한다. 닫힌 세계에서는 "적히지 않은 것은 없다"가 귀결의 근거이므로, 사실이나 선언(열거값, 인스턴스)을 더하면 귀결이 사라질 수 있다. 아래 표의 첫째와 둘째가 그 예다. 제약을 느슨하게 하면 귀결이 줄어드는 것은 어느 논리에서나 같지만(셋째), 의미 diff가 보여야 하는 것은 같다. 넷째는 귀결이 사라지는 것이 아니라 모순의 예다.

| 바꾼 것 | 일어나는 일 |
| --- | --- |
| `OrderState`에 `Refunded`를 더한다(환불 기능을 위해) | "모든 주문은 네 상태 가운데 하나다"(§4.3의 6)가 사라지고, `place_order`의 닫힘 검사가 빈칸을 보고한다 |
| 범위 small에 주문 `o4: B x 1`을 더한다 | `checked up to small` 귀결 "재고 B를 예약하는 주문은 o1뿐이다"가 사라진다 |
| `each Sku: exactly 1 Stock`을 `at least 1`로 느슨하게 한다 | "`stock of line.sku`는 정의된다"가 사라지고, 그 찾기를 쓴 정의(`all_lines_fit`)와 사건 `StockReserved`, `StockReleased`의 효과가 R5로 오류가 된다 |
| 범위에 `sku A`인 재고를 하나 더 둔다 | 귀결이 사라지는 것이 아니라 범위가 어휘의 `exactly 1`을 어겨 R8 오류로 거부된다 |

그래서 의미 diff는 귀결의 목록을 앞뒤로 견줘, 새로 생긴 귀결과 사라진 귀결을 따로 보여야 한다. 사라진 것만 따로 보이지 않으면, 어휘의 변경이 "보증이 늘었다"로만 읽힌다. 지금 `diff`는 기능 두 개를 견주고, 어휘의 변경은 그것이 만든 동작의 차이와 증거의 무효로만 드러난다. 어휘의 귀결이 바뀐 것은 따로 보이지 않는다. 제안은 셋이다.

- `diff`가 어휘 두 개(또는 어휘가 다른 기능 두 개)를 받으면 "어휘의 귀결" 절을 두고 생긴 것, 사라진 것, 증거 종류가 바뀐 것(어휘에서 → `checked up to`)을 찍는다.
- 사라진 귀결이 어떤 기능 문장의 의존 원뿔에 들어 있으면 보증의 약화로 보고 종료 코드 1을 낸다. 들어 있지 않으면 주의로 둔다. 이것은 `diff`의 동작이므로 구문이 아니다. 받아들이면 C 작업이다.
- 증거 종류가 어휘에서 `checked up to`로 내려간 것도 약화로 센다.

## 5. 시험

### 5.1 `commerce.goethe`를 제안 문법으로

`prototype/commerce.goethe`는 고치지 않는다. 아래는 같은 어휘를 §3의 권장안으로 다시 적은 것이다. 지금 어휘에 없는 사건 열은 `place_order.goethe`의 `observes`에서 옮겼다.

```
vocabulary Commerce
owner: human

type Count is integer, at least 0, no upper bound
type Sku is name
type OrderState is one of Draft, AwaitingPayment, Paid, Cancelled

entity Order (singular: order, plural: orders)
  state : OrderState, starts at Draft, changed by lifecycle
  lines : list of OrderLine, at least 1 item, unique by sku, fixed

entity OrderLine (singular: order_line, plural: order_lines)
  sku      : Sku, each Sku: at least 0 OrderLine, fixed
  quantity : Count, fixed

entity Stock (singular: stock, plural: stocks)
  sku      : Sku, each Sku: exactly 1 Stock, fixed
  on_hand  : Count, fixed
  reserved : Count, starts at 0, changed by StockReserved, StockReleased

constraint V1  for every stock in stocks: stock.reserved at most stock.on_hand

define available(stock : Stock) : Count
  is stock.on_hand - stock.reserved
  since V1

define all_lines_fit(order : Order) : yes or no
  is for every line in order.lines:
       available(stock of line.sku) at least line.quantity

event Submit(order : Order)
  effect: none
event Cancel(order : Order)
  effect: none
event PaymentRequested(order : Order)
  effect: none
event PaymentApproved(order : Order)
  effect: none
event PaymentDeclined(order : Order)
  effect: none
event PaymentTimeout(order : Order)
  effect: none
event OrderRejected(order : Order)
  effect: none
event OrderConfirmed(order : Order)
  effect: none
event RefundRequested(order : Order)
  effect: none
event Alert(order : Order)
  effect: none
event StockReserved(order : Order, line : OrderLine)
  effect: stock of line.sku reserved increases by line.quantity
event StockReleased(order : Order, line : OrderLine)
  effect: stock of line.sku reserved decreases by line.quantity
```

견준 것은 다음과 같다.

| | 지금 | 제안 |
| --- | --- | --- |
| 줄 수(빈 줄과 주석 빼고) | 23 | 46 |
| 그 가운데 사건 선언 | 4 | 24 |
| 검사기가 버리는 글 | `owner`, 타입의 단위와 제약, 목록의 개수와 유일성, 결과 타입 둘 | 없음 |
| 검사기가 정하는 기본값(§1.2) | 확인한 것만 열다섯 가지 | 없음. 목록의 항목이 주인 하나에만 속한다는 것은 `list of`의 뜻으로 적었다(§3.3) |
| 기능을 가리키는 어휘 문장 | `since PlaceOrder.I1` | 없음 |

`Money`는 쓰이지 않으므로 뺐다(R10). 늘어난 23줄 가운데 20줄이 사건 선언이다. 사건을 어휘에 모두 둘지는 §8의 질문이다. R10은 기능까지 보므로, `all_lines_fit`와 `Order.state`처럼 기능만 쓰는 이름은 `place_order.goethe`가 쓰고 있어 주의가 나지 않는다.

범위 파일도 바뀌어야 한다. 이름 타입의 값을 나열하고, `fixed` 필드를 모두 적는다. 인스턴스 이름은 이제 인스턴스를 가리키는 표지일 뿐이고 필드 값(`sku`)을 겸하지 않는다.

```
world small
  values Sku: A, B
  stock s1: sku A, on_hand 3
  stock s2: sku B, on_hand 1
  order o1: A x 2, B x 1
  order o2: A x 1
  order o3: A x 2
```

이 어휘에서 §4.3의 꼴로 끌어낼 귀결의 예다.

- 어휘에서: 모든 줄 `line`에 대해 `stock of line.sku`가 정의된다(Stock.sku의 `exactly 1`).
- V1과 `Count`의 경계에서: `available(stock)`은 0 이상 `stock.on_hand` 이하다. 기호 판정이 없는 동안 이 귀결의 증거는 `checked up to small`이고, V1이 동적 제약이므로 의존 목록에 V1을 지킨 기능(`PlaceOrder`)의 탐색이 함께 찍힌다(§4.2).
- 어휘에서: 한 주문의 줄 수는 그 주문이 가리키는 SKU의 수와 같다(`unique by sku`).
- `checked up to small`: SKU는 둘이고, 주문 세 개가 모두 A를 담는다.

`place_order.goethe`에 미치는 것은 셋이다. 기능은 C-07이나 그 주인의 몫이므로 여기서 고치지 않는다.

- I1은 V1과 같은 말이 된다. `given Inventory.I2`는 어휘와 상관없는 기능의 문제로 남는다.
- `stock of line.sku`와 I2의 `line.sku equals stock.sku`는 글이 그대로이고, 같은 관계를 말하게 된다.
- e4b의 주문(`A x 1, A x 1`)은 범위가 R8(`unique by sku`)을 어기는 것으로 먼저 잡힌다.

### 5.2 환불과 도서 대출이 요구할 구문

어휘 자체는 쓰지 않는다. P-06의 일이다. P-06의 요청(환불, 도서 대출)이 이 문법에 무엇을 요구할지만 짚는다.

**환불.** P-06은 환불을 별도 엔티티의 생애 주기로 두는 안을 먼저 검토하라고 한다.

- 생애 주기가 둘인 어휘. `Order.state`와 `Refund.state`가 모두 `changed by lifecycle`이다. 지금 검사기는 기능 하나에 생애 주기 하나이고, 사건은 대상 인스턴스 하나만 가리킨다(`guide-ai.md` §10). 문법은 §3.4로 되지만 검사기의 일반화가 따로 필요하다.
- 엔티티를 가리키는 필드와 그 개수. `order : Order, each Order: at most 1 Refund`인지 `at least 0`인지(부분 환불을 여러 번 하는지)가 어휘의 주인이 답할 첫 질문이 된다.
- 돈. `Money`가 처음 쓰인다. 환불 금액의 합이 결제 금액을 넘지 않는다는 제약은 V 꼴의 동적 제약이고, `sum of`를 쓴다. 소수와 단위를 넣지 않은 §3.2의 판단을 여기서 다시 본다.
- 인자 둘 이상이 엔티티인 사건(`RefundApproved(refund : Refund, order : Order)` 따위). §3.5의 이름 있는 인자로 된다.
- 비단조성. 환불이 끝난 주문을 `Refunded` 상태로 두려 하면 `OrderState`에 값이 늘고 `place_order`의 닫힘이 깨진다(§4.4의 첫째 예). 환불을 별도 엔티티로 두는 것이 이 문제를 피하는 길이고, P-06의 권고와 같은 쪽이다.

**도서 대출.** 대출, 반납, 연체 타이머, 예약이 들어간다.

- 상태로 거른 개수. "회원은 대출 중인 책을 5권까지"는 `each Member: at most 5 Loan in Active`처럼 개수에 상태를 붙여야 한다. §3.3의 개수 꼴에는 없다. 넣으면 개수가 동적 제약이 된다.
- 인스턴스의 생성. 대출은 사건이 만드는 것이다. 지금 범위의 인스턴스는 처음부터 모두 있다. 길은 둘이다. 범위가 대출 자리를 미리 두고 상태 `Free`로 시작하게 하거나, 효과에 `creates Loan`을 더한다. 앞의 것은 닫힌 세계를 그대로 두고, 뒤의 것은 탐색의 유한성을 따로 정해야 한다.
- 순서 있는 관계. 예약이 먼저 온 순서로 처리되면 순서가 뜻을 갖는다. §3.3의 권장(목록의 순서에 뜻이 없음)과 부딪힌다.
- 관계를 더하고 빼는 효과(`adds`, `removes`). 예약을 엔티티가 아니라 회원과 책 사이의 관계로 두면 필요하다.
- 하위 개념. 소유자는 is-a를 일단 넣지 않기로 정했다(§3.7). 학생 회원과 교직원 회원의 대출 한도만 다르면 열거 필드와 정의로 된다. 한 종류에만 있는 필드(학번 따위)가 필요하면 §3.7의 다시 여는 조건에 해당하고, 닫힌 합(`kinds:`)부터 검토한다.

## 6. 기존 결정·작업과의 관계

| 대상 | 관계 |
| --- | --- |
| 결정 2(문법을 가진 언어, Lean에서 착안) | 그 착안을 어휘로 넓힌다. 결정 기록의 "조사로 고친 것"은 Lean을 백엔드가 아니라 신뢰 구조의 본보기로 남겼다. 이 제안도 백엔드를 들이지 않고, 신뢰 구조(`#print axioms`)에 더해 타입 구조(inductive, structure, Subtype)의 생각을 가져온다. 닫힌 세계와 개수는 Lean에서 오지 않는다(§2.3) |
| 결정 5(완결성은 관찰 가능한 동작에 대한 닫힘) | 바꾸지 않는다. 어휘의 닫힘(값, 사건, 개수)은 그 닫힘이 서는 바탕을 넓힐 뿐이고 구현을 결정하지 않는다 |
| 결정 8(승인은 판별 질문) | 어휘는 소유자가 확정하므로 지금 판별 질문의 대상이 아니다. 다만 어휘 제약(V)은 기능의 변이를 기각하는 문장이 되어 질문의 수에 영향을 준다. 소유자가 확정한 문장이 기각하는 것이므로 README가 적은 "사람이 검토하지 않은 문장(불변식, 기한, 표 자체)"과는 결이 다르다. 다만 P-06에서 어휘 초안은 AI가 쓰므로, 확정이 질문 없이 이루어지면 같은 문제가 어휘로 옮겨 간다(발견 10). §4.3의 다섯째 꼴이 `design.md` §10의 "놀라운 귀결"을 어휘로 옮긴 것이다 |
| 결정 9(어휘와 범위는 사람이 쓴다) | 이 제안은 소유자가 확정할 글을 늘린다(§5.1에서 23줄이 46줄. 늘어난 것의 대부분은 사건 선언). P-06에서도 어휘 초안은 AI가 쓰고 소유자가 문장 단위로 확정하므로, 무게는 쓰기보다 확정에 간다. 평가 v0.1.0의 발견 10("사람이 가장 형식적인 글을 쓰도록 배정되어 있습니다", AI의 제안이 질문 한 번 없이 `owner: human` 글이 된다)이 지적한 방향을 더 밀고 간다. §7의 첫 위험이다 |
| P-06 | 소유자 결정(2026-11-24, §8의 12): 환불과 도서 대출 어휘는 지금 문법으로 먼저 쓰고, 제안 문법본은 시험으로 두어 두 문법을 견준다. 구문이 채택되면 그 뒤에 어휘를 다시 쓴다. §5.2가 짚은 질문은 P-06의 초안이 답할 것이다. 이 결정을 P-06의 할 일에 반영하는 것은 프로젝트 세션의 몫이고, 이 PR은 작업 문서를 고치지 않는다 |
| P-21(결정 9의 번복 여부) | P-21이 다루는 것은 AI가 초안을 쓰는지가 아니라(P-06에서 이미 AI가 쓴다), 사람이 어휘와 범위를 소유하고 쓰는 배정을 그대로 둘지, 어휘도 판별 질문으로 승인할지다. 번복되어 어휘도 질문으로 승인하게 되면, 이 제안의 무게(§7의 1)는 질문의 수로 옮겨 가고, 어휘의 변이와 질문을 만드는 일이 새로 생긴다. 번복되지 않으면 무게가 그대로 소유자의 확정에 간다. 이 제안의 권장안 가운데 사건을 모두 선언하는 것(§8의 6)과 모든 필드에 변하는 방식을 적는 것은 P-21의 결과에 따라 다시 볼 것이다 |
| C-05(`whenever`, `exactly when`, `between`) | 개수의 `between <n> and <m> inclusive`는 C-05가 식 문법에 넣을 낱말과 같다. 그러나 P-02의 권장안은 `between`을 `always`, `within`의 조건, `expect`에만 허용하고 C-05는 그 밖에서 전용 진단을 낸다. 어휘의 개수 자리는 이 제안이 더하는 새 자리다. 뜻은 P-02가 정한 것을 따른다 |
| C-06(엔티티와 식 문법의 일반화, 완료) | §1.2의 기본값 가운데 `PRELUDE`, 복수형 규칙, `lines`는 C-06이 "기존 `commerce.goethe`와 `small.world`는 한 글자도 바꾸지 않고 읽혀야 한다"는 완료 조건을 지키려고 둔 것이다. 이 제안은 그 조건과 C-06이 일반화한 범위 파일의 꼴(인스턴스 이름이 `sku`를 겸함)을 뒤집는다. 받아들이면 C-06의 호환 조건을 거두는 일도 결정에 든다 |
| C-10(`diff`의 변경 분류) | §4.4의 "어휘의 귀결" 절과 그 약화는 C-10의 강화·약화 분류와 같은 출력에 놓인다. 두 작업의 순서는 프로젝트 세션이 정한다 |
| `design.md` §7(증거와 약화의 가시화) | "어휘에서"는 §7의 증거 다섯 종류에 없다(§4.2). 새 종류로 둘지 `proved`의 한 경우로 둘지 정해야 하고, 그 자체가 의미의 변경이다. §4.4의 약화는 §7의 4(약화의 가시화)를 귀결로 넓힌다 |
| C-07(두 번째·세 번째 기능의 진술과 구현) | P-06의 어휘가 이 문법으로 오면 C-07의 입력이 바뀐다. 검사기가 새 어휘를 읽으려면 C-07 전에 구현 작업이 필요하다. 그 작업의 번호와 범위는 프로젝트 세션이 정한다 |
| `design.md` §2의 "추론과 암묵 규칙은 없애고" | 그 문구는 읽는 사람이 적히지 않은 뜻을 채워 넣는 것과, 도구가 숨은 규칙을 쓰는 것을 없앤다는 뜻으로 읽힌다. 소유자 방향 2는 기계가 끌어내어 근거와 함께 보이는 귀결을 허락한다. 둘이 어긋나지 않게 하려면 문구를 고쳐야 한다. 문안의 제안: "읽는 사람이 채워 넣어야 하는 추론과 암묵 규칙은 없애고, 기계가 끌어낸 귀결은 근거와 증거 종류를 붙여 보인다." 이 문구를 고칠지와 그 문안은 소유자가 정하고, 프로젝트 세션이 P 작업(P-02에 더할지를 포함해)으로 분배한다. P-02의 지금 할 일에는 이 문구가 없다. 이 PR은 고치지 않는다 |
| `design.md` §13의 열린 문제 | "어휘에 없는 것은 닫힘 검사가 찾지 못한다"는 사건과 개수 쪽에서 줄지만 풀리지 않는다. 어휘에서 빠진 것은 여전히 못 찾는다. "기능 사이의 합성"에는 어휘가 공유되는 바탕이라는 점(동적 제약)이 더해진다. §7의 둘째 위험이다. "Quint 위에 표면을 얹을지"에는 영향이 없다. Quint의 타입(레코드, 합 타입)으로 옮길 수 있는 꼴만 제안했다. "충분히 상세한 명세는 코드와 같아진다"는 어휘 쪽에서도 위험이다 |
| 문법 동결(`project-session.md` §2.5, `claude-code.md` §2의 5) | 이 제안은 새 구문이다. `design.md`에 있는 구문의 구현, 버그 수정, 관문 A의 표기 수정 어디에도 들지 않는다. 소유자 결정(2026-11-24, §8의 1): 이 제안을 위해 동결을 푼다. 이것은 이 제안의 구문을 검토하고 들일 길을 연다는 뜻이고, 구문의 채택은 아직이다. 구문을 받아들이는 결정은 §2.4대로 새 세션의 평가를 거쳐 72시간 뒤에 한다. 결정 기록은 C-23 뒤에 `decisions.md`에 넣고, §2.5의 문구에 이 결정을 반영하는 것은 프로젝트 세션의 몫이다. 이 PR은 둘 다 고치지 않는다 |
| 검사기의 호환 | §1.2의 기본값을 없애면 `PRELUDE`에 기댄 시험 자료, 적합성 묶음, `goethe-playground/`의 사본과 사이트 자료가 영향을 받는다. 옮기는 길(옛 꼴을 읽고 주의를 찍는 기간, `migrate` 같은 도구)은 구현 작업이 정한다 |

## 7. 이 제안이 틀렸다면

`project-session.md` §2.4의 관례대로 셋을 적는다.

1. **사람이 확정하기에 너무 무겁다.** 어휘가 23줄에서 46줄이 되었고, 필드마다 변하는 방식을, 이름·엔티티 필드마다 역방향 개수를 적어야 한다. P-06에서 어휘 초안은 AI가 쓰고 소유자가 문장 단위로 확정하므로, 무게는 확정에 간다. 확정해야 할 개수와 `changed by`의 줄이 늘고, 질문 없이 확정되는 형식 문장이 는다. 사람은 형식 문장을 읽을 때도 틀리고, 쓸 때는 두 배쯤 틀린다(research.md). 틀렸다는 신호는 P-06의 확정에서 소유자가 개수나 `changed by`의 오류를 놓치거나 확정을 건너뛰는 것이다. 그러면 기본값 없음을 어휘에서 일부 풀거나(예: 사건 선언의 `effect: none` 생략), 어휘도 판별 질문으로 승인하는 쪽(P-21)으로 가야 한다.
2. **어휘 제약이 기능마다 따로 확인되어 전체 보증처럼 보인다.** V1 같은 동적 제약은 그 어휘를 쓰는 기능마다 그 기능의 탐색에서 확인된다. 주문 접수와 환불이 둘 다 `reserved`를 바꾸면, 각자는 V1을 지켜도 두 기능의 사건이 섞일 때 깨질 수 있다. 기능 사이의 합성은 아직 없다(`design.md` §13). 그런데 어휘에 적힌 V1은 읽는 사람에게 "늘 성립한다"로 읽힌다. 틀렸다는 신호는 같은 동적 필드를 바꾸는 기능이 둘 생기는 것이다. 그때는 `changed by`의 사건이 서로 다른 기능에 걸치는지 검사기가 알려 주거나, 그 제약의 증거를 "기능마다"로 낮춰 적어야 한다.
3. **Lean에서의 출발이 겉모양의 유비에 그친다.** Lean의 보증은 커널과 증명에서 나오고, goethe의 보증은 유한 범위의 탐색에서 나온다. inductive, Subtype 같은 생각을 빌리면 증명 수준의 보증이 있는 것처럼 읽힐 수 있다. 실제로 이 제안의 무게중심인 닫힌 세계와 양방향 개수는 Lean이 아니라 Alloy와 개체 관계 모형에서 왔다(§2.3). 틀렸다는 신호는 §2.2에서 "가져옴"이라고 한 항목이 구현할 때 Lean과 다른 뜻으로 갈라지는 것이다(예: 귀결의 증거 종류를 정하다가 `Fintype.complete`처럼 증명이 필요한 자리를 가정으로 메우게 되는 것). 그러면 어휘 문법의 출발점을 Alloy로 고쳐 적고, Lean에서는 신뢰 구조(`#print axioms`)와 "선언한 것만 있다"만 가져온다고 적는 것이 정직하다.

## 8. 소유자가 정할 것

권장안은 각 절에 있고, 본문에 적지 못한 것은 여기에 적었다. 대신 정하지 않았다. 14개 가운데 1, 8, 12는 소유자가 정했고, 남은 것은 11개다.

1. (정해짐) 이 제안을 위해 문법 동결(§2.5)을 푼다. 소유자 결정(2026-11-24). 이 문서의 권장안(P-06의 두 어휘를 두 문법으로 견준 뒤에 정한다)과 다르게 정했다. 동결을 푼다는 것은 이 제안의 구문을 검토하고 들일 길을 연다는 뜻이고, 구문의 채택은 아직이다. 구문을 받아들이는 결정은 §2.4의 절차(새 세션의 비판적 평가, 72시간)를 그대로 거친다. 1.3의 (다)와 (라)의 일부를 버그로 보고 동결 안에서 고치는 길은 쓰지 않는다
2. 수 타입의 경계: 적지 않으면 없음(A) 또는 둘 다 적음(B, 권장)(§3.2)
3. 열거 타입: 이름 있는 타입만(A, 권장) 또는 필드 안의 `one of`도(B)(§3.2)
4. 목록: 목록 필드와 개수(A, 권장) 또는 역참조 필드(B)(§3.3). 목록의 순서에 뜻이 있는지
5. 찾기 낱말과 복수형을 적게 할지(§3.3)
6. 사건을 모두 어휘에 선언할지, 효과가 있는 사건만 둘지(§3.5, §5.1). 권장: 모두 선언한다. 근거: 기능이 쓸 수 있는 사건의 목록이 어휘에 닫힌다. 버리는 것: 주문 접수에서 20줄
7. (다)의 해법: 어휘 제약(1, 권장), 정의할 수 있는 조건(2)(§3.6). 어휘 귀결을 기호로 판정할 엔진을 들일지. 권장: 외부 엔진은 들이지 않고, "어휘에서" 귀결은 규칙으로 따지는 꼴에 한정한다(§4.2). 근거: `claude-code.md` §1.3. 버리는 것: V1 같은 제약에서 나온 귀결이 `checked up to`에 머문다
8. (정해짐) is-a: 소유자 결정(2026-11-24)으로 일단 넣지 않는다. P-06의 어휘가 한 종류에만 있는 필드를 요구하면 닫힌 합(`kinds:`)부터 다시 검토한다(§3.7)
9. 일관성 규칙을 둘 자리: 기능 검사의 첫 단계, 또는 어휘만 받는 명령(§3.8). 권장: 기능 검사의 첫 단계. 근거: 새 명령이 없어도 지금의 흐름에 들고, R10이 기능을 읽는다. 버리는 것: 어휘만 고칠 때 기능 없이 검사하는 길
10. "어휘에서"의 증거 낱말과, 그것을 `design.md` §7의 새 증거 종류로 둘지 `proved`의 한 경우로 둘지, 귀결을 보이는 자리(§4.2, §4.3)
11. 사라진 귀결을 약화로 칠지(§4.4)
12. (정해짐) P-06과의 순서: 소유자 결정(2026-11-24)으로 이 문서의 권장안대로 한다. 환불과 도서 대출 어휘는 지금 문법으로 먼저 써서 C-07이 막히지 않게 하고, 제안 문법본은 시험으로 두어 두 문법을 견준다(확정 대상이 아니다). 버리는 것: 구문이 채택되면 어휘를 한 번 더 확정해야 한다(§6)
13. 도서 대출의 인스턴스 생성: 미리 둔 자리(닫힌 세계 유지) 또는 생성 효과(§5.2). 권장: 미리 둔 자리. 근거: 범위가 세계의 전부라는 원칙과 탐색의 유한성이 그대로 선다. 버리는 것: 대출 자리의 수가 범위의 한계가 되고, "자리가 모자라다"가 도메인의 사실처럼 보일 수 있다. P-06에서 정해도 된다
14. 이 제안을 받아들이면 C-06의 호환 조건("기존 어휘와 범위는 한 글자도 바꾸지 않고 읽힌다")을 거둘지(§6)
