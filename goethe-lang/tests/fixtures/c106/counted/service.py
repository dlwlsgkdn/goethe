# -*- coding: utf-8 -*-
"""loose.goethe 와 tick.goethe 의 맞는 구현: 손님에게서 받은 Cancel 만 세고, 스스로 내보낸 Cancel 은 세지 않는다."""


class Service:
    def __init__(self, world):
        orders = world["entities"]["Order"]
        self.state = {o: "Open" for o in orders}
        self.paid = {o: False for o in orders}
        self.cancels = {o: 0 for o in orders}

    def handle(self, event, order, /, **values):
        if event == "Cancel":
            if not self.paid[order] or self.cancels[order] >= 1:
                return [("Odd", order)]
            self.cancels[order] += 1
            if self.state[order] == "Paid":
                self.state[order] = "Void"
            return []
        if event == "Pay":
            self.paid[order] = True
            if self.state[order] == "Open":
                self.state[order] = "Paid"
            return []
        if self.state[order] != "Paid":
            return []
        self.state[order] = "Void"
        return [("Cancel", order)]

    def observe(self):
        return {"Order.state": dict(self.state)}
