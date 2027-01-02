# 4장. 기능 파일의 구조

기능 파일은 기능 하나가 어떻게 움직여야 하는지 적습니다. 1장에서 한 번 채워 보았으니, 이 장에서는 그 뼈대를 차근차근 봅니다. 기능 파일은 머리 두 줄, 절 여덟, 그리고 절 안의 문장으로 이루어집니다. 절마다의 내용은 5장부터 한 장씩 다룹니다.

## 1. 머리 두 줄

기능 파일의 첫 줄은 기능의 이름과 그 기능이 쓰는 어휘입니다.

```
feature ShareBasket                              uses Pantry  grammar: 2
```

검사: 통과합니다(종료 코드 0).

끝의 `grammar: 2`는 꼴의 표지입니다(1장). 검사기는 이 줄의 `uses Pantry`를 보고 같은 폴더에서 첫 줄이 `vocabulary Pantry`인 파일을 찾습니다. 그래서 이 줄은 파일의 맨 첫 줄이어야 합니다. 앞에 빈 줄이나 주석이 있어도, `uses`가 빠져도 읽지 못합니다.

```
feature ShareBasket
```

검사: 읽지 못합니다(종료 코드 2). `기능 파일의 첫 줄을 해석하지 못했습니다. 'feature <이름> uses <어휘>' 꼴이어야 합니다: 'feature ShareBasket'`

둘째 줄은 승인의 표시입니다. 새로 쓴 진술과 고친 진술은 `unapproved`입니다. 사람이 판별 질문에 답해 승인하면 `approved: <누가>, <무엇>` 꼴이 됩니다. 주문 접수 예시(`goethe-lang/prototype/place_order.goethe`)의 둘째 줄은 `approved: human, 3 questions`입니다. 사람이 질문 셋에 답해 승인했다는 뜻입니다.

이 줄은 사람의 영역입니다. AI는 이 줄을 승인으로 바꾸지 않고, 진술을 고치면 `unapproved`로 되돌립니다(`goethe-lang/docs/guide-ai.md` 2절). 승인은 고치기 전의 진술에 대한 것이기 때문입니다. 이 줄이 없거나 두 꼴 가운데 하나가 아니면 검사기가 읽지 못합니다. 승인이 정말 있었는지 확인하는 것은 감사(`audit`)입니다(12장, 13장).

## 2. 절

머리 두 줄 다음은 절입니다. 절의 머리는 절 이름 한 낱말이고 줄의 맨 앞에서 시작합니다. 절의 내용은 그 아래에 들여 씁니다. 절은 여덟이고, 설계는 이 차례로 쓰기를 요구합니다(설계 문서 4절).

| 차례 | 절 | 담는 것 | 다루는 장 |
| --- | --- | --- | --- |
| 1 | `assumes` | 환경에 대한 가정과 깨졌을 때의 동작 | 9장 |
| 2 | `observes` | 받는 사건, 내보내는 사건, 이 기능이 바꾸는 필드, 타이머 | 5장, 8장 |
| 3 | `lifecycle` | 상태와 사건의 모든 조합에 대한 결과 | 5장 |
| 4 | `always` | 어느 시점에도 성립하는 조건(불변식) | 7장 |
| 5 | `within` | 기한이 있는 진행 조건 | 8장 |
| 6 | `delegated` | 구현에 맡기는 자유와 그 한계 | 10장 |
| 7 | `outside` | 진술하지 않는 요구와 그것을 다루는 곳 | 10장 |
| 8 | `examples` | 사람이 판별 질문에 답한 기록 | 11장 |

가정이 맨 앞에 오는 것은 설계의 목표 가운데 하나입니다. 환경에 대한 가정은 기능의 첫머리에 둡니다(설계 문서 2절의 "가정의 전면화").

1부터 7까지의 절은 모두 있어야 합니다. 적을 것이 없으면 내용으로 `none` 한 줄을 적습니다. `observes`에는 `state : none`을 적습니다. 머리말 5절의 기본값 없음 규칙입니다. 빠진 절은 1장 4절에서 본 대로 오류입니다. 상태 필드가 없는 기능은 `lifecycle` 대신 `reactions` 표를 적고(`goethe-lang/docs/guide-ai.md` 4절), 둘 가운데 하나만 있으면 됩니다. `examples`만은 절째 빼도 됩니다(`goethe-lang/docs/guide-ai.md` 4절). 설계 문서 4절은 절의 생략을 허용하지 않는다고 적고, 설계 문서와 결정 기록은 `examples`만 뺄 수 있는 까닭을 적지 않았습니다.

생애 주기 표는 기능의 몸통이라 `none`으로 비울 수 없습니다.

```
lifecycle
  none
```

검사: 읽지 못합니다(종료 코드 2). `lifecycle 안의 알 수 없는 줄: none`

