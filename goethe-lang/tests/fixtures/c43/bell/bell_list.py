# C-43: observe() 가 사전이 아닌 값(빈 목록)을 돌려주는 구현. 견줄 것이 없으므로 예전처럼 맞음이다.
class Service:
    def __init__(self, world):
        self.ids = list(world["entities"]["Bell"])

    def handle(self, event, i):
        return [("Rang", i)]

    def observe(self):
        return []
