# 부록 가. 문법 요약

이 부록은 검사기가 받는 문법을 EBNF에 가까운 꼴로 모은 것입니다. 검사기의 파서(`goethe-lang/prototype/goethe_lang/`의 `syntax.py`, `expr.py`, `function.py`, `decision.py`)를 읽고 손으로 옮겼습니다. 문법 파일에서 만든 것이 아니므로 파서와 어긋날 수 있고, 어긋나면 파서가 맞습니다. 규칙마다 파서의 자리를 3절의 표에 댔습니다.

## 1. 읽는 법

| 표기 | 뜻 |
| --- | --- |
| `"낱말"` | 그대로 적는 낱말이나 기호 |
| `a b` | a 다음에 b |
| `[ a ]` | a가 없거나 하나 |
| `{ a }` | a가 없거나 여럿 |
| `( a )` | 묶음 |
| `이름` | 영문자나 `_`로 시작하고 영문자, 숫자, `_`가 이어지는 낱말 |
| `수` | 정수. 타입의 한계, 식의 수, 범위의 필드의 값과 `values`, `bound` 줄, 사건열의 값에는 음수도 적습니다(`-5`, `-`와 숫자는 붙입니다). 그 밖의 자리(목록 항목의 수, 횟수, 기한, 번호)는 0 이상입니다. 4300자리까지 적습니다 |
| `글` | 줄 끝까지의 아무 글 |
| `⏎` | 줄바꿈. 줄의 맨 앞에서 시작하는 줄과 들여 쓴 줄을 가릅니다 |

세로 막대 하나로 나눈 `a | b`는 a 또는 b입니다. 모든 파일에서 줄의 `--`부터 줄 끝까지는 주석이고, 줄 끝의 공백과 빈 줄은 뜻이 없습니다.

## 2. 규칙

어휘 파일입니다. 줄의 맨 앞에서 시작하는 줄이 선언의 머리이고, 들여 쓴 줄이 그 내용입니다.

```
어휘 파일   = 어휘 머리 ⏎ { 선언 } ;
어휘 머리   = "vocabulary" 이름 [ "owner:" "human" ] "grammar:" "2" ;
선언        = 타입 | 엔티티 | 정의 | 사건 ;
타입        = "type" 이름 "is" ( "integer" [ 이름 ] "," 한계 { "," 한계 }
                               | "one of" 이름 { "," 이름 } | "yes or no" ) ⏎ ;
한계        = "between" 수 "and" 수 "inclusive" | "at least" 수 | "at most" 수
            | "step" 수 | "one of" 수 { "," 수 } ;
엔티티      = "entity" 이름 ⏎ { 들여쓰기 이름 ":" 필드 타입 [ "(changes)" ] ⏎ } ;
필드 타입   = "one of" 이름 { "," 이름 }
            | "list of" 이름
            | "yes or no"
            | 이름 ;
정의        = "define" 이름 [ "(" [ 인자 { "," 인자 } ] ")" ] ":" 결과 타입 ⏎                (인자가 없으면 괄호를 빼도 됨)
              들여쓰기 "is" ( 식 | 조건 ) ⏎ { 들여쓰기 본문의 이어짐 ⏎ } ;       (since 근거는 본문의 식 끝에. 다음 줄에 적어도 됨)
인자        = 이름 [ ":" 이름 ] ;
사건 인자   = 이름 [ ":" ( 이름 | "yes or no" ) ] ;
결과 타입   = "yes or no" | 필드 타입 ;
사건        = "event" 이름 "(" [ 사건 인자 { "," 사건 인자 } ] ")" ⏎
              [ 들여쓰기 "effect:" 효과 대상 ( "increases" | "decreases" ) "by" 식 ⏎ ] ;
효과 대상   = 엔티티의 소문자 이름 "of" 경로 이름 | 경로 "." 이름 ;
```

범위 파일입니다. `world` 줄은 꼭 한 번 적고, 첫 줄이 아니어도 됩니다. 어느 줄이든 들여 써도 되고 쓰지 않아도 됩니다. 인스턴스 줄의 낱말 사이는 빈칸 하나입니다. `values` 줄은 15장 4절에서 봅니다. `bound` 줄은 `(changes)`를 붙인 수 필드의 위 한계를 범위에서 줄입니다(결정 109).

