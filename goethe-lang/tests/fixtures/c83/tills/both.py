import service


class Service(service.Service):
    def handle(self, event, shop):
        shut = self.seen["Shop.state"][shop] == "Open" and event == "Lock"
        out = super().handle(event, shop)
        if shut:
            self.seen["Shop.signs"] = dict.fromkeys(self.seen["Shop.signs"], 1)
        return out
