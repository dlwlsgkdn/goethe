# 부록 가. 문법 요약

이 부록은 검사기가 받는 문법을 EBNF에 가까운 꼴로 모은 것입니다. 검사기의 파서(`goethe-lang/prototype/goethe_lang/syntax.py`와 `expr.py`)를 읽고 손으로 옮겼습니다. 문법 파일에서 만든 것이 아니므로 파서와 어긋날 수 있고, 어긋나면 파서가 맞습니다. 규칙마다 파서의 자리를 3절의 표에 댔습니다.

## 1. 읽는 법

| 표기 | 뜻 |
| --- | --- |
| `"낱말"` | 그대로 적는 낱말이나 기호 |
| `a b` | a 다음에 b |
| `[ a ]` | a가 없거나 하나 |
| `{ a }` | a가 없거나 여럿 |
| `( a )` | 묶음 |
| `이름` | 영문자나 `_`로 시작하고 영문자, 숫자, `_`가 이어지는 낱말 |
| `수` | 0 이상의 정수 |
| `글` | 줄 끝까지의 아무 글 |
| `⏎` | 줄바꿈. 줄의 맨 앞에서 시작하는 줄과 들여 쓴 줄을 가릅니다 |

세로 막대 하나로 나눈 `a | b`는 a 또는 b입니다. 모든 파일에서 줄의 `--`부터 줄 끝까지는 주석이고, 줄 끝의 공백과 빈 줄은 뜻이 없습니다.

## 2. 규칙

어휘 파일입니다. 줄의 맨 앞에서 시작하는 줄이 선언의 머리이고, 들여 쓴 줄이 그 내용입니다.

```
어휘 파일   = 어휘 머리 ⏎ { 선언 } ;
어휘 머리   = "vocabulary" 이름 [ "owner:" "human" ] ;
선언        = 타입 | 엔티티 | 정의 | 사건 ;
타입        = "type" 이름 "is" ( "integer" | "decimal" ) [ 글 ] ⏎ ;
엔티티      = "entity" 이름 ⏎ { 들여쓰기 이름 ":" 필드 타입 ⏎ } ;
필드 타입   = "one of" 이름 { "," 이름 }
            | "list of" 이름 [ "," 글 ]
            | 이름 [ "," 글 ] ;
정의        = "define" 이름 "(" [ 이름 { "," 이름 } ] ")" [ ":" 결과 타입 ] ⏎
              들여쓰기 "is" 조건 ⏎ { 들여쓰기 조건의 이어짐 ⏎ }
              [ 들여쓰기 "since" 이름 "." 문장 번호 ⏎ ] ;
결과 타입   = "yes or no" | 필드 타입 ;
사건        = "event" 이름 [ "(" [ 이름 { "," 이름 } ] ")" ] ⏎
              [ 들여쓰기 "effect:" 항 이름 ( "increases" | "decreases" ) "by" 식 ⏎ ] ;
```

범위 파일입니다. 인스턴스 줄의 낱말 사이는 빈칸 하나입니다.

```
범위 파일   = "world" 이름 ⏎ { 인스턴스 ⏎ } ;
인스턴스    = 이름 " " 이름 ":" [ "-" | 항목 { "," 항목 } ] ;
항목        = 이름 " " ( 수 | 이름 )
            | 이름 " x " 수 ;
```

기능 파일입니다. 첫 줄은 파일의 맨 첫 줄이어야 합니다. 절의 머리는 줄의 맨 앞에서, 절의 내용은 들여 써서 적습니다.

