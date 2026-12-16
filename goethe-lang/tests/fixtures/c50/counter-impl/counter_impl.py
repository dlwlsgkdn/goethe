class Service:
    def __init__(self, world):
        cs = world["entities"]["Counter"]
        self.value = {c: f.get("value", 0) for c, f in cs.items()}
        self.incremented = {c: 0 for c in cs}

    def handle(self, event, c):
        if event == "Increment":
            if self.value[c] < 4:
                self.value[c] = self.incremented[c] + 1
                self.incremented[c] += 1
                return [("Incremented", c)]
            return [("IncrementRefused", c)]
        if event == "Decrement":
            if self.value[c] >= 1:
                self.value[c] -= 1
                return [("Decremented", c)]
            return [("DecrementRefused", c)]
        return []

    def observe(self):
        return {"Counter.state": {c: "Active" for c in self.value}, "Counter.value": dict(self.value)}
