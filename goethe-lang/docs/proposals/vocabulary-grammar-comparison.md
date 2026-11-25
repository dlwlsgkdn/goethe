# 어휘 문법 비교: 환불과 도서 대출

> **상태: 비교(시험).** P-06 할 일 3의 비교 문서다(`decisions.md`의 결정 33). 두 어휘를 지금 문법과 [어휘 문법 제안](vocabulary-grammar.md)의 권장안(제안 문법)으로 나란히 써서 견준다. 이 문서는 제안의 채택 여부를 정하지 않는다. 채택은 결정 36의 절차(새 세션의 비판적 평가, 72시간)를 따른다. 지금 문법본은 소유자가 문장 단위로 확정하기 전의 초안이고, 제안 문법본은 확정 대상이 아니다.

- 날짜: 2026-11-25
- 대상: goethe-lang 0.2.3, `main`의 커밋 `4fd98e0`(쌓인 변경 조각 `c04-license`, `docs-p02-design`. 둘 다 검사기와 예시를 바꾸지 않는다)
- 쓴 것: Claude Code 세션. 프로젝트 세션이 넘긴 P-06의 나머지(할 일 1~3)를 넣는 문서 작업이다. 소유자가 2026-11-25에 권장안대로 진행하도록 프로젝트 세션에 맡겼고, 맡긴 범위는 초안과 이 비교 문서까지다.
- 고치지 않은 것: 검사기(`prototype/goethe.py`와 `prototype/goethe_lang/`), `prototype/`의 어휘·범위·기능 파일, `decisions.md`, 안내서, 어휘 문법 제안. 실험은 저장소 사본에서 했다(§1.2).
- 파일: 초안은 [`p06/`](p06/) 아래에 있다.

| 기능 | 요청문 | 지금 문법의 어휘 | 지금 문법의 범위 | 제안 문법의 어휘 | 제안 문법의 범위 |
| --- | --- | --- | --- | --- | --- |
| 환불 `RefundOrder` | [`refund/request.md`](p06/refund/request.md) | [`refund/commerce-additions.goethe`](p06/refund/commerce-additions.goethe) | [`refund/refund.world`](p06/refund/refund.world) | [`refund/commerce-additions.proposed.goethe`](p06/refund/commerce-additions.proposed.goethe) | [`refund/refund.proposed.world`](p06/refund/refund.proposed.world) |
| 도서 대출 `LendBook` | [`library/request.md`](p06/library/request.md) | [`library/library.goethe`](p06/library/library.goethe) | [`library/library.world`](p06/library/library.world) | [`library/library.proposed.goethe`](p06/library/library.proposed.goethe) | [`library/library.proposed.world`](p06/library/library.proposed.world) |

## 0. 요약

- 두 어휘 모두 지금 문법으로 쓸 수 있었고, 사본의 검사기가 어휘와 범위를 읽었다(§1.2). 다만 지금 문법으로 적을 수 없어 비틀거나 뺀 곳이 환불에 다섯, 도서 대출에 아홉 있다(§2.3, §3.3).
- 환불은 `Order.state`에 상태를 더하지 않고 별도 엔티티 `Refund`의 생애 주기로 두었다(P-06 할 일 1의 권장). `commerce.goethe`에 더할 줄은 8줄이고 기존 줄은 바꾸지 않는다. 사본에 더해 보니 `place_order`의 `check`와 `questions`의 출력은 글자까지 같았다(§4.3).
- 확정할 단위의 수는 환불 어휘가 8에서 9, 도서 대출 어휘가 30에서 35로 는다. 단위 수보다 단위 안의 주장이 더 많이 는다. 필드 줄 하나가 타입 하나에서 타입, 역방향 개수, 변하는 방식을 함께 말하게 된다(§2.2, §3.2).
- 지금 검사기가 어휘와 범위만으로 잡는 것은 실험 23개 가운데 12개다. 못 잡은 11개 가운데 5개는 제안의 규칙이 잡는다고 적은 꼴이고, 5개는 제안에서 그 글이 맞는 식이 되거나 적을 자리가 없어지며, 1개(같은 짝의 대출 자리를 하나 더 둠)는 제안도 잡지 않는다(§2.4, §3.4). 제안의 규칙은 구현되지 않았으므로 제안 쪽의 판정은 제안의 글을 읽은 것이지 돌린 것이 아니다.
- 제안 문법본에만 필요했던 구문이 있다. 환불에 둘(범위가 생애 주기 필드의 처음 값을 인스턴스마다 정하는 꼴, 사건의 인자가 생애 주기 대상이 아닐 때 대상을 정하는 규칙), 도서 대출에 둘(엔티티끼리의 같음, 참조 필드를 이어 읽는 경로)이다. 앞의 둘은 지금 문법이 비틀어서라도 하던 것을 제안 문법이 막는 자리다(§2.5, §3.5).
- 어휘가 한 종류에만 있는 필드를 요구하지 않았다. 회원의 종류(학생, 교직원)의 차이는 대출 한도뿐이고, 열거 필드와 정의로 적었다. 결정 32를 다시 열 조건에 해당하지 않는다(§4.1).

## 1. 방법

