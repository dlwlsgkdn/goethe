작업: C-07
제목: 환불(RefundOrder)의 구현과 결함 구현 둘
약화: 없음

## 모듈: goethe-lang (끝자리)

C-07의 구현 세션 가운데 환불의 몫이다. 진술 `prototype/refund_order.goethe`(unapproved), 어휘 `commerce.goethe`, 범위 `refund.world`만 보고 구현과 결함 구현을 `prototype/`에 더했다. 진술, 어휘, 범위는 고치지 않았고 승인도 하지 않았다(P-10의 몫).

- `refund_service.py`: 구현. `Service(world)`, `handle(event, refund_id)`, `observe()`의 접점을 따르고 검사기를 참조하지 않는다. 위임 D1(멱등 키와 재시도)은 주문의 이름을 키로 삼고 요청을 한 번만 보내는 것으로 골랐고, 코드에 주석으로 적었다. `test refund_order.goethe --world refund.world --impl refund_service.py`가 전수 대조 512건과 무작위 120000건을 통과한다.
- `refund_service_buggy.py`: 결함 구현. 시간 초과로 실패한 환불에 늦게 온 승인을 무시한다. 반례 `Cancel(r1) → RefundTimeout(r1) → RefundApproved(r1)`(lifecycle #9)로 잡힌다.
- `refund_service_buggy_answers.py`: 결함 구현. 결제사의 답을 승인과 거절에서 따로 세어, 가정 A1("합쳐 1번")을 깬 답을 버리지 않는다. 반례 `Cancel(r1) → RefundApproved(r1) → RefundDeclined(r1)`(가정 A1 위반으로 처리)로 잡힌다.

C-07은 도서 대출(LendBook)의 진술과 구현까지 끝나야 완료이므로 이 조각은 상태를 바꾸지 않는다.

## 모듈: goethe-playground (끝자리)

`goethe-lang/prototype/`에 환불의 구현 셋이 더해져 `site/`를 다시 찍었다(`site/engine/examples.json`, `manifest.json`, `lab/expected.json`). 손으로 고친 파일은 없다.
