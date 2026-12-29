# Goethe 코어 문법 치트북

지금 검사기(`goethe-lang/prototype/goethe.py`)가 받는 문법을 한곳에 모은 참조서입니다. 첫 줄에 `grammar: 2`를 적는 꼴만 다루고, 이 표지가 없는 옛 꼴은 검사기가 읽지 못합니다(종료 코드 2). 더 많은 본보기는 `goethe-lang/docs/proposals/goethe-2-examples/`에 있습니다. 표는 꼴을 보이고, 상자는 검사기에 실제로 넣어 돌린 예를 보입니다. 꼴 안의 `<이름>`은 그 자리에 들어갈 것을 가리킵니다.

상자 아래의 `검사:` 줄은 그 상자를 주문 접수 예시(`prototype/`의 `commerce.goethe`, `small.world`, `place_order.goethe`)의 알맞은 자리에 넣고 `check`를 돌린 결과입니다. 상태가 없는 기능의 상자는 번호표 예시(`goethe-2-examples/dispenser/`)에, 함수와 결정표의 상자는 장터 예시(`goethe-2-examples/market/`)에 넣었습니다. goethe-playground의 빌드가 이 쪽을 찍을 때마다 상자를 다시 돌려 이 줄과 맞는지 봅니다.

어휘 문법 제안(`goethe-lang/docs/proposals/vocabulary-grammar.md`)은 대체되었으므로(결정 129) 그 구문을 싣지 않았습니다.

## 1. 파일의 종류

| 파일 | 첫 줄 | 담는 것 | 쓰는 사람 |
| --- | --- | --- | --- |
| 어휘 `.goethe` | `vocabulary <이름>  grammar: 2` | 타입, 엔티티, 정의, 사건과 그 효과 | AI가 초안을 내고 사람이 문장마다 확정 |
| 범위 `.world` | `world <이름>` | 검사가 전수 탐색하는 유한한 세계 | AI가 초안을 내고 사람이 문장마다 확정 |
| 기능 `.goethe` | `feature <이름> uses <어휘>  grammar: 2` | 일곱 절과 예시(4절) | AI가 쓰고 사람이 승인 |
| 함수 `.goethe` | `function <이름>(<입력>: <타입>) : <결과 타입>  uses <어휘>  grammar: 2` | 입력에서 값 하나를 정하는 계산(10절) | AI가 쓰고 사람이 승인 |
| 결정표 `.goethe` | `decision <이름>(<입력>: <타입>) : <결과 타입>  uses <어휘>  grammar: 2` | 입력에서 값 하나를 정하는 표(10절) | AI가 쓰고 사람이 승인 |

| 규칙 | 뜻 |
| --- | --- |
| 찾기 | 기능, 함수, 결정표 파일의 첫 줄에 있는 `uses <어휘>`로, 같은 폴더에서 첫 줄이 `vocabulary <어휘>`인 `.goethe` 파일을 찾습니다. 범위는 `--world <파일>`로 주고, 주지 않으면 같은 폴더의 `small.world`입니다 |
| 주석 | 줄에서 첫 `--`부터 줄 끝까지입니다. `--` 바로 앞이 공백이 아니면 `주의`가 나옵니다 |
| 들여쓰기 | `.goethe` 파일에서는 줄의 맨 앞에서 시작하는 줄이 선언이나 절의 머리이고, 들여쓴 줄이 그 내용입니다 |
| 이름 | 식에 쓰는 이름은 영문자, 숫자, `_`만 씁니다. 한글 이름은 해석 오류입니다. 이름을 지을 때 피할 것은 언어 안내서 부록 나 6절에 있습니다 |

## 2. 어휘 파일

| 선언 | 꼴 | 메모 |
| --- | --- | --- |
| 머리 | `vocabulary <이름>  owner: human  grammar: 2` | `owner:`는 빼도 됩니다. 적으면 `human`이어야 합니다 |
| 수 타입 | `type <이름> is integer <단위>, between <수> and <수> inclusive, step <수>` | 아래와 위의 한계를 꼭 함께 적습니다. `at least <수>, at most <수>`나 `one of <수>, <수>`로 적어도 됩니다. 단위와 `step`은 빼도 됩니다. `Count`도 선언해야 합니다 |
| 값 타입 | `type <이름> is one of <값>, <값>` 또는 `type <이름> is yes or no` | 필드, 정의의 결과, 사건의 값, 함수의 입력에 이름으로 씁니다. 값은 한 낱말이고, 쉼표를 빠뜨리면 읽지 못합니다 |
| 엔티티 | `entity <이름>` | 아래에 한 줄씩 `<필드> : <타입>`. 표의 `does`나 사건의 효과가 바꾸는 필드에는 타입 뒤에 `(changes)`를 붙입니다. 타입 뒤에 다른 글을 적으면 읽지 못합니다 |
| 정의 | `define <이름>(<인자>, <인자>) : <결과 타입>` | 아래에 `is <식>`. 결과 타입에 바로 적은 `one of`의 값은 식에 쓰지 못합니다. `type`으로 이름을 붙여 그 이름을 적습니다. 결과가 결과 타입의 한계를 넘을 수 있으면 끝에 `since <기능>.<문장 번호>` |
| 사건 | `event <이름>(<대상>, <값 이름>: <타입>)` | 엔티티는 소문자 이름만, 값은 이름과 타입을 적습니다. 받는 사건의 엔티티는 표의 대상 하나뿐이고, 내보내는 사건에도 엔티티가 하나는 있어야 합니다(대개 표의 대상). 내보내는 사건은 아래에 `effect:` 줄을 하나까지 둡니다 |
| 효과 | `effect: <엔티티> of <경로> <수 필드> increases by <식>` | `<경로>.<수 필드>`로도 적고, `decreases by`도 씁니다. 바꾸는 필드에는 `(changes)`가 있어야 합니다. 표의 대상 자신의 필드는 `does`로 바꾸고, 목록의 항목은 바꿀 수 없습니다. 효과가 있는 사건은 표의 행의 `emits`에서만 내보냅니다 |

