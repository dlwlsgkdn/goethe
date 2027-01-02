# 15장. 함수와 결정표

지금까지 적은 규칙은 사건이 일어나면 꾸러미가 어떻게 되는가였습니다. 나눔 창고에는 다른 종류의 규칙도 있습니다. 식구가 몇이면 몇 개까지 신청할 수 있는가, 들어온 물건을 어느 자리에 두는가 같은 것입니다. 이런 규칙에는 상태도 사건도 없습니다. 입력에서 값 하나가 정해질 뿐입니다. 이 장에서는 그것을 적는 두 파일, 함수 파일(`function`)과 결정표 파일(`decision`)을 처음부터 적고, 기능의 표에서 부릅니다. 12장의 파일에서 이어 갑니다.

## 1. 입력에서 값을 정하는 규칙

창고를 운영하는 사람이 규칙 둘을 새로 정했다고 해 봅니다.

- 몫. 한 집이 한 번에 신청할 수 있는 물건의 수는 식구 수로 정합니다. 혼자 살면 2개, 둘이나 셋이 살면 3개, 넷 이상이면 5개입니다.
- 자리. 들어온 물건을 놓는 자리는 물건의 종류와 먹을 수 있는 날이 며칠 남았는가로 정합니다. 날이 다 된 것은 받지 않습니다. 차게 둘 것은 냉장고에 둡니다. 마른 것은 이레 안에 먹어야 하면 앞자리에, 아니면 뒷자리에 둡니다.

두 규칙은 앞서 무슨 일이 있었는지 묻지 않습니다. 식구가 넷인 집의 몫은 언제 물어도 5개입니다. 같은 입력에는 늘 같은 값이 나옵니다.

이런 규칙을 생애 주기 표에 풀어 적으면 `Submit`을 받는 행이 식구 수의 갈래마다 늘어나고, 몫이 얼마인지는 여러 행의 조건에 흩어집니다. 어휘의 정의(2장 4절)도 알맞지 않습니다. 정의는 식 하나라서 갈래를 나누지 못하고, 어휘는 사람이 문장마다 확정하는 파일이기 때문입니다. 그래서 규칙마다 파일을 하나씩 두고 이름을 붙입니다.

함수 파일인지 결정표 파일인지는 살펴볼 식의 수와 갈래의 수로 고릅니다. 살펴볼 식은 조건에서 비교(6장 3절)의 왼쪽에 적는 식입니다. `people at least 4`에서는 `people`이고, 오른쪽의 견줄 것은 세지 않습니다.

| 무엇 | 함수 파일 | 결정표 파일 |
| --- | --- | --- |
| 첫 낱말 | `function` | `decision` |
| 알맞은 규칙 | 살펴볼 식이 하나이고 갈래가 다섯까지인 규칙 | 살펴볼 식이 둘 이상이거나 갈래가 다섯을 넘는 규칙 |
| 나눔 창고의 예 | 몫. 식구 수 하나를 살핍니다 | 자리. 종류와 남은 날, 둘을 살핍니다 |

어느 쪽으로 적을지는 이 기준으로 정해져 있고, 거꾸로 적으면 검사기가 읽지 못합니다(결정 118, 134). 두 파일 모두 이름이 `.goethe`로 끝나고, 기능 파일과 같은 폴더에서 같은 어휘와 범위를 씁니다. 기능처럼 AI가 쓰고 사람이 승인합니다.

## 2. 함수 파일

함수의 입력에는 타입이 있어야 합니다. 먼저 어휘에 식구 수의 타입을 더합니다.

```
-- 한 집의 식구 수.
type People is integer, between 1 and 9 inclusive
```

검사: 통과합니다(종료 코드 0).

몫을 적은 함수 파일 `allowance.goethe`의 전체입니다.

```
function Allowance(people: People) : Count       uses Pantry  grammar: 2
unapproved

requires
  none

gives
  when people equals 1: 2
  when people between 2 and 3 inclusive: 3
  when people at least 4: 5

always
  I1  result at most (people + 1)
      requires checked
```

검사: 통과합니다(종료 코드 0).

머리줄에는 이름과 입력과 결과의 타입을 적습니다. `Allowance`는 `People`인 `people` 하나를 받아 `Count` 하나를 냅니다. 입력은 `<이름>: <타입>`으로 하나 이상 적고, 여럿이면 쉼표로 잇습니다. 입력과 결과의 타입은 어휘의 수 타입, `type`으로 이름을 붙인 `one of` 타입, 예·아니오(`yes or no`) 가운데 하나입니다. 꾸러미나 선반 같은 엔티티는 입력으로 받지 않습니다. 둘째 줄은 승인 줄입니다. 꼴은 기능 파일과 같고(4장), 빠뜨리면 검사기가 읽지 못합니다.

꼭 있어야 하는 절은 셋이고, 이 차례로 하나씩 적습니다. `requires`와 `always`는 적을 것이 없으면 `none`이라고 적고, `gives`는 비우지 못합니다.

- `requires`는 이 함수를 부를 수 있는 입력의 조건입니다. `Allowance`는 어떤 식구 수에도 답하므로 `none`입니다. 조건이 있는 예는 5절에서 봅니다.
- `gives`는 값입니다. `when <조건>: <값>` 한 줄이 갈래 하나입니다. 나눌 갈래가 없으면 `when` 없이 식 하나만 적습니다.
- `always`는 이 함수의 값이 늘 지키는 조건입니다. 기능에서는 불변식이라고 불렀고(7장), 상태가 없는 함수와 결정표에서는 명제라고 부릅니다. `result`는 함수가 낸 값입니다. I1은 몫이 식구 수에 하나를 더한 수를 넘지 않는다는 말입니다.

낱말 `requires`가 두 번 나옵니다. 줄 맨 앞에 적은 것은 절의 이름이고 입력의 조건을 적는 자리입니다. 명제 아래의 `requires checked`는 12장에서 본, 문장이 요구하는 증거입니다. 함수와 결정표의 명제에는 `requires checked`만 적습니다.

