작업: P-06
제목: P-06의 나머지: 환불과 도서 대출의 요청문, 어휘, 범위 초안(확정 전)과 두 어휘 문법의 비교
약화: 없음
상태: P-06 진행

## 모듈: goethe-lang (끝자리)

프로젝트 세션이 넘긴 P-06의 나머지(할 일 1~3)의 결과를 넣었습니다. 소유자가 2026-11-25에 권장안대로 진행하도록 프로젝트 세션에 맡겼고, 맡긴 범위는 초안과 비교 문서까지입니다. 넣은 것은 모두 소유자가 문장 단위로 확정하기 전의 초안입니다. 검사기, `prototype/`의 어휘·범위·기능 파일, `decisions.md`, 안내서, 어휘 문법 제안은 바꾸지 않았습니다.

- **자리.** 확정 전이므로 예시 자리 `prototype/`이 아니라 `docs/proposals/p06/` 아래에 두었습니다(`p06/README.md`). `prototype/`의 파일은 시연, 적합성 묶음, playground의 사이트가 읽기 때문입니다.
- **두 번째 기능: 환불(`RefundOrder`).** `place_order`가 `handled by RefundOrder`로 넘긴 칸(결제된 주문의 취소)을 받습니다. 요청문 `p06/refund/request.md`(문장 RQ1~RQ12), 예시 어휘 `commerce.goethe`의 끝에 더할 줄의 초안 `p06/refund/commerce-additions.goethe`, 범위 `p06/refund/refund.world`입니다. `Order.state`에 상태를 더하지 않고 환불을 엔티티 `Refund`의 생애 주기(`NotRequested`, `AwaitingRefund`, `Refunded`, `RefundFailed`)로 두었습니다. 요청, 결제사의 승인·거절·시간 초과, 기한(60초, 합성 값)이 들어가고, 금액은 쓰지 않아 전액 환불만 다룹니다.
- **세 번째 기능: 도서 대출(`LendBook`, 권장안).** 요청문 `p06/library/request.md`(문장 LQ1~LQ10), 새 어휘 `p06/library/library.goethe`, 범위 `p06/library/library.world`입니다. 대출, 반납, 연체 타이머, 예약을 대출 자리 `Loan`의 생애 주기 하나로 두었고, 회원의 빌린 수를 사건의 효과로 바꿉니다. 예약은 한 권에 한 사람까지로 줄였습니다.
- **제안 문법본과 비교 문서.** 두 어휘를 어휘 문법 제안의 권장안으로도 써서(`*.proposed.goethe`, `*.proposed.world`, 확정 대상이 아님) 비교 문서 `docs/proposals/vocabulary-grammar-comparison.md`를 만들었습니다. 두 어휘마다 지금 문법본과 제안 문법본을 나란히 두고, 확정할 단위의 수(환불 8과 9, 도서 대출 30과 35), 검사기가 잡는 것과 잡지 못하는 것(실험 23개), 제안 문법본에만 필요했던 구문(환불 둘, 도서 대출 둘)을 적었습니다. is-a는 넣지 않았고, 어휘가 한 종류에만 있는 필드를 요구하지 않아 결정 32를 다시 열 조건에 해당하지 않습니다. 비교 문서는 제안의 채택 여부를 정하지 않습니다(결정 33, 36).
- **지금 검사기로 읽기.** 지금 문법본의 어휘와 범위를 사본에서 검사기의 구문 모듈로 읽고 정의를 평가했습니다(기능 파일 없이). 지금 문법으로 적을 수 없어 비틀거나 뺀 곳(환불 다섯, 도서 대출 아홉)은 비교 문서 §2.3, §3.3에 있습니다. 환불 줄을 사본의 `commerce.goethe`에 붙여도 `place_order`의 `check`와 `questions`의 출력은 글자까지 같았습니다.
- **`docs/work/project-session.md`.** P-06 절에 "결과(나머지의 초안, 2026-11-25)"를 더했습니다. 다른 절은 고치지 않았습니다.

## 문서: goethe-lang/docs/work/project-session.md

P-06: 나머지(할 일 1~3)의 초안을 본문에 적었다. 환불과 도서 대출의 요청문, 어휘, 범위의 초안(확정 전, `docs/proposals/p06/`)과 두 어휘를 지금 문법과 제안 문법본으로 견준 비교 문서(`docs/proposals/vocabulary-grammar-comparison.md`)다. 남은 것은 소유자의 문장 단위 확정, 확정본을 예시 자리에 넣는 PR, P-05의 예시 출처 메모, 장바구니와 주문서의 기능이다.
