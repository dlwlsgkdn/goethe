class Service:
    """사물함 기능(watch.goethe)의 구현. observe 는 state 줄의 Locker.state 만 돌려준다(결정 427)."""

    def __init__(self, world):
        self.state = dict.fromkeys(world["entities"]["Locker"], "Shut")
        self.alarms = {d: f.get("alarms", 0) for d, f in world["entities"]["Desk"].items()}

    def handle(self, event, locker):
        used = event == "Open" or self.state[locker] == "Opened"
        if event == "Open":
            self.state[locker] = "Opened"
        return [("Used", locker)] if used else []

    def observe(self):
        return {"Locker.state": self.state}