```
범위 파일   = { 범위 줄 ⏎ } "world" 이름 ⏎ { 범위 줄 ⏎ } ;
범위 줄     = 인스턴스 | 여는 값 | 줄인 한계 ;
인스턴스    = 이름 " " 이름 ":" [ "-" | 항목 { "," 항목 } ] ;
항목        = 이름 " " ( 수 | 이름 )
            | 이름 " x " 수 ;
여는 값     = "values" 이름 ":" ( "all" | ( 수 | 이름 ) { "," ( 수 | 이름 ) } ) ;
줄인 한계   = "bound" 이름 "." 이름 ":" "up to" 수 ;
```

기능 파일입니다. 첫 줄은 파일의 맨 첫 줄이어야 합니다. 절의 머리는 줄의 맨 앞에서, 절의 내용은 들여 써서 적습니다.

```
기능 파일   = "feature" 이름 "uses" 이름 "grammar:" "2" ⏎ [ 승인 ⏎ ] { 절 } ;
승인        = "unapproved" | "approved" ":" 글 ;
절          = "assumes" ⏎ ( 없음 | 가정 { 가정 } )
            | "observes" ⏎ { 관찰 줄 }
            | "lifecycle" 이름 "." 이름 "resting:" 이름 { "," 이름 } ⏎ { 행 } [ 증거 요구 ⏎ ]
            | "reactions" 이름 ⏎ { 반응 행 } [ 증거 요구 ⏎ ]              (lifecycle과 둘 가운데 하나)
            | "always" ⏎ ( 없음 | 불변식 { 불변식 } )
            | "within" ⏎ ( 없음 | 기한 문장 { 기한 문장 } )
            | "delegated" ⏎ ( 없음 | 문장 번호 문장 글 { 문장 번호 문장 글 } )
            | "outside" ⏎ ( 없음 | 문장 번호 문장 글 { 문장 번호 문장 글 } )
            | "examples" ⏎ ( 없음 | 예시 { 예시 } ) ;
없음        = "none" ⏎ ;
불변식      = 문장 번호 문장 글 { 부속 절 } ;                       (문장 글이 조건)
기한 문장   = 문장 번호 문장 글 { 부속 절 } ;                       (문장 글이 기한)
예시        = 문장 번호 "trace:" [ 사건열 ] ⏎ { 부속 절 } ;         (사건열이 없으면 시작 상태. expect 부속 절이 꼭 있음)
문장 번호   = 대문자 하나 수 ;
문장 글     = 글 ⏎ { 들여쓰기 글 ⏎ } ;        (뒤의 줄은 문장 번호로도 부속 절의 낱말로도 시작하지 않는 줄)
부속 절     = ( "if broken" [ ":" ] 동작 { "," 동작 }
              | "requires" [ ":" ] 증거 { "," 증거 }
              | "given" [ ":" ] 이름 "." 이름 { "," 이름 "." 이름 }
              | "expect" [ ":" ] 조건
              | "since" [ ":" ] 글 ) ⏎ ;
가정        = 문장 번호 문장 글 { 부속 절 } ;                       (문장 글이 제약이거나 "opaque:" 글)
제약        = 이름 { "," 이름 } ":" "only after" 이름 "," "at most" 수 "in total" ;
동작        = "drop" | "emit" 이름 ;
관찰 줄     = "received" ":" 이름 { "," 이름 } ⏎
            | "emitted" ":" 이름 { "," 이름 } ⏎
            | "state" ":" 글 ⏎
            | "timer" 이름 ":" 제약 [ "; if broken:" 동작 { "," 동작 } ] ⏎ ;
행          = "|" 행 번호 "|" 상태들 "|" 사건들 "|" 조건 칸 "|" 이름 "|" 바꿈 "|" 내보냄 "|" ⏎
            | "|" 행 번호 "|" 상태들 "|" 사건들 "|" 끝 "|" ⏎
            | "|" "#" "|" "in" "|" "on" "|" "when" "|" "next" "|" "does" "|" "emits" "|" ⏎ ;   (첫 행 위에 꼭 적음. 거듭 적어도 받음)
반응 행     = "|" 행 번호 "|" 사건들 "|" 조건 칸 "|" 바꿈 "|" 내보냄 "|" ⏎
            | "|" 행 번호 "|" 사건들 "|" 끝 "|" ⏎
            | "|" "#" "|" "on" "|" "when" "|" "does" "|" "emits" "|" ⏎ ;                          (첫 행 위에 꼭 적음. 거듭 적어도 받음)
행 번호     = 수 ;                                 (1 이상이고 0으로 시작하지 않음. 표 안에서 겹치지 않고, 차례대로가 아니어도 됨)
상태들      = 이름 { "," 이름 } ;
사건들      = 이름 { "," 이름 } ;
조건 칸     = "any" | 조건 ;
바꿈        = "nothing" | 갱신 { ";" 갱신 } ;
갱신        = 경로 "becomes" 식
            | [ "for every" 이름 "in" 모음 ":" ] 경로 ( "increases by" | "decreases by" ) 식 ;
내보냄      = "nothing" | 사건 하나 { "," 사건 하나 } ;
사건 하나   = [ "for every" 이름 "in" 모음 ":" ] 부름 ;
끝          = "ignored"
            | "impossible since" 문장 번호 { "," 문장 번호 }
            | "handled by" 이름 ;
증거 요구   = "requires" 증거 { "," 증거 } ;
증거        = "proved" | "checked" | "tested" | "monitored" | "assumed" ;
기한        = "within" 수 단위 "of" 이름 "(" 이름 ")" ":" 조건 ;
단위        = "seconds" | "minutes" | "hours" | "days" | "weeks" ;
사건열      = 받은 사건 { "," 받은 사건 } ;
받은 사건   = 이름 "(" 이름 { "," 이름 ":" ( 수 | 이름 ) } ")" ;
```

