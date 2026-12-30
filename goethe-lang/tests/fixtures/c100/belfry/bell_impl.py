"""GuardBell 의 구현. ALARM 이 받는 사건 뒤에 경보를 더한다(뚜껑이 열린 것을 알아챈 구현)."""
ALARM = True


class Service:
    def __init__(self, world):
        self.bells = dict.fromkeys(world["entities"]["Bell"], "Quiet")

    def observe(self):
        return {"Bell.state": dict(self.bells)}

    def handle(self, event, bell):
        out = [("Ding", bell)] if self.bells[bell] == "Quiet" else []
        self.bells[bell] = "Rung"
        return out + [("Alarm", bell)] * ALARM
