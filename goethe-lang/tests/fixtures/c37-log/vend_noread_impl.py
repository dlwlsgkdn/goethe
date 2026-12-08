"""값을 다루지 않는 기능(vend_noread.goethe)의 구현. 예전 접점 그대로 handle(사건, 인스턴스)만 둔다."""


class Service:
    def __init__(self, world):
        self.state = {m: "Idle" for m in world["entities"]["Machine"]}

    def handle(self, event, machine):
        s = self.state[machine]
        if event == "Insert":
            if s == "Idle":
                self.state[machine] = "Collecting"
                return []
            self.state[machine] = "Idle"
            return [("Vended", machine)]
        if event == "Refund" and s == "Collecting":
            self.state[machine] = "Idle"
        return []

    def observe(self):
        return {"Machine.state": dict(self.state)}
