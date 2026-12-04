"""비밀번호 규칙 검증 구현(우회본). 글자열은 받지 못하고 범위가 센 수만 받는다. 검사기를 참조하지 않는다."""


class Service:
    def __init__(self, world):
        self.acc = {k: dict(v, state="Draft") for k, v in world["entities"].get("Account", {}).items()}

    def _ok(self, a):
        # 결함: 꼭 12자를 거절함
        return a["length"] > 12 and a["digits"] >= 1 and a["uppers"] >= 1 and a["spaces"] == 0

    def handle(self, event, k):
        a = self.acc[k]
        if event == "Submit" and a["state"] == "Draft":
            if self._ok(a):
                a["state"] = "Accepted"
                return [("PasswordAccepted", k)]
            a["state"] = "Rejected"
            return [("PasswordRejected", k)]
        return []

    def observe(self):
        return {"Account.state": {k: a["state"] for k, a in self.acc.items()}}
