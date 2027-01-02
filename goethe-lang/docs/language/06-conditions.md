# 6장. 조건식

조건식은 참이나 거짓이 되는 식입니다. 생애 주기 표의 `when` 칸, 어휘의 정의, 그리고 7장부터 볼 불변식, 기한, 예시가 모두 조건식을 씁니다. 이 장에서는 조건식의 낱말을 하나씩 봅니다. Goethe의 조건식은 기호 대신 낱말을 쓰고, 같은 뜻을 한 가지로만 씁니다. 그래서 낱말의 수가 적습니다.

## 1. 이 장의 예를 돌리는 법

이 장의 예는 기능 파일의 `always` 절에 문장으로 넣어 검사기에 묻습니다. `always` 절의 문장은 도달할 수 있는 모든 상태에서 참이어야 하는 조건입니다. 7장에서 자세히 다루고, 이 장에서는 그 뜻만 알면 됩니다. 검사기는 범위 안의 모든 상태에서 그 조건을 평가하고, 거짓이 되는 상태가 있으면 그곳에 이르는 사건열을 보여 줍니다.

5장의 기능 파일에서 `always` 절의 `none`을 문장으로 바꿔 넣습니다.

```
always
  I1  for every shelf in shelfs: shelf.set_aside at most shelf.on_hand
```

검사: 통과합니다(종료 코드 0).

이 문장은 "모든 선반에서 떼어 둔 수는 선반에 있는 수를 넘지 않는다"는 뜻입니다. `shelfs`는 모든 선반의 모음이고, `for every … :`는 그 모음의 모든 원소에 대해 참이라는 양화입니다. 양화는 6절에서, 모음은 7절에서 자세히 봅니다. 문장마다 붙이는 증거의 요구(`requires`)는 7장부터 적고 그 뜻은 12장에서 봅니다. 이 장의 예에는 적지 않았습니다.

## 2. 값과 이름

조건식의 가장 작은 조각은 값입니다.

- 정수: `0`, `1`, `172800`, `-300`. 음수는 숫자에 `-`를 바로 붙여 적습니다. `-`의 양쪽을 띄우면 뺄셈입니다(4절). 소수는 적을 수 없습니다.
- 이름: 변수(`shelf`, `line`), 어휘의 `one of` 값(`Ready`), 범위의 인스턴스 이름(`b1`, `rice`).
- 필드: `<이름>.<필드>`. `shelf.on_hand`는 그 선반의 `on_hand`입니다. 범위의 인스턴스 이름에는 생애 주기 대상일 때만(`b1.state`) 필드를 바로 붙입니다.
- 찾기: `<엔티티의 소문자 이름> of <경로>`. 경로의 값을 이름으로 가진 인스턴스입니다. `shelf of line.item`은 그 줄의 품목(`rice` 따위)을 이름으로 가진 선반입니다. 범위 파일에서 선반의 `item`을 적지 않으면 선반 자신의 이름이 되므로(3장 4절), 그 품목의 선반을 찾게 됩니다.

필드는 이름에 붙입니다. 찾은 인스턴스에 바로 필드를 붙일 수는 없습니다.

```
always
  I1  for every basket in baskets: for every line in basket.lines: line.quantity at most (shelf of line.item).on_hand
```

검사: 읽지 못합니다(종료 코드 2). `식을 해석하지 못했습니다 (해석되지 않은 부분이 남음)`

찾은 인스턴스의 필드가 필요하면 그 인스턴스를 정의의 인자로 넘깁니다. 2장의 `line_fits(shelf: shelf of line.item, line: line)`이 그렇게 합니다. 정의 안에서는 인자 `shelf`에 필드를 붙일 수 있습니다. 다른 엔티티를 가리키는 필드(3장 5절의 `shelf.room`) 뒤에는 필드를 한 겹만 더 이을 수 있습니다. `shelf.room.floor`는 그 선반이 있는 방의 `floor`입니다. 두 겹을 잇는 것과 정의의 본문에서 잇는 것은 알 수 없는 필드라는 오류입니다. 그때는 `room of shelf.room`을 정의에 넘깁니다. 개체를 받는 인자에 인스턴스의 이름만 적거나 이미 개체인 변수를 다시 찾아도(`shelf of shelf`) 오류이고, 그 글이 어떻게 적을지 알려 줍니다.

