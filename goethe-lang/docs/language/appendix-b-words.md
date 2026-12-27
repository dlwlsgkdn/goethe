# 부록 나. 예약된 낱말

Goethe가 뜻을 정해 둔 낱말을 자리마다 모았습니다. 검사기는 이 낱말을 이름으로 쓰는 것을 몇 자리에서만 막습니다. 소문자로 바꾸면 범위 파일의 줄 낱말(`world`, `values`, `bound` 따위)이 되는 엔티티 이름, `yes`나 `no`인 인스턴스와 열거 값과 사건과 매개변수 없는 정의의 이름, 문법의 낱말(`in` 따위)인 받는 사건의 값의 이름은 읽지 못합니다. 나머지는 막지 않습니다. 그러나 식이나 줄에서 낱말로 먼저 읽히는 자리가 있으므로 이름으로 쓰지 않기를 권합니다. 여러 낱말로 된 것은 한 덩어리로 적었습니다.

## 1. 파일의 머리와 선언

| 낱말 | 자리 | 장 |
| --- | --- | --- |
| `vocabulary`, `owner:`, `human` | 어휘 파일의 첫 줄 | 2장 |
| `type`, `is`, `integer`, `between … and … inclusive` | 수 타입의 선언. `decimal`은 아직 받지 않습니다 | 2장 |
| `entity`, `one of`, `list of` | 엔티티와 필드 타입 | 2장 |
| `define`, `yes or no`, `is`, `since` | 정의 | 2장, 7장 |
| `event`, `effect:`, `increases by`, `decreases by` | 사건과 효과 | 2장 |
| `grammar: 2` | 어휘 파일과 기능 파일의 첫 줄에 꼭 적는 표지 | 2장, 4장 |
| `world`, `x`, `-` | 범위 파일 | 3장 |
| `id` | 모든 인스턴스가 가지는, 인스턴스의 이름인 필드 | 3장 |
| `feature`, `uses` | 기능 파일의 첫 줄 | 4장 |
| `unapproved`, `approved:` | 승인 줄 | 4장, 13장 |

## 2. 기능 파일의 절과 줄

| 낱말 | 자리 | 장 |
| --- | --- | --- |
| `assumes`, `observes`, `lifecycle`, `always`, `within`, `delegated`, `outside`, `examples` | 절의 머리. `policy`는 없앤 절이라 적으면 읽지 못합니다 | 4장 |
| `none` | 내용이 없는 절 | 4장 |
| `if broken`, `requires`, `given`, `expect`, `since` | 문장의 부속 절. 낱말 뒤의 콜론은 있어도 없어도 됩니다. 따로 적은 `since`는 어느 문장에서도 읽지 못합니다 | 4장 |
| `only after`, `at most`, `in total` | 가정과 타이머의 고정된 꼴 | 8장, 9장 |
| `opaque:` | 기계가 확인할 수 없는 가정 | 9장 |
| `drop`, `emit` | 깨졌을 때의 동작 | 9장 |
| `received`, `emitted`, `state`, `timer` | `observes`의 줄 | 5장, 8장 |
| `resting:` | 머물러도 되는 상태 | 8장 |
| `#` | 생애 주기 표의 머리 행 | 5장 |
| `any` | 조건 없는 `when` 칸 | 5장 |
| `nothing`, `for every … in …:` | `emits` 칸. `nothing`은 `does` 칸에도 적습니다 | 5장 |
| `ignored`, `impossible since`, `handled by` | 네 칸 행의 끝 | 5장 |
| `within`, `of`, `seconds`, `minutes`, `hours`, `days`, `weeks` | 기한 문장과 그 단위. 단위는 수가 1이어도 복수입니다 | 8장 |
| `trace:` | 예시의 사건열 | 11장 |
| `proved`, `checked`, `tested`, `monitored`, `assumed` | 증거의 다섯 낱말 | 12장 |

## 3. 조건식

| 낱말 | 뜻 | 장 |
| --- | --- | --- |
| `for every`, `for some`, `in` | 양화 | 6장 |
| `whenever` | 한 방향 함의 | 6장 |
| `exactly when` | 양방향 함의 | 6장 |
| `and`, `not` | 그리고, 아니다 | 6장 |
| `at least`, `at most`, `more than`, `less than`, `equals` | 비교 | 6장 |
| `between`, `and`, `inclusive` | 양 끝을 포함하는 구간 | 6장 |
| `is one of` | 소속 | 6장 |
| `count of` | 사건의 횟수 | 6장 |
| `sum of`, `for`, `in`, `where` | 합 | 6장 |
| `of` | 이름으로 찾기(`shelf of line.item`), 목록 모음(`lines of baskets`) | 6장 |
| `in` | 상태로 고른 모음(`baskets in Ready`) | 6장 |

## 4. 낱말이 아닌 것

다른 언어에서 흔한 것 가운데 Goethe에 없는 것입니다. 쓰면 식을 읽지 못하거나 이름으로 읽힙니다(14장 4절).

| 없는 것 | 대신 쓰는 것 |
| --- | --- |
| 앞에 `either`가 없는 `or` | `either (A) or (B)`, 상태는 `is one of` |
| `if` | `whenever A: B` |
| `<`, `<=`, `>`, `>=`, `==`, `!=` | `less than`, `at most`, `more than`, `at least`, `equals`, `is not` |
| `*`, `/` | `times`, `divided by … rounded <방향> to <단위>` |
| `True`, `False` | 조건 그 자체 |
| 기한의 단수 단위(`minute`, `day`) | 복수(`1 minutes`, `1 days`) |
