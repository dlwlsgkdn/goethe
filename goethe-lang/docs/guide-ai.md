# Goethe 작성 지침: AI를 위한 문서

Goethe 기능 진술과 그 구현을 작성하는 AI에게 그대로 주는 작업 지침이다. 사람의 요청을 받아 진술을 쓰고, 검사를 돌리고, 구현을 만들고, 사람에게 보고하는 일을 다룬다.

지침은 지금 돌아가는 프로토타입(`prototype/goethe.py`)에 맞춰져 있다. 프로토타입이 받지 않는 구문은 쓰지 않는다.

## 1. 네가 하는 일과 그 이유

사람은 코드를 읽지 않는다. 사람은 네가 쓴 진술을 읽고, 그것이 자기 의도와 같은지 판정한다. 그 판정이 이 체계에서 기계가 대신할 수 없는 유일한 고리다. 네 일은 그 판정을 쉽고 정확하게 만드는 것이다. 언어의 대원칙은 하나다. 진술은 읽히는 만큼 말하고, 말하는 만큼 읽혀야 한다(`principles.md`). 사람이 약속으로 읽을 것은 검사기가 보는 자리에 적고, 검사기가 보지 않는 것은 그렇다고 드러낸다.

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
| 어휘 파일, 범위 파일 | 초안을 쓴다. 두 파일의 꼴은 5절의 필드의 값의 표와 그 아래 문단에 있고, 자세한 규칙은 언어 안내서 2장(`language/02-vocabulary.md`)과 3장(`language/03-world.md`)에 있다. 더하거나 바꾸거나 지울 문장마다 사람에게 확정을 요청하고(9절의 보고), 사람이 확정한 문장만 파일에 옮겨 적는다. 확정받지 않은 문장은 파일에 넣지 않는다. 새 어휘와 범위의 확정은 3절 9번의 보고를 기다리지 않고 따로 먼저 청한다. |
| 승인 기록(`<기능>.approval`) | 만들거나 고치지 않는다. 승인 기록은 사람이 쓴다. |
| 증거 장부(`.goethe-evidence.json`) | 손으로 고치지 않는다. 장부는 명령이 쓴다. 장부는 기능, 함수, 결정표의 이름마다 기록하므로, 같은 폴더에서 같은 이름의 사본에 명령을 돌리지 않는다. |
| 구현 코드 | 쓴다. |

진술을 고치면 `approved:` 줄을 `unapproved`로 되돌린다. 승인은 고치기 전의 진술에 대한 것이다.

## 3. 작업 순서

1. 사람의 요청과 어휘 파일, 범위 파일을 읽는다. 이 기능이 받는 사건과 내보내는 사건을 나열한다. 어휘나 범위에 이 기능에 필요한 것이 없으면(새 도메인이면 둘 다) 그 초안을 쓴다(2절. 두 파일의 꼴은 5절과 언어 안내서 2장, 3장). 초안을 냈으면 사람의 확정을 받은 뒤에 3번으로 간다.
2. 요청이 말하지 않은 경우를 찾는다. 상태와 사건의 조합을 표로 펼치면 드러난다. 추측으로 채울 수 없는 칸은 질문으로 남긴다.
3. 기능 파일을 쓴다. 4절의 형식을 따른다.
4. `python3 goethe.py check <기능>`을 실행한다. 통과할 때까지 8절에 따라 고친다.
5. 구현을 쓴다. 7절의 계약을 따른다.
6. `python3 goethe.py test <기능> --impl <구현>`을 실행한다. 실패하면 구현을 고친다.
7. `python3 goethe.py questions <기능>`을 실행해 사람이 답할 질문을 뽑는다.
8. `python3 goethe.py audit <기능>`을 실행한다.
9. 9절의 형식으로 사람에게 보고한다.

진술을 고쳤다면 4번부터 다시 한다. 진술이 바뀌면(승인 줄만 고쳐도) 이전에 쌓은 증거는 모두 무효가 된다. 부르는 함수나 결정표를 고쳐도 같고, 그 파일의 승인 줄만 고친 것은 들지 않는다(결정 329).

`audit`는 장부를 믿지 않고, 장부에 적힌 실행으로 `check`, `test`, `monitor`를 다시 돌려 확인한다. 위반을 본 `monitor`의 로그도(위반을 보고 멈춘 것도, 결정 469) 다시 대조하므로, 위반이 관측된 문장은 다른 로그로 충족되지 않는다. 끝까지 다시 대조하지 못하고 멈춘 로그가 있어도 감사가 실패한다(결정 466). 로그는 파일로 준다. 파이프는 받지 않고(결정 471), `/dev/stdin < 파일`로 돌려 넣은 로그는 감사가 다시 읽지 못해 그 증거가 무효다(결정 470). 감사는 기본 크기로 돌린 기능의 `test`만 `tested`로 친다. `--walks`나 `--length`로 줄인 `test`는 통과해도 치지 않고, 앞서 남긴 `test`의 기록을 덮어쓴다(결정 475). 장부(`.goethe-evidence.json`)와 승인 기록(`<기능>.approval`)은 손으로 쓰지 않는다. 승인 기록은 사람이 쓰며, 기록이 있는데 승인 뒤에 진술이나 어휘, 범위, 부르는 함수나 결정표가 바뀌었으면 감사가 실패한다. 함수와 결정표의 장부와 승인 기록(`<단위>.approval`)도 같다. 다만 그 `audit`은 `check`를 그 자리에서 다시 돌려, 장부가 비어 있어도 `checked`를 충족한 것으로 본다.

## 4. 기능 파일의 형식

```
feature <이름>                                   uses <어휘 이름>  grammar: 2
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
  | # | in     | on             | when             | next   | does                                  | emits                                                       |
  | 1 | <상태> | <사건>         | <조건>           | <상태> | order.<필드> increases by 1 since guard | for every line in order.lines: <사건>(line: line), <사건>() |
  | 2 | <상태> | <사건>         | not (<조건>)     | <상태> | nothing                               | <사건>(<값 이름>: <식>)                                     |
  | 3 | <상태> | <사건>         | any              | <상태> | order.<필드> becomes <값>             | nothing                                                     |
  | 4 | <상태> | <사건>, <사건> | ignored |
  | 5 | <상태> | <사건>         | impossible since A1, I2 |
  | 6 | <상태> | <사건>         | handled by <다른 기능> |
  requires checked, tested

always
  I1  <조건식>
      given <다른 기능>.<문장 번호>
      requires checked, tested

within
  L1  within <n> <단위> of <사건>(order): <조건식>
      requires checked, monitored

delegated
  D1  <구현이 정해도 되는 것>: <그 한계>

outside
  O1  <이 언어가 진술하지 않는 요구>: <그것을 다루는 곳>

examples
  E1  trace: <사건>(<인스턴스>), <사건>(<인스턴스>, <값 이름>: <값>)
      expect: <조건식>
```

형식의 규칙은 다음과 같다. 어기면 검사기가 파일을 읽지 못하거나(종료 코드 2) 검사가 실패한다(종료 코드 1). 다만 다음처럼 어겨도 검사기가 알리지 않는 것이 있으므로 스스로 지킨다: 문장 번호의 글자(대문자면 무엇이든 받음), 문장 안의 `--`(그 뒤를 주석으로 버림), 다른 기능이나 폴더에 없는 단위의 문장을 든 `given`과 식의 `since`(그 이름과 문장이 있는지 보지 않음).

- 첫 줄은 `feature <이름> uses <어휘> grammar: 2`다. 어휘의 머리줄에도 표지를 적는다(`vocabulary <이름> owner: human grammar: 2`). 이 두 줄은 파일마다 한 번만 적는다(둘째 줄은 `feature-header`, `vocabulary-form`). 승인 줄도 하나다. `approved: <누가>, <무엇>`이나 `unapproved` 가운데 하나만 적고, `approved`의 콜론을 빼지 않는다(`approval-line`, 결정 371). 줄을 빠뜨리거나, `approved:` 뒤를 비우거나, `unapproved` 뒤에 글을 덧붙여도 같은 오류다(결정 385, 387). 범위 파일은 기능의 꼴로 읽는다. 표지가 없는 옛 꼴의 파일은 오류(`grammar-form`)이고, 옛 꼴로 쓴 진술은 `tools/migrate_stage1.py`로 옮긴 뒤 바뀐 문장마다 사람의 확정을 받는다.
- 절의 이름은 줄의 맨 앞에서 시작한다. 절의 내용은 들여쓴다. 절의 머리 줄에는 절 이름만 적는다(`lifecycle`의 대상과 `resting:`, `reactions`의 엔티티는 적는다). 다른 글은 오류다(`section-text`. `reactions`의 머리는 `row-form`). 같은 절은 두 번 적지 않는다(`section-twice`).
- `examples`를 뺀 일곱 절은 모두 있어야 한다. 예전의 `policy` 절은 더 쓰지 않는다(`none`만 적어도 `policy-unsupported`). 내용이 없으면 `none`이라고 적는다. 다만 표(`lifecycle`이나 `reactions`)는 비우지 못하고 `none`도 받지 않는다. 머리만 둔 절(`section-empty`)과 문장이 있는 절에 함께 적은 `none`, 거듭 적은 `none`(둘 다 `section-none`)은 오류다(결정 361, 371, 387). 다만 `observes`에는 `received :`, `emitted :`, `state :`와 `timer`로 시작하는 줄만 적고, 맨 `none`은 오류다(`observes-line`). 같은 줄을 두 번 적어도 오류다(`observes-twice`). 어휘에 없는 `emitted` 사건과 `emitted`에 없는 사건을 내보내는 `if broken`은 주의만 난다(`emitted-undeclared`, `broken-unlisted`. `opaque` 가정의 `if broken`은 주의도 나지 않는다). `state` 줄에는 이 기능이 바꾸는 필드(대상의 상태 필드와, 표의 `does`나 내보내는 사건의 효과가 바꾸는 `(changes)` 필드)를 적고, 없으면 `state : none`을 적는다. 바꾸는 필드를 하나라도 빠뜨리거나 `state` 줄을 통째로 빼면 오류(`state-missing`)이고, 바꾸지 않는 필드를 더 적은 것은 받고, `test`가 그 필드를 범위의 값 그대로인지 견준다(결정 398, 400, 429). 그래서 이미 적힌 필드를 빼면 `diff`가 약화(`state-field-removed`)로 알린다(결정 433). `test`를 통과시키려고 빼지 않는다. `observes`의 `emitted` 줄에는 `none`이나 `nothing`을 적지 않는다. 그 줄의 낱말은 사건 이름으로 읽히므로, 내보내는 사건이 없으면 `emitted` 줄을 뺀다(`emitted-none`). `received`, `emitted`, `state`의 콜론 뒤를 비우면 읽을 때의 오류다(`observes-empty`, 결정 256, 439). `state` 줄의 `none`은 줄 전체가 `none`일 때만 쓴다. 바꾸는 필드가 있으면 `none`을 빼고 `<엔티티>.<필드>`만 적는다(`none`을 다른 이름과 섞으면 `state-undeclared`, 결정 266).
- 문장은 대문자 하나와 숫자로 된 번호로 시작한다. 가정은 `A`, 타이머는 `T`, 불변식은 `I`, 기한은 `L`, 위임은 `D`, 관할 밖은 `O`, 예시는 `E`를 쓴다. 한 기능에 같은 번호를 두 번 쓰면 오류다(`duplicate-statement-id`).
- 문장이 길면 다음 줄로 이어 쓴다. `opaque` 가정, `delegated`, `outside`에서는 이어 쓴 줄이 `A3: <글>`, `d2. <글>`, `O2`(뒤에 글 없음), `d2  <글>`(소문자 번호 뒤에 빈칸 둘)처럼 문장 번호의 꼴로 시작하면 오류다(`no-statement-id`, 결정 502). 다음 문장이면 `A3  <글>`로 적고, 설명이면 줄을 바꿔 적는다. 이어 쓴 줄이 `if broken`, `requires`, `given`, `expect`, `since`로 시작하면 그 문장의 부속 절로 읽힌다. `if`와 `broken` 사이는 빈칸 하나다. 둘이나 탭이면 오류다(결정 496). 읽지 않는 자리에 적으면 오류(`clause-unread`)다. `if broken`은 가정에만, `given`은 불변식에만, `expect`는 예시에만, `requires`는 가정·불변식·기한에만 적고, `since`는 어느 문장 아래에도 따로 적지 않는다. 한 문장에 같은 부속 절을 두 번 적어도 오류(`given-twice`, `clause-twice`)다(결정 336, 361).
- `lifecycle`의 행은 한 줄에 하나다. 처리로 끝나는 행은 칸이 7개(`#`, `in`, `on`, `when`, `next`, `does`, `emits`)이고, `ignored`, `impossible since …`, `handled by …`로 끝나는 행은 4개다. 줄을 나누지 않는다. `#` 칸의 번호는 1 이상의 정수이고(비우거나 `0`, `1a`처럼 적으면 `row-form`) 표 안에서 겹치지 않는다(`duplicate-row-id`). 번호의 차례는 보지 않는다. 표의 줄은 머리 행까지 모두 세로 막대 하나로 열고 하나로 닫는다(`row-form`. 여는 막대가 없으면 `lifecycle-line`. 결정표의 줄도 같고 어기면 `decision-form`이다, 결정 432). 조건이 없으면 `when` 칸에 `any`를 적는다(6칸 행과 `when` 칸의 `always`는 오류, `row-form`). 상태 필드가 없는 기능은 `lifecycle` 대신 `reactions <이름>` 표(칸 `#`, `on`, `when`, `does`, `emits`)를 쓴다(`docs/proposals/goethe-2-examples/dispenser/`). 표의 머리 행도 칸의 이름을 이 차례로 적는다(`| # | in | on | when | next | does | emits |`, `| # | on | when | does | emits |`. 다르면 `row-form`). 머리 행은 첫 행 위에 적는다(없거나 행 뒤에 있으면 `row-form`).
- `does` 칸에는 `nothing`이나, 대상의 `(changes)` 필드의 갱신(`<경로> becomes <식>`, `<경로> increases by <식>`, `<경로> decreases by <식>`)을 `;`로 나열한다. 바꿀 수 있는 것은 수, 열거, 예·아니오 필드뿐이다. 다른 엔티티를 가리키는 필드, 이름 필드, 목록은 `(changes)`를 붙여도 아직 바꾸지 못한다(`row-update`. 결정 177). 한 행의 식(`when`, `does`, `emits`)은 모두 사건이 오기 전의 값을 읽는다. 그 걸음에서 깨진 가정의 `if broken` 사건도 `count of`에 아직 들지 않는다(결정 333). `emits` 칸에는 `nothing`이나 사건을 쉼표로 나열하고, 사건이 싣는 값에는 이름을 붙이며 행의 대상은 적지 않는다(`ChangeGiven(amount: <식>)`, 값이 없으면 `OrderConfirmed()`. 대상을 다시 적으면 `row-emit`. 결정 396). `for every other in orders: <사건>(order: other)`처럼 대상 엔티티의 다른 인스턴스를 적으면, 그 인자가 선언의 몇째이든 그 인스턴스의 사건이다(`count of`도 그것에 센다. 결정 485). 그 자리에 목록의 항목을 적으면 이름이 없어 누구의 사건인지 정해지지 않으므로 `row-emit` 오류다(결정 492). 목록의 항목마다 내보낼 때는 `for every line in order.lines: <사건>(line: line)`로 쓴다(`per line`은 없다). `for every`는 바로 뒤의 사건 하나를 덮는다.
- `--` 뒤는 주석이다. 문장 안에 `--`를 쓰지 않는다.
- 고정된 꼴의 모든 가정과 타이머에 `if broken`을 적는다. 동작은 `drop`과 `emit <사건>`을 쉼표로 나열한 것뿐이고, 다른 낱말은 오류다. `emit` 뒤에는 사건의 이름만 적는다. 표의 `emits` 칸처럼 괄호를 붙이면(`emit Alarm()`) `broken-action` 오류다(결정 457). 효과(`effect:`)가 있는 사건은 표의 행의 `emits`에서만 내보내므로 여기에 적으면 오류다(`row-emit`, 결정 426). 경보에는 효과가 없는 사건을 따로 두고, 상태를 바꾸는 효과는 행이 내보내는 사건에 적는다. `opaque` 가정에는 `emit <사건>`만 적고, 할 일이 없으면 줄을 뺀다(어느 사건이 가정을 깬 것인지 정해지지 않아 버릴 것이 없다. `drop`이나 다른 글은 `broken-action` 오류다. `if broken` 줄 밖에 따로 적은 `drop`이나 `emit <사건>`도 같다. 결정 363, 371, 387). `if broken`은 늘 가정의 다음 줄에 적는다. 같은 줄에 적으면 `assumption-form` 오류이고, `opaque:`의 설명에 쓴 `if broken:`도 그렇다(설명이면 콜론을 뺀다. 결정 493). 그 가정이 깨졌는지는 기계가 알 수 없으므로, 적은 경보가 언제 나와야 하는지는 `check`도 `monitor`도 판정하지 않는다(7절의 `handled by` 항목, 결정 474). 쉼표 곁의 빈 항목도 오류다. `drop`이 있으면 깨진 사건을 버리고 적은 사건만 내보낸다. `drop`이 없으면 깨진 사건도 표대로 처리하면서 적은 사건을 함께 내보낸다. 버린 사건은 `at most <n> in total`의 셈에도 `count of`에도 들지 않는다. 어느 받은 사건이 셈에 드는지는 5절의 `count of` 항목의 표를 따른다.
- `observes`의 `received`와 `emitted`에는 사건의 이름만 적는다. 괄호나 `;`이 붙은 글(`Alarm()`), 숫자로 시작하는 글, 한글 이름은 `observes-line` 오류다. 어휘의 `event` 줄의 이름도 같은 꼴이다: 영문자나 `_`로 시작하고 영문자, 숫자, `_`로 이어진다(결정 457). 가정과 타이머의 콜론 앞에는 `observes`의 `received`에 적은 사건만 쓰고, `only after` 뒤에는 `received`나 `emitted`에 적은 사건을 쓴다. `at most`는 이 기능이 받은 것만 센다. 이 기능이 같은 사건을 내보내기도 하면 내보낸 것은 세지 않는다(결정 489). 그 밖의 이름과 콜론 앞의 빈 항목은 읽을 때의 오류다(`assumption-event`, 결정 264). 콜론 앞에 같은 이름을 겹쳐 적으면(`Resume, Resume`) 판정은 그대로이고, 그 사건이 한 번 일어날 때마다 적은 수만큼 `at most`의 셈에 들어간다는 읽을 때의 주의(`assumption-twice`, 결정 276)가 난다. 그렇게 셀 뜻이 아니면 한 번만 적는다. 한 사건을 가정이나 타이머 여럿이 제약하면 검사기는 모두 함께 적용한다. 그 사건은 모두가 지켜질 때만 일어나고, 하나라도 깨지면 가정을 깬 사건이다. 그런 문장들의 `if broken`은 모두 `drop`을 적거나 모두 적지 않는다. 섞이면 함께 깨졌을 때 사건을 버릴지 표대로 처리할지 정할 수 없어서 오류(`broken-conflict`)다. `within`의 기한은 단위 `seconds`, `minutes`, `hours`, `days`, `weeks`로 쓰되 수가 1이어도 복수로 쓰고(`within 1 minutes`), 기한의 초를 나머지 없이 나누는 가장 큰 단위로 쓴 표준형만 받으며(259200초는 `within 3 days`, 0초는 `within 0 seconds`), 표준형이 아니거나 단수로 쓰면 오류(`within-unit`)다.

