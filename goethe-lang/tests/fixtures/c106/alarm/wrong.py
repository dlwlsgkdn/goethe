"""경보 Oh 에 항목과 값을 모두 싣는 구현. 항목의 필드 need 가 그 타입의 값이 아니다."""
ITEM, K = ("a", 99), 1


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
