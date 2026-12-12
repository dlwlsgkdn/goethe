"""환불 구현. Goethe 진술(refund_order.goethe)과 별개로 쓴 평범한 코드이며, goethe.py를 참조하지 않는다.

검사기가 요구하는 접점은 세 가지뿐이다.
  Service(world)             world["entities"] = {"Refund": {"r1": {"order": "o1"}}, "Stock": {...}, ...}
  handle(event, refund_id)   내보낸 사건의 목록을 돌려준다
  observe()                  관찰 가능한 상태(Refund.state, Stock.reserved)를 돌려준다
"""


class Service:
    def __init__(self, world):
        entities = world["entities"]
        # 환불은 재고를 건드리지 않는다. 예약 수는 범위에 적힌 값 그대로 보여 준다.
        self.reserved = {sku: s.get("reserved", 0) for sku, s in entities.get("Stock", {}).items()}
        self.refunds = {
            rid: {
                "state": "NotRequested",
                # 결제사에 보내는 환불 요청의 멱등 키. 위임된 결정(D1)이다.
                # 이 구현은 주문 하나에 키 하나로, 주문의 이름을 그대로 키로 쓴다.
                # 재시도는 결제사 쪽 일이라 이 구현은 요청을 한 번만 보낸다.
                "idempotency_key": r["order"],
                "submitted": False,
                "answers": 0,      # RefundApproved 와 RefundDeclined 를 합친 수 (A1)
                "timeouts": 0,     # RefundTimeout 의 수 (T1)
            }
            for rid, r in entities.get("Refund", {}).items()
        }

    def observe(self):
        return {
            "Refund.state": {rid: r["state"] for rid, r in self.refunds.items()},
            "Stock.reserved": dict(self.reserved),
        }

    def handle(self, event, refund_id):
        return getattr(self, "_on_" + event)(refund_id, self.refunds[refund_id])

    # --- 주문 쪽에서 오는 사건 ---

    def _on_RefundCancelRequested(self, rid, r):
        # 결제된 주문의 취소가 이 환불 자리에 온 것이다(주문 접수 8행의 Cancel 과 짝).
        if r["state"] == "NotRequested":
            r["state"] = "AwaitingRefund"
            r["submitted"] = True
            return [("RefundSubmitted", rid)]
        # 이미 요청했거나 끝난 환불의 취소는 무시한다(요청을 다시 보내지 않는다).
        return []

    # --- 결제사가 보내는 사건 ---

    def _on_RefundApproved(self, rid, r):
        if not self._answer_allowed(r):
            return [("RefundAssumptionAlert", rid)]
        r["answers"] += 1
        if r["state"] in ("AwaitingRefund", "RefundFailed"):
            # 시간 초과로 실패한 뒤에 늦게 온 승인도 돈은 돌려준 것이므로 완료로 본다.
            r["state"] = "Refunded"
            return [("RefundCompleted", rid)]
        return []

    def _on_RefundDeclined(self, rid, r):
        if not self._answer_allowed(r):
            return [("RefundAssumptionAlert", rid)]
        r["answers"] += 1
        if r["state"] == "AwaitingRefund":
            r["state"] = "RefundFailed"
            return [("Alert", rid)]
        return []

    # --- 타이머 ---

    def _on_RefundTimeout(self, rid, r):
        if not r["submitted"] or r["timeouts"] >= 1:
            return [("RefundAssumptionAlert", rid)]
        r["timeouts"] += 1
        if r["state"] == "AwaitingRefund":
            r["state"] = "RefundFailed"
            return [("Alert", rid)]
        return []

    @staticmethod
    def _answer_allowed(r):
        # 결제사의 답은 요청 뒤에만, 승인과 거절을 합쳐 한 번만 온다. 어기면 버리고 RefundAssumptionAlert 로 알린다.
        return r["submitted"] and r["answers"] < 1
