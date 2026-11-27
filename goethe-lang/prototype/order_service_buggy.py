"""버그가 하나 있는 구현. 취소된 주문에 늦게 도착한 승인을 그냥 무시한다.

코드만 읽어서는 자연스러워 보이는 종류의 버그다. "취소된 주문이니 할 일이 없다."
"""
from order_service import Service as _Correct


class Service(_Correct):
    def _on_PaymentApproved(self, oid, o):
        if not o["requested"] or o["answered"]:
            return [("AssumptionAlert", oid)]
        o["answered"] = True
        if o["state"] == "AwaitingPayment":
            o["state"] = "Paid"
            return [("OrderConfirmed", oid)]
        return []          # 버그: Cancelled 상태에서 환불을 요청하지 않는다
