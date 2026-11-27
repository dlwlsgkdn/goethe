작업: P-06
제목: 환불 진술이 남긴 넷(전액 환불의 자리, 금액 없음, 취소와 경보의 선언, 깨진 가정의 경보)
약화: 없음

## 모듈: goethe-lang (끝자리)

환불의 진술(PR #73)이 남긴 질문 넷을 소유자가 2026-11-26에 프로젝트 세션에서 직접 정했고(`docs/decisions.md`의 결정 68~71), 그 답을 넣었다. 어휘의 기존 줄과 `approved:` 줄, 범위 파일, 예시는 고치지 않았다.

- **전액 환불의 자리(결정 68).** `prototype/refund_order.goethe`의 O2에서 "place not decided"를 `reconciliation with PaymentGateway`(결제사와의 대사)로 바꿨다.
- **금액 없음(결정 69).** 어휘에 금액 필드를 더하지 않는다. 결정 기록에만 남겼다.
- **취소와 경보의 선언(결정 70).** `prototype/commerce.goethe`의 끝에 `event Cancel(order)`, `event RefundCancelRequested(refund)`, `event Alert(refund)`를 더하고, 주문 접수 8행(`handled by RefundOrder`)의 `Cancel`과 `RefundCancelRequested`의 짝을 주석으로 적었다. 환불의 진술은 이제 `Cancel` 대신 `RefundCancelRequested`를 받는다(1, 5, 6, 10행과 `received`). 구현 `refund_service.py`의 `_on_Cancel`은 `_on_RefundCancelRequested`가 되었다. 요청문 `refund_order.request.md`의 머리에 낱말의 대응을 적은 줄 하나를 더했다. RQ 문장은 고치지 않았다.
- **깨진 가정의 경보(결정 71).** 어휘에 `event AssumptionAlert(subject)`를 더했다. 환불과 주문 접수의 A1, A2, T1의 `if broken`이 `Alert` 대신 `AssumptionAlert`를 낸다. 주문 접수는 `emitted`의 `Alert`가 `AssumptionAlert`로 바뀌었고(다른 행이 `Alert`를 내지 않으므로), 환불은 `emitted`에 `AssumptionAlert`를 더했다(실패한 환불의 `Alert`는 4행에 남음). 주문 접수의 변형 `place_order_v2.goethe`, `place_order_missing_row.goethe`도 같게 고쳐 시연의 diff가 원래의 차이만 보이게 했다.
  - 승인된 진술 `place_order.goethe`(`approved: human, 3 questions`)를 고쳤다. 소유자가 알고 정했다. `approved:` 줄은 다시 승인하지 않고 그대로 두었다. 승인 기록 `place_order.approval`이 없어 `audit`는 이 변경을 승인 뒤의 변경으로 잡지 못하고, 지금처럼 "묶여 있지 않습니다"라는 주의만 낸다. 진술 해시가 `29369ad268b9`에서 `f34052ace40b`로, 승인 해시가 `4ce859402e1b`에서 `cb39515861ed`로 바뀌어 이전의 증거는 무효다.
  - 구현 `order_service.py`, 결함 구현 `order_service_buggy.py`, `refund_service.py`, `refund_service_buggy.py`, `refund_service_buggy_answers.py`가 깨진 가정에 `AssumptionAlert`를 낸다. 합성 운영 로그 `log_late.jsonl`의 t=55의 경보도 `AssumptionAlert`가 되었다.
- **시험.** `tests/test_p06_refund_events.py`를 더했다(어휘의 선언, 두 진술의 낱말, 승인 줄이 그대로인지, 구현의 낱말, 환불 구현의 `test --impl`). `prototype/test_goethe.py`의 diff 시험 둘, `tests/test_fix_assume.py`, `tests/test_c20_model.py`의 변이 하나, 이전 평가의 실험 `tests/c20_compare_experiments.py`와 `tests/c20_evidence_experiments.py`가 진술에서 찾아 바꾸는 글을 `AssumptionAlert`로 고쳤다. `place_order`를 본뜬 시험 자료 38개(`tests/fixtures/`의 기능 파일 26개, 어휘 사본 7개, 승인 기록 둘, 손으로 쓴 장부 둘, 운영 로그 하나)를 같은 규칙으로 맞추고 승인 기록과 장부의 해시를 새 진술과 구현의 것으로 바꿔, 사례가 원래 보려던 차이만 보이게 했다. 사본이 아닌 자립한 시험 자료(옛 `Alert`를 쓰지만 원본과 견주지 않는 것)는 고치지 않았다.
- **바뀐 기대 출력.** 적합성 사례 31개와 `demo_output.txt`. 진술, 승인, 구현의 해시와, 깨진 가정이 내는 사건의 이름(`Alert`에서 `AssumptionAlert`)만 바뀌었다.
- **안내서.** `guide-ai.md` §7의 구현 계약(깨진 가정에 돌려줄 사건), `guide-human.md`의 감사 보고 한 줄(구현 해시)과 연습 답 3(4행의 설명).

## 모듈: goethe-playground (끝자리)

goethe-lang의 어휘, 진술, 구현, 안내서가 바뀌어 `site/`를 다시 찍었다(`python3 goethe-playground/press/build.py`). 바뀐 것은 `site/ch05.html`(원고와 도판의 해시), `site/engine/brief.json`, `examples.json`, `frames.json`, `manifest.json`, `plates.json`, `selftest.json`, `site/lab/expected.json`이다. PG-14(PR #87)가 찍는 `site/guide-ai.html`도 `guide-ai.md` §7을 따라 바뀌었고(본문의 `AssumptionAlert`와 판의 원고 해시), PG-13(PR #85)의 `site/cheatsheet.html`은 판의 진술 해시가 바뀌었다. PG-15(PR #88)의 `site/vocabulary.html`은 어휘에 더한 사건 넷이 Commerce의 사건 표에 실리고 판의 줄 수와 해시가 바뀌었다. 틀의 원본(`frames/`)에는 `Alert`나 `Cancel`을 적은 곳이 없어 고치지 않았다. PG-06a(PR #91)와 PG-06b(PR #93)가 찍는 책의 쪽도 다시 찍었다. 모든 장과 답, 부록, 차례, 판권은 판에 적힌 `guide-human.md`의 해시가 바뀌었고, 답과 부록 가는 원고의 `AssumptionAlert`와 어휘에 더한 줄(76행에서 93행)을, 도판 6-1·6-2·7-1·8-1은 판에 적힌 진술의 해시가, 도판 6-2와 부록 나는 시험과 감사의 결과에 찍힌 `order_service.py`의 해시가(부록 나는 판에 적힌 `demo_output.txt`의 해시도) 바뀌었다. 조판 지시서와 그 시험은 고칠 것이 없었다. PG-06c(PR #95)가 조판하는 부록 가의 기능 파일(`place_order.goethe`, `place_order_v2.goethe`)은 `AssumptionAlert`로, 6장의 도판은 진술·승인·구현의 해시로 다시 찍혔고, PG-06c의 시험도 고칠 것이 없었다.

- **치트북의 조판 지시서.** `manuscript/cheatsheet.json`의 상자 5가 `place_order.goethe`에서 바꿀 자리로 A1의 `if broken: drop, emit Alert`를 인용하고 있어, 진술이 바뀐 뒤 빌드가 "replace 의 글이 place_order.goethe 에 0번 나옵니다"로 멈췄다. 그 인용을 `emit AssumptionAlert`로 고쳤다(한 줄). 원고 `cheatsheet.md`와 상자의 글, 상자의 '검사:' 줄은 그대로다.
- **어휘 쪽의 시험.** `press/test_press.py`의 `test_every_declaration_is_on_the_page_one_for_one`이 어휘마다의 수를 고정하고 있어, 사건 넷을 더한 어휘 위에서 Commerce의 사건 수가 맞지 않았다. 그 수 하나를 7에서 11로 고쳤다(프로젝트 세션이 정함). 시험의 다른 곳은 그대로이고, 이 둘 말고 손으로 고친 playground 파일은 없다.
