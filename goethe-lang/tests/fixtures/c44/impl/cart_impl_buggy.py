# -*- coding: utf-8 -*-
"""cart_impl.py 에 버그 하나: 5개를 넘는 담기를 거절하지 않고 5개로 자른다(C-44, 예제 20의 test --impl 대조)."""
from cart_impl import Service as Right


class Service(Right):
    def handle(self, event, cart, **values):
        if event == "Add" and self.quantity[cart] + values["amount"] > 5:
            return self.updated(cart, 5)
        return super().handle(event, cart, **values)
