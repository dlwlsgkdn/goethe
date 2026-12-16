class Service:
    """C-51 의 독립 검토의 시험 자료: Reported 의 n 은 Report 의 실제 횟수에서 1을 뺀 것이다(표와 같음). 진술은 Report 가
    일곱 번째부터 n 이 Number 의 한계 0~5 를 넘어 다음 상태를 정하지 못하고, 이 구현은 그때부터 n=0 을 낸다."""

    def __init__(self, world):
        cs = world["entities"]["Counter"]
        self.value = {c: f.get("value", 0) for c, f in cs.items()}
        self.incremented = {c: 0 for c in cs}
        self.reports = {c: 0 for c in cs}

    def handle(self, event, c):
        if event == "Increment":
            if self.value[c] < 5:
                self.value[c] += 1
                self.incremented[c] += 1
                return [("Incremented", c)]
            return [("IncrementRefused", c)]
        if event == "Report":
            self.reports[c] += 1
            return [("Reported", c, {"n": self.reports[c] - 1 if self.reports[c] <= 6 else 0})]
        return []

    def observe(self):
        return {"Counter.state": {c: "Active" for c in self.value}, "Counter.value": dict(self.value)}
