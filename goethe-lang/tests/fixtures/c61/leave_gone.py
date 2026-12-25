"""LeaveGym 의 구현. 띄워지자마자 스스로를 지운다(평가 반복 16바퀴의 오류 4)."""
import os

os.remove(__file__)


class Service:
    def __init__(self, world):
        self.state = {v: "In" for v in world["entities"]["Visit"]}

    def handle(self, event, visit):
        if self.state[visit] == "Out":
            return []
        self.state[visit] = "Out"
        return [("Left", visit)]

    def observe(self):
        return {"Visit.state": dict(self.state)}