### 1.1 확정할 단위

소유자가 하나씩 맞다고 할 문장을 단위로 센다. 어휘에서는 머리줄, `type` 줄, `entity` 머리줄, 필드 줄 하나, 어휘 제약(`constraint`) 하나, 정의(`define`) 하나(머리와 본문), 사건(`event`) 하나(머리와 효과 줄)가 단위 하나다. 제안 문법의 `owner: human` 줄은 머리줄에 넣어 센다. 범위에서는 머리줄과 줄 하나가 단위 하나다. 주석은 세지 않는다.

단위 하나에 든 주장의 수도 함께 센다. 필드 줄에서 타입 말고 역방향 개수(`each ...`), 변하는 방식(`fixed`, `starts at`, `changed by`)이 따로 맞다고 해야 할 주장이다.

### 1.2 실험

`prototype/`을 사본으로 떠서, 검사기의 구문 모듈(`goethe_lang/syntax.py`의 `parse_vocab`, `bind_subject`, `parse_world`)로 어휘와 범위만 읽었다. 지금 `check`는 기능 파일을 받아야 범위를 읽으므로(생애 주기의 대상을 알아야 범위를 읽는다), 기능 파일 대신 생애 주기의 대상(`Refund.state`, `Loan.state`)만 정해 주고 행과 문장이 없는 빈 기능으로 모델(`goethe_lang/model.py`의 `Model`)을 세웠다. 그 위에서 인자 하나인 정의를 처음 상태와 손으로 둔 상태에서 평가했다. 기능 파일은 쓰지 않았다(C-07의 일이다). 이 구동 스크립트는 저장소에 넣지 않았다.

그다음 초안을 한 군데씩 바꾼 사본을 같은 방법으로 읽었다(§2.4, §3.4의 실험). "읽힘"은 읽기가 종료 0으로 끝났다는 뜻이고, 정의를 평가할 때 난 오류는 따로 적었다. 어휘와 범위만으로 볼 수 있는 데까지다. 기능의 탐색이 잡을 것(불변식, 닫힘, 기한)은 이 실험에 들지 않는다.

제안 문법본은 검사기가 읽지 못한다. 그 열은 제안 문서의 규칙(§3.2~§3.8의 "검사기가 확인할 것"과 R1~R10)이 그 경우를 잡는다고 적었는지를 읽은 것이다.

## 2. 환불

### 2.1 두 본

환불은 결제가 끝난 주문의 취소(`place_order.goethe` 8행, `handled by RefundOrder`)를 받는다. `Order.state`에 상태를 더하면 `place_order`의 닫힘이 깨지므로(제안 §4.4의 첫째 예), 별도 엔티티 `Refund`의 생애 주기로 두었다. 환불 자리 하나가 주문 하나를 가리키고, 환불의 진행은 그 자리의 상태(`NotRequested`, `AwaitingRefund`, `Refunded`, `RefundFailed`)로 본다. 금액은 쓰지 않는다. 전액만 돌려준다(요청문 RQ2). 어휘는 `commerce.goethe`의 끝에 더할 줄이다.

지금 문법(`commerce-additions.goethe`, 주석 뺌):

```
entity Refund
  order : Order
  state : one of NotRequested, AwaitingRefund, Refunded, RefundFailed

event RefundSubmitted(refund)
event RefundApproved(refund)
event RefundDeclined(refund)
event RefundTimeout(refund)
event RefundCompleted(refund)
```

제안 문법(`commerce-additions.proposed.goethe`, 주석 뺌):

```
type RefundState is one of NotRequested, AwaitingRefund, Refunded, RefundFailed

entity Refund (singular: refund, plural: refunds)
  order : Order, each Order: at most 1 Refund, fixed
  state : RefundState, starts at NotRequested, changed by lifecycle

event RefundSubmitted(refund : Refund)
  effect: none
event RefundApproved(refund : Refund)
  effect: none
event RefundDeclined(refund : Refund)
  effect: none
event RefundTimeout(refund : Refund)
  effect: none
event RefundCompleted(refund : Refund)
  effect: none
```

범위에서 환불에 딸린 줄이다. 지금 문법(`refund.world`)은 주문의 상태를 적어야 한다. `RefundOrder`에서 주문은 생애 주기의 대상이 아니므로 `state`가 정적 열거 필드가 되고, 적지 않으면 오류다(§2.4의 rf2). 재고의 예약 수도 결제된 주문의 줄의 합으로 적었다(`PlaceOrder.I2`와 맞춘 값).

```
  stock A: on_hand 3, reserved 3, max_per_line 2
  order o1: state Paid, checkout k1, A x 2, B x 1
  order o2: state Paid, checkout k2, A x 1
  refund r1: order o1
  refund r2: order o2
```

제안 문법(`refund.proposed.world`)에서는 `Order.state`가 `changed by lifecycle`이라 범위에 적지 않고 `Draft`에서 시작한다. 결제된 주문으로 시작하게 하는 꼴이 없다(§2.5의 ㄱ). 재고, 장바구니, 주문서의 줄은 `commerce.goethe`를 제안 문법으로 다시 쓴 판이 정할 꼴이라 적지 않았다. 제안 §5.1은 P-06 첫 부분으로 넓히기 전의 판(`Cart`, `Checkout`이 없다)이다.

