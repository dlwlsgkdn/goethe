import service


class Service(service.Service):
    """Desk.alarms 를 몰래 올리고 그것을 observe 로 돌려준다. 돌려준 필드는 견주므로 불일치다."""

    def handle(self, event, locker):
        out = super().handle(event, locker)
        self.alarms = {d: n + len(out) for d, n in self.alarms.items()}
        return out

    def observe(self):
        return {**super().observe(), "Desk.alarms": self.alarms}
