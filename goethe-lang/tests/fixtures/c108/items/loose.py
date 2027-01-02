"""pack.goethe 의 틀린 구현. 항목의 수를 True 와 2.0 으로 돌려준다."""
NEED, K = {"a": True, "b": 2.0}, 1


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
