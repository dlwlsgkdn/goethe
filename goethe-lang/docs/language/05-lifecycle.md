# 5장. 생애 주기 표

생애 주기 표는 기능의 몸통입니다. 엔티티 하나가 어떤 상태들을 거치고, 각 상태에서 어떤 사건을 받으면 무엇을 하는지를 표 하나로 적습니다. 표에는 상태와 받는 사건의 모든 조합이 빠짐없이 있어야 합니다. 이 성질을 닫힘이라고 부릅니다.

## 1. 상태와 사건

Goethe에서 기능은 엔티티 하나의 생애를 다룹니다. 나눔 창고에서는 꾸러미 신청 하나입니다. 꾸러미는 늘 상태 하나에 있고, 사건이 일어나면 다른 상태로 옮겨 가거나 그 자리에 머뭅니다. 옮겨 갈 때 바깥으로 사건을 내보내기도 합니다.

진술이 다루는 것은 바깥에서 볼 수 있는 것뿐입니다. 기능이 받는 사건, 내보내는 사건, 바깥에서 볼 수 있는 상태가 그것이고, 이것을 관찰 경계라고 부릅니다(설계 문서 3절). 관찰 경계 안에 없는 것, 이를테면 구현이 데이터를 어떻게 저장하는지는 구현의 자유입니다. 진술과 구현을 견줄 때도 이 경계의 사건과 상태만 봅니다(12장).

## 2. 꾸러미의 생애

1장의 꾸러미에는 상태가 둘뿐이었습니다. 이제 이웃이 꾸러미를 받아 가고, 신청을 물릴 수도 있게 합니다. 꾸러미의 생애는 이렇습니다.

- 꾸러미는 `Draft`에서 시작합니다. 신청(`Submit`)을 받으면, 모든 줄을 떼어 둘 수 있을 때만 줄마다 물건을 떼어 두고(`ItemHeld`) 받으러 오라고 알린 뒤(`PickupNotice`) `Ready`가 됩니다. 떼어 둘 수 없으면 거절(`Refused`)하고 `Draft`에 남습니다.
- `Ready`에서 이웃이 와서 받아 가면(`Collect`) 떼어 둔 물건을 풀고(`ItemFreed`) 내준 것으로 적은 뒤(`ItemGiven`) `Collected`가 됩니다.
- `Draft`나 `Ready`에서 신청을 물리면(`Cancel`) `Cancelled`가 됩니다. `Ready`였다면 떼어 둔 물건을 풉니다.
- 받을 수 없는 꾸러미를 받으러 오면 거절합니다.

이것을 적으려면 어휘가 자라야 합니다. 상태 둘, 선반의 `given` 필드, 받는 사건 둘, 효과가 있는 사건 둘을 더하고, `line_fits`가 내준 물건도 세게 고칩니다. 바뀐 어휘 전체입니다.

```
vocabulary Pantry                          owner: human  grammar: 2

type Count is integer, between 0 and 9 inclusive

-- 선반. 품목마다 하나다.
entity Shelf
  item      : Item
  on_hand   : Count
  set_aside : Count (changes)
  given     : Count (changes)

-- 꾸러미의 한 줄. 품목 하나와 그 수다.
entity Line
  item     : Item
  quantity : Count

-- 꾸러미 신청.
entity Basket
  lines : list of Line
  state : one of Draft, Ready, Collected, Cancelled

-- 이 줄을 이 선반에서 더 떼어 둘 수 있다.
define line_fits(shelf, line) : yes or no
  is (shelf.set_aside + shelf.given + line.quantity) at most shelf.on_hand

-- 이 꾸러미의 모든 줄을 떼어 둘 수 있다.
define fits(basket) : yes or no
  is for every line in basket.lines: line_fits(shelf: shelf of line.item, line: line) equals yes

-- 꾸러미의 줄마다 그 선반에 줄의 수만큼 떼어 둔 것이 남아 있다. 내주거나 물릴 때 떼어 둔 수를 줄이는 근거다(결정 169).
define line_held(shelf, line) : yes or no
  is shelf.set_aside at least line.quantity

-- 이 꾸러미의 모든 줄이 떼어 둔 채 남아 있다.
define all_lines_held(basket) : yes or no
  is for every line in basket.lines: line_held(shelf: shelf of line.item, line: line) equals yes

-- 받는 사건
event Submit(basket)
event Cancel(basket)
event Collect(basket)

-- 내보내는 사건
event PickupNotice(basket)
event Refused(basket)

event ItemHeld(basket, line)
  effect: shelf of line.item set_aside increases by line.quantity

event ItemFreed(basket, line)
  effect: shelf of line.item set_aside decreases by line.quantity

event ItemGiven(basket, line)
  effect: shelf of line.item given increases by line.quantity
```

