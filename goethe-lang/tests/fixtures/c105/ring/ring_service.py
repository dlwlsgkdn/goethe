"""안내서대로 쓴 구현. 대상이 선언의 몇째 인자이든 사건의 둘째 자리에 한 번만 둔다."""


class Service:
    def __init__(self, world):
        entities = world["entities"]
        self.rooms = list(entities["Room"])
        self.lamps = {i: {"hall": x["hall"], "room": x["room"], "state": "Dim", "went": False, "fixes": 0} for i, x in entities["Lamp"].items()}

    def observe(self):
        return {"Lamp.state": {i: x["state"] for i, x in self.lamps.items()}}

    def handle(self, event, lamp_id, /, **values):
        lamp = self.lamps[lamp_id]
        if event == "Fix":
            lamp["fixes"] += 1
            return [] if lamp["went"] and lamp["fixes"] == 1 else [("Alarm", lamp_id)]
        lamp["went"] = True
        if lamp["state"] == "Bright":
            return []
        lamp["state"] = "Bright"
        return [("Ring", lamp_id, lamp["room"]), ("Tell", lamp_id, lamp["hall"], lamp["room"], {"level": 2})] + [
            ("Each", lamp_id, room) for room in self.rooms]
