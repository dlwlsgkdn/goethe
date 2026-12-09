# -*- coding: utf-8 -*-
"""장바구니 수량(docs/proposals/goethe-2-examples/basket/cart_quantity.goethe)의 구현(C-44, 예제 20). 받은 사건의 값은
이름 붙은 인자로 오고(handle(사건, 인스턴스, amount=…)), 값을 싣는 사건은 끝에 {이름: 값} 사전을 붙여 돌려준다
(guide-ai.md §7, 결정 194, 195)."""

LIMIT = 5
PRICE = 3000


class Service:
    def __init__(self, world):
        self.quantity = {c: f.get("quantity", 0) for c, f in world["entities"]["Cart"].items()}

    def updated(self, cart, quantity):
        self.quantity[cart] = quantity
        return [("Updated", cart, {"quantity": quantity, "total": quantity * PRICE})]

    def handle(self, event, cart, **values):
        now = self.quantity[cart]
        if event == "Add":
            if now + values["amount"] <= LIMIT:
                return self.updated(cart, now + values["amount"])
            return [("Refused", cart)]
        if event == "Remove":
            if values["amount"] <= now:
                return self.updated(cart, now - values["amount"])
            return [("Refused", cart)]
        if event == "Clear":
            return self.updated(cart, 0)
        return []

    def observe(self):
        return {"Cart.quantity": dict(self.quantity)}
