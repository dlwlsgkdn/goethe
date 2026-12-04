"""스택 구현(우회본). 실제로 값을 쌓는다. 진술의 사건에는 값이 없어 넣는 값은 차례 번호로 만든다.
꺼낸 값은 마지막으로 꺼낸 값(last)에 둔다. 검사기를 참조하지 않는다."""


class Service:
    def __init__(self, world):
        self.s = {k: {"cap": v["capacity"], "items": [], "next": 1, "last": None}
                  for k, v in world["entities"].get("Stack", {}).items()}

    def _take(self, s):
        return s["items"].pop()          # 나중에 넣은 것을 먼저

    def handle(self, event, k):
        s = self.s[k]
        if event == "Push":
            if len(s["items"]) < s["cap"]:
                s["items"].append(s["next"])
                s["next"] += 1
                return [("Pushed", k)]
            return [("PushRefused", k)]
        if event == "Pop":
            if True:   # 결함: 비었어도 꺼낸다
                if not s["items"]:
                    return [("Popped", k)]
                s["last"] = self._take(s)
                return [("Popped", k)]
            return [("PopRefused", k)]
        return []

    def observe(self):
        return {"Stack.state": {k: "Active" for k in self.s},
                "Stack.size": {k: len(s["items"]) for k, s in self.s.items()}}