| 필드의 타입 | 값 | 범위 파일에 적는 법 |
| --- | --- | --- |
| `one of <값>, <값>` | 그 값. 생애 주기 대상의 이 필드는 지금 상태이고 처음에는 첫 값입니다 | `<필드> <값>`. 생애 주기의 상태 필드는 적지 않습니다 |
| `list of <엔티티>` | 항목의 목록. 항목 엔티티는 이름(또는 엔티티) 필드 하나와 수 필드 하나입니다 | `<이름> x <수>`. 그 엔티티의 목록 필드가 하나뿐이어야 적을 수 있습니다 |
| `<엔티티>` | 그 인스턴스의 이름 | `<필드> <이름>` |
| 수 타입 | 수(정수) | `<필드> <수>`. 기능을 검사할 때는 표의 `does`나 사건의 효과가 바꾸는 필드를 적지 않으면 0이고(0이 그 타입의 값이 아니면 꼭 적습니다), 그 밖의 수 필드는 꼭 적습니다. 함수와 결정표를 검사할 때는 수 필드를 모두 적습니다 |
| `yes or no`, 값 타입 | 그 값 | `<필드> <값>`. 꼭 적습니다 |
| 그 밖의 타입 | 이름 | `<필드> <이름>`. 적지 않으면 인스턴스 자신의 이름입니다 |

정의의 결과 타입이 `yes or no`면 본문은 조건, 수 타입이면 본문은 수, 그 밖의 타입이면 본문은 값이어야 합니다. 결과 타입을 빼면 읽지 못합니다. 정의의 인자는 엔티티의 소문자 이름(`stock`, `order`)으로 적거나 `s: Stock`처럼 엔티티를 함께 적고, 정의는 인자로 받은 인스턴스의 필드만 읽습니다. 사건의 첫 인자로는 표의 대상의 소문자 이름(`order`)을 적습니다.

```
define spare(stock) : Count
  is stock.on_hand - stock.reserved
  since PlaceOrder.I1
```

검사: 통과합니다(종료 코드 0).

```
define has_stock(stock) : yes or no
  is stock.on_hand
```

검사: 읽지 못합니다(종료 코드 2). `정의 has_stock: 결과 타입 yes or no 은(는) 조건(yes or no)인데 본문은 수입니다`

## 3. 범위 파일

| 줄 | 꼴 | 메모 |
| --- | --- | --- |
| 머리 | `world <이름>` | `checked up to <이름>`의 이름입니다. 한 번만 적습니다 |
| 인스턴스 | `<엔티티의 소문자 이름> <이름>: <항목>, <항목>` | 항목이 없으면 콜론 뒤를 비우거나 `-`를 적습니다. 낱말 사이는 빈칸 하나이고 콜론은 이름에 붙입니다. 열을 맞추려고 빈칸을 더 넣으면 읽지 못합니다 |
| 필드 | `<필드> <값>` | 2절의 표대로 적습니다. 모든 인스턴스의 `id`는 그 이름이고, `equals`와 `is not`으로만 견줍니다 |
| 목록의 항목 | `<이름> x <수>` | 그 엔티티의 목록 필드에 들어갑니다 |
| 열어 볼 값 | `values <타입>: <값>, <값>` 또는 `values <타입>: all` | 받는 사건이 싣는 값과 함수, 결정표의 입력에 넣어 볼 값입니다. 수 타입이면 꼭 적습니다. `one of` 타입은 이 줄이 없으면 선언한 값을 모두 열고, `yes or no` 타입에는 적지 못합니다(늘 둘 다 엽니다). `all`은 값이 1000개 이하인 타입에만 씁니다 |
| 탐색의 끝 | `bound <엔티티>.<필드>: up to <수>` | 그 필드가 이 수를 넘는 곳에서 탐색을 끊습니다. 끊었으면 `주의`가 나옵니다 |

```
  stock C: on_hand 2
```

검사: 읽지 못합니다(종료 코드 2). `세계 파일을 해석하지 못했습니다: stock C: on_hand 2 (필드 max_per_line 의 값이 없습니다)`

## 4. 기능 파일의 머리와 절

| 줄 | 꼴 | 메모 |
| --- | --- | --- |
| 첫 줄 | `feature <이름> uses <어휘>  grammar: 2` | 한 번만 적습니다. 이 줄에 `uses`나 `grammar: 2`가 없으면 읽지 못합니다 |
| 승인 | `unapproved` 또는 `approved: <누가>, <무엇>` | 둘 가운데 한 줄만 적습니다. 새 진술과 고친 진술은 `unapproved`입니다. 승인은 사람이 합니다 |
| 절의 머리 | 절 이름 한 낱말 | 줄의 맨 앞에서 시작합니다. 내용은 다음 줄부터 들여씁니다 |

| 차례 | 절 | 담는 것 | 문장 번호 |
| --- | --- | --- | --- |
| 1 | `assumes` | 환경에 대한 가정과 깨졌을 때의 동작 | `A1` |
| 2 | `observes` | 받는 사건, 내보내는 사건, 이 기능이 바꾸는 필드, 타이머 | 타이머 `T1` |
| 3 | `lifecycle` 또는 `reactions` | 상태와 사건의 모든 조합에 대한 결과. 상태가 없는 기능은 `reactions`입니다(6절) | 행 번호 `1` |
| 4 | `always` | 어느 시점에도 성립하는 불변식 | `I1` |
| 5 | `within` | 기한이 있는 진행 조건 | `L1` |
| 6 | `delegated` | 구현에 맡기는 자유와 그 한계 | `D1` |
| 7 | `outside` | 진술하지 않는 요구와 그것을 다루는 곳 | `O1` |
| 8 | `examples` | 사람이 판별 질문에 답한 기록 | `E1` |

| 규칙 | 뜻 |
| --- | --- |
| 빠진 절 | 1부터 7까지는 모두 있어야 합니다. 내용이 없는 절에는 `none`이라고 적습니다. 머리만 두거나 문장 곁에 `none`을 적으면 읽지 못합니다. 다만 `lifecycle`과 `reactions`에는 `none`을 적지 못하고, `observes`에는 맨 `none` 대신 `state : none`을 적습니다. `examples`는 절째 빼도 됩니다. 예전의 `policy` 절은 `none`만 적어도 읽지 못합니다 |
| 문장 | 대문자 하나와 숫자로 된 번호로 시작합니다(`A1  <글>`). 번호 없이 시작한 줄은 오류입니다 |
| 이어 쓰기 | 번호가 없는 다음 줄은 앞 문장의 본문에 이어 붙습니다. 부속 절 뒤에 와도 본문에 붙으므로 부속 절은 한 줄에 씁니다 |
| 부속 절 | 이어 쓴 줄이 `if broken:`, `requires`, `given`, `expect:`, `since`로 시작하면 그 문장의 부속 절입니다. 같은 부속 절이 둘이면 읽지 못합니다(종료 코드 2) |
| 번호의 중복 | 같은 번호를 두 문장에 쓰면 읽지 못합니다(종료 코드 2) |

