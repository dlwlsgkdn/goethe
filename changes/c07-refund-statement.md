작업: C-07
제목: 환불(RefundOrder)의 진술
약화: 없음

## 모듈: goethe-lang (끝자리)

C-07의 진술 세션 가운데 환불의 몫입니다. 확정된 요청문 `prototype/refund_order.request.md`, 예시 어휘 `prototype/commerce.goethe`, 범위 `prototype/refund.world`만 보고 `guide-ai.md` §3의 순서대로 기능 파일 `prototype/refund_order.goethe`(66줄)를 새로 썼습니다. 진술은 `unapproved`이고 `examples`는 두지 않았습니다. 승인은 P-10의 몫입니다. 구현과 결함 구현은 이 PR이 병합된 뒤 다른 세션이 씁니다. 도서 대출(`LendBook`)의 진술은 다른 세션의 몫이라 이 PR에 들지 않습니다. C-07은 두 기능의 진술과 구현이 모두 끝나야 완료이므로 상태는 바꾸지 않습니다.

- **생애 주기.** 대상은 `Refund.state`(NotRequested, AwaitingRefund, Refunded, RefundFailed)이고, 받는 사건은 `Cancel`, `RefundApproved`, `RefundDeclined`, `RefundTimeout`, 내보내는 사건은 `RefundSubmitted`, `RefundCompleted`, `Alert`입니다. 4상태 × 4사건 = 16칸을 11행으로 채웠습니다. 주문 접수 8행(`Paid`, `Cancel`, `handled by RefundOrder`)이 넘긴 취소는 이 기능의 1행이 받습니다. 주문 접수 11행의 `RefundRequested`는 요청문대로 받지 않습니다.
- **가정과 타이머.** A1(결제사의 답은 요청 뒤에 한 번만), A2(`opaque`: 결제사는 같은 멱등 키로 두 번 돌려주지 않음, RQ10), T1(시간 초과는 요청 뒤에 한 번만).
- **불변식과 기한.** I1~I7이 내보내는 사건 셋과 결제사의 답을 지킵니다(요청은 한 번만, 요청한 환불만 NotRequested를 떠남, 고객 알림은 Refunded와 정확히 함께, 실패에는 경보, 경보는 한 번까지, 고객 알림의 수는 승인의 수와 같음, 거절이 왔으면 RefundFailed). L1은 요청 뒤 60초 안에 Refunded나 RefundFailed입니다(RQ9). 불변식은 이 언어의 다른 보증처럼 가정과 타이머가 지켜지는 동안의 것이라, A1이나 T1이 깨져 `if broken`이 내는 경보는 I5의 한 번에 더해집니다(PR 본문의 남은 질문에 적었습니다).
- **위임과 관할 밖.** D1(결제사 쪽 저장과 재시도는 자유, 주문마다 멱등 키 하나, RQ4), O1(성능과 비용), O2(전액 환불, RQ2: 어휘에 금액이 없음), O3(주문의 상태는 Paid 그대로, RQ11: 이 기능은 Order.state를 관찰하지 않음).
- **검사.** `check refund_order.goethe --world refund.world`는 처음 쓴 판에서 고치지 않고 통과했습니다(상태 64개, 전이 240개). 처음 판은 I1~I5만 두어, 승인이나 거절을 무시하는 변이를 다른 행이 공허해지는 것으로만 기각했고 요청문 RQ8이 정한 9행을 질문으로 남겼습니다. 독립 검토가 이것을 찾아 요청문 RQ5·RQ6·RQ8에서 나오는 I6, I7을 더했고, 이 판도 처음에 `check`를 통과했습니다. `questions`는 변이 31개에서 사람이 답할 질문을 남기지 않았습니다(0개). `audit`는 구현과 운영 로그가 아직 없어 요구 증거 미달 10건과 미승인으로 실패합니다.
- **정하지 못해 질문으로 올린 칸.** 8행(승인 뒤에 온 시간 초과)과 11행(거절 뒤에 온 시간 초과)은 요청이 말하지 않아 `ignored`로 쓰고 질문에 올렸습니다. A1, A2, T1의 `if broken`(경보를 냄)과 O2의 다루는 곳도 질문에 올렸습니다. 그 밖에 확인할 해석 셋(고객 알림을 `RefundCompleted`로 읽은 것, `Cancel`의 인자를 환불 자리로 둔 것, RQ11(주문은 Paid 그대로)을 관할 밖 O3에 둔 것)을 질문에 올렸습니다. 질문과 권고안은 PR 본문의 "남은 질문"에 있습니다.

## 모듈: goethe-playground (끝자리)

goethe-lang의 C-07(환불의 진술)에 맞춰 `site/`를 다시 찍었습니다(`python3 goethe-playground/press/build.py`, `goethe-lang/docs/work/claude-code.md` §5.3). playground의 원본(`press/`, `static/`, `frames/`)은 고치지 않았습니다.

- **예시 파일**(`site/engine/examples.json`): 새 예시 `refund_order.goethe`가 들어갔습니다.
- **목록**(`site/engine/manifest.json`): 예시 파일 목록(12개에서 13개)과 해시가 바뀌었습니다.
- **실험 페이지의 기대 출력**(`site/lab/expected.json`): 예시 묶음의 해시만 바뀌었습니다. 시연의 출력은 그대로입니다.
