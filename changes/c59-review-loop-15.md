작업: C-59
제목: 평가 반복 15바퀴의 반영(오류 둘, 15-1·203-1과 PR #205의 남은 질문의 답, 5-3의 결정 기록, 앞 PR이 넘긴 것, 예제 넷)
약화: 없음
상태: C-59 완료

## 모듈: goethe-lang (끝자리)

평가 반복 15바퀴(`main`의 `09fc604`를 프로젝트 세션이 평가)의 오류 둘과, 소유자가 2026-12-22에 직접 정한 답(15-1의 (가), 203-1의 (가), PR #205의 남은 질문 1~9, 5-3의 결정 기록, 예제 넷의 값), 앞 PR이 넘긴 것(PR #205의 남은 질문 12와 넘길 것 1, 8, PR #203이 넘긴 글과 도구)을 넣었습니다(결정 300~310. 300~309는 소유자가 직접 정했고, 310은 PR #205의 남은 질문 12와 넘길 것 1을 C-59의 지시가 PR #205의 권고대로 넣게 한 것. 넘길 것 8과 PR #203이 넘긴 것은 지시대로 고친 것이라 결정을 두지 않음). C-54 라의 PR #205가 병합된 `main`의 `dddb8ac` 위에서 했고, 발견은 모두 먼저 그 사본에서 다시 냈습니다(모두 그대로 났음). 문법과 의미는 지시와 다르게 정하지 않았습니다. 처리는 짧은 기록 `docs/reviews/2026-12-22-review-loop-15.md`에 있습니다.

#### 통과하던 글의 종료 코드가 바뀌는 것

- 결정 301(203-1의 (가)): 2단계 꼴의 기능에서 `lifecycle` 표나 `reactions` 표에 머리 행이 없거나 머리 행이 행 뒤에 있으면 0이나 1에서 2입니다(읽을 때의 오류 `row-form`, 부분 `head-missing`, `head-after`). 저장소에서 판정이 바뀐 파일은 없습니다.

실패하던 글이 통과하는 것은 다섯 갈래입니다. 결정 300(15-1의 (가))으로 기능 표의 `when` 칸과 함수의 `when` 갈래의 `between A and B inclusive`(2에서 0. 빈칸이나 겹침이 드러나면 1), 결정 302로 예·아니오를 내는 부름을 머리에 둔 결정표의 열의 칸 `yes`, `no`, 결정 303으로 결과가 `yes or no`인 함수의 값과 결정표의 `result` 칸의 `yes`, `no`, 결정 304로 결정표의 머리줄의 `refuses <사유>`와 칸의 `refused <사유>`(사유가 어긋나면 `decision-refuses`로 1), 결정 305로 `expect`의 참조 필드를 한 겹 거치는 경로, 결정 306으로 정의의 엔티티 매개변수에 그대로 넘긴 참조 필드(예전에는 탐색에서 "알 수 없는 필드"로 2)입니다.

고치기 전과 뒤의 검사기로 `check` 1694가지를 견주었습니다. 저장소 전체(`site/`, 적합성 사례의 폴더, 새 예제와 `tests/fixtures/c59/`는 뺌)에서 첫 줄이 `feature`, `function`, `decision`인 파일을 같은 폴더의 범위마다 짝지은 1558가지와, 범위가 없는 폴더의 파일을 범위 없이 돌린 136가지입니다. 종료 코드가 바뀐 것은 둘(`tests/fixtures/c54/decision/show_between.goethe`와 `grid.world`는 2에서 1, `tests/fixtures/c54/expr/path_expect.goethe`는 2에서 0)이고, 글만 바뀐 것은 열넷입니다. 표는 PR 본문에 있습니다.

#### 검사기

- 오류 1: `audit`의 겹침·빈틈 줄이 받은 사건의 값을 읽는 갈래(그 묶음의 칸이 받는 사건의 값)의 근거를 "탐색으로(도달한 값과 Set.n 의 열거한 값에서 정확히 한 갈래가 성립)"으로 적습니다. 범위에 `values` 줄이 없는 열거와 예·아니오는 "선언된 전체"입니다. 예전에는 "도달한 값에서"만 적었습니다. 판정과 `--json`의 키는 그대로입니다.
- 오류 2: 갈래의 오류(`guard`)의 글이 칸을 머리에 적고(`Draft × Submit: 조건이 정확히 하나만 성립해야 하는데 0개가 성립합니다`. `reactions` 표는 표의 이름을 써 `reactions × Set: …`), 둘 이상 성립하면 겹친 행을 끝에 적습니다(`… 2개가 성립합니다 (#1, #2)`). 포화의 알림이 붙는 글도 같습니다. 판정, 종료 코드, `--json`의 `params`는 그대로입니다.
- 결정 300: `syntax.py`의 `check_place`가 자리마다 받는 구문을 받습니다. 기능 표의 `when` 칸과 함수의 `when` 갈래는 `between`을 받고, `whenever`, `exactly when`은 그대로 `construct-place`입니다. `construct-place`의 공통 글이 "…결정표의 칸, 새 꼴의 표의 when 칸, 함수의 when 갈래의 조건은 between A and B inclusive 만 받습니다"입니다. 칸이나 갈래 안의 `where`는 그대로 오류이고, 함수의 `when` 갈래의 `between`도 결정표의 칸처럼 `since guard`를 볼 입력의 구간을 좁힙니다(상한을 넘을 때의 글이 그 자리를 적음). `reactions` 표의 `when` 칸의 `construct-place`가 그 칸을 "lifecycle #n"이라 적던 것도 "reactions #n"으로 고쳤습니다.
- 결정 301: 머리 행이 없으면 "reactions: 표에 머리 행이 없습니다. 행 1 보다 먼저 머리 행 '| # | on | when | does | emits |' 을(를) 적습니다. …", 행 뒤에 있으면 "머리 행 '…' 이(가) 행 1 뒤에 있습니다. …"입니다. 옛 꼴을 1단계로 옮기는 도구(`tools/migrate_stage1.py`)는 머리 행이 없으면 새 꼴의 머리 행을 더하고, 행 뒤에 있으면 첫 행 앞으로 옮깁니다(주의로 알림).
- 결정 302: 결정표의 `decision-form`의 부분 `call-cell`을 없앴습니다.
- 결정 303: `expr-kind`의 부분 `fn-yesno`와 `dc-yesno`를 없앴습니다. 값에 `yes`, `no`를 적은 함수의 부름도 부르는 쪽에서 조건의 값으로 읽습니다.
- 결정 304: 새 진단 `decision-refuses`(종료 코드 1, 부분 `undeclared`, `unused`)를 더했습니다. 칸의 `refused`에 사유가 없으면 `decision-form`의 부분 `refused`이고, 머리줄의 꼴의 글은 `[, refuses <사유>]`를 적습니다. 거절할 수 있는 결정표를 `since guard` 없이 부르면 `function-call`의 글이 "거절할 수 있는 결정표 Split 을(를) 부릅니다. 부르는 쪽은 since 로 거절 칸에 닿지 않음을 보여야 합니다"입니다. 거절하는 결정표의 명제는 거절한 입력을 빼고 보며, 거짓이면 "확인한 것은 값을 내는 열거한 입력입니다"로 적습니다. 거절이 있는 함수의 `function-choice`(꼴 `refuses`)의 끝은 "거절은 결정표의 result 칸에 'refused <사유>' 로 적고 결정표의 머리줄에 refuses <사유> 를 적습니다"입니다(예전에는 거절을 함수에 두라는 결정 292의 안내).
- 결정 305: `expect`의 한 겹 경로의 필드가 가리키는 엔티티에 없으면 `example-expect`의 부분 `ref-field`("b1.room 은(는) Room 의 인스턴스를 가리키는데 Room 에는 필드 zzz 이(가) 없습니다. …")입니다. 두 겹은 그대로 오류이고, `value-path`의 글이 ".필드는 … 붙이고, 그 필드가 참조 필드이면 한 번 더 붙입니다(결정 223, 305)"입니다.
- 결정 310과 PR #203이 넘긴 것: 뒤에 `or`가 없는 `either`의 위치 인자는 `either-form`의 글이고(판정은 그대로 `expr-syntax`), 부름의 글이 `or`를 `either {a} or {b}`로 적습니다. 기능의 효과의 나눗셈의 근거가 없으면 `no-basis`의 부분 `divisor-effect`로 사건의 값의 자리를 적습니다. `audit`의 since 줄이 열거 필드의 새 값과 사건의 열거 값 자리에 든 부름도 "부른 함수 BandOf 의 check 에 기댐"으로 적습니다(부름이 없는 그 자리는 그대로 적지 않음).
- 진단 레지스트리가 바뀌어 `guide-ai.md` §8의 생성 구간에 `decision-refuses`의 행이 더해졌습니다.

#### 시험

`tests/test_c59_review_fixes.py`와 `tests/fixtures/c59/`, 적합성 사례 `c59-` 스물다섯을 더했습니다. 기대 출력이 바뀐 기존 사례는 스물여섯입니다(갈래의 글 열, `construct-place`의 공통 글 다섯, 독립 검토의 고침으로 글이 바뀐 셋 `c54-wide-decision-not-simple`, `c54-wide-not-simple`, `c49-expect-chained`, 종료 코드가 바뀐 여섯 `c54-form-between`, `c54-decision-between-when`, `c54-expr-path-expect`, `c57-yesno-value`, `c58-decision-yesno-cell`, `c58-decision-refused-cell`, 글만 바뀐 `c54-decision-header-refuses`, `c58-choice-refuses`). 오류 2와 답에 맞춰 앞 반영의 시험 열둘을 고치고 무엇이 바뀌었는지 독스트링에 적었습니다. 목록은 `tests/README.md`의 C-59 절에 있습니다.

#### 문서와 예제

- 결정 300~310을 `docs/decisions.md`에 적고, 결정 120, 148, 262, 293에 뒤의 결정을, 결정 279에 대체됨을, 결정 290, 292, 299에 일부 대체됨을 적었으며, 결정 259는 글을 고치지 않고 오류 1의 덧붙임을 달았습니다. 문서 지도와 결정 번호의 범위를 272~310으로 고쳤습니다.
- 제안 문서(`docs/proposals/goethe-2-core-grammar.md`)의 머리의 결정 범위, 6절(예·아니오 값), 7절(결정표의 거절), 10절과 16절의 표(`between`의 자리), 12절의 "전수는 세 가지" 표의 "쓰는 곳"(받은 값을 읽는 갈래), 17.3, 부록의 문법(`decision`의 `refuses`, `drow`의 `refused`, `comparison`의 `between`)과 그 설명을 고쳤습니다.
- `docs/guide-ai.md`(4절의 결정표의 머리줄, 거절, 예·아니오 값, 값 줄, 머리 행의 자리, `expect`의 한 겹, 6절의 받은 값을 읽는 갈래와 `between`의 자리, 결정 308), `README.md`의 "지금 되지 않는 것", `docs/guide-human.md`, `docs/cheatsheet.md`(`between`의 자리, 212행의 맨 `or`와 뺄셈), 언어 안내서(2장의 인용, 5장의 받은 값의 문장과 `between`과 머리 행, 6장의 뺄셈과 `between`의 자리, 부록 A, 부록 E의 인용), `docs/design.md`의 그 문장을 고쳤습니다. 언어 안내서 6장 9절의 표는 어휘의 정의가 빼는 구문을 따로 적습니다.
- 예제 78(배터리 충전 `power/`), 79(카페 `cafe/`), 80(놀이공원 `park/`), 81(가위바위보 3판 2선승 `match/`)을 원고 그대로 넣었습니다(결정 309). 원고의 수(`ChargeBattery` 상태 86개와 전이 344개, `PriceOf` 3가지와 갈래 3개, `ServeCoffee` 상태 120개와 전이 480개, `BandOf` 8가지와 갈래 4개, `Half` 2가지, `Fare` 8가지와 행 6개, `Price` 16가지, `SellTicket` 상태 64개와 전이 1024개, `Judge` 9가지와 행 7개, `BestOfThree` 상태 32개와 전이 288개)로 통과합니다. 놀이공원의 범위의 `values Won` 줄은 함수 `Half`의 `check`만 씁니다.

## 모듈: goethe-playground (끝자리)

goethe-lang의 평가 반복 15바퀴의 반영(C-59)에 맞춰 `site/`를 다시 찍었습니다. `press/test_press.py`의 견본의 머리 결과의 글을 갈래의 글이 칸을 적는 꼴(`Draft × Submit: 조건이 정확히 하나만 성립해야 하는데 0개가 성립합니다`)로 맞췄습니다. 자료와 글, 승인 기록은 고치지 않았습니다.

## 문서: goethe-lang/docs/work/claude-code.md

§3의 상태 표에 C-59의 행을, §4에 C-59 절을, §5.3에 C-59의 맡는 파일의 행을 더하고, §5.5의 단계 0에 C-59를 넣었다.

## 문서: goethe-lang/docs/work/project-session.md

§6.1의 단계 표의 단계 0에 C-59를 넣고, 결정 120의 자리 문장에 결정 300을 덧붙였다.