`given`은 `ItemGiven`의 효과가 바꾸는 필드이므로 범위 파일에 적지 않아도 0에서 시작합니다(3장 4절). 범위 파일은 3장 그대로입니다.

## 3. 기능 파일

이 생애를 적은 기능 파일입니다.

```
feature ShareBasket                              uses Pantry  grammar: 2
unapproved

assumes
  none

observes
  received : Submit, Cancel, Collect
  emitted  : ItemHeld, ItemFreed, ItemGiven, PickupNotice, Refused
  state    : Basket.state, Shelf.set_aside, Shelf.given

lifecycle Basket.state                    resting: Draft, Ready, Collected, Cancelled
  | #  | in        | on             | when                                      | next      | does    | emits                                                                                                        |
  | 1  | Draft     | Submit         | fits(basket: basket) equals yes           | Ready     | nothing | for every line in basket.lines: ItemHeld(line: line), PickupNotice()                                         |
  | 2  | Draft     | Submit         | fits(basket: basket) equals no            | Draft     | nothing | Refused()                                                                                                    |
  | 3  | Draft     | Cancel         | any                                       | Cancelled | nothing | nothing                                                                                                      |
  | 4  | Draft     | Collect        | any                                       | Draft     | nothing | Refused()                                                                                                    |
  | 5  | Ready     | Collect        | all_lines_held(basket: basket) equals yes | Collected | nothing | for every line in basket.lines: ItemFreed(line: line), for every line in basket.lines: ItemGiven(line: line) |
  | 6  | Ready     | Cancel         | all_lines_held(basket: basket) equals yes | Cancelled | nothing | for every line in basket.lines: ItemFreed(line: line)                                                        |
  | 7  | Ready     | Submit         | ignored |
  | 8  | Collected | Submit, Cancel | ignored |
  | 9  | Collected | Collect        | any                                       | Collected | nothing | Refused()                                                                                                    |
  | 10 | Cancelled | Collect        | any                                       | Cancelled | nothing | Refused()                                                                                                    |
  | 11 | Cancelled | Submit, Cancel | ignored |
  requires checked

always
  none

within
  none

delegated
  none

outside
  O1  how people hear of PickupNotice (text message, phone call, a note at the desk):
      the notification service of the pantry
```

검사: 통과합니다(종료 코드 0).

검사기가 보여 주는 행별 시나리오의 몇 줄입니다.

```
$ python3 $GOETHE check share_basket.goethe
[1/4] 닫힘 검사
  통과  상태 4 × 수신 사건 3 = 12칸이 모두 채워져 있습니다
[3/4] 행별 시나리오 (그 행이 실제로 쓰이는 가장 짧은 경우)
  #1  Submit(b1)
       ⇒ b1: Draft → Ready, rice.set_aside 0 → 2, beans.set_aside 0 → 1, emits ItemHeld(b1, beans, 1), ItemHeld(b1, rice, 2), PickupNotice(b1)  (lifecycle #1)
  #2  Submit(b1) → Submit(b2)
       ⇒ b2: Draft → Draft, emits Refused(b2)  (lifecycle #2)
  #5  Submit(b1) → Collect(b1)
       ⇒ b1: Ready → Collected, rice.set_aside 2 → 0, beans.set_aside 1 → 0, rice.given 0 → 2, beans.given 0 → 1, emits ItemFreed(b1, beans, 1), ItemFreed(b1, rice, 2), ItemGiven(b1, beans, 1), ItemGiven(b1, rice, 2)  (lifecycle #5)
결과: 통과. 'checked up to pantry_small' 증거를 장부에 기록했습니다.
```

행 2의 시나리오를 보십시오. `b1`이 먼저 신청해 쌀과 콩을 모두 떼어 가면, 쌀 하나를 신청한 `b2`는 거절됩니다. 3장에서 범위를 빠듯하게 고른 덕에 이 행이 실제로 쓰입니다. 사람은 이 사건열을 보고 그것이 원한 동작인지 판정합니다.

## 4. 관찰 경계: observes

`observes` 절은 관찰 경계를 적습니다. 줄은 세 가지입니다(넷째인 `timer`는 8장에서 봅니다).

