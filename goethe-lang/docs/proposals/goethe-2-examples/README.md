# goethe 2의 1단계 꼴로 쓴 예시: 카운터, 신호등, 번호표, 엘리베이터, 장바구니, 출석

> **상태: 예시. 승인되지 않음(`unapproved`).** 제안 문서 [`../goethe-2-core-grammar.md`](../goethe-2-core-grammar.md)의 13절과 17.2의 완료 조건이 가리키는 진술이다. 카운터, 신호등, 번호표는 평가 반복 3바퀴의 반영(C-43)이, 엘리베이터, 장바구니, 출석은 평가 반복 4바퀴의 반영(C-44)이 들였다. 수 타입의 한계와 범위의 값은 사람이 정할 값이어서(결정 128) 그 PR의 본문에 표로 적었고, 소유자가 그대로 확인했다(앞의 셋은 결정 197, 뒤의 셋은 2026-12-08에 원고 그대로).

goethe 2의 1단계 꼴(`grammar: 2`)로 쓴 기능 여섯이다. 여섯 모두 아래 명령으로 `check`를 통과하고, 적합성 사례 `c43-example-counter`, `c43-example-light`, `c43-example-dispenser`, `c44-example-lift`, `c44-example-basket`, `c44-example-roll`이 그 출력을 지킨다. 명령은 `goethe-lang/`에서 돌린다.

| 폴더 | 기능 | 표 | 명령 |
| --- | --- | --- | --- |
| `counter/` | 카운터 `CountUpDown`. 0에서 5까지 올리고 내리며, 끝에서는 거절을 내보낸다 | `lifecycle` | `python3 prototype/goethe.py check docs/proposals/goethe-2-examples/counter/count_up_down.goethe --world docs/proposals/goethe-2-examples/counter/counter.world` |
| `light/` | 신호등 `CycleLight`. 바깥의 시계가 보내는 `Tick`마다 빨강, 초록, 노랑을 돈다 | `lifecycle` | `python3 prototype/goethe.py check docs/proposals/goethe-2-examples/light/cycle_light.goethe --world docs/proposals/goethe-2-examples/light/light.world` |
| `dispenser/` | 번호표 `IssueTicket`. `Take`를 받으면 지금 번호를 `Issued(number)`로 내주고 다음 번호로 넘어가며, 3 다음은 1이다 | `reactions` | `python3 prototype/goethe.py check docs/proposals/goethe-2-examples/dispenser/issue_ticket.goethe --world docs/proposals/goethe-2-examples/dispenser/dispenser.world` |
| `lift/` | 엘리베이터 층 이동 `MoveElevator`(예제 19). 부르면 그 층으로 떠나고, 층 감지기가 목표 층을 알리면 선다 | `lifecycle` | `python3 prototype/goethe.py check docs/proposals/goethe-2-examples/lift/move_elevator.goethe --world docs/proposals/goethe-2-examples/lift/lift.world` |
| `basket/` | 장바구니 수량 `CartQuantity`(예제 20). 1개나 2개씩 담고 빼며 5개까지이고, 바뀔 때마다 수량과 금액(개당 3000원)을 알린다 | `reactions` | `python3 prototype/goethe.py check docs/proposals/goethe-2-examples/basket/cart_quantity.goethe --world docs/proposals/goethe-2-examples/basket/basket.world` |
| `roll/` | 출석 체크 `Attendance`(예제 21). 출석하면 지각 여부를 적고 알리며, 두 번째 출석은 중복으로 알린다. 결석은 사유 처리할 수 있다 | `lifecycle` | `python3 prototype/goethe.py check docs/proposals/goethe-2-examples/roll/attendance.goethe --world docs/proposals/goethe-2-examples/roll/roll.world` |

카운터와 신호등은 적합성 사례 `c37-table-counter`와 `c37-table-light`의 시험 자료(C-37 라)를 옮겼고, 어휘의 머리 주석만 바꿨다. 카운터는 `lifecycle` 표의 시험 자료(`c37-table-counter`)를 옮긴 것이라 상태가 `Active` 하나뿐인 생애 주기이고, 상태 없는 기능의 본보기는 `dispenser/`다(제안 문서 16절, 결정 102. 평가 반복 4바퀴의 반영 C-44). 번호표의 2행은 3에서 1로 돌아가는 행이다. 지금 검사기는 `reactions` 표의 `when` 갈래도 한쪽이 다른 쪽의 `not`인 짝과 결정 199의 두 짝(`X equals yes`와 `X equals no`, `A equals V`와 `A is not V`)만 받아서, 2행의 `when`을 `dispenser.upcoming equals 3`으로 적으면 닫힘 검사가 "조건 확인 필요" 오류를 낸다. 그래서 2행의 `when`은 1행의 부정 `not (dispenser.upcoming less than 3)`으로 적었다. 여러 갈래 조건은 2단계에 들어온다(제안 문서 17.3).

엘리베이터, 장바구니, 출석은 프로젝트 세션이 넘긴 원고 그대로다. 표의 칸을 맞추는 빈칸, 머리줄의 낱말 사이 빈칸, 절 사이의 빈 줄, 어휘의 머리 주석만 앞의 셋처럼 다듬었다. 범위 파일은 원고의 `small.world`를 앞의 셋의 관례대로 `<폴더>.world`(`lift.world`, `basket.world`, `roll.world`)로 두었고, 그 안의 `world small`과 값은 그대로다. 장바구니는 값을 싣는 기능이라 `test --impl`로 구현과 대조하는 적합성 사례 `c44-example-basket-impl`(구현 `tests/fixtures/c44/impl/cart_impl.py`)과, 5개를 넘는 담기를 거절하지 않는 구현의 불일치를 보이는 `c44-example-basket-impl-buggy`가 있다.
