# -*- coding: utf-8 -*-
"""내보내는 사건의 값을 이름 없이 자리로 싣는 자판기(vend_impl.py 에서 사전 둘을 값으로 바꿈). 값을 싣는
사건은 끝에 {이름: 값} 사전을 붙여야 하므로 첫 ChangeGiven 에서 어긋난다."""

PRICE = 1500


class Service:
    def __init__(self, world):
        machines = world["entities"]["Machine"]
        self.state = {m: "Idle" for m in machines}
        self.credit = {m: f.get("credit", 0) for m, f in machines.items()}

    def handle(self, event, machine, **values):
        if event == "Insert":
            total = self.credit[machine] + values["coin"]
            if total < PRICE:
                self.state[machine], self.credit[machine] = "Collecting", total
                return []
            self.state[machine], self.credit[machine] = "Idle", 0
            return [("Vended", machine), ("ChangeGiven", machine, total - PRICE)]
        if event == "Refund" and self.state[machine] == "Collecting":
            amount = self.credit[machine]
            self.state[machine], self.credit[machine] = "Idle", 0
            return [("ChangeGiven", machine, amount)]
        return []

    def observe(self):
        return {"Machine.state": dict(self.state), "Machine.credit": dict(self.credit)}
