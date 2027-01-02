# 2장. 어휘

어휘 파일은 이 도메인에 무엇이 있는지 적습니다. 어떤 종류의 것(엔티티)이 있고, 그것이 어떤 값(필드)을 가지며, 어떤 일(사건)이 일어나는지입니다. 기능 파일은 어휘에 있는 낱말만 쓸 수 있습니다. 어휘는 AI가 초안을 내더라도 사람이 문장마다 확정합니다. 틀리면 그 위의 모든 진술이 뜻을 잃기 때문입니다(결정 9, 결정 76).

이 장에서는 1장의 작은 어휘를 나눔 창고의 어휘로 키웁니다. 창고에는 품목마다 선반이 하나 있고, 선반에는 물건의 수가 적혀 있습니다. 꾸러미 신청에는 줄이 여럿 있고, 줄마다 품목 하나와 그 수가 있습니다. 신청을 받으면 창고는 줄마다 물건을 선반에서 떼어 둡니다.

## 1. 어휘 파일의 모양

어휘 파일은 선언을 차례로 늘어놓은 것입니다. 줄의 맨 앞에서 시작하는 줄이 선언의 머리이고, 그 아래에 들여 쓴 줄이 그 선언의 내용입니다. 머리의 첫 낱말은 다섯 가지입니다.

| 머리 | 선언하는 것 |
| --- | --- |
| `vocabulary` | 어휘의 이름. 파일의 첫 줄입니다 |
| `type` | 수 타입과, 값이 정해진 타입(`one of`, `yes or no`) |
| `entity` | 엔티티와 그 필드 |
| `define` | 이름 붙은 정의 |
| `event` | 사건과 그 효과 |

줄에서 `--`부터 줄 끝까지는 주석이고 검사기가 읽지 않습니다. 빈 줄은 뜻이 없습니다. 검사기는 머리의 첫 낱말이 이 다섯 낱말 가운데 하나인지 봅니다. 다섯 낱말이 아닌 머리는 `entitiy` 같은 오타든 `entitys`처럼 앞부분이 같은 오타든 읽지 못합니다. 그래서 오타를 낸 선언이 말없이 사라지지 않습니다(부록 라).

첫 줄의 `owner:`는 빼도 되지만, 적으면 `human`이어야 합니다.

```
vocabulary Pantry                          owner: robot  grammar: 2
```

검사: 읽지 못합니다(종료 코드 2). `어휘 Pantry 의 owner 가 robot 입니다. 어휘는 사람이 문장마다 확정하므로 owner: human 이어야 합니다`

## 2. 타입

수를 담는 필드에는 수 타입을 씁니다. 수 타입은 `type` 줄로 선언합니다.

```
type Count is integer, between 0 and 9 inclusive
```

검사: 통과합니다(종료 코드 0).

`integer`(정수)로 선언한 타입이 수 타입입니다. 소수는 아직 받지 않아서 `decimal`로 선언하면 읽지 못합니다. 쉼표 뒤의 `between 0 and 9 inclusive`는 이 타입의 아래 한계와 위 한계입니다. 한계는 둘 다 적어야 하고, `at least 0`처럼 한쪽만 적거나 빼면 읽지 못합니다. 10이나 100 단위로만 움직이는 수이면 한계 뒤에 `step`을 적습니다. `between 0 and 90 inclusive, step 10`의 값은 0, 10, 20부터 90까지이고, 두 한계는 `step`의 배수여야 합니다. 값이 정해진 타입은 `type Lamp is one of On, Off`나 `type Open is yes or no`로 선언할 수도 있습니다. `type <이름> is` 뒤가 그 밖의 글(`text` 따위)이면 읽지 못합니다. 수 필드의 값이 이 한계 안에 머무는지는 검사기가 탐색하면서 보고, 벗어나면 검사가 실패합니다. `Count`라는 이름도 선언해야 쓸 수 있습니다. 선언하지 않은 `Count`는 읽지 못합니다.

