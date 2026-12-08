# goethe 2의 1단계 꼴로 쓴 예시: 카운터, 신호등, 번호표

> **상태: 예시. 승인되지 않음(`unapproved`).** 제안 문서 [`../goethe-2-core-grammar.md`](../goethe-2-core-grammar.md)의 13절과 17.2의 완료 조건이 가리키는 진술이다. 평가 반복 3바퀴의 반영(C-43)이 들였다. 수 타입의 한계와 범위의 값은 사람이 정할 값이어서(결정 128) 그 PR의 본문에 표로 적었다.

goethe 2의 1단계 꼴(`grammar: 2`)로 쓴 기능 셋이다. 셋 모두 아래 명령으로 `check`를 통과하고, 적합성 사례 `c43-example-counter`, `c43-example-light`, `c43-example-dispenser`가 그 출력을 지킨다. 명령은 `goethe-lang/`에서 돌린다.

| 폴더 | 기능 | 표 | 명령 |
| --- | --- | --- | --- |
| `counter/` | 카운터 `CountUpDown`. 0에서 5까지 올리고 내리며, 끝에서는 거절을 내보낸다 | `lifecycle` | `python3 prototype/goethe.py check docs/proposals/goethe-2-examples/counter/count_up_down.goethe --world docs/proposals/goethe-2-examples/counter/counter.world` |
| `light/` | 신호등 `CycleLight`. 바깥의 시계가 보내는 `Tick`마다 빨강, 초록, 노랑을 돈다 | `lifecycle` | `python3 prototype/goethe.py check docs/proposals/goethe-2-examples/light/cycle_light.goethe --world docs/proposals/goethe-2-examples/light/light.world` |
| `dispenser/` | 번호표 `IssueTicket`. `Take`를 받으면 지금 번호를 `Issued(number)`로 내주고 다음 번호로 넘어가며, 3 다음은 1이다 | `reactions` | `python3 prototype/goethe.py check docs/proposals/goethe-2-examples/dispenser/issue_ticket.goethe --world docs/proposals/goethe-2-examples/dispenser/dispenser.world` |

카운터와 신호등은 적합성 사례 `c37-table-counter`와 `c37-table-light`의 시험 자료(C-37 라)를 옮겼고, 어휘의 머리 주석만 바꿨다. 번호표의 2행은 3에서 1로 돌아가는 행이다. 지금 검사기는 `reactions` 표의 `when` 갈래도 한쪽이 다른 쪽의 `not`인 짝만 받아서, 2행의 `when`을 `dispenser.upcoming equals 3`으로 적으면 닫힘 검사가 "조건 확인 필요" 오류를 낸다. 그래서 2행의 `when`은 1행의 부정 `not (dispenser.upcoming less than 3)`으로 적었다. 여러 갈래 조건은 2단계에 들어온다(제안 문서 17.3).
