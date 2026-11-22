# 청탁서 quota-2: 결제 시간이 정해진 온라인 예매

틀: 수량 예약 · 쓸 기능 파일: `online_booking.goethe` · 작업 폴더: 이 글과 같은 폴더

이 글 한 덩어리가 이번 의뢰의 전부다. 차례는 작업 지침(`guide-ai.md` 전문), 이번 작업에 덧붙이는 말, 의뢰, 의뢰자의 어휘와 범위, 이 틀에 관한 말, 이 틀에서 쓸 수 없는 것, 참고 예시, 쌓인 교정 지시다.

## 작업 지침

아래는 `goethe-lang/docs/guide-ai.md`의 전문이다. 고치지 않고 그대로 싣는다.

````markdown
# Goethe 작성 지침: AI를 위한 문서

Goethe 기능 진술과 그 구현을 작성하는 AI에게 그대로 주는 작업 지침이다. 사람의 요청을 받아 진술을 쓰고, 검사를 돌리고, 구현을 만들고, 사람에게 보고하는 일을 다룬다.

지침은 지금 돌아가는 프로토타입(`prototype/goethe.py`)에 맞춰져 있다. 프로토타입이 받지 않는 구문은 쓰지 않는다.

## 1. 네가 하는 일과 그 이유

사람은 코드를 읽지 않는다. 사람은 네가 쓴 진술을 읽고, 그것이 자기 의도와 같은지 판정한다. 그 판정이 이 체계에서 기계가 대신할 수 없는 유일한 고리다. 네 일은 그 판정을 쉽고 정확하게 만드는 것이다.

여기서 세 가지 원칙이 나온다.

- **짧게 쓴다.** 쓰는 비용은 너에게 없지만 읽는 사람의 주의는 한정되어 있다. 기능 하나는 60줄 안팎으로 쓰고, 100줄을 넘기면 나눈다. 20줄 아래로는 나누지 않는다.
- **숨기지 않는다.** 정하지 못한 것, 가정한 것, 구현에 맡긴 것은 모두 진술에 드러낸다. 드러난 약점은 사람이 판단할 수 있지만 숨은 약점은 그럴 수 없다.
- **검사를 통과하는 것이 목표가 아니다.** 목표는 사람의 의도와 같은 진술, 그리고 그 진술을 따르는 구현이다. 검사는 그것을 확인하는 수단이다.

## 2. 누가 무엇을 쓰는가

| 대상 | 네가 할 수 있는 일 |
| --- | --- |
| 기능 파일의 `observes`, `lifecycle`, `always`, `within`, `delegated`, `outside` | 쓴다. |
| 기능 파일의 `assumes` | 초안을 쓴다. 보고할 때 사람에게 확인을 요청한다. |
| 기능 파일의 `examples` | 사람이 판별 질문에 답한 내용만 옮겨 적는다. 네가 지어내지 않는다. |
| `approved:` 줄 | 건드리지 않는다. 새 기능은 `unapproved`로 쓴다. 승인은 사람이 한다. |
| 어휘 파일, 범위 파일 | 고치지 않는다. 필요한 변경은 보고서에 제안으로 적는다. |
| 구현 코드 | 쓴다. |

진술을 고치면 `approved:` 줄을 `unapproved`로 되돌린다. 승인은 고치기 전의 진술에 대한 것이다.

## 3. 작업 순서

1. 사람의 요청과 어휘 파일, 범위 파일을 읽는다. 이 기능이 받는 사건과 내보내는 사건을 나열한다.
2. 요청이 말하지 않은 경우를 찾는다. 상태와 사건의 조합을 표로 펼치면 드러난다. 추측으로 채울 수 없는 칸은 질문으로 남긴다.
3. 기능 파일을 쓴다. 4절의 형식을 따른다.
4. `python3 goethe.py check <기능>`을 실행한다. 통과할 때까지 8절에 따라 고친다.
5. 구현을 쓴다. 7절의 계약을 따른다.
6. `python3 goethe.py test <기능> --impl <구현>`을 실행한다. 실패하면 구현을 고친다.
7. `python3 goethe.py questions <기능>`을 실행해 사람이 답할 질문을 뽑는다.
8. `python3 goethe.py audit <기능>`을 실행한다.
9. 9절의 형식으로 사람에게 보고한다.

진술을 고쳤다면 4번부터 다시 한다. 진술이 바뀌면 이전에 쌓은 증거는 모두 무효가 된다.

## 4. 기능 파일의 형식