- `received`는 이 기능이 받는 사건입니다. 생애 주기 표의 `on` 칸에는 여기 적은 사건만 씁니다. 콜론 뒤를 비우면 읽지 못합니다.
- `emitted`는 이 기능이 내보내는 사건입니다. 표의 `emits` 칸에 쓰는 사건은 여기 있어야 하고, 여기 적은 사건은 표(또는 9장의 `if broken`)가 어디선가 내보내야 합니다. 내보내는 사건이 없으면 줄을 통째로 뺍니다. 줄을 두고 콜론 뒤를 비우면 읽지 못합니다. `received`와 `emitted`에는 사건의 이름만 적습니다. `emits` 칸처럼 괄호를 붙이면(`Alarm()`) 읽지 못합니다.
- `state`는 이 기능이 바꾸는 필드입니다. 생애 주기 대상의 상태 필드와, 표의 `does`나 내보내는 사건의 효과가 바꾸는 `(changes)` 필드를 적습니다. 항목은 어휘의 `<엔티티>.<필드>`로 적고, 어휘에 없는 이름은 오류입니다. 쉼표 앞이나 뒤의 빈 항목과 빈 `state :`도 읽지 못합니다. 바꾸는 필드가 없으면 `none`을 적습니다(부록 라). `none`은 줄 전체를 `state : none`으로 쓸 때만 받고, 다른 이름과 섞으면(`state : none, Counter.value`) 읽지 못합니다. 바꾸는 필드를 하나라도 빠뜨리거나 `state` 줄을 통째로 빼면 읽지 못하고, 바꾸지 않는 필드를 더 적은 것은 받습니다. `test`는 이 줄의 필드를 구현이 돌려주는지 보고 진술과 견줍니다(12장 4절). 이 기능이 바꾸지 않는 필드도 여기에 더 적으면, 구현이 그 필드를 범위의 값 그대로 두는지를 함께 봅니다. `(changes)`가 붙지 않은 필드도 같습니다.

받는 사건을 `received`에서 빠뜨리면, 그 사건을 받는 행마다 오류가 나고 그 행들은 쓰이지 않게 됩니다.

```
  received : Submit, Cancel
```

검사: 실패합니다(종료 코드 1). `lifecycle #5: observes 에 없는 수신 사건 Collect`

## 5. 표의 모양

머리줄 `lifecycle Basket.state   resting: …`은 이 표가 `Basket`의 `state` 필드를 상태로 삼는다는 것과, 오래 머물러도 되는 상태의 목록을 적습니다. 상태 필드는 어휘에서 `one of`여야 합니다. `resting`은 8장에서 자세히 봅니다. 지금은 모든 상태를 넣어 두었습니다.

표의 행은 세로 막대로 칸을 나눈 한 줄입니다. 막대 하나로 열고 하나로 닫습니다. 첫 칸이 `#`인 행은 열의 이름을 적은 머리입니다. 첫 행 위에 적고, 머리가 없거나 열의 이름과 차례가 다르면 읽지 못합니다. 그 아래의 행은 첫 칸에 번호를 적습니다. 번호는 1 이상의 정수입니다. 번호를 비우거나 `0`이나 `1a`처럼 적거나 같은 번호를 두 행에 적으면 읽지 못합니다. 행은 한 줄에 하나이고 줄을 나누지 않습니다. 칸의 너비를 맞추는 빈칸은 뜻이 없습니다.

행의 칸은 일곱이거나 넷입니다.

- 일곱 칸 행은 번호, `in`(지금 상태), `on`(받은 사건), `when`(조건), `next`(다음 상태), `does`(바꿀 필드), `emits`(내보낼 사건)입니다. 바꿀 필드가 없으면 `does`에 `nothing`을 적습니다.
- 네 칸 행은 번호, `in`, `on`, 그리고 끝 하나입니다.

`in`과 `on`에는 쉼표로 여럿을 적을 수 있습니다. 행 8의 `Collected | Submit, Cancel`은 두 칸(`Collected`에서 `Submit`, `Collected`에서 `Cancel`)을 한 행으로 적은 것입니다.

칸의 수가 맞지 않으면 읽지 못합니다.

```
  | 10 | Cancelled | Collect        | any                            | Cancelled |
```

검사: 읽지 못합니다(종료 코드 2). `lifecycle #10: 칸 수가 맞지 않습니다 (5)`

## 6. 닫힘

