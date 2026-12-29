"""HandOver 의 구현. 가정을 깬 Collect 는 버리고, 가정을 깬 Weigh 는 그대로 받는다. 둘 다 경보를 낸다."""


class Service:
    def __init__(self, world):
        self.n = dict.fromkeys(world["entities"]["Parcel"], 0)
        self.told, self.collected, self.weighed = set(), set(), dict.fromkeys(self.n, 0)

    def handle(self, event, parcel):
        if event == "Notify":
            self.told.add(parcel)
        if event == "Collect":
            if parcel not in self.told or parcel in self.collected:
                return [("Alarm", parcel)]
            self.collected.add(parcel)
            self.n[parcel] = 1
        if event == "Weigh":
            broken = parcel not in self.told or self.weighed[parcel] >= 2
            self.weighed[parcel] += 1
            return [("Alarm", parcel)] * broken
        return []

    def observe(self):
        return {"Parcel.n": self.n}