엔티티의 필드와 정의의 결과에서는, `type`으로 선언하지 않은 타입 이름(아래의 `Item`)이 이름 타입입니다. 그런 필드의 값은 이름 하나이고, 검사기는 그 이름이 같은지 다른지만 견줍니다. 사건이 싣는 값과 함수의 입력(15장)에는 선언한 타입이나 `yes or no`만 적습니다.

## 3. 엔티티와 필드

엔티티는 `entity <이름>` 머리 아래에 필드를 한 줄에 하나씩 `<필드> : <타입>` 꼴로 적습니다. 나눔 창고의 엔티티는 셋입니다.

```
-- 선반. 품목마다 하나다.
entity Shelf
  item      : Item
  on_hand   : Count
  set_aside : Count (changes)

-- 꾸러미의 한 줄. 품목 하나와 그 수다.
entity Line
  item     : Item
  quantity : Count

-- 꾸러미 신청.
entity Basket
  lines : list of Line
  state : one of Draft, Ready
```

검사: 통과합니다(종료 코드 0).

선반 `Shelf`는 품목(`item`)과 수 둘을 가집니다. `on_hand`는 선반에 있는 물건의 수, `set_aside`는 신청을 받아 떼어 둔 수입니다. `set_aside` 뒤의 `(changes)`는 사건의 효과가 이 필드를 바꾼다는 표시입니다(5절). 줄 `Line`은 품목과 그 수(`quantity`)입니다. 꾸러미 `Basket`은 줄의 목록(`lines`)과 상태(`state`)를 가집니다.

이름이 대소문자만 다른 두 엔티티(`Shelf`와 `SHELF`)는 함께 선언하지 못합니다(종료 코드 2). 범위 파일과 식이 엔티티를 소문자 이름(`shelf`)으로 가리켜서, 둘을 가려 적을 수 없기 때문입니다.

필드의 타입은 여섯 가지로 읽힙니다. `one of <값>, <값>`, `yes or no`, `list of <엔티티>`, 수 타입, 다른 엔티티, 그 밖의 이름입니다. `type`으로 이름을 붙인 `one of`와 `yes or no`의 타입(`type Lamp is one of On, Off`)을 필드의 타입으로 써도 바로 적은 것과 같습니다. `yes or no`의 값은 `yes`나 `no`입니다. 나머지는 다음과 같습니다.

- `one of <값>, <값>`은 적은 값 가운데 하나입니다. 값은 한 낱말이라, `type Lamp is one of On Off`처럼 쉼표를 빠뜨리면 읽지 못합니다. `yes`, `no`, `any`는 값의 이름으로 쓰지 못합니다(부록 나 6절). 생애 주기 표의 대상이 되는 필드(여기서는 `Basket.state`)는 지금의 상태이고, 처음에는 첫 값(`Draft`)입니다.
- `list of <엔티티>`는 그 엔티티의 항목을 늘어놓은 목록입니다. 항목 엔티티(`Line`)는 이름 필드 하나와 수 필드 하나로 되어 있어야 합니다. 범위 파일이 항목을 `rice x 2`처럼 적기 때문입니다(3장).
- 수 타입(`Count`)은 수입니다.
- 다른 엔티티의 이름을 타입으로 쓰면 그 엔티티의 인스턴스 하나를 가리킵니다. 값은 그 인스턴스의 이름입니다(3장 5절에 예가 있습니다).
- 그 밖의 타입(`Item`)은 이름입니다.

`(changes)`는 어느 타입의 필드에나 붙일 수 있지만, 지금 바꿀 수 있는 것은 수, `one of`, `yes or no` 필드뿐입니다. 사건의 효과는 그 가운데 수 필드만(5절), 표의 `does` 칸은 셋을 모두 바꿉니다(5장 12절).

타입 뒤에 쉼표를 두고 글을 덧붙이면(`list of Line, at least 1 item` 따위) 읽지 못합니다. `one of`에서만 쉼표가 값을 가릅니다.

## 4. 정의

정의는 자주 쓰는 조건이나 수에 이름을 붙인 것입니다. 기능 파일에는 별칭이나 매크로가 없습니다. 식에 이름을 붙이는 것은 어휘의 정의와, 저마다 제 파일에 두는 함수와 결정표(15장)뿐입니다(설계 문서 6절의 규칙 6).