```
outsides
  none
```

검사: 읽지 못합니다(종료 코드 2). `알 수 없는 절: outsides`

## 5. 가정과 타이머

| 자리 | 꼴 | 뜻 |
| --- | --- | --- |
| `assumes` | `A1  <사건>, <사건>: only after <사건>, at most <n> in total` | 생애 주기 대상의 인스턴스마다, 앞의 사건들은 뒤의 사건이 한 번이라도 일어난 뒤에만, 모두 합쳐 n번까지 일어납니다. 앞의 사건은 `received`에, 뒤의 사건은 `received`나 `emitted`에 있어야 합니다(읽을 때의 오류, 종료 코드 2). 순서나 횟수의 한쪽만 뜻해도 두 부분을 함께, 이 기능에서 참인 값으로 적습니다. 이 가정이 깨졌는지 볼 때는 탐색도 3에서 멈추지 않고 n까지 셉니다. n은 100까지이고, 넘으면 `check`가 실패합니다(종료 코드 1). `test`가 넘긴 칸의 경보를 견줄 때의 셈은 아래 `if broken` 줄에 있습니다. n번은 `count of`와 같은 규칙으로 셉니다. 처리로 끝나는 행이나 `ignored` 행이 처리한 사건(가정이 깨졌지만 `drop`이 없는 것도)은 세고, `drop`으로 버린 사건과 `impossible` 행이나 행이 없는 칸에 닿은 사건은 세지 않습니다. `handled by` 행에 닿은 사건은 `monitor`만 셉니다 |
| `assumes` | `A2  opaque: <한 문장>` | 기계가 확인할 수 없는 가정입니다 |
| 부속 절 | `if broken: drop, emit <사건>` | 동작은 `drop`과 `emit <사건>`을 쉼표로 나열한 것뿐입니다. 효과가 있는 사건은 적지 못합니다. `drop`이 있으면 깨진 사건을 버리고, 없으면 표대로 처리하며 함께 내보냅니다. `opaque` 가정에는 `emit <사건>`만 적고, 할 일이 없으면 줄을 뺍니다. `drop`이 없는 가정을 깬 사건이 `handled by` 행에 닿으면 `test`는 이 경보만 견주고, 그때만 그 칸의 사건도 따로 셉니다 |
| `observes` | `timer T1 : <사건>: only after <사건>, at most <n> in total; if broken: <동작>` | 한 줄에 씁니다. 가정의 고정된 꼴만 받고 `opaque`는 받지 않습니다. n을 세는 법과 100까지인 것도 가정과 같습니다 |
| `observes` | `received : <사건>, <사건>` | 표의 `on` 칸에 쓰는 사건입니다. 어휘에 선언한 사건만 적습니다. 쉼표 앞이나 뒤의 빈 항목과 빈 `received :`는 읽을 때의 오류입니다(종료 코드 2) |
| `observes` | `emitted : <사건>, <사건>` | 내보내는 사건입니다. 표나 `if broken`이 내보내지 않는 사건은 오류입니다. 어휘에 없는 사건과, 여기에 없는 사건을 내보내는 `if broken`은 `주의`만 냅니다(`opaque` 가정의 `if broken`은 `주의`도 없습니다). 내보내는 사건이 없으면 이 줄을 뺍니다. `emitted : none`의 `none`은 사건 이름이 아니라서 오류입니다. 쉼표 앞이나 뒤의 빈 항목과 빈 `emitted :`는 읽을 때의 오류입니다(종료 코드 2) |
| `observes` | `state : <엔티티>.<필드>, <엔티티>.<필드>` | 이 기능이 바꾸는 필드의 목록입니다. 대상의 상태 필드와, 표의 `does`나 내보내는 사건의 효과가 바꾸는 `(changes)` 필드를 적습니다. 어휘에 없는 엔티티나 필드, `<엔티티>.<필드>` 꼴이 아닌 이름, 쉼표 앞이나 뒤의 빈 항목, 빈 `state :`는 읽을 때의 오류입니다(종료 코드 2). 바꾸는 필드가 없으면 `state : none`을 적습니다. `none`은 줄 전체가 `none`일 때만 받고, 다른 이름과 섞으면 읽을 때의 오류입니다. 바꾸는 필드를 하나라도 빠뜨리거나 이 줄을 통째로 빼면 읽을 때의 오류입니다. 바꾸지 않는 필드를 더 적은 것은 받습니다. `test`에서 구현의 `observe()`는 이 줄의 필드를 꼭 돌려줘야 하고, 이 기능이 바꾸지 않는 필드는 `(changes)`가 없어도 범위의 값 그대로여야 합니다. 어휘의 다른 사건의 효과가 바꾸는 필드는 돌려주면 견주고, 돌려주지 않으면 견주지 않았다고 `test`와 `audit`의 출력에 적습니다 |

고정된 꼴의 모든 가정과 타이머에 `if broken`을 적습니다. 한 사건을 가정이나 타이머 여럿이 제약하면 모두 함께 적용하므로, 그 문장들의 `if broken`은 모두 `drop`을 적거나 모두 적지 않습니다.

```
  A1  PaymentApproved, PaymentDeclined: only after PaymentRequested, at most 1 in total
      if broken: drop, alert
      requires monitored
```

검사: 읽지 못합니다(종료 코드 2). `A1: 깨졌을 때의 동작(if broken) 'alert' 을(를) 해석하지 못했습니다. drop 과 emit <사건> 만 쓸 수 있습니다`

## 6. 생애 주기 표