식에 쓰는 이름은 영문자, 숫자, `_`로만 씁니다(2장 4절).

## 3. 비교

비교는 두 값을 낱말로 견줍니다.

| 꼴 | 뜻 |
| --- | --- |
| `a at least b` | `a ≥ b` |
| `a at most b` | `a ≤ b` |
| `a more than b` | `a > b` |
| `a less than b` | `a < b` |
| `a equals b` | `a = b`. 수끼리도, 이름끼리도 견줍니다 |
| `a is not b` | a와 b가 같지 않습니다 |
| `a between b and c inclusive` | `b ≤ a ≤ c` |
| `a is one of X, Y` | a가 X나 Y 가운데 하나 |

한계를 낱말로 적는 것은 설계의 읽기 규칙입니다(설계 문서 6절의 규칙 3). `between`은 양 끝을 포함하는 구간이고(결정 62), `inclusive`를 꼭 적습니다. 빼면 오류입니다.

```
always
  I1  for every shelf in shelfs: shelf.set_aside between 0 and shelf.on_hand inclusive
```

검사: 통과합니다(종료 코드 0).

```
always
  I1  for every shelf in shelfs: shelf.set_aside between 0 and shelf.on_hand
```

검사: 읽지 못합니다(종료 코드 2). `식을 해석하지 못했습니다 ('inclusive' 가 필요함)`

`is one of`는 상태를 견줄 때 자주 씁니다. `basket.state is one of Ready, Collected`는 꾸러미가 그 두 상태 가운데 하나라는 뜻입니다. `is one of` 뒤의 이름이 그 필드의 값이 아니면(오타 따위) 읽지 못합니다(부록 라). 이름이 맞더라도 뜻한 상태인지는 눈으로 확인하십시오.

## 4. 셈

수끼리는 `+`와 `-`로 더하고 뺍니다. 곱셈은 `<식> times <식>`, 나눗셈은 `<식> divided by <식> rounded <방향> to <단위>`, 나머지는 `remainder of <식> by <식>`, 두 수 가운데 큰 쪽과 작은 쪽은 `larger of <식> and <식>`, `smaller of <식> and <식>`으로 적습니다. 나눗셈의 방향은 `down`, `up`, `half up`, `half even`, `toward zero` 가운데 하나이고, 단위는 몫을 맞출 1 이상의 정수입니다(`rounded down to 1`이면 내림한 정수 몫). `+`와 `-`끼리는 괄호 없이 이어 쓰지만, 그 밖의 연산을 다른 연산과 섞거나 셈을 비교와 함께 쓰면 괄호로 묶습니다(`(shelf.on_hand times 2) at most 9`, 아래 상자의 `(shelf.set_aside + shelf.given) at most shelf.on_hand`). 나누는 수가 타입으로 보아 0이 될 수 있으면, 그렇지 않다는 근거가 없을 때 검사가 실패합니다. `down`은 작은 쪽입니다(-7을 2로 나누면 -4). `half up`은 반이면 0에서 먼 쪽입니다(-5를 2로 나누면 -3). `remainder of`는 늘 0 이상입니다(-7을 3으로 나눈 나머지는 2). 기호 `*`와 `/`는 없습니다.

```
always
  I1  for every shelf in shelfs: (shelf.set_aside + shelf.given) at most shelf.on_hand
```

검사: 통과합니다(종료 코드 0).

```
always
  I1  for every shelf in shelfs: shelf.set_aside at most shelf.on_hand * 2
```

검사: 읽지 못합니다(종료 코드 2). `식을 해석하지 못했습니다 (해석되지 않은 부분이 남음)`

조건 안의 뺄셈은 음수가 되어도 됩니다(`always`의 `(shelf.set_aside - shelf.on_hand) at most 0`은 통과합니다). 셈의 값을 담는 자리(결과 타입이 수인 정의의 본문, `does`의 새 값, 내보내는 사건의 값)는 그 타입의 한계 안이어야 하므로, 타입으로 확인되지 않으면 `since`로 근거를 적고(2장 4절), 근거를 적어도 탐색 중에 한계를 벗어나면 실패합니다. 조건의 뺄셈처럼 검사기가 근거로 읽지 않는 자리에 `since`를 적으면 읽지 못합니다. 읽는 자리는 7장 5절에 있습니다.

## 5. and와 not

