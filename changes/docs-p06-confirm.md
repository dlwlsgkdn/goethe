작업: P-06
제목: 환불과 도서 대출의 요청문, 어휘, 범위의 확정본을 예시 자리에 넣음
약화: 없음
상태: P-06 진행

## 모듈: goethe-lang (끝자리)

프로젝트 세션이 넘긴 P-06의 결과(할 일 3의 확정과 할 일 4)를 넣었습니다. 소유자가 2026-11-25에 프로젝트 세션에서 환불과 도서 대출의 지금 문법본(요청문, 어휘, 범위)을 직접 확정했습니다(`docs/decisions.md`의 결정 64, 65). 초안이 남긴 물음에 소유자가 하나씩 답했고, 나머지 문장은 초안 그대로입니다. 이로써 C-07의 선행 가운데 P-06의 몫(소유자가 확정한 요청문, 어휘, 범위)이 풀렸습니다. P-06에는 P-05의 예시 출처 메모(소유자가 직접 합니다)와 장바구니와 주문서의 기능이 남아 상태는 "진행"입니다. 기능 파일은 쓰지 않았습니다(C-07의 몫).

- **환불(`RefundOrder`, 결정 64).** 요청문 `prototype/refund_order.request.md`, 예시 어휘 `prototype/commerce.goethe`의 끝에 더한 환불의 줄(엔티티 `Refund`, 상태 넷, 사건 다섯), 범위 `prototype/refund.world`입니다. 소유자가 정한 것은 넷입니다. 결제사의 답을 기다리는 동안 다시 온 취소는 무시하고 멱등성을 유지합니다(RQ3에 더함). 실패로 끝난 환불은 고객이 다시 요청할 수 없고, 실패 뒤의 취소는 무시하고 사람이 처리합니다(RQ6에 더함, 시간 초과로 실패한 경우도 같습니다). 주문 접수의 11행(`RefundRequested`)은 받지 않고, 이 기능의 범위는 결제된 주문의 취소뿐입니다(요청문의 "요청" 절에 문장으로 적음). RQ8은 초안 그대로입니다. `commerce.goethe`의 기존 줄은 한 글자도 바꾸지 않았습니다.
- **도서 대출(`LendBook`, 결정 65).** 요청문 `prototype/lend_book.request.md`, 새 어휘 `prototype/library.goethe`, 범위 `prototype/library.world`입니다. 소유자가 정한 것은 둘입니다. 따로 둔 책을 찾으러 온 회원이 한도에 닿아 있거나 연체가 있으면 대출을 거절하고 보관을 잇고, 보관 기한 3일은 늘어나지 않습니다(LQ9에 더함). 같은 회원이 같은 책을 반납한 뒤 다시 빌리는 경우는 범위의 한계로 두고, 작은 범위에서는 회원과 책의 짝마다 한 번의 대출만 다룹니다(요청문의 범위 줄에 문장으로 적음). 어휘와 범위의 줄은 바꾸지 않았습니다.
- **머리의 표시.** 확정본의 "확정 전 초안" 표시는 "소유자가 2026-11-25에 확정"으로 바꿨습니다. 요청문의 "요청이 정하지 않은 것" 절에는 도서 대출의 예약 순서만 남았습니다.
- **`docs/proposals/p06/`.** 지금 문법본 여섯 파일(요청문 둘, 환불의 줄, 어휘 하나, 범위 둘)의 자리에는 확정본을 가리키는 한 줄만 남겼습니다. 둘이 따로 놀지 않게 하려는 것입니다. `p06/README.md`의 상태와 자리를 맞췄습니다. 제안 문법본(`*.proposed.*`)과 비교 문서는 고치지 않았습니다.
- **시험.** `tests/test_p06_confirmed.py`가 확정본이 읽히는 것(환불의 엔티티·상태·사건과 범위, 도서 대출의 엔티티·상태·정의와 범위)과 요청문에 소유자가 정한 문장이 있는 것을 지킵니다. `tests/test_p06_vocabulary.py`의 엔티티 목록에 `Refund`를 더했습니다.
- **`docs/decisions.md`.** 결정 64, 65를 더했습니다(결정 63 뒤). **`docs/work/project-session.md`.** P-06 절에 "결과(확정, 2026-11-25)"를 더했습니다.
- **다시 기록한 기대 출력과 맞춘 시험 자료.** 진술 해시에는 어휘의 글이 들어가므로, `commerce.goethe`에 환불의 줄을 더하자 `audit`의 해시와 예시 어휘를 사본으로 둔 시험 자료가 어긋났습니다. `place_order`의 `check`와 `questions`의 출력은 글자까지 같습니다. 어떻게 할지는 소유자가 2026-11-25에 권장안이 있는 결정을 권장안대로 정하도록 프로젝트 세션에 맡겼고(결정 47), 프로젝트 세션이 PR의 권고안대로 정했습니다. 소유자가 직접 확인한 것은 아닙니다. 조건은 다시 기록한 기대 출력의 차이가 해시 줄뿐이고 판정이나 종료 코드가 바뀌는 사례가 하나도 없는 것이었고, 그렇게 되었습니다.
  - 시험 자료의 어휘 사본 일곱(`tests/fixtures/c20_f13/commerce_comment.goethe`, `commerce_indent.goethe`, `commerce_loose.goethe`, `commerce_renamed.goethe`, `commerce_step.goethe`, `commerce_stock_subject.goethe`, `tests/fixtures/fix_diff/commerce_onhand.goethe`)의 끝에 같은 환불의 줄 14줄을 붙였습니다. 사본이 예시 어휘를 따라가야 `diff` 사례 12개가 제 뜻(특히 `c20-f13-diff-vocab-comment`의 "주석만 바꾸면 동치")을 지킵니다. 이 12개의 기대 출력은 그대로입니다.
  - 옛 해시를 담은 시험 자료 다섯의 해시를 지금 판으로 바꿨습니다. 장부 `tests/fixtures/c03-ledger-no-impl/.goethe-evidence.json`과 `tests/fixtures/c20-ledger-hand/.goethe-evidence.json`의 `spec_hash`(`2a2cf471d5b6` → `29369ad268b9`), 승인 기록 `tests/fixtures/c20_approved.approval`, `c20_changed.approval`, `c20_bad_record.approval`의 `hash`(`68c87e6485d4` → `4ce859402e1b`)입니다. 이것을 하지 않으면 `c03-json-tested-void`, `c20-evidence-approved`, `c20-evidence-hand-ledger`, `c20-evidence-json-hand-ledger`의 판정이 바뀝니다(장부가 다른 판의 것이 되거나 승인 뒤에 바뀐 것이 됨). 뒤의 둘은 판정에 걸리지 않지만 같은 이야기의 자료라 함께 맞췄습니다.
  - 적합성 사례 20개의 `expected_stdout`을 `python3 -m tests.conformance --bless <이름>`으로 다시 기록했습니다. `c01-audit-unmet`, `c01-demo-9-audit`, `c03-json-audit-unmet`, `c03-json-demo-9-audit`, `c03-json-ledger-stale`, `c03-json-tested-void`, `c03-json-unapproved`, `c20-evidence-all-assumed`, `c20-evidence-approval-stale`, `c20-evidence-approved`, `c20-evidence-hand-ledger`, `c20-evidence-json-all-assumed`, `c20-evidence-json-approval-stale`, `c20-evidence-json-hand-ledger`, `c20-evidence-json-monitor-violated`, `c20-evidence-json-requires-empty`, `c20-evidence-json-tested-no-walks`, `c20-evidence-monitor-violated`, `c20-evidence-requires-empty`, `c20-evidence-tested-no-walks`입니다. 20개 모두 줄 수가 같고, 바뀐 줄은 12자리 해시를 가리면 같으며, `expected_code`는 하나도 바뀌지 않았습니다. 옛 해시와 새 해시는 하나씩 짝지어집니다(11쌍).
  - `prototype/demo_output.txt`를 `sh run_demo.sh`로 다시 썼습니다. 바뀐 것은 9번 `audit`의 해시 두 줄(256행, 279행)뿐입니다.

