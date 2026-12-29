"""BoxFill 의 구현. 진술과 같은 일을 한다."""


class Service:
    def __init__(self, world):
        self.n = {box: 0 for box in world["entities"]["Box"]}

    def handle(self, event, box):
        self.n[box] = 1
        return []

    def observe(self):
        return {"Box.n": self.n}
