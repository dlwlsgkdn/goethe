"""버그가 하나 있는 환불 구현. 결제사의 답을 승인과 거절에서 따로 센다.

그래서 거절 뒤에 온 승인을 가정 A1을 깬 사건으로 버리지 않고, 실패한 환불을 완료로 돌린다.
"승인은 아직 한 번도 오지 않았다"는 읽기로는 자연스러워 보이는 버그다.
"""

from refund_service import Service as _Correct


class Service(_Correct):
    def __init__(self, world):
        super().__init__(world)
        for r in self.refunds.values():
            r["approvals"] = 0
            r["declines"] = 0

    def _on_RefundApproved(self, rid, r):
        if not r["submitted"] or r["approvals"] >= 1:   # 버그: 거절을 세지 않는다
            return [("RefundAssumptionAlert", rid)]
        r["approvals"] += 1
        if r["state"] in ("AwaitingRefund", "RefundFailed"):
            r["state"] = "Refunded"
            return [("RefundCompleted", rid)]
        return []

    def _on_RefundDeclined(self, rid, r):
        if not r["submitted"] or r["declines"] >= 1:    # 버그: 승인을 세지 않는다
            return [("RefundAssumptionAlert", rid)]
        r["declines"] += 1
        if r["state"] == "AwaitingRefund":
            r["state"] = "RefundFailed"
            return [("Alert", rid)]
        return []
