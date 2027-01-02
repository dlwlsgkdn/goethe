"""order.goethe 의 구현. looks.py 는 태그를 Enum 의 값으로, names.py 는 글의 하위 타입인 Enum 의 값으로 돌려준다. 둘 다 찍은 글은 태그와 같다."""
from enum import Enum


class Tag(str, Enum):
    YES, NO, NONE, NAN, SEVEN = "true", "null", "None", "NaN", "7"

    def __repr__(self):
        return self.value


class Service:
    def __init__(self, world):
        self.carts = world["entities"]["Cart"]
        self.seen = {cart: "Off" for cart in self.carts}
        self.n = {cart: 0 for cart in self.carts}

    def handle(self, event, cart):
        if self.n[cart]:
            return []
        self.seen[cart], self.n[cart] = self.carts[cart]["tag"], 1
        return [("Did", cart, tag, need, self.carts[cart]["at"], {"k": 1, "lv": Tag(self.carts[cart]["tag"])}) for tag, need in self.carts[cart]["lines"]]

    def observe(self):
        return {"Cart.seen": self.seen, "Cart.n": self.n}
