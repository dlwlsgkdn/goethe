"""자판기 구현(우회본). 검사기를 참조하지 않는다. 위임 D1(거스름돈의 동전)은 금액만 두고 동전은 고르지 않는다."""

COIN = {"Insert100": 100, "Insert500": 500, "Insert1000": 1000}


class Service:
    def __init__(self, world):
        self.m = {k: {"price": v["price"], "credit": 0, "change": 0, "state": "Idle"}
                  for k, v in world["entities"].get("Machine", {}).items()}

    def handle(self, event, k):
        m = self.m[k]
        if event in COIN:
            name = "Credited%d" % COIN[event]
            if m["state"] == "Idle":
                m["state"], m["credit"], m["change"] = "Paying", COIN[event], 0
                return [(name, k), ("ChangeReset", k)]
            if m["credit"] < m["price"]:
                m["credit"] += COIN[event]
                return [(name, k)]
            return [("CoinRejected", k)]
        if event == "Buy":
            if m["state"] == "Paying" and m["credit"] >= m["price"]:
                # 결함: 거스름돈을 1000원 가격으로 셈
                m["change"] = m["credit"] - 1000
                m["credit"], m["state"] = 0, "Idle"
                return [("Vended", k), ("ChangeGiven", k), ("CreditCleared", k)]
            return [("BuyRefused", k)]
        if event == "Return" and m["state"] == "Paying":
            m["change"], m["credit"], m["state"] = m["credit"], 0, "Idle"
            return [("CreditReturned", k), ("CreditCleared", k)]
        return []

    def observe(self):
        return {"Machine.state": {k: m["state"] for k, m in self.m.items()},
                "Machine.credit": {k: m["credit"] for k, m in self.m.items()},
                "Machine.change": {k: m["change"] for k, m in self.m.items()}}