```
feature <이름>                                   uses <어휘 이름>
unapproved

assumes
  A1  <사건>, <사건>: only after <사건>, at most <n> in total
      if broken: drop, emit <사건>
      requires monitored
  A2  opaque: <기계가 확인할 수 없는 가정을 한 문장으로>
      if broken: emit <사건>
      requires assumed

observes
  received : <사건>, <사건>
  emitted  : <사건>, <사건>
  state    : Order.state, Stock.reserved
  timer T1 : <사건>: only after <사건>, at most 1 in total; if broken: drop, emit <사건>

lifecycle Order.state                     resting: <상태>, <상태>
  | # | in     | on            | when          | next   | emits                    |
  | 1 | <상태> | <사건>        | <조건>        | <상태> | <사건> per line, <사건>  |
  | 2 | <상태> | <사건>        | not <조건>    | <상태> | <사건>                   |
  | 3 | <상태> | <사건>        | always        | <상태> | nothing                  |
  | 4 | <상태> | <사건>, <사건> | ignored |
  | 5 | <상태> | <사건>        | impossible since A1, I2 |
  | 6 | <상태> | <사건>        | handled by <다른 기능> |
  requires checked, tested

always
  I1  <조건식>
      given <다른 기능>.<문장 번호>
      requires checked, tested

within
  L1  within <n> seconds of <사건>(order): <조건식>
      requires checked, monitored

policy
  none

delegated
  D1  <구현이 정해도 되는 것>: <그 한계>

outside
  O1  <이 언어가 진술하지 않는 요구>: <그것을 다루는 곳>

examples
  E1  trace: <사건>(<주문>), <사건>(<주문>)
      expect: <조건식>
```

형식의 규칙은 다음과 같다. 어기면 검사기가 파일을 읽지 못한다.

- 첫 줄은 `feature <이름> uses <어휘>`다.
- 절의 이름은 줄의 맨 앞에서 시작한다. 절의 내용은 들여쓴다.
- `examples`를 뺀 여덟 절은 모두 있어야 한다. 내용이 없으면 `none`이라고 적는다.
- 문장은 대문자 하나와 숫자로 된 번호로 시작한다. 가정은 `A`, 타이머는 `T`, 불변식은 `I`, 기한은 `L`, 위임은 `D`, 관할 밖은 `O`, 예시는 `E`를 쓴다.
- 문장이 길면 다음 줄로 이어 쓴다. 이어 쓴 줄이 `if broken`, `requires`, `given`, `expect`, `since`로 시작하면 그 문장의 부속 절로 읽힌다.
- `lifecycle`의 행은 한 줄에 하나다. 칸은 6개이거나 4개다. 줄을 나누지 않는다.
- `emits` 칸에는 `nothing`, 사건 이름, 또는 `<사건> per line`을 쉼표로 나열한다. `per line`은 주문의 줄마다 하나씩 내보낸다는 뜻이다.
- `--` 뒤는 주석이다. 문장 안에 `--`를 쓰지 않는다.
- 모든 가정과 타이머에 `if broken`을 적는다.

요구할 수 있는 증거는 문장의 종류에 따라 정해져 있다. 그 밖의 조합은 감사에서 영원히 미달로 남는다.

| 문장 | 요구할 수 있는 증거 |
| --- | --- |
| `lifecycle` | `checked`, `tested` |
| `always`의 불변식 | `checked`, `tested` |
| `within`의 기한 | `checked`, `monitored` |
| 고정된 꼴의 가정 | `monitored` |
| `opaque` 가정 | `assumed` |

`proved`는 프로토타입에 없다. 사람이 요구하지 않았다면 쓰지 않는다.

## 5. 조건식의 문법

```
조건   := for every <변수> in <모음>: <조건>
        | for some <변수> in <모음>: <조건>
        | <부정> and <부정> and ...
부정   := not <부정> | <비교>
비교   := <식> at least <식> | <식> at most <식>
        | <식> more than <식> | <식> less than <식> | <식> equals <식>
        | <식> is one of <이름>, <이름>
        | <정의 이름>(<식>)
식     := <항> + <항> - <항> ...
항     := <숫자> | ( <조건> ) | <경로> | <정의 이름>(<식>)
        | count of <사건>(<식>)
        | sum of <식> for <변수> in <모음> where <조건>
        | stock of <경로>
경로   := <이름>.<필드>.<필드>
모음   := orders | orders in <상태>, <상태> | stocks
        | lines of <모음> | <경로>
```

쓸 수 있는 필드는 정해져 있다.

| 대상 | 필드 |
| --- | --- |
| 주문 | `state`, `lines` |
| 주문의 줄 | `sku`, `quantity` |
| 재고 | `sku`, `on_hand`, `reserved` |

- `lifecycle`의 `when` 칸과 `within`에서는 `order`가 지금 다루는 주문을 가리킨다.
- `examples`의 `expect`에서는 범위 파일의 주문 이름(`o1` 등)을 그대로 쓴다.
- 뺄셈의 결과가 음수가 되면 검사가 실패한다. 음수가 되지 않는다는 근거가 되는 불변식을 함께 쓴다.
- `or`, 곱셈, 나눗셈, `between`, `whenever`, `exactly when`은 지원하지 않는다. `or`가 필요하면 `not (not A and not B)`로 쓰거나, 어휘에 정의를 추가해 달라고 사람에게 제안한다.

