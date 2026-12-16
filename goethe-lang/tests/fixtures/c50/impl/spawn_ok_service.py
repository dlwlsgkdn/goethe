# -*- coding: utf-8 -*-
"""불러올 때 자식 프로세스를 띄우고 대조는 바르게 끝내는 장바구니 구현(평가 반복 9바퀴의 오류 11, C-50의 독립 검토). 대조가
제대로 끝난 뒤에도 자식이 남지 않는지 본다. 자식의 명령줄 끝에 환경 변수 C50_MARK 의 값을 붙여 시험이 /proc 에서 찾게
한다. 바탕은 tests/fixtures/c44/impl/cart_impl.py 다."""
import os
import subprocess
import sys

subprocess.Popen([sys.executable, "-c", "import time; time.sleep(600)", os.environ.get("C50_MARK", "c50")])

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