상태가 넷이고 받는 사건이 셋이면 칸은 열둘입니다. 닫힘 검사는 열두 칸에 모두 행이 있는지 봅니다. 1장 6절에서 본 대로 빈칸은 오류입니다. 아무 일도 하지 않아야 하는 칸도 그렇다고 적습니다.

한 칸에 행이 둘 이상이면, 그 행들은 8절의 조건 갈래여야 합니다. 조건 행과 함께 둘 수 있는 끝은 `impossible since …` 행뿐이고, 그 밖에는 겹침입니다. 행 7의 `on` 칸에 `Cancel`을 더하면 `Ready`에서 `Cancel`을 받는 칸에 행 6과 행 7이 함께 걸립니다.

```
  | 7  | Ready     | Submit, Cancel | ignored |
```

검사: 실패합니다(종료 코드 1). `겹침: Ready × Cancel 에 행이 여럿입니다 (#6, #7)`

## 7. 네 가지 끝

행은 넷 가운데 하나로 끝납니다(설계 문서 4절).

첫째는 다음 상태와 내보낼 사건입니다. 일곱 칸 행이 이것입니다. 다음 상태가 지금 상태와 같아도 됩니다(행 2, 4, 9, 10).

둘째는 `ignored`입니다. 그 사건을 받아도 아무 일도 하지 않는다는 뜻입니다. 상태도 그대로이고 아무것도 내보내지 않습니다. 이미 받을 준비가 된 꾸러미가 신청을 또 받는 경우(행 7)가 그렇습니다.

셋째는 `impossible since <문장>, <문장>`입니다. 그 칸에는 결코 이를 수 없고, 그 근거가 적은 문장이라는 뜻입니다. 근거는 이 기능의 가정, 타이머, 불변식, 기한 가운데 하나의 번호입니다. 검사기는 근거의 번호가 이 기능에 있는지, 그리고 범위 안에서 그 칸에 정말 이를 수 없는지 확인합니다. 지금의 기능에는 아직 근거가 될 문장이 없으므로, 받을 수 없는 꾸러미를 받으러 오는 칸(행 10)을 불가능하다고 적으면 두 가지로 틀립니다.

```
  | 10 | Cancelled | Collect        | impossible since I1 |
```

검사: 실패합니다(종료 코드 1). `lifecycle #10 은 impossible 이라고 했지만 도달할 수 있습니다`

I1이라는 문장이 없다는 오류와, 실제로 그 칸에 이를 수 있다는 오류가 함께 나옵니다. 9장에서 가정을 적고 나면 몇몇 칸을 정당하게 `impossible`로 바꿀 수 있습니다. 답을 모르는 칸을 `ignored`나 `impossible`로 채워 넘어가지 마십시오. 그것은 금지된 수리입니다(`goethe-lang/docs/guide-ai.md` 8절).

넷째는 `handled by <기능>`입니다. 그 칸은 다른 기능이 다룬다는 뜻입니다. 받을 수 없는 꾸러미를 들고 온 이웃을 창구의 다른 기능 `WalkIn`이 맞는다고 해 봅니다.

```
  | 10 | Cancelled | Collect        | handled by WalkIn |
```

검사: 통과합니다(종료 코드 0). `lifecycle #10 은 WalkIn 기능으로 넘겨서 이 탐색에서 따라가지 않았습니다`

검사기는 넘긴 칸을 따라가지 않고 `참고`로 알립니다. `WalkIn`이라는 기능이 정말 있는지는 확인하지 않습니다. 넘긴 칸은 검사가 닿지 않는 곳이므로 진술을 읽는 사람이 따로 보아야 합니다(10장). 이 기능 자신에게 넘기는 것은 오류입니다.

```
  | 10 | Cancelled | Collect        | handled by ShareBasket |
```

검사: 실패합니다(종료 코드 1). `handled by 가 이 기능 ShareBasket 자신을 가리킵니다`

네 가지 밖의 낱말로 끝내면 읽지 못합니다.

```
  | 10 | Cancelled | Collect        | refused |
```

검사: 읽지 못합니다(종료 코드 2). `lifecycle #10: 알 수 없는 결과 'refused'`

## 8. when의 갈래

`when` 칸은 그 행이 쓰이는 조건입니다. 조건 없이 늘 쓰이는 행에는 `any`라고 적습니다. 빈칸으로 두지 않습니다.

