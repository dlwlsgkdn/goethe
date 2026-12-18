# -*- coding: utf-8 -*-
"""handle 이 fork 한 자식에게 답의 관을 쥐게 하고 자기는 종료 코드 7로 끝나는 장바구니 구현(평가 반복 10바퀴의 오류 5,
C-52). 자식은 부모의 파일 기술자를 모두 물려받은 채 600초 잔다. 환경 변수 C52_SETSID 가 있으면 자식이 setsid 로 프로세스
그룹을 벗어난다. 환경 변수 C52_PIDS 에 파일 이름이 있으면 자식의 pid 를 그 파일에 한 줄씩 적어 시험이 끝낸다."""
import os
import time


class Service:
    def __init__(self, world):
        self.quantity = {c: 0 for c in world["entities"]["Cart"]}

    def handle(self, event, cart, **values):
        if os.fork() == 0:
            if os.environ.get("C52_SETSID"):
                os.setsid()
            pids = os.environ.get("C52_PIDS")
            if pids:
                with open(pids, "a", encoding="utf-8") as fh:
                    fh.write("%d\n" % os.getpid())
            time.sleep(600)
            os._exit(0)
        os._exit(7)

    def observe(self):
        return {"Cart.quantity": dict(self.quantity)}