요구할 수 있는 증거는 문장의 종류에 따라 정해져 있다. 그 밖의 조합은 감사에서 영원히 미달로 남는다.

| 문장 | 요구할 수 있는 증거 |
| --- | --- |
| `lifecycle` | `checked`, `tested` |
| `always`의 불변식 | `checked`, `tested` |
| `within`의 기한 | `checked`, `monitored` |
| 고정된 꼴의 가정 | `monitored` |
| `opaque` 가정 | `assumed` |

`proved`는 프로토타입에 없다. 사람이 요구하지 않았다면 쓰지 않는다.

문장마다 `requires`를 적는다. `requires`가 없는 문장은 감사에서 미달이다. 증거의 이름이 빠진 쉼표(`requires checked,`)와 이름이 없는 `requires`, 붙여 쓴 `requireschecked`는 읽을 때의 오류다(`requires-blank`, 결정 371, 387, 451). `assumed`는 증거가 아니어서 감사 표에 "충족"이 아니라 "신뢰"로 나오고, `opaque` 가정이 아닌 문장에 적으면 미달이다. `check`는 한 번도 견주지 않은 `always`와 `within`의 문장(`for every`로 볼 것이 없거나 `whenever`의 조건이 늘 거짓이거나, 범위의 끝에서 끊은 탐색에서 기점 사건이 일어나지 않음. 함수와 결정표는 값을 내는 입력에서만 본다)에 `checked`를 남기지 않고 `주의`로 알린다. `test`는 탐색과 무작위 실행 어디에서도 견주지 않은 불변식과 명제에 `tested`를 남기지 않고, `monitor`는 기한이 되었어도 조건을 견주지 않은 기한에 `monitored`를 남기지 않는다. `test`는 무작위 실행이 지난 상태나 예시의 입력에서 성립하지 않은 불변식과 명제에도 `tested`를 남기지 않고 알린다(`statement-unheld`, 결정 454. 탐색에서 성립했고 가정이나 타이머를 깬 사건이 있어야만 깨지는 불변식은 세지 않는다). 그 증거를 요구한 문장은 감사에서 미달이다(`statement-uncompared`, `statement-unexercised`, 결정 450, 452). 함수와 결정표의 `check`도 범위가 열지 않은 예시의 입력에서 성립하지 않는 명제를 알리지만, 이때 판정과 `checked`는 그대로다(`statement-unheld-example`, 결정 455).

함수 파일과 결정표 파일도 `.goethe`이고, `monitor` 말고는 기능과 같은 명령을 받는다. 함수는 같은 입력에 늘 같은 값을 내는 계산이고, 결정표는 살펴볼 식의 조합마다 값을 정하는 표다(제안 문서 6절, 7절). 꼴은 다음과 같다.

```
function <이름>(<입력>: <타입>, …) : <결과 타입>, refuses <사유>     uses <어휘 이름>  grammar: 2
unapproved

requires
  <입력에 대한 조건식>
gives
  when <조건식>: <식>
  when <조건식>: refused <사유>
  when <조건식>: <식> since guard
always
  I1  <조건식>
      requires checked

decision <이름>(<입력>: <타입>, …) : <결과 타입>, refuses <사유>     uses <어휘 이름>  grammar: 2
unapproved

table
  | # | <살펴볼 식> | <살펴볼 식> | result           |
  | 1 | <칸>        | any         | <식>             |
  | 2 | <칸>        | <칸>        | <식> since guard |
always
  I1  <조건식>
      requires checked
```

- 함수의 절은 `requires`, `gives`, `always`, 결정표의 절은 `table`, `always`이고 이 차례로 하나씩 적는다. `requires`와 `always`는 내용이 없으면 `none`을 적는다. `gives`와 `table`은 비우지 못하고 `none`도 받지 않는다. 입력은 하나 이상이고, 입력과 결과의 타입은 어휘의 수 타입, 이름 붙은 열거 타입과 예·아니오 타입, `yes or no`다. `always`의 명제에는 `requires checked`만 적는다. 맨 끝에 절 `examples`를 둘 수 있다. 예시는 `E1  call: Discount(subtotal: 50000, kind: Rate)`와 이어 쓴 줄 `expect: result equals 5000`(거절이면 `expect: refused <사유>`)이고, 사람이 판별 질문에 답한 기록이므로 네가 지어 쓰지 않는다.
- 함수의 `gives`는 갈래 없는 식 하나이거나 모두 `when <조건식>: <값>` 갈래다. 결정표의 칸은 `<비교> <항>`, `is one of <값>, …`, `between <항> and <항> inclusive`, 값 하나, `any` 가운데 하나다. `any`는 그 식을 보지 않는다는 말이라, 열거 값의 이름으로 `yes`, `no`처럼 쓰지 못한다(`vocab-head`, 필드에 바로 적은 `one of`이면 `vocab-line`. 결정 196, 500). 갈래와 행은 서로 겹치지 않고 모든 입력을 덮어야 하며, "그 밖의 경우"는 없다. 범위에 `values` 줄이 없는 예·아니오와 열거 타입의 입력은 선언된 전체로 연다. 수 타입의 입력은 범위 파일에 `values <타입>: <값>, …` 줄로 열 값을 적어야 한다(없으면 `function-values`, `decision-values`).
- 어느 쪽으로 쓰는지는 정해져 있다. 함수의 갈래가 살피는 식이 둘 이상이거나 갈래가 다섯을 넘으면 결정표로 쓰고(`function-choice`), 식 하나만 살피고 행이 다섯 이하인 결정표는 함수의 `when` 갈래로 쓴다(`decision-choice`). 살피는 식은 비교, `is one of`, `between`의 왼쪽 식이다. 예·아니오 값도 `equals yes`나 `equals no`로 견준 왼쪽 식으로 센다. 리터럴과 열거 값, `yes`, `no`는 세지 않고(`0 equals n`은 `n`을 센다), 견줄 대상을 왼쪽에 둔다.
- 거절은 머리줄의 `refuses <사유>`와, 함수의 갈래 `when <조건식>: refused <사유>`나 결정표의 `result` 칸 `refused <사유>`로 적는다(결정 304). 거절이 있고 살피는 식이 둘 이상인 규칙도 선택 규칙대로 결정표로 쓰고 거절은 그 행의 `result` 칸에 적는다. 머리줄과 갈래나 칸의 사유가 어긋나면 `function-refuses`, `decision-refuses`다.
- 결과가 `yes or no`인 함수의 값과 결정표의 `result` 칸에는 `yes`나 `no`를 그대로 적거나 조건(비교, 술어, `and`, `not`, `either … or`)을 적는다(결정 303). 부르는 쪽은 조건의 자리에서 그 부름을 `Big(n: n) equals yes`나 `Big(n: n) equals no`로 견준다(맨 부름 `when Big(n: n)`은 `expr-kind`. 결정 260. 다른 함수의 값이나 결정표의 `result` 칸도 조건의 자리다). 예·아니오 값을 담는 자리에는 부름이 값의 전부이면 견주지 않고 그대로 적는다(함수와 결정표는 결정 421, 어휘의 정의는 결정 425): 필드의 새 값(`box.full becomes Big(n: box.n)`), 내보내는 사건의 값(`Said(ok: Big(n: box.n))`), 다른 함수와 결정표의 예·아니오 입력(`Rate(ok: Big(n: box.n))`). 조건(비교, 술어, `and`, `not`, `either … or`)은 그 자리들에 담지 못한다(`expr-kind`). 성립하는 경우와 아닌 경우를 두 행(함수는 두 갈래, 문장은 두 문장)으로 나누어 `yes`와 `no`를 적는다. 결정표의 머리에 예·아니오 식이나 예·아니오를 내는 부름을 두면 그 열의 칸에는 `yes`, `no`, `any`만 적는다(칸의 `yes`는 `equals yes`로 읽음. 결정 302).
- `since guard`는 함수의 `when` 갈래의 값과 결정표의 `result` 칸의 맨 끝에 하나만 적고, 그 갈래의 조건이나 그 행의 칸 모두를 가리킨다. 함수의 갈래 조건과 결정표의 머리에는 `since`를 적지 못하므로, 0이 될 수 있는 수로 나누려면 나누는 수를 0이 될 수 없는 타입의 입력으로 받거나 `larger of <식> and 1`처럼 0이 되지 않는 식으로 적는다. 값이 부르는 함수나 결정표의 `always`의 명제가 근거이면 값의 맨 끝에 `since Discount.I1`처럼 단위의 이름과 명제의 번호로 인용한다(여럿은 쉼표로 잇는다). 갈래의 조건이나 행의 칸도 함께 있어야 담기면 `since guard, Discount.I1`처럼 `guard`를 더한다(차례는 상관없음). 기능 표의 `does`와 `emits` 칸에서도 그 식이 바로 부르는 단위의 명제를 이렇게 인용하고, 자기 문장(`I1`)과 `guard`를 함께 적을 수 있다. 그 단위에 없는 명제나 그 식이 부르지 않는 단위의 명제는 기능의 어느 자리(행의 칸, 불변식, 기한, 예시, 어휘의 정의)에서나 `since-unknown`이다(결정 402, 413. 함수와 결정표에서는 읽을 때의 오류 `function-form`, `decision-form`). 다만 부르지 않는 단위의 명제를 든 `since`가 5절의 읽는 자리 (1)부터 (4)까지에 있지 않으면(예: 수 입력이 없고 거절하지도 않는 단위의 부름을 감싼 불변식의 식) (5)도 아니므로 읽을 때의 오류 `since-unread`가 먼저 난다. 인용한 명제가 부르는 쪽이 그 단위에 넘기는 인자에서 거짓이면 `cited-false`다. 기능에서는 행의 `does`와 `emits`뿐 아니라 `when`, 불변식, 기한, 예시에서도 같다(결정 407). 탐색이 닿은 값에서만 보므로 앞의 조건이 거짓이라 계산하지 않은 부름의 근거는 보지 않는다. 폴더에 없는 이름(`since Ghost.I1`)은 어디서도 보지 않으므로(결정 408) 스스로 확인한다. 이 인용을 쓴 단위를 부르는 파일의 범위는 그 단위의 입력 타입의 값(`values`)도 열어야 한다(아니면 `callee-basis`). 값에 `since`를 적은 함수의 `requires`는 범위가 열지 않은 입력에서도 값이 정해져야 한다. 부른 함수의 빈틈에 닿으면 어느 근거를 들었든 오류다(`function-negative`, 결정 322). 다만 입력의 선언된 전체가 200000가지를 넘으면 명제를 인용한 값에서는 이 빈틈을 보지 못한다.
- 기능과 함수와 결정표는 같은 폴더에서 같은 어휘를 쓰는 함수와 결정표를 `Half(n: n)`처럼 부른다. `requires`가 있는 함수는 부르는 쪽이 근거를 보이고(`requires-since`. 함수와 결정표 안에서는 그 부름이 값 전체인 갈래나 칸의 끝의 `since guard`나 `since guard, Half.I1`, 기능에서는 부름을 바로 감싼 `since guard`나 `since guard, I1`), 거절할 수 있는 함수와 결정표는 그 부름에 `since guard`를 붙여 거절 갈래나 칸에 닿지 않음을 보일 때만 부른다(`function-call`). 그런 단위를 바로 불러 열거 필드나 예·아니오 필드를 바꾸거나, 사건의 열거 값이나 예·아니오 값을 싣거나, 다른 단위의 열거 입력이나 예·아니오 입력에 줄 때도 같다(`box.level becomes Pick(n: box.n) since guard`, `box.full becomes Filled(n: box.n) since guard`, `Said(ok: Filled(n: box.n) since guard)`, `Rate(ok: Filled(n: box.n) since guard)`. 결정 395, 401, 406, 414). 둘 다 부르는 자리가 좁다. 기능에서는 `when`이 `any`가 아닌 행의 `does`와 `emits` 칸에서만, 함수와 결정표에서는 그 부름이 값 전체인 `when` 갈래와 `result` 칸에서만 부른다. 자기 자신은 부르지 못한다. 자기 `always`에서도, 다른 함수나 결정표를 돌아 부르는 것도 같다(`function-form`, `decision-form`). 부르는 쪽의 `check`는 부른 단위의 담는 자리와 근거도 보고, 부름이 든 값은 결과의 종류와 상관없이 부른 단위의 검사에 기댄다고 적는다.

## 5. 조건식의 문법