`A and B`는 둘 다 참이라는 뜻이고, `not A`는 A가 거짓이라는 뜻입니다. `not`은 바로 뒤의 조각 하나에 붙고, `and`보다 단단히 묶입니다. 그래서 `not A and B`는 `(not A) and B`입니다. 묶음을 바꾸려면 괄호를 씁니다.

둘 가운데 적어도 하나를 말할 때는 `either (A) or (B)`로 씁니다. 둘 다 참이어도 참입니다. 앞에 `either`를 붙이지 않은 `A or B`는 읽지 못합니다.

```
always
  I1  for every shelf in shelfs: shelf.set_aside at most shelf.on_hand or shelf.given equals 0
```

검사: 읽지 못합니다(종료 코드 2). `식을 해석하지 못했습니다 (either … or 는 조건 자리에서 'either <묶음> or <묶음>' 으로 씀. 묶음은 괄호로 묶은 조건이나 not 이고, 부름은 '(<부름> equals yes)' 처럼 견주어 괄호로 묶음)`

두 조건은 저마다 괄호로 묶습니다. 셋 가운데 적어도 하나이면 `either (A) or (either (B) or (C))`처럼 겹치고, 다른 조건과 `and`로 이으려면 `either` 전체를 괄호로 묶습니다.

```
always
  I1  for every shelf in shelfs: either (shelf.set_aside equals 0) or (shelf.given equals 0)
```

검사: 통과합니다(종료 코드 0).

같은 뜻을 `not (not (A) and not (B))`로 적어도 통과하지만 읽기 어려우니 `either`를 씁니다(`goethe-lang/docs/guide-ai.md` 5절). 상태를 고르는 "이 상태이거나 저 상태"는 `is one of`가 맡습니다.

검사기는 `(A) and (B)`와 `either (A) or (B)`를 왼쪽부터 봅니다. A에서 답이 정해지면 B는 계산하지 않습니다. 8절의 `whenever A: B`도 A가 거짓이면 B를 계산하지 않습니다. 0이 될 수 있는 수로 나누는 식(4절)은 0이 아니라는 조건을 이렇게 앞에 두면 0일 때 계산하지 않습니다. 나누는 식의 근거 `since`는 그래도 적습니다.

## 6. 양화

`for every <변수> in <모음>: <조건>`은 모음의 모든 원소에 대해 조건이 참이라는 뜻입니다. `for some <변수> in <모음>: <조건>`은 조건이 참인 원소가 하나라도 있다는 뜻입니다. 모음은 유한해야 하고, 범위 파일이 그 원소를 정합니다(설계 문서 6절의 규칙 5).

두 양화는 원소를 모두 계산합니다. 앞의 원소에서 답이 정해져도 멈추지 않습니다. 그래서 값이 정해지지 않는 원소가 하나라도 있으면(0으로 나누기 따위) 검사가 실패하고, 범위 파일에 적은 줄의 차례는 판정을 바꾸지 않습니다. 그런 원소가 있을 수 있으면 콜론 뒤의 앞자리에 거르는 조건을 둡니다(5절).

콜론 뒤의 조건은 문장 끝까지 갑니다. 그래서 `for every`를 두 겹으로 쓰면 둘째는 첫째의 조건 안에 있습니다. 설계는 양화를 두 겹까지 허용합니다. 검사기는 세 겹도 받지만 두 겹을 넘기지 마십시오(부록 라).

```
always
  I1  for some basket in baskets: basket.state is one of Draft
```

검사: 실패합니다(종료 코드 1). `[I1] 불변식이 깨집니다` `시나리오: Submit(b1) → Cancel(b2) → Cancel(b3)`

"늘 신청서를 쓰는 중인 꾸러미가 하나는 있다"는 문장입니다. `b1`은 준비되고 `b2`와 `b3`은 물려져서 `Draft`에 남은 꾸러미가 없는 사건열에서 깨집니다. 검사기는 깨지는 곳에 이르는 가장 짧은 사건열을 보여 줍니다.

## 7. 모음

양화와 합이 도는 모음은 넷입니다.