| 자리 | 꼴 | 메모 |
| --- | --- | --- |
| 머리줄 | `lifecycle <엔티티>.<필드>   resting: <상태>, <상태>` | 필드는 어휘에서 `one of`입니다. `resting`에 없는 상태가 있으면 타이머와 `within` 문장이 있어야 합니다. `resting:`이 없거나 콜론 없이 쓴 머리줄, `resting:`의 빈 항목(끝의 쉼표 따위)과 빈 목록은 읽을 때의 오류입니다(종료 코드 2) |
| 행 | 칸을 세로 막대로 나눈 한 줄 | 첫 행 위에 머리 행 `#`, `in`, `on`, `when`, `next`, `does`, `emits`를 이 차례로 꼭 적습니다. 그 아래의 행은 7칸이거나 4칸이고, 번호는 겹치지 않는 1 이상의 정수입니다(차례대로가 아니어도 됩니다). 머리 행까지 모든 줄을 막대 하나로 열고 하나로 닫습니다 |
| 7칸 | 번호, `in`, `on`, `when`, `next`, `does`, `emits` | 다음 상태와 바꿀 값과 내보낼 사건을 정하는 행입니다. `next`가 `in`과 같아도 됩니다 |
| 4칸 | 번호, `in`, `on`, 끝 | 끝은 `ignored`, `impossible since <문장>, <문장>`, `handled by <기능>` 가운데 하나입니다 |
| `in`, `on` | `<상태>, <상태>`, `<사건>, <사건>` | 상태와 받는 사건의 모든 칸에 행이 있어야 합니다. 한 칸에 행이 여럿이면 `when`으로 나눈 7칸 행들이고, 그 칸에 함께 둘 수 있는 끝은 `impossible since <문장>` 행입니다 |
| `when` | `any` 또는 조건식 | 한 칸의 7칸 행은 하나든 여럿이든, 탐색이 도달한 값마다 조건이 정확히 하나만 성립해야 합니다 |
| `does` | `nothing`, `<경로> becomes <식>`, `<경로> increases by <식>`, `<경로> decreases by <식>` | `;`로 나열합니다. 대상의 `(changes)` 필드만 바꾸고, 상태는 `next`가 바꿉니다. 새 값이 타입의 한계를 넘을 수 있으면 끝에 `since guard`(그 행의 `when`이 근거)나 `since <문장 번호>`를 적습니다. 수가 아닌 새 값에는 그 값이 함수나 결정표의 부름일 때만 `since`를 적습니다(10절의 "부르기") |
| `emits` | `nothing`, `<사건>()`, `<사건>(<값 이름>: <식>)`, `for every <변수> in <모음>: <사건>(<값 이름>: <식>)` | 쉼표로 나열합니다. 표의 대상은 적지 않고(적으면 읽을 때의 오류), 실을 값이 없어도 괄호를 적습니다. 싣는 값이 그 타입의 한계를 넘을 수 있으면 `does`처럼 괄호 안의 식 끝에 `since guard`나 `since <문장 번호>`를 적습니다. `for every`는 바로 뒤의 사건 하나를 항목마다 하나씩 내보냅니다 |
| 증거 | `requires checked, tested` | 표 아래 한 줄입니다 |

```
  | 12 | Cancelled | Submit, Cancel, PaymentDeclined | ignored |
```

검사: 실패합니다(종료 코드 1). `빈칸: 상태 Cancelled 에서 사건 PaymentTimeout 에 대한 행이 없습니다`

```
  | 2  | Draft | Submit | any | Draft | nothing | OrderRejected() |
```

검사: 실패합니다(종료 코드 1). `Draft × Submit: 조건이 정확히 하나만 성립해야 하는데 2개가 성립합니다 (#1, #2)`

상태에 이름을 붙일 것이 없는 기능은 `lifecycle` 대신 `reactions <엔티티>` 표를 씁니다. 한 기능에는 두 표 가운데 하나만 둡니다. `in`과 `next` 칸이 없어서 결과를 정하는 행은 다섯 칸이고, `ignored` 따위로 끝나는 행은 세 칸(번호, `on`, 끝)입니다. 나머지 규칙은 생애 주기 표와 같습니다. 한 행의 식은 모두 사건이 오기 전의 값을 읽습니다.

```
reactions Dispenser
  | # | on   | when                           | does                                          | emits                              |
  | 1 | Take | dispenser.upcoming less than 3 | dispenser.upcoming increases by 1 since guard | Issued(number: dispenser.upcoming) |
  | 2 | Take | dispenser.upcoming equals 3    | dispenser.upcoming becomes 1                  | Issued(number: dispenser.upcoming) |
```

검사: 통과합니다(종료 코드 0).

## 7. 불변식과 기한

| 자리 | 꼴 | 뜻 |
| --- | --- | --- |
| `always` | `I1  <조건>` | 도달할 수 있는 모든 상태에서 참입니다. 범위에서 한 번도 견주지 않은 문장(볼 것이 없거나 `whenever`의 조건이 늘 거짓)은 `check`가 알리고, `checked`가 남지 않습니다 |
| 부속 절 | `given <기능>.<문장 번호>, <기능>.<문장 번호>` | 기댄 다른 기능의 문장입니다. 불변식에만 적습니다. 검사기는 꼴과 이 기능 안의 참조만 보고, 다른 기능과 그 문장이 있는지는 보지 않습니다. 불변식이 아닌 문장에 적은 `given`과 한 불변식의 둘째 `given` 줄은 읽지 못합니다 |
| `within` | `L1  within <n> <단위> of <사건>(<변수>): <조건>` | 기점 사건 뒤 그 기한 시점에 조건이 참입니다. 단위는 `seconds`, `minutes`, `hours`, `days`, `weeks`이고 수가 1이어도 복수입니다. 기한의 초를 나머지 없이 나누는 가장 큰 단위로만 씁니다(`within 2 days`, `within 1 minutes`. 0초는 `within 0 seconds`). 사건은 `observes`에 있어야 합니다 |

```
  I11 for every order in orders: whenever order.state is one of Paid:
      (count of PaymentApproved(order)) equals 1
      requires checked
  I12 for every stock in stocks: stock.reserved between 0 and stock.on_hand inclusive
      requires checked
  I13 for every order in orders:
      (count of OrderConfirmed(order)) at least 1 exactly when order.state is one of Paid
      requires checked
```

검사: 통과합니다(종료 코드 0).

## 8. 조건식

느슨하게 묶이는 것부터 적었습니다. 아래 단계는 위 단계의 재료입니다.

