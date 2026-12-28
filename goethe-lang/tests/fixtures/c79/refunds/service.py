class Service:
    """환불 보내기(send_refund.goethe)의 구현. 바꾸지 않는 Order.state 도 state 줄에 있으므로 범위의 값 그대로 돌려준다(결정 429)."""

    def __init__(self, world):
        self.orders = {o: f["state"] for o, f in world["entities"]["Order"].items()}
        self.refunds = dict.fromkeys(world["entities"]["Refund"], "New")

    def handle(self, event, refund):
        if self.refunds[refund] == "Done":
            return []
        self.refunds[refund] = "Done"
        return [("Sent", refund)]

    def observe(self):
        return {"Refund.state": self.refunds, "Order.state": self.orders}
