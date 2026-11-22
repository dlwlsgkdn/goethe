# goethe-playground/frames

작업실의 틀 셋입니다(설계 문서 7.1~7.3절). 빈 칸에서 시작하지 않도록 틀마다 견본 세 파일과 카드를 둡니다. `press/build.py`가 이 폴더를 읽어 `site/engine/frames.json`을 찍습니다.

| 경로 | 내용 |
| --- | --- |
| `common.json` | 세 틀이 함께 쓰는 것: 상태 상한, 고정 낱말 열두 개, 검사기가 아직 경고하지 않는 함정 일곱 가지(설계 5.1절의 G9), 청탁서의 공통 문단 |
| `order/card.json` | 주문 접수 변형. 견본은 `goethe-lang/prototype`의 원본(`commerce.goethe`, `small.world`, `place_order.goethe`)을 그대로 읽습니다 |
| `machine/card.json`, `machine/approval/`, `machine/todo/` | 상태 기계. 견본은 문서 승인과 할 일 목록입니다 |
| `seats/card.json`, `seats/seats/` | 수량 예약. 견본은 좌석 예약입니다 |

## 위장 견본

`machine/`과 `seats/`의 견본은 2단계 전의 검사기에 맞춘 위장입니다. 지금의 검사기는 `entity Order`의 state만 생애 주기로 읽고 재고는 `Stock`의 `on_hand`와 `reserved`로만 읽으므로, 문서와 할 일과 예약 한 건을 `Order`로, 좌석을 `Stock`으로 적었습니다. 원형은 `research/frames/`의 `h1-approval`, `h3-todo`, `h4-seats`이고 글자를 바꾸지 않고 옮겼습니다. 2단계에서 검사기가 엔티티 이름과 정적 속성을 받게 되면 틀의 견본은 `goethe-lang/prototype/examples/`로 옮겨 제 이름으로 다시 씁니다(설계 7.1절).

## 카드

카드에는 메시지를 적지 않습니다. "쓸 수 없는 것"(`cannot`)과 "알려진 함정"(`pitfalls`)은 견본에 가할 고침(`edits`)만 갖고, 빌드가 그 입력으로 검사기를 실제로 돌려 나온 글을 `outcome`에 채웁니다(설계 7.3절). 그래서 검사기의 문구가 바뀌면 카드의 글도 다음 빌드에서 따라 바뀝니다.

빌드가 멈추는 경우는 셋입니다.

- 견본이 작업실의 상태 상한(`common.json`의 `maxStates`)에서 check를 통과하지 못합니다.
- 고침의 옛 글(`old`)이 견본에 정확히 한 번 나오지 않습니다.
- "쓸 수 없는 것"의 입력이 check를 통과합니다. 카드가 틀린 것이기 때문입니다.

`edits`의 `file`은 `vocab`, `world`, `feature` 가운데 하나입니다. 작업실의 [넣어 보기]는 같은 고침을 견본에 적용해 원고 칸에 넣습니다.