함수를 검사하려면 범위 파일을 두 군데 고칩니다. 첫째, `values` 줄로 입력에 넣어 볼 값을 엽니다. `all`은 그 타입의 모든 값입니다. 둘째, 선반의 `set_aside`와 `given`도 적습니다. 효과가 바꾸는 수 필드를 적지 않으면 0에서 시작하는 것은(3장 4절) 기능을 검사할 때뿐입니다. 함수와 결정표를 검사할 때는 그 값도 적혀 있어야 합니다.

```
  values People: all
  shelf rice: on_hand 2, set_aside 0, given 0
  shelf beans: on_hand 1, set_aside 0, given 0
```

검사: 통과합니다(종료 코드 0).

선반을 3장처럼 적어 두면 함수를 검사하는 명령은 범위를 읽지 못합니다.

```
  shelf rice: on_hand 2
```

검사: 읽지 못합니다(종료 코드 2). `세계 파일을 해석하지 못했습니다: shelf rice: on_hand 2 (필드 set_aside 의 값이 없습니다)`

두 군데를 고쳤으면, 기능을 검사하던 명령에 함수 파일의 이름을 줍니다.

```
$ python3 $GOETHE check allowance.goethe
함수 Allowance  (어휘 Pantry, 범위 pantry_small: 열거한 입력 9가지)
[1/3] 갈래 (열거한 값)
  통과  열거한 입력 9가지가 저마다 갈래 하나에 맞습니다 (갈래 3개)
[2/3] 담는 자리와 근거 (선언된 전체)
  통과  갈래 1 의 값: 타입으로 확인 (식의 범위 2~2, Count 에 담김)
[3/3] 명제 (값을 내는 열거한 입력)
  통과  명제 1개가 값을 내는 입력 9가지에서 성립합니다
결과: 통과. 'checked up to pantry_small' 증거를 장부에 기록했습니다.
```

기능의 `check`는 사건열을 따라가지만, 함수의 `check`는 범위가 연 입력을 하나씩 모두 넣어 봅니다. 여기서는 식구 수 1부터 9까지 아홉 가지이고, 출력은 이것을 "열거한 입력"이라고 부릅니다. "선언된 전체"는 범위와 상관없이 그 타입의 모든 값입니다. 첫 부분은 입력마다 맞는 갈래가 하나인지(3절), 둘째 부분은 갈래의 값이 결과의 타입에 담기는지(5절), 셋째 부분은 명제가 참인지 봅니다.

함수는 입력만 읽습니다. 선반의 수를 읽는 함수는 선반이 바뀌면 같은 식구 수에도 다른 값을 내므로, 검사기가 읽지 못합니다.

```
  when people equals 1: shelf.on_hand
```

검사: 읽지 못합니다(종료 코드 2). `함수 Allowance: shelf.on_hand 은(는) 상태를 읽습니다. 함수는 입력만 읽습니다`

값이 선반의 수에 달려 있으면 그 수를 입력으로 받습니다. 부르는 쪽이 선반에서 읽어 넘깁니다(7절).

## 3. 갈래는 겹치지도 비지도 않습니다

갈래는 위에서부터 보다가 처음 맞는 것을 쓰는 목록이 아닙니다. 적은 차례에는 뜻이 없고, 입력마다 맞는 갈래가 정확히 하나여야 합니다. 5장 8절에서 본 `when`의 갈래와 같은 규칙입니다. 마지막 갈래를 다섯부터로 잘못 적으면 식구가 넷인 집의 몫이 없습니다.

```
  when people at least 5: 5
```

검사: 실패합니다(종료 코드 1). `빈틈: 함수 Allowance 의 입력 (people 4) 에 맞는 갈래가 없습니다. 열거한 입력 가운데 맞는 갈래가 없는 입력은 1가지입니다. 그 밖의 경우를 뜻하는 갈래는 없습니다`

거꾸로 둘째 갈래를 넷까지로 적으면 식구가 넷일 때 갈래 둘이 맞습니다.

```
  when people between 2 and 4 inclusive: 3
```

검사: 실패합니다(종료 코드 1). `겹침: 함수 Allowance 의 입력 (people 4) 에 맞는 갈래가 2개입니다(갈래 2, 3)`

"나머지는 모두 다섯"이라고 적는 꼴도 없습니다.

```
  otherwise: 5
```

검사: 읽지 못합니다(종료 코드 2). `gives 에 when 갈래와 갈래 없는 식을 섞어 적었습니다. 갈래로 나누면 모든 줄을 when 갈래로 적습니다`

나머지를 받아 주는 갈래가 있으면 빠뜨린 경우가 그리로 말없이 들어갑니다. 그런 갈래가 없으므로 빠뜨린 식구 수는 빈틈으로 드러납니다. 맞는 입력이 하나도 없는 갈래도 오류입니다. 5장 10절에서 본 공허함입니다.

## 4. 범위가 여는 값

`check`가 넣어 보는 것은 `values` 줄이 연 값입니다. 값 몇 개만 열 수도 있습니다.

```
  values People: 1, 2, 4, 9
```

검사: 통과합니다(종료 코드 0).

이 범위에서 둘째 갈래를 둘만 덮게 잘못 적어 봅니다. 식구가 셋인 집의 몫이 없습니다.

```
  when people equals 2: 3
```

검사: 통과합니다(종료 코드 0).

빈틈이 있는데 통과합니다. 셋을 열지 않아 넣어 보지 않았기 때문입니다. `audit`은 이것을 "이 단위가 기대는 것"에 적습니다.

```
$ python3 $GOETHE audit allowance.goethe
  겹침·빈틈  열거한 입력 4가지에서 저마다 갈래 하나에 맞음
            선언된 전체에는 맞는 갈래가 없는 값이 있음(예 people 3). 판정은 연 값에서만 봄
  경계      갈래 3 의 조건 'people at least 4': people 의 값 3 에 닿는 입력이 범위에 없음 (4 에는 닿음)
결과: 실패. 승인되지 않은 진술입니다.
```

