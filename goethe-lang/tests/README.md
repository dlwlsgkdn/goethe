# 테스트

참조 엔진 `prototype/goethe.py`의 지금 동작을 기대 출력으로 고정해 둔 곳입니다. 사람과 AI의 변경은 모두 이 기대 출력으로 판정합니다. 명령은 모두 `goethe-lang/`에서 실행합니다. Python 표준 라이브러리만 씁니다.

```
python3 -m tests.conformance             적합성 묶음: 모든 사례를 돌려 기대 출력과 비교합니다
python3 -m tests.conformance <이름>...   이름을 준 사례만 돌립니다
python3 -m tests.conformance --bless     실제 출력으로 기대 출력을 갱신합니다
python3 -m tests.doc_outputs             문서 출력 검사: 문서에 옮긴 출력이 실제 출력과 맞는지 봅니다
python3 -m tests.language_guide          언어 안내서(docs/language/)의 상자가 예시 파일, 검사기의 결과와 맞는지 봅니다
python3 -m unittest discover -s tests -t .   위 두 도구 자체의 테스트와 진단 레지스트리의 테스트
python3 tools/diagnostics_table.py --check   docs/guide-ai.md §8 의 표가 진단 레지스트리와 같은지 봅니다
```

검사기의 기존 회귀 테스트는 `prototype/`에서 `python3 -m unittest test_goethe`로 돌립니다.

## 적합성 묶음

`conformance/` 아래의 폴더 하나가 사례 하나입니다. 들어가는 파일은 다음과 같습니다.

| 파일 | 내용 | 없어도 되나요 |
| --- | --- | --- |
| `cmd` | `goethe.py` 뒤에 붙일 인자 한 줄. `#`로 시작하는 줄은 설명입니다 | 아니요 |
| `inputs` | 사례에 더할 입력 파일. 한 줄에 하나, `goethe-lang/` 기준 경로입니다. `<경로> <놓을 곳>`으로 쓰면 사례 폴더 안의 그 자리(`new/small.world` 같은 하위 폴더)에 놓습니다 | 예 |
| `setup` | `cmd` 앞에 차례로 실행할 인자 줄들. 출력은 비교하지 않습니다 | 예 |
| `expected_stdout` | 기대 표준 출력 | `--bless`가 만듭니다 |
| `expected_code` | 기대 종료 코드 | `--bless`가 만듭니다 |

실행기는 사례마다 `prototype/`의 파일과 검사기 패키지 `goethe_lang/`(바이트코드는 빼고)을 새 임시 폴더에 복사하고, `inputs`의 파일을 그 옆에 놓은 뒤 그 폴더에서 `python3 goethe.py <cmd>`를 부릅니다. 그래서 어휘(`commerce.goethe`)와 범위(`small.world`)는 늘 원본을 쓰고, 증거 장부는 사례끼리 나누지 않으며, `prototype/`의 장부도 건드리지 않습니다.

차이가 있으면 unified diff와 종료 코드의 차이를 보이고 실패 코드 1로 끝납니다.

### 기대 출력을 바꿀 때

기대 출력은 작업이 출력을 바꾸라고 한 경우에만 바꿉니다(`docs/work/claude-code.md` §2의 2, §5.1의 6).

1. 코드를 고친 뒤 `python3 -m tests.conformance`로 어느 사례가 왜 달라졌는지 봅니다.
2. 달라진 것이 모두 의도한 변경일 때만 `python3 -m tests.conformance --bless <이름>...`으로 갱신합니다.
3. `git diff tests/conformance/`로 갱신된 기대 출력을 확인하고, PR의 "바뀐 기대 출력과 그 이유"에 적습니다.

새 사례 폴더의 이름은 작업 ID로 시작합니다(예: `c06-library-check`).

### 처음 넣은 사례 (C-01)

`run_demo.sh`의 실행 아홉 개입니다. 기대 출력은 `prototype/demo_output.txt`의 해당 구간과 글자까지 같습니다.

| 사례 | 명령 |
| --- | --- |
| `c01-demo-1-check` | `check place_order.goethe` |
| `c01-demo-2-check-missing-row` | `check place_order_missing_row.goethe` |
| `c01-demo-3-test` | `test place_order.goethe --impl order_service.py` |
| `c01-demo-4-test-buggy` | `test place_order.goethe --impl order_service_buggy.py` |
| `c01-demo-5-questions` | `questions place_order.goethe`. 변이 35개에서 질문 8개가 남는 사례이기도 합니다(C-20 비교 전에는 변이 7개에서 질문 2개) |
| `c01-demo-6-diff` | `diff place_order.goethe place_order_v2.goethe` |
| `c01-demo-7-monitor-ok` | `monitor place_order.goethe log_ok.jsonl` |
| `c01-demo-8-monitor-late` | `monitor place_order.goethe log_late.jsonl`. `log_late.jsonl`에 대한 위반 사례이기도 합니다 |
| `c01-demo-9-audit` | `audit place_order.goethe`. 앞의 여덟 실행 가운데 장부를 쓰지 않는 `questions`를 뺀 일곱을 `setup`으로 다시 돌려 같은 장부를 만듭니다 |

`docs/guide-ai.md` §8 표의 결과 종류마다 부정 예시 하나씩입니다. 고정 자료는 `fixtures/`에 있고, 모두 `prototype/`의 원본에서 한 군데만 바꾼 것입니다.

| 사례 | 결과 종류 | 고정 자료와 바꾼 곳 |
| --- | --- | --- |
| `c01-blank-cell` | 빈칸 | `blank_cell.goethe`: 7행(AwaitingPayment × Submit)을 지움 |
| `c01-guard-overlap` | 조건 겹침 | `guard_overlap.goethe`: 2행의 조건을 1행과 같은 `all_lines_fit(order: order) equals yes`로 |
| `c01-guard-gap` | 조건 빔 | `guard_gap.goethe`: 2행의 조건을 늘 거짓인 식으로 |
| `c01-impossible-reachable` | 도달 가능한 `impossible` | `impossible_reachable.goethe`: 7행을 `impossible since A1`로 |
| `c01-invariant-broken` | 불변식 깨짐 | `invariant_broken.goethe`: 6행이 `StockReleased`를 내보내지 않음(I2) |
| `c01-vacuous-row` | 공허함 | `roomy.world`: 재고 A를 9개로. 2행에 도달하지 않음 |
| `c01-no-timer` | 타이머 없음 | `no_timer.goethe`: `observes`의 `timer T1`을 지움 |
| `c01-negative-subtraction` | 뺄셈 음수 | `negative_subtraction.goethe`: 1행을 `any`로, 2행을 지우고, `available`을 평가하는 I11을 더함(C-37 사부터 1행의 효과에 근거가 없다는 `no-basis`도 함께 나옴, 결정 169) |
| `c01-example-conflict` | 예시 충돌 | `tight.world`: 재고 B를 0개로. E1, E2가 어긋남(C-37 사부터 주문서 `k1`에 줄이 없어 S-1의 I8이 시작 상태에서 깨지는 것도 함께 나옴) |
| `c01-parse-error` | 식 해석 실패 | `parse_error.goethe`: I3의 비교에서 오른쪽 항을 지움 |
| `c01-test-mismatch` | `test`의 불일치 | `service_boundary_bug.py`: 재고와 수량이 같을 때 거절하는 구현 |
| `c01-audit-unmet` | `audit`의 미달 | 고정 자료 없음. `check`만 하고 `test`와 `monitor`를 하지 않음 |

고정 자료는 테스트 자료입니다. 예시의 어휘와 범위, 기능 파일의 `examples`와 `approved:` 줄은 사람의 영역이므로, 테스트에 필요한 변형은 이 폴더에 따로 만듭니다.

### 진단과 `--json`의 사례 (C-03)

`c03-`으로 시작하는 사례입니다.

- `c03-many-errors`: 해석 오류 넷을 한 번에 보고합니다. 고정 자료 `c03_many_errors.goethe`는 원본에서 네 군데를 바꿨습니다.
- `c03-lint`: 조용히 받던 입력의 경고(`주의:` 줄) 네 가지의 사람용 출력입니다. C-37 사의 새 꼴에서 예시 trace 의 받지 않는 사건(`example-trace`)과 같은 문장 번호(`duplicate-statement-id`)는 오류가 되어 이 자료에서 뺐고, `next` 칸의 모르는 상태(`next-unknown-state`, 결정 214)도 읽을 때의 오류가 되어 5행의 `next`를 `Paid`로 되돌렸습니다(그 오류는 `c37-switch-json-next-unknown`이 지킵니다). 겹친 행 번호(`duplicate-row-id`, 결정 225)도 오류가 되어 둘째 11행을 12행으로 바꿨습니다(그 오류는 `c37-answers-row-ids`가 지킵니다). 경고만 남아 종료 코드는 0입니다.
- `c03-json-*`: `--json` 사례입니다. 진단 레지스트리(`prototype/goethe_lang/registry.py`)의 코드마다 그 코드를 내는 사례가 하나 이상 있습니다. `c03-json-demo-*` 아홉 개는 `run_demo.sh`의 실행을, `c03-json-<c01 사례 이름>`은 같은 이름의 `c01-` 사례를 `--json`으로 돌린 것입니다. 나머지는 코드를 내려고 만든 입력이고, 고정 자료는 `fixtures/c03_*`에 있습니다. 무엇을 바꿨는지는 사례의 `cmd` 첫 줄에 적었습니다.
- `fixtures/c03-ledger-*/.goethe-evidence.json`은 깨진 장부와 구현이 기록되지 않은 장부입니다. 저장소의 `.gitignore`가 장부 파일을 무시하므로 `git add -f`로 넣었습니다.

`test_diagnostics.py`가 이 사례들로 다음을 확인합니다.

- 레지스트리의 코드마다 JSON 사례가 있습니다. 입력으로 닿지 않는 `bad-node`만 뺍니다.
- JSON 사례의 기대 출력이 다시 읽히고, 결과와 진단이 정해진 꼴입니다.
- 레지스트리를 거치지 않고 메시지를 내는 길이 없습니다. 진단을 만드는 호출은 모두 등록된 코드를 글자 그대로 쓰고, `print`는 찍는 함수에만 있습니다. 모든 적합성 사례를 사람용 출력과 `--json`으로 함께 돌려, 라벨이 붙은 줄(`오류`, `주의`, `충돌`, `발견`, `참고`, `약화` 따위)마다 그 줄을 만든 진단이 있고, 진단마다 그 문안이 사람용 출력에 있는지 봅니다.
- `docs/guide-ai.md` §8의 생성 구간이 레지스트리와 같습니다.

### 주문 접수가 아닌 도메인 (C-06)

`fixtures/`의 세 폴더는 도메인 하나씩입니다. 원형은 `goethe-playground/research/generalized-examples/`에 있고, playground의 틀(PG-04)도 이 폴더를 견본으로 읽습니다. 폴더마다 어휘, 범위(`small.world`), 기능 파일이 있어 그 폴더 안에서 바로 돌릴 수 있습니다. 사례는 `inputs`로 폴더의 파일을 모두 실어 `prototype/`의 같은 이름 파일 위에 덮어 놓습니다.

| 폴더 | 도메인 | 함께 둔 것 |
| --- | --- | --- |
| `approval` | 문서 승인. `entity Document`의 생애 주기 | 구현 `document_service.py`와 결함판, 로그 두 개(기한 안, 기한 넘김) |
| `booking` | 회의실 예약. `entity Room`의 정원, `entity Reservation`의 방·시간·인원 | 구현 `reservation_service.py`, 로그 하나, 행 하나를 지운 판(`rr_missing.goethe`), 7행을 바꾼 판(`reserve_room_v2.goethe`) |
| `ticket` | 엔티티 이름을 `Order`에서 `Ticket`으로 바꾼 주문 접수 | 없음. 구현은 `prototype/order_service.py`를 그대로 씁니다 |

| 사례 | 명령 |
| --- | --- |
| `c06-approval-check`, `c06-booking-check`, `c06-ticket-check` | `check`. `c06-ticket-check`의 기대 출력은 `c01-demo-1-check`와 같습니다 |
| `c06-approval-test`, `c06-booking-test` | `test`. 새 꼴의 구현 접점(`world["entities"]`, `observe()`의 `"<엔티티>.<필드>"`)을 씁니다 |
| `c06-approval-questions`, `c06-booking-questions` | `questions` |
| `c06-booking-diff` | `diff reserve_room.goethe reserve_room_v2.goethe` |
| `c06-approval-monitor`, `c06-booking-monitor` | `monitor`. 문서 승인은 기한을 넘긴 로그입니다 |
| `c06-approval-audit`, `c06-booking-audit` | `audit`. 앞의 `check`, `test`, `monitor`를 `setup`으로 돌린 뒤입니다 |

명령마다 지켜야 할 성질(상태 수, 남는 질문 수, 엔티티 이름을 바꿔도 출력이 같다는 것, 어휘에 없는 엔티티와 필드의 오류)은 `test_c06_domains.py`가 따로 확인합니다.

### playground 접점의 사례 (C-21)

goethe-playground가 같은 인터프리터에서 부르는 `goethe.run(argv, progress=None)`, `goethe.render(결과)`, `goethe.main(argv=None)`(그 모듈의 설계 문서 5.1절 G1, G4, G7)과, 기능 파일의 첫 줄 오류(G5)입니다.

| 사례 | 내용 |
| --- | --- |
| `c21-feature-header` | 첫 줄에 `uses`가 없는 기능 파일(`fixtures/c21_no_uses.goethe`). 예전에는 Traceback이었습니다 |
| `c21-json-feature-header` | 빈 기능 파일(`fixtures/c21_empty.goethe`)의 `--json` |
| `c21-json-bad-arguments` | 인자 오류(`check --json`). `--json`을 주면 결과를 표준 출력에 찍고, usage는 전처럼 표준 오류로 갑니다 |

`test_c21_contract.py`가 접점을 봅니다. 적합성 사례마다 `render(run(argv))`가 기대 출력과 같은지(`--json` 사례는 결과가 같은지), goethe-playground의 잘못된 입력 97종(`goethe-playground/research/bad-inputs-97/robust.py`의 사례를 그 자리에서 읽습니다)에서 `run()` 밖으로 새는 예외가 없고 글과 종료 코드가 CLI와 같은지(CLI가 Traceback으로 죽는 입력은 빈 글과 종료 코드 3), `questions`가 변이마다 진행을 알리는지, 조판기가 읽는 파서의 속성이 그대로인지 봅니다. 검사기가 메시지를 달지 못한 예외의 본보기는 괄호를 3000겹 겹친 식을 읽다가 파서가 `RecursionError`로 멈추는 것(C-48이 본 멈춤. 고치지 않음)이고, 사람용 출력은 Traceback, 결과는 `internal-error`와 종료 코드 3입니다. 멈춘 함수의 이름과 예외의 글(Python 3.9에서는 글 끝에 `while calling a Python object`가 붙기도 함)이 스택의 깊이에 따라 달라 적합성 사례로 두지 못하므로 이 시험이 그 둘만 빼고 JSON의 꼴을 봅니다(C-37 사가 사례 `c21-json-internal-error`와 그 옛 꼴 자료를 지움). 예전 본보기였던 폴더인 승인 기록(`audit`의 `IsADirectoryError`. C-47이 남긴 멈춤)은 C-48부터 `approval-syntax`이고(평가 반복 7바퀴의 오류 2), 그 전의 본보기인 옛 꼴의 정의의 IndexError는 옛 꼴과 함께 사라졌습니다. 97종의 시험은 3.13에서 4분 남짓, 3.9의 `--full` 안에서는 그보다 훨씬 오래 걸려(O09가 수백 초) 명령마다 1200초까지 기다립니다(결정 282).

### 평가 보고서 v0.1.0의 반영: 모델 단위 (C-20)

`c20-`으로 시작하는 사례입니다. 발견 5, 8, 13(카운터 포화)에서 고친 구멍마다 "반드시 실패해야 하는 입력"을 하나씩 둡니다. 고정 자료 `fixtures/c20_*.goethe`는 모두 `prototype/place_order.goethe`에서 한 군데만 바꿨고, 0.1.13까지의 검사기에서는 모두 통과하던 입력입니다.

| 사례 | 발견 | 고정 자료와 바꾼 곳 |
| --- | --- | --- |
| `c20-handled-no-target` | 5 | `c20_handled_no_target.goethe`: 8행을 `handled by`(기능 이름 없음)로 |
| `c20-given-self` | 5 | `c20_given_self.goethe`: I1의 `given`을 이 기능의 없는 문장 `PlaceOrder.I11`로(C-37 사에서 I6~I10이 생겨 I9에서 바꿈) |
| `c20-given-form` | 5 | `c20_given_form.goethe`: I1의 `given`을 `<기능>.<문장 번호>` 꼴이 아닌 `Inventory`로 |
| `c20-handled-self` | 5 | `c20_handled_self.goethe`: 8행을 이 기능 자신에게 넘기는 `handled by PlaceOrder`로 |
| `c20-handled-form` | 5 | `c20_handled_form.goethe`: 8행을 기능 이름의 꼴이 아닌 `handled by refund order`로 |
| `c20-given-circular` | 5 | `c20_given_circular.goethe`: I1의 `given`을 I1 자신인 `PlaceOrder.I1`로 |
| `c20-within-unknown-event` | 8 | `c20_within_event.goethe`: L1의 기점 사건을 오타 `PaymentRequsted`로 |
| `c20-within-unknown-state` | 8 | `c20_within_state.goethe`: L1의 `is one of`에 어휘에 없는 상태 `Refunded`를 더함. C-37 사의 새 꼴에서는 읽을 때의 `expr-kind`가 먼저 막아 종료 코드 2(`within-unknown-state`에는 닿지 않음) |
| `c20-within-vacuous` | 8 | `c20_within_vacuous.goethe`: L1의 기점을 이 범위에서 한 번도 내보내지 않는 `AssumptionAlert`로(C-37 사 전에는 `Alert`) |
| `c20-json-references` | 5, 8 | `c20_references.goethe`: `c20-handled-no-target`, `c20-given-self`, `c20-given-form`, `c20-within-unknown-event`의 닫힘 검사 오류 넷을 한 진술에 모음(C-37 사 전에는 `c20-within-unknown-state`까지 다섯. 새 꼴에서는 그 상태가 `expr-kind`로 나머지를 가려 뺌) |
| `c20-json-handled-self`, `c20-json-handled-form`, `c20-json-given-circular` | 5 | 위의 셋의 JSON 판 |
| `c20-json-within-vacuous` | 8 | `c20-within-vacuous`의 JSON 판 |
| `c20-json-saturated` | 13 | `fixtures/booking`의 `check`. 탐색 중에 `RequestDeclined`의 횟수가 3을 넘어 `주의`가 나지만 통과는 그대로입니다(사람용 출력은 `c06-booking-check`) |

`c20-handled-self`, `c20-handled-form`, `c20-given-circular`과 그 JSON 판은 발견 5의 남은 부분 가운데 기능을 찾는 범위와 무관하게 이 기능 안에서 판정할 수 있는 셋입니다. 0.1.14까지의 검사기에서는 통과하던 입력입니다. 다른 기능을 가리키는 참조(`handled by NoSuchFeature`, `given Nonexistent.I99`)의 대상은 보지 않습니다. 다른 파일의 기능을 찾는 범위는 소유자가 2026-11-24에 0.2.0 범위에서 빼 보류로 옮겼습니다.

`test_c20_model.py`가 같은 구멍을 시험으로 확인하고, 바르게 쓴 진술(이 기능의 있는 문장에 기댄 `given`, 순서를 바꾼 상태 목록)은 그대로 통과하는지, 식의 비교만 3을 넘는 입력에는 포화를 보고하지 않는지(C-03의 `count-over-cap`과 겹치지 않음)도 봅니다.

### 증거 단위의 사례 (C-20)

`c20-evidence-`로 시작하는 사례입니다. 평가 보고서 v0.1.0의 발견 2와 4에서 감사가 거짓 통과를 내던 입력을 "반드시 실패해야 하는 입력"으로 남기고, 그 곁에 통과해야 하는 경우(해시가 맞는 승인)와 오류여야 하는 경우(꼴이 틀린 승인 기록)를 둡니다.

| 사례 | 명령 |
| --- | --- |
| `c20-evidence-requires-empty` | `audit c20_no_requires.goethe`. `requires`를 모두 지운 진술(`fixtures/c20_no_requires.goethe`)로 `check`, `test`, `monitor`를 통과시킨 뒤에도 감사가 실패합니다 |
| `c20-evidence-json-requires-empty` | 위의 `--json` 판 |
| `c20-evidence-all-assumed` | `audit c20_all_assumed.goethe`. 모든 문장의 `requires`를 `assumed`로 바꾼 진술(`fixtures/c20_all_assumed.goethe`)이 증거 없이 감사를 통과하지 않습니다. `assumed`는 `opaque` 가정 A2에서만 "신뢰"입니다 |
| `c20-evidence-json-all-assumed` | 위의 `--json` 판 |
| `c20-evidence-hand-ledger` | `audit place_order.goethe`. 명령 없이 손으로 쓰고 `tested_impl` 한 줄만 구현 파일의 해시로 꾸민 장부(`fixtures/c20-ledger-hand/`)의 증거가 모두 무효입니다 |
| `c20-evidence-json-hand-ledger` | 위의 `--json` 판 |
| `c20-evidence-approval-stale` | `audit c20_changed.goethe`. 원래 진술의 승인 기록(`fixtures/c20_changed.approval`)을 둔 채 늦은 승인을 무시하도록 바꾼 진술(보고서의 c1)이 증거를 모두 갖춰도 실패합니다 |
| `c20-evidence-json-approval-stale` | 위의 `--json` 판 |
| `c20-evidence-approved` | `audit c20_approved.goethe`. 해시가 맞는 승인 기록이 있으면 주의 없이 통과합니다 |
| `c20-evidence-json-approval-syntax` | 꼴이 틀린 승인 기록은 종료 코드 2의 오류입니다 |
| `c20-evidence-monitor-violated` | `audit place_order.goethe`. `log_late.jsonl`로 `monitor`가 위반을 본 뒤에 `log_ok.jsonl`이 같은 문장에 `monitored`를 주어도, 감사가 기록된 로그를 다시 대조해 위반을 짚고 실패합니다(발견 4, 0.2.0 전 수리). 시연의 차례(좋은 로그가 먼저)는 `c01-demo-9-audit`가 지킵니다 |
| `c20-evidence-json-monitor-violated` | 위의 `--json` 판(`monitored-violated`) |
| `c20-evidence-tested-no-walks` | `audit place_order.goethe`. 사건 40개 뒤 환불을 잃는 구현(`fixtures/c20_impl_late_loss.py`)을 `--walks 0 --length 0`으로 대조한 `tested`가 무효이고 감사가 실패합니다(발견 4, 0.2.0 전 수리) |
| `c20-evidence-json-tested-no-walks` | 위의 `--json` 판 |

`assumed`가 "신뢰"로 나오는 것은 `c01-demo-9-audit`가 지킵니다. 문장 하나만 `requires`가 없는 경우, `assumed`가 다른 증거와 함께 요구된 경우, 고정된 꼴의 가정에 `assumed`를 적은 경우, 승인 기록과 장부 재확인의 여러 경우, 위반을 본 로그의 차례와 문장을 짚지 않는 위반, `--walks`와 `--length`의 0은 `test_c20_evidence.py`가 따로 확인합니다. 보고서의 증거 실험을 다시 만든 `c20_evidence_experiments.py`는 시험이 아니라 기록이며, 아직 열린 구멍도 함께 찍습니다(`python3 -m tests.c20_evidence_experiments`).

### 비교 단위의 사례 (C-20)

`c20-compare-`로 시작하는 사례입니다. 평가 보고서 v0.1.0의 발견 1, 6, 7, 12, 13("약화"의 종료 코드)에서 고친 구멍마다 "반드시 실패해야 하는 입력"을 둡니다. 진술의 고정 자료 `fixtures/c20_compare_*.goethe`는 `prototype/place_order.goethe`에서 한 군데만 바꿨고, 구현의 고정 자료 `fixtures/c20_impl_*.py`는 `prototype/`의 두 구현을 조금 바꿨습니다. 모두 C-20 비교 단위 전의 검사기에서 통과했거나 검사기를 함께 멈추게 했습니다.

| 사례 | 발견 | 명령과 고정 자료 |
| --- | --- | --- |
| `c20-compare-test-patch` | 7 | `c20_impl_patch.py`: 검사기의 비교 함수를 바꿔치기하는 버그 구현. 구현이 별도 프로세스에서 돌아 늦은 승인의 반례로 실패합니다 |
| `c20-compare-test-forge` | 7 | `c20_impl_forge.py`: 불러올 때 통과한 것처럼 찍고 프로세스를 끝내는 구현. 불러오지 못한 구현(종료 코드 2)입니다 |
| `c20-compare-json-test-forge` | 7 | 위의 `--json` 판(`impl-load`) |
| `c20-compare-test-late-loss` | 7 | `c20_impl_late_loss.py`: 사건 40개 뒤에 환불을 잃는 구현. 기본 길이 60걸음의 무작위 실행에서 실패합니다(`--walks 100`) |
| `c20-compare-test-raises` | 7 | `c20_impl_raises.py`: 결제 거절에서 예외를 내는 구현. 그 사건까지의 가장 짧은 반례로 실패합니다 |
| `c20-compare-test-dies` | 7 | `c20_impl_dies.py`: 늦은 승인에서 프로세스를 끝내는 구현. 가장 짧은 반례로 실패합니다 |
| `c20-compare-json-test-dies` | 7 | 위의 `--json` 판 |
| `c20-compare-json-test-unstable` | 7 | `c20_impl_unstable.py`: 전역 카운터로 사건 3만 개째에 프로세스를 끝내는 구현. 하나씩 다시 넣으면 끝나지 않아 시나리오를 댈 수 없지만 통과하지 않습니다(`impl-unstable`) |
| `c20-compare-test-no-drop` | 12 | `c20_compare_no_drop.goethe`: A1의 `if broken`에서 `drop`을 뺌. 사건을 버리는 구현(`order_service.py`)이 실패합니다 |
| `c20-compare-diff-no-drop` | 12 | 같은 진술과의 `diff`. `drop`을 지운 변경이 동작의 차이로 보입니다 |
| `c20-compare-json-broken-action` | 12 | `c20_compare_broken_typo.goethe`: `if broken: dorp, emit Alert`. 오류(`broken-action`)입니다 |
| `c20-compare-diff-weakened` | 13 | `c20_compare_weakened.goethe`: I3만 지움. `diff`가 "약화"로 종료 코드 1입니다 |
| `c20-compare-json-diff-weakened` | 13 | 위의 `--json` 판 |
| `c20-compare-questions-g6` | 1, 6 | `c20_compare_g6.goethe`: 결제 완료 주문을 늦은 타이머가 취소하고 환불하는 틀린 13행(보고서의 G6). 그 행이 질문에 오릅니다(C-37 사부터 13행의 조건은 결정 169의 `all_lines_reserved(order: order) equals yes`) |

새 변이 연산자(다음 상태, 조건, 칸 종류), 기각한 변이의 표시와 비활성 문장(`statement-inactive`)은 `c01-demo-5-questions`와 `c03-json-demo-5-questions`가 지킵니다. `test_c20_compare.py`가 같은 구멍을 시험으로 확인하고, 끝나지 않는 구현의 시간 제한(제한을 2초로 줄여 봄)과 구현이 찍는 글의 자리도 봅니다. 보고서의 비교 실험을 다시 만든 `c20_compare_experiments.py`는 시험이 아니라 기록이며, 아직 열린 구멍도 함께 찍습니다(`python3 -m tests.c20_compare_experiments`).

### 마무리의 실험 기록 (C-20)

C-20 마무리는 이전 평가의 실험을 세 기록으로 다시 돌립니다. 위의 두 기록(`c20_evidence_experiments.py`, `c20_compare_experiments.py`)에 더해, 모델 단위의 실험(발견 5, 8, 13의 카운터 포화)과 C-03이 0.1.11에 다시 만든 입력 견고성의 다섯 항목(발견 13), 그리고 보고서의 다른 실험 가운데 단위들의 기록에 없던 것(발견 4의 빈 로그·바뀐 구현·큰 범위·시연의 둘째 로그, 발견 5의 넘긴 칸, 발견 13의 "동치")을 `c20_finish_experiments.py`가 돌립니다(`python3 -m tests.c20_finish_experiments`). 시험이 아니라 기록이며, 아직 열린 구멍도 함께 찍고, 닫힌 구멍에는 그것을 지키는 적합성 사례의 이름을 붙여 찍습니다.

### 발견 13의 오류 줄과 `diff`의 사례 (C-20)

`c20-f13-`로 시작하는 사례입니다. 평가 보고서 v0.1.0의 발견 13 가운데 0.2.0 전에 닫기로 한 두 부분, 곧 사람용 출력의 오류 줄에 파일과 줄 번호가 없던 것과 `diff`의 불건전한 "동치"에서 닫은 구멍마다 둡니다. 고정 자료는 `fixtures/c20_f13/`에 있고 `prototype/`의 원본에서 한두 군데만 바꿨습니다. `diff`의 새 진술에 다른 어휘나 범위가 필요한 사례는 `inputs`의 `<경로> <놓을 곳>`으로 `new/` 폴더에 놓습니다.

| 사례 | 명령과 고정 자료 |
| --- | --- |
| `c20-f13-line-forms` | `c03_form_errors.goethe`(C-03의 고정 자료): 기능 파일의 해석 오류마다 `오류: <파일>:<줄>: …`. 식 안의 한글 이름에도 줄이 붙습니다. `--json` 판은 `c03-json-form-errors` |
| `c20-f13-line-vocab` | `c03_a_vocab_errors.goethe`: 어휘 파일의 오류에 어휘 파일과 줄. `--json` 판은 `c03-json-vocabulary-errors`. C-37 사부터 같은 폴더에 어휘가 둘이면 오류라(결정 162) `inputs`가 이 자료를 `commerce.goethe` 자리에 둠 |
| `c20-f13-line-world` | `c03_world_syntax.world`: 범위 파일의 오류에 범위 파일과 줄. `--json` 판은 `c03-json-world-syntax` |
| `c20-f13-line-eval` | `c03_unknown_name.goethe`: 식을 평가하다 난 오류에 그 식의 자리. 예전에는 `--json`의 `location`도 비었습니다. `--json` 판은 `c03-json-unknown-name` |
| `c20-f13-line-define` | `commerce_bad_define.goethe`: 어휘의 정의 본문의 평가 오류는 어휘 파일의 그 정의에 자리를 둡니다 |
| `c20-f13-json-line-define` | 위의 `--json` 판 |
| `c20-f13-line-effect` | `commerce_bad_effect.goethe`: 어휘의 사건 효과를 평가하다 난 오류는 어휘 파일의 그 `effect:` 줄에 자리를 둡니다 |
| `c20-f13-json-line-effect` | 위의 `--json` 판 |
| `c20-f13-line-monitor` | `within_bad_field.goethe`: `monitor`가 기한의 식을 평가하다 난 오류에 `check`와 같은 기한 문장의 자리 |
| `c20-f13-json-line-monitor` | 위의 `--json` 판 |
| `c20-f13-diff-vocab` | `commerce_loose.goethe`(S/sound/s7): 새 쪽 어휘에서 `all_lines_fit`을 늘 참으로. 어휘의 "변경", 새 쪽 `check`가 실패해 종료 코드 1 |
| `c20-f13-json-diff-vocab` | 위의 `--json` 판 |
| `c20-f13-diff-world` | `one_order.world`(S/defects/runs/B1): 새 쪽 범위를 주문 하나로. 범위의 "변경", 새 쪽 `check`가 실패해 종료 코드 1 |
| `c20-f13-json-diff-world` | 위의 `--json` 판 |
| `c20-f13-diff-resting` | `resting_no_paid.goethe`: `resting`에서 `Paid`를 뺌. `resting`의 "변경", 새 쪽 `check`가 실패해 종료 코드 1 |
| `c20-f13-json-diff-resting` | 위의 `--json` 판 |
| `c20-f13-diff-resting-pass` | `resting_awaiting.goethe`: `check`를 통과하는 `resting`의 변경도 "변경"(동치 아님), 종료 코드 0 |
| `c20-f13-diff-world-hide` | `hide_by_scope.goethe`(`negative_subtraction.goethe`에서 `OrderRejected`를 `emitted`에서 뺌. 1단계의 사부터 1행의 조건은 `all_lines_within_limit`이고 뺄셈의 근거로 불변식 `I11`을 둠)와 `roomy.world`: 넓힌 새 쪽 범위에서는 `check`를 통과하지만, 범위가 바뀌면 새 진술을 이전 범위에서도 탐색하므로 종료 코드 1 |
| `c20-f13-diff-world-pass` | `roomy_b.world`: `check`를 통과하는 범위의 변경도 "변경", 종료 코드 0 |
| `c20-f13-diff-vocab-pass` | `commerce_step.goethe`: `check`를 통과하는 어휘의 변경도 "변경", 종료 코드 0 |
| `c20-f13-diff-vocab-comment` | `commerce_comment.goethe`: 주석과 빈 줄만 더한 어휘는 내용이 같아 "동치", 종료 코드 0 |
| `c20-f13-diff-uncompared` | `commerce_renamed.goethe`, `renamed.world`, `renamed_place_order.goethe`: 새 어휘가 `on_hand`를 `in_stock`으로 바꿔 이전 범위를 읽지 못합니다. 동작을 견주지 못했다는 참고(`behaviour-uncompared`)와 어휘·범위·I1의 "변경", 이전 예시는 새 범위에서 돌림. 범위도 바뀌어 새 진술을 이전 범위에서 탐색하지 못하므로 오류(`old-world-unexplored`), 종료 코드 1(아래 `fix-diff-`의 구멍 3 전에는 0) |
| `c20-f13-json-diff-uncompared` | 위의 `--json` 판(`behaviour`가 `null`) |
| `c20-f13-diff-vocab-indent` | `commerce_indent.goethe`: `effect:` 줄의 들여쓰기만 뺌. 들여쓰기는 블록을 가르므로 어휘의 "변경"이고, 새 쪽 `check`가 실패해 종료 코드 1. 마무리 전의 독립 검토가 찾은 "동치"입니다 |
| `c20-f13-json-diff-vocab-indent` | 위의 `--json` 판 |
| `c20-f13-diff-subject` | `commerce_stock_subject.goethe`, `stock_subject.goethe`: 새 어휘가 생애 주기의 대상을 `Stock`으로 바꿈. 이전 예시의 주문이 새 범위에 없어 동작을 견주지 못하고(참고), 새 쪽 예시가 범위에 없는 주문을 가리켜 종료 코드 2. 1단계의 사부터는 그 전에 새 어휘의 효과가 새 대상 `Stock` 자신의 필드를 바꾸는 오류(결정 112)와, 그 오류가 가리지 않는 행의 오류(대상 `Stock`의 행에서 묶이지 않는 `order`)로 종료 코드 2. 소유자의 답 뒤로는 받는 사건의 엔티티 인자가 대상이 아닌 `event-value` 다섯(결정 222)과 `if broken`의 `row-emit` 둘(결정 226)도 더해진다 |
| `c20-f13-json-diff-subject` | 위의 `--json` 판 |
| `c20-f13-diff-warnings` | `dash_comment.goethe`: 두 기능 파일의 같은 문안의 주의는 자리가 달라 둘 다 보입니다 |
| `c20-f13-diff-both-fail` | `diff place_order_missing_row.goethe place_order_missing_row.goethe`: 차이는 없지만 `check`를 통과하지 못해 "check 를 통과하지 못한 진술이 있어 동치를 판정하지 않습니다", 종료 코드 1 |
| `c20-f13-json-diff-both-fail` | 위의 `--json` 판 |
| `c20-f13-json-diff-world-hide` | `c20-f13-diff-world-hide`의 `--json` 판 |
| `c20-f13-json-diff-old-fails` | `c20-f13-diff-old-fails`의 `--json` 판 |
| `c20-f13-diff-old-fails` | `diff place_order_missing_row.goethe place_order.goethe`: 이전 진술이 `check`를 통과하지 못해도 그 오류를 보이고 종료 코드 1 |

`c20_finish_experiments.py`의 `13-line`, `13-hangul`, `13-equiv-*` 줄이 이 사례들의 이름을 붙여 찍습니다.

### 어휘의 숨은 기본값과 읽히지 않던 글 (P-06 전의 수리)

`fix-vocab-`로 시작하는 사례입니다. 평가 보고서 `docs/reviews/2026-11-24-proposal-vocabulary-grammar.md`의 발견 2, 3, 12와 "소유자가 내릴 결정" 2의 앞부분(결정 38)을 반영한 수리이고, 보고서의 실험 x1, x2, e5, e6을 그대로 고정합니다. 작업 번호가 없는 수리여서 브랜치 이름에서 땄습니다. 고정 자료는 `fixtures/fix_vocab/`에 있습니다. `commerce_*.goethe`는 `prototype/commerce.goethe`에서 한 줄만 바꾸거나 더했고, `library/`와 `library_items/`는 재고가 없는 어휘 하나와 기능 하나, 범위 하나입니다. 같은 실험을 `test_fix_vocab.py`가 시험으로 확인합니다.

| 사례 | 실험과 고정 자료 | 예전 |
| --- | --- | --- |
| `fix-vocab-e5-result-type` | e5. `commerce_result_count.goethe`: `all_lines_fit`의 결과 타입을 `: Count`로. 결과 타입과 본문의 종류가 맞지 않는다는 오류(`define-result`), 종료 코드 2 | 통과 |
| `fix-vocab-json-e5-result-type` | 위의 `--json` 판 | |
| `fix-vocab-e6-owner` | e6. `commerce_owner_robot.goethe`: 어휘 머리를 `owner: robot`으로. `vocabulary-owner`, 종료 코드 2 | 통과 |
| `fix-vocab-json-e6-owner` | 위의 `--json` 판 | |
| `fix-vocab-x1-second-effect` | x1. `commerce_two_effects.goethe`: `StockReserved`에 `effect:` 줄을 하나 더함. 둘째 줄에 `effect-twice`, 종료 코드 2 | 첫째 줄을 덮고 기능의 `[L1]`, `[I2]` 따위로 실패 |
| `fix-vocab-json-x1-second-effect` | 위의 `--json` 판 | |
| `fix-vocab-x2-prelude-stock` | x2. `library/`: 재고가 없는 어휘 `Library`의 기능에 `for every stock in stocks: …`. "알 수 없는 이름: stocks", 종료 코드 2 | `PRELUDE`의 `Stock`으로 공허하게 통과 |
| `fix-vocab-x2-prelude-lines` | x2의 둘째 기제. `library_items/`: 목록 필드가 없는 `Loan`에 `A x 1` 항목. 목록 필드가 없다는 `world-field`, 종료 코드 2 | 끼어든 `lines`로 읽고 "범위에 없는 재고 A" |
| `fix-vocab-json-effect-item` | `commerce_effect_item.goethe`: 목록의 항목을 바꾸는 효과(`effect-target`의 "목록의 항목" 이유). `c06-json-effect-target`의 어휘는 목록 필드를 선언하지 않아, 끼어든 `lines`가 없어진 뒤로는 같은 줄이 "선언된 수 필드가 아님"으로 나오므로 그 이유를 여기서 지킵니다 | |

### 한 사건을 제약하는 가정과 타이머 여럿 (PR #45의 "검사기에서 찾은 것" 4번)

`fix-assume-`로 시작하는 사례입니다. 한 사건을 가정이나 타이머 여럿이 제약하면 예전에는 마지막 하나만 적용하고 앞의 것을 말없이 뺐습니다(`model.py`의 `constraint_for`). 이제는 모두 함께 적용하고, `drop`이 있는 문장과 없는 문장이 섞인 조합은 오류(`broken-conflict`)입니다. 작업 번호가 없는 수리여서 사례 이름은 수리의 이름에서 땄습니다. 고정 자료는 `fixtures/fix_assume/`에 있고, 진술은 모두 `prototype/place_order.goethe`의 A2 뒤에 가정 A3 하나를 더한 것입니다. 같은 입력을 `test_fix_assume.py`가 시험으로 확인합니다.

| 사례 | 고정 자료 | 예전 |
| --- | --- | --- |
| `fix-assume-two-assumptions` | `two_assumptions.goethe`: `A3 PaymentApproved: only after PaymentRequested, at most 2 in total`(drop). A1이 더 좁으므로 원본과 같은 상태 공간에서 통과, 종료 코드 0 | A1이 빠져 "lifecycle #10 은 impossible 이라고 했지만 도달할 수 있습니다" |
| `fix-assume-timer-and-assumption` | `timer_and_assumption.goethe`: 타이머 T1의 사건 `PaymentTimeout`을 `only after OrderConfirmed`로 제약하는 A3. `AwaitingPayment`에서 타이머가 울릴 수 없다는 오류와 E2의 충돌, 종료 코드 1 | T1만 남아 A3이 빠지고 통과 |
| `fix-assume-drop-conflict` | `drop_conflict.goethe`: A1(drop)과 같은 사건에 drop 없는 A3. A3의 `if broken` 줄에 `broken-conflict`, 종료 코드 2 | 충돌을 알리지 않고 A3만 적용해 "lifecycle #10 은 impossible 이라고 했지만 도달할 수 있습니다", 종료 코드 1 |
| `fix-assume-json-drop-conflict` | 위의 `--json` 판 | |
| `fix-assume-monitor-two-broken` | `two_assumptions.goethe`와 `log_two_broken.jsonl`: o1의 둘째 승인은 A1을, 결제를 요청하지 않은 o2의 승인은 A1과 A3을 함께 깸. 발견 셋, 종료 코드 1 | A3만 보아 A1의 위반 둘을 놓치고 t=6의 `Alert(o1)`을 "진술에 없는 출력"으로 봄 |

### 의미 diff의 "동치"가 보지 못하던 구멍 셋 (fix-diff)

`fix-diff-`로 시작하는 사례입니다. PR #45가 "검사기에서 찾은 것" 1~3으로 적고 소유자가 2026-11-25에 고치기로 선별한 `diff`의 구멍 셋을 고친 수리이고, 작업 번호가 없어 내용에서 이름을 땄습니다. 고정 자료는 `fixtures/fix_diff/`에 있고 모두 `prototype/`의 원본에서 만들었습니다. 같은 실험을 `test_fix_diff.py`가 시험으로 확인합니다. 처음 수리 뒤의 독립 검토가 찾은 것(예시 번호의 겹침과 짝짓기, 절을 옮긴 문장, 전이 행으로 옮긴 `impossible`, `unapproved`로 되돌린 줄, 어휘가 바뀐 뒤의 같은 예시, 번호가 아닌 내용으로 건너뛰기)은 그 파일의 `ReviewTest`가 지킵니다.

| 사례 | 실험과 고정 자료 | 예전 |
| --- | --- | --- |
| `fix-diff-1-conflict` | 구멍 1. `unreceived_example.goethe`(사건 `Recall`을 받아 무시하고, 예시 E3이 `Recall(o1)` 뒤에 Draft로 남는다고 답함)와 `refund_received.goethe`(그 사건으로 Draft에서 취소). 어휘는 `Recall`을 선언한 사본 `commerce_recall.goethe`. 새 진술의 자체 검사는 이전과 같은 E3을 건너뛰고 충돌 절에서 봄. 동작의 차이와 충돌, 종료 코드 1. 옛 꼴의 이전 진술은 받지 않는 사건 `Refund`를 예시에 써서 동작의 차이 없이 `observes`의 "변경"과 충돌이었으나, 새 꼴에서는 그런 예시가 `example-trace`의 오류다(결정 211) | "판정: 동치", 종료 코드 1 |
| `fix-diff-2-handled` | 구멍 2. `handled_target.goethe`: `handled by`의 대상만 바꿈. `ending-changed`의 "변경", 종료 코드 0 | 동치 |
| `fix-diff-json-2-handled` | 위의 `--json` 판 | |
| `fix-diff-2-basis` | `impossible_basis.goethe`: 4행의 `impossible since`의 근거만 바꿈. "변경", 종료 코드 0 | 동치 |
| `fix-diff-2-observes` | `observes_state.goethe`: `observes`의 `state`에 `Stock.on_hand`를 더함. "변경", 종료 코드 0 | 동치 |
| `fix-diff-2-example-removed` | `example_removed.goethe`: 예시 E1을 지움. "약화", 종료 코드 1 | 동치, 종료 코드 0 |
| `fix-diff-2-example-added` | `example_added.goethe`: 예시 E3을 더함. "추가", 종료 코드 0 | 동치 |
| `fix-diff-2-approved` | `approval.goethe`: `approved:` 줄을 다른 승인으로 바꿈. "변경", 종료 코드 0(`unapproved`로 되돌린 것은 "참고"이고 판정에 세지 않음) | 동치 |
| `fix-diff-2-example-id` | 처음 수리를 검토하며 찾은 회귀. `example_named_i5.goethe`(예시 E2를 I5로 부름)와 `example_named_i5_weakened.goethe`(불변식 I5를 약화). 옛 꼴에서는 예시가 I5를 덮지 않아 "약화", 종료 코드 1. 새 꼴에서는 기능 안의 같은 문장 번호가 오류(`duplicate-statement-id`)라 이전 진술을 읽는 데서 멈춤, 종료 코드 2 | 처음 수리에서는 동치, 종료 코드 0 |
| `fix-diff-2-moved-out` | 둘째 검토가 찾은 것. `i3_no_requires.goethe`(I3의 `requires`를 뺌)와 `i3_delegated.goethe`(같은 글의 I3을 `delegated`로 옮김). `statement-moved-out`의 "약화", 종료 코드 1 | 동치, 종료 코드 0 |
| `fix-diff-2-impossible-removed` | `impossible_into_ignored.goethe`: 10행의 `impossible`이던 Paid의 PaymentApproved를 도달 가능한 9행의 `ignored`로 옮김. `check`는 통과하고 동작도 같지만 `impossible-removed`의 "약화", 종료 코드 1 | 동치 |
| `fix-diff-json-2-impossible-removed` | 위의 `--json` 판 | |
| `fix-diff-json-2-impossible-added` | 위의 거꾸로: 칸이 새로 `impossible`이 됨. `impossible-added`의 "강화", 종료 코드 0 | |
| `fix-diff-json-2-moved-out` | `fix-diff-2-moved-out`의 `--json` 판 | |
| `fix-diff-json-2-moved-in` | 위의 거꾸로: `delegated`의 I3을 `always`로. `statement-moved-in`의 "강화" | |
| `fix-diff-json-2-moved` | `d1_outside.goethe`: D1을 `delegated`에서 `outside`로. `statement-moved`의 "변경", 종료 코드 0 | 동치 |
| `fix-diff-3-hidden` | 구멍 3. `commerce_onhand.goethe`(`on_hand`를 `onhand`로), `onhand_one_order.world`(주문 o1 하나), `onhand_always_reserve.goethe`(재고를 보지 않고 예약. 새 꼴에서 조건 없는 행의 효과는 근거가 없어(결정 169) 줄마다의 한도 `all_lines_within_limit`만 조건으로 둠). 새 진술은 자기 범위에서 통과하지만 주문 셋의 범위(`onhand_three_orders.world`)에서는 I1을 깸. 이전 범위에서 탐색하지 못했다는 오류(`old-world-unexplored`), 종료 코드 1 | "동작 또는 보증이 달라졌습니다", 종료 코드 0 |
| `fix-diff-json-3-hidden` | 위의 `--json` 판 | |

### 핵심 꼴 (C-37 가)

적합성 사례는 더하지 않았습니다. goethe 2 1단계의 첫 단위(제안 문서 `docs/proposals/goethe-2-core-grammar.md` 17.2의 가, 결정 115)는 생애 주기 표의 행과 어휘의 효과를 전이(조건, 갱신 묶음, 내보냄 목록, 다음 상태)와 처리하지 않는 끝으로 펼치는 `prototype/goethe_lang/core.py`를 들이고, 실행(`model.py`의 걸음), 닫힘 검사(`closure.py`), 탐색이 읽지 않은 행(`explore.py`의 `vacuous`)을 그 펼친 꼴 위로 옮겼습니다. 옛 문법을 그대로 읽으므로(결정 140) 모든 사례의 기대 출력이 그대로이고, 그것이 이 단위의 완료 조건입니다. 펼친 꼴을 보는 명령은 2단계에 넣으므로(결정 106의 4) 출력으로 고정할 것이 없습니다.

`test_c37_core.py`가 단위 시험입니다. 주문 접수의 열두 행을 펼친 꼴(조건의 세 부분, 이름이 풀린 내보냄의 인자, 어휘의 효과가 든 갱신 묶음, `ignored`는 빈 전이, `impossible since`와 `handled by`는 의무), 모든 적합성 사례가 읽는 기능 파일에서 펼친 꼴의 칸이 표면의 칸과 같은지, 판정이 표면의 행이 아니라 펼친 꼴을 읽는지(모델을 만든 뒤 표면의 행을 지워도 탐색이 같고, 펼친 꼴의 갱신이나 조건을 고치면 걸음과 닫힘 검사가 그것을 따름), 갱신 묶음의 값이 사건 전의 값을 읽는지를 봅니다.

### 식, 단위, 한계 (C-37 나)

goethe 2 1단계의 둘째 단위(제안 문서 17.2의 나: 할 일 3의 타입 한계와 할 일 7)입니다. 새 식은 머리줄에 `grammar: 2`를 단 새 꼴의 파일에서만 받고, 표지가 없는 파일은 옛 문법 그대로 읽으므로(결정 140) 기존 사례 222개의 기대 출력은 그대로입니다. 기능과 그 어휘는 같은 꼴이어야 합니다. 고정 자료는 `tests/fixtures/c37/`이고, 기본은 어휘 `wallet.goethe`(`Wallet`: 단위와 한계가 있는 수 타입 셋, 결과 타입이 있는 정의 셋), 기능 `vend.goethe`(`Vend`: 자판기의 넣기와 돌려받기), 범위 `small.world`입니다. 사례마다 그 가운데 하나를 바꾼 파일을 `w/` 아래에 같은 이름으로 놓고 돌립니다(`inputs`의 놓을 곳). 아래 표의 "고치기 전"은 이 단위를 고치기 전의 검사기가 낸 것입니다(어휘의 `larger of`, `divided by`, `as`를 옛 파서가 읽지 못함). `c37-old-form-times`만 고치기 전과 같습니다(옛 꼴이 새 낱말을 받지 않는 것을 지킴).

| 사례 | 고정 자료와 바꾼 곳 | 고치기 전 |
| --- | --- | --- |
| `c37-check-wallet` | 기본 셋. `larger of`, `divided by … rounded down to 100`, `as pieces`, `remainder of`, `is not`, `whenever`, 이름 붙은 인자, `times`를 쓰고 통과. 정의 셋은 결과가 타입의 한계 안이라 근거 없이 "타입으로 확인"(결정 133) | 어휘의 `larger of`에서 식 해석 오류 |
| `c37-expr-errors`, `c37-json-expr-errors` | `vend_expr.goethe`: 괄호가 없는 산술과 비교, 비교와 `and`, `+`와 `times`, `not`과 비교(결정 117, 137), `times 1.5`와 `rounded half up to 0.1`(결정 145), 위치 인자(결정 116). 오류 일곱 | 어휘의 식 해석 오류 |
| `c37-json-type-limit` | `bad_types.goethe`: `step 0`(결정 143), `between 0.5 and …`, `step 2.5`(결정 145), 위 한계 없음, 아래 한계가 위 한계보다 큼, 모르는 한계. 오류 여섯(`type-limit`) | 어휘의 식 해석 오류 |
| `c37-json-unit-mismatch` | `wallet_units.goethe`와 `vend_units.goethe`: KRW + g, KRW times g(`as` 없음), KRW at most g, g을 KRW 의 결과에 담음(결정 110, 131, 146) | 어휘의 식 해석 오류 |
| `c37-json-zero-divisor` | `wallet_zero.goethe`: `divided by 0`(결정 111) | 어휘의 식 해석 오류 |
| `c37-json-basis` | `wallet_basis.goethe`와 `vend_basis.goethe`: 결과가 한계를 넘을 수 있는 `+`, 0일 수 있는 수로 나눔, 정의의 `since guard`, 없는 근거 번호(정의와 문장). 탐색은 근거가 없는 정의의 값이 한계를 넘는 것을 함께 보임 | 어휘의 식 해석 오류 |
| `c37-since-explored`, `c37-since-explored-fail` | `wallet_cited.goethe`의 `since Vend.I7`과 `vend_cited.goethe`. 값 0인 범위 `free.world`에서는 통과하고, 기본 범위에서는 I7이 깨지며 정의의 값이 한계를 넘음(결정 111: 근거는 탐색이 확인) | 어휘의 식 해석 오류 |
| `c37-limit-exceeded` | `vend_over.goethe`: 넣기의 조건을 3500까지로 늘림. 효과가 `Won`의 위 한계 3000을 넘음(결정 109, 135. 1단계의 사부터 행의 `does`가 넘음) | 어휘의 식 해석 오류 |
| `c37-json-call-args` | `vend_calls.goethe`: 매개변수가 아닌 이름, 같은 인자 둘, 빠진 인자(결정 116) | 어휘의 식 해석 오류 |
| `c37-json-grammar-mismatch`, `c37-grammar-value` | `vend_nomark.goethe`(기능에 표지 없음), `vend_v3.goethe`(`grammar: 3`). 읽기 전에 멈춤(`grammar-form`. 1단계의 사부터 표지 없음은 꼴이 다른 것이 아니라 옛 꼴 자체의 오류) | 어휘의 식 해석 오류 |
| `c37-world-limit` | `over.world`: 값이 `Won`의 위 한계를 넘음 | 어휘의 식 해석 오류 |
| `c37-within-canonical` | `vend_within.goethe`: 새 꼴에서도 `within 60 seconds`는 표준형이 아님(결정 119) | 어휘의 식 해석 오류 |
| `c37-questions-as` | `vend_as.goethe`: 조건이 `coins`(본문에 `as pieces`)를 씀. `as` 안의 수를 바꾼 변이가 질문이 됨(결정 132) | 어휘의 식 해석 오류 |
| `c37-json-expr-kind` | `vend_kind.goethe`: 조건 자리에 열거 필드(`machine.state`), 산술의 항에 열거 필드. 꼴로 가를 수 없어 단위의 검사가 `expr-kind`로 봄(PR 전 독립 검토 뒤에 더함) | 어휘의 식 해석 오류 |
| `c37-rounding-half-up` | `vend_round.goethe`: 쉬는 상태(credit 0)에서 값이 정해지는 반올림 다섯. `half up`은 가운데 값을 0에서 먼 쪽(−0.5 → −1, 2.5 → 3), `half even`은 짝수 쪽(−0.5 → 0, 2.5 → 2), `toward zero`는 0 쪽(−2.5 → −2)이고 통과(결정 148의 1. 소유자가 PR 뒤에 답한 남은 질문 2) | 어휘의 식 해석 오류. 그 답을 넣기 전의 이 PR(`a838436`)에서는 I1이 깨짐(`half up`이 −0.5를 0으로 올림) |
| `c37-old-form-times` | `old_times.goethe`: 주문 접수의 I1에 `times`를 씀. 표지가 없으므로 옛 파서가 읽어 해석 오류(1단계의 사부터 옛 꼴은 머리줄의 `grammar-form`) | 같음 |

`test_c37_expr.py`가 단위 시험입니다. 표지와 꼴, 수 타입의 한계와 단위, 새 꼴의 식 트리와 괄호 규칙, 반올림 방향 다섯과 나머지의 값, 중간값에 한계가 없음, 단위의 규칙, 근거의 갈래(타입으로 확인, `since`, 없음), 탐색이 근거와 한계를 확인하는지, `as`의 변이를 봅니다. `Review`는 PR 전의 독립 검토가 찾은 것(주석 안의 표지, 반올림 단위 0, 호출 인자의 `since`, 조건과 수의 자리와 값의 갈래(`yes or no`의 필드와 정의, `(changes)`와 이름 붙은 타입, 열거·이름 필드, 열거 결과의 정의, 경로 모음, 범위의 개체에 묶인 변수와 열거 값의 이름, `equals`와 `is one of`의 양쪽, 엔티티 매개변수의 인자, 개체를 내는 호출, 열거·개체 결과의 정의의 본문, `one of`의 빈칸, 근거를 붙인 인자, 조회, 조건식의 갈래, 이름·목록의 결과, 조회의 열쇠와 `count of`의 인자, 예시 밖의 인스턴스 이름과 그 고침의 회귀), 옛 꼴의 매개변수 여럿인 정의, 매개변수가 둘인 정의의 탐색, 예시의 나눗셈, 선언 없는 `Count`·`integer`, `always` 행의 `since guard`, 한 번만 내는 단위 오류, 갱신 묶음의 새 값으로 보는 한계, 리터럴 없는 `as`의 변이, `one of`의 값)이고 고치기 전에는 모두 실패했습니다. `Coverage`는 그 검토가 시험이 지키지 않는다고 짚은 곳(구간의 셈, 나머지·`between`·`where`·`count`의 단위, `within`과 예시의 자리 제한, 문장의 `as` 변이, 적지 않은 동적 필드의 0, 새 진단 조각의 글)입니다.

### 어휘와 범위의 새 꼴 (C-37 다)

goethe 2 1단계의 셋째 단위(제안 문서 17.2의 다: 할 일 3의 사건의 값·`(changes)`·받는 사건의 `effect:`, 할 일 6, 할 일 8)입니다. 나처럼 새 꼴은 머리줄에 `grammar: 2`를 단 어휘를 쓰는 파일에서만 받고, 범위 파일에는 표지가 없으므로 범위의 새 줄(`values`, `bound`)은 새 꼴의 어휘를 쓰는 범위에서만 읽습니다(결정 140, 148의 2). 그래서 기존 사례 245개의 기대 출력은 그대로입니다. 고정 자료는 `tests/fixtures/c37/`의 어휘 `shop.goethe`(`Shop`: 값을 싣는 받는 사건, `(changes)` 필드, 매개변수에 엔티티 타입을 적은 정의 둘), 기능 `till.goethe`(`Till`), 범위 `shop.world`(들어올 값 `values Coin`, `values Kind: all`)와 `shop_bound.world`(`bound Machine.credit: up to 1000`과 값 3000까지 갈 수 있는 `m2`)입니다. 사례마다 그 가운데 바꾼 파일(`c37-json-vocab-forms`는 어휘와 기능, `c37-check-negative`는 셋 모두)을 `t/` 아래에 같은 이름으로 놓습니다. 수 타입의 위 한계, `bound` 줄, 열거할 값은 이 고정 자료에만 있고 기존 파일에는 없습니다. 아래 표의 "고치기 전"은 이 단위를 고치기 전의 검사기(`b53e8cd`)가 낸 것이고, 처음 여섯 모두 고치기 전에 실패했습니다. 소유자가 이 단위의 남은 질문 셋을 정한 뒤(결정 149~151) 더한 사례 셋(`c37-check-negative`, `c37-minus-errors`, `c37-audit-declared`)과 그 결정으로 바뀐 사례 둘의 "고치기 전"은 그 수정 전의 커밋(`9b9f1fc`)이 낸 것이고, 다섯 모두 실패했습니다. 소유자가 문법과 의미의 선택 일곱을 정한 뒤(결정 152~158) 더한 사례 셋(`c37-type-grid`, `c37-check-bare-call`, `c37-bare-call-clash`)의 "고치기 전"은 그 수정 전의 커밋(`e72ccec`)이 낸 것이고, 셋 모두 실패했습니다.

| 사례 | 고정 자료와 바꾼 곳 | 고치기 전 |
| --- | --- | --- |
| `c37-check-scope-edge`, `c37-json-scope-edge` | `shop_bound.world`: `m2`의 credit이 bound 1000을 넘는 갱신에서 탐색을 끊고 `범위의 끝`을 주의로 알림. 통과와 증거는 그대로(결정 109, 138) | 매개변수에 타입을 적은 `define` 줄과 범위의 `values`, `bound` 줄에서 해석 오류 |
| `c37-json-vocab-forms` | `bad_shop.goethe`: 머리 낱말이 아닌 `eventually`와 아직 받지 않는 `record`(`vocab-head`), 값 매개변수·모르는 타입·두 번 적은 매개변수(`define-param`), `count of`·`now`·모든 인스턴스·매개변수가 아닌 이름을 읽는 정의(`define-reads`, 결정 103), 사건의 값의 일곱 갈래(`event-value`), 같은 선언 둘과 만들고 지우는 엔티티(`vocab-head`), 필드 줄이 아닌 줄·`effect:`가 아닌 줄·`is` 앞의 줄·`type` 아래의 줄(`vocab-line`). 기능은 `bad_till.goethe`(사건의 값을 싣는 `trace:`, `example-trace`). 오류 스물셋(1단계의 사부터 `bad_till.goethe`가 7칸 행이라 그 `trace:`를 받아 스물둘) | 타입을 적은 `define` 줄과 범위의 `values` 줄에서 해석 오류, `eventually`는 C-40의 `event-form`. `record`, 잘못 적은 줄과 trace의 항목은 말없이 버림 |
| `c37-json-world-values` | `bad_shop.world`: `values`의 타입의 값이 아닌 음수(`Coin`의 `-100`. 결정 149로 음수도 타입의 값인지 봄)·정수가 아닌 값·타입의 값이 아님·두 번째 줄·모르는 타입·수도 열거도 아닌 타입(`world-values`), `bound`의 타입 한계 밖·두 번째 줄·`(changes)`가 아닌 필드·없는 필드·꼴(`world-bound`). 오류 열하나 | 같은 줄들에서 세계 파일의 해석 오류와 타입을 적은 `define` 줄의 해석 오류. `9b9f1fc`에서는 `-100`을 음수로 막음(`negative`) |
| `c37-json-values-missing` | `shop_no_coin.world`: 받는 사건 `Insert`의 값 `coin`의 수 타입 `Coin`을 범위가 열지 않음(결정 108). 열거 타입 `Kind`도 `values` 줄이 없지만 선언된 전체로 열어 오류가 아님(결정 150) | 타입을 적은 `define` 줄과 `values` 줄에서 해석 오류. `9b9f1fc`에서는 `Kind`도 `values-missing`(오류 둘) |
| `c37-audit-reliance` | `shop_bound.world`에서 `check` 뒤의 `audit`. "이 단위가 기대는 것"에 축소(bound 줄), 범위의 끝, 전수(입력의 열거한 값, 상태의 도달한 값), 겹침·빈틈, 타입 한계(선언된 전체, 도달한 값), `since`(타입으로 확인, 근거 없이 탐색으로 확인한 효과)를 적음(결정 107, 111, 133, 138, 9절의 예) | 타입을 적은 `define` 줄과 범위의 `values`, `bound` 줄에서 해석 오류 |
| `c37-check-negative` | `shop_neg.goethe`(`credit`의 타입 `Credit`의 아래 한계 -1000, 받는 사건 `Refund`의 값 `fee: Credit`), `till_neg.goethe`(문장의 `at least -1000`, `machine.credit - -1000`, `machine.credit - -500`과 예시 E2의 `-500`), `shop_neg.world`(`values Credit: -500, 0, 500`, 인스턴스 줄의 `credit -500`). 통과(결정 149) | `9b9f1fc`: 식 넷(문장 셋과 예시 E2의 `expect`)의 "항이 필요함", `values`의 `negative`, 인스턴스 줄의 해석 오류 |
| `c37-minus-errors` | `till_minus.goethe`: 한쪽만 붙인 `-`(`machine.credit -100`, `machine.credit- 100`, `machine.credit-100`)와 이름 앞의 `-`(`-machine.credit`)는 `minus`, `- -1.5`는 정수가 아닌 수(결정 149, 145). 오류 다섯 | `9b9f1fc`: 앞의 셋은 뺄셈으로 받고, 뒤의 둘은 "항이 필요함"(오류 둘) |
| `c37-audit-declared` | `shop_flag.goethe`(받는 사건 `Refund`의 값 `all_of_it: Flag`와 괄호 안의 `now: yes or no`)와 `shop_no_kind.world`(`Kind`의 `values` 줄이 없음)에서 `check` 뒤의 `audit`. 전수 줄에 `Insert.kind`, `Refund.all_of_it`, `Refund.now`를 "선언된 전체"로 적음(결정 150) | `9b9f1fc`: `values-missing` 셋(`Kind`, `yes or no` 둘) |
| `c37-type-grid` | `shop_grid.goethe`(`Odd`: `between 50 and 950 inclusive, step 100`, `C2`: `one of 100, 250, 300, step 100`, `C3`: `between 0 and 150 inclusive, one of 100, 200`)와 `shop_grid.world`(`values Odd: 150`, `values C2: all`). step의 눈금은 0부터이고 한계와 `one of`의 값은 step의 배수, `one of`의 값은 다른 한계 안이어야 하므로 세 타입 선언이 `type-limit` 오류이고, 그 타입을 쓰는 `values` 줄에는 뒤따르는 오류가 없음(결정 155, 157). 오류 셋 | `e72ccec`: 타입 선언은 받고 `values` 줄 둘에서 `world-values`(값을 정할 수 없음). `C3`은 잡지 못함 |
| `c37-check-bare-call` | `shop_cap.goethe`(매개변수 없는 정의 `cap`, 본문에서 괄호 없이 `cap`을 읽는 정의 `headroom`)와 `till_cap.goethe`(표의 `when`과 문장의 `at most cap`, `cap()`, 예시 E1의 `m1.credit at most cap`). 괄호 없는 이름은 그 정의를 부름. 통과(결정 158) | `e72ccec`: `알 수 없는 이름: cap` |
| `c37-bare-call-clash` | `shop_cap.goethe`와 `shop_clash.world`(인스턴스 줄 `machine cap: price 500`). 괄호 없이 부르는 정의와 이름이 같은 인스턴스는 `world-field` 오류(결정 159) | `e72ccec`: `알 수 없는 이름: cap` |
| `c37-json-define-cycle` | `shop_cycle.goethe`(괄호 없는 이름으로 서로를 부르는 정의 `cap`과 `low`). 자기 자신을 다시 부르는 정의는 값이 정해지지 않아 `define-cycle` 오류(종료 2), 고리를 `cap → low → cap`처럼 적음 | `a273467`: 같은 자리의 `define-reads` 오류(결정 103의 글이 붙음). 그 전(`d78d373`)에는 탐색에서 내부 오류 |

`test_c37_vocab_world.py`가 단위 시험입니다(124개). 고정 자료가 새 꼴로 읽히고 통과하는지, 낱말로 가르는 머리(옛 꼴은 지금처럼 접두로 가르고 모르는 머리를 버림), 괄호가 없는 `event`의 오류, 사건의 값과 그 오류의 갈래, `yes or no`를 싣는 내보내는 사건, 받는 사건의 `effect:`(결정 112, 135), 매개변수의 엔티티 타입과 그 정의의 탐색, 정의가 읽는 것(결정 103. 옛 꼴은 그대로), `values`와 `all`(1000개까지), 타입의 값인지(step의 눈금, `one of`), 한계가 step의 배수가 아닌 타입(결정 155. 타입 선언의 오류), `all`로 여는 음수, 받는 사건의 값의 `values`가 없을 때(결정 108, 150. 수 타입은 오류이고 `yes or no`와 열거 타입은 선언된 전체), 내보내는 사건의 값에는 `values`가 필요 없음, `bound`의 꼴과 그 처음 값, 범위의 끝에서 끊는 탐색과 그 주의, bound를 넘어도 타입의 한계는 여전히 오류인지, `audit`의 "이 단위가 기대는 것"(다시 만든 checked 증거가 없으면 탐색하지 않았다고 적음, 옛 꼴에는 그 묶음이 없음)을 봅니다. 고치기 전에는 52개가 실패하고, 옛 꼴이 바뀌지 않는 것을 지키는 4개만 통과했습니다. 결정 103으로 새 꼴의 정의가 매개변수가 아닌 이름과 모든 인스턴스를 읽지 못하게 되어, `test_c37_expr.py`의 나 시험 둘(`m1.mode`를 읽는 정의, 모든 기계의 합)을 그 판정에 맞게 고쳤습니다. 독립 검토 뒤에 더한 `ReviewFixes`의 12개(옛 꼴의 같은 이름 두 번, `diff`와 `questions`의 구별이 bound에서 멈춤, 칸마다 묶는 겹침·빈틈, owner 오류에도 새 꼴, bound 줄에 다는 처음 값의 오류, 선언한 타입 뒤의 한계, step 밖의 `one of`, 이름 없는 범위, 첫 낱말인 머리, 읽지 않는 `type` 줄, 범위 오류와 함께 나는 받는 사건의 `effect:`, `yes`와 `no`)는 그 수정 전의 커밋에서 모두 실패했습니다. 변이 검토 뒤에 더한 `MutationFixes`의 12개(`one of` 뒤의 `(changes)`, 필드 줄의 군글, 필드 줄이 아닌 줄, 사건·정의·`type`·`vocabulary` 아래의 줄, 같은 선언 둘, 엔티티 머리의 낱말, 엔티티가 아닌 인자, 사건의 값을 싣는 `trace:`, 선언이 틀린 타입의 뒤따르는 오류)는 옛 꼴이 그대로인 것을 지키는 하나를 빼고 그 수정 전에 모두 실패했습니다. 명세 검토 뒤에 더한 `SpecFixes`의 4개(타입 없는 값 매개변수, 정의 안의 괄호 없는 정의 이름, 아직 읽지 않는 타입의 뒤따르는 오류, `audit`의 근거 없는 효과)도 그 수정 전에 모두 실패했고, 같은 판정으로 `test_c37_expr.py`의 나 시험 둘(`gap(left, right)`)에 매개변수의 타입을 적었습니다. 탐색과 `audit`의 검토 뒤에 더한 `AuditFixes`의 3개(범위의 끝에서 끊은 탐색이 행과 기한의 공허함을 판정하지 않음, 탐색에서 일어나지 않은 사건의 효과를 "확인"이라 하지 않음)도 그 수정 전에 모두 실패했습니다. 결정 149~151을 넣으며 더한 시험은 `test_c37_expr.py`의 `NegativeLiterals` 6개(식의 음수 리터럴, `0 - 1` 대신 `-1`의 구간, 한쪽만 붙인 `-`의 `minus`, 음수의 정수가 아닌 수와 반올림 단위, 효과의 음수 양, 옛 꼴의 판정)와 이 파일의 9개(`WorldNegatives` 5: `bound`와 처음 값의 음수, 타입 밖의 음수 처음 값, 음수 bound 밖의 처음 값, 범위의 띄운 `-`, 옛 꼴의 범위. `MissingValues` 2: 열거 타입의 선언된 전체, `values` 줄로 좁히는 열거. `LifecycleState` 1: 인스턴스 줄의 상태. `Audit` 1: 전수 줄의 선언된 전체)입니다. 지금 판정을 지키는 다섯(옛 꼴의 식, 옛 꼴의 범위, 범위의 띄운 `-`, `values` 줄로 좁히는 열거, 인스턴스 줄의 상태)을 빼고 그 수정 전의 커밋(`9b9f1fc`)에서 모두 실패했습니다. 같은 결정으로 이 파일의 시험 넷(범위의 음수 값, `bound`의 음수, 받는 사건의 `yes or no`, 전수 줄의 입력)을 고쳤고 그 넷도 `9b9f1fc`에서 실패했습니다. 결정 152~158을 넣으며 더한 시험은 이 파일의 18개(`TypeGrid` 9: step의 배수가 아닌 아래 한계와 위 한계, 음수 한계, step 없는 타입, step 밖의 `one of`, 다른 한계 밖의 `one of`(두 순서), 한계 안의 `one of`, 그런 타입의 값과 필드의 뒤따르는 오류 없음, 옛 꼴. `BareDefineCalls` 9: 기능의 괄호 없는 부름, 괄호 없는 이름이 부름이라는 것, 표의 행과 예시, 효과의 양, 매개변수와 묶인 변수가 먼저, 매개변수 있는 정의는 괄호 없이 부르지 않음, 열거 값·엔티티의 소문자 이름·`now`와 겹치는 이름, 인스턴스와 겹치는 이름, 옛 꼴)입니다. 지금 판정을 지키는 셋(step 없는 타입, 한계 안의 `one of`, 매개변수 있는 정의)과 옛 꼴의 둘을 빼고 그 수정 전의 커밋(`e72ccec`)에서 모두 실패했습니다. 같은 결정으로 이 파일의 시험 셋(0에서 세지 않는 격자, step 밖의 `one of`, 정의 안의 괄호 없는 정의 이름)을 타입 선언의 오류와 부름으로 고쳤고, 그 셋도 `e72ccec`에서 실패했습니다. 그 변경의 독립 검토 뒤에 더한 8개(`TypeGrid` 3: `one of` 뒤에 적은 한계도 `outside`, `one of`를 적은 타입의 한계는 그 값의 가장 작은 값과 가장 큰 값, 두 번 적은 한계. `BareDefineCalls` 5: `within`의 변수가 먼저, 경로·모음·조회·사건의 인자 자리의 이름은 이름으로 남음, 자기 자신을 다시 부르는 정의, `not`과 `and`의 짝인 괄호 없는 이름, 사건의 값의 이름과 겹치는 정의)는 그 수정 전의 커밋(`d78d373`)에서 모두 실패했습니다. 그 수정의 검토 뒤에 시험 둘(`BareDefineCalls`: 겹쳐서 막은 정의를 지나는 고리는 따로 내지 않고 이름을 바꾼 뒤에 냄, 식을 읽는 단계에서도 정의의 매개변수·`within`의 변수·`for every`·`for some`의 몸·`sum of`의 `where`에서 묶은 변수는 정의의 부름이 아님. `sum of`의 더하는 식은 변수보다 먼저 읽으므로 뒤의 단계가 변수를 먼저 둠)을 더하고 넷을 고쳤습니다. `within`의 변수와 매개변수·묶은 변수가 먼저인 시험은 경로의 머리(`cap.credit`)만 보아 그 수정을 되돌려도 통과했으므로 변수를 호출의 인자로 쓴 자리를 보게 했고, 경로·모음·조회·사건의 인자의 시험에 조회(`machine of cap`)를 더했고, 자기 자신을 다시 부르는 정의는 결정 103과 상관없는 오류라 새 코드 `define-cycle`을 기대하게 했습니다. 그 수정 전의 커밋(`a273467`)에서 실패하는 것은 지어낸 고리의 시험과 `define-cycle`의 시험이고, 나머지(읽는 단계의 묶은 변수와 고친 셋)는 지금 판정을 지키는 것이라 통과하며, 각각 지키는 곳(`within`의 묶음, `bare_calls`의 가림, `Parser2`의 묶은 변수(읽는 쪽과 넣는 쪽), 조회 자리)을 하나씩 되돌린 사본에서 실패하는 것을 보았습니다.

### 표의 새 꼴 (C-37 라)

goethe 2 1단계의 넷째 단위(제안 문서 17.2의 라: 할 일 4와 5)입니다. 생애 주기 표의 7칸 행(`does` 칸), 갱신 세 낱말, 한 행의 식은 모두 이전 값을 읽는 규칙, 이름의 묶음(결정 113), 내보내는 사건의 값과 `for every`(결정 114), 상태 없는 `feature`의 `reactions` 표(결정 102)를 고정합니다. 새 꼴의 표는 머리줄에 `grammar: 2`를 단 파일에서만 받고, 6칸 행은 표지가 있어도 지금처럼 읽으므로(결정 140) 기존 사례의 판정은 그대로입니다. 바뀐 기대 출력 셋은 아래 표 다음에 적었습니다. 고정 자료는 `tests/fixtures/c37/`의 다음 묶음입니다. 자판기는 어휘 `vending.goethe`(`Vending`, 8절의 어휘), 기능 `vend_table.goethe`(`Vend`, 8절의 표에서 2행의 `when`을 1행의 부정으로 바꾼 판, 3행의 `when`은 `any`), 범위 `vending.world`와 넣는 동전을 1000 하나로 둔 `vending_1000.world`입니다. 13절의 카운터는 `counter.goethe`·`count_table.goethe`·`counter.world`, 신호등은 `light.goethe`·`cycle_table.goethe`·`light.world`, `reactions` 표는 `tally.goethe`·`tally_table.goethe`·`tally.world`, `for every`는 `pantry.goethe`·`pick_table.goethe`·`pantry.world`입니다. 아래 표의 "고치기 전"은 이 단위를 고치기 전의 검사기(`main`의 `a4d00f9`)가 낸 것입니다. 7칸 행은 모두 "칸 수가 맞지 않습니다 (7)"이었고, `reactions` 절은 "알 수 없는 절"이었습니다.

| 사례 | 고정 자료와 바꾼 곳 | 고치기 전 |
| --- | --- | --- |
| `c37-table-vend` | 자판기. `does`의 `increases by coin since guard`와 `becomes 0`, 내보내는 사건의 값 `ChangeGiven(amount: (machine.credit + coin) - price since guard)`, 조건 없는 3행의 `any`, 예시의 `trace`의 `Insert(m1, coin: 1000)`(E1)과 `Insert(m1, coin: 500)`(E2). 탐색은 표가 읽는 `coin`의 값마다 가르고 통과(17.2의 완료 조건) | 칸 수 오류 셋과 예시의 `trace`를 읽지 못함 둘 |
| `c37-table-prior-value` | `vending_1000.world`. 2행의 행별 시나리오가 `credit 1000 → 0, emits ChangeGiven(m1, amount: 500), Vended(m1)`로, `ChangeGiven`이 `credit`을 0으로 바꾸기 전의 값을 실음(8절의 "이전 값", 17.2의 완료 조건) | 같음 |
| `c37-table-json-trace` | 같은 자료의 `--json`. 시나리오와 예시의 `trace`가 값이 있는 걸음을 `["Insert", "m1", {"coin": 1000}]`처럼 셋째 칸에 실음 | 같음(`cell-count`) |
| `c37-table-counter` | 13절의 카운터. `decreases by 1 since guard`와 `increases by 1 since guard`. 통과(17.2의 완료 조건) | 칸 수 오류 넷 |
| `c37-table-light` | 13절의 신호등. 조건 없는 행 셋이 모두 `any`(결정 168). 통과(17.2의 완료 조건) | 칸 수 오류 셋 |
| `c37-table-reactions` | `reactions Tally`. 받는 사건마다 행이 있고 같은 사건의 `when` 갈래는 `G`와 `not G`. 상태 필드가 없는 엔티티. 닫힘 검사는 "받는 사건 N개마다 reactions 표의 행이 있습니다", 시나리오는 `t1: total 0 → 1, emits Added(t1, total: 1)  (reactions #1)` | "알 수 없는 절: reactions Tally"와 생애 주기 필드가 없음 |
| `c37-table-json-reactions-missing` | `tally_missing.goethe`: 받는 사건 `Peek`의 행이 없음. `reactions-missing`과, 탐색이 그 빈칸에 닿은 `empty-cell-reached`(자리는 `reactions`) | 같음 |
| `c37-table-for-every` | `pick_table.goethe`: `does`의 `for every line in order.lines: order.picked increases by line.quantity since guard`는 원소마다의 양을 대상 자신의 필드에 더하고, `emits`의 `for every … : Reserved(line: line)`는 원소마다 내보냄(결정 114). 줄마다 재고를 잡는 것은 `Reserved`의 어휘 효과(`stock of line.sku reserved increases by line.quantity`)임. 통과 | 칸 수 오류 셋 |
| `c37-table-json-effect-any` | `pick_any.goethe`: 조건 없는 1행이 내보내는 `Reserved`의 효과가 타입으로 확인되지 않음. `no-basis`의 `effect-any`(결정 169)와, 탐색이 실제로 한계를 넘는 `negative-reached` | 칸 수 오류 둘 |
| `c37-table-json-basis` | `basis_rows.goethe`: 1행의 `increases by coin`에 근거가 없어 `no-basis`의 `row`(새 값의 범위 100~6000), 조건 없는 3행의 `since guard`는 `since-guard`의 `any`(결정 169). 2행의 `since guard`는 탐색이 봄 | 칸 수 오류 셋과 예시 둘 |
| `c37-table-json-errors` | `bad_rows.goethe`: 7칸 행의 `when`의 `always`(`row-form`), 한 행에서 두 번 갱신한 필드(`row-update`), 내보내는 사건의 없는 인자(`row-emit`), `on` 칸의 사건이 모두 싣지 않는 값(`row-name`), 표가 읽는 값을 빠뜨린 예시의 `trace`(`example-trace`의 `value`). 오류 다섯, 종료 코드 2 | 칸 수 오류 넷과 예시의 `trace`를 읽지 못함 둘 |
| `c37-table-questions` | 자판기의 `questions`. 변이 16개 가운데 열넷은 7칸 행의 것(다음 상태, 조건 뒤집기, 칸을 `ignored`로, 내보내는 사건 하나를 뺌, 결정 172의 `does` 갱신을 지움과 `increases by`를 `decreases by`로 맞바꿈 따위)이고 둘은 불변식 `I1`의 `whenever`의 것(원본과 구별되지 않음). `does`의 변이 넷은 모두 문장이 기각함. 판별 질문 6개는 모두 2행과 3행의 변이. 질문의 시나리오와 진술에 받은 사건의 값이 이름으로 적힘 | 칸 수 오류 셋과 예시 둘 |
| `c37-table-audit` | 자판기의 `check` 뒤의 `audit`. 전수 줄의 입력에 "표가 이 값을 읽어 탐색은 값마다 가름"을 적고, `since` 줄에 행이 담는 값마다 근거(`guard`를 탐색으로 확인, 타입으로 확인)를 적음(결정 169). `unapproved`라서 종료 코드 1 | 칸 수 오류 셋과 예시 둘 |
| `c37-questions-as-table` | `vending_as.goethe`와 `vend_table_as.goethe`: 1행의 `does`와 2행의 내보내는 값에 `as pieces`. 결정 171로 표의 행의 `as`도 변이를 만들어 변이 21개, 질문 9개(그 가운데 둘이 `as`, 하나가 `does`를 지운 변이). 목록의 머리줄은 "자리마다 변이를 만듭니다" | 변이 12개. 목록의 자리마다 "(변이를 만들지 않음)" |
| `c37-table-questions-does` | `reactions` 표의 `questions`. 결정 172의 `does` 변이(수 필드의 `becomes`는 지우기만, `increases by`는 맞바꾸기도)가 더해져 변이 9개, 질문 6개. 갱신을 지운 변이의 질문은 두 줄 모두에 그 필드를 보임(`total 1 → 0`과 `total 1 → 1`). 조건과 칸의 변이의 대상은 `reactions #1, #2 의 조건`, `reactions #1 의 칸 Add` | 변이 6개. 대상이 `lifecycle #1 의 칸 (상태 없음), Add` |
| `c37-table-named-state` | `vending_phase.goethe`: 생애 주기 필드를 이름 붙은 열거 타입(`type Phase is one of Idle, Collecting`, `state : Phase`)으로 적음. 출력이 `c37-table-vend`와 같음(결정 176) | `lifecycle 의 대상 Machine.state 이(가) 어휘에 없습니다`(종료 코드 2) |
| `c37-enum-types` | `shop_kinds.goethe`: 받는 값 `kind`(`Cash, Card`)와 생애 주기 필드(`Idle, Collecting`) 사이의 `equals`, `is not`, `is one of`와 예시의 `expect`. `expr-kind`의 `enum-value` 셋과 `enum-types` 하나, 종료 코드 2(결정 174. `enum-types`의 글은 C-44가 결정 200대로 "겹치는 값이 없는 열거"로 고침) | 닫힘 검사의 "조건 확인 필요"(종료 코드 1) |
| `c37-table-becomes-word` | `vending_word.goethe`(`(changes)`인 예·아니오 필드 `lit`, 이름 붙은 열거 필드 `lamp`, `one of` 필드 `mode`), `vend_word.goethe`, `vending_word.world`: `does`의 `becomes`로 셋을 바꾸고 통과. 시나리오에 `lit no → yes`(결정 177) | `row-update`의 `number` 넷 |
| `c37-table-becomes-errors` | `bad_word_rows.goethe`: 열거 필드의 `increases by`(`row-update`의 `becomes`)와 `becomes`의 새 값에 붙인 `since guard`(`row-update`의 `word-since`, 결정 182가 확인). 2행의 `becomes Lit`은 받고, 2행의 `machine.mode becomes (machine.credit equals 0)`은 읽을 때 `expr-kind`의 `becomes`(조건은 어느 필드에도 담지 않음, 다른 오류와 함께 알림) | `expr-kind`의 `number` 하나와 `row-update`의 `number` 둘 |
| `c37-table-becomes-kinds` | `bad_word_kinds.goethe`: 예·아니오 필드에 수, 이름 붙은 열거 필드에 그 타입에 없는 이름, 예·아니오 필드에 열거 값을 담음. `expr-kind`의 `update` 셋. 2행의 `machine.mode becomes machine.lamp`(다른 열거)는 한 행에서 첫 오류만 알리므로 나오지 않음(`test_c37_answers.py`가 따로 봄) | `row-update`의 `number` 넷 |
| `c37-table-one-of-numbers` | `tally_one_of.goethe`: `reactions` 표의 `when`의 `tally.total is one of 0, 1`과 불변식의 `tally.total is one of 0, 1, 2, 3`. 통과(결정 175) | `expr-syntax`의 `need-name` 셋 |
| `c37-one-of-errors` | `bad_one_of.goethe`: 열거의 왼쪽에 정수 리터럴(`expr-kind`의 `oneof-number`), 수의 왼쪽에 이름(`expr-kind`의 `oneof`). 예시의 `m1.credit is one of 1000, 2000`은 받음 | `expr-syntax`의 `need-name` 둘 |
| `c37-store-member` | `grid.goethe`(`Won`은 `step 100`, `Coin`은 `one of 100, 500, 1000`, 정의 `half`는 150), `grid_rows.goethe`, `grid.world`: 한계 안이지만 그 타입의 값이 아닌 150과 200을 담는 `does`, 내보내는 값, 정의. `no-basis`의 `row-member`와 `define-member`("150 의 배수")와 탐색의 `negative`의 `member`, 종료 코드 1(결정 173) | 통과(종료 코드 0) |
| `c37-world-member` | 같은 자료와 `grid_off.world`: 인스턴스 줄의 `credit 150`이 `Won`의 값이 아님(`world-field`의 `member`, 결정 173) | 통과(종료 코드 0) |
| `c37-value-set` | `vending_coin.goethe`(`vending.goethe`에 사건 `Returned(machine, coin: Coin)`을 더함)와 `vend_coin.goethe`: 2행이 받은 `coin`을 `Returned(coin: coin)`으로 그대로 내보냄. 값의 모임(100, 500, 1000)이 모두 `Coin`의 값이라 `since` 없이 타입으로 확인되고 통과(결정 178) | `no-basis`의 `row-member` 하나(종료 코드 1) |
| `c37-world-named-enum` | `vending_glow.goethe`(`vending_word.goethe`에 바뀌지 않는 이름 붙은 열거 필드 `glow : Lamp`를 더함), `vend_word.goethe`, `vending_word.world`(`glow`를 적지 않음): `world-field`의 `missing`(결정 181) | 통과(종료 코드 0. `glow`의 값이 인스턴스 이름) |
| `c37-table-questions-word` | `vending_word.goethe`, `vend_word.goethe`, `vending_word.world`의 `questions`. 열거·예·아니오 필드의 `becomes`를 그 타입의 다른 값으로 바꾼 변이 넷(`yes → no`, `Lit → Dark`, `Fast → Slow`, `no → yes`)이 더해져 변이 24개, 질문 12개. `Lit → Dark`는 예시 E3이 답함(결정 183) | 변이 20개, 질문 9개 |
| `c37-questions-as-step` | `shop_step.goethe`(효과 `machine credit increases by 500 as KRW`, 기능이 내보내지 않는 사건 `Bonus`의 효과 `… 100 as KRW`)와 `till_step.goethe`(`till.goethe`의 7칸 행 판. 2행의 `does`가 `machine.price as KRW`를 담고, 1행과 2행의 `when`에 `as KRW`)의 `questions`. 목록에 `Bonus`의 효과가 없고(결정 184), `Won`(`step 100`)에 담는 효과는 `500 → 600`, `500 → 400`, `does`는 `값 → 값 + 100`, `값 → 값 - 100`이며 `when`의 `as`는 1만큼(결정 187). 변이 18개, 질문 8개(1단계의 사: 효과는 서랍 `d1`의 `total`에 주고 범위 `shop_step.world`를 더함. 변이 25개, 효과의 `as` 변이는 예시가 답하지 않아 질문) | 목록 다섯(`Bonus`의 효과를 더함), 변이 20개, 질문 5개. ±1 변이 여섯은 문장이 기각 |

`c37-questions-as-table`부터 `c37-world-member`까지 열하나는 소유자가 이 단위의 남은 질문 일곱을 정한 뒤(결정 171~177) 더한 것이고, "고치기 전"은 그 수정 전의 커밋(`a2e8e01`)이 낸 것입니다. 열하나 모두 그 커밋에서 실패합니다. `c37-value-set`부터 `c37-questions-as-step`까지 넷은 소유자가 그 일곱을 넣으며 낸 남은 질문 열을 정한 뒤(결정 178~187) 더한 것이고, "고치기 전"은 그 수정 전의 커밋(`477374b`)이 낸 것입니다. 넷 모두 그 커밋에서 실패합니다.

바뀐 기대 출력은 셋이고, 판정(종료 코드와 오류의 코드)은 모두 그대로입니다.

- `c37-json-basis`: 정의의 `since guard`의 글(`since-guard`의 `place`). 결정 169로 `since guard`의 자리가 어휘의 효과에서 새 꼴의 표의 `when`이 있는 행으로 옮겨 가서, "지금 since guard 는 어휘의 효과에만 씁니다"를 "새 꼴의 표(7칸 행과 reactions 표)에서 when 이 있는 행의 does 와 emits 에만 씁니다"로 고쳤습니다.
- `c37-json-vocab-forms`: 6칸 행의 기능에서 값을 싣는 `trace`를 읽지 못하는 `example-trace`의 글. "(사건의 값을 싣는 trace 의 꼴은 아직 정해지지 않음)"이 이 단위가 정한 꼴과 그 꼴을 받는 표를 알리는 글로 바뀌고, `params`에 `reason`이 더해졌습니다(`example-trace`의 `old-table`).
- `c37-questions-as`: 결정 170의 "단위를 바꿔 붙인 식 1개" 목록이 더해졌습니다. 질문과 변이의 수는 그대로입니다. 결정 171로 목록의 머리줄이 "(사람이 판정할 자리. 자리마다 변이를 만듭니다)"가 되었습니다(이 기능의 `as`는 정의에만 있어 변이는 그대로).

`test_c37_tables.py`가 단위 시험입니다(55개. 그 가운데 `NotYetCompared`의 셋은 마가 거두어 지금은 52개입니다. 아래 "기록 형식 2판과 구현 접점"). 고정 자료가 새 꼴로 읽히고 통과하는지와 7칸 행과 그 오류(`NewRowsAreRead`. `for every`의 `in` 뒤가 모음이 아니면 `row-form`의 `collection`), 갱신 세 낱말과 같은 필드를 두 번 갱신하는 오류와 `for every`의 합산(`Updates`. 어휘의 효과는 그 사건의 인자와 값만 보고(C-44부터 행의 이름을 쓴 효과는 읽을 때 `unknown-name`. 결정 202), 대상 엔티티의 다른 인스턴스로 내보낸 사건은 그 인스턴스의 것), 이전 값을 읽는 규칙(`PriorValues`), 받은 사건의 값과 탐색이 그 값마다 가르는 것(`ReceivedValues`. `diff`가 새 판에서만 선언하고 읽는 값도 새 판에 넘김), 이름의 묶음(`NameBinding`), 행이 담는 값과 효과의 근거(`Basis`), 예시의 `trace`(`Examples`), `reactions` 표(`Reactions`), `test --impl`과 `monitor`가 받지 않는 기능(`NotYetCompared`. 마가 거둠), 둘째 독립 검토가 찾은 것(`SecondReview`. 효과의 인자는 이름으로 묶음, `for every`의 변수가 대상의 이름을 가리면 `row-name`의 `shadow`, `trace`의 한 걸음에 같은 값을 두 번 적으면 `example-trace`의 `twice`, 번호가 같은 행도 행마다 근거를 봄, `audit`의 `since` 줄은 구간 산술이 확인한 자리만 타입으로 확인, 6칸 행의 기능에서 `Insert(m1, )`는 읽지 못한 항목이고 그 기능이 받는 꼴을 알림, 시나리오는 어휘 효과가 바꾼 대상 자신의 필드도 적음, `diff`는 새 표가 읽는 값을 싣지 않은 이전 예시를 충돌로 알림, `reactions` 표의 `test --impl`은 상태 필드를 요구하지 않음)을 봅니다. 옛 꼴을 지키는 셋을 빼고 52개가 `a4d00f9`에서 실패합니다. 이 가운데 여덟은 PR을 올리기 전의 첫 독립 검토가 찾은 것을 고치며 더했고, 그중 일곱은 고치기 전의 이 단위의 커밋(`69296fc`)에서도 실패합니다(나머지 하나는 값이 없는 기능을 그대로 받는지 지킴). `SecondReview`의 열은 둘째 독립 검토 전의 커밋(`f7ca60d`)에서 모두 실패합니다. 그중 `Insert(m1, )`의 하나는 `a4d00f9`의 판정을 되찾는 것이라 `a4d00f9`에서는 통과합니다. 기존 시험 둘을 결정 169에 맞춰 고쳤습니다. `test_c37_expr.py`의 `test_since_guard_needs_a_when`(효과의 `since`는 이제 `effect-target`의 `since`)와 `test_c37_vocab_world.py`의 `test_effects_of_events_the_exploration_never_raised_are_not_claimed`(효과 `Bonus`에서 `since`를 뺌)입니다. `test_c37_core.py`의 `EveryConformanceCaseExpands`는 "does 칸의 갱신은 아직 없다(1단계의 라)"고 모든 갱신에 어휘의 효과를 요구했으므로, 새 꼴의 행이면 내보냄의 수를 `sends`와 견주고 효과가 아닌 갱신의 수가 `does` 칸의 갱신 수와 같은지 보게 고쳤습니다(6칸 행에서 보는 것은 그대로). 새 꼴의 행은 `check_rows`가 정한 묶음(`binds`)을 빼고 펼쳐도 같은 전이가 되는지도 봅니다(`core.expand_new`가 묶음을 셈하는 자리).

`test_c37_answers.py`가 소유자가 이 단위의 남은 질문 일곱을 정한 것(결정 171~177)의 단위 시험입니다(57개). 표의 행과 어휘의 효과의 `as` 변이(`AsMutants` 5. 행의 자리 이름과 목록의 이름이 같음, 변이는 그 자리 하나만 바꿈, `when` 칸의 `as`도 자리이고 한 행의 둘은 차례를 붙임, 효과의 `as`도 변이이고 `Won`(`step 100`)에 담으면 100만큼 바꿈(결정 187), 변이의 수가 `questions` 첫 줄의 수와 맞음), `does`의 갱신을 지우고 `increases by`와 `decreases by`를 맞바꾸는 변이(`DoesMutants` 6. `for every`의 갱신은 하나, 지운 필드는 질문의 두 줄에 함께 보임, `reactions` 표와 열거·예·아니오 필드, 옛 꼴의 주문 접수는 변이 35개 그대로), 변이가 바꾸는 갱신이 대상에 적은 그 갱신인지(`DoesMutantSpots` 2. `sign`은 그 갱신의 부호만, `update`는 그 갱신만 지움), 담는 자리의 소속과 눈금(`StoreMembers` 14. 눈금 밖의 `does`·내보내는 값·정의는 `no-basis`, 눈금 위는 타입으로 확인, 반올림 단위가 눈금, `since`와 `as`는 안의 눈금이고 더하기는 최대공약수이며 `times`는 곱, `one of` 타입의 눈금은 값들의 최대공약수, 0에서 센 눈금의 한 토막인 `one of`는 `step`처럼 봄, `one of` 타입은 값의 모임을 셈(결정 178), 효과도 한계처럼 봄, 조건 없는 행의 효과는 양이 늘 0일 때만 한계 안이고 띄엄띄엄한 `one of` 필드에서 양의 모임을 세지 못하면 `effect-any-member`, 인스턴스 줄과 적지 않은 0, 허락하는 값의 글이 `values` 줄과 같음, 항목 `A x 3`의 수도 한계와 소속을 봄, 옛 꼴의 항목은 보지 않음), 서로 다른 열거의 비교(`EnumTypes` 6. C-44부터는 값이 하나라도 겹치면 견줌(결정 200), 맨 이름끼리와 맨 이름의 `is one of`는 받음, 받는 사건의 값과 표의 `when` 칸, 내보내는 사건의 열거 값), 수의 `is one of`(`OneOfNumbers` 5), 이름 붙은 열거 타입의 생애 주기 필드(`NamedLifecycleField` 7), 열거·예·아니오 필드의 `becomes`(`WordBecomes` 12. 범위가 바뀌는 이름 붙은 열거 필드를 적음, `audit`의 도달한 값, `test --impl`의 `observe()`가 "yes", "no"로 돌려줌, `becomes`의 조건은 읽을 때 다른 오류와 함께 알림, 새 꼴의 범위는 열거 값·`yes`·`no`와 같은 이름의 인스턴스를 받지 않음)를 봅니다. 옛 꼴이 바뀌지 않는 것과 지금 판정을 지키는 12개를 빼고 45개가 그 수정 전의 커밋(`a2e8e01`)에서 실패합니다. 같은 결정으로 `test_c37_expr.py`의 기대 둘을 고쳤습니다. `Coverage.test_intervals`의 `remainder of machine.credit by (machine.price + 1)`은 결정 173으로 근거가 없고(결과가 `step 100`의 눈금 밖일 수 있음), `Review.test_instances_and_counts_follow_the_model`의 범위 줄 `box line: quantity 1`(`Won`, `step 100`)은 이제 `world-field`의 `member`이므로 `quantity 100`으로 고쳤습니다. 결정 178, 187로 이 파일의 기대 셋을 고쳤습니다. `AsMutants.test_effect_as_makes_mutants`는 `till`의 효과 변이가 `500 → 501`, `499`(결정 173의 소속 검사가 늘 기각)에서 `500 → 600`, `400`(예시 E1이 답함)이 되었고, `StoreMembers`의 `test_one_of_needs_a_single_member_or_a_since`는 받은 `coin`을 그대로 내보내면 근거가 필요 없다는 `test_one_of_counts_the_value_set`으로 바뀌었으며, `test_effect_member_needs_an_always_zero_effect`는 늘 0인 양을 더하는 효과가 이제 타입으로 확인되므로 세지 못하는 양(나누기)으로 `effect-any-member`를 봅니다.

`test_c37_answers2.py`가 소유자가 그 일곱을 넣으며 낸 남은 질문 열을 정한 것(결정 178~187) 가운데 판정이나 출력을 바꾸는 다섯의 단위 시험입니다(36개). `one of` 타입에 담는 식의 값의 모임(`ValueSets` 9. 받은 `coin`을 그대로 내보냄, 세는 연산(리터럴, `as`, 식 안의 `since`, 더하기·빼기, `times`, `larger of`, `smaller of`. 둘을 바꿔 세면 판정이 달라지는 값도), 모임에 그 타입의 값이 아닌 것이 있으면 근거가 필요함, 나누기는 세지 않음, 값이 상한을 넘으면 모름(셈한 모임도 타입의 값의 모임 자신도), `does`의 `becomes`와 더하는 갱신(한계 안의 모임 밖 값은 `row-member`), 정의의 결과와 그 부름, `audit`의 "타입으로 확인"), 범위의 이름 붙은 열거 필드(`WorldNamedEnums` 3. 바뀌지 않는 필드도 적음, 생애 주기의 상태 필드는 적지 않음, 다른 엔티티도), `becomes`의 값을 바꾸는 변이(`WordValueMutants` 8. 다른 값마다 하나, 값이 셋인 열거, 경로·정의·받은 값과 수 필드는 만들지 않음, 값의 이름과 같은 이름의 받은 값도 받은 값, 바꿔 넣을 값이 받은 값과 같은 이름이면 그 변이도 만들지 않음, 변이가 담는 값을 바꿈, `questions`의 출력, 옛 꼴의 주문 접수는 변이 35개 그대로), 내보내는 사건의 효과의 `as`(`EmittedEffectAs` 3. 내보내지 않는 사건은 자리가 아님, 내보내면 자리이고 100만큼, 6칸 행의 `emits`도 셈), `step`만큼의 `as` 변이(`StepAsMutants` 7. `does`와 내보내는 값, 더하고 빼는 리터럴만 `step`, 리터럴이 없으면 값 전체, `since`는 벗기고 식 안에 섞인 `as`는 1, 조건·문장·`step`이 있는 `one of` 타입·`step` 없는 타입은 1, 효과도 바꾸는 필드의 타입을 봄, 정의의 결과)를 봅니다. 그 뒤의 독립 검토가 찾은 것도 봅니다(`MultiEventRows` 4. `on` 칸에 사건이 여럿인 새 꼴의 행은 일부 사건만 싣는 이름을 실행할 때도 맨 이름으로 읽음. 생애 주기 표의 `does`와 `when`, `reactions` 표, `questions`의 변이가 행의 칸 하나를 떼어 `on` 칸이 줄어도 남은 칸의 묶음은 그대로(변이들이 나눠 쓰는 걸음의 memo를 켜고 끈 두 경우). `YesNoDefineNames` 2. 매개변수 없는 정의의 이름 `yes`, `no`는 어휘의 오류(결정 186의 3), 매개변수가 있으면 받음). 옛 꼴과 가장 좁은 꼴과 지금 판정을 지키는 9개(옛 꼴의 변이 35개, 경로·정의·받은 값과 수 필드, 생애 주기의 상태 필드, 나누기, 모임 밖의 값, 6칸 행의 `emits`, 조건·`one of`·`step` 없는 타입, 효과의 같은 것, 매개변수가 있는 정의)를 빼고 27개가 그 수정 전의 커밋(`477374b`)에서 실패합니다. 나머지 다섯(결정 179, 180, 182, 185, 186)은 지금의 꼴을 확인한 것이라 그것을 지키는 시험은 `test_c37_answers.py`에 있습니다(판정을 바꾸는 결정 186의 3만은 위 `YesNoDefineNames`가 봅니다).

### 평가 반복 1바퀴의 반영 (C-40)

`c40-`로 시작하는 사례입니다. 소유자가 2026-12-06에 정한 평가 반복의 첫 바퀴(goethe-lang 0.2.31)의 발견 가운데 검사기의 것(1~4, 10)을 고정합니다. 발견과 처리는 `docs/reviews/2026-12-06-review-loop-1.md`에 있습니다. 고정 자료는 `fixtures/c40/`이고, `bonuses.goethe`와 `reading/`은 `prototype/`의 주문 접수, `vend_either.goethe`는 `fixtures/c37/vend.goethe`에서 만들었습니다. 아래 표의 "고치기 전"은 이 작업을 고치기 전의 검사기(`157f69a`)가 낸 것입니다. 같은 입력과 그 이웃(변이로 찾은 꼴)을 `test_c40_review_fixes.py`가 시험으로 확인하고, 그 파일은 문서의 발견(5~8)도 봅니다. 1단계의 사부터 고정 자료와 시험의 사본은 새 꼴이고, 발견 3, 4의 이웃은 새 꼴이 읽는 대로 봅니다(정의의 꼬리에 근거 없이 남은 `since`는 `expr-syntax`, 머리의 낱말이 아닌 `eventually …`, `event:`, `vocabularyX`는 `vocab-head`).

| 사례 | 고정 자료와 바꾼 곳 | 고치기 전 |
| --- | --- | --- |
| `c40-check-uses-suffix` | 발견 1. `bonuses.goethe`: 기능 이름을 `Bonuses`로. 어휘 `Commerce`를 찾아 통과. 1단계의 사부터 새 꼴(`grammar: 2`)의 주문 접수에서 만듦 | 첫 줄의 `Bonuses` 안의 `uses`를 잡아 "어휘 uses 을(를) 찾지 못했습니다" |
| `c40-reading-errors`, `c40-json-reading-errors` | 발견 2~4와 이웃. `reading/place_order.goethe`(opaque 가정 A2의 `if broken: emit`. 기능 이름도 `Bonuses`라서 발견 1을 함께 지남), `reading/commerce.goethe`(정의 아래 `since`만 있는 줄, `eventually RefundTimeout(refund)`, 끝에 이름 없는 `vocabulary`). 오류 넷(`define-form`, `event-form`, `vocabulary-form`, `broken-action`), 종료 코드 2. 1단계의 사부터 새 꼴이라 정의의 다음 줄의 `since`는 식의 꼬리로 읽어 `expr-syntax`(35행), `eventually …`는 `vocab-head`가 되므로 발견 4의 자리는 `event (refund)`(`event-form`)로 바꿈. 오류 넷(`expr-syntax`, `event-form`, `vocabulary-form`, `broken-action`) | 기능 이름 `Bonuses` 때문에 첫 줄의 `uses`에서 멈춤(발견 1). `PlaceOrder`로 두고 하나씩 넣으면 넷 모두 내부 오류(IndexError, AttributeError) |
| `c40-expr-either` | 발견 10. `vend_either.goethe`: 새 꼴의 `either (…) or (…)`와 괄호 없는 `either … or …`. 둘 다 "either … or 는 아직 받지 않는 꼴임"(`expr-syntax`), 종료 코드 2. 1단계의 사부터 행은 `fixtures/c37/vend.goethe`의 7열 행. C-54 라부터 괄호로 묶은 I7은 받고, 괄호 없는 I8만 "괄호가 필요함. either … or 의 두 항은 괄호로 묶은 조건, not, 부름임"(종료 코드 2 그대로) | 괄호가 있는 것은 호출로 읽어 "either 의 인자에 이름이 필요함. 'either(<매개변수>: <식>)' 꼴로 씀", 괄호가 없는 것은 "해석되지 않은 부분이 남음" |

### 평가 반복 2바퀴의 반영 (C-42)

`c42-`로 시작하는 사례입니다. 소유자가 2026-12-06에 정한 평가 반복의 둘째 바퀴(goethe-lang 0.2.31, `b53e8cd`)의 발견 가운데 검사기의 것(1, 2, 5, 6, C-37 다가 넘긴 위 첨자)과 소유자가 정한 설계 변경 셋(결정 161~163), 그 PR의 남은 질문 넷을 소유자가 정한 것 가운데 검사기를 고친 하나(결정 167)를 고정합니다. 발견과 처리는 `docs/reviews/2026-12-06-review-loop-2.md`에 있습니다. 고정 자료는 `fixtures/c42/`이고, `reading/`, `value_kind.goethe`, `define_cycle.goethe`, `superscript.world`, `not_utf8.world`는 `prototype/`의 주문 접수, `yesno/`와 `one_of_twice/`는 `fixtures/c37/`의 자판기에서 만들었고, `bound/`는 bound 하나와 늘 500을 더하는 구현입니다. 아래 표의 "고치기 전"은 이 작업을 고치기 전의 검사기(`aabe00c`)가 낸 것입니다. 같은 입력과 그 이웃을 `test_c42_review_fixes.py`가 시험으로 확인합니다. 1단계의 사부터 옛 꼴을 보던 시험은 옛 꼴이 `grammar-form`인 것과 같은 자리의 새 꼴이 읽을 때 잡는 오류(빈 타입은 `vocab-line`, 종류가 맞지 않는 비교는 `expr-kind`, 쓰이지 않는 정의의 고리도 `define-cycle`)를 봅니다. `not_utf8.world`는 일부러 UTF-8이 아닌 바이트(EUC-KR의 `b0 a1`)를 둔 파일이라 편집기로 열어 다시 저장하지 않습니다. 기능과 어휘가 UTF-8이 아닌 경우(발견 4의 나머지 두 자리)는 그 시험이 사본에서 만들어 봅니다.

| 사례 | 고정 자료와 바꾼 곳 | 고치기 전 |
| --- | --- | --- |
| `c42-reading-errors`, `c42-json-reading-errors` | 발견 1, 2와 결정 162. `reading/commerce.goethe`(`on_hand`의 타입을 비움, `RefundTimeout`의 event 줄을 `event`만 남김, 끝에 `record Line`, `type Title is text`, `entity Box created by PlaceOrder`). 오류 다섯(`event-form`, `vocab-head` 셋, `entity-form`), 종료 코드 2. 1단계의 사부터 새 꼴이라 빈 타입은 읽을 때의 `vocab-line`(11행). 오류 다섯(`event-form`, `vocab-head` 셋, `vocab-line`) | `event` 줄에서 내부 오류(AttributeError). 그 줄을 두지 않으면 빈 타입은 탐색 중의 TypeError, 아직 받지 않는 선언 셋은 말없이 버림 |
| `c42-value-kind` | 발견 2. `value_kind.goethe`: `is available(stock) at least line.quantity`를 `… at least line`으로. "at least: 값 3, Order o1 의 lines 의 1번째 항목 은(는) 종류가 맞지 않아 견주거나 셈할 수 없습니다"(`value-kind`), 종료 코드 2. 1단계의 사부터 새 꼴이라 읽을 때 "line 은(는) 수가 아닙니다"(`expr-kind`, 38행). `value-kind`는 옛 꼴의 식에서만 났으므로 이 사례가 더는 그것을 보지 않음 | 내부 오류(TypeError: '>=' not supported between instances of 'int' and 'tuple') |
| `c42-json-value-kind` | 발견 2. `c42-value-kind`의 `--json` 판. `value-kind`(params `op`, `values`). 1단계의 사부터 `expr-kind` | 내부 오류(TypeError), 종료 코드 3 |
| `c42-json-file-encoding` | 발견 4. `not_utf8.world`: `prototype/small.world`의 2행에 EUC-KR 바이트의 주석. "UTF-8이 아닌 파일입니다: 바이트 b0 을(를) UTF-8 로 읽을 수 없습니다"(`file-encoding`, 자리 `small.world:2`), 종료 코드 2 | 내부 오류(UnicodeDecodeError), 종료 코드 3 |
| `c42-json-define-cycle-old` | 발견 5. `define_cycle.goethe`: `available`의 본문을 `is available(stock)`으로. `define-cycle`("available → available"), 종료 코드 2. 1단계의 사부터 새 꼴이라 본문은 `is available(stock: stock) since PlaceOrder.I1`이고 읽을 때 `define-cycle`(35행) | 내부 오류(RecursionError), 종료 코드 3 |
| `c42-world-superscript` | C-37 다가 넘긴 멈춤. `superscript.world`: `on_hand ²`. "필드 on_hand 에는 수를 적어야 합니다"(`world-field`), 종료 코드 2 | 내부 오류(ValueError: invalid literal for int() with base 10: '²') |
| `c42-yesno-equals` | 발견 6과 결정 161. `yesno/`: 엔티티 `Machine`에 `lit : yes or no`, 범위에 `lit yes`, 어휘에 `define lit_on(machine) : yes or no / is machine.lit equals yes`, 기능에 I7 `machine.lit equals yes`, I8 `lit_on(machine: machine) equals yes`, I9 `whenever machine.lit equals no: …`. 통과. 1단계의 사부터 행은 7열이고 `credit`의 갱신은 행의 `does`, 받는 사건 `Insert`, `Refund`는 어휘에 선언 | "알 수 없는 이름: yes" |
| `c42-yesno-errors` | 결정 161. `yesno/vend_errors.goethe`: I7 맨 경로 `machine.lit`, I8 `machine.lit is not no`, I9 `machine.credit equals yes`. 오류 셋(`expr-kind`), 종료 코드 2 | I7은 말없이 참(값 `yes`, `no`가 늘 참인 글), I8은 "알 수 없는 이름: no" |
| `c42-json-yesno-world` | 결정 161. `yesno/maybe.world`: `lit maybe`. "필드 lit 은(는) 예·아니오 값이라 yes 나 no 를 적습니다"(`world-field`), 종료 코드 2 | 범위는 받고 I7에서 "알 수 없는 이름: yes" |
| `c42-json-vocabulary-twice` | 결정 162. `fixtures/c37/`의 `wallet.goethe`와 `bad_types.goethe`(둘 다 `vocabulary Wallet`)를 한 폴더에. "어휘 Wallet 이(가) 이 폴더의 파일 2개(bad_types.goethe, wallet.goethe)에 있습니다"(`vocabulary-twice`), 종료 코드 2 | 이름 차례로 `bad_types.goethe`를 말없이 골라 그 파일의 `type-limit` 여섯 |
| `c42-test-walk-edge` | 결정 163. `bound/`: `bound Machine.credit: up to 1000`, 늘 500을 더하는 구현. 무작위 실행 6000건, "범위의 끝  : Machine.credit 이(가) bound 1000 을(를) 넘은 걸음에서 무작위 실행 2000회를 끊었습니다", 통과. 1단계의 사부터 `Insert`의 행을 결정 169의 짝(`(machine.credit + 500) at most 3000`과 그 `not`)으로 나누고 갱신을 #1의 `does`로 옮김. 출력은 그대로 | bound를 넘어 걸어 무작위 실행 12000건(`tested 12003 cases`), 끊은 말이 없음 |
| `c42-audit-walk-edge` | 결정 163. 같은 자료로 `check`와 `test`를 한 뒤의 `audit`. 범위의 끝에 "Machine.credit: bound 1000 을(를) 넘은 걸음에서 test 의 무작위 실행 2000회를 끊음". 1단계의 사부터 같은 짝이라 "겹침·빈틈"에 `#1·#2: 구문으로(G와 not G)`, since에 `lifecycle #1 의 credit: 근거 guard` | 범위의 끝에 탐색의 줄만 있음 |
| `c42-one-of-twice` | 결정 167. `one_of_twice/`: 한 `one of` 안에 값을 두 번 적은 자리 넷(수 타입 `Pieces`의 `one of 0, 3, 3, 6`, 필드 `state : one of Idle, Collecting, Idle`, 열거 타입 `Phase is one of On, Off, On`, 정의 `phase_of`의 결과 타입 `one of Idle, Collecting, Collecting`)과 `Phase`의 `On`을 같이 쓰는 필드 `lamp : one of On, Dim`. "one of 의 값 … 을(를) 두 번 적었습니다"(`type-limit`, `vocab-head` 둘, `vocab-line`), 종료 코드 2. `lamp`는 받음 | 말없이 받아 통과. 필드 `state`는 닫힘 검사가 상태를 셋으로 셈("상태 3 × 수신 사건 2 = 6칸") |

### 평가 반복 3바퀴의 반영 (C-43)

`c43-`으로 시작하는 사례입니다. 소유자가 2026-12-06에 정한 평가 반복의 셋째 바퀴(`a4d00f9`)의 발견 가운데 검사기의 것(오류 2, 6, 7)과 C-37 라의 PR(PR #172)이 넘긴 멈춤 둘(가, 다), 제안 문서 13절과 17.2가 가리키게 된 예시 셋(오류 5)을 고정합니다. 발견과 처리는 `docs/reviews/2026-12-07-review-loop-3.md`에 있습니다. 고정 자료는 `fixtures/c43/`이고, `answer/`, `whenever_and.goethe`, `sum_number.goethe`는 `fixtures/c42/yesno/`의 자판기, `place_order_sum.goethe`와 `impl/`은 `prototype/`의 주문 접수에서 만들었고, `quiet/`는 아무 사건도 내보내지 않는 기능, `bell/`은 상태 필드도 바뀌는 필드도 없는 `reactions` 표와 사전이 아닌 `observe()`의 구현, `crossdiff/`는 같은 기능의 옛 꼴(`old/`)과 grammar: 2 판(`new/`)입니다. 예시 셋은 `docs/proposals/goethe-2-examples/`에 있습니다. 아래 표의 "고치기 전"은 이 작업을 고치기 전의 검사기(`b358722`)가 낸 것입니다. 같은 입력과 그 이웃(`does`의 `becomes yes`, 예·아니오 타입의 사건 값, `whenever`의 결과 쪽 `and`, `for every`와 `for some`의 `in`, 사건 대신 수나 빈 값을 내보내는 구현, 사전이 아닌 `observe()`)과 PR 앞의 독립 검토가 찾은 것(`yes since …`, `<목록 필드> of <모음>`, 예시의 `expect`, 옛 꼴에서 예전처럼 도는 이름 필드와 개체 하나, 견줄 것이 없는 걸음의 `observe()`, 꼴을 건너는 `diff`와 이전 예시를 새 진술에서 돌리는 `diff`, `diff`의 자체 검사와 `questions`의 예시, 정의 안의 자리, 구현 대조의 사전 값과 사전으로 낸 사건, 바뀌는 필드나 상태 필드만 있을 때의 `observe()`, 옛 꼴의 emits 칸의 `none`)을 `test_c43_review_fixes.py`(45개)가 시험으로 확인합니다. 그 가운데 그대로인 동작을 지키는 열넷은 고치기 전의 검사기에서도 통과합니다. 1단계의 사부터 옛 꼴의 이웃(모음이 아닌 것을 도는 식, emits 칸의 `none`, 옛 예시의 수)은 새 꼴이 읽을 때 잡는 오류(`expr-kind`, `row-form`)를 보고, 꼴을 건너는 `diff`의 옛 꼴은 `grammar-form`을 봅니다.

| 사례 | 고정 자료와 바꾼 곳 | 고치기 전 |
| --- | --- | --- |
| `c43-yesno-answer` | 오류 2. `answer/wallet.goethe`: `fixtures/c42/yesno/wallet.goethe`의 `entity Machine` 앞에 `type Answer is one of yes, no`. C-43에서는 통과였고, C-44부터 결정 196대로 그 줄(`wallet.goethe:11`)의 `vocab-head`(`enum-yesno`) 하나, 종료 코드 2 | 예·아니오 값의 오른쪽의 `yes`, `no`를 열거 `Answer`의 값으로 읽어 `wallet.goethe:38`, `vend.goethe:33`, `vend.goethe:37`이 `expr-kind`, 종료 코드 2 |
| `c43-json-emitted-none` | 오류 6. `quiet/toggle.goethe`: 아무 사건도 내보내지 않는 기능의 `emitted  : none`. "observes 의 emitted 에 적은 none 은(는) 사건 이름이 아닙니다. 내보내는 사건이 없으면 emitted 줄을 뺍니다"(`emitted-none`), 종료 코드 1 | "observes 의 송신 사건 none 을(를) 내보내는 행이 없습니다"(`unused-emitted`) |
| `c43-whenever-and` | 오류 7. `whenever_and.goethe`: I9를 `whenever (machine.lit equals no) and (machine.credit at most 3000): machine.credit equals 0`으로. "whenever 의 조건과 결과는 각각 한 칸임. and 로 이은 조건은 괄호를 한 겹 더 둘러 …"(`expr-syntax`), 종료 코드 2 | 같은 `expr-syntax`이고 까닭이 "':' 가 필요함"뿐 |
| `c43-sum-number` | 멈춤 가. `sum_number.goethe`: I10 `(sum of 1 for x in machine.credit) at least 0`. "machine.credit 은(는) 모음이 아닙니다. …"(`expr-kind`), 종료 코드 2 | 탐색 중에 Traceback(TypeError: 'int' object is not iterable), 종료 코드 1 |
| `c43-json-not-collection` | 멈춤 가(옛 꼴). `place_order_sum.goethe`: I9 `0 at most sum of 1 for x in stock.on_hand`. 탐색이 그 식을 평가할 때 "stock.on_hand: 값 3 은(는) 모음이 아니라서 돌 수 없습니다. …"(`not-collection`), 종료 코드 2. 1단계의 사부터 새 꼴의 주문 접수에 I11 `0 at most (sum of 1 for x in stock.on_hand)`를 더한 것이고, 읽을 때 "stock.on_hand 은(는) 모음이 아닙니다"(`expr-kind`, 63행). `not-collection`은 옛 꼴의 식에서만 났으므로 이 사례가 더는 그것을 보지 않음 | 내부 오류(TypeError), 종료 코드 3 |
| `c43-test-impl-list` | 멈춤 다. `impl/order_service_list.py`: `StockReserved`의 수량을 목록 `[qty]`로 내보내는 구현. 불일치 "emits PaymentRequested(o1), StockReserved(o1, A, [2]), StockReserved(o1, B, [1])", 종료 코드 1 | `impl.compare`의 Traceback(TypeError: unhashable type: 'list'), 종료 코드 1 |
| `c43-example-counter`, `c43-example-light`, `c43-example-dispenser` | 오류 5. `docs/proposals/goethe-2-examples/`의 카운터, 신호등, 번호표. 셋 모두 통과 | 그 파일이 없었음(카운터와 신호등은 `c37-table-counter`, `c37-table-light`의 시험 자료와 같음) |

### 기록 형식 2판과 구현 접점 (C-37 마)

goethe 2 1단계의 다섯째 단위(제안 문서 17.2의 마: 할 일 9)입니다. `monitor`가 기록 형식 2판의 줄 `{"v": 2, "seq": …, "t": …, "dir": …, "event": …, "args": {…}}`을 읽고(5절, 결정 125, 136), `test --impl`이 받은 사건의 값을 `handle(사건, 인스턴스, 이름=값)`으로 넣고 값을 싣는 사건을 끝의 `{이름: 값}` 사전으로 받습니다(`docs/guide-ai.md` §7). 그래서 라가 둔 `values-not-yet`을 거두었습니다. 옛 로그 꼴은 그대로 읽고, 사건의 값을 읽거나 싣는 기능(라가 `values-not-yet`으로 거절하던 기능)만 2판을 요구하므로 기존 사례의 판정은 그대로입니다. 바뀐 기대 출력은 하나입니다. 라의 `c37-table-json-values-not-yet`(같은 입력의 `values-not-yet`, 종료 코드 2)을 지우고, 같은 입력을 `c37-log-json-empty`(위반도 증거도 없음, 종료 코드 0)로 옮겼습니다. 고정 자료는 `fixtures/c37-log/`이고, `vend_watch.goethe`는 `vend_table.goethe`에 기한 `W1  within 10 seconds of Vended(machine): machine.credit less than price`를 더한 것, `vend_impl*.py`는 자판기의 구현 셋입니다. 그 폴더에는 `small.world`가 없어 playground의 조판 시험이 그 `.goethe`를 읽지 않습니다. 소유자가 이 단위의 남은 질문으로 두었던 설계 변경 3-4를 정해(결정 188), `monitor`는 범위의 `bound`를 넘은 로그를 끊지 않고 끝까지 대조하고 넘은 걸음의 수를 출력과 `audit`에 적습니다. 그 고정 자료는 `purse.goethe`(C-42의 `Wallet`에 받는 사건 `Insert`를 선언한 어휘), `vend_bound.goethe`(`Insert`마다 `credit`에 500을 더하고 기한 `W1`을 둔 기능), `bound_over.jsonl`(넘는 로그)과 `bound_under.jsonl`(넘지 않는 로그)이고, 범위는 C-42의 `fixtures/c42/bound/bound.world`(`bound Machine.credit: up to 1000`)입니다. `bound`를 넘지 않은 로그의 출력은 `--json`까지 그대로입니다. 소유자가 같은 날 이 단위의 남은 질문 일곱을 정한 결정 189~195는 이 단위의 동작을 그대로 두므로 기대 출력은 바뀌지 않았고, 결정 193의 로그 쪽(열거 값과 예·아니오 값은 이름만)을 지키는 단위 시험 하나와 결정 190의 로그 쪽(기능이 받지만 어휘에 선언이 없는 사건은 `undeclared`)을 지키는 단언 하나를 더했습니다(결정 190의 `check` 쪽 판정과 그에 걸리는 시험 자료의 이전은 사). 독립 검토가 찾은 것을 고친 고정 자료는 `pay.goethe`·`pay_table.goethe`·`pay.world`(여섯 열의 행이 대상 밖의 엔티티 인자를 가진 `Paid(machine, bank)`를 내보냄)와 `vend_noread.goethe`·`vend_noread_impl.py`(`Insert`가 `coin`을 싣지만 표가 읽지 않는, 값을 다루지 않는 기능과 그 예전 접점의 구현)입니다. 아래 표의 "고치기 전"은 이 단위를 고치기 전의 검사기(`28b36b7`)가 낸 것입니다.

| 사례 | 고정 자료와 바꾼 곳 | 고치기 전 |
| --- | --- | --- |
| `c37-log-monitor` | `vend_watch.goethe`와 `vend_ok.jsonl`(2판의 줄 일곱, `Insert`의 `coin`과 `ChangeGiven`의 `amount`). 통과하고 `W1`에 `monitored`를 기록 | `values-not-yet`(종료 코드 2) |
| `c37-log-json-violation` | `vend_bad.jsonl`: 둘째 `Insert`에 `ChangeGiven`의 `amount: 1000`을 냄. 진술에 없는 출력 `ChangeGiven(m1, amount: 1000)`과, `Insert(m1, coin: 1000)`에 빠진 출력 `ChangeGiven(m1, amount: 500)`, 종료 코드 1 | `values-not-yet` |
| `c37-log-json-value` | `vend_coin.jsonl`: `coin: 200`이 범위의 `values`가 여는 값(100, 500, 1000)이 아님. `log-syntax`의 `value`, 종료 코드 2 | `values-not-yet` |
| `c37-log-json-old-form` | `vend_old.jsonl`: 값을 다루는 기능의 옛 꼴 줄. `log-syntax`의 `need-v2`, 종료 코드 2(1단계의 사부터 `old`) | `values-not-yet` |
| `c37-log-json-item` | `pick_table.goethe`와 `pick_item.jsonl`: 목록의 항목을 인자로 싣는 `Reserved(order, line)`. `log-syntax`의 `out-params`(아직 읽지 않음, 남은 질문), 종료 코드 2(1단계의 사부터 항목을 필드의 사전으로 읽어 빠진 출력 `missing-output`, 종료 코드 1) | `values-not-yet` |
| `c37-log-json-empty` | 라의 `c37-table-json-values-not-yet`과 같은 입력(`vend_empty.jsonl`, 빈 로그). 위반도 증거도 없음, 종료 코드 0 | `values-not-yet` |
| `c37-log-light`, `c37-log-light-old` | 값이 없는 새 꼴 기능(신호등)의 2판 로그 `light_ok.jsonl`과 옛 꼴 로그 `light_old.jsonl`. 출력이 로그 이름 말고는 같음(1단계의 사부터 `c37-log-light-old`는 `log-syntax`의 `old`, 종료 코드 2) | 2판의 줄을 옛 꼴로 읽어 `log-syntax`의 `missing`(`light`), 옛 꼴은 같음 |
| `c37-log-audit` | `check`와 `monitor` 뒤의 `audit`. 2판의 로그를 다시 대조해 `W1`의 `monitored`를 다시 만듦. `unapproved`라서 종료 코드 1 | `values-not-yet`(준비 단계) 뒤라서 `W1` 미달 |
| `c37-test-impl-values` | `vend_impl.py`: `handle("Insert", "m1", coin=…)`을 받고 `("ChangeGiven", "m1", {"amount": …})`를 돌려줌. 전수 대조가 `coin`의 값마다 넣어 60건, 통과 | `values-not-yet` |
| `c37-test-impl-json-coin` | `vend_impl_coin.py`: `coin`을 읽지 않고 늘 500으로 셈. 시나리오 `[["Insert", "m1", {"coin": 100}]]`에서 상태가 다름, 종료 코드 1 | `values-not-yet` |
| `c37-test-impl-plain` | `vend_impl_plain.py`: 값을 이름 없이 자리로 실음(`("ChangeGiven", "m1", 100)`). 불일치 "emits ChangeGiven(m1, 100)", 진술은 `ChangeGiven(m1, amount: 100)` | `values-not-yet` |
| `c37-log-bound` | `vend_bound.goethe`와 `bound_over.jsonl`(2판의 `Insert` 넷. `credit`이 500, 1000, 1500, 2000). 끊지 않고 끝까지 대조해 통과하고, 머리줄 다음에 "bound 를 넘은 걸음 2개를 진술과 대조함"(결정 188) | 2판의 줄을 옛 꼴로 읽어 `log-syntax`의 `missing`(`machine`). 같은 걸음의 옛 꼴 로그는 통과하고 그 줄이 없음 |
| `c37-log-json-bound` | 같은 입력의 `--json`. 넘은 걸음이 있어 키 `beyond_bound`(2)가 있음 | `missing` |
| `c37-log-audit-bound` | `check`와 `monitor` 뒤의 `audit`. 범위의 끝에 탐색이 끊은 곳과 함께 "bound_over.jsonl: bound 를 넘은 걸음 2개를 진술과 대조함". `unapproved`라서 종료 코드 1 | 준비 단계의 `monitor`가 `missing`이라 `W1` 미달, 그 줄이 없음 |

`test_c37_log.py`가 단위 시험입니다(49개). 2판의 로그가 통과하고 증거를 쌓는지와 위반의 글에 값을 이름으로 적는지, 빈 로그, 두 꼴을 같게 읽는지(`Monitor`), 2판의 꼴과 그 까닭마다의 `log-syntax`(`Syntax`. `v`, 빠진 키와 남는 키, `seq`와 그 차례, `t`와 그 차례, `dir`, `event`, `args`, 두 꼴을 섞음, 값을 다루는 기능의 옛 꼴, 옛 꼴의 기능의 2판, 어휘에 없는 받는 사건(기능이 받는 사건이어도, 결정 190), `args`의 키, 인스턴스의 이름, 범위에 없는 인스턴스는 `unknown-order`, 수에 넣은 글·예·아니오 값·실수·null, 범위가 열지 않는 값, 내보낸 사건의 키와 값의 꼴, 열거 값과 예·아니오 값은 이름만(결정 193), 목록의 항목, 어휘에 없는 내보낸 사건은 진술에 없는 출력, 4300자리의 `seq` 다음의 차례, 꼴이 틀린 값은 쓴 그대로의 JSON), 구현 대조(`Implementation`. 값을 넣고 받음, 읽는 값의 모든 값을 넣어 봄, 자리로 실은 값, 표가 읽지 않는 예·아니오 값도 모든 조합을 넣어 봄, 불일치의 시나리오에 값, 값을 받지 않는 옛 접점의 구현은 예외로 불일치, 실수와 예·아니오 값은 수와 같지 않음, 값을 다루지 않는 기능은 예전 접점과 예전 건수, 값의 이름이 `event`여도 위치 전용(`/`)으로 받으면 통과, 글로 돌려준 수는 따옴표로 적음), 진술이 대상만 정한 출력(`SubjectOnlyOutputs`. 7열 행이 내보내는 어휘에 없는 사건과 여섯 열의 행이 내보내는 `Paid(m1, b1)`을 2판의 로그에서 사건과 대상으로 견줌, 7열 행이 정한 값은 그대로 견줌, `if broken`의 경보 `Beep(machine, loud: yes or no)`를 구현이 값을 싣거나 싣지 않고 돌려주어도 맞고 꼴이 틀린 값과 선언에 없는 인자는 어긋남, 선언에 다른 인자도 값도 없는 `Vended(machine)`에 구현이 더 실으면 어긋남, 2판이 읽지 않는 사건(목록의 항목을 싣는 `Reserved(order, line)`, 첫 엔티티 인자가 대상이 아닌 `Owed(bank, order)`)을 `if broken`이 내보내면 구현은 `(사건, 인스턴스)` 그대로, 구현의 출력을 견주는 법), "v" 키가 있는 옛 꼴의 로그(`OldFormLogs`. 대상이 `V`인 기능, 덧붙인 키 `v`, 목록 항목의 필드 `v`가 고치기 전과 같은 결과. 값을 다루는 기능은 대상이 `V`, `Seq`, `T`, `Event`여도 2판의 줄을 2판으로 읽음), `bound`를 넘은 로그(`BeyondBound`. 결정 188. 끊지 않고 넘은 걸음 둘을 셈, 넘지 않으면 키와 줄이 없음, 넘은 뒤의 빠진 출력도 위반이고 넘은 걸음을 셈, 옛 꼴의 로그도 셈, 옛 꼴의 기능에는 키가 없음, `audit`의 범위의 끝과 `reliance.log_edges`)를 봅니다. 지금 출력을 지키는 다섯(옛 꼴의 기능에 키가 없음, 값을 다루지 않는 기능의 예전 접점, `OldFormLogs`의 옛 꼴의 로그 셋)을 빼고 마흔넷이 고치기 전의 검사기(`28b36b7`)에서 실패합니다. 그 가운데 결정 193을 적으며 더한 `Syntax.test_word_values_are_names`는 지금 동작을 지키는 시험이라 결정 189~195를 넣기 전의 이 단위의 검사기(`c746ff1`)에서는 통과합니다(결정 190을 적으며 `Syntax.test_received_events`에 더한 단언도 그렇습니다). 독립 검토로 더한 열셋 가운데 열하나는 그 검토 전의 이 단위의 검사기(`a59ec6b`)에서 실패합니다(위치 전용 인자를 보는 하나와 7열 행이 정한 값을 그대로 견주는 하나는 통과). 두 번째 독립 검토로 더한 둘(선언에 없는 인자를 실은 `Vended`, 대상의 이름이 2판의 키인 값을 다루는 기능)과 고친 둘(경보의 선언에 없는 인자, 구현의 출력을 견주는 법의 선언된 꼴)은 그 검토 전의 이 단위의 검사기(`ae236f8`)에서 실패합니다. 세 번째 독립 검토로 더한 하나(2판이 읽지 않는 사건을 내보내는 경보)와 고친 하나(구현의 출력을 견주는 법의 빠진 인자와 대상이 아닌 첫 인자)는 그 검토 전의 이 단위의 검사기(`2bc1300`)에서 실패합니다. `BeyondBound`의 넷은 결정 188을 넣기 전의 이 단위의 검사기에서도 실패합니다(넘지 않은 로그와 옛 꼴의 기능을 보는 둘은 통과).

### 평가 반복 4바퀴의 반영 (C-44)

`c44-`로 시작하는 사례입니다. 소유자가 2026-12-06에 정한 평가 반복의 넷째 바퀴(`28b36b7`)의 발견 가운데 검사기의 것(오류 1, 2, 3)과, 소유자가 2026-12-08에 정한 것 가운데 판정을 바꾸는 셋(결정 196, 199, 200)과 함께 실린 PR #173의 권고(결정 202), 제안 문서 13절과 17.2가 가리키는 예시에 더한 셋(예제 19~21)을 고정합니다. 발견과 처리는 `docs/reviews/2026-12-08-review-loop-4.md`에 있습니다. 고정 자료는 `fixtures/c44/`이고, `define_yes/`, `division/`, `failing/`, `unevaluated/`, `enum_yesno/`, `effect_name/`, `pairs/`는 `fixtures/c42/yesno/`의 자판기, `failing_old/`는 `prototype/`의 주문 접수에서 만들었고, `per_line/`은 `fixtures/c37/`의 어휘 `Pantry`를 쓰는 6칸 행의 새 꼴 기능(단위 시험만 씀), `seat/`은 결정 200이 확인할 꼴로 든 좌석 예약, `impl/`은 장바구니 예시의 구현(`cart_impl.py`)과 5개를 넘는 담기를 거절하지 않는 구현(`cart_impl_buggy.py`)입니다. 예시 셋은 `docs/proposals/goethe-2-examples/`의 `lift/`, `basket/`, `roll/`에 있습니다. 아래 표의 "고치기 전"은 이 작업을 고치기 전의 검사기(`5a6f66d`)가 낸 것입니다.

| 사례 | 고정 자료와 바꾼 곳 | 고치기 전 |
| --- | --- | --- |
| `c44-define-yes` | 오류 1. `define_yes/`: 어휘 끝에 `define on2(machine) : yes or no` / `is no`, 기능의 I8을 `for every machine in machines: on2(machine: machine) equals yes`로. "no 은(는) 조건이 아닙니다"(`expr-kind`), 종료 코드 2 | 받아서 `no`도 참으로 평가해 I8이 통과, 종료 코드 0 |
| `c44-division-rounding` | 오류 2. `division/wallet.goethe`: `Won`의 위 한계를 5400, `Pieces`의 위 한계를 10으로. 정의 `coins`의 `5400 / 500`을 내림하면 10이라 통과 | "정의 coins: … since 근거가 없습니다(식의 범위 0~11)", 종료 코드 1 |
| `c44-questions-conflict` | 오류 3. `failing/vend.goethe`: 끝에 `E2  trace: Insert(m1)` / `expect: m1.credit equals 9999`. `questions`가 변이를 만들지 않고 "충돌  E2 …", 종료 코드 1 | 변이마다 E2를 "이미 답한" 근거로 세어 "사람이 답해야 하는 질문 0개", 종료 코드 0 |
| `c44-questions-unevaluated` | 오류 3. `unevaluated/vend.goethe`: E2의 `expect`가 없는 인스턴스를 읽는 `coins(machine: m9) equals 0`. 위와 같이 충돌, 종료 코드 1. 1단계의 사부터는 `check`처럼 읽을 때의 오류(`example-expect`, 결정 213), 종료 코드 2 | 위와 같음 |
| `c44-questions-conflict-old` | 오류 3(옛 꼴). `failing_old/place_order.goethe`: 끝에 `E9  trace: Submit(o1)` / `expect: o1.state equals Paid`. 충돌, 종료 코드 1. 1단계의 사부터 고정 자료는 새 꼴의 주문 접수(이름은 그대로) | 질문 0개, 종료 코드 0 |
| `c44-enum-yesno` | 결정 196. `enum_yesno/`: 열거 값의 이름 `yes`, `no`를 이름 붙은 열거 타입(11행), `one of`를 바로 적은 필드(19행), 정의의 결과 타입(42행)에. `vocab-head` 둘과 `vocab-line` 하나(조각 `enum-yesno`), 종료 코드 2 | 통과, 종료 코드 0 |
| `c44-guard-pairs` | 결정 199. `pairs/`: `Refund`의 두 칸을 `machine.lit equals yes`와 `equals no`(#3, #4), `machine.mode equals Cash`와 `is not Cash`(#5, #6)로 나눔. 범위의 `m2`가 `lit no, mode Card`라 여섯 행이 모두 쓰임. 통과 | 두 칸 모두 "조건 확인 필요"(`guard-pair`), 종료 코드 1 |
| `c44-audit-pairs` | 결정 199의 3. 같은 `pairs/`의 `audit`. "겹침·빈틈"에 `#3·#4: 구문으로(X equals yes와 X equals no)`, `#5·#6: 구문으로(A equals V와 A is not V)`. 장부가 없어 요구 증거 미달, 종료 코드 1 | 셋 모두 `구문으로(G와 not G)` |
| `c44-enum-subset` | 결정 200. `seat/`: 받은 값 `customer : Customer`(`Alice, Bob`)를 `holder : Holder`(`Nobody, Alice, Bob`)에 담고(#1) 견줌(#3, #4). 통과 | 담기가 `update`, 견주기 둘이 `enum-types`, 종료 코드 2 |
| `c44-effect-unknown-name` | 결정 202. `effect_name/wallet.goethe`: 기능이 내보내지 않는 사건 `Spare`의 효과 `machine credit increases by bogus`. "알 수 없는 이름: bogus"(41행), 종료 코드 2. 1단계의 사부터 효과의 대상은 `machine.credit`이고 43행 | 그 효과를 셀 일이 없어 통과, 종료 코드 0 |
| `c44-example-lift`, `c44-example-basket`, `c44-example-roll` | 예제 19~21. `docs/proposals/goethe-2-examples/`의 엘리베이터, 장바구니, 출석. 셋 모두 통과(엘리베이터는 `Arrived`와 `Departed`의 횟수가 상한 3에서 포화했다는 주의 둘) | 그 파일이 없었음(같은 파일을 넣으면 같은 출력) |
| `c44-example-basket-impl` | 장바구니를 `impl/cart_impl.py`와 대조. 120030건, 통과 | 그 파일이 없었음(같은 출력) |
| `c44-example-basket-impl-buggy` | `impl/cart_impl_buggy.py`: 5개를 넘는 담기를 거절하지 않고 5개로 자름. 가장 짧은 반례 `Add(c1, amount: 2)` 셋, 종료 코드 1 | 그 파일이 없었음(같은 출력) |

`test_c44_review_fixes.py`가 단위 시험입니다(31개). 오류 1의 맨 `yes`·`no`와 근거를 붙인 `no since I1`, 견준 `yes or no` 필드(`DefineYesTest`), 오류 2의 내림과 반올림 방향마다의 끝점(`DivisionIntervalTest`. `toward zero`, `half up`, `half even`, 올림하면 넘는 `up`과 내림해도 넘는 한계, 아래 끝), 오류 3의 새 꼴과 옛 꼴의 충돌과 `check`를 통과하는 진술이 그대로 변이를 만들고 종료 코드 0인 것(`QuestionsConflictTest`. 출력째 그대로인 것은 기존의 `questions` 적합성 사례가 지킴), 결정 196의 세 자리와 다른 이름(`Yes`, `No`), 옛 꼴(`EnumYesNoTest`), 결정 199의 두 짝과 짝이 아닌 꼴(쪽을 바꾼 비교, 조건이 없는 `any` 행, 오른쪽이 정의의 호출인 두 `equals` 따위)과 옛 꼴(`GuardPairsTest`), 결정 200의 담기(`becomes`와 내보내는 값)와 견주기, 담지 못하는 쪽, 겹치지 않는 열거, 일부만 겹치는 열거(`EnumSubsetTest`. 결정 200의 4, 204), 결정 202의 쓰이는 사건(읽을 때 걸려 닫힘 검사에 닿지 않음)과 쓰이지 않는 사건, 받는 이름(6칸 행이 `X per line`으로 내보내는 사건의 `line` 포함. 어느 행도 `per line`으로 내보내지 않는 사건의 `line`은 인자 이름이 아니면 `unknown-name`), 옛 꼴(`EffectNamesTest`), 오류 4와 6의 글(`DocsTest`)을 봅니다. 그대로인 동작을 지키는 열둘을 빼고 열아홉이 고치기 전의 검사기(`5a6f66d`)에서 실패합니다. `any` 행과 6칸 행의 `line`, `no since I1`은 독립 검토가 이 PR의 초안에서 찾은 고침의 잘못(내부 오류, 받던 진술을 막음, 막지 못함)이라, 앞의 둘은 고치기 전과 같은 판정을 지킵니다. 나눗셈의 아래 끝, 내보내는 값에 담기, 쓰이는 사건이 닫힘 검사 전에 걸리는 것은 두 번째 독립 검토가 시험이 비었다고 찾은 것이고, 오른쪽이 호출인 두 `equals`는 그 고침을 검증하며 찾은 내부 오류(고치기 전과 같은 `guard-pair`를 지킴)입니다. 결정 196과 200, 202로 기존 시험 셋을 고쳤습니다. `test_c43_review_fixes.py`의 `YesNoBesideAnswerTest`는 `type Answer is one of yes, no`를 더한 사본이 이제 그 줄의 오류이므로 그것을 보고, 나머지 이웃(`becomes yes`, 사건 값, `yes since …`)은 `Answer` 없이 봅니다. `test_c37_answers.py`의 `EnumTypes.test_typed_sides_need_a_common_value`는 일부만 겹치는 열거를 받고 겹치지 않는 열거만 막는 것을, `test_c37_tables.py`의 `Updates.test_an_effect_does_not_see_the_names_of_the_row`는 행의 이름을 쓴 효과가 읽을 때 `unknown-name`인 것을 봅니다. 1단계의 사부터 `test_c44_review_fixes.py`의 옛 꼴을 보던 시험은 옛 꼴이 `grammar-form`인 것을 보고, `EffectNamesTest`는 받는 사건을 선언한 새 꼴의 어휘에서 내보내지 않는 사건 `Spare`의 효과로 보며, 6칸 행은 이제 `row-form`이라 `line`을 묶는 자리가 없습니다.

### 이전 도구 (C-37 바)

goethe 2 1단계의 여섯째 단위(제안 문서 17.2의 바: 할 일 10)입니다. 이전 도구 `tools/migrate_stage1.py`와 그 시험만 들였고, 저장소의 파일에는 돌리지 않았으므로 적합성 사례와 기존 파일의 판정은 그대로입니다. 고정 자료는 `fixtures/c37-migrate/`이고, 옛 꼴의 어휘 `shop.goethe`(소수가 없는 `decimal`, 위 한계가 없는 수 타입, `since` 줄이 따로 선 정의, 대상 자신의 필드와 다른 엔티티의 필드를 바꾸는 효과, `per line`으로 내보내는 사건), 기능 `take.goethe`(6칸 행, `always`, 정의 호출의 위치 인자, 괄호 없는 비교와 `and`, 받는 사건 `Submit`·`Pay`의 선언 없음), 범위 `small.world`, 옛 꼴의 로그 둘(`log_ok.jsonl`, 줄마다 내보낸 사건을 실은 `log_lines.jsonl`)입니다. `expected/`는 도구가 내야 할 꼴이고, 사람이 정할 위 한계를 넣지 않았으므로 그대로는 새 꼴의 검사기를 통과하지 않습니다(시험이 위 한계를 채운 사본으로 읽어 봄).

`test_c37_migrate.py`가 단위 시험입니다(88개). 옮긴 글이 `expected/`와 글자까지 같은지, 원본을 고치지 않는지, 미리 보기는 아무것도 쓰지 않는지, `--out`이 원본을 가리키면 멈추는지, 원본은 옛 꼴로 그대로 읽히고 옮긴 글은 위 한계만 채우면 새 꼴로 읽히는지(`OutputTest`), 사람이 정할 새 값과 초안(위 한계, 범위의 `bound` 줄), 기계적으로 더한 받는 사건의 선언, 사람에게 넘긴 곳, 파일마다의 상태, 새 꼴의 검사기와 로그 감시로 읽어 본 결과(`ReportTest`), 승인 기록을 옮기지 않고 `approved:` 줄을 그대로 두는지, 이미 새 꼴인 폴더와 옛 꼴로 읽히지 않는 어휘(`SafetyTest`), 대상이 여럿인 사건 인자, `per line`의 항목을 싣지 못하는 사건, 소수가 있는 `decimal`, 목록 필드의 제약, 받는 사건의 효과를 넘기는지(`HandOverTest`), 식의 바꿈(`ExprTest`), `prototype/`의 미리 보기(`CorpusTest`)를 봅니다.

`ReviewFixTest`(23개)는 독립 검토가 찾은 곳입니다. 입력은 모두 옛 꼴의 검사를 통과합니다. 뺄셈과 한 행에서 같은 필드를 더하고 빼는 효과를 뜻이 바뀔 수 있는 곳으로 적는지(결정 110), `sum of … where`의 조건에 새 꼴이 받지 않는 꼴을 넘기는지(결정 120), `does`로 옮긴 양의 `since guard`가 양 전체에 붙는지, `if broken`만 내보내는 사건의 효과와 옮기지 못한 효과·행을 원래 글로 두는지, 받는 사건의 선언이 내보내는 기능의 대상도 보는지, 한 행이 같은 필드를 두 번 바꾸게 되면 넘기는지, 효과 안의 `line`을 바꾸는지, 내보내는 기능이 없는 사건의 `(changes)`, 위 한계의 초안이 `step`의 눈금에 있는지, 새 꼴이 받지 않는 범위의 값을 넘기는지, 처음 값을 보고에 적고 검증 사본에만 채우는지(옮긴 어휘가 새 꼴로 읽히지 않을 때와 적지 않은 0이 새 타입의 값이 아닐 때 포함), 선언한 인자를 다 싣지 못하는 로그의 줄과 `"v"` 키가 있는 옛 꼴의 줄과 `event`가 글이 아닌 줄을 넘기는지, `--out`이 원본을 가리키는 심볼릭 링크나 파일이면 멈추는지, 파일 인자는 그 파일이 든 폴더 하나만 옮기는지를 봅니다. 그 가운데 22개는 검토 전의 도구(`6e736ed`)에서 실패하고, 내보내는 기능이 없는 사건의 `(changes)`는 그때도 맞았던 동작을 지킵니다.

`SecondReviewTest`(12개)는 첫 검토를 고친 뒤의 두 번째 검토가 찾은 곳입니다. 조건 없는 행(`always`였던 `any`)이 내보내는 효과와 그 행의 `does`로 옮긴 효과, `since` 근거가 없는 정의를 옮기기 전과 뒤의 닫힘 검사로 견주어 뜻이 바뀔 수 있는 곳으로 적는지(결정 169), 원본 파일이 링크로 `--out` 안을 가리키거나 `--out`에 원본의 하드 링크가 있으면 멈추는지, 파일 인자가 링크여도 `--out` 밖에 쓰지 않는지, 옮긴 어휘가 새 꼴로 읽히지 않을 때도 열거와 수 필드의 처음 값을 적는지, `small.world` 없이 범위가 여럿이면 로그를 범위마다 견주는지, 대상의 소문자 이름이 기록 형식 2판의 키와 같은 로그와 새 꼴의 로그 감시가 읽지 못하는 옮긴 로그를 넘기는지, 로그를 견줄 사본에 승인 기록을 두지 않는지를 봅니다. 그 11개는 첫 검토를 고친 도구(`c8004e2`)에서 실패합니다. 나머지 하나는 세 번째 검토가 고친 곳으로, 옛 꼴의 감시도 같은 범위에서 읽지 못하는 로그(범위에 없는 인스턴스)를 옮긴 탓으로 넘기지 않고 검증의 오류로 적는지를 봅니다(옛 꼴은 읽는데 새 꼴이 읽지 못하는 로그를 넘기는 시험은 새 꼴의 감시만 읽지 못하게 흉내 냄). 받는 사건의 선언을 넘길 때 받는 기능의 `received` 줄을 가리키는지는 `ReviewFixTest`의 해당 시험이 봅니다.

`ThirdReviewTest`(11개)는 둘째 검토를 고친 뒤의 세 번째 검토가 찾은 곳입니다. 옛 꼴이 읽지 않던 타입 줄의 한계(결정 140)와 결과 타입의 아래 한계가 0보다 큰 뺄셈 정의를 뜻이 바뀔 수 있는 곳으로 적는지, 범위의 줄 하나만 새 꼴이 받지 않을 때도 닫힘 검사를 견주는지와 옮긴 어휘가 새 꼴로 읽히지 않을 때 조건 없는 행을 글로 찾아 적는지(결정 169), 옛 꼴에도 있던 정의의 문제가 옮긴 뒤에만 나는 다른 정의의 문제를 가리지 않는지, 한 폴더에 어휘가 둘일 때 범위가 없는 기능이 다른 어휘의 `small.world`를 집지 않는지, 이름 붙은 예·아니오 타입의 처음 값, 주석이 붙은 `received` 줄, 링크 뒤의 `..`가 든 파일 인자, `--out`에서 묶음 밖의 파일로 이어진 하드 링크(그 파일을 바꾸지 않음), 다른 이름으로 `--out` 안에 있는 원본의 폴더(바인드 마운트. 장치와 아이노드의 열쇠를 바꿔 끼워 흉내 냄)를 봅니다. 모두 둘째 검토를 고친 도구(`bd1db0d`)에서 실패합니다.

`FourthReviewTest`(9개)는 셋째 검토를 고친 뒤의 네 번째 검토가 찾은 곳과 그 반박자가 권한 손질입니다. 쓴 파일의 권한이 보통으로 쓴 파일과 같고(폴더의 기본 ACL을 달 수 있으면 달아 봄) 이미 있던 파일의 권한을 잇는지, `--out`에 쓰다 실패하면 종료 코드 2와 쓴 파일을 적는지(쓰기를 실패하게 흉내 냄), 둘 다 읽지 못하는 로그라도 새 꼴이 옛 꼴이 읽은 줄에서 멈추면 넘기는지, 둘 다 같은 줄에서 멈추면 그 앞의 줄로 판정을 견주는지(빈 줄이 든 로그), 범위가 여럿이면 옛 꼴과 새 꼴이 모두 읽는 범위가 있는 로그를 읽힌 것으로 보는지, 다른 범위의 줄만 새 꼴이 받지 않을 때 함께 읽히는 범위로 로그를 견주는지, 타입 줄의 주의가 `one of`의 값을 모두 적고 음수인 아래 한계를 밝히는지, 정의의 결과 타입의 아래 한계를 글자로 0이라 읽지 않는지(`one of`, 소수), 낱말 사이에 빈칸이 더 있는 예·아니오 타입의 처음 값을 봅니다. 모두 셋째 검토를 고친 도구(`e10750b`)에서 실패합니다.

`FifthReviewTest`(5개)는 넷째 검토를 고친 뒤의 다섯 번째 검토가 찾은 곳과 그 반박자가 남긴 것 가운데 들인 것입니다. 옛 꼴의 감시가 로그의 줄이 아닌 곳(어휘의 재고. 감시는 범위의 재고를 보지 않으므로 옛 꼴의 `check`가 막는 범위로도 돎)에서 멈춰도 새 꼴이 멈춘 줄을 옛 꼴이 읽었으면 넘기는지, `small.world`가 있어도 함께 읽히는 범위마다 로그를 견주는지, 이미 있던 파일의 소유자와 접근 ACL을 잇는지, `--out`에 다 쓰지 못하면 보고의 머리와 JSON의 `write_error`가 그것을 적는지, 타입 줄의 주의가 그 타입의 음수 값만 적는지(`one of`, 음수인 위 한계와 `step`)를 봅니다. 모두 넷째 검토를 고친 도구(`97b939e`)에서 실패합니다.

`SixthReviewTest`(5개)는 다섯째 검토를 고친 뒤의 여섯 번째 검토가 찾은 곳입니다. 옛 꼴의 감시가 로그의 줄이 아닌 곳에서 멈추고 기한이 새 꼴이 멈춘 줄의 때와 같아도(로그의 끝의 기한 검사는 기한과 같은 때도 봄) 옛 꼴이 그 줄을 읽었으면 넘기는지, 한 범위에서 옛 꼴의 감시가 예외로 멈춰도(기한 검사의 음수 뺄셈) 묶음을 옮기고 그 범위를 견주지 못했다고 적는지, 두 감시가 모두 로그의 줄이 아닌 곳에서 멈출 때 돌리지 않은 짧은 로그를 말하지 않는지, ACL이 없던 파일이 폴더의 기본 ACL을 받지 않는지, 소유자를 바꾸지 못해도 그룹은 잇는지를 봅니다. 모두 다섯째 검토를 고친 도구(`3992837`)에서 실패합니다.

도구가 새 파일이므로 모두 고치기 전의 저장소(`4310344`)에서 실패합니다.

### 평가 반복 5바퀴의 반영 (C-46)

`c46-`으로 시작하는 사례입니다. 소유자가 2026-12-06에 정한 평가 반복의 다섯째 바퀴(`ae7ba55`)의 발견 가운데 검사기의 것(오류 1, 꼴이 어긋난 증거 장부)과, 소유자가 2026-12-09에 값을 확인한 예시 넷(예제 23, 24, 25, 12)을 고정합니다. 문서 쪽은 C-45가 맡았습니다. 발견과 처리는 `docs/reviews/2026-12-09-review-loop-5.md`에 있습니다. 고정 자료는 `fixtures/c46/`의 장부 여섯입니다. `entry/`와 `items/`는 평가가 적은 꼴 그대로이고, `tested-impl/`과 `monitored-logs/`는 `prototype/`의 주문 접수에 `check`, `test --impl order_service.py --walks 100`, `monitor log_ok.jsonl`을 돌려 쓴 장부에서 한 곳만 바꿨으며, `new-entry/`는 `fixtures/c37-log/`의 새 꼴 기능 `VendWatch`의 항목을 수로 둔 것이며, `stale-item/`은 `spec_hash`가 낡은 주문 접수의 항목에서 문장의 증거를 글로 둔 것입니다(독립 검토가 찾은 짝). 예시 넷은 `docs/proposals/goethe-2-examples/`의 `gate/`, `parking/`, `climate/`, `theater/`에 있습니다. 아래 표의 "고치기 전"은 이 작업을 고치기 전의 검사기(`021c657`)가 낸 것입니다.

| 사례 | 고정 자료와 바꾼 곳 | 고치기 전 |
| --- | --- | --- |
| `c46-ledger-entry` | 오류 1의 꼴 1. `entry/`: `{"PlaceOrder": 5}`. `check`가 "증거 장부 … 을(를) 읽지 못했습니다: 기능 PlaceOrder 의 항목은 사전이어야 합니다"(`ledger-syntax`), 종료 코드 2 | Traceback(`AttributeError: 'int' object has no attribute 'get'`), 종료 코드 1 |
| `c46-ledger-items` | 오류 1의 꼴 2. `items/`: `items`가 수. `audit`가 "… items 는 문장의 이름을 열쇠로 하는 사전이어야 합니다", 종료 코드 2 | Traceback(`AttributeError: … 'values'`), 종료 코드 1 |
| `c46-ledger-tested-impl` | 오류 1의 꼴 3. `tested-impl/`: `tested_impl`의 `path`가 목록. `audit`가 "… tested_impl 은 글 path 와 hash 를 가진 사전이어야 합니다", 종료 코드 2 | Traceback(`TypeError: join() argument must be str, …`), 종료 코드 1 |
| `c46-ledger-monitored-logs` | 오류 1의 꼴 4. `monitored-logs/`: `monitored_logs`의 항목이 글. `audit`가 "… monitored_logs 는 로그마다 글 path 를 가진 사전을 두는 사전이어야 합니다", 종료 코드 2 | 멈추지 않음. 감사가 그 기록을 거르고 `monitored`를 무효로 판정해 "요구 증거 미달 2건", 종료 코드 1 |
| `c46-ledger-new-form` | 오류 1의 꼴 1(새 꼴). `new-entry/`: `{"VendWatch": 5}`. `test --impl`이 구현과 대조한 뒤 장부를 쓰기 전에 `ledger-syntax`, 종료 코드 2 | Traceback(`AttributeError: … 'get'`), 종료 코드 1 |
| `c46-ledger-stale-item` | `stale-item/`: `spec_hash`가 낡은 항목의 `items`에서 문장 `lifecycle`의 증거가 글. `check`가 "… items 에서 문장 'lifecycle' 의 증거는 증거의 종류를 열쇠로 하는 사전이어야 합니다", 종료 코드 2. 장부에서 읽은 문장의 이름은 따옴표로 적음 | 낡은 항목을 새 기록으로 바꿔 통과, 종료 코드 0 |
| `c46-example-gate`, `c46-example-parking`, `c46-example-climate`, `c46-example-theater` | 예제 23, 24, 25, 12. 회전문(상태 19개, 전이 57개. `Opened`와 `Passed`의 횟수가 상한 3에서 포화했다는 주의 둘), 주차장(4개, 8개), 온도 조절기(51개, 612개. `HeaterOff`와 `HeaterOn`의 포화 주의 둘), 좌석 예약(25개, 300개). 넷 모두 통과 | 그 파일이 없었음(같은 파일을 넣으면 같은 출력) |

기대 출력이 바뀐 기존 사례는 `c03-json-ledger-syntax` 하나입니다. 진단의 글은 그대로이고, `params`에 `reason`("JSON 이 아닙니다")이 더해졌습니다.

`test_c46_review_fixes.py`가 단위 시험입니다(11개). 평가가 적은 네 꼴을 옛 꼴과 새 꼴에서 네 명령(`check`, `test --impl`, `monitor`, `audit`)으로 돌려 모두 `ledger-syntax` 하나, 종료 코드 2이고 장부가 그대로인지와 지시의 첫 재현의 글(`EvaluationShapesTest`), 바른 장부의 기능 항목 안의 자리마다 값을 지우거나 다른 종류의 값(수, 글, 목록, 빈 사전, `null`, `true`)으로 바꾼 변이에서 어느 명령도 멈추지 않고, 꼴을 보는 자리가 어긋나면 그 조각의 `ledger-syntax`이며, 꼴을 보지 않는 자리(증거의 글, `spec_hash`, `checked_run`, `tested_impl`의 실행 인자. C-47부터 실행 인자는 정수가 아니면 조각 `tested_run`의 `ledger-syntax`)는 `ledger-syntax`가 아니고 감사가 고치기 전처럼 그 증거를 무효로 하는지(`ledger-stale`, `checked-void`, `tested-void`, `monitored-void`, 요구 증거 미달)(`MutationSweepTest`. 증거 하나를 지운 변이는 그 증거를 요구하는지에 달려 감사의 진단은 보지 않음. 장부를 쓰는 세 명령은 같은 `ledger_record`를 거치므로 모든 변이는 `monitor`로, `check`와 `test`는 조각마다 처음 변이로 돌리고, 옛 꼴의 `audit`는 꼴을 보지 않는 자리마다 처음 변이로만 돌림), `spec_hash`가 낡은 항목도 안의 꼴이 어긋나면 네 명령 모두 `ledger-syntax`이고 꼴이 맞는 낡은 항목은 지금처럼 `ledger-stale`이며 `check`가 새 기록으로 바꾸는지(`StaleEntryTest`), 처리하지 않는 기능의 항목은 읽지 않는 것과 실행 인자가 없는 손으로 쓴 장부(`c20-ledger-hand`)는 지금처럼 `tested`를 무효로 판정하는 것, 폴더를 가리키는 `tested_impl`의 `path`(빈 글, `.`, `..`)가 "구현 … 을(를) 찾을 수 없습니다"인 것(`UnreadPlacesTest`), JSON이 아닌 장부와 맨 위가 사전이 아닌 장부의 글, 줄바꿈이 든 문장의 이름도 따옴표로 적어 오류가 한 줄인 것(`MessageTest`)을 봅니다. 그대로인 동작을 지키는 셋(꼴이 맞는 낡은 항목, 처리하지 않는 기능의 항목, 손으로 쓴 장부)과 변이가 모든 조각과 감사의 진단을 지나는지 보는 하나를 빼고 일곱이 고치기 전의 검사기(`021c657`)에서 실패합니다. 폴더를 가리키는 `path`는 변이를 값의 수준까지 넓혀 본 실험에서 찾은 이웃입니다(고치기 전에는 `audit`가 `IsADirectoryError`로 멈춤).

### 평가 반복 6바퀴의 반영 (C-47)

`c47-`으로 시작하는 사례입니다. 소유자가 2026-12-06에 정한 평가 반복의 여섯째 바퀴(`4519dd2`)의 발견 가운데 증거 장부의 것(오류 2, 오류 3, 오류 4의 꼴이 틀린 값)을 고정합니다. 발견과 처리는 `docs/reviews/2026-12-11-review-loop-6.md`에 있습니다. 고정 자료는 `fixtures/c47/`에 있습니다. `folder/note.txt`는 장부 자리를 폴더로 만들려고 그 안에 놓는 파일입니다(사례의 `inputs`가 `.goethe-evidence.json/note.txt`에 놓음). `tested-run/`은 `fixtures/c46/tested-impl/`의 장부에서 `tested_impl`의 `path`를 글로 되돌리고 `walks`를 글 `"3000000"`으로 바꾼 것입니다. `rewrite-deep/`은 `tested-run/`의 장부에서 `walks`를 수 20으로 두고, 처리하지 않는 기능 `Other`의 항목 `I1`에 1100겹으로 겹친 빈 목록을 더한 것입니다(지시의 재현과 같은 꼴). 아래 표의 "고치기 전"은 이 작업을 고치기 전의 검사기(`4519dd2`)가 낸 것입니다.

| 사례 | 고정 자료와 바꾼 곳 | 고치기 전 |
| --- | --- | --- |
| `c47-ledger-folder` | 오류 2. `folder/`: 장부 자리가 폴더. `check`가 검사의 보고 뒤에 "증거 장부 … 을(를) 읽지 못했습니다: 파일이 아니라 폴더입니다"(`ledger-syntax`), 종료 코드 2 | Traceback(`IsADirectoryError`)만, 종료 코드 1. 검사의 보고를 찍기 전에 멈춰 표준 출력은 비어 있음 |
| `c47-ledger-rewrite-deep` | 오류 3. `rewrite-deep/`: 처리하지 않는 기능의 항목에 1100겹. `check`가 검사의 보고 뒤에 "… 읽지 못했습니다: 값이 너무 깊이 겹쳐 있어 다룰 수 없습니다. 장부는 고치지 않았습니다"(`ledger-syntax`), 종료 코드 2. 3.9는 장부를 읽을 때, 3.13과 3.14는 다시 쓸 글을 지을 때 멈추고 출력은 같음 | 보고 뒤에 Traceback(`RecursionError`), 종료 코드 1. 3.9는 읽을 때 멈춰 장부가 그대로이고, 3.13과 3.14는 장부를 비운 뒤 쓰다가 멈춰 장부가 깨진 JSON으로 남음 |
| `c47-ledger-tested-run` | 오류 4. `tested-run/`: `tested_impl`의 `walks`가 글. `audit`가 "… 기능 PlaceOrder 의 tested_impl 의 walks 는 정수여야 합니다(test 의 --walks 에 다시 넘기는 값)", 종료 코드 2 | 감사가 `tested`를 무효로 판정해("테스트의 실행 인자가 장부에 기록되어 있지 않습니다") "요구 증거 미달 3건", 종료 코드 1 |

아주 깊이 겹친 장부를 읽는 것(오류 1)은 사례로 고정하지 않았습니다. 읽어 내는 깊이가 파이썬의 판과 스택에 따라 달라(3.9는 약 1000겹, 3.13은 약 10000겹, 3.14는 8MB 스택에서 약 40000겹이고 스택이 24MB를 넘으면 100000겹도 읽음) 어느 판에서나 출력이 같은 깊이를 고를 수 없어서입니다. 단위 시험이 그 판과 스택에서 읽어 내는지를 먼저 재고 맞는 쪽을 봅니다. 다시 쓸 글은 어느 판에서나 약 1000겹에서 멈추는 파이썬 인코더로 지으므로 오류 3은 사례로 고정했습니다.

`test_c47_review_fixes.py`가 단위 시험입니다(36개). 오류 1은 100000겹의 장부를 옛 꼴과 새 꼴에서 네 명령으로 돌려 모두 `ledger-syntax` 한 줄이고 장부가 바이트까지 그대로인지(그 판과 스택이 읽어 내면 맨 위가 사전이 아니라는 글, 아니면 "값이 너무 깊이 겹쳐 있어 다룰 수 없습니다"), 처리하는 기능의 `items` 안에 든 깊은 값, `json`이 `RecursionError`를 낼 때의 글, 지시의 재현(20000겹. 3.14는 읽어 내고 맨 위가 사전이 아니라고 적음)을 사람용 CLI로 돌려 Traceback이 아니라 마지막 줄의 오류 한 줄인지를 봅니다(`DeepLedgerTest`). 오류 2는 폴더인 장부를 네 명령으로, 권한이 없는 파일을 여는 자리의 `PermissionError`로(root는 권한을 넘어 읽으므로 바꿔 끼움), 이름 있는 파이프를 네 명령으로(열지 않고 "보통 파일이 아닙니다". 고친 것이 풀려도 시험이 멈추지 않게 별도 프로세스로 시간을 두고 돌림), 지시의 재현을 사람용 CLI로 봅니다(`FolderLedgerTest`). 오류 3은 다른 기능의 항목에 1100겹과 6000겹(3.13과 3.14가 읽어 내는 깊이)을 둔 장부에서 장부를 쓰는 세 명령이 옛 꼴과 새 꼴 모두 "값이 너무 깊이 겹쳐 있어 다룰 수 없습니다"이고 장부가 바이트까지 그대로이며 임시 파일이 남지 않는지, 지시의 재현을 사람용 CLI로 돌려 보고 뒤의 한 줄 오류인지, 글을 짓다가 `RecursionError`가 나면(짓는 자리를 바꿔 끼움) 장부를 건드리지 않는지, 새 파일에 쓰다가(디스크가 참) 또는 바꿔 끼우다가 멈추면 원래 장부가 바이트까지 그대로이고 임시 파일이 남지 않는지, 바르게 쓴 글이 예전의 `json.dump`와 바이트까지 같은지, 처음 쓰는 장부, 있던 장부의 권한과 소유자·그룹·접근 ACL이 그대로인지, 하드 링크로 이어진 장부는 그 자리에 써서 다른 이름도 새 글을 보는지, 심볼릭 링크인 장부는 링크를 두고 가리키는 파일을 바꾸는지, 폴더에 새 파일을 만들 수 없을 때 그 자리에 쓰는지, 쓸 수 없는(읽기 전용) 장부는 바꿔 끼우지 않고 그 자리에 쓰려다 멈추는지(흉내 낸 것과, root가 아닐 때 실제 권한으로 하는 것 둘)를 봅니다(`WriteKeepsLedgerTest`). 쓰다가 멈춘 것은 예전에는 `OSError`가 밖으로 나갔고, 평가 반복 7바퀴의 오류 4(C-48)부터는 `ledger-write` 오류 한 줄입니다. 오류 4는 `tested_impl`의 네 실행 인자를 글, 실수, `true`, `null`, 목록, 사전으로 바꾸면 `ledger-syntax`이고 장부가 그대로인지, `walks`와 `length`의 0과 음수, 빠진 인자는 지금처럼 감사가 `tested`를 무효로 판정하는지, 아주 큰 값(3000000)은 읽는지(C-48부터 `seed`와 `max_states`만. `walks`와 `length`의 위 한계는 결정 245), `test`의 네 인자가 정수만 받는지를 봅니다(`TestedRunTest`). 오류 5~7은 문서입니다. 최상위 `README.md`의 낡은 글이 없어지고 가리키는 파일이 있는지(`ReadmeTest`), 제안 문서 17.2 할 일 6의 글과 그 글이 적은 지금 동작(새 꼴은 쓰이지 않는 고리도 읽을 때 `define-cycle`, 옛 꼴은 쓰이는 고리만 탐색에서 `define-cycle`이고 쓰이지 않는 고리는 통과)(`DefineCycleDocTest`), `guide-ai.md` 177행의 단서와 그 단서가 적은 지금 동작(옛 꼴의 `A.on_hand`, `stock of A.on_hand`, 범위에 없는 이름은 충돌이고 `available(stock of A)`와 `for some`은 통과. 새 꼴의 `k1.paid`와 범위에 없는 이름은 충돌이고 `change(till: till of k1)`와 `for some`은 통과이며, `till of k1.paid`는 읽을 때의 `expr-kind`. `reactions` 표의 대상 엔티티의 인스턴스에는 `.필드`를 바로 붙임)(`ExpectNamesTest`)를 봅니다. 1단계의 사부터 옛 꼴은 `grammar-form`이라 두 시험의 옛 꼴은 그것을 보고, `ExpectNamesTest`의 글은 결정 213을 적은 지금의 `guide-ai.md` 177행을 봅니다.

그대로인 동작을 지키는 열여덟(처음 쓰는 장부, 0과 음수, 빠진 인자, 큰 값, `test`의 인자, 문서가 적은 동작 다섯, `ledger_write`의 바르게 쓴 글, 권한, 소유자와 ACL, 하드 링크, 심볼릭 링크, 새 파일을 만들 수 없을 때와 읽기 전용 장부 둘의 그 자리에 쓰기)을 빼고 열여덟이 고친 동작을 지킵니다. 고치기 전의 저장소(`4519dd2`)에서 root로 돌리면 스물다섯이 실패하고(실제 권한의 읽기 전용 시험은 건너뜀), 그 가운데 아홉(`ledger_write`를 바로 부르는 것)은 함수가 없어서입니다. 파이프, 6000겹, 사람용 CLI로 다시 쓰는 재현, 소유자와 ACL, 하드 링크, 읽기 전용 장부 둘, 새 꼴의 `till of k1.paid`는 이 PR의 초안을 독립 검토가 보고 더한 것입니다.

`test_c46_review_fixes.py`의 변이 시험은 `tested_impl`의 실행 인자를 정수가 아닌 값으로 바꾼 변이를 이제 조각 `tested_run`의 `ledger-syntax`로 봅니다(고치기 전에는 감사가 `tested`를 무효로 판정했음). 지운 변이는 그대로 `tested-void`입니다.

### 평가 반복 7바퀴의 반영 (C-48)

`c48-`으로 시작하는 사례입니다. 소유자가 2026-12-06에 정한 평가 반복의 일곱째 바퀴(`a55524d`. PR #180 뒤의 `cd2cdc4`에서 다시 확인)의 발견 가운데 오류 1, 2, 5, 6과 W-1(결정 245), 예제 여덟을 고정합니다. 발견과 처리는 `docs/reviews/2026-12-14-review-loop-7.md`에 있습니다. 고정 자료는 `fixtures/c48/`에 있습니다. `saturated/`와 `collection/`은 회전문 예시(`docs/proposals/goethe-2-examples/gate/`)의 기능에서 I1 한 줄을 바꾼 것입니다(`saturated/`는 평가의 재현 `((count of Opened(turnstile)) + (count of Returned(turnstile))) equals (count of Coin(turnstile))`, `collection/`은 모음 `turnstiles`를 `turnstilees`로). `folder/note.txt`는 파일 자리를 폴더로 만들려고 그 안에 놓는 파일입니다(승인 기록과 어휘는 `prototype/`에도 있어 겹치지 않게 사례가 `w/`에서 돎). `walks-over/`는 `check`, `test --impl --walks 2 --length 3`, `monitor`가 쓴 장부에서 `tested_impl`의 `walks`만 2001로 바꾼 것입니다. 아래 표의 "고치기 전"은 이 작업을 고치기 전의 검사기(`cd2cdc4`)가 낸 것입니다.

| 사례 | 고정 자료와 바꾼 곳 | 고치기 전 |
| --- | --- | --- |
| `c48-saturated-sum`, `c48-json-saturated-sum` | 오류 1. `saturated/`: 참인데 `Coin`을 3에서 멈춰 세어 깨지는 문장. 판정은 그대로(종료 코드 1)이고 오류 줄이 "불변식이 깨집니다. 포화된 횟수 Coin(t1) 을(를) 읽은 판정이라 실제 횟수로는 성립할 수 있습니다", lint의 주의 "… 횟수 Opened, Returned, Coin 을(를) 더하거나 견주는 'equals' 비교는 …". JSON은 `invariant-broken`의 `params`에 `form`과 `counts`, `count-over-cap`의 `params`에 `form`과 `events` | "불변식이 깨집니다"만, 주의 없음, 종료 코드 1 |
| `c48-approval-folder` | 오류 2. `folder/`: 승인 기록 자리가 폴더. `audit`가 "승인 기록 … 을(를) 읽지 못했습니다: 파일이 아니라 폴더입니다"(`approval-syntax`), 종료 코드 2 | Traceback(`IsADirectoryError`), 종료 코드 1, 표준 출력은 비어 있음 |
| `c48-vocabulary-folder`, `c48-json-vocabulary-folder` | 오류 5. `folder/`: 어휘 파일 자리가 폴더. 어휘 파일이 아니므로 "어휘 Commerce 을(를) 찾지 못했습니다"(`vocabulary-not-found`), 종료 코드 2 | Traceback(`IsADirectoryError`), 종료 코드 1. JSON은 `internal-error`, 종료 코드 3 |
| `c48-approval-world-folder`, `c48-json-approval-world-folder` | 오류 5의 남은 자리(독립 검토). `folder/`: `audit`에 다른 범위(`--world w/other.world`)를 주어도 승인이 묶이는 기능 옆의 `small.world`를 읽는데, 그 자리가 폴더. "파일 w/small.world 을(를) 열어 읽을 수 없습니다(읽을 권한 따위)"(`file-unreadable`, 구실 `world`), 종료 코드 2 | Traceback(`IsADirectoryError`), 종료 코드 1. JSON은 `internal-error`, 종료 코드 3 |
| `c48-collection-name` | 오류 6. `collection/`: 모음의 자리에 `turnstilees`. "알 수 없는 이름: turnstilees. 모음은 엔티티 이름의 소문자 뒤에 s 만 붙여 부릅니다(…)", 종료 코드 2 | "알 수 없는 이름: turnstilees"만, 종료 코드 2 |
| `c48-json-walks-over`, `c48-json-length-over` | W-1. `test --walks 2001`과 `test --length 61`이 `bad-arguments`("argument --walks: 2000 보다 클 수 없습니다(받은 값 2001)"), 종료 코드 2 | 받아서 돌림, 종료 코드 0 |
| `c48-ledger-walks-over`, `c48-json-ledger-walks-over` | W-1. `walks-over/`: `audit`가 "… 기능 PlaceOrder 의 tested_impl 의 walks 2001 이(가) test 의 --walks 의 위 한계 2000 보다 큽니다"(`ledger-syntax`), 종료 코드 2 | 감사가 `test`를 `--walks 2001`로 다시 돌려 결과가 장부와 달라 `tested`를 무효로 판정, 종료 코드 1 |
| `c48-example-vending` 따위 여덟 | 예제 여덟. `docs/proposals/goethe-2-examples/`의 새 폴더 여덟의 `check`가 통과(종료 코드 0) | 같은 판정. 좋아요 토글, 세탁기, 신호 대기 버튼은 오류 1의 주의가 없었음 |

권한으로만 닿는 `ledger-write`(오류 4의 쓸 수 없는 장부)는 사례로 고정하지 않았습니다. 사례는 파일의 권한을 정하지 못하고 root는 권한을 넘어 읽고 쓰기 때문입니다(`test_diagnostics.py`의 `NO_JSON_CASE`). 오류 3(감사 때 읽을 수 없는 구현)과, `file-unreadable` 가운데 권한으로만 닿는 것(오류 5의 읽을 수 없는 기능, 어휘, 범위, 로그)도 같은 까닭입니다. 단위 시험이 봅니다. `file-unreadable`은 승인이 묶이는 `small.world` 자리가 폴더일 때도 닿아 위의 사례로 고정했습니다.

판정과 종료 코드는 그대로이고 기대 출력이 바뀐 기존 사례가 열여덟입니다. `c03-json-demo-6-diff`, `c03-json-invariant-broken`, `c03-json-negative-reached`, `c03-json-negative-subtraction`, `c06-json-per-line-list`, `c20-f13-json-diff-vocab`, `c20-f13-json-diff-world-hide`는 `invariant-broken`의 `repairs.allowed`에, `c03-json-file-not-found`는 `file-not-found`의 `repairs.allowed`에 한 문장이 더해졌고 `ask_human`이 `conditional`이 되었습니다(독립 검토). 독립 검토가 할 일을 맞춘 것으로 `c03-json-ledger-syntax`, `c03-json-log-syntax`, `c37-log-json-old-form`, `c37-log-json-value`는 로그와 장부의 행의 한 문장이 "장부가 깨졌거나 장부에 쓰지 못했으면 …"으로, `c20-json-saturated`는 포화의 행의 한 문장이 "… 지우거나 약하게 고치지 말고 사람에게 알린다"로 바뀌었고, `c03-json-lint`의 `count-over-cap`은 포화의 행의 할 일과 금지(`weaken-invariant`)를 갖습니다. `c44-example-lift`, `c46-example-climate`, `c46-example-gate`는 횟수끼리 견주는 불변식이라 오류 1의 주의 한 줄이, `fix-vocab-x2-prelude-stock`은 모음의 자리에 쓴 모르는 이름 `stocks`의 오류 줄에 오류 6의 안내가 더해졌습니다.

`test_c48_review_fixes.py`가 단위 시험입니다(54개). 오류 1은 평가의 재현의 오류 줄과 `params`(시나리오의 `Coin`은 실제로 네 번), 사람용 출력의 그 줄, 포화되지 않은 횟수로 깨진 문장과 실제 횟수로도 깨진 문장(`Coin` 세 번에 `at most 2`, 예시 counter 의 네 번 올린 뒤 `value at most 3`)에는 붙지 않는 것, 상한 없이 다시 걸어 탐색이 걷지 않은 길(`fixtures/c48/offpath/`)에서 평가가 멈춰도 판정이 고치기 전과 같은 것, 세탁기 예시의 I2와 I3을 원고가 피한 합의 문장으로 적으면 같은 거짓 위반("포화된 횟수 Started(w1)")인 것, 다시 걸은 뒤에도 검사가 쓰는 모델의 상한과 memo가 그대로이고(사본 대신 그 모델을 고친 변이에서 실패) 같은 검사를 두 번 돌려도 같은 것, 할 일 칸의 문장(`SaturatedVerdictTest`), 넓힌 주의가 평가의 재현, 회전문 예시의 맨 횟수끼리의 비교, `between`의 끝, 횟수만 더한 쪽과 수의 비교(`at most 3`은 알리고 `at most 2`는 알리지 않음)에 나고, 가정이 묶은 사건(`prototype/place_order.goethe`의 I5)과 상한 아래의 합(`fixtures/approval/approve_doc.goethe`의 I4)에는 나지 않는 것, 예시의 기대에서는 깨면 사건을 버리는(`drop`) 가정만 횟수를 묶는다고 보는 것(`TermsWarningTest`), 넓힌 주의의 할 일이 포화의 행("지우거나 약하게 고치지 말고", `weaken-invariant` 금지)이고 `file-unreadable`의 묻기가 `conditional`, `ledger-write`의 할 일이 로그와 장부의 행에 있는 것(`GuideRowsTest`), 세 문서의 글(`SaturationDocsTest`)을 봅니다. 오류 2는 폴더, 여는 자리의 `PermissionError`(root는 권한을 넘어 읽으므로 바꿔 끼움), 이름 있는 파이프(별도 프로세스로 시간을 두고 돌림), 지시의 재현(`ApprovalFileTest`), 오류 3은 읽을 수 없는 구현과 지시의 재현(`ImplUnreadableTest`), 오류 4는 장부를 쓰는 세 명령이 `FORMS`의 두 기능(`prototype/`의 주문 접수와 `fixtures/c37-log/`의 자판기 감시. 이름은 "old"와 "new"이지만 둘 다 새 꼴) 모두 `ledger-write` 한 줄이고 장부가 바이트까지 그대로이며 임시 파일이 남지 않는 것, 위반을 본 로그의 `monitor`도 판정 줄 없이 오류 줄로 끝나는 것, 지시의 재현(권한 444의 장부, 권한 555의 폴더. 판정 줄 없이 오류 한 줄)(`LedgerWriteTest`), 오류 5는 네 파일마다 `file-unreadable`과 그 자리의 구실, 폴더인 어휘, 어휘를 찾았어도 열지 못한 다른 `.goethe` 파일(이름 차례로 어휘의 앞과 뒤)은 같은 이름의 어휘일 수 있어 그 파일의 `file-unreadable`이고 장부를 쓰지 않는 것과 그 재현, 두 새 코드가 `guide-ai.md` 8절의 기존 행에 드는 것, 지시의 재현과 그 `--json`(`UnreadableInputTest`), `audit`이 다른 범위를 받아도 승인이 묶이는 `small.world`를 읽을 수 없거나 그 자리가 폴더이면 그 파일의 `file-unreadable`인 것과 그 재현(`ApprovalWorldTest`)을 봅니다. 지시의 재현은 권한을 내려놓을 수 있을 때만 돕니다(root가 아닌 POSIX 사용자, 또는 root가 `setpriv --bounding-set=-dac_override,-dac_read_search`로 능력을 내려놓음. 앞말로 권한 000의 파일을 정말 읽지 못하는지 먼저 보고, Windows나 `setpriv`가 없는 root, 상속 능력 때문에 권한을 넘는 root에서는 건너뜀). 오류 6은 안내와, 모음의 자리가 아닌 모르는 이름(`zero`)에는 붙지 않는 것, 제안 문서의 표와 부록(`CollectionNameTest`), W-1은 위 한계가 기본값인 것, 넘는 값의 `bad-arguments`와 사람용 CLI의 usage, 한계와 0, 음수는 받는 것(C-49부터 음수는 `bad-arguments`. 결정 249), 장부의 넘는 값이 두 기능, 네 명령 모두 `ledger-syntax`이고 장부가 그대로인 것, 한계의 값은 읽는 것, 결정 245(`RunLimitTest`), 예제 여덟은 폴더의 파일과 머리 주석, README의 행과 적합성 사례, 원고 그대로 통과하고 상태와 전이의 수가 프로젝트 세션이 잰 것과 같은 것, 세탁기의 I2와 I3을 나눈 까닭(`EightExamplesTest`)을 봅니다.

그대로인 동작을 지키는 열(붙지 않는 세 경우, 다시 걷다 멈춰도 그대로인 판정, 주의가 나지 않는 두 경우, 모음의 자리가 아닌 이름, 한계의 값과 0·음수(C-49부터 0만), 장부의 한계의 값, 원고 그대로 통과하는 예제)을 빼고 마흔넷이 고친 동작을 지킵니다. 고치기 전의 저장소(`cd2cdc4`. 그 뒤의 PR #181과 #182는 검사기와 시험을 바꾸지 않음)에서 root로(`setpriv`가 있어 지시의 재현도 돎) 돌리면 마흔넷이 모두 실패하고 열이 통과합니다(모델을 그대로 두는 시험은 고치기 전에 없는 함수를 보므로 실패). 독립 검토의 첫 묶음(포화)으로 더한 셋 가운데 실제 횟수로도 깨진 문장과 다시 걷다 멈춘 경우는 검토 전의 초안(`20cc5a4`)에서 실패했고(초안은 앞의 것에 알림을 붙이고 뒤의 것에서 Traceback), `drop`의 가정은 초안에서도 고치기 전에서도 실패합니다. 둘째 묶음(파일, 시험, 문서)으로 더한 여덟(`ApprovalWorldTest`의 셋, `GuideRowsTest`의 셋, 위반을 본 로그의 `monitor`, 둘째 어휘 파일의 재현)과 바꾼 둘(열지 못한 다른 `.goethe` 파일, `guide-ai.md`의 포화의 행)은 그 앞의 브랜치 머리(`5c1efe5`)에서 실패했고, 모델을 그대로 두는 시험은 그 머리에서 사본 대신 모델을 고친 변이로 실패하는 것을 보았습니다. 사례는 `c48-` 열여덟 가운데 열셋이 실패하고, 오류 1의 주의가 없는 예제 다섯이 통과합니다.

`test_c47_review_fixes.py`는 쓰다가 멈춘 장부(새 파일에 쓰다가, 바꿔 끼우다가, 읽기 전용 장부에 그 자리에 쓰다가)를 이제 `ledger-write`로 보고, 아주 큰 실행 인자는 `seed`와 `max_states`만 봅니다(`walks`와 `length`는 결정 245). `test_c21_contract.py`의 멈춤의 본보기는 이 문서 앞쪽의 `test_c21_contract.py` 문단대로 괄호를 3000겹 겹친 식의 `RecursionError`로 바뀌었고, 예전 본보기(폴더인 승인 기록)가 이제 `approval-syntax`인 것을 따로 봅니다(고치기 전에는 실패).

### 전환 (C-37 사)

goethe 2 1단계의 마지막 단위(제안 문서 17.2의 사)입니다. 옛 꼴(머리줄에 `grammar: 2`가 없는 파일)과 `decimal`, 6칸 행과 `when` 칸의 `always`, 새 꼴의 기능의 옛 꼴 로그를 오류로 올리고(결정 140, 146, 168의 3), 저장소의 진술, 범위, 로그, 구현, 시험 자료를 새 꼴로 옮겼습니다. 옛 꼴을 일부러 둔 시험 자료(`c37-migrate/` 따위)는 이전 도구만 읽습니다. 옮기면서 기대 출력이 바뀐 사례와 그 까닭은 그 PR의 본문에 사례마다 적었습니다.

| 사례 | 입력 | 확인하는 것 |
| --- | --- | --- |
| `c37-switch-json-received-undeclared` | `fixtures/c37-switch/count_reset.goethe`: 어휘에 선언하지 않은 받는 사건 `Reset` | 새 꼴에서 `received-undeclared` 오류(결정 190) |
| `c37-switch-json-duplicate-id` | `count_ids.goethe`: 불변식 `I1` 둘 | 새 꼴에서 같은 문장 번호는 오류(결정 210) |
| `c37-switch-json-listed-twice` | `count_twice.goethe`: `received`의 `Increment` 둘, `resting:`의 `Active` 둘 | 오류가 아니라 주의(`listed-twice`, 결정 210) |
| `c37-switch-json-twice-instance`, `c37-switch-twice-field`, `c37-switch-twice-world` | `twice_instance.world`, `twice_field.world`, `twice_world.world` | 범위의 겹친 인스턴스, 한 인스턴스 줄의 겹친 필드, 둘째 `world` 머리는 오류(결정 210) |
| `c37-switch-json-trace-unreceived` | `count_trace.goethe`: `trace`에 내보내는 사건 `Incremented(c1)` | 받지 않는 사건을 적은 `trace`는 `example-trace` 오류(결정 211) |
| `c37-switch-json-value-clash` | `clash.goethe`와 `count_clash.goethe`: 받는 사건의 값 이름 `yes` | 값의 이름이 `yes`, `no`, 열거 값과 같으면 어휘의 오류(결정 212). 그 값은 사건의 값으로 남으므로 범위가 수 타입 `Number`를 열지 않은 `values-missing`도 함께 난다 |
| `c37-switch-json-expect-names` | `fixtures/c37-switch/expect/`: 표의 대상이 아닌 `Box`의 인스턴스 `b1`. `count_expect.goethe`의 E2 `b1.size`, E3 `count of Incremented(c9)` | `expect`가 읽지 못하는 이름(대상이 아닌 인스턴스의 `.필드`, 범위에 없는 이름)은 읽을 때의 오류 `example-expect`, 종료 코드 2(결정 213). E1, E4(`for some`)는 읽힘 |
| `c37-switch-json-next-unknown` | `count_next.goethe`: `lifecycle` 표의 `next` 칸에 오타 `Actve`와 미뤄 둔 `same` | 읽을 때의 오류 `next-unknown-state`, 종료 코드 2(결정 214. 예전에는 lint의 주의) |
| `c37-switch-json-event-name`, `c37-switch-event-name` | `stopper.goethe`와 `count_stopped.goethe`: 값 `Stopped`가 있는 열거 타입 `Mode`와 내보내는 사건 `Stopped` | 사건의 이름이 그 어휘의 열거 값(상태의 이름 포함)과 같으면 어휘의 오류 `vocab-head`(`event-name`), 종료 코드 2(결정 215. 예전에는 받아 "emits Stopped(c1)"로 읽힘) |
| `c37-answers-define-comma` | `fixtures/c37-answers/heads/halving.goethe`: 정의의 결과 타입 `Count, at least 1` | 결과 타입의 `one of` 밖의 쉼표는 `define-form`(조각 `result`) 오류(결정 221) |
| `c37-answers-event-yes` | `heads/yes_counter.goethe`: 사건 `yes` | 사건의 이름 `yes`, `no`는 어휘의 오류 `vocab-head`(`event-name`, 결정 228) |
| `c37-answers-emitted-enum` | `heads/count_active.goethe`: `emitted:`에만 적은 사건 `Active`(어휘 `plain_counter.goethe`의 상태) | 기능 쪽의 `row-emit`(조각 `enum-name`) 오류(결정 227) |
| `c37-answers-received-entity` | `fixtures/c37-answers/names/count_pack.goethe`: 다른 엔티티를 가리키는 `Pack(box)`, 엔티티 인자가 없는 `Tick` | 어휘의 그 사건의 줄에서 `event-value`(조각 `received-other`, `received-none`) 오류(결정 222) |
| `c37-answers-expect-fields` | `names/count_fields.goethe`: 평가되지 않는 자리의 `c1.zzz`, `Active.value` | `example-expect`(조각 `no-field`, `enum-field`) 오류(결정 223) |
| `c37-answers-in-unknown` | `fixtures/c37-answers/rows/count_in.goethe`: 처리 행과 끝 행의 `in` 칸의 모르는 상태 | 읽을 때의 오류 `unknown-state`, 종료 코드 2(결정 224) |
| `c37-answers-row-ids` | `rows/count_rows.goethe`: 행 번호 `#1` 둘 | 읽을 때의 오류 `duplicate-row-id`(결정 225) |
| `c37-answers-broken-emit` | `rows/count_alert.goethe`: 가정 A1 의 `if broken`이 대상을 받지 않는 `Alert(alarm)`을 냄 | `row-emit`(조각 `broken-entity`) 오류(결정 226) |
| `c37-answers-expect-yesno` | `fixtures/c37-answers/more/count_yesno.goethe`: 평가되지 않는 자리의 `yes.value`, `no.zzz`. `for some yes in counters: yes.value` | `example-expect`(조각 `yesno-field`) 오류 둘. 묶은 이름 `yes`는 그 변수라 받음(결정 232) |
| `c37-answers-expect-bound` | `more/count_bound.goethe`: `for some`으로 묶은 변수의 없는 필드 `counter.zzz`, `box.value`. 인스턴스 이름 `c1`을 묶은 변수의 `c1.size` | `example-expect`(조각 `bound-field`) 오류 둘. `c1.size`는 받음(결정 232) |
| `c37-answers-broken-none` | `more/count_ping.goethe`: 가정의 `if broken`이 인자 없는 `Ping`을, 타이머가 값만 싣는 `Beep`을 냄 | `row-emit`(조각 `broken-none`) 오류 둘(결정 233) |
| `c37-answers-emitted-yes` | `more/count_yes.goethe`: `emitted:`에만 적은 사건 `yes` | `row-emit`(조각 `enum-name`, 예·아니오 값) 오류(결정 234) |
| `c37-answers-expect-every` | `more/count_every.goethe`: `for every`로 묶은 변수의 `counter.zzz`, `sum of`로 묶은 변수의 `counter.zzz`와 평가되지 않는 자리의 `where`의 `box.value`. 엔티티의 복수형의 개체에 붙인 `box.id` | `example-expect`(조각 `bound-field`, 글에 묶은 말) 오류 셋. `box.id`는 받음(결정 237) |
| `c37-answers-item-id` | `more/pick_ids.goethe`(어휘와 범위는 `fixtures/c37/`의 Pantry): 목록을 도는 `for every`(`o1.lines`), 안쪽의 `for some`(`order.lines`), `sum of`의 `where`(`lines of orders`)에서 항목에 붙인 `line.id`. `stocks`의 개체에 붙인 `stock.id` | `example-expect`(조각 `item-id`) 오류 셋. `stock.id`는 받음(결정 238) |
| `c37-answers-row-none` | `more/count_quiet.goethe`: 행의 `emits`에 인자 없는 `Ping()`, 값만 싣는 `Beep(level: 1)` | `row-emit`(조각 `none`) 오류 둘(결정 239) |
| `c37-switch-json-bound-unreached` | `counter.world`(`bound Counter.value: up to 2`) | bound 안에서 닿지 못한 행의 주의(결정 156의 (나)) |
| `c37-switch-json-scope-edge-compare` | 같은 범위의 `questions` | 변이와 견주다 범위의 끝에서 끊은 걸음의 주의(`scope-edge-compare`. `diff`도 같음) |
| `c37-switch-json-log-item` | `pantry.goethe`, `pick.goethe`, `pick_ok.jsonl`: 목록의 항목을 싣는 내보낸 사건 | 2판의 로그에서 항목은 필드를 열쇠로 가진 사전(결정 208). 통과 |
| `c37-switch-log-item-keys` | `pick_item_keys.jsonl`: 항목 사전의 열쇠가 `qty` | `log-syntax`의 `item` 오류 |
| `c37-switch-log-item-wrong` | `pick_item_wrong.jsonl`: 항목의 수량이 진술과 다름 | 진술과 다른 출력(종료 코드 1) |

`test_c37_switch.py`가 단위 시험입니다(71개). 옛 꼴과 `decimal`의 오류, 6칸 행과 `always`, 효과의 대상의 꼴(`counter value`), 대상 자신의 필드와 `(changes)`가 아닌 필드의 효과, 다른 엔티티를 가리키는 참조끼리의 `equals`, 결정 190과 210~215(`examples`의 `expect`가 읽지 못하는 이름, `next` 칸의 모르는 상태, 열거 값과 같은 사건의 이름), bound 안에서 닿지 못한 행, `questions`의 범위의 끝, 사가 더한 변이(양의 `step`만큼), 2판 로그의 `v` 키·항목 사전·범위가 열지 않은 받은 값·타입 밖의 값·대상만 정한 출력의 다른 인자와 값, 구현 대조의 같은 확인, 결과의 `format` 4, 평가 반복의 고친 오류(3바퀴의 8, 4바퀴의 5)를 봅니다. 결정 213~215와 평가 반복의 오류를 지키는 시험은 고치기 전의 검사기에서 실패하는 것을 보았습니다. 검사기 검토 뒤에 더한 `ReviewFixes`의 11개(경로 없는 `lifecycle` 머리줄이 어휘의 첫 `one of` 필드를 대상으로 짐작해 범위·행·효과를 검사함, 읽기 오류로 등록되지 못한 `event` 줄에 덧붙은 `received-undeclared`, 효과의 `changes`·`own` 오류가 가린 범위·받는 사건·행의 오류, `reactions` 표의 `requires` 주의의 문장 번호, 결정 212의 `clash` 뒤에 덧붙은 "인자가 아닙니다"와 겹친 값을 행이 받은 값으로 묶어 덧붙은 `example-trace`, `received`에 두 번 적은 선언하지 않은 사건의 오류 둘, 이름 붙은 열거 타입 필드의 도달한 값의 차례), `ReviewFixesText`의 2개(결과의 형식 4의 글, 이전 도구가 줄마다 내보낸 사건의 로그 줄을 넘기는 까닭), `ReviewFixesMonitor`의 2개(`monitor`가 받아 대조한 걸음에서 진술이 다음 상태를 정하지 못할 때(값이 타입의 한계 밖, 조건이 둘 성립) 그 걸음을 지나가지 않고 `log-syntax`의 `undefined`로 멈춤)도 고치기 전의 검사기에서 모두 실패했습니다. `test_c37_approval.py`(13개)는 소유자만 돌리는 승인 기록 명령 `tools/write_approval.py`(결정 141)를 임시 사본에서 시험합니다. 저장소의 기록에는 돌리지 않습니다. 검사기 검토 뒤에 더한 `ReviewFixes`의 5개(`check`가 읽을 때 거절하는 예시의 없는 주문과 범위의 없는 재고, `--by`의 `--`, 폴더인 기록의 자리, 쓰지 못하는 기록 파일)는 고치기 전의 명령에서 모두 실패했습니다. `test_c37_answers3.py`, `test_c37_answers4.py`, `test_c37_answers5.py`는 소유자가 이 단위의 PR의 남은 질문에 답한 것 가운데 판정을 바꾸는 것(결정 221~228, 232~234, 237~239)과 판정을 그대로 두는 결정 241의 단위 시험이고, 위 표의 `c37-answers-*` 사례와 짝입니다. `test_c37_answers4.py`의 22개 가운데 15개는 고치기 전의 검사기에서 실패했습니다. `test_c37_answers5.py`의 25개 가운데 18개는 고치기 전의 검사기에서 실패했습니다(나머지 7개는 그대로 받는 것과 덧붙이지 않는 것, 결정 241의 선언한 `id` 필드를 지킵니다). 결정 237~239로 `test_c37_answers4.py`의 둘은 지키는 것이 바뀌었습니다(`test_an_outer_for_some_is_hidden_by_other_binders`, `test_rows_are_errors_too`).

### 어댑터 프로토콜 (C-18)

Python이 아닌 구현을 대조하는 표준 입출력 JSON 줄 프로토콜 `jsonl 2`(`docs/adapter-protocol.md`, `docs/design.md` §11, 결정 105)입니다. `test --impl`에 준 파일이 Python이 불러올 확장자(`.py`, `.pyc` 따위)로 끝나지 않으면 검사기(`prototype/goethe_lang/adapter.py`)가 그 파일을 실행하고 요청 `reset`, `handle`, `observe`를 한 줄씩 보내 답을 받습니다. 받는 사건과 내보낸 사건은 기록 형식 2판의 줄(결정 125, 136, 191~195, 208)이고, 한 세션이 주고받은 줄을 모으면 `monitor`가 읽는 로그가 됩니다. 프로토콜을 어긴 답은 그 걸음의 불일치(`test-mismatch`의 조각 `protocol`)이고, 띄우지 못하거나 첫 `reset`에 답하지 못하면 `impl-load`, 답하지 않으면 `impl-timeout`, 대조하다 끝나면 Python 클래스와 같이 가장 짧은 시나리오를 찾습니다. `.py`와 `.pyc`는 예전처럼 `implhost`가 클래스를 불러오므로 기존 사례의 기대 출력은 바뀌지 않았습니다. 시험 자료는 장바구니 수량(`docs/proposals/goethe-2-examples/basket/`)과 그 어댑터 `fixtures/c18/cart_adapter`입니다. 이 어댑터는 Python으로 썼지만 파일 이름이 `.py`가 아니어서 프로그램으로 실행되고, 환경 변수 `C18_BUG`로 결함을 일부러 냅니다. 같은 폴더의 `cart_adapter_total`, `cart_adapter_seq`, `cart_adapter_exit`, `cart_adapter_reset`은 그 변수를 정하고 `cart_adapter`를 실행하는 껍데기입니다(적합성 묶음의 `cmd`는 환경 변수를 정하지 못함). Python이 아닌 예시 구현은 `adapters/cart_quantity.js`(Node.js, 표준 라이브러리만)이고, 어댑터 적합성 키트는 `tools/adapter_kit.py`입니다.

| 사례 | 어댑터 | 확인하는 것 |
| --- | --- | --- |
| `c18-test-adapter-pass` | `cart_adapter` | 통과하고 `tested 6030 cases`를 어댑터 파일의 해시에 묶어 기록. 결과의 꼴은 Python 클래스(`c44-example-basket-impl`)와 같음 |
| `c18-test-adapter-mismatch` | `cart_adapter_total`: `Updated`의 `total`을 개당 2000원으로 셈 | 가장 짧은 반례 `Add(c1, amount: 1)`과 불일치, 종료 코드 1 |
| `c18-test-adapter-protocol`, `c18-test-adapter-protocol-json` | `cart_adapter_seq`: 내보낸 줄의 `seq`가 받은 줄의 `seq`에 잇지 않음 | 그 걸음의 불일치로 "어댑터가 프로토콜 jsonl 2 를 어겼습니다"와 어긴 까닭, 종료 코드 1 |
| `c18-test-adapter-exited` | `cart_adapter_exit`: `quantity`가 4 이상일 때 `Clear`를 받으면 끝남 | 새 프로세스에 하나씩 다시 넣어 찾은 가장 짧은 시나리오 `Add → Add → Clear`와 "구현의 프로세스가 끝났습니다 (종료 코드 3)" |
| `c18-test-adapter-load` | `cart_adapter_reset`: `reset`의 답에 키를 더 실음 | 불러오지 못한 구현 `impl-load`, 종료 코드 2 |

`test_c18_adapter.py`가 단위 시험입니다(82개). 검사기 쪽 클라이언트(`Client`. Python 구현 `fixtures/c44/impl/cart_impl.py`와 같은 건수로 통과, 불일치의 가장 짧은 반례, 프로토콜을 어긴 답 열둘(`seq`, `t`, `dir`, JSON이 아닌 줄, 표준 출력에 섞인 디버그 줄, 키, `op`, `v`, `records`, `state`, 대상만 실은 `args`, 글로 실은 수), `NaN`, 관찰한 값의 꼴(`1.0`은 `1`이 아님), 진술이 보지 않는 관찰 열쇠, 선언에 없는 출력, 끝난 어댑터의 가장 짧은 시나리오, 띄우지 못하는 어댑터 셋(처음에 끝남, `reset`의 답, 실행 권한 없음), 시간 제한, 시간 제한에 걸리면 어댑터가 띄운 프로세스도 끝남, POSIX에서는 어댑터마다 새 프로세스 그룹, 어댑터가 끝난 뒤 남은 자식도 끝냄, 그룹을 떠난 자손이 표준 입출력을 쥐어도 시간 제한에서 멈춤, 대조하다 끝난 어댑터의 자식이나 자손이 표준 출력을 쥐어도 끝난 것을 봄, 검사기가 `SIGINT`나 `SIGTERM`, `SIGHUP`으로, 키트가 `SIGINT`나 `SIGTERM`으로 멈춰도(Ctrl-C 두 번 포함) 어댑터와 그 작업 폴더를 남기지 않고 같은 신호로 끝남, 어댑터를 띄우는 동안 온 Ctrl-C와 `SIGTERM`, 띄우기를 마치며 Ctrl-C를 돌려놓은 바로 뒤의 Ctrl-C에도 그 어댑터를 남기지 않음(띄우는 중인 표와 미룬 신호도 남지 않음), 띄우는 동안 미룬 `SIGTERM`을 거둔 바로 뒤의 Ctrl-C에도 그 `SIGTERM`으로 끝나고 미룬 Ctrl-C로 치우는 동안 온 둘째 Ctrl-C에도 어댑터를 남기지 않음, 부른 프로그램의 신호 처리기가 띄우는 중에 또 어댑터를 띄우고 그사이 `SIGTERM`이 와도 두 어댑터를 남기지 않음(바깥이 표에서 빠진 뒤나 `SIGTERM`을 미룬 뒤에 띄워도 끝없이 기다리지 않음, 안쪽을 띄운 뒤의 Ctrl-C도 바깥이 미룸), 미루기를 그치기 바로 전에 미룬 Ctrl-C는 거두기 전에 신호 처리기가 띄워도 잃지 않음, 처리기를 두는 동안 신호 처리기가 띄워도 Ctrl-C의 미루기와 `SIGTERM`의 처리기를 잃지 않음, 다른 스레드들이 어댑터를 잇달아 띄우는 동안 `SIGTERM`을 받아도 어댑터와 작업 폴더를 남기지 않음, 검사기가 끝날 때 데몬 스레드가 띄우는 중인 어댑터도 남기지 않고 그 뒤로 데몬 스레드는 새로 띄우지 않음, 남은 어댑터를 치운 뒤에도 주 스레드는 띄우고 닫음(먼저 건 `atexit`의 처리기), `SIGTERM`을 받아 끝내기로 하기 전에 Ctrl-C가 끊어도 그 `SIGTERM`으로 끝남, `SIGTERM`으로 치우는 동안 Ctrl-C(세 번)나 다른 처리기의 예외(두 번까지)가 와도 어댑터를 남기지 않고 그 `SIGTERM`으로 끝남(기본 처리로 돌려놓은 바로 뒤의 예외에도 끝남), `SIGTERM`을 받은 처리의 줄 첫머리나 그 처리가 부른 함수가 돌아온 자리에서 다른 처리기가 예외를 내도(치우기가 끊긴 뒤와 끝내기로 하기 전에 끊긴 뒤 포함) 어댑터를 남기지 않고 그 `SIGTERM`이나 그 종료 코드로 끝남, 그동안 신호 처리기가 띄워도 끝없이 기다리지 않고 끝남, 띄우며 미룬 `SIGTERM`을 거둔 바로 뒤에 다른 처리기의 예외가 와도 그 `SIGTERM`으로 끝남(거두기 전에 `settle`에 들자마자 와도 다른 스레드의 띄우기가 기다리며 다시 보내 끝나고, 띄우는 틀을 꺼낼 때 오면 곧 끝나며, 거두는 중 어느 opcode에서 와도 그 신호를 잃지 않음), 끝내기가 끊겨 끝나는 중이라는 표지만 남아도 주 스레드의 다음 띄우기가 그 신호로 끝냄, 어댑터를 끝내며 작업 폴더를 지우기 전에 또 신호가 와도 그 폴더를 지움, 작업 폴더를 지우는 동안 다른 처리기가 예외를 내도 그 폴더가 남지 않음, `fork`로 갈라진 자식이 끝나거나 `SIGTERM`을 받아도 부모의 어댑터와 작업 폴더를 건드리지 않음(다른 스레드가 띄우는 중에 갈라져도 자식은 `SIGTERM`에 끝나고, 자식이 살아 있어도 부모가 표준 입력을 닫으면 어댑터가 곧 앎. 자식이 `forget`보다 먼저 건 `fork`의 처리가 도는 동안 `SIGTERM`을 받아도 그 자식만 끝남. 자식의 `forget`이 Ctrl-C에 끊겨도 다음 것이나 `on_signal`, 끝날 때의 정리가 마저 하고, 그 자식이 제 어댑터를 띄우면 띄우기 전에 마저 해 그 어댑터와 작업 폴더를 치우고, 띄우는 동안의 `SIGTERM`도 미룸. 자식의 `forget`을 끊은 신호 처리기가 띄운 어댑터는 이어 도는 `forget`이 옮기지 않음. `multiprocessing`의 fork 방식 일꾼이 닫지 않은 어댑터는 그 일꾼이 끝날 때 치움(3.13부터). 자식의 `forget`을 끊거나 신호를 넣는 꼴은 그것이 일어났는지도 봄), `fork`하는 동안 온 Ctrl-C나 부른 프로그램의 처리기의 예외가 `os.fork`를 부른 쪽에 감, 주 스레드가 `SIGTERM`을 막아 둔 동안 다른 스레드가 받아도 그 `SIGTERM`으로 끝남(끝내기로 하기 전에 Ctrl-C가 끊어도), `signal` 모듈 밖에서 둔 `SIGTERM`의 처리(`faulthandler.register`)는 그대로 둠(Linux. 프로세스 이름이 ASCII가 아니어도), 치운 통로는 gc 없이도 놓임, 통로를 치우는 동안 온 Ctrl-C는 다 치운 뒤에 `KeyboardInterrupt`로 냄(바로 뒤의 둘째 Ctrl-C와 겹쳐도 뒤의 띄우기에 `KeyboardInterrupt`가 남지 않고, 끊긴 `close`가 남긴 미룬 Ctrl-C는 다음 미루기가 버리고, 끊긴 띄우기가 남긴 것은 다음 띄우기가 그 미루기를 넘겨받으며 버림), 검사기가 끝나며 남은 어댑터를 치우는 동안이나 그 직전에 온 Ctrl-C에도 그 어댑터와 작업 폴더를 남기지 않음, 부른 프로그램의 처리기가 낸 예외로 띄우기가 그쳐도 뒤의 `SIGTERM`과 Ctrl-C를 미루지 않음, 대조를 마치면 표준 입력을 닫아 어댑터가 끝을 보고 끝나지 않는 어댑터는 잠깐 뒤 끝냄, 나중의 `reset`에서 끝난 어댑터는 그렇게 적음(가장 짧은 반례를 찾는 새 프로세스에서 다시 끝나지 않아도), 검사기가 담지 못하는 답(너무 깊은 JSON, 짝 없는 서로게이트)은 프로토콜 어김이고 깊은 관찰은 불일치, 범위 파일에 적지 않은 필드는 `reset`에 싣지 않음, 어댑터는 새 임시 폴더에서 돌고 그 폴더는 대조 뒤 지움, 표준 오류는 그대로 나감, `audit`이 어댑터를 다시 돌리고 바뀐 어댑터의 증거를 무효로 함, `.py`와 `.pyc`는 클래스), 주고받는 줄(`Lines`. 받는 사건의 줄은 선언된 값을 모두 실음, 한 세션이 `monitor`의 로그로 통과, 빈 시나리오는 아무것도 보내지 않음, 시간 제한에서는 기다리지 않고 끝냄(다시 닫아도), 첫 `reset`을 기다리다 중단되어도 어댑터를 남기지 않음, 앞서 보낸 묶음(무작위 실행과 전수 대조)을 돌던 중에 그만 써도 걸음 하나를 마치고 표준 입력을 닫음, 표가 읽지 않는 값도 받은 줄에 실음, 어댑터가 끝나기 직전에 쓴 긴 답(64 KiB 넘게 늘린 파이프)도 잘리지 않음, 어댑터가 끝난 것을 본 뒤에 그 자식이 쓴 줄은 읽지 않음, 범위의 목록 필드는 항목을 필드의 사전으로), 견주기(`Compare`. 생애 주기와 목록의 항목이 있는 `place_order`에서 항목 인자의 사전과 상태 관찰을 진술과 견줌, 글로 옮기지 못할 만큼 깊은 관찰한 값은 줄임표), 키트(`Kit`. 좋은 어댑터는 여섯 항목을 모두 통과, 결함마다 걸리는 항목(걸음 뒤의 관찰이 소수인 것, 범위에 없는 인스턴스 포함), 답하지 않는 어댑터, 항목을 보다 중단되어도 어댑터를 남기지 않음, 끝내기 항목은 어댑터의 자식이 표준 출력을 쥐거나 어댑터가 끝날 때 줄을 쉬지 않고 쓰고 있어도 멈추지 않고 그 줄을 셋까지 적음, 쓰는 법의 오류와 `.py` 어댑터를 받지 않음), Node.js 예시(`NodeExample`. Python 구현과 같은 건수로 통과하고 키트를 통과, 수량을 적지 않은 범위도 통과. Node.js가 없으면 건너뜀), 파일(`Files`. 어댑터 프로그램의 실행 권한과 `#!`, `docs/adapter-protocol.md` 8절의 주고받는 예를 어댑터에 그대로 보내 같은 답을 받음)을 봅니다. 어댑터와 직접 주고받는 시험은 60초가 지나면 어댑터를 끝내 멈추지 않고 실패합니다.

### 평가 반복 8바퀴의 반영 (C-49)

`c49-`로 시작하는 사례입니다. 소유자가 2026-12-06에 정한 평가 반복의 여덟째 바퀴(`ace0e5d`. `abcd449`에서 다시 확인)의 오류 1~13 가운데 고친 것과, 소유자가 2026-12-15에 직접 정한 8-1(결정 247)과 8-4(결정 246), 오류 10의 음수 인자(결정 249), 예제 다섯을 고정합니다. 발견과 처리는 `docs/reviews/2026-12-15-review-loop-8.md`에 있습니다. 고정 자료는 `fixtures/c49/`에 있습니다. 대부분은 예시(`docs/proposals/goethe-2-examples/`)의 기능이나 어휘, 범위를 고친 것이고, `path/`는 `fixtures/c37/`의 기능을, `offpath-halt/`는 `fixtures/c48/offpath/`의 기능을 고친 것이며, 로그(`log/`, `norow/`, `norow-lifecycle/`)는 새로 쓴 것입니다. `when-count/`는 회전문 예시의 5행을 평가의 재현대로 두 행(5행과 8행, when 칸에만 `count of Blocked(turnstile)`)으로 바꾼 것, `subject-id/`는 counter 예시의 I2를 `for every counter in counters: counter.id equals c1`로 바꾸고 E1 `c1.id equals c1`을 더한 것, `chained/`는 counter 예시에 `expect: c1.value.zzz equals 1`의 예시를 더한 것, `path/`는 `fixtures/c37/till_step.goethe`의 불변식 I3을 `for every machine in machines: machine.drawer.total at most 3000`으로 바꾼 것, `uncapped/`는 counter 예시에 `Increment(c1)` 네 번 뒤 `(count of Incremented(c1)) equals 4`의 E2를 더한 것입니다. `norow/`와 `norow-lifecycle/`은 받는 사건 하나의 행을 지운 기능(`norow-lifecycle/`은 3행과 4행을 지움)과 그 사건 한 줄의 2판 로그, `offpath-halt/`는 `fixtures/c48/offpath/`의 Frozen 의 두 행의 조건을 평가할 때만 오류인 `counter.value.zzz`로 바꾼 것입니다. 아래 표의 "고치기 전"은 이 작업을 고치기 전의 검사기(`abcd449`)가 낸 것입니다.

| 사례 | 고정 자료와 바꾼 곳 | 고치기 전 |
| --- | --- | --- |
| `c49-when-count` | 오류 1. `when-count/`: 표의 when 칸에만 쓴 `count of Blocked`. 같은 표에 `Blocked`를 세는 불변식을 더했을 때와 같은 상태 76개, 전이 228개로 통과(종료 코드 0) | "횟수를 추적하지 않는 사건: Blocked"(`untracked-count`), 종료 코드 2 |
| `c49-json-subject-id` | 오류 2. `subject-id/`: 표의 대상 인스턴스의 `id`를 그 이름과 견줌. 통과(종료 코드 0) | I2가 깨지고 E1이 충돌, 종료 코드 1 |
| `c49-expect-chained` | 오류 3. `chained/`: `expect`의 `c1.value.zzz`. 결정 223의 읽을 때의 오류(`example-expect`의 조각 `value-path`), 종료 코드 2 | 그 예시의 충돌, 종료 코드 1 |
| `c49-json-field-path` | 오류 12. `path/`: 불변식의 `machine.drawer.total`. 판정(`unknown-field`, 종료 코드 2)은 그대로이고 글이 정의에 `drawer of machine.drawer`를 넘겨 읽는 길을 알림(꼴 `path`). C-54 라(결정 262)부터 한 겹이라 읽고 통과(종료 코드 0). 같은 꼴의 글은 두 겹에서 둘째 겹을 짚어 남음(`c54-expr-path-deep`) | "알 수 없는 필드: total"뿐 |
| `c49-collection-in-state` | 오류 6. `collection/`: `for every turnstile in turnstilees in Unlocked:`. 판정(종료 코드 2)은 그대로이고 `unknown-name`에 모음 이름의 규칙 | "식을 해석하지 못했습니다 (':' 가 필요함)" |
| `c49-reactions-ending`, `c49-reactions-line` | 오류 7. `ending/`, `line/`: reactions 표의 행 끝이 알 수 없는 결과, 표 안의 행이 아닌 줄. 오류 줄의 표 이름이 `reactions` | "lifecycle #5: 알 수 없는 결과", "lifecycle 안의 알 수 없는 줄" |
| `c49-audit-alone` | 오류 8. `prototype/`의 주문 접수를 `check`한 뒤의 `audit`. 조건 행이 하나뿐인 6행의 칸이 "#6: 탐색으로(도달한 값에서 조건이 늘 성립)". 판정은 그대로(종료 코드 1) | "#6: 구문으로(G와 not G)" |
| `c49-log-encoding`, `c49-json-log-encoding` | 오류 9. `log/bad.jsonl`: UTF-8이 아닌 바이트로 시작하는 로그. `file-encoding`(꼴 `log`) 한 줄, 종료 코드 2 | Traceback(`UnicodeDecodeError`), 종료 코드 1. JSON은 `internal-error`, 종료 코드 3 |
| `c49-walks-negative`, `c49-json-walks-negative`, `c49-json-length-negative` | 오류 10(결정 249). `test --walks -5`와 `--length -1`이 인자 오류, 종료 코드 2(명령줄에서는 argparse의 usage, `--json`에서는 `bad-arguments`). 장부를 쓰지 않음 | "통과, 증거 기록"을 찍고 감사가 그 기록을 무효로 침, 종료 코드 0 |
| `c49-walks-zero` | 오류 10. `test --walks 0`은 받아 전수 대조만 하고(종료 코드 0) 결과 줄이 "무작위 실행을 하지 않아(--walks 0 --length 10) 감사는 이 증거를 tested 로 치지 않습니다" | 결과 줄이 보통의 통과와 같음 |
| `c49-owner-empty` | 오류 11. `owner/`: 어휘 머리줄의 `owner:` 뒤가 빔. 오류 줄이 "owner 가 (빈칸) 입니다" | "owner 가 grammar: 입니다" |
| `c49-symbol-compare` | 오류 11. `symbol/`: `counter.value <= 5`. 오류 줄이 `at most`를 알림(`==`는 `equals`, `>=`는 `at least`) | "식을 해석하지 못했습니다 (해석되지 않은 부분이 남음)" |
| `c49-in-comma` | 오류 11. `in-comma/`: in 칸 끝의 쉼표(`Active,`). 오류 줄이 빈 항목을 말함 | "in 칸의  은(는) 어휘에 없는 상태" |
| `c49-world-colon` | 오류 11. `colon/`: 범위의 인스턴스 줄에 콜론이 없음. 오류 줄이 콜론을 넣은 꼴을 알림(꼴 `colon`) | 까닭 없는 "세계 파일을 해석하지 못했습니다" |
| `c49-log-no-row`, `c49-json-log-no-row`, `c49-json-log-no-row-lifecycle` | 오류 13. `norow/`, `norow-lifecycle/`: 표에 행이 없는 받는 사건의 로그. 판정(종료 코드 0)은 그대로이고 그 걸음을 주의 `log-no-row`(꼴 `reactions`, `lifecycle`)로 적음 | 말없이 "위반 없음" |
| `c49-resting-unknown`, `c49-json-resting-unknown` | 8-4 (가)(결정 246). `resting/`: `resting: Locked, Unlocked, Bogus`. `unknown-state`(꼴 `resting`), 종료 코드 2 | 말없이 통과, 종료 코드 0 |
| `c49-define-trailing`, `c49-json-define-trailing` | 8-4 (가)(결정 246). `define/`: `define half : Won junk`. `define-form`(조각 `trailing`), 종료 코드 2 | 말없이 통과, 종료 코드 0 |
| `c49-example-uncapped` | 8-1(결정 247). `uncapped/`: 예시가 횟수를 상한 없이 세어 `equals 4`가 통과(종료 코드 0) | 3에서 멈춰 세어 충돌, 종료 코드 1 |
| `c49-example-safe`, `c49-example-access`, `c49-example-pricing`, `c49-example-bank`, `c49-example-watch` | 예제 다섯. `docs/proposals/goethe-2-examples/`의 새 폴더 다섯의 `check`가 원고의 상태·전이 수(5/20, 64/192, 1/5, 12/96, 11/44)로 통과(종료 코드 0) | 같은 판정 |

권한으로만 닿는 폴더의 목록(오류 9의 `chmod 311` 폴더)은 사례로 고정하지 않았습니다. 사례는 파일의 권한을 정하지 못하고 root는 권한을 넘어 읽기 때문입니다. 끊긴 출력(오류 9의 `BrokenPipeError`)도 사례가 파이프를 끊지 못합니다. 둘 다 단위 시험이 봅니다. 괄호 400겹의 `RecursionError`(오류 9의 나머지)는 고치지 않았습니다. goethe-playground의 `press/test_press.py`와 `static/selftest.js`가 정의 본문을 괄호 200겹으로 싼 원고의 멈춤을 본보기로 고정하고 있어서입니다(PR의 남은 질문).

판정과 종료 코드는 그대로이고 기대 출력이 바뀐 기존 사례가 백입니다. 일흔아홉은 `check`의 머리줄이 "주문 N개, 재고 M종" 대신 "대상의 인스턴스 N개"가 된 것(오류 7), 아홉(`c01-audit-unmet`, `c01-demo-9-audit`, `c20-evidence-*` 일곱)은 `audit`의 조건 행 하나뿐인 칸이 "탐색으로(…)"(다시 만든 `checked` 증거가 없는 `c20-evidence-all-assumed`와 `c20-evidence-hand-ledger`는 "탐색하지 않음(다시 만든 checked 증거가 없음)")이 된 것(오류 8), 일곱(`c01-demo-3-test`, `c06-approval-test`, `c06-booking-test`, `c18-test-adapter-pass`, `c37-test-impl-values`, `c42-test-walk-edge`, `c44-example-basket-impl`)은 `test`의 통과 출력의 "위임 D1(예약 사건의 순서)은 순서를 무시하고 비교했습니다"가 어느 기능이든 "사건의 차례: 한 걸음에 내보낸 사건은 차례를 보지 않고 견주었습니다"가 된 것(오류 7), 여섯(`c01-no-timer`, `c03-json-negative-reached`, `c03-json-no-timer`, `c20-f13-diff-resting`, `c20-f13-json-diff-resting`, `fix-assume-timer-and-assumption`)은 타이머 탈출의 글이 "(주문 c1)" 대신 "(인스턴스 c1)"이 된 것(오류 7), `c03-json-form-errors`는 표의 진단의 `params`에 `table`이 더해진 것입니다(둘은 머리줄과 타이머 탈출이 함께 바뀜). 판정이 바뀐 기존 사례는 `c03-json-untracked-count` 하나입니다. 조건 칸에만 쓴 `count of Cancel`이 오류 1을 고쳐 추적되므로 `untracked-count`(종료 코드 2)가 아니라 통과(종료 코드 0, 포화의 주의 하나)입니다. 사례의 `cmd`의 첫 줄에 그 까닭을 적었습니다.

`test_c49_review_fixes.py`가 단위 시험입니다(77개). 오류 1은 when, does, emits 칸의 횟수와 `Model.tracked`, 표가 읽지 않는 사건의 `count`가 여전히 `untracked-count`로 멈추는 것, does와 emits 칸과 내보내는 사건의 어휘 `effect:`가 observes 에 없는 사건을 세면 when 칸처럼 `count-unknown-event`의 주의가 나는 것, 포화의 글을 고르려 상한 없이 다시 걷다 탐색 밖에서 평가가 멈추어도 판정이 그대로인 것(`offpath-halt/`)(`TableCountTest`), 오류 2는 불변식과 예시, `is not`과 다른 이름, 대상이 아닌 엔티티의 모음을 도는 변수와 `<엔티티> of <경로>`로 찾은 인스턴스와 이름(`d equals d1`, `s is not A`, `(drawer of machine.drawer) equals d1`), 다른 엔티티를 가리키는 필드(`SubjectIdTest`), 오류 3과 12는 `expect`의 값 경로와 참조 경로, 평가되지 않는 자리, 정의에 넘기는 길이 통과하는 것, 없는 필드가 먼저인 것, 불변식의 길의 글, 다른 모르는 필드는 예전 글, `guide-ai.md`의 경로 문법 줄(`ChainedFieldTest`), 오류 6은 `in <상태>`가 붙은 모음(`CollectionInStateTest`), 오류 7은 머리줄, 타이머 탈출, `test`의 줄, reactions 표의 진단 둘(`LeftoverWordsTest`), 오류 8은 `AuditAloneTest`, 오류 9는 로그의 바이트(`LogEncodingTest`), 읽을 수 없는 폴더(`FolderListingTest`. 목록을 읽는 자리를 꾸며 보고, 권한을 내려놓을 수 있으면 지시의 재현 그대로 `chmod 311`로도 봄), 끊긴 출력과 표준 오류도 같은 관인 경우(`BrokenPipeTest`), 오류 10은 `RunArgsTest`, 오류 11은 빈 `owner:`(붙여 쓴 `grammar:2`도)와 빈칸이 아닌 값(`human:`), 기호 비교와 표에 없는 두 글자 기호(`=<`, `=>`)에는 낱말을 권하지 않는 것, in 칸 끝의 쉼표와 쉼표 없이 빈 칸, 범위의 콜론(`HintTest`), 오류 13은 `NoRowTest`, 8-4는 `RestingTest`와 `DefineTrailingTest`(여러 낱말의 타입 바로 뒤의 문장 부호도), 8-1은 네 번 올린 예시, 예시의 `expect`에 포화의 주의가 붙지 않는 것, 탐색은 여전히 포화하는 것, 상한 위의 가정, 안내서의 글(`ExampleCountTest`), 예제 다섯은 원고 그대로의 통과와 상태·전이 수, 스톱워치의 사건 이름, 견적 예시의 README(`FiveExamplesTest`)를 봅니다. 그대로인 동작을 지키는 스물셋(예전 글이 맞는 자리, 모음 이름이 아닌 묶은 이름, 다른 엔티티를 가리키는 필드와 `id`, 표가 읽지 않는 횟수, 탐색 밖에서 멈춘 다시 걷기, 행이 있는 걸음, 빈 항목, 쉼표 없이 빈 in 칸, 표에 없는 두 글자 기호, 원고 그대로 통과하는 예제 따위)을 빼고 쉰넷이 고친 동작을 지킵니다. 고치기 전의 저장소(`abcd449`)에 이 시험과 고정 자료, 예제 다섯만 더해 root로 돌리면 쉰넷이 모두 실패하고 스물셋이 통과합니다. 독립 검토의 발견으로 더한 아홉 가운데 일곱(같은 관의 표준 오류, 표에 없는 두 글자 기호, 빈칸이 아닌 owner 값, 쉼표 없이 빈 in 칸, 타입 뒤의 문장 부호, does와 emits 칸, 어휘의 `effect:`)은 검토 전의 초안에서 실패하는 것을 보았습니다. 대상이 아닌 엔티티의 변수는 초안의 동작을 기록에 맞게 적은 것이고, 탐색 밖에서 멈춘 다시 걷기는 그 갈래의 `except`를 바꾼 변이에서 실패합니다.

`test_c05_constructs.py`의 둘(`between`의 끝이 횟수인 포화의 주의)은 예시의 `expect`에 쓴 식으로 보던 것이라, 8-1로 그 자리에는 주의가 없는 것을 보고 같은 식을 더한 불변식 I9에 주의가 붙는 것을 봅니다(고치기 전에는 실패). `test_c48_review_fixes.py`의 다섯을 고쳤습니다. 탐색이 걷지 않은 길의 예시(`fixtures/c48/offpath/`)는 오류 1로 표가 읽는 횟수를 끝까지 세어 평가가 멈추지 않고 포화의 알림(`form` `saturated`)이 붙고(다시 걷다 멈추는 갈래는 `offpath-halt/`로 옮겨 봄), 상한을 넘겨 센 예시의 `expect`는 8-1로 포화의 주의가 붙지 않으며, 읽지 못하는 로그는 `syntax.utf8_file`로 열므로 `syntax.open`을 바꿔 봅니다. `RunLimitTest`의 둘은 결정 249로 음수의 `--length`가 `bad-arguments`가 되어 받는 값의 예를 0으로 바꾸고, 결정 245의 상태가 "채택(일부 대체됨)"인 것을 봅니다. `test_diagnostics.py`는 `untracked-count`를 닿지 않는 코드(`UNREACHABLE`)로 옮겼습니다. 검사기의 식이 읽는 사건을 모두 세고 정의는 `count of`를 읽지 못하므로(결정 103) 그 코드는 모델의 지킴으로만 남습니다(`TableCountTest.test_the_guard_stays`).

### 평가 반복 9바퀴의 반영 (C-50)

`c50-`로 시작하는 사례입니다. 소유자가 2026-12-06에 정한 평가 반복의 아홉째 바퀴(`ae525e7`)의 오류 1~11 가운데 출력으로 지킬 수 있는 것을 고정합니다. 판정과 종료 코드는 모두 고치기 전과 같고 알림, 주의, 글만 다릅니다. 발견과 처리는 `docs/reviews/2026-12-16-review-loop-9.md`에 있습니다. 고정 자료는 `fixtures/c50/`에 있습니다. `counter/`는 counter 예시의 1행을 `counter.value becomes ((count of Incremented(counter)) + 1) since guard`(조건 `counter.value less than 4`)로, 2행의 조건을 그 부정으로 바꾸고 예시 E1, E2를 더한 것(평가의 재현 a와 오류 3), `counter-impl/`은 그 예시를 뺀 기능과 표를 그대로 옮긴 구현, `desk/`는 번호표의 어휘(`last : Number`)와 반응 표, 범위(`desk d1: last 5`), 바른 로그(평가의 재현 b와 c), `box/`는 `Push`마다 `Pushed`를 둘 내보내는 반응 표(세 번째 `Push`에서 포화된 횟수로는 조건이 0개, 실제로는 1개), `login/`은 평가의 재현의 로그인(오류 2. 다른 오류가 섞이지 않게 타이머에 `if broken: drop`을 달고 4행을 `impossible since T1`로 둠), `gate/`는 회전문 예시의 7행을 `impossible since I2`로 바꾼 기능과 세 줄의 로그(오류 4), `on-comma/`, `reactions-comma/`, `in-blank/`는 예시의 on 칸 끝의 쉼표와 빈 in 칸(오류 5), `lamp/`는 아래 한계가 1인 `(changes)` 필드를 범위에서 뺀 것(오류 6), `impl/`은 Python 클래스의 구현 넷(자식을 띄우고 멈춤, 모듈의 전역 변수로 37번째 부름에 끝남, 수량이 한계에 이르면 끝남. 오류 11. 불러올 때 자식을 띄우고 바르게 끝남. 독립 검토의 D1-5)입니다. 독립 검토의 발견으로 더한 것은 `light/`(2행의 조건만 횟수를 읽고 3, 4행은 2행을 지나야 닿는 신호등. S-1), `count-five/`(포화된 횟수로 값을 정한 뒤의 걸음의 로그. S-1), `login/log.jsonl`(Login 넷의 바른 로그. S-3), `box/log.jsonl`(세 번째 `Push`의 로그. S-6), `bump/`(`box/`에 실제로도 조건이 둘 성립하는 `Bump`를 더한 것. S-2), `glitch/`(`login/`에 실제로도 기한을 깨는 `Glitch`를 더한 것. S-2)입니다. 아래 표의 "고치기 전"은 `ed15429`(goethe-lang 0.3.2)의 검사기가 낸 것입니다.

| 사례 | 무엇을 보는가 | 고치기 전 |
| --- | --- | --- |
| `c50-limit-saturated`, `c50-json-limit-saturated` | 오류 1의 a. `counter-fit/`: 통과(종료 코드 0)에 lint의 `does` 칸의 `count-over-cap`(꼴 `cell`), [2/4]의 "담는 자리의 한계 확인이 포화된 횟수 Incremented(c1) 을(를) 읽었습니다…"(`saturated`의 꼴 `limit`)와 실제 횟수로 값이 6이 되는 아홉 걸음. 오류 3의 예시 E2까지 둔 `counter/`는 C-106(결정 486)부터 충돌이라 `c106-check-undefined`가 봄 | 같은 통과, 두 줄 모두 없음 |
| `c50-vacuous-saturated` | 오류 1의 b. `desk/`: "[reactions #2] 공허함 …. 포화된 횟수 Issued(d1) 을(를) 읽은 판정이라 실제 횟수로는 다를 수 있습니다"와 lint의 필드와 견준 횟수 둘(꼴 `field`), `emits` 칸 하나. 종료 코드 1 | 같은 공허함, 알림과 lint 없음 |
| `c50-guard-saturated` | 오류 1. `box/`: "조건이 정확히 하나만 성립해야 하는데 0개가 성립합니다. 포화된 횟수 Pushed(b1) …". 실제로도 닿지 않는 2행의 공허함에는 붙지 않음. 종료 코드 1. lint의 줄이 `reactions #1`, `reactions #2` | 알림 없음, lint의 줄이 `lifecycle #1`, `lifecycle #2` |
| `c50-test-saturated` | 오류 1의 c. `counter-impl/`: 불일치(사건 11개의 반례)에 같은 알림. 종료 코드 1. C-51(결정 250)부터는 무작위 실행이 상한 없이 걸어 통과(종료 코드 0). 실제 횟수로는 값 6이 한계 밖인 걸음을 건너뛴 수의 주의가 붙음(C-51의 독립 검토) | 알림 없음 |
| `c50-monitor-saturated` | 오류 1의 c. `desk/`의 바른 로그: `발견` 넷에 같은 알림. 종료 코드 1. C-51(결정 250)부터는 `monitor`가 상한 없이 세어 위반 없음(종료 코드 0) | 알림 없음 |
| `c50-within-saturated` | 오류 2. `login/`: "[L1] … 성립시킬 타이머가 걸려 있지 않습니다 (s1 의 상태 In). 포화된 횟수 Login(s1) 을(를) 읽은 판정이라 실제 횟수로는 성립할 수 있습니다". 종료 코드 1 | 알림 없음 |
| `c50-monitor-impossible`, `c50-json-monitor-impossible` | 오류 4. `gate/`: "위반 없음"(종료 코드 0)에 주의 `log-impossible-row` | 주의 없음 |
| `c50-on-comma`, `c50-reactions-on-comma`, `c50-in-blank` | 오류 5. "on 칸의 쉼표 앞이나 뒤에 사건이 없습니다…"(종료 코드 1, 2), "in 칸이 비었습니다…"(종료 코드 2) | "observes 에 없는 수신 사건 ", "on 칸의 사건 가운데  이(가) …", "in 칸의  은(는) 어휘에 없는 상태입니다" |
| `c50-world-unwritten` | 오류 6. `lamp/`: "필드 level 을(를) 적지 않아 검사기가 값 0 을 두었는데, 0 이(가) Level 의 한계 1~3 밖입니다. 이 필드의 값을 적습니다", 종료 코드 2 | "필드 level 의 값 0 이(가) Level 의 한계 1~3 밖입니다" |
| `c50-test-unconfirmed` | 오류 11. `impl/global_service.py`: "구현의 프로세스가 끝났습니다 (종료 코드 9). 이 반례만 새 프로세스에 넣었을 때는 끝나지 않았습니다. 대조 사이에 남는 상태(전역 변수 따위)가 의심됩니다". 종료 코드 1 | 뒤의 두 문장 없음 |
| `c50-vacuous-transitive` | 독립 검토의 S-1. `light/`: 2, 3, 4행의 공허함 모두에 "포화된 횟수 Tick(l1) …". 종료 코드 1 | 알림 없음(반영의 초안에서는 2행에만) |
| `c50-monitor-deadline-saturated` | 독립 검토의 S-3. `login/`의 바른 로그: "기한 L1 위반: … 포화된 횟수 Login(s1) 을(를) 읽은 판정이라 실제 횟수로는 성립할 수 있습니다". 종료 코드 1. C-51(결정 250)부터는 위반 없음(종료 코드 0) | 알림 없음 |
| `c50-monitor-guard-saturated` | 독립 검토의 S-6. `box/`의 로그: 일곱째 줄을 해석하지 못한 줄("… 0개가 성립합니다")에 "포화된 횟수 Pushed(b1) …". 종료 코드 2. C-51(결정 250)부터는 조건이 실제 횟수로 하나 성립해 위반 없음(종료 코드 0) | 알림 없음 |

오류 6의 빈 괄호는 기존 사례 `c06-approval-questions`가, 어댑터의 JSON 표기는 `test_c18_adapter.py`가 봅니다. 오류 10(시간 제한 600초)과 오류 11의 남는 자식, 오류 7의 장부, 오류 8과 9의 문서는 사례가 시간 제한과 프로세스와 폴더를 정하지 못해 단위 시험이 봅니다.

판정과 종료 코드는 그대로이고 기대 출력이 바뀐 기존 사례가 서른둘입니다. 서른하나는 진단의 `repairs.allowed`에 `guide-ai.md` §8의 할 일의 새 문장이 더해진 것입니다. 포화된 판정이면 고치지 말고 보고하라는 문장이 열여덟(`c03-json-closure`, `c03-json-demo-4-test-buggy`, `c03-json-demo-8-monitor-late`, `c03-json-guard-gap`, `c03-json-monitor-findings`, `c03-json-negative-reached`, `c03-json-no-timer`, `c03-json-vacuous-row`, `c06-json-per-line-list`, `c18-test-adapter-protocol-json`, `c20-compare-json-test-dies`, `c20-f13-json-diff-resting`, `c20-f13-json-diff-vocab`, `c20-f13-json-diff-world`, `c31-json-monitor-hours`, `c37-log-json-item`, `c37-log-json-violation`, `c37-test-impl-json-coin`)에, 칸의 빈 항목이나 빈 칸이면 쉼표를 지우거나 칸을 채우라는 문장이 이름의 오류(`references`의 행) 열다섯(`c03-json-closure`, `c03-json-demo-2-check-missing-row`, `c03-json-demo-6-diff`, `c03-json-invariant-broken`, `c03-json-negative-subtraction`, `c03-json-no-timer`, `c20-f13-json-diff-both-fail`, `c20-f13-json-diff-old-fails`, `c20-json-given-circular`, `c20-json-handled-form`, `c20-json-handled-self`, `c20-json-references`, `c37-answers-in-unknown`, `c37-switch-json-next-unknown`, `c49-json-resting-unknown`)에 더해졌습니다(둘은 겹침). `c06-approval-questions`는 빈 괄호 `[d1 의 주문 내용: ]`가 빠진 것입니다.

`test_c50_review_fixes.py`가 단위 시험입니다(56개). 오류 1은 lint의 칸과 필드의 `count-over-cap`, 가정이 묶은 받는 사건의 횟수에는 칸의 주의가 없는 것(가정이 있을 때와 없을 때를 견줌), 평가의 재현 a의 한계의 주의와 그 아홉 걸음, 재현 b의 공허함, `box/`의 '조건이 정확히 하나만'과 실제로도 닿지 않는 행의 공허함, 재현 c의 `test`와 `monitor`의 알림과 실제로 틀린 구현과 로그에는 붙지 않는 것(`SaturatedCellTest`), 오류 2는 기한의 줄과 같은 식의 `always`, 실제로 어긋난 기한(`WithinTest`), 독립 검토의 S-1, S-2, S-3, S-5, S-6은 포화된 행을 지나야 닿는 행의 공허함, 포화된 값 뒤의 `monitor`의 걸음, `monitor`의 기한 위반, 해석이 멈춘 로그의 줄, 실제로 나는 '조건이 정확히 하나만'과 기한의 시나리오, `between`의 필드(`ReviewSaturatedTest`), 오류 3은 주의와 그 자리와 사람용 출력(`ExampleStepTest`), 오류 4는 주의와 `ignored` 행(`ImpossibleRowTest`), 오류 5는 세 자리의 글과 모르는 사건 이름, 독립 검토의 T-1, T-2, T-9는 쉼표 없이 빈 on 칸, 쉼표 곁의 오타, 이름 없는 reactions 행의 쉼표와 빈 on 칸, 한 번만 나는 줄(`EmptyItemTest`), 오류 6은 네 글과 적은 필드, `is not`이 수에서 통과하는 것, Python 클래스의 값의 표기(`TextTest`), 오류 7은 README의 명령대로 `check`를 돌리고 폴더마다 장부를 둔 예시 폴더의 사본에서 C-48과 C-49의 폴더 시험이 통과하고 점으로 시작하지 않는 남는 파일에는 실패하는 것(`LedgerTest`), 오류 1과 2는 두 안내서의 포화의 글(`guide-human.md`의 기한, `guide-ai.md` 8절의 할 일과 `saturated` 행), 오류 8과 9는 문서의 글과 겹친 예시 번호의 `check`와 `diff`, `\r\n`으로 답하는 어댑터(`DocsTest`), 오류 10은 이름이 `.py`인 어댑터와 `handle`에서 멈춘 구현(시간 제한 3초. `LoadingTimeoutTest`), 오류 11은 `/proc`에서 찾는 남은 자식(시간 제한 뒤와 바르게 끝난 뒤), 전역 변수로 끝나는 구현과 그 반례로 다시 끝나는 구현, 독립 검토의 D1-1, D1-2는 확인이 시간 제한에 걸려도 남는 불일치, 다시 띄운 프로세스의 시간 제한 글(`PythonClassPathTest`. 둘은 시간 제한을 흉내 냄)을 봅니다. 자식을 띄우는 시험은 시험마다 새 표시를 쓰고 끝나면 그 표시의 프로세스를 끝냅니다. 고치기 전의 저장소(`ed15429`)에서 돌리면 열여섯이 통과하고 마흔이 실패합니다. 통과하는 것은 그대로인 동작을 지키는 열셋(`\r\n`으로 답하는 어댑터, 모르는 사건 이름, `ignored` 행, 점으로 시작하지 않는 남는 파일, `handle`에서 멈춘 구현의 시간 제한 글, 그 반례로 다시 끝나는 구현, 실제로 틀린 구현, 실제 횟수로도 닿지 않는 행의 공허함, 실제로 틀린 로그, 적은 필드의 값, `is not`이 수에서 통과함, 실제로 어긋난 기한, 같은 식을 `always`에 둔 것)과, 반영의 초안이 들였다가 독립 검토가 찾아 고친 회귀를 막는 셋(쉼표 없이 빈 on 칸, 쉼표 곁의 오타, 다시 띄운 프로세스의 시간 제한 글)입니다. 독립 검토의 발견으로 더하거나 고친 시험은 검토 전의 초안에서 실패하는 것을 보았습니다. 초안이 이미 바르게 하던 것을 지키는 둘(가정이 묶은 횟수, 바르게 끝난 뒤의 자식)은 초안에서 통과하고 `ed15429`에서 실패합니다. 사례는 `c50-` 열일곱이 `ed15429`에서 모두 실패하고, 독립 검토로 더한 셋은 초안에서도 실패합니다.

기존 시험에서 바꾼 것은 여덟입니다. `test_c48_review_fixes.py`의 `EightExamplesTest`와 `test_c49_review_fixes.py`의 `FiveExamplesTest`는 점으로 시작하는 파일을 빼고 견줍니다(오류 7). `test_c18_adapter.py`의 관찰 값 둘은 JSON의 표기를, `test_c49_review_fixes.py`의 기호 비교는 `A is not B`를, 빈 in 칸은 새 글을(이름도 `test_a_blank_in_cell_says_it_is_blank`로), `test_c37_answers.py`의 `StoreMembers`는 적지 않은 필드의 새 글을 봅니다(오류 5, 6). `test_c48_review_fixes.py`의 `SaturationDocsTest`는 `guide-ai.md`의 `saturated` 행을 그 끝(`|`)까지 보지 않습니다(오류 1로 행의 뜻을 이어 적음).

### 평가 반복 9바퀴의 소유자의 답 (C-51)

`c51-`로 시작하는 사례입니다. 소유자가 2026-12-16에 평가 반복 9바퀴의 설계 변경 9-1, 9-2와 PR #186의 남은 질문 3, 예제 셋에 답한 것(결정 250~253)을 고정합니다. 처리는 `docs/reviews/2026-12-16-review-loop-9.md`의 4절에 있습니다. 고정 자료는 `fixtures/c51/`에 있습니다. `report/`는 counter의 기능에 `Report`가 `count of Incremented`를 그대로 싣는 행과 `at most 5`의 불변식을 둔 것과 그것을 옮긴 구현(전수 대조에서 나는 불일치), `at-most/`는 `at most 4 in total`의 가정을 둔 기능과 그것을 실제로 깨는 로그, `resting/`은 counter 예시의 머리줄을 바꾼 여섯(빈 항목 셋, 빈 목록, 콜론 없음, `resting` 없음), `state/`는 회전문 예시의 `observes`의 `state` 줄을 모르는 엔티티와 필드(`unknown`)와 `<엔티티>.<필드>`가 아닌 이름(`bare`)으로 바꾼 것, `count/`는 불변식이 사건 `Zap`을 세는 기능(`zap.goethe`. counter의 어휘에는 없음)과 `Zap`을 선언한 어휘(`counter_zap.goethe`. 어휘에만 있고 `observes`에 없음), `walks-negative/`와 `length-negative/`는 `tested_impl`에 음수를 적은 장부, `monitor-undefined/`는 C-50의 `counter-impl/`의 진술에 넣으면 실제 횟수로는 `Counter.value`가 6이 되는 로그(받은 사건 열다섯), `walk-undefined/`는 `report/`의 행 3과 I1이 `Report`의 횟수를 읽게 바꾼 기능과 일곱 번째 `Report`부터 n=0을 내는 구현(실제 횟수로는 일곱 번째 `Report`에서 `Reported`의 n이 한계 밖이라 진술이 다음 상태를 정하지 못함. C-51의 독립 검토)입니다. 아래 표의 "고치기 전"은 `5d0646d`(C-50 뒤)의 검사기가 낸 것입니다.

| 사례 | 무엇을 보는가 | 고치기 전 |
| --- | --- | --- |
| `c51-test-exhaustive-saturated` | 9-1. 전수 대조에서 나는 불일치(사건 5개)에는 "포화된 횟수 Incremented(c1) 을(를) 읽은 판정이라 실제 횟수로는 다를 수 있습니다"가 그대로 붙음. 종료 코드 1 | 같음 |
| `c51-test-walk-undefined` | 9-1과 독립 검토. 무작위 실행이 상한 없이 걸어 진술이 다음 상태를 정하지 못하는 걸음을 건너뛰고, 그 수와 처음 시나리오를 `saturated`의 꼴 `walk`의 주의로 알림. 종료 코드 0 | 무작위 실행의 불일치(사건 6개)에 포화의 알림, 종료 코드 1 |
| `c51-monitor-undefined` | 9-1과 독립 검토. `monitor`가 상한 없이 세어 진술이 다음 상태를 정하지 못하는 줄(29번째, `Counter(c1).value` 6이 한계 0~5 밖)에서 `log-syntax`(`undefined`)로 멈춤. 종료 코드 2 | 포화된 횟수로 걸어 포화의 알림이 붙은 `발견` 둘, 종료 코드 1 |
| `c51-monitor-at-most` | 9-1. 상한 없이 세어 "가정 A1 이(가) 깨진 것이 관측되었습니다". 종료 코드 1 | 포화된 횟수로 "진술이 요구한 출력이 없습니다: Decremented(c1)" |
| `c51-json-resting-trailing`, `c51-resting-leading`, `c51-resting-double` | 9-2. `resting:`의 빈 항목: `unknown-state`(꼴 `resting-empty`) "lifecycle 머리줄의 resting: 의 쉼표 앞이나 뒤에 상태가 없습니다…", 종료 코드 2 | 통과(종료 코드 0. 마지막은 "Active 을(를) 두 번 적었습니다"의 주의) |
| `c51-json-resting-blank` | 9-2. 빈 `resting:`: `unknown-state`(꼴 `resting-blank`), 종료 코드 2 | 머무는 상태가 없는 표로 읽어 닫힘 검사와 탐색의 오류, 종료 코드 1 |
| `c51-json-resting-colon`, `c51-resting-missing` | 9-2와 가장 좁은 꼴. 콜론 없는 `resting Active`와 `resting`이 없는 머리줄: `row-form`(조각 `resting-colon`, `resting-missing`), 종료 코드 2 | 같은 오류, 종료 코드 1 |
| `c51-json-state-undeclared`, `c51-state-bare` | 9-2. `observes`의 `state` 줄의 모르는 엔티티와 필드, `<엔티티>.<필드>`가 아닌 이름: `state-undeclared`(꼴 없음, `field`, `path`), 종료 코드 2 | 통과(종료 코드 0) |
| `c51-json-count-undeclared` | 9-2. 어휘에 없는 사건의 `count of`: `count-undeclared`, 종료 코드 2 | 주의 `count-unknown-event`, 종료 코드 0 |
| `c51-json-count-unobserved` | 9-2. 어휘에 있고 `observes`에 없는 사건은 주의 `count-unknown-event` 그대로. 종료 코드 0 | 같음 |
| `c51-ledger-walks-negative`, `c51-json-ledger-walks-negative`, `c51-json-ledger-length-negative` | 186-3. 장부의 음수: `ledger-syntax`(조각 `tested_min`) "기능 PlaceOrder 의 tested_impl 의 walks -5 이(가) 0 보다 작습니다(test 의 --walks 는 음수를 받지 않습니다)", 종료 코드 2 | 감사가 "tested 증거를 무효로 처리했습니다 … (--walks -5 --length 3)", 종료 코드 1 |
| `c51-example-billing`, `c51-example-water`, `c51-example-review` | 예제 43, 44, 46이 원고 그대로 `check`를 통과(종료 코드 0) | 같음(예제가 없었음) |

기대 출력이 바뀐 기존 사례가 열다섯입니다. `c50-test-saturated`, `c50-monitor-saturated`, `c50-monitor-deadline-saturated`, `c50-monitor-guard-saturated`는 종료 코드가 1, 1, 1, 2에서 0이 되었고(위 C-50의 표. `c50-test-saturated`에는 건너뛴 걸음의 주의가 붙음), `c50-monitor-impossible`과 그 JSON 사례는 `monitor`가 더는 내지 않는 lint의 `count-over-cap`이 빠졌습니다. 다섯(`c03-json-demo-8-monitor-late`, `c03-json-monitor-findings`, `c31-json-monitor-hours`, `c37-log-json-item`, `c37-log-json-violation`)은 `repairs.allowed`에서 안내 `observed`의 포화의 문장이 빠졌습니다. `c03-lint`와 `c03-json-lint`는 고정 자료 `c03_lint.goethe`의 I4의 오타(`PaymentRequest`)를 `PaymentRequested`로 고쳐 주의 넷이 셋이 되었습니다(오타 그대로면 이제 `count-undeclared`). `c20-f13-diff-subject`와 `c20-f13-json-diff-subject`는 없는 필드 `Order.state`를 적은 `observes`의 줄의 `state-undeclared` 한 줄이 더해졌습니다(종료 코드 2 그대로).

`test_c51_review_answers.py`가 단위 시험입니다(43개). 9-1은 표를 옮긴 구현이 통과하고 실제로 틀린 구현은 그대로 잡히며 전수 대조의 불일치는 알림을 지키고 상한 없는 모형이 기억을 나누지 않는 것, 진술이 정하지 못하는 걸음을 건너뛴 주의(`walk-undefined/`와 C-50의 `counter-impl/`)와 모든 걸음이 정해지면 그 주의가 없는 것, 무작위 실행에서 구현이 예외를 낸 반례를 실제 횟수로 적는 것(`UncappedTestWalkTest`), C-50의 바른 로그 넷의 통과와 틀린 로그, 깨지는 `at most`의 가정, 진술이 정하지 못하는 줄에서 멈추는 로그, `monitor`에 `count-over-cap`이 없는 것과 지운 꼴과 조각(`UncappedMonitorTest`), 9-2는 `resting:`의 빈 항목 셋과 오타 곁의 빈 항목, 빈 목록, 콜론 없음, `resting` 없음, 상태 필드의 이름이 `resting`인 머리줄, 바른 머리줄과 오타의 글(`RestingTest`), `state` 줄의 모르는 이름, `<엔티티>.<필드>`가 아닌 이름, 두 번 적은 이름이 한 번 나는 것, `state : none`, 예제 스물여섯의 `state` 줄(`ObservedStateTest`), 불변식의 `count of`, 어휘에만 있는 사건의 주의, 횟수를 읽는 모든 자리(표의 `when`, `does`, `emits` 칸, 예시, 기한, 반응 표)와 어휘의 `effect:`, `observes`의 `emitted`에만 적은 사건, `c03_lint.goethe`의 오타(`CountUndeclaredTest`), 186-3은 음수 셋을 두 꼴의 장부로 네 명령이 읽는 것, 0과 다른 열쇠(`seed`, `max_states`), 감사의 다시 돌리는 줄이 나지 않는 것(`LedgerNegativeTest`), 예제는 폴더와 원고 그대로의 통과와 소유자가 확인한 값과 README의 수(`ThreeExamplesTest`), 결정 250~253과 평가 기록의 덧붙임(`DecisionTest`)을 봅니다. 고치기 전의 검사기(`5d0646d`)에 이 반영의 문서와 고정 자료를 얹어 돌리면 열아홉이 통과하고 스물넷이 실패합니다. 통과하는 것은 그대로인 동작을 지키는 열셋(실제로 틀린 구현, 전수 대조의 알림, 기억을 나누지 않는 모형, 모든 걸음이 정해지는 구현, 틀린 로그, 바른 머리줄, 오타의 글, `state : none`, 어휘에만 있는 사건의 주의, `emitted`에만 적은 사건, 고친 고정 자료, 0, 다른 열쇠)과 문서와 예제를 보는 여섯입니다. 사례는 스물 가운데 열다섯이 `5d0646d`에서 실패하고, 그대로인 동작을 지키는 다섯(`c51-test-exhaustive-saturated`, `c51-json-count-unobserved`, 예제 셋)은 통과합니다.

기존 시험에서 바꾼 것은 열입니다. `test_c50_review_fixes.py`의 `test_the_test_mismatch`, `test_monitor_on_a_right_log`, `test_monitor_after_a_saturated_value`, `test_monitor_deadline`, `test_monitor_stops_on_a_saturated_guard`는 종료 코드 0과 오류 없음을 보고, `DocsTest`의 `guide-human.md`의 글은 전수 대조의 불일치에만 붙는 알림과 상한 없이 세는 자리(결정 247, 250)를 봅니다. `test_c47_review_fixes.py`의 `test_what_test_takes_is_judged_as_before`는 0만 보고(음수는 결정 252), `test_c49_review_fixes.py`의 `RestingTest`는 빈 항목과 빈 목록이 오류인 것을(이름도 `test_empty_items_became_errors`로), `TableCountTest`의 두 시험은 주의를 지키려고 어휘에 `Blockd`를 선언합니다.
### 평가 반복 10바퀴의 반영 (C-52)

`c52-`로 시작하는 사례입니다. 프로젝트 세션의 평가 반복 10바퀴(`5d0646d`를 평가)의 오류 일곱과, 소유자가 2026-12-16과 12-17에 답한 설계 변경 10-1, 10-2와 PR #189의 남은 질문 5, 예제 넷(결정 254~257)을 고정합니다. 처리는 `docs/reviews/2026-12-17-review-loop-10.md`에 있습니다. 고정 자료는 `fixtures/c52/`에 있습니다. `delivery/`는 지시가 준 `KitchenFlow`의 배달 시험 자료(가정 A1이 `drop, emit AssumptionAlert`. 상태 4개, 전이 17개로 통과)와 둘째 `Pickup`이 넘긴 칸으로 가는 로그 둘(경보 없음과 있음), `alert/`는 같은 기능의 A1을 `drop` 없는 `emit AssumptionAlert`로 바꾼 것과 `impossible` 행과 넘긴 칸에 닿는 로그, `norow/`는 그 기능에서 10행이 `Cancelled`를 빼 행이 없는 칸이 생긴 것과 그 칸에 닿는 로그, `depot/missing.world`는 묶음 출고(예제 49)의 범위에 선반에 없는 이름 `C`를 적은 것, `negative/`는 counter의 1, 2행이 `count of Incremented`를 읽는 기능, `frozen/`은 counter의 어휘와 기능에 상태 `Frozen`을 더하고 네 행의 in 칸을 `Active, Frozen`으로 묶은 것, `unknown/`은 세 상태를 묶은 행의 on 칸에 모르는 사건 `Zap`을 더한 PIN 잠금(`zap.goethe`)과 on 칸의 오타 `Entr`(`entr.goethe`), `observes/`는 counter의 `observes` 줄을 바꾼 다섯(`received`, `emitted`, `state` 줄의 빈 항목, 빈 `state :`, `state : none`), `impl/fork_service.py`는 `handle`에서 fork 한 자식이 답의 관을 쥔 채 600초 자고 부모는 종료 코드 7로 끝나는 구현(`C52_SETSID`가 있으면 자식이 setsid 함)입니다. 독립 검토가 찾은 것을 고치며 더한 것은 단위 시험만 씁니다. `lookup_unused/`는 C-37의 pantry에 기능이 부르지 않는 정의의 `supplier of line.sku`를, `lookup_param/`은 묶음 출고에 매개변수 `s: Shelf`의 `supplier of s.sku`를 더한 것, `reactions/`는 마이너스 통장(예제 47)의 reactions 표에 가정이 막는 `Poke`를 묶은 5행을 더한 것, `negative_guard/`는 counter의 1, 2행의 조건이 한계 밖의 값을 낼 수 있는 정의 `after_one`을 부르는 것, `negative_other/`는 `negative/`에 포화된 횟수를 읽지 않고 값을 넘기는 `Bump`의 5, 6행을 더한 것, `after/`는 `delivery/`의 기능에 A2(`Arrive: only after Pickup`)를 더한 것과 넘긴 칸으로 `Pickup`이 간 뒤 `Arrive`가 오는 로그, `impl/daemon_service.py`는 띄울 때 표준 오류를 쥐는 새 세션의 자식을 남기는 장바구니 구현, `impl/chatty_host.py`와 `impl/quiet_service.py`는 쉬지 않고 줄을 쓰는 가짜 `implhost`와 그것이 띄운다고 치는 구현입니다. 아래 표의 "고치기 전"은 `3dd7c59`(C-51 뒤)의 검사기가 낸 것입니다.

| 사례 | 무엇을 보는가 | 고치기 전 |
| --- | --- | --- |
| `c52-example-depot` | 오류 1. 예제 49의 범위를 정의 `shelf of line.sku`가 찾는 `Shelf`에서 보아 통과(5/20) | "범위 small 의 주문 b1 이(가) 범위에 없는 재고 A 을(를) 가리킵니다" 셋, 종료 코드 2 |
| `c52-depot-missing-shelf`, `c52-json-questions-depot-missing-shelf` | 오류 1. 없는 이름은 `unknown-stock`(꼴 `entity`) "범위 small 의 Batch b2 이(가) 범위에 없는 Shelf C 을(를) 가리킵니다". `check`와 `questions`가 같은 길. 종료 코드 2 | 바른 이름 A, B까지 "범위에 없는 재고", 종료 코드 2 |
| `c52-delivery-check` | (라)의 시험 자료가 4/17로 통과하고, 넘긴 칸 탓에 닿지 않는 칸을 묶은 7, 8, 9, 11행에 결정 254의 주의. 종료 코드 0 | 같은 통과에 주의 없음 |
| `c52-monitor-handed-count` | 오류 2. 넘긴 칸으로 간 둘째 `Pickup`도 A1의 `at most 1 in total`에 세어 "가정 A1 이(가) 깨진 것이 관측되었습니다"와 경보가 없다는 발견. 종료 코드 1 | "가정과 기한이 지켜졌습니다", 종료 코드 0 |
| `c52-json-monitor-handed-count-alert` | 오류 2. 경보가 있는 로그는 가정의 발견 하나. 종료 코드 1 | 가정의 발견은 없이 "진술에 없는 출력 AssumptionAlert(o1)" 하나 |
| `c52-monitor-impossible-alert`, `c52-monitor-handed-alert`, `c52-monitor-no-row-alert` | 오류 3. `drop` 없는 가정이 깨진 사건이 `impossible` 행, 넘긴 칸, 행이 없는 칸에 닿아도 `if broken`의 경보를 기대해 발견은 가정 하나. 종료 코드 1 | 가정의 발견(넘긴 칸은 그것도 없음)과 "진술에 없는 출력 AssumptionAlert(o1)" |
| `c52-negative-saturated`, `c52-json-negative-saturated` | 오류 4. 포화된 횟수 탓의 "값이 정해지지 않음"에 포화의 알림(꼴 `saturated`)과 그 걸음의 행(`lifecycle #1`, `row` `"1"`). 종료 코드 1 | `[lifecycle]`에 알림 없음, `row`는 `null` |
| `c52-unknown-event-once` | 오류 7의 가. 세 상태를 묶은 행의 `Zap`은 한 줄. 종료 코드 1 | 같은 줄 셋 |
| `c52-on-typo-first` | 오류 7의 나. on 칸의 `Entr`가 `observes`에 없다는 줄이 그 행의 이름 오류보다 먼저. 종료 코드 2 | 이름 오류만 |
| `c52-unreached-cells`, `c52-json-unreached-cells` | 10-1. `Frozen`의 칸에 닿지 않는 네 행에 주의 `unreached-cells`. 종료 코드 0 | 말없이 통과 |
| `c52-audit-unreached-cells` | 10-1. 준비 단계(`setup`)의 `check`로 증거를 쌓은 뒤 `audit`의 '이 단위가 기대는 것'에 "닿지 않은 칸" 넷. 종료 코드 1(승인되지 않은 진술) | "닿지 않은 칸"이 없음 |
| `c52-observes-received-comma`, `c52-observes-emitted-comma`, `c52-json-observes-state-comma`, `c52-observes-state-blank` | #189-5. 빈 항목과 빈 `state :`는 `observes-empty`(꼴 `received`, `emitted`, `state`, `state-blank`), 종료 코드 2 | 통과(종료 코드 0) |
| `c52-observes-state-none` | #189-5. `state : none`은 그대로 받음. 종료 코드 0 | 같음 |
| `c52-example-overdraft`, `c52-example-signoff`, `c52-example-bedside` | 예제 47, 48, 50이 원고 그대로 `check`를 통과(81/648, 18/72와 `Duplicate`의 포화의 주의, 9/27과 lint의 I3). 종료 코드 0 | 같음(예제가 없었음) |

기대 출력이 바뀐 기존 사례가 스물여섯입니다. 판정과 종료 코드는 모두 그대로입니다. 열여섯(`c03-json-negative-reached`, `c03-json-negative-subtraction`, `c20-f13-diff-vocab`, `c20-f13-json-diff-vocab`, `c20-f13-json-diff-world-hide`, `c37-json-basis`, `c37-limit-exceeded`, `c37-questions-as`, `c37-questions-as-step`, `c37-questions-as-table`, `c37-store-member`, `c37-switch-json-scope-edge-compare`, `c37-table-json-effect-any`, `c37-table-questions`, `c37-table-questions-does`, `c37-table-questions-word`)은 오류 4로 "값이 정해지지 않음"에 그 걸음의 행 번호가 붙고(`questions`의 "⇒ lifecycle, lifecycle #1 … 위반"이 "⇒ lifecycle #1 … 위반"이 됨) `repairs.allowed`에 할 일의 문장이 더해졌습니다. 다섯(`c01-guard-overlap`, `c06-booking-check`, `c06-booking-audit`, `c20-json-saturated`, `fix-assume-timer-and-assumption`)은 결정 254의 주의(`audit`는 "닿지 않은 칸")가 더해졌고, 일곱(`c03-json-closure`, `c03-json-guard-gap`, `c03-json-vacuous-row`, `c06-json-per-line-list`, `c20-f13-json-diff-vocab`, `c20-f13-json-diff-world`, `c20-json-saturated`. 둘은 위와 겹침)은 `공허함` 행의 할 일로 `repairs.allowed`가 바뀌었습니다.

`test_c52_review_fixes.py`가 단위 시험입니다(47개). 오류 1은 예제 49의 통과, 없는 이름을 `check`, `questions`, `test`, `diff`가 같은 글과 줄로 내는 것, 주문과 재고의 글이 그대로인 것(검사기를 돌려 봄), 기능이 부르지 않는 정의의 조회는 보지 않는 것, 경로 앞의 엔티티를 매개변수의 타입으로 정하는 것(`ItemLookupTest`), 오류 2는 경보가 없는 로그와 있는 로그, `Pickup` 하나는 그대로 통과하는 것, 넘긴 칸의 `Pickup`이 `only after Pickup`의 앞 사건으로 세어져 그 뒤의 `Arrive`가 가정을 깨지 않는 것(예전에는 종료 코드 1), `check`의 4/17(`HandedCountTest`), 오류 3은 `impossible` 행, 넘긴 칸, 행이 없는 칸과 `drop` 없는 가정의 `check`가 그대로 통과하는 것(`IfBrokenEmitTest`), 오류 4는 재현의 글과 자리, 포화가 아닌 같은 진단의 행 번호, 조건을 평가하다 값이 정해지지 않은 걸음의 행 번호, 같은 자리에서 포화된 횟수를 읽은 걸음 뒤에 숨은 실제의 넘침을 찾아 그 행과 시나리오를 알림 없이 내는 것(`explore.other_wd`), `guide-ai.md` §8의 할 일(`SaturatedNegativeTest`), 오류 5는 fork 한 자식과 setsid 한 자식이 있어도 60초 안에 "구현의 프로세스가 끝났습니다 (종료 코드 7)"의 불일치로 끝나고 표준 오류에 스레드의 예외가 없는 것(`ForkedChildTest`. 그룹의 자식은 끝나 있음. setsid 한 자식은 시험이 끝냄)과, 줄을 읽는 동안 닫기를 400번 되풀이해도 읽는 스레드가 예외를 내지 않는 것(`ReaderRaceTest`), 오류 6은 바깥 제한을 8초로 줄여 다시 돌리는 `test`가 제한에 걸려도 그 `test`와 `implhost`와 C-50의 `spawn_service.py`가 띄운 프로세스가 남지 않는 것과, SIGTERM을 막은 `test`를 SIGKILL로 끝낼 때도 새 세션의 `implhost`까지 끝내는 것, 바깥 제한이 안쪽 제한보다 긴 것, 표준 오류를 쥔 새 세션의 자식이 있어도 다시 돌리기가 곧 돌아오는 것(`AuditRerunTimeoutTest`), `audit`처럼 다시 돌리는 프로세스가 SIGTERM, SIGHUP, Ctrl-C로 끝나도 그 `test`와 구현이 남지 않는 것과, 그 신호가 `test`를 띄우는 중(`Popen`에서 `adapter.LIVE`에 넣기까지)에 와도 `audit`이 끝날 때 그 `test`를 이미 거둔 것(`AuditRerunSignalTest`. 띄우는 중의 셋은 감싼 `Popen`이 제게 신호를 보냄), 오류 7은 행마다 한 번과 오타가 먼저인 것(`UnknownEventTextTest`), 10-1은 `check`의 주의 넷, 장부를 쓰는 `check` 뒤의 `audit`의 목록과 사람용 줄, 그런 칸이 없으면 새 열쇠가 없는 것, 상태의 수나 범위의 끝에서 끊은 탐색에는 주의가 없는 것, reactions 표의 칸은 사건만 적고 `state`가 `null`인 것, (라)의 시험 자료의 7, 8, 9, 11행(`UnreachedCellsTest`), 10-2는 두 안내서의 문장(`GuideTest`), #189-5는 다섯 꼴의 글과 줄, `state : none`, 빈 항목마다 한 번(`ObservesBlankTest`), 예제는 사례와 원고 그대로의 통과와 주의, 소유자가 확인한 값(`FourExamplesTest`)을 봅니다. 고치기 전의 검사기(`3dd7c59`)에 이 반영의 문서, 예제, 고정 자료를 얹어 돌리면 열다섯이 통과하고 서른둘이 실패합니다(띄우는 중의 신호 셋은 `3dd7c59`에서도 그 `test`를 고아로 남겨 실패). 통과하는 것은 그대로인 동작을 지키는 열하나(주문과 재고의 글, 부르지 않는 정의의 조회, `Pickup` 하나, `check`의 4/17, `drop` 없는 가정의 `check`, 닿지 않는 칸이 없을 때, 끊은 탐색, `state : none`, `audit`의 다시 돌리기가 신호로 끝날 때 셋. 부르지 않는 정의와 신호의 넷은 이 반영의 첫 판이 깨뜨렸던 것)와 문서와 예제를 보는 넷입니다. 사례는 스물넷 가운데 스물이 `3dd7c59`에서 실패하고, 그대로인 동작을 지키는 `c52-observes-state-none`과 예제 셋은 통과합니다.

기존 시험에서 바꾼 것은 셋입니다. `test_c51_review_answers.py`의 `test_the_examples_name_known_fields`와 `test_the_readme_counts`는 예시가 서른인 것을, `test_c50_review_fixes.py`의 `test_saturation_rows_in_the_ai_guide`는 `guide-ai.md` §8의 `공허함` 행을 코드 칸 "`vacuous`, `unreached-cells`"로 찾습니다(결정 254로 그 칸에 코드가 더해짐). 반영의 초안이 `tools/write_approval.py`의 범위 검사의 호출(오류 1로 인자가 늘어남)을 빠뜨린 것은 기존 시험 `test_c37_approval.py`가 잡아 고쳤습니다.


### 평가 반복 11바퀴의 반영 (C-55)

`c55-`로 시작하는 사례입니다. 프로젝트 세션의 평가 반복 11바퀴(`3a7a3ed`를 평가)의 오류 1, 2, 4와, 소유자가 2026-12-18에 답한 설계 변경 11-1, 11-2, 11-3(평가의 오류 3)과 PR #191의 남은 질문 4, 예제 넷(결정 264~268)을 고정합니다. 처리는 `docs/reviews/2026-12-18-review-loop-11.md`에 있습니다. 고정 자료는 `fixtures/c55/`에 있습니다. `bell/mute_doorbell.goethe`는 도어벨 음소거(예제 33)의 reactions 표에 `observes`에 없는 `Zap`의 9행을 더한 것, `bell/norow_doorbell.goethe`는 같은 기능에 `drop` 없는 가정 A1(`Unmute: only after Mute, at most 1 in total`, 경보 `Silenced`)을 두고 `Unmute`의 4행을 뺀 것과 그 칸에 닿는 로그 `bell/unmute_alert.jsonl`, `alert/pickup_only.jsonl`은 C-52의 `alert/`의 기능에 넣는 평가의 한 줄 로그, `forms/`는 주문 접수의 가정을 `at most -1`로, 타이머를 `at most` 없이 적은 것, `events/`는 주문 접수(`place_order.goethe`)의 가정과 타이머에 모르는 사건(`PaymentDecline`, `PaymentTimout`), 내보내는 사건(`OrderConfirmed`), `only after` 뒤의 오타(가정과 타이머에 `PaymentRequestd`), 빈 항목(가정과 타이머)을 적은 일곱과 구독 일시정지(예제 56)의 A1을 `Resume, Goo`, `Halted`, `Resume, :`로 바꾼 셋, `state/`는 counter의 `state` 줄에 `none`을 적었으나 줄 전체가 `none` 하나가 아닌 셋(`none, Counter.value`, `Counter.value, none`, `none, none`)입니다. 아래 표의 "고치기 전"은 `28863ef`(C-52 뒤의 묶음)의 검사기가 낸 것입니다.

| 사례 | 무엇을 보는가 | 고치기 전 |
| --- | --- | --- |
| `c55-reactions-unknown-received`, `c55-json-reactions-unknown-received` | 오류 1. reactions 표의 9행의 모르는 사건은 "reactions #9: observes 에 없는 수신 사건 Zap". `--json`의 `params`에 `table`. 종료 코드 1 | "lifecycle #9: …", 종료 코드 1 |
| `c55-monitor-alert-one-line` | 오류 2. 평가의 재현. `drop` 없는 A1이 깨진 `Pickup`이 `impossible` 행에 닿은 걸음에 "상태는 그대로이고 가정의 경보 AssumptionAlert(o1) 만 판정했습니다"(C-96부터 "을(를) 판정했습니다"). 발견과 종료 코드 1은 그대로 | "아무 일도 일으키지 않았습니다 … 판정에 넣지 않았습니다" |
| `c55-monitor-reactions-no-row-alert` | 오류 2. reactions 표의 행이 없는 칸에서 경보 `Silenced`를 판정한 걸음의 글. 가정의 발견과 종료 코드 1은 그대로 | 같은 판정에 "아무 일도 일으키지 않았습니다" |
| `c55-assumption-form-minus`, `c55-timer-form` | 오류 4. `assumption-form`의 글이 가정의 꼴과 타이머의 꼴(`opaque`는 가정에만)을 덧붙임. 종료 코드 2 | 해석하지 못했다는 말만 |
| `c55-assumption-event-unknown`, `c55-timer-event-unknown`, `c55-json-assumption-event-unknown` | 11-1. 콜론 앞의 사건이 `received`에 없으면 `assumption-event`, 종료 코드 2 | 주문 접수의 가정은 4행과 10행의 `impossible`이 도달한다는 엉뚱한 오류, 타이머는 4행의 그 오류와 기한(L1)의 오류 둘(둘 다 종료 코드 1), 구독 일시정지는 통과(종료 코드 0) |
| `c55-assumption-event-emitted` | 11-1. 콜론 앞에 내보내는 사건 `Halted`. 종료 코드 2 | 통과(종료 코드 0) |
| `c55-assumption-event-after` | 11-1. `only after` 뒤의 사건이 `received`에도 `emitted`에도 없음(꼴 `after`). 종료 코드 2 | 5, 9, 11행이 공허하다는 오류와 예시 E2의 어긋남(종료 코드 1) |
| `c55-assumption-event-blank` | 11-1. 콜론 앞의 빈 항목(꼴 `empty`). 종료 코드 2 | 통과(종료 코드 0) |
| `c55-state-none-first`, `c55-state-none-last`, `c55-state-none-twice` | 11-3. 줄 전체가 `none` 하나가 아닌데 `none`을 적은 `state` 줄은 `state-undeclared`(꼴 `none`), 종료 코드 2 | 통과(종료 코드 0) |
| `c55-audit-handed-unreached` | #191-4. 준비 단계(`setup`)의 `check`로 증거를 쌓은 뒤 `audit`의 "닿지 않은 칸"에 하나도 닿지 않는 `handled by`의 5행. 종료 코드 1(승인되지 않은 진술) | 7, 8, 9, 11행만 |
| `c55-example-paystation`, `c55-example-retry`, `c55-example-fxboard`, `c55-example-plan` | 예제 52, 54, 55, 56이 원고 그대로 `check`를 통과(24/192와 lint의 I3, 39/156과 `GaveUp`의 포화, 22/154와 lint의 I1과 포화 둘, 212/736과 lint의 I2와 포화 셋). 종료 코드 0 | 같음(예제가 없었음) |

기대 출력이 바뀐 기존 사례가 일곱입니다. 종료 코드는 모두 그대로입니다. 오류 1로 `c03-json-closure`(lifecycle 표의 `unknown-received`에도 `params`의 `table`), 오류 2로 `c52-monitor-impossible-alert`, `c52-monitor-no-row-alert`, 오류 4로 `c03-json-form-errors`, `c20-f13-line-forms`, 결정 267로 `c01-guard-overlap`(8행), `c52-delivery-check`(5행)입니다.

`test_c55_review_fixes.py`가 단위 시험입니다(35개). 오류 1은 reactions 표의 행과, lifecycle 표의 행의 글이 그대로인 것, reactions 표의 행의 빈 항목(`ReactionsTableNameTest`), 오류 2는 평가의 재현, 경보가 있는 로그, lifecycle 표와 reactions 표의 행이 없는 칸, 경보가 없는 걸음의 글이 그대로인 것(`AlertStepTextTest`), 오류 4는 가정, 타이머, `opaque` 타이머의 글(`AssumptionFormTextTest`), 11-1은 주문 접수와 구독 일시정지의 고정 자료 열의 글과 줄, `check`, `test`, `questions`, `diff`, `monitor`가 같은 오류를 내는 것, 이름마다 한 번과 콜론 앞뒤의 두 꼴, 겹친 이름(`Resume, Resume`), `only after` 뒤의 내보내는 사건, `opaque` 가정이 이 오류가 아닌 것, `observes` 절이 없으면 모르는 이름은 닫힘 검사의 오류가 먼저이고 빈 항목은 이 오류인 것, 어휘에 선언한 받는 사건 `none`과 행이나 `if broken`(타이머와 `opaque` 가정)이 내보내는 `none`은 사건 이름인 것, 어느 행이나 `if broken`도 내보내지 않는 `emitted : none`의 `only after none`은 이 오류이고 글이 `none`을 사건으로 늘어놓지 않는 것(`AssumptionEventTest`), 11-3은 줄 전체가 `none` 하나가 아닌 줄 셋과 `state : none`(`StateNoneTest`), #191-4는 `check`의 주의, 닿는 `handled by` 행에는 말이 없는 것, `audit`의 목록, 예전부터 있던 시험 자료 `guard_overlap`의 넘긴 8행(`HandedUnreachedTest`), 11-2는 두 안내의 문장과 `guide-ai.md`의 줄 수(`GuideTest`), 예제는 사례와 원고 그대로의 통과와 주의, 소유자가 확인한 값, 56의 A1의 설명, `README.md`의 수(`FourExamplesTest`), 결정 264~268과 평가 기록(`DecisionTest`)을 봅니다. 고치기 전의 검사기(`28863ef`)에 이 반영의 문서, 예제, 고정 자료를 얹어 돌리면 열여덟이 실패하고(부분 시험으로 서른넷) 열일곱이 통과합니다. 통과하는 것은 그대로인 동작을 지키는 여덟(lifecycle 표의 글, reactions 표의 빈 항목의 글, 경보가 없는 걸음의 글, 이 오류가 아닌 가정, `observes` 절이 없는 진술, 사건 이름인 `none`, `state : none`, 닿는 `handled by` 행)과 문서와 예제를 보는 아홉입니다. 사례는 스물 가운데 예제 넷 말고 열여섯이 `28863ef`에서 실패합니다.

기존 시험에서 바꾼 것은 두 파일의 셋입니다. `test_c52_review_fixes.py`의 `test_the_delivery_fixture`는 결정 267로 5행이 더해진 주의를, `test_c51_review_answers.py`의 `test_the_examples_name_known_fields`와 `test_the_readme_counts`는 예시가 서른넷인 것을 봅니다.

### 2단계의 가. 함수 (C-54 가)

`c54-`로 시작하는 사례입니다. goethe 2의 2단계 단위 가(제안 문서 17.3)의 함수 파일(`function`, 6절)과, 기능이 같은 폴더의 함수를 부르는 것을 고정합니다. 고정 자료는 `fixtures/c54/`에 있습니다. `branches/`는 어휘 `Shapes`(수 타입 `Small` 0~9와 `Tiny` 0~3, 열거 타입 `Level`, 예·아니오 타입 `Flag`)와 범위(`Small` 값 다섯, `Level` 값 둘)를 쓰는 함수들, `calls/`는 어휘 `Meter`(`Gauge.level`, 사건 `Set`과 `Shown`)를 쓰는 함수 다섯과 그것을 부르는 `reactions` 표의 기능 넷, `form/`은 예시 폴더의 어휘 `Basics`를 쓰는 읽기의 오류와 `requires`의 `between`(열하나), `review/`는 독립 검토를 반영한 어휘 `Review`(눈금 타입 `Even`, `one of` 타입 `Coin`, 넓은 타입 `Huge`)와 그것을 쓰는 함수와 기능, 다른 어휘 `Other`, 정의가 함수를 부르는 어휘의 사본(`review_define.goethe`), `effect/`는 C-37의 `Pantry`에서 사건의 `effect:`가 함수 `Id`를 부르게 고친 어휘와 그것을 쓰는 기능 둘, `diff/`는 `diff` 사례의 이전 쪽(식을 그대로 적은 기능)과 바꾼 함수입니다. 예시(덧셈, 나눗셈, 온도 변환)는 `docs/proposals/goethe-2-examples/`의 `basics/`와 `weather/`에 있습니다. 아래 표의 "고치기 전"은 `bde8543`(C-55의 병합)의 검사기가 낸 것이고, 함수 파일은 모두 기능으로 읽혀 첫 줄이 "알 수 없는 절"(종료 코드 2)이었습니다.

| 사례 | 무엇을 보는가 | 고치기 전 |
| --- | --- | --- |
| `c54-example-add`, `c54-example-divide`, `c54-json-example-divide`, `c54-example-fahrenheit` | 덧셈, 나눗셈(거절 갈래와 `since guard`), 온도 변환이 `check`를 통과. 종료 코드 0 | "알 수 없는 절" |
| `c54-overlap`, `c54-gap`, `c54-vacuous` | 열거한 입력에서 갈래가 겹침, 맞는 갈래가 없음, 맞는 입력이 없는 갈래(발견 19). 종료 코드 1 | "알 수 없는 절" |
| `c54-refused-undeclared`, `c54-refuses-unused`, `c54-json-branches` | 머리줄의 `refuses`와 갈래의 `refused`가 어긋남(`function-refuses`). `--json`은 겹침, 빈틈, 공허함, 쓰지 않은 `refuses`를 한 함수에서 함께. 종료 코드 1 | "알 수 없는 절" |
| `c54-cycle-self`, `c54-cycle-mutual` | 자기 자신이나 서로 부르는 고리(재귀). 종료 코드 2 | "알 수 없는 절" |
| `c54-yesno-result`, `c54-enum-input`, `c54-requires-function` | 결과가 `yes or no`인 함수의 `gives`에 조건(2-2의 (가)), 열거 타입의 입력과 결과, `requires`가 성립하는 입력만 보는 갈래. 종료 코드 0 | "알 수 없는 절" |
| `c54-always-value-inputs`, `c54-always-broken`, `c54-json-always` | 거절하는 함수의 `always`는 값을 내는 입력에서만 봄. 거짓이면 `function-always`. `--json`은 `since guard`의 값이 선언된 전체의 입력 하나에서 결과 타입 밖(`function-negative`)인 것과 함께. 0, 1, 1 | "알 수 없는 절" |
| `c54-no-basis`, `c54-since-guard-zero`, `c54-since-guard-bare` | `since`가 없는 값이 선언된 전체에서 결과 타입을 넘음(`no-basis`), `since guard`의 값이 0으로 나눔(`function-negative`), 갈래 없는 `gives`의 `since guard`(`function-form`). 1, 1, 2 | "알 수 없는 절" |
| `c54-values-missing`, `c54-json-values`, `c54-values-yesno` | 범위에 입력 타입의 `values` 줄이 없음, 예·아니오 타입의 입력(발견 22의 가장 좁은 꼴). 종료 코드 2(`c54-values-yesno`는 나에서 0, 아래 "2단계의 나") | "알 수 없는 절" |
| `c54-form-header`, `c54-json-form`, `c54-form-untyped`, `c54-form-no-mark`, `c54-form-ensures`, `c54-form-gives-mixed`, `c54-form-missing-section`, `c54-form-between` | 함수 파일의 읽기 오류(머리줄, 타입 없는 입력, 표지 없음, `ensures`, `when` 갈래와 갈래 없는 식을 섞음, 빠진 절, `when` 갈래의 `between`). 종료 코드 2. `-between`은 C-59(결정 300)부터 받아 종료 코드 0 | "알 수 없는 절"(표지 없는 것은 "기능 Same(a: 의 머리줄에 …") |
| `c54-other-command` | 함수 파일에 `check` 말고 다른 명령(`questions`). `function-form`의 꼴 `command`. 종료 코드 2 | "알 수 없는 절" |
| `c54-function-reads-state`, `c54-json-reads`, `c54-function-calls-feature` | 함수가 상태를 읽거나 기능을 부름(`function-reads`). 종료 코드 2 | "알 수 없는 절" |
| `c54-feature-calls-function` | 기능이 거절하지 않는 함수 `Scale`을 내보내는 사건의 값에서 부름. 종료 코드 0 | "어휘에 없는 정의: Scale", 종료 코드 2 |
| `c54-feature-requires-no-since`, `c54-json-requires-since`, `c54-feature-requires-since` | `requires`가 있는 함수를 `since` 없이 부르면 닫힘 검사의 `requires-since`와 탐색의 "값이 정해지지 않음"(종료 코드 1), `since guard`로 부르면 통과(0) | "어휘에 없는 정의: Halve", 종료 코드 2 |
| `c54-feature-calls-refusing`, `c54-json-call-refusing` | 거절할 수 있는 함수를 기능에서 부름(`function-call`, 발견 20의 가장 좁은 꼴). 종료 코드 2(나에서 `since` 없이 부른 것만 오류이고 글이 바뀜) | "어휘에 없는 정의: Spread", 종료 코드 2 |
| `c54-requires-between` | 함수의 `requires`는 명제의 자리라 `between … inclusive`를 받음(결정 120). 종료 코드 0 | "알 수 없는 절" |
| `c54-refuses-twice`, `c54-duplicate-statement-id`, `c54-name-ascii`, `c54-since-inner`, `c54-name-clash-feature` | `refuses` 둘, 같은 문장 번호 둘, 영문자가 아닌 이름, 식 안쪽의 `since`, 같은 폴더의 기능과 같은 이름. 종료 코드 2 | "알 수 없는 절" |
| `c54-function-member-step`, `c54-function-member-oneof` | `since` 없는 결과가 눈금 타입과 `one of` 타입의 값이라고 확인되지 않음(`no-basis`의 `function-member`, 글의 눈금). 종료 코드 1 | "알 수 없는 절" |
| `c54-argument-no-basis`, `c54-json-argument-no-basis` | 함수에 준 인자가 입력의 선언된 전체에서 입력 타입을 넘음(`no-basis`의 `function-argument`). 그 갈래의 값은 통과로 적지 않음. 종료 코드 1 | "알 수 없는 절" |
| `c54-feature-argument-no-basis` | 기능이 함수에 준 인자도 같음. 닫힘 검사의 `no-basis`와 탐색의 "값이 정해지지 않음". 종료 코드 1 | 닫힘 검사의 `no-basis`와 "어휘에 없는 정의: Id", 종료 코드 2 |
| `c54-wide-since` | 넓은 타입(100억 가지)의 `since guard`는 펼치기 전에 세어 상한을 넘었다고 알림. 종료 코드 1(나에서 좁힌 구간으로 확인해 0) | "알 수 없는 절" |
| `c54-condition-gap`, `c54-requires-gap` | `since guard`를 선언된 전체에서 볼 때 조건이나 `requires`의 값이 열거하지 않은 입력에서 정해지지 않으면(부른 함수의 빈틈) 그 자리에 한 번 알림(`function-negative`). 종료 코드 1 | "알 수 없는 절" |
| `c54-requires-since-bare`, `c54-requires-since-requires`, `c54-requires-since-guard` | `requires`가 있는 함수를 부른 자리(갈래 없는 `gives`, `requires`, `when` 갈래의 값)마다 `since`를 적을 곳을 알림(`requires-since`의 꼴 `bare`, `nowhere`, `guard`). 종료 코드 1 | "알 수 없는 절" |
| `c54-requires-since-inner` | 갈래의 값 끝에 `since guard`가 있어도 `requires`가 있는 함수의 부름이 값의 안쪽이면 근거가 되지 않음(`requires-since`의 꼴 `inner`). 그 갈래의 값은 통과로 적지 않음. 종료 코드 1 | "알 수 없는 절" |
| `c54-define-calls-function`, `c54-define-calls-function-alone` | 어휘의 정의가 함수를 부르면 기능이 그 함수를 따로 부르든 아니든 `unknown-define`. 종료 코드 2 | 닫힘 검사의 `no-basis`와 "어휘에 없는 정의: Id", 종료 코드 2 |
| `c54-effect-calls-function`, `c54-effect-calls-function-alone` | 어휘의 사건의 `effect:`가 함수를 부르면 기능이 그 함수를 따로 부르든 아니든 그 효과의 줄에서 `unknown-define`. 종료 코드 2 | 같음("어휘에 없는 정의: Id", 종료 코드 2). 독립 검토를 반영한 이 PR의 중간 커밋에서는 기능이 `Id`를 따로 부르면 통과했음 |
| `c54-feature-other-vocabulary` | 기능이 부른 이름의 함수가 다른 어휘를 씀(`function-reads`의 꼴 `feature`). 종료 코드 2 | 닫힘 검사의 `no-basis`와 "어휘에 없는 정의: OtherId", 종료 코드 2 |
| `c54-enum-no-values` | 범위에 열거 타입의 입력의 `values` 줄이 없음(발견 22의 가장 좁은 꼴). 종료 코드 2(나에서 0) | "알 수 없는 절" |
| `c54-diff-inline-to-function`, `c54-diff-function-changed` | 같은 폴더에서 식을 함수로 옮긴 기능의 `diff`는 동치(0), 다른 폴더의 함수가 바뀐 기능의 `diff`는 동작의 차이(0. 판정의 글이 재승인을 요구) | "어휘에 없는 정의: Scale", 종료 코드 2 |

위 표의 `c54-requires-between` 행부터 끝까지의 사례 스물여섯은 독립 검토(PR 본문)와 그 반영을 다시 확인한 검토를 반영하며 더한 것입니다. 기대 출력이 바뀐 기존 사례는 없습니다. `test_c54_function.py`가 단위 시험입니다(37개). 예시의 통과와 나눗셈의 갈래·근거의 수(`ExamplesTest`), 기능이 부르는 값(`Function.call`의 반올림, 거절, 입력 밖의 인자, 거짓인 `requires`. `CallTest`), 갈래의 진단과 열거한 입력의 상한(`BranchesTest`), 담는 자리와 근거(함수에 준 인자를 입력의 선언된 전체에서 입력 타입으로 확인. `PlacesTest`), 값을 내는 입력에서만 보는 `always`(`AlwaysTest`), 읽기의 오류와 이름, 고리, 다른 명령(`FormTest`), 기능의 부름과 같은 폴더에 함수 파일이 없을 때 예전 그대로인 것, 같은 함수가 두 파일에 있는 것(`FeatureCallsTest`), 독립 검토가 찾은 것(파이프를 열지 않는 `check`, 넓은 타입을 펼치기 전에 셈, 열거한 입력에서 찾은 실패를 통과로 적지 않음, `requires`의 실패를 갈래의 값의 탓으로 적지 않음, 머리줄에 `uses`가 없는 함수를 부르면 그 파일의 머리줄 오류, 기능이 부르는 함수 파일이 승인의 해시에 듦과 함수를 부르지 않는 기능의 해시가 그대로인 것. `ReviewFixesTest`)을 봅니다. 기존 시험에서 바꾼 것은 두 파일의 둘입니다. `test_c51_review_answers.py`의 `test_the_examples_name_known_fields`는 예시 폴더를 훑을 때 함수 파일을 건너뛰고(기능의 수 서른넷은 그대로), `test_c50_review_fixes.py`의 `test_saturation_rows_in_the_ai_guide`는 `guide-ai.md` §8의 공허함 행의 코드 칸에 더한 `function-vacuous`를 행의 열쇠에 넣습니다.

### 평가 반복 12바퀴의 반영 (C-56)

`c56-`로 시작하는 사례입니다. 프로젝트 세션의 평가 반복 12바퀴(`bde8543`을 평가)의 오류 셋과, PR #194의 남은 질문 1(표의 이름)과 2(소유자가 2026-12-19에 답함, 결정 276), 예제 셋(결정 277)을 고정합니다. 소유자가 2026-12-18에 답한 2단계의 "먼저 정할 것" 넷(결정 272~275)은 문서만 고칩니다. 처리는 `docs/reviews/2026-12-19-review-loop-12.md`에 있습니다. 고정 자료는 `fixtures/c56/`에 있습니다. `plan/pause_subscription.goethe`는 구독 일시정지(예제 56)에 평가의 재현 E2, E3을 더한 것(예시 파일에는 넣지 않음), `count/`는 결제 알림을 받는 작은 어휘 `Notify`와 기능 셋(`notice_alert`: `drop` 없는 A1과 `ignored`, `impossible` 행, `notice_drop`: `drop` 있는 A1, `notice_handed`: `handled by` 행)과 그 로그, `otp/otp_impl_drop_counted.py`는 일회용 인증 코드(예제 58)의 틀린 구현(버린 `Expire`도 셈), `units/`는 `guide-ai.md`의 단위의 규칙을 한 줄씩 돌려 보는 어휘와 기능과 범위, `bell/`은 도어벨 음소거(예제 33)의 reactions 표를 한 군데씩 바꾼 것 셋, `twice/`는 가정과 타이머의 콜론 앞에 같은 이름을 겹쳐 적은 것 셋입니다.

| 사례 | 무엇을 보는가 | 고치기 전 |
| --- | --- | --- |
| `c56-count-plan-resume` | 오류 1. 평가의 재현. 8행이 무시한 `Resume`은 A1의 셈과 `count of`에 들고, A1을 깨고 `drop`으로 버린 `Resume`은 들지 않음(E2, E3). 종료 코드 0 | 같음(셈은 바꾸지 않았고, 안내서에 규칙이 없었음) |
| `c56-count-ignored-impossible`, `c56-count-drop` | 오류 1. 안내서의 표의 칸. `drop` 없는 A1을 깬 사건이 `ignored` 행에 닿으면 세고 `impossible` 행에 닿으면 세지 않음, `drop`으로 버린 사건은 세지 않음. 종료 코드 0 | 같음 |
| `c56-count-handled`, `c56-monitor-count-handled` | 오류 1(독립 검토). `handled by` 행에 닿은 `Notice`는 `count of`에 들지 않고, 가정의 `at most`는 예시가 세지 않고(E1의 둘째 `Notice`가 A1을 깨지 않음, 종료 코드 0) `monitor`가 셈(같은 사건열의 둘째 `Notice`가 A1을 깸, 종료 코드 1) | 같음 |
| `c56-monitor-count-drop`, `c56-monitor-count-impossible` | 오류 1. `monitor`도 같은 규칙으로 셈. 깨진 것은 첫 줄의 `Notice`(와 결제 뒤 둘째 `Notice`)뿐. 종료 코드 1 | 같음 |
| `c56-test-walk-counterexample`, `c56-json-test-walk-counterexample` | 오류 2. 무작위 실행에서 찾은 반례는 "불일치 발견  (무작위 실행에서 찾은 반례, 사건 7개)"(씨앗 1), `--json`의 `params.form`은 `walk`(씨앗 2, 사건 9개). 종료 코드 1 | "(가장 짧은 반례, 사건 7개)". 가장 짧은 반례는 사건 3개 |
| `c56-test-walk-none` | 오류 2. 같은 구현을 `--walks 0`으로 돌리면 전수 대조는 이 어긋남에 닿지 않아 통과. 종료 코드 0 | 같음 |
| `c56-reactions-unknown-emitted`, `c56-reactions-unknown-basis`, `c56-reactions-impossible-reached`, `c56-json-reactions-impossible-reached` | PR #194의 남은 질문 1. reactions 표의 행의 `unknown-emitted`, `unknown-basis`, `impossible-reached`의 글이 "reactions #3", "reactions #4"를 씀. `--json`의 `params`에 `table`. 종료 코드 1 | "lifecycle #3", "lifecycle #4", 종료 코드 1 |
| `c56-assumption-twice`, `c56-timer-twice`, `c56-json-assumption-twice` | 결정 276. 가정과 타이머의 콜론 앞에 겹쳐 적은 이름에 읽을 때의 주의 `assumption-twice`(그 사건이 셈에 적은 수만큼 든다고 함). 판정은 그대로, 종료 코드 0 | 말없이 통과(종료 코드 0) |
| `c56-example-otp`, `c56-example-rota`, `c56-example-span` | 예제 58, 61, 62가 원고 그대로 `check`를 통과(11/49와 8행의 닿지 않은 칸, 128/640과 lint의 I2와 포화 넷, 96/864와 lint의 I2와 포화 하나). 종료 코드 0 | 같음(예제가 없었음) |

기대 출력이 바뀐 기존 사례가 넷입니다. 종료 코드는 모두 그대로입니다. PR #194의 남은 질문 1로 `c03-json-closure`, `c03-json-impossible-reachable`, `c03-json-no-timer`(lifecycle 표의 `unknown-emitted`, `unknown-basis`, `impossible-reached`에도 `params`의 `table`. 글은 그대로), 오류 2로 `c20-compare-test-late-loss`(사건 44개의 반례는 무작위 실행에서 찾은 것이라 "무작위 실행에서 찾은 반례")입니다.

`test_c56_review_fixes.py`가 단위 시험입니다(39개). 오류 1은 네 곳의 표의 칸과 좁힌 글과 재현이 시험 자료에만 있는 것(`CountDocsTest`), 표의 칸마다의 셈과 버린 사건을 셌다면 어긋날 예시, `monitor`의 버린 사건과 `impossible` 행과 행이 없는 칸, `handled by` 행의 셈, 그 행의 `if broken` 사건을 예시는 세고 `monitor`는 `count of`에도 그 사건을 `only after` 뒤에 적은 가정의 판정에도 넣지 않는 것(`CountBehaviourTest`), 오류 2는 씨앗 1, 2, 3의 글과 꼴, `--walks 0`, 전수 대조의 반례는 그대로 가장 짧은 반례인 것, 문서(`WalkCounterexampleTest`), 오류 3은 `guide-ai.md`의 단위의 표의 줄마다 불변식(리터럴만으로 된 식과 `remainder of`도), 정의의 결과, `does`, 내보내는 값, 효과, 함수에 준 인자를 돌려 본 것과 `questions`의 `as` 자리(`UnitRulesTest`), PR #194의 남은 질문 1은 코드 셋의 글과 `params`, lifecycle 표의 글이 그대로인 것(`TableNameTest`), 결정 276은 가정과 타이머의 주의, 겹치지 않으면 주의가 없는 것, 셈이 그대로인 것, 문서(`AssumptionTwiceTest`), 결정 277은 사례, 지시의 수와 주의, 원고 그대로인 것, 소유자가 확인한 값, `README.md`(`ThreeExamplesTest`)를 봅니다. 결정 272~277과 제안 문서 17.3의 답과 평가 기록은 `DecisionTest`가 봅니다.

기존 시험에서 바꾼 것은 두 파일입니다. `test_c51_review_answers.py`와 `test_c55_review_fixes.py`가 예시가 서른일곱인 것을, `test_c55_review_fixes.py`가 `guide-ai.md`가 411줄인 것을 봅니다.

### 2단계의 나. 결정표 (C-54 나)

`c54-`로 시작하는 사례 가운데 `cmd`의 주석이 `C-54 나`로 시작하는 것입니다. goethe 2의 2단계 단위 나(제안 문서 17.3)의 결정표 파일(`decision`, 7절)과 결정 부르기, 그리고 소유자가 2026-12-19에 가의 PR(#196)의 남은 질문에 한 답(1, 3, 9, 10)을 고정합니다. 고정 자료는 `fixtures/c54/`에 있습니다. `decision/`은 어휘 `Grid`(수 타입 `Small` 0~9, 열거 타입 `Level`, 예·아니오 타입 `Flag`)와 범위를 쓰는 결정표와 그것을 부르는 기능·함수, `define/`은 어휘의 정의가 결정표를 부르는 `Grid`의 사본, `between/`은 정의에 `between`을 쓴 `Grid`의 사본, `wide/`는 넓은 타입의 `since guard`를 좁힌 구간으로 보는 함수와 결정표, `calls/`의 `use_spread*`, `spread_*`, `pick_spread*`는 거절할 수 있는 함수 `Spread`를 함수, 기능, 결정표에서 부르는 것입니다. 예시(2절의 `Shipping`, 7절의 `Discount`)는 `docs/proposals/goethe-2-examples/shop/`에 있습니다. 아래 표의 "고치기 전"은 `59fadcb`(C-54 가의 병합 뒤의 `main`)의 검사기가 낸 것이고, 결정표 파일은 모두 기능으로 읽혀 첫 줄이 "알 수 없는 절"(종료 코드 2)이었습니다.

| 사례 | 무엇을 보는가 | 고치기 전 |
| --- | --- | --- |
| `c54-example-shipping`, `c54-example-discount` | 2절의 `Shipping`(함수)과 7절의 `Discount`(결정표, 레코드 없이 옮김)가 `check`를 통과. `Discount`의 3행은 칸의 조건으로 좁힌 구간으로 확인(196-9). 종료 코드 0 | `Shipping`은 통과, `Discount`는 "알 수 없는 절" |
| `c54-decision-choice`, `c54-decision-six-rows` | 식 하나만 살피고 행이 다섯 이하인 결정표는 오류(`decision-choice`, 결정 118. 2절의 `Shipping`을 결정표로 쓴 것, 2), 식 하나에 행이 여섯이면 통과(결정 134. 칸의 `between … inclusive`, 0) | "알 수 없는 절" |
| `c54-decision-overlap`, `c54-decision-gap`, `c54-decision-vacuous` | 열거한 입력에서 행이 겹침, 맞는 행이 없음, 맞는 입력이 없는 행(발견 19의 행). 종료 코드 1 | "알 수 없는 절" |
| `c54-decision-condition-head` | 머리에 조건을 두고 칸에 `yes`, `no`, `any`(2-2의 (가)). 예·아니오 입력의 머리는 칸의 `yes`, `no`를 `equals`로 읽음(결정 161). 종료 코드 0 | "알 수 없는 절" |
| `c54-decision-between-head`, `c54-decision-between-when`, `c54-decision-between-define` | `between … inclusive`는 결정표의 머리 행, 표의 `when` 칸, 어휘의 `define`에서 지금처럼 오류(결정 120, 137. 함수의 `when` 갈래는 가의 `c54-form-between`). 머리 행이면 그 열의 칸으로 옮기라고 알림(`construct-place`의 꼴 `decision-head`). 종료 코드 2. C-59(결정 300)부터 `-when`은 `when` 칸의 `between`을 받아 탐색의 `guard`(1)이고, `-head`와 `-define`은 공통 글이 받는 자리(함수의 `when` 갈래의 조건)를 더 적음 | "알 수 없는 절", `when` 칸과 `define`은 같음 |
| `c54-decision-form`, `c54-decision-header-refuses`, `c54-decision-since-any`, `c54-decision-other-command` | 결정표의 읽기 오류(조건 머리의 칸, 빈칸, 값만 쓴 칸, 행 번호), 머리줄의 `refuses`, 칸이 모두 `any`인 행의 `since guard`, `check` 말고 다른 명령. 종료 코드 2. C-59(결정 304)부터 머리줄의 `refuses`를 받아 `-header-refuses`는 그 자료의 선택 규칙(`decision-choice`)으로 2 | "알 수 없는 절" |
| `c54-decision-reads-state`, `c54-decision-cycle`, `c54-decision-define-calls` | 결정표가 상태를 읽음(`decision-reads`), 결정표와 함수가 서로 부르는 고리, 어휘의 정의가 결정표를 부름(`unknown-define`, 196-14의 좁은 꼴). 종료 코드 2 | "알 수 없는 절", 정의는 닫힘 검사의 `no-basis`와 기능의 줄의 "어휘에 없는 정의: Fee" |
| `c54-decision-feature-calls`, `c54-decision-function-calls`, `c54-decision-argument-no-basis`, `c54-decision-requires-guard` | 기능과 함수가 결정표를 부름(0), 기능이 결정표에 준 인자가 입력 타입을 넘음(`no-basis`, 1), 결정표가 `requires`가 있는 함수를 결과 칸에서 `since` 없이 부름(`requires-since`의 꼴 `decision-guard`, 1) | 기능은 닫힘 검사의 `no-basis`와 "어휘에 없는 정의: Fee", 함수는 "알 수 없는 함수 Fee", 결정표는 "알 수 없는 절". 모두 종료 코드 2 |
| `c54-decision-json-rows` | 결정표의 `--json`(열쇠 `decision`, `rows`, 선언된 전체로 연 입력 `declared`). 종료 코드 0 | "알 수 없는 절" |
| `c54-decision-json-problems`, `c54-decision-json-choice`, `c54-decision-json-form`, `c54-decision-json-reads`, `c54-decision-json-values` | 결정표의 진단 코드마다 `--json`의 사례(`tests/test_diagnostics.py`의 `JsonCasesTest`). 첫째는 겹침, 빈틈, 공허함, `since guard`의 값(`decision-negative`), 거짓인 명제(`decision-always`)를 한 결정표에서 함께. 1, 2, 2, 2, 2 | "알 수 없는 절" |
| `c54-decision-values-missing` | 결정표의 수 입력에 범위의 `values` 줄이 없음(`decision-values`, 결정 108. 196-3의 답은 수 타입을 그대로 둠). 종료 코드 2 | "알 수 없는 절" |
| `c54-wide-decision`, `c54-wide-interval-limit`, `c54-wide-interval-member`, `c54-wide-interval-zero` | 넓은 타입의 `since guard`를 갈래나 행의 조건으로 좁힌 구간으로 확인(196-9). 좁힌 구간에서 결과가 한계를 넘음, 눈금 위에 있지 않음, 나누는 수가 0일 수 있음(`function-negative`·`decision-negative`의 꼴 `interval`). 0, 1, 1, 1 | 함수는 상한을 넘었다고 알림(1), 결정표는 "알 수 없는 절" |
| `c54-wide-not-simple`, `c54-wide-decision-not-simple` | 조건에 단순하지 않은 비교(`is not`)가 있으면 좁히지 않고 지금처럼 상한을 알림(196-9의 가장 좁은 꼴). 종료 코드 1 | 함수는 같음, 결정표는 "알 수 없는 절" |
| `c54-refusing-function-since`, `c54-refusing-function-reached`, `c54-refusing-function-bare` | 함수가 거절할 수 있는 함수를 `since guard`로 부르고 선언된 전체에서 거절 갈래에 닿지 않음(0), 닿음(1), `since` 없이 부름(`function-call`, 2). 196-1 | 모두 `function-call`(2, "부르는 쪽이 거절을 받는 꼴은 아직 정해지지 않았습니다") |
| `c54-refusing-decision`, `c54-refusing-decision-reached` | 결정표가 결과 칸의 `since guard`로 부름(0), 행의 칸이 거절 갈래를 막지 못함(1). 196-1 | "알 수 없는 절" |
| `c54-refusing-feature-since`, `c54-refusing-feature-reached` | 기능이 `since guard`로 부르고 도달한 값에서 거절 갈래에 닿지 않음(0), 닿음(탐색의 "값이 정해지지 않음", 1). 196-1. 근거는 `since guard`만 받음(`since <문장>`은 `function-call`. `RefusingTest`) | 모두 `function-call`(2) |

기대 출력이 바뀐 기존 사례는 가가 더한 다섯이고, 모두 소유자의 답이 판정이나 글을 바꾼 것입니다. `c54-enum-no-values`와 `c54-values-yesno`는 `values` 줄이 없는 열거와 예·아니오 입력을 선언된 전체로 열어 통과합니다(2에서 0, 196-3). `c54-wide-since`는 조건이 단순한 비교라 좁힌 구간으로 확인해 통과합니다(1에서 0, 196-9). `c54-feature-calls-refusing`과 `c54-json-call-refusing`은 종료 코드 2 그대로이고 `function-call`의 글이 "`since`로 거절 갈래에 닿지 않음을 보여야 합니다"로 바뀌었고, 두 사례의 행은 조건 없는 행(`any`)이라 "행을 when 의 조건으로 나누고 그 행의 does 나 emits 에서 부름 바로 뒤에 since guard 를 적습니다(결정 169)"로 끝납니다(196-1). 다섯 모두 `cmd`의 주석을 고쳤습니다. 그 밖의 기존 사례의 기대 출력은 그대로입니다. `test_c54_decision.py`가 단위 시험입니다(61개). 예시(`ExamplesTest`), 선택 규칙(`ChoiceTest`), 행의 겹침·빈틈·공허함과 칸의 읽기(`RowsTest`), 칸의 `between`과 그 밖의 자리(`BetweenTest`), 읽기의 오류(`FormTest`), 부르기(`CallsTest`), `values` 줄 없는 입력(`ValuesTest`), 좁힌 구간(`WideTest`), 거절할 수 있는 함수의 부름(`RefusingTest`)을 봅니다. 독립 검토가 찾은 것도 여기서 봅니다. 같은 식을 두 열에 적은 결정표의 선택 규칙(`ChoiceTest`), 결과 칸의 명제 구문(`BetweenTest`), 안의 나누는 수가 0을 품는 값(`WideTest`, 고정 자료 `wide/nest.goethe`), 기능의 `since <문장>` 아래의 거절할 수 있는 부름(`RefusingTest`), 칸에 적은 글로 알리는 칸의 오류와 칸의 `since`, 머리 행의 줄, 부름을 머리에 둔 열의 `yes`·`no`(`FormTest`), 조건이 성립하는 값이 없는 입력의 "값 없음"(`WideTest`), 함수 파일의 진단의 차례가 `59fadcb`와 같음과 부른 것이 결정표일 때의 글(`ReviewTest`)입니다. 그 반영을 다시 확인한 검토가 찾은 것도 봅니다. 칸의 해석기가 댄 까닭(`FormTest`), 부름을 머리에 둔 열의 `yes`·`no`를 부름을 푼 뒤에 보는 것(`FormTest`), 인자의 차례만 다른 부름(`ChoiceTest`), 두 값으로 좁힌 열거 입력(`WideTest`), 기능에서 `since guard`를 적지 못하는 자리와 근거 목록의 `guard`(`RefusingTest`)입니다. 기존 시험에서 바꾼 것은 세 파일의 셋입니다. `test_c54_function.py`의 `ReviewFixesTest.test_wide_type_is_counted_before_it_is_listed`는 조건이 단순한 비교이면 좁힌 구간으로 확인하는 것을 먼저 보고, 조건을 `is not`으로 바꾸어 예전의 상한 알림을 봅니다. `test_c51_review_answers.py`의 `test_the_examples_name_known_fields`는 예시 폴더를 훑을 때 결정표 파일도 건너뜁니다(기능의 수는 그대로). `test_c50_review_fixes.py`의 `test_saturation_rows_in_the_ai_guide`는 `guide-ai.md` §8의 공허함 행의 코드 칸에 더한 `decision-vacuous`를 행의 열쇠에 넣습니다.

### 평가 반복 13바퀴의 반영 (C-57)

`c57-`로 시작하는 사례입니다. 프로젝트 세션의 평가 반복 13바퀴(`59fadcb`를 평가)의 오류 넷과, 소유자가 2026-12-20에 답한 설계 변경 셋(13-1~3, 결정 278~280)과 앞 PR의 남은 질문(#197-1·2, #199-0·1·2·10·11·13, 결정 281~288), 예제 셋(결정 291)을 고정합니다. 처리는 `docs/reviews/2026-12-20-review-loop-13.md`에 있습니다. 고정 자료는 `fixtures/c57/`에 있습니다. `calls/`는 작은 어휘 `Meter`(수 타입 `Small` 0~9, 열거 타입 `Mode`)와 범위, 제 `check`가 통과하는 함수 `Bump`와 그것을 부르는 함수 `Outer`, `Outer`를 부르는 `Mid`, 결정표 `PickBump`, 기능 `ShowBump`이고, `broken/bump.goethe`는 제 `check`의 [2/3]이 실패하는 `Bump`(`gives n + 5`), `vacuous/meter.world`는 `Small`의 값을 0, 1, 4로 줄인 범위(그 값에서는 `n + 5`가 한계 안이라 고치기 전에 부르는 쪽이 통과했고, 통과하는 `Bump`의 2갈래는 공허함), `forms/`는 입력 없는 함수와 결정표, 예·아니오 결과의 함수의 값, `twice/`는 같은 이름 `Id`의 함수와 결정표, `choice/`는 함수의 선택 규칙, `narrow/`는 넓은 타입의 결정표, `requires/`는 C-54의 `calls/`의 `Halve`와 `Spread`를 부르는 기능(근거 `since I1`, `since guard, I1`), `bell/`은 도어벨 음소거(예제 33)의 reactions 표 3행을 `handled by`로 바꾼 것 넷, `count/`는 C-56의 `Notify`에 사건 둘을 더한 어휘와 `handled by` 행의 기능 둘과 그 로그입니다.

| 사례 | 무엇을 보는가 | 고치기 전 |
| --- | --- | --- |
| `c57-callee-function`, `c57-callee-nested`, `c57-callee-feature`, `c57-json-callee-basis` | 오류 1(결정 280). 제 `check`가 실패하는 `Bump`를 범위의 값 0, 1, 4로 부르는 함수, 그 함수를 부르는 함수(꼴 `nested`), 기능의 `check`가 `callee-basis`. 종료 코드 1 | 통과(종료 코드 0. "타입으로 확인") |
| `c57-callee-decision` | 오류 1. 값 7을 더한 범위에서 결정표가 부른 `Bump`의 근거. 종료 코드 1 | 열거한 입력 (n 7) 의 값 12의 `decision-negative`(종료 코드 1) |
| `c57-callee-relied`, `c57-audit-callee` | 오류 1. 제 `check`가 통과하는 `Bump`를 부르면 "부른 함수 Bump 의 check 에 기댐", `audit`의 "이 단위가 기대는 것"에 `부른 단위`. 0, 1(승인되지 않음) | "타입으로 확인" |
| `c57-callee-vacuous` | 오류 1의 가장 좁은 꼴. 부른 `Bump`의 공허한 갈래는 부르는 쪽에 올리지 않음. 종료 코드 0 | 같은 판정, "타입으로 확인" |
| `c57-twice-function`, `c57-twice-mixed` | 오류 3. 같은 이름의 함수 파일 둘, 함수와 결정표 파일의 `check`도 `twice`. 종료 코드 2 | 통과(종료 코드 0) |
| `c57-function-no-input`, `c57-decision-no-input` | 13-1(결정 278). 입력이 없는 함수와 결정표. 종료 코드 2 | 함수는 통과(0), 결정표는 머리 행의 꼴의 오류(2) |
| `c57-yesno-value` | 13-2(결정 279). 예·아니오 결과의 함수의 값 `yes`, `no`의 글에 한 문장. 종료 코드 2. C-59(결정 303)부터 받아 0 | 같은 판정, 그 문장 없음 |
| `c57-monitor-handled-alert`, `c57-monitor-handled-only-after` | #197-1(결정 281). `monitor`가 `handled by` 행의 경보를 `count of`와 `only after`의 판정에 넣음. A1이 깨진 것만. 종료 코드 1 | 진술에 없는 출력과 요구한 출력이 없음, A2가 깨짐(종료 코드 1) |
| `c57-handled-table`, `c57-json-handed-off-table` | #197-2. `handled-self`, `handed-off`의 글이 "reactions #3", `params.table`. 종료 코드 1 | "lifecycle #3" |
| `c57-narrow-between-oneof` | #199-1(결정 283). 칸의 `between`과 열거 입력의 `is one of`로 좁힌 넓은 타입. 종료 코드 0 | 상한을 넘었다는 `decision-negative`(1) |
| `c57-function-choice`, `c57-json-function-choice` | #199-2(결정 284). 식 둘, 갈래 여섯의 함수가 `function-choice`. 종료 코드 2 | 통과(0), 공허함(1) |
| `c57-requires-since-statement`, `c57-requires-since-list` | #199-10(결정 285). `since I1` 아래의 `requires` 함수의 부름이 `requires-since`. 종료 코드 1. `-list`(`since guard, I1`)는 C-58(결정 294)부터 받아 종료 코드 0 | 통과(0) |
| `c57-gives-between` | #199-11(결정 286). 예·아니오 결과의 함수의 값의 `between`이 `construct-place`. 종료 코드 2. C-59(결정 300)가 공통 글만 바꿈 | 통과(0) |
| `c57-refuses-since-list` | #199-13(결정 287). `since guard, I1` 아래의 거절할 수 있는 함수의 부름을 받음. 종료 코드 0 | `function-call`의 꼴 `guard-list`(2) |
| `c57-example-grade`, `c57-example-parking-fee`, `c57-example-tariff`, `c57-example-bill-water` | 예제 65, 15, 66이 원고 그대로 지시의 수로 통과(10가지와 갈래 5개, 10가지, 6가지, 70/420과 포화 넷). 종료 코드 0 | 같음(예제가 없었음) |

기대 출력이 바뀐 기존 사례는 서른다섯입니다. 종료 코드는 모두 그대로입니다. #197-2로 lifecycle 표의 `handed-off`, `handled-*`에도 `params`의 `table`이 붙은 것이 스물다섯(`c03-json-*` 열일곱, `c06-json-per-line-list`, `c20-json-*` 여섯, `c56-json-assumption-twice`), `guide-ai.md`의 "sub-basis" 안내에 부른 단위의 항목이 더해진 것이 아홉(넷은 앞과 겹침. `c37-json-basis`, `c37-table-json-basis`, `c37-table-json-effect-any`, `c54-json-argument-no-basis`, `c54-json-requires-since`), 글이 바뀐 것이 여섯(`c54-json-requires-since`는 앞의 아홉과 겹침. `c54-decision-function-calls`, `c54-decision-requires-guard`는 13-3, `c54-feature-requires-no-since`와 `c54-json-requires-since`는 #199-10의 꼴 `feature-any`, `c54-wide-not-simple`과 `c54-wide-decision-not-simple`은 #199-1의 글)입니다.

`test_c57_review_fixes.py`가 단위 시험입니다(57개. 일곱은 독립 검토로 더함). 오류 1은 함수, 부른 함수를 부르는 함수, 결정표, 기능의 `callee-basis`와 통과하는 `Bump`에 기대는 글과 `--json`, `audit`, 가장 좁은 꼴(부른 단위의 공허한 갈래와 늘 거짓인 명제), 값의 자리마다 알림(같은 단위를 두 갈래에서, 조건이나 머리에서 먼저 부름), 부른 단위가 결정표인 것, 예제 `BillWater`(`CalleeBasisTest`), 오류 2는 제안 문서의 네 곳과 6절의 문장(`ProposalTextTest`), 오류 3은 함수끼리, 함수와 결정표, 결정표끼리(`TwiceTest`), 13-1, 13-2, #199-11은 `NoInputTest`, `YesNoValueTest`, `GivesPlaceTest`, #199-2는 식과 갈래를 세는 법과 예제 `Grade`(`FunctionChoiceTest`), #199-1은 `NarrowTest`, #199-10, #199-13은 `RequiresGuardTest`, `RefusesListTest`, #197-2는 `HandledTableTest`, #197-1은 `MonitorAlertTest`, #199-0은 검사의 제한(`CheckTimeTest`), 예제 셋은 `ExamplesTest`, 결정 278~291과 README와 평가 기록과 안내서는 `DocsTest`가 봅니다. 기존 시험에서 바꾼 것은 넷입니다. `test_c56_review_fixes.py`의 `CountBehaviourTest`의 `handled by` 행의 시험 둘과 `CountDocsTest`(#197-1의 답대로 뒤집음), `test_c54_decision.py`의 `test_feature_call_under_a_since_list`(#199-13으로 통과)와 `test_requires_function_in_a_result_needs_since_guard`(그 고정 자료의 `Halve`는 제 `check`가 실패해 `callee-basis`가 더해짐), `test_c51_review_answers.py`의 `test_the_examples_name_known_fields`(기능 `BillWater`가 더해져 서른여덟), `test_c21_contract.py`의 잘못된 입력의 시간 제한(#199-0)입니다.

### 2단계의 다. 여러 갈래 (C-54 다)

`c54-cell-`, `c54-event-`로 시작하는 사례와 `c54-example-vend`입니다. `cmd`의 주석이 `C-54 다`로 시작합니다. goethe 2의 2단계 단위 다(제안 문서 17.3)의 생애 주기 한 칸과 `reactions` 표의 한 사건의 여러 갈래(결정 259)와, 조건 행과 같은 칸의 `impossible since <근거>` 행(결정 263)을 고정합니다. 고정 자료는 `fixtures/c54/cells/`에 있습니다. `life_*.goethe`는 어휘 `Kiosk`(상태 `phase`, 수 `upcoming` 1~3, 열거 `Size`)와 범위 `kiosk.world`를 쓰는 `lifecycle` 표이고, `react_*.goethe`는 상태가 없는 어휘 `Stand`와 범위 `stand.world`를 쓰는 `reactions` 표입니다. `impossible` 행의 근거는 가정 `A1  Take: only after Start, at most 2 in total`이고, 닿는 사례는 `at most 3`입니다. 예시는 `docs/proposals/goethe-2-examples/vend/`(8절의 자판기)와 `dispenser/`(번호표)입니다. 아래 표의 "고치기 전"은 `94fdcc8`(C-54 나와 C-57의 병합 뒤의 `main`)의 검사기가 낸 것입니다.

| 사례 | 무엇을 보는가 | 고치기 전 |
| --- | --- | --- |
| `c54-cell-less-equals`, `c54-event-less-equals` | 한 칸(사건)의 두 갈래 `less than 3`과 `equals 3`. 종료 코드 0 | 닫힘 검사의 "조건 확인 필요"(`guard-pair`, 1) |
| `c54-cell-three`, `c54-event-three` | 세 갈래 `equals 1`, `equals 2`, `equals 3`. 0 | "조건 확인 필요"(1) |
| `c54-cell-swapped`, `c54-event-swapped` | 쪽을 바꾼 `3 equals …`과 `… is not 3`(결정 199의 짝이 아님). 0 | "조건 확인 필요"(1) |
| `c54-cell-enum`, `c54-event-enum` | 받은 값 `size`의 열거의 값 셋(`Small`, `Medium`, `Large`)을 모두 적은 갈래. 0 | "조건 확인 필요"(1) |
| `c54-cell-overlap`, `c54-event-overlap` | 두 갈래가 `upcoming 2`에서 겹침. 탐색의 `guard`("2개가 성립합니다")와 쓰이지 않는 행의 공허함. 1. C-59(평가 반복 15바퀴의 오류 2)부터 `guard`의 글이 칸과 겹친 행을 적음 | 같은 두 오류에 "조건 확인 필요"가 더해짐(1) |
| `c54-cell-gap`, `c54-event-gap` | 두 갈래가 `upcoming 2`를 덮지 못함. "0개가 성립합니다"와 공허함. 1. C-59(오류 2)부터 `guard`의 글이 칸을 적음 | 같은 두 오류에 "조건 확인 필요"가 더해짐(1) |
| `c54-cell-impossible`, `c54-event-impossible` | 조건 행 `less than 3`과 같은 칸의 `impossible since A1`(결정 263). `Take`가 두 번까지라 `upcoming 3`에서는 오지 않음. 0. `Start`의 횟수의 포화 주의는 판정과 닿지 않음 | 겹침, `impossible` 행에 닿음, 조건 행의 공허함(1). `impossible` 행이 먼저 쓰였음 |
| `c54-cell-impossible-reached`, `c54-event-impossible-reached` | 같은 칸에서 `Take`가 세 번까지라 `upcoming 3`에서 옴. `impossible` 행에 닿은 오류(`impossible-reached`) 하나. 1 | 겹침, `impossible-reached`, 공허함(1) |
| `c54-cell-impossible-any`, `c54-cell-ignored-mixed` | 조건 없는 행(`any`)과 `impossible` 행, 조건 행과 `ignored` 행은 짝이 아니어서 지금처럼 겹침(결정 263의 가장 좁은 꼴). 1 | 같음 |
| `c54-cell-audit`, `c54-cell-audit-impossible` | `audit`의 겹침·빈틈. 세 갈래는 `탐색으로(도달한 값에서 정확히 한 갈래가 성립)`이고, `impossible` 행은 갈래에 들지 않아 조건 행 하나가 `탐색으로(도달한 값에서 조건이 늘 성립)`. `setup`의 `check`가 증거를 쌓음. 1(승인되지 않은 진술. `-impossible`은 가정 `A1`의 `monitored` 미달도) | `check`가 실패해 증거가 없었음. 세 갈래를 `구문으로(G와 not G)`라고 잘못 적음 |
| `c54-cell-json-audit` | `audit --json`의 `reliance.branches`에 구문 짝이 아닌 갈래의 `by: explored`(판은 올리지 않음). 1 | `by`가 없음 |
| `c54-event-json-gap` | `reactions` 표의 빈틈의 `--json`. `guard` 하나(`guard-pair`가 없음). 1 | `guard-pair`와 `guard`(1) |
| `c54-example-vend` | 8절의 자판기 전문(1행과 2행의 조건이 `less than price`와 `at least price`)이 `check`를 통과. 0 | `Idle × Insert`와 `Collecting × Insert`의 "조건 확인 필요"(1) |

기대 출력이 바뀐 기존 사례는 열다섯이고, 종료 코드는 모두 그대로입니다. `c01-guard-gap`, `c01-guard-overlap`, `c50-guard-saturated`는 닫힘 검사의 "조건 확인 필요"가 통과 줄로 바뀌고 탐색의 조건 오류(`guard`)와 공허함은 그대로입니다(1, 결정 259). `c03-json-guard-gap`은 `guard-pair`가 `diagnostics`와 `closure.problems`에서 빠지고(`errors` 3에서 2), 남은 `guard`의 `repairs.allowed`의 첫 문장이 "함께 나온 시나리오의 값에서 조건이 정확히 하나만 성립하도록 조건을 고친다."로 바뀝니다(1). `c03-json-negative-reached`는 `guard` 안내의 같은 문장만 바뀝니다(1). `c03-json-closure`, `c54-json-branches`, `c54-decision-json-problems`는 `overlap` 안내(`function-overlap`, `decision-overlap`과 함께 씀)의 "조건으로 나눌 때는 7칸 행의 when 칸에 `G`와 `not G`의 짝으로 쓴다."가 두 문장(겹치지 않고 모두 덮는 조건, 생애 주기 표와 `reactions` 표에서 함께 둘 수 있는 끝은 `impossible since <근거>` 행 하나)으로 바뀝니다(1). `c05-construct-place`, `c05-json-construct-place`, `c54-decision-between-define`, `c54-decision-between-when`, `c54-form-between`, `c57-gives-between`은 `construct-place`의 공통 글이 함수의 `requires`와 결정표의 칸을 적습니다(2, PR #199의 남은 질문 6, 결정 288). `c54-decision-between-head`는 결정표의 머리 행의 꼴(`decision-head`)의 끝에 함수의 `requires`가 더해집니다(2. 그 꼴은 이미 칸이 `between`을 받는다고 적음). `c05-json-construct-place`는 안내의 "`when` 칸이면 `G`와 `not G`의 짝으로 쓴다."도 "`when` 칸이면 그 구문 없이 쓴 조건으로 고친다."로 바뀝니다. 앞의 넷(`c01-guard-gap`, `c01-guard-overlap`, `c03-json-guard-gap`, `c50-guard-saturated`)의 `cmd`의 주석에 C-54 다의 바뀜을 덧붙였고, 나머지는 주석이 그대로 맞습니다. `c43-example-dispenser`는 2행의 `when`을 `equals 3`으로 되돌려도 출력이 같아 `cmd`의 주석만 고쳤고, `c44-guard-pairs`는 출력이 같지만 닫힘 검사가 짝을 보지 않게 된 것을 주석에 덧붙였습니다. 그 밖의 기존 사례의 기대 출력은 그대로입니다.

`test_c54_cells.py`가 단위 시험입니다(19개). 여러 갈래의 통과와 `guard-pair`가 없는 것, 탐색이 찾는 겹침과 빈틈, 제안 문서의 두 예시, 범위가 작으면 빈틈을 놓치는 알려진 한계(`ManyBranchesTest`), 짝인 `impossible` 행과 그 행에 닿는 것, 가장 좁은 꼴에서 겹침으로 남는 넷과 `core.impossible_pair`(`ImpossibleRowTest`), 짝인 칸에서 조건이 둘 성립하면 `guard`인 것과 값이 정해지지 않는 걸음이 조건 행을 가리키는 것, 실제 걸음이 `impossible` 행에 닿으면 `guard`에 포화의 알림을 붙이지 않는 것(`PairedCellTest`. 독립 검토가 찾은 시험의 빈자리), `audit`의 `by: explored`와 갈래에 들지 않는 `impossible` 행과 그대로인 구문 짝의 글(`AuditTest`), 진단 안내의 글(`GuideTextTest`)을 봅니다. 기존 시험에서 바꾼 것은 다음입니다. `test_c37_tables.py`의 `Reactions.test_branches_are_g_and_not_g`는 `test_branches_need_not_be_g_and_not_g`로 바꾸어 닫힘 검사가 비고 탐색이 `guard`를 찾는 것을 봅니다. `test_c44_review_fixes.py`의 `GuardPairsTest`의 셋은 `guard-pair` 대신 탐색의 판정(쪽을 바꾼 짝은 통과, 겹치는 조건은 `guard`, `top_credit`은 공허함)을 봅니다. `test_c50_review_fixes.py`의 `test_saturation_rows_in_the_ai_guide`는 `guide-ai.md` §8의 행의 열쇠를 `` `guard` ``로 바꿉니다. `test_c51_review_answers.py`의 `test_the_examples_name_known_fields`는 `vend/`의 `Vend`를 더해 서른아홉을 셉니다. `test_c37_switch.py`의 주석 하나와 `test_c05_constructs.py`의 머리글도 고쳤습니다.

### 평가 반복 14바퀴의 반영 (C-58)

`c58-`로 시작하는 사례입니다. 프로젝트 세션의 평가 반복 14바퀴(`94fdcc8`를 평가)의 오류 넷과, 소유자가 2026-12-21에 답한 것(14-1 (다)(마), 14-2 (가), 200-2 (가), 200-7 (가), 202-8과 202-2의 이대로, 결정 292~296), 예제 셋(결정 297), PR #200의 남은 질문 3과 4(결정 299)를 고정합니다. 처리는 `docs/reviews/2026-12-21-review-loop-14.md`에 있습니다. 고정 자료는 `fixtures/c58/`에 있습니다. `calls/`는 어휘 `Grades`(수 타입 `Score` 0~100, 열거 타입 `Letter`)와 값 여덟의 범위, 결과가 열거인 함수 `LetterOf`, 결과가 예·아니오인 함수 `IsPass`, 수의 함수 `Half`와, `LetterOf(score: Half(score: score))`를 내는 `UseHalf`, `IsPass(score: Half(score: score))`를 내는 `UsePass`, 칸에서 그것들을 부르는 결정표 `PickLetter`이고, `divisor/`는 갈래 조건의 나머지(함수 `F`)와 머리의 나머지(결정표 `D`. 둘 다 `remainder of n by m`), `choice/`는 C-57의 `calls/`의 어휘 `Meter`를 쓰는 선택 규칙의 함수 넷(거절이 있고 식이 둘, 왼쪽이 리터럴 0, 왼쪽이 열거의 값, 부름 둘. 마지막의 `IsBig`은 정의하지 않았고 선택 규칙이 이름을 찾기 전에 거절함), `decision/`은 결정표의 거절(머리줄의 `refuses`, 칸의 `refused`)과 결과가 예·아니오인 결정표의 칸, `header/`는 조명(예제 30, `lamp/`)의 어휘와 `lifecycle` 표의 머리 행의 열을 바꾼 것과 C-54의 `calls/`의 `Meter`를 쓰는 `reactions` 표의 머리 행이 다른 것입니다. 아래 표의 "고치기 전"은 `edb9af2`(C-54 다의 병합 뒤의 `main`)의 검사기가 낸 것입니다.

| 사례 | 무엇을 보는가 | 고치기 전 |
| --- | --- | --- |
| `c58-enum-call`, `c58-yesno-call`, `c58-json-enum-call` | 오류 1(결정 280의 2). 결과가 열거나 예·아니오인 함수의 값, 결정표의 칸에 부름이 들면 [2/3]이 "부른 함수 … 의 check 에 기댐 (결과 타입 … 의 값)", `--json`의 `places.checked`가 `how: call`과 `calls`, `type`. 종료 코드 0 | 같은 판정. "결과 타입의 값입니다", `how: kind` |
| `c58-divisor-function`, `c58-divisor-decision` | 오류 4. 함수의 갈래 조건과 결정표의 머리의 나머지(`remainder of n by m`)의 나누는 수가 0일 수 있으면 그 자리에는 `since`를 적지 못한다고 하고 0이 될 수 없는 타입이나 `larger of m and 1`을 안내(부분 `divisor-place`). 종료 코드 1 | 같은 판정. "…since 근거가 없습니다" |
| `c58-choice-refuses` | 14-1 (다)(마)(결정 292). 거절이 있고 살피는 식이 둘인 함수의 `function-choice`의 끝에 "거절은 식 하나로 가르는 함수에 두고 나머지를 거절 없는 결정표로 빼 부릅니다". 종료 코드 2. C-59(결정 304)부터 그 끝이 결정표의 거절 칸을 안내함 | 같은 판정, 그 문장 없음 |
| `c58-decision-refused-cell` | 14-1. 결정표의 `result` 칸의 `refused`도 같은 안내. 종료 코드 2. C-59(결정 304)부터 칸의 `refused <사유>`를 받아, 머리줄에 사유가 없는 이 자료는 `decision-refuses`(1) | 같은 판정. "거절이 있는 규칙은 함수로 씁니다" |
| `c58-choice-literal-left`, `c58-choice-enum-left` | 200-7 (가)(결정 295). 비교의 왼쪽이 리터럴 `0`이거나 열거의 값 `Up`이면 다른 쪽을 세어 살피는 식이 하나. 종료 코드 0 | `function-choice`(식 `0, n`, `Up, md`. 2) |
| `c58-choice-calls` | PR #200의 남은 질문 4(결정 299). `function-choice`가 살피는 식의 부름을 인자째로(`IsBig(n: n), IsBig(n: m)`). 종료 코드 2 | 같은 판정. `IsBig(…), IsBig(…)` |
| `c58-decision-yesno-cell` | PR #200의 남은 질문 3(결정 299). 결과가 `yes or no`인 결정표의 칸에 `yes`, `no`를 적으면 `expr-kind`의 끝에 "결과가 yes or no 인 결정표의 result 칸은 조건으로 적습니다". 종료 코드 2. C-59(결정 303)부터 받아 0 | 같은 판정, 그 문장 없음 |
| `c58-head-lifecycle`, `c58-head-reactions` | 14-2 (가)(결정 293). 2단계 꼴의 `lifecycle` 표의 머리 행이 `# in on when next does emits`와, `reactions` 표의 머리 행이 `# on when does emits`와 열 이름이나 차례가 다르면 읽을 때의 오류 `row-form`(부분 `head-row`). 종료 코드 2 | 통과(0) |
| `c58-example-parcel-fee`, `c58-example-take-parcel`, `c58-example-ticket`, `c58-example-judge` | 결정 297. 예제 70(택배 요금 결정표와 그것을 부르는 기능), 71(영화 관람료), 72(가위바위보)가 원고 그대로 지시의 수로 통과(18가지와 행 6개, 상태 114개와 전이 2052개, 16가지와 행 6개, 9가지와 행 7개). 종료 코드 0 | 같음(예제가 없었음) |

기대 출력이 바뀐 기존 사례는 둘입니다. `c54-decision-header-refuses`는 결정표의 머리줄의 `refuses`의 글의 끝이 14-1의 안내로 바뀝니다(2, 결정 292). `c57-requires-since-list`는 `requires`가 있는 함수 `Halve`의 부름의 `since guard, I1`을 받아 종료 코드가 1에서 0으로 바뀝니다(200-2 (가), 결정 294. 결정 285의 2를 대체). 그 `cmd`의 주석도 고쳤습니다. 그 밖의 기존 사례의 기대 출력은 그대로입니다.

`test_c58_review_fixes.py`가 단위 시험입니다(47개. 여섯은 독립 검토로 더함). 오류 1은 열거, 예·아니오, 결정표의 칸과 부름이 없는 값은 그대로 `kind`인 것, 제 `check`가 실패하는 부른 단위는 여전히 `callee-basis`인 것(`EnumCallTest`), 오류 4는 갈래 조건(나머지와 나눗셈), 머리, 칸, 함수의 `requires`와 `always`, 결정표의 `always`, 갈래 없는 `gives`의 값, 겹친 나누는 수의 글(`larger of (m - 1) and 1`), 갈래의 값은 그대로 `since`를 안내하는 것, 안내한 식이 통과하는 것(`DivisorPlaceTest`), 14-1과 PR #200의 남은 질문 4는 `ChoiceTextTest`, 200-7은 `LiteralTest`, 200-2는 `RequiresListTest`(닿는 `requires`는 여전히 찾고, 근거의 차례와 `emits` 칸의 자리가 달라도 받으며, `since I1`만은 여전히 거절), PR #200의 남은 질문 3은 `YesNoCellTest`, 14-2는 `HeadRowTest`(끝의 빈 칸도 글에 보임, 머리 행이 맞는 예제는 통과), 오류 2는 언어 안내서의 여섯 곳과 그 글대로 검사기가 받는지(`LanguageGuideTest`), 오류 3은 `GuideAiTest`, PR #202가 넘긴 글은 `ProposalTest`, 결정 292~299와 대체 관계와 예제의 README와 자판기의 범위의 주석은 `DecisionsTest`, 예제 셋은 `ExamplesTest`, PR #201이 넘긴 selftest의 기다림은 `SelftestWaitTest`가 봅니다. `edb9af2`의 검사기와 `selftest_browser.py`, `scripts/check.py`에 이 반영의 문서, 예제, 고정 자료를 얹으면 47개 가운데 28개가 실패합니다. 통과하는 열아홉은 문서와 예제를 읽는 열하나와 그대로인 동작(부름이 없는 값, 제 `check`가 실패하는 부른 단위, 값의 자리의 `since`, 안내한 식, 거절이 없는 함수의 글, 안내대로 나눈 규칙, 머리 행이 맞는 예제, `since I1`만의 거절)을 지키는 여덟입니다. 기존 시험에서 바꾼 것은 다음입니다. `test_c57_review_fixes.py`의 `ProposalTextTest`(PR #202가 넘긴 제안 문서의 머리, 15·17행, 16절, 9절의 문장)와 `DocsTest`(결정의 범위 272~299), `RequiresGuardTest`의 `since guard, I1`(결정 294로 통과), `FunctionChoiceTest`의 글, `test_c51_review_answers.py`의 `test_the_examples_name_known_fields`(예제 셋의 어휘가 더해져 마흔), `test_c44_review_fixes.py`의 `test_a_six_column_row_is_a_row_error`(고정 자료 `pick6.goethe`의 옛 머리 행에도 `row-form`이 하나 더 붙음, 결정 293), `test_c47_review_fixes.py`, `test_c55_review_fixes.py`와 `goethe-playground/press/test_press.py`의 `guide-ai.md`의 행 번호입니다.

### 2단계의 라. 식과 조건 (C-54 라)

`c54-expr-`로 시작하는 사례입니다. `cmd`의 주석이 `C-54 라`로 시작합니다. goethe 2의 2단계 단위 라(제안 문서 17.3)의 `either … or`와 괄호 규칙(10절, 결정 117), 결과 타입이 `yes or no`인 부름의 `equals yes`, `equals no`(결정 260의 1, 3), 읽는 자리에서 엔티티 타입의 필드를 한 겹 거치는 경로(결정 262), 더하고 빼고 견줄 때 상대의 단위를 받는 `count of`(평가 반복 5바퀴의 설계 변경 5-3의 (가))를 고정합니다. 고정 자료는 `fixtures/c54/expr/`에 있습니다. 어휘 `Lodge`는 수 타입 `Won`(KRW, 0~3000, 100씩)과 `Nights`(nights, 0~3), 엔티티 `Wing`(`open`, `tally`), `Room`(`taken`, `rate`, 참조 `wing`), `Booking`(`paid`, `nights`, 참조 `room`, 상태 `state`)과 정의 `held`, `free`, `settled`(본문이 `either`와 `booking.room.rate`)이고, 범위 `lodge.world`는 방 둘(`r1`은 비어 있고 800, `r2`는 차 있고 1500)과 예약 둘입니다. `hold.goethe`가 통과하는 기능이고, 나머지 기능 파일은 사례마다 하나입니다. `big.goethe`와 `call_head.goethe`는 C-54 나의 `fixtures/c54/decision/`의 어휘 `Grid`를 씁니다. 아래 표의 "고치기 전"은 `09fc604`(C-58의 병합 뒤의 `main`)의 검사기가 낸 것입니다.

| 사례 | 무엇을 보는가 | 고치기 전 |
| --- | --- | --- |
| `c54-expr-hold` | 표의 `when` 칸, 문장, `expect`의 `<부름> equals yes·no`, `when` 칸·`does`·문장·`sum of`의 `booking.room.rate`와 `booking.room.taken`(정의에는 `room of booking.room`을 넘김), `count of Extend(booking)`을 `booking.nights`와 견주고 뺌, `either`. 종료 코드 0 | 어휘의 `either`(정의 `settled`)와 문장의 `either`가 "아직 받지 않는 꼴"(2) |
| `c54-expr-either` | `either`를 괄호로 묶어 `and`로 잇고, `not`, `whenever`, `exactly when`의 항으로 쓰고, 겹쳐 셋을 잇고, `for some`의 본문과 `sum … where`에 씀. 0 | "아직 받지 않는 꼴"(2) |
| `c54-expr-either-paren` | 괄호 규칙. 두 항이 묶음이 아님(`either-atom`), 셋을 잇거나 다른 조건과 섞거나 `not`·`whenever`·`exactly when`의 항으로 괄호 없이 씀(`either-mix`), 항 자리의 `either`(`either-form`), `either` 없는 `or`(지금처럼 "해석되지 않은 부분이 남음". C-113부터 `either-form`). 2 | 같은 판정. 어휘의 `either`와 줄마다 "아직 받지 않는 꼴"(맨 `or` 둘은 같음) |
| `c54-expr-yesno-call-errors` | 결정 260의 3. `yes equals <부름>`, `<부름> is not yes·no`는 부름의 글(`yesno-call`), 부름과 예·아니오 필드, `yes equals no`, 필드끼리는 결정 161의 글(`yesno`), 상수는 `condition`, 부름과 수는 `compare`. 2 | 같은 판정. 어휘의 `either`가 먼저 막음(어휘를 이중 부정으로 바꾸면 같은 아홉 줄이 모두 오류이고 부름의 셋은 `yesno`의 글) |
| `c54-expr-path-deep` | 결정 262의 가장 좁은 꼴. 두 겹 `booking.room.wing.open`은 지금처럼 `unknown-field`(꼴 `path`)이고 글은 둘째 겹을 짚음(`name: open`, `path: booking.room.wing`). 한 겹의 I1은 통과. `--json`. 2 | 같은 판정(글은 첫 겹 `wing`을 짚음, `path: booking.room`). 어휘의 `either`가 먼저 막음 |
| `c54-expr-path-expect` | `examples`의 `expect`의 `b1.room.taken`은 지금처럼 `example-expect`(결정 223). 2. C-59(결정 305)부터 한 겹을 읽어 0 | 같은 판정. 어휘의 `either`가 먼저 막음 |
| `c54-expr-path-target` | 어휘의 사건의 효과의 대상 `booking.room.wing.tally`(갱신의 대상)는 지금처럼 `unknown-field`(꼴 `path`). 2 | 같은 판정. 어휘의 `either`가 먼저 막음 |
| `c54-expr-decision-call-head` | 결과가 `yes or no`인 함수 `Big`의 부름을 머리에 둔 결정표 열의 칸에 `equals yes`, `equals no`. 0 | `expr-kind`의 `yesno`(칸 둘, 2) |

기대 출력이 바뀐 기존 사례는 둘입니다. `c40-expr-either`는 괄호로 묶은 I7을 받아 오류가 하나가 되고, 괄호 없는 I8의 글이 "괄호가 필요함. either … or 의 두 항은 괄호로 묶은 조건, not, 부름임"(토큰 13)으로 바뀝니다(종료 코드 2 그대로). `c49-json-field-path`는 불변식의 `machine.drawer.total`이 한 겹이라 읽히고 성립해 종료 코드가 2에서 0으로 바뀝니다(결정 262). 둘의 `cmd`의 주석도 고쳤습니다. 그 밖의 기존 사례의 기대 출력은 그대로입니다.

`test_c54_expr.py`가 단위 시험입니다(40개). `either`의 해석(꼴, 괄호로 섞기, 두 항의 묶음, 섞을 때의 괄호, 항 자리, 맨 `or`, 이름으로 쓴 `either`와 `either(x: …)` 호출, 이름이 `either`인 묶은 변수나 매개변수가 있어도 `either … or`, 옛 꼴은 그대로)은 `EitherParseTest`, 고정 자료와 괄호 규칙의 사례, 평가, 두 항이 조건인 것, 표의 `when` 칸과 함수의 `when` 갈래와 결정표의 머리, 정의의 결과가 수이면 오류인 것은 `EitherTest`, 결정 260의 1과 3(정의, 함수, 결정표의 부름과 머리, `expect`, 평가의 뜻, 그대로인 오류)은 `YesNoCallTest`, 결정 262(값을 읽고 상태를 따라가는 것, 효과의 값도 읽는 것, 두 겹과 `expect`와 갱신의 대상과 그 안의 조회의 열쇠와 어휘의 정의의 본문은 그대로, 두 겹의 글이 알리는 길이 통과, 목록의 항목의 참조(`items/`)와 범위에 없는 인스턴스의 `unknown-instance`, 참조 필드 뒤의 없는 필드는 꼴 `path`의 안내 없는 글)는 `PathTest`, `count of`(더하고 빼고 견주기, `between`, 그 밖의 자리(`remainder of`, `divided by` 포함)는 그대로)는 `CountTest`가 봅니다. `09fc604`의 검사기에 이 시험과 고정 자료를 얹으면 40개 가운데 36개가 실패합니다. 통과하는 넷은 그대로인 동작(이름으로 쓴 `either`와 `or`, `either(x: …)` 호출, 맨 `or`, 1단계 꼴의 `either`)을 지킵니다. 기존 시험에서 바꾼 것은 다음입니다. `test_c40_review_fixes.py`의 `EitherTest.test_either_is_not_read_as_a_call`(괄호로 묶은 꼴은 통과, 괄호 없는 꼴과 항 자리는 새 글), `test_c49_review_fixes.py`의 `ChainedFieldTest`(불변식의 한 겹은 통과, `guide-ai.md`의 경로 문법), `test_c54_decision.py`의 `FormTest.test_yes_no_under_a_call_head`(부름을 머리에 둔 열의 `yes`, `no` 칸의 글), `test_c56_review_fixes.py`의 `INVARIANTS`(`count of`와 단위 있는 수의 견주기와 덧셈이 통과, 단위 없는 필드와 `larger of`는 그대로 오류), `test_c37_expr.py`의 `test_unit_rules_beyond_add_and_times`(단위가 맞지 않는 목록에서 `count of`의 덧셈을 빼고 `times 1`을 넣음)입니다.

### 평가 반복 15바퀴의 반영 (C-59)

`c59-`로 시작하는 사례입니다. 프로젝트 세션의 평가 반복 15바퀴(`09fc604`를 평가)의 오류 둘과, 소유자가 2026-12-22에 답한 것(15-1 (가), 203-1 (가), PR #205의 남은 질문 1~9, 5-3의 결정 기록. 결정 300~308), 예제 넷(결정 309), PR #205의 남은 질문 12와 넘길 것 1(결정 310), PR #203이 넘긴 `audit`의 since 줄을 봅니다. 고정 자료는 `tests/fixtures/c59/`(어휘 `Dial`과 범위 `dial.world`. 범위의 이름은 `small`이 아님)와 `tests/fixtures/c54/expr/`의 `Lodge`입니다.

| 사례 | 무엇을 보는가 | 고치기 전 |
| --- | --- | --- |
| `c59-audit-received` | 오류 1. 받은 값 `n`을 읽는 갈래의 겹침·빈틈을 "도달한 값과 Set.n 의 열거한 값에서" 본다고 적음. `audit`, 종료 코드 1(승인 안 됨) | "도달한 값에서" |
| `c59-between-when`, `c59-between-branch` | 15-1 (가)(결정 300). 기능 표의 `when` 칸과 함수의 `when` 갈래의 `between … inclusive`. 0 | `construct-place`(2) |
| `c59-head-missing`, `c59-head-after`, `c59-json-head-missing` | 203-1 (가)(결정 301). 머리 행이 없거나 행 뒤에 있는 표가 `row-form`(부분 `head-missing`, `head-after`). 2 | 통과(0) |
| `c59-decision-call-cell` | PR #205의 남은 질문 1 (A)(결정 302). 예·아니오를 내는 부름을 머리에 둔 열의 칸 `yes`, `no`. 0 | `decision-form`의 `call-cell`과, 부른 함수 `big.goethe`의 값 `yes`, `no`의 `expr-kind`(결정 303)(2) |
| `c59-yesno-caller` | 남은 질문 2 (가)(결정 303). 값에 `yes`, `no`를 그대로 적은 함수를 갈래의 조건으로 부름. 0 | 부른 함수가 `expr-kind`(2) |
| `c59-decision-refused`, `c59-decision-refused-caller`, `c59-json-decision-refuses` | 남은 질문 3 (가)(결정 304). 결정표의 머리줄의 `refuses`와 칸의 `refused <사유>`, `since guard`를 붙인 부름(0), 머리줄의 사유로 거절하는 칸이 없음(`decision-refuses`, 1) | `decision-form`(2) |
| `c59-expect-ref-field` | 남은 질문 5(결정 305). `expect`의 한 겹 경로가 가리키는 엔티티에 없는 필드가 `example-expect`(부분 `ref-field`)이고 그 엔티티의 필드를 알림. 2 | 같은 판정, 결정 223의 글 |
| `c59-ref-argument` | 남은 질문 6(결정 306). 정의의 엔티티 매개변수에 참조 필드 `booking.room`을 그대로 넘김. 0 | 탐색에서 "알 수 없는 필드: taken"(2) |
| `c59-either-form` | 남은 질문 12(결정 310). 뒤에 `or`가 없는 `either`의 위치 인자가 `either-form`의 글. 2 | 같은 판정, "인자에 이름이 필요함" |
| `c59-audit-calls` | PR #203이 넘긴 것. `audit`의 since 줄이 사건의 열거 값 자리에 든 부름도 부른 단위의 `check`에 기댄다고 적음(예제 80). 1(승인 안 됨) | 그 자리를 적지 않음 |
| `c59-example-charge-battery`, `c59-example-price-of`, `c59-example-serve-coffee`, `c59-example-band-of`, `c59-example-half`, `c59-example-fare`, `c59-example-price`, `c59-example-sell-ticket`, `c59-example-judge`, `c59-example-best-of-three` | 결정 309. 예제 78~81이 원고의 수(상태 86개와 전이 344개, 3가지와 갈래 3개, 상태 120개와 전이 480개, 8가지와 갈래 4개, 2가지, 8가지와 행 6개, 16가지, 상태 64개와 전이 1024개, 9가지와 행 7개, 상태 32개와 전이 288개)로 통과. 0 | 없음 |

기대 출력이 바뀐 기존 사례는 스물여섯입니다. 오류 2로 `guard`의 글의 머리에 칸이 붙은 것이 열(`c01-guard-gap`, `c01-guard-overlap`, `c03-json-guard-gap`, `c03-json-negative-reached`, `c50-guard-saturated`, `c54-cell-gap`, `c54-cell-overlap`, `c54-event-gap`, `c54-event-json-gap`, `c54-event-overlap`. 종료 코드 그대로), 결정 300으로 `construct-place`의 공통 글이 받는 자리를 더 적은 것이 다섯(`c05-construct-place`, `c05-json-construct-place`, `c54-decision-between-define`, `c54-decision-between-head`, `c57-gives-between`. 종료 코드 그대로), 독립 검토로 글이 바뀐 것이 셋(`c54-wide-decision-not-simple`, `c54-wide-not-simple`은 상한을 넘을 때의 글이 함수의 `when` 갈래의 `between`도 적음. `c49-expect-chained`는 `example-expect`의 `value-path`가 참조 필드 뒤의 한 겹을 적음(결정 305). 종료 코드 그대로)입니다. 종료 코드가 바뀐 것은 여섯입니다. `c54-form-between`(2에서 0, 결정 300), `c54-decision-between-when`(2에서 1. `when` 칸의 `between`을 받아 그 자료의 빈칸이 드러남. 입력에 부른 결정표와 함수의 파일을 더함), `c54-expr-path-expect`(2에서 0, 결정 305), `c57-yesno-value`와 `c58-decision-yesno-cell`(2에서 0, 결정 303), `c58-decision-refused-cell`(2에서 1, 결정 304)입니다. 글만 바뀐 것이 둘 더 있습니다. `c54-decision-header-refuses`(머리줄의 `refuses`를 받아 그 자료의 선택 규칙 `decision-choice`가 남음. 2 그대로), `c58-choice-refuses`(거절의 안내가 결정표의 거절 칸으로. 2 그대로)입니다.

`test_c59_review_fixes.py`가 단위 시험입니다. 오류 1은 열거한 값, 선언된 전체, 상태만 읽는 갈래와 `--json`의 키(`AuditReceivedTest`), 오류 2는 빈틈, 겹친 행, 생애 주기의 칸, `--json`의 `params`(`GuardCellTest`), 결정 300~306과 310은 저마다의 시험 묶음(`BetweenWhenTest`, `HeadRowPlaceTest`, `CallCellTest`, `YesNoValueTest`, `RefusedCellTest`, `ExpectPathTest`, `RefArgumentTest`, `EitherFormTest`), PR #203이 넘긴 것은 `RowSinceCallTest`, 결정 301의 옮기는 도구는 `MigrateHeadRowTest`, 예제는 `ExamplesTest`, 문서는 `DocsTest`가 봅니다. 오류 2와 결정 300~305, 309, 310에 맞춰 고친 앞 반영의 시험(`test_c05_constructs`, `test_c37_expr`, `test_c37_switch`, `test_c40_review_fixes`, `test_c49_review_fixes`, `test_c50_review_fixes`, `test_c51_review_answers`, `test_c54_cells`, `test_c54_decision`, `test_c54_expr`, `test_c57_review_fixes`, `test_c58_review_fixes`)은 새 판정에 맞추고 무엇이 바뀌었는지 독스트링에 적었습니다.

### 2단계의 마. 판별 질문과 도구 (C-54 마)

`cmd`의 주석이 `C-54 마`로 시작하는 사례 52개입니다. goethe 2의 2단계 단위 마(제안 문서 17.3)의 함수와 결정표의 판별 질문, `test --impl`, `diff`, `audit`, `examples` 절, 다른 단위의 명제를 인용하는 `since`(발견 18), 펼친 꼴을 보는 명령 `expand`(결정 106의 4), 식의 포매터 `fmt`(결정 311, 발견 23의 나머지)와, 앞 단위가 넘긴 것(갈래가 셋 이상인 표의 경계 질문, `impossible` 행과 짝인 칸의 `diff`, `either`의 변이, 멈춘 횟수와 필드를 한쪽에서 더한 주의)을 고정합니다. 고정 자료는 `fixtures/c54/tools/`에 있습니다. 어휘 `Pool`은 수 타입 `Won`(KRW, 0~60)과 열거 `Grade`(Basic, Gold), 엔티티 `Desk`(`paid`)와 사건 넷입니다. 범위 `pool.world`는 `Won`의 여섯 값(0, 9, 10, 29, 30, 60)을, `sparse.world`는 네 값(0, 10, 30, 60)을 엽니다. `sparse.world`에는 경계 10과 30의 아래쪽 값이 없어 경계의 보고의 사례가 씁니다. `next/`는 `diff`의 새 진술, `room_ok.py` 따위는 구현입니다. `fmt_*.goethe`는 표준형이 아닌 진술이고, `pair_a`·`pair_b.goethe`는 `fixtures/c54/cells/`의 `Kiosk`, `cap.goethe`는 `fixtures/c54/expr/`의 `Lodge`를 씁니다. 표의 둘째 칸 끝의 수는 종료 코드입니다.

| 사례 | 무엇을 보는가 |
| --- | --- |
| `c54-json-questions-function` | 함수의 questions 의 --json. 0 |
| `c54-questions-decision` | 결정표의 칸의 경계를 옮긴 변이(할 일 8). 0 |
| `c54-questions-edge-missing` | 양쪽 값이 범위에 다 있지는 않은 경계를 알린다(발견 19의 경계 쪽). 0 |
| `c54-questions-either` | 문장의 either … or 를 and 로 바꾼 변이(PR #205 의 넘길 것 7). 0 |
| `c54-questions-function` | 함수의 갈래의 경계를 옮긴 변이. 이웃한 갈래를 함께 옮기고, examples 가 배제한 것은 묻지 않는다(할 일 8). 0 |
| `c54-questions-table-edges` | 갈래가 셋인 표의 경계를 옮긴 변이(PR #202 의 넘길 것 6). 예전에는 갈래가 셋이면 경계의 질문이 없었다. 0 |
| `c54-questions-unit-broken` | check 를 통과하지 못하는 함수는 변이를 만들지 않는다. 1 |
| `c54-test-crash` | 진술에 없는 예외를 낸 구현. 1 |
| `c54-test-decision-edge` | 결정표의 구현이 경계에서 어긋난다. 1 |
| `c54-test-function` | 함수의 구현을 열거한 입력마다 대조한다. 거절은 사유와 같은 이름의 예외다(할 일 9). 0 |
| `c54-test-no-name` | 함수와 같은 이름이 없는 구현. 2 |
| `c54-test-refused` | 거절해야 하는 입력에 값을 낸 구현. 1 |
| `c54-diff-called-unit` | 글은 그대로이고 부르는 결정표가 바뀐 함수. 0 |
| `c54-diff-decision` | 결정표의 경계를 옮기고 명제를 지운 새 진술(할 일 9). 1 |
| `c54-diff-function-requires` | requires 가 받는 입력이 줄어든 함수. 1 |
| `c54-diff-impossible-pair` | 조건 행과 짝인 impossible 행을 견준다. 예전에는 동치라 했다(PR #202 의 넘길 것 6). 1 |
| `c54-diff-signature` | 입력이 달라 결과를 견주지 못하는 함수. 0 |
| `c54-json-diff-requires` | 받는 입력이 줄고 갈래의 글이 바뀐 함수의 diff(inputs-removed, rules-changed). 1 |
| `c54-json-diff-requires-more` | 받는 입력이 는 함수의 diff(inputs-added). 0 |
| `c54-json-diff-called-unit` | 부른 결정표가 바뀐 함수의 diff(called-changed). 0 |
| `c54-json-diff-signature` | 머리줄이 바뀐 함수의 diff(signature-changed). 0 |
| `c54-audit-feature-since` | 기능이 부른 함수가 다른 단위의 명제를 인용하면 그 근거가 따라 올라온다(17.7). 1 |
| `c54-audit-feature-whole` | 표의 갈래의 빈틈을 선언된 전체에서 보고한다. 판정은 그대로다. 1 |
| `c54-audit-function-approved` | 승인 줄이 있고 check 를 통과하는 함수. 종료 코드 0. 0 |
| `c54-audit-function-broken` | check 를 통과하지 못하는 함수. 1 |
| `c54-audit-function-refused` | 거절 갈래로 가는 입력의 수와 경계(할 일 9, 발견 19). 1 |
| `c54-audit-function-whole` | 선언된 전체에는 맞는 갈래가 없는 값이 있다. 판정은 그대로다(평가 반복 15바퀴의 자료). 1 |
| `c54-audit-since-explored` | 인용한 명제로는 보이지 못해 탐색으로 확인한 since(결정 111). 1 |
| `c54-audit-since-scope` | 인용한 명제가 확인된 입력과 부르는 쪽이 넘기는 인자가 다르다(발견 18). 부른 단위의 닿지 않는 경계도 따라 올라온다. 1 |
| `c54-json-audit-function` | 함수의 audit 의 --json. 1 |
| `c54-json-since-unit-false` | 인용한 명제가 부른 인자에서 거짓인 진단(cited-false). 1 |
| `c54-since-unit` | 값의 근거로 부른 단위의 명제를 든다. 그 명제가 성립하는 모든 값에서 담긴다(#196 의 남은 질문 8). 0 |
| `c54-since-unit-explored` | 인용한 명제만으로는 모자라 열거한 입력에서 확인하고 그렇게 적는다(결정 111). 0 |
| `c54-since-unit-false` | 인용한 명제가 부른 인자에서 거짓이면 오류다(발견 18). 1 |
| `c54-since-unit-mixed` | 갈래 없는 gives 에는 다른 단위의 명제와 섞은 guard 도 적지 못한다(섞는 것은 C-60 부터 받음). 2 |
| `c54-since-unit-uncalled` | 그 값이 부르지 않는 단위의 명제. 2 |
| `c54-since-unit-unknown` | 인용한 단위에 없는 명제. 2 |
| `c54-since-callee` | 부른 단위가 다른 단위의 명제를 인용했는데 이 범위에서 그 근거가 서지 않음(callee-basis). 1 |
| `c54-examples-conflict` | 함수의 examples 와 어긋나는 답. 1 |
| `c54-examples-function` | 함수의 examples: 값과 거절(#196 의 남은 질문 7). 0 |
| `c54-expand-decision` | 결정표의 행을 펼친 꼴. 0 |
| `c54-expand-every` | for every 로 내보내는 사건과 그 효과, impossible, handled by, ignored 행을 펼친 꼴. 0 |
| `c54-expand-feature` | 제안 문서 8절의 자판기를 펼친 꼴. 내보낸 사건이 행에 적은 차례대로다(결정 106의 4). 0 |
| `c54-expand-function` | 함수의 갈래를 펼친 꼴. 0 |
| `c54-expand-impossible-pair` | 조건 행과 짝인 impossible 행(결정 263)을 펼친 꼴. 0 |
| `c54-json-expand` | expand 의 --json. 0 |
| `c54-fmt-decision` | 결정표의 식과 칸을 한 꼴로 쓰고 칸을 맞춘다. 0 |
| `c54-fmt-feature` | 기능의 when 칸과 문장을 한 꼴로 쓴다. 짝인 두 행은 구문 짝으로 남는다. 0 |
| `c54-fmt-function` | 함수의 식을 한 꼴로 쓴다: 이중 부정, either, 남는 괄호, 인자의 차례. 주석과 examples 는 그대로다(발견 23). 0 |
| `c54-fmt-vocabulary` | fmt 는 어휘 파일을 받지 않는다. 2 |
| `c54-json-fmt` | fmt 의 --json: 새 글과 바꾼 줄들. 0 |
| `c54-count-over-cap-mixed` | 멈춘 횟수와 필드를 한쪽에서 견주면 포화의 주의를 낸다(PR #205 의 넘길 것 6). 0 |

고치기 전(`5fe23f2`의 검사기)에는 52개가 모두 실패합니다. 함수와 결정표 파일에 `check` 말고 다른 명령을 쓰면 "아직 check 로만 검사합니다"(2), `examples` 절과 `since <단위>.<명제>`는 읽을 때의 오류(2), `expand`와 `fmt`는 없는 명령(2)이었고, `c54-diff-impossible-pair`는 동치(0), `c54-questions-either`는 `either`의 변이가 없는 25개, `c54-count-over-cap-mixed`는 주의 없는 통과였습니다.

기대 출력이 바뀐 기존 사례는 둘입니다. `c54-other-command`와 `c54-decision-other-command`는 함수와 결정표 파일에 `questions`를 쓰면 오류라는 것을 고정했는데, 마가 그 명령을 받으므로 아직 받지 않는 `monitor`로 명령을 바꿨습니다(종료 코드 2 그대로). 그 밖의 기존 사례의 기대 출력은 그대로입니다.

`test_c54_tools.py`(73개)와 `test_c54_format.py`(18개)가 단위 시험입니다. 앞의 것은 경계를 옮긴 조건을 손으로 쓴 것과 견주는 것과 무작위로 가른 갈래에서 옮긴 뒤에도 정확히 한 갈래인 것(`BoundaryTest`), 선언된 전체의 겹침과 빈틈을 값마다 넣어 본 것과 견주는 것(`DeclaredWholeTest`), 구현 대조의 답의 꼴, 거절, 끝남, 거꾸로 한 번 더 부르기, 예시의 입력(`ImplTest`), 판별 질문의 기각, 경계마다 한 번(이웃이 다른 식으로 적은 같은 경계도), 건너편 값의 타입, 예·아니오 값의 경계, 범위가 좁아 빈 갈래, 사건 여럿을 덮는 행, 경계의 보고(`QuestionsTest`), 함수와 결정표의 `diff`와 짝인 `impossible` 행(`DiffTest`), 다른 단위의 명제를 인용한 `since`(`SinceTest`, `ReviewSinceTest`), `audit`의 거절 입력과 종료 코드(`AuditTest`), 펼친 꼴의 효과에 내보낸 인자가 드는 것과 겹치는 이름을 바꾸는 것(`ExpandTest`), 조건의 글을 만들 때 멈추지 않는 것(`SpelledTest`), 멈춘 횟수와 필드를 섞은 비교의 주의를 모든 값과 견주는 것(`MixedCountTest`)을 봅니다. 뒤의 것은 결정 311의 2입니다. 깊이 2까지의 식 모두와 무작위 식 4000개에서 바꿔 쓴 앞뒤의 뜻이 참, 거짓, 정해지지 않음까지 같고 다시 돌려도 같은 것(`CanonTest`), 예·아니오를 내는 부름은 `is one of`로 잇지 않는 것(`YesNoTest`), 제안 문서의 예시와 고정 자료의 파일을 바꿔 쓴 앞뒤의 `check`가 같은 판정이고 주석과 `examples`가 그대로인 것, 짝인 행이 짝으로 남는 것, 드문 배치(`FilesTest`)입니다. 독립 검토가 찾은 것은 독스트링에 "독립 검토", "두 번째 독립 검토", "세 번째 독립 검토"라고 적었습니다. `5fe23f2`의 검사기에서는 둘 다 가져오기부터 실패합니다(`boundary`, `whole`, `formatter`가 없음).

기존 시험에서 바꾼 것은 다음입니다. `test_c54_function.py`의 `test_other_commands_refuse_function_files`는 `test_monitor_refuses_function_files`로, `test_c54_decision.py`의 `test_other_commands_refuse_decision_files`도 `monitor`만 보게, 그 파일의 `test_sections`는 `examples`가 맨 끝이 아니면 오류임을 보게 고쳤습니다(마가 그 명령과 절을 받음). `test_c57_review_fixes.py`의 `ProposalTextTest`와 `DocsTest`, `test_c58_review_fixes.py`의 `GuideAiTest`와 `DecisionsTest`, `test_c59_review_fixes.py`의 `DocsTest`는 제안 문서의 머리와 `guide-ai.md` 10절과 `README.md`의 바뀐 글, 결정의 범위 272~311입니다.

### 2단계의 바. 전환 (C-54 바)

`cmd`의 주석이 `C-54 바`로 시작하는 사례 12개입니다. goethe 2의 2단계 단위 바(제안 문서 17.3)가 오류로 올린 옛 꼴 셋(예·아니오를 내는 맨 부름, 문법의 낱말과 같은 받는 값의 이름, `policy` 절. 결정 273의 3)과, 앞 단위들이 바로 미룬 출력(결정 317)을 고정합니다. 고정 자료는 `fixtures/c54/switch/`에 있습니다. 어휘 `Till`은 수 타입 `Coin`과 `Part`(KRW, 0~50), 열거 `Mood`, 예·아니오를 내는 정의 `rich`, 사건 넷이고, `big.goethe`는 예·아니오를 내는 함수입니다. 범위 `till.world`는 경계 10과 30의 양쪽 값을, `sparse.world`는 30의 한쪽 값만 엽니다. `bare_*.goethe`와 `policy_none.goethe`와 `words/`는 옛 꼴을 일부러 적은 진술이고, `next/`는 `diff`의 새 진술입니다. 표의 둘째 칸 끝의 수는 종료 코드입니다.

| 사례 | 무엇을 보는가 |
| --- | --- |
| `c54-switch-bare-feature`, `c54-switch-json-bare-feature` | 기능의 `when` 칸, 문장, `expect`에 그대로 적은 맨 부름이 자리마다 `expr-kind`다(결정 260의 2). 2 |
| `c54-switch-bare-define` | 정의의 본문에 그대로 적은 맨 부름. 2 |
| `c54-switch-bare-function` | 함수의 갈래의 조건과 값에 그대로 적은 맨 부름. 2 |
| `c54-switch-bare-decision` | 결정표의 `result` 칸의 맨 부름은 오류이고 머리의 부름 열(결정 302)은 그대로다. 2 |
| `c54-switch-event-word`, `c54-switch-json-event-word` | 받는 사건의 값의 이름이 문법의 낱말이면 어휘의 그 줄의 `event-value`다(결정 261). 2 |
| `c54-switch-policy-none` | `none`만 적은 `policy` 절도 `policy-unsupported`다. 2 |
| `c54-switch-audit`, `c54-switch-json-audit` | 기능의 `audit`의 새 줄: `impossible` 행이 근거로 든 문장, 경계의 양쪽 값에 닿았는지, 선언된 전체에서도 저마다 하나에 맞음(PR #208의 남은 질문 2). 승인이 없어 1 |
| `c54-switch-questions-pair` | 구문 짝 두 갈래의 경계를 옮긴 변이(PR #208의 남은 질문 1의 (가)). 0 |
| `c54-switch-diff-called` | 글은 그대로이고 부르는 함수의 파일이 바뀐 기능의 `called-changed`(PR #208의 남은 질문 2). 0 |

고치기 전(`a1f8f09`의 검사기)에는 12개가 모두 실패합니다. 오류 2를 고정한 여덟은 옛 꼴을 오류로 보지 않았습니다. 셋(`bare-function`, `bare-decision`, `policy-none`)은 통과했고(0), 다섯은 읽힌 뒤에 `policy` 절이 없다는 닫힘 검사의 오류로 실패했습니다(1). `audit`에는 새 줄과 새 키가 없었고, `questions`의 변이는 하나 적었습니다. `diff`는 `policy` 절이 없다는 오류로 동치를 판정하지 않았고(1), 그 절을 채우면 부른 함수가 바뀌었는데도 "동치"였습니다.

기대 출력이 바뀐 기존 사례는 116개이고, 종료 코드가 바뀐 것은 `c20-evidence-approved`(0에서 1) 하나입니다. 까닭은 다음과 같습니다.

- 58개는 `policy` 절 세 줄이 빠져 밀린 줄 번호나 진술과 어휘의 해시만 바뀌었습니다.
- 21개는 `PlaceOrder`의 `audit`입니다. 진술의 해시, 구문 짝의 글(`G와 not G`에서 `X equals yes와 X equals no`로. `--json`은 `pair`), `impossible` 행의 근거가 바뀌었습니다. 그 가운데 열셋(`c01-audit-unmet`, `c01-demo-9-audit`, `c03-json-audit-unmet`, `c03-json-demo-9-audit`, `c03-json-tested-void`, `c20-evidence-approved`, `c20-evidence-hand-ledger`, `c20-evidence-monitor-violated`, `c20-evidence-tested-no-walks`와 뒤의 셋의 `c20-evidence-json-*`, `c49-audit-alone`)은 승인 기록이 옮기기 전의 진술에 묶여 있어 승인이 낡았다는 오류가 하나 늘었습니다. 승인 기록은 소유자만 고치므로, 소유자가 다시 승인한 뒤 이 열셋을 다시 기록합니다. `prototype/demo_output.txt`의 9단계도 같습니다.
- 18개는 다른 기능의 `audit`입니다. 넷(`c06-approval-audit`, `c06-booking-audit`, `c54-cell-audit-impossible`, `c55-audit-handed-unreached`)은 `impossible` 행의 근거가, 열넷은 `경계` 줄이나 선언된 전체의 줄이 늘었습니다.
- 일곱(`c37-questions-as`, `c37-questions-as-step`, `c37-questions-as-table`, `c37-table-questions`, `c37-table-questions-does`, `c37-table-questions-word`, `c37-switch-json-scope-edge-compare`)은 구문 짝의 경계를 옮긴 변이가 늘었습니다.
- 셋(`c03-json-form-errors`, `c20-f13-line-forms`, `c54-fmt-feature`)은 `policy` 절의 글이 바뀌었거나 그 절이 없어졌고, 셋(`c37-json-expr-kind`, `c44-define-yes`, `c54-expr-yesno-call-errors`)은 조건의 글에 `either`가 들었고, 둘(`c44-enum-subset`, `c46-example-theater`)은 값의 이름이 `by`에서 `customer`로 바뀌었고, `c54-expand-every`는 펼친 글에 `equals yes`가 붙었고, `c54-diff-function-changed`는 부른 함수의 줄이 늘었습니다. 둘(`c54-diff-called-unit`, `c54-json-diff-called-unit`)은 부른 결정표의 승인 줄을 세지 않아 바뀐 줄의 수가 5에서 4가 되고 처음 바뀐 줄이 2에서 7이 되었습니다.

`test_c54_switch.py`가 단위 시험입니다. 자리마다의 맨 부름과 `equals`로 견준 꼴(`BareCallTest`), `policy` 절(`PolicyTest`), 문법의 낱말마다의 값의 이름(`EventWordTest`), 저장소의 새 꼴 진술에 옛 꼴 셋이 남지 않은 것(`RepositoryTest`. 글로 찾고, 일부러 둔 자료는 이름으로 뺌), `audit`의 새 키와 말할 것이 없을 때(`AuditTest`), 부른 단위의 파일이 바뀐 `diff`와 그 승인 줄만 바뀐 것(`DiffTest`), 구문 짝의 변이(`QuestionTest`), 횟수의 `is one of`의 포화의 주의를 손으로 센 것과 견주는 것(`CapTest`)을 봅니다. 옛 꼴의 `policy` 절을 지우는 이전 도구는 `test_c37_migrate.py`의 `PolicyTest`가 봅니다.

기존 시험에서 바꾼 것은 다음입니다. 시험 안에 글로 적은 진술의 맨 부름에 `equals yes`나 `equals no`를 붙이고 `policy` 절을 지웠습니다. `test_c37_expr.py`의 `test_kinds_after_sixth_review`는 맨 부름의 오류가 먼저 걸리지 않게 하고 그것을 단언합니다. `test_c47_review_fixes.py`의 `ExpectNamesTest`는 `guide-ai.md`의 줄 번호를 옮겼습니다. `test_c54_tools.py`는 구문 짝 두 갈래의 표에 경계의 변이가 없음을 보던 것을 있음을 보게 고쳤고(결정 317의 1), `test_c54_cells.py`와 `test_c59_review_fixes.py`는 `reliance`의 새 키를 더했습니다. 소유자가 다시 승인할 때까지 `prototype/`의 승인 기록이 낡으므로, 승인을 보지 않는 `test_c20_evidence.py`의 두 시험은 사본에서 기록을 치우고, `test_c54_function.py`의 승인 해시의 시험은 기록 대신 진술, 어휘, 범위의 줄에서 셈한 값과 견줍니다. `language_guide.py`의 채택되지 않은 구문의 목록에서 `either`를 뺐습니다(결정 97로 채택). `test_c57_review_fixes.py`, `test_c58_review_fixes.py`, `test_c59_review_fixes.py`의 문서 시험은 제안 문서의 머리와 결정의 범위 272~317, 언어 안내서의 `or`의 행이고, `test_c55_review_fixes.py`의 `guide-ai.md`의 줄 수는 444입니다.

### 바 뒤의 작은 PR. 근거의 인용과 단위의 장부 (C-60)

`cmd`의 주석이 `C-60`으로 시작하는 사례 18개입니다. 소유자가 2026-12-23에 PR #208의 남은 질문 4와 10에 답한 것(결정 313의 2, 결정 316)을 고정합니다. 고정 자료는 `fixtures/c60/`에 있고, 어휘 `Pool`과 결정표 `Cut`, 함수 `Even`과 `Bill`은 `fixtures/c54/tools/`의 것을 씁니다. `bill.approval`, `cut.approval`과 `*_changed.approval`은 사람의 승인이 아니라 합성한 기록입니다.

| 사례 | 무엇을 보는가 |
| --- | --- |
| `c60-since-guard-unit`, `c60-since-guard-table` | `since guard, Cut.I2`. 갈래의 조건(행의 칸)과 인용한 명제가 함께 성립하는 모든 값에서 담긴다. 차례는 상관없다. 0 |
| `c60-since-guard-explored` | 함께 들어도 모자라면 열거한 입력에서 확인하고 그렇게 적는다(결정 111). 0 |
| `c60-since-guard-requires`, `c60-since-guard-refuses` | 조건이 부른 단위의 `requires`를 보장하지 못하거나 거절에 닿으면 `since guard` 하나일 때와 같은 오류다. 1 |
| `c60-since-no-guard-requires` | `requires`가 있는 단위의 부름에 명제만 든 것(`requires-since`). 1 |
| `c60-feature-since` | 기능 표의 `does`와 `emits`에서 행의 조건, 부른 단위의 명제, 자기 문장을 함께 든다. 0 |
| `c60-feature-since-false`, `c60-json-feature-since-false` | 인용한 명제가 행이 넘긴 인자에서 거짓이다(`cited-false`와 시나리오). 1 |
| `c60-feature-since-uncalled`, `c60-feature-since-unknown` | 그 식이 부르지 않는 단위의 명제, 그 단위에 없는 명제(`since-unknown`). 1 |
| `c60-feature-since-callee` | 부른 단위의 근거가 이 범위에서 서지 않는다(`callee-basis`, 결정 314). 1 |
| `c60-audit-tested`, `c60-json-audit-tested` | 결정표의 `check`와 `test`의 증거를 장부에서 읽어 다시 만든다. 0 |
| `c60-audit-other-world` | 장부의 증거가 다른 범위의 것이면 무효이고(`ledger-stale`), 요구한 `checked`는 그 자리에서 만든 것으로 충족한다. 0 |
| `c60-audit-approved` | 승인 기록의 해시가 맞는다. 0 |
| `c60-audit-approval-stale`, `c60-audit-decision-approval-stale` | 승인 기록의 해시가 다르다(`approval-stale`). 다른 단위를 부르면 그 파일도 해시에 든다고 적는다. 1 |

고치기 전(`8e4c948`의 검사기)에는 16개가 실패합니다. 섞은 목록의 다섯은 읽지 못했고(2), 기능 표의 거짓이거나 모르는 명제를 든 넷은 통과했습니다(0). 승인 기록이 낡은 둘도 기록을 보지 않아 통과했습니다(0). 나머지 다섯은 종료 코드는 같고 글이 달랐습니다. `c60-feature-since`와 `c60-feature-since-callee`는 전에도 같은 출력이었고, 판정이 그대로인 것을 고정합니다.

기대 출력이 바뀐 기존 사례는 77개이고, 종료 코드가 바뀐 것은 없습니다. 까닭은 다음과 같습니다.

- 54개는 함수와 결정표의 `check`와 `test`의 끝 줄이 "증거는 아직 장부에 기록하지 않습니다"에서 장부에 기록했다는 글(명제가 없으면 기록할 증거가 없다는 글)로 바뀌었습니다. 그 가운데 `--json`인 셋(`c54-decision-json-rows`, `c54-json-example-divide`, `c58-json-enum-call`)은 `evidence`가 생겼습니다.
- 11개(`c54-argument-no-basis`, `c54-decision-requires-guard`, `c54-function-member-oneof`, `c54-function-member-step`, `c54-json-argument-no-basis`, `c54-no-basis`, `c57-callee-decision`, `c57-callee-feature`, `c57-callee-function`, `c57-callee-nested`, `c57-json-callee-basis`)는 `since`를 어떻게 적는지 알리는 글이 두 꼴을 모두 적습니다.
- 둘(`c54-audit-function-approved`, `c54-json-audit-function`)은 단위의 `audit`이 승인 기록을 봅니다.
- `c54-since-unit-mixed`는 섞은 목록이 아니라 갈래 없는 `gives`의 `guard`를 오류로 듭니다.
- `--json`의 열하나(`c03-json-negative-reached`, `c03-json-negative-subtraction`, `c03-json-sub-no-since`, `c03-json-sub-unknown-basis`, `c37-json-basis`, `c37-table-json-basis`, `c37-table-json-effect-any`, `c54-json-argument-no-basis`, `c54-json-requires-since`, `c54-json-since-unit-false`, `c57-json-callee-basis`)는 근거의 진단에 붙는 `repairs.allowed`에 인용을 고치는 글이 한 줄 늘었습니다. 두 사례(`c54-json-argument-no-basis`, `c57-json-callee-basis`)는 위의 둘째 항목에도 듭니다.

`test_c60_units.py`가 단위 시험입니다. 섞은 목록(`MixedBasisTest`), 기능 표의 인용(`FeatureRowTest`, `LifecycleRowTest`), 장부의 내용과 `audit`이 다시 만드는 것(`LedgerTest`), 승인 기록(`ApprovalTest`), 승인 기록을 쓰는 명령(`ApprovalCommandTest`. 임시 폴더의 사본에서만 돌림), 제품과 예시에 새 승인 기록이 없는 것(`NoNewRecordsTest`)을 봅니다. 글에 "독립 검토"라 적힌 아홉은 반영한 뒤의 독립 검토가 찾은 것을 지킵니다.

기존 시험에서 바꾼 것은 다음입니다. `test_c54_tools.py`의 `test_the_branch_condition_is_not_a_basis`는 `guard, Cut.I2`를 오류가 아니라 받는 꼴로 보고, `test_does_not_write_evidence`의 `test`는 틀린 구현으로 돌립니다(맞는 구현이면 이제 장부를 씀). `test_c54_function.py`와 `test_c54_decision.py`의 예시의 `check`는 예시 폴더에 장부를 남기지 않게 사본에서 돌고, `evidence`가 None이 아닌 것을 봅니다. `test_c54_decision.py`의 `test_since`는 바뀐 오류의 글을 찾습니다. `test_c48_review_fixes.py`의 `test_unreadable`은 해시를 읽는 함수를 옮긴 `ledger.py`에서 막습니다.

### 평가 반복 16바퀴의 반영 (C-61)

`cmd`의 주석이 `C-61`로 시작하는 사례 32개입니다. 소유자가 2026-12-06에 정한 평가 반복의 열여섯째 바퀴(`main`의 `b1303ec`)의 발견 가운데 검사기의 것과 앞 PR이 넘긴 글, 예제 다섯(체온 경보, 84~87)을 고정합니다. 발견과 처리는 `docs/reviews/2026-12-24-review-loop-16.md`에 있습니다. 고정 자료는 `fixtures/c61/`이고, `power/`와 예제 다섯(`ward/`, `umbrella/`, `bottle/`, `loan/`, `market/`)의 진술은 예시 폴더의 것을, 어휘 `Dial`과 그 범위는 `fixtures/c59/`의 것을 씁니다. `fixtures/c61/ledger/.goethe-evidence.json`은 `check`가 쓴 장부의 문장 번호 하나를 짝 없는 대리 문자로 손으로 바꾼 것입니다(장부는 `.gitignore`에 있어 `git add -f`로 넣었습니다).

| 사례 | 무엇을 보는가 | 고치기 전 |
| --- | --- | --- |
| `c61-questions-spec-broken`, `c61-json-questions-spec-broken` | 오류 1. `charge.goethe`의 I2를 `equals 90`으로 바꾼 진술의 `questions`. `spec-not-checked`와 `check`의 오류. 1 | 변이 42개를 모두 기각으로 세어 질문 0개(0) |
| `c61-within-other-state` | 오류 2. `within`의 조건 `visit.locker.state is one of Free, Broken`. 0 | `within-unknown-state`(1) |
| `c61-divisor-without-zero` | 오류 3. `one of -1, 1`인 `Turn`으로 나누는 `Flip`. 0 | "0 일 수 있다"와 "N의 한계를 넘을 수 있다"의 두 오류(1) |
| `c61-test-impl-gone`, `c61-test-function-impl-gone` | 오류 4. 스스로를 지우는 구현의 `test`. 기능과 함수. 0 | 통과한 뒤 `FileNotFoundError`의 Traceback. 다만 이 두 자료는 예전 검사기에서 `check`부터 통과하지 못해(오류 2와 3) 그 전에 1로 끝났고, 예전에도 통과하는 진술로 바꾸면 Traceback이 난다 |
| `c61-check-ledger-surrogate`, `c61-audit-ledger-surrogate` | 오류 4. 짝 없는 대리 문자가 든 장부(`ledger-syntax`). 2 | `UnicodeEncodeError`의 Traceback |
| `c61-diff-row-since`, `c61-json-diff-row-since` | 오류 6. 표의 `does`와 `emits`의 `since guard`를 `since guard, I1`로 바꾼 `diff`(`clause-changed`). 0 | "동치"(0) |
| `c61-audit-called-unit`, `c61-json-audit-called-unit` | 오류 7. 부른 함수의 승인 줄과, 그 함수의 열거가 닿지 않는 경계. 승인 전이라 1 | 파일 이름만(1) |
| `c61-exactly-when-and` | 오류 8. `exactly when`의 양쪽에 `and`를 괄호 없이 이은 것의 안내. 2 | "해석되지 않은 부분이 남음"(2) |
| `c61-either-call`, `c61-yesno-argument` | 오류 11. `either`의 항에 둔 괄호 없는 부름, 입력으로 넘긴 예·아니오 부름의 안내. 2 | 부름도 된다는 글, 까닭이 없는 글(2) |
| `c61-audit-overlap-function` | 오류 11. 함수의 `audit`의 겹침·빈틈은 연 값에서만 본다. 1 | "연 값과 도달한 값"(1) |
| `c61-audit-row-since` | 앞 PR이 넘긴 글. 받은 값을 읽는 행의 `since guard`는 도달한 값과 열거한 값에서 확인했다. 1 | "도달한 값에서"(1) |
| `c61-monitor-guard-cell` | 앞 PR이 넘긴 글. 로그가 닿은 갈래의 겹침에 칸과 겹친 행을 적는다. 2 | 상태만(2) |
| `c61-since-gap`, `c61-since-gap-callee` | 오류 5(설계 변경 16-1, 결정 322). `requires`가 부르는 함수의 빈틈을, 값을 보이지 못하는 명제 `Cut.I1`을 들어도 알린다. 그 함수를 부르는 파일은 `callee-basis`. 1 | 통과(0) |
| `c61-since-gap-exact` | 오류 5. 값을 보이는 명제 `Cut.I2`를 든 같은 함수. 1 | 같은 출력(1) |
| `c61-example-is-fever`, `c61-example-watch-fever` | 예제 `ward/`. 입력 6가지, 상태 24개와 전이 144개. 0 | 같은 출력 |
| `c61-example-borrow-umbrella` | 예제 84 `umbrella/`. 상태 7개와 전이 63개. 0 | 같은 출력 |
| `c61-example-refund`, `c61-example-take-back` | 예제 85 `bottle/`. 입력 6가지와 갈래 2개, 상태 1590개와 전이 11130개. 0 | 같은 출력 |
| `c61-example-adult`, `c61-example-loan-limit` | 예제 86 `loan/`. 입력 4가지, 입력 48가지와 행 5개와 거절 24가지. 0 | 같은 출력 |
| `c61-example-discount`, `c61-example-delivery`, `c61-example-net`, `c61-example-pay` | 예제 87 `market/`. 입력 30가지와 행 4개, 10가지, 30가지, 30가지. 0 | 같은 출력 |

고치기 전(`b1303ec`의 검사기)에는 `c61-since-gap-exact`와 예제 열하나를 뺀 20개가 실패하고, 그 열둘은 같은 출력을 냅니다.

기대 출력이 바뀐 기존 사례는 22개이고, 글만 바뀌었습니다(종료 코드는 그대로). 까닭은 다음과 같습니다.

- 넷(`c54-audit-feature-since`, `c54-audit-feature-whole`, `c57-audit-callee`, `c59-audit-calls`)은 기능의 `audit`의 부른 단위 줄에 승인 줄과 닿지 않는 경계가 붙었습니다(오류 7). `c59-audit-calls`는 바로 아래 항목에도 듭니다.
- 둘(`c37-log-audit`, `c37-table-audit`)과 `c59-audit-calls`는 `since guard`의 줄이 열거한 값도 적습니다(앞 PR이 넘긴 글).
- 셋(`c40-expr-either`, `c54-expr-either-paren`, `c59-either-form`)은 `either`의 안내가 부름을 견주어 괄호로 묶으라고 적습니다(오류 11).
- `c54-audit-function-whole`은 함수의 겹침·빈틈 줄이 도달한 값을 적지 않습니다(오류 11).
- 열둘(`c03-json-negative-reached`, `c03-json-negative-subtraction`, `c03-json-sub-no-since`, `c03-json-sub-unknown-basis`, `c37-json-basis`, `c37-table-json-basis`, `c37-table-json-effect-any`, `c54-json-argument-no-basis`, `c54-json-requires-since`, `c54-json-since-unit-false`, `c57-json-callee-basis`, `c60-json-feature-since-false`)은 `--json`의 `repairs.allowed`에 `values` 줄을 초안으로 내어 사람의 확정을 받는다는 한 줄이 늘었습니다(오류 10).

`c03-json-questions-truncated`(원본의 탐색이 상태 상한에 걸리는 `questions`)는 그대로 종료 코드 2입니다. 상한에 걸리기만 한 것은 진술이 틀렸다는 뜻이 아니라서 `spec-not-checked`로 바꾸지 않았습니다.

`test_c61_review_fixes.py`가 단위 시험입니다. `check`를 통과하지 못하는 기능의 `questions`(`QuestionsNeedACheckedSpecTest`), `within`의 다른 엔티티의 상태와 `fmt`(`WithinStateTest`), 나누는 수의 0과 결과의 구간(`DivisorTest`. 값마다 실제 나눗셈과 견줌), 명제만 인용한 `since`의 `requires`의 빈틈(`SinceGapTest`), Traceback 둘(`StopTest`), 표의 `since`의 `diff`와 한쪽에만 있는 행(`DiffRowSinceTest`), 부른 단위의 승인과 경계(`AuditCalledUnitsTest`), 받은 값을 읽는 행의 근거(`RowSinceReceivedTest`), 안내의 글과 `monitor`와 `test`의 겹친 행(`WordsTest`)을 봅니다.

기존 시험에서 바꾼 것은 다음입니다. `test_c54_format.py`의 `test_within_joins_the_state_of_another_entity`는 `within`에서도 다른 엔티티의 상태를 `is one of`로 바꾸는 것을 봅니다(예전 이름은 `test_within_keeps_the_state_of_another_entity`이고 바꾸지 않는 것을 봤음). `test_c37_switch.py`의 `monitor`의 겹침과 `test_c40_review_fixes.py`의 `either`는 바뀐 글을 찾고, `test_c51_review_answers.py`는 예시의 기능을 마흔일곱으로 셉니다. `test_c57_review_fixes.py`, `test_c58_review_fixes.py`, `test_c59_review_fixes.py`는 `docs/decisions.md`와 제안 문서의 머리의 결정 번호를 320까지로 찾습니다. goethe-playground의 `press/test_press.py`는 `guide-ai.md` 252행의 고친 첫머리를 찾습니다.

### 검사 도구의 수리 (C-62)

새 적합성 사례는 없습니다. 검사기를 빠르게 했을 뿐 판정, 종료 코드, 출력은 바꾸지 않았고, 그것은 모든 사례의 기대 출력이 그대로인 것으로 봅니다.

`test_c62_check_tools.py`가 단위 시험입니다. 탐색이 모은 참거짓이 상태마다 바로 셈한 것과 같은지와 모으지 않아야 하는 사본(`SharedTruthTest`), 상태를 읽지 않는 불변식을 한 번만 셈하는지(`ExploreCostTest`. 시간이 아니라 셈의 횟수를 봄), 두 진술의 구별이 줄이지 않고 적은 것과 같은 결과를 내는지(`DistinguishTest`), 최상위 `README.md`의 주문 접수 표가 `prototype/place_order.goethe`의 행 그대로이고 검사기가 읽는지(`RootReadmeTest`)를 봅니다.

기존 시험에서 바꾼 것은 둘입니다. `test_c47_review_fixes.py`는 최상위 `README.md`에 `policy` 결정표를 적은 글이 없는 것을 보고, `test_c57_review_fixes.py`는 `pg-site`의 제한을 60분으로 봅니다(결정 324).

### 평가 반복 17바퀴의 반영 (C-63)

`cmd`의 주석이 `C-63`으로 시작하는 사례 34개입니다. 소유자가 2026-12-06에 정한 평가 반복의 열일곱째 바퀴(`main`의 `7abd122`)의 발견 가운데 검사기의 것과 결정 332~334, 새 예제 넷(결정 335)을 고정합니다. 발견과 처리는 `docs/reviews/2026-12-25-review-loop-17.md`에 있습니다. 고정 자료는 `fixtures/c63/`이고, `gauge/`, `charge/`, `digits/`, `billing/`, `kitchen/`의 진술은 저장소의 다른 진술에서 한 자리만 바꾼 사본입니다. `ring/`, `lend/`, `ride/`는 지시가 적은 재현을 옮긴 새 어휘입니다. `counter/`, `parking/`, `climate/`, `power/`, `billing/`의 나머지 파일은 예시 폴더의 것을, 어휘 `Dial`과 `Delivery`와 그 범위는 `fixtures/c59/`와 `fixtures/c52/delivery/`의 것을 씁니다.

| 사례 | 무엇을 보는가 | 고치기 전 |
| --- | --- | --- |
| `c63-monitor-log-surrogate`, `c63-json-monitor-log-surrogate` | 오류 1. 사건 이름이 짝 없는 대리 문자인 로그. `log-syntax`이고 그 글자는 `\ud800`으로 적는다. 2 | `UnicodeEncodeError`의 Traceback |
| `c63-check-digits`, `c63-json-check-digits` | 오류 1. 어휘의 4301자리 정수. `number-digits`. 2 | `ValueError`의 Traceback(`--json`은 `internal-error`, 3) |
| `c63-diff-one-sided-field` | 오류 2. 새 진술만 바꾸는 필드. 차이는 `Set(g1, n: 9)`의 `level 0 → 4` 하나. 0 | `KeyError`의 Traceback |
| `c63-diff-one-sided-event` | 오류 2. 위와 같고 새 어휘에 사건 하나가 더 있다. 0 | 동작이 같은 `n: 0`과 `n: 5`를 차이로 적고 `n: 9`를 빠뜨림(0) |
| `c63-diff-cells-impossible` | 오류 2와 같은 것. PR #215가 넘긴 짝. 이전 진술이 `check`를 통과하지 못해 1 | `KeyError`의 Traceback |
| `c63-check-state-filter` | 오류 3. 요금제의 이름 `Yearly`로 고른 모음. `unknown-state`. 2 | 늘 빈 모음이라 통과(0) |
| `c63-check-state-filters-used` | 오류 3. 상태로 고른 모음을 `when`, `does`, `emits`, `always`, `within`, `expect`에 쓴 바른 진술. 0 | 같은 출력 |
| `c63-questions-parking`, `c63-questions-climate` | 오류 4. 질문의 두 선택지가 정말 갈리는 시나리오로 묻는다. 0 | 아무 일도 하지 않는 전이와 무시를 가르는 시나리오(0) |
| `c63-diff-ignored-nothing` | 오류 4. `ignored` 행을 `any \| nothing \| nothing`으로 바꾼 `diff`는 동치다. 0 | 동작의 차이(0) |
| `c63-test-broken-impossible` | 오류 5. `drop` 없는 가정을 깬 `Pickup(o1)`에서만 틀린 구현을 잡는다. 1 | 통과(0) |
| `c63-test-skipped-steps`, `c63-json-test-skipped-steps` | 오류 5. 바른 구현은 통과하고, 견주지 않은 걸음의 까닭과 수를 적는다(`skipped`). 넘긴 칸에 닿은 사건에 `if broken`의 경보가 걸려 있으면 그 경보만 따로 견준 수를 적는다(`alerts`. C-64 전에는 `monitor`가 본다고 적었다). 0 | 그 걸음을 말없이 건너뜀(0) |
| `c63-monitor-broken-impossible` | 오류 5. 같은 걸음을 보는 `monitor`. 1 | 같은 출력 |
| `c63-check-timer-not-resting` | 오류 8. 걸린 타이머가 보내는 상태가 머무는 상태가 아니라고 적는다. 1 | 타이머가 걸려 있지 않다는 글(1) |
| `c63-check-world-list-named`, `c63-check-world-list-comma` | 오류 9. 목록 항목을 잘못 적은 인스턴스 줄에 받는 꼴을 붙인다. 2 | 꼴이 없는 글(2) |
| `c63-diff-when-since` | 결정 332. `when` 칸의 `since I1`을 `since I2`로 바꾼 `diff`(`clause-changed`). 0 | "동치"(0) |
| `c63-check-alert-count` | 오류 6(결정 333). `drop` 없는 가정을 깬 `Ping(u1)`의 행은 그 걸음의 경보를 세지 않은 횟수로 고른다. 예시 E1이 통과한다. 0 | E1의 충돌(1) |
| `c63-test-alert-count` | 오류 6. 경보를 먼저 세고 행을 고르는 틀린 구현. `Ping(u1)` 하나의 반례. 1 | 통과(0) |
| `c63-monitor-alert-count` | 오류 6. 바른 로그. 가정이 깨졌다는 발견 하나만 적는다. 1 | "진술에 없는 출력"과 "요구한 출력이 없습니다"가 더 붙음(1) |
| `c63-check-timer-four` | 오류 7(결정 334). 타이머를 네 번 다 쓴 뒤의 `Start`가 갇힌다. `timer-exit`와 L1. 1 | 통과(0) |
| `c63-check-assumption-four` | 오류 7. `at most 4`의 가정이 막는 `impossible` 행에 닿지 않는다. 0 | 닿는다는 실패(1) |
| `c63-diff-timer-number` | 오류 7. 타이머의 수를 4에서 5로 바꾼 `diff`는 동작의 차이를 보인다. 두 진술이 모두 `check`를 통과하지 못해 1 | 동작의 차이 "없음"(0) |
| `c63-check-assumption-over-cap`, `c63-json-check-assumption-over-cap` | 결정 334의 3. `at most 101 in total`은 `assumption-over-cap`. 1 | 통과(0) |
| `c63-example-share-strip`, `c63-example-sell-lot`, `c63-example-take-pill`, `c63-example-face-of`, `c63-example-half-of`, `c63-example-hour-of` | 결정 335. 예제 96, 97, 99, 100. 원고가 적은 상태와 전이와 입력의 수. 0 | 같은 출력 |

고치기 전(`7abd122`의 검사기)에는 `c63-check-state-filters-used`와 `c63-monitor-broken-impossible`과 예제 여섯을 뺀 26개가 실패합니다.

기대 출력이 바뀐 기존 사례는 14개이고, 글만 바뀌었습니다(종료 코드는 그대로). 까닭은 다음과 같습니다.

- 여섯(`c01-demo-3-test`, `c03-json-demo-3-test`, `c06-booking-test`, `c49-walks-zero`, `c50-test-saturated`, `c51-test-walk-undefined`)은 `test`가 견주지 않은 걸음의 수를 적습니다(오류 5). `prototype/demo_output.txt`도 같은 한 줄이 늘었습니다.
- 둘(`c03-json-diff-guarantees`, `c20-compare-diff-no-drop`)은 `drop` 없는 가정을 깬 사건이 `impossible` 행에 닿은 걸음을 "일어날 수 없다고 진술한 칸" 대신 그대로인 상태와 경보로 적습니다(오류 5).
- 셋(`c03-json-negative-reached`, `c03-json-no-timer`, `c20-f13-json-diff-resting`)은 `timer-exit`의 할 일에 한 문장이 늘었습니다(오류 8).
- 둘(`c03-json-truncated`, `c03-json-questions-truncated`)은 상한의 할 일이 바뀌었습니다. `--max-states`를 늘리라는 것에 "상태 상한에 걸렸다는 글이면"이 붙고, `at most`의 수가 크다는 글이면 스스로 줄이지 않고 사람에게 물으라는 문장이 늘었습니다(결정 334).
- `c61-example-pay`는 `Pay`의 근거에 `Delivery.I1`이 늘었습니다(결정 331). 입력의 수와 판정은 그대로입니다.

`test_c63_review_fixes.py`가 단위 시험입니다. 읽지 못하는 로그와 그 뒤의 `audit`(`StoppedLogTest`), 정수를 적는 자리마다의 자릿수의 상한(`DigitsTest`), 구현이 찍거나 던지거나 돌려준 이상한 값(`OddImplementationTest`), 옮기지 못하는 글자의 출력과 장부에 적지 못하는 이름(`OutputTest`), 한쪽 진술만 바꾸는 필드의 `diff`(`OneSidedFieldTest`), 상태로 고른 모음의 자리 아홉과 명령마다의 판정, 상태가 없는 대상(`StateFilterTest`), 아무 일도 하지 않는 전이와 `ignored`(`NothingAndIgnoredTest`), `drop` 없는 가정을 깬 `impossible` 행의 `test`와 `monitor`(`BrokenOnImpossibleTest`), 타이머의 글(`TimerTextTest`), 범위의 목록 항목(`WorldItemTest`), `when` 칸의 `since`(`WhenSinceTest`), 고친 문서의 문장(`DocsTest`)을 봅니다. 여는 대괄호 10만 개짜리 로그는 파일이 커서 사례로 두지 않고 여기서 만듭니다.

`test_c63_answers.py`는 소유자의 세 답의 시험입니다. 경보를 세는 때와 그대로인 것(`AlertIsCountedAfterTheRowTest`), 가정과 타이머의 수 3, 4, 9와 상한 100, 겹쳐 적은 이름, 예전대로 3에서 멈춰 읽는 식의 횟수(늘 같은 두 횟수의 비교, 닿을 수 없는 행, `drop` 없는 가정의 `diff`), 그 횟수를 읽는 진술에서 놓치는 위반 넷(결정 334의 대가. 바뀌면 알 수 있게 고정함), `diff`와 `monitor`(`CountedToTheWrittenNumberTest`), 예제 넷의 수(`NewExamplesTest`), 기록과 안내서의 글(`DocsTest`)을 봅니다.

기존 시험에서 바꾼 것은 셋입니다. `test_c51_review_answers.py`의 예시를 훑는 시험은 새 예제의 기능 셋을 더해 쉰을 봅니다. `test_c21_contract.py`는 사본에서 돌린 결과를 ASCII로 이스케이프한 JSON으로 받습니다(결과에 짝 없는 대리 문자가 있으면 UTF-8로 받을 수 없음. 견주는 것은 그대로). `test_c62_check_tools.py`의 `test_different_places`는 관찰하는 자리가 다른 두 모형을 다르다고 하던 옛 동작을 지키던 시험이라, 한쪽에 없는 필드를 범위에 적힌 값으로 채워 견주는 새 동작을 보게 했습니다(오류 2).

### 뜻 없이 통과하는 줄과 소유자가 정한 판정과 출력 (C-64)

`cmd`의 주석이 `C-64`로 시작하는 사례 14개입니다. 소유자가 2026-12-26에 정한 것 넷(결정 334의 4, 336~338)을 고정합니다. 고정 자료는 `fixtures/c64/`이고, `lines/`의 진술은 `ride_lines.goethe`에 줄을 더하거나 바꾼 것입니다. `stamp/`, `gate/`와 `kitchen/kitchen_adapter`(바른 구현을 어댑터 프로토콜로 감싼 것. 환경 변수 `C64_BUG`가 결함을 정함)는 단위 시험만 씁니다.

| 사례 | 무엇을 보는가 | 고치기 전 |
| --- | --- | --- |
| `c64-check-lines-right` | 받는 꼴만 적은 진술. 0 | 같은 출력 |
| `c64-check-unread-clauses`, `c64-json-check-unread-clauses` | 결정 336. 그 절에서 읽지 않는 부속 절 여섯(`clause-unread`)과 둘째 `given` 줄(`given-twice`)을 줄마다 알린다. 2 | 통과(0) |
| `c64-check-section-text`, `c64-json-check-section-text` | 결정 336. 절의 머리 줄에서 절 이름 뒤의 글(`section-text`). 2 | 통과(0) |
| `c64-check-observes-line`, `c64-json-check-observes-line` | 결정 336. `observes`의 모르는 줄(`observes-line`). 2 | 통과(0) |
| `c64-check-opaque-broken` | 결정 336. `opaque` 가정의 `if broken`에서 `emit <사건>`으로 읽히지 않는 글(`broken-action`). 2 | 통과(0) |
| `c64-expand-some-zero`, `c64-json-expand-some-zero` | 결정 337. 일부 개체만 범위에 적지 않은 필드는 그 개체를 댄다. 0 | 그 두 줄이 없음(0) |
| `c64-test-handed-alert`, `c64-json-test-handed-alert` | 결정 338. 넘긴 칸에 닿은 두 번째 `Pickup`이 깬 가정의 경보를 빠뜨린 구현. 1 | 통과(0) |
| `c64-check-saturated-invariant`, `c64-json-check-saturated-invariant` | 결정 334의 4. 넷째 `Ride`에서 깨지는 불변식과 그 시나리오를 짚는 주의. 0 | 포화의 일반 주의만(0) |

기대 출력이 바뀐 기존 사례는 51개이고 종료 코드는 모두 그대로입니다. 까닭은 다음과 같습니다.

- 46개는 `audit`와 `expand`가 적지 않아도 정해지는 것 둘을 적습니다(결정 337). `prototype/demo_output.txt`도 같은 두 줄이 늘었습니다. 그 가운데 `c54-switch-audit`와 `c54-switch-json-audit`는 `fixtures/c54/switch/take.goethe`를 새 규칙에 맞춰 진술 해시도 바뀌었습니다.
- 둘(`c63-test-skipped-steps`, `c63-json-test-skipped-steps`)은 넘긴 칸의 경보를 견준 수를 적습니다(결정 338).
- 하나(`c54-count-over-cap-mixed`)는 포화된 횟수를 읽은 불변식 I7의 주의가 더 붙습니다(결정 334의 4).
- 하나(`c03-json-closure`)는 빠진 절의 할 일이 `observes`에는 `state : none`을 권합니다(결정 336).
- 하나(`c18-test-adapter-pass`)는 증거를 묶은 구현의 해시만 다릅니다. 고정 자료 `fixtures/c18/cart_adapter`가 보내는 깊은 JSON을 40만 겹으로 올려서입니다.

`test_c64_silent_lines.py`가 단위 시험입니다. 열 꼴마다의 오류와 그 줄 번호, 그대로 받는 이웃(`SilentLineTest`), 주문 접수의 기능과 어휘와 범위의 줄을 하나씩 지워 어느 명령의 출력도 그대로인 줄이 없는 것(`EraseTest`), 적지 않아도 정해지는 것(`UnwrittenTest`), 넘긴 칸의 경보와 견주지 않는 것(`HandedAlertTest`), 포화된 횟수를 읽은 불변식(`SaturatedInvariantTest`)을 봅니다. `EraseTest`는 해시를 가리고, 어휘와 범위의 줄은 `diff`의 글 견줌을 빼고 봅니다. 그렇게 보면 어휘의 여섯 줄(쓰이지 않는 타입 `Money`와, 효과도 값도 없이 내보내기만 하는 사건의 선언 다섯)이 남습니다. 시험은 그 여섯을 이름으로 적어 두고, 새로 생기면 알립니다(C-66 뒤로는 `Money` 하나. 아래 절).

### 평가 반복 18바퀴와 소유자의 답 (C-66)

`cmd`의 주석이 `C-66`으로 시작하는 사례 24개입니다. 평가 반복 18바퀴의 오류 1~7과 9(출력 쪽), 소유자의 답 18-1, 18-2, 221-3, 221-4(결정 361~363)을 고정합니다. 고정 자료는 `fixtures/c66/`입니다. 고치기 전(`49e3ad76`의 검사기)에는 24개가 모두 실패합니다.

| 사례 | 무엇을 보는가 | 고치기 전 |
| --- | --- | --- |
| `c66-monitor-received-late`, `c66-json-monitor-received-late` | 오류 1. 받은 사건 `Remind`에서 시작하는 기한을 어긴 로그. 1 | "위반 없음"(0) |
| `c66-monitor-received-kept` | 오류 1. 같은 기한을 지킨 로그. 증거를 L1에 적는다. 0 | 시험하는 사건이 없다고 적음(0) |
| `c66-diff-other-subject`, `c66-diff-other-subject-call` | 오류 2. 표의 대상이 `Cup`에서 `Jar`로 바뀐 `diff`(뒤의 것은 행이 함수를 부름). `behaviour-uncompared`. 1 | `KeyError`(1), 함수를 부르면 모든 행이 공허하다는 틀린 글(1) |
| `c66-diff-other-table`, `c66-diff-other-table-call`, `c66-json-diff-other-table` | 오류 2. `reactions Cup`에서 `lifecycle Cup.state`로 바뀐 `diff`. 1 | 있는 행을 `no-row`로 적음(0), 함수를 부르면 이전 범위를 읽지 못함(2) |
| `c66-check-rows-without-next` | 오류 3. 모든 행이 `ignored`로 끝나는 `lifecycle` 표와 어휘의 바른 `effect`. 0 | 효과를 읽지 못함(2) |
| `c66-test-state-moved` | 오류 4. 내보낸 사건도 상태도 다른 구현. "구현이 한 것"에 `Ready → Cancelled`가 있다. 1 | `emits nothing`만 적음(1) |
| `c66-check-instance-field` | 오류 6. 표의 대상이 아닌 인스턴스에 바로 붙인 `s1.limit`. 2 | "알 수 없는 필드"(2) |
| `c66-diff-guard-alert` | 오류 7. 경보만 갈리는 걸음에 경보를 적는다. 1 | 양쪽이 모두 `guard-error []`(1) |
| `c66-questions-value-only` | 오류 9의 출력 쪽. 내보낸 값만 갈리는 질문에 예시로 남길 수 없다고 적는다. 0 | 그 글이 없음(0) |
| `c66-questions-unfinished`, `c66-json-questions-unfinished` | 결정 362. 탐색을 끝내지 못한 변이를 따로 세고 나머지 질문을 낸다. 0 | 상한의 글(2) |
| `c66-check-silent-feature`, `c66-json-check-silent-feature` | 결정 361과 363. 뜻 없이 통과하던 기능의 줄 스물여덟을 줄마다 알린다. 2 | 읽고 탐색함(1) |
| `c66-check-silent-bare`, `c66-json-check-silent-bare` | 결정 361의 4. 머리만 둔 `delegated`와 `outside`. 2 | 통과(0) |
| `c66-check-silent-vocab` | 결정 361의 5~7. 어휘의 첫 줄, `Count` 뒤, `one of`의 빈 항목. 2 | 통과(0) |
| `c66-check-silent-world`, `c66-json-check-silent-world` | 결정 361의 9. `world` 줄이 없는 범위. 2 | 범위의 이름을 `None`으로 적고 탐색함(1) |
| `c66-check-emitted-warnings`, `c66-json-check-emitted-warnings` | 결정 361의 10과 363. 주의만 내는 둘과, `if broken`이 없는 `opaque` 가정. 0 | `opaque` 가정의 `no-if-broken`(1) |

기대 출력이 바뀐 기존 사례는 221개이고 종료 코드는 모두 그대로입니다. 까닭은 다음과 같습니다.

- 191개는 어휘에 없는 `emitted` 사건의 주의(`emitted-undeclared`)와 주의의 수만 늘었습니다(결정 361의 10). `prototype/demo_output.txt`도 같은 줄이 늘었습니다. 주문 접수의 어휘 `commerce.goethe`가 내보내는 사건 넷을 선언하지 않아서입니다. 아래 가운데 일부에도 이 주의가 있습니다.
- 15개는 `test`의 "구현이 한 것"에 구현이 바꾼 상태를 적습니다(오류 4): `c01-demo-4-test-buggy`, `c01-test-mismatch`, `c03-json-demo-4-test-buggy`, `c18-test-adapter-mismatch`, `c20-compare-test-late-loss`, `c20-compare-test-no-drop`, `c20-compare-test-patch`, `c37-test-impl-plain`, `c43-test-impl-list`, `c44-example-basket-impl-buggy`, `c51-test-exhaustive-saturated`, `c56-test-walk-counterexample`과 그 JSON 꼴, `c63-test-alert-count`, `c63-test-broken-impossible`. `prototype/demo_output.txt`와 `README.md` 둘과 언어 안내서 12장의 상자도 같습니다.
- 다섯(`c37-json-unit-mismatch`, `c37-json-zero-divisor`, `c40-json-reading-errors`, `c42-json-value-kind`, `c63-json-check-digits`)은 어휘와 범위에서 난 오류의 할 일이 사람에게 묻는 것으로 바뀌었습니다(오류 5).
- 셋(`c01-demo-5-questions`, `c03-json-demo-5-questions`, `c20-compare-questions-g6`)은 같은 주의에 더해, 비활성인 문장의 변이 수에서 탐색을 일찍 멈춘 변이를 뺍니다. `prototype/demo_output.txt`도 같습니다.
- 둘(`c20-f13-diff-old-fails`와 그 JSON 꼴)은 행이 없는 걸음을 내부의 이름 대신 말로 적습니다(오류 7).
- 셋(`c37-table-json-reactions-missing`, `c40-reading-errors`, `c64-check-opaque-broken`)은 글만 바뀌었습니다. 상태가 없는 표의 빈칸에 상태를 적지 않고(오류 7), `opaque` 가정에서 쓸 수 없는 `drop`을 권하지 않습니다(결정 363).
- `c37-questions-as-table`은 내보낸 값만 갈리는 질문에 그 글이 붙습니다(오류 9).
- `c03-json-closure`는 고정 자료 `fixtures/c03_closure.goethe`에서 `if broken`을 뺀 가정을 `opaque`인 A2에서 A1로 바꿨습니다. `opaque` 가정은 이제 그 줄이 없어도 됩니다(결정 363).

`test_c66_review_loop_18.py`가 단위 시험입니다. 받은 사건에서 시작하는 기한의 경계(1800초와 1801초), `ignored` 행이 받은 걸음, `drop`이 버린 사건(`ReceivedDeadlineTest`), 대상과 표의 종류가 다른 다섯 짝의 `diff`(`OtherTableDiffTest`), 행의 끝이 모두 `ignored`, `handled by`, `impossible`인 표(`RowsWithoutNextTest`), 예시가 있는 두 진술의 `diff`, 구현이 바꾼 상태와 필드, 읽지 못하는 `observe()`(`ImplementationStateTest`), 어휘와 범위에서 난 네 코드의 할 일(`HumanFileGuideTest`), 다른 엔티티의 인스턴스(`OtherInstanceTest`), 사람용 글의 내부 이름(`NoInnerNamesTest`), `pricing`의 질문마다 예시로 남길 수 있는지와 남길 수 있는 더 긴 시나리오(`ValueOnlyQuestionTest`), 끝내지 못한 변이와 비활성의 수(`UnfinishedMutantTest`), 결정 361의 꼴마다의 오류와 그대로 받는 이웃, 함수와 결정표의 두 번 적은 줄(`SilentLineTest`), `opaque`의 `drop`(`OpaqueBrokenTest`), 주의 둘(`WarningTest`), 기록과 치트북의 글(`DocsTest`)을 봅니다.

기존 시험에서 바꾼 것은 새 규칙이 막는 꼴을 쓰거나 새 주의를 세지 않던 곳입니다. `test_c05_constructs.py`는 비활성의 수에서 뺀 변이를 세고, `test_c06_domains.py`, `test_c47_review_fixes.py`는 새 주의를 빼고 보고, `test_c18_adapter.py`, `test_c20_compare.py`는 구현이 바꾼 상태를, `test_diagnostics.py`는 어휘와 범위의 할 일을 봅니다. `test_c31_within.py`, `test_c37_answers3.py`, `test_c37_answers4.py`, `test_c37_log.py`, `test_c54_switch.py`는 자료에서 이제 오류인 줄을 뺐습니다. 이제 오류인 꼴을 예전에는 받는다고 보던 `test_c37_vocab_world.py`(`world` 줄이 없는 범위), `test_c63_review_fixes.py`(읽지 않는 `expect`), `test_c64_silent_lines.py`(두 번 적은 줄, `opaque`의 `drop`)는 새 규칙을 봅니다. `EraseTest`에 남은 어휘의 줄은 여섯에서 하나(쓰이지 않는 타입 `Money`)로 줄었습니다. 나머지 다섯은 지우면 새 주의가 나기 때문입니다.

### 이미 정한 것의 반영과 남은 오류 (C-67)

`cmd`의 주석이 `C-67`로 시작하는 사례 16개입니다. 소유자가 정한 결정 367과 371, 그 세부인 결정 382, 넘긴 칸(`handled by`)의 경보를 견주는 고침을 고정합니다. 고정 자료는 `fixtures/c67/`입니다. 고치기 전(`a5792daf`의 검사기)에는 16개가 모두 실패합니다. 거기서는 모두 종료 코드 0이었습니다.

| 사례 | 무엇을 보는가 | 고치기 전 |
| --- | --- | --- |
| `c67-check-silent-none-beside`, `c67-json-check-silent-none-beside` | 결정 371의 1. 여섯 절에서 문장 곁에 적은 `none`. 2 | 통과(0) |
| `c67-check-silent-two-heads` | 결정 371의 2. 두 번 적은 `feature` 줄, 함께 적은 `approved:`와 `unapproved`. 2 | 뒤의 줄만 남기고 통과(0) |
| `c67-check-silent-no-colon`, `c67-json-check-silent-no-colon`, `c67-check-silent-no-colon-decision` | 결정 371의 3. 콜론을 빠뜨린 `approved human, …`(기능과 결정표). 2 | 승인으로 읽고 통과(0) |
| `c67-check-silent-vocab` | 결정 371의 2와 4. 두 번 적은 `vocabulary` 줄, 쉼표를 빠뜨린 `type`의 `one of`. 2 | 어휘의 이름을 뒤의 것으로 적고 통과(0) |
| `c67-check-silent-head-only` | 결정 371의 5. 머리만 둔 `assumes`, `always`, `within`, `examples`. 2 | 통과(0) |
| `c67-check-silent-clauses`, `c67-json-check-silent-clauses` | 결정 371의 6과 7. `requires`의 빈 항목 셋, 다음 줄로 이어 쓴 `opaque` 가정의 `drop`. 2 | 통과(0) |
| `c67-check-silent-decision` | 결정 382의 3. 결정표의 문장 곁의 `none`과 `requires`의 빈 항목. 2 | 통과(0) |
| `c67-check-unused`, `c67-json-check-unused` | 결정 367. 기능과 범위가 쓰지 않는 어휘의 선언 여섯. 0 | 알리지 않음(0) |
| `c67-diff-handled-alert-other`, `c67-json-diff-handled-alert-other`, `c67-diff-handled-alert-count` | 넘긴 칸의 걸음이 내는 `if broken`의 경보만 다른 두 진술(다른 경보, 같은 경보의 횟수). "동작의 차이"에 `Stop(a)`가 있다. 0 | "동작의 차이: 없음"(0) |

기대 출력이 바뀐 기존 사례는 231개이고 종료 코드는 모두 그대로입니다. 까닭은 둘이고(겹치는 사례가 있습니다), 해시와 주의와 참고의 수 말고 다른 것은 바뀌지 않았습니다.

- 183개에서 주문 접수의 `emitted-undeclared` 주의가 없어졌습니다. 어휘 `commerce.goethe`가 내보내는 사건 넷을 선언합니다(결정 380). 이 주의를 보는 `c66-check-emitted-warnings`와 그 JSON 꼴은 다른 어휘를 쓰므로 그대로입니다.
- 101개의 `check`에 쓰이지 않는 어휘의 참고(`vocabulary-unused`)가 붙습니다(결정 367).

주문 접수의 어휘와 한 군데만 다르게 만든 고정 자료(`fixtures/c20_f13/`의 어휘 다섯, `fixtures/fix_diff/commerce_onhand.goethe`)에도 같은 사건 넷을 더했습니다. 그러지 않으면 보려던 것에 어휘의 차이가 하나 더 섞입니다. 손으로 쓴 장부 다섯의 진술 해시도 맞췄습니다.

`test_c67_decided_lines.py`가 단위 시험입니다. 주문 접수에 결정 371의 꼴을 하나씩 넣어 보고 받는 이웃도 봅니다(`DecidedLineTest`). 쓰이지 않는 선언은 예제와 고정 자료에서 알림이 있는 기능마다 그 선언을 모두 지우고 `check`의 답이 그대로인지 봅니다. 탐색이 계산하는 정의와 `received`에 빠뜨린 사건은 쓰는 것으로 셉니다(`UnusedTest`). 넘긴 칸의 경보는 `HandedAlertTest`입니다.

`test_c67_sweeps.py`는 오류가 잇달아 나온 갈래를 통째로 훑습니다. 프로젝트 세션이 C-67의 지시에서 정했습니다.

- `PairTest`(약 20초)는 진술 스물다섯에서 줄 하나를 지우거나 한 곳을 바꾼 짝을 기계로 만들어 `diff`를 돌립니다. 멈추지 않는지, 동작이나 펼친 꼴이 다른 짝에 "동치"나 "동작의 차이: 없음"으로만 답하지 않는지 봅니다. 고치기 전의 `questions.py`로 돌리면 `fixtures/c67/handled/run.goethe`의 짝 둘에서 실패합니다.
- `BrokenInputTest`(약 12초)는 명령마다 깨진 입력(짝 없는 대리 문자, 깊은 겹침, 아주 긴 수, 없는 경로, 빈 파일, 읽지 못하는 어휘의 선언, 서로 맞지 않는 두 진술)을 넣어 Traceback이 없고 종료 코드가 정해진 값 안인지 봅니다. `test_c21_contract.py`의 `test_bad_inputs_97`과 `test_c63_review_fixes.py`는 정해진 자리를 보고, 이 시험은 명령과 파일의 짝을 모두 봅니다.

기존 시험에서 바꾼 것은 다음과 같습니다. `test_c66_review_loop_18.py`의 `test_what_is_still_silent`는 말없이 넘긴다고 보던 두 꼴이 이제 오류인지 보고 이름도 바꿨습니다. `test_c64_silent_lines.py`의 `EraseTest`에 남은 어휘의 줄 하나(`type Money`)는 이제 `check`가 알려, 지워도 드러나지 않는 줄이 없습니다. `test_c63_review_fixes.py`는 지침이 어겨도 알리지 않는다고 적은 넷 가운데 이제 오류인 `none`을 뺍니다. `test_c54_switch.py`는 콜론이 없던 승인 줄에 콜론을 적습니다. 주문 접수의 어휘가 사건 넷을 선언하지 않는다고 보던 `test_c06_domains.py`, `test_c20_compare.py`, `test_c37_core.py`, `test_c51_review_answers.py`, `test_fix_diff.py`는 새 어휘에 맞춥니다. `test_c49_review_fixes.py`는 새 참고를 빼고 보고, `test_c55_review_fixes.py`는 지침의 늘어난 한 줄을 셉니다.

### PR #232의 남은 질문의 반영 (C-70)

`cmd`의 주석이 `C-70`으로 시작하는 사례 15개입니다. 소유자가 정한 결정 383~387과 그 세부인 결정 389를 고정합니다. 고정 자료는 `fixtures/c70/`입니다. 고치기 전(`78133fd7`의 검사기)에는 15개가 모두 실패합니다.

| 사례 | 무엇을 보는가 | 고치기 전 |
| --- | --- | --- |
| `c70-check-near`, `c70-json-check-near` | 결정 387의 1, 4, 5, 6과 결정 389의 6. 이름이 없는 `requires`, 거듭 적은 `none`, `opaque` 가정에 따로 적은 `drop`과 `emit`, `if broken`의 빈 항목. 2 | 고정된 꼴의 가정의 빈 항목 하나만 알리고 나머지는 말없이 넘김(2) |
| `c70-check-near-decision` | 결정 387의 1과 4. 결정표의 같은 꼴. 2 | 이름이 없는 `requires`는 전부터 결정표의 꼴로 막음. 거듭 적은 `none`은 말없이 넘김(2) |
| `c70-check-no-approval`, `c70-json-check-no-approval` | 결정 385. 승인 줄이 없는 기능. 2 | 통과(0) |
| `c70-check-approved-blank`, `c70-check-unapproved-text` | 결정 387의 2와 3. 글이 없는 `approved:`, `unapproved` 뒤의 글. 2 | 통과(0) |
| `c70-check-deep`, `c70-json-check-deep` | 결정 384. 괄호가 51겹인 불변식. 2 | 통과(0). 200겹쯤에서 멈춤 |
| `c70-check-unused-define`, `c70-json-check-unused-define`, `c70-questions-unused-define` | 결정 386. 쓰이지 않는 정의가 어휘에 없는 필드와 정의를 읽음. 2 | `check`의 참고(0), `questions`는 말없이 넘김(0) |
| `c70-check-define-comma` | 결정 387의 7. 정의의 결과 타입의 `one of Red Blue`. 2 | 값 하나로 읽고 통과(0) |
| `c70-diff-rows-text`, `c70-json-diff-rows-text` | 결정 383. 조건의 글만 바뀌고 범위 안의 동작은 같은 두 진술. 참고 `rules-changed`. 0 | "동작의 차이: 없음" 뿐(0) |

기대 출력이 바뀐 기존 사례는 52개이고 종료 코드는 모두 그대로입니다.

- 21개의 `diff --json`에 열쇠 `rules_only`가 붙습니다(참고가 없으면 `null`). 함수와 결정표의 `diff`에는 전부터 있던 열쇠입니다.
- 하나(`c54-diff-inline-to-function`)에는 그 참고가 붙습니다. 두 표의 조건의 글이 다르고 동작은 같습니다.
- 29개의 `--json`에서 쓰이지 않는 어휘의 수리(`repairs`)의 한 문장이 바뀝니다. 틀린 정의가 이제 오류라 그 말을 뺐습니다.
- `c67-check-unused`와 그 JSON 꼴은 고정 자료의 틀린 정의를 바른 것으로 바꿔, 쓰이지 않는 선언 여섯만 봅니다. 틀린 정의는 `c70-check-unused-define`이 봅니다.

`test_c70_open_questions.py`가 단위 시험입니다. 표의 글을 알리는 것과 알리지 않는 것(`RowTextTest`), 자리마다 깊은 괄호(`DeepExpressionTest`), 승인 줄(`ApprovalLineTest`), 명령마다 쓰이지 않는 틀린 정의(`UnusedDefineTest`), 이웃 꼴과 따로 적은 동작의 네 자리(`NeighbourTest`)를 봅니다. 아직 말없이 넘기는 둘도 고정합니다(치트북 12절).

기존 시험에서 바꾼 것은 다음과 같습니다. `test_c67_sweeps.py`의 `PairTest`는 표의 글만 다른 짝에 기능에서도 참고가 있는지 봅니다. `test_c67_decided_lines.py`는 이제 오류인 꼴을 받는다고 보던 시험 둘을 빼고, 빈 항목과 `drop`을 함께 적은 입력 하나를 뺍니다. `test_c21_contract.py`의 멈춤의 본보기는 괄호 3000겹 대신 더하기 1000번입니다(결정 389의 7).

### 평가 반복 19바퀴의 반영 (C-72)

`cmd`의 주석이 `C-72`로 시작하는 사례 29개입니다. 평가 반복 19바퀴의 오류 1, 2, 3, 5, 6과 소유자가 정한 결정 392, 393, 395~398을 고정합니다. 고정 자료는 `fixtures/c72/`입니다. 고치기 전(`d8b1d1dd`의 검사기)에는 `c72-check-state-more` 말고 28개가 모두 실패합니다.

| 사례 | 지키는 것과 종료 코드 | 고치기 전 |
| --- | --- | --- |
| `c72-check-shared-world` | 오류 2. 주문 접수와 함께 쓰는, 주문의 상태를 적지 않은 범위로 검사한 함수. 0 | 범위를 읽지 못함(2) |
| `c72-check-stated-world` | 오류 2. 상태 필드를 적은 범위로 검사한 함수. 0 | 범위를 읽지 못함(2) |
| `c72-check-argument-since` | 오류 3. 부르는 인자의 식에 바로 적은 `since guard`. 0 | 근거가 없다고 실패(1) |
| `c72-check-argument-since-wrong` | 오류 3. 인자에 바로 적은 틀린 근거. 탐색이 닿은 값에서 깨짐. 1 | 근거가 없다고 실패(1) |
| `c72-check-silent-field`, `c72-json-check-silent-field`, `c72-questions-silent-field` | 결정 392. 탐색이 계산하지 않는 식이 어휘에 없는 필드를 읽음. 2 | 통과(0) |
| `c72-check-silent-define`, `c72-json-check-silent-define` | 결정 392. 같은 자리의 어휘에 없는 정의. 2 | 통과(0) |
| `c72-check-define-blank`, `c72-json-check-define-blank` | 결정 393. 정의의 결과 타입의 `one of Open, , Shut`. 2 | 빈 항목을 버리고 통과(0) |
| `c72-check-empty-gives`, `c72-json-check-empty-gives`, `c72-check-empty-examples` | 오류 6. 머리만 둔 함수의 `gives`와 `examples`. 그 절에 할 일을 말함. 2 | `none`을 적으라고 함(2) |
| `c72-monitor-undecided`, `c72-json-monitor-undecided` | 오류 5. 기점 사건 뒤, 기한이 끝나기 전에 끝난 로그. 증거 없음. 0 | 감시 대상 문장을 시험한 것이 없다고만 함(0) |
| `c72-monitor-done-early`, `c72-json-monitor-done-early` | 오류 5. 조건은 이미 성립했으나 기한 전에 끝난 로그. A1에만 `monitored`. 0 | 가정과 기한이 지켜졌다고 함(0) |
| `c72-check-enum-call` | 결정 395. 거절할 수 있는 함수를 바로 불러 열거 필드를 바꾸고 부름 뒤에 `since guard`를 적음. 0 | 새 값에 `since`를 붙였다고 읽지 못함(2) |
| `c72-check-enum-call-refused` | 결정 395. 같은 갱신이 거절하는 갈래에 닿음. 1 | 같음(2) |
| `c72-check-emit-subject`, `c72-json-check-emit-subject` | 결정 396. `emits`에 행의 대상을 다시 적음. 2 | 통과(0) |
| `c72-check-since-unread`, `c72-json-check-since-unread` | 결정 397. 열거 값, 식의 안쪽, 불변식의 뺄셈에 붙인 `since`. 2 | 통과(0) |
| `c72-check-since-read` | 결정 397. 담는 값, 거절할 수 있는 부름, 인자, 불변식의 나눗셈에 붙인 `since`는 받음. 0 | 인자의 근거를 읽지 않아 실패(1) |
| `c72-check-state-missing`, `c72-json-check-state-missing` | 결정 398. `state` 줄에 `next`, `does`, 내보낸 사건의 효과가 바꾸는 필드가 빠짐. 2 | 통과(0) |
| `c72-check-state-none` | 결정 398. 바꾸는 필드가 있는데 `state : none`. 2 | 통과(0) |
| `c72-check-state-more` | 결정 398. 바꾸지 않는 필드를 더 적은 것은 받음. 0 | 같음(0) |

기대 출력이 바뀐 기존 사례는 261개이고 종료 코드는 모두 그대로입니다.

- 195개는 `--json`의 `repairs`에서 `guide-ai.md`의 절 번호 앞에 문서 이름이 붙은 것뿐입니다(오류 12).
- 29개는 오류의 글의 맨 절 번호가 언어 안내서의 장이나 이름을 붙인 제안 문서로 바뀝니다(오류 12).
- 11개는 기한을 어긴 글이, 2개는 위반이 없는 글이 바뀝니다(오류 5).
- 8개는 어휘에 없는 이름을 탐색에서 알리던 것을 읽을 때 알려, 앞에 찍던 검사의 글이 없습니다(결정 392). `c03-json-unknown-define`은 같은 이름을 읽는 두 행을 모두 알립니다.
- 7개는 `state` 줄의 "읽는 필드"가 "바꾸는 필드"로 바뀝니다(결정 399의 8).
- 5개(`c66-diff-other-*`)는 고정 자료의 `state` 줄을 채워 `diff`에 그 줄의 변경이 한 줄 더 나옵니다(결정 398).
- 2개는 보려던 것을 지키려고 고정 자료를 고쳤습니다. `c52-observes-state-none`의 기능은 이제 정말 아무 필드도 바꾸지 않고, `fix-diff-2-observes`는 `state`에서 필드를 빼는 대신 더합니다(결정 398).
- 2개는 `expand`의 머리에 "읽는 법"이 붙습니다(오류 10).

`test_c72_review_loop_19.py`가 단위 시험입니다. 범위를 읽는 명령 일곱(`SharedWorldTest`), 인자와 나누는 수의 `since`(`ArgumentSinceTest`), 규칙 넷이 받는 꼴과 막는 꼴(`EnumCallTest`, `EmitSubjectTest`, `UnreadSinceTest`, `StateLineTest`), 없는 이름의 자리마다(`NeverComputedTest`), 빈 항목의 자리(`BlankItemTest`), 기한이 끝나는 바로 그 시각과 1초 앞뒤(`MonitorTextTest`), 절의 글(`SectionTextTest`), 등록된 모든 오류의 글에 맨 절 번호가 없는지(`ReferenceTest`), 펼친 꼴을 읽는 법(`ExpandReadingTest`)을 봅니다. `GuideRulesTest`는 한 문서에만 있던 규칙 일곱이 짝이 되는 문서에 모두 있는지 봅니다. 새로 빠진 규칙은 찾지 못합니다.

기존 시험에서 바꾼 것은 다음과 같습니다. `test_c70_open_questions.py`는 그때 말없이 넘기던 둘이 이제 오류인지 보고, 모르는 맨 이름은 아직 넘기는지 봅니다. 그 시험과 `test_c54_function.py`의 없는 정의의 시험, `test_c37_answers5.py`의 어휘에 없는 목록 필드를 도는 모음의 시험은 읽을 때 나는 오류에 맞췄습니다. `test_c49_review_fixes.py`의 평가에서 멈추는 길은 없는 필드 대신 두 단계 건너의 필드로 바꿨습니다(`fixtures/c49/offpath-halt/`). `test_c31_within.py`, `test_c48_review_fixes.py`, `test_c52_review_fixes.py`, `test_c55_review_fixes.py`, `test_c57_review_fixes.py`, `test_c58_review_fixes.py`, `test_c59_review_fixes.py`, `test_c66_review_loop_18.py`, `test_diagnostics.py`는 바뀐 글만 고쳤습니다. `goethe-playground/press/test_press.py`는 연습 9의 글의 수와 정한 글의 해시, 싣는 견본의 수, 안내서의 상자와 칸의 수와 줄 번호를 고쳤습니다.

규칙 넷(결정 395~398)에 걸린 기존 시험은 보려던 것을 지키며 글만 규칙에 맞췄습니다. 고정 자료 18개와 `test_c06_domains.py`, `test_c37_answers.py`, `test_c37_answers2.py`, `test_c37_expr.py`, `test_c37_migrate.py`, `test_c37_switch.py`, `test_c54_expr.py`, `test_c61_review_fixes.py`의 사본에는 빠진 `state` 줄의 필드를 채웠습니다. `test_c63_review_fixes.py`의 `WhenSinceTest`와 `fixtures/c63/charge/`는 `when` 칸의 뺄셈 대신 나눗셈에 근거를 붙입니다. 검사기가 `when`에서 읽는 자리가 나눗셈과 부름뿐이기 때문입니다. `test_c43_review_fixes.py`, `test_c51_review_answers.py`, `test_c37_expr.py`의 셋은 예전에 받던 꼴이 이제 오류인지 봅니다. `test_c63_review_fixes.py`가 보는 "어겨도 알리지 않는 것" 셋의 마지막은 다시 적은 행의 대상에서 통째로 뺀 `state` 줄로 바뀌었습니다. 이전 도구(`tools/migrate_stage1.py`)는 `state` 줄을 채우지 않습니다. 빠진 필드는 옮긴 뒤의 `check`가 알립니다.

### PR #235의 남은 질문 넷의 답 (C-73)

`cmd`의 주석이 `C-73`으로 시작하는 사례 13개입니다. 소유자가 정한 결정 400~403을 고정합니다. 고정 자료는 `fixtures/c73/`입니다. 고치기 전(`edaaac4e`의 검사기)에는 `c73-check-cite-kept` 말고 12개가 모두 실패합니다.

| 사례 | 지키는 것과 종료 코드 | 고치기 전 |
| --- | --- | --- |
| `c73-check-state-line`, `c73-json-check-state-line` | 결정 400. `observes`에 `state` 줄이 없음. 적을 줄을 보임. 2 | 통과(0) |
| `c73-check-state-line-none` | 결정 400. 바꾸는 필드가 없는 기능에는 `state : none`을 보임. 2 | 통과(0) |
| `c73-check-yesno-call`, `c73-expand-yesno-call` | 결정 401. 거절할 수 있는 함수를 바로 불러 예·아니오 필드를 바꾸고 부름 뒤에 `since guard`를 적음. 0 | 새 값에 `since`를 붙였다고 읽지 못함(2) |
| `c73-check-yesno-call-refused` | 결정 401. 같은 갱신이 거절하는 갈래에 닿음. 1 | 같음(2) |
| `c73-check-cite-lost`, `c73-json-check-cite-lost` | 결정 402. `when`과 불변식이 다른 단위에 없는 명제를 인용함. 1 | 통과(0) |
| `c73-check-cite-kept` | 결정 402. 있는 명제를 인용한 것은 받음. 0 | 같음(0) |
| `c73-check-silent-name` | 결정 403. 탐색이 계산하지 않는 식의 열거 값의 오타와 모음의 오타. 2 | 통과(0) |
| `c73-questions-silent-name` | 결정 403. `questions`도 두 이름을 모두 알림. 2 | 변이를 돌리다 하나만 알리고 멈춤(2) |
| `c73-check-silent-path`, `c73-json-check-silent-path` | 결정 403. 같은 자리에서 정의에 넘겨야만 읽는 두 겹의 필드와 다른 인스턴스의 필드. 2 | 통과(0) |

기대 출력이 바뀐 기존 사례는 26개이고 종료 코드는 모두 그대로입니다.

- 15개(`c50-guard-saturated`, `c66-*` 넷, `c67-*` 여섯, `c70-*` 넷)는 고정 자료에 `state` 줄을 더해 뒤의 줄 번호가 하나씩 밀립니다(결정 400). 그 가운데 `c66-check-instance-field`는 오류도 읽을 때 알립니다.
- 6개(`c03-json-unknown-name`, `c20-f13-line-eval`, `c48-collection-name`, `c54-expr-path-deep`, `c54-expr-path-target`, `fix-vocab-x2-prelude-stock`)는 탐색에서 알리던 이름을 읽을 때 알려, 앞에 찍던 검사의 글이 없습니다(결정 403).
- 5개(`c54-count-over-cap-mixed`, `c54-expr-either`, `c54-expr-hold`, `c54-expr-path-expect`, `c59-ref-argument`)는 쓰지 않는 선언의 참고에서 사건 `Tallied`가 빠집니다. 효과의 대상이 두 겹인 그 사건은 이제 어느 기능에서든 읽을 때의 오류라, 그것을 보는 `c54-expr-path-target`만의 어휘(`fixtures/c54/expr/tally/`)로 옮겼습니다.

`test_c73_answers_of_235.py`가 단위 시험입니다. 보인 줄을 그대로 넣으면 그 오류가 없어지는지와 이웃 꼴(`StateLineTest`), 필드에 담기는 값과 `requires`와 결정표와 그대로 막는 꼴(`YesNoCallTest`), 인용하는 자리마다와 어느 파일을 읽는지(`CitedElsewhereTest`), 같은 식을 탐색이 계산하는 자리와 계산하지 않는 자리에 두면 코드와 글이 같은지(`NeverComputedTest`)를 봅니다. PR의 남은 질문에 적은 꼴이 지금 어떻게 읽히는지도 고정합니다.

기존 시험에서 바꾼 것은 다음과 같습니다. `test_c70_open_questions.py`와 `test_c72_review_loop_19.py`는 그때 받던 둘(모르는 맨 이름, 없는 `state` 줄)이 이제 오류인지 봅니다. `test_c72_review_loop_19.py`의 예·아니오 필드에 붙인 `since`는 거절하지 않는 함수로 바꿔 여전히 오류인지 봅니다. `test_c49_review_fixes.py`의 평가에서 멈추는 길은 두 단계 건너의 필드 대신 이미 개체인 변수를 다시 찾는 조회로 바꿨습니다(`fixtures/c49/offpath-halt/`). `test_c63_review_fixes.py`가 보는 "어겨도 알리지 않는 것" 셋의 마지막은 통째로 뺀 `state` 줄에서 다른 기능의 문장을 든 `given`으로 바뀌었습니다. `test_c43_review_fixes.py`, `test_c54_cells.py`, `test_fix_vocab.py`의 사본에는 `state` 줄을 채우거나 없는 모음을 있는 모음으로 바꿨습니다. `test_c54_switch.py`는 견주지 않은 부름을 적은 자료에 `fixtures/c73/`의 둘을 더합니다.

### PR #236의 남은 질문 다섯의 답 (C-74)

`cmd`의 주석이 `C-74`로 시작하는 사례 12개입니다. 소유자가 정한 결정 405~409를 고정합니다. 고정 자료는 `fixtures/c74/`입니다. 고치기 전(`fd155e3a`의 검사기)에는 8개가 실패하고, 지금의 판정을 확인하는 넷(`c74-check-no-observes`, `c74-check-cite-unreached`, `c74-check-cite-own-world`, `c74-check-cite-ghost`)은 그때도 통과합니다.

| 사례 | 지키는 것과 종료 코드 | 고치기 전 |
| --- | --- | --- |
| `c74-check-no-observes` | 결정 405. `observes` 절이 통째로 없음. 1 | 같음(1) |
| `c74-check-yesno-event`, `c74-expand-yesno-event` | 결정 406. 거절할 수 있는 함수를 바로 부른 값을 `since guard`와 함께 사건의 예·아니오 값에 실음. 0 | 종류가 맞지 않는다고 읽지 못함(2) |
| `c74-check-yesno-event-refused` | 결정 406. 같은 값이 거절하는 갈래에 닿음. 1 | 같음(2) |
| `c74-check-cite-false`, `c74-json-check-cite-false` | 결정 407. `when`, 불변식, 기한, 예시가 인용한 명제가 그 값에서 거짓임. 1 | 통과(0) |
| `c74-questions-cite-false` | 결정 407. 원본이 통과하지 못하므로 묻지 않음. 1 | 변이를 물음(0) |
| `c74-check-cite-unreached` | 결정 407. 명제가 거짓인 값에서 그 부름을 계산하지 않으면 받음. 0 | 같음(0) |
| `c74-check-cite-own-world` | 결정 407. 인용된 단위의 `check`는 제 범위가 연 입력만 보아 통과함. 0 | 같음(0) |
| `c74-check-cite-ghost` | 결정 408. 폴더에 없는 이름의 근거는 받음. 0 | 같음(0) |
| `c74-check-silent-entity`, `c74-json-check-silent-entity` | 결정 409. 탐색이 계산하지 않는 식에서 개체 대신 넘긴 이름과, 이미 개체인 변수를 다시 찾는 조회. 2 | 통과(0) |

기대 출력이 바뀐 기존 사례는 없습니다.

`test_c74_answers_of_236.py`가 단위 시험입니다. 사건에 실리는 값이 `yes`와 `no`인지, `requires`와 결정표와 그대로 막는 꼴(`YesNoEventTest`), 인용하는 자리마다와 탐색이 닿지 않은 값과 포화된 횟수와 `questions`와 `diff`(`FalseCitationTest`), 같은 식을 탐색이 계산하는 자리와 계산하지 않는 자리에 두면 코드와 글과 줄이 같은지(`SilentEntityTest`)를 봅니다. PR의 남은 질문에 적은 꼴이 지금 어떻게 읽히는지도 고정합니다.

기존 시험에서 바꾼 것은 다음과 같습니다. `test_c73_answers_of_235.py`가 그대로 막거나 받던 것으로 고정하던 둘(사건의 예·아니오 값, 계산할 때만 나던 두 꼴)은 이 묶음으로 옮기거나 아직 계산할 때만 나는 꼴로 바꿨습니다. `test_c37_expr.py`의 일곱째 검토는 개체 대신 넘긴 인스턴스의 이름(`itemok(item: i1)`)이 이제 읽을 때의 오류인지 봅니다. `test_c49_review_fixes.py`의 평가에서 멈추는 길은 상태의 이름으로 찾는 조회로 바꿨습니다(`fixtures/c49/offpath-halt/`). `test_c54_switch.py`는 견주지 않은 부름을 적은 자료에 `fixtures/c74/`의 둘을 더합니다.

### PR #237의 남은 질문 넷의 답 (C-75)

`cmd`의 주석이 `C-75`로 시작하는 사례 11개입니다. 소유자가 정한 결정 411~414를 고정합니다. 고정 자료는 `fixtures/c75/`입니다. 고치기 전(`3b7d694c`의 검사기)에는 모두 실패합니다.

| 사례 | 지키는 것과 종료 코드 | 고치기 전 |
| --- | --- | --- |
| `c75-check-silent-lookup`, `c75-json-check-silent-lookup` | 결정 411, 412. 탐색이 계산하지 않는 식이 다른 엔티티의 이름, 이미 개체인 것, 이름이 아닌 값으로 찾고, 이름을 내는 정의의 결과를 개체 자리에 넘기고, `.id`를 수와 견줌. 2 | 통과(0) |
| `c75-check-computed-lookup` | 결정 411, 412. 같은 식을 탐색이 계산하는 자리에 두면 같은 코드와 글임. 2 | 첫 식에서 멈춤(2). 글이 고칠 것을 말하지 않음 |
| `c75-check-field-passed` | 결정 412. 정의의 본문이 참조 필드를 다른 정의에 그대로 넘김. 2 | 통과(0) |
| `c75-check-name-event`, `c75-check-name-event-unsent` | 결정 412, 415. 행이 실은 이름으로 효과가 개체를 찾는 맞는 글과, 그 사건을 내보내지 않는 다른 기능. 0 | 읽지 못함(2) |
| `c75-check-cite-uncalled`, `c75-json-check-cite-uncalled` | 결정 413. `when`, 불변식, 기한, 예시가 부르지 않는 함수의 명제를 근거로 듦. 1 | 통과(0) |
| `c75-check-yesno-input`, `c75-expand-yesno-input` | 결정 414. 거절할 수 있는 함수의 답을 `since guard`와 함께 다른 함수의 예·아니오 입력에 줌. 0 | 종류가 맞지 않는다고 읽지 못함(2) |
| `c75-check-yesno-input-refused` | 결정 414. 같은 값이 거절하는 갈래에 닿음. 1 | 같음(2) |

기대 출력이 바뀐 기존 사례는 넷입니다. `c74-check-silent-entity`와 `c74-json-check-silent-entity`는 글이 바뀌었습니다(결정 411). `c06-json-unknown-instance`와 `c06-json-bad-collection`은 같은 오류가 이제 읽을 때 나서 그 뒤의 칸(`feature`, `world`, `closure`)이 없고, 앞의 것은 글도 바뀌었습니다. 종료 코드는 모두 그대로입니다.

`test_c75_answers_of_237.py`가 단위 시험입니다. `EveryPlaceTest`는 꼴의 목록을 적지 않고 규칙을 봅니다. 경로와 조회와 정의의 부름을 비교, 산술, 인자, 모음의 자리에 넣어 만든 식을 탐색이 계산하는 불변식과 계산하지 않는 불변식에 두고 코드와 글을 견주며, 읽을 때의 검사를 끄고 계산하면 멈추는 식과 그 검사가 막는 식이 같은지 봅니다. 그 밖에 글이 적으라는 대로 고치면 읽히는지(`SwappedNameTest`), 인용하는 자리마다 같은 코드와 글인지(`CitedAnywhereTest`), 단위가 받는 값이 `yes`와 `no`인지와 그대로 막는 꼴(`YesNoInputTest`)을 봅니다.

기존 시험에서 바꾼 것은 다음과 같습니다. `test_c73_answers_of_235.py`와 `test_c74_answers_of_236.py`가 그대로 받거나 막던 것으로 고정하던 셋(계산할 때만 나던 조회, 부르지 않는 단위의 명제, 예·아니오 입력)은 새 판정을 보거나 이 묶음으로 옮겼고, 글은 결정 411의 것을 봅니다. `test_c72_review_loop_19.py`의 "불변식의 인용"은 읽지 않는 자리에서 읽는 자리로 옮겼습니다(결정 413). `test_c49_review_fixes.py`의 탐색이 멈추는 길은 0으로 나누는 식으로 바꿨습니다(`fixtures/c49/offpath-halt/`). 계산할 때만 나는 읽기의 오류가 이제 없기 때문입니다. `test_c37_expr.py`의 자료 둘은 읽히는 글로 고쳤습니다: 정의 `b`는 참조 필드의 이름이 아니라 개체를 내고, 조회의 열쇠인 `label`은 범위에 있는 이름입니다. `test_c54_switch.py`는 견주지 않는 부름의 목록에 새 고정 자료 둘을 더했습니다. `guide-ai.md`의 줄 수를 적은 두 시험(`test_c55_review_fixes.py`, playground의 `test_press.py`)은 8절에 행 하나가 늘어 한 줄씩 옮겼습니다.

### 평가 20바퀴의 오류와 `.id` 규칙 (C-76)

`cmd`의 주석이 `C-76`으로 시작하는 사례 12개입니다. 결정 416~418을 고정합니다. 고정 자료는 `fixtures/c76/`입니다(`shelf/`와 `depot/`는 오류 1과 `.id`, `hold/`는 오류 2, `lane/`과 `timer/`는 오류 4). 고치기 전(`be42c1bc`의 검사기)에는 모두 실패합니다.

| 사례 | 지키는 것과 종료 코드 | 고치기 전 |
| --- | --- | --- |
| `c76-check-unused-lookup`, `c76-expand-unused-lookup` | 결정 416의 1. 부르지 않는 정의와 내보내지 않는 사건의 효과가 이 범위에 없는 재고를 찾음. 0 | 그 정의의 줄에서 읽지 못함(2) |
| `c76-check-used-lookup`, `c76-json-check-used-lookup` | 결정 416의 2. 쓰는 조회가 빗나가면 범위의 줄을 가리키고 찾은 식의 줄을 함께 적음. 2 | 같음(2). 어휘의 줄만 가리킴 |
| `c76-monitor-undefined-deadline`, `c76-json-monitor-undefined-deadline` | 결정 418의 3. 기한이 끝나는 때에 조건이 0으로 나눔. 기한의 위반과 까닭. 1 | 멈춤(1, `--json`은 3) |
| `c76-check-undefined-reason`, `c76-json-check-undefined-reason`, `c76-questions-undefined-reason` | 결정 418의 4. 불변식, 기한, 예시가 값이 정해지지 않아 깨진 까닭. 1 | 같음(1). 까닭이 없음 |
| `c76-check-define-calls-since` | 결정 418의 5. 정의의 본문이 인자에 `since`를 붙여 함수를 부름. 2 | 같음(2). `since`를 두고 사실과 다른 말을 함 |
| `c76-check-id-shapes`, `c76-json-check-id-shapes` | 결정 417. 조건과 모음의 자리의 `.id`, `.id`끼리의 크기 비교. 2 | 통과(0) |

기대 출력이 바뀐 기존 사례는 45개이고 종료 코드는 모두 그대로입니다. 스물다섯은 `--json`의 `repairs`에 할 일의 줄만 늘었습니다. 값이 정해지지 않은 까닭이 붙은 것이 다섯입니다(`c01-negative-subtraction`, `c03-json-negative-subtraction`, `c20-f13-diff-world-hide`, `c20-f13-json-diff-world-hide`, `c37-since-explored-fail`). 어휘에서 부른 함수의 글이 다섯입니다(`c54-decision-define-calls`, `c54-define-calls-function`, `c54-define-calls-function-alone`, `c54-effect-calls-function`, `c54-effect-calls-function-alone`). `state` 줄의 글이 넷입니다(`c52-observes-state-blank`, `c72-check-state-missing`, `c72-check-state-none`, `c72-json-check-state-missing`). `since-unread`의 글이 둘입니다(`c72-check-since-unread`, `c72-json-check-since-unread`). `c75-check-computed-lookup`, `c75-check-silent-lookup`, `c75-json-check-silent-lookup`은 범위에 적은 이름이 범위에 없는 조회 하나가 `unknown-instance`에서 범위의 줄을 가리키는 `unknown-stock`으로 바뀌었습니다. `c48-json-saturated-sum`은 `params`의 칸의 차례만 바뀌었습니다.

`test_c76_review_loop_20.py`가 단위 시험입니다. `UnusedDeclarationTest`는 쓰지 않는 정의 하나하나를 재고가 모두 있는 범위, 일부만 있는 범위, 하나도 없는 범위에서 돌려 답이 하나인지 보고, 틀린 정의는 어느 범위에서나 2인지 봅니다. `UndefinedDeadlineTest`는 `monitor`의 기한에서 값이 정해지지 않는 네 까닭을, `UndefinedReasonTest`는 까닭을 적는 세 자리와 타이머 뒤와 그대로인 글을, `SinceTextTest`는 `since`의 다섯째 자리와 세 문서의 차례를 봅니다. `VocabularyCallTest`는 정의와 효과에서 부른 함수와 결정표, `SpelledTest`는 원문을 적는 글, `StateLineTest`는 오류가 적으라는 줄을 붙이면 읽히는지, `IdTest`는 `.id`의 글이 자리마다 이름을 담는 필드의 글과 같은지 봅니다.

기존 시험에서 바꾼 것은 다음과 같습니다. 범위에 적은 이름이 범위에 없는 조회의 코드와 자리(결정 416)를 보는 기대를 `test_c75_answers_of_237.py`, `test_c37_expr.py`, `test_c54_expr.py`에서 옮겼고, `test_c52_review_fixes.py`는 비운 `state` 줄의 새 글을 봅니다. `test_c37_migrate.py`의 "한 범위에서 멈춘 감시"는 기한 검사의 음수 뺄셈으로 멈춤을 만들었는데, 이제 그 기한의 위반이라 두 범위를 모두 견주는 것을 보고, 멈춤은 시험이 만듭니다.

### 소유자가 정한 규칙 다섯 (C-77)

`cmd`의 주석이 `C-77`로 시작하는 사례 19개입니다. 결정 419~423을 고정합니다. 고정 자료는 `fixtures/c77/`입니다(`lane/`은 규칙 1, `depot/`는 2, 3, 5, `idle/`은 4). 고치기 전(`bd9c491c`의 검사기)에는 14개가 실패하고, 나머지 다섯(`c77-check-some-ba`, `c77-check-some-guarded`, `c77-check-word-since-kept`, `c77-check-idle-named`, `c77-check-as-tag`)은 같은 출력을 냅니다. 이 다섯은 바뀌지 않아야 하는 쪽을 짝으로 둔 것입니다.

| 사례 | 지키는 것과 종료 코드 | 고치기 전 |
| --- | --- | --- |
| `c77-check-some-ab`, `c77-check-some-ba`, `c77-json-check-some-ab` | 결정 419. 0으로 나누는 차로가 뒤에 있든 앞에 있든 `for some`은 실패하고 까닭을 말함. 1 | 뒤에 있으면 통과(0) |
| `c77-check-some-guarded` | 결정 419. 원소 하나 안의 `and`는 왼쪽부터 보고 답이 정해지면 멈춤. 0 | 같음(0) |
| `c77-check-word-since`, `c77-expand-word-since` | 결정 420. 열거 필드의 새 값인 부름 뒤의 `since guard`와 `since Grade.I1`. 0 | `row-update`(2) |
| `c77-check-word-since-kept` | 결정 420. 부름이 아닌 새 값에 붙인 `since`. 2 | 같음(2) |
| `c77-check-word-no-basis`, `c77-json-check-word-no-basis` | 결정 420. 근거가 없는 인자의 오류가 적을 두 자리를 말함. 1 | 같음(1). 자리를 말하지 않음 |
| `c77-check-yesno-always`, `c77-expand-yesno-always`, `c77-questions-yesno-always` | 결정 421. 늘 답하는 함수의 예·아니오 답을 필드, 사건의 값, 다른 함수의 입력에 담음. 0 | `expr-kind`(2) |
| `c77-check-yesno-condition` | 결정 421. 비교와 술어와 어휘의 정의의 답은 담지 않음. 2 | 같음(2). 함수의 부름도 담지 못한다고 말함 |
| `c77-check-idle-plain`, `c77-check-idle-named` | 결정 422. 쓰지 않는 정의와 내보내지 않는 사건이 찾는 이름이 없는 범위와 있는 범위. 둘 다 0 | 없는 범위에서는 읽지 못함(2) |
| `c77-check-idle-used` | 결정 422. 같은 정의를 쓰는 기능. 2 | 같음(2). 쓰지 않는 선언의 것도 함께 알림 |
| `c77-check-as-id`, `c77-json-check-as-id`, `c77-check-as-tag` | 결정 423. 같은 글을 `.id`와 이름을 담는 필드로 적으면 코드와 글이 같음. 2 | `.id`는 일부만 오류(2) |

기대 출력이 바뀐 기존 사례는 여섯입니다. `c61-yesno-argument`는 함수의 예·아니오 답을 다른 함수의 입력에 준 글이라 이제 통과합니다(2에서 0. 결정 421). `c54-decision-argument-no-basis`와 `c54-feature-argument-no-basis`는 근거를 적을 자리가 글에 붙었습니다(결정 420). `c75-check-computed-lookup`, `c75-check-silent-lookup`, `c75-json-check-silent-lookup`은 고정 자료에서 `box.id at most 4`를 적은 불변식을 지워 오류가 하나씩 줄었습니다. 그 글은 이제 종류의 오류(결정 423)여서 먼저 멈추고, 이 사례가 보는 조회의 오류를 가립니다. 같은 글은 `test_c77_owner_rules.py`가 봅니다.

`test_c77_owner_rules.py`가 단위 시험입니다(30개). `EveryElementTest`는 범위의 줄을 모든 차례로 섞어 불변식, `when`, 기한, 예시, 정의의 답이 하나인지 봅니다. `WordSinceTest`는 같은 부름을 `does`와 `emits`에 두고 코드를 견주고, 오류가 적으라는 두 자리에 적으면 통과하는지 봅니다. `YesNoAnswerTest`는 담는 자리마다 담긴 값이 `yes`와 `no`인지와 그대로 막는 꼴을 봅니다. `IdleDeclarationTest`는 같은 선언을 이름이 다르게 나뉜 범위마다 돌려 답이 하나인지, 어느 범위에서도 틀린 글은 늘 2인지, 쓰는 식의 판정은 그대로인지 봅니다. `IdAsNameTest`는 자리의 목록 대신 같은 식을 `.id`와 이름을 담는 필드의 두 꼴로 적어 코드와 글을 견줍니다. `test_c65_principles.py`에는 부록 바에 더한 법칙 둘(왼쪽부터 봄, 원소를 모두 계산함)의 시험이 들어갔고, 그 뒤의 법칙은 번호가 둘씩 밀렸습니다.

기존 시험에서 바꾼 것은 다음과 같습니다. `test_c61_review_fixes.py`가 막던 것으로 고정하던 늘 답하는 부름은 담는 것을 보고, `test_c73_answers_of_235.py`, `test_c74_answers_of_236.py`, `test_c75_answers_of_237.py`의 같은 줄은 `test_c77_owner_rules.py`로 옮겼습니다(결정 421). `test_c72_review_loop_19.py`는 부름 뒤의 `since`를 결정 420대로 봅니다. `test_c74_answers_of_236.py`와 `test_c75_answers_of_237.py`는 쓰지 않는 선언의 조회를 받는 쪽으로 옮겼습니다(결정 422). `test_c44_review_fixes.py`와 `test_c73_answers_of_235.py`는 내보내지 않는 사건의 효과에 적은 틀린 글을, 범위와 상관없이 틀린 것으로 골라 적었습니다. `test_c49_review_fixes.py`는 `c1.id`를 이름과 견준 답과, 열거 값과 견준 오류를 봅니다(결정 423). `test_c54_switch.py`는 견주지 않는 부름의 목록에 새 고정 자료 둘을 더했습니다.

### 평가 21바퀴의 반영 (C-78)

`cmd`의 주석이 `C-78`로 시작하는 사례 13개입니다. 평가 21바퀴의 오류 1, 4, 7과 결정 425~427을 고정합니다. 고정 자료는 `fixtures/c78/`입니다(`jar/`는 오류 1, 4, 7, `keep/`은 결정 425, `locker/`는 결정 426과 427, `forms/`는 오류 5). 고치기 전(`1fd42ea6`의 검사기)에는 11개가 실패하고, 나머지 둘(`c78-check-broken-quiet`, `c78-test-unseen-wrong`)은 같은 출력을 냅니다. 이 둘은 바뀌지 않아야 하는 쪽을 짝으로 둔 것입니다.

| 사례 | 지키는 것과 종료 코드 | 고치기 전 |
| --- | --- | --- |
| `c78-check-based-condition` | 오류 1. `when`, `always`, `within`, `expect`에서 `since`로 감싼 예·아니오 단위의 부름을 `equals yes`로 견줌. 0 | `expr-kind`(2) |
| `c78-check-argument-when`, `c78-check-argument-head` | 오류 4. `since`를 적지 못하는 자리에서 넘긴 수가 한계를 넘을 수 있으면 한계를 넘지 않는 식을 보임. 1 | 같음(1). 적지 못하는 `since`를 적으라고 함 |
| `c78-check-aside`, `c78-json-check-aside` | 오류 7. 위임, 관할 밖, 예시의 번호를 근거로 듦. 1 | 오류 1 때문에 읽지 못함(2) |
| `c78-check-define-stored` | 결정 425. 정의의 예·아니오 답을 필드, 사건의 값, 함수의 입력에 담음. 0 | `expr-kind`(2) |
| `c78-check-broken-effect` | 결정 426. 효과가 있는 사건을 `if broken`에 적음. 2 | 통과(0) |
| `c78-check-broken-quiet` | 결정 426. 효과가 없는 사건을 `if broken`에 적음. 0 | 같음(0) |
| `c78-test-unseen`, `c78-json-test-unseen`, `c78-test-adapter-unseen` | 결정 427. `state` 줄에 없는 필드를 돌려주지 않은 클래스와 어댑터. 0이고 견주지 않은 필드를 적음 | 불일치(1) |
| `c78-test-unseen-wrong` | 결정 427. `state` 줄에 없는 필드를 틀리게 돌려줌. 1 | 같음(1) |
| `c78-test-state-missing` | 결정 427. `state` 줄의 필드를 돌려주지 않음. 1 | 같음(1). 견주지 않는 필드도 함께 적음 |

기대 출력이 바뀐 기존 사례는 다섯이고 종료 코드는 모두 그대로입니다. `c72-check-since-unread`, `c72-json-check-since-unread`는 조건의 글에서 조건에 적지 못하는 부름을 뺐고, `c37-table-becomes-errors`와 `c77-check-word-since-kept`는 `word-since`의 까닭이 바뀌었습니다(오류 3). `c77-check-yesno-condition`은 정의의 답을 담은 줄의 오류가 없어지고, 남은 줄의 글이 정의의 답도 담는다고 말합니다(결정 425).

`test_c78_review_loop_21.py`가 단위 시험입니다(28개). `ArgumentPlaceTest`는 오류가 보인 식을 그대로 적으면 통과하는지 봅니다. `AsideTest`는 세 절의 번호를 세 자리에 돌려 넣고, 없는 번호의 글은 그대로인지 봅니다. `BrokenEffectTest`는 가정, `opaque` 가정, 타이머를 모두 봅니다. `UnseenTest`는 같은 구현 다섯을 Python 클래스와 어댑터로 넣고, `state` 줄에 그 필드를 더 적었을 때와 견줍니다. 어댑터 적합성 키트도 봅니다. `WrittenFormsTest`는 부록 가에 없던 꼴을 검사기가 받고 안내서가 적는지 봅니다.

기존 시험에서 바꾼 것은 다음과 같습니다. `test_c37_log.py`는 `if broken`에서 효과가 있는 사건 대신 효과가 없는 새 사건을 냅니다(결정 426). `test_c73_answers_of_235.py`와 `test_c77_owner_rules.py`는 정의의 예·아니오 답을 담는 쪽으로 옮겼습니다(결정 425). `test_c72_review_loop_19.py`와 `test_c77_owner_rules.py`는 `since`의 바뀐 글을 보고, `test_c76_review_loop_20.py`는 조건과 불변식에서도 읽는 자리를 셋으로 셉니다(오류 3). `test_c58_review_fixes.py`는 6장의 바뀐 글을 봅니다(오류 5). `test_c54_switch.py`의 견주지 않은 부름 찾기는 부름 뒤의 `since`를 건너뜁니다(오류 1).

### 평가 22바퀴의 반영 (C-79)

`cmd`의 주석이 `C-79`로 시작하는 사례 10개입니다. 평가 22바퀴의 오류 1, 2, 3, 5, 7과 결정 429, 430을 고정합니다. 고정 자료는 `fixtures/c79/`입니다(`refunds/`와 `packs/`는 오류 1, `lamps/`는 오류 2, `ticks/`는 오류 3, 5, 7, `ledger/`는 결정 430의 증거 장부. 그 진술과 구현은 `fixtures/c78/locker/`). 고치기 전(`ecb6d8f6`의 검사기)에는 8개가 실패하고, 나머지 둘(`c79-test-state-line`, `c79-test-adapter-line`)은 같은 출력을 냅니다. 이 둘은 바른 구현이 그대로 통과하는지를 짝으로 둔 것입니다.

| 사례 | 지키는 것과 종료 코드 | 고치기 전 |
| --- | --- | --- |
| `c79-test-still-field` | 오류 1. `state` 줄에 적었고 `(changes)`가 없는 필드를 구현이 바꿈. 1 | 통과(0) |
| `c79-test-state-line`, `c79-test-adapter-line` | 오류 1. 목록, 다른 엔티티, 수, 예·아니오, 이름의 필드를 범위의 값 그대로 돌려준 클래스와 어댑터. 0 | 같음(0) |
| `c79-check-row-blank`, `c79-json-check-row-blank` | 오류 2. 번호 칸이 빈 행. 2 | `공허함`(1) |
| `c79-audit-timer` | 오류 3. 기대는 것의 가정에 타이머의 번호를 적음. 1 | 같음(1). `가정      없음` |
| `c79-check-no-table` | 오류 5. 표가 없는 기능에 두 표를 보임. 1 | 같음(1). `none`을 적으라고 함 |
| `c79-json-monitor-timer` | 오류 7. 타이머를 깬 사건의 `section`이 `observes`. 1 | 같음(1). `assumes` |
| `c79-audit-unseen`, `c79-json-audit-unseen` | 결정 430. `test`가 견주지 않은 필드를 `audit`에 적음. 1 | 같음(1). 적지 않음 |

기대 출력이 바뀐 기존 사례는 스물넷이고 종료 코드는 모두 그대로입니다. 스물셋은 타이머가 있는 기능(주문 접수, 방 예약, 문서 승인)의 `audit`이고, 가정에 `T1`이 더해진 것만 다릅니다(오류 3). `c03-json-closure`는 `missing-section`의 할 일의 글이 바뀌었습니다(오류 5). `prototype/demo_output.txt`도 가정의 줄에 `T1`이 더해진 것만 다릅니다.

`test_c79_review_loop_22.py`가 단위 시험입니다(19개). `EveryKindTest`는 필드의 갈래마다 바른 값과 틀린 값을 Python 클래스와 어댑터로 넣고, 어댑터 적합성 키트가 목록의 항목의 꼴을 보는지 봅니다. `BlankRowTest`는 두 표의 행마다 번호를 비우고, 번호가 정수가 아니어도 되는 것은 그대로인지 봅니다. `NoTableTest`는 오류가 보인 두 표를 그대로 적으면 그 오류가 없어지는지 봅니다. `AuditUnseenTest`는 그 항목이 없는 옛 장부와 무효인 증거도 봅니다. `GrammarTest`는 부록 가에 더한 두 꼴을 검사기가 받는지 봅니다.

기존 시험에서 바꾼 것은 다음과 같습니다. `test_c78_review_loop_21.py`의 견본을 고쳐 돌리는 틀이 고정 자료의 폴더를 고르게 했습니다(판정은 그대로).

### 소유자가 정한 규칙 셋 (C-80)

`cmd`의 주석이 `C-80`으로 시작하는 사례 8개입니다. 소유자가 2026-12-29에 정한 규칙 셋(결정 432~434)을 고정합니다. 고정 자료는 `fixtures/c80/`이고, 어휘와 범위는 `fixtures/c79/`의 것을 함께 씁니다. 고치기 전(`4ddd76d5`의 검사기)에는 8개가 모두 실패합니다.

| 사례 | 지키는 것과 종료 코드 | 고치기 전 |
| --- | --- | --- |
| `c80-check-row-bars` | 결정 432. 끝 막대가 없는 머리 행, 막대 둘로 연 행과 닫은 행. 2 | 통과(0) |
| `c80-check-row-numbers`, `c80-json-check-row-numbers` | 결정 432. 번호가 `?`, `0`, `1a`, 글인 행. 2 | 통과(0) |
| `c80-diff-state-removed`, `c80-json-diff-state-removed` | 결정 433. `state` 줄에서 필드를 뺌. "약화", 1 | "변경"(0) |
| `c80-diff-state-added`, `c80-json-diff-state-added` | 결정 433. `state` 줄에 필드를 더함. "강화", 0 | 같음(0). "변경" |
| `c80-monitor-timer` | 결정 434. 깨진 타이머를 타이머라고 적음. 1 | 같음(1). "가정 T1" |

기대 출력이 바뀐 기존 사례는 열다섯이고 종료 코드는 모두 그대로입니다. 열셋은 `--json`의 금지된 수리에 `drop-state`가 더해진 것뿐입니다(결정 433). `fix-diff-2-observes`는 필드를 더한 줄이 "변경"에서 "강화"가 되었고, `c79-json-monitor-timer`는 타이머의 글과 그 꼴의 이름(`form`)이 바뀌었습니다(결정 434).

`test_c80_owner_rules.py`가 단위 시험입니다(17개). `RowTest`는 두 표의 머리 행과 행의 꼴마다 막대를 빼고 더하고, 번호를 바꿔 봅니다. 옛 꼴은 그대로인지도 봅니다. `StateFieldTest`는 약화라고 한 필드를 뺀 진술이 정말로 그 필드를 바꾸는 구현을 통과시키는지 함께 봅니다. `TimerWordTest`는 진짜 가정의 글이 그대로인지 봅니다.

기존 시험에서 바꾼 것은 다음과 같습니다. `test_c79_review_loop_22.py`에서 번호가 정수가 아니어도 된다고 한 시험을 지웠습니다(결정 432가 바꿈). `test_c54_format.py`에서 막대 둘로 연 행을 `fmt`가 고쳐 쓴다고 한 시험은 이제 읽을 때의 오류를 기대합니다(결정 432). `test_fix_diff.py`의 `state`의 시험은 "강화"를 기대합니다(결정 433). `test_c55_review_fixes.py`의 안내서의 줄 수는 448입니다.

### 평가 반복 23바퀴의 반영 (C-81)

`cmd`의 주석이 `C-81`로 시작하는 사례 16개입니다. 23바퀴의 오류 1~4, 7, 9와 소유자가 정한 것 하나(결정 436)를 고정합니다. 고정 자료는 `fixtures/c81/`입니다. 고치기 전(`46c8e121`의 검사기)에는 `c81-questions-feature-as`와 `c81-check-world-loose`를 뺀 14개가 실패합니다. 그 둘은 그대로여야 하는 것을 지킵니다.

| 사례 | 지키는 것과 종료 코드 | 고치기 전 |
| --- | --- | --- |
| `c81-check-effect-blank`, `c81-json-check-effect-blank` | 오류 1. `effect:` 뒤가 빔. 2 | 통과(0) |
| `c81-questions-function-as`, `c81-json-questions-function-as` | 오류 2(결정 437). 함수의 `requires`와 `when`의 `as`의 목록과 변이. 0 | 같음(0). 목록과 변이가 없음 |
| `c81-questions-function-answered` | 오류 2. 값, `always`, `expect`의 `as`. 답한 예시와 명제가 거른 변이는 묻지 않음. 0 | 같음(0). 목록이 없음 |
| `c81-questions-decision-as` | 오류 2. 결정표의 머리와 칸의 `as`. 0 | 같음(0). 목록과 머리·칸의 변이가 없음 |
| `c81-questions-feature-as` | 기능의 목록과 변이는 그대로임. 0 | 같음(0) |
| `c81-test-changes-field` | 오류 3. 이 기능이 바꾸지 않는 `(changes)` 필드에도 있어야 할 값을 적음. 1 | 같음(1). `Till.cash`의 값이 없음 |
| `c81-check-no-table` | 오류 4. 표가 없으면 두 표를 보임. 2 | 같음(2). 어휘를 탓함 |
| `c81-check-table-misnamed` | 오류 4. 표의 머리를 잘못 적으면 그 오류 하나. 2 | 같음(2). 어휘를 탓하는 오류가 덧붙음 |
| `c81-check-reactions-subject` | 오류 4. 적힌 표의 이름을 적음. 2 | 같음(2). `lifecycle`이라고 함 |
| `c81-json-check-lifecycle-number` | 오류 4. 있지만 `one of`가 아닌 필드. 2 | 같음(2). 없다고 함 |
| `c81-check-entity-count` | 오류 7. 이름이 `Count`인 엔티티. 0 | 읽지 못함(2) |
| `c81-check-world-loose` | 오류 9. 첫 줄이 아닌 `world` 줄과 들여 쓰지 않은 줄을 받음. 0 | 같음(0) |
| `c81-test-timer-dropped`, `c81-questions-timer-kept` | 결정 436. 걸음의 글이 깨진 타이머를 타이머라고 적음. 1과 0 | 같음. "가정 T1" |

기대 출력이 바뀐 기존 사례는 넷이고 종료 코드는 모두 그대로입니다. `c06-json-no-lifecycle-field`는 표가 없다는 `missing-section`이 되었고, `c06-json-unknown-subject`에는 `params.table`이 더해졌습니다(오류 4). `c63-diff-timer-number`는 타이머의 글이고(결정 436), `c78-test-unseen-wrong`에는 `Desk.alarms`의 있어야 할 값이 더해졌습니다(오류 3).

`test_c81_review_loop_23.py`가 단위 시험입니다(39개). `UnitAsSitesTest`는 목록의 자리마다 변이가 있는지, 변이마다 한 자리만 다른지, 같은 식을 도로 넣으면 원본과 같은지를 봅니다. `StillValueTest`는 이 기능이 바꾸는 필드에는 있어야 할 값을 덧붙이지 않는 것도 봅니다. `GuideTextTest`는 부록 가의 규칙에 따옴표로 적힌 낱말이 모두 부록 나의 표에 있는지 보고, `NamesToAvoidTest`는 부록 나 6절의 표가 막는다고 한 이름을 검사기에 넣어 봅니다.

기존 시험의 기대는 바꾸지 않았습니다. `test_c37_answers.py`의 주석에서 없어진 진단 코드를 고쳤습니다.

### PR #245의 남은 질문의 답 (C-82)

`cmd`의 주석이 `C-82`로 시작하는 사례 7개입니다. 소유자가 카드에서 정한 셋(결정 439~441)을 고정합니다. 고정 자료는 `fixtures/c82/`이고, 어휘와 범위는 `fixtures/c81/`의 것을 씁니다. 고치기 전(`64b008f0`의 검사기)에는 7개 모두 실패합니다.

| 사례 | 지키는 것과 종료 코드 | 고치기 전 |
| --- | --- | --- |
| `c82-observes-received-blank` | 결정 439. 줄째로 빈 `received :`. 오류 하나이고 적을 줄을 보임. 2 | 행마다 모르는 사건이라고 함(1) |
| `c82-observes-emitted-blank` | 결정 439. 줄째로 빈 `emitted :`. 2 | 행의 사건이 `emitted`에 없다고 함(1) |
| `c82-json-observes-emitted-no-events` | 결정 439. 내보내는 사건이 없는 기능의 빈 `emitted :`. 줄을 빼라고 함. 2 | 말없이 통과(0) |
| `c82-test-other-step` | 결정 440. 이 기능이 다른 걸음에서만 바꾸는 필드에도 있어야 할 값을 적음. 1 | 같음(1). 값이 없음 |
| `c82-monitor-timer-alarm` | 결정 441. 타이머의 경보. 1 | 같음(1). "가정의 경보" |
| `c82-monitor-both-alarm`, `c82-json-monitor-both-alarm` | 결정 441. 가정과 타이머를 함께 깬 사건의 경보. 1 | 같음(1). "가정의 경보" |

기대 출력이 바뀐 기존 사례는 29개이고 종료 코드는 모두 그대로입니다. 24개는 `audit`의 가정 줄에서 타이머 앞에 "타이머"가 붙거나(13개) `--json`에 `trust.timers`가 더해진 것(11개)입니다. `c55-timer-form`은 "타이머의 형식을"이 되었고, `c78-test-state-missing`, `c78-test-unseen-wrong`, `c79-test-still-field`, `c81-test-changes-field`는 `test`의 불일치의 글입니다. `prototype/demo_output.txt`에서도 `audit`의 그 줄이 바뀌었습니다.

`test_c82_answers_of_245.py`가 단위 시험입니다(20개). `BlankLineTest`는 글이 보인 줄을 그대로 적으면 줄을 적었을 때와 같은 답이 나오고, 줄을 빼라고 한 곳에서 줄을 빼면 통과하는 것을 봅니다. `StepStillTest`는 이 걸음이 바꾸는 필드에는 덧붙이지 않는 것과, 범위의 값이 아니라 걸음 앞의 값을 적는 것도 봅니다.

기존 시험에서 바꾼 것은 다음과 같습니다. `test_c79_review_loop_22.py`와 `test_c81_review_loop_23.py`는 `test`의 불일치의 새 글을 기대합니다. `test_c81_review_loop_23.py`의 `StillValueTest`에서 이 기능이 바꾸는 필드에는 값을 덧붙이지 않는다고 한 시험은 이제 덧붙이는 것을 봅니다(결정 440이 바꿈). `test_c55_review_fixes.py`는 타이머의 꼴의 새 글을 기대합니다. `test_c78_review_loop_21.py`의 `Sample`에 견본의 자리를 정하는 `source`를 두었습니다.

### 평가 반복 24바퀴의 반영 (C-83)

`cmd`의 주석이 `C-83`으로 시작하는 사례 13개입니다. 고정 자료는 `fixtures/c83/`이고, 일부는 `fixtures/c81/`과 `fixtures/c82/`의 것을 씁니다. 고치기 전(`9c2933a5`의 검사기)에는 `c83-define-bare-name`까지 13개 모두 실패합니다(이 사례는 앞의 정의 `Bright`에서 먼저 막힘).

| 사례 | 지키는 것과 종료 코드 | 고치기 전 |
| --- | --- | --- |
| `c83-define-enum-value` | 오류 1. 정의의 이름과 같은 열거 값을 그 정의의 본문에서 읽음. 0 | 알 수 없는 이름(2) |
| `c83-define-bare-name` | 오류 1. 열거 값이 아닌 정의의 이름은 본문에서 괄호 없이 쓰지 못함(결정 158의 4). 2 | 다른 줄의 `Bright`를 탓함(2) |
| `c83-type-named-count` | 오류 2. 열거로 선언한 `type Count`를 필드와 정의의 결과에 씀. 0 | 선언하지 않은 기본 타입(2) |
| `c83-questions-outside-variant` | 오류 3. 변이가 받지 않는 입력을 묻는 질문의 줄. 0 | 같음(0). 줄이 없음 |
| `c83-received-none` | 오류 5. `received : none`. 2 | 같음(2). `event none`을 선언하라고 함 |
| `c83-function-unknown-call` | 오류 6. 함수가 부른 모르는 이름의 글. 2 | 같음(2). 함수만 말함 |
| `c83-test-nothing-to-send`, `c83-json-test-nothing-to-send` | 결정 444. 받는 사건이 없는 기능의 `test`. 0 | `IndexError`(1. `--json`은 3) |
| `c83-test-other-instance` | 결정 445. 다른 인스턴스의 있어야 할 값. 1 | 같음(1). 값이 없음 |
| `c83-monitor-timer-only`, `c83-json-monitor-timer-only` | 결정 446. 타이머만 시험한 로그. 0 | 같음(0). 시험하는 사건이 하나도 없다고 함 |
| `c83-monitor-timer-kept`, `c83-monitor-timer-unexercised` | 결정 446. 가정과 함께 지킨 타이머, 시험하지 않은 타이머. 0 | 같음(0). 타이머의 말이 없음 |

기대 출력이 바뀐 기존 사례는 15개이고 종료 코드는 모두 그대로입니다. `c01-demo-7-monitor-ok`, `c03-json-demo-7-monitor-ok`, `c03-json-monitor-no-evidence`, `c03-json-monitor-unexercised`, `c06-booking-monitor`, `c50-monitor-deadline-saturated`, `c66-monitor-received-kept`, `c72-monitor-done-early`, `c72-monitor-undecided`, `c72-json-monitor-done-early`, `c72-json-monitor-undecided`는 `monitor`의 타이머의 줄과 `timers`이고, `c81-questions-function-as`, `c81-json-questions-function-as`는 오류 3의 줄, `c54-feature-other-vocabulary`는 오류 6, `c54-expr-yesno-call-errors`는 오류 7의 글입니다. `prototype/demo_output.txt`에도 `monitor`의 타이머의 줄이 하나 더해졌습니다.

`test_c83_review_loop_24.py`가 단위 시험입니다(37개). `EnumNamedDefineTest`는 정의의 본문에 적은 조건의 답이 기능의 `when`에 바로 적은 것과 같은지도 보고, `NamedCountTest`는 `Count`, `integer`, `decimal`의 답이 이름이 `Load`일 때와 같은지 봅니다. `NamesTest`는 부록 나 6절에 더한 이름을, `IndentedHeadTest`는 주문 예제에서 절의 머리를 들여쓰면 `check`가 막는 것을 봅니다.

`test_c54_expr.py`는 오류 7의 새 글을 기대합니다. `test_c55_review_fixes.py`가 세는 `guide-ai.md`의 줄 수는 449입니다(결정 444의 한 줄). 그 줄 때문에 `goethe-playground/press/test_press.py`가 보는 줄 번호 둘도 하나씩 밀렸습니다.

### PR #248의 남은 질문의 답 (C-84)

`cmd`의 주석이 `C-84`로 시작하는 사례 8개입니다. 소유자가 카드에서 정한 것(결정 448)과 그 세부(결정 449)를 고정합니다. 고정 자료는 `fixtures/c84/`입니다. 고치기 전(`b74e7c2d`의 검사기)에는 `c84-test-half`를 뺀 7개가 실패합니다.

| 사례 | 지키는 것과 종료 코드 | 고치기 전 |
| --- | --- | --- |
| `c84-test-handed`, `c84-json-test-handed` | 결정 448. 행이 모두 `handled by`인 `reactions` 표. 증거를 남기지 않음. 0 | 같음(0). `tested 0 cases`를 적고 통과라고 함 |
| `c84-test-handed-life` | 결정 448. 생애 주기 표. 0 | 같음(0). 통과라고 함 |
| `c84-test-handed-adapter` | 결정 448. 어댑터. 0 | 같음(0). 통과라고 함 |
| `c84-test-handed-alert` | 결정 449의 1. 넘긴 칸의 경보만 견줌. 0 | 같음(0). 통과라고 함 |
| `c84-test-no-instance` | 결정 449의 2. 대상의 인스턴스가 없는 범위. 0 | `IndexError`(1) |
| `c84-audit-old-ledger` | 결정 449의 3. 옛 장부의 `tested 0 cases`. 무효이고 미달. 1 | 충족(승인되지 않아 1) |
| `c84-test-half` | 넘기지 않은 행이 하나라도 있으면 전과 같음. 0 | 같음 |

기대 출력이 바뀐 기존 사례는 `c83-json-test-nothing-to-send` 하나입니다. `test-no-evidence`의 까닭이 늘어 고치는 법과 금지되는 수리의 글이 바뀌었고, 종료 코드는 그대로입니다.

`test_c84_zero_cases.py`가 단위 시험입니다(20개). 장부에 `tested`가 적히지 않는 것과, 구현이 넘긴 칸에서 무엇을 하든(만들어지다 멈춰도) 같은 것, 한 건만 견주어도 전처럼 적는 것, 경보를 빠뜨린 구현이 전처럼 실패하는 것을 봅니다. `UnitTest`는 함수에 0건이 없는 까닭(받는 입력이 없으면 `check`가 막음)을 봅니다. 기존 시험은 바꾸지 않았습니다.

### 평가 반복 25바퀴의 반영 (C-85)

`cmd`의 주석이 `C-85`로 시작하는 사례 12개입니다. 오류 넷(결정 451)과, 소유자가 카드에서 정한 것(결정 450. 한 번도 견주지 않은 `always`의 문장에 증거를 주지 않음)을 고정합니다. 고정 자료는 `fixtures/c85/`이고, 그 안의 `old_ledger/`는 고치기 전의 검사기가 적은 장부입니다. 고치기 전(`5d8c86b2`의 검사기)에는 12개 모두 실패합니다.

| 사례 | 지키는 것과 종료 코드 | 고치기 전 |
| --- | --- | --- |
| `c85-glued-one-of` | 결정 451의 1. `type … is one offline, online`. 그 줄을 가리킴. 2 | 같음(2). 표의 `offline`을 탓함 |
| `c85-glued-words` | 결정 451의 1. `requireschecked`(표와 문장), `impossible sinceA1`, `handled byBed`. 2 | 같음(2). 문장의 `requires`만 해석 오류로 알리고 셋은 받음 |
| `c85-types-named-words` | 결정 451의 2. 타입의 이름이 `one`, `yes`, `list`. 0 | 관계없는 필드의 값이 막힘(2) |
| `c85-define-inline-value` | 결정 451의 3. 결과 타입에 바로 적은 값. 2 | 같음(2). 매개변수가 아닌 이름이라고만 함 |
| `c85-enum-named-entity` | 결정 451의 4. 엔티티의 소문자 이름과 같은 열거 값. 2 | 같음(2). `one of red, lamp`의 새 값이 될 수 없다고 함 |
| `c85-check-uncompared`, `c85-json-check-uncompared` | 결정 450. 기능의 불변식. `whenever`의 조건이 거짓인 것과 볼 것이 없는 것. 0 | 같음(0). 알리지 않고 증거를 적음 |
| `c85-check-uncompared-function`, `c85-check-uncompared-decision` | 결정 450. 함수와 결정표. 0 | 같음(0). 증거를 적음 |
| `c85-audit-uncompared`, `c85-audit-uncompared-function`, `c85-json-audit-uncompared` | 결정 450. 옛 장부의 `checked`. 무효이고 미달. 1 | 충족(승인되지 않아 1) |

기대 출력이 바뀐 기존 사례는 26개이고 종료 코드는 모두 그대로입니다. 다섯(`c01-example-conflict`, `c06-json-per-line-list`, `c42-yesno-equals`, `c44-division-rounding`, `c51-json-count-unobserved`)은 결정 450의 알림이 더해졌습니다. 나머지 21개는 `vacuous`와 `unmet` 행의 고치는 법에 줄이 더해진 `--json`의 사례입니다.

`test_c85_review_loop_25.py`가 단위 시험입니다(28개). `GluedWordsTest`는 빈칸이 여럿이거나 탭인 것, `one of` 뒤에 값이 없는 것의 답이 전과 같은지도 봅니다. `NamedLikeWordsTest`는 세 타입의 이름을 무엇으로 바꾸어도 답이 같은지 봅니다. `NeverComparedTest`는 견준 것으로 세는 꼴과 세지 않는 꼴을 하나씩 돌리고, 그 문장을 `since`로 인용하는 자리의 답이 그대로인지 봅니다. `LedgerTest`는 옛 장부를 `audit`이 읽는 것과 `check`가 옛 항목을 지우는 것을 봅니다. 기존 시험에서는 `test_c50_review_fixes.py`가 찾는 `guide-ai.md` 8절의 행의 이름만 바꿨습니다(그 행에 `statement-uncompared`가 더해짐).

### 견주지 않은 문장의 남은 자리와 정의의 결과 타입 (C-86)

`cmd`의 주석이 `C-86`으로 시작하는 사례 17개입니다. 소유자가 카드에서 정한 둘(결정 452, 453)을 고정합니다. 고정 자료는 `fixtures/c86/`입니다. 그 안의 `old_ledger/`는 고치기 전의 검사기가 적은 장부이고, `sizes_wrong/`은 결과 타입에 어긋난 정의가 있는 어휘 셋입니다. 고치기 전(`e207ac05`의 검사기)에는 다음과 같았습니다.

| 사례 | 지키는 것과 종료 코드 | 고치기 전 |
| --- | --- | --- |
| `c86-check-within-uncompared`, `c86-json-check-within-uncompared` | 결정 452의 1. 조건을 견주지 않은 기한. 0 | 같음(0). 알리지 않고 `checked`를 적음 |
| `c86-check-within-no-anchor` | 결정 452의 1. 범위의 끝에서 끊어 기점 사건이 일어나지 않은 기한. 0 | 같음(0). `checked`를 적음 |
| `c86-test-uncompared`, `c86-json-test-uncompared` | 결정 452의 2. 어디에서도 견주지 않은 불변식. 0 | 같음(0). `tested`를 적음 |
| `c86-test-uncompared-walks` | 결정 452의 4. 무작위 실행에서만 견준 불변식. 성립하지 않은 것은 빼고 성립한 것은 남김. 0 | 같음(0). 셋 다 적음 |
| `c86-test-uncompared-function`, `c86-test-uncompared-decision` | 결정 452의 3과 4. 함수와 결정표. 0 | 같음(0). `tested`를 적음 |
| `c86-monitor-uncompared`, `c86-json-monitor-uncompared` | 결정 452의 5. 기한이 되었지만 조건을 견주지 않은 로그. 0 | 같음(0). `monitored`를 적음 |
| `c86-audit-uncompared`, `c86-json-audit-uncompared`, `c86-audit-uncompared-function` | 결정 452의 7. 옛 장부의 세 증거. 무효이고 미달. 1 | 충족(승인되지 않아 1). 함수는 `checked`가 전부터 미달 |
| `c86-define-enum-value`, `c86-define-enum-field`, `c86-json-define-enum-value` | 결정 453의 1과 2. 값 하나, 필드, 다른 정의의 부름. 2 | 정의를 받음. 값 하나인 것은 그 정의를 견주는 행이 공허하다고 하고(1), 나머지는 통과(0) |
| `c86-define-not-enum` | 결정 453의 3. 열거와 개체와 목록의 결과에 `yes`, `no`, 이름. 2 | 정의를 받음. 그 정의를 견주는 행이 공허하다고 함(1) |

기대 출력이 바뀐 기존 사례는 17개이고 모두 `--json`이며 종료 코드는 그대로입니다. 넷(`c06-json-per-line-list`, `c51-json-count-unobserved`, `c85-json-check-uncompared`, `c85-json-audit-uncompared`)은 진단에 `kind`나 `by`가 더해졌습니다. 앞의 셋과 나머지 13개는 `vacuous` 행의 고치는 법에 줄이 하나 더해졌습니다. `test_c85_review_loop_25.py`의 한 줄(결과 타입에 없는 값을 받던 것, 0)은 결정 453대로 2로 고쳤습니다.

`test_c86_uncompared_rest.py`가 단위 시험입니다(25개). `DeadlineTest`는 기한의 조건을 견준 것으로 세는 꼴과 세지 않는 꼴을 하나씩 돌립니다. `FeatureTestTest`와 `UnitTestTest`는 무작위 실행과 예시의 입력에서만 견준 문장도 봅니다. `OldLedgerTest`는 옛 장부의 감사와, 명령마다 제 증거만 지우는지를 봅니다. `DefinitionValueTest`는 결과 타입과 본문의 짝을 하나씩 돌립니다.

### `test`에서 성립하지 않은 문장 (C-87)

`cmd`의 주석이 `C-87`로 시작하는 사례 9개입니다. 소유자가 카드에서 정한 결정 454를 고정합니다. 고정 자료는 `fixtures/c87/`입니다. 그 안의 `old_ledger/`와 `old_ledger_units/`는 고치기 전의 검사기가 적은 장부입니다. 고치기 전(`fa431e03`의 검사기)에는 다음과 같았습니다.

| 사례 | 지키는 것과 종료 코드 | 고치기 전 |
| --- | --- | --- |
| `c87-test-unheld`, `c87-json-test-unheld` | 결정 454의 1과 7. 탐색에서는 성립하고 무작위 실행에서는 성립하지 않는 불변식. 0 | 같음(0). 알리지 않고 `tested`를 적음 |
| `c87-test-unheld-assumption` | 결정 454의 4. 가정을 깬 사건이 있어야만 성립하지 않는 불변식에는 남기고, 그 사건이 없어도 성립하지 않는 것에만 남기지 않음. 0 | 같음(0). 모두 적음 |
| `c87-test-unheld-function` | 결정 454의 2. 예시의 입력에서 성립하지 않는 함수의 명제. 0 | 같음(0). 열거한 입력에서 성립한 I1에는 알리지 않고 `tested`를 적음 |
| `c87-test-unheld-decision`, `c87-json-test-unheld-decision` | 결정 454의 2. 결정표. 모두 성립한 I2에는 남김. 0 | 같음(0). 알리지 않고 둘 다 적음 |
| `c87-audit-unheld`, `c87-json-audit-unheld` | 결정 454의 3과 5. 옛 장부의 `tested`. 무효이고 미달. 1 | I1이 충족(I2, I3의 미달로 1) |
| `c87-audit-unheld-decision` | 결정 454의 5. 결정표의 옛 장부. `checked`만 요구하므로 미달은 아님. 승인되지 않아 1 | 무효로 치지 않음(1) |

기대 출력이 바뀐 기존 사례는 22개이고 종료 코드는 그대로입니다. `c51-test-walk-undefined`는 상한을 넘은 횟수에서 깨지는 I1을 새로 알립니다. C-86의 셋(`c86-test-uncompared-walks`, `c86-test-uncompared-function`, `c86-audit-uncompared-function`)은 성립하지 않는다는 글이 바뀌고 시나리오나 예시의 번호가 더해졌습니다. 나머지 18개는 `--json`이고, `vacuous` 행의 고치는 법에서 새 행 `unheld`로 옮긴 줄 하나가 빠졌습니다.

`test_c87_unheld.py`가 단위 시험입니다(16개). `WalkTest`는 상한을 넘은 횟수에서 깨지는 꼴과 모두 성립하는 꼴을, `AssumptionTest`는 가정을 깬 사건이 섞인 걸음을 사건의 차례를 손으로 적어 돌립니다. `UnitTest`는 함수와 결정표를, `OldLedgerTest`는 옛 장부의 감사와 다시 돌린 `test`를 봅니다. `test_c86_uncompared_rest.py`는 새 코드와 꼴에 맞췄고, `test_c55_review_fixes.py`의 `guide-ai.md` 줄 수는 450으로 고쳤습니다.

### 예시의 입력에서 성립하지 않는 명제 (C-88)

`cmd`의 주석이 `C-88(결정 455`로 시작하는 사례 5개입니다. 소유자가 카드에서 정한 결정 455를 고정합니다. 진술은 `fixtures/c87/units/`의 것과, 성립하는 짝인 `fixtures/c88/half.goethe`입니다. 고치기 전(`b7acc622`의 검사기)에는 다음과 같았습니다.

| 사례 | 지키는 것과 종료 코드 | 고치기 전 |
| --- | --- | --- |
| `c88-check-example-function`, `c88-json-check-example` | 결정 455의 1, 4, 6. 열거한 입력에서 성립한 I1과 견주지 않은 I2가 예시의 입력에서 성립하지 않음. 0 | 같음(0). I1은 말없이 통과하고, I2는 견주지 않았다고만 함 |
| `c88-check-example-decision` | 결정 455의 1과 3. 결정표. 거절하는 예시(E2)는 견주지 않음. 0 | 같음(0). 알리지 않음 |
| `c88-check-example-held` | 예시의 입력에서 성립하는 짝과 거절하는 예시. 알림이 없음. 0 | 같음(0). I2의 글에 "열거한 입력에서"가 없음 |
| `c88-audit-example` | 결정 455의 2와 4. I1은 충족 그대로. 1 | 같음(1). I2와 I3의 까닭의 글에 "열거한 입력에서"가 없음 |

기대 출력이 바뀐 기존 사례는 3개이고 종료 코드는 그대로입니다. `c86-audit-uncompared-function`은 예시의 입력에서만 견준 두 명제의 글에 "열거한 입력에서"가 들어갔고, `c87-json-test-unheld`와 `c87-json-test-unheld-decision`은 고치는 법의 "표"에 "(함수는 갈래)"가 붙었습니다.

`test_c88_example_input.py`가 단위 시험입니다(13개). `NoteTest`는 알리는 꼴과 알리지 않는 꼴을, `AsBeforeTest`는 판정과 장부와 감사가 그대로인 것, 다른 명령이 이 알림을 싣지 않는 것, `check`와 `test`가 같은 명제와 같은 예시를 드는 것을 봅니다.

### 평가 반복 26바퀴의 반영 (C-88)

`cmd`의 주석이 `C-88(결정 456`으로 시작하는 사례 5개입니다. 오류 다섯과 글 하나의 고친 꼴을 고정합니다. 고정 자료는 `fixtures/c88/`의 `logs/`, `boxes/`, `lamps/`, `units/`이고, `ledgers/`는 고친 검사기가 적은 장부입니다. 고치기 전(`b7acc622`의 검사기)에는 다음과 같았습니다.

| 사례 | 지키는 것과 종료 코드 | 고치기 전 |
| --- | --- | --- |
| `c88-audit-violated-log` | 결정 456의 3. 한 로그가 위반을 보고 다른 로그가 견주지 않은 기한. 1 | 같음(1). 위반과 함께 "한 번도 견주지 않습니다"를 적음 |
| `c88-audit-two-reasons` | 결정 456의 4. `check`는 견주지 않고 `test`는 성립하지 않는 것을 본 불변식. 1 | 같음(1). 앞의 까닭만 적음 |
| `c88-test-walk-reason` | 결정 456의 5. 탐색이 견주지 않은 까닭. 0 | 같음(0). 무작위 실행이 막힌 까닭을 적음 |
| `c88-requires-tested-function`, `c88-requires-tested-decision` | 결정 456의 6. 명제에 `tested`를 요구함. 2 | 같음(2). "아직 check 로만 확인합니다"라고 함 |

기대 출력이 바뀐 기존 사례는 `c87-audit-unheld`와 `c87-json-audit-unheld` 2개이고 종료 코드는 그대로입니다. I2의 미달에 `test`가 성립하지 않는 상태에 닿는다는 까닭이 더해졌습니다.

`test_c88_review_loop_26.py`가 단위 시험입니다(18개). `SameNameTest`(오류 1)와 `NothingLeftTest`(오류 2)는 로그를 바꿔 가며 장부에 남는 것을, `ViolatedLogTest`(오류 3)는 어느 로그에서든 견준 문장을, `TwoReasonsTest`와 `TwoGatesTest`(오류 4와 그 형제)는 까닭이 둘인 미달을, `WalkReasonTest`(오류 5)는 `check`와 `test`의 까닭이 같은 것을 봅니다.

### 평가 반복 27바퀴의 반영 (C-89)

새 적합성 사례는 없고 기대 출력도 바뀌지 않습니다. `test_c89_review_loop_27.py`가 단위 시험입니다(3개). 로그가 바뀐 뒤 `monitor`를 다시 돌려도 옛 `monitored`가 장부에 남는 경우(기점 사건이 없음, 기한 전에 로그가 끝남, 가정의 사건이 없음)와, 그때 `audit`이 그 증거를 무효로 치고 미달이라고 하는 것을 봅니다(결정 456의 2). 지우는 쪽은 `test_c88_review_loop_26.py`의 `NothingLeftTest`입니다.

작업실의 약화 목록은 `goethe-playground/press/test_press.py`의 `WorkshopRevisionTest`가 봅니다.

### 평가 반복 28바퀴의 반영 (C-90)

새 적합성 사례는 없고 기대 출력도 바뀌지 않습니다. `test_c90_review_loop_28.py`가 단위 시험입니다(7개). 언어 안내서의 고친 글이 검사기가 하는 것과 맞는지 봅니다. 찾는 품목 가운데 일부만 범위에 없을 때 명령마다의 답(3장 7절, `PartlyMissingItemTest`), 함수와 결정표가 받는 입력이 줄거나 늘 때의 `diff`(13장 4절, `AcceptedInputsTest`), 검사기의 약화와 강화 진단이 13장 8절의 표에 모두 있는지(`TableTest`)입니다. 약화나 강화 진단을 새로 만들면 `TableTest`가 떨어지므로 표와 시험에 함께 적습니다.

새 어휘 틀의 글은 `goethe-playground/press/test_press.py`의 `NewVocabularyFrameTest`가 봅니다.

### 평가 반복 29바퀴의 반영 (C-91)

`cmd`의 주석이 `C-91(결정 457)`로 시작하는 사례 8개입니다. 사건의 이름만 받는 자리를 고정합니다. 고정 자료는 `fixtures/c91/`이고, 바른 기능 `move.goethe`에서 한두 줄만 바꾼 것들입니다. 고치기 전(`9498d15a`의 검사기)에는 다음과 같았습니다.

| 사례 | 지키는 것과 종료 코드 | 고치기 전 |
| --- | --- | --- |
| `c91-check-broken-call`, `c91-json-check-broken-call` | 가정의 `emit Alarm()`. 2 | 0. `Alarm()`이 `emitted`에 없다는 주의 |
| `c91-test-broken-call` | 같은 진술과 `Alarm`을 바르게 내는 구현. 2 | 1. `emits Alarm()(b1)`을 요구함 |
| `c91-monitor-broken-call` | 같은 진술과 바른 로그. 2 | 1. 진술에 없는 출력 `Alarm`과 나오지 않은 `Alarm()`을 적음 |
| `c91-check-broken-places` | 가정의 `emit 123`, `opaque`의 `emit Lit()`(효과가 있는 사건), 타이머의 `emit a-b`. 2 | 0. 주의 둘. `opaque`는 말없이 받음 |
| `c91-check-observes-names` | `received`의 `Out;`, `emitted`의 `Done()`과 `1Go`. 2 | 2. `received`만 알리고, `event Out;(<대상>)`으로 선언하라고 함 |
| `c91-check-event-name` | 어휘의 `event 123(basket)`. 2 | 0 |
| `c91-check-broken-undeclared` | 이름 꼴이지만 선언하지 않은 사건. 0 | 같음(0). 그대로 두기로 한 짝 |

기존 사례의 기대 출력은 바뀌지 않습니다. `test_c91_review_loop_29.py`가 단위 시험입니다(16개). `BrokenEmitTest`는 `if broken`의 세 자리를, `ObservesTest`는 `received`와 `emitted`를, `VocabularyEventTest`는 `event` 줄을, `PlacesTest`는 사건의 이름이 드는 다른 자리가 이름이 아닌 글을 말없이 받지 않는 것을, `DeclaredIdTest`는 안내서의 `id`의 글을 봅니다.

### 평가 반복 30바퀴의 반영 (C-92)

`cmd`의 주석이 `C-92(결정 458)`로 시작하는 사례 8개입니다. 숫자뿐인 이름이 적은 글 그대로인 것을 고정합니다. 고정 자료는 `fixtures/c92/`이고, 기능 둘(`send.goethe`는 다른 엔티티를 가리키는 필드, `same.goethe`는 이름 필드와 목록의 항목)입니다. 고치기 전(`d669ad7b`의 검사기)에는 다음과 같았습니다.

| 사례 | 지키는 것과 종료 코드 | 고치기 전 |
| --- | --- | --- |
| `c92-check-ref` | 선반 `07`과 `7`이 함께 있는 범위. 0 | 1. 두 상자가 모두 선반 7을 가리켜 닿지 않는 행이 생김 |
| `c92-monitor-ref` | 같은 범위와 바른 로그. 0 | 1. 진술에 없는 출력 `Sent`와 나오지 않은 `Empty`를 적음 |
| `c92-test-ref` | 같은 범위와 바른 구현. 0 | 1. 진술이 `check`를 통과하지 못함 |
| `c92-check-ref-only` | 선반 `07`은 있고 `7`은 없는 범위. 0 | 2. 적지 않은 `7`이 범위에 없다고 함 |
| `c92-check-name-same` | 이름 필드의 `07`과 항목의 `07`은 같음. 0 | 1. 다르다고 함 |
| `c92-check-name-apart` | 이름 필드의 `07`과 항목의 `7`은 다름. 1 | 0. 같다며 `checked`를 남김 |
| `c92-check-trace-value` | 예시의 `trace`의 열거 값 `01`. 0 | 2. 그 타입의 값이 아니라고 함 |
| `c92-check-lost` | 범위에 없는 선반 `07`, 어휘에 없는 열거 값 `001`과 `002`. 2 | 1. `7`, `1`, `2`로 읽어 받음 |

기존 사례의 기대 출력은 바뀌지 않습니다. `test_c92_review_loop_30.py`가 단위 시험입니다(14개). `WorldFieldTest`는 범위의 필드를, `PassedOnTest`는 구현과 어댑터에 넘기는 값과 로그의 대조를, `TraceValueTest`는 예시의 값을, `WrittenGrammarTest`는 `examples`의 `none`과 머리 행의 글을 봅니다.

### 평가 반복 31바퀴의 반영 (C-93)

`cmd`의 주석이 `C-93(결정 460)`으로 시작하는 사례 7개입니다. 도구가 읽는 기록에서 같은 이름을 두 번 적으면 읽을 때의 오류인 것을 고정합니다. 고정 자료는 `fixtures/c93/`입니다. 어댑터 `desk_adapter`는 놓인 파일 이름의 `desk_` 뒤로 겹쳐 적을 자리를 고릅니다. 고치기 전(`7c3c60f7`의 검사기)에는 다음과 같았습니다.

| 사례 | 지키는 것과 종료 코드 | 고치기 전 |
| --- | --- | --- |
| `c93-monitor-late` | 기한을 어긴 바른 로그. 1 | 1. 같음(견줄 것) |
| `c93-monitor-twice` | 같은 로그의 늦은 줄에 `t`를 두 번 적음. 2 | 0. 뒤의 값만 읽어 `monitored`를 남김 |
| `c93-monitor-args` | `args` 안에서 하나는 탈출로 적은 같은 이름. 2 | 0. 뒤의 값만 읽음 |
| `c93-test-state` | `observe`의 답의 안쪽 사전에 같은 인스턴스를 두 번. 1 | 0. 앞의 틀린 상태를 모른 채 `tested`를 남김 |
| `c93-test-records` | `handle`의 답의 줄에 `event`를 두 번. 1 | 0. `tested`를 남김 |
| `c93-audit-approval` | 낡은 `hash` 줄 뒤에 맞는 `hash` 줄을 더한 승인 기록. 2 | 0. 감사가 통과함 |
| `c93-check-ledger` | 문장 하나의 증거를 두 번 적은 장부. 2 | 0. 앞의 것을 지우고 다시 씀 |

기존 사례의 기대 출력은 바뀌지 않습니다. `test_c93_review_loop_31.py`가 단위 시험입니다(24개). `OnceTest`는 함께 쓰는 읽기를, `LogTest`, `ReplyTest`, `ApprovalTest`, `LedgerTest`는 자리마다의 답과 전과 같아야 하는 것을, `MigrateTest`는 이전 도구를, `WrittenTest`는 안내서의 글을 봅니다.

### 평가 반복 32바퀴의 반영 (C-94)

`cmd`의 주석이 `C-94(결정 461)`이나 `C-94(결정 462)`로 시작하는 사례 13개입니다. 고정 자료는 `fixtures/c94/`이고, `c94-audit-ground-unit`은 `fixtures/c54/tools/`와 `fixtures/c60/`의 단위도 씁니다. 고치기 전(`724b34f9`의 검사기)에는 13개가 모두 실패합니다.

| 사례 | 지키는 것과 종료 코드 | 고치기 전 |
| --- | --- | --- |
| `c94-monitor-handed-output`, `c94-json-monitor-handed-output` | 넘긴 칸 뒤의 출력은 견주지 않음. 0 | 1. 진술에 없는 출력 |
| `c94-monitor-handed-next` | 그다음의 넘기지 않은 칸의 틀린 출력. 1 | 1. 넘긴 칸 뒤의 출력도 위반 |
| `c94-monitor-handed-alarm` | 경보와 다른 출력이 함께 나온 넘긴 걸음. 1(가정이 깨짐) | 1. 다른 출력도 위반 |
| `c94-monitor-handed-quiet` | 경보가 빠지고 다른 출력만 나온 넘긴 걸음. 1(경보가 없음) | 1. 다른 출력도 위반 |
| `c94-monitor-handed-reactions` | `reactions` 표의 넘긴 행. 0 | 1 |
| `c94-monitor-handed-all` | 걸음이 모두 넘긴 칸에 닿은 로그. 0 | 1 |
| `c94-audit-handed-output` | 감사가 다시 대조한 로그. 1(승인되지 않음) | 1. 그 로그의 위반도 |
| `c94-audit-ground-unreached`, `c94-json-audit-ground-unreached` | 탐색이 닿지 않은 행과 칸의 근거. 1(승인되지 않음) | 1. "탐색으로 확인" |
| `c94-audit-ground-uncomputed` | 빈 목록과, 셈한 적 없는 정의의 근거. 1 | 1. "탐색으로 확인" |
| `c94-audit-ground-computed` | 셈한 근거는 전처럼 확인. 1 | 1. 쓰지 않는 정의도 "탐색으로 확인" |
| `c94-audit-ground-unit` | 부른 함수의 갈래에 맞는 입력이 없음. 1 | 1. "범위가 연 입력에서 본 것에 기댐" |

기존 사례 여섯에 "견주지 않음" 줄이나 `skipped`가 늘었습니다(발견과 종료 코드는 그대로): `c52-json-monitor-handed-count-alert`, `c52-monitor-handed-alert`, `c52-monitor-handed-count`, `c56-monitor-count-handled`, `c57-monitor-handled-alert`, `c57-monitor-handled-only-after`. `test_c94_review_loop_32.py`가 단위 시험입니다(21개). `HandedOutputTest`는 `monitor`를, `HandedAuditTest`는 다시 대조하는 감사를, `GroundTest`는 근거의 글과 `how`를 봅니다. `test_c63_review_fixes.py`의 `test_the_audit_of_such_a_log`는 위반이어야 할 출력이 넘긴 칸 뒤에 있어, 로그에서 그 앞으로 옮겼습니다.

### 평가 반복 33바퀴의 반영 (C-95)

`cmd`의 주석이 `C-95(결정 463)`, `C-95(결정 464)`, `C-95(결정 465)`로 시작하는 사례 14개입니다. 고정 자료는 `fixtures/c95/`이고, 463과 464의 사례는 `fixtures/c94/`, `fixtures/c54/tools/`, `fixtures/c60/`의 파일도 씁니다. 고치기 전(`bb28d11c`의 검사기)에는 14개가 모두 실패합니다.

| 사례 | 지키는 것과 종료 코드 | 고치기 전 |
| --- | --- | --- |
| `c95-monitor-handed-freed` | 넘긴 칸 뒤의 출력이 빈자리를 되돌린 뒤의 옳은 걸음. 0 | 1. 그 걸음이 위반 |
| `c95-monitor-handed-held`, `c95-audit-handed-held` | 넘긴 칸 뒤의 출력이 빈자리를 없앤 뒤의 틀린 걸음. 1 | `monitor`는 0이고 증거를 남김. 감사는 1이지만 위반을 말하지 않음 |
| `c95-monitor-handed-limit`, `c95-json-monitor-handed-limit` | 바뀐 수가 타입의 한계를 벗어나면 그 줄에서 멈춤. 2 | 1. 뒤의 걸음이 위반 |
| `c95-monitor-handed-absent` | 효과의 대상이 범위에 없으면 멈춤. 2 | 0 |
| `c95-monitor-handed-deadline` | 기한의 조건이 바뀐 수를 읽음. 1 | 0 |
| `c95-monitor-handed-bound` | `emitted`에 없는 사건과 값을 싣는 효과, `bound`를 넘은 걸음의 수. 0 | 1. 넘은 걸음을 세지 않음 |
| `c95-monitor-handed-reactions` | `reactions` 표. 1 | 0 |
| `c95-monitor-handed-refund` | `place_order`에서 결제된 주문의 취소가 재고를 푼 뒤의 접수(지어낸 로그). 0 | 1. 발견 6건 |
| `c95-monitor-handed-only-after` | 넘긴 칸 뒤의 출력이 `only after`를 채움. 0 | 1. 가정이 깨짐 |
| `c95-check-unit-unmet`, `c95-json-check-unit-unmet`, `c95-check-decision-unmet` | 값을 낸 입력이 없는 갈래와 행. 1 | 1. "통과 … 입력 0가지" |

기존 사례의 기대 출력은 하나도 바뀌지 않았습니다. `test_c95_review_loop_33.py`가 단위 시험입니다(19개). `OnlyAfterTest`는 결정 463을, `UnmetTest`는 464를, `HandedEffectTest`는 465를 봅니다. `test_c94_review_loop_32.py`의 `test_the_output_is_not_counted_elsewhere`는 `only after`의 답이 바뀌어 기대를 뒤집고 이름을 `test_the_output_is_counted_only_for_only_after`로 고쳤습니다.

### 평가 반복 34바퀴의 반영 (C-96)

`cmd`의 주석이 `C-96(결정 466)`, `C-96(결정 467`, `C-96(오류 3)`으로 시작하는 사례 12개입니다. 고정 자료는 `fixtures/c96/`이고, 467의 뒤 세 사례는 `fixtures/c95/yard/`의 진술과 범위도 씁니다. 고치기 전(`4c5ae1c5`의 검사기)에는 12개가 모두 실패합니다.

| 사례 | 지키는 것과 종료 코드 | 고치기 전 |
| --- | --- | --- |
| `c96-monitor-stopped-seen`, `c96-json-monitor-stopped-seen` | 멈추기 전까지 본 위반을 멈춘 까닭과 함께 냄. 2 | 2. 멈춘 까닭만 |
| `c96-audit-stopped-violated` | 위반이 든 로그가 뒤의 줄에서 멈춤. 위반과 까닭을 적음. 1 | 0. 말없이 건너뜀 |
| `c96-audit-stopped-clean` | 위반 없이 멈춘 로그. 요구한 증거는 다른 로그가 줌. 1 | 0 |
| `c96-json-audit-stopped-evidence` | 증거를 준 로그가 멈춤. `voids`에 까닭이 한 번. 1 | 1. 까닭이 없음 |
| `c96-monitor-unknown-event-time` | `observes`에 없는 사건 하나로 시각이 지나 기한이 판정됨. 0 | 0. "아무 일도 일으키지 않습니다" |
| `c96-monitor-unreceived-lent`, `c96-json-monitor-unreceived-lent` | 받지 않는 사건 뒤의 출력을 견주지 않고 수에 반영한 뒤의 옳은 걸음. 0 | 1. 발견 셋 |
| `c96-monitor-unreceived-none` | 같은 로그의 뒤가 틀린 걸음. 1 | 1. 그 출력만 위반이고 틀린 걸음은 옳다고 함 |
| `c96-monitor-unreceived-limit` | 그 출력이 수를 한계 밖으로 옮긴 줄에서 멈춤. 2 | 1 |
| `c96-monitor-unreceived-late` | 앞의 걸음이 내지 못한 출력이 그 구간에 나오면 전처럼 알림. 1 | 1. 주의의 글만 다름 |
| `c96-audit-unreceived-freed` | 감사가 다시 대조한 로그. 1(승인되지 않음) | 1. 그 로그의 위반도 |

기존 사례 17개의 글이 바뀌었습니다(발견과 종료 코드는 그대로).

- 행이 없는 칸의 주의(`log-no-row`): `c49-json-log-no-row`, `c49-json-log-no-row-lifecycle`, `c49-log-no-row`, `c52-monitor-no-row-alert`, `c55-monitor-reactions-no-row-alert`, `c82-json-monitor-both-alarm`, `c82-monitor-both-alarm`, `c82-monitor-timer-alarm`
- `impossible` 행의 주의(`log-impossible-row`): `c50-json-monitor-impossible`, `c50-monitor-impossible`, `c52-monitor-impossible-alert`, `c55-monitor-alert-one-line`, `c56-monitor-count-impossible`, `c63-monitor-broken-impossible`
- `observes`에 없는 사건의 주의(`log-unknown-event`): `c03-json-monitor-no-evidence`
- 위반의 할 일의 글("위반이나 멈춘 까닭을 …"): `c03-json-demo-9-audit`, `c20-evidence-json-monitor-violated`

`test_c96_review_loop_34.py`가 단위 시험입니다(23개). `StoppedLogTest`는 결정 466을, `PassedOverTest`는 주의의 글을, `CountArgumentTest`는 부록 가의 `count of`를, `UnreceivedTest`는 467을 봅니다. `test_c94_review_loop_32.py`의 받지 않는 사건 뒤의 출력은 기대를 1에서 0으로 뒤집었습니다. 멈춘 로그를 보던 `test_c20_evidence.py`, `test_c90_review_loop_28.py`, `test_c93_review_loop_31.py`, `test_c95_review_loop_33.py`는 새 진단이나 멈추기 전까지의 위반을 보고, 주의의 글을 옮겨 적은 `test_c49_review_fixes.py`, `test_c50_review_fixes.py`, `test_c55_review_fixes.py`, `test_c82_answers_of_245.py`는 글만 고쳤습니다.

### 평가 반복 35바퀴의 반영 (C-97)

`cmd`의 주석이 `C-97(결정 468)`, `C-97(결정 465, 468)`, `C-97(결정 469)`, `C-97(결정 470)`으로 시작하는 사례 11개입니다. 고정 자료는 `fixtures/c97/cafe/`입니다. 고치기 전(`4f00c2a3`의 검사기)에는 `c97-monitor-other-subject-compared`를 뺀 10개가 실패합니다. 그 하나는 바뀌지 않아야 할 것을 지킵니다.

| 사례 | 지키는 것과 종료 코드 | 고치기 전 |
| --- | --- | --- |
| `c97-monitor-shared-pour`, `c97-monitor-shared-lock-up` | 표의 대상이 다른 두 기능이 로그 하나를 함께 씀. 둘 다 0 | 2. 대상이 다른 사건의 줄에서 멈춤 |
| `c97-json-monitor-other-subject` | 넘긴 칸 뒤의 대상이 다른 출력이 바꾼 수로 옳은 걸음. 엔티티 인자가 없는 사건과 둘인 사건도 읽음. 0 | 2 |
| `c97-monitor-other-subject-wrong` | 받지 않는 사건 뒤의 그 출력이 바꾼 수로 틀린 걸음. 1 | 2 |
| `c97-monitor-other-subject-world` | 효과가 읽는 선반이 범위에 없음. 그 출력의 줄에서 멈춤. 2 | 2. 앞의 사건의 줄에서 멈춤 |
| `c97-monitor-other-subject-shape` | 받지 않는 사건의 값의 꼴이 틀림. 2 | 2. 까닭이 `in-params` |
| `c97-monitor-other-subject-compared` | 넘기지 않은 칸 뒤의 대상이 다른 출력. 그때는 전처럼 `out-params`(2)였고, C-99부터 다른 기능의 것으로 셈(0, 결정 473) | 2. 같음 |
| `c97-audit-shared` | 증거를 준 로그에 다른 기능의 두 줄이 쌓임. 0 | 1. 끝까지 대조하지 못했다고 함 |
| `c97-audit-stopped-recorded` | 위반을 보고 멈춘 로그도 장부에 남아 감사가 실패함. 1 | 0 |
| `c97-audit-piped`, `c97-audit-piped-only` | 장부의 로그가 장치임. 다른 로그가 증거를 주면 0, 그것뿐이면 까닭과 함께 1 | 둘 다 1. 끝까지 대조하지 못했다고 함 |

기존 사례의 기대 출력은 하나도 바뀌지 않았습니다. `test_c97_review_loop_35.py`가 단위 시험입니다(16개). `SharedLogTest`는 결정 468을, `LedgerTest`는 469와 470을, `CheatsheetTest`는 치트북 8절의 글을 봅니다. `test_c96_review_loop_34.py`의 `test_monitor_tells_what_it_saw_before_it_stopped`는 위반을 보고 멈춘 실행의 기록이 남는 것으로 기대를 바꿨습니다.

### 평가 반복 36바퀴의 반영 (C-98)

`cmd`의 주석이 `C-98(결정 471)`로 시작하는 사례 다섯입니다. 기능과 범위는 `fixtures/c97/cafe/`의 것이고, 폴더는 `fixtures/c98/folder/note.txt`를 그 안에 놓아 만듭니다. 종료 코드는 모두 2이고, 고치기 전(`5bac22c9`의 검사기)에는 다섯이 모두 실패합니다("찾지 못했습니다"라고 함).

| 사례 | 지키는 것 |
| --- | --- |
| `c98-monitor-log-folder`, `c98-json-monitor-log-folder` | 로그의 자리가 폴더. 코드는 `file-not-found` 그대로이고 `params`의 `form`과 `reason`이 까닭을 말함 |
| `c98-check-feature-folder`, `c98-check-world-folder`, `c98-test-impl-folder` | 기능, 기능 옆의 기본 범위, 구현의 자리가 폴더 |

`cmd`의 주석이 `C-98(결정 472)`로 시작하는 사례 일곱은 견주지 않은 출력의 효과가 바꾼 표의 대상 자신의 수를 `monitor`와 `audit`이 반영하는지 봅니다. 고정 자료는 `fixtures/c98/cab/`입니다. 고치기 전에는 일곱이 모두 실패합니다.

| 사례 | 종료 코드(전) | 지키는 것 |
| --- | --- | --- |
| `c98-monitor-own-paid`, `c98-monitor-own-short` | 0(1), 1(0) | 받지 않는 사건 뒤의 요금 2가 till을 5에서 7로 늘린 뒤의 정산. 7은 옳고 5는 위반 |
| `c98-monitor-own-handed` | 0(1) | 넘긴 칸 뒤의 출력이 그 걸음을 낸 인스턴스의 수를 바꿈. 제 행의 `does`가 바꾼 수에 이어 셈함 |
| `c98-json-monitor-own-limit` | 2(0) | 그 수가 타입의 한계를 벗어나면 그 줄에서 멈춤 |
| `c98-monitor-own-deadline` | 1(0) | 기한의 조건이 반영한 수를 읽음 |
| `c98-audit-own-read`, `c98-audit-own-stale` | 0(1), 1(0) | 감사가 로그를 다시 대조할 때도 같음. 뒤의 것은 전의 검사기가 증거를 남긴 틀린 로그 |

파이프와 장치는 사례의 파일로 둘 수 없어 `test_c98_review_loop_36.py`가 단위 시험으로 봅니다(그 파일은 17개). `NotAFileTest`는 폴더, 이름 있는 파이프, 그것을 가리키는 링크, 장치를 명령 다섯의 자리마다 주고, `StandardInputTest`는 파일을 돌려 넣은 `/dev/stdin`은 읽히고 파이프는 읽히지 않는 것을, `DocsTest`는 안내서와 `count of`의 글을 봅니다. `OwnNumberTest`는 결정 472의 갈래(그 인스턴스와 다른 인스턴스, 모아 셈하기, 제 행의 `does`와 섞임, 기한, `bound`, 멈춤, 상태와 횟수, 감사)를 봅니다.

기대 출력이 바뀐 기존 사례는 둘입니다. `c03-json-file-not-found`와 `c48-json-approval-world-folder`의 `repairs`에 할 일 한 문장(파이프나 장치로 준 것이면 파일로 저장)이 더해졌습니다. 종료 코드, 코드, 메시지는 그대로입니다. 결정 472로는 `test_c95_review_loop_33.py`와 `test_c96_review_loop_34.py`의 기대가 하나씩 0에서 1로 바뀌었습니다(대상 자신의 필드는 그대로라고 못 박던 것).

### 평가 반복 37바퀴의 반영 (C-99)

`cmd`의 주석이 `C-99`로 시작하는 사례 12개입니다. 고정 자료는 `fixtures/c99/`의 `tub`, `tub_up`, `cart`이고, `c99-audit-shared-log`는 `fixtures/c98/cab/`의 기능과 장부를 함께 씁니다. "전"은 `f8c02584`의 검사기입니다.

| 사례 | 종료 코드(전) | 지키는 것 |
| --- | --- | --- |
| `c99-audit-called-approved` | 0(1) | 부르는 함수와 결정표를 승인해도 부르는 쪽의 증거가 그대로임(결정 329의 2) |
| `c99-audit-called-changed` | 1(1) | 부르는 단위의 승인 줄 밖이 바뀌면 전처럼 무효 |
| `c99-audit-impl-folder`, `c99-json-audit-impl-folder` | 1(1) | 구현의 자리가 폴더가 되었을 때의 까닭의 글 |
| `c99-monitor-shared-pay`, `c99-monitor-shared-stamp`, `c99-json-monitor-shared` | 0(1) | 대상이 같은 두 기능이 함께 쓴 로그(결정 473). 어느 기능으로 대조해도 위반이 없음 |
| `c99-monitor-shared-missing`, `c99-monitor-shared-twice` | 1(1) | 제 출력이 빠지거나 한 번 더 나오면 전처럼 위반. 다른 기능의 출력은 더는 위반이 아님 |
| `c99-monitor-shared-first` | 0(1) | 첫 받은 사건 앞의 다른 기능의 출력 |
| `c99-monitor-undeclared-output` | 0(1) | 어휘에도 `emitted`에도 없는 출력은 이름마다 한 번 주의 |
| `c99-audit-shared-log` | 0(1) | 감사가 로그를 다시 대조할 때도 같음. 다른 기능의 효과가 바꾼 수로 정산을 봄 |

`test_c99_review_loop_37.py`가 단위 시험입니다. `CalledApprovalTest`와 `ImplSpotTest`는 오류 1과 2를, `PipeTest`는 이름으로 찾아 여는 자리의 파이프를(자식 프로세스마다 시간과 메모리의 한도를 두고, 장치는 쓰지 않음), `OthersOutputTest`는 결정 473을(앞뒤 비교 표 `ROWS`), `DocsTest`는 안내서의 글을 봅니다.

기대 출력이 바뀐 기존 사례는 39개입니다. 단위를 부르는 진술의 감사 14개는 진술 해시만, `c48-approval-world-folder`와 그 `--json` 판은 폴더의 까닭의 글만, `c94-`~`c98-`의 22개는 "견주지 않음" 줄의 까닭과 수나 멈춘 까닭의 앞말만 바뀌었고, `c97-monitor-other-subject-compared`는 2에서 0이 되었습니다. 단위 시험의 기대가 바뀐 까닭은 `docs/reviews/2026-12-30-review-loop-37.md` 2절에 있습니다.

### 평가 반복 38바퀴의 반영 (C-100)

`cmd`의 주석이 `C-100`으로 시작하는 사례입니다. 고정 자료는 `fixtures/c100/`의 `porch`와 `belfry`입니다. "전"은 `fa5e72fe`의 검사기입니다.

| 사례 | 종료 코드(전) | 지키는 것 |
| --- | --- | --- |
| `c100-check-uncompared-broken`, `c100-json-check-uncompared-broken` | 0(0) | 탐색이 한 번도 견주지 않은 불변식이 실제 횟수로 깨지면 성립했다고 하지 않고 견주지 않았다고 함(38-2). 견준 것은 전처럼 성립했다고 함 |
| `c100-monitor-opaque-late` | 0(1) | `opaque` 가정의 `if broken`의 경보가 받은 사건 뒤에 늦게 나온 로그. 위반이 아니라 견주지 않은 출력으로 세고 그 가정의 번호를 적음(결정 474) |
| `c100-monitor-opaque-missing` | 1(1) | 같은 경보가 있어도 행이 요구한 출력이 빠진 것은 위반임 |
| `c100-json-monitor-opaque-both` | 0(1) | 행이 요구한 경보는 채우고, 더 나온 것과 넘긴 칸 뒤의 것은 `kind`가 `opaque`인 항목 하나에 셈 |
| `c100-audit-opaque-again` | 0(1) | 다시 대조하는 로그에도 같은 규칙임 |
| `c100-test-opaque-alarm` | 1(1) | `test`는 그 경보를 낸 구현을 전처럼 불일치로 봄 |

`test_c100_review_loop_38.py`가 단위 시험입니다. `UncomparedInvariantTest`가 38-2를, `OpaqueAlarmTest`가 결정 474를 봅니다(앞뒤 비교 표는 `ROWS`). 기대가 바뀐 기존 시험은 `test_c87_unheld.py`의 `test_check_is_as_before` 하나입니다. 그 I2는 탐색이 견주지 않은 불변식이라 꼴이 `invariant-uncompared`가 되었습니다.

### 줄인 `test`와 넘긴 칸의 경보, 평가 반복 39바퀴의 반영 (C-101)

`cmd`의 주석이 `C-101`로 시작하는 사례입니다. 고정 자료는 `fixtures/c101/`의 `pail`, `harbor`, `kettle`입니다. "전"은 `0034415f`의 검사기입니다.

| 사례 | 종료 코드(전) | 지키는 것 |
| --- | --- | --- |
| `c101-test-short-walks` | 0(0) | 기본 크기보다 줄인 `test`는 통과하고 기록하지만, 결과 줄이 감사가 치지 않는다고 말함(결정 475) |
| `c101-audit-short-walks` | 1(0) | 기본 크기로 돌린 뒤 `--walks 1 --length 2`로 다시 돌린 기록은 무효임. 전에는 기본 크기에서 깨지던 I1이 충족이었음(26-1) |
| `c101-json-audit-short-length` | 1(0) | `--length`만 줄여도 같음 |
| `c101-monitor-handed-alarm` | 2(1) | 넘긴 칸에서 깬 가정이 요구한 경보가 나왔지만 읽지 못하면 그 줄에서 멈춤(결정 476). 전에는 요구한 출력이 없다고 함 |
| `c101-monitor-handed-alarm-missing` | 1(1) | 그 경보가 정말 빠진 것은 전처럼 위반임 |
| `c101-audit-handed-alarm` | 1(1) | 다시 대조하는 로그에도 같은 규칙임. 깨진 가정과 멈춘 것을 함께 알림 |
| `c101-monitor-opaque-kept` | 0(0) | `opaque` 가정이 있으면 이 로그가 시험한 가정과 기한만 지켜졌다고 함(39-1) |
| `c101-json-monitor-opaque-kept` | 0(0) | 같은 것의 `--json` 판. 그 가정의 번호가 `opaque`에 있음 |
| `c101-check-no-within` | 1(1) | 타이머는 있고 `within` 문장만 없으면 그것만 없다고 함(39-2) |
| `c101-check-no-timer` | 1(1) | `within` 문장은 있고 타이머만 없으면 그것만 없다고 함 |

`test_c101_review_loop_39.py`가 단위 시험입니다. `DefaultSizeTest`가 결정 475를, `HandedAlarmTest`가 결정 476을 봅니다(앞뒤 비교 표는 `ROWS`). `ClosingLineTest`, `ExitTest`, `DecisionLinkTest`가 39바퀴의 39-1, 39-2, 39-3을 봅니다.

기대가 바뀐 기존 사례는 33개이고, 종료 코드와 문장마다의 충족과 미달은 모두 그대로입니다. 앞의 셋(22개)은 결정 475로, 뒤의 둘(11개)은 39바퀴의 글로 바뀌었습니다.

- **결과 줄만 바뀐 것 10개.** `c18-test-adapter-pass`, `c49-walks-zero`, `c51-test-walk-undefined`, `c56-test-walk-none`, `c61-test-impl-gone`, `c63-test-skipped-steps`, `c78-test-adapter-unseen`, `c78-test-unseen`, `c79-test-adapter-line`, `c79-test-state-line`. 줄인 `test`를 돌리는 사례라 감사가 치지 않는다는 말이 붙었습니다.
- **무효의 글만 바뀐 것 2개.** `c20-evidence-tested-no-walks`와 그 `--json` 판. 기본 크기로 다시 돌리라는 말이 붙었습니다.
- **충족을 보려던 감사라 기본 크기로 옮긴 것 10개.** `c20-evidence-`의 일곱(`approved`, `approval-stale`, `monitor-violated`, `requires-empty`와 뒤의 셋의 `--json` 판)은 `setup`의 `--walks 100`을 지웠고, `c79-audit-unseen`, `c79-json-audit-unseen`, `c99-audit-called-approved`는 고정 자료의 장부를 기본 크기로 다시 쌓았습니다. 줄인 채로 두면 보려던 것 대신 크기의 무효만 나옵니다. 견준 수만 바뀌었습니다.
- **`monitor`의 닫는 줄이나 `opaque`의 목록만 바뀐 것 8개.** `c01-demo-7-monitor-ok`, `c06-booking-monitor`는 닫는 줄이, `c03-json-demo-7-monitor-ok`, `c03-json-monitor-no-evidence`, `c03-json-monitor-unexercised`, `c72-json-monitor-done-early`, `c72-json-monitor-undecided`, `c100-json-monitor-opaque-both`는 `--json`의 목록이 바뀌었습니다(39-1).
- **`no-exit`의 글과 `form`만 바뀐 것 3개.** `c01-no-timer`, `c03-json-no-timer`, `c03-json-sub-unknown-basis`는 하나만 없는 진술입니다(39-2).

시험 파일은 일곱을 고쳤습니다. `test_c18_adapter.py`, `test_c20_evidence.py`, `test_c79_review_loop_22.py`, `test_c99_review_loop_37.py`는 충족이나 다른 까닭의 무효를 보려고 쌓던 `test`를 기본 크기로 옮겼고, `test_c49_review_fixes.py`는 0의 결과 줄의 새 글과 기본 크기의 줄을 봅니다. `test_c46_review_fixes.py`는 손으로 쓴 장부의 크기를 기본으로 옮겼습니다. `prototype/test_goethe.py`의 `AuditTest`도 감사 앞의 `test`를 기본 크기로 옮겼습니다. 손으로 돌리는 실험 `c20_compare_experiments.py`의 7-audit도 같습니다.

### 상태마다의 기한, 평가 반복 40바퀴의 반영 (C-102)

`cmd`의 주석이 `C-102`로 시작하는 사례입니다. 고정 자료는 `fixtures/c102/`의 `kiln`, `chime`, `parcel`, `stove`입니다. "전"은 `4421cbbe`의 검사기입니다.

| 사례 | 종료 코드(전) | 지키는 것 |
| --- | --- | --- |
| `c102-check-no-deadline` | 1(0) | 머물 수 없는 상태 둘에 상관없는 기한만 있으면 상태마다 막음(결정 477) |
| `c102-json-check-no-deadline` | 1(0) | 같은 것의 `--json` 판 |
| `c102-check-deadline-counts` | 0(0) | 두 횟수를 견주는 기한을 3에서 멈춘 횟수로 막지 않음(결정 477의 3) |
| `c102-check-never-received` | 0(0) | 서로를 막는 가정 둘 때문에 오지 못한 받는 사건을 주의로 알림(결정 478). 전에는 말이 없었음 |
| `c102-json-check-never-received` | 0(0) | 같은 것의 `--json` 판 |

`test_c102_review_loop_40.py`가 단위 시험입니다. `DeadlinePerStateTest`가 결정 477의 앞뒤 비교 표를, `TimerExitNameTest`가 타이머가 빠진 상태의 오류에 적는 기한을, `NeverReceivedTest`가 결정 478을 봅니다.

기대가 바뀐 기존 사례는 8개이고 종료 코드는 모두 그대로입니다.

- **오류가 하나 는 것 6개.** `c20-within-vacuous`와 그 `--json` 판, `c20-within-unknown-event`, `c20-json-references`는 L1의 기점이 일어나지 않거나 오타라 `AwaitingPayment`에 기다리는 기한이 없습니다. `c20-f13-diff-resting`과 그 `--json` 판은 `resting`에서 뺀 `Paid`에서 L1이 이미 성립했습니다. 앞의 넷은 보려던 오류가 그대로 있고, 뒤의 둘은 타이머가 빠진 상태의 오류의 이름이 `[L1]`에서 `[lifecycle]`로 바뀌었습니다.
- **기각한 문장에서 상관없는 기한이 빠진 것 1개.** `c06-booking-questions`의 변이 둘은 L1이 시작되지 않은 `Held`에 갇힙니다.
- **진술 해시만 바뀐 것 1개.** `c88-audit-violated-log`는 고정 자료의 `resting`에 `Running`을 넣어 해시가 바뀌었습니다(`fixtures/c88/logs/`의 진술 셋과 `ledgers/violated.json`). 넣지 않으면 보려던 로그의 위반 대신 `check`의 실패만 나옵니다.

시험 파일은 하나를 고쳤습니다. `test_c86_uncompared_rest.py`의 `only`는 기한을 하나만 남긴 진술을 만드는데, W1만 남기면 `Running`에 기다리는 기한이 없어 `check`가 증거를 남기지 않습니다. 장부를 보려는 시험이라 `resting`에 `Running`을 넣습니다.

`goethe-playground/press/test_press.py`가 세어 둔 수 여섯도 안내서를 따라 옮겼습니다. `guide-ai.md`의 진단 표에 `never-received`의 행이 하나 늘어 그 뒤의 줄 번호 둘이 하나씩 밀렸고(378, 393), 10절의 `proved`를 다른 항목에 합쳐 굵은 글이 하나 줄었습니다(21). 언어 안내서 8장에 상자 하나와 그 `검사:` 줄 하나가 늘었고(248, 191), 14장의 표에 세 칸짜리 행이 하나 늘었습니다(1281).

### 다시 들어온 상태의 기한, 평가 반복 41바퀴의 반영 (C-103)

`cmd`의 주석이 `C-103`으로 시작하는 사례입니다. 고정 자료는 `fixtures/c103/`의 `fitting`과 `task`입니다. "전"은 `cd04ceba`의 검사기입니다.

| 사례 | 종료 코드(전) | 지키는 것 |
| --- | --- | --- |
| `c103-check-ignored-timer` | 0(1) | `ignored` 행이 처리한 타이머의 사건도 그 횟수를 기다리는 기한을 채움(41-1) |
| `c103-check-first-state` | 1(1) | 처음 상태에 기다리는 기한이 없으면 `resting`에 넣는 길만 말함. 전에는 할 수 없는 일을 함께 권했음 |
| `c103-check-reentered` | 1(0) | 채워진 기한만 있는 상태에 다시 들어오면 막고, 들어온 사건의 이름과 할 일을 적음(결정 479) |
| `c103-json-check-reentered` | 1(0) | 같은 것의 `--json` 판 |
| `c103-check-reentered-covered` | 0(0) | 다시 들어오는 사건에서 시작하는 기한이 있으면 통과함 |

`test_c103_review_loop_41.py`가 단위 시험입니다. `IgnoredTimerTest`가 41-1을, `ReenteredStateTest`가 결정 479의 앞뒤 비교 표를, `CutWalkTest`가 따로 걷는 것이 상한에 걸린 때를, `ReadmeModulesTest`가 언어 README의 모듈 표와 실제 `import`를 봅니다.

기대가 바뀐 기존 사례는 없습니다. 통과하던 사례가 새로 걸리지도 않았습니다.

`goethe-playground/press/test_press.py`가 세어 둔 수는 하나를 옮겼습니다. 언어 안내서 부록 라의 표에 세 칸짜리 행이 넷 늘어 표의 칸이 1281에서 1293이 되었습니다.

### 내보낸 사건의 기한, 평가 반복 42, 43바퀴의 반영 (C-104)

`cmd`의 주석이 `C-104`로 시작하는 사례입니다. 고정 자료는 `fixtures/c104/petition`입니다. "전"은 `aaccaa00`의 검사기입니다.

| 사례 | 종료 코드(전) | 지키는 것 |
| --- | --- | --- |
| `c104-monitor-output-time-kept` | 0(1) | 출력이 2초에 나가면 기한을 2초부터 잼(결정 480). 받은 0초부터 재면 지킨 로그가 위반으로 나옴 |
| `c104-monitor-output-time-broken` | 1(0) | 기한이 끝나는 12초에 다시 열려 있는 로그는 어긴 것임. 전에는 통과하고 증거를 남겼음 |
| `c104-json-monitor-output-time-broken` | 1(0) | 같은 것의 `--json` 판 |
| `c104-monitor-output-missing` | 1(1) | 빠진 출력에서는 기한이 시작하지 않음. 전에는 기한 위반 한 줄이 더 나왔음 |
| `c104-audit-output-time` | 1(0) | 전의 `monitor`가 어긴 로그로 남긴 증거를 감사가 무효로 함 |

`test_c104_review_loops_42_43.py`가 단위 시험입니다. `OutputTimeTest`가 결정 480의 앞뒤 비교 표를, `GuideTest`가 `half up`의 글(43-2)과 부록 마의 7-1의 답(42-1)이 도구와 같은지를 봅니다.

기대가 바뀐 기존 사례는 3개이고 종료 코드는 모두 1 그대로입니다. `c95-monitor-handed-deadline`과 `c98-monitor-own-deadline`은 출력이 받은 사건보다 1초 늦은 로그라 기한이 시작하고 끝나는 시각이 1초씩 늦어졌습니다. `c96-monitor-unreceived-late`는 빠진 출력에서 시작하던 기한이 없어져 "판정하지 못한 기한"이 2건에서 1건이 되었습니다.

### 기한의 조건이 세는 출력, 평가 반복 44~49바퀴의 반영 (C-105)

`cmd`의 주석이 `C-105`로 시작하는 사례입니다. 고정 자료는 `fixtures/c105/lamp`, `fixtures/c105/alarm`, `fixtures/c105/ring`이고, `fixtures/c105/ring-big`은 `ring`의 어휘에서 선언만 바꾼 것, `fixtures/c105/ring-turned`와 `fixtures/c105/place-turned`는 `ring`과 언어 안내서 15장의 결정표에서 인자나 입력의 차례와 한 행을 바꾼 것입니다. `fixtures/c105/car`(기능이 부르는 함수)와 `fixtures/c105/pick`(함수)은 예시가 있는 진술이고, `car-turned`, `car-renamed`, `pick-turned`, `pick-callee`는 거기서 함수의 입력의 차례나 이름, 셈을 바꾼 것입니다. `fixtures/c105/ring-each`는 `ring`의 행이 다른 등을 적게 한 것입니다. "전"은 `d6bd05ef`의 검사기이고, 이름이 `late-alarm`으로 끝나거나 그것이 든 셋에서는 44-1만 고친 `fbe1c91e`의, `c105-test-`로 시작하는 둘에서는 `e36236e0`의, `vocabulary-only`로 끝나는 둘에서는 `235a5f35`의, `argument-order`나 `input-order`로 끝나는 셋에서는 `96fd7a6d`의, 이름에 `example`이 든 다섯과 `c105-check-named-instance`에서는 `fd4a4975`의 검사기입니다.

| 사례 | 종료 코드(전) | 지키는 것 |
| --- | --- | --- |
| `c105-monitor-answer-at-the-deadline` | 0(0) | 기한과 같은 시각에 나온 응답까지 셈 |
| `c105-monitor-late-answer` | 1(0) | 기한 뒤에 나온 응답은 세지 않음(결정 481). 전에는 통과하고 증거를 남겼음 |
| `c105-json-monitor-late-answer` | 1(0) | 같은 것의 `--json` 판. 나오지 않은 출력이 `unsent`에 있음 |
| `c105-monitor-missing-answer` | 1(1) | 끝내 빠진 응답도 세지 않아 기한의 위반을 함께 말함. 전에는 빠졌다고만 했음 |
| `c105-audit-late-answer` | 1(0) | 전의 `monitor`가 늦은 응답의 로그로 남긴 증거를 감사가 무효로 함 |
| `c105-monitor-late-alarm` | 1(1) | 값을 싣는 경보가 빠졌다고 알린 뒤에 나오면 그 줄부터 셈. 전에는 지킨 L1을 어겼다 하고 어긴 L2를 말하지 않았음 |
| `c105-monitor-late-alarm-unreceived` | 1(1) | 그 경보가 받지 않는 사건 뒤에 나와도 진술에 없는 출력임(결정 467의 5). 전에는 견주지 않은 출력으로 셌음 |
| `c105-audit-late-alarm` | 1(1) | 지킨 로그의 증거가 있어도 어긴 L2가 미달임. 전에는 L2가 충족, L1이 미달이었음 |
| `c105-test-subject-second` | 0(1) | 대상이 선언의 첫 인자가 아닌 사건도 안내서대로 대상을 한 번만 돌려주는 구현을 받음(결정 482) |
| `c105-test-subject-twice` | 1(0) | 대상을 두 번 돌려주는 구현은 불일치임. 전에는 이것만 받았음 |
| `c105-diff-vocabulary-only` | 0(0) | 기능 파일은 그대로이고 어휘에서 사건의 값의 타입과 대상의 자리만 바뀌면 표의 글이 달라졌다고 하지 않음(결정 389의 1). 전에는 행 #1의 글이 달라졌다고 했음 |
| `c105-json-diff-vocabulary-only` | 0(0) | 같은 것의 `--json` 판. `rules_only`가 `null`임 |
| `c105-diff-argument-order` | 0(0) | 내보내는 사건의 엔티티 인자의 차례는 참고 한 줄이고, 함께 고친 2행의 차이가 드러남(결정 483). 전에는 1행이 다르다고만 했음 |
| `c105-json-diff-argument-order` | 0(0) | 같은 것의 `--json` 판. `sent-order-changed` 진단이 있음 |
| `c105-diff-input-order` | 0(0) | 결정표의 입력의 차례를 바꿔도 결과를 견주어 3행의 차이가 드러남(결정 483). 전에는 입력이 달라 견주지 못했다고 했음 |
| `c105-diff-example-call` | 1(0) | 부르는 함수의 입력의 차례와 셈을 함께 바꿔도 이전 예시의 충돌이 나옴(결정 484). 전에는 인자를 자리로 넘겨 충돌이 없다고 했음 |
| `c105-diff-example-renamed` | 1(0) | 입력의 이름을 바꿔 이전 예시의 부름을 옮기지 못하면 까닭과 함께 충돌로 적음. 전에는 자리로 짐작했음 |
| `c105-json-diff-example-renamed` | 1(0) | 같은 것의 `--json` 판. 까닭이 `conflicts`의 `params.detail`에 있음 |
| `c105-diff-example-unreceived` | 1(0) | 이전 예시의 사건열에 새 진술이 받지 않는 사건이 있으면 까닭과 함께 충돌로 적음(결정 484의 2). 전에는 그 걸음을 지나치고 충돌이 없다고 했음 |
| `c105-json-diff-example-unreceived` | 1(0) | 같은 것의 `--json` 판. `params.form`이 `unconfirmed`임 |
| `c105-diff-example-ignored` | 0(0) | 같은 사건을 `ignored`로 바꾸면 받는 사건이므로 다시 돌리고, 답이 같아 충돌이 없음. 전과 같음 |
| `c105-diff-example-lost` | 1(0) | 없앤 열거 값, 맞는 행이 없는 걸음, 어휘에서 없앤 사건의 횟수가 저마다의 까닭으로 충돌이고, 다시 돌려 성립하는 E4는 나오지 않음. 전에는 충돌이 없다고 했음 |
| `c105-diff-unit-example-order` | 0(0) | 함수의 입력의 차례만 바꾸면 그대로인 예시를 바뀌었다고 하지 않음. 전에는 E1과 E2의 문장이 바뀌었다고 했음 |
| `c105-diff-unit-example-callee` | 1(0) | 예시가 부르는 함수의 셈이 바뀌어 새 `check`에서 어긋난 예시가 자체 검사에 나옴. 전에는 어디에도 없었음 |
| `c105-check-named-instance` | 1(1) | 대상이 둘째 인자여도 행이 적은 등의 사건임(결정 485). 가장 짧은 시나리오가 `Go(a) → Go(b)`임. 전에는 `Go(a)`였음 |

`test_c105_review_loop_44.py`가 단위 시험입니다. `SentTest`가 결정 481의 앞뒤 비교 표와, 표와 가정이 읽는 횟수는 그대로인 것을, `ValuedAlarmTest`가 값이나 다른 엔티티를 싣는 경보가 뒤늦게 나온 로그를, `SubjectPlaceTest`가 대상이 첫 인자가 아닌 사건의 글과 판정이 첫 인자일 때와 같은지를, `RowWordsTest`가 어휘나 부른 함수의 선언만 바꿨을 때의 `diff`를, `ArgumentOrderTest`가 인자, 입력, 행, 열의 차례만 바꿨을 때와 진짜 차이를 함께 바꿨을 때의 `diff`를, `OldExampleTest`가 이전 예시의 부름을 새 진술에 이름으로 넘기는지와 옮기지 못하는 예시를, `LostExampleTest`가 새 진술이 이전 예시를 다시 돌리지 못하는 까닭의 갈래마다 충돌과 종료 코드를, `NamedInstanceTest`가 행이 다른 인스턴스를 적은 사건의 답이 대상의 자리 셋에서 같은지를, `GuideTest`가 안내서의 글이 있는지, 선반을 이름으로 찾는지, 결정표의 머리마다 칸에 적을 수 있는 예·아니오의 꼴을 봅니다. 경보가 싣는 값을 견주지 않는 것과 그 예외는 `test_c65_principles.py`의 `LawTest.test_19`가 `test`(Python 클래스와 어댑터)와 `monitor`로 돌려 봅니다.

기대가 바뀐 기존 사례는 여섯이고(`c03-json-demo-2-check-missing-row`, `c03-json-demo-6-diff`, `c20-f13-json-diff-both-fail`, `c20-f13-json-diff-old-fails`, `c56-json-reactions-impossible-reached`, `c76-json-check-undefined-reason`), `--json`의 `충돌`에 붙는 안내 문구 한 줄만 바뀌었습니다. 종료 코드는 그대로입니다.

### 진술이 답하지 않는 걸음이 있는 예시 (C-106)

`cmd`의 주석이 `C-106`으로 시작하는 사례입니다. 고정 자료는 `fixtures/c106/dial`이고, 등의 눈금이 0~9인데 범위는 0, 3, 9만 열고 예시는 7(`route`는 3과 7)을 넣습니다. `fixtures/c106/refuse`에는 구현과, 예시가 거짓이거나(`wrong`, 결정표 `fee`) 거짓인 명제를 인용하는(`cite_one`) 진술이 있습니다. `fixtures/c106/pour`와 `fixtures/c106/refill`은 `questions`의 변이만 답하지 못하는 걸음이 든 예시의 자료이고, `fixtures/c106/early`는 가정을 깬 걸음에 지금 진술의 답이 없는 자료입니다. `fixtures/c106/roles`에는 목록의 항목이면서 이름 있는 인스턴스이기도 한 엔티티가, `fixtures/c106/counted`에는 받기도 내보내기도 하는 사건에 `at most`를 건 진술이 있습니다. `fixtures/c106/share`에는 로그 하나를 함께 쓰는 두 기능이, `fixtures/c106/alarm`에는 항목과 값을 싣는 경보가 있습니다. `fixtures/c106/closed`에는 필드가 열거와 예·아니오인 항목이 있습니다. `fixtures/c106/tallied`에는 `count of`를 적을 수 있는 자리마다 하나씩 적은 진술(`tally`)과, 목록의 항목을 세는 진술(`items`)과, 그 항목이 있는 범위와 없는 범위가 있습니다. `dial/ledger.json`은 전의 `check`가 `gap.goethe`에 남긴 장부입니다. "전"은 `e086ce96`의 검사기입니다.

| 사례 | 종료 코드(전) | 지키는 것 |
| --- | --- | --- |
| `c106-check-no-row` | 1(0) | 예시의 걸음에 맞는 행이 없으면 까닭과 함께 충돌임(결정 486). 전에는 통과하고 증거를 남겼음 |
| `c106-json-check-no-row` | 1(0) | 같은 것의 `--json` 판. `params.form`이 `unanswered`이고 까닭이 `params.detail`에 있음 |
| `c106-check-two-rows` | 1(0) | 맞는 행이 둘이면 그 행들의 번호를 적은 충돌임 |
| `c106-check-impossible` | 1(0) | 표가 일어나지 않는다고 한 걸음이면 충돌임 |
| `c106-check-broken-no-row` | 1(0) | `drop` 없는 가정을 깬 사건을 표대로 처리하는데 맞는 행이 없으면 충돌임 |
| `c106-check-one-row` | 0(0) | 맞는 행이 하나이면 범위의 `values`에 없는 값도 그대로 돌림 |
| `c106-check-broken-impossible` | 0(0) | 깨진 가정이 `impossible since A1`에 닿아 경보만 내는 것은 진술이 정한 답임 |
| `c106-questions-no-row` | 1(0) | 그런 예시가 있는 진술에서는 변이를 만들지 않음 |
| `c106-questions-mutant-no-row` | 0(0) | 변이에서만 답이 없는 걸음으로는 질문을 거두지 않음 |
| `c106-questions-mutant-undefined` | 0(0) | 그 걸음을 지나간 뒤의 `expect`가 거짓이어도 같음(평가 반복 50바퀴의 50-1). 답한 변이 1개, 질문 4개. `51a0896c`에서는 2개와 3개였음 |
| `c106-questions-asked-scenario` | 0(0) | 변이의 답이 없는 걸음이 그대로 질문의 시나리오이면 그 시나리오를 적은 예시가 답임. 세지 않으면 답해도 질문이 없어지지 않음 |
| `c106-questions-function`, `c106-questions-decision` | 0(0) | 함수와 결정표에서도 변이의 값이 정해지지 않는 입력의 예시로 질문을 거두지 않음. `51a0896c`보다 질문이 하나씩 많음 |
| `c106-questions-unkept` | 0(0) | 지금 진술이 답하지 않는 걸음을 묻는 질문 둘은 진술을 고친 뒤에 답을 남길 수 있다고 적음. 나머지 하나는 답을 남길 수 있는 더 긴 시나리오로 물음 |
| `c106-diff-both-no-row` | 1(0) | 두 진술이 모두 답하지 않으면 자체 검사가 저마다 적음. 전에는 동치라고 했음 |
| `c106-audit-no-row` | 1(0) | 전의 `check`가 남긴 증거를 감사가 무효로 함 |
| `c106-check-undefined` | 1(0) | 9번째 걸음에서 값이 한계를 넘으면 충돌임(C-50의 자료 `counter/`). 전에는 통과하고 주의 `example-step-skipped`를 붙였음 |
| `c106-json-check-undefined` | 1(0) | 값이 정해지지 않는 걸음의 `--json` 판. 어느 식이 왜 정해지지 않는지가 `params.detail`에 있음 |
| `c106-questions-undefined` | 1(0) | `questions`도 그런 예시가 있으면 변이를 만들지 않음 |
| `c106-test-no-row`, `c106-json-test-no-row` | 1(0) | 예시의 걸음에 맞는 행이 없는 진술로는 구현을 돌리지 않고 그 충돌을 적음(결정 487). 전에는 통과하고 `tested` 증거를 남겼음 |
| `c106-test-false-expect` | 1(0) | `expect`가 거짓인 예시도 같음 |
| `c106-test-cited-false` | 1(0) | 예시가 거짓인 명제를 인용해 `check`가 실패하는 것도 같음 |
| `c106-test-function`, `c106-test-decision` | 1(1) | 함수와 결정표는 전부터 돌리지 않았고, 이제 어긋난 예시를 기능처럼 적음 |
| `c106-audit-tested` | 1(0) | 전의 `check`와 `test`가 남긴 증거를 감사가 무효로 함. 구현이 틀렸다고 하지 않음 |
| `c106-monitor-subject-name` | 0(2) | 목록의 항목이기도 한 엔티티가 표의 대상일 때, 내보낸 줄의 인스턴스를 이름으로 읽음(결정 488, 평가 반복 51바퀴의 51-1) |
| `c106-monitor-subject-dict` | 2(1) | 그 대상을 사전으로 적은 줄은 꼴이 틀림. 전에는 Traceback으로 죽었음 |
| `c106-monitor-other-name` | 0(2) | 대상이 아닌 인자를 진술대로 이름으로 적은 로그. 상관없는 사건에 그 인스턴스가 있어도 읽음 |
| `c106-monitor-other-item` | 1(1) | 그 인자를 사전으로 적으면 이름 없는 항목이라 진술과 다름 |
| `c106-monitor-shared-item` | 0(2) | 그 엔티티가 대상인 기능이, 항목을 사전으로 내보내는 다른 기능과 로그를 함께 씀(결정 490, 평가 반복 52바퀴의 52-1) |
| `c106-monitor-alarm-item` | 2(1) | `if broken`의 경보에 실은 항목의 필드가 타입 밖이면 그 줄에서 멈춤(결정 491, 52-2). 전에는 경보로 맞다고 보았음 |
| `c106-test-alarm-item` | 1(0) | 그런 경보를 내는 구현은 불일치임. 전에는 `tested`를 남겼음 |
| `c106-check-received-only` | 1(0) | 스스로 내보낸 `Cancel`은 `at most 1 in total`에 들지 않아, 받은 첫 `Cancel`이 `impossible`인 칸에 닿음(결정 489, 51-2) |
| `c106-check-received-row` | 0(1) | 그 칸이 `ignored`이면 통과함. 전에는 공허하다고 했음 |
| `c106-monitor-received-only`, `c106-monitor-received-timer` | 0(1) | 받은 `Cancel`이 하나인 로그는 가정도 타이머도 깨지 않음 |
| `c106-check-same-line` | 2(2) | 가정의 `if broken`을 같은 줄에 적으면 다음 줄에 적으라고 함 |
| `c106-check-item-subject` | 2(0) | 행이 표의 대상을 적을 자리에 목록의 항목을 적음(결정 492). 전에는 통과했음 |
| `c106-check-item-named` | 0(0) | 그 자리에 적은 범위의 개체와 참조, 항목의 값을 싣는 것은 전처럼 받음 |
| `c106-check-opaque-same-line`, `c106-json-check-opaque-same-line` | 2(0) | `opaque` 가정의 글에 이어 적은 `if broken:`(결정 493). 전에는 동작이 말없이 사라지고 통과했음 |
| `c106-check-opaque-words` | 0(0) | 콜론 없이 `if broken`이라고만 쓴 설명과 다음 줄의 `if broken`은 전처럼 받음 |
| `c106-check-item-word`, `c106-json-check-item-yesno` | 2(0) | 범위의 `<이름> x <수>`에 적은 이름이 열거나 예·아니오 타입의 값이 아님(결정 494, 평가 반복 53바퀴의 53-2). 전에는 통과했음 |
| `c106-check-item-right` | 0(0) | 바르게 적은 항목은 전처럼 읽음 |
| `c106-monitor-alarm-word` | 2(1) | 경보에 실은 항목의 열거 필드가 타입 밖이면 그 줄에서 멈춤(결정 494, 53-1). 전에는 경보로 맞다고 보았음 |
| `c106-monitor-other-word`, `c106-json-monitor-other-yesno` | 2(0) | 받지 않는 수신 사건에 실은 항목도 같음 |
| `c106-test-alarm-word` | 1(0) | 그런 경보를 내는 구현은 불일치임. 전에는 `tested`를 남겼음 |
| `c106-check-count-item` | 2(2) | `count of`로 목록의 항목의 사건을 셈(결정 495). 전에는 횟수를 추적하지 않는 사건이라는 틀린 까닭으로 멈췄음 |
| `c106-json-check-count-item-bare` | 2(0) | 범위에 그 항목이 없어도 같은 오류임. 전에는 통과했음 |
| `c106-check-count-right` | 0(0) | 대상과 범위의 이름을 세는 글은 자리마다 전처럼 받음 |

`test_c106_example_steps.py`가 단위 시험입니다. `StepTest`가 `check`의 충돌과 답인 걸음의 갈래를, `OtherCommandTest`가 `questions`, `diff`, `audit`, `monitor`가 같은 진술에 무엇이라고 하는지를, `RefusedTest`가 `test`가 구현을 돌리지 않는 것과 그 글과 전에 남긴 증거를 봅니다. `MutantTest`와 `UnitMutantTest`는 변이만 답하지 못하는 예시로 질문을 거두지 않는 것을, `UnkeptTest`는 지금 진술이 답하지 않는 걸음을 묻는 질문에 그 사정을 적는 것을, `MemoTest`는 변이들이 나눠 쓰는 사전을 비워도 `questions`의 출력이 같은 것을 봅니다. `test_c106_review_loop_51.py`는 51바퀴의 되돌림 둘을 봅니다. `RolesTest`가 로그, 어댑터, 감사, `diff`에서 이름과 사전을 가리는 것을, `CountedTest`가 `at most`가 받은 것만 세는 것과 그대로인 셈을, `SameLineTest`가 같은 줄에 적은 `if broken`의 글을 봅니다. `test_c106_review_loop_52.py`는 52바퀴의 되돌림 둘을 봅니다. `SharedTest`가 견주지 않는 줄의 사전을 항목으로 읽는 것과 견주는 줄은 그대로인 것을, `AlarmTest`가 경보에 실은 항목의 필드를 타입에 대는 것을 봅니다. `test_c106_review_loop_53.py`는 53바퀴의 되돌림 둘을 봅니다. `AlarmTest`가 경보에 실은 항목의 열거와 예·아니오 필드를, `OtherLinesTest`가 견주지 않는 줄의 항목을, `WorldTest`가 범위에 적은 항목의 이름을 타입에 대는 것과 타입이 값을 정하지 않는 이름은 그대로인 것을 봅니다. `test_c106_answers.py`는 51바퀴가 물은 둘과 그 이웃 하나에 대한 사용자의 답을 봅니다. `ItemTest`가 표의 대상의 자리에 온 목록의 항목을, `CountTest`가 `count of`로 세는 목록의 항목을 자리마다, `OpaqueTest`가 `opaque` 가정의 글에 적은 `if broken:`을 보고, 셋 다 여전히 받는 이웃 꼴을 함께 봅니다.

`test_c106_monitor_rules.py`는 `monitor`의 판정을, 결정 기록만 보고 따로 짠 작은 셈(`Count`)과 무작위 로그로 견줍니다. `monitor`가 지키는 규칙과 그 결정의 번호는 그 파일의 머리에 표로 있습니다. 진술 여덟(`fixtures/c104/petition`, `fixtures/c106/`의 `counted` 둘, `share`, `alarm`, `closed`, `watch` 둘)에 로그를 400개씩 지어, 종료 코드와 멈춘 줄, 어긴 것의 종류와 때, 장부에 남는 것을 봅니다. 씨앗이 고정되어 늘 같은 로그입니다. 갈리면 줄인 로그와 두 답을 보입니다. 넓게 돌리려면 그 파일의 `LOGS`를 키웁니다. 규칙을 바꾸는 작업은 이 셈과 표도 함께 고칩니다.

기대가 바뀐 기존 사례는 열아홉이고 종료 코드는 모두 그대로입니다. 열둘(`c01-demo-2-check-missing-row`, `c01-guard-overlap`, `c03-json-demo-2-check-missing-row`, `c03-json-demo-6-diff`, `c20-f13-diff-both-fail`, `c20-f13-diff-old-fails`, `c20-f13-json-diff-both-fail`, `c20-f13-json-diff-old-fails`, `c56-json-reactions-impossible-reached`, `c56-reactions-impossible-reached`, `c56-reactions-unknown-basis`, `c105-diff-example-lost`)은 전부터 실패하던 진술의 충돌에 까닭이 붙거나 그 까닭의 "새 표에"가 "표에"로 바뀌었습니다. 다섯(`c03-json-spec-not-checked`, `c61-json-questions-spec-broken`, `c76-json-check-undefined-reason`, `c105-json-diff-example-renamed`, `c105-json-diff-example-unreceived`)은 `--json`에 실리는 `guide-ai.md` 8절의 대응의 글이 바뀌었습니다. 둘(`c50-limit-saturated`, `c50-json-limit-saturated`)은 9번째 걸음에서 한계를 넘는 예시 E2만 뺀 `fixtures/c50/counter-fit/`으로 옮겨, 보던 것(포화의 알림과 통과)을 그대로 봅니다.

### 언어의 원칙과 법칙의 글 (C-65)

새 적합성 사례는 없습니다. `test_c65_principles.py`가 단위 시험입니다. 언어 안내서 부록 바의 법칙(그때는 열하나, C-77부터 열셋, C-105부터 스물셋)을 하나씩 돌려 글이 사실인지 보고(`LawTest`), 내보내는 차례를 맡기는 위임이 예제에 돌아오지 않는지(`OrderTest`), 작업 규칙과 문서가 원칙과 부록을 가리키는지와 결정 기록(`DocsTest`)을 봅니다.

`prototype/place_order.goethe`에서 위임 D1을 지워(결정 341) 기존 사례 54개가 바뀝니다. 종료 코드는 모두 그대로입니다.

- 27개는 기대 출력이 바뀝니다. 진술과 구현의 해시, 위임의 목록(`D1, D2`에서 `D2`), D1 아래의 줄 번호만 다릅니다.
- 27개는 기대 출력이 그대로이고 `inputs`가 바뀝니다. 고정 자료가 D1이 있던 진술과 한 군데만 다르거나 그 진술의 해시에 묶인 장부라서, 그 진술의 사본(`fixtures/c20_approved.goethe`)을 `place_order.goethe` 자리에 놓습니다. 손으로 쓴 장부의 두 사례(`c20-evidence-hand-ledger`와 그 JSON 꼴)는 그때의 구현 `fixtures/c65/order_service.py`도 놓습니다. 그러지 않으면 보려던 것 대신 D1이 지워진 것이나 장부가 낡은 것만 나옵니다.

`test_c46_review_fixes.py`의 손으로 쓴 장부의 시험도 같은 두 파일을 씁니다. `test_c64_silent_lines.py`, `test_c66_review_loop_18.py`, `test_fix_diff.py`는 D1 대신 D2의 줄로 같은 것을 봅니다.

## 문서 출력 검사

`README.md`와 `docs/guide-*.md`에서 도구 출력을 옮긴 코드 블록은 바로 앞 줄에 표지를 답니다.

````
<!-- goethe-output -->
```
$ python3 goethe.py check place_order_missing_row.goethe
  오류  빈칸: 상태 Cancelled 에서 사건 PaymentApproved 에 대한 행이 없습니다
```
````

- 표지가 붙은 블록에서 `$ `로 시작하는 줄은 `prototype/`에서 실행할 명령입니다.
- 나머지 줄은 바로 앞 명령의 실제 표준 출력에 같은 순서로 나타나야 합니다. 사이의 줄은 생략할 수 있고, 줄 끝 공백은 무시합니다. 줄의 일부만 옮기면 맞지 않습니다.
- 블록마다 `prototype/`을 적합성 묶음과 같은 방식으로 새 임시 폴더에 복사해서 명령을 차례로 실행합니다. 한 블록 안의 명령은 같은 폴더를 쓰므로, 앞 명령이 쌓은 증거를 뒤 명령이 봅니다.
- 표지가 없는 블록은 검사하지 않습니다. `$ ` 줄이 있는데 표지가 없는 블록은 "참고"로 알려 줍니다.

### `if`와 `broken` 사이의 빈칸, 같은 글로 보이던 두 줄 (C-107)

`cmd`의 주석이 `C-107`로 시작하는 사례입니다. 고정 자료는 `fixtures/c107/`의 `blank`(54-1), `named`와 `renamed`(54-2, 54-3), `sized`(54-3의 함수), `counted`(이웃)입니다. 괄호는 고치기 전(`6e96aecd`)의 종료 코드입니다.

| 사례 | 종료 코드 | 고정하는 것 |
| --- | --- | --- |
| `c107-check-broken-blank`, `c107-check-broken-blank-json` | 2(0) | `opaque` 가정의 다음 줄에 `if`와 `broken` 사이를 빈칸 둘로 적음(결정 496, 평가 반복 54바퀴의 54-1). 전에는 적은 동작이 말없이 설명이 되었음 |
| `c107-check-delegated-broken-blank` | 2(0) | `delegated`의 문장 아래에 적은 그런 줄은 빈칸 하나일 때와 같은 `clause-unread`임(결정 361) |
| `c107-monitor-broken-blank` | 2(1) | 전에는 맞는 로그의 경보를 "진술에 없는 출력"이라고 했음 |
| `c107-monitor-broken-one-blank` | 0(0) | 메시지대로 빈칸 하나로 적으면 같은 로그를 받음 |
| `c107-check-count-argless` | 2(2) | 인자 없이 선언한 사건을 대상이 아닌 개체로 셈(결정 497). 전에는 틀린 까닭으로 멈췄음 |
| `c107-diff-renamed-field`, `c107-diff-renamed-field-json` | 0(0) | 항목의 필드 이름만 바뀌면 두 줄에 이름을 붙임(54-2). 판정은 그대로임 |
| `c107-test-text-for-number` | 1(1) | 항목의 수를 글로 돌려준 구현의 줄이 진술의 줄과 갈림(54-3) |
| `c107-test-text-for-refusal` | 1(1) | 거절의 글을 돌려준 함수의 구현의 줄이 거절과 갈림 |

`test_c107_review_loop_54.py`가 단위 시험입니다(21개). `BlankTest`가 빈칸의 꼴과 자리마다의 오류와 막지 않는 글을, `CountTest`가 이웃을, `SameTextTest`가 `diff`의 글을, `ReturnedTest`와 `ReturnedNameTest`가 `test`의 글을 봅니다. 판정이 그대로인 것도 함께 봅니다.

### 항목의 수의 꼴, 한 번만 적는 충돌, 이름의 자리에 온 값과 객체 (C-108)

`cmd`의 주석이 `C-108`로 시작하는 사례입니다. 고정 자료는 `fixtures/c108/`의 `items`(55-1), `told`와 `changed`(55-2의 이전 것과 바꾼 파일), `named`(55-3과 이름처럼 찍히는 객체)입니다. 괄호는 고치기 전(`e6269d2b`)의 종료 코드입니다.

| 사례 | 종료 코드 | 고정하는 것 |
| --- | --- | --- |
| `c108-test-item-number` | 1(0) | 목록의 항목의 수를 `True`와 `2.0`으로 돌려준 Python 클래스는 불일치임(결정 498, 평가 반복 55바퀴의 55-1). 전에는 `tested`가 남았음 |
| `c108-test-item-number-right` | 0(0) | 같은 진술의 맞는 구현 |
| `c108-diff-conflict-once`, `c108-diff-conflict-once-json` | 1(1) | 어휘가 함께 바뀌어도 같은 예시의 충돌을 한 번만 적음(결정 484의 4, 55-2) |
| `c108-diff-conflict-two-reasons` | 1(1) | 새 범위에서 다른 까닭으로도 어긋나는 예시는 둘 다 적음 |
| `c108-test-word-for-name` | 1(1) | 이름 `true`의 자리에 `True`를 돌려준 구현의 줄이 진술의 줄과 갈림(55-3) |
| `c108-test-result-seven` | 1(1) | 이름 `7`의 결과에 수 7을 돌려준 함수의 줄이 답과 갈림 |
| `c108-test-object-like-name` | 1(0) | 이름과 같은 글로 찍히는 `class Tag(Enum)`의 값은 그 이름이 아님(결정 499). 전에는 `tested`가 남았음 |
| `c108-test-object-that-is-text` | 0(0) | `class Tag(str, Enum)`의 값은 그 글임 |

`test_c108_review_loop_55.py`가 단위 시험입니다(24개). `ItemNumberTest`가 항목의 수를, `TwiceTest`가 바뀐 파일과 어긋난 까닭을 짝지은 `diff`를, `SameLineTest`가 자리(사건의 여섯, 상태의 둘, 함수의 결과)와 값의 꼴 32가지를 모두 짝지어 "불일치이면 두 글이 다르다"를, `ObjectTest`가 자리마다 이름처럼 찍히는 객체와 글의 하위 타입을 봅니다.

### 표지와 같은 이름, 상태 상한에 걸린 `diff`, 열거 값 `any` (C-110)

`cmd`의 주석이 `C-110`으로 시작하는 사례입니다. 고정 자료는 `fixtures/c110/`의 `words`(이름이 모두 검사기 안의 식의 표지와 같은 진술), `names`와 `wide`(이름을 짓는 자리를 모두 쓴 진술과 카트를 둘 더한 범위), `any`(세 자리에 `any`를 더한 어휘), `seats`(결정표)입니다. 괄호는 고치기 전(`115325fe`)의 종료 코드입니다.

| 사례 | 종료 코드 | 고정하는 것 |
| --- | --- | --- |
| `c110-check-names-like-tags` | 0(3) | 이름이 `and`, `or`, `oneof`, `call`, `count`, `listof` 따위인 진술을 여느 이름처럼 검사함(평가 반복 56바퀴의 56-1). 쓰지 않는 선언의 참고도 맞음 |
| `c110-diff-names-like-tags` | 0(3) | 같은 진술의 `diff` |
| `c110-diff-limit-compare` | 2(2) | 두 진술을 견주는 탐색이 상한에 걸리면 2임(56-2) |
| `c110-diff-limit-self` | 1(1) | 이전 범위의 견줌은 끝나고 넓힌 범위의 자체 탐색만 걸리면 1임(56-2) |
| `c110-enum-any` | 2(0) | 열거 값의 이름 `any`는 이름 붙은 타입, 필드, 정의의 결과에서 모두 어휘의 오류임(결정 500, 56-3) |
| `c110-decision-gap` | 1(1) | 값 하나만 적은 행의 빈틈. 그 값의 이름이 `any`이면 이 표가 통과했음 |

`test_c110_review_loop_56.py`가 단위 시험입니다(10개). `TagTest`가 이름을 짓는 자리 46개와 `expr.py`에서 모은 표지를 모두 짝지어 여느 이름일 때와 같은 답인지를, `WordsTest`가 `words`의 명령마다의 답과 쓰지 않는 선언의 참고를, `LimitTest`가 종료 코드와 두 안내서의 글을, `AnyTest`가 결정 500을 봅니다.

### `does`가 바꾸는 필드, 부름끼리의 견주기, 들여 쓴 어휘의 첫 줄 (C-111)

`cmd`의 주석이 `C-111`로 시작하는 사례입니다. 고정 자료는 `fixtures/c111/`의 `kinds`(필드의 타입마다 필드가 하나씩 있는 진술), `marks`(거기서 `(changes)`를 모두 뗀 것), `indent`(어휘의 첫 줄 앞에 빈칸이 하나 있는 진술)입니다. 괄호는 고치기 전(`85a394d1`)의 종료 코드입니다.

| 사례 | 종료 코드 | 고정하는 것 |
| --- | --- | --- |
| `c111-does-without-changes` | 2(2) | `(changes)`를 붙이라는 글은 붙이면 풀리는 갱신에만 남. 나머지는 필드의 종류, 갱신의 꼴, 없는 필드를 말함(평가 반복 57바퀴의 이웃) |
| `c111-effect-without-changes` | 2(2) | 대상 자신의 필드에 주는 효과는 `(changes)`가 없어도 `does`로 바꾸라고 말함 |
| `c111-vocabulary-indented` | 2(0) | 들여 쓴 `vocabulary` 줄은 그 줄의 오류 하나임. 전에는 말없이 버려 한계를 넘는 진술이 통과했음(평가 반복 58바퀴의 58-1) |

`test_c111_review_loop_57.py`(14개)와 `test_c111_review_loop_58.py`(6개)가 단위 시험입니다. `KindsTest`가 필드의 타입마다 `does`와 사건의 효과가 그 필드를 바꿀 수 있는지를, `CallsTest`가 예·아니오를 내는 정의와 함수와 결정표의 부름을 모두 짝지어 견줄 수 있는지를, `MarkTest`가 `(changes)`를 붙이라는 오류가 붙이면 풀리는 때에만 나는지를 봅니다. 58바퀴의 것은 `VocabularyLineTest`가 첫 줄의 빈칸과 명령을 모두 짝지어 오류가 하나인지를, `EveryLineTest`가 작은 진술의 줄마다 들여쓰기를 바꾸거나 글을 끼워도 말없이 통과하지 않는지를 봅니다.

### 대소문자만 다른 두 엔티티, 설명 아래의 문장 번호 꼴, 막다른 길로 이끌던 오류의 글 (C-112)

`cmd`의 주석이 `C-112`로 시작하는 사례입니다. 고정 자료는 `fixtures/c112/`의 `shop`(통과하는 진술), `case`(거기에 `SHELF`를 더한 어휘), `number`(거기에 `A3:` 줄을 더한 기능)과, `tank`(통과하는 다른 진술), `peer`(거기에 다른 인스턴스를 바꾸는 효과를 더한 어휘), `dune`(거기에 없는 상태를 적은 기능), `call`(상태 둘의 통마다 사건을 내보내는 진술과 그 구현)입니다. 괄호는 고치기 전(`b3dc2ad1`)의 종료 코드입니다.

| 사례 | 종료 코드 | 고정하는 것 |
| --- | --- | --- |
| `c112-entities-differ-in-case` | 2(0) | 이름이 대소문자만 다른 두 엔티티는 뒤의 선언의 오류 하나임(결정 501) |
| `c112-number-in-free-text` | 2(0) | `opaque` 가정에 이어 쓴 줄이 문장 번호처럼 시작하면 그 줄의 오류임(결정 502) |
| `c112-effect-on-another-instance` | 2(2) | 대상과 같은 엔티티의 다른 인스턴스를 바꾸는 효과에 아직 바꾸지 못한다고 말함(평가 반복 59바퀴의 59-1) |
| `c112-unknown-state-after-in` | 2(2) | 모음의 `in` 뒤의 없는 상태에 쓸 수 있는 상태를 늘어놓음(평가 반복 59바퀴의 59-2) |
| `c112-emits-several-states` | 0(2) | `emits` 칸의 `for every`가 상태를 여럿 적은 모음을 읽음(59바퀴를 반영하다 찾은 것) |
| `c112-test-several-states` | 0(2) | 그 진술대로 상태 둘의 통에 모두 내보내는 구현이 통과함 |

`test_c112_decided_lines.py`(14개)가 단위 시험입니다. `EntityCaseTest`가 대상인 엔티티와 아닌 엔티티, 앞뒤의 차례, 명령을 짝지어 오류가 하나인지를, `PluralTest`가 모음의 이름이 겹치는 두 엔티티(`Cart`와 `Carts`)의 답이 선언의 차례와 상관없는지를, `NumberLikeTest`가 막는 꼴과 막지 않는 글을 절마다 봅니다.

`test_c112_review_loop_59.py`(26개)는 평가 반복 59바퀴의 것입니다. `TargetTest`가 효과와 `does`로 바꾸려는 것마다 오류가 시키는 법이 통과하는지를, `StateTest`가 상태를 적는 자리마다 없는 상태의 글이 다른 열거의 값의 글과 같은지를, `ValueTest`가 `(changes)`를 붙이라는 말이 담을 수 있는 값에만 나는지를, `DeadlineTest`가 오류가 늘어놓는 단위가 모두 되는지를, `EmitsTest`가 `emits` 칸에 상태를 여럿 적은 진술이 읽히고 `check`, `test`, `monitor`에서 그 상태를 모두 도는지를 봅니다.

기대 출력이 바뀐 기존 사례는 넷이고 모두 글만입니다. `c03-json-form-errors`와 `c20-f13-line-forms`는 기한의 단위를, `c20-f13-diff-subject`와 `c20-f13-json-diff-subject`는 대상이 아닌 `Stock`을 바꾸는 효과를 말합니다.

### 이름으로 읽힌 문법의 낱말과 안내서의 진단 코드 (C-113)

`cmd`의 주석이 `C-113`으로 시작하는 사례입니다. 어휘와 범위는 `fixtures/c112/tank`의 것이고, `fixtures/c113/`에는 거기에 대는 기능 넷(`nested`, `parens`, `word`, `since`)과 함수 둘(`none`, `one_of`)이 있습니다. 괄호는 고치기 전(`f4942910`)의 종료 코드입니다. 모두 오류의 글만 바뀌었습니다.

| 사례 | 종료 코드 | 고정하는 것 |
| --- | --- | --- |
| `c113-nested-whenever` | 2(2) | 괄호 없이 `whenever` 안에 든 `whenever`에 안쪽을 괄호로 묶으라고 함(평가 반복 60바퀴의 60-2) |
| `c113-nested-whenever-in-parentheses` | 0(0) | 그 글이 시키는 대로 묶은 진술이 통과함 |
| `c113-word-read-as-a-call` | 2(2) | 뒤에 여는 괄호가 온 `sum`에 합의 꼴을 보임(60-2) |
| `c113-since-after-where` | 2(2) | 합의 `where` 뒤에 괄호 없이 붙인 `since`에 합을 괄호로 묶으라고 함 |
| `c113-gives-none` | 2(2) | 함수의 `gives`에 적은 `none`에 값이나 `refused`를 적으라고 함 |
| `c113-input-one-of` | 2(2) | 함수의 입력에 바로 적은 `one of Small, Large`를 끝까지 보임 |

`test_c113_guide_codes.py`(4개)는 글이 적은 진단 코드의 시험입니다(60-1). `CLAIMS`에 `guide-ai.md`, 언어 안내서, `README.md`, `adapter-protocol.md`의 구절과 그 구절이 말하는 가장 작은 진술을 짝지어 두고, 글에서 읽은 코드를 진술을 돌린 코드와 견줍니다. 글에 코드를 새로 적으면 `CLAIMS`에도 더합니다. 더하지 않으면 떨어집니다.

`test_c113_review_loop_60.py`(16개)는 60-2와 작은 것 넷의 시험입니다. `NestedTest`가 괄호 없이 겹친 규칙을, `WordTest`가 식과 표의 칸이 읽는 낱말마다 오류가 보이는 꼴과 그 꼴대로 적은 글이 통과하는지와 목록에 빠진 낱말이 없는지를, `SmallTest`가 나머지 넷을 봅니다.

기대 출력이 바뀐 기존 사례는 하나이고 글만입니다. `c54-expr-either-paren`의 `either` 없는 `or`가 이제 `either`의 꼴을 말합니다.

## 단위 시험을 조각으로 나눠 돌림

`python3 -m unittest discover -s tests -t .`는 한 번에 돌리면 오래 걸립니다(2026-11-23에 Python 3.9에서 8분 가까이). 그래서 저장소 최상위의 전체 검사(`sh scripts/check.sh --full`)는 같은 시험을 `scripts/unit_shards.py`의 조각 다섯으로 나눠, 조각마다 따로 프로세스를 띄워 동시에 돌립니다. 조각마다 작업 트리의 사본을 따로 만들어 그 안에서 돌립니다. 도는 판은 Python 3.14 하나입니다. 조각이 모두 끝나면 모든 시험이 빠짐없이 한 번씩 돌았는지 봅니다. 시험을 줄이지 않았고 시험 코드도 그대로입니다. 손으로 돌릴 때는 위의 명령 그대로 한 번에 돌리면 됩니다. 단위 시험만 조각으로 돌리려면 저장소 최상위에서 `sh scripts/check.sh --full --only lang-unit`을 돌립니다.

조각의 규칙과 빠짐·겹침의 검사는 PR #28이 CI의 행렬로 나누려고 만든 것(`.github/scripts/unit_shards.py`와 `ci.yml`의 `goethe-lang-unit`, `goethe-lang-unit-coverage`)을, Actions의 자동 검사를 끄면서 로컬 실행으로 옮긴 것입니다.

- **조각의 규칙.** `scripts/unit_shards.py`의 `SHARDS`가 시험 id의 접두사로 앞의 네 조각을 고릅니다. 마지막 조각 `rest`는 거기에 들지 않은 시험을 모두 맡습니다. 그래서 새 시험 파일은 규칙에 적지 않아도 `rest`에서 돕니다.

  | 조각 | 시험 |
  | --- | --- |
  | `c21-bad-inputs` | `test_c21_contract.RenderIsTheCliTest.test_bad_inputs_97` |
  | `c21-cases` | `test_c21_contract.RenderIsTheCliTest.test_conformance_cases` |
  | `no-bypass` | `test_diagnostics.NoBypassRunTest`(시험 셋, `setUpClass`가 적합성 사례를 모두 두 꼴로 돌림) |
  | `evidence` | `test_c20_evidence`와 `test_c18_adapter` |
  | `rest` | 나머지 모두 |

- **나눈 기준.** 아래는 2026-11-23에 PR #28을 위해 잰 시간입니다(초). PR #27이 병합된 `main`(64d3451, 단위 시험 135개)에서 쟀고, 지금의 시험 수와 시간은 이와 다를 수 있습니다. "로컬"은 2코어에 묶은(`taskset`) 실행이고, "CI"는 PR #28의 GitHub Actions 두 실행(120은 a588b50, 121은 bee73f8. 둘의 시험은 같음)에서 조각마다 시험 단계가 걸린 시간을 "120 / 121"로 적었습니다. 시험 하나의 시간은 앞 시험이 끝난 때부터라 `setUpClass`가 그 클래스의 첫 시험에 붙습니다.

  | 조각 | 3.9 로컬 | 3.13 로컬 | 3.14 로컬 | 3.9 CI | 3.13 CI | 3.14 CI |
  | --- | --- | --- | --- | --- | --- | --- |
  | `c21-bad-inputs` | 182 | 143 | 115 | 229 / 150 | 172 / 114 | 183 / 156 |
  | `c21-cases` | 57 | 48 | 44 | 64 / 106 | 85 / 90 | 91 / 51 |
  | `no-bypass` | 101 | 89 | 80 | 193 / 195 | 160 / 159 | 142 / 166 |
  | `rest`(시험 130개) | 126 | 107 | 101 | 151 / 96 | 90 / 85 | 115 / 87 |
  | 합 | 466 | 387 | 341 | 637 / 547 | 507 / 448 | 531 / 460 |

  - 오래 걸리는 세 시험은 모두 적합성 사례나 97종 입력을 프로세스로 돌립니다. 그래서 사례가 늘면 함께 늡니다. 잰 때의 CI에서는 `NoBypassRunTest`가 로컬보다 두 배쯤 느렸습니다.
  - 같은 시험도 실행마다 크게 흔들립니다(PR #27 전의 `main`에서 CI의 3.14의 `test_bad_inputs_97`이 한 실행에서 130초, 다른 실행에서 215초). 그래서 여유는 가장 느린 값으로 봅니다.
  - 가장 긴 시험 하나(`test_bad_inputs_97`)가 바닥입니다. 시험 안을 나누지 않는 한, 조각을 더 늘리거나 더 많이 동시에 돌려도 단위 시험의 벽시계 시간이 이보다 짧아지지 않습니다. 그래서 전체 검사는 이 조각을 먼저 띄웁니다.
- **`evidence`를 뗀 기준(2027-01-01, C-104).** 시험이 늘어 `rest`가 시간 제한에 가까워졌습니다. 클라우드(코어 4)에서 다른 시험과 함께 돌려 잰 시간은 `rest` 전체가 1,127초이고, 그 가운데 `test_c20_evidence`가 271초(`LedgerTest` 90, `ReviewTest` 77, `AuditTest` 62, `ApprovalTest` 41), `test_c18_adapter`가 83초쯤(`Client` 72, `NodeExample` 11)입니다. 둘을 떼면 `evidence`가 350초쯤, `rest`가 780초쯤이 됩니다. 이것은 위의 시간에서 셈한 것이고, 나눈 뒤에 다시 재지는 않았습니다.
- **검사 하나가 안에서 띄우는 수.** 적합성 묶음, 언어 안내서의 검사, `test_c21_contract`, `NoBypassRunTest`는 안에서 명령을 여럿 함께 띄웁니다. 그 수는 코어 수와 8 가운데 작은 것이고, `scripts/check.py`가 `-j`의 수를 환경 변수 `GOETHE_CHECK_JOBS`로 넘기면 그것을 넘지 않습니다(C-104). `-j`는 함께 도는 검사의 수이기도 해서, 그런 검사가 둘 겹치면 명령은 `-j`의 두 배까지 뜹니다.
- **빠짐과 겹침의 검사.** 조각마다 돌린 시험의 id와 그 판에서 `discover`가 찾은 시험 전체의 id를 파일로 남기고, 판마다 "단위 시험이 빠짐없이 한 번씩" 검사가 그것을 합쳐 조각들이 돌린 시험이 그 판의 발견과 같은지(같은 id가 두 번 발견되면 두 번까지), 어느 시험도 더 돌지 않았는지, 조각이 모두 돌았는지 봅니다(`unit_shards.py check`). `setUpClass`나 `setUpModule`이 실패하거나 건너뛰어 unittest가 시작하지 않은 시험도 돈 것으로 셉니다. 그 성패는 그 조각의 검사가 알립니다. 규칙의 접두사가 어느 시험에도 맞지 않거나 한 시험이 두 조각에 맞으면 `plan`과 `run`이 실패합니다.
- **다시 나눌 때.** 조각마다 클래스별, 시험별 시간이 그 검사의 로그 끝에 찍힙니다. 로그 폴더는 실패가 있을 때 남고, 통과해도 남기려면 `--keep`을 줍니다. 단위 시험이 전체 검사를 너무 오래 붙잡기 시작하면 그 시간으로 `SHARDS`를 고칩니다. `scripts/check.py`는 조각의 이름을 `SHARDS`에서 읽으므로 다른 곳은 고칠 것이 없습니다. 먼저 띄울 차례를 정하는 `scripts/check.py`의 `SHARD_COST`는 맞춰 두면 좋습니다(없는 이름은 60초로 칩니다).
- 조각의 시험 목록은 `goethe-lang/`에서 이렇게 봅니다.

  ```
  python3 ../scripts/unit_shards.py plan
  ```
