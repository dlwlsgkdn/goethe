"""등의 구현: 범위가 연 값(0, 3, 9)에서는 진술 Gap 과 같다."""


class Service:
    def __init__(self, world):
        self.s = {i: "Dim" for i in world["entities"]["Lamp"]}

    def observe(self):
        return {"Lamp.state": self.s}

    def handle(self, event, i, /, got):
        if self.s[i] == "Dim" and got <= 3:
            self.s[i] = "Lit"
        return []