```
  order o1: checkout k1, A x 2, B x 1
  order o2: checkout k2, A x 1
  refund r1: order o1
  refund r2: order o2
```

새 정의는 없다. 환불의 조건은 환불 자리의 상태와 사건의 횟수로 적히고, 그 둘은 기능의 표와 문장이 다룬다. `Cancel`과 `Alert`는 `place_order`와 함께 쓰는 사건이라 두 본 모두 새로 선언하지 않았다(§2.3의 2, §2.5의 ㄴ).

### 2.2 확정할 단위의 수

| | 지금 문법 | 제안 문법 |
| --- | --- | --- |
| 어휘의 단위 | 8 (엔티티 1, 필드 2, 사건 5) | 9 (타입 1, 엔티티 1, 필드 2, 사건 5) |
| 어휘의 줄(주석과 빈 줄 뺌) | 8 | 14 |
| 필드 줄 안의 주장(타입 말고) | 0 | 4 (`each Order: at most 1 Refund`, `fixed`, `starts at NotRequested`, `changed by lifecycle`) |
| 범위에서 환불이 더하는 줄 | 11 (머리 1, 재고 2, 장바구니 2, 주문서 2, 주문 2, 환불 자리 2) | 환불 자리 2와 주문 2. 나머지는 commerce 제안 문법본의 꼴을 따른다 |
| 범위에 적는 값 가운데 기능이 쓰지 않는 것 | 주문의 `state Paid` 2, 재고의 `reserved` 2 | 없음. 그 대신 주문이 `Draft`에서 시작한다(§2.5의 ㄱ) |

제안 문법에서 늘어난 줄은 대부분 `effect: none`(5줄)이다. 단위 하나가 는 것은 이름 있는 열거 타입이다(제안 §3.2의 권장 A).

### 2.3 지금 문법본에서 비틀거나 뺀 곳

1. **환불 자리를 범위에 미리 둔다.** 지금 문법에는 인스턴스를 만드는 효과가 없다. 그래서 결제된 주문마다 환불 자리를 범위에 하나씩 두고, 자리는 `NotRequested`에서 시작한다(제안 §8의 13이 권한 "미리 둔 자리"와 같은 쪽). "주문 하나에 환불은 하나"(RQ3)는 범위의 모양(주문마다 자리 하나)으로만 정해지고 어휘에는 적을 수 없다. 같은 주문에 자리를 하나 더 두어도 검사기는 잡지 않는다(§2.4의 rf10).
2. **사건은 생애 주기 대상 하나만 가리킨다**(`guide-ai.md` §10). `RefundOrder`가 받는 `Cancel`은 환불 자리를 가리킨다(`Cancel(r1)`). 이것이 `place_order`의 `Cancel(o1)`과 같은 사건이라는 것을 어휘가 말하지 못한다. 자리와 주문의 짝은 범위의 줄(`refund r1: order o1`)에만 있다. 지금 문법은 사건의 인자를 이름이 아니라 자리로 묶으므로 이것이 말없이 통한다. `Cancel`과 `Alert`는 두 기능에서 인자가 다르므로 어휘에 선언하지 않았다.
3. **한 범위 파일을 두 기능이 함께 쓰지 못한다.** 생애 주기 대상의 상태 필드는 범위에 적으면 오류이고, 대상이 아닌 엔티티의 열거 필드는 적지 않으면 오류다. `place_order`에서는 `Order`가, `RefundOrder`에서는 `Refund`가 대상이므로, 한 범위가 두 기능을 모두 만족시킬 수 없다(§2.4의 rf5, rf8, rf9). 그래서 범위를 따로(`refund.world`) 두었다.
4. **범위의 정적 값으로 결제 뒤의 세계를 적었다.** `RefundOrder`의 범위에서 주문은 `state Paid`, 재고는 `reserved 3`처럼 결제가 끝난 뒤의 값으로 시작한다. 이 값이 `place_order`가 만드는 세계와 맞는지는 아무도 보지 않는다(§2.4의 rf3, rf6). 기능 사이의 합성이 없기 때문이다(`design.md` §13).
5. **금액을 뺐다.** 전액 환불만 다룬다(RQ2). 예시 어휘에는 금액이 없고(결정 54에서 `total`을 뺐다), 부분 환불을 적으려면 금액 필드와 그 합의 제약을 어휘에 다시 들여야 한다. 제안 §5.2가 예측한 "돈"은 이 초안에서 생기지 않았다.

함께 짚어 둘 것이 하나 있다. 예시 어휘의 `define available`은 `since PlaceOrder.I1`이다. `RefundOrder`를 검사하면 이 근거는 다른 기능의 문장이라 확인 없이 지나간다(제안 §1.3의 e3b). 환불 초안은 `available`을 쓰지 않으므로 지금은 걸리지 않는다.

### 2.4 검사기가 잡는 것과 잡지 못하는 것

"지금"은 사본에서 실제로 돌린 결과다. "제안"은 제안 문서의 규칙을 읽은 것이고 돌리지 않았다.

