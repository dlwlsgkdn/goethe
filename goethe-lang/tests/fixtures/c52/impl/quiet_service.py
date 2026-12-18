# -*- coding: utf-8 -*-
"""아무것도 하지 않는 구현(C-52의 독립 검토의 경합 시험에서 chatty_host.py 가 띄운다고 치는 것)."""


class Service:
    def __init__(self, world):
        pass

    def handle(self, event, inst, **values):
        return []

    def observe(self):
        return {}