나눔 창고에서 자주 묻는 것은 "이 꾸러미의 줄을 모두 떼어 둘 수 있는가"입니다. 그것을 두 정의로 적습니다.

```
-- 이 줄을 이 선반에서 더 떼어 둘 수 있다.
define line_fits(shelf, line) : yes or no
  is (shelf.set_aside + line.quantity) at most shelf.on_hand

-- 이 꾸러미의 모든 줄을 떼어 둘 수 있다.
define fits(basket) : yes or no
  is for every line in basket.lines: line_fits(shelf: shelf of line.item, line: line) equals yes
```

검사: 통과합니다(종료 코드 0).

머리줄 `define line_fits(shelf, line) : yes or no`는 정의의 이름, 인자, 결과 타입입니다. 아래의 `is` 뒤가 본문입니다. 본문이 길면 다음 줄로 이어 써도 됩니다.

인자의 이름이 엔티티 이름의 소문자(`shelf`, `line`, `basket`)이면 그 엔티티의 인스턴스로 읽힙니다. 그래서 `shelf.on_hand`는 그 선반의 `on_hand` 필드입니다.

본문에 쓴 식의 낱말은 6장에서 모두 다룹니다. 여기서는 이 두 정의를 읽는 데 필요한 만큼만 적습니다.

- `a at most b`는 a가 b보다 크지 않다는 비교입니다. Goethe는 `<=` 같은 기호 대신 낱말을 씁니다(설계 문서 6절의 규칙 3).
- `+`는 덧셈입니다.
- `for every line in basket.lines: <조건>`은 꾸러미의 모든 줄에 대해 조건이 참이라는 뜻입니다.
- `shelf of line.item`은 `line.item`의 값을 이름으로 가진 선반을 찾습니다. 줄의 품목이 `rice`이면 `shelf rice`입니다(6장 2절).
- `line_fits(shelf: …, line: line)`은 앞의 정의를 부르는 것입니다. 인자마다 정의의 인자 이름을 붙입니다. 결과 타입이 `yes or no`인 정의의 부름은 `equals yes`나 `equals no`를 붙여야 조건이 됩니다(6장 12절).

결과 타입은 본문과 맞아야 합니다. `yes or no`이면 본문은 조건이어야 하고, 수 타입이면 본문은 수여야 합니다. 열거이면 본문이 낼 수 있는 값이 모두 결과 타입의 값이어야 합니다. 본문이 값 하나이면 그 값을, 필드나 다른 정의의 부름이면 그 타입의 값을 모두 봅니다. 어느 기능도 부르지 않는 정의도 봅니다.

```
define has_stock(shelf) : yes or no
  is shelf.on_hand
```

검사: 읽지 못합니다(종료 코드 2). `정의 has_stock: 결과 타입 yes or no 은(는) 조건(yes or no)인데 본문은 수입니다`

결과 타입을 빼면 읽지 못합니다. 인자의 이름이 엔티티의 소문자 이름이 아니면 `s: Shelf`처럼 엔티티의 이름을 함께 적어야 하고, 적지 않으면 읽지 못합니다.

정의의 결과가 결과 타입의 한계를 넘을 수 있으면, 넘지 않는다는 근거를 `since`로 적어야 합니다(설계 문서 6절의 규칙 4). 음수가 될 수 있는 뺄셈이 흔한 예이고, 위 한계를 넘을 수 있는 덧셈과 곱셈도 같습니다. 뺄셈이 있어도 타입의 한계만으로 셈한 식의 범위가 결과 타입의 한계 안이면(`5 - 3`) 근거 없이 받습니다. 근거는 기능 파일의 불변식 번호입니다.

```
define free(shelf) : Count
  is shelf.on_hand - shelf.set_aside
```

검사: 실패합니다(종료 코드 1). `정의 free: 결과가 Count 의 한계 0~9 를 넘을 수 있는데 since 근거가 없습니다(식의 범위 -9~9)`