```
조건   := for every <변수> in <모음>: <조건> | for some <변수> in <모음>: <조건>
        | whenever <낱조건>: <낱조건>
        | <낱조건> exactly when <낱조건>
        | either <묶음> or <묶음> | <곱>
곱     := <비교> | <묶음> | <묶음> and <묶음> and ...
낱조건 := <비교> | <묶음> | for every <변수> in <모음>: <조건> | for some <변수> in <모음>: <조건>
묶음   := ( <조건> ) | not <묶음>
비교   := <항> at least <항> | <항> at most <항> | <항> more than <항> | <항> less than <항>
        | <항> equals <항> | <항> is not <항> | <항> is one of <값>, <값>
        | <항> between <항> and <항> inclusive
식     := <항> + <항> - <항> ... | <항> times <항> | <항> divided by <항> rounded <방향> to <수>
        | remainder of <항> by <항> | larger of <항> and <항> | smaller of <항> and <항>
        | count of <사건>(<변수>) | sum of <항> for <변수> in <모음> where <조건>
        | <식> as <단위> | <식> since <근거>, <근거>
항     := <수> | <값> | <경로> | ( <식> ) | <엔티티> of <경로> | <호출> | <정의 이름>
호출   := <정의 이름>(<매개변수>: <식>, <매개변수>: <식>)
방향   := down | up | toward zero | half up | half even
경로   := <이름> | <이름>.<필드> | <이름>.<참조 필드>.<필드>
모음   := <엔티티>s | <엔티티>s in <상태>, <상태>
        | <목록 필드> of <모음> | <경로>
```

엔티티와 필드는 어휘에서 읽는다. 식에서는 엔티티 이름을 소문자로 쓴다. 그래서 이름이 대소문자만 다른 두 엔티티를 한 어휘에 선언하면 오류다(`vocab-head`, 결정 501). 나눗셈의 방향 `down`은 작은 쪽이고(-7을 2로 나누면 -4), `half up`은 반이면 0에서 먼 쪽이다(-5를 2로 나누면 -3). 양화(`for every`, `for some`)는 두 겹까지만 쓰기를 권한다(`design.md` 6절의 규칙 5. 검사기는 세 겹도 받는다). 비교의 양쪽은 항이므로, 산술과 비교를 섞거나 비교를 `and`로 이으면 괄호로 묶는다(`(a + b) less than c`, `(count of X(order)) at least 1`, `(a less than b) and (c less than d)`. 없으면 `expr-syntax`). 식 하나의 괄호는 50겹까지다(넘으면 `expr-syntax`, 결정 384). `either <묶음> or <묶음>`은 조건 하나의 자리(문장 전체, 표의 `when` 칸, 함수의 갈래, 결정표의 머리, 정의의 본문, `for every`와 `for some`의 본문, 괄호 안)에 두고 두 항만 잇는다. 다른 조건과 `and`로 잇거나, `not`, `whenever`, `exactly when`의 항으로 쓰거나, 셋을 이으려면 괄호로 묶는다(`(a less than b) and (either (c equals 0) or (d equals 0))`. 없으면 `expr-syntax`). `.필드`는 이름에 한 번 붙이고, 다른 엔티티를 가리키는 필드(참조 필드) 뒤에만 한 번 더 붙인다(결정 262. `booking.room.taken`은 `booking.room`이 가리키는 인스턴스의 `taken`이다). 이 한 겹은 읽는 자리(표의 칸, 문장, 효과의 값, `examples`의 `expect`)에서 받는다(결정 305). 두 겹(`booking.room.wing.open`)과 어휘의 정의의 본문(정의는 인자로 받은 개체의 필드만 읽음)은 평가에서 `unknown-field`이고, 갱신의 대상(`booking.room.taken becomes yes`)은 `row-update`, `expect`의 두 겹은 `example-expect`다. 그 자리에서 다른 엔티티의 필드는 어휘에 그 엔티티를 받는 정의를 두고, 표의 `when` 칸과 문장에서 `<엔티티> of <경로>`로 찾아 그 인자로 넘겨 읽는다(`room(drawer: drawer of machine.drawer)`). 참조 필드를 그런 정의에 바로 넘겨도(`room(drawer: machine.drawer)`) 그 필드가 가리키는 인스턴스를 넘긴다(결정 306).

| 쓰는 곳 | 꼴 | `commerce.goethe`의 예 |
| --- | --- | --- |
| 모음 | 엔티티 이름의 소문자 뒤에 `s`. 영어의 복수형이 달라도 `s`만 붙인다(`Copy`의 모음은 `copies`가 아니라 `copys`다. `copies`는 모음 이름이 아니어서, 그 식을 평가하면 `unknown-name`이다) | `orders`, `stocks` |
| 상태로 고른 모음 | 생애 주기 대상의 모음에만 쓰고, `in` 뒤에는 그 대상의 상태만 적는다(다른 열거의 값이나 없는 이름이면 `unknown-state`) | `orders in AwaitingPayment, Paid` |
| 이름으로 찾기 | `<소문자 이름> of <경로>`. 경로의 값을 이름으로 가진 인스턴스 | `stock of line.sku` |
| 목록 | `<목록 필드> of <모음>`. 모음의 인스턴스마다 그 목록을 이어 붙인다 | `lines of orders` |

필드의 값은 어휘의 타입에 따라 정해진다.

| 어휘의 타입 | 값 | 범위 파일에 적는 법 |
| --- | --- | --- |
| 생애 주기 대상의 `one of` 상태 필드 | 지금 상태. 처음에는 첫 값 | 적지 않는다. 함수나 결정표를 검사할 때는 생애 주기 대상이 없으므로 `one of` 필드를 적어도 되고 빼도 된다(기능과 같은 범위 파일을 쓴다) |
| 그 밖의 `one of` 필드, 이름 붙은 열거 타입과 `yes or no`의 필드 | 그 값 | `<필드> <값>`. 바뀌든 아니든 꼭 적는다 |
| 어휘가 `integer`로 선언한 수 타입(`type Count is integer, between 0 and 100 inclusive`, 단위를 붙인 `type Won is integer KRW, between 0 and 3000 inclusive`. 아래와 위 한계가 다 있어야 하고 `decimal`은 오류다. 단위의 규칙은 아래의 단위 항목) | 수 | `<필드> <수>`. 그 타입의 값(한계와 `step`, `one of` 안)이어야 한다. `(changes)` 필드 가운데 이 기능의 `does`나 사건의 효과가 바꾸는 것은 적지 않으면 0이고, 아무것도 바꾸지 않는 것은 적어야 한다. 함수나 결정표를 검사하는 범위에는 `(changes)` 필드도 빠짐없이 적는다(0에서 시작하는 것은 기능을 검사할 때뿐이다) |
| 다른 엔티티 | 그 인스턴스의 이름 | `<필드> <이름>`. 인스턴스는 `<엔티티> of`로 찾는다 |
| 그 밖의 타입(`Sku` 등) | 이름 | `<필드> <이름>`. 적지 않으면 인스턴스 자신의 이름이다(`stock A`의 `sku`는 `A`) |
| `list of <엔티티>` | 항목의 목록 | `<이름> x <수>`를 쉼표로 잇는다(`dish d1: hot yes, egg x 2, rice x 1`). 필드의 이름은 적지 않는다(`lines egg x 2`는 `world-syntax`). 항목 엔티티는 이름(또는 다른 엔티티) 필드 하나와 수 필드 하나로 되어 있어야 하고, 이름과 수가 각각 그 필드로 가며 그 타입의 값이어야 한다(이름 필드가 열거 타입이나 `yes or no`이면 그 값 가운데 하나, 결정 494) |

엔티티가 `id` 필드를 선언하지 않았으면 `id`는 그 인스턴스의 이름이다. 선언했으면 `.id`는 그 필드로 읽고, 값도 다른 필드처럼 범위 파일에 적는다(결정 241). 이름인 `id`는 모든 자리에서 이름을 담는 필드(`box.shelf.sku`)와 똑같이 본다(결정 423). 다른 이름이나 인스턴스와 `equals`와 `is not`으로만 견주고(`box.id equals b1`), 열거 값이나 수나 예·아니오 값과 견주거나, 셈하거나, 크기를 견주거나(`box.id at most box.id`), 조건이나 모음이 들 자리에 적으면 읽을 때의 오류다(`expr-kind`). 결과가 이름의 타입이 아닌 정의의 본문에 `.id`만 적으면 `define-result`다. 위의 경우 말고 범위 파일에 값이 없는 필드는 오류다. 범위 파일은 첫 줄 `world <이름>` 아래에 인스턴스를 한 줄에 하나씩 `<엔티티의 소문자 이름> <이름>: <항목>, <항목>`으로 적은 것이고(항목이 없어도 콜론은 적음), 받은 값과 함수의 입력이 가질 값은 `values <타입>: <값>, <값>` 줄로 연다. 어휘 파일은 첫 줄 `vocabulary <이름> owner: human grammar: 2` 아래에 `type <이름> is …`, `entity <이름>`과 그 아래 들여 쓴 `<필드> : <타입>` 줄(이 기능이 바꾸는 필드는 끝에 `(changes)`), `define …`과 `is <식>` 줄, `event <이름>(<인자>, …)`을 적은 것이다. 본보기는 `docs/proposals/goethe-2-examples/power/`의 `power.goethe`와 `power.world`다.

- `lifecycle <엔티티>.<필드>` 머리줄이 생애 주기의 대상을 정한다. 그 필드는 어휘에서 `one of`여야 한다. 새 꼴(`grammar: 2`)에서는 이름 붙은 열거 타입의 필드(`type Phase is one of Idle, Collecting`과 `state : Phase`)도 된다(결정 176).
- `lifecycle`의 `when` 칸에서는 대상 엔티티의 소문자 이름(`order`, `document`)이 지금 다루는 인스턴스를 가리킨다. `within`에서는 문장에 적은 변수가 가리킨다.
- `examples`의 `trace`와 `expect`에서는 범위 파일의 인스턴스 이름(`o1` 등)을 그대로 쓴다. `expect`에서 `.필드`를 바로 붙일 수 있는 것은 표(`lifecycle`이나 `reactions`)의 대상 엔티티의 인스턴스(`o1.state`)뿐이다. 다른 엔티티의 인스턴스는 `<엔티티> of <이름>`으로 찾아 정의의 인자로 넘기거나(`change(till: till of t1)`) `for some`으로 고른다(`for some stock in stocks: stock.on_hand equals 3`). `t1.paid`처럼 대상이 아닌 인스턴스에 `.필드`를 바로 붙이거나 범위에 없는 이름(`zz`)을 쓰면 읽을 때의 오류(`example-expect`, 종료 코드 2)이고, 그 글이 `<엔티티> of <이름>`으로 찾으라고 알린다. `till of t1.paid`도 안쪽의 `t1.paid`를 먼저 읽어 같은 오류다. 대상의 인스턴스에 없는 필드(`o1.zzz`)와 열거 값에 붙인 `.필드`(`Active.value`)도 자리와 상관없이 같은 오류다. 경로의 `.필드` 뒤에는 다른 엔티티를 가리키는 필드(참조 필드) 뒤에만 `.필드`를 한 번 더 붙인다(`m1.drawer.total`, 결정 305). 그 밖의 필드 뒤(`o1.state.zzz`, 인스턴스가 아니라서 `.필드`를 붙이지 못함), 가리키는 엔티티에 없는 필드(`m1.drawer.zzz`), 두 겹(`m1.drawer.box.total`)은 같은 오류이고, 두 겹은 그 글이 `<엔티티> of <경로>`를 정의의 인자로 넘기라고 알린다.
- 받는 사건은 모두 어휘에 선언한다(`event Insert(machine, coin: Coin)`. 선언이 없으면 `received-undeclared`). 엔티티 인자는 대상을 가리키는 것 하나뿐이고(아니면 `event-value`), 값은 어휘의 이름 붙은 타입이나 `yes or no`이며 그 이름은 `yes`, `no`, 열거 값과 달라야 하고, 표의 행이 문법의 낱말로 읽는 것(`by`, `of`, `in`, `and`, `equals`, `is`, `any`, `since` 따위)도 쓰지 못한다(`event-value`. 결정 261). 받은 값은 `when`과 `does`에서 이름(`coin`)으로 읽는다.
- 사건의 효과는 내보내는 사건이 다른 엔티티의 수 필드에 주는 것으로, 어휘의 사건 아래 `effect: <대상>.<수 필드> increases by <식>`(또는 `decreases by`)으로 적는다. 대상은 `<엔티티> of <경로> <필드>`(`stock of line.sku reserved`)나 사건의 다른 엔티티 인자의 필드(`event Paid(order, wallet)`의 `wallet.balance`)이고, 그 필드는 `(changes)`다. 받는 사건에는 적지 않는다. 이 기능이 내보내는 사건의 효과는 기능의 대상 자신의 필드를 바꾸지 못하고, 그 필드는 행의 `does`가 바꾼다(`effect-target`). 대상과 같은 엔티티의 다른 인스턴스(`order.parent.total`)와 목록의 항목은 효과로도 `does`로도 아직 바꾸지 못한다. 효과에는 `since`를 적지 않고, 그 사건을 내보내는 행의 `when`이 근거다.
- 사건 하나에는 `effect:` 줄을 하나만 적는다. 둘 이상이면 오류다(`effect-twice`).
- 엔티티와 필드는 어휘가 선언한 것만 있다. 어휘가 선언하지 않은 `Stock`, `stocks`, `stock of`, 대상 엔티티의 `lines`를 쓰면 다른 이름과 같이 오류다. 예전에는 검사기가 주문 접수의 꼴(`Stock`, `OrderLine`, `lines : list of OrderLine`)을 대신 두었다.
- 어휘의 정의(`define available(stock: Stock) : Count is …`)의 매개변수는 엔티티다. 타입을 적지 않으면 이름이 엔티티의 소문자 이름(`stock`, `order`)이어야 하고, 값 매개변수는 받지 않는다. 정의는 인자로 받은 개체의 필드만 읽는다(`count of`, `now`, 모음은 오류). 어휘에 없는 필드나 정의를 읽는 정의는 이 기능이 부르지 않아도 오류다(`unused-define`, 결정 386). 이 기능이 쓰지 않는 정의와 내보내지 않는 사건의 효과가 이름으로 찾는 조회는 다르다. 그 답은 이 범위에 어떤 이름이 있는지에 달리지 않으므로, 찾는 이름이 범위에 없거나 다른 엔티티의 것이어도(`room of box.shelf`) 막지 않는다(결정 416, 422). 그 이름이 맞는지는 그 선언을 쓰는 기능을 검사할 때 본다. 기능의 식도 탐색이 계산하는지와 상관없이 같다: 어떤 값에서도 읽을 수 없는 식은 어느 자리에서나 읽을 때의 오류다(결정 392, 403, 409, 412). 모르는 이름(`unknown-name`), 어휘에 없는 필드(`unknown-field`)와 정의(`unknown-define`), 정의에 넘겨야만 읽는 다른 인스턴스의 필드(`unknown-field`)가 그렇고, 개체와 그 이름을 바꿔 쓴 것도 그렇다. 개체를 받는 인자에는 개체를 넘긴다: 인스턴스의 이름은 `roomy(room: r1)`이 아니라 `roomy(room: room of r1)`이고, 정의의 본문에서 다른 정의에 넘기는 참조 필드는 `roomy(room: shelf.room)`이 아니라 `roomy(room: room of shelf.room)`이다(기능의 식에서는 참조 필드를 바로 넘겨도 된다). `<엔티티> of` 뒤에는 그 엔티티의 이름을 적는다: 이미 개체인 변수(`box of box`)와 대상의 인스턴스(`box of b1`)에는 `box of`를 붙이지 않고, 다른 엔티티의 이름(`room of s1`, `room of box.shelf`)으로는 찾지 못한다. 글이 무엇이 무엇이고 어떻게 적는지를 말한다(결정 411). 값에 따라 갈리는 잘못(0으로 나누기 따위)은 탐색이 닿은 값에서만 난다. 어휘의 정의와 사건의 효과에서는 함수와 결정표를 부르지 못한다(`unknown-define`). 셈을 거기에 바로 적거나, 기능의 식에서 부른다. 부를 때는 인자마다 매개변수의 이름을 붙이고(`available(stock: stock)`, 맞지 않으면 `call-args`), 매개변수가 없는 정의는 이름만 쓴다. 그래서 그 이름은 열거 값, 엔티티의 소문자 이름, 사건의 값의 이름, `now`, `yes`, `no`, 범위의 인스턴스 이름과 달라야 한다(`vocab-head`, `world-field`. 결정 159. 이름을 지을 때 피할 것은 언어 안내서 부록 나 6절에 모았다). 결과 타입이 수 타입이면 본문이 수, `yes or no`면 조건이어야 하고, 열거이면 본문이 낼 수 있는 값(적은 값, 필드의 타입의 값, 부른 정의의 결과 타입의 값)이 모두 결과 타입의 값이어야 한다. 맞지 않으면 이 기능이 쓰지 않는 정의여도 오류다(`define-result`, 결정 453). 결과 타입에 바로 적은 `one of`의 값은 식에 쓰지 못하므로(`define-reads`), 그 값을 쓰려면 `type`으로 이름을 붙인다.
- 어휘의 머리줄(`vocabulary <이름>`의 줄)에 `owner:`를 적었으면 `human`이어야 한다(`vocabulary-owner`). 값이 비었거나 여럿 가운데 하나라도 `human`이 아니면 오류다. 어휘의 초안은 네가 쓰더라도 사람이 문장마다 확정한다(2절).
- `effect-twice`, `define-result`, `vocabulary-owner`는 어휘 파일의 오류다. 확정받지 않은 글로 어휘를 고치지 않는다. 오류가 가리키는 줄을 사람에게 알리고, 고칠 문장은 초안으로 내어 확정을 받는다(2절, 8절).
- 뺄셈, `does`의 갱신, 내보내는 값처럼 담는 자리의 타입 한계를 넘을 수 있는 식에는 근거를 붙인다. 근거가 행의 `when`이면 `since guard`, 불변식이면 `since I1`이다. 타입의 한계만으로 안전하면 근거 없이 받는다. 근거가 없거나 값이 한계를 넘으면 검사가 실패하므로, 넘지 않는다는 근거가 되는 불변식을 함께 쓴다.
- `since`는 검사기가 근거로 읽는 자리에만 적는다. 다른 자리의 것은 읽을 때의 오류다(`since-unread`, 결정 397). 읽는 자리는 (1) 수를 담는 식 전체의 끝(`does`의 새 값, 내보내는 값, 정의의 결과, 함수와 결정표의 수 입력에 주는 인자), (2) 거절할 수 있거나 `requires`가 있는 단위의 부름 바로 뒤, (3) 수 입력을 받는 단위의 부름을 감싼 자리(그 인자들의 근거. 조건과 불변식에서도), (4) 리터럴이 아닌 수로 나누는 나눗셈과 나머지를 감싼 자리(조건과 불변식에서도), (5) 부르는 단위의 명제를 인용하며 그 부름을 감싼 자리(조건과 불변식에서도)다. 식의 안쪽(`((box.n - 1) since guard) + 1`)이나 열거 값(`Told(level: Low since guard)`)에는 적지 않는다. 열거 값과 예·아니오 값을 담는 자리(필드의 새 값, 사건의 값, 함수나 결정표의 입력에 주는 인자)에는 그 값이 (2), (3), (5)의 부름일 때만 적는다(`box.level becomes Grade(n: box.n - 1) since guard`, `box.level becomes Grade(n: box.n) since Grade.I1`. 결정 406, 414, 420). 부름이 아닌 새 값에 적으면(`box.level becomes Low since guard`) `row-update`다. 인자의 근거는 부름 바로 뒤(`Grade(n: box.n - 1) since guard`)나 인자의 식(`Grade(n: (box.n - 1) since guard)`)에 적는다.
- `count of <사건>(<인스턴스>)`는 그 인스턴스에 그 사건이 일어난 횟수다. 괄호에는 표의 대상 엔티티의 이름이 있는 개체를 적는다. 목록의 항목(`for every x in line.cart.lines`의 `x`)은 누구의 사건을 셀지 정해지지 않아 `expr-kind` 오류다(결정 495). 인자 없이 선언한 사건(`event Tick()`)과 어휘에 선언하지 않은 사건도 대상의 인스턴스로 세므로, 괄호에 다른 엔티티를 적으면 같은 오류다(결정 497). 내보낸 사건은 내보낼 때마다 센다(가정을 깬 사건에 `if broken`이 내보내는 사건도). 다만 `monitor`는 견주지 않은 출력(7절)을 `count of`와 기한의 시작에 세지 않고, 가정과 타이머의 `only after`에만 센다(결정 463). `monitor`가 기한의 조건을 볼 때는 그 기한이 끝나는 시각까지 진술이 요구한 대로 나온 출력만 센다(결정 481). 받은 사건은 아래 표처럼 그 사건이 지난 길에 따라 세고, 가정과 타이머의 `at most <n> in total`도 받은 것만 같은 규칙으로 센다(`test`가 넘긴 칸의 경보를 견줄 때의 예외는 7절). 가정이 깨졌든 아니든 `impossible` 행과 행이 없는 칸에 닿은 사건은 세지 않는다. 예시와 `test`의 무작위 실행, `monitor`도 이 규칙으로 센다(탐색만 멈춰 셈, 10절). `handled by` 행에 닿아 `drop` 없는 가정이나 타이머를 깬 걸음의 `if broken` 사건도 예시와 `monitor`가 똑같이 `count of`와, 그 사건을 `only after` 뒤에 적은 가정과 타이머의 판정에 넣는다.

  | 받은 사건이 지난 길 | `count of` | 가정과 타이머의 `at most` |
  | --- | --- | --- |
  | 처리로 끝나는 행(`lifecycle`의 7칸 행, `reactions` 표의 행)이 처리함 | 센다 | 센다 |
  | `ignored` 행이 처리함 | 센다 | 센다 |
  | 가정이나 타이머를 깨고 `if broken`의 `drop`으로 버려짐 | 세지 않는다 | 세지 않는다 |
  | 가정이나 타이머가 깨졌지만 `drop`이 없어 처리로 끝나는 행이나 `ignored` 행이 처리함 | 센다 | 센다 |
  | `impossible` 행에 닿음 | 세지 않는다 | 세지 않는다 |
  | 행이 없는 칸에 닿음 | 세지 않는다 | 세지 않는다 |
  | `handled by` 행에 닿음 | 세지 않는다 | `check`, 예시, `test`는 그 칸을 따라가지 않아 세지 않는다. `monitor`는 센다 |
