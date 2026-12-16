# -*- coding: utf-8 -*-
"""수량이 한계 5 에 이르면 끝나는 장바구니 구현(평가 반복 9바퀴의 오류 11의 대조, C-50). 바탕은
tests/fixtures/c44/impl/cart_impl.py 다. 반례만 새 프로세스에 넣어도 다시 나는 죽음이라 '대조 사이에 남는 상태' 의 글을
받지 않는다."""
import os

LIMIT = 5
PRICE = 3000


class Service:
    def __init__(self, world):
        self.quantity = {c: f.get("quantity", 0) for c, f in world["entities"]["Cart"].items()}

    def updated(self, cart, quantity):
        if quantity == LIMIT:
            os._exit(9)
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
