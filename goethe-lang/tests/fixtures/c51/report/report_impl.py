class Service:
    """C-51 의 시험 자료: 표를 그대로 옮긴 구현. Reported 의 n 은 Incremented 의 실제 횟수다."""

    def __init__(self, world):
        cs = world["entities"]["Counter"]
        self.value = {c: f.get("value", 0) for c, f in cs.items()}
        self.incremented = {c: 0 for c in cs}

    def handle(self, event, c):
        if event == "Increment":
            if self.value[c] < 5:
                self.value[c] += 1
                self.incremented[c] += 1
                return [("Incremented", c)]
            return [("IncrementRefused", c)]
        if event == "Report":
            return [("Reported", c, {"n": self.incremented[c]})]
        return []

    def observe(self):
        return {"Counter.state": {c: "Active" for c in self.value}, "Counter.value": dict(self.value)}
