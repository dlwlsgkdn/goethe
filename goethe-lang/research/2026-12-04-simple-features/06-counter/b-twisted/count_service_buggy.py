"""카운터 구현(우회본). 검사기를 참조하지 않는다."""


class Service:
    def __init__(self, world):
        self.c = {k: {"limit": v["limit"], "value": 0} for k, v in world["entities"].get("Counter", {}).items()}

    def handle(self, event, k):
        c = self.c[k]
        if event == "Increment":
            if c["value"] < c["limit"]:
                c["value"] += 1
                return [("Incremented", k)]
            return [("IncrementRefused", k)]
        if event == "Decrement":
            if c["value"] >= 0:   # 결함: 0에서도 줄인다
                c["value"] -= 1
                return [("Decremented", k)]
            return [("DecrementRefused", k)]
        return []

    def observe(self):
        return {"Counter.state": {k: "Active" for k in self.c},
                "Counter.value": {k: c["value"] for k, c in self.c.items()}}