```
기능 파일   = "feature" 이름 "uses" 이름 ⏎ [ 승인 ⏎ ] { 절 } ;
승인        = ( "unapproved" | "approved" ) [ ":" ] [ 글 ] ;
절          = "assumes" ⏎ ( 없음 | { 가정 } )
            | "observes" ⏎ { 관찰 줄 }
            | "lifecycle" 이름 "." 이름 "resting:" 이름 { "," 이름 } ⏎ { 행 } [ 증거 요구 ⏎ ]
            | "always" ⏎ ( 없음 | { 문장 번호 문장 글 { 부속 절 } } )          (문장 글이 조건)
            | "within" ⏎ ( 없음 | { 문장 번호 문장 글 { 부속 절 } } )          (문장 글이 기한)
            | "delegated" ⏎ ( 없음 | { 문장 번호 문장 글 { 부속 절 } } )
            | "outside" ⏎ ( 없음 | { 문장 번호 문장 글 { 부속 절 } } )
            | "examples" ⏎ { 문장 번호 "trace:" 사건열 ⏎ { 부속 절 } } ;  (expect 부속 절이 꼭 있음)
없음        = "none" ⏎ ;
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
행          = "|" 행 번호 "|" 상태들 "|" 사건들 "|" 조건 칸 "|" 이름 "|" 내보냄 "|" ⏎
            | "|" 행 번호 "|" 상태들 "|" 사건들 "|" 끝 "|" ⏎
            | "|" "#" "|" 글 ⏎ ;
행 번호     = 글 ;                                 (세로 막대가 없는 글. 보통 1, 2, …)
상태들      = 이름 { "," 이름 } ;
사건들      = 이름 { "," 이름 } ;
조건 칸     = "always" | 조건 ;
내보냄      = "nothing" | 이름 [ "per line" ] { "," 이름 [ "per line" ] } ;
끝          = "ignored"
            | "impossible since" 문장 번호 { "," 문장 번호 }
            | "handled by" 이름 ;
증거 요구   = "requires" 증거 { "," 증거 } ;
증거        = "proved" | "checked" | "tested" | "monitored" | "assumed" ;
기한        = "within" 수 단위 "of" 이름 "(" 이름 ")" ":" 조건 ;
단위        = "seconds" | "minutes" | "hours" | "days" | "weeks" ;
사건열      = 이름 "(" 이름 ")" { "," 이름 "(" 이름 ")" } ;
```

조건식입니다. 위에서부터 느슨하게 묶입니다.