| 꼴 | 뜻 | 예 |
| --- | --- | --- |
| `<엔티티의 소문자 이름>s` | 그 엔티티의 모든 인스턴스 | `shelfs`, `baskets` |
| `<…>s in <상태>, <상태>` | 그 상태에 있는 대상의 인스턴스. 생애 주기 대상에만 쓰고, `in` 뒤에는 그 대상의 상태만 적습니다(아니면 읽지 못합니다) | `baskets in Ready, Collected` |
| `<목록 필드> of <모음>` | 모음의 인스턴스마다 그 목록을 이어 붙인 것 | `lines of baskets in Ready` |
| `<변수>.<목록 필드>` | 한 인스턴스의 목록 | `basket.lines` |

엔티티 모음의 이름은 소문자 이름 뒤에 `s`만 붙입니다. 영어의 복수형이 달라도 그렇습니다. `Shelf`의 모음은 `shelves`가 아니라 `shelfs`입니다.

```
always
  I1  for every shelf in shelves: shelf.set_aside at most shelf.on_hand
```

검사: 읽지 못합니다(종료 코드 2). `알 수 없는 이름: shelves`

## 8. whenever와 exactly when

"A이면 B"는 `whenever A: B`로 씁니다. 한 방향 함의입니다. A가 거짓이면 문장은 참이고 B는 보지 않습니다. 일반적인 `if`는 없고, 함의는 이 두 낱말로만 씁니다(설계 문서 6절의 규칙 2).

```
always
  I1  for every basket in baskets: whenever basket.state is one of Collected: (count of PickupNotice(basket)) equals 1
```

검사: 통과합니다(종료 코드 0).

"받아 간 꾸러미에는 받으러 오라는 알림이 꼭 한 번 갔다"는 뜻입니다. `count of`는 10절에서 봅니다.

"A와 B는 참거짓이 같다"는 `A exactly when B`로 씁니다. 양방향 함의입니다. 두 방향을 모두 요구하므로 `whenever`보다 강합니다. 위의 문장을 양방향으로 바꿔 "알림이 간 적이 있는 것은 꾸러미가 준비되었거나 받아 갔을 때이고, 그때뿐이다"라고 적어 봅니다.

```
always
  I1  for every basket in baskets: (count of PickupNotice(basket)) at least 1 exactly when basket.state is one of Ready, Collected
```

검사: 실패합니다(종료 코드 1). `[I1] 불변식이 깨집니다` `시나리오: Submit(b1) → Cancel(b1)`

검사기가 보여 주는 사건열은 `Submit(b1) → Cancel(b1)`입니다. 준비된 꾸러미를 물리면 알림은 이미 갔는데 상태는 `Cancelled`입니다. 양방향 문장은 이것을 막지만, 진술의 표는 이것을 허락합니다. 둘 중 어느 쪽이 의도인지는 사람이 정합니다. 요청이 한 방향만 말했다면 `whenever`로 쓰고, 두 방향을 말했다면 `exactly when`으로 씁니다(`goethe-lang/docs/guide-ai.md` 6절).

`whenever`의 조건과 결과, `exactly when`의 양쪽은 저마다 한 칸입니다. 한 칸은 비교 하나나 괄호로 묶은 조건, `not` 따위입니다. `and`로 이은 조건을 두려면 `whenever ((A) and (B)): C`, `A exactly when ((B) and (C))`처럼 괄호를 한 겹 더 두릅니다. `whenever` 안에 `whenever`를 두려면 `whenever A: (whenever B: C)`처럼 안쪽을 괄호로 묶습니다. 묶지 않으면 읽지 못합니다. `exactly when`은 이어 쓰지 않고, 다른 식과 함께 쓰려면 괄호로 묶습니다.

## 9. 쓸 수 있는 자리

`whenever`, `exactly when`, `between … inclusive`는 쓸 수 있는 자리가 정해져 있습니다(결정 62). `always`의 문장, `within`의 조건(8장), 예시의 `expect`(11장), 함수의 `requires`(15장)입니다. 생애 주기 표의 `when` 칸에는 `whenever`와 `exactly when`을 쓰지 않습니다. 그 칸은 명제를 적는 자리가 아니기 때문입니다(결정 120). `between … inclusive`는 그 칸과 함수의 `when` 갈래(결정 300), 결정표의 칸(15장)에도 씁니다. 어휘의 정의와 효과에도 쓸 수 없습니다(2장 4절, 7절). 쓸 수 없는 자리에 쓰면 오류입니다.