| # | 바꾼 것 | 지금 | 제안 |
| --- | --- | --- | --- |
| rf1 | 환불 자리가 범위에 없는 주문 `o9`를 가리킴 | 잡음(범위 오류: 가리키는 Order o9 이(가) 범위에 없습니다) | 잡는다고 읽힌다. R8이 참조를 따로 적지는 않는다 |
| rf2 | 주문의 `state`를 적지 않음 | 잡음(필드 state 의 값이 없습니다) | 해당 없음. 주문의 상태는 범위에 적지 않는다 |
| rf3 | 결제되지 않은 주문(`state Draft`)에 환불 자리 | 못 잡음(읽힘) | 해당 없음. 모든 주문이 `Draft`에서 시작해 결제된 주문을 적을 수 없다(§2.5의 ㄱ) |
| rf4 | 줄이 없는 주문 | 못 잡음(읽힘). `at least 1 item`을 읽지 않는다 | 잡는다(R8, 목록의 개수) |
| rf5 | 환불 자리의 `state`를 범위에 적음 | 잡음(생애 주기의 상태라 범위 파일에 적지 않습니다) | 정하지 않았다. 제안은 `fixed` 필드를 적는다고만 한다 |
| rf6 | 재고의 `reserved`를 결제된 주문과 어긋나게 적음(0) | 못 잡음(읽힘) | 해당 없음. `starts at 0`이라 적을 자리가 없다. 결제된 주문의 예약을 둔 처음 상태도 만들 수 없다(§2.5의 ㄱ) |
| rf7 | 환불의 상태에 주문의 상태 값 `Paid`를 하나 더 둠 | 못 잡음(읽힘). 열거값은 어휘 전체가 한 주머니다 | 잡는다(제안 §3.2, 열거값이 어휘 전체에서 겹치지 않음) |
| rf8 | 예시 범위 `small.world`를 환불의 범위로 씀 | 잡음(주문 o1 의 필드 state 의 값이 없습니다) | 같은 범위를 쓸 수 있다고 읽힌다. 두 상태 필드 모두 범위에 적지 않는다 |
| rf9 | `small.world`에 환불 자리 `refund r1: order o1`을 더하고 `place_order`를 검사 | 잡음(필드 state 의 값이 없습니다). `state NotRequested`를 더하면 통과한다. 그 줄은 `RefundOrder`에서 rf5의 오류다 | 충돌이 없다고 읽힌다 |
| rf10 | 같은 주문 `o1`에 환불 자리를 하나 더 둠 | 못 잡음(읽힘) | 잡는다(R8, `each Order: at most 1 Refund`) |

지금 잡음 5, 못 잡음 5. 못 잡은 다섯 가운데 셋(rf4, rf7, rf10)은 제안이 잡고, 둘(rf3, rf6)은 제안에서 그 값을 적을 수 없게 되어 해당이 없다.

### 2.5 제안 문법본에만 필요했던 구문

제안 문법으로 쓰다가 제안에 없어 막힌 곳이다. 지금 문법에서는 생기지 않거나 비틀어서 했던 것이다.

- **ㄱ. 범위가 생애 주기 필드의 처음 값을 인스턴스마다 정하는 꼴.** 제안에서 `Order.state`와 `Stock.reserved`는 `starts at`으로 필드마다 처음 값 하나를 갖고, 범위는 `fixed` 필드만 적는다. 그래서 `RefundOrder`의 범위는 결제된 주문과 그 예약으로 시작할 수 없다. 지금 문법은 대상이 아닌 엔티티의 상태를 정적 값으로 적어 이것을 했다(§2.3의 4). 길은 셋을 생각할 수 있다. 범위가 인스턴스마다 처음 값을 적는 꼴(`order o1: starts in Paid` 따위), 기능 사이의 합성(`place_order`가 만든 도달 상태에서 시작), 또는 `RefundOrder`가 주문의 상태를 보지 않는 것이다. 어느 쪽도 제안에 없다.
- **ㄴ. 사건의 인자가 생애 주기 대상이 아닐 때 대상을 정하는 규칙.** 제안은 사건을 어휘에 한 번 선언하고 인자의 타입을 고정한다(제안 §3.5). 제안 §5.1에 `Cancel(order : Order)`가 있으므로, 환불 자리의 생애 주기가 이 사건을 받으려면 주문에서 환불 자리를 찾아야 한다. `refund of order`는 역방향 개수가 `at most 1`이라 쓸 수 없고(R5), `exactly 1`로 올리면 이 어휘를 쓰는 모든 범위(`small.world` 포함)가 주문마다 환불 자리를 두어야 한다. 사건의 이름을 바꿔 넘기는 길(`handled by`가 `Cancel`을 환불의 사건으로 넘긴다)도 제안에 없다. `Alert(order : Order)`도 같다. 지금 문법은 인자를 자리로만 묶어 이것이 말없이 통했다(§2.3의 2).

제안이 묻게 하는 것도 하나 있다. 제안 문법은 기본값이 없으므로, `Cart.state`와 `Checkout.state`를 `fixed`로 둘지 `changed by lifecycle`로 둘지 정해야 commerce 제안 문법본의 범위를 쓸 수 있다. 장바구니와 주문서의 기능은 아직 없다(P-06 결과의 남은 일).