이 감사가 실패한 까닭은 빈틈이 아니라 승인입니다. 빈틈은 적어 둘 뿐이라, 이대로 승인하면 감사가 통과합니다. 그래서 승인하는 사람은 `겹침·빈틈` 줄과 `경계` 줄을 읽어야 합니다. `경계` 줄은 갈래가 갈리는 곳의 양쪽 값을 범위가 열었는지 적습니다. "닿는 입력이 범위에 없음"이라고 적힌 값이 열지 않은 것입니다.

"선언된 전체"로 시작하는 줄은 갈래의 조건이 모두 입력을 4 같은 값과 견준 것일 때만 나옵니다. 이 줄이 없으면 `audit`도 열지 않은 값의 빈틈과 겹침을 보지 않은 것입니다. 열지 않은 값에서 거짓인 명제는 어느 때에도 적지 않습니다.

`values` 줄은 이렇게 적습니다.

- 값이 1000개 이하인 타입은 `all`로 열 수 있습니다. 그보다 많으면 `all`을 쓰지 못합니다.
- 값 몇 개만 열 때는 갈래가 갈리는 곳마다 양쪽 값을 열고, 타입의 양 끝도 엽니다. `at least 4`가 있으면 3과 4입니다.
- 입력이 여럿이면 연 값의 짝을 모두 넣어 봅니다. 아홉 가지와 열 가지면 아흔 가지입니다. 짝이 20만 가지를 넘으면 검사하지 않고 멈추므로(종료 코드 2), 값이 많은 타입은 몇 개만 엽니다.

수 타입의 입력에 `values` 줄이 없으면 검사기가 읽지 못합니다. 이름 붙은 `one of` 타입과 예·아니오는 줄이 없으면 모든 값을 엽니다.

## 5. 값의 근거와 거절

신청을 받은 뒤 그 집에 남는 몫도 입력에서 정해집니다. 몫에서 신청한 수를 뺀 값입니다. 이 규칙을 적는 데는 새로 셋이 필요합니다. 몫은 이미 적어 둔 `Allowance`를 불러서 얻습니다. 신청이 몫을 넘으면 답할 값이 없으므로 거절합니다. 뺄셈은 음수가 될 수 있으므로, 값이 결과의 타입에 담긴다는 근거를 적습니다. 입력 `asked`의 타입이 `Count`이므로 범위에 `values Count: all`도 더합니다. `left.goethe`의 전체입니다.

```
function Left(people: People, asked: Count) : Count, refuses TooMany       uses Pantry  grammar: 2
unapproved

requires
  none

gives
  when asked at most Allowance(people: people): Allowance(people: people) - asked since guard
  when asked more than Allowance(people: people): refused TooMany

always
  I1  (result + asked) equals Allowance(people: people)
      requires checked
```

검사: 통과합니다(종료 코드 0).

첫째, 함수가 다른 함수를 부릅니다. 부를 때는 `Allowance(people: people)`처럼 인자마다 입력의 이름을 붙입니다. 같은 폴더에서 같은 어휘를 쓰는 함수와 결정표를 부를 수 있습니다. 자기 자신은 부르지 못합니다. 자기 `always`에서도 같고, 서로 돌아가며 부르는 고리도 만들지 못합니다. `Left`는 입력이 둘이지만 두 갈래가 모두 `asked`를 비교의 왼쪽에 두므로 살펴볼 식은 하나입니다.

둘째, 거절합니다. 머리줄에 `refuses <사유>`를 적고 갈래의 값 자리에 `refused <사유>`를 적습니다. 사유는 이 파일에서 짓는 이름입니다. 거절은 이런 입력이 올 수 있고, 오면 값을 주지 않는다는 답입니다. 기능의 표가 내보내는 사건 `Refused`와는 다릅니다. 함수는 사건을 내보내지 않습니다. 명제 I1은 값을 내는 입력에서만 봅니다. 그래서 거절하는 입력에서만 조건이 참인 명제(`whenever …`)는 한 번도 견주지 않은 것이고, `check`와 `test`가 알리며 증거를 남기지 않습니다(7장 2절).

셋째, 값 끝에 `since guard`가 있습니다. 결과의 타입 `Count`는 0부터 9까지인데 뺄셈의 값은 음수일 수 있습니다. `Allowance`의 2, 3, 5는 타입만 보아도 `Count`에 담기므로 근거를 적지 않았습니다. 2절의 출력이 "타입으로 확인"이라고 한 것이 그것입니다. 타입만으로 알 수 없는 값에는 근거를 적습니다. `guard`는 그 갈래의 `when` 조건을 가리키는 정해진 낱말입니다. `since guard`는 그 조건이 성립하는 입력에서는 값이 담긴다는 뜻입니다. 빼면 실패합니다.

```
  when asked at most Allowance(people: people): Allowance(people: people) - asked
```

검사: 실패합니다(종료 코드 1). `함수 Left 의 갈래 1 의 값: 결과가 Count 의 한계 0~9 를 넘을 수 있는데 since 근거가 없습니다(입력의 선언된 전체에서 식의 범위 -9~9)`

근거는 적기만 하면 되는 말이 아닙니다. 검사기는 그 갈래의 조건이 성립하는 입력마다 값이 정말 담기는지 봅니다. 이때는 범위가 연 값이 아니라 선언된 전체에서 봅니다. 0이 될 수 있는 수로 나누는 값도 근거가 없으면 실패합니다(6장 4절). 나누는 수가 0이 아니라는 것을 갈래의 조건이 말하면 여기에도 `since guard`를 적습니다.

몫을 넘는 신청을 거절하는 대신, 그런 입력으로는 부르지 말라고 할 수도 있습니다. 절 `requires`에 조건을 적습니다.

```
function Left(people: People, asked: Count) : Count       uses Pantry  grammar: 2
unapproved

requires
  asked at most Allowance(people: people)

gives
  when asked at most Allowance(people: people): Allowance(people: people) - asked since guard

always
  I1  (result + asked) equals Allowance(people: people)
      requires checked
```

검사: 통과합니다(종료 코드 0). `열거한 입력 90가지 가운데 requires 가 성립하는 47가지가 저마다 갈래 하나에 맞습니다 (갈래 1개)`

`requires`에 적은 조건을 `when`에 한 번 더 적은 것은 `since guard` 때문입니다. `guard`는 `when` 조건만 가리키므로, `when` 없이 식 하나만 적은 값에는 적지 못합니다.