함수 파일(`function`)과 결정표 파일(`decision`)입니다(15장). 머리줄은 파일의 맨 첫 줄이고, 빈 줄을 빼면 그다음 줄이 승인 줄입니다. 절은 적은 차례로 하나씩 둡니다. 값과 표 머리의 `식` 자리에는 예·아니오가 되는 조건도 적습니다.

```
함수 파일   = "function" 단위 머리 ⏎ 승인 ⏎
              "requires" ⏎ ( 없음 | 들여쓰기 조건 ⏎ { 들여쓰기 조건의 이어짐 ⏎ } )
              "gives" ⏎ ( 들여쓰기 식 { ⏎ 들여쓰기 식의 이어짐 } ⏎ | 갈래 { 갈래 } )
              명제 절 [ 부름 예시 절 ] ;
결정표 파일 = "decision" 단위 머리 ⏎ 승인 ⏎
              "table" ⏎ 표 머리 표 행 { 표 행 }
              명제 절 [ 부름 예시 절 ] ;
단위 머리   = 이름 "(" 입력 { "," 입력 } ")" ":" 단위 타입 [ "," "refuses" 이름 ] "uses" 이름 "grammar:" "2" ;
입력        = 이름 ":" 단위 타입 ;
단위 타입   = 이름 | "yes or no" ;
갈래        = 들여쓰기 "when" 조건 ":" 값 ⏎ ;
값          = 식 | "refused" 이름 ;
표 머리     = "|" "#" "|" 식 "|" { 식 "|" } "result" "|" ⏎ ;
표 행       = "|" 수 "|" 표 칸 "|" { 표 칸 "|" } 값 "|" ⏎ ;               (번호는 1 이상이고 겹치지 않음)
표 칸       = "any" | 수 | 이름 | "yes" | "no"                             (이름은 one of 값)
            | ( "at least" | "at most" | "more than" | "less than" | "equals" | "is not" ) 항
            | "between" 항 "and" 항 "inclusive"
            | "is one of" ( 수 | 이름 ) { "," ( 수 | 이름 ) } ;
명제 절     = "always" ⏎ ( 없음 | 명제 { 명제 } ) ;
명제        = 문장 번호 조건 ⏎ { 들여쓰기 조건의 이어짐 ⏎ } 들여쓰기 "requires" [ ":" ] "checked" ⏎ ;
부름 예시 절 = "examples" ⏎ ( 없음 | 부름 예시 { 부름 예시 } ) ;
부름 예시   = 문장 번호 "call:" 부름 ⏎ 들여쓰기 "expect" [ ":" ] ( 조건 | "refused" 이름 ) ⏎ ;   (부름의 인자는 값 하나씩)
```

조건식입니다. 연산 사이에 우선순위가 없어서, 다른 연산을 섞으면 괄호로 묶습니다. `and`, `not`, `either`로 잇는 것은 괄호로 묶은 조건이거나 `not`이고, `whenever`와 `exactly when`의 양쪽은 저마다 한 칸이며, 비교의 양쪽은 항입니다. 근거(`since`)를 읽는 자리는 정해져 있고(7장 5절), 다른 자리의 식에 붙이면 꼴이 맞아도 오류입니다.