| 자리 | 쓸 수 있는 것 | 이름이 가리키는 것 |
| --- | --- | --- |
| `when` 칸 | 이 장의 모든 것. 다만 `whenever`, `exactly when`은 뺍니다 | `basket`은 지금 사건을 받은 꾸러미 |
| 어휘의 정의 | 이 장의 모든 것. 다만 `whenever`, `exactly when`, `between … inclusive`와 `count of`, 그리고 `baskets`처럼 엔티티의 모든 인스턴스를 도는 모음은 뺍니다(정의는 인자로 받은 인스턴스의 필드만 읽습니다. 결정 62, 103) | 인자 |
| `always`의 문장 | 모두 | 양화로 묶은 변수 |
| `within`의 조건 | 모두 | 문장에 적은 변수(8장) |
| `expect` | 모두 | 범위의 인스턴스 이름(11장) |

`when` 칸에도 `count of`(10절)를 씁니다. 검사기는 `always`의 문장, `within`의 조건, `expect`, 표의 `when`, `does`, `emits` 칸에 쓴 `count of`의 사건과, 가정, 타이머, 기한이 쓰는 사건을 셉니다. 5장의 표에서 신청을 한 번 거절당한 꾸러미는 다시 받지 않게 고쳐 봅니다.

```
  | 1  | Draft     | Submit         | (count of Refused(basket)) at most 0      | Ready     | nothing | for every line in basket.lines: ItemHeld(line: line), PickupNotice()                                         |
  | 2  | Draft     | Submit         | not ((count of Refused(basket)) at most 0) | Draft     | nothing | Refused()                                                                                                    |
```

검사: 통과합니다(종료 코드 0). `사건 Refused 의 횟수가 상한 3 에 이른 뒤에도 일어나`

## 10. count of

`count of <사건>(<인스턴스>)`는 생애 주기 대상의 인스턴스 하나에 그 사건이 지금까지 일어난 횟수입니다. 받은 사건도, 내보낸 사건도 셉니다. 상태 필드만으로는 알 수 없는 과거, 이를테면 "알림이 몇 번 갔는가"를 묻습니다.

```
always
  I1  for every basket in baskets: (count of PickupNotice(basket)) at most 1
```

검사: 통과합니다(종료 코드 0).

괄호에는 누구의 사건을 셀지를 적습니다. 그래서 대상 자신(`basket`), `for every … in baskets`의 변수, 대상을 가리키는 필드처럼 이름이 있는 개체만 적습니다. 대상과 같은 엔티티의 목록이 어휘에 있어도 그 목록의 항목을 적으면 읽지 못합니다. 항목에는 이름이 없어 누구의 사건을 셀지 정해지지 않기 때문입니다(결정 495). 5장 9절의 `emits` 칸과 같습니다. 어휘에 인자 없이 선언한 사건(`event Tick()`)도 대상의 인스턴스마다 세므로, 선반처럼 다른 엔티티의 이름을 적으면 읽지 못합니다(결정 497).

내보낸 사건은 내보낼 때마다 셉니다. 9장의 가정을 깬 사건에 `if broken`이 내보내는 경보도 셉니다. 다만 `monitor`는 견주지 않은 출력(12장 5절)을 `count of`에 세지 않고, 가정과 타이머의 `only after` 뒤의 사건으로만 셉니다. 기한의 조건에서는 그 기한이 끝나는 시각까지 진술이 요구한 대로 나온 출력만 셉니다(결정 481, 8장 4절). `handled by` 행에 닿아 `drop` 없는 가정이나 타이머를 깬 걸음의 경보도 예시와 `monitor`가 똑같이 `count of`와, 그 경보를 `only after` 뒤에 적은 가정과 타이머의 판정에 넣습니다. 받은 사건은 표가 그 사건을 어떻게 다뤘는지에 따라 셉니다. 9장의 가정과 8장의 타이머가 `at most <n> in total`로 세는 횟수도 받은 사건에는 같은 규칙을 따르고, 내보낸 사건은 세지 않습니다(9장 2절). 가정이 깨졌든 아니든 `impossible` 행과 행이 없는 칸에 닿은 사건은 세지 않습니다.

