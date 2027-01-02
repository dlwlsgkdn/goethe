# 부록 나. 예약된 낱말

Goethe가 뜻을 정해 둔 낱말을 자리마다 모았습니다. 검사기는 이 낱말을 이름으로 쓰는 것을 몇 자리에서만 막습니다. 소문자로 바꾸면 범위 파일의 줄 낱말(`world`, `values`, `bound` 따위)이 되는 엔티티 이름, `yes`나 `no`인 인스턴스와 열거 값과 사건과 사건의 값과 매개변수 없는 정의의 이름, `any`인 열거 값, 문법의 낱말(`in` 따위)인 받는 사건의 값의 이름은 읽지 못합니다. 이름끼리 겹쳐서 막는 것까지 6절에 모았습니다. 나머지는 막지 않습니다. 그러나 식이나 줄에서 낱말로 먼저 읽히는 자리가 있으므로 이름으로 쓰지 않기를 권합니다. 여러 낱말로 된 것은 한 덩어리로 적었습니다.

## 1. 파일의 머리와 선언

| 낱말 | 자리 | 장 |
| --- | --- | --- |
| `vocabulary`, `owner:`, `human` | 어휘 파일의 첫 줄 | 2장 |
| `type`, `is`, `integer`, `between … and … inclusive` | 수 타입의 선언. `decimal`은 아직 받지 않습니다 | 2장 |
| `step` | 수 타입의 한계 뒤에 적는 간격. 그 수의 배수만 값입니다 | 2장 |
| `entity`, `one of`, `list of` | 엔티티와 필드 타입 | 2장 |
| `(changes)` | 사건의 효과나 표의 `does` 칸이 바꾸는 필드의 표지. 타입 뒤에 적습니다 | 2장, 5장 |
| `define`, `yes or no`, `is`, `since` | 정의 | 2장, 7장 |
| `event`, `effect:`, `increases by`, `decreases by` | 사건과 효과 | 2장 |
| `grammar: 2` | 어휘, 기능, 함수, 결정표 파일의 첫 줄에 꼭 적는 표지 | 2장, 4장, 15장 |
| `world`, `x`, `-` | 범위 파일 | 3장 |
| `values`, `all` | 범위 파일에서 입력에 넣어 볼 값을 여는 줄 | 15장 |
| `bound`, `up to` | 범위 파일에서 바뀌는 수 필드의 위 한계를 줄이는 줄 | 부록 가 |
| `id` | 인스턴스의 이름. 엔티티가 `id` 필드를 선언했으면 그 필드 | 3장 |
| `feature`, `uses` | 기능 파일의 첫 줄 | 4장 |
| `function`, `decision`, `refuses` | 함수 파일과 결정표 파일의 첫 줄 | 15장 |
| `unapproved`, `approved:` | 승인 줄 | 4장, 13장 |

## 2. 기능 파일의 절과 줄

| 낱말 | 자리 | 장 |
| --- | --- | --- |
| `assumes`, `observes`, `lifecycle`, `reactions`, `always`, `within`, `delegated`, `outside`, `examples` | 절의 머리. `policy`는 없앤 절이라 적으면 읽지 못합니다 | 4장 |
| `none` | 내용이 없는 절 | 4장 |
| `if broken`, `requires`, `given`, `expect`, `since` | 문장의 부속 절. 낱말 뒤의 콜론은 있어도 없어도 됩니다. 따로 적은 `since`는 어느 문장에서도 읽지 못합니다 | 4장 |
| `only after`, `at most`, `in total` | 가정과 타이머의 고정된 꼴 | 8장, 9장 |
| `opaque:` | 기계가 확인할 수 없는 가정 | 9장 |
| `drop`, `emit` | 깨졌을 때의 동작 | 9장 |
| `received`, `emitted`, `state`, `timer` | `observes`의 줄 | 5장, 8장 |
| `resting:` | 머물러도 되는 상태 | 8장 |
| `#`, `in`, `on`, `when`, `next`, `does`, `emits` | 표의 머리 행과 열의 이름. `reactions` 표에는 `in`과 `next`가 없습니다 | 5장 |
| `any` | 조건 없는 `when` 칸 | 5장 |
| `nothing`, `for every … in …:` | `emits` 칸. `nothing`은 `does` 칸에도 적습니다 | 5장 |
| `becomes`, `increases by`, `decreases by` | `does` 칸에서 필드를 식의 값으로 바꾸거나 식의 값만큼 늘리고 줄입니다 | 5장 |
| `ignored`, `impossible since`, `handled by` | 네 칸 행의 끝 | 5장 |
| `within`, `of`, `seconds`, `minutes`, `hours`, `days`, `weeks` | 기한 문장과 그 단위. 단위는 수가 1이어도 복수입니다 | 8장 |
| `trace:` | 예시의 사건열 | 11장 |
| `proved`, `checked`, `tested`, `monitored`, `assumed` | 증거의 다섯 낱말 | 12장 |