근거가 될 불변식은 7장에서 씁니다. 그때 이 정의를 `since`와 함께 어휘에 넣습니다. 그 전에는 뺄셈 없이 쓴 `line_fits`로 충분합니다.

정의의 본문에는 쓸 수 없는 낱말이 있습니다. 6장의 `whenever`, `exactly when`, `between … inclusive`는 정의에 쓰면 오류입니다.

```
define fits(basket) : yes or no
  is for every line in basket.lines: whenever line.quantity at least 1: line_fits(shelf: shelf of line.item, line: line) equals yes
```

검사: 읽지 못합니다(종료 코드 2). `whenever 은(는) 어휘의 정의 fits 에 쓸 수 없습니다. 쓸 수 있는 자리는 always 문장, within 문장의 조건, examples 의 expect, 함수의 requires 이고, 결정표의 칸, 새 꼴의 표의 when 칸, 함수의 when 갈래의 조건은 between A and B inclusive 만 받습니다`

식에 쓰는 이름은 영문자, 숫자, `_`로만 씁니다. 한글 이름은 식에서 읽지 못합니다.

## 5. 사건과 효과

사건은 `event <이름>(<인자>, <인자>)`로 선언합니다. 이름은 영문자나 `_`로 시작하고 영문자, 숫자, `_`로 이어집니다. 인자 가운데 생애 주기 대상을 가리키는 것 하나가 그 사건의 인스턴스입니다. 검사기는 인자를 차례가 아니라 이름으로 읽지만, 이 안내서는 그 인자를 맨 앞에 적습니다. 나눔 창고에서는 꾸러미 하나입니다.

```
-- 받는 사건
event Submit(basket)

-- 내보내는 사건
event PickupNotice(basket)
event Refused(basket)
```

검사: 통과합니다(종료 코드 0).

어떤 사건은 관찰할 수 있는 수를 바꿉니다. 꾸러미의 줄 하나만큼 물건을 떼어 두면 그 선반의 `set_aside`가 그만큼 늘어납니다. 이것을 사건 아래의 `effect:` 줄로 적습니다.

```
event ItemHeld(basket, line)
  effect: shelf of line.item set_aside increases by line.quantity
```

검사: 통과합니다(종료 코드 0).

`ItemHeld`는 꾸러미의 줄마다 하나씩 내보내는 사건입니다(5장의 `for every line in basket.lines: …`). 그래서 인자가 둘이고, 둘째 인자 `line`이 그 줄입니다. 효과는 `<대상> <수 필드> increases by <식>`(또는 `decreases by`) 꼴입니다. 대상은 `shelf of line.item`, 곧 그 줄의 품목을 이름으로 가진 선반이고, 바뀌는 필드는 `set_aside`, 늘어나는 양은 그 줄의 수입니다.

효과가 바꾸는 필드는 사건이 일어날 때마다 달라지는 값입니다. 그래서 범위 파일에서 그 필드를 적지 않으면 0에서 시작합니다. 표의 `does` 칸(5장)이 바꾸는 수 필드도 같습니다. 0이 그 필드의 타입의 값이 아니면 꼭 적어야 합니다(3장 4절).

효과가 있는 사건은 표의 행의 `emits` 칸에서만 내보냅니다. 가정과 타이머의 `if broken`(9장)에 적으면 읽지 못합니다.

효과는 사건 하나에 한 줄입니다. 대상이 될 수 있는 것은 선반처럼 다른 엔티티의 인스턴스입니다. 기능의 대상인 꾸러미 자신의 필드는 표의 `does` 칸이 바꾸므로(5장), 그 기능이 내보내는 사건의 효과로 적으면 읽지 못합니다. 같은 엔티티라도 대상이 아닌 인스턴스(다른 꾸러미)는 아직 효과로도 `does`로도 바꾸지 못합니다. 꾸러미의 줄(목록의 항목)은 어느 사건에서도 대상이 될 수 없습니다.

```
event ItemHeld(basket, line)
  effect: line.quantity decreases by 1
```