| 받은 사건이 지난 길 | `count of` | 가정과 타이머의 `at most` |
| --- | --- | --- |
| 처리로 끝나는 행(`lifecycle`의 7칸 행, `reactions` 표의 행)이 처리함 | 셉니다 | 셉니다 |
| `ignored` 행이 처리함 | 셉니다 | 셉니다 |
| 가정이나 타이머를 깨고 `if broken`의 `drop`으로 버려짐 | 세지 않습니다 | 세지 않습니다 |
| 가정이나 타이머가 깨졌지만 `drop`이 없어 처리로 끝나는 행이나 `ignored` 행이 처리함 | 셉니다 | 셉니다 |
| `impossible` 행에 닿음 | 세지 않습니다 | 세지 않습니다 |
| 행이 없는 칸에 닿음 | 세지 않습니다 | 세지 않습니다 |
| `handled by` 행에 닿음 | 세지 않습니다 | `check`와 예시, `test`는 그 칸을 따라가지 않아 세지 않습니다. `monitor`는 셉니다 |

`test`에는 예외가 하나 있습니다. `handled by` 행에 닿은 사건이 내야 하는 `if broken`의 경보를 견줄 때는, 그 경보만을 위해 그 사건도 따로 셉니다(12장).

탐색은 횟수를 3까지만 셉니다(`goethe-lang/docs/guide-ai.md` 10절). 그래서 `at least`와 `less than`은 3보다 큰 수와, `at most`, `more than`, `equals`는 3 이상의 수와 견주면 `주의`를 냅니다. 센 횟수로 본 답과 실제 횟수로 본 답이 갈릴 수 있기 때문입니다. 3을 넘은 뒤는 확인하지 않는 것이 아니라 멈춘 수 3으로 평가하므로, 횟수끼리 더하거나 견주는 비교도 답이 갈릴 수 있으면 `주의`를 냅니다(가정이 3 아래로 묶은 사건의 횟수만 쓰는 비교 따위는 빼고). 이런 문장은 포화 때문에 거짓 위반이 날 수 있습니다. 거꾸로 탐색에서 깨지지 않은 불변식이 실제 횟수로는 깨지는 시나리오를 찾으면, 통과는 그대로 두고 그 불변식과 시나리오를 `주의`로 적습니다. 거절(`Refused`)은 한 꾸러미에 몇 번이고 일어날 수 있어서, 횟수가 상한에 이른다는 `주의`도 함께 나옵니다. 예시(11장)는 3에서 멈추지 않고 실제 횟수로 세므로, `expect`의 비교에는 이 `주의`가 나오지 않습니다. `test`의 무작위 실행과 `monitor`도 실제 횟수로 셉니다. 가정을 지킨 사건만으로 무작위 실행에서 깨지는 불변식에는 `test`가 `tested`를 남기지 않습니다(12장 6절).

```
always
  I1  for every basket in baskets: (count of Refused(basket)) at most 5
```

검사: 통과합니다(종료 코드 0). `사건 횟수는 3 에서 멈추므로(포화) 'at most 5' 비교는 실제 횟수와 다를 수 있습니다`

어휘에도 `observes`에도 없는 사건을 세면 검사기가 읽지 못합니다. 사건 이름의 오타는 이렇게 드러납니다. 어휘에는 있지만 `observes`에 없는 사건의 횟수는 늘 0이고, 검사기가 `주의`를 냅니다.

```
always
  I1  for every basket in baskets: (count of Thanks(basket)) equals 0
```

검사: 읽지 못합니다(종료 코드 2). `count of Thanks 의 Thanks 은(는) 어휘 Pantry 에도 observes 에도 없는 사건입니다`

## 11. sum of

`sum of <식> for <변수> in <모음> where <조건>`은 모음의 원소 가운데 조건이 참인 것마다 식의 값을 더한 수입니다. `where <조건>`은 빼도 됩니다. 2장에서 본 떼어 둔 수 `set_aside`가 무엇과 같아야 하는지를 합으로 적어 봅니다.

```
always
  I1  for every shelf in shelfs: shelf.set_aside equals
      (sum of line.quantity for line in lines of baskets in Ready where line.item equals shelf.item)
```

검사: 통과합니다(종료 코드 0).

"선반에 떼어 둔 수는, 준비된 꾸러미들의 줄 가운데 그 선반의 품목인 줄의 수를 모두 더한 것과 같다"는 뜻입니다. 문장이 길어 둘째 줄로 이어 썼습니다(4장 3절).

`where`의 조건은 뒤의 `and`까지 가져갑니다(`where (A) and (B)`). `whenever`, `exactly when`, `between`은 `where`에 쓸 수 없습니다. 합을 다른 것과 견주거나 합 뒤에 다른 식을 이을 때는 `( sum of … )`처럼 합을 괄호로 묶어야 하고, 묶지 않으면 읽지 못합니다.

