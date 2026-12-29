"""발급 없이 찍거나 두 번 찍으면 경보를 내는 구현(가정 A1 의 if broken)."""


class Service:
    def __init__(self, world):
        self.issued, self.taps = set(), dict.fromkeys(world["entities"]["Card"], 0)

    def handle(self, event, card):
        if event == "Issue":
            self.issued.add(card)
            return []
        self.taps[card] += 1
        return [] if card in self.issued and self.taps[card] == 1 else [("Warned", card)]

    def observe(self):
        return {}
