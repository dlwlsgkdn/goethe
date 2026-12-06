작업: C-37 다
제목: goethe 2 1단계의 다: 어휘와 범위의 새 꼴
약화: 없음

## 모듈: goethe-lang (끝자리)

goethe 2 1단계(C-37)의 셋째 단위 "다. 어휘와 범위의 새 꼴"입니다(제안 문서 `docs/proposals/goethe-2-core-grammar.md` 17.2의 "PR 나눔과 차례" 다 행: 할 일 3의 사건의 값·`(changes)`·받는 사건의 `effect:`, 할 일 6, 할 일 8). 나처럼 새 꼴은 머리 줄에 `grammar: 2`를 적은 어휘를 쓰는 파일에서만 받습니다. 범위 파일에는 표지가 없으므로 범위의 새 줄(`values`, `bound`)은 새 꼴의 어휘를 쓰는 범위에서만 읽고, 옛 꼴의 범위는 지금처럼 그 줄을 해석 오류로 봅니다(결정 140, 148의 2). 그래서 기존 파일의 판정과 적합성 사례 245개의 기대 출력은 하나도 바뀌지 않았습니다. 수 타입의 위 한계, `bound` 줄, 열거할 값처럼 사람이 정할 새 값은 새 시험과 고정 자료(`tests/fixtures/c37/`의 `shop.goethe`, `till.goethe`, `shop*.world`, `bad_shop.*`)에만 두었습니다.

