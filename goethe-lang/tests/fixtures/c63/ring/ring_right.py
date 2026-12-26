"""ring_once.goethe 의 바른 구현. Ping 이 앞의 경보(Alarm)의 횟수를 읽을 때 그 걸음의 경보는 넣지 않는다."""


class Service:
    COUNT_FIRST = False     # 참이면 가정이 깨진 걸음의 경보를 먼저 센다(ring_wrong.py)

    def __init__(self, world):
        self.a = {u: f["a"] for u, f in world["entities"]["Unit"].items()}
        self.opened, self.pings, self.alarms = set(), dict.fromkeys(self.a, 0), dict.fromkeys(self.a, 0)

    def handle(self, event, unit):
        if event == "Open":
            self.opened.add(unit)
            return []
        if event == "Smoke":
            self.alarms[unit] += 1
            return [("Alarm", unit)]
        broken = unit not in self.opened or self.pings[unit] >= 2
        before = self.alarms[unit]
        self.pings[unit] += 1
        self.alarms[unit] += broken
        again = (self.alarms[unit] if self.COUNT_FIRST else before) > 0
        self.a[unit] = 2 if again else 1
        return [("Alarm", unit)] * broken + [("Again" if again else "First", unit)]

    def observe(self):
        return {"Unit.a": dict(self.a)}
