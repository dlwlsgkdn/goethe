"""신호등 구현. 검사기를 참조하지 않는다."""

NEXT = {"Red": ("Green", "TurnedGreen"), "Green": ("Yellow", "TurnedYellow"), "Yellow": ("Green", "TurnedGreen")}   # 결함: 노랑 다음에 초록


class Service:
    def __init__(self, world):
        self.s = {k: "Red" for k in world["entities"].get("Light", {})}

    def handle(self, event, k):
        if event == "Tick":
            self.s[k], out = NEXT[self.s[k]]
            return [(out, k)]
        return []

    def observe(self):
        return {"Light.state": dict(self.s)}
