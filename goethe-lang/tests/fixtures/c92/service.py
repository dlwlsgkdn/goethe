"""send.goethe 의 바른 구현. 선반마다의 수를 제 표에서 찾으므로, 범위의 shelf 07 이 7 로 넘어오면 틀린 답을 낸다."""
HELD = {"07": 5, "7": 0, "8": 0}


class Service:
    def __init__(self, world):
        self.shelf = {b: f["shelf"] for b, f in world["entities"]["Box"].items()}
        self.state = {b: "Open" for b in self.shelf}

    def handle(self, event, box):
        if self.state[box] != "Open":
            return []
        self.state[box] = "Shut"
        return [("Sent" if HELD[self.shelf[box]] >= 1 else "Empty", box)]

    def observe(self):
        return {"Box.state": dict(self.state)}
