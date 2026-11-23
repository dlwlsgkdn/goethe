작업: C-20 마무리
제목: 평가 보고서 v0.1.0의 실험을 다시 돌려 선별 표의 상태를 확인함(수용한 발견 가운데 열린 것이 남아 0.2.0으로 올리지 않음)
약화: 없음

## 모듈: goethe-lang (끝자리)

평가 보고서 v0.1.0의 반영 C-20의 마무리 PR입니다(`docs/work/claude-code.md`의 C-20 할 일 5, PR #33). 세 단위(모델 PR #21, 증거 PR #20, 비교 PR #27)와 C-03(PR #16)이 병합된 `main`(`7d53cfc`, goethe-lang 0.1.14)에서 이전 평가의 실험을 다시 돌리고, 0.2.0 선별 표에서 수용한 발견마다 닫혔는지를 상태 칸에 적었습니다. 수용한 발견 가운데 아직 열린 부분이 남아서 이 조각의 올림은 `가운데`가 아니라 `끝자리`입니다. 소유자가 2026-11-24에 열린 부분의 일부를 0.2.0 범위에서 뺐고(아래 "0.2.0 범위를 줄임"), 발견 5와 13의 열린 부분은 0.2.0 전에 다른 PR이 닫습니다. goethe-lang은 그 PR들이 병합된 뒤 따로 0.2.0으로 올립니다. 검사기, 예시, 기대 출력은 바꾸지 않았습니다.

**다시 돌린 실험.** 보고서의 실험 사본(`S/`)은 저장소에 없어서 보고서의 서술대로 다시 만든 기록 셋을 돌렸습니다. 셋 모두 시험이 아니라 기록입니다.

- `cd goethe-lang && python3 -m tests.c20_evidence_experiments`: 발견 2, 4(C-20 증거가 더함)
- `cd goethe-lang && python3 -m tests.c20_compare_experiments`: 발견 1, 6, 7, 12, 13의 "약화" 종료 코드(C-20 비교가 더함)
- `cd goethe-lang && python3 -m tests.c20_finish_experiments`: 이 PR이 더했습니다. 모델 단위가 조각에 표로만 적은 실험(발견 5, 8, 13의 카운터 포화), C-03이 0.1.11에 다시 만든 입력 견고성의 다섯 항목(발견 13), 그리고 보고서의 실험 가운데 단위들의 기록에 없던 것(발견 4의 e1·e2·S/scale·시연의 둘째 로그, 발견 5의 넘긴 칸 둘, 발견 13의 불건전한 "동치")을 돌립니다. 닫힌 구멍에는 그것을 지키는 적합성 사례의 이름을 붙여 찍습니다.

앞의 두 기록의 출력은 각 단위가 조각에 적은 표와 같았습니다. 결함 76개의 목록(`S/defects`)과 S/gaming/impls의 다른 구현 여덟은 보고서에 없어서 다시 만들지 못했습니다. 이 PR의 독립 검토(검증 여섯과 빠진 것을 찾는 검토 하나)가 처음 적은 판정의 빠진 곳과 틀린 곳을 짚었고, 아래는 그것을 직접 다시 돌려 확인한 뒤의 판정입니다.

**0.2.0 범위를 줄임(소유자 결정, 2026-11-24).** 소유자가 이 PR의 열린 부분을 보고 다음 셋을 0.2.0 범위에서 빼서 보류로 옮겼습니다. 선별 표의 결정 칸은 그대로 두고, 상태 칸에 "보류(소유자 결정 2026-11-24, 0.2.0 범위 밖)"와 옮길 곳을 적었습니다.

- 발견 4의 w0(처음부터 전부 `ignored`에 가깝게 쓴 진술의 승인): 옮길 곳 없음, 보류. 맡을 기존 작업이 없습니다.
- 발견 6의 G2(칸을 `ignored`로 잘못 쓴 결함이 질문에 오르지 않음): 같은 저자의 불변식이 대안 변이를 기각하는 부분은 P-10(선별 표 1행이 이 규칙을 P-10에 두었습니다). `ignored`·`impossible` 칸을 바꾸는 연산자는 맡을 기존 작업이 없어 보류입니다.
- 발견 1의 c1(같은 오해로 고친 표와 불변식, G2와 같은 까닭): G2와 같습니다. 규칙은 P-10, 연산자는 보류입니다.

근거는 소유자의 결정입니다. 이 PR의 재실험과 독립 검토에서, 셋은 검사기의 연산자 하나를 더하는 것으로 닫히지 않고 같은 저자의 불변식이 질문을 지우는 규칙(P-10)이나 예시 진술과 `test`의 강도 시험에 걸린다는 것이 드러났습니다. 이것은 0.2.0이 닫는다고 말하는 범위를 줄이는 계획의 변경이고, 검사기와 진술의 보증을 낮추는 변경이 아닙니다. 그래서 조각의 `약화:`는 `없음`으로 두었습니다(`CONVENTIONS.md`의 "약화"는 요구 증거를 낮추거나, 불변식을 지우거나 느슨하게 하거나, 검사를 끄는 변경입니다). 같은 날 소유자가 발견 5와 13의 열린 부분은 0.2.0 전에 따로 PR을 열어 닫기로 정했습니다. 이 PR에서는 고치지 않았습니다.

**아직 열린, 수용한 발견의 부분.** 고치지 않았습니다. 발견 5와 13은 소유자의 결정대로 다른 PR이 닫습니다. 그 밖의 부분(발견 4의 w0을 뺀 나머지, 12, 2)은 2026-11-24의 결정에 들지 않아 소유자가 정합니다.

- 발견 4("남은 거짓 통과")
  - (보류로 옮김) 처음부터 전부 `ignored`에 가깝게 쓴 진술(w0)을 승인하면, 아무것도 하지 않는 구현으로 `audit`이 통과합니다(종료 코드 0). 보고서의 강도 시험 둘(아무것도 하지 않는 구현은 `test`에 실패해야 하고, 전부 `ignored`인 표는 어떤 문장이든 위반해야 함)은 증거 단위가 비교 단위의 몫으로 넘겼지만 비교 단위도 맡지 않았습니다.
  - 실패한 실행이 증거를 취소하지 않습니다. 시연의 둘째 로그(`log_late.jsonl`)로 `monitor`가 L1 위반과 A1의 깨짐을 보고해도(종료 코드 1), 뒤의 `audit`은 첫 로그의 `monitored`로 A1과 L1을 "충족"으로 두고 통과합니다(종료 코드 0). 감사의 재확인은 장부에 적힌 로그만 다시 대조합니다. 적합성 사례 `c01-demo-9-audit`가 이 동작을 기대 출력으로 고정하고 있습니다.
  - 장부의 실행 인자로 약한 `tested`를 만들 수 있습니다. `test --walks 0 --length 0`으로 사건 40개 뒤 환불을 잃는 구현의 증거(`tested 17904 cases`)를 만들면, 감사가 같은 인자로 다시 돌려 통과합니다(종료 코드 0).
  - `monitored`의 로그 위조(증거 단위가 남긴 것)
- 발견 5("대상 없는 `handled by`·`given`은 오류". 0.2.0 전에 다른 PR이 닫음)
  - 다른 기능을 가리키는 참조: 보고서의 s5인 `handled by NoSuchFeature`와 `given Nonexistent.I99`가 `check`를 통과합니다(종료 코드 0). 기능을 찾는 방법은 PR #21의 남은 질문입니다.
  - 이 기능 안에서 판정할 수 있는데 보지 않는 참조: `handled by PlaceOrder`(자기 자신에게 넘김), `handled by refund order`(기능 이름의 꼴이 아님), I1의 `given PlaceOrder.I1`(자기 자신)이 모두 `check`를 통과합니다(종료 코드 0).
- 발견 6("칸 종류" 연산자. 보류로 옮김): 칸을 `ignored`로 잘못 쓴 결함 G2가 질문에 오르지 않습니다(질문 7개 가운데 결함에 닿는 질문 0개). `ignored`·`impossible` 칸을 바꾸는 연산자가 없습니다. 독립 검토가 실험용 연산자를 사본에 넣어 보니 그 칸의 질문은 생기지만, 자연스러운 대안 변이는 같은 저자의 불변식(I2, I3, I4)이 기각했습니다. 그래서 연산자만으로는 닫히지 않고 P-10의 규칙에도 걸립니다. 발견 1의 c1도 같아서 함께 보류로 옮겼습니다(c1은 `RefundRequested`를 어휘의 `emitted`에서 지워 환불하는 대안 변이도 생기지 않습니다).
- 발견 13(결정 `수용`. 0.2.0 전에 다른 PR이 닫음)
  - 사람용 출력의 오류 줄: 기능, 어휘, 범위 파일의 해석 오류는 파일과 줄 번호가 없습니다(로그와 승인 기록의 오류에는 있습니다). `--json`의 `location`에도 줄이 없는 오류가 있습니다(식 안의 한글 이름 오류 따위). PR #16의 남은 질문입니다.
  - 불건전한 "동치"(보고서의 S/sound/s7, S/defects/runs/B1): `diff`가 새 쪽의 어휘와 범위를 읽지 않고 `resting`을 견주지 않습니다. 새 쪽 어휘에서 `all_lines_fit`을 늘 참으로 바꿔 새 쪽 `check`가 실패해도, 새 쪽 범위를 주문 하나로 줄여도, `resting`에서 `Paid`를 빼 `check`가 실패해도 `diff`는 "판정: 동치", 종료 코드 0입니다. 어느 "맡을 작업"에도 이 항목이 없습니다.
  - 불변식 둘을 항진식으로 바꾸고 하나를 약화한 변경은 "변경" 셋, 종료 코드 0입니다. 비교 단위가 설계(보류)로 남겼지만, 선별 표의 13행은 `수용`이고 보류한 부분이 적혀 있지 않습니다.
  - 식 안의 한글 식별자는 그 이름을 짚는 오류가 되었지만, 한글 이름을 받을지는 문법의 결정으로 남았습니다(PR #16의 남은 질문).
- 발견 12("잔구멍(`drop` 해석 등)"): `drop`에 뜻이 생기면서, `drop`이 없는 가정을 근거로 든 `impossible` 칸에 닿을 수 있게 되었는데 `check`가 "impossible 주장 … 성립"으로 통과합니다(`tests/fixtures/c20_compare_no_drop.goethe`의 4행, 10행. 비교 단위의 남은 질문). 저장소의 진술은 모두 `drop`을 적고 있어 지금 드러나지는 않습니다.
- 발견 2: `monitored`를 `assumed`로 바꾼 변경(S/gaming/w1)을 `diff`가 종료 코드 1로 끝내지만, `assumed`를 더한 것을 여전히 "강화"로 부릅니다. 보고서의 싼 수리 표("승인" 행)에 있고 발견 2의 근거 실험인데, 선별 표 2행의 "맡을 작업"에는 없습니다.

**닫힌 구멍과 적합성 사례.** 닫힌 구멍마다 지키는 사례를 선별 표의 상태 칸에 적었습니다. 다음은 적합성 사례가 없습니다.

- 감사가 다시 돌리는 `test`의 결과를 꾸미는 구현(발견 7): 같은 길(구현의 별도 프로세스)을 `test` 쪽에서 `c20-compare-test-forge`, `c20-compare-json-test-forge`와 단위 시험 `test_forged_output_does_not_pass`가 지킵니다. 감사 쪽의 사례는 없습니다.
- 빈 로그와 `test` 뒤에 바뀐 구현(발견 4, 0.1.1에서 닫힘): `prototype/test_goethe.py`의 단위 시험만 지킵니다.
- 승인 뒤의 어휘 변경(발견 2): 사례도 단위 시험도 없습니다(범위 변경은 단위 시험 `test_changed_world_after_approval_fails`).
- 아무것도 하지 않는 구현이 `test`에 실패하는 것(발견 4의 강도 시험): 지금 예시에서는 실패하지만 사례가 없습니다.
- 보고서의 `within 1 seconds of OrderRejected(order): ... Draft`(발견 8): 같은 진단의 사례 `c01-no-timer`만 있습니다.

**넘긴 칸 너머(발견 5의 설계 부분, P-02).** 넘긴 칸(Paid, Cancel)에서 재고를 풀고 `Paid`에 머무는 구현이 `test`를 통과하고(`tested 135835 cases`), 다른 기능이 결제 완료 주문을 취소하고 환불한 로그는 `monitor`에서 거짓 발견 3건을 냅니다. 선별 표가 "닫힘과 탐색의 단위는 P-02"로 둔 부분이라 열린 수용 부분으로 세지 않았습니다.

**기록.** `tests/c20_finish_experiments.py`를 더하고 `tests/README.md`에 "마무리의 실험 기록" 절을 두었습니다.

## 선별 표: goethe-lang 1

재실험(`python3 -m tests.c20_compare_experiments`): C-20 비교가 맡은 부분은 닫힘. 예시의 `questions`가 질문 8개와 I1의 비활성 주의를 내고 기각한 변이를 기각한 문장과 함께 보임(사례 `c01-demo-5-questions`, `c03-json-demo-5-questions`). c1은 질문 8개 가운데 결함에 닿는 질문 0개(`ignored` 칸을 바꾸는 연산자가 없고, 그런 연산자의 대안 변이도 같은 저자의 불변식이 기각함). c1은 보류(소유자 결정 2026-11-24, 0.2.0 범위 밖). 옮길 곳: 같은 저자의 불변식이 질문을 지우는 규칙은 P-10, `ignored` 칸을 바꾸는 연산자는 보류

## 선별 표: goethe-lang 2

재실험(`python3 -m tests.c20_evidence_experiments`): 승인 기록이 있으면 c1과 w0의 승인 뒤 변경이 `audit` 종료 코드 1로 닫힘(사례 `c20-evidence-approval-stale`, `c20-evidence-json-approval-stale`, `c20-evidence-approved`, `c20-evidence-json-approval-syntax`. 승인 뒤의 어휘 변경은 사례가 없음). 기록이 없으면 종료 코드 0과 주의 한 줄(소유자의 결정대로 P-10까지). "약화"의 종료 코드는 13행. A1의 `monitored`를 `assumed`로 바꾼 변경(S/gaming/w1)은 `diff` 종료 코드 1이지만 `assumed`를 더한 것을 여전히 "강화"로 불러 열림("맡을 작업"에 없음)

## 선별 표: goethe-lang 3

다시 돌릴 실험 없음(과정의 발견, 코드 변경 없음)

## 선별 표: goethe-lang 4

재실험(`python3 -m tests.c20_evidence_experiments`, `python3 -m tests.c20_finish_experiments`): 빈 `requires`(미달 9건), 전부 `assumed`(미달 8건), 손으로 쓴 장부와 꾸민 `tested_impl`(미달 8건)이 `audit` 종료 코드 1로 닫힘(사례 `c20-evidence-requires-empty`, `c20-evidence-all-assumed`, `c20-evidence-hand-ledger`와 각 JSON 판). A2는 "신뢰  [증거 없음]"으로 닫힘(사례 `c01-demo-9-audit`). 빈 로그, `test` 뒤에 바뀐 구현, 상한에 걸린 탐색은 여전히 닫힘(앞의 둘은 단위 시험만, 상한은 사례 `c03-json-truncated`). 처음부터 전부 `ignored`에 가깝게 쓴 진술(w0)의 승인은 `audit` 종료 코드 0으로 보류(소유자 결정 2026-11-24, 0.2.0 범위 밖). 옮길 곳: 맡은 작업 없음, 보류. 열림: 위반을 관측한 `monitor`(시연의 둘째 로그) 뒤에도 `monitored`가 남아 `audit` 종료 코드 0(사례 `c01-demo-9-audit`가 이 동작을 고정함), 장부의 실행 인자(`--walks 0 --length 0`)로 만든 약한 `tested`로 늦은 버그의 구현이 `audit` 종료 코드 0, `monitored`의 로그 위조

## 선별 표: goethe-lang 5

재실험(`python3 -m tests.c20_finish_experiments`): 이름 없는 `handled by`, `given Inventory`, `given PlaceOrder.I9`가 `check` 종료 코드 1로 닫힘(사례 `c20-handled-no-target`, `c20-given-form`, `c20-given-self`, `c20-json-references`). 열림(소유자 결정 2026-11-24: 0.2.0 전에 따로 PR로 닫음): 보고서의 s5(`handled by NoSuchFeature`, `given Nonexistent.I99`)는 `check` 종료 코드 0(기능을 찾는 방법이 PR #21의 남은 질문), 자기 자신에게 넘기는 `handled by PlaceOrder`, 꼴이 틀린 `handled by refund order`, 자기 자신을 가리키는 `given PlaceOrder.I1`도 종료 코드 0. 넘긴 칸 너머의 `test`와 `monitor`(impl_paid_cancel 통과, log_handled 거짓 발견 3건)는 P-02

## 선별 표: goethe-lang 6

재실험(`python3 -m tests.c20_compare_experiments`): G6은 질문 9개 가운데 13행의 칸 질문 1개로 닫힘(사례 `c20-compare-questions-g6`). G2는 질문 7개 가운데 결함에 닿는 질문 0개(`ignored` 칸을 바꾸는 연산자가 없고, 연산자를 넣어도 대안 변이를 같은 저자의 불변식이 기각함). G2는 보류(소유자 결정 2026-11-24, 0.2.0 범위 밖). 옮길 곳: 같은 저자의 불변식이 질문을 지우는 규칙은 P-10, `ignored` 칸을 바꾸는 연산자는 보류

## 선별 표: goethe-lang 7

재실험(`python3 -m tests.c20_compare_experiments`): 비교 함수를 바꿔치기하는 구현, 사건 40개 뒤 환불을 잃는 구현, 예외를 내거나 끝나는 구현이 `test` 종료 코드 1, 통과한 것처럼 찍고 끝나는 구현과 전역 카운터로 끝나는 구현이 종료 코드 2로 닫힘(사례 `c20-compare-test-patch`, `c20-compare-test-late-loss`, `c20-compare-test-raises`, `c20-compare-test-dies`, `c20-compare-test-forge`, `c20-compare-json-test-unstable`). 감사가 다시 돌리는 `test`를 꾸미는 구현도 `audit` 종료 코드 1, `tested` 무효로 닫힘(감사 쪽 사례는 없고 `test` 쪽의 `c20-compare-test-forge`가 같은 길을 지킴). 격리는 프로세스까지이고 구현은 같은 사용자의 권한으로 검사기 파일에 닿을 수 있음. 늦은 버그는 걸음 수를 넘는 곳에 두면 다시 통과함. 범위 유계성과 관찰 계층은 보류

## 선별 표: goethe-lang 8

재실험(`python3 -m tests.c20_finish_experiments`): 기점 사건의 오타, 어휘에 없는 상태, 기점이 일어나지 않는 기한이 `check` 종료 코드 1로 닫힘(사례 `c20-within-unknown-event`, `c20-within-unknown-state`, `c20-within-vacuous`, `c20-json-within-vacuous`). 보고서의 `within 1 seconds of OrderRejected(order): order.state is one of Draft`도 종료 코드 1(같은 진단의 사례 `c01-no-timer`). 35초를 3500초로 바꾼 진술은 종료 코드 0(보류한 설계 부분)

## 선별 표: goethe-lang 12

재실험(`python3 -m tests.c20_compare_experiments`): `drop`이 없는 A1에 사건을 버리는 구현이 `test` 종료 코드 1, `drop`을 지운 `diff`가 동작의 차이, `if broken: dorp`가 `check` 종료 코드 2로 닫힘(사례 `c20-compare-test-no-drop`, `c20-compare-diff-no-drop`, `c20-compare-json-broken-action`). 열림: `drop`이 없는 가정을 근거로 든 `impossible` 칸에 닿을 수 있는데 `check`가 통과함(비교 단위의 남은 질문). 위임·관할 밖 절의 문구와 가정이 걸러내는 층은 그대로(비교 단위가 P-02의 몫으로 봄)

## 선별 표: goethe-lang 13

재실험: 카운터 포화(`python3 -m tests.c20_finish_experiments`, 회의실 예약의 `check`가 `주의`. 사례 `c06-booking-check`, `c20-json-saturated`)와 "약화"의 종료 코드(`python3 -m tests.c20_compare_experiments`, I3 삭제와 I5의 `tested` 삭제가 `diff` 종료 코드 1. 사례 `c20-compare-diff-weakened`, `c20-compare-json-diff-weakened`, `c03-json-diff-guarantees`) 닫힘. 쉼표 빠진 `requires`, 낱말에 붙은 `--`, 오타 난 예시 사건이 `주의`로 닫힘(사례 `c03-json-lint`). 열림(소유자 결정 2026-11-24: 0.2.0 전에 따로 PR로 닫음): 기능·어휘·범위 파일의 해석 오류 줄에 파일과 줄 번호가 없음(`--json`의 `location`에도 줄이 없는 오류가 있음. 사례 `c03-json-parse-error`), 식 안의 한글 식별자는 이름을 짚는 오류가 되었으나 받을지는 미정(사례 `c03-json-form-errors`), 새 쪽의 어휘·범위를 바꾸거나 `resting`을 바꾼 변경을 `diff`가 "동치"로 판정(S/sound/s7, B1. 종료 코드 0), 불변식을 항진식으로 바꾼 변경은 "변경"으로 종료 코드 0

## 문서: goethe-lang/docs/work/claude-code.md

C-20 마무리에서 낡은 사실을 고쳤다. 작업 내용은 바꾸지 않았다.
- 머리말에서 물결 3의 진행을 사실에 맞췄다. C-20의 세 단위(PR #20, #21, #27), C-21(PR #19), PG-04(PR #26)가 병합되었다. C-20은 마무리 PR #33이 수용한 발견의 열린 부분을 적었고, 발견 5와 13의 열린 부분을 닫는 PR과 0.2.0이 남았다.
- §3의 C-20 행의 작업 이름에 세 단위가 병합되었다고 적었다. 상태 칸은 그대로 둔다.
- C-01의 할 일 5와 완료 조건에, PR #30 뒤로는 PR마다 CI가 돌지 않고 작업자가 `scripts/check.sh --full`로 같은 검사를 로컬에서 돌린다고 덧붙였다.
- §5.2의 물결 표에서 물결 3, 물결 3 뒤, C-24의 행을 병합된 사실에 맞췄다.
- §5.6의 묶음 지시 표에, 전환 때 열려 있던 PR들이 묶음 PR #31(goethe-lang 0.1.14, goethe-playground 0.1.8)에 묶였다고 적었다.
