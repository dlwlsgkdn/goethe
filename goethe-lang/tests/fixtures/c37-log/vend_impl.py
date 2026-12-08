# -*- coding: utf-8 -*-
"""자판기(vend_table.goethe)의 구현. 받은 사건의 값은 이름 붙은 인자로 오고(handle(사건, 인스턴스, coin=…)),
값을 싣는 사건은 끝에 {이름: 값} 사전을 붙여 돌려준다(guide-ai.md §7, C-37 마)."""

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
            return [("Vended", machine), ("ChangeGiven", machine, {"amount": total - PRICE})]
        if event == "Refund" and self.state[machine] == "Collecting":
            amount = self.credit[machine]
            self.state[machine], self.credit[machine] = "Idle", 0
            return [("ChangeGiven", machine, {"amount": amount})]
        return []

    def observe(self):
        return {"Machine.state": dict(self.state), "Machine.credit": dict(self.credit)}