```
조건        = "for every" 이름 "in" 모음 ":" 조건
            | "for some" 이름 "in" 모음 ":" 조건
            | "whenever" 칸 ":" 칸
            | 칸 "exactly when" 칸
            | "either" 묶음 "or" 묶음
            | 묶음 "and" 묶음 { "and" 묶음 }
            | 칸 ;
칸          = "for every" 이름 "in" 모음 ":" 조건 | "for some" 이름 "in" 모음 ":" 조건
            | 묶음 | 비교 ;
묶음        = "(" 조건 ")" | "not" 묶음 ;
비교        = 항 ( ( "at least" | "at most" | "more than" | "less than" | "equals" | "is not" ) 항
                 | "between" 항 "and" 항 "inclusive"
                 | "equals" ( "yes" | "no" )
                 | "is one of" ( 이름 { "," 이름 } | 수 { "," 수 } ) ) ;
식          = 셈 [ "as" 이름 ] [ 근거 ] ;                          (as 뒤의 이름은 단위. 셈 전체에 붙음)
근거        = "since" ( "guard" | [ 이름 "." ] 문장 번호 ) { "," ( "guard" | [ 이름 "." ] 문장 번호 ) } ;
셈          = 항 { ( "+" | "-" ) 항 }
            | 항 "times" 항
            | 항 "divided by" 항 "rounded" 방향 "to" 수
            | "remainder of" 항 "by" 항
            | ( "larger of" | "smaller of" ) 항 "and" 항
            | "count of" 이름 "(" 항 ")"                            (항은 그 사건이 가리키는 개체. 목록의 항목은 아님)
            | "sum of" 항 "for" 이름 "in" 모음 [ "where" 조건 ] ;
방향        = "down" | "up" | "toward zero" | "half up" | "half even" ;
항          = 수
            | "(" 식 ")"
            | 엔티티의 소문자 이름 "of" 경로
            | 부름
            | 경로 ;
부름        = 이름 "(" [ 이름 ":" 식 { "," 이름 ":" 식 } ] ")" ;
경로        = 이름 { "." 이름 } ;
모음        = 목록 필드 "of" 모음
            | 엔티티의 소문자 이름 "s" [ "in" 상태 { "," 상태 } ]
            | 경로 ;
```

## 3. 규칙마다 파서의 자리

파일은 모두 `goethe-lang/prototype/goethe_lang/` 아래입니다.