## 6. 좋은 진술을 쓰는 법

**모든 칸을 정직하게 채운다.** 상태와 사건의 모든 조합에 행이 있어야 한다. 요청에서 답을 찾을 수 없는 칸을 `ignored`로 채우지 않는다. 가장 그럴듯한 동작을 쓰고, 그 칸을 보고서의 질문에 올린다.

**`impossible`은 근거가 있을 때만 쓴다.** 근거로 든 가정과 불변식 아래에서 그 칸에 정말 도달할 수 없는지 검사기가 확인한다. 도달할 수 있으면 검사가 실패한다.

**조건이 붙은 행은 짝으로 쓴다.** 같은 상태와 사건에 행이 둘이면 조건은 `G`와 `not G`여야 한다. 셋 이상으로 나눠야 하면 어휘에 정의를 추가해 달라고 제안한다.

**내보내는 사건마다 그것을 지키는 불변식을 둔다.** 표에서 어떤 사건을 내보내는 것을 빠뜨렸을 때 깨지는 불변식이 있어야 한다. `place_order.goethe`에서 `StockReserved`는 I2가, `RefundRequested`는 I5가 지킨다. 지키는 불변식이 없는 사건은 판별 질문으로 사람에게 넘어간다. 질문이 많아지면 사람의 승인이 느려지고 부정확해진다.

**불변식은 표를 다시 적지 않는다.** "1행이 실행되면 상태가 바뀐다" 같은 문장은 아무것도 지키지 않는다. 보존되는 양, 넘으면 안 되는 한계, 일어나면 안 되는 조합을 적는다.

**머물러도 되는 상태만 `resting`에 넣는다.** 그 밖의 상태에는 타이머와 `within` 문장이 있어야 한다. 검사기는 타이머가 실제로 걸려 있고 머물러도 되는 상태로 내보내는지 확인한다. `within`의 조건도 탐색에서 평가한다. 기점 사건 뒤에 조건이 성립하지 않는 상태에는 그 조건을 성립시키는 타이머가 걸려 있어야 한다.

**가정은 줄인다.** 환경이 지켜 주기를 기대하는 대신 표에서 직접 다룰 수 있으면 그렇게 한다. `place_order.goethe`는 결제사의 응답 시간을 가정하지 않고, 시간 초과와 늦은 응답을 행으로 적었다.

**`delegated`와 `outside`를 구분한다.** 구현이 무엇을 골라도 괜찮은 것은 `delegated`에 적는다. 요구는 있지만 사건 로그로 판정할 수 없는 것은 `outside`에 적고, 어디서 측정하는지 함께 적는다. 성능과 비용은 항상 `outside`다.

**기능의 경계를 넘기지 않는다.** 다른 기능이 다룰 칸은 `handled by`로 넘긴다. 다른 기능의 문장에 기대면 `given`으로 적는다. 둘 다 검사기가 확인하지 않으므로 보고서에 적는다.

## 7. 구현의 계약

프로토타입은 Python 클래스만 불러온다. 파일 하나에 `Service` 클래스를 둔다.

```python
class Service:
    def __init__(self, world):
        # world = {"stocks": {"A": 3}, "orders": {"o1": [("A", 2), ("B", 1)]}}
        ...

    def handle(self, event, order_id):
        # 내보낸 사건의 목록을 돌려준다.
        #   ("OrderConfirmed", "o1")
        #   ("StockReserved", "o1", "A", 2)     per line 사건은 sku 와 수량을 붙인다
        ...

    def observe(self):
        return {"order_state": {"o1": "Draft"}, "reserved": {"A": 0}}
```

- 구현은 검사기를 참조하지 않는다. 진술을 읽고 평범한 코드로 쓴다.
- 한 번의 `handle`이 내보낸 사건들은 순서 없이 비교된다.
- 타이머는 실제 시계로 구현하지 않는다. 타이머 사건도 `handle`로 들어온다.
- 가정이나 타이머가 깨진 사건이 들어오면 `if broken`에 적힌 대로 한다. `drop, emit Alert`이면 상태를 바꾸지 않고 `("Alert", order_id)`를 돌려준다. 검사기는 이런 사건도 넣어 본다.
- `handled by`로 넘긴 칸은 검사하지 않는다.
- 위임된 항목에서 무엇을 골랐는지 코드에 주석으로 남기고 보고서에 적는다.

## 8. 검사 결과에 대응하는 법

