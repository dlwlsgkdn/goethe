"""LampRun 의 구현. 진술과 같은 일을 한다."""


class Service:
    def __init__(self, world):
        self.state = dict.fromkeys(world["entities"]["Lamp"], "Dark")

    def handle(self, event, lamp):
        if event == "Press":
            self.state[lamp] = "Lit" if self.state[lamp] == "Dark" else "Dark"
        return []

    def observe(self):
        return {"Lamp.state": self.state}
