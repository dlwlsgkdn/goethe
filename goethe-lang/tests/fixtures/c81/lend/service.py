class Service:
    """use_unit.goethe 의 구현. SILENT 이면 타이머가 깨졌을 때 경보를 내지 않는다."""

    SILENT = False

    def __init__(self, world):
        units = world["entities"]["Unit"]
        self.state, self.started, self.expired = dict.fromkeys(units, "Idle"), dict.fromkeys(units, 0), dict.fromkeys(units, 0)

    def handle(self, event, unit):
        if event == "Start":
            if self.state[unit] == "Busy":
                return []
            self.state[unit] = "Busy"
            self.started[unit] += 1
            return [("Started", unit)]
        if not self.started[unit] or self.expired[unit] == 1:
            return [] if self.SILENT else [("Alarm", unit)]
        self.expired[unit] += 1
        if self.state[unit] == "Idle":
            return []
        self.state[unit] = "Idle"
        return [("Freed", unit)]

    def observe(self):
        return {"Unit.state": self.state}
