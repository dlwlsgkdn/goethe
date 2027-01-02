"""order.goethe 의 맞는 구현. 태그를 글로 돌려준다."""
import json


class Service:
    def __init__(self, world):
        self.carts = world["entities"]["Cart"]
        self.seen = {cart: "Off" for cart in self.carts}
        self.n = {cart: 0 for cart in self.carts}

    def tag(self, cart):
        return self.carts[cart]["tag"]

    def handle(self, event, cart):
        if self.n[cart]:
            return []
        self.seen[cart], self.n[cart] = self.carts[cart]["tag"], 1
        return [("Did", cart, tag, need, self.carts[cart]["at"], {"k": 1, "lv": self.tag(cart)}) for tag, need in self.carts[cart]["lines"]]

    def observe(self):
        return {"Cart.seen": self.seen, "Cart.n": self.n}
