class Service:
    """늘 500을 더하는 구현. bound 1000 을 넘는 걸음은 진술이 볼 수 없는 곳이다."""

    def __init__(self, world):
        ms = world["entities"]["Machine"]
        self.credit = {m: 0 for m in ms}
        self.state = {m: "Idle" for m in ms}

    def observe(self):
        return {"Machine.state": dict(self.state), "Machine.credit": dict(self.credit)}

    def handle(self, event, mid):
        self.credit[mid] += 500
        self.state[mid] = "Collecting"
        return [("CreditAdded", mid)]