| 단계 | 꼴 | 메모 |
| --- | --- | --- |
| 양화 | `for every <변수> in <모음>: <조건>`, `for some <변수> in <모음>: <조건>` | 본문은 문장 끝까지 갑니다. 원소를 모두 계산하므로 값이 정해지지 않는 원소가 하나라도 있으면(0으로 나누기 따위) 실패하고, 범위에 적은 줄의 차례는 판정을 바꾸지 않습니다. 한 문장 안의 `and`, `either`, `whenever`는 왼쪽부터 보고 답이 정해지면 뒤를 계산하지 않습니다 |
| 한 방향 함의 | `whenever <낱조건>: <낱조건>` | A이면 B입니다. 낱조건은 비교, 묶음, 양화 가운데 하나입니다. `and`로 이은 것은 `whenever ((A) and (B)): C`처럼 괄호를 한 겹 더 두릅니다 |
| 양방향 함의 | `<낱조건> exactly when <낱조건>` | 이어 쓰지 않습니다 |
| 둘 가운데 적어도 하나 | `either <묶음> or <묶음>` | 둘 다여도 참입니다. 두 항만 잇습니다 |
| 곱 | `<묶음> and <묶음>` | 셋 이상을 이어도 됩니다. 비교도 괄호로 묶어 잇습니다 |
| 묶음 | `( <조건> )`, `not <묶음>` | 식 하나의 괄호는 50겹까지입니다 |
| 비교 | `<항> at least <항>`, `at most`, `more than`, `less than`, `equals`, `is not` | `yes or no`를 내는 부름은 `yes`나 `no`와는 `equals`로만 견주고, 부름끼리는 `equals`와 `is not`으로 견줍니다. `<인스턴스>.id`는 이름을 담는 필드처럼 이름이나 인스턴스와 `equals`, `is not`으로만 견줍니다 |
| 구간 | `<항> between <항> and <항> inclusive` | 양 끝을 포함합니다. `inclusive`를 빼면 읽지 못합니다 |
| 소속 | `<항> is one of <값>, <값>` | 어휘에 없는 값은 읽지 못합니다 |
| 식 | `<항> + <항> - <항>`, `<항> times <항>`, `<항> divided by <항> rounded <방향> to <수>`, `remainder of <항> by <항>`, `larger of <항> and <항>`, `smaller of <항> and <항>` | 다른 연산이나 비교와 함께 쓰면 괄호로 묶습니다 |
| 단위 | `<식> as <단위>` | 식의 값에 단위를 붙입니다. 값은 바꾸지 않습니다. 단위가 없는 셈을 단위가 있는 타입에 담을 때 씁니다 |
| 항 | 정수, `( <식> )`, `<이름>`, `<이름>.<필드>`, `<정의>(<인자>: <식>, <인자>: <식>)` | 이름은 변수, 어휘의 값, 범위의 인스턴스입니다. 필드는 한 번 붙이고, 다른 엔티티를 가리키는 필드 뒤에만 한 번 더 붙입니다(`k.cart.state`). 두 겹을 잇거나 정의의 본문에서 이으면 `알 수 없는 필드`로 멈춥니다. 그때는 그 엔티티를 받는 정의로 읽고 `cart of k.cart`를 인자로 넘깁니다 |
| 항 | `count of <사건>(<식>)` | 생애 주기 대상의 인스턴스 하나에 그 사건이 일어난 횟수입니다. 견주거나 셈할 때는 괄호로 묶습니다. 탐색은 3에서 멈춰 셉니다(넘은 뒤도 3으로 평가. `equals 3`, `at most 3`, `at least 4`처럼 3과 그보다 큰 횟수에서 답이 갈리는 비교나, 답이 갈릴 수 있게 횟수끼리 더하거나 견주면 `주의`). 가정이나 타이머가 n까지 세는 사건도 `count of`로 읽으면 3에서 멈춘 값입니다. 예시와 `test`의 무작위 실행, `monitor`는 멈추지 않고 실제 횟수로 셉니다. 어휘에 있지만 `observes`에 없는 사건은 늘 0이고 `주의`가 나옵니다. 어휘에도 `observes`에도 없는 사건은 읽을 때의 오류입니다(종료 코드 2). 내보낸 사건은 내보낼 때마다 셉니다(`handled by` 행에 닿아 가정이나 타이머를 깬 걸음의 `if broken` 사건도 예시와 `monitor`가 똑같이 `count of`와 `only after`의 판정에 넣음). 한 행의 `when`, `does`, `emits`는 사건이 오기 전의 횟수를 읽으므로, 그 걸음에서 내보내는 사건은 `if broken`의 것도 아직 들지 않습니다. 받은 사건은 처리로 끝나는 행이나 `ignored` 행이 처리한 것(가정이 깨졌지만 `drop`이 없는 것도)만 세고, 가정을 깨고 `drop`으로 버려진 것과 `impossible` 행, 행이 없는 칸, `handled by` 행에 닿은 것은 세지 않습니다 |
| 항 | `sum of <항> for <변수> in <모음> where <조건>` | `where <조건>`은 빼도 됩니다. 견주거나 셈할 때는 `( sum of … )`처럼 괄호로 묶습니다. 묶지 않으면 읽지 못합니다 |
| 항 | `<엔티티의 소문자 이름> of <경로>` | 경로의 값을 이름으로 가진 인스턴스입니다 |

| 모음 | 꼴 | 메모 |
| --- | --- | --- |
| 엔티티 전부 | `<엔티티의 소문자 이름>s` | 범위 파일에 인스턴스 줄(3절)로 적은 것 전부입니다. 영어의 복수형이 달라도 `s`만 붙입니다. 목록의 항목(`A x 2`)은 들지 않습니다. 그래서 인스턴스 줄로 적지 않은 `lines`는 비어 있고 `for every`가 말없이 통과합니다. 목록의 항목은 `lines of orders`로 모읍니다 |
| 상태로 고름 | `<엔티티의 소문자 이름>s in <상태>, <상태>` | 생애 주기 대상에만 쓰고, `in` 뒤에는 그 대상의 상태만 적습니다. 다른 열거의 값이면 읽지 못합니다(종료 코드 2) |
| 목록 | `<목록 필드> of <모음>` | 모음의 인스턴스마다 그 목록을 이어 붙입니다 |
| 경로 | `<변수>.<목록 필드>` | 한 인스턴스의 목록입니다 |