## 3. 함수 파일과 결정표 파일의 절과 줄

| 낱말 | 자리 | 장 |
| --- | --- | --- |
| `requires`, `gives`, `always`, `examples` | 함수 파일의 절. 명제 아래의 `requires`는 기능에서처럼 증거입니다 | 15장 |
| `table`, `always`, `examples` | 결정표 파일의 절 | 15장 |
| `when` | `gives`의 갈래 | 15장 |
| `result` | 함수나 결정표가 낸 값. 결정표의 마지막 열이기도 합니다 | 15장 |
| `refused` | 값을 내지 않고 거절하는 갈래나 행 | 15장 |
| `#`, `any` | 결정표의 머리 행과 보지 않는 칸 | 15장 |
| `since guard` | 갈래나 행의 조건이 그 값의 근거라는 표시. 기능 표의 `does`와 `emits` 칸에서는 `when`이 근거입니다 | 15장 |
| `call:`, `expect` | 예시에서 부르는 꼴과 사람이 답한 결과 | 15장 |

입력의 이름으로 `result`, `now`, `yes`, `no`와 어휘의 `one of` 값은 쓰지 못합니다. `now`는 시각을 가리키도록 남겨 둔 낱말입니다.

## 4. 조건식

| 낱말 | 뜻 | 장 |
| --- | --- | --- |
| `for every`, `for some`, `in` | 양화 | 6장 |
| `whenever` | 한 방향 함의 | 6장 |
| `exactly when` | 양방향 함의 | 6장 |
| `and`, `not` | 그리고, 아니다 | 6장 |
| `either … or` | 둘 가운데 적어도 하나. 둘 다여도 참입니다 | 6장 |
| `at least`, `at most`, `more than`, `less than`, `equals`, `is not` | 비교 | 6장 |
| `between`, `and`, `inclusive` | 양 끝을 포함하는 구간 | 6장 |
| `is one of` | 소속 | 6장 |
| `count of` | 사건의 횟수 | 6장 |
| `sum of`, `for`, `in`, `where` | 합 | 6장 |
| `times`, `divided by … rounded … to` | 곱셈과 나눗셈. 방향은 `down`, `up`, `half up`(반이면 0에서 먼 쪽), `half even`(반이면 짝수 쪽), `toward zero`입니다 | 6장 |
| `remainder of … by` | 나머지 | 6장 |
| `larger of … and`, `smaller of … and` | 두 수 가운데 큰 쪽과 작은 쪽 | 6장 |
| `as` | 셈의 결과에 단위를 붙이기(`(<식>) as g`). 값은 그대로입니다 | 6장 |
| `of` | 이름으로 찾기(`shelf of line.item`), 목록 모음(`lines of baskets`) | 6장 |
| `in` | 상태로 고른 모음(`baskets in Ready`) | 6장 |

## 5. 낱말이 아닌 것

다른 언어에서 흔한 것 가운데 Goethe에 없는 것입니다. 쓰면 식을 읽지 못하거나 이름으로 읽힙니다(14장 4절).

