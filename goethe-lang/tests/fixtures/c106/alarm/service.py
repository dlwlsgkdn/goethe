"""경보 Oh 에 항목과 값을 모두 싣는 구현. ITEM 과 K 를 시험이 바꾼다."""
ITEM, K = ("a", 1), 1


class Service:
    def __init__(self, world):
        self.went, self.fixed = set(), set()

    def handle(self, event, cart):
        if event == "Go":
            self.went.add(cart)
            return [("Did", cart, {"k": 1})]
        if cart not in self.went or cart in self.fixed:
            return [("Oh", cart, *ITEM, {"k": K})]
        self.fixed.add(cart)
        return []

    def observe(self):
        return {}