## 3. 도서 대출

### 3.1 두 본

새 어휘 `Library`다. 회원(`Member`), 책 한 권(`Copy`), 대출 자리(`Loan`)를 둔다. 대출 자리는 회원과 책의 짝마다 하나이고, 예약에서 반납까지 한 번의 대출을 생애 주기(`Idle`, `Waiting`, `Held`, `OnLoan`, `Overdue`, `Returned`, `Expired`)로 나타낸다. 책의 처지(서가, 대출 중, 보관 중)는 따로 상태를 두지 않고 대출 자리들의 상태에서 정의로 읽는다. 사건의 효과는 회원의 빌린 수(`on_loan`)를 바꾼다.

지금 문법(`library.goethe`, 주석 뺌):

```
vocabulary Library                          owner: human

type Count is integer, at least 0

entity Member
  kind    : one of Student, Staff
  on_loan : Count

entity Copy
  title : Title

entity Loan
  copy   : Copy
  member : Member
  state  : one of Idle, Waiting, Held, OnLoan, Overdue, Returned, Expired

define copy_free(loan) : yes or no
  is for every other in loans in Held, OnLoan, Overdue: not other.copy equals loan.copy

define no_hold_queue(loan) : yes or no
  is for every other in loans in Waiting, Held: not other.copy equals loan.copy

define has_room(member) : yes or no
  is not (member.kind is one of Student and member.on_loan at least 1)
     and not (member.kind is one of Staff and member.on_loan at least 2)

define in_good_standing(member) : yes or no
  is for every other in loans in Overdue: not other.member equals member.id

define member_ok(member) : yes or no
  is has_room(member) and in_good_standing(member)

define can_borrow(loan) : yes or no
  is copy_free(loan) and no_hold_queue(loan) and member_ok(member of loan.member)

define can_reserve(loan) : yes or no
  is not copy_free(loan) and no_hold_queue(loan) and in_good_standing(member of loan.member)

event Borrow(loan)
event Return(loan)
event Reserve(loan)
event HoldReady(loan)
event DueReached(loan)
event HoldExpired(loan)
event BorrowRefused(loan)
event ReserveRefused(loan)
event OverdueNotice(loan)
event HoldNotice(loan)

event LoanStarted(loan)
  effect: loan.member on_loan increases by 1

event LoanEnded(loan)
  effect: loan.member on_loan decreases by 1
```

제안 문법(`library.proposed.goethe`, 주석 뺌). 정의의 본문은 셋(`in_good_standing`, `can_borrow`, `can_reserve`)만 다르고, 사건은 모두 `(loan : Loan)`과 `effect: none`(효과 있는 둘은 지금 문법과 같은 효과 줄)이므로 첫 둘만 옮긴다.

```
vocabulary Library
owner: human

type Count is integer, at least 0, no upper bound
type Title is name
type MemberKind is one of Student, Staff
type LoanState is one of Idle, Waiting, Held, OnLoan, Overdue, Returned, Expired

entity Member (singular: member, plural: members)
  kind    : MemberKind, fixed
  on_loan : Count, starts at 0, changed by LoanStarted, LoanEnded

entity Copy (singular: copy, plural: copies)
  title : Title, each Title: at least 1 Copy, fixed

entity Loan (singular: loan, plural: loans)
  copy   : Copy, each Copy: at least 0 Loan, fixed
  member : Member, each Member: at least 0 Loan, fixed
  state  : LoanState, starts at Idle, changed by lifecycle

constraint V1  for every member in members:
               member.on_loan equals sum of 1 for l in loans in OnLoan, Overdue where l.member equals member

constraint V2  for every copy in copies:
               sum of 1 for l in loans in Held, OnLoan, Overdue where l.copy equals copy at most 1

define in_good_standing(member : Member) : yes or no
  is for every other in loans in Overdue: not other.member equals member

define can_borrow(loan : Loan) : yes or no
  is copy_free(loan) and no_hold_queue(loan) and member_ok(loan.member)

define can_reserve(loan : Loan) : yes or no
  is not copy_free(loan) and no_hold_queue(loan) and in_good_standing(loan.member)

event Borrow(loan : Loan)
  effect: none
event LoanStarted(loan : Loan)
  effect: loan.member on_loan increases by 1
```

범위는 두 본이 거의 같다. 제안 문법본은 이름 타입의 값을 나열하는 줄 하나(`values Title: T1, T2`)가 더 있다.

```
world library_small
  member m1: kind Student
  member m2: kind Staff
  copy b1: title T1
  copy b2: title T2
  loan l1: copy b1, member m1
  loan l2: copy b1, member m2
  loan l3: copy b2, member m1
  loan l4: copy b2, member m2
```

### 3.2 확정할 단위의 수