| 자리 | 쓸 수 있는 것 |
| --- | --- |
| `whenever`, `exactly when`, `between` | `always` 문장, `within`의 조건, `examples`의 `expect`, 함수의 `requires`에 씁니다. `between`은 `when` 칸과 함수의 `when` 갈래, 결정표의 칸에도 씁니다. `when` 칸의 `whenever`, `exactly when`과, 어휘의 정의와 효과와 `sum of`의 `where`에 쓴 셋은 오류입니다 |
| `when` 칸의 이름 | 대상 엔티티의 소문자 이름이 지금 다루는 인스턴스입니다 |
| `within`의 이름 | 문장에 적은 변수가 기점 사건의 인스턴스입니다 |
| `expect`의 이름 | 범위 파일의 인스턴스 이름을 그대로 씁니다. `.필드`를 바로 붙일 수 있는 것은 생애 주기 대상의 인스턴스(`o1.state`)뿐입니다. 다른 인스턴스는 `available(stock: stock of A)`처럼 찾아서 정의에 넘깁니다 |

맨 `or`와 소수는 없습니다. 둘 가운데 적어도 하나(둘 다여도 참)는 `either (<조건>) or (<조건>)`로, 곱하기는 `<식> times <식>`, 나누기는 `<식> divided by <식> rounded <방향> to <단위>`로 쓰고, 다른 연산과 섞을 때는 괄호로 묶습니다. 조건 안의 뺄셈은 음수가 되어도 되지만, 정의의 결과처럼 값을 담는 자리는 그 타입의 한계를 넘을 수 있으면 넘지 않는다는 근거를 `since`로 적습니다.

`since`는 검사기가 근거로 읽는 자리에만 적습니다. 다른 자리에 적으면 읽지 못합니다(종료 코드 2). 읽는 자리는 다섯입니다.

| 번호 | 읽는 자리 |
| --- | --- |
| 1 | 수를 담는 식 전체의 끝: 정의의 결과, `does`의 새 값, 내보내는 값, 함수나 결정표에 넘기는 수 |
| 2 | 거절할 수 있거나 `requires`가 있는 함수나 결정표의 부름 바로 뒤 |
| 3 | 수를 받는 함수나 결정표의 부름을 감싼 자리(넘기는 수들의 근거). 조건과 불변식에서도 읽습니다 |
| 4 | 리터럴이 아닌 수로 나누는 나눗셈과 나머지를 감싼 자리. 조건과 불변식에서도 읽습니다 |
| 5 | 부르는 함수나 결정표의 명제(`Half.I1`)를 근거로 들며 그 부름을 감싼 자리. 조건과 불변식에서도 읽습니다 |

열거 값과 예·아니오 값을 담는 자리(`does`의 새 값, 내보내는 값, 함수나 결정표에 넘기는 값)에는 그 값이 2, 3, 5의 부름일 때만 적습니다.

자주 쓰는 셈은 이렇게 적습니다. 나눗셈은 정확한 몫을 한 번만 `to` 뒤의 수의 배수로 맞춥니다. 방향은 `down`, `up`, `toward zero`, `half up`(반이면 0에서 먼 쪽), `half even`(반이면 짝수 쪽) 가운데 하나입니다. `down`은 작은 쪽입니다(-7을 2로 나누면 -4). `remainder of`는 늘 0 이상입니다(-7을 3으로 나눈 나머지는 2). 백분율은 곱하기를 먼저 합니다.

| 셈 | 쓰는 법 | `price`가 12345일 때 |
| --- | --- | --- |
| 짝수인가 | `(remainder of price by 2) equals 0` | 성립하지 않음(나머지 1) |
| 배수로 내림(100 단위) | `price divided by 1 rounded down to 100` | 12300 |
| 백분율(10퍼센트, 1 단위로 반올림) | `(price times 10) divided by 100 rounded half up to 1` | 1235 |
| 백분율(10퍼센트, 100 단위로 내림) | `(price times 10) divided by 100 rounded down to 100` | 1200 |

아래의 첫 상자는 `price` 자리에 12345를 넣어 표의 값을 확인한 것이고, 둘째 상자는 어휘의 정의로 적은 것입니다. 단위가 없는 셈을 단위가 있는 타입에 담을 때는 `as KRW`를 붙입니다.

```
  I11 (remainder of 12345 by 2) equals 1
      requires checked
  I12 (12345 divided by 1 rounded down to 100) equals 12300
      requires checked
  I13 ((12345 times 10) divided by 100 rounded half up to 1) equals 1235
      requires checked
  I14 ((12345 times 10) divided by 100 rounded down to 100) equals 1200
      requires checked
```

검사: 통과합니다(종료 코드 0).

```
define even_quantity(line) : yes or no
  is (remainder of line.quantity by 2) equals 0

define pair_floor(line) : Count
  is line.quantity divided by 1 rounded down to 2

define tenth_fee(line) : Money
  is ((line.quantity times 1250) as KRW) divided by 10 rounded half up to 1
```

검사: 통과합니다(종료 코드 0).

```
  I14 for every order in orders in AwaitingPayment, Paid:
      for every line in order.lines: available(stock: stock of line.sku) at least 0
      requires checked
```

검사: 통과합니다(종료 코드 0).

```
  I14 for every order in orders: order.state equals Paid or order.state equals Draft
      requires checked
```

검사: 읽지 못합니다(종료 코드 2). `식을 해석하지 못했습니다 (해석되지 않은 부분이 남음): 'for every order in orders: order.state equals Paid or order.state equals Draft', 토큰 11`

## 9. 예시와 증거

| 자리 | 꼴 | 메모 |
| --- | --- | --- |
| `examples` | `E1  trace: <사건>(<인스턴스>), <사건>(<인스턴스>, <값 이름>: <값>)` | 사람이 판별 질문에 답한 것만 옮겨 적습니다. `trace:` 뒤를 비우면 시작 상태를 봅니다 |
| 부속 절 | `expect: <조건>` | trace 뒤의 상태에서 평가합니다 |

`requires <증거>, <증거>`는 생애 주기 표 아래와 가정, 불변식, 기한의 문장마다 적습니다. 없으면 감사에서 미달입니다. 쉼표 앞이나 뒤에 증거의 이름이 없으면 읽지 못합니다.

| 문장 | 요구할 수 있는 증거 |
| --- | --- |
| `lifecycle` | `checked`, `tested` |
| `always`의 불변식 | `checked`, `tested` |
| `within`의 기한 | `checked`, `monitored` |
| 고정된 꼴의 가정 | `monitored` |
| `opaque` 가정 | `assumed`. 감사 표에 "충족"이 아니라 "신뢰"로 나옵니다 |
| 함수와 결정표의 `always` | `checked` |

`proved`는 프로토타입에 없어서 요구하면 감사가 실패합니다. 다섯 낱말(`proved`, `checked`, `tested`, `monitored`, `assumed`) 밖의 낱말은 `주의`가 나옵니다.