거절과 `requires`는 이렇게 가려 씁니다. 거절은 그런 입력이 올 수 있고 오면 값을 주지 않는다는 규칙입니다. `check`가 그 입력도 넣어 보고, `test`는 구현이 정말 거절하는지까지 봅니다(8절). `requires`는 그런 입력으로는 부르지 않는다는 약속입니다. 지키는 책임은 부르는 쪽에 있고, 검사기는 그런 입력을 넣어 보지 않습니다. 몫을 넘는 신청은 실제로 들어오므로 이 장에서는 거절하는 `Left`를 씁니다. 어느 쪽이든 기능에서 부를 때는 `when`으로 먼저 막아야 합니다(7절).

## 6. 결정표 파일

둘째 규칙인 자리를 적습니다. 어휘에 타입 셋을 더합니다.

```
-- 물건의 종류. 마른 것과 차게 두어야 하는 것.
type Kind is one of Dry, Cold

-- 먹을 수 있는 날이 며칠 남았는가. 0이면 날이 다 되었다.
type Days is integer, between 0 and 365 inclusive

-- 물건을 놓는 자리. 앞자리, 뒷자리, 냉장고.
type Spot is one of Front, Back, Fridge
```

검사: 통과합니다(종료 코드 0).

이 규칙은 종류와 남은 날, 둘을 살핍니다. 함수로 적으면 갈래마다 조건을 `and`로 이어야 해서, 빠뜨린 짝이 있는지 눈으로 알기 어렵습니다. 검사기는 이렇게 적은 함수를 읽지 않습니다.

```
function Place(kind: Kind, days: Days) : Spot, refuses Expired       uses Pantry  grammar: 2
unapproved

requires
  none

gives
  when days equals 0: refused Expired
  when (days at least 1) and (kind equals Cold): Fridge
  when (days between 1 and 7 inclusive) and (kind equals Dry): Front
  when (days more than 7) and (kind equals Dry): Back

always
  none
```

검사: 읽지 못합니다(종료 코드 2). `함수 Place 의 when 갈래가 살피는 식은 days, kind(2개)이고 갈래는 4개입니다. 살펴볼 식이 둘 이상이거나 갈래가 다섯을 넘는 규칙은 함수의 when 갈래가 아니라 결정표로 씁니다`

결정표는 살펴볼 식마다 열을 하나씩 두고, 칸에 그 식과 견줄 것을 적습니다. 행 하나가 함수의 갈래 하나와 같습니다. 범위에 `values Days: 0, 1, 7, 8, 365`를 더하고, 같은 규칙을 결정표 파일 `place.goethe`에 적습니다.

```
decision Place(kind: Kind, days: Days) : Spot, refuses Expired       uses Pantry  grammar: 2
unapproved

table
  | # | kind | days                      | result          |
  | 1 | any  | 0                         | refused Expired |
  | 2 | Cold | at least 1                | Fridge          |
  | 3 | Dry  | between 1 and 7 inclusive | Front           |
  | 4 | Dry  | more than 7               | Back            |

always
  I1  result equals Fridge exactly when kind equals Cold
      requires checked
```

검사: 통과합니다(종료 코드 0).

머리줄은 첫 낱말이 `decision`인 것만 다릅니다. 절은 `table`과 `always` 둘이고, 입력의 조건을 적는 `requires`는 없습니다. 받지 않을 입력은 행에서 거절합니다.

표의 머리 행은 `#`, 살펴볼 식마다 한 칸, `result`입니다. `kind` 아래의 `Cold`는 `kind equals Cold`이고, `days` 아래의 `at least 1`은 `days at least 1`입니다. 한 행의 칸이 모두 성립할 때 그 행이 맞습니다. 행 2는 "차게 둘 것이고 하루 이상 남았으면 냉장고"라고 읽습니다. 보지 않는 칸에는 `any`를 적습니다. 행 1은 종류를 보지 않습니다. `result` 칸에는 값이나 `refused <사유>`를 적습니다.

함수의 갈래와 같은 규칙이 행에도 걸립니다. 적은 차례에는 뜻이 없고, 입력마다 맞는 행이 정확히 하나여야 합니다. 행 4의 경계를 하루 잘못 적으면 8일 남은 마른 물건의 자리가 없습니다.

```
  | 4 | Dry  | more than 8               | Back            |
```

검사: 실패합니다(종료 코드 1). `빈틈: 결정표 Place 의 입력 (kind Dry, days 8) 에 맞는 행이 없습니다. 열거한 입력 가운데 맞는 행이 없는 입력은 1가지입니다. 그 밖의 경우를 뜻하는 행은 없습니다`

이 빈틈이 드러난 것은 범위가 8을 열었기 때문입니다. 범위에 연 값은 행이 갈리는 0과 1, 7과 8, 그리고 타입의 끝인 365입니다.

칸은 비워 두지 못합니다.

```
  | 1 |      | 0                         | refused Expired |
```

검사: 읽지 못합니다(종료 코드 2). `행 1 의 칸이 비었습니다. 보지 않는 열은 any 로 적습니다`

칸 하나에는 견줄 것 하나만 적습니다. `at least 1 and at most 7`처럼 잇지 못하고, `between 1 and 7 inclusive`로 적습니다. 머리에는 `kind equals Cold` 같은 조건을 둘 수도 있고, 그 열의 칸에는 `yes`, `no`, `any`만 적습니다. 몫처럼 식 하나만 살피고 행이 다섯 이하인 규칙을 결정표로 적어도 읽지 못합니다. 그런 규칙은 함수로 적습니다.

## 7. 기능에서 부르기

이제 신청을 받을 때 몫을 보게 합니다. 꾸러미에 식구 수와, 신청을 받은 뒤 남은 몫을 적을 필드를 더합니다.

```
entity Basket
  people : People
  left   : Count (changes)
  lines  : list of Line
  state  : one of Draft, Ready, Collected, Cancelled
```

검사: 통과합니다(종료 코드 0).