한 칸의 결과가 조건에 따라 갈리면 그 칸을 일곱 칸 행 여럿으로 나눕니다. 이때 조건들은 서로 겹치지 않고 모두 덮어야 합니다. 행 1과 2가 그렇습니다. `fits(basket: basket) equals yes`이면 행 1, `fits(basket: basket) equals no`이면 행 2입니다(6장 12절). 이렇게 한 부름이 `yes`인 것과 `no`인 것의 짝이거나 어떤 조건 `G`와 그 부정 `not (G)`의 짝이면 두 조건 가운데 정확히 하나만 참입니다. `not`은 조건을 뒤집습니다(6장).

검사기는 이것을 탐색이 도달한 값마다 확인합니다. 한쪽이 `any`이면 다른 쪽이 참일 때 둘 다 성립해 겹칩니다.

```
  | 2  | Draft     | Submit         | any                                       | Draft     | nothing | Refused()                                                                                                    |
```

검사: 실패합니다(종료 코드 1). `Draft × Submit: 조건이 정확히 하나만 성립해야 하는데 2개가 성립합니다 (#1, #2)`

위의 경우 `b1`이 처음 신청할 때 두 조건이 모두 참이라, 조건이 정확히 하나만 성립해야 한다는 오류와 몇몇 행이 쓰이지 않는다는 오류가 함께 나옵니다.

글의 꼴이 `G`와 `not G`가 아니어도, 도달한 값마다 정확히 하나만 성립하면 받습니다.

```
  | 1  | Draft     | Submit         | (fits(basket: basket) equals yes) and (1 at least 1) | Ready     | nothing | for every line in basket.lines: ItemHeld(line: line), PickupNotice()                                         |
```

검사: 통과합니다(종료 코드 0).

한 칸을 셋 이상으로 나눌 수도 있습니다. 검사기는 도달한 값에서만 보므로 범위가 작으면 겹침이나 빈틈을 놓칠 수 있습니다(`goethe-lang/docs/guide-ai.md` 6절). 받은 값을 읽는 갈래는 범위가 연 값에서만 봅니다(범위의 `values` 줄이 연 값. 이 줄은 15장 4절에서 봅니다. 그 줄이 없는 예·아니오와 열거 타입은 선언된 전체. 결정 259의 덧붙임). 조건들이 덮지 않는 값에서는 그 사건이 정말 오지 않고 그 근거가 있으면, 같은 칸에 `impossible since <문장>` 행 하나를 함께 둡니다(결정 263). 그 값에서 사건이 오면 `impossible` 이라고 했지만 도달할 수 있다는 오류입니다.

`when` 칸의 조건에서 이름 `basket`(대상 엔티티의 소문자 이름)은 지금 사건을 받은 꾸러미입니다. `when` 칸에는 6장의 `whenever`, `exactly when`을 쓸 수 없습니다. 그 칸은 명제를 적는 자리가 아니기 때문입니다(결정 62, 120). `between … inclusive`는 그 칸에도 씁니다(결정 300).

## 9. emits

`emits` 칸에는 내보낼 사건을 쉼표로 늘어놓습니다. 아무것도 내보내지 않으면 `nothing`이라고 적습니다. 행의 대상은 적지 않습니다. 이 행의 꾸러미가 그 사건의 대상이고(부록 바의 3), `PickupNotice(basket: basket)`처럼 다시 적으면 읽지 못합니다. 다른 꾸러미를 적은 사건은 그 꾸러미의 것입니다. `for every other in baskets: PickupNotice(basket: other)`는 꾸러미마다 그 꾸러미의 알림을 내보냅니다(결정 485). 이 자리에는 이름이 있는 개체만 적습니다. 대상과 같은 엔티티의 목록이 어휘에 있어도 그 목록의 항목을 적으면 읽지 못합니다. 항목에는 이름이 없어 누구의 사건인지 정해지지 않기 때문입니다(결정 492).

쉼표로 늘어놓은 차례에는 뜻이 없습니다. 왼쪽에 적은 사건을 먼저 내보내라는 말이 아니고, `test`와 `monitor`도 차례를 보지 않습니다. 차례가 중요하면 상태를 나눕니다(부록 바의 5).

`for every <이름> in <모음>: <사건>(…)`은 모음의 항목마다 하나씩 내보낸다는 뜻입니다. 행 1의 `for every line in basket.lines: ItemHeld(line: line)`은 꾸러미의 줄마다 `ItemHeld`를 하나씩 내보냅니다. 위의 시나리오에서 `b1`은 줄이 둘이라 `ItemHeld(b1, beans, 1)`과 `ItemHeld(b1, rice, 2)`를 내보냈습니다. 어휘에서 이 사건의 둘째 인자가 그 줄이었습니다(2장 5절).

