# C-43(평가 반복 3바퀴의 멈춤 다)의 시험 자료: prototype/order_service.py 에서 StockReserved 의 수량을 목록 [qty] 로 내보낸다
"""주문 접수 구현. Goethe 진술과 별개로 쓴 평범한 코드이며, goethe.py를 전혀 참조하지 않는다.

검사기가 요구하는 접점은 세 가지뿐이다.
  Service(world)            world = {"stocks": {sku: on_hand}, "orders": {id: [(sku, qty), ...]}}
  handle(event, order_id)   내보낸 사건의 목록을 돌려준다
  observe()                 관찰 가능한 상태를 돌려준다
"""


class Service:
    def __init__(self, world):
        self.on_hand = dict(world["stocks"])
        self.reserved = {sku: 0 for sku in self.on_hand}
        self.orders = {
            oid: {"lines": list(lines), "state": "Draft",
                  "requested": False, "answered": False, "timed_out": False}
            for oid, lines in world["orders"].items()
        }

    def observe(self):
        return {
            "order_state": {oid: o["state"] for oid, o in self.orders.items()},
            "reserved": dict(self.reserved),
        }

    def handle(self, event, order_id):
        return getattr(self, "_on_" + event)(order_id, self.orders[order_id])

    # --- 고객이 보내는 사건 ---

    def _on_Submit(self, oid, o):
        if o["state"] != "Draft":
            return []
        fits = all(self.on_hand[sku] - self.reserved[sku] >= qty for sku, qty in o["lines"])
        if not fits:
            return [("OrderRejected", oid)]
        out = []
        # 예약 사건의 순서는 위임된 결정(D1)이다. 이 구현은 뒤에서부터 예약한다.
        for sku, qty in reversed(o["lines"]):
            self.reserved[sku] += qty
            out.append(("StockReserved", oid, sku, [qty]))
        o["state"] = "AwaitingPayment"
        o["requested"] = True
        out.append(("PaymentRequested", oid))
        return out

    def _on_Cancel(self, oid, o):
        if o["state"] == "Draft":
            o["state"] = "Cancelled"
            return []
        if o["state"] == "AwaitingPayment":
            return self._cancel_and_release(oid, o)
        if o["state"] == "Paid":
            raise NotImplementedError("결제 완료 뒤의 취소는 RefundOrder 기능이 다룬다")
        return []

    # --- 결제사가 보내는 사건 ---

    def _on_PaymentApproved(self, oid, o):
        if not o["requested"] or o["answered"]:
            return [("AssumptionAlert", oid)]
        o["answered"] = True
        if o["state"] == "AwaitingPayment":
            o["state"] = "Paid"
            return [("OrderConfirmed", oid)]
        if o["state"] == "Cancelled":
            # 취소된 뒤에 늦게 도착한 승인: 돈은 나갔으므로 환불을 요청한다.
            return [("RefundRequested", oid)]
        return []

    def _on_PaymentDeclined(self, oid, o):
        if not o["requested"] or o["answered"]:
            return [("AssumptionAlert", oid)]
        o["answered"] = True
        if o["state"] == "AwaitingPayment":
            return self._cancel_and_release(oid, o)
        return []

    # --- 타이머 ---

    def _on_PaymentTimeout(self, oid, o):
        if not o["requested"] or o["timed_out"]:
            return [("AssumptionAlert", oid)]
        o["timed_out"] = True
        if o["state"] == "AwaitingPayment":
            return self._cancel_and_release(oid, o)
        return []

    def _cancel_and_release(self, oid, o):
        out = []
        for sku, qty in o["lines"]:
            self.reserved[sku] -= qty
            out.append(("StockReleased", oid, sku, qty))
        o["state"] = "Cancelled"
        return out