`left`는 표의 행이 바꾸므로 `(changes)`를 붙입니다. 범위의 꾸러미에도 두 값을 적습니다. `b3`은 혼자 사는 집이 셋을 신청한 꾸러미로 바꾸었습니다.

```
  basket b1: people 4, left 0, rice x 2, beans x 1
  basket b2: people 1, left 0, rice x 1
  basket b3: people 1, left 0, rice x 2, beans x 1
```

검사: 통과합니다(종료 코드 0).

12장의 표에서 `Draft`가 `Submit`을 받는 두 행을 세 행으로 고칩니다. 물건을 떼어 둘 수 있고 몫 안이면 받습니다. 떼어 둘 수 없거나 몫을 넘으면 거절합니다. 신청한 수는 꾸러미의 줄마다 적힌 수를 모두 더한 것이라 `(sum of line.quantity for line in basket.lines)`로 적습니다(6장 11절). 받을 때는 `does` 칸에서 `left`를 바꿉니다. 지금까지 `nothing`만 적은 칸입니다. `basket.left becomes <식>`은 그 필드를 식의 값으로 바꾼다는 뜻입니다. 이 기능이 바꾸는 필드가 하나 늘었으므로 `observes`의 `state` 줄에 `Basket.left`를 더합니다(5장 4절). 그 뒤 행의 번호는 하나씩 밀립니다.

```
  | 1  | Draft     | Submit                        | (fits(basket: basket) equals yes) and ((sum of line.quantity for line in basket.lines) at most Allowance(people: basket.people)) | Ready     | basket.left becomes Left(people: basket.people, asked: (sum of line.quantity for line in basket.lines)) since guard | for every line in basket.lines: ItemHeld(line: line), PickupNotice() |
  | 2  | Draft     | Submit                        | fits(basket: basket) equals no            | Draft     | nothing | Refused()                                                                                                    |
  | 3  | Draft     | Submit                        | (fits(basket: basket) equals yes) and ((sum of line.quantity for line in basket.lines) more than Allowance(people: basket.people)) | Draft     | nothing | Refused() |
```

검사: 통과합니다(종료 코드 0).

기능에서도 인자마다 입력의 이름을 붙여 부릅니다. `Allowance(people: basket.people)`은 이 꾸러미의 식구 수를 넘겨 몫을 얻습니다.

`Left`는 거절할 수 있는 함수라서, 부르는 쪽이 `refused TooMany` 갈래에 닿지 않는다는 근거를 부름 바로 뒤에 적습니다. 여기의 `since guard`는 이 행의 `when`이 그 근거라는 뜻입니다. `requires`가 있는 함수를 부를 때도 그 조건을 지킨다는 근거를 이렇게 적습니다. 결과가 수가 아니라 열거 값이나 예·아니오여도 같습니다. 그 결과로 필드를 바꿀 때도, 내보내는 사건에 실을 때도, 다른 함수의 입력에 줄 때도 부름 바로 뒤에 적습니다. 늘 답하는 함수를 부를 때도 넘기는 수가 입력의 타입에 담긴다고 타입만으로 알 수 없으면 근거를 적습니다. 자리는 부름 바로 뒤나 넘기는 식의 끝입니다. 부름이 아닌 열거 값이나 `yes`, `no`에는 `since`를 적지 않습니다.

남은 몫이 맞는지를 불변식으로 적습니다.

```
  I6  for every basket in baskets in Ready, Collected:
      (basket.left + (sum of line.quantity for line in basket.lines)) equals Allowance(people: basket.people)
      requires checked
```

검사: 통과합니다(종료 코드 0).

```
$ python3 $GOETHE check share_basket.goethe
  도달 가능한 상태 2464개, 전이 18816개를 모두 확인했습니다
  #1  Submit(b1)
       ⇒ b1: Draft → Ready, left 0 → 2, rice.set_aside 0 → 2, beans.set_aside 0 → 1, emits ItemHeld(b1, beans, 1), ItemHeld(b1, rice, 2), PickupNotice(b1)  (lifecycle #1)
  #3  Submit(b3)
       ⇒ b3: Draft → Draft, emits Refused(b3)  (lifecycle #3)
결과: 통과. 'checked up to pantry_small' 증거를 장부에 기록했습니다.
```

식구가 넷인 `b1`은 몫 다섯에서 셋을 신청해 둘이 남았고, 혼자인 `b3`은 셋을 신청해 거절되었습니다.

행 1에서 `since guard`를 빼면 읽지 못합니다.

```
  | 1  | Draft     | Submit                        | (fits(basket: basket) equals yes) and ((sum of line.quantity for line in basket.lines) at most Allowance(people: basket.people)) | Ready     | basket.left becomes Left(people: basket.people, asked: (sum of line.quantity for line in basket.lines)) | for every line in basket.lines: ItemHeld(line: line), PickupNotice() |
```

검사: 읽지 못합니다(종료 코드 2). `lifecycle #1: 거절할 수 있는 함수 Left 을(를) 부릅니다. 부르는 쪽은 since 로 거절 갈래에 닿지 않음을 보여야 합니다`

근거를 적어도 `when`이 거절 갈래를 막지 못하면 실패합니다. 행 1이 몫을 보지 않게 하고 행 3을 지워 봅니다.

```
  | 1  | Draft     | Submit                        | fits(basket: basket) equals yes           | Ready     | basket.left becomes Left(people: basket.people, asked: (sum of line.quantity for line in basket.lines)) since guard | for every line in basket.lines: ItemHeld(line: line), PickupNotice() |
  | 2  | Draft     | Submit                        | fits(basket: basket) equals no            | Draft     | nothing | Refused()                                                                                                    |
```

검사: 실패합니다(종료 코드 1). `[lifecycle #1] 값이 정해지지 않음: 함수 Left 이(가) 입력 (people 1, asked 3) 을(를) 거절합니다(refused TooMany)` `시나리오: Submit(b3)`

이 실패가 드러난 것은 범위에 몫을 넘는 꾸러미 `b3`이 있기 때문입니다. 함수의 `since guard`는 선언된 전체에서 보지만(5절), 기능의 표에 적은 것은 탐색이 닿은 상태에서만 봅니다. `b3`의 식구를 넷으로 적으면 이 틀린 표도 통과합니다.