`for every line in basket.lines:`를 빼면 이름 `line`이 가리키는 줄이 없으므로 읽지 못합니다.

```
  | 1  | Draft     | Submit         | fits(basket: basket) equals yes           | Ready     | nothing | ItemHeld(line: line), PickupNotice()                                                                         |
```

검사: 읽지 못합니다(종료 코드 2). `lifecycle #1: 이름 line 은(는) 이 행에서 묶이지 않습니다`

`observes`의 `emitted`에 없는 사건을 내보내면 오류입니다.

```
  | 3  | Draft     | Cancel         | any                                       | Cancelled | nothing | Thanks()                                                                                                     |
```

검사: 실패합니다(종료 코드 1). `lifecycle #3: observes 에 없는 송신 사건 Thanks`

`next` 칸에 어휘에 없는 상태를 적으면 읽을 때의 오류입니다.

```
  | 1  | Draft     | Submit         | fits(basket: basket) equals yes           | Redy      | nothing | for every line in basket.lines: ItemHeld(line: line), PickupNotice()                                         |
```

검사: 읽지 못합니다(종료 코드 2). `lifecycle #1: next 칸의 Redy 은(는) 어휘에 없는 상태입니다. next 칸에는 Basket.state 의 상태(Draft, Ready, Collected, Cancelled) 가운데 하나를 씁니다`

## 10. 공허함

검사기는 표의 행마다 그 행이 실제로 쓰이는 사건열이 범위 안에 있는지 봅니다. 없으면 그 행은 공허합니다. 설계는 모든 전이 행에 그 행에 이르는 시나리오가 있어야 한다고 정합니다(설계 문서 7절의 "공허성 검사").

범위의 선반에 물건을 넉넉히 두면 거절하는 행 2가 한 번도 쓰이지 않습니다.

```
  shelf rice: on_hand 9
  shelf beans: on_hand 9
```

검사: 실패합니다(종료 코드 1). `[lifecycle #2] 공허함: 이 행에 도달하는 시나리오가 없습니다`

공허함이 나오면 둘 중 하나입니다. 조건이 틀렸거나, 범위가 그 경우를 담지 못합니다. 앞의 것이면 조건을 고치고, 뒤의 것이면 범위를 넓혀 달라고 범위를 쓰는 사람에게 청합니다.

## 11. 표가 아직 지키지 못하는 것

표가 닫혀 있다고 진술이 옳은 것은 아닙니다. 행 6에서 `ItemFreed`를 내보내는 것을 지워 봅니다. 물린 꾸러미의 물건이 선반에 떼어진 채 남는, 분명히 틀린 진술입니다.

```
  | 6  | Ready     | Cancel         | all_lines_held(basket: basket) equals yes | Cancelled | nothing | nothing                                                                                                      |
```

검사: 통과합니다(종료 코드 0).

검사기는 통과라고 답합니다. 표는 칸마다 무엇을 하는지는 적지만, 떼어 둔 수가 어떠해야 하는지는 어디에도 적혀 있지 않기 때문입니다. 이것을 적는 것이 7장의 불변식입니다.

## 12. does 칸과 reactions 표

지금까지의 표에서 `does` 칸은 늘 `nothing`이었습니다. 꾸러미에는 상태 말고 바뀌는 필드가 없기 때문입니다. 이 절에서는 상태가 없고 수만 바뀌는 기능을 봅니다. 나눔 창고 앞에 놓은 번호표 기계입니다. 이웃이 번호표를 뽑으면 지금 번호를 내주고 다음 번호로 넘어갑니다. 3 다음은 다시 1입니다.

```
vocabulary Tickets                         owner: human  grammar: 2

-- 번호표에 찍는 번호. 3 다음은 다시 1이다.
type Number is integer, between 1 and 3 inclusive

-- 번호표 기계. next_number는 다음에 내줄 번호다.
entity Machine
  next_number : Number (changes)

event Take(machine)
event Ticket(machine, number: Number)
```

`does` 칸이 바꾸는 필드는 어휘에서 `(changes)`를 붙인 필드뿐입니다(2장). 기능의 표는 다음과 같습니다.

```
reactions Machine
  | # | on   | when                            | does                                           | emits                               |
  | 1 | Take | machine.next_number less than 3 | machine.next_number increases by 1 since guard | Ticket(number: machine.next_number) |
  | 2 | Take | machine.next_number equals 3    | machine.next_number becomes 1                  | Ticket(number: machine.next_number) |
  requires checked
```

