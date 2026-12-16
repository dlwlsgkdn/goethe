# -*- coding: utf-8 -*-
"""handle 이 자식 프로세스를 띄우고 멈추는 장바구니 구현(평가 반복 9바퀴의 오류 11, C-50). 시간 제한에 걸린 뒤에 자식이
남지 않는지 본다. 자식의 명령줄 끝에 환경 변수 C50_MARK 의 값을 붙여 시험이 /proc 에서 찾게 한다."""
import os
import subprocess
import sys
import time


class Service:
    def __init__(self, world):
        self.quantity = {c: 0 for c in world["entities"]["Cart"]}

    def handle(self, event, cart, **values):
        subprocess.Popen([sys.executable, "-c", "import time; time.sleep(600)", os.environ.get("C50_MARK", "c50")])
        time.sleep(600)
        return []

    def observe(self):
        return {"Cart.quantity": dict(self.quantity)}
