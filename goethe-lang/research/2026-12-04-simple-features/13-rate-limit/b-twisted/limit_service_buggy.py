"""요청 한도 구현(우회본). 구간마다 받아들인 수를 센다. 검사기를 참조하지 않는다."""


class Service:
    def __init__(self, world):
        self.c = {k: {"limit": v["limit"], "used": 0} for k, v in world["entities"].get("Client", {}).items()}

    def handle(self, event, k):
        c = self.c[k]
        if event == "Request":
            # 결함: 한도보다 하나 더 받는다
            if c["used"] <= c["limit"]:
                c["used"] += 1
                return [("RequestAccepted", k)]
            return [("RequestRejected", k)]
        if event == "MinutePassed":
            c["used"] = 0
            return [("WindowCleared", k)]
        return []

    def observe(self):
        return {"Client.state": {k: "Active" for k in self.c},
                "Client.used": {k: c["used"] for k, c in self.c.items()}}
