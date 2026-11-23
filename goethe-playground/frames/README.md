# goethe-playground/frames

작업실의 틀 넷입니다(설계 문서 7.1~7.3절). 빈 칸에서 시작하지 않도록 틀마다 견본 세 파일과 카드를 둡니다. `press/build.py`가 이 폴더를 읽어 `site/engine/frames.json`을 찍습니다. 틀의 차례는 `build.py`의 `FRAME_ORDER`입니다.

| 경로 | 내용 |
| --- | --- |
| `common.json` | 네 틀이 함께 쓰는 것: 상태 상한, 고정 낱말(2단계 뒤로 비었습니다), 검사기가 아직 경고하지 않는 함정(설계 5.1절의 G9), 청탁서의 공통 문단 |
| `order/card.json` | 주문 접수 변형. 견본은 `goethe-lang/prototype`의 원본(`commerce.goethe`, `small.world`, `place_order.goethe`)을 그대로 읽습니다 |
| `machine/card.json`, `machine/todo/` | 상태 기계. 견본은 문서 승인(`goethe-lang/tests/fixtures/approval`을 그대로 읽습니다)과 할 일 목록(`machine/todo/`)입니다 |
| `seats/card.json`, `seats/seats/` | 수량 예약. 견본은 좌석 예약입니다 |
| `booking/card.json` | 속성으로 가르는 예약(넷째 틀). 견본은 회의실 예약(`goethe-lang/tests/fixtures/booking`을 그대로 읽습니다)입니다 |

## 견본의 자리

2단계 전의 견본은 검사기에 맞춘 위장이었습니다. 그때의 검사기는 `entity Order`의 state만 생애 주기로 읽고 재고는 `Stock`의 `on_hand`와 `reserved`로만 읽었으므로, 문서와 할 일과 예약 한 건을 `Order`로, 좌석을 `Stock`으로 적었습니다.

goethe-lang C-06(엔티티와 식 문법의 일반화) 뒤로 검사기가 엔티티, 필드, 모음, 사건의 효과를 어휘에서 읽으므로 위장을 걷어 냈습니다(PG-04).

- 문서 승인과 회의실 예약은 C-06이 `goethe-lang/tests/fixtures/`에 둔 시험 자료를 그대로 읽습니다. 설계 문서는 이 자리를 `goethe-lang/prototype/examples/`로 적었지만, 예시의 어휘와 범위는 사람의 영역이라 C-06이 시험 자료로 두었습니다(`goethe-lang/docs/work/claude-code.md`의 C-06). 그 자료가 바뀌면 다음 빌드의 견본도 따라 바뀝니다.
- 할 일 목록과 좌석 예약은 goethe-lang에 짝이 없어 이 폴더에 둡니다. 원형은 `research/frames/`의 `h3-todo`, `h4-seats`입니다. 할 일 목록은 `Order`를 `Task`로 바꿨을 뿐입니다. 좌석 예약은 이름을 바꾸면서, 위장 판이 검사기의 기본 꼴에 기대던 엔티티(예약 `Booking`, 좌석 줄 `SeatLine`, 공연 `Show`)와 타입 `Count`를 어휘에 선언했습니다. 표와 불변식과 예시의 뜻은 그대로이고, 상태 수도 원형과 같습니다(100개, 1,120개).

## 카드

카드에는 메시지를 적지 않습니다. "쓸 수 없는 것"(`cannot`)과 "알려진 함정"(`pitfalls`)은 견본에 가할 고침(`edits`)만 갖고, 빌드가 그 입력으로 검사기를 실제로 돌려 나온 글을 `outcome`에 채웁니다(설계 7.3절). 그래서 검사기의 문구가 바뀌면 카드의 글도 다음 빌드에서 따라 바뀝니다. `press/test_press.py`가 커밋된 카드의 글을 지금의 검사기로 다시 돌려 견줍니다.

빌드가 멈추는 경우는 셋입니다.

- 견본이 작업실의 상태 상한(`common.json`의 `maxStates`)에서 check를 통과하지 못합니다.
- 고침의 옛 글(`old`)이 견본에 정확히 한 번 나오지 않습니다.
- "쓸 수 없는 것"의 입력이 check를 통과합니다. 카드가 틀린 것이기 때문입니다.

`edits`의 `file`은 `vocab`, `world`, `feature` 가운데 하나입니다. 작업실의 [넣어 보기]는 같은 고침을 견본에 적용해 원고 칸에 넣습니다.

자체 검사(`static/selftest.js`)는 틀과 견본과 카드 항목 몇을 이름으로 집습니다. 주문 접수 틀의 견본 `place-order`, 그 카드의 `order-total`과 둘째 "쓸 수 없는 것", 상태 기계의 `approval`, 수량 예약의 `seats`와 기능 파일 `book_seats.goethe`입니다. 이 이름을 바꾸면 자체 검사도 함께 고쳐야 합니다. `press/test_press.py`의 `test_ids_the_selftest_reads`가 이것을 지킵니다.
