"""C-20 비교(발견 7): 결제 거절을 받으면 예외를 내는 구현. 예전에는 검사기가 Traceback 으로 끝났다.
이제는 그 사건까지의 가장 짧은 시나리오와 함께 불일치로 보고해야 한다."""
from order_service import Service as _Correct


class Service(_Correct):
    def _on_PaymentDeclined(self, oid, o):
        if o["state"] == "AwaitingPayment":
            raise ValueError("결제 거절을 처리하지 못함")
        return super()._on_PaymentDeclined(oid, o)