| 규칙 | 파서의 자리 | 손으로 옮기며 본 것 |
| --- | --- | --- |
| 주석, 줄 끝 공백 | `syntax.py`의 `read_lines` | 줄의 첫 `--`부터 지웁니다 |
| 어휘 파일, 선언의 나눔 | `syntax.py`의 `parse_vocab` | 머리의 첫 낱말이 다섯 낱말 가운데 하나가 아니면 오류입니다. `entitys`처럼 그 낱말로 시작하기만 하는 머리도 오류입니다 |
| 어휘 머리 | `syntax.py`의 `parse_vocab` | `owner:`마다 값이 `human`인지 보고, `grammar: 2`가 없으면 오류입니다. 이 줄을 들여 써도 오류입니다 |
| 타입, 한계 | `syntax.py`의 `parse_vocab`, `parse_num_type` | `integer` 뒤의 이름은 단위입니다. 수 타입은 아래와 위 한계가 다 있어야 합니다(`one of`로 값을 모두 적으면 그것이 한계입니다). 한쪽만 적거나 빼면 오류이고, `decimal`과 그 밖의 글도 오류입니다 |
| 엔티티, 필드 타입 | `syntax.py`의 `parse_vocab`, `field_line_ok`, `field_kind` | 필드 타입 뒤에 쉼표를 두고 덧붙인 글은 오류입니다(`one of`의 값은 빼고) |
| 정의 | `syntax.py`의 `parse_vocab`, `check_define_result` | 본문은 `is` 줄과 그 뒤 들여 쓴 줄을 이어 붙입니다. `since`도 본문의 끝으로 읽으므로 근거를 여럿 적을 수 있습니다. `guard`는 읽히지만 검사가 실패합니다. 머리줄의 이름과 여는 괄호 사이에는 정의와 사건 모두 빈칸을 두어도 됩니다(`define fits (basket)`). 인자가 없는 정의는 괄호를 빼도 되고(`define price : Won`), 부를 때도 `price`와 `price()`를 모두 받습니다 |
| 결과 타입 | `syntax.py`의 `result_kind` | `yes or no`는 낱말 사이의 빈칸 수를 가리지 않습니다 |
| 사건, 효과 | `syntax.py`의 `parse_vocab`, `bind_subject`, `target_kind` | 효과의 대상은 `expr.py`의 `Parser.term`으로, 양은 `Parser2.expr`로 읽습니다 |
| 범위 파일, 인스턴스, 항목 | `syntax.py`의 `parse_world`, `check_world` | `world` 줄이 없거나 둘이면 오류입니다. 줄 앞의 빈칸은 보지 않습니다. 인스턴스 줄은 낱말, 빈칸 하나, 낱말, 콜론입니다. 항목은 쉼표로 나누고, 빈칸 하나를 사이에 둔 두 낱말이거나 `x`를 사이에 둔 이름과 수입니다 |
| `values` 줄, `bound` 줄 | `syntax.py`의 `world_values`, `world_bound` | 타입이나 필드마다 한 줄입니다. `all`은 값이 1000개 이하인 타입에만 씁니다 |
| 기능 파일, 절 | `syntax.py`의 `parse_feature` | 절 이름은 `ir.py`의 `SECTIONS` |
| 첫 줄 | `syntax.py`의 `load`, `parse_feature` | `load`가 첫 줄에서 `uses <이름>`을 찾습니다 |
| 승인 | `syntax.py`의 `parse_feature`, `check_approval` | 줄의 첫 낱말에서 끝의 콜론을 뗀 것이 `approved`나 `unapproved`인 줄입니다. 이런 줄이 없거나 둘이면 오류이고, `approved` 뒤에 콜론이나 글이 없거나 `unapproved` 뒤에 글이 있어도 오류입니다. `approved:` 뒤에 무엇을 적었는지는 보지 않습니다 |
| 문장 번호, 이어 쓰기, 부속 절 | `syntax.py`의 `parse_stmts` | 번호는 대문자 하나와 숫자이고 뒤에 빈칸이 있어야 합니다. 부속 절은 다섯 낱말로 시작하는 줄이고 낱말 뒤의 콜론은 있어도 없어도 됩니다. `if`와 `broken` 사이는 빈칸 하나이고, 아니면 가정에서는 `assumption-form`, 다른 문장에서는 `clause-unread` 오류입니다 |
| 없음 | `syntax.py`의 `parse_stmts`, `check_none` | 문장이 있는 절의 `none`, 거듭 적은 `none`, 문장도 `none`도 없는 절은 오류입니다 |
| 가정, 제약, 동작 | `syntax.py`의 `parse_feature`, `parse_constraint` | 제약은 글 전체가 그 꼴이어야 합니다. 동작은 쉼표로 나누고, `drop` 한 낱말이거나 `emit`과 이름 두 낱말입니다(`check_broken_event`) |
| 관찰 줄, 타이머 | `syntax.py`의 `parse_feature` | 타이머는 `; if broken:`에서 나눕니다. 다른 줄은 첫 콜론에서 나누고, 열쇠가 `received`, `emitted`, `state`가 아니면 오류(`observes-line`)입니다. `received`와 `emitted`의 항목이 이름이 아니어도 같은 오류(`event_names`)입니다. 콜론 뒤가 비었거나 쉼표 곁에 빈 항목이 있어도 오류(`observes-empty`)입니다 |
| `lifecycle`과 `reactions`의 머리, 행, 반응 행, 끝, 바꿈, 갱신, 내보냄, 사건 하나 | `syntax.py`의 `parse_feature`, `table.py`의 `parse_row`, `update`, `send`, `loop` | 칸은 세로 막대로 나누고, `lifecycle`은 7칸이나 4칸, `reactions`는 5칸이나 3칸만 받습니다(칸 수가 다르면 `lifecycle`은 `cell-count`, 그 가운데 6칸은 `row-form`이고, `reactions`는 `row-form`). 머리 행까지 모든 줄은 막대 하나로 열고 하나로 닫고, 번호는 1 이상의 정수입니다. 어기거나 번호 칸이 비었으면 오류(`row-form`. 여는 막대가 없으면 `lifecycle-line`)입니다 |
| 증거 요구 | `syntax.py`의 `req_set`, `lint.py`의 `EVIDENCE` | 다섯 낱말 밖은 `주의`입니다. 쉼표 곁의 빈자리와 이름이 없는 `requires`는 오류입니다(`check_requires`) |
| 기한 | `syntax.py`의 `parse_feature`, `deadline` | 문장의 글이 `within <수> <단위> of <사건>(<변수>):`로 시작해야 하고, 그 뒤가 조건입니다. 단위는 다섯이고 복수로만 씁니다. 기한의 초를 나머지 없이 나누는 가장 큰 단위로 쓴 꼴(표준형. 0초는 `within 0 seconds`)이 아니거나 단수이면 오류(`within-unit`)이고, 다섯 밖의 낱말은 꼴의 오류(`within-form`)입니다. `diff`의 이전 진술만은 옛 글(`within <n> seconds`)을 표준형이 아니어도 읽습니다 |
| 없앤 절 `policy` | `syntax.py`의 `parse_feature` | 절이 있으면 `none`만 적었어도 오류입니다 |
| 예시, 사건열 | `syntax.py`의 `parse_feature`, `trace_items`, `table.py`의 `parse_trace_item` | 글이 `trace:`로 시작하고 `expect` 부속 절이 있어야 합니다. `trace:` 뒤를 비우면 시작 상태를 보는 예시입니다. 사건열은 괄호 밖의 쉼표로 나누고, 항목마다 `이름(이름)`이나 `이름(이름, 이름: 값)` 꼴이 아니면 오류입니다 |
| 함수 파일, 단위 머리, 절 | `function.py`의 `read`, `read_header`, `sections`, `read_body` | 머리줄은 글 전체가 그 꼴이어야 합니다. `refuses`는 하나만 받습니다. 결정표도 머리줄과 절을 같은 함수로 읽습니다 |
| 갈래, 값 | `function.py`의 `read_gives`, `sinces` | 갈래 하나는 한 줄입니다. 갈래 없는 식은 여러 줄에 이어 쓰지만 `guard`를 적지 못합니다 |
| 명제 | `function.py`의 `read_always` | 증거는 `checked`만 받습니다 |
| 결정표 파일, 표 머리, 표 행, 표 칸 | `decision.py`의 `read`, `read_table`, `read_row`, `read_cell` | 머리의 식이 조건이면 칸은 `yes`, `no`, `any`뿐입니다. 모두 `any`인 행에는 `guard`를 적지 못합니다 |
| 부름 예시 | `fn_examples.py`의 `read_examples`, `read_call` | 인자는 입력 타입의 값이어야 합니다 |
| 조건 | `expr.py`의 `Parser2.prop`, `Parser2.either` | `whenever`, `exactly when`, `either`, `and` |
| 칸, 묶음 | `expr.py`의 `Parser2.pitem`, `Parser2.quant`, `Parser2.unit`, `Parser2.term3` | `not`은 `unit`이, 괄호는 `term3`이 읽습니다. 식 하나의 괄호는 50겹까지이고, 넘으면 오류입니다(`Parser.check_depth`) |
| 비교 | `expr.py`의 `Parser2.unit` | 비교는 하나만 읽습니다 |
| 식, 근거, 셈, 항, 부름 | `expr.py`의 `Parser2.operand`, `Parser2.ref`, `Parser2.term3`, `Parser2.call` | `as`는 셈 하나에 한 번만 붙고, 수가 아닌 값에 붙이면 오류입니다(6장 14절). `엔티티 of`는 어휘의 엔티티 이름일 때만 찾기로 읽습니다 |
| 경로 | `expr.py`의 `Parser.path` | 파서는 `.`을 여러 번 받지만, 검사는 한 번만 받고 다른 엔티티를 가리키는 필드 뒤에만 한 번 더 받습니다(6장 2절) |
| 모음 | `expr.py`의 `Parser.coll` | `in` 뒤의 상태가 생애 주기 대상의 상태가 아니면 오류입니다(기능의 식은 `syntax.py`의 `check_state_filters`) |
| 이름, 수, 기호 | `expr.py`의 `tokenize2`, `Parser.__init__` | 영문자가 아닌 글자(한글 따위)는 오류입니다 |
| 쓸 수 있는 자리 | `syntax.py`의 `check_place`, `CONSTRUCTS` | `whenever`, `exactly when`, `between`을 정의, 효과에서 막고, `when` 칸에서는 `whenever`, `exactly when`만 막습니다(결정 300). 함수의 `when` 갈래도 같고, 함수와 결정표의 값(결정 286)과 표 머리에서는 셋 다 막습니다 |

## 4. 문법이 말하지 않는 것

위의 규칙은 꼴만 적습니다. 꼴이 맞아도 오류인 것(빈칸, 겹침, 조건의 갈래, 근거 번호, 알 수 없는 이름 따위)은 검사기의 다른 곳이 봅니다. 그 규칙은 장마다의 "정확한 규칙" 표에 있고, 메시지는 `goethe-lang/docs/guide-ai.md` 8절의 진단 표에 있습니다.
