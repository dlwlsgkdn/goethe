# goethe-playground/frames

작업실의 틀 다섯입니다(설계 문서 7.1~7.3절, 10절 "새 어휘 틀"). 앞의 넷은 빈 칸에서 시작하지 않도록 틀마다 견본 세 파일과 카드를 둡니다. 다섯째 "새 어휘"는 견본이 없는 틀이고 아래 "견본이 없는 틀"에 따로 적었습니다. `press/build.py`가 이 폴더를 읽어 `site/engine/frames.json`을 찍습니다. 틀의 차례는 `build.py`의 `FRAME_ORDER`입니다.

| 경로 | 내용 |
| --- | --- |
| `common.json` | 네 틀이 함께 쓰는 것: 상태 상한, 고정 낱말(2단계 뒤로 비었습니다), 검사기가 오류로 막지 않는 함정(설계 5.1절의 G9 일곱 가지 가운데 둘. 나머지는 이제 읽을 때의 오류라 뺐습니다), 청탁서의 공통 문단 |
| `order/card.json` | 주문 접수 변형. 견본은 `goethe-lang/prototype`의 원본(`commerce.goethe`, `small.world`, `place_order.goethe`)을 그대로 읽습니다 |
| `machine/card.json`, `machine/todo/` | 상태 기계. 견본은 문서 승인(`goethe-lang/tests/fixtures/approval`을 그대로 읽습니다)과 할 일 목록(`machine/todo/`)입니다 |
| `seats/card.json`, `seats/seats/` | 수량 예약. 견본은 좌석 예약입니다 |
| `booking/card.json` | 속성으로 가르는 예약(넷째 틀). 견본은 회의실 예약(`goethe-lang/tests/fixtures/booking`을 그대로 읽습니다)입니다 |
| `newvocab/card.json`, `newvocab/skeleton.goethe` | 새 어휘(다섯째 틀, PG-11). 견본이 없습니다. 어휘와 범위는 머리줄 한 줄씩에서 시작하고, 기능 칸에는 작업실이 대는 읽기 전용 뼈대가 놓입니다 |

## 견본의 자리

2단계 전의 견본은 검사기에 맞춘 위장이었습니다. 그때의 검사기는 `entity Order`의 state만 생애 주기로 읽고 재고는 `Stock`의 `on_hand`와 `reserved`로만 읽었으므로, 문서와 할 일과 예약 한 건을 `Order`로, 좌석을 `Stock`으로 적었습니다.

goethe-lang C-06(엔티티와 식 문법의 일반화) 뒤로 검사기가 엔티티, 필드, 모음, 사건의 효과를 어휘에서 읽으므로 위장을 걷어 냈습니다(PG-04).

- 문서 승인과 회의실 예약은 C-06이 `goethe-lang/tests/fixtures/`에 둔 시험 자료를 그대로 읽습니다. 설계 문서는 이 자리를 `goethe-lang/prototype/examples/`로 적었지만, 예시의 어휘와 범위는 사람의 영역이라 C-06이 시험 자료로 두었습니다(`goethe-lang/docs/work/claude-code-done.md`의 C-06). 그 자료가 바뀌면 다음 빌드의 견본도 따라 바뀝니다.
- 할 일 목록과 좌석 예약은 goethe-lang에 짝이 없어 이 폴더에 둡니다. 원형은 `research/frames/`의 `h3-todo`, `h4-seats`입니다. 할 일 목록은 `Order`를 `Task`로 바꿨을 뿐입니다. 좌석 예약은 이름을 바꾸면서, 위장 판이 검사기의 기본 꼴에 기대던 엔티티(예약 `Booking`, 좌석 줄 `SeatLine`, 공연 `Show`)와 타입 `Count`를 어휘에 선언했습니다. 표와 불변식과 예시의 뜻은 그대로이고, 상태 수도 원형과 같습니다(100개, 1,120개).

## 카드

카드에는 메시지를 적지 않습니다. "쓸 수 없는 것"(`cannot`)과 "알려진 함정"(`pitfalls`)은 견본에 가할 고침(`edits`)만 갖고, 빌드가 그 입력으로 검사기를 실제로 돌려 나온 글을 `outcome`에 채웁니다(설계 7.3절). 그래서 검사기의 문구가 바뀌면 카드의 글도 다음 빌드에서 따라 바뀝니다. `press/test_press.py`가 커밋된 카드의 글을 지금의 검사기로 다시 돌려 견줍니다.

빌드가 멈추는 경우는 셋입니다.

- 견본이 작업실의 상태 상한(`common.json`의 `maxStates`)에서 check를 통과하지 못합니다.
- 고침의 옛 글(`old`)이 견본에 정확히 한 번 나오지 않습니다.
- "쓸 수 없는 것"의 입력이 check를 통과합니다. 카드가 틀린 것이기 때문입니다.