검사: 읽지 못합니다(종료 코드 2). `효과로 목록의 항목을 바꿀 수는 없습니다: line.quantity decreases by 1`

```
event ItemHeld(basket, line)
  effect: shelf of line.item set_aside increases by line.quantity
  effect: shelf of line.item on_hand decreases by line.quantity
```

검사: 읽지 못합니다(종료 코드 2). `사건 ItemHeld 에 effect: 줄이 둘 이상 있습니다. 사건 하나에는 효과를 하나만 적을 수 있습니다: shelf of line.item on_hand decreases by line.quantity`

바뀌는 필드는 수 필드여야 합니다.

```
event ItemHeld(basket, line)
  effect: shelf of line.item item increases by line.quantity
```

검사: 읽지 못합니다(종료 코드 2). `효과의 대상이 어휘에 선언된 수 필드가 아닙니다: shelf of line.item item increases by line.quantity`

## 6. 이 장의 어휘

지금까지 쓴 것을 모은 어휘입니다. 1장의 `pantry.goethe`를 이것으로 바꿉니다.

```
vocabulary Pantry                          owner: human  grammar: 2

type Count is integer, between 0 and 9 inclusive

-- 선반. 품목마다 하나다.
entity Shelf
  item      : Item
  on_hand   : Count
  set_aside : Count (changes)

-- 꾸러미의 한 줄. 품목 하나와 그 수다.
entity Line
  item     : Item
  quantity : Count

-- 꾸러미 신청.
entity Basket
  lines : list of Line
  state : one of Draft, Ready

-- 이 줄을 이 선반에서 더 떼어 둘 수 있다.
define line_fits(shelf, line) : yes or no
  is (shelf.set_aside + line.quantity) at most shelf.on_hand

-- 이 꾸러미의 모든 줄을 떼어 둘 수 있다.
define fits(basket) : yes or no
  is for every line in basket.lines: line_fits(shelf: shelf of line.item, line: line) equals yes

-- 받는 사건
event Submit(basket)

-- 내보내는 사건
event PickupNotice(basket)
event Refused(basket)

event ItemHeld(basket, line)
  effect: shelf of line.item set_aside increases by line.quantity
```

검사: 통과합니다(종료 코드 0).

1장의 기능 파일과 범위 파일을 그대로 두고 검사기를 돌리면 통과합니다. 기능은 아직 선반도 정의도 쓰지 않으니까요. 3장에서 범위에 선반과 줄을 놓고, 5장에서 기능이 정의와 사건을 쓰게 합니다. 기능이 받는 사건은 어휘에 선언되어 있어야 합니다. 내보내는 사건은 선언하지 않아도 검사기가 `주의`만 내지만(부록 라), 읽는 사람이 낱말을 한곳에서 찾을 수 있게 모두 선언해 둡니다.

## 7. 정확한 규칙