## 모듈: goethe-playground (끝자리)

goethe-lang의 P-06(환불과 도서 대출의 확정본을 예시 자리에 넣음)에 맞춰 `site/`를 다시 찍었습니다(`python3 goethe-playground/press/build.py`, `goethe-lang/docs/work/claude-code.md` §5.3). playground의 원본(`press/`, `static/`, `frames/`)은 고치지 않았습니다.

- **예시 파일**(`site/engine/examples.json`): 새 예시 `library.goethe`, `library.world`, `refund.world`가 들어갔고, `commerce.goethe`의 글이 끝에 환불의 줄을 더한 것으로 바뀌었습니다. 요청문(`*.request.md`)은 예시 파일로 싣지 않습니다.
- **틀의 견본과 자체 검사**(`site/engine/frames.json`, `site/engine/selftest.json`): 견본과 사례가 싣는 `commerce.goethe`의 글만 바뀌었습니다.
- **실험 페이지의 기대 출력**(`site/lab/expected.json`): 9번 `audit`의 해시 두 줄과 예시 묶음의 해시가 바뀌었습니다. 시연(`demo_output.txt`)과 같은 변화입니다.
- **목록**(`site/engine/manifest.json`): 예시 파일 목록(9개에서 12개)과 해시가 바뀌었습니다.

## 문서: goethe-lang/docs/work/project-session.md

P-06: 할 일 3의 확정과 할 일 4의 결과를 본문에 적었다. 소유자가 환불과 도서 대출의 요청문, 어휘, 범위를 직접 확정했고(결정 64, 65), 확정본을 예시 자리 `prototype/`에 넣었다. C-07의 선행 가운데 P-06의 몫이 풀렸다. 남은 것은 P-05의 예시 출처 메모(소유자가 직접 한다)와 장바구니와 주문서의 기능이다.
