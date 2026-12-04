"""나눗셈 구현(우회본). 몫을 Step 마다 1씩 늘린다. 검사기를 참조하지 않는다."""


class Service:
    def __init__(self, world):
        self.d = {k: {"a": v["a"], "b": v["b"], "quotient": 0, "used": 0, "state": "Ready"}
                  for k, v in world["entities"].get("Division", {}).items()}

    def handle(self, event, k):
        d = self.d[k]
        if event == "Divide" and d["state"] == "Ready":
            if d["b"] == 0:
                d["state"] = "Refused"
                return [("DivisionRefused", k)]
            d["state"] = "Dividing"
            return []
        if event == "Step" and d["state"] == "Dividing":
            if d["a"] - d["used"] > d["b"]:   # 결함: 나머지가 b 와 같으면 멈춤
                d["quotient"] += 1
                d["used"] += d["b"]
                return [("QuotientStep", k), ("Consumed", k)]
            d["state"] = "Done"
            return [("Divided", k)]
        return []

    def observe(self):
        return {"Division.state": {k: d["state"] for k, d in self.d.items()},
                "Division.quotient": {k: d["quotient"] for k, d in self.d.items()},
                "Division.used": {k: d["used"] for k, d in self.d.items()}}