| 선언 | 꼴 | 규칙 |
| --- | --- | --- |
| 머리 | `vocabulary <이름>  owner: human  grammar: 2` | 파일의 첫 줄이고, 줄의 맨 앞에서 시작합니다. 들여 쓰거나 `grammar: 2`가 없으면 읽지 못합니다. `owner:`를 적으면 `human`이어야 합니다 |
| 수 타입 | `type <이름> is integer, between <수> and <수> inclusive` | 두 한계를 모두 적습니다. 한계 뒤에 `, step <수>`를 적으면 그 수의 배수만 값입니다. `decimal`은 읽지 못합니다. `Count`도 선언해야 합니다. `integer` 뒤에 단위의 이름을 적을 수 있습니다(6장 14절) |
| 엔티티 | `entity <이름>` 아래 `<필드> : <타입>` | 이름이 대소문자만 다른 엔티티가 이미 있으면 읽지 못합니다. 필드 타입 뒤에 쉼표를 두고 글을 덧붙이면 읽지 못합니다(`one of`에서만 쉼표가 값을 가릅니다) |
| 정의 | `define <이름>(<인자>, …) : <결과 타입>` 아래 `is <식>` | 결과 타입이 `yes or no`면 본문은 조건, 수 타입이면 수, 그 밖이면 값입니다. 결과 타입이 열거이면 본문이 낼 수 있는 값이 모두 그 타입의 값이어야 합니다. 결과 타입을 빼면 읽지 못합니다. 결과 타입에 바로 적은 `one of`의 값은 식에 쓰지 못합니다. 본문에 그 값을 쓰려면 `type`으로 이름을 붙여 선언하고 결과 타입에 그 이름을 적습니다. 인자가 엔티티의 소문자 이름이 아니면 `<인자>: <엔티티>`로 적습니다. 인자가 없으면 `define price : Won`처럼 괄호를 빼도 됩니다. 인자가 없는 정의는 이름만으로 부르므로, 그 이름은 열거 값, 엔티티의 소문자 이름, 사건의 값의 이름, `now`, 범위의 인스턴스 이름과 달라야 합니다(부록 나 6절). 결과가 결과 타입의 한계를 넘을 수 있으면 `since <기능>.<문장 번호>`가 있어야 합니다 |
| 사건 | `event <이름>(<인자>, …)` | 인자 가운데 생애 주기 대상을 가리키는 것 하나가 그 인스턴스이고, 줄마다 내보내는 사건은 그 항목의 인자도 받습니다. 생애 주기 대상을 가리키는 인자에 목록의 항목을 실으면 읽지 못합니다(5장 9절). 인자는 차례가 아니라 이름으로 읽습니다 |
| 효과 | `effect: <대상> <수 필드> increases by <식>` | `decreases by`도 씁니다. 사건마다 한 줄까지입니다. 대상은 `<엔티티> of <경로>`이거나 다른 엔티티를 가리키는 필드입니다(필드이면 `basket.home.set_aside`처럼 점으로 잇습니다). 기능의 대상과 같은 엔티티의 인스턴스와 목록의 항목은 대상이 될 수 없습니다. 효과가 있는 사건은 표의 행의 `emits`에서만 내보냅니다 |

| 필드의 타입 | 값 |
| --- | --- |
| `one of <값>, <값>`, `yes or no`, 이렇게 선언한 타입 | 그 값 가운데 하나(`yes or no`는 `yes`나 `no`). 생애 주기 대상의 이 필드는 지금 상태이고 처음에는 첫 값입니다 |
| `list of <엔티티>` | 항목의 목록. 항목 엔티티는 이름(또는 엔티티) 필드 하나와 수 필드 하나입니다 |
| `<엔티티>` | 그 인스턴스의 이름 |
| 수 타입 | 정수 |
| 그 밖의 타입 | 이름 |

정의, 효과, 그리고 기능 파일의 모든 식에서 이름은 영문자, 숫자, `_`로만 씁니다. 정의와 효과에는 `whenever`, `exactly when`, `between … inclusive`를 쓸 수 없습니다.

## 8. 이 장의 요약

- 어휘는 다섯 가지 선언(`vocabulary`, `type`, `entity`, `define`, `event`)으로 이루어지고, AI가 초안을 내고 사람이 문장마다 확정합니다.
- 필드의 타입은 `one of`, `yes or no`, `list of`, 수 타입, 다른 엔티티, 그 밖의 이름 가운데 하나로 읽힙니다.
- 정의는 이름 붙은 식이고, 결과 타입이 본문과 맞아야 합니다. 결과가 그 타입의 한계를 넘을 수 있으면 `since` 근거가 있어야 합니다.
- 사건의 효과는 엔티티의 수 필드를 늘리거나 줄입니다. 목록의 항목은 대상이 될 수 없습니다. 효과나 `does`가 바꾸는 수 필드는 범위에서 적지 않으면 0에서 시작하고, 0이 그 타입의 값이 아니면 꼭 적어야 합니다.
- 이 장의 파일은 `examples/ch02/`에 있습니다.

## 9. 해 볼 것

- 해 볼 것 2-1. 선반이 비었는지를 묻는 정의 `empty(shelf) : yes or no`를 뺄셈 없이 써 보십시오. 답은 부록 마에 있습니다.
