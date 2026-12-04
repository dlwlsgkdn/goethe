"""섭씨→화씨 구현(우회본). 진술처럼 Step 마다 몫을 1씩 센다. 검사기를 참조하지 않는다.
화씨 × 10 은 320 + q 다(진술의 f10)."""


class Service:
    def __init__(self, world):
        self.r = {k: {"c10": v["c10"], "q": 0, "used": 0, "state": "Ready"}
                  for k, v in world["entities"].get("Reading", {}).items()}

    def handle(self, event, k):
        r = self.r[k]
        if event == "Convert" and r["state"] == "Ready":
            r["state"] = "Converting"
            return []
        if event == "Step" and r["state"] == "Converting":
            # 결함: 반올림하지 않고 버림(2를 더하지 않음)
            if 9 * r["c10"] - r["used"] >= 5:
                r["q"] += 1
                r["used"] += 5
                return [("QStep", k), ("Consumed", k)]
            r["state"] = "Done"
            return [("Converted", k)]
        return []

    def observe(self):
        return {"Reading.state": {k: r["state"] for k, r in self.r.items()},
                "Reading.q": {k: r["q"] for k, r in self.r.items()},
                "Reading.used": {k: r["used"] for k, r in self.r.items()}}