```
always
  I1  for every shelf in shelfs: (sum of line.quantity for line in lines of baskets in Ready where line.item equals shelf.item) equals shelf.set_aside
```

검사: 통과합니다(종료 코드 0).

## 12. 정의 부르기

어휘의 정의는 `<정의>(<인자>: <식>, <인자>: <식>)`으로 부릅니다. 결과 타입이 수인 정의의 부름은 수로 씁니다. 결과 타입이 `yes or no`인 정의의 부름은 `<부름> equals yes`나 `<부름> equals no`로 적어야 조건이 되고, 견주지 않은 맨 부름은 읽지 못합니다. 예·아니오 값을 담는 자리(필드의 새 값, 내보내는 사건의 값)에서는 거꾸로 견주지 않고 부름을 그대로 적습니다(15장 9절). 5장의 `when` 칸이 `fits(basket: basket) equals yes`와 `equals no`로 그렇게 불렀습니다. 같은 정의를 불변식에서 불러 "준비된 꾸러미는 늘 다 떼어 둘 수 있다"고 적으면 어떻게 될까요?

```
always
  I1  for every basket in baskets in Ready: fits(basket: basket) equals yes
```

검사: 실패합니다(종료 코드 1). `[I1] 불변식이 깨집니다` `시나리오: Submit(b1)`

`Submit(b1)` 한 번에 깨집니다. `fits`는 "아직 떼어 두지 않은 물건으로 이 꾸러미를 채울 수 있는가"를 묻는데, 준비된 꾸러미의 물건은 이미 떼어져 있으니 그 수만큼 덜 남아 있습니다. 정의의 이름만 보고 뜻을 짐작하지 말고 본문을 읽어야 하는 까닭입니다.

## 13. 비교가 빠진 조건

조건이 와야 할 자리에 비교 없이 수를 적으면, 검사기는 식의 종류가 맞지 않는다고 답하고 읽지 못합니다.

```
always
  I1  for every shelf in shelfs: shelf.set_aside
```

검사: 읽지 못합니다(종료 코드 2). `식의 종류가 맞지 않습니다: shelf.set_aside 은(는) 조건이 아닙니다`

`shelf.set_aside`는 수라서 조건의 자리에 둘 수 없습니다. 쓴 사람은 아마 무엇과 견주려 했을 것입니다. 정의에서는 결과 타입이 이런 실수를 잡아 주었습니다(2장 4절).

## 14. 단위와 as

수 타입은 `integer` 뒤에 단위의 이름을 붙여 선언할 수 있습니다. 아래의 `Gram`은 단위가 `g`인 수입니다. 단위가 다른 수끼리는 더하거나 견주지 못하고, 단위가 없는 수를 단위가 있는 자리에 담지도 못합니다. 그대로 적은 수(`500`)는 더하고 견주고 담을 때 상대의 단위를 받고, 곱하고 나눌 때는 단위가 없는 수입니다. 한 줄의 무게를 품목 하나에 500그램으로 쳐서 어휘의 정의로 적어 봅니다.

```
type Gram is integer g, between 0 and 9000 inclusive

define weight(line) : Gram
  is line.quantity times 500
```

검사: 읽지 못합니다(종료 코드 2). `단위가 맞지 않습니다: 정의 weight 의 결과 Gram 은(는) g 인데 식의 단위는 단위 없음 입니다`

`line.quantity`의 타입 `Count`에는 단위가 없어서 곱한 값에도 단위가 없습니다. 그 값이 그램이라는 것은 쓴 사람이 압니다. 그것을 `<식> as <단위>`로 적습니다.

```
type Gram is integer g, between 0 and 9000 inclusive

define weight(line) : Gram
  is (line.quantity times 500) as g
```

검사: 통과합니다(종료 코드 0).

`as`는 수의 값을 바꾸지 않고 단위만 붙입니다. 이미 단위가 있는 수에도 붙습니다. 셈 전체에 붙으므로, 셈의 한쪽에만 붙이려면 `(line.quantity as g) times 500`처럼 괄호로 묶습니다. 검사기는 붙인 단위가 참인지 모릅니다. 그래서 오류를 없애려고 지어 붙이지 않고, `questions`는 `as`를 붙인 식을 모두 사람에게 보입니다. 기능에서도 함수와 결정표에서도 같습니다. 셈마다 단위가 어떻게 정해지는지는 `goethe-lang/docs/guide-ai.md` 5절의 표에 있습니다.

