# -*- coding: utf-8 -*-
"""tests/fixtures/c44/impl/cart_impl.py 에, 띄울 때 setsid 한 자식(새 세션)을 하나 남기는 것을 더했다(C-52의 독립 검토).
자식은 구현의 표준 오류를 물려받아 40초 동안 쥔다. 구현의 답은 맞으므로 test 는 통과한다. 자식의 명령줄 끝에 환경 변수
C52_MARK 의 값을 붙여 시험이 /proc 에서 찾아 끝낸다."""
import os
import subprocess
import sys

LIMIT = 5
PRICE = 3000


class Service:
    def __init__(self, world):
        subprocess.Popen([sys.executable, "-c", "import time; time.sleep(40)", os.environ.get("C52_MARK", "c52")],
                         start_new_session=True)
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