`edits`의 `file`은 `vocab`, `world`, `feature` 가운데 하나입니다. 작업실의 [넣어 보기]는 같은 고침을 견본에 적용해 원고 칸에 넣습니다.

## 견본이 없는 틀: 새 어휘

카드의 `kind`가 `vocabulary`인 틀입니다(설계 문서 10절 "새 어휘 틀"). 새 도메인의 어휘를 빈 자리에서 써 보는 자리여서 check를 통과하는 견본이 없습니다. 검사기는 기능 파일 하나에서 시작해 어휘와 범위를 찾으므로, 작업실이 뼈대 기능 파일을 대고 그것과 함께 check를 돌립니다. 검사기는 고치지 않았습니다.

- **뼈대**(`skeleton.goethe`)는 머리줄과 절마다의 `none`입니다. `lifecycle` 절은 없습니다(goethe 2에는 대상 없는 `lifecycle` 머리줄이 없습니다). `{vocabulary}` 자리에는 어휘 칸 첫 줄의 이름이 들어갑니다. 읽는 규칙은 검사기가 어휘를 찾는 규칙 하나(첫 줄을 공백에서 나눈 첫 두 낱말이 `vocabulary`와 그 이름)이고, 빌드(`build.py`의 `vocab_name`)와 작업실(`workshop.js`의 `vocabName`)이 같은 규칙을 씁니다. 이름을 읽지 못하면 빈 자리의 이름(`start`의 어휘 첫 줄)을 씁니다.
- 뼈대에 대상과 `resting:`을 적지 않습니다. 적으면 check가 0칸의 표를 닫힌 것으로 보고 통과해, 기능에 대해 아무것도 말하지 않는 증거를 남기기 때문입니다.
- 읽히는 어휘와 범위에서는 뼈대의 진단 셋(`missing-section`, `no-exit`, `timer-exit`. 카드의 `skeleton.codes`)만 남고 종료 코드는 1입니다. 작업실은 이것을 통과라고 하지 않고 "검사기가 어휘와 범위를 읽었습니다. 기능은 보지 않았습니다"라고 적습니다. 뼈대가 기대는 것은 `lifecycle` 절이 없으면 어휘의 첫 `one of` 필드를 생애 주기로 삼는다는 검사기의 기본값입니다. 이 동작이 바뀌면 `press/test_press.py`의 `NewVocabularyFrameTest`가 실패합니다.
- **카드의 세 표**는 원고 칸에 넣을 글만 갖습니다. 글은 `base`(읽히는 어휘와 범위 한 벌. 견본이 아니고 원고 칸에 싣지 않습니다)에 가할 고침(`edits`)으로 적고, 빌드가 고친 글을 뼈대와 함께 돌려 `files`(세 파일의 글)와 `outcome`을 채웁니다. `mark`는 검사기가 짚어야 하는 줄의 글입니다.
  - `catches`("검사기가 잡는 것"): 종료 코드 2이고 오류가 어휘나 범위에 놓입니다. `stops`가 `skeleton`인 항목(`one of` 필드가 없는 어휘)만 다릅니다. 검사기가 뼈대에 표가 없다며 멈추므로 뼈대의 진단만 남고, 카드에는 그 글을 싣습니다.
  - `misses`("검사기가 잡지 못하는 것"): 종료 코드 1이고 뼈대의 진단만 남습니다.
  - `limits`("알려진 한계"): 종료 코드 1인데 어휘나 범위에 놓인 오류가 남습니다. 뼈대가 채울 수 없는 것입니다(결과가 타입의 한계를 넘을 수 있는 정의의 `since` 근거).

  항목이 제 표의 조건에 맞지 않거나 검사기가 `mark`의 줄을 짚지 않으면 빌드가 멈춥니다. 검사기가 바뀌어 잡지 못하던 것을 잡게 되면 그 항목을 다른 표로 옮깁니다.

자체 검사(`static/selftest.js`)는 틀과 견본과 카드 항목 몇을 이름으로 집습니다. 새 어휘 틀에서는 빈 자리 `blank`, 잡는 것의 `owner-robot`, `effect-twice`, `effect-target`, `define-result`, `world-unknown-field`, 잡지 못하는 것의 `unused-type`, 알려진 한계의 `subtraction-since`입니다. 나머지 틀에서는 주문 접수 틀의 견본 `place-order`, 그 카드의 `order-total`과 둘째 "쓸 수 없는 것", 상태 기계의 `approval`, 수량 예약의 `seats`와 기능 파일 `book_seats.goethe`입니다. 이 이름을 바꾸면 자체 검사도 함께 고쳐야 합니다. `press/test_press.py`의 `test_ids_the_selftest_reads`가 이것을 지킵니다.
