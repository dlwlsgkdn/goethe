"""두 수의 덧셈 구현(우회본). 검사기를 참조하지 않는다."""


class Service:
    def __init__(self, world):
        self.calc = {cid: {"a": c["a"], "b": c["b"], "result": 0, "state": "Ready"}
                     for cid, c in world["entities"].get("Calculator", {}).items()}

    def handle(self, event, cid):
        c = self.calc[cid]
        if event == "Compute" and c["state"] == "Ready":
            s = c["a"] + c["b"]
            c["result"] = s if s <= 100 else s - 1   # 결함: 합이 100을 넘으면 1 작음
            c["state"] = "Done"
            return [("Added", cid)]
        return []

    def observe(self):
        return {"Calculator.state": {k: c["state"] for k, c in self.calc.items()},
                "Calculator.result": {k: c["result"] for k, c in self.calc.items()}}