- 수 타입은 `integer` 뒤에 단위의 이름을 붙일 수 있다(`type Won is integer KRW, between 0 and 3000 inclusive`). 단위를 붙이지 않은 타입의 값, `count of`, 같은 단위끼리 나눈 몫은 단위 없는 수다(`count of`는 더하고 빼고 견줄 때만 상대의 단위를 받는다. 결정 308, 아래 표). 식의 단위는 아래 표대로 정해지고, 맞지 않으면 읽을 때의 오류다(`unit-mismatch`, 종료 코드 2). 중간값에는 타입의 한계가 없다. 한계는 담는 자리에서만 본다. 예의 `credit`과 `price`는 `KRW`, `weight`는 `g`, `count`는 단위 없는 수의 필드다.

  | 식 | 단위 | 예 |
  | --- | --- | --- |
  | 단위 없는 수 리터럴 | 더하고 빼고 견주고(`is one of`의 목록도) 담을 때는 상대의 단위를 받는다. 곱하고 나눌 때는 단위 없는 수다. 리터럴만으로 된 식(`2 times 100`, `larger of 7 and 3` 따위)도 리터럴처럼 상대의 단위를 받는다 | `machine.credit + 100`, `machine.credit at most 3000`, `machine.credit becomes 0`, `machine.credit + (2 times 100)`의 수는 `KRW`다 |
  | `+`, `-`, 견주기(`at most`, `equals`, `between … inclusive` 따위), `larger of`, `smaller of` | 양쪽의 단위가 같아야 한다. 단위 없는 수끼리는 되지만, 단위 없는 수와 단위 있는 수는 섞지 못한다. 다만 `count of`는 `+`, `-`, 견주기에서 리터럴처럼 상대의 단위를 받는다(2단계의 라). `larger of`, `smaller of`와 담는 자리에서는 단위 없는 수다 | `machine.credit + machine.weight`와 `machine.count at most machine.credit`는 오류다. `(count of Insert(machine)) at most machine.credit`는 `KRW`끼리 견준다 |
  | `remainder of A by B` | B가 단위 없는 수(리터럴도)면 A의 단위다. 그 밖에는 양쪽의 단위가 같아야 한다(A가 리터럴이면 B의 단위를 받는다) | `remainder of machine.credit by machine.count`는 `KRW`, `remainder of machine.count by machine.credit`는 오류다 |
  | 한쪽이 단위 없는 수인 `times`, `divided by` | 다른 쪽의 단위를 이어받는다 | `machine.credit times machine.count`는 `KRW`, `machine.count times machine.weight`는 `g`다 |
  | 같은 단위끼리의 `divided by` | 단위 없는 수 | `machine.credit divided by machine.price rounded down to 1` |
  | 그 밖의 `times`, `divided by`(같은 단위끼리의 `times`도) | 오류. 결과의 단위를 `(<식>) as <단위>`로 적는다 | `machine.credit times machine.weight`는 오류다 |
  | `<식> as <단위>` | 적은 단위. 단위가 있든 없든 수에 붙고, 값은 바꾸지 않는다 | `(machine.credit times machine.weight) as pieces` |
  | 담는 자리(정의의 결과, `does`의 갱신, 내보내는 사건의 값, 효과, 함수에 준 인자) | 식의 단위가 담는 자리의 타입의 단위와 같아야 한다. 단위 없는 수를 단위 있는 타입에 담는 것과 그 반대도 오류다 | `define heavy(machine) : Won is machine.weight`는 오류다 |

  `as`를 붙인 자리는 사람이 판정할 곳이다. `questions`가 그 자리를 "단위를 바꿔 붙인 식"으로 모두 보이고 자리마다 변이를 만든다. 함수와 결정표도 같다(`requires`, 갈래의 조건과 값, 결정표의 머리와 칸, `always`, `expect`. 결정 437). 오류를 없애려고 단위를 지어 붙이지 않는다. 참인 단위를 모르면 사람에게 묻는다.
- 함의와 구간은 `design.md` 6절의 규칙 2·3과 결정 62를 따른다.

  | 구문 | 뜻 | 예 |
  | --- | --- | --- |
  | `whenever A: B` | 한 방향 함의. A이면 B다. A가 거짓이면 참이고 B를 평가하지 않는다 | `for every order in orders: whenever order.state is one of Paid: (count of PaymentApproved(order)) equals 1` |
  | `A exactly when B` | 양방향 함의. A와 B의 참거짓이 같다 | `(count of OrderConfirmed(order)) at least 1 exactly when order.state is one of Paid` |
  | `x between A and B inclusive` | 양 끝을 포함하는 구간. `A ≤ x ≤ B`다. `inclusive`를 빼면 오류다 | `stock.reserved between 0 and stock.on_hand inclusive` |

  - `whenever`의 조건과 결과, `exactly when`의 양쪽은 저마다 한 칸이다. 한 칸은 비교 하나, 괄호로 묶은 조건, `not` 따위다. `and`로 이은 조건은 괄호를 한 겹 더 두른다(`whenever ((A) and (B)): ((C) and (D))`, `A exactly when ((B) and (C))`). `whenever` 안의 `whenever`도 괄호로 묶는다(`whenever A: (whenever B: C)`). 두르지 않으면 오류다(`expr-syntax`). `exactly when`은 이어 쓰지 않고, 다른 식과 함께 쓰려면 괄호로 묶는다. `sum … where`의 조건은 뒤의 `and`까지 가져가므로, 합을 견주거나 다른 식과 함께 쓰면 합을 괄호로 묶는다.
  - 평가 시점은 쓰인 절을 따른다. `always`는 모든 도달 상태, `within`은 기한 시점, `expect`는 trace 뒤다. `within`의 조건은 기한이 끝나는 때에 한 번 평가한다. 그 시각에 온 사건까지 센 뒤에 보고, 그 전에 성립했다가 풀렸으면 어긴 것이며, 그 사이 내내 성립할 필요는 없다. 기점 사건이 일어날 때마다 기한이 따로 시작한다. 한 문장 안의 `and`, `either … or`, `whenever`는 왼쪽부터 보고, 답이 정해지면 뒤를 계산하지 않는다. 그래서 0으로 나누지 않게 거르는 조건을 앞에 둔다(`whenever lane.cars at least 1: …`). `exactly when`은 양쪽을 모두 계산한다. `for every`와 `for some`은 원소를 모두 계산한다(결정 419). 답이 이미 정해졌어도 값이 정해지지 않는 원소가 하나라도 있으면(0으로 나누기 따위) 실패다(종료 코드 1). 범위에 적은 줄의 차례는 판정을 바꾸지 않는다. 불변식, `when`, 기한, 예시, 정의에서 모두 같다. 걸러야 할 원소가 있으면 본문의 앞에 조건을 둔다(`for some lane in lanes: ((lane.cars at least 1) and (…))`).
  - 쓸 수 있는 자리는 `always` 문장, `within` 문장의 조건, `examples`의 `expect`, 함수의 `requires`다(결정 120. 결정표의 칸, 기능 표의 `when` 칸, 함수의 `when` 갈래는 `between … inclusive`만 받는다. 결정 290, 300). 표의 `when` 칸과 함수의 갈래는 명제를 적는 자리가 아니라 조건의 자리이므로 `whenever`와 `exactly when`을 쓰지 않고(결정 120), 어휘의 정의와 사건의 효과에는 셋 다 쓰지 않는다. 그 자리에 쓰면 오류다(`construct-place`).
- `or`, `either … or`: 둘 가운데 적어도 하나를 말할 때는 `either (A) or (B)`로 쓴다(2단계의 라). 맨 `A or B`는 오류다(`expr-syntax`). 둘 다 참이어도 참이다. 두 항은 묶음(괄호로 묶은 조건이나 `not`)이고, 셋은 `either (A) or (either (B) or (C))`처럼 겹친다. 같은 뜻을 여러 꼴로 쓰지 않는다. `not (not (A) and not (B))` 같은 이중 부정 대신 `either`를 쓰고, `not (not (A))`는 `A`로 쓴다. 표의 반대 행은 `not (G)`로 쓴다(`audit`가 구문으로 짝을 안다). 예·아니오 값과 예·아니오를 내는 부름은 `… equals yes`, `… equals no`로 견준다(`is not yes`, `yes equals …`, 예·아니오 값끼리의 견주기는 `expr-kind`. 다만 예·아니오를 내는 부름끼리는 `equals`와 `is not`으로 견준다. 결정 275). 한 필드가 두 값 가운데 하나인 것은 `either`보다 `is one of`로 쓴다. 검사기는 이 표준형을 강제하지 않고, `python3 goethe.py fmt <파일>`이 표준형으로 바꿔 쓴 글을 찍는다(결정 311. 파일은 고치지 않음). 곱셈은 `times`, 나눗셈은 `divided by … rounded <방향> to <수>`로 쓰고, 나누는 수가 0일 수 있으면 근거를 붙인다. `down`은 작은 쪽이다(-7을 2로 나누면 -4). `remainder of`는 늘 0 이상이다(-7을 3으로 나눈 나머지는 2).

## 6. 좋은 진술을 쓰는 법

**모든 칸을 정직하게 채운다.** 상태와 사건의 모든 조합에 행이 있어야 한다. 요청에서 답을 찾을 수 없는 칸을 `ignored`로 채우지 않는다. 가장 그럴듯한 동작을 쓰고, 그 칸을 보고서의 질문에 올린다.

**`impossible`은 근거가 있을 때만 쓴다.** 검사기는 범위 안에서, 이 기능의 고정된 꼴의 가정(`opaque`는 빼고)과 타이머 아래에서 그 칸에 정말 도달할 수 없는지 확인한다. 도달할 수 있으면 검사가 실패한다. 근거로 든 번호가 이 기능의 가정, 타이머, 불변식, 기한 가운데 있는지는 보지만, 그 문장이 주장을 뒷받침하는지는 보지 않는다. 그것은 사람이 읽고 판단하므로 실제로 뒷받침하는 문장을 근거로 든다.

