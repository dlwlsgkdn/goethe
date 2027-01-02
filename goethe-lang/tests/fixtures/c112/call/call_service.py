"""안내서대로 쓴 구현. Open 인 통에 Call 이 오면 TOLD 의 상태에 있는 통마다 Rung 을 하나씩 내보낸다."""
TOLD = ("Wait", "Done")


class Service:
    def __init__(self, world):
        self.tanks = dict.fromkeys(world["entities"]["Tank"], "Open")

    def observe(self):
        return {"Tank.state": dict(self.tanks)}

    def handle(self, event, tank_id, /):
        state = self.tanks[tank_id]
        if event == "Call":
            return [("Rung", t) for t, s in self.tanks.items() if s in TOLD] if state == "Open" else []
        if (event, state) in (("Pour", "Open"), ("Close", "Wait")):
            self.tanks[tank_id] = "Wait" if event == "Pour" else "Done"
        return []
