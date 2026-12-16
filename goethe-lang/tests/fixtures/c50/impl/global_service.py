# -*- coding: utf-8 -*-
"""모듈의 전역 변수로 handle 의 부름을 세어 37번째에 끝나는 장바구니 구현(평가 반복 9바퀴의 오류 11, C-50). 바탕은
tests/fixtures/c44/impl/cart_impl.py 다. 대조 사이에 남는 상태 탓에 혼자서는 다시 나지 않는 죽음이다."""
import os

CALLS = [0]

LIMIT = 5
PRICE = 3000


class Service:
    def __init__(self, world):
        self.quantity = {c: f.get("quantity", 0) for c, f in world["entities"]["Cart"].items()}

    def updated(self, cart, quantity):
        self.quantity[cart] = quantity
        return [("Updated", cart, {"quantity": quantity, "total": quantity * PRICE})]

    def handle(self, event, cart, **values):
        CALLS[0] += 1
        if CALLS[0] == 37:
            os._exit(9)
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