```
조건        = "for every" 이름 "in" 모음 ":" 조건
            | "for some" 이름 "in" 모음 ":" 조건
            | "whenever" 곱 ":" 조건
            | "either" 묶음 "or" 묶음
            | 곱 [ "exactly when" 곱 ] ;
묶음        = "(" 조건 ")" | "not" 묶음 ;
곱          = 부정 { "and" 부정 } ;
부정        = "not" 부정 | 비교 ;
비교        = 식 [ ( "at least" | "at most" | "more than" | "less than" | "equals" ) 식
                 | "between" 식 "and" 식 "inclusive"
                 | "equals" ( "yes" | "no" )
                 | "is one of" 이름 { "," 이름 } ] ;
식          = 항 { ( "+" | "-" ) 항 } ;
항          = 수
            | "(" 조건 ")"
            | "count of" 이름 "(" 식 ")"
            | "sum of" 식 "for" 이름 "in" 모음 [ "where" 조건 ]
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
| 어휘 파일, 선언의 나눔 | `syntax.py`의 `parse_vocab` | 머리가 다섯 낱말 가운데 하나로 시작하지 않으면 그 선언을 버립니다. 낱말을 견주지 않고 앞머리만 보므로, 그 낱말로 시작하기만 하는 머리(`entitys` 따위)는 그 선언으로 읽습니다 |
| 어휘 머리 | `syntax.py`의 `parse_vocab` | `owner:`마다 값이 `human`인지 봅니다 |
| 타입 | `syntax.py`의 `parse_vocab` | `type <이름> is integer`나 `decimal`만 수 타입으로 거둡니다. 나머지 글은 버립니다 |
| 엔티티, 필드 타입 | `syntax.py`의 `parse_vocab`, `field_kind` | 필드 타입의 첫 쉼표 뒤를 버립니다(`one of`는 빼고) |
| 정의 | `syntax.py`의 `parse_vocab`, `check_define_result` | 본문은 `is` 줄과 그 뒤 들여 쓴 줄을 이어 붙입니다. 머리줄의 이름과 여는 괄호 사이에는 빈칸을 두지 않습니다(`define fits(basket)`). 사건의 머리줄은 빈칸을 두어도 됩니다 |
| 결과 타입 | `syntax.py`의 `result_kind` | `yes or no`는 낱말 사이의 빈칸 수를 가리지 않습니다 |
| 사건, 효과 | `syntax.py`의 `parse_vocab`, `bind_subject`, `target_kind` | 효과의 대상은 `expr.py`의 `term`으로, 양은 `arith`로 읽습니다 |
| 범위 파일, 인스턴스, 항목 | `syntax.py`의 `parse_world`, `check_world` | 인스턴스 줄은 낱말, 빈칸 하나, 낱말, 콜론입니다. 항목은 쉼표로 나누고, 빈칸 하나를 사이에 둔 두 낱말이거나 `x`를 사이에 둔 이름과 수입니다 |
| 기능 파일, 절 | `syntax.py`의 `parse_feature` | 절 이름은 `ir.py`의 `SECTIONS` |
| 첫 줄 | `syntax.py`의 `load`, `parse_feature` | `load`가 첫 줄에서 `uses <이름>`을 찾습니다 |
| 승인 | `syntax.py`의 `parse_feature` | 줄의 첫 낱말에서 끝의 콜론을 뗀 것이 `approved`나 `unapproved`인 줄입니다. 그래서 콜론과 글이 없는 `approved`도 승인 줄로 읽습니다 |
| 문장 번호, 이어 쓰기, 부속 절 | `syntax.py`의 `parse_stmts` | 번호는 대문자 하나와 숫자이고 뒤에 빈칸이 있어야 합니다. 부속 절은 다섯 낱말로 시작하는 줄이고 낱말 뒤의 콜론은 있어도 없어도 됩니다 |
| 없음 | `syntax.py`의 `parse_stmts`, `parse_feature` | `none` 줄은 어느 문장 절에서나 건너뜁니다 |
| 가정, 제약, 동작 | `syntax.py`의 `parse_feature`, `parse_constraint` | 제약은 글 전체가 그 꼴이어야 합니다. 동작은 쉼표로 나누고, `drop` 한 낱말이거나 `emit`과 이름 두 낱말입니다 |
| 관찰 줄, 타이머 | `syntax.py`의 `parse_feature` | 타이머는 `; if broken:`에서 나눕니다. 다른 줄은 첫 콜론에서 나누고 모르는 열쇠는 버립니다 |
| `lifecycle` 머리, 행, 끝, 내보냄 | `syntax.py`의 `parse_feature` | 칸은 세로 막대로 나누고, 6칸이나 4칸만 받습니다 |
| 증거 요구 | `syntax.py`의 `req_set`, `lint.py`의 `EVIDENCE` | 다섯 낱말 밖은 `주의`입니다 |
| 기한 | `syntax.py`의 `parse_feature`, `deadline` | 문장의 글이 `within <수> <단위> of <사건>(<변수>):`로 시작해야 하고, 그 뒤가 조건입니다. 단위는 다섯이고 복수로만 씁니다. 기한의 초를 나머지 없이 나누는 가장 큰 단위로 쓴 꼴(표준형. 0초는 `within 0 seconds`)이 아니거나 단수이면 오류(`within-unit`)이고, 다섯 밖의 낱말은 꼴의 오류(`within-form`)입니다. `diff`의 이전 진술만은 옛 글(`within <n> seconds`)을 표준형이 아니어도 읽습니다 |
| 없앤 절 `policy` | `syntax.py`의 `parse_feature` | 절이 있으면 `none`만 적었어도 오류입니다 |
| 예시, 사건열 | `syntax.py`의 `parse_feature` | 글이 `trace:`로 시작하고 `expect` 부속 절이 있어야 합니다. 사건열은 `이름(이름)` 꼴을 모두 찾아 읽고, 그 사이의 글은 보지 않습니다 |
| 조건 | `expr.py`의 `Parser.bool` | `for every`, `for some`, `whenever`, `exactly when` |
| 곱, 부정 | `expr.py`의 `Parser.conj`, `Parser.neg` | |
| 비교 | `expr.py`의 `Parser.cmp` | 비교는 하나만 읽습니다 |
| 식, 항 | `expr.py`의 `Parser.arith`, `Parser.term` | `엔티티 of`는 어휘의 엔티티 이름일 때만 찾기로 읽습니다 |
| 경로 | `expr.py`의 `Parser.path` | 파서는 `.`을 여러 번 받지만, 검사는 한 번만 받고 다른 엔티티를 가리키는 필드 뒤에만 한 번 더 받습니다(6장 2절) |
| 모음 | `expr.py`의 `Parser.coll` | `in` 뒤의 상태는 어휘의 `one of` 값일 때만 읽습니다 |
| 이름, 수, 기호 | `expr.py`의 `tokenize`, `Parser.__init__` | 영문자가 아닌 글자(한글 따위)는 오류입니다 |
| 쓸 수 있는 자리 | `syntax.py`의 `check_place`, `CONSTRUCTS` | `whenever`, `exactly when`, `between`을 정의, 효과에서 막고, `when` 칸에서는 `whenever`, `exactly when`만 막습니다(결정 300) |

## 4. 문법이 말하지 않는 것

위의 규칙은 꼴만 적습니다. 꼴이 맞아도 오류인 것(빈칸, 겹침, 조건의 갈래, 근거 번호, 알 수 없는 이름 따위)은 검사기의 다른 곳이 봅니다. 그 규칙은 장마다의 "정확한 규칙" 표에 있고, 메시지는 `goethe-lang/docs/guide-ai.md` 8절의 진단 표에 있습니다.
