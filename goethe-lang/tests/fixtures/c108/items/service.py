"""pack.goethe 의 맞는 구현. 항목의 수와 사건의 값을 시험이 바꾼다."""
NEED, K = {"a": 1, "b": 2}, 1


class Service:
    def __init__(self, world):
        self.state = {cart: "Open" for cart in world["entities"]["Cart"]}

    def handle(self, event, cart):
        if self.state[cart] == "Shut":
            return []
        self.state[cart] = "Shut"
        return [("Put", cart, name, need) for name, need in NEED.items()] + [("Say", cart, {"k": K})]

    def observe(self):
        return {"Cart.state": dict(self.state)}
