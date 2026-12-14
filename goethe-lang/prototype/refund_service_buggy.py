"""버그가 하나 있는 환불 구현. 시간 초과로 실패한 환불에 늦게 도착한 승인을 그냥 무시한다.

코드만 읽어서는 자연스러워 보이는 종류의 버그다. "이미 실패로 끝난 환불이니 할 일이 없다."
"""

from refund_service import Service as _Correct


class Service(_Correct):
    def _on_RefundApproved(self, rid, r):
        if not self._answer_allowed(r):
            return [("RefundAssumptionAlert", rid)]
        r["answers"] += 1
        if r["state"] == "AwaitingRefund":
            r["state"] = "Refunded"
            return [("RefundCompleted", rid)]
        return []          # 버그: RefundFailed 상태에서 늦은 승인을 완료로 돌리지 않는다
