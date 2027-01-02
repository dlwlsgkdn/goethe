"""order.goethe 의 맞는 구현. 돌려주는 값과 상태를 시험이 바꾼다."""
LINE, SHELF, REST, SEEN = ("Large", 2), "7", {"k": 1}, 2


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