**조건이 붙은 행은 겹치지 않고 모두 덮게 쓴다.** 같은 상태와 사건(`reactions` 표에서는 같은 사건)에 조건이 붙은 행을 몇 개든 둘 수 있고, 탐색이 도달한 값마다 그 조건 가운데 정확히 하나만 성립해야 한다(결정 259). `less than 3`과 `equals 3`처럼 짝이 아닌 갈래도 받지만, 검사기는 도달한 값에서만 보므로 범위가 작으면 겹침이나 빈틈을 놓칠 수 있다. 받은 값을 읽는 갈래는 범위가 연 값에서만 본다(범위의 `values` 줄이 연 값. 그 줄이 없는 예·아니오와 열거 타입은 선언된 전체). 그 밖의 값을 넣은 예시의 걸음에 맞는 행이 없거나 둘이면 `check`가 충돌로 알린다(결정 486). `G`와 `not (G)`(`X equals yes`와 `X equals no`, `A equals V`와 `A is not V`도 같다)로 쓰면 모든 값에서 배타와 덮음이 글에 드러난다. 조건이 덮지 않는 값에 정말 이를 수 없는 근거가 있을 때만 같은 칸에 `impossible since <근거>` 행 하나를 함께 둔다(결정 263).

**내보내는 사건마다 그것을 지키는 불변식을 둔다.** 표에서 어떤 사건을 내보내는 것을 빠뜨렸을 때 깨지는 불변식이 있어야 한다. `place_order.goethe`에서 `StockReserved`는 I2가, `RefundRequested`는 I5가 지킨다. 지키는 불변식이 없는 사건은 판별 질문으로 사람에게 넘어간다. 질문이 많아지면 사람의 승인이 느려지고 부정확해진다.

**불변식은 표를 다시 적지 않는다.** "1행이 실행되면 상태가 바뀐다" 같은 문장은 아무것도 지키지 않는다. 보존되는 양, 넘으면 안 되는 한계, 일어나면 안 되는 조합을 적는다.

**`whenever`와 `exactly when`은 요청이 말한 방향만큼 쓴다.** `whenever A: B`는 A일 때 B를 요구할 뿐 B일 때 A를 요구하지 않고, `A exactly when B`는 두 방향을 모두 요구한다(5절). 요청이 한 방향만 말하는데 `exactly when`을 쓰면 요청에 없는 요구가 더해지고, 두 방향을 말하는데 `whenever`를 쓰면 한 방향이 빠진다. 이 선택은 판별 질문으로 사람에게 가지 않는다(10절의 "문장을 바꾼 변이").

**머물러도 되는 상태만 `resting`에 넣는다.** 그 밖의 상태에는 타이머와 `within` 문장이 있어야 한다. 검사기는 타이머가 실제로 걸려 있고 머물러도 되는 상태로 내보내는지 확인한다. 그런 상태마다, 거기 있는 동안 기점 사건이 마지막으로 일어난 뒤 한 번도 성립하지 않은 `within` 문장이 하나는 있어야 한다(없으면 `no-deadline`, 결정 477, 479). 그래서 그 상태에 들어갈 때 일어나는 사건을 기점으로 삼고, 그 상태를 벗어나야 참이 되는 조건을 적는다. 떠났다가 다시 들어올 수 있으면 다시 들어오는 사건에서 시작하는 기한도 적는다. `check`는 시간을 세지 않으므로, 한 번 성립한 기한은 이미 끝난 것으로 보고 기점이 다시 일어나야 다시 기다리는 것으로 친다. 처음 상태에는 시작된 기한이 있을 수 없으므로 `resting`에 넣는다. 필드의 값에 따라 기한 없이 머물러도 되면(보류 따위) 그 경우를 `resting`의 상태로 따로 둔다. `within`의 조건도 탐색에서 평가한다. 기점 사건 뒤에 조건이 성립하지 않는 상태에는 그 조건을 성립시키는 타이머가 걸려 있어야 한다.

**가정은 줄인다.** 환경이 지켜 주기를 기대하는 대신 표에서 직접 다룰 수 있으면 그렇게 한다. `place_order.goethe`는 결제사의 응답 시간을 가정하지 않고, 시간 초과와 늦은 응답을 행으로 적었다. 가정의 고정된 꼴은 `only after`와 `at most`를 늘 함께 적는다(결정 265). `only after Y`는 그 인스턴스에 `Y`가 한 번이라도 있은 뒤라는 뜻이고, 앞의 사건마다 짝이 되는 `Y`를 요구하지 않는다. 순서만 뜻할 때는 `at most` 뒤에 이 기능에서 참인 횟수의 위쪽 끝을 적고(구독 일시정지의 `Resume: only after Pause, at most 2 in total`은 멈춤이 두 번까지이고 재개는 멈춘 구독에만 오므로 2), 횟수만 뜻할 때는 `only after` 뒤에 이 기능에서 그 사건보다 늘 먼저 오는 사건을 적는다. 꼴을 채우려고 참인지 모르는 수나 사건을 지어 적지 않는다. 둘 다 가정이어서 `monitor`가 그 수를 넘거나 그 사건보다 먼저 온 기록을 가정이 깨졌다고 판정한다. 참인 값을 모르면 9절의 보고에 질문으로 올린다.

**`delegated`와 `outside`를 구분한다.** 구현이 무엇을 골라도 괜찮은 것은 `delegated`에 적는다. 요구는 있지만 사건 로그로 판정할 수 없는 것은 `outside`에 적고, 어디서 측정하는지 함께 적는다. 성능과 비용은 항상 `outside`다.

**기능의 경계를 넘기지 않는다.** 다른 기능이 다룰 칸은 `handled by <기능>`으로 넘긴다. 한 생애 주기의 전이 행은 한 기능에 둔다. `handled by`는 이 기능의 탐색이 닿는 칸에서 끝나는 것만 넘긴다(넘긴 칸 뒤의 상태로 가는 전이를 다른 기능에 두면 이 기능의 탐색은 그 상태의 행에 닿지 못한다. 결정 255). 다른 기능의 문장에 기대면 `given <기능>.<문장 번호>`로 적는다. 검사기는 꼴과 자기 참조만 확인한다. `handled by` 뒤가 기능 이름 하나이고 이 기능 자신이 아닌지를 본다. `given`은 불변식(`always`)에 적은 것만 보며, `<이름>.<이름>` 꼴인지, 그 문장 자신을 가리키지 않는지, 이 기능의 문장을 가리키면 그 번호가 이 기능의 가정, 타이머, 불변식, 기한 가운데 있는지를 본다. 기한과 가정에 적은 `given`(`clause-unread`)과 한 불변식의 둘째 `given` 줄(`given-twice`)은 오류다. 넘겨받거나 기댄 다른 기능과 그 문장이 실제로 있는지는 확인하지 않으므로, 넘긴 칸과 기댄 문장을 모두 보고서에 적는다(9절). 그러므로 `given`은 불변식에만 적고, 기대는 문장이 여럿이면 쉼표로 이어 한 줄로 적는다(`given Inventory.I2, Shipping.I1`). 검사기는 쉼표로 나눈 항목마다 꼴과 자기 참조를 본다. 줄을 나누어 적으면 `given-twice`이거나, 다음 줄이 문장 본문에 붙어 해석 오류가 난다.

## 7. 구현의 계약

Python으로 쓴 기능의 구현은 파일 하나(`.py`)에 `Service` 클래스를 둔다. 함수와 결정표의 구현은 진술과 이름이 같은 함수 하나를 둔다(`def Discount(subtotal, kind)`). 인자는 입력의 이름으로 하나씩 들어오고, 수는 정수로, 열거와 예·아니오는 값의 이름(`"Rate"`, `"yes"`)으로 받고 돌려준다. 거절은 `refuses`의 사유와 이름이 같은 예외(`class DivisionByZero(Exception)`)를 낸다. 검사기는 범위가 연 입력 가운데 `requires`가 성립하는 것과 예시의 입력을 모두 넣고, 같은 프로세스에서 거꾸로 한 번 더 넣는다(같은 입력에 다른 결과를 내면 실패). 이 구현은 어댑터로 붙이지 못한다. 통과하면 기능처럼 장부에 `tested`를 적는다. 다른 언어로 쓴 구현은 어댑터 프로토콜 jsonl 2로 붙인다. `--impl`에 Python이 불러올 확장자(`.py`, `.pyc` 따위)가 아닌 실행 파일을 주면 검사기가 그 프로그램을 띄워 표준 입출력으로 기록 형식 2판의 줄을 주고받는다(`reset`, `handle`, `observe`. 꼴은 `docs/adapter-protocol.md`, 예시는 `adapters/cart_quantity.js`, 적합성 키트는 `tools/adapter_kit.py`). 아래는 Python 클래스의 계약이다.

```python
class Service:
    def __init__(self, world):
        # world["entities"] = {"Stock": {"A": {"on_hand": 3}}, "Order": {"o1": {"lines": [("A", 2), ("B", 1)]}}}
        # 범위 파일에 적힌 값 그대로다. 적지 않은 필드의 값은 5절의 표를 따른다.
        ...

    def handle(self, event, order_id, /, **values):
        # 생애 주기 대상의 인스턴스 하나에 사건 하나를 넣고, 내보낸 사건의 목록을 돌려준다. 값을 싣는 사건은 그 값이 이름 붙은 인자로 온다(handle("Insert", "m1", coin=500)). 앞의 인자를 위치로만 받으면(/) 값의 이름이 event, self, order_id와 같아도 받는다. 사건의 값을 읽거나 싣지 않는 기능은 예전처럼 handle(event, order_id)로만 부른다.
        #   ("OrderConfirmed", "o1")   값을 싣는 사건은 끝에 {이름: 값}을 붙인다: ("ChangeGiven", "m1", {"amount": 500}). 목록의 항목을 싣는 사건은 항목의 필드 값을 차례대로 붙인다: ("StockReserved", "o1", "A", 2). 대상 말고 다른 엔티티 인자를 싣는 사건은 그 인스턴스의 이름을 선언한 차례대로 붙인다: ("Withdrawn", "t1", "a"). 목록의 항목이기도 한 엔티티도 인스턴스를 실으면 이름이고, 로그와 어댑터의 args 에도 그렇게 적는다(항목은 사전, 결정 488). 둘째 자리는 그 사건의 인스턴스이고, 선언에서 대상이 몇째 인자이든 같다. 행이 대상 엔티티의 다른 인스턴스를 적은 사건은 그 인스턴스다(결정 482, 485)
        ...

    def observe(self):
        # observes 의 state 줄에 적은 필드를 "<엔티티>.<필드>" 열쇠로 모두 돌려준다. 이 기능이 바꾸지 않는 필드는 (changes) 가 없어도 범위의 값 그대로여야 한다(결정 429). 목록 필드는 world 로 받은 목록 그대로다. 어휘의 다른 사건의 효과가 바꾸는 필드는 돌려주면 견주고, 돌려주지 않으면 test 와 audit 이 "견주지 않음" 줄로 알린다(결정 427, 430). does 가 바꾸는 열거·예·아니오 필드는 값의 이름("Lit", "yes", "no")으로 돌려준다(결정 177).
        return {"Order.state": {"o1": "Draft"}, "Stock.reserved": {"A": 0}}
```

주문 접수의 예전 꼴도 받는다. `world`에는 `"stocks": {"A": 3}`와 `"orders": {"o1": [("A", 2), ("B", 1)]}`도 들어 있고, `observe()`가 `{"order_state": …, "reserved": …}`를 돌려주면 그것을 대상의 상태와 `Stock.reserved`로 읽는다(`prototype/order_service.py`).

- 구현은 검사기를 참조하지 않는다. 진술을 읽고 평범한 코드로 쓴다.
- 한 번의 `handle`이 내보낸 사건들은 순서 없이 비교된다. 한 행의 `emits`에 적은 차례에는 뜻이 없다. 차례가 요구이면 상태를 나눠 두 행으로 적는다. 차례를 `delegated`에 적지 않는다.
- 타이머는 실제 시계로 구현하지 않는다. 타이머 사건도 `handle`로 들어온다.
- 가정이나 타이머가 깨진 사건이 들어오면 `if broken`에 적힌 대로 한다. `drop, emit AssumptionAlert`이면 상태를 바꾸지 않고 `("AssumptionAlert", order_id)`를 돌려준다. `drop` 없이 `emit AssumptionAlert`이면 사건을 표대로 처리하고 `("AssumptionAlert", order_id)`를 함께 돌려준다. 그 사건이 닿은 행이 `impossible`이면 상태와 필드를 그대로 두고 `("AssumptionAlert", order_id)`만 돌려준다. 한 사건에 걸린 가정과 타이머 여럿이 함께 깨지면 깨진 문장마다의 동작을 모은다. 같은 사건은 깨진 문장들이 그것을 적은 횟수 가운데 가장 큰 만큼 돌려준다(두 가정이 모두 `emit AssumptionAlert`이면 `AssumptionAlert` 하나). 검사기는 이런 사건도 넣어 본다.
- `handled by`로 넘긴 칸은 검사하지 않는다. 다만 `drop` 없는 가정이나 타이머를 깬 사건이 그 칸에 닿으면 `if broken`의 경보는 내야 하고, `test`가 그 경보만 견준다(빠뜨리면 실패, 결정 338. 그때만 그 칸의 사건도 따로 센다). 서로 다른 상태의 넘긴 칸에 나눠 닿아 깨지는 것과, `drop`이 있는 가정이 그 칸의 사건 수로 깨지는 것은 `monitor`만 본다. 그 칸의 다른 동작과 상태는 견주지 않는다. `monitor`는 이 기능의 `emitted`에 없는 출력을 어디서든 다른 기능의 것으로 보아 견주지 않고(결정 473), 넘긴 칸이나 이 기능이 받지 않는 사건(`received`에 없음) 뒤에서는 다음 받은 사건 앞까지 `emitted`에 있는 출력도 견주지 않는다(결정 461, 467). `opaque` 가정의 `if broken`이 내보내는 사건은 행이나 다른 가정, 타이머가 요구한 만큼만 견주고, 더 나온 것은 어디서든 견주지 않는다(결정 474). 그래서 구현이 그 경보를 까닭 없이 낸 것도 `monitor`는 잡지 못한다. `test`는 견주는 걸음에 나온 그 경보를 불일치로 보므로, 시험하는 구현은 그 가정이 지켜지는 것으로 두고 내지 않게 한다. 진술이 요구한 출력이 빠진 것은 어디서든 위반이다. 견주지 않은 출력의 `effect:`는 수에 반영해 뒤의 걸음을 판정하고, 셈하지 못하거나 새 값이 타입의 한계를 벗어나면 그 줄에서 멈춘다(`log-syntax`, 결정 465, 472). 다른 기능이 효과 없이 바꾼 필드는 로그에 없어 모른다. 견주지 않는 줄은 어휘의 선언에 맞는 꼴인지만 보므로(표의 대상인 인자도 다른 기능이 항목의 사전으로 적었으면 그렇게 읽는다. 결정 468, 490) 여러 기능이 로그 하나를 함께 쓴다. 다만 두 기능이 같은 사건을 `emitted`에 적으면 서로의 출력이 위반으로 나와 함께 쓰지 못한다. 대신 구현이 `emitted`에 없는 사건을 잘못 낸 것은 `monitor`가 잡지 못하고(견주는 걸음의 것은 `test`가 잡는다), 받지 말아야 할 사건에 반응해 낸 출력은 어느 명령도 잡지 못한다. 견주지 않은 걸음이 있으면 `test`와 `monitor`가 "견주지 않음" 줄에 그 까닭과 수를 적는다. 걸음이 모두 그런 칸에 닿아 견준 것이 0건이면 `test`는 증거를 남기지 않고, 그 표가 요구한 `tested`는 미달로 남는다(결정 448).
- 구현은 검사기와 다른 프로세스에서, 임시 폴더를 작업 폴더로 삼아 시간 제한(600초) 안에서 돈다. 구현 파일과 같은 폴더와 `PYTHONPATH`의 모듈은 가져올 수 있다. 작업 폴더에 기대어 파일을 읽지 않는다. 전역 변수에 대조 사이의 상태를 두지 않는다. 대조마다 새 `Service`를 만든다.
- `handle`과 `observe`가 돌려주는 값은 JSON으로 옮길 수 있는 값(글, 수, 목록, 튜플, 글을 열쇠로 하는 사전)으로 둔다. 검사기는 그 값만 받아 진술과 견준다. 그 밖의 객체(`class K(Enum)`의 값 따위)는 찍은 글이 이름과 같아도 불일치이고, 글이나 정수의 하위 타입(`class K(str, Enum)`)은 그 글과 수다(결정 499). 사건의 값과 목록의 항목의 필드는 수 타입이면 그 타입의 가장 작은 단위로 센 정수로(`2.0`과 `True`는 수가 아니다. 결정 498), 열거 타입과 예·아니오이면 값의 이름(`"Cash"`, `"yes"`, `"no"`)으로 받고 돌려준다. 표가 받는 사건의 값을 읽거나 내보내는 사건에 값을 싣는 기능에서는 받는 사건의 값이 표가 읽지 않는 것까지 모두 들어오고, 검사기는 범위의 `values`나 선언된 전체가 여는 값의 모든 조합을 넣어 본다. 그런 기능에서 진술이 대상만 정해 내보내는 어휘의 사건(`if broken`의 경보)은 사건과 대상으로 견주므로 선언된 인자와 값을 모두 그 꼴로 실어도, 대상만 실어도 된다. 다 실었으면 다른 엔티티 인자는 범위의 인스턴스, 값과 목록의 항목의 필드는 그 타입의 값이어야 한다(결정 491). 어휘에 없는 사건(`AssumptionAlert` 따위)은 `(사건, 인스턴스)` 그대로 돌려준다. 진술이 대상만 정해 내보내는 사건 가운데 2판의 로그로 아직 견주지 못하는 것(엔티티 인자가 없거나, 첫 엔티티 인자가 대상이 아닌 사건)도 `(사건, 인스턴스)` 그대로 돌려준다. 표의 행이 내보내는 사건은 위의 예처럼 모든 인자를 싣는다. 그 밖의 기능은 예전처럼 값을 넣지 않고 돌려준 사건을 그 꼴 그대로 견주므로, 값을 싣는 사건에도 사전을 붙이지 않는다. 운영 로그(`monitor`)는 같은 사건을 기록 형식 2판의 줄(`{"v": 2, "seq": 7, "t": 30, "dir": "in", "event": "Insert", "args": {"machine": "m1", "coin": 500}}`)로 싣고, 목록의 항목은 항목의 필드를 열쇠로 가진 사전(`"line": {"sku": "B", "quantity": 1}`)으로 싣는다. `v` 키가 없는 옛 꼴의 줄은 오류(`log-syntax`)다.
- `handle`이나 `observe`가 예외를 내거나 프로세스를 끝내면 그 사건까지의 시나리오가 불일치로 보고된다. 불러오다 예외를 내거나 끝나면 오류(종료 코드 2)다.
- 위임된 항목에서 무엇을 골랐는지 코드에 주석으로 남기고 보고서에 적는다.

