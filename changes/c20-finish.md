작업: C-20 마무리
제목: 평가 보고서 v0.1.0의 실험을 다시 돌려 선별 표의 상태를 확인함(수용한 발견 가운데 열린 것이 남아 0.2.0으로 올리지 않음)
약화: 없음

## 모듈: goethe-lang (끝자리)

평가 보고서 v0.1.0의 반영 C-20의 마무리 PR입니다(`docs/work/claude-code.md`의 C-20 할 일 5). 세 단위(모델 PR #21, 증거 PR #20, 비교 PR #27)와 C-03(PR #16)이 병합된 `main`(`7d53cfc`, goethe-lang 0.1.14)에서 이전 평가의 실험을 다시 돌려, 0.2.0 선별 표에서 수용한 발견마다 닫혔는지를 상태 칸에 적었습니다. 수용한 발견 가운데 아직 열린 부분이 남아서, 이 조각의 올림은 `가운데`가 아니라 `끝자리`입니다. 검사기, 예시, 기대 출력은 바꾸지 않았습니다.

**다시 돌린 실험.** 보고서의 실험 사본(`S/`)은 저장소에 없어서 단위들이 보고서의 서술대로 다시 만든 기록을 돌렸습니다. 셋 모두 시험이 아니라 기록입니다.

- `cd goethe-lang && python3 -m tests.c20_evidence_experiments`: 발견 2, 4(C-20 증거가 더함)
- `cd goethe-lang && python3 -m tests.c20_compare_experiments`: 발견 1, 6, 7, 12, 13의 "약화" 종료 코드(C-20 비교가 더함)
- `cd goethe-lang && python3 -m tests.c20_finish_experiments`: 발견 5, 8, 13의 카운터 포화(모델 단위가 조각에 표로만 적은 실험)와 13의 입력 견고성(C-03이 0.1.11에 다시 만든 다섯 항목). 이 PR이 더했습니다. 닫힌 구멍에는 그것을 지키는 적합성 사례의 이름을 붙여 찍습니다

앞의 두 기록의 출력은 각 단위가 조각에 적은 표와 같았습니다. 결함 76개의 목록(`S/defects`)은 보고서에 없어서 비율은 다시 재지 못했습니다.

**아직 열린, 수용한 발견의 부분.** 고치지 않았습니다. 어느 것을 0.2.0 전에 닫을지, 어느 것을 P 작업이나 보류로 옮길지는 소유자가 정합니다.

- 발견 4(C-20 증거의 "남은 거짓 통과"): 처음부터 전부 `ignored`에 가깝게 쓴 진술(w0)을 승인하면 아무것도 하지 않는 구현으로 `audit`이 통과합니다(종료 코드 0). 승인 결속은 승인 뒤의 변경만 막습니다.
- 발견 5(C-20 모델의 "대상 없는 `handled by`·`given`은 오류"): 보고서의 s5인 `handled by NoSuchFeature`, `given Nonexistent.I99`가 여전히 `check`를 통과합니다(종료 코드 0). 기능을 찾는 방법은 PR #21의 남은 질문입니다.
- 발견 6(C-20 비교의 "칸 종류" 연산자): 칸을 `ignored`로 잘못 쓴 결함(G2)은 질문 7개 가운데 결함에 닿는 질문이 없습니다. `ignored` 칸을 바꾸는 연산자가 없습니다. 같은 까닭으로 발견 1의 c1도 질문에 오르지 않습니다.
- 발견 13(C-03의 입력 견고성 "오류의 파일·줄 번호"): 사람용 출력의 `오류:` 줄에는 여전히 줄 번호가 없습니다(`--json`의 `location`에는 있습니다). PR #16의 남은 질문입니다.

**닫힌 구멍과 적합성 사례.** 닫힌 구멍마다 그것을 지키는 사례를 선별 표의 상태 칸에 적었습니다. 하나는 적합성 사례가 없습니다. 감사가 다시 돌리는 `test`의 결과를 꾸미는 구현(발견 7)은 `tests/test_c20_evidence.py`의 `test_implementation_that_exits_cannot_pass_the_audit`가 같은 길(다시 돌릴 때 끝나는 구현의 `tested` 무효)을 지킬 뿐, 적합성 사례로는 남아 있지 않습니다.

**기록.** `tests/c20_finish_experiments.py`를 더하고 `tests/README.md`에 "마무리의 실험 기록" 절을 두었습니다.

## 선별 표: goethe-lang 1

마무리 재실험(`python3 -m tests.c20_compare_experiments`): C-20 비교가 맡은 부분 닫힘. 예시의 `questions`가 질문 8개와 I1의 비활성 주의를 내고 기각한 변이를 기각한 문장과 함께 보임(사례 `c01-demo-5-questions`, `c03-json-demo-5-questions`). c1은 질문 8개 가운데 결함에 닿는 질문 0개로 열림(`ignored` 칸을 바꾸는 연산자가 없음. 규칙은 P-10)

## 선별 표: goethe-lang 2

마무리 재실험(`python3 -m tests.c20_evidence_experiments`): 승인 기록이 있으면 c1과 w0의 승인 뒤 변경이 `audit` 종료 코드 1로 닫힘(사례 `c20-evidence-approval-stale`, `c20-evidence-json-approval-stale`, `c20-evidence-approved`, `c20-evidence-json-approval-syntax`). 기록이 없으면 종료 코드 0과 주의 한 줄(소유자의 결정대로 P-10까지). "약화"의 종료 코드는 13행. A1의 `monitored`를 `assumed`로 바꾼 변경(S/gaming/w1)은 `diff` 종료 코드 1이지만 `assumed`를 더한 것을 여전히 "강화"로 부름

## 선별 표: goethe-lang 3

마무리: 다시 돌릴 실험 없음(과정의 발견, 코드 변경 없음)

## 선별 표: goethe-lang 4

마무리 재실험(`python3 -m tests.c20_evidence_experiments`): 빈 `requires`(미달 9건), 전부 `assumed`(미달 8건), 손으로 쓴 장부와 꾸민 `tested_impl`(미달 8건)이 `audit` 종료 코드 1로 닫힘(사례 `c20-evidence-requires-empty`, `c20-evidence-all-assumed`, `c20-evidence-hand-ledger`와 각 JSON 판). A2는 "신뢰  [증거 없음]"으로 닫힘(사례 `c01-demo-9-audit`). 처음부터 전부 `ignored`에 가깝게 쓴 진술(w0)은 아무것도 하지 않는 구현으로 `audit` 종료 코드 0이라 열림

## 선별 표: goethe-lang 5

마무리 재실험(`python3 -m tests.c20_finish_experiments`): 이름 없는 `handled by`, `given Inventory`, `given PlaceOrder.I9`가 `check` 종료 코드 1로 닫힘(사례 `c20-handled-no-target`, `c20-given-form`, `c20-given-self`, `c20-json-references`). 보고서의 s5(`handled by NoSuchFeature`, `given Nonexistent.I99`)는 여전히 `check` 종료 코드 0이라 열림(기능을 찾는 방법이 PR #21의 남은 질문)

## 선별 표: goethe-lang 6

마무리 재실험(`python3 -m tests.c20_compare_experiments`): G6은 질문 9개 가운데 13행의 칸 질문 1개로 닫힘(사례 `c20-compare-questions-g6`). G2는 질문 7개 가운데 결함에 닿는 질문 0개라 열림(`ignored` 칸을 바꾸는 연산자가 없음)

## 선별 표: goethe-lang 7

마무리 재실험(`python3 -m tests.c20_compare_experiments`): 비교 함수를 바꿔치기하는 구현, 사건 40개 뒤 환불을 잃는 구현, 예외를 내거나 끝나는 구현이 `test` 종료 코드 1, 통과한 것처럼 찍고 끝나는 구현과 전역 카운터로 끝나는 구현이 종료 코드 2로 닫힘(사례 `c20-compare-test-patch`, `c20-compare-test-late-loss`, `c20-compare-test-raises`, `c20-compare-test-dies`, `c20-compare-test-forge`, `c20-compare-json-test-unstable`). 감사가 다시 돌리는 `test`를 꾸미는 구현은 `audit` 종료 코드 1, `tested` 무효로 닫혔지만 적합성 사례가 없음(단위 시험 `test_implementation_that_exits_cannot_pass_the_audit`). 범위 유계성과 관찰 계층은 보류

## 선별 표: goethe-lang 8

마무리 재실험(`python3 -m tests.c20_finish_experiments`): 기점 사건의 오타, 어휘에 없는 상태, 기점이 일어나지 않는 기한이 `check` 종료 코드 1로 닫힘(사례 `c20-within-unknown-event`, `c20-within-unknown-state`, `c20-within-vacuous`, `c20-json-within-vacuous`). 보고서의 `within 1 seconds of OrderRejected(order): order.state is one of Draft`도 종료 코드 1(같은 종류의 사례 `c01-no-timer`). 35초를 3500초로 바꾼 진술은 종료 코드 0(보류한 설계 부분)

## 선별 표: goethe-lang 12

마무리 재실험(`python3 -m tests.c20_compare_experiments`): `drop`이 없는 A1에 사건을 버리는 구현이 `test` 종료 코드 1, `drop`을 지운 `diff`가 동작의 차이, `if broken: dorp`가 `check` 종료 코드 2로 닫힘(사례 `c20-compare-test-no-drop`, `c20-compare-diff-no-drop`, `c20-compare-json-broken-action`). 위임·관할 밖 절의 문구와 가정이 걸러내는 층은 그대로(비교 단위가 P-02의 몫으로 봄)

## 선별 표: goethe-lang 13

마무리 재실험: 카운터 포화(`python3 -m tests.c20_finish_experiments`, 회의실 예약의 `check`가 `주의`. 사례 `c06-booking-check`, `c20-json-saturated`)와 "약화"의 종료 코드(`python3 -m tests.c20_compare_experiments`, I3 삭제와 I5의 `tested` 삭제가 `diff` 종료 코드 1. 사례 `c20-compare-diff-weakened`, `c20-compare-json-diff-weakened`, `c03-json-diff-guarantees`) 닫힘. 입력 견고성은 쉼표 빠진 `requires`, 낱말에 붙은 `--`, 오타 난 예시 사건이 `주의`로 닫힘(사례 `c03-json-lint`), 식 안의 한글 식별자는 그 이름을 짚은 오류(사례 `c03-json-form-errors`). 사람용 출력의 `오류:` 줄에는 여전히 줄 번호가 없어 열림(`--json`의 `location`에는 있음. 사례 `c03-json-parse-error`). 불변식을 항진식으로 바꾼 변경은 여전히 "변경"(보류한 설계 부분)

## 문서: goethe-lang/docs/work/claude-code.md

C-20 마무리에서 낡은 사실을 고쳤다. 작업 내용은 바꾸지 않았다.
  - 머리말에서 물결 3의 진행을 사실에 맞췄다. C-20의 세 단위(PR #20, #21, #27), C-21(PR #19), PG-04(PR #26)가 병합되었고, C-20의 마무리와 C-07이 남았다.
  - §3의 C-20 행의 작업 이름에 세 단위가 병합되고 마무리가 남았다고 적었다. 상태 칸은 그대로 둔다.
  - C-01의 할 일 5와 완료 조건에, PR #30 뒤로는 PR마다 CI가 돌지 않고 작업자가 `scripts/check.sh`로 같은 검사를 로컬에서 돌린다고 덧붙였다.
  - §5.2의 물결 표에서 물결 3, 물결 3 뒤, C-24의 행을 병합된 사실에 맞췄다.
  - §5.6의 묶음 지시 표에, 전환 때 열려 있던 PR들이 묶음 PR #31(goethe-lang 0.1.14, goethe-playground 0.1.8)에 묶였다고 적었다.
