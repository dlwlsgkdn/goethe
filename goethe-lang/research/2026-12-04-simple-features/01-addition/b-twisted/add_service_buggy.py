"""두 수의 덧셈 구현(우회본). 검사기를 참조하지 않는다."""


class Service:
    def __init__(self, world):
        self.calc = {cid: {"a": c["a"], "b": c["b"], "result": 0, "state": "Ready"}
                     for cid, c in world["entities"].get("Calculator", {}).items()}

    def handle(self, event, cid):
        c = self.calc[cid]
        if event == "Compute" and c["state"] == "Ready":
            c["result"] = c["a"] + c["a"]   # 결함: b 대신 a 를 더함
            c["state"] = "Done"
            return [("Added", cid)]
        return []

    def observe(self):
        return {"Calculator.state": {k: c["state"] for k, c in self.calc.items()},
                "Calculator.result": {k: c["result"] for k, c in self.calc.items()}}