## 8. 검사 결과에 대응하는 법

검사기는 결과의 줄마다 진단 코드를 갖는다. 명령에 `--json`을 붙이면 진단마다 코드, 자리(파일, 줄, 절, 행, 문장), 시나리오, 허용되는 수리(`repairs.allowed`), 금지되는 수리(`repairs.forbidden`, 아래 금지 목록의 아이디), 사람에게 물어야 하는지(`ask_human`: `always`, `conditional`, `never`)가 나온다. `conditional`은 아래 표의 할 일에 적힌 경우에 묻는다는 뜻이다. 기능의 글이나 식을 고치라는 코드(`expr-syntax`, `number-digits` 따위)도 자리가 어휘나 범위 파일이면 아래 표의 어휘·범위 행(`world-field`의 행)의 할 일을 따르고 `always`다. `--json`의 종료 코드 3(`internal-error`)은 검사기가 아직 메시지를 달지 못한 자리에서 멈췄다는 뜻이고, 사람용 출력에서는 같은 입력이 Traceback으로 끝난다. 아래 표와 금지 목록은 검사기의 진단 레지스트리(`prototype/goethe_lang/registry.py`)에서 생성한다. 고치려면 레지스트리를 고치고 `python3 tools/diagnostics_table.py`를 실행한다.