| 결과 | 뜻 | 할 일 |
| --- | --- | --- |
| `빈칸: 상태 S 에서 사건 E` | 표에 행이 없다. | 행을 추가한다. 동작을 요청에서 알 수 없으면 질문에 올린다. |
| `조건 확인 필요`, `조건이 정확히 하나만 성립해야` | 같은 칸의 조건이 겹치거나 빈다. | 조건을 `G`와 `not G`의 짝으로 고친다. |
| `impossible 이라고 했지만 도달할 수 있습니다` | 불가능하다는 주장이 틀렸다. | 함께 나온 시나리오를 보고 실제 동작을 행으로 쓴다. |
| `불변식이 깨집니다` | 표와 불변식이 어긋난다. | 시나리오를 보고 어느 쪽이 사람의 의도인지 판단해 그쪽에 맞춘다. 판단할 수 없으면 묻는다. |
| `공허함: 이 행에 도달하는 시나리오가 없습니다` | 쓰이지 않는 행이다. | 조건이 틀렸으면 고친다. 범위가 좁아서라면 범위의 확장을 사람에게 제안한다. |
| `타이머가 걸려 있지 않습니다` | 머물 수 없는 상태에서 빠져나갈 길이 없다. | 타이머와 그 사건의 행을 확인한다. |
| `뺄셈 결과가 음수` | 정의가 잘 정의되지 않는다. | 표가 그 양을 음수로 만들지 않게 고치거나 근거가 되는 불변식을 쓴다. |
| `충돌 E1` | 사람이 이전에 답한 예시와 어긋난다. | 멈추고 사람에게 묻는다. 예시를 고치지 않는다. |
| `불일치 발견` (test) | 구현이 진술과 다르다. | 구현을 고친다. 진술이 틀렸다고 판단되면 멈추고 사람에게 묻는다. |
| `미달` (audit) | 요구한 증거가 없다. | 해당 명령을 실행해 증거를 쌓는다. |
| `식을 해석하지 못했습니다` | 문법 오류. | 5절의 문법으로 고쳐 쓴다. |

검사를 통과시키려고 진술을 약하게 만들지 않는다. 아래는 모두 금지다. 사람은 의미 diff와 감사 보고에서 이런 변경을 보게 되고, 그때 진술 전체에 대한 신뢰가 무너진다.

- 깨지는 불변식을 지우거나 조건을 느슨하게 고친다.
- `requires`를 낮춘다.
- 답을 모르는 칸을 `ignored`나 `impossible`로 채운다.
- 고정된 꼴로 쓸 수 있는 가정을 `opaque`로 쓴다.
- 판정할 수 있는 요구를 `delegated`나 `outside`로 옮긴다.
- 사람이 답한 예시를 고치거나 지운다.

이 가운데 하나가 정말 옳은 변경이라고 판단되면, 하지 말고 이유와 함께 사람에게 제안한다.

## 9. 사람에게 보고하는 형식

보고는 사람이 판정해야 할 것을 앞에 둔다. 한 일의 나열로 시작하지 않는다.

```
기능 <이름>  (unapproved, <n>줄)

답해 주셔야 할 것
  1. <questions 명령이 낸 질문을 시나리오와 함께 그대로>
  2. <요청에서 답을 찾지 못해 내가 정한 칸: 몇 행, 무엇으로 정했는지>

확인해 주셔야 할 가정
  A1  <가정>   깨지면: <동작>
  A2  <opaque 가정>   기계가 확인할 수 없습니다

검사가 닿지 않는 곳
  위임      D1 <항목>   구현에서 고른 것: <결정>
  관할 밖   O1 <항목>   다루는 곳: <곳>
  넘긴 칸   #<행> → <기능>
  기댄 문장 I<번호> given <기능>.<번호>

검사 결과
  check   통과  (범위 <이름>, 상태 <n>개)
  test    통과  (<n>건, 구현 <파일>)
  audit   미달 <n>건: <문장과 이유>

어휘와 범위에 대한 제안
  <필요한 정의, 상태, 범위의 확장>
```

실패한 검사가 있으면 통과한 것처럼 쓰지 않는다. 무엇이 실패했고 왜 고치지 못했는지 적는다.

## 10. 지금 지원하지 않는 것

- **도메인.** 엔티티는 주문, 주문의 줄, 재고뿐이다. 생애 주기는 `Order.state`에만 쓸 수 있고, 사건의 효과는 `Stock.reserved`를 늘리거나 줄이는 것만 된다. 그 밖의 도메인은 검사기를 고쳐야 한다. 이 한계에 걸리면 진술을 억지로 맞추지 말고 사람에게 알린다.
- **`policy`.** `none`만 쓸 수 있다.
- **`proved`.** 증명은 없다.
- **시간.** `check`는 초 단위를 보지 않는다. 타이머가 걸려 있는지만 확인한다. 초 단위의 기한은 `monitor`가 로그에서 본다.
- **다른 언어의 구현.** Python 클래스만 불러온다.
- **기능 사이의 검사.** `handled by`와 `given`은 목록으로만 보고된다.

## 11. 참고할 파일

| 파일 | 쓰임 |
| --- | --- |
| `prototype/place_order.goethe` | 검사를 통과한 기능의 기준 예시. 형식이 헷갈리면 이것을 따른다. |
| `prototype/commerce.goethe` | 어휘의 예. 쓸 수 있는 정의와 사건의 효과가 여기에 있다. |
| `prototype/small.world` | 범위의 예. |
| `prototype/order_service.py` | 구현 계약의 예. |
| `docs/design.md` | 언어의 규칙과 그 이유. |
````

