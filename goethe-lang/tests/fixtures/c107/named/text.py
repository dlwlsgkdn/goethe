"""order.goethe 의 틀린 구현. 항목의 need 를 수가 아니라 글로 돌려준다."""
LINE, SHELF, REST, SEEN = ("Large", "2"), "7", {"k": 1}, 2


class Service:
    def __init__(self, world):
        self.seen = {cart: 0 for cart in world["entities"]["Cart"]}

    def handle(self, event, cart):
        if self.seen[cart]:
            return []
        self.seen[cart] = SEEN
        return [("Did", cart, *LINE, SHELF, REST)]

    def observe(self):
        return {"Cart.seen": dict(self.seen)}
