class Service:
    def __init__(self, world):
        self.s = {b: "Empty" for b in world["entities"]["Basket"]}; self.lit = {b: v["lit"] for b, v in world["entities"]["Basket"].items()}
        self.out = {b: 0 for b in self.s}; self.go = {b: 0 for b in self.s}
    def handle(self, event, i, /, **v):
        if event == "Out":
            self.out[i] += 1; return []
        self.go[i] += 1
        if not self.out[i] or self.go[i] > 1:
            return [("Alarm", i)]
        self.s[i] = "Full"; return [("Done", i)]
    def observe(self):
        return {"Basket.state": self.s}
