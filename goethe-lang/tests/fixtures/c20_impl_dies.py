"""C-20 비교(발견 7): 늦은 승인을 받으면 프로세스를 끝내는 구현. 예전에는 검사기도 함께 끝났다(종료 코드 3,
출력이 머리에서 끊김). 이제는 그 사건까지의 가장 짧은 시나리오와 함께 불일치로 보고해야 한다."""
import os

from order_service import Service as _Correct


class Service(_Correct):
    def _on_PaymentApproved(self, oid, o):
        if o["state"] == "Cancelled":
            os._exit(3)
        return super()._on_PaymentApproved(oid, o)