절 이름은 위의 여덟 낱말과, `lifecycle`을 대신하는 `reactions`뿐입니다. 예전에 있던 `policy` 절은 더 쓰지 않습니다(10장 5절). 비슷한 낱말을 쓰면 읽지 못합니다.

```
policies
  none
```

검사: 읽지 못합니다(종료 코드 2). `알 수 없는 절: policies`

절 머리보다 먼저 들여 쓴 줄은 어느 절에도 속하지 않아 오류입니다.

```
unapproved
  the basket feature of the pantry
```

검사: 읽지 못합니다(종료 코드 2). `절 밖에 있는 줄: the basket feature of the pantry`

설계는 절의 차례를 정해 두었지만, 지금의 검사기는 차례를 보지 않습니다. 차례를 바꿔 써도 통과하므로 직접 지켜 주십시오(부록 라).

## 3. 문장과 번호

`assumes`, `always`, `within`, `delegated`, `outside`, `examples`의 내용은 번호 붙은 문장입니다. 문장은 대문자 하나와 숫자로 된 번호로 시작하고, 번호 뒤에 빈칸을 두고 글을 적습니다. 모든 문장에 번호를 붙이는 것은 다른 곳에서 그 문장을 가리키기 위해서입니다(설계 문서 6절의 규칙 8). 생애 주기 표의 `impossible since I5`(5장 7절)나 어휘의 `since ShareBasket.I1`(2장 4절, 7장 5절)이 문장을 번호로 가리킵니다.

나눔 창고의 기능에 첫 문장을 적어 봅니다. 꾸러미가 준비되었다는 것을 이웃에게 어떻게 알릴지는 이 기능이 정하지 않습니다. 그것을 `outside`에 적습니다. 문장의 뜻은 10장에서 다루고, 여기서는 문장의 꼴만 봅니다.

```
outside
  O1  how people hear of PickupNotice (text message, phone call, a note at the desk):
      the notification service of the pantry
```

검사: 통과합니다(종료 코드 0).

문장이 길면 다음 줄로 이어 씁니다. 번호가 없는 다음 줄은 앞 문장의 글에 이어 붙습니다. 그래서 위의 O1은 한 문장입니다.

설명만 적는 문장(`opaque` 가정, `delegated`, `outside`)에서는 이어 쓴 줄이 문장 번호처럼 시작하면 읽지 못합니다(종료 코드 2). 다음 문장의 번호를 잘못 적은 줄이 앞 문장의 설명에 말없이 붙지 않게 하려는 것입니다. 글자 하나와 숫자 뒤에 콜론이나 마침표를 두고 띄어 쓴 줄(`O2: …`, `o2. …`), 번호만 적은 줄(`O2`, `O2:`), 소문자 번호 뒤에 빈칸이 둘 이상인 줄(`o2  …`)이 그렇습니다. `v2.0`처럼 콜론이나 마침표에 글이 바로 붙은 것은 번호로 보지 않습니다. 다음 문장이면 `O2  <글>`로 고치고, 설명이면 그 낱말이 줄의 처음에 오지 않게 줄을 바꿉니다.

번호 없이 시작한 문장은 오류입니다. 번호는 대문자여야 합니다.

```
outside
  o1  how people hear of PickupNotice (text message, phone call, a note at the desk):
      the notification service of the pantry
```

검사: 읽지 못합니다(종료 코드 2). `문장 번호 없이 시작한 줄: o1  how people hear of PickupNotice (text message, phone call, a note at the desk):`

같은 번호를 두 문장에 쓰면 검사기가 읽지 못합니다.

```
outside
  O1  how people hear of PickupNotice (text message, phone call, a note at the desk):
      the notification service of the pantry
  O1  storage layout of baskets: free
```

검사: 읽지 못합니다(종료 코드 2). `문장 번호 O1 이(가) 여러 문장에 쓰였습니다. 문장 번호는 기능 안에서 한 번만 씁니다`

번호의 글자는 절을 따릅니다. 가정은 `A`, 타이머는 `T`, 불변식은 `I`, 기한은 `L`, 위임은 `D`, 관할 밖은 `O`, 예시는 `E`입니다(`goethe-lang/docs/guide-ai.md` 4절). 검사기는 문장 번호가 대문자 하나와 숫자이기만 하면 받고, 타이머의 번호는 낱말이면 무엇이든 받으므로(부록 라), 글자는 직접 맞춰 주십시오.

## 4. 부속 절

문장 아래에 이어 쓴 줄이 정해진 낱말로 시작하면, 그 줄은 문장의 글이 아니라 문장에 딸린 부속 절입니다. 부속 절은 다섯입니다.