```
  basket b3: people 4, left 0, rice x 2, beans x 1
```

검사: 통과합니다(종료 코드 0).

그래서 이 장의 범위에는 몫 안의 꾸러미(`b1`, `b2`)와 몫을 넘는 꾸러미(`b3`)를 모두 두었습니다.

기능의 `check`가 통과해도 부른 함수가 모두 맞는 것은 아닙니다. 부른 함수의 명제도, 이 기능이 넘기지 않은 입력에 있는 빈틈과 겹침도 보지 않기 때문입니다. 함수와 결정표 파일은 저마다 `check`를 돌립니다.

`Place`는 이 안내서의 기능이 부르지 않습니다. 창고에 물건을 들이는 기능 `Restock`(7장 4절)을 적는다면 그 표가 부를 규칙입니다. 어휘의 정의와 효과에서는 함수도 결정표도 부르지 못합니다.

## 8. 예시와 구현과 승인

11장부터 13장까지의 명령은 함수와 결정표에도 씁니다. `monitor`만 받지 않습니다. 대조할 사건이 없기 때문입니다.

`questions`는 사건열 대신 입력으로 묻습니다.

```
$ python3 $GOETHE questions allowance.goethe
함수 Allowance: 진술을 한 군데씩 바꾼 변이 3개를 만들었습니다.
검토되지 않은 문장이 기각한 변이 1개  (사람에게 묻지 않습니다)
사람이 답해야 하는 질문 2개
  질문 1 / 2     대상: 갈래 2 의 조건 'people between 2 and 3 inclusive'
    입력     : (people 2)
    현재 진술: 3  (갈래 2)
    변이     : 2  (갈래 1)      (inclusive → 아래 끝을 뺌 (이웃한 갈래도 함께 옮김))
    어느 쪽이 의도입니까?   [현재 진술]   [변이]   [둘 다 아님]
  질문 2 / 2     대상: 갈래 3 의 조건 'people at least 4'
    입력     : (people 4)
    현재 진술: 5  (갈래 3)
    변이     : 3  (갈래 2)      (at least → more than (이웃한 갈래도 함께 옮김))
    어느 쪽이 의도입니까?   [현재 진술]   [변이]   [둘 다 아님]
```

두 질문 모두 갈래가 갈리는 자리를 묻습니다. 창고를 운영하는 사람이 둘 다 `[현재 진술]`이라고 답했다고 하고, 그 답을 파일 끝의 `examples` 절에 남깁니다. `trace:` 대신 `call:`에 부르는 꼴을 적습니다.

```
examples
  E1  call: Allowance(people: 2)
      expect: result equals 3
  E2  call: Allowance(people: 4)
      expect: result equals 5
```

검사: 통과합니다(종료 코드 0). `통과  E1  Allowance(people: 2)  ⇒  result equals 3`

예시에는 범위가 열지 않은 입력도 적을 수 있습니다. `check`는 그 입력에서 진술이 내는 값을 답과 견주고, 명제가 성립하는지도 봅니다. 성립하지 않는 명제가 있으면 `I1: 열거한 입력에서는 성립하지만, 범위가 열지 않은 예시 E1 의 입력에서는 성립하지 않습니다`처럼 `주의`로 알립니다. 종료 코드와 `checked`는 그대로입니다. `checked up to <범위>`는 범위가 연 입력을 두고 하는 말이기 때문입니다. 알림을 보면 명제와 갈래 가운데 어느 쪽이 틀렸는지 확인합니다. 거절하는 입력에서는 명제를 보지 않습니다.

단위를 바꿔 붙인 식(`as`, 6장 14절)이 있으면 `questions`가 변이보다 먼저 그 자리를 모두 늘어놓고, 자리마다 변이를 만듭니다. `requires`의 `as`를 바꾼 변이는 어떤 입력을 받을지를 묻습니다. 받지 않는다는 답은 예시로 남길 수 없습니다. 지금 진술이 받지 않는 입력을 묻는 질문과 변이가 받지 않는 입력을 묻는 질문에 모두 그렇게 적혀 나옵니다. 뒤의 질문에서 변이를 고르면 예시를 남기지 않고 `requires`를 고칩니다. 지금 진술을 고르면 그 결과를 예시로 남깁니다.

구현은 Python 파일에 진술과 이름이 같은 함수로 둡니다. 인자의 이름은 입력의 이름입니다. 수는 정수로, `one of` 타입과 예·아니오의 값은 그 이름의 문자열(`"Cold"`, `"yes"`)로 주고받습니다. 거절할 때는 사유와 이름이 같은 예외를 냅니다. `examples/ch15/rules.py`에 세 규칙의 구현이 있습니다. 그 가운데 `Place`입니다.

```
def Place(kind, days):
    if days == 0:
        raise Expired
    if kind == "Cold":
        return "Fridge"
    return "Front" if days <= 7 else "Back"
```

`test`는 범위가 연 입력을 구현에 모두 넣어 진술의 값과 견줍니다. `requires`가 있으면 그것이 성립하는 입력만 넣고, `examples`에 적은 입력은 범위가 열지 않았어도 넣습니다. 그 입력에서 성립하지 않는 명제는 범위에서 성립했더라도 알리고 `tested`를 남기지 않습니다. 이레 남은 물건을 뒷자리로 보내는 틀린 구현(`rules_buggy.py`)도 돌려 봅니다.

```
$ python3 $GOETHE test place.goethe --impl rules.py
구현 rules.py 을(를) 결정표 Place 와(과) 대조
결과: 통과. 'tested 10 cases, rules.py@cfe46d50b575' 증거를 장부에 기록했습니다.
$ python3 $GOETHE test place.goethe --impl rules_buggy.py
불일치 발견  (범위의 차례로 처음 어긋난 입력)
  입력              : (kind Dry, days 7)
  진술이 요구하는 것: Front
  구현이 한 것      : Back
결과: 실패. 증거를 기록하지 않았습니다.
```

`audit`은 거절하는 입력이 얼마나 되는지와 부르는 함수의 상태까지 늘어놓습니다.

