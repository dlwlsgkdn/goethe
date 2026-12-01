작업: C-32
제목: 주문 접수의 승인 기록 `place_order.approval`
약화: 없음
상태: C-32 완료

## 모듈: goethe-lang (끝자리)

주문 접수의 진술 `prototype/place_order.goethe` 옆에 승인 기록 `prototype/place_order.approval`을 두었습니다(`docs/decisions.md`의 결정 93. 소유자가 2026-12-01에 그 진술을 다시 승인하고 기록을 남기기로 정함). 꼴은 언어 안내서 13장의 `share_basket.approval`과 같습니다(머리 주석 한 줄과 `approved by:`, `date:`, `questions:`, `hash:`). `hash:`는 기록 없이 돌린 `audit`이 내던 지금의 승인 해시 `cb39515861ed`, `date:`는 결정 93의 날짜 2026-12-01, `questions:`는 진술의 `approved: human, 3 questions`의 3입니다. 이제 `audit place_order.goethe`는 "승인이 기록 파일 place_order.approval 에 묶여 있지 않습니다"라는 주의를 찍지 않고, 승인 뒤에 진술·어휘·범위가 바뀌면 실패합니다.

- 마지막으로 승인된 판(초기 커밋 `08f2c08`부터 결정 71을 넣은 `7a56e00` 바로 앞까지 그대로인 `place_order.goethe`)과 지금 판의 `diff`(이 판의 검사기)는 `if broken`과 `emitted`의 `Alert` → `AssumptionAlert`(A1, A2, T1, observes)와 그로 인한 시나리오 둘의 내보내는 사건뿐입니다. C-31의 표준형 다시 쓰기는 이 진술을 바꾸지 않았습니다(`within 35 seconds`는 처음부터 표준형). 진술 해시는 `f34052ace40b`입니다.
- 승인 기록을 이 작업이 쓴 것은 결정 93이 맡긴 것이고, `docs/guide-ai.md` §2의 표와 §8의 금지된 수리 `write-approval`은 그대로입니다. `approved:` 줄, 진술, 어휘, 범위는 고치지 않았습니다.
- 바뀐 기대 출력: `prototype/demo_output.txt`의 9단계(감사)와 적합성 사례 열하나(`c01-audit-unmet`, `c01-demo-9-audit`, `c03-json-audit-unmet`, `c03-json-demo-9-audit`, `c03-json-tested-void`, `c20-evidence-hand-ledger`, `c20-evidence-json-hand-ledger`, `c20-evidence-json-monitor-violated`, `c20-evidence-json-tested-no-walks`, `c20-evidence-monitor-violated`, `c20-evidence-tested-no-walks`)에서 그 주의 한 줄(JSON에서는 `approval-unbound` 진단과 `unbound`, 주의의 수 하나)이 빠지고 `approval_record`가 `exists: true`, `bound: true`가 되었습니다. 그 밖의 줄과 종료 코드는 그대로여서 사례가 보려던 것(요구 증거 미달, 위반을 본 로그, 손으로 쓴 장부, 걷지 않은 `test`, 무효인 `tested`)은 그대로입니다. 다른 기능의 승인 기록을 쓰는 사례는 바뀌지 않았습니다.
- 시험: `tests/test_c20_evidence.py`의 `test_unbound_approval_is_only_a_warning`이 작업 폴더의 사본에서 `place_order.approval`을 치우고 돌아, 기록이 없는 승인이 주의만 찍는다는 원래 뜻을 그대로 봅니다. 기록이 있는 경우는 같은 파일의 다른 시험이 제 기록을 써서 봅니다.
- 이전 평가의 실험 `tests/c20_evidence_experiments.py`는 실험마다 예시 폴더를 복사할 때 `place_order.approval`을 빼, 기록이 없는 승인에서 시작하는 실험(4-w0, 2-change 따위)이 원래 뜻대로 돕니다(기록이 있는 실험은 `bind()`가 기록을 씁니다). 그 출력은 `main`과 같습니다(임시 폴더 이름을 뺀 비교). `tests/c20_finish_experiments.py`와 `tests/c20_compare_experiments.py`의 출력도 `main`과 같아 고치지 않았습니다.
- `README.md`의 "지금 되지 않는 것"의 승인 항목: 예시 가운데 주문 접수에는 소유자가 다시 승인한 기록이 있고, 그것을 고친 변형(`place_order_v2.goethe`, `place_order_missing_row.goethe`)에는 기록이 없어 주의를 찍는다고 고쳤습니다.

## 모듈: goethe-playground (끝자리)

`site/`를 다시 찍었습니다(goethe-lang의 C-32. 주문 접수의 승인 기록 `place_order.approval`). 빌드가 PG-19 뒤로 승인 기록도 예시 파일로 실어, 감사의 출력에서 "승인이 기록 파일 place_order.approval 에 묶여 있지 않습니다"라는 주의 한 줄이 빠졌습니다.

- 바뀐 파일: `ch06.html`(도판 6-2, 6-3의 교정지와 판정 줄에서 주의 1이 빠짐), `appendix-b.html`(데모의 9단계와 기대 출력의 해시), `engine/examples.json`과 `engine/manifest.json`(예시 파일에 `place_order.approval`이 들고 해시가 바뀜), `engine/plates.json`, `engine/selftest.json`, `lab/expected.json`(같은 주의가 빠진 출력과 해시). 빌드와 시험의 코드는 고치지 않았습니다.
