class Service:
    """가게를 여는 기능(open_shop.goethe)의 구현. FAULT 를 고치면 그 필드를 그 사건에서 틀리게 바꾼다."""

    FAULT = {}      # {사건: {필드: 값}}

    def __init__(self, world):
        ents = world["entities"]
        self.seen = {"Shop.state": dict.fromkeys(ents["Shop"], "Shut")}
        for kind, name in (("Shop", "signs"), ("Till", "cash"), ("Till", "cap")):
            self.seen[f"{kind}.{name}"] = {i: f.get(name, 0) for i, f in ents[kind].items()}

    def handle(self, event, shop):
        state, out = self.seen["Shop.state"], []
        if event == "Unlock" and state[shop] == "Shut":
            state[shop], out = "Open", [("Opened", shop)]
        elif event == "Lock" and state[shop] == "Open":
            state[shop], self.seen["Shop.signs"][shop] = "Shut", 1
        for name, value in self.FAULT.get(event, {}).items():
            self.seen[name] = dict.fromkeys(self.seen[name], value)
        return out

    def observe(self):
        return self.seen