```
$ python3 $GOETHE audit left.goethe
  I1        checked             충족  [checked up to pantry_small]
  거절      TooMany: 열거한 입력 90가지 가운데 43가지가 갈래 2 에 맞음
  since     갈래 1: 근거(guard)가 성립하는 선언된 전체의 입력에서
  부른 단위  함수 Allowance (allowance.goethe): check 통과(열거한 입력 9가지), unapproved
결과: 실패. 승인되지 않은 진술입니다.
```

장부는 폴더에 하나이고, 기능과 함수와 결정표의 이름마다 따로 적습니다(12장 3절). 승인은 파일마다 따로 받습니다. 승인 줄과 승인 기록은 13장 1절과 같고, 승인의 해시와 장부의 진술 해시에는 부르는 함수와 결정표의 글도 들어갑니다. 그래서 `Allowance`를 고치면 그것을 부르는 `Left`와 기능의 증거가 무효가 되고, 둘 다 다시 승인받아야 합니다. `Allowance`의 승인 줄만 고친 것은 들어가지 않습니다.

`diff`가 무엇을 약화라고 하는지는 13장 8절의 표에 있습니다. 고치기 전의 진술과 견줄 때는 그 사본을 다른 폴더에 둡니다. 그 폴더에는 어휘와 범위, 그리고 그 진술이 부르는 함수와 결정표의 파일도 함께 넣습니다. 기능과 달리 같은 폴더에 이름이 같은 함수가 둘 있으면 어느 것을 부르는지 정할 수 없어서, 그 함수도 그것을 부르는 파일도 검사기가 읽지 못합니다.

## 9. 정확한 규칙

| 자리 | 꼴 | 규칙 |
| --- | --- | --- |
| 머리줄 | `function <이름>(<입력>: <타입>, …) : <결과 타입>   uses <어휘>  grammar: 2` | 결정표는 첫 낱말이 `decision`입니다. 입력은 하나 이상입니다. 거절하면 결과 타입 뒤에 `, refuses <사유>`를 붙입니다 |
| 이름 | 함수나 결정표의 이름 | 어휘의 정의, 사건, 타입, 엔티티, `one of` 값(`Ready` 같은 상태도)이나 같은 폴더의 기능, 함수, 결정표와 같으면 안 됩니다 |
| 함수의 절 | `requires`, `gives`, `always` | 이 차례로 하나씩 적습니다. 비면 `none`입니다. `gives`는 비우지 못합니다 |
| 결정표의 절 | `table`, `always` | 위와 같습니다. `table`은 비우지 못합니다 |
| `gives` | 식 하나, 또는 모두 `when <조건>: <값>` | 갈래 하나는 한 줄입니다. 조건에는 `when` 칸처럼 `whenever`와 `exactly when`을 쓰지 못합니다. 값 자리에 `refused <사유>`를 적으면 거절입니다 |
| `table` | 머리 행 `#`, 살펴볼 식, `result`와 그 아래의 행 | 행마다 번호를 적고 칸을 비우지 않습니다. `result` 칸에는 값이나 `refused <사유>`를 적습니다. 칸이 모두 `any`인 열은 살펴볼 식으로 세지 않습니다 |
| 값의 근거 | 값 끝의 `since guard` | 타입만으로는 담긴다고 알 수 없는 값과, 0이 될 수 있는 수로 나누는 값에 적습니다. `when` 갈래와 결정표의 행에만 적습니다. 조건이 성립하는 입력을 선언된 전체에서 봅니다. 선언된 전체가 20만 가지를 넘으면 조건이 모두 입력을 값과 견준 것이고 값에 부름이 없을 때만 볼 수 있고, 아니면 실패합니다 |
| 값의 근거 | 값 끝의 `since <이름>.I<n>` | 그 값이 부르는 함수나 결정표의 명제를 근거로 듭니다. 그 명제만으로 담긴다고 보이지 않으면 범위가 연 값에서만 봅니다 |
| `always` | `I<n>  <조건>`과 이어 쓴 줄 `requires checked` | 입력과 `result`를 읽습니다. 값을 내는 입력에서만 봅니다. 열거한 입력에서 한 번도 견주지 않은 명제에는 `checked`가, 예시의 입력에서도 견주지 않은 명제에는 `tested`도 남지 않습니다. 예시의 입력에서 성립하지 않는 명제는 `check`와 `test`가 알리고, `tested`가 남지 않습니다 |
| `examples` | `E<n>  call: <이름>(<입력>: <값>, …)`과 `expect: <조건>` 또는 `expect: refused <사유>` | 두 파일 모두 맨 끝에 둡니다. 없으면 절째 빼거나 `none`만 적습니다. 사람이 답한 것만 적습니다 |

| 결정표의 칸 | 뜻 |
| --- | --- |
| `any` | 이 식을 보지 않습니다. 그래서 열거 값의 이름을 `any`로 지으면 읽지 못합니다(부록 나 6절) |
| 값 하나(`Cold`, `0`) | 그 값과 같습니다 |
| `at least`, `at most`, `more than`, `less than`, `equals`, `is not`과 견줄 값 | 머리의 식을 왼쪽에 둔 비교입니다(6장 3절) |
| `between <값> and <값> inclusive`, `is one of <값>, <값>` | 6장의 비교와 같습니다 |
| `yes`, `no` | 머리의 식이 조건이나 예·아니오일 때 적습니다. 머리가 조건이면 그 열에는 이 둘과 `any`만 적습니다. 머리가 예·아니오 입력이나 예·아니오를 내는 부름이면 `equals yes`, `equals no`로 적어도 됩니다 |

| 입력의 타입 | `values` 줄 |
| --- | --- |
| 수 타입 | 꼭 적습니다. `values <타입>: <값>, <값>`이나 `values <타입>: all`입니다 |
| 이름 붙은 `one of` 타입 | 적지 않으면 모든 값을 엽니다. 적으면 적은 값만 엽니다 |
| 예·아니오 | 적지 않습니다. 늘 둘 다 엽니다 |

아래 표의 단위는 함수나 결정표 하나이고, 늘 답하는 단위는 `requires`도 거절도 없는 것입니다.