이름을 붙일 상태가 없는 기능은 `lifecycle` 대신 `reactions <엔티티>` 표를 씁니다. 한 기능에는 두 표 가운데 하나만 있습니다. `in` 칸과 `next` 칸이 없고 머리줄에 `resting:`도 없을 뿐, 읽는 법은 생애 주기 표와 같습니다.

- 결과를 정하는 행은 다섯 칸(번호, `on`, `when`, `does`, `emits`)이고, 7절의 끝으로 끝나는 행은 세 칸(번호, `on`, 끝)입니다. 머리 행은 `#`, `on`, `when`, `does`, `emits`의 차례입니다.
- 받는 사건마다 행이 있어야 하고, 한 사건의 조건은 도달한 값마다 정확히 하나만 성립해야 합니다.

`does` 칸에는 바꿀 필드가 없으면 `nothing`을, 있으면 갱신을 `;`로 나누어 적습니다. 갱신의 꼴은 셋입니다.

| 꼴 | 뜻 |
| --- | --- |
| `<경로> becomes <식>` | 수, 열거 값, 예·아니오를 담는 필드를 식의 값으로 바꿉니다. 열거 값과 예·아니오를 담는 필드는 이 꼴로만 바꿉니다 |
| `<경로> increases by <식>` | 수 필드를 식의 값만큼 늘립니다 |
| `<경로> decreases by <식>` | 수 필드를 식의 값만큼 줄입니다 |

갱신은 표의 대상의 필드만 바꿉니다. 그 가운데 수, 열거 값, 예·아니오를 담는 필드만 바꿀 수 있습니다. 다른 엔티티를 가리키는 필드, 이름 필드, 목록은 `(changes)`를 붙여도 아직 바꾸지 못하고, `does`에 적으면 읽지 못합니다. 같은 필드는 한 행에서 한 번만 바꾸고, `lifecycle` 표의 상태는 `does`가 아니라 `next` 칸이 바꿉니다. 다른 엔티티의 수는 사건의 효과가 바꿉니다(2장 5절). 모음의 항목마다 늘리거나 줄이려면 `emits`에서처럼 앞에 `for every <이름> in <모음>:`을 붙입니다. 이때는 `becomes`를 쓰지 못합니다.

한 행의 식은 모두 사건이 오기 전의 값을 읽습니다. 그래서 행 1의 `Ticket(number: machine.next_number)`은 1을 더하기 전의 번호를 내보냅니다. 번호가 1일 때 뽑으면 1을 내주고 필드는 2가 됩니다.

새 값은 필드의 타입의 한계 안이어야 합니다. 행 1에서 타입만 보면 1부터 3까지의 수에 1을 더한 값은 2부터 4까지라 한계 3을 넘을 수 있습니다. 넘지 않는 까닭은 그 행의 `when`이 3보다 작을 때만 성립한다는 것이고, `since guard`가 그 까닭을 가리킵니다. 까닭이 불변식이면 `since I1`처럼 문장 번호를 적습니다. 근거를 빼 봅니다.

```
  | 1 | Take | machine.next_number less than 3 | machine.next_number increases by 1             | Ticket(number: machine.next_number) |
```

검사: 실패합니다(종료 코드 1). `reactions #1: does 의 Machine.next_number: Number 의 한계 1~3 를 넘을 수 있는데 since 근거가 없습니다(새 값의 범위 2~4)`

행 2의 `becomes 1`은 늘 한계 안이므로 근거가 없습니다. `since`를 적는 자리는 7장 5절에 모아 두었습니다.

## 13. 정확한 규칙