| | 지금 문법 | 제안 문법 |
| --- | --- | --- |
| 어휘의 단위 | 30 (머리 1, 타입 1, 엔티티 3, 필드 6, 정의 7, 사건 12) | 35 (머리 1, 타입 4, 엔티티 3, 필드 6, 제약 2, 정의 7, 사건 12) |
| 어휘의 줄(주석과 빈 줄 뺌) | 40 | 58 |
| 필드 줄 안의 주장(타입 말고) | 0 | 11 (역방향 개수 3, `fixed` 4, `starts at` 2, `changed by` 2) |
| 범위의 단위 | 9 | 10 (`values Title` 한 줄) |

단위가 다섯 는 것은 이름 있는 타입 셋(`Title`, `MemberKind`, `LoanState`)과 어휘 제약 둘(V1, V2)이다. 줄이 18 는 것 가운데 10은 효과 없는 사건의 `effect: none`이다. V1과 V2는 지금 문법에서는 어휘에 적을 자리가 없어 기능의 불변식으로 써야 하는 문장이다(§3.3의 7). 제안 문법에서는 소유자가 어휘에서 확정하고, 이 어휘를 쓰는 모든 기능이 지킬 의무가 된다(제안 §3.6). 그러므로 단위가 늘어난 만큼 기능 쪽에서 AI가 쓰고 판별 질문으로 넘어갈 문장이 준다.

### 3.3 지금 문법본에서 비틀거나 뺀 곳

1. **대출 자리를 범위에 미리 둔다.** 인스턴스를 만드는 효과가 없으므로 회원과 책의 짝마다 자리를 하나 두고 `Idle`에서 시작한다(제안 §8의 13의 "미리 둔 자리"). 한 자리는 한 번의 대출만 나타내므로, 같은 회원이 같은 책을 반납한 뒤 다시 빌리는 경우는 작은 범위에 없다(요청문의 "정하지 않은 것").
2. **사건은 대상 하나만 가리킨다.** 누가 무엇을 빌리는지는 사건의 인자가 아니라 대출 자리의 필드로 정해진다. 그리고 한 자리의 반납(`Return(l1)`)이 다른 자리(`l2`)의 상태를 바꾸지 못한다. 그래서 "예약된 책이 반납되면 따로 둔다"(LQ7)를 도서관이 보내는 따로의 사건 `HoldReady(l2)`로 두고, 정의 `copy_free`로 책이 정말 돌아왔는지를 조건으로 본다.
3. **예약의 순서를 뺐다.** 한 권에 예약을 한 사람까지만 받도록 요청을 줄였다(LQ6). 먼저 온 순서를 적으려면 순서 있는 관계나 예약 시각이 필요한데, 지금 문법의 효과는 수를 늘리고 줄이는 것뿐이다(제안 §5.2의 "순서 있는 관계"). 제안 문법에도 없으므로 두 본이 같은 요청을 쓴다.
4. **종류별 한도를 정의 안의 수로 적었다.** 종류는 열거값이라 필드를 가질 수 없으므로 "학생 1권, 교직원 2권"을 `has_room`의 본문에 적었다. 종류가 늘면 정의의 본문이 는다. 회원마다 한도 필드를 두는 길은 같은 종류의 회원끼리 한도가 다른 범위를 허락하므로 쓰지 않았다.
5. **참조 필드를 이어 읽을 수 없다.** `loan.member`의 값은 회원의 이름이고 회원 자신이 아니다(`guide-ai.md` §5). 그래서 `loan.member.kind`는 읽히지만 평가에서 "알 수 없는 필드: kind"로 실패한다. 정의에 회원을 넘길 때는 `member of loan.member`로 찾아 넘겼다(§3.4의 ln12).
6. **모음의 이름이 `copys`다.** 모음의 이름은 엔티티 이름의 소문자 뒤에 `s`를 붙인 것이다. `copies`로 쓰면 읽히지만 평가에서 "알 수 없는 이름: copies"로 실패한다(§3.4의 ln13, 제안 §1.4의 `categorys`). 지금 초안의 정의는 책 전체의 모음을 쓰지 않아 걸리지 않았다. 기능이 "모든 책"을 말하려면 `copys`로 써야 한다.
7. **회원의 빌린 수와 대출 자리의 관계를 어휘가 말하지 못한다.** `on_loan`은 사건의 효과로 바뀌는 수 필드이고, 대출 중이거나 연체 중인 자리의 수와 같아야 한다. 지금 문법에는 어휘 제약이 없으므로 이것은 기능의 불변식이 지켜야 한다(`place_order`의 I2가 `Stock.reserved`를 지키는 것과 같은 꼴). 책 한 권이 한꺼번에 한 자리에서만 나가 있다는 것도 같다. 범위에 `on_loan 5`를 적어도 어휘와 범위의 읽기는 잡지 않는다(§3.4의 ln6).
8. **기한은 일 단위인데 `within`은 초만 받는다.** 반납 기한(14일)은 타이머 사건 `DueReached`로 적히므로 수가 어휘에 오지 않는다. 보관 기한(3일)을 `within` 문장으로 쓰려면 C-07이 초로 바꿔 써야 한다(259200초).
9. **효과 없는 사건을 어휘에 선언했다.** 지금 검사기는 이 선언에서 이름과 인자만 읽고, 기능의 `observes`와 견주지 않는다. 예시 어휘 `commerce.goethe`는 효과 있는 사건만 선언하는 관례이고, 이 초안은 사건 목록을 어휘에 두려고 모두 선언했다(환불 초안도 같다). 선언하지 않아도 검사기의 동작은 같다.