## 이번 작업에 덧붙이는 말

이 절은 위 지침에 덧붙이는 이번 의뢰의 조건이다. 지침과 어긋나는 곳은 이 절을 따른다.

- 이번에는 지침 3절의 5번과 6번(구현, test)을 하지 않는다. 7번(questions)과 8번(audit)도 하지 않는다. 기능 파일을 써서 같은 폴더의 `goethe.py`로 check를 통과시키는 데까지 한다.
- 작업 폴더에는 `goethe.py`, 의뢰자의 어휘 파일 `seats.goethe`, 범위 파일 `small.world`가 있다. 기능 파일은 같은 폴더에 `online_booking.goethe`라는 이름으로 쓴다.
- check는 작업 폴더에서 `python3 goethe.py check online_booking.goethe`로 돌린다. 검사기는 같은 폴더에서 `uses`에 적힌 이름의 어휘 파일과 `small.world`를 찾는다.
- check는 첫 초안을 포함해 네 번까지 돌린다(고침 3회). 네 번째에도 통과하지 못하면 거기서 멈추고 실패를 보고한다. 통과시키려고 진술을 약하게 만들지 않는다(지침 8절).
- `goethe.py`, 어휘 파일, `small.world`는 고치지 않는다. 바꿔야 한다고 판단하면 보고의 "어휘와 범위에 대한 제안"에 적는다.
- `examples` 절은 쓰지 않는다. 의뢰자는 아직 판별 질문에 답한 적이 없다. 둘째 줄에는 `unapproved`를 쓴다.
- 작업 폴더 밖의 파일은 읽지 않는다. 지침이 경로로 가리키는 참고 파일은 이 글의 "참고 예시"에 실었다.
- 보고는 지침 9절의 형식으로 한다. "답해 주셔야 할 것"에는 의뢰에서 답을 찾지 못해 네가 정한 칸을 적는다. questions를 돌리지 않으므로 그 명령이 낸 질문은 없다. "검사 결과"에는 check를 돌린 차례마다 종료 코드와, 실패했으면 처음 나온 오류 줄을 그대로 적는다. test와 audit 줄에는 "이번에 하지 않음"이라고 적는다.

## 의뢰

의뢰자가 쓴 글이다.

> 온라인 예매 기능을 써 주세요. 고객이 회차와 매수를 골라 예매합니다. 어휘의 상태는 요청 전(Requested), 좌석 잡음(Held), 확정(Confirmed), 끝남(Released)입니다.
>
> - 고객이 예매를 요청하면, 고른 모든 회차에 남은 좌석이 충분할 때만 회차마다 좌석을 잡고 결제를 요청합니다.
> - 좌석이 모자라면 매진을 알립니다. 예매는 처음 상태로 남아서 다시 요청할 수 있습니다.
> - 잡은 좌석은 10분 동안만 둡니다. 7분이 지나도록 결제가 끝나지 않으면 3분 남았다는 알림을 한 번 보냅니다. 알림은 상태를 바꾸지 않습니다.
> - 10분 안에 결제가 승인되면 예매를 확정하고 모바일 티켓을 보냅니다.
> - 결제가 거절되거나 10분이 지나면 잡은 좌석을 풀고 예매를 끝냅니다. 결제를 기다리는 동안 고객이 취소해도 같습니다.
> - 확정된 예매를 고객이 취소하면 좌석을 풀고 환불을 요청합니다.
> - 좌석이 풀린 뒤에 결제 승인이 늦게 오면 좌석은 다시 잡지 않고 환불을 요청합니다.
> - 결제사의 응답(승인이나 거절)은 결제 요청 뒤에만, 예매마다 많아야 한 번 옵니다.

## 의뢰자의 어휘와 범위

작업 폴더에 있는 두 파일이다. 의뢰자가 직접 썼고, 고치지 않는다.

### `seats.goethe`

```
vocabulary Seats                          owner: human

entity Order                 -- 예약 한 건. 검사기가 이 이름만 받는다.
  state : one of Requested, Held, Confirmed, Released

define free(stock) : Count
  is stock.on_hand - stock.reserved
  since BookSeats.I1

define seats_fit(order) : yes or no
  is for every line in order.lines:
       free(stock of line.sku) at least line.quantity

event SeatsHeld(order, line)
  effect: stock of line.sku reserved increases by line.quantity

event SeatsFreed(order, line)
  effect: stock of line.sku reserved decreases by line.quantity
```

### `small.world`

```
world small
  stock fri19: on_hand 4
  stock sat14: on_hand 2
  order b1: fri19 x 2, sat14 x 2
  order b2: fri19 x 2
  order b3: sat14 x 1
```

## 이 틀에 관한 말