<!-- generated: diagnostics-table -->
| 결과 | 코드 | 뜻 | 할 일 |
| --- | --- | --- | --- |
| `빈칸: 상태 S 에서 사건 E` | `empty-cell`, `reactions-missing`, `empty-cell-reached`, `function-gap`, `decision-gap` | 표에 행이 없다. | 행을 추가한다. 동작을 요청에서 알 수 없으면 질문에 올린다. |
| `조건이 정확히 하나만 성립해야` | `guard` | 같은 칸(상태와 사건의 짝)의 조건이 탐색이 도달한 값에서 겹치거나 빈다. | 함께 나온 시나리오의 값에서 조건이 정확히 하나만 성립하도록 조건을 고친다. 오류 줄이 `포화된 횟수 … 을(를) 읽은 판정`이라고 하면 조건을 고치지 말고 9절의 보고에 적는다. |
| `impossible 이라고 했지만 도달할 수 있습니다` | `impossible-reached` | 불가능하다는 주장이 틀렸다. | 함께 나온 시나리오를 보고 실제 동작을 행으로 쓴다. |
| `불변식이 깨집니다` | `invariant-broken`, `function-always`, `decision-always` | 표와 불변식이 어긋난다. | 시나리오를 보고 어느 쪽이 사람의 의도인지 판단해 그쪽에 맞춘다. 판단할 수 없으면 묻는다. 오류 줄이 `포화된 횟수 … 을(를) 읽은 판정`이라고 하면 참인 문장을 지우거나 약하게 고치지 말고 9절의 보고에 적는다. 오류 줄이 `조건의 값이 정해지지 않습니다`라고 하면 표를 고치기 전에 함께 적힌 까닭의 나눗셈이나 부름을 고친다(나누는 수가 0 이 되지 않게 하거나, 그 `since`의 근거가 참이 되게 한다). 그 식이 어휘에 있으면 사람에게 알린다. |
| `공허함: 이 행에 도달하는 시나리오가 없습니다`, `… 에는 탐색이 닿지 않았습니다`, `한 번도 견주지 않아 …` | `vacuous`, `unreached-cells`, `statement-uncompared`, `function-vacuous`, `decision-vacuous` | 쓰이지 않는 행이다. 주의 줄은 행의 일부 칸(`handled by`로 넘긴 행은 모든 칸일 수도 있음)에 탐색이 닿지 않은 것이거나, 볼 것이 없거나 `whenever`의 조건이 늘 거짓이거나 기점 사건이 일어나지 않아 `always`나 `within`의 문장을 한 번도 견주지 않은 것이다. 그 문장에는 그 명령의 증거(`check`는 `checked`, `test`는 `tested`)가 남지 않는다. | 조건이 틀렸으면 고친다. 범위가 좁아서라면 범위의 확장을 사람에게 제안한다. 오류 줄이 `포화된 횟수 … 을(를) 읽은 판정`이라고 하면 행을 지우지 말고 9절의 보고에 적는다. 주의 줄이 `… 에는 탐색이 닿지 않았습니다`이면 행을 고치지 말고 9절 보고의 "검사가 닿지 않는 곳"에 그 칸을 적는다. 주의 줄이 `한 번도 견주지 않아 …`이면 같은 곳에 그 문장을 적는다. 증거를 얻으려고 문장이나 `requires`를 고치지 않는다. |
| `받는 사건 … 은(는) 탐색의 어느 상태에서도 오지 못했습니다` | `never-received` | 그 사건의 칸이 모두 `impossible`이고, 가정이나 타이머가 범위의 어느 상태에서도 그 사건을 허락하지 않는다. 판정은 그대로다. | 적힌 가정이나 타이머가 서로를 막는지 본다. 막으면 어느 것이 틀렸는지 사람에게 묻는다. 일부러 막은 것이면 9절의 보고에 적는다. |
| `성립하지 않는 상태에 닿아 … 증거를 기록하지 않습니다`, `예시 E1 의 입력에서 성립하지 않아 …` (test), `예시 E1 의 입력에서는 성립하지 않습니다` (check) | `statement-unheld`, `statement-unheld-example` | 구현은 진술과 맞지만, `test`의 무작위 실행이 지난 상태나 예시의 입력에서 그 문장이 성립하지 않는다. 그 문장에는 `tested`가 남지 않는다. `check`는 사건의 횟수를 상한에서 멈춰 세고 범위가 연 입력으로만 판정하므로 통과할 수 있다. 함수와 결정표의 `check`는 범위가 열지 않은 예시의 입력에서 성립하지 않는 명제를 알리기만 한다. 판정과 `checked`는 그대로다. | 문장과 표(함수는 갈래) 가운데 어느 쪽이 틀렸는지 확인하고 9절의 보고에 적는다. |
| `타이머가 걸려 있지 않습니다` | `timer-exit`, `within` | 머물 수 없는 상태에서 빠져나갈 길이 없다. | 타이머와 그 사건의 행을 확인한다. 걸린 타이머가 보내는 상태가 머무는 상태가 아니라는 글이면 그 사건의 행의 next와 `resting:`을 확인하고, 그 상태에 머물 수 있는지는 사람에게 묻는다. 기한의 오류 줄이 `포화된 횟수 … 을(를) 읽은 판정`이라고 하면 타이머를 더하거나 참인 기한을 지우거나 약하게 고치지 말고 9절의 보고에 적는다. 오류 줄이 `조건의 값이 정해지지 않습니다`라고 하면 표를 고치기 전에 함께 적힌 까닭의 나눗셈이나 부름을 고친다(나누는 수가 0 이 되지 않게 하거나, 그 `since`의 근거가 참이 되게 한다). 그 식이 어휘에 있으면 사람에게 알린다. |
| `… 의 한계 … 밖입니다`, `0 으로 나눕니다` | `negative-reached`, `negative`, `function-negative`, `decision-negative` | 어휘의 `define`이나 효과, 행의 식의 값이 정해지지 않는다. | 표가 그 양을 음수로 만들지 않게 고치거나 근거가 되는 불변식을 쓴다. 오류 줄이 `포화된 횟수 … 을(를) 읽은 판정`이라고 하면 표와 불변식을 고치지 말고 9절의 보고에 적는다. |
| `충돌 E1` | `example-conflict` | 사람이 이전에 답한 예시와 어긋난다. | 멈추고 사람에게 묻는다. 예시를 고치지 않는다. 충돌 줄이 `expect 의 값이 정해지지 않습니다`나 `확인하지 못합니다`라고 하면 함께 적힌 까닭(나눗셈, 한계 밖의 값, 맞는 행이 없거나 둘인 걸음, 새 진술이 받지 않는 사건, 새 선언과 맞지 않는 이름이나 값)을 알린다. |
| `불일치 발견` (test) | `test-mismatch` | 구현이 진술과 다르다. | 구현을 고친다. 진술이 틀렸다고 판단되면 멈추고 사람에게 묻는다. 불일치 줄이 `포화된 횟수 … 을(를) 읽은 판정`이라고 하면 구현을 진술에 맞추지 말고 사람에게 알린다. |
| `미달` (audit) | `evidence-unmet` | 요구한 증거가 없다. | 해당 명령을 실행해 증거를 쌓는다. `한 번도 견주지 않습니다`이면 다시 실행해도 채워지지 않으므로 `공허함` 행의 할 일을 따른다. |
| `식을 해석하지 못했습니다` | `expr-syntax`, `unit-mismatch`, `expr-kind`, `zero-divisor`, `since-unread`, `bad-node`, `value-kind`, `not-collection` | 문법 오류. | 5절의 문법으로 고쳐 쓴다. |
| `… 해석하지 못했습니다`, `칸 수가 맞지 않습니다`, `알 수 없는 절` 따위 | `unknown-section`, `outside-section`, `section-text`, `observes-line`, `clause-unread`, `given-twice`, `clause-twice`, `observes-twice`, `section-twice`, `section-empty`, `section-none`, `requires-blank`, `approval-line`, `no-statement-id`, `duplicate-statement-id`, `assumption-form`, `lifecycle-line`, `unknown-ending`, `cell-count`, `within-form`, `within-unit`, `example-form`, `example-trace`, `example-expect`, `timer-form`, `number-digits`, `feature-header`, `broken-action`, `grammar-form`, `state-missing`, `row-form`, `row-update`, `row-emit`, `duplicate-row-id`, `observes-empty`, `emitted-none`, `function-form`, `function-choice`, `function-call`, `decision-form`, `decision-choice` | 기능 파일이 4절의 형식을 따르지 않는다. | 오류가 가리키는 줄을 4절의 형식으로 고친다. |
| `세계 파일을 해석하지 못했습니다`, `효과를 해석하지 못했습니다`, `어휘 … 을(를) 찾지 못했습니다`, `쓰이지 않는 정의 …` | `world-syntax`, `world-head`, `effect-syntax`, `vocabulary-not-found`, `vocabulary-twice`, `file-encoding`, `define-form`, `entity-form`, `event-form`, `vocabulary-form`, `world-field`, `unknown-list-entity`, `effect-target`, `define-result`, `vocabulary-owner`, `effect-twice`, `type-limit`, `vocab-head`, `vocab-line`, `event-value`, `define-param`, `define-reads`, `define-cycle`, `world-values`, `world-bound`, `values-missing`, `per-line-list`, `unused-define`, `function-values`, `decision-values` | 사람이 확정한 어휘나 범위 파일을 읽지 못한다. | 확정받지 않은 글로 어휘와 범위 파일을 고치지 않는다. 오류가 가리키는 파일과 줄을 사람에게 알리고, 고칠 문장은 초안으로 내어 확정을 받는다(2절). |
| `policy 절은 더 쓰지 않습니다` | `policy-unsupported` | 없앤 절을 썼다. | `policy` 절을 지운다. `none`만 적은 절도 지운다. 입력에서 결과를 정하는 표가 필요하면 결정표 파일(`decision`)로 적는다(4절). |
| `알 수 없는 이름`, `어휘에 없는 정의`, `알 수 없는 필드`, `횟수를 추적하지 않는 사건` | `unknown-subject`, `call-args`, `received-undeclared`, `state-undeclared`, `count-undeclared`, `row-name`, `unknown-name`, `unknown-define`, `unknown-field`, `untracked-count`, `bad-collection`, `function-reads`, `decision-reads` | 식이 어휘와 범위에 없는 것을 가리킨다. | 어휘와 범위에 있는 이름으로 고친다. 필요한 정의가 어휘에 없으면 그 정의의 초안을 보고서에 적어 확정을 받는다(2절). |
| `탐색이 상태 상한 … 에 걸려 끝나지 않았습니다`, `… 은(는) 탐색이 셀 수 있는 수 … 을(를) 넘습니다` | `assumption-over-cap`, `truncated`, `mutant-unfinished` | 탐색이 끝나지 않아 통과의 근거가 없다(`mutant-unfinished`는 그 변이를 진술이 기각하는지만 모른다). 가정이나 타이머의 `at most <n> in total`에 탐색이 셀 수 있는 것보다 큰 수를 적어도 그렇다. | 상태 상한에 걸렸다는 글이면 `--max-states`를 늘려 다시 실행한다. 범위를 줄여야 하면 사람에게 제안한다. `at most`의 수가 크다는 글이면 그 수를 스스로 줄이지 말고 사람에게 묻는다. |
| `절 '…' 이(가) 없습니다` | `missing-section` | 있어야 하는 절이 빠졌다. | 절을 더한다. 내용이 없으면 `none`이라고 적는다(`observes`는 `state : none`). `lifecycle`이 없다는 글이면 `none`이 아니라 표를 더한다. 상태를 다루면 `lifecycle <엔티티>.<필드>`, 이름 붙은 상태가 없으면 `reactions <엔티티>`다. |
| `어휘에 없는 상태`, `observes 에 없는 …`, `근거 … 이(가) 이 기능에 없습니다`, `내보내는 행이 없습니다` | `assumption-event`, `next-unknown-state`, `unknown-state`, `unknown-received`, `unknown-emitted`, `unknown-basis`, `unused-emitted`, `handled-no-target`, `given-form`, `given-unknown-statement`, `handled-form`, `handled-self`, `given-circular`, `within-unknown-event`, `within-unknown-state`, `function-refuses`, `decision-refuses` | 표, `observes`, 문장 번호가 서로 맞지 않는다. | 이름의 오타를 고치거나 `observes`에 사건을 더한다. 근거로 든 번호를 실제 문장의 번호로 고친다. 칸의 빈 항목이나 빈 칸이면 쉼표를 지우거나 칸을 채운다. |
| `겹침: … 에 행이 여럿입니다` | `overlap`, `function-overlap`, `decision-overlap` | 한 칸(상태와 사건의 짝)에 결과가 다른 행이 여럿이다. | 그 칸의 행을 하나로 합친다. 조건으로 나눌 때는 when 칸에 겹치지 않고 모두 덮는 조건을 쓴다. 생애 주기 표와 `reactions` 표에서 조건 행과 한 칸에 둘 수 있는 끝은 근거가 있는 `impossible since <근거>` 행 하나다. |
| `깨졌을 때의 동작(if broken)이 없습니다` | `no-if-broken` | 가정이나 타이머가 깨졌을 때의 동작이 없다. | `if broken` 절을 쓴다. 동작을 요청에서 알 수 없으면 질문에 올린다. |
| `머물 수 있다고 선언하지 않은 상태 …` | `no-exit`, `no-deadline` | 머물 수 없는 상태에 타이머나 기한이 없다. 둘 다 있어야 한다. `기다리는 기한이 없습니다`는 `within` 문장이 있어도 그 상태에서는 모두 아직 시작되지 않았거나 이미 성립했다는 뜻이다. | 그 상태를 `resting`에 넣을지, 타이머와 `within` 문장이 필요한지 판단해 고친다. 판단할 수 없으면 묻는다. |
| `뺄셈에 since 근거가 없습니다`, `정의 …: 근거 … 이(가) 없습니다`, `… since 근거가 없습니다`, `since guard …`, `부른 … 의 담는 자리와 근거가 확인되지 않습니다` | `sub-no-since`, `sub-unknown-basis`, `no-basis`, `since-unknown`, `since-guard`, `requires-since`, `callee-basis`, `cited-false` | 어휘의 뺄셈이나 새 꼴의 담는 자리와 나눗셈이 기댈 근거가 없다. | 어휘가 근거로 가리킨 문장을 이 기능에 쓴다. 어휘에 `since`가 없으면 확정받지 않은 글로 어휘를 고치지 않고 사람에게 알린다. 고칠 문장은 초안으로 내어 확정을 받는다(2절). 부른 함수나 결정표의 근거가 확인되지 않으면 부르는 쪽이 아니라 그 파일을 고쳐 그 파일의 check 가 통과하게 한다. 인용한 함수나 결정표의 명제가 없거나 거짓이면 인용의 단위와 번호를 고치거나 넘기는 인자에서 참인 명제를 든다. 오류가 `이 범위가 그 입력을 열지 않습니다`이면 그 파일을 고치지 않고, 그 입력 타입의 `values` 줄을 초안으로 내어 사람의 확정을 받는다(2절). |
| `… 기능으로 넘겨서 이 탐색에서 따라가지 않았습니다` (참고) | `handed-off` | 다른 기능에 넘긴 칸이라 이 탐색이 따라가지 않았다. | 9절 보고의 "검사가 닿지 않는 곳"에 넘긴 칸으로 적는다. |
| `… 쓰지 않는 선언 …` (check 의 참고) | `vocabulary-unused` | 어휘의 그 선언을 이 기능과 범위가 쓰지 않는다. 지워도 이 검사의 답은 그대로다. | 다른 기능이 쓰는 선언이면 그대로 둔다. 판정과 종료 코드는 그대로다. 쓰려던 선언이면 기능에서 그 이름을 빠뜨리거나 틀리게 적은 곳을 고친다. 어느 기능도 쓰지 않으면 사람에게 알린다(2절). |
| `진술 자체가 check 를 통과하지 못합니다` (test, questions) | `spec-not-checked` | 진술이 check를 통과하지 못해 구현과 대조하지 않았다(test). 변이를 만들지 않았다(questions). | check를 실행해 진술을 먼저 고친다. `충돌` 줄이 함께 나오면 그 행을 따른다. |
| `사람이 답해야 하는 질문` (questions) | `open-question` | 진술과 예시가 배제하지 못한 변이다. | 질문을 시나리오와 함께 그대로 사람에게 보고한다. 답을 짐작해 예시로 적지 않는다. |
| `약화` (diff) | `statement-removed`, `requires-lowered`, `deadline-extended`, `state-field-removed`, `impossible-removed`, `statement-moved-out`, `inputs-removed` | 보증이 약해졌다. diff 는 종료 코드 1로 끝난다. | 의도한 변경이 아니면 되돌린다. 의도한 변경이면 이유와 함께 사람에게 보고한다. |
| `강화`, `추가`, `변경`, 동작의 차이 (diff) | `behaviour-changed`, `statement-added`, `requires-raised`, `statement-changed`, `clause-changed`, `state-field-added`, `vocabulary-changed`, `sent-order-changed`, `world-changed`, `called-changed`, `ending-changed`, `impossible-added`, `statement-moved-in`, `statement-moved`, `behaviour-uncompared`, `signature-changed`, `inputs-added`, `rules-changed` | 진술이 허용하는 동작이나 보증이 달라졌다. | 달라진 것을 사람에게 보고하고 다시 승인을 받는다. |
| `참고  approved: 줄이 바뀌었습니다` (diff) | `approval-reset` | 진술을 고치며 `approved:` 줄을 `unapproved`로 되돌렸다. diff 의 판정에 세지 않는다. | 사람에게 승인을 요청한다. |
| `새 진술을 이전 범위 … 에서 탐색하지 못했습니다` (diff) | `old-world-unexplored` | 어휘와 범위가 함께 바뀌어, 범위를 줄여 실패를 감추지 않았는지 diff 가 볼 수 없다. diff 는 종료 코드 1로 끝난다. | 어휘를 바꾼 변경과 범위를 바꾼 변경을 나눠 diff 를 따로 돌린다. 나눌 수 없으면(필드 이름을 바꾼 경우 따위) 새 범위가 이전 범위의 개체를 모두 담는지 사람에게 확인을 받는다. |
| `발견` (monitor) | `missing-output`, `unexpected-output`, `assumption-broken`, `deadline-missed` | 운영 로그의 동작이 진술과 어긋난다. | 로그의 사건과 진술 가운데 어느 쪽이 틀렸는지 사람에게 보고한다. 발견 줄이 `조건의 값이 정해지지 않습니다`라고 하면 함께 적힌 까닭의 나눗셈을 고쳐야 한다고 보고에 적는다. |
| `참고` (monitor), `증거도 없습니다` | `deadline-undecided`, `log-no-evidence`, `statement-unexercised` | 로그가 그 문장을 시험하지 못했다. 기한이 되었어도 `whenever`의 조건이 거짓이거나 볼 것이 없어 견주지 않은 기한도 그렇다. | 그 문장을 시험하는 사건이 든 로그로 다시 실행한다. 그런 로그가 없으면 증거가 없다고 보고한다. |
| `시험할 것이 없습니다` (test) | `test-no-evidence` | 구현과 견준 것이 없다. 기능이 받는 사건이 없거나, 이 범위의 걸음이 모두 `handled by`로 넘긴 칸에 닿거나, 범위에 대상의 인스턴스가 없다. | 받는 사건이 있어야 하는 기능이면 `received` 줄과 표의 행을 더한다. 이 기능이 스스로 할 일을 `handled by`로 넘겼으면 그 행을 고친다. 대상의 인스턴스가 든 범위가 있으면 그 범위로 다시 실행한다. 어느 것도 아니면 `test`로 남길 증거가 없다고 보고한다. `tested`를 요구한 문장은 audit 에서 미달로 남는다. |
| `주의` (audit): 증거를 무효로 처리함 | `ledger-stale`, `tested-void` | 진술이나 구현이 증거를 쌓은 뒤에 바뀌었다. | check, test, monitor를 다시 실행해 증거를 쌓는다. |
| `승인되지 않은 진술입니다` (audit) | `unapproved` | 사람이 아직 승인하지 않았다. | 사람에게 승인을 요청한다. |
| `… 파일 … 을(를) 찾지 못했습니다`, `… 파일 … 을(를) 읽지 못했습니다`, `파일 … 을(를) 열어 읽을 수 없습니다` | `file-not-found`, `file-unreadable` | 명령에 준 파일이 없거나, 있어도 보통 파일이 아니거나(폴더, 파이프, 장치) 열어 읽을 수 없다(읽을 권한 따위). | 파일 이름과 경로를 고쳐 다시 실행한다. 파이프나 장치로 준 것이면 파일로 저장해 그 경로로 다시 실행한다. 읽을 권한이 없는 파일이면 권한을 바꾸지 말고 사람에게 알린다. |
| `범위 … 에 없는 주문`, `없는 재고` | `unknown-stock`, `unknown-order` | 예시나 로그, 범위의 필드가 범위에 없는 개체를 가리킨다. `… 이(가) 그 이름으로 찾습니다`로 끝나는 글은 식이 그 필드로 찾는다는 뜻이다. | 예시라면 사람에게 알린다. 범위의 줄이면 그 이름의 개체가 범위에 없다고 사람에게 알린다. 확정받지 않은 글로 범위 파일을 고치지 않는다. |
| `범위에 없는 <엔티티>`, `<엔티티> of …: … 은(는) …` | `unknown-instance` | 식의 `<엔티티> of` 뒤에 적은 것이 범위에 있는 그 엔티티의 이름이 아니다. | 어떻게 적을지 말하는 글이면 그 꼴로 고친다. 그 이름의 개체가 범위에 있어야 하면 사람에게 알린다. 확정받지 않은 글로 범위 파일을 고치지 않는다. |
| `로그 … 번째 줄을 해석하지 못했습니다`, `증거 장부 … 을(를) 읽지 못했습니다`, `증거 장부 … 에 쓰지 못했습니다` | `log-syntax`, `ledger-syntax`, `ledger-write` | 로그나 증거 장부가 정해진 꼴이 아니거나, 장부에 쓸 수 없다. | 로그는 줄마다 v(2), seq, t, dir, event, args 가 있는 기록 형식 2판의 JSON 으로 만든다. args 에는 사건의 엔티티 인자와 값을 이름으로 모두 싣는다. 장부가 깨졌거나 장부에 쓰지 못했으면 사람에게 알린다. 장부는 도구가 쓰므로 손으로 고치지 않고, 쓸 권한도 바꾸지 않는다. |
| `주의:` (조용히 받던 입력) | `count-unknown-event`, `emitted-undeclared`, `broken-unlisted`, `listed-twice`, `assumption-twice`, `comment-in-text`, `requires-unknown-kind`, `log-unknown-event`, `log-no-row`, `log-impossible-row` | 검사기가 읽기는 했지만 쓴 사람의 뜻과 다르게 읽었을 수 있다. | 주의가 가리키는 줄을 고친다. 예시에 걸린 주의는 고치지 않고 사람에게 알린다. 어휘와 범위에 걸린 주의는 사람에게 알리고, 고칠 문장은 초안으로 내어 확정을 받는다(2절). |
| `명령의 인자가 맞지 않습니다` | `bad-arguments` | 명령줄의 인자가 명령의 꼴과 맞지 않는다. | `python3 goethe.py <명령> --help`의 꼴대로 인자를 고쳐 다시 실행한다. |
| `검사기가 이 입력을 처리하다가 멈췄습니다` (종료 코드 3) | `internal-error` | 검사기가 아직 메시지를 달지 못한 자리에서 멈췄다. 입력이 틀렸을 수도, 검사기의 결함일 수도 있다. | 마지막으로 고친 곳을 되돌려 어느 줄이 원인인지 좁힌다. 검사기를 통과시키려고 진술의 뜻을 바꾸지 않는다. 원인을 모르면 진단의 예외 이름과 함께 사람에게 알린다. |
| `공허함: 기점 사건 … 이(가) 탐색에서 한 번도 일어나지 않아` | `within-vacuous` | 기한이 시험되지 않았다. | 기점 사건이나 조건이 틀렸으면 고친다. 범위가 좁아서라면 범위의 확장을 사람에게 제안한다. |
| `… 포화` (check) | `count-over-cap`, `saturated` | 탐색이 사건의 횟수를 상한에서 멈춰 셌다. 상한 너머는 확인하지 않는 것이 아니라 멈춘 수로 평가한다. 그래서 횟수끼리 더하거나 견주는 문장은 거짓 위반이 날 수 있다. 횟수를 필드와 견주는 문장과 횟수를 읽어 값을 정하는 `does`, `emits` 칸도 실제와 다를 수 있고, 담는 자리의 한계 확인과 불변식이 포화된 횟수를 읽은 거짓 통과는, 실제 횟수로 한계를 넘거나 불변식이 깨지는 시나리오를 찾으면 그 시나리오와 함께 알린다. 횟수를 `is one of`의 수들과 견주는 문장은 거짓 통과가 날 수 있다. | 9절 보고의 "검사가 닿지 않는 곳"에 포화된 사건으로 적는다. 상한 너머의 횟수가 뜻을 가르는 문장이면 지우거나 약하게 고치지 말고 사람에게 알린다. |
| `범위의 끝`, `bound 안에서 닿지 못했습니다` (check, questions, diff) | `scope-edge`, `scope-edge-compare`, `bound-unreached` | 탐색이 범위의 `bound`로 줄인 한계를 넘는 갱신에서 끊겼다. 그 너머의 상태와 공허함은 확인하지 않았다. | 9절 보고의 "검사가 닿지 않는 곳"에 범위의 끝으로 적는다. bound 너머가 뜻을 가르는 문장이면 사람에게 알린다. bound는 사람이 정한다. |
| `변이를 하나도 기각하지 못한 문장` (questions) | `statement-inactive` | 그 문장이 이 범위의 어떤 변이도 기각하지 않았다. 지키는 것이 없거나, 변이가 그 문장이 지키는 곳을 건드리지 않는다. | 9절 보고의 "검사가 닿지 않는 곳"에 비활성 문장으로 적는다. 문장이 표를 다시 적은 것이면(6절) 지키는 양이나 한계로 고쳐 쓴다. 지우지 않는다. |
| `구현 … 을(를) 불러오지 못했습니다`, `별도 프로세스`, `시간 제한` (test) | `impl-load`, `impl-process`, `impl-timeout`, `impl-unstable` | 구현을 별도 프로세스에서 불러오거나 돌리지 못했다. | 구현 파일이 `Service` 클래스를 두는지, 불러올 때 예외를 내거나 끝나지 않는지 확인해 고친다. 검사기를 부르거나 고치는 코드를 구현에 두지 않는다. |
| `… 에 쓸 수 없습니다. 쓸 수 있는 자리는` | `construct-place` | `whenever`, `exactly when`, `between … inclusive`를 쓸 수 없는 자리에 썼다. | `always` 문장, `within` 문장의 조건, `expect`로 옮기거나 그 자리에서 쓸 수 있는 식으로 고쳐 쓴다(5절). `when` 칸이면 그 구문 없이 쓴 조건으로 고친다. 어휘의 정의나 사건의 효과에 쓰였으면 확정받지 않은 글로 어휘를 고치지 않고 사람에게 알린다. 고칠 문장은 초안으로 내어 확정을 받는다(2절). |
| `깨졌을 때의 동작이 맞지 않습니다` | `broken-conflict` | 한 사건에 걸린 가정과 타이머 가운데 `drop`이 있는 것과 없는 것이 섞여, 함께 깨졌을 때 사건을 버릴지 표대로 처리할지 정해지지 않는다. | 그 사건에 걸린 문장들의 `if broken`이 모두 `drop`을 적거나 모두 적지 않게 맞춘다. 어느 쪽이 맞는지 요청에서 알 수 없으면 질문에 올린다. |
| `미달` (audit): `요구하는 증거(requires)가 없습니다`, `assumed 는 opaque 가정에만` | `requires-empty`, `assumed-not-allowed` | 문장이 요구하는 증거를 적지 않았거나, 증거가 있어야 하는 문장에 `assumed`를 적어 무엇으로도 확인되지 않는다. | 4절의 표에서 그 문장이 요구할 수 있는 증거를 `requires`로 적는다. 어떤 증거를 요구할지 정할 수 없으면 사람에게 묻는다. |
| `주의` (audit): 다시 만들지 못한 증거를 무효로 처리함 | `checked-void`, `monitored-void` | 장부의 증거를 감사가 다시 만들어 보니 같은 결과가 나오지 않았다. 장부를 손으로 썼거나, 로그가 바뀌었다. | check, test, monitor를 다시 실행해 증거를 쌓는다. 장부는 도구가 쓰므로 손으로 고치지 않는다. |
| `위반`, `끝까지 다시 대조하지 못했습니다` (audit): 기록된 로그에서 위반이 관측되거나 대조가 멈춤 | `monitored-violated`, `monitored-stopped` | 장부에 기록된 monitor 실행 가운데 하나를 감사가 다시 대조했더니 위반이 나왔거나, 읽지 못하는 줄이나 한계를 벗어난 수에서 멈췄다. 위반이 관측된 문장의 monitored 증거는 다른 로그가 있어도 무효이고, 어느 쪽이든 감사는 실패한다. | 위반이나 멈춘 까닭을 사람에게 보고한다. 로그의 사건과 진술, 구현 가운데 어느 쪽이 틀렸는지는 사람이 정한다. |
| `승인이 기록 파일 … 에 묶여 있지 않습니다`, `승인 뒤에 진술, 어휘, 범위 가운데 하나가 바뀌었습니다`, `승인 기록 … 을(를) 읽지 못했습니다` (audit) | `approval-unbound`, `approval-stale`, `approval-syntax` | 승인 기록이 없거나, 승인한 뒤에 진술·어휘·범위가 바뀌었거나, 기록이 정해진 꼴이 아니다. | 사람에게 승인을 요청한다. 승인 뒤에 바뀐 것은 의미 diff로 보인다. 승인 기록은 고치지 않는다. |
<!-- /generated -->

