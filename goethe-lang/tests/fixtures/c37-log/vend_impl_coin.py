# -*- coding: utf-8 -*-
"""받은 coin 의 값을 읽지 않고 늘 500원으로 세는 자판기(vend_impl.py 에서 한 줄을 바꿈). test --impl 이 coin 의
값마다 넣어 보므로 coin: 100 에서 어긋난다."""

PRICE = 1500


class Service:
    def __init__(self, world):
        machines = world["entities"]["Machine"]
        self.state = {m: "Idle" for m in machines}
        self.credit = {m: f.get("credit", 0) for m, f in machines.items()}

    def handle(self, event, machine, **values):
        if event == "Insert":
            total = self.credit[machine] + 500
            if total < PRICE:
                self.state[machine], self.credit[machine] = "Collecting", total
                return []
            self.state[machine], self.credit[machine] = "Idle", 0
            return [("Vended", machine), ("ChangeGiven", machine, {"amount": total - PRICE})]
        if event == "Refund" and self.state[machine] == "Collecting":
            amount = self.credit[machine]
            self.state[machine], self.credit[machine] = "Idle", 0
            return [("ChangeGiven", machine, {"amount": amount})]
        return []

    def observe(self):
        return {"Machine.state": dict(self.state), "Machine.credit": dict(self.credit)}