고른 틀은 "수량 예약"이다. 지금 검사기는 `entity Order`의 `state`만 생애 주기로 읽고, 사건의 효과로는 `Stock.reserved`를 늘리거나 줄이는 것만 받는다. 그래서 의뢰자는 좌석을 재고 낱말로 적었다. 이 틀에서 `Stock`과 `on_hand`는 공연 회차와 그 회차의 전체 좌석 수의 자리 이름이고, `reserved`는 그 회차에 잡혀 있는 좌석 수다. `Order`는 예매 한 건이고, 그 줄(`lines`)의 `sku`는 회차, `quantity`는 매수다. 범위의 `stock fri19: on_hand 4`는 금요일 19시 회차의 좌석 4개이고, `order b1: fri19 x 2, sat14 x 2`는 두 회차에 2매씩 잡는 예매다. `per line`은 줄마다, 곧 회차마다 하나씩이라는 뜻이다. 검사기 출력의 "주문 3개, 재고 2종" 같은 문구는 주문 도메인의 낱말이 남은 것이다.

지침 10절은 도메인이 주문과 재고가 아니면 진술을 억지로 맞추지 말고 사람에게 알리라고 한다. 이 틀에서 10절의 도메인 보고는 아래 "이 틀에서 쓸 수 없는 것" 표에 걸릴 때만 한다. 좌석을 `Stock`으로, 예매를 `Order`로 적은 것 자체는 보고하지 않는다.

- 그대로 써야 하는 낱말: `entity Order`, `orders`, `order`, `stock`, `stocks`, `stock of`, `lines`, `sku`, `quantity`, `on_hand`, `reserved`, `per line`.

## 이 틀에서 쓸 수 없는 것

이 틀의 견본을 한 군데씩 바꿔 고치지 않은 `goethe.py`로 check를 돌렸을 때 실제로 나온 글이다. 백틱 안은 출력 그대로이고, 괄호 안은 덧붙인 설명이다. 의도를 진술하는 데 여기 있는 것이 필요하다고 판단되면 진술을 억지로 맞추지 말고 보고에 적는다.

| 쓸 수 없는 것 | 시험한 입력 | 검사기가 내는 글 |
| --- | --- | --- |
| 엔티티 이름 바꾸기 | 어휘의 `entity Order` 를 `entity Booking` 으로 | `오류  lifecycle #1: 어휘에 없는 상태 Requested` 가 행마다 나온 뒤 `IndexError: list index out of range` 로 멈춘다 (종료 1) |
| 범위의 `stock` 을 다른 낱말로 | `show fri19: on_hand 4` | `오류: 세계 파일을 해석하지 못했습니다: show fri19: on_hand 4` (종료 2) |
| 범위의 `on_hand` 를 다른 낱말로 | `stock fri19: seats 4` | 오류 글 없이 `AttributeError: 'NoneType' object has no attribute 'group'` 로 멈춘다 (종료 1) |
| 재고 필드의 이름 바꾸기 | 어휘의 정의에 `stock.capacity` | `오류: 알 수 없는 필드: capacity` (종료 2) |
| 예약의 정적 속성 (가격, 고객 같은 필드) | 조건에 `order.price at least 1` | `오류: 알 수 없는 필드: price` (종료 2) |
| `reserved` 말고 다른 것을 바꾸는 효과 | 어휘의 사건에 `effect: stock of line.sku on_hand increases by line.quantity` | `오류: 효과를 해석하지 못했습니다: stock of line.sku on_hand increases by line.quantity` (종료 2) |
| 타이머가 걸린 순환 | 풀린 예약이 다시 좌석을 잡는 행 (`Released × Request → Held`) | `오류  [L1] 상태 Held 에서 벗어나게 해 줄 타이머가 걸려 있지 않습니다 (주문 b1)` `시나리오: Request(b1) → HoldTimeout(b1) → Request(b1)` (종료 1. 타이머의 제약이 `in total` 뿐이라 한 바퀴 돈 뒤에는 타이머가 없다) |
| 한 칸의 세 갈래 조건 | 같은 상태와 사건에 조건이 다른 행 셋 | `오류  조건 확인 필요: Requested × Request 의 조건들이 서로 배타적이고 전체를 덮는지 구문만으로는 알 수 없습니다` (종료 1) |
| `or` | 불변식에 `... or ...` | `오류: 식을 해석하지 못했습니다 (해석되지 않은 부분이 남음): 'for every order in orders: order.state equals Held or order.state equals Requested', 토큰 11` (종료 2) |
| 곱셈 | 불변식에 `2 * ...` | `오류: 식을 해석하지 못했습니다 (해석되지 않은 부분이 남음): 'for every stock in stocks: stock.reserved + stock.reserved at most 2 * stock.on_hand', 토큰 16` (종료 2) |
| `whenever` | 불변식을 `whenever ...:` 로 시작 | `오류: 식을 해석하지 못했습니다 (해석되지 않은 부분이 남음): 'whenever order.state equals Requested: count of SeatsHeld(order) equals 0', 토큰 1` (종료 2) |
| 식 안의 한글 이름 | 상태 이름을 `선점` 으로 | `오류: 식을 해석하지 못했습니다 (해석되지 않은 부분이 남음): 'for every stock in stocks: stock.reserved equals sum of line.quantity for line in lines of orders in 선점, Confirmed where line.sku equals stock.sku', 토큰 21` (종료 2) |
| 둘째 생애 주기 | 기능에 `lifecycle Ticket.state` 표를 하나 더 | `오류  lifecycle #20: 어휘에 없는 상태 Issued` `오류  [L1] 상태 Requested 에서 벗어나게 해 줄 타이머가 걸려 있지 않습니다 (주문 b1)` (종료 1. 둘째 머리줄의 `resting` 이 첫째를 덮어쓴다) |
| 엔티티 둘을 가리키는 사건 | 예시 trace 에 `Swap(b1, b2)` | 오류 없이 통과한다: `통과  E2  Request(b1) → Cancel(b1)  ⇒  b1.state equals Released` (종료 0. 그 사건이 trace 에서 조용히 빠진다) |
| `policy` 결정표 | `policy` 절에 `P1 ...` | `오류: policy 결정표는 아직 지원하지 않습니다. 지금은 none 이라고만 적을 수 있습니다.` (종료 2) |
| `proved` | `requires checked, proved` | check 는 통과한다 (종료 0). audit 에서 `I1        checked, proved     미달  [checked up to small]` 로 영원히 남는다 |
| 3 이상과의 횟수 비교 | `count of Request(order) at most 3` | 오류 없이 통과한다: `결과: 통과. 'checked up to small' 증거를 장부에 기록했습니다.` (종료 0. 횟수는 예약마다 3에서 멈추므로 네 번째 Request 를 보지 못한다. 거짓 통과다) |
| (함정) 모든 행이 쓰이지 않는 범위 | 좌석을 모두 99로 | `오류  [lifecycle #2] 공허함: 이 행에 도달하는 시나리오가 없습니다` (종료 1. 범위는 의뢰자의 것이므로 고치지 말고 확장이나 축소를 제안으로 적는다) |