| 부속 절 | 뜻 | 다루는 장 |
| --- | --- | --- |
| `if broken:` | 가정이 깨졌을 때의 동작 | 9장 |
| `requires` | 이 문장이 요구하는 증거 | 12장 |
| `given` | 이 문장이 기대는 다른 기능의 문장 | 7장 |
| `expect:` | 예시에서 사건열 뒤에 참이어야 하는 조건 | 11장 |
| `since` | 근거가 되는 문장. 기능 파일의 문장 아래에는 적지 않습니다. 적으면 읽지 못합니다 | 부록 라 |

타이머의 `if broken`은 부속 절이 아니라 타이머 줄 끝에 `; if broken:`으로 같은 줄에 적습니다(8장). 식에 근거(`since`)를 붙이는 자리는 7장 5절에 모아 두었습니다. 표의 행은 `impossible since`로도 끝납니다(5장 7절).

부속 절은 한 줄에 씁니다. `if`와 `broken` 사이는 빈칸 하나로 띄웁니다. 둘이거나 탭이면 읽지 못합니다(결정 496). 부속 절 뒤에 번호 없는 줄을 이어 쓰면, 그 줄은 부속 절이 아니라 문장의 글에 붙습니다. 같은 부속 절을 한 문장에 두 번 쓰거나 문장의 갈래가 읽지 않는 부속 절을 쓰면 읽지 못합니다(부록 라).

## 5. 주석

`--`부터 줄 끝까지는 주석입니다. 문장 안에 `--`를 쓰면 그 뒤가 잘려 나갑니다. `--` 바로 앞에 빈칸이 없으면 검사기가 `주의`를 냅니다. 낱말 가운데가 잘렸을 수 있기 때문입니다.

```
outside
  O1  how people hear of PickupNotice (text message, phone call, a note at the desk):
      the notification service of the pantry--see the desk
```

검사: 통과합니다(종료 코드 0). `-- 앞에 빈칸이 없어 낱말 중간부터 주석으로 잘렸습니다`

## 6. 이 장의 기능 파일

1장의 기능 파일에 O1을 넣은 것입니다.

```
feature ShareBasket                              uses Pantry  grammar: 2
unapproved

assumes
  none

observes
  received : Submit
  emitted  : PickupNotice
  state    : Basket.state

lifecycle Basket.state                    resting: Draft, Ready
  | # | in    | on     | when | next  | does    | emits          |
  | 1 | Draft | Submit | any  | Ready | nothing | PickupNotice() |
  | 2 | Ready | Submit | ignored |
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

## 7. 정확한 규칙

| 자리 | 꼴 | 규칙 |
| --- | --- | --- |
| 첫 줄 | `feature <이름> uses <어휘>` | 파일의 맨 첫 줄이고 한 번만 적습니다. `uses`가 없으면 읽지 못합니다 |
| 승인 | `unapproved` 또는 `approved: <누가>, <무엇>` | 둘 가운데 한 줄만 적습니다. 빠뜨리면 읽지 못합니다. 사람이 승인합니다. 진술을 고치면 `unapproved`로 되돌립니다 |
| 절의 머리 | 절 이름 한 낱말 | 줄의 맨 앞에서 시작합니다. 내용은 다음 줄부터 들여 씁니다 |
| 빈 절 | `none` | 1부터 7까지의 절은 모두 있어야 합니다. 머리만 두거나, 문장 곁에 `none`을 적거나, `none`을 거듭 적으면 읽지 못합니다. `lifecycle`에는 `none`을 적지 못합니다. `observes`에는 맨 `none` 대신 `state : none`을 적습니다. `examples`는 절째 빼도 됩니다 |
| 문장 | `<대문자><숫자>  <글>` | 번호 없이 시작한 줄은 오류입니다. 같은 번호가 둘이면 읽지 못합니다 |
| 이어 쓰기 | 번호 없는 다음 줄 | 앞 문장의 글에 붙습니다. 설명만 적는 문장에서 문장 번호처럼 시작하는 줄(`A3:`, `d2.`, `O2`)은 읽지 못합니다 |
| 부속 절 | `if broken:`, `requires`, `given`, `expect:`, `since`로 시작하는 줄 | 한 줄에 씁니다. 같은 부속 절이 둘이면 읽지 못합니다 |
| 주석 | `--`부터 줄 끝까지 | `--` 바로 앞이 빈칸이 아니면 `주의`입니다 |

## 8. 이 장의 요약

- 기능 파일은 `feature <이름> uses <어휘>`와 승인 줄로 시작합니다. 승인은 사람이 합니다.
- 절은 여덟이고 설계의 차례가 있습니다. 1부터 7까지는 모두 있어야 하고, 적을 것이 없으면 `none`입니다(`observes`는 `state : none`).
- 문장은 번호로 시작하고 다음 줄로 이어 쓸 수 있습니다. 문장 아래의 부속 절 다섯은 한 줄에 씁니다.
- 이 장의 파일은 `examples/ch04/`에 있습니다.