- 어휘의 머리(#168이 다로 넘긴 것): 새 꼴에서는 머리를 첫 낱말(빈칸까지)로 가릅니다. `eventually …`, `defineX …`, `entity-x …`, `type: …`처럼 머리 낱말이 아닌 줄은 `vocab-head`의 `unknown`, `record`는 아직 받지 않는 꼴(4단계)로 `record`입니다. 새 꼴의 `type` 줄 가운데 지금 읽지 않는 것은 버리지 않고 `vocab-head`의 `type-form`(`type Foo is texty`)과 `type-later`(`text`, `list of`, `set of`. 4단계)로 알립니다. 머리만 있는 `event`와 괄호가 없는 `event Tick`은 새 꼴에서 `event-form`입니다. 옛 꼴은 지금처럼 접두로 가르고 모르는 머리를 버리며, 머리만 있는 `event` 줄도 지금 그대로입니다.
- 사건의 값(할 일 3): `event Insert(machine, coin: Coin, kind: Kind)` 꼴. 이름만 적은 인자는 사건이 가리키는 엔티티이고, `이름: 타입`은 값입니다. 값의 타입은 어휘에 선언한 수 타입, 열거 타입, `yes or no`의 이름 붙은 타입과 `yes or no`입니다. 모르는 타입, 한계 없는 내장 타입(`integer`, `decimal`, `Count`), 괄호 안의 `one of`와 한계(쉼표가 인자를 가르므로 `Coin at most 500`이나 `integer between 0 and 5 inclusive`도 이름을 붙여 선언해 씀), 아직 받지 않는 글과 모음(`text`, `list of`, `set of`. 4단계), 엔티티 타입, 두 번 적은 이름은 `event-value`의 오류입니다. 필드 줄의 `(changes)`를 어휘가 기억합니다(`bound`가 씀). 옛 꼴은 같은 이름의 인자와 매개변수를 두 번 적어도 지금처럼 읽습니다.
- 받는 사건의 `effect:`(결정 112, 135): 기능이 받는 사건에 `effect:`가 있으면 `effect-target`의 새 조각 `received`로 오류입니다. 범위 파일에 오류가 있어도 이 오류는 함께 냅니다. 내보내는 사건의 효과는 지금 그대로입니다.
- 정의의 매개변수(할 일 6, #167 남은 질문 15): `define change_due(machine: Machine) : Won`처럼 매개변수에 엔티티 타입을 적고, 매개변수가 없으면 괄호를 빼도 됩니다. 이름이 엔티티의 소문자 이름이 아닌 매개변수(`left: Machine`)도 그 타입으로 탐색과 근거 판정이 개체를 짝짓습니다. 값 매개변수(`amount: Won`), 모르는 타입, 두 번 적은 이름은 `define-param`입니다.
- 정의가 읽는 것(결정 103): 새 꼴의 정의는 인자로 받은 개체의 필드(와 그 경로로 닿는 조회)만 읽습니다. `count of`, `now`, 모든 인스턴스의 모음(`for m in machines`), 매개변수가 아닌 이름(`m1.credit`)을 읽으면 `define-reads`입니다. `yes`와 `no`는 이 판정에서 빼고 지금처럼 둡니다(식에서 그 낱말을 어떻게 읽는지는 이 단위의 일이 아님).
- 범위의 들어올 값(할 일 8): `values Coin: 100, 500, 1000`과 `values Kind: all`. 값은 그 타입의 값이어야 하고(한계, step의 격자, `one of`), `all`은 1000개까지 엽니다. 음수와 정수가 아닌 값은 적을 수 없고(음수를 적는 꼴은 설계 변경 1-1로 소유자의 답을 기다림. `all`로 연 음수는 들어감), 아래 한계가 step의 배수가 아닌 타입과, `one of`의 값이 step의 눈금이나 다른 한계 밖인 타입은 어느 값을 여는지 정해지지 않아 열지 않습니다(`grid`, `one-of`. 남은 질문). 모르는 타입, 수도 열거도 아닌 타입, 빈 값, 같은 값 둘, 같은 타입의 줄 둘은 `world-values`입니다. 처음 상태의 인스턴스 줄과 들어올 값은 따로 적습니다(12절).
- `values`가 없을 때(결정 108): 기능이 받는 사건의 값의 타입을 범위가 `values`로 열지 않으면 `values-missing`입니다(`world` 줄이 없는 범위는 파일 이름으로 가리킴). `yes or no`를 싣는 받는 사건은 아직 열 꼴이 없어 같은 코드의 `yes-no`로 막습니다(설계 변경 1-2로 소유자의 답을 기다림). 내보내는 사건의 값은 범위가 열지 않아도 됩니다.
- `bound`(결정 109, 138): `bound Machine.credit: up to 1000`. `(changes)`인 수 필드에만 적고, 값은 그 타입의 한계 안이며, 처음 값(적지 않으면 0)이 그 안이어야 합니다(`world-bound`. 자리는 bound 줄). 탐색은 bound를 넘는 갱신에서 그 걸음을 끊고(행은 쓰인 것으로 침. `diff`와 `questions`의 구별도 같은 자리에서 멈춤), `check`가 새 코드 `scope-edge`의 주의 "범위의 끝: … 탐색을 끊었습니다"와 처음 끊은 시나리오를 알립니다. 통과와 증거는 바뀌지 않습니다. bound 안에서도 타입의 한계를 넘는 효과는 지금처럼 오류입니다.
- `audit`의 표시(#167이 다로 넘긴 것, 결정 107, 111, 133, 138): 새 꼴의 기능이면 신뢰 목록 아래에 "이 단위가 기대는 것"을 적습니다. 축소(bound 줄), 범위의 끝(끊은 곳의 수), 전수(입력의 열거한 값, 상태의 도달한 값), 겹침·빈틈(칸(상태, 사건)마다 그 칸의 조건 행들. 같은 행들의 칸은 한 번), 타입 한계(선언된 전체에서 "타입으로 확인"한 정의, 도달한 값에서 본 정의와 필드), `since`(타입으로 확인한 정의, 근거를 적은 정의와 효과)입니다. 다시 만든 `checked` 증거가 없으면 탐색하지 않고 그렇게 적습니다. 옛 꼴의 기능에는 이 묶음이 없습니다.
- 진단: 새 코드 `vocab-head`, `event-value`, `define-param`, `define-reads`, `world-values`, `world-bound`, `values-missing`은 `docs/guide-ai.md` §8의 어휘·범위 파일 행에, `scope-edge`는 포화의 행에 묶었습니다(§8 표를 다시 만듦. 386줄 그대로). 포화의 행은 결과와 뜻 칸을 범위의 끝까지 넓혔고, 허용 수정의 글은 `--json`의 `repairs`로 나가 기존 사례의 기대 출력에 들므로 바꾸지 않았습니다. 새 코드 `event-form`과 `vocabulary-form`(C-40)은 묶지 않았습니다.
- 시험: `tests/test_c37_vocab_world.py`(68개)와 적합성 사례 `c37-` 여섯(`c37-check-scope-edge`, `c37-json-scope-edge`, `c37-json-vocab-forms`, `c37-json-world-values`, `c37-json-values-missing`, `c37-audit-reliance`). 단위 시험은 고치기 전에 옛 꼴을 지키는 넷을 빼고 52개가 실패했고(독립 검토 뒤에 더한 12개는 그 수정 전에 모두 실패), 사례 여섯은 고치기 전의 커밋(`b53e8cd`)에서 모두 실패했습니다. 결정 103의 판정으로 `tests/test_c37_expr.py`의 나 시험 둘(`m1.mode`를 읽는 정의, 모든 기계의 합)을 그 판정에 맞게 고쳤습니다.
- 문서: `tests/README.md`에 이 단위의 절(사례 표와 고치기 전의 결과)을 더했습니다.
- 정하지 않은 것: 효과의 대상이 `(changes)`인지와 자기 필드의 효과를 `does`로 옮기는 것(결정 112)은 라, 받는 사건이 어휘에 선언되어야 하는지와 새 꼴의 탐색 통과 줄의 글은 사, 사건의 값으로 탐색을 가르는 것과 경계 보고와 검사기 판 줄은 라가 정합니다. 담는 자리와 인스턴스 줄에서 step과 `one of`의 소속, `sum of`와 `count of`의 위 한계, 처음 값의 기본 0, 수의 `is one of`는 PR의 남은 질문에 적었습니다.

## 모듈: goethe-playground (끝자리)

`site/`를 다시 찍었습니다(goethe-lang의 C-37 다. 검사기 패키지의 여덟 모듈과 `docs/guide-ai.md`의 §8 표가 바뀌어 엔진 사본, `engine/manifest.json`, `engine/brief.json`, `guide-ai.html`, 판권의 검사기 패키지 해시가 바뀜). 기존 예시의 출력은 바뀌지 않았습니다.