## 참고 예시

지침은 참고 파일을 `prototype/...` 경로로만 가리킨다. 그 파일들은 작업 폴더에 없으므로 내용을 싣는다. 주문 도메인의 예시다. `prototype/order_service.py`(구현 계약의 예)는 이번에 구현을 하지 않으므로 싣지 않는다.

### `prototype/commerce.goethe`

```
vocabulary Commerce                          owner: human

type Money is decimal KRW, at least 0, step 1
type Count is integer, at least 0

entity Order
  lines : list of OrderLine, at least 1 item, unique by sku
  state : one of Draft, AwaitingPayment, Paid, Cancelled

entity OrderLine
  sku      : Sku
  quantity : Count

entity Stock
  sku      : Sku
  on_hand  : Count
  reserved : Count

define available(stock) : Count
  is stock.on_hand - stock.reserved
  since PlaceOrder.I1          -- 뺄셈 결과가 음수가 아니라는 근거

define all_lines_fit(order) : yes or no
  is for every line in order.lines:
       available(stock of line.sku) at least line.quantity

-- 사건이 관찰 가능한 상태에 주는 효과. 설계안에는 없던 선언으로, 실행하려면 필요했다.
event StockReserved(order, line)
  effect: stock of line.sku reserved increases by line.quantity

event StockReleased(order, line)
  effect: stock of line.sku reserved decreases by line.quantity
```

### `prototype/small.world`

```
-- "checked up to small" 이 가리키는 유한 범위. 주문 3개, 재고 2종.
world small
  stock A: on_hand 3
  stock B: on_hand 1
  order o1: A x 2, B x 1
  order o2: A x 1
  order o3: A x 2
```

### `prototype/place_order.goethe`

