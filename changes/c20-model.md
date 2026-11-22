작업: C-20 모델
제목: 대상 없는 참조와 기한이 가리키는 없는 이름의 거부, 카운터 포화의 보고
약화: 없음

## 모듈: goethe-lang (끝자리)

평가 보고서 v0.1.0의 반영 C-20 가운데 **모델 단위**(탐색과 범위, 시간, 합성)입니다(`docs/work/claude-code.md`의 C-20, 0.2.0 선별 표의 "맡을 작업"에서 "C-20 모델"로 적힌 것). 발견 5, 8과 13의 카운터 포화를 고쳤고, 0.2.0 선별 표의 5, 8, 13행에는 이 변경이 고친 부분만 덧붙였습니다. `place_order`의 기대 출력과 시연 출력은 그대로입니다.

- **발견 5(대상 없는 `handled by`, `given`).** 닫힘 검사가 이 기능 안에서 판정할 수 있는 참조를 봅니다. `handled by` 뒤에 기능 이름이 없으면 오류(`handled-no-target`), `given`이 `<기능>.<문장 번호>` 꼴이 아니면 오류(`given-form`), 이 기능 자신을 가리키는 `given`의 문장이 없으면 오류(`given-unknown-statement`)입니다. 다른 기능을 가리키는 참조의 대상이 실제로 있는지는 아직 보지 않습니다. 기능을 찾는 방법(같은 폴더의 기능 파일, 명령줄로 받기, 어휘에 선언하기 따위)이 설계에 없고, 예시 `place_order`의 두 참조(`RefundOrder`, `Inventory.I2`)가 저장소에 없는 대상이어서 그대로 오류로 하면 예시와 시연이 실패하기 때문입니다(작업 문서 §0.4). PR #21의 남은 질문에 올렸습니다.
- **발견 8(없는 사건·상태 이름 거부, 남은 조건식 검사).** `within`의 기점 사건이 `observes`에 없으면 오류(`within-unknown-event`)입니다. 예전에는 그 사건의 횟수가 늘 0이어서 기한이 조용히 통과했습니다. 조건이 생애 주기의 상태 필드를 `is one of`로 견주면 그 이름이 어휘의 상태여야 합니다(`within-unknown-state`). 끝까지 마친 탐색에서 기점 사건이 한 번도 일어나지 않은 기한은 행의 공허함과 같은 규칙으로 오류입니다(`within-vacuous`). "남은 조건식 검사"를 이 공허함으로 읽은 것은 Claude의 해석입니다(PR #21의 남은 질문). 초 단위와 타이머의 지속 시간은 선별 표대로 보류(설계)라 다루지 않았습니다.
- **발견 13(카운터 포화 보고).** 탐색 중에 사건의 횟수가 상한(3)에 이른 뒤에도 그 사건이 일어나면, `check`가 [2/4]에 `주의` 줄과 처음 포화된 시나리오를 보입니다(`saturated`). 통과와 실패, 증거 기록, `questions`·`test`·`diff`의 판정은 바꾸지 않습니다. C-03의 정적 주의 `count-over-cap`(식의 비교가 상한 너머의 수에 따라 갈림)과 겹치지 않게, 식을 보지 않고 탐색에서 실제로 포화된 때만 냅니다(PR #16의 남은 질문 5). `--json`에서는 `diagnostics`에만 있고 결과의 다른 키는 그대로입니다.
- **진단 레지스트리.** `closure` 구역에 다섯, `explore` 구역에 둘(`within-vacuous`, `saturated`)을 더했고, §8 표의 행 `within-vacuous`와 `saturated`를 더했습니다. `guide-ai.md` 8절을 `tools/diagnostics_table.py`로 다시 생성했습니다.
- **시험.** 반드시 실패해야 하는 입력(`tests/fixtures/c20_*.goethe`, 구멍마다 하나씩 여섯과 닫힘 검사의 다섯 오류를 모은 하나)과 `tests/test_c20_model.py`의 시험 9개를 먼저 커밋했습니다. 그때 이 변경 전의 검사기에서 9개 가운데 5개가 실패했고(나머지 넷은 바르게 쓴 진술이 통과하는지와 포화를 잘못 보고하지 않는지), 고친 뒤 모두 통과합니다. 적합성 사례 `c20-*` 9개를 더했습니다(모두 100개).
- **기대 출력.** `c01-guard-overlap`에 L1의 공허함 한 줄이 더해졌습니다(겹친 조건 때문에 `PaymentRequested`가 한 번도 일어나지 않습니다). `c06-booking-check`에 `RequestDeclined`의 포화 두 줄이 더해졌습니다. 그 밖의 기존 사례는 그대로입니다.
- **문서.** `docs/guide-ai.md` 10절의 "시간"과 "기능 사이의 검사"를 고치고 "사건의 횟수"를 더했습니다. README "지금 되지 않는 것"에 횟수의 상한을 더하고 기능 사이의 합성 항목을 고쳤습니다.
- **goethe-playground.** 검사기와 `guide-ai.md`가 바뀌어 `python3 goethe-playground/press/build.py`로 `site/`를 다시 찍었습니다(작업 문서 §5.3). 틀 견본 둘(할 일 목록의 `TaskCompleted`, 좌석 예약의 `SoldOut`)의 `check` 출력에 포화의 `주의` 두 줄이 더해졌고, 나머지는 엔진 해시 말고 그대로입니다. playground의 다른 파일은 고치지 않았습니다.

**이전 평가의 실험을 다시 돌린 결과.** 보고서의 실험 사본은 저장소에 없어, 보고서가 이름을 든 입력을 `place_order.goethe`에서 다시 만들어 이 변경 전(`main`의 `9bbf40a`)과 이 변경에서 돌렸습니다.

| 발견 | 입력 | 이 변경 전 | 이 변경 | 상태 |
| --- | --- | --- | --- | --- |
| 5 | `handled by NoSuchFeature`, `given Nonexistent.I99` | 통과 | 통과 | 열림(남은 질문) |
| 5 | 이름 없는 `handled by`, `given Inventory`, `given PlaceOrder.I9` | 통과 | 실패 | 닫힘 |
| 8 | `within 1 seconds of OrderRejected(order): order.state is one of Draft` | 실패 | 실패 | 닫힘(이 변경 전부터) |
| 8 | 기점 사건의 오타, `is one of`의 없는 상태, 기점이 일어나지 않는 기한(`Alert`) | 통과 | 실패 | 닫힘 |
| 8 | 35초를 3500초로 | 통과 | 통과 | 보류(설계) |
| 13 | 회의실 예약의 `check`(`RequestDeclined`가 3을 넘음) | 보고 없음 | `주의` | 닫힘 |

달라지는 동작은 위의 새 오류 여섯과 새 주의 하나입니다. 새 오류는 모두 예전에 통과하던 진술을 실패로 바꾸는 쪽이고, 새 주의는 종료 코드를 바꾸지 않습니다.

## 선별 표: goethe-lang 5

일부 닫힘. 이 기능 안에서 판정할 수 있는 것(이름 없는 `handled by`, 꼴이 틀린 `given`, 이 기능의 없는 문장을 가리키는 `given`)은 오류. 다른 기능을 가리키는 참조의 대상은 여전히 확인하지 않음(`handled by NoSuchFeature`, `given Nonexistent.I99`가 통과). 기능을 찾는 방법이 정해지지 않아 PR #21의 남은 질문에 올림

## 선별 표: goethe-lang 8

수용한 부분 닫힘. 기점 사건이 `observes`에 없거나 조건이 어휘에 없는 상태를 가리키면 오류, 기점 사건이 탐색에서 한 번도 일어나지 않는 기한은 공허함으로 오류. 보고서의 `within 1 seconds of OrderRejected(order): order.state is one of Draft`는 실패. 35를 3500으로 바꾼 진술은 여전히 통과(보류한 설계 부분)

## 선별 표: goethe-lang 13

카운터 포화 보고 닫힘. 탐색 중 실제로 포화된 사건을 `check`가 `주의`로 보고함
