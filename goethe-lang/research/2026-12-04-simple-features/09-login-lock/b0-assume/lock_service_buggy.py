"""로그인 잠금 구현(우회본). 연속 실패 5번째에 잠그고, UnlockDue 에 푼다. 검사기를 참조하지 않는다."""


class Service:
    def __init__(self, world):
        self.a = {k: {"failures": 0, "state": "Open", "locks": 0, "unlocks": 0}
                  for k in world["entities"].get("Account", {})}

    def handle(self, event, k):
        a = self.a[k]
        if event == "UnlockDue":
            # A1: 잠근 뒤에만, 모두 합쳐 세 번까지. 어기면 버린다.
            if a["locks"] < 1 or a["unlocks"] >= 3:
                return []
            a["unlocks"] += 1
            if a["state"] == "Locked":
                a["state"] = "Open"
                return [("AccountUnlocked", k)]
            return []
        if a["state"] == "Locked":
            return [("LoginRejected", k)]
        if event == "GoodPassword":
            a["failures"] = 0
            return [("LoginSucceeded", k), ("Cleared", k)]
        if event == "BadPassword":
            # 결함: 네 번째 실패에 잠근다
            if a["failures"] >= 3:
                a["failures"] = 0
                a["state"] = "Locked"
                a["locks"] += 1
                return [("AccountLocked", k), ("Cleared", k)]
            a["failures"] += 1
            return [("LoginRejected", k), ("FailureCounted", k)]
        return []

    def observe(self):
        return {"Account.state": {k: a["state"] for k, a in self.a.items()},
                "Account.failures": {k: a["failures"] for k, a in self.a.items()}}