| 부르는 자리 | 늘 답하는 단위 | `requires`가 있거나 거절하는 단위 |
| --- | --- | --- |
| 기능 표의 `when` 칸, `always`, `within`, `expect` | 부릅니다 | 부르지 못합니다 |
| 기능 표의 `does`, `emits` 칸 | 부릅니다 | `when`이 `any`가 아닌 행에서, 부름 바로 뒤에 `since guard`를 적고 부릅니다 |
| 함수의 `requires`, 갈래의 조건, `always`, `expect`와 결정표의 머리, 칸 | 부릅니다 | 부르지 못합니다 |
| 함수의 갈래의 값, 결정표의 `result` 칸 | 부릅니다 | 부름이 값의 전부인 `when` 갈래나 `result` 칸에서, 뒤에 `since guard`를 적고 부릅니다 |
| 어휘의 정의와 효과 | 부르지 못합니다 | 부르지 못합니다 |

어느 단위도 자기 자신은 부르지 못합니다. 자기 `always`에서도, 다른 단위를 돌아서도 같습니다. 어느 단위를 부르든, 넘기는 값이 입력의 타입에 담긴다고 타입만으로 알 수 없으면 `since` 근거가 있어야 합니다. 다만 함수의 `requires`와 갈래의 조건, 결정표의 머리와 칸, 두 파일의 `always`와 `expect`에는 `since`를 적지 못합니다. 거기서는 한계를 넘지 않는 식을 넘깁니다(`Half(n: smaller of (n + 1) and 9)`).

결과가 예·아니오인 단위의 부름은 자리에 따라 두 가지로 적습니다. 어휘의 정의의 부름도 같습니다.

| 부름을 적는 자리 | 적는 법 |
| --- | --- |
| 조건의 자리: `when` 칸, 갈래의 조건, 결정표의 머리, `always`, `within`, `expect`, `requires`, 결과가 예·아니오인 함수의 값과 결정표의 `result` 칸 | `equals yes`나 `equals no`로 견줍니다(6장 12절). 결정표의 머리에는 부름만 두고 칸에서 `yes`와 `no`로 갈라도 됩니다 |
| 예·아니오 값을 담는 자리: 필드의 새 값, 내보내는 사건의 값, 다른 함수나 결정표의 입력 | 견주지 않고 부름을 그대로 적습니다. 부름이 값의 전부여야 합니다 |

예·아니오 값을 담는 자리에 담는 것은 `yes`, `no`, 예·아니오 필드와 받은 예·아니오 값, 그리고 정의나 함수나 결정표의 부름입니다. `parcel.weight at most 1` 같은 조건은 담지 못합니다(종료 코드 2). 그때는 성립하는 경우와 아닌 경우를 두 행으로 나누어 `yes`와 `no`를 적습니다. 함수에서는 두 갈래, `always`에서는 두 문장으로 나눕니다.

## 10. 이 장의 요약

- 상태도 사건도 없이 입력에서 값 하나를 정하는 규칙은 함수 파일이나 결정표 파일에 적습니다. 살펴볼 식이 하나이고 갈래가 다섯까지면 함수, 아니면 결정표입니다.
- 입력마다 맞는 갈래나 행이 정확히 하나여야 합니다. 적은 차례에는 뜻이 없고 "그 밖의 경우"는 없습니다.
- 검사기는 범위의 `values` 줄이 연 값만 넣어 봅니다. 값 몇 개만 열 때는 갈래가 갈리는 곳의 양쪽 값을 엽니다.
- 결과의 타입에 담기는지 타입만으로 알 수 없는 값에는 `since guard`를 적습니다. 답할 값이 없는 입력은 `refused <사유>`로 거절합니다.
- 기능은 인자마다 입력의 이름을 붙여 부르고, 거절하거나 `requires`가 있는 함수를 부를 때는 `since guard`를 적습니다. 그 근거는 탐색이 닿은 상태에서만 보므로, 막아야 할 경우도 범위에 둡니다. 함수와 결정표는 파일마다 따로 `check`합니다.
- 이 장의 파일은 `examples/ch15/`에 있습니다.

## 11. 해 볼 것

- 해 볼 것 15-1. 식구가 열 이상인 집에는 6개를 주려고 `Allowance`에 갈래 `when people more than 9: 6`을 더했습니다. 검사기가 무엇이라고 할까요? 뜻대로 되게 하려면 무엇을 더 고쳐야 할까요? 답은 부록 마에 있습니다.
- 해 볼 것 15-2. 선반에 남은 물건을 여러 집에 똑같이 나눌 때 한 집이 받는 수를 정하는 함수 `Share`를 적어 보십시오. 입력은 남은 수 `on_hand`와 기다리는 집의 수 `waiting`이고 둘 다 `Count`입니다. 나누어떨어지지 않으면 나머지는 선반에 두고(6장 4절), 기다리는 집이 없으면 거절합니다. 답은 부록 마에 있습니다.

## 12. 다 배운 뒤에 읽을 것

이 안내서의 진술을 다 따라왔다면, 저장소의 주문 접수 예시를 읽어 보십시오. `goethe-lang/prototype/commerce.goethe`(어휘), `small.world`(범위), `place_order.goethe`(기능), `order_service.py`(구현)입니다. 나눔 창고와 뼈대가 같고, 결제사라는 바깥과 주고받는 사건, 결제된 주문의 취소를 환불 기능에 넘기는 칸(`handled by RefundOrder`), 다른 기능의 문장에 기대는 불변식(`given Inventory.I2`)이 더 있습니다. 도서 대출(`lend_book.goethe`)과 환불(`refund_order.goethe`)도 같은 폴더에 있습니다. 함수와 결정표는 `goethe-lang/docs/proposals/goethe-2-examples/`에 더 있습니다. 학점 등급(`school/`)은 함수, 영화 관람료(`cinema/`)는 결정표이고, 택배(`parcel/`)는 결정표와 그것을 부르는 기능입니다. 다른 사람이 쓴 진술을 검토하는 순서는 `goethe-lang/docs/guide-human.md`가 다룹니다.
