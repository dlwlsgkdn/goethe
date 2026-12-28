import service


class Service(service.Service):
    """환불을 보내면서 주문까지 취소로 바꾼다. 어휘의 Order.state 에는 (changes) 가 없지만 state 줄에 있으므로 불일치다(결정 429)."""

    def handle(self, event, refund):
        self.orders = dict.fromkeys(self.orders, "Cancelled")
        return super().handle(event, refund)
