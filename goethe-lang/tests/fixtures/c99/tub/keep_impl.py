"""Keep 의 구현."""


class Service:
    def __init__(self, world):
        self.tubs = {name: {"n": t["n"], "m": t["m"], "state": "Open"} for name, t in world["entities"]["Tub"].items()}

    def observe(self):
        return {"Tub.state": {name: t["state"] for name, t in self.tubs.items()},
                "Tub.m": {name: t["m"] for name, t in self.tubs.items()}}

    def handle(self, event, tub):
        t = self.tubs[tub]
        if t["state"] == "Shut":
            return []
        t["state"], t["m"] = "Shut", t["n"] // 2
        return [("Done", tub)]