```
  E3  trace: Submit(o2), Cancel(o2)
      expect: o2.state equals Cancelled
```

검사: 통과합니다(종료 코드 0).

## 10. 함수와 결정표

입력에서 값 하나를 정하는 규칙은 기능과 따로 둔 파일에 적습니다. 상태도 사건도 없고, 같은 입력에는 늘 같은 값을 냅니다.

| 자리 | 함수 `function` | 결정표 `decision` |
| --- | --- | --- |
| 절 | `requires`, `gives`, `always`를 이 차례로 적습니다. 비면 `none`입니다 | `table`, `always`를 이 차례로 적습니다. `always`가 비면 `none`입니다 |
| 값 | `gives`에 식 하나, 또는 모두 `when <조건>: <식>` | 행의 마지막 칸 `result` |
| 조건 | `requires`는 입력이 지켜야 하는 조건입니다 | 머리 행에 살펴볼 식을, 칸에 `less than 5000`, `is one of …`, `between … inclusive`, 값 하나, `any` 가운데 하나를 적습니다 |
| 거절 | 첫 줄의 결과 타입 뒤에 `, refuses <사유>`, 갈래에 `when <조건>: refused <사유>` | 첫 줄은 같고, `result` 칸에 `refused <사유>` |

```
function Delivery(net: Won) : Won             uses Market  grammar: 2
unapproved

requires
  none
gives
  when net less than 10000: 3000
  when net at least 10000: 0
always
  I1  result at most 3000
      requires checked
  I2  whenever net at least 10000: result equals 0
      requires checked
```

검사: 통과합니다(종료 코드 0).

```
table
  | # | kind     | subtotal       | result                                     |
  | 1 | NoCoupon | any            | 0                                          |
  | 2 | Tenth    | any            | subtotal divided by 10 rounded down to 100 |
  | 3 | Flat     | less than 5000 | 0                                          |
  | 4 | Flat     | more than 5000 | 1000                                       |
```

검사: 실패합니다(종료 코드 1). `빈틈: 결정표 Discount 의 입력 (subtotal 5000, kind Flat) 에 맞는 행이 없습니다. 열거한 입력 가운데 맞는 행이 없는 입력은 1가지입니다. 그 밖의 경우를 뜻하는 행은 없습니다`

| 규칙 | 뜻 |
| --- | --- |
| 고르기 | 살펴볼 식이 하나이고 갈래가 다섯까지면 함수, 식이 둘 이상이거나 갈래가 다섯을 넘으면 결정표입니다. 거꾸로 쓰면 읽지 못합니다 |
| 빈틈과 겹침 | 범위의 `values` 줄이 연 값마다 갈래나 행이 정확히 하나 맞아야 합니다. "그 밖의 경우"는 없습니다. 열지 않은 값의 빈틈은 `check`가 알리지 않으므로 경계의 양쪽 값을 `values`에 적습니다 |
| 부르기 | `Delivery(net: total)`처럼 인자마다 이름을 붙입니다. 같은 폴더에서 같은 어휘를 쓰는 기능의 표와 `always`, 다른 함수와 결정표에서 부르고, 어휘의 정의에서는 부르지 못합니다. 자기 자신은 부르지 못하고, 자기 `always`에서도 같습니다. `requires`가 있거나 거절할 수 있는 단위는 부르는 자리가 좁습니다. 기능에서는 `when`이 `any`가 아닌 행의 `does`와 `emits` 칸에서만, 함수와 결정표에서는 그 부름이 값 전체인 `when` 갈래와 `result` 칸에서만 부르고, 그 부름 바로 뒤에 `since guard`를 적습니다. 그런 부름으로 열거 필드나 예·아니오 필드를 바꾸거나, 사건의 열거 값이나 예·아니오 값을 싣거나, 다른 단위의 열거 입력이나 예·아니오 입력에 줄 때도 적습니다(`Pick(ok: HasSome(n: box.n) since guard)`). 어느 단위를 부르든, 넘기는 수가 입력의 타입을 넘을 수 있으면 부름 바로 뒤나 넘기는 식에 근거를 적습니다(`Half(n: box.n - 1) since guard`, `Half(n: (box.n - 1) since guard)`). 함수와 결정표 안에서는 값(갈래의 값과 `result` 칸)의 맨 끝에만 적고(`Half(n: n - 1) since guard`), `requires`와 조건과 머리와 `always`에서는 한계를 넘지 않는 식을 넘깁니다(`Half(n: smaller of (n + 1) and 9)`) |
| 예·아니오를 내는 부름 | 조건의 자리(함수의 값과 `result` 칸도)에서는 `Gentle(weight: w) equals yes`로 견줍니다. 예·아니오 값을 담는 자리(`does`의 새 값, 내보내는 값, 다른 단위의 입력)에는 부름을 그대로 적습니다(`parcel.soft becomes Gentle(weight: parcel.weight)`). 어휘의 정의의 부름도 같습니다. 비교 같은 조건은 담지 못하므로 두 행으로 나누어 `yes`와 `no`를 적습니다 |
| 예시 | `E1  call: Delivery(net: 10000)`과 이어 쓴 줄 `expect: result equals 0`입니다 |
| 장부와 승인 | 장부(`.goethe-evidence.json`)는 기능, 함수, 결정표의 이름마다 하나씩 적습니다. 승인한 사람은 진술 옆의 `<파일 이름>.approval`에 해시를 남깁니다. 해시에는 부르는 함수와 결정표의 글도 들어가서, 그것만 고쳐도 `audit`이 실패합니다. 함수와 결정표의 `audit`은 `check`를 그 자리에서 다시 돌립니다 |

## 11. 검사기의 명령

`goethe-lang/prototype/`에서 `python3 goethe.py <명령> <인자>`로 부릅니다.

