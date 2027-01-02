"""경보 셋에 항목과 값을 모두 싣는 구현. 항목의 필드 size 가 그 타입의 값이 아니다."""
LINE, MARK, TAG = ("Huge", 1), ("yes", 1), ("Red", "no")


class Service:
    def __init__(self, world):
        self.went, self.got = set(), {}

    def handle(self, event, cart):
        if event == "Go":
            self.went.add(cart)
            return [("Did", cart, {"k": 1})]
        past = self.got.get((event, cart), 0)
        ok = cart in self.went and past < {"Fix": 1, "Pack": 2}[event]
        if ok or event == "Pack":
            self.got[event, cart] = past + 1
        if ok:
            return []
        if event == "Fix":
            return [("Oh", cart, *LINE, {"top": "Small"})]
        return [("Uh", cart, *MARK, {"ok": "yes"}), ("Eh", cart, *TAG)]

    def observe(self):
        return {}