`Title`은 선언하지 않은 이름 타입이다. 지금 검사기는 선언되지 않은 타입 이름을 모두 이름 타입으로 받는다(제안 §1.3의 (나)). 같은 뜻으로 읽히지만, 잘못 적어도 잡히지 않는다(§3.4의 ln7).

### 3.4 검사기가 잡는 것과 잡지 못하는 것

| # | 바꾼 것 | 지금 | 제안 |
| --- | --- | --- | --- |
| ln1 | 회원의 종류 값을 잘못 적음(`Studnet`) | 잡음(필드 kind 의 값 Studnet 이(가) 어휘에 없습니다) | 잡는다고 읽힌다(R8, 열거 타입의 값) |
| ln2 | 대출 자리가 범위에 없는 회원 `m3`를 가리킴 | 잡음(가리키는 Member m3 이(가) 범위에 없습니다) | 잡는다고 읽힌다. R8이 참조를 따로 적지는 않는다 |
| ln3 | 대출 자리의 회원을 적지 않음 | 잡음(필드 member 의 값이 없습니다) | 잡는다(제안 §3.3, `fixed` 필드는 범위에 값이 있다) |
| ln4 | 대출 자리의 상태를 범위에 적음 | 잡음(생애 주기의 상태라 범위 파일에 적지 않습니다) | 정하지 않았다 |
| ln5 | 같은 회원과 책의 대출 자리를 하나 더 둠 | 못 잡음(읽힘) | 못 잡는다. 권장안(목록 A)에는 참조 필드 짝의 유일성이 없다. 버린 선택지 B의 `unique : copy, member`가 있어야 잡는다 |
| ln6 | 회원의 빌린 수를 대출과 어긋나게 적음(`on_loan 5`) | 못 잡음(읽힘) | 해당 없음. `starts at 0`이라 적을 자리가 없다. 적었다면 V1을 기능의 탐색이 처음 상태에서 본다 |
| ln7 | 필드의 타입 이름을 잘못 적음(`Titel`) | 못 잡음(읽힘) | 잡는다(R1) |
| ln8 | 정의의 결과 타입을 `Count`로 | 잡음(결과 타입 Count 은(는) 수인데 본문은 조건(yes or no)입니다) | 잡는다(R6) |
| ln9 | 효과의 대상 필드를 수가 아닌 필드로(`kind`) | 잡음(효과의 대상이 어휘에 선언된 수 필드가 아닙니다) | 잡는다(제안 §3.5) |
| ln10 | 회원 줄을 모두 지움 | 잡음(가리키는 Member m1 이(가) 범위에 없습니다) | 잡는다고 읽힌다(ln2와 같다) |
| ln11 | `type Count`의 `at least 0`을 지움 | 못 잡음(읽힘. 같은 출력) | 잡는다(R4, 경계 둘) |
| ln12 | 정의에 참조 필드의 값을 그대로 넘김(`member_ok(loan.member)`) | 못 잡음(읽힘). 정의를 평가하면 "알 수 없는 필드: kind" | 해당 없음. 제안에서는 이것이 맞는 식이다(§3.5의 ㄴ) |
| ln13 | 모음을 영어 복수형으로 씀(`copies`) | 못 잡음(읽힘). 정의를 평가하면 "알 수 없는 이름: copies" | 해당 없음. 제안에서는 적은 복수형이 맞는 식이고, `copys`가 R1의 오류다 |

지금 잡음 7, 못 잡음 6. 못 잡은 여섯 가운데 둘(ln7, ln11)은 제안이 잡고, 셋(ln6, ln12, ln13)은 제안에서 그 글이 맞는 식이 되거나 적을 자리가 없어진다. ln5는 제안도 잡지 않는다.

ln12와 ln13은 읽기는 통과하고 평가에서 실패한다. 기능의 탐색이 그 정의를 평가하는 상태에 닿아야 드러나므로, 기능이 그 정의를 쓰지 않으면 끝내 드러나지 않는다.

### 3.5 제안 문법본에만 필요했던 구문

- **ㄱ. 엔티티끼리의 같음.** V1의 `l.member equals member`와 `in_good_standing`의 `other.member equals member`는 엔티티 값끼리 견준다. 지금 문법은 `member.id`(인스턴스 이름)로 견주는데, 제안은 "모든 인스턴스의 `id`는 이름"이라는 기본값을 없앤다고만 하고(제안 §1.2, §3.1의 2) 엔티티끼리의 같음이나 `id`를 정하지 않았다. 제안 §5.1은 이 꼴을 쓰지 않아 드러나지 않았다.
- **ㄴ. 참조 필드를 이어 읽는 경로.** 제안 문법본은 `loan.member`를 회원 자신으로 읽고(`member_ok(loan.member)`, 효과의 대상 `loan.member`), `loan.member.kind`도 쓸 수 있다고 보았다. 제안의 structure 대응(제안 §2.2, "필드마다 투영이 있다")에서 따라 나오는 읽기지만, 제안은 참조 필드의 값이 무엇인지와 경로를 이어 읽는 규칙을 적지 않았다. 지금 문법에서는 이것이 평가 오류다(§3.3의 5).