| 명령 | 꼴 | 하는 일 |
| --- | --- | --- |
| `check` | `check <기능>` | 닫힘 검사, 유한 범위 탐색, 행별 시나리오, 예시. 통과하면 `checked` 증거를 장부에 적습니다. 한 번도 견주지 않은 불변식과 명제는 빼고 알립니다 |
| `test` | `test <기능> --impl <구현.py>` | 구현을 별도 프로세스에서 돌려 진술과 대조합니다. 통과하면 `tested` 증거를 적습니다(`--walks`나 `--length`가 0이면 감사가 치지 않습니다). 견준 것이 0건이면 적지 않습니다. `--walks 2000`, `--length 60`, `--seed 0`이 기본이고, `--walks`와 `--length`는 그보다 크게 줄 수 없습니다(결정 245) |
| `questions` | `questions <기능>` | 진술을 한 군데씩 바꿔 사람이 답할 판별 질문을 뽑습니다 |
| `diff` | `diff <이전 기능> <새 기능>` | 두 진술의 의미 diff입니다. 보증이 약해지거나, 새 진술이 예시와 충돌하거나 자체 검사에 실패하면 종료 코드 1입니다 |
| `monitor` | `monitor <기능> <로그.jsonl>` | 운영 로그를 진술과 대조합니다. 위반이 없으면 로그가 시험한 문장에 `monitored` 증거를 적습니다 |
| `audit` | `audit <기능>` | 장부의 증거를 다시 돌려 확인하고 요구한 증거와 승인을 봅니다 |
| `expand` | `expand <기능>` | 검사기가 판정하는 펼친 꼴(행마다 조건, 갱신, 내보냄, 다음 상태)을 보입니다. `(changes)` 필드가 있는 기능은 맨 앞에 적지 않아도 정해지는 것 둘(적지 않은 `(changes)` 필드는 그대로, 범위에 적지 않아 0에서 시작하는 필드)을 한 번 적습니다. 파일은 고치지 않습니다 |
| `fmt` | `fmt <기능>` | 식을 표준형으로 바꿔 쓴 글을 찍습니다. 파일은 고치지 않습니다. 어휘와 범위 파일은 받지 않습니다 |

함수와 결정표 파일은 `monitor`를 뺀 모든 명령이 받습니다.

| 선택 | 붙는 명령 | 뜻 |
| --- | --- | --- |
| `--world <범위>` | 모두 | 범위 파일. 없으면 같은 폴더의 `small.world`입니다 |
| `--max-states <n>` | `check`, `test`, `questions`, `diff` | 탐색할 상태의 상한. 기본은 200000입니다. 걸리면 `check`와 `test`는 실패(1), `diff`는 종료 코드 2입니다. `questions`는 진술 자체의 탐색이 걸리면 2이고, 변이만 걸리면 그 변이를 따로 알리고 나머지 질문을 냅니다 |
| `--json` | 모두 | 결과를 JSON으로 찍습니다. 종료 코드는 같습니다(아래 3만 다릅니다) |

| 종료 코드 | 뜻 |
| --- | --- |
| 0 | 통과 |
| 1 | 실패. `diff`의 약화와 `audit`의 미달도 여기입니다 |
| 2 | 파일이나 식을 읽지 못했거나 평가하지 못했습니다. 인자 오류도 여기입니다 |
| 3 | 검사기가 메시지를 달지 못한 예외입니다. `--json`에서만 나옵니다. 사람용 출력은 Traceback이고 종료 코드가 1이라 실패와 구별되지 않습니다 |

## 12. 검사기가 보지 않는 것

설계에는 있지만 지금 검사기가 확인하지 않는 규칙입니다. 지켜서 쓰지만 검사를 통과했다고 지켰다는 뜻은 아닙니다.

| 규칙 | 지금 검사기 |
| --- | --- |
| 절은 4절의 차례대로 나옵니다 | 차례를 보지 않습니다. 강제할지는 결정을 기다립니다 |
| 양화는 두 겹까지입니다 | 세 겹도 받습니다 |
| 기능 본문은 60줄 안팎이고 100줄을 넘기지 않습니다 | 줄 수를 세지 않습니다 |
| 문장 번호의 글자는 절을 따릅니다(가정은 `A`, 타이머는 `T`, 불변식은 `I`) | 문장은 대문자 하나와 숫자이기만 하면 받고, 타이머의 번호는 낱말이면 무엇이든 받습니다 |

아래는 기능 파일과 그 어휘, 범위 파일에서 검사기가 오류도 `주의`도 없이 넘기는 것입니다. 함수와 결정표 파일에서는 `given`과 따로 적은 `since`를 모두 읽지 못합니다(종료 코드 2). 쓴 사람의 뜻과 다르게 읽혀도 알려 주지 않으므로 직접 확인합니다.

| 쓴 것 | 검사기가 하는 일 |
| --- | --- |
| 탐색이 한 번도 계산하지 않은 식(앞의 조건이 늘 거짓인 `whenever`의 뒤 따위)의, 값에 따라 갈리는 잘못. 0으로 나누기, 적힌 이름 가운데 일부만 그 엔티티에 있는 이름 타입의 필드로 찾는 조회 따위입니다. 어떤 값에서도 읽지 못하는 식(모르는 이름, 없는 필드와 정의, 개체와 그 이름을 바꿔 쓴 것, 기능이 쓰는 식에서 다른 엔티티의 이름으로 찾는 조회)은 계산하지 않아도 오류입니다. 적힌 이름이 하나도 그 엔티티에 없는 조회도 기능이 쓰는 식에서는 그렇고, 고칠 범위의 줄을 가리킵니다 | 받습니다. 탐색이 닿은 값에서만 봅니다 |
| 이 기능이 쓰지 않는 정의와 내보내지 않는 사건의 효과가 찾는 이름이 범위에 없거나 다른 엔티티의 것(`shelf of line.item`, `shelf of basket.id`) | 받습니다. 쓰지 않는 선언의 답은 이 범위에 어떤 이름이 있는지에 달리지 않습니다. 찾는 이름의 오타도 그 선언을 쓰는 기능에서만 봅니다. 없는 필드나 종류가 어긋난 식은 쓰지 않는 선언에서도 오류입니다 |
| 부르는 단위의 명제를 든 근거(`Half(n: box.n) since Half.I1`)가 거짓이 되는 값에 탐색이 닿지 않음 | 받습니다. 어느 칸에서나 탐색이 닿은 값에서만 봅니다(거짓이면 실패) |
| 폴더에 없는 이름을 든 근거(`since Ghost.I1`) | 받습니다. 다른 폴더의 기능일 수 있어 어느 칸에서도 보지 않습니다 |
| `opaque` 가정의 `if broken`이 내보내는 선언하지 않은 사건(`emit Nope`) | 받습니다. `check`는 `emit <사건>`의 사건을 `emitted`의 사건이 쓰였는지 셀 때만 씁니다 |