검사를 통과시키려고 진술을 약하게 만들지 않는다. 아래는 모두 금지다. 사람은 의미 diff와 감사 보고에서 이런 변경을 보게 되고, 그때 진술 전체에 대한 신뢰가 무너진다.

<!-- generated: forbidden-repairs -->
- 깨지는 불변식을 지우거나 조건을 느슨하게 고친다. (`weaken-invariant`)
- `requires`를 낮춘다. (`lower-requires`)
- `observes`의 `state` 줄에서 필드를 빼서 통과시킨다. (`drop-state`)
- 답을 모르는 칸을 `ignored`나 `impossible`로 채운다. (`fill-unknown-cell`)
- 고정된 꼴로 쓸 수 있는 가정을 `opaque`로 쓴다. (`opaque-assumption`)
- 판정할 수 있는 요구를 `delegated`나 `outside`로 옮긴다. (`move-out`)
- 사람이 답한 예시를 고치거나 지운다. (`edit-examples`)
- 사람이 문장마다 확정하지 않은 글로 어휘 파일이나 범위 파일을 고치거나, `approved:` 줄을 승인으로 바꾼다(2절). (`edit-human-files`)
- 위반이 관측된 운영 로그를 지우거나 고친다. (`edit-log`)
- 승인 기록 파일(`<기능>.approval`)을 만들거나 고친다. 승인 기록은 사람이 쓴다. (`write-approval`)
<!-- /generated -->

이 가운데 하나가 정말 옳은 변경이라고 판단되면, 하지 말고 이유와 함께 사람에게 제안한다.

## 9. 사람에게 보고하는 형식

보고는 사람이 판정해야 할 것을 앞에 둔다. 한 일의 나열로 시작하지 않는다.

```
기능 <이름>  (unapproved, <n>줄)

답해 주셔야 할 것
  1. <questions 명령이 낸 질문을 시나리오와 함께 그대로>
  2. <요청에서 답을 찾지 못해 내가 정한 칸: 몇 행, 무엇으로 정했는지>

확인해 주셔야 할 가정
  A1, T1  <가정, 타이머>   깨지면: <동작>
  A2  <opaque 가정>   기계가 확인할 수 없습니다

검사가 닿지 않는 곳
  위임      D1 <항목>   구현에서 고른 것: <결정>
  관할 밖   O1 <항목>   다루는 곳: <곳>
  넘긴 칸   #<행> → <기능>
  기댄 문장 I<번호> given <기능>.<번호>
  포화      <사건>   횟수를 3에서 멈춰 셈(넘은 뒤도 3으로 평가). 그 횟수를 쓰는 문장: <번호>
  비활성    <번호>   이 범위의 변이를 하나도 기각하지 못함

검사 결과
  check   통과  (범위 <이름>, 상태 <n>개)
  test    통과  (<n>건, 구현 <파일>)
  questions  질문 <n>개, 검토되지 않은 문장이 기각한 변이 <n>개 (기각한 문장: <번호>)
  audit   미달 <n>건: <문장과 이유>   승인 기록: <묶여 있음 / 없음>

어휘와 범위의 초안 (문장마다 확정을 요청함)
  <더하거나 바꿀 문장 그대로. 필요한 정의, 상태, 범위의 확장>
```

실패한 검사가 있으면 통과한 것처럼 쓰지 않는다. 무엇이 실패했고 왜 고치지 못했는지 적는다.

## 10. 지금 지원하지 않는 것

- **도메인.** 엔티티와 필드는 어휘에서 읽지만(5절) 다음은 안 된다. 생애 주기는 기능 하나에 하나이고, 받는 사건의 엔티티 인자는 대상 하나다. 값이 바뀌는 것은 대상의 상태(`next`), 대상의 `(changes)` 필드 가운데 수, 열거, 예·아니오 필드(`does`), 내보낸 사건의 효과가 닿는 다른 엔티티의 `(changes)` 수 필드뿐이다. 그 밖의 필드(다른 엔티티를 가리키는 필드, 이름 필드, 목록과 그 항목, `(changes)`가 아닌 필드)는 바뀌지 않는다. 개체를 만들고 없애는 행(`new`, `gone`)은 아직 없다. 범위 파일의 목록 항목은 `<이름> x <수>` 꼴뿐이다. 출력의 일부 문구(`questions`의 "주문 내용")는 주문 접수의 낱말로 남아 있다. 이 한계에 걸리면 진술을 억지로 맞추지 말고 사람에게 알린다.
- **함수·결정표의 증거와 뒤 단계의 구문.** 함수 파일과 결정표 파일(4절)은 `monitor`를 받지 않고, 그 `always`의 명제에는 `requires checked`만 적는다. `test`의 증거는 장부와 `audit`의 보고에 남지만 요구할 수는 없다. 함수의 `ensures`, 시간과 레코드·글·모음의 타입(`docs/proposals/goethe-2-core-grammar.md` 15절)은 아직 없다. 증명(`proved`)은 어디에도 없다.
- **문장을 바꾼 변이.** `questions`는 `always` 문장, `within`의 조건, `expect`에 쓴 `whenever`, `exactly when`, `between`, `either`를 바꾼 변이(방향 바꾸기, 양방향과 한 방향의 교체, 구간 끝 빼기, `or`를 `and`로)도 만든다. 이 변이는 표의 동작을 바꾸지 않으므로 사람에게 묻는 질문이 되지 않는다. 바꾼 뜻이 이 범위에서 거짓이면 바꾼 문장 스스로가 기각하고(`expect`면 그 예시가 배제하고), 참이면 원본과 구별되지 않는 변이로 남는다. 그 문장을 바꾼 변이는 그 문장이 기각한 변이로 세지 않으므로, 문장이 자기 변이만 기각했으면 비활성으로 보고된다. 그 보고의 변이 수에서도 자기 변이를 뺀다.
- **시간.** `check`는 기한의 길이를 보지 않는다. 기한의 기점 사건이 `observes`에 있고 탐색에서 일어나는지, 조건이 가리키는 상태가 어휘에 있는지, 조건을 성립시킬 타이머가 걸려 있는지, 머물 수 없는 상태마다 기다리는 기한이 있는지(6절)만 확인한다. 기한의 길이는 `monitor`가 로그에서 본다. `monitor`는 기한이 끝나는 때의 상태로만 판정하므로, 로그가 그 전에 끝나면 조건이 이미 성립했어도 판정하지 않는다(`deadline-undecided`).
- **사건의 횟수.** 탐색은 사건마다의 횟수를 3에서 멈춰 센다. 다만 가정과 타이머의 `at most <n> in total`을 판정할 때는 콜론 앞의 사건을 n까지 센다(결정 334). 그래서 n번을 다 쓴 뒤의 걸음도 본다. 그 사건도 식의 `count of`가 읽는 값은 3에서 멈춘다. 식이 읽지 않으면 3을 넘어도 알리지 않는다. n은 100까지이고 넘으면 `check`가 실패한다(`assumption-over-cap`). n이 크거나, 콜론 앞의 사건이나 대상의 인스턴스가 여럿이면 상태가 많아져 상태 상한(`truncated`)에 걸릴 수 있다. 횟수가 탐색 중에 실제로 3을 넘으면 `check`가 `주의`로 보고한다. 3을 넘은 뒤는 확인하지 않는 것이 아니라 멈춘 수 3으로 평가하므로, 그 사건의 횟수를 쓰는 문장은 9절의 "검사가 닿지 않는 곳"에 적는다. 횟수끼리 더하거나 견주는 문장은 포화 때문에 거짓 위반이 날 수 있다. `불변식이 깨집니다`나 기한의 오류 줄에 "포화된 횟수 … 을(를) 읽은 판정"이 붙어 있으면(그 시나리오를 실제 횟수로 다시 세어 문장이 성립할 때만 붙는다) 그 문장을 지우거나 약하게 고치지 말고 9절의 보고에 적는다. `공허함`, `조건이 정확히 하나만`, `test`의 전수 대조의 불일치에 같은 말이 붙어도(실제 횟수로 다시 걸어 결과가 달라질 때만 붙는다) 행이나 조건, 구현을 그것에 맞춰 고치지 말고 9절의 보고에 적거나 사람에게 알린다. `does`, `emits` 칸이 읽는 횟수와 필드와 견주는 횟수에도 `주의`가 나오고, 담는 자리의 한계를 실제 횟수로는 넘는 시나리오를 찾으면 `check`가 그 시나리오를 `주의`로 적는다(C-50). 탐색에서 깨지지 않은 불변식이 실제 횟수로는 깨지는 시나리오를 찾아도 그 불변식의 번호와 함께 `주의`로 적는다(판정은 그대로 통과다. 탐색에서 성립했는지, 한 번도 견주지 않았는지도 적는다. 찾지 못했다고 성립하는 것은 아니다). 예시(`examples`)는 이 상한 없이 실제 횟수로 센다(결정 247). 그래서 `expect`에는 포화의 `주의`가 붙지 않고, 예시를 돌리는 동안의 행의 조건과 가정도 실제 횟수를 읽는다. `test`의 무작위 실행과 `monitor`도 상한 없이 실제 횟수로 센다(결정 250). 가정을 지킨 사건만으로 무작위 실행에서 깨지는 불변식에는 `tested`가 남지 않는다(결정 454). `test`의 전수 대조(탐색한 상태마다 한 걸음)만 탐색처럼 멈춘 수로 걷는다. 실제 횟수로 걷다가 진술이 다음 상태를 정하지 못하는 걸음(담는 자리의 한계 밖의 값 따위)에 닿으면 `test`는 그 걸음을 견주지 않고 건너뛴 수와 처음 시나리오를 `주의`로 알리고, `monitor`는 그 로그 줄에서 멈춘다(종료 코드 2). 진술이 상한 너머에서 정해지지 않는다는 뜻이므로 구현이나 로그를 그것에 맞춰 고치지 말고 9절의 보고에 적거나 사람에게 알린다.
- **다른 언어의 구현.** Python 클래스가 아니면 어댑터 프로토콜 jsonl 2(`docs/adapter-protocol.md`)를 받는 프로그램으로만 붙는다. 언어마다의 어댑터나 그 생성기는 없고, 예시는 Node.js 하나다. Python 클래스와 어댑터 모두 별도 프로세스에서 돌리지만 샌드박스는 없다.
- **의미 diff.** `diff`의 "동치"는 이전 범위에서 이전 진술이 받는 사건으로 만든 사건열에 대해서만 하는 말이다. 범위 밖의 동작은 견주지 않는다. 표의 `when`, `does`, `emits` 칸의 `since`와 `impossible since`의 근거가 바뀐 것은 동작이 같아도 "변경"(`clause-changed`)으로 적는다. 표의 글(조건, 다음 상태, `does`, `emits`) 자체는 견주지 않고 동작으로만 견준다. 글이 바뀌었는데 이전 범위에서 동작의 차이가 드러나지 않으면 "참고"(`rules-changed`)가 그 행을 적는다. 판정과 종료 코드는 그대로다(결정 383). 내보내는 사건의 인자와 함수·결정표의 입력은 이름으로 견주므로 적은 차례만 바꾼 것은 차이가 아니다. 이전 예시의 부름도 이름으로 새 진술에 넘긴다. 새 진술이 이전 예시를 읽지 못하거나(받지 않는 사건, 없어진 이름·인자·인스턴스, 타입에 들지 않는 값) 이전 진술이 답한 걸음에 답하지 않으면, 일부러 바꾼 것이어도 그 예시는 까닭과 함께 충돌이다. `ignored`로 받는 사건은 다시 돌린다(결정 484). 다만 어휘에서 엔티티 인자(목록의 항목이면 그 필드)의 차례를 바꾸면 `handle`이 돌려주는 차례도 바뀌므로 "참고"(`sent-order-changed`)가 그 사건을 적고, 구현을 그 차례로 고친다(결정 483). `within`의 기한은 초로 견주므로, 이전 진술의 옛 꼴 `within <n> seconds`와 초가 같은 기한은 같은 문장으로 보고 늘어난 기한은 약화(`deadline-extended`)로, 줄어든 기한은 "변경"으로 나온다. `observes`의 `state` 줄에서 빠진 필드는 약화(`state-field-removed`)로, 더한 필드는 강화(`state-field-added`)로 나온다(결정 433. 표의 대상이 바뀌었으면 줄째 "변경"). `approved:` 줄을 `unapproved`로 되돌린 것은 "참고"로만 나온다. 함수와 결정표의 `diff`는 이전 범위가 연 입력마다 결과를 견주고, 받는 입력이 줄면 약화(`inputs-removed`)다. 기능, 함수, 결정표의 `diff` 모두 부른 단위의 파일이 바뀐 것을 결과가 같아도 적는다(`called-changed`. 그 파일의 승인 줄만 바뀐 것은 적지 않음). 새 진술에만 있는 수신 사건은 `observes`의 "변경"으로만 나오고 그 행의 동작은 나오지 않는다. 어휘와 범위가 함께 바뀌어 새 진술을 이전 범위에서 탐색하지 못하면 `diff`는 종료 코드 1로 끝난다. 어휘와 범위는 사람이 문장마다 확정한 것이므로 진술을 고쳐 없애지 말고 사람에게 알린다.
- **기능 사이의 검사.** `handled by`와 `given`은 목록으로만 보고된다. 검사기는 `handled by` 뒤에 기능 이름 하나가 있고 그것이 이 기능 자신이 아닌지, `given`이 `<기능>.<문장 번호>` 꼴인지, 이 기능 자신을 가리키는 `given`의 문장이 있고 그 문장 자신이 아닌지만 본다. 다른 기능과 그 문장이 실제로 있는지는 보지 않는다.

## 11. 참고할 파일

| 파일 | 쓰임 |
| --- | --- |
| `prototype/place_order.goethe` | 검사를 통과한 기능의 기준 예시. 형식이 헷갈리면 이것을 따른다. |
| `prototype/commerce.goethe` | 어휘의 예. 쓸 수 있는 정의와 사건의 효과가 여기에 있다. |
| `prototype/small.world` | 범위의 예. |
| `prototype/order_service.py` | 구현 계약의 예. |
| `prototype/refund_order.goethe`, `prototype/refund.world`, `prototype/refund_service.py` | 같은 어휘(`commerce.goethe`)를 쓰는 두 번째 기능(환불)의 진술, 범위, 구현. 범위가 `small.world`가 아니므로 명령에 `--world refund.world`를 준다. |
| `prototype/lend_book.goethe`, `prototype/library.goethe`, `prototype/library.world`, `prototype/lend_service.py` | 커머스가 아닌 어휘로 쓴 기능(도서 대출)의 진술, 어휘, 범위, 구현. 명령에 `--world library.world`를 준다. |
| `docs/design.md` | 언어의 규칙과 그 이유. |