제안 §5.2가 도서 대출에 필요하리라고 짚은 것 가운데 이 초안이 쓰지 않은 것이 넷이다. 상태로 거른 개수(`each Member: at most 5 Loan in Active`)는 쓰지 않았다. 한도를 종류마다 정의(`has_room`)로 적고, 책의 배타는 어휘 제약 V2의 합으로 적었다. 인스턴스의 생성은 미리 둔 자리로 피했다. 순서 있는 관계는 요청을 줄여 피했다(§3.3의 3). 관계를 더하고 빼는 효과(`adds`, `removes`)는 예약을 엔티티(대출 자리의 상태)로 두어 필요 없었다.

## 4. 두 어휘에서 함께 본 것

### 4.1 is-a와 결정 32

결정 32는 "P-06의 어휘가 한 종류에만 있는 필드를 요구하면" is-a를 다시 열고 닫힌 합(`kinds:`)부터 검토한다고 했다. 두 어휘에서 그런 필드는 나오지 않았다.

- 도서 대출의 회원 종류(학생, 교직원)는 대출 한도만 다르다. 제안 문법본은 열거 타입 `MemberKind`의 필드 `kind`와 정의 `has_room`으로 적었다. 학번이나 교번처럼 한 종류에만 있는 식별자는 요청문(LQ1~LQ10)이 쓰지 않는다.
- 환불에는 종류가 없다.

그러므로 이 비교는 결정 32를 다시 열 조건을 채우지 않는다. 다만 한도가 종류마다 다르다는 사실이 종류에 붙지 않고 정의의 본문에 흩어진다(§3.3의 4). 종류가 늘거나 종류마다 다른 수가 여럿 생기면, 열거값에 수를 붙이는 꼴이나 종류를 엔티티로 두는 길이 다시 검토될 수 있다. 이것은 결정 32의 조건(한 종류에만 있는 필드)과는 다른 조건이다.

### 4.2 두 문법이 같은 곳

두 본에서 같은 것은 식의 문법(`for every`, `sum of`, `not (... and ...)`), 정의의 본문(셋 말고), 효과의 꼴(`<대상> <필드> increases by <식>`), 범위의 인스턴스 줄이다. 미리 둔 자리, 대상 하나를 가리키는 사건, 한 사람만 받는 예약은 지금 검사기의 한계이거나 요청을 줄인 것이어서 제안 문법본에서도 그대로다. 제안은 어휘의 구문을 바꾸고, 검사기의 모델(기능 하나에 생애 주기 하나, 사건마다 대상 하나)은 바꾸지 않는다(제안 §5.2의 "검사기의 일반화가 따로 필요하다").

### 4.3 환불 줄을 예시 어휘에 더하면

P-06 할 일 4가 확정본을 `prototype/`에 넣을 때를 미리 사본에서 보았다. `prototype/commerce.goethe`의 끝에 `commerce-additions.goethe`의 줄을 붙인 사본이다.

- `python3 goethe.py check place_order.goethe`와 `python3 goethe.py questions place_order.goethe`의 출력은 붙이기 전과 글자까지 같았다(종료 0). 새 엔티티와 사건은 `place_order`가 쓰지 않고, 새 정의가 없어 변이도 늘지 않는다(35개 그대로).
- `run_demo.sh`의 출력에서는 9번 `audit`의 해시 두 줄(진술 해시, 승인 기록에 적을 해시)만 바뀌었다.
- 적합성 묶음 207개 가운데 32개의 기대 출력이 바뀌었다. 감사와 증거의 해시가 든 20개와, 예시 어휘를 사본으로 둔 시험 자료와 견주는 `diff` 사례 12개(`c20-f13-*diff*` 10, `fix-diff-*-3-hidden` 2)다. 뒤의 12개는 시험 자료의 사본 어휘를 함께 넓히면 판정이 그대로일 것으로 보이지만 확인하지 않았다.
- `goethe-playground/site/`가 예시 어휘의 글을 담고 있으므로(`engine/examples.json` 따위) 다시 찍어야 한다.

`prototype/small.world`는 바꿀 필요가 없다. `place_order`의 범위에 환불 자리가 없어도 읽히고, 넣으면 오히려 §2.4의 rf9처럼 `RefundOrder`와 어긋난다.

## 5. 이 문서가 정하지 않는 것

- 어휘 문법 제안의 채택 여부. 결정 36의 절차를 따른다. 이 비교는 그 평가의 재료다.
- 두 어휘의 확정. 지금 문법본의 문장은 소유자가 하나씩 확정한다(P-06 할 일 3). 제안 문법본은 확정하지 않는다(결정 33).
- §2.5와 §3.5의 구문을 제안에 더할지. 더한다면 그것은 제안을 고치는 일이고, 그 자체가 결정 36의 대상이다.
- 확정본을 `prototype/`에 넣는 일(P-06 할 일 4)과 기능 파일(C-07).
