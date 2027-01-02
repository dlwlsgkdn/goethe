"""order.goethe 의 틀린 구현. 태그를 읽을 때 JSON 의 낱말을 값으로 바꾼다."""
import json


class Service:
    def __init__(self, world):
        self.carts = world["entities"]["Cart"]
        self.seen = {cart: "Off" for cart in self.carts}
        self.n = {cart: 0 for cart in self.carts}

    def tag(self, cart):
        tag = self.carts[cart]["tag"]
        return {"true": True, "null": None, "7": 7}.get(tag, tag)

    def handle(self, event, cart):
        if self.n[cart]:
            return []
        self.seen[cart], self.n[cart] = self.carts[cart]["tag"], 1
        return [("Did", cart, tag, need, self.carts[cart]["at"], {"k": 1, "lv": self.tag(cart)}) for tag, need in self.carts[cart]["lines"]]

    def observe(self):
        return {"Cart.seen": self.seen, "Cart.n": self.n}