| 자리 | 꼴 | 규칙 |
| --- | --- | --- |
| 머리줄 | `lifecycle <엔티티>.<필드>   resting: <상태>, …` | 필드는 어휘에서 `one of`입니다 |
| 머리 행 | 첫 칸이 `#`인 행 | 첫 행 위에 적고 열은 `#`, `in`, `on`, `when`, `next`, `does`, `emits`의 차례입니다. 없거나 행 뒤에 있거나 열이 다르면 `row-form`입니다(결정 293, 301) |
| 일곱 칸 행 | 번호, `in`, `on`, `when`, `next`, `does`, `emits` | 번호는 1 이상의 정수이고 표 안에서 겹치지 않습니다. 행은 막대 하나로 열고 하나로 닫습니다(머리 행도). 어기면 `row-form`(여는 막대가 없으면 `lifecycle-line`)이고, 겹친 번호는 `duplicate-row-id`입니다(결정 432). `next`가 `in`과 같아도 됩니다 |
| 네 칸 행 | 번호, `in`, `on`, 끝 | 끝은 `ignored`, `impossible since <문장>, …`, `handled by <기능>` 가운데 하나입니다 |
| `in`, `on` | `<상태>, …`, `<사건>, …` | 상태와 받는 사건의 모든 칸에 행이 있어야 합니다 |
| `when` | `any` 또는 조건 | 한 칸에 조건 행이 여럿이면 도달한 값마다 정확히 하나만 성립합니다. 같은 칸에 `impossible since …` 행을 함께 둘 수 있습니다 |
| `does` | `nothing`이거나, `<경로> becomes <식>`, `<경로> increases by <식>`, `<경로> decreases by <식>`을 `;`로 | 표의 대상의 `(changes)` 필드 가운데 수, 열거 값, 예·아니오를 담는 것만 바꿉니다. 같은 필드는 한 행에서 한 번만 바꿉니다. 한계를 넘을 수 있는 새 값에는 `since guard`나 `since <문장 번호>`를 붙입니다 |
| `emits` | `nothing`이거나, `<사건>(<이름>: <식>, …)`과 `for every <이름> in <모음>: <사건>(…)`을 쉼표로 | 사건은 `observes`의 `emitted`에 있어야 합니다. 실을 값이 없어도 괄호를 적습니다. 모음에는 `in <상태>, <상태>`로 상태를 여럿 적을 수 있습니다(6장 7절). 행의 대상이나, 대상의 자리에 목록의 항목을 적으면 읽지 못합니다 |
| `reactions <엔티티>` | 다섯 칸 행은 번호, `on`, `when`, `does`, `emits`이고 세 칸 행은 번호, `on`, 끝 | 상태가 없는 기능의 표입니다. `in`, `next`, `resting:`이 없고 나머지 규칙은 같습니다 |
| 증거 | `requires <증거>, …` | 표 아래 한 줄입니다(12장) |

| `observes`의 줄 | 꼴 | 규칙 |
| --- | --- | --- |
| 받는 사건 | `received : <사건>, …` | 표의 `on` 칸에 쓰는 사건입니다. 이름만 적습니다. 콜론 뒤를 비우면 읽지 못합니다 |
| 내보내는 사건 | `emitted : <사건>, …` | 이름만 적습니다. 표나 `if broken`이 내보내지 않는 사건은 오류입니다. 내보내는 사건이 없으면 줄을 뺍니다. 콜론 뒤를 비우면 읽지 못합니다 |
| 이 기능이 바꾸는 필드 | `state : <엔티티>.<필드>, …` | 어휘에 없는 이름과 빠뜨린 필드는 오류입니다. 줄을 통째로 빼도 같습니다. 바꾸지 않는 필드를 더 적은 것은 받습니다. `test`에서 구현은 이 줄의 필드를 꼭 돌려줘야 하고, 이 기능이 바꾸지 않는 필드의 값은 범위의 값 그대로여야 합니다 |

## 14. 이 장의 요약

- 생애 주기 표는 상태와 받는 사건의 모든 칸에 결과를 적습니다(닫힘). 빈칸과 겹침은 오류입니다.
- 행은 다음 상태와 내보낼 사건, `ignored`, `impossible since …`, `handled by …`의 넷 가운데 하나로 끝납니다.
- 한 칸을 조건으로 나눌 때는 도달한 값마다 정확히 하나만 성립하는 갈래로 나눕니다. 조건이 없으면 `any`입니다.
- `emits` 칸의 `for every … in …:`은 목록의 항목마다 사건을 하나씩 내보냅니다.
- 행마다 그 행이 쓰이는 사건열이 범위 안에 있어야 합니다(공허함).
- `does` 칸은 대상의 수, 열거, 예·아니오 필드를 `becomes`, `increases by`, `decreases by`로 바꿉니다. 상태가 없는 기능은 `reactions` 표를 씁니다.
- 이 장의 파일은 `examples/ch05/`와 `examples/ch05-ticket/`에 있습니다.

## 15. 해 볼 것

- 해 볼 것 5-1. 행 4, 9, 10은 모두 받을 수 없는 꾸러미를 받으러 온 경우를 거절합니다. 이 셋을 한 행으로 합칠 수 있을까요? 합칠 수 없다면 왜 그런지 생각해 보십시오. 답은 부록 마에 있습니다.
