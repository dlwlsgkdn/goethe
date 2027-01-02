# -*- coding: utf-8 -*-
"""pick.goethe 의 맞는 구현(Python 클래스). ALERT 는 A1 이 깨졌을 때 내보내는 Listed 의 꼴이다. 시험이 바꾼다."""


class Service:
    def __init__(self, world):
        self.world = world["entities"]
        self.state = {c: "Open" for c in self.world["Cart"]}
        self.checked, self.again = set(), set()

    def handle(self, event, cart, /, **values):
        mine = self.world["Cart"][cart]
        if event == "Again":
            if cart not in self.checked or cart in self.again:
                return [("Listed", cart)]       # ALERT
            self.again.add(cart)
            return []
        self.checked.add(cart)
        if self.state[cart] == "Shut" or self.world["Shelf"][mine["shelf"]]["used"] < 1:
            return []
        self.state[cart] = "Shut"
        return [("Picked", cart, mine["fav"])]

    def observe(self):
        return {"Cart.state": dict(self.state)}