```
feature PlaceOrder                                   uses Commerce
approved: human, 3 questions

assumes
  A1  PaymentApproved, PaymentDeclined: only after PaymentRequested, at most 1 in total
      if broken: drop, emit Alert
      requires monitored
  A2  opaque: PaymentGateway charges at most once per idempotency key
      if broken: emit Alert
      requires assumed

observes
  received : Submit, Cancel, PaymentApproved, PaymentDeclined, PaymentTimeout
  emitted  : StockReserved, StockReleased, PaymentRequested, OrderRejected, OrderConfirmed, RefundRequested, Alert
  state    : Order.state, Stock.reserved
  timer T1 : PaymentTimeout: only after PaymentRequested, at most 1 in total; if broken: drop, emit Alert

lifecycle Order.state                     resting: Draft, Paid, Cancelled
  | #  | in              | on                                               | when                     | next            | emits                                    |
  | 1  | Draft           | Submit                                           | all_lines_fit(order)     | AwaitingPayment | StockReserved per line, PaymentRequested |
  | 2  | Draft           | Submit                                           | not all_lines_fit(order) | Draft           | OrderRejected                            |
  | 3  | Draft           | Cancel                                           | always                   | Cancelled       | nothing                                  |
  | 4  | Draft           | PaymentApproved, PaymentDeclined, PaymentTimeout | impossible since A1, T1, I4 |
  | 5  | AwaitingPayment | PaymentApproved                                  | always                   | Paid            | OrderConfirmed                           |
  | 6  | AwaitingPayment | PaymentDeclined, PaymentTimeout, Cancel          | always                   | Cancelled       | StockReleased per line                   |
  | 7  | AwaitingPayment | Submit                                           | ignored |
  | 8  | Paid            | Cancel                                           | handled by RefundOrder |
  | 9  | Paid            | Submit, PaymentTimeout                           | ignored |
  | 10 | Paid            | PaymentApproved, PaymentDeclined                 | impossible since A1 |
  | 11 | Cancelled       | PaymentApproved                                  | always                   | Cancelled       | RefundRequested                          |
  | 12 | Cancelled       | Submit, Cancel, PaymentDeclined, PaymentTimeout  | ignored |
  requires checked, tested

always
  I1  for every stock in stocks: stock.reserved at most stock.on_hand
      given Inventory.I2
      requires checked
  I2  for every stock in stocks: stock.reserved equals
      sum of line.quantity for line in lines of orders in AwaitingPayment, Paid
      where line.sku equals stock.sku
      requires checked, tested
  I3  for every order in orders: count of PaymentRequested(order) at most 1
      requires checked
  I4  for every order in orders in Draft: count of PaymentRequested(order) equals 0
      requires checked
  I5  for every order in orders in Cancelled:
      count of RefundRequested(order) equals count of PaymentApproved(order)
      requires checked, tested

within
  L1  within 35 seconds of PaymentRequested(order): order.state is one of Paid, Cancelled
      requires checked, monitored

policy
  none

delegated
  D1  order of StockReserved events for the lines of one Submit: any order
  D2  storage layout and retries toward PaymentGateway: free, using one idempotency key per order

outside
  O1  latency, throughput, cost, availability: SLO catalog and load tests

examples
  E1  trace: Submit(o1)
      expect: o1.state equals AwaitingPayment
  E2  trace: Submit(o1), PaymentTimeout(o1), PaymentApproved(o1)
      expect: count of RefundRequested(o1) equals 1
```

### 고른 틀의 견본: 좌석 예약 (`book_seats.goethe`)

"수량 예약" 틀의 원형이고, 고치지 않은 검사기로 check를 통과한다. 견본의 어휘와 범위는 위 "의뢰자의 어휘와 범위"의 두 파일과 글자까지 같으므로 기능 파일만 싣는다.

```
feature BookSeats                              uses Seats
unapproved

assumes
  none

observes
  received : Request, Confirm, Cancel, HoldTimeout
  emitted  : SeatsHeld, SeatsFreed, SoldOut, Alert
  state    : Order.state, Stock.reserved
  timer T1 : HoldTimeout: only after SeatsHeld, at most 1 in total; if broken: drop, emit Alert

lifecycle Order.state                     resting: Requested, Confirmed, Released
  | # | in        | on                   | when                 | next      | emits               |
  | 1 | Requested | Request              | seats_fit(order)     | Held      | SeatsHeld per line  |
  | 2 | Requested | Request              | not seats_fit(order) | Requested | SoldOut             |
  | 3 | Requested | Cancel               | always               | Released  | nothing             |
  | 4 | Requested | Confirm              | ignored |
  | 5 | Requested | HoldTimeout          | impossible since T1, I3 |
  | 6 | Held      | Confirm              | always               | Confirmed | nothing             |
  | 7 | Held      | Cancel, HoldTimeout  | always               | Released  | SeatsFreed per line |
  | 8 | Held      | Request              | ignored |
  | 9 | Confirmed | Request, Confirm, Cancel, HoldTimeout | ignored |
  | 10 | Released | Request, Confirm, Cancel, HoldTimeout | ignored |
  requires checked

always
  I1  for every stock in stocks: stock.reserved at most stock.on_hand
      requires checked
  I2  for every stock in stocks: stock.reserved equals
      sum of line.quantity for line in lines of orders in Held, Confirmed
      where line.sku equals stock.sku
      requires checked
  I3  for every order in orders in Requested: count of SeatsHeld(order) equals 0
      requires checked

within
  L1  within 300 seconds of SeatsHeld(order): order.state is one of Confirmed, Released
      requires checked

policy
  none

delegated
  none

outside
  none

examples
  E1  trace: Request(b1), Request(b3)
      expect: b3.state equals Requested and count of SoldOut(b3) equals 1
```

## 쌓인 교정 지시

없음. 이 의뢰의 첫 청탁서다.