| 없는 것 | 대신 쓰는 것 |
| --- | --- |
| 앞에 `either`가 없는 `or` | `either (A) or (B)`(적어도 하나. 둘 다여도 참), 상태는 `is one of` |
| `if` | `whenever A: B` |
| `<`, `<=`, `>`, `>=`, `==`, `!=` | `less than`, `at most`, `more than`, `at least`, `equals`, `is not` |
| `*`, `/` | `times`, `divided by … rounded <방향> to <단위>` |
| `True`, `False` | 조건 그 자체 |
| 기한의 단수 단위(`minute`, `day`) | 복수(`1 minutes`, `1 days`) |

## 6. 이름을 지을 때 피할 것

검사기가 막는 이름을 한곳에 모았습니다. 모두 읽을 때의 오류(종료 코드 2)입니다.

| 짓는 이름 | 쓰지 못하는 것 |
| --- | --- |
| 타입, 엔티티, 정의, 사건 | 이미 다른 선언에 쓴 이름. 종류가 달라도 같습니다(`type Cart`와 `entity Cart`) |
| 엔티티 | 소문자로 바꾸면 `world`, `values`, `bound`, `texts`, `records`, `lists`, `slots`, `time`, `scale`이 되는 이름. 뒤의 여섯은 나중에 쓰려고 남겨 둔 낱말입니다. 다른 엔티티와 대소문자만 다른 이름(`Shelf`와 `SHELF`)도 |
| 열거 값 | `yes`, `no`, `any`. 결정표의 칸에 적은 `any`는 그 식을 보지 않는다는 말이라, 그 이름의 값을 가리키지 못합니다 |
| 인자가 없는 정의 | 열거 값, 엔티티의 소문자 이름, 사건의 값의 이름, 범위의 인스턴스 이름, `now`, `yes`, `no`. 이런 정의는 괄호 없이 이름만으로 부르기 때문입니다 |
| 사건 | 열거 값, `yes`, `no` |
| 사건의 값 | 열거 값, 인자가 없는 정의의 이름, `yes`, `no`. 받는 사건의 값이면 조건식과 `does` 칸의 낱말(`in`, `by`, `any`, `becomes` 따위)도 |
| 범위의 인스턴스 | 열거 값, 인자가 없는 정의의 이름, `yes`, `no` |
| 함수, 결정표 | 어휘의 타입, 엔티티, 정의, 사건, 열거 값의 이름과 같은 폴더의 기능의 이름. 같은 폴더의 다른 함수와 결정표의 이름도 |
| 함수와 결정표의 입력 | 열거 값, `result`, `now`, `yes`, `no` |

막지는 않지만 쓸 때 걸리는 이름도 있습니다. 한 엔티티의 소문자 이름이 다른 엔티티의 모음의 이름과 같으면(`Carts`와 `Cart`) 식의 `in` 뒤의 `carts`는 늘 `Cart`의 모음입니다. 그래서 `Carts` 하나의 목록을 `in carts.lines`로 읽지 못합니다. 엔티티의 이름이 `Count`, `Sum`, `Remainder`, `Larger`, `Smaller`이면 `count of <경로>`나 `sum of <경로>`로 찾지 못합니다. 식에서 `count of`는 늘 사건의 횟수로, `sum of`는 합으로, `remainder of`는 나머지로, `larger of`와 `smaller of`는 두 값 가운데 큰 것과 작은 것으로 먼저 읽힙니다. 엔티티의 이름이 `Not`이나 `Whenever`이면 그 소문자 이름을 식의 어디에도 쓰지 못합니다. `not.level`의 `not`은 부정으로, `whenever`는 조건 명제의 머리로 읽히기 때문입니다. 정의나 함수의 이름이 `not`이나 `whenever`이면 선언은 받지만, 조건의 첫머리에서는 같은 까닭으로 부르지 못합니다. 열거 값이 엔티티의 소문자 이름과 같으면(`entity Lamp`와 `one of red, lamp`), `lamp`가 개체의 이름인 자리(표의 행, 그 엔티티를 받는 정의의 본문 따위)에서는 `equals`, `is not`, `becomes`, 사건에 싣는 값에 그 열거 값을 쓰지 못합니다. 개체의 이름으로 먼저 읽히기 때문입니다. 열거 값의 이름을 다르게 짓습니다.