## 15. 정확한 규칙

느슨하게 묶이는 것부터 적었습니다. 아래 단계는 위 단계의 재료입니다. 전체 문법은 부록 가에 있습니다.

| 단계 | 꼴 | 규칙 |
| --- | --- | --- |
| 양화 | `for every <변수> in <모음>: <조건>`, `for some …` | 콜론 뒤는 문장 끝까지 갑니다. 원소를 모두 계산합니다 |
| 한 방향 함의 | `whenever <칸>: <칸>` | 조건과 결과가 저마다 한 칸입니다. `and`로 이으면 괄호를 한 겹 더 두릅니다 |
| 양방향 함의 | `<칸> exactly when <칸>` | 양쪽이 저마다 한 칸입니다. 이어 쓰지 않습니다 |
| 곱 | `<묶음> and <묶음>` | 묶음은 괄호로 묶은 조건이나 `not <묶음>`입니다. 비교도 괄호로 묶어 잇습니다. 왼쪽부터 보고 답이 정해지면 멈춥니다 |
| 부정 | `not <묶음>` | 비교는 괄호로 묶습니다 |
| 비교 | `at least`, `at most`, `more than`, `less than`, `equals`, `is not`, `between … and … inclusive`, `is one of …` | 하나만 씁니다. `yes or no`를 내는 부름은 `yes`나 `no`와는 `equals`로만 견주고, 부름끼리는 `equals`와 `is not`으로 견줍니다 |
| 식 | `<항> + <항> - <항>`, `<항> times <항>`, `<항> divided by <항> rounded <방향> to <단위>`, `remainder of <항> by <항>`, `larger of <항> and <항>`, `smaller of <항> and <항>` | 다른 연산과 함께 쓰면 괄호로 묶습니다. 기호 `*`, `/`는 없습니다. 끝에 `as <단위>`를 붙일 수 있습니다(14절) |
| 항 | 정수, `( <식> )`, 이름, `<이름>.<필드>`, `<정의>(<인자>: <식>, …)`, `count of <사건>(<항>)`, `sum of …`, `<엔티티> of <경로>` | `count of`와 `sum of`는 견주거나 셈할 때 괄호로 묶습니다. `count of`의 괄호 안에는 목록의 항목을 적지 못합니다. 필드는 한 번 붙입니다. 다른 엔티티를 가리키는 필드 뒤에만 한 번 더 붙입니다 |

둘 가운데 적어도 하나(둘 다여도 참)는 `either <묶음> or <묶음>`입니다. 앞에 `either`가 없는 `or`, 소수, 기호 `*`와 `/`는 없습니다. `whenever`, `exactly when`은 `always`, `within`, `expect`와 함수의 `requires`에만 씁니다. `between`은 거기에 더해 `when` 칸과 함수의 `when` 갈래, 결정표의 칸에도 씁니다.

## 16. 이 장의 요약

- 비교는 낱말로 적습니다. `between`에는 `inclusive`를 꼭 적습니다.
- `and`와 `not`이 있고, 둘 가운데 적어도 하나(둘 다여도 참)는 `either (A) or (B)`로 씁니다. 맨 `or`는 없습니다.
- 양화는 유한한 모음 위에서만 돌고, 모음의 이름은 소문자 이름에 `s`를 붙입니다. 원소는 모두 계산합니다.
- 함의는 `whenever`(한 방향)와 `exactly when`(양방향)뿐이고, 쓸 수 있는 자리가 정해져 있습니다.
- `count of`는 사건의 횟수를 탐색에서는 3까지 세고(예시는 실제 횟수로 셉니다), `sum of`는 모음 위의 합입니다. 합은 괄호로 묶어 견줍니다.

## 17. 해 볼 것

- 해 볼 것 6-1. "취소된 꾸러미에는 물건을 내준 적이 없다"를 `count of`로 적어 보십시오. 답은 부록 마에 있습니다.
- 해 볼 것 6-2. "꾸러미가 준비되었거나 받아 갔다"를 두 가지로 적어 보십시오. 답은 부록 마에 있습니다.
