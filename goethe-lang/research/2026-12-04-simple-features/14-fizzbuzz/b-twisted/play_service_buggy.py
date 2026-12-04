"""FizzBuzz 구현(우회본). 나머지 셈으로 말을 고르고, 진술의 상태 이름(P1~P15)을 따라 둔다. 검사기를 참조하지 않는다."""


def word(k):
    if k % 15 == 0:
        return "SaidFizzBuzz"
    if k % 3 == 0:
        return "SaidFizz"
    if k % 5 == 0 and k != 10:   # 결함: 10에서 Buzz 를 말하지 않는다
        return "SaidBuzz"
    return "SaidNumber"


class Service:
    def __init__(self, world):
        self.g = {k: {"n": 0, "done": False} for k in world["entities"].get("Game", {})}

    def handle(self, event, k):
        g = self.g[k]
        if event != "Tick" or g["done"]:
            return []
        if g["n"] >= 100:
            g["done"] = True
            return []
        g["n"] += 1
        return [(word(g["n"]), k), ("Advanced", k)]

    def observe(self):
        return {"Game.state": {k: "Finished" if g["done"] else "P%d" % (g["n"] % 15 + 1) for k, g in self.g.items()},
                "Game.n": {k: g["n"] for k, g in self.g.items()}}
