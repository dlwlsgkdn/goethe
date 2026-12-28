class Service:
    """꾸러미 보내기(send_pack.goethe)의 구현. state 줄에 목록, 다른 엔티티, 수, 예·아니오, 이름의 필드가 모두 있다. 이 기능은 Pack.state
    만 바꾸고 나머지는 범위에서 받은 값 그대로 돌려준다(결정 429). 범위에 적지 않은 이름 필드 Good.sku 는 인스턴스의 이름이다."""

    def __init__(self, world):
        ents = world["entities"]
        self.state = dict.fromkeys(ents["Pack"], "New")
        self.seen = {f"{kind}.{field}": {i: f[field] for i, f in ents[kind].items()}
                     for kind, field in (("Pack", "lines"), ("Pack", "shelf"), ("Shelf", "cap"), ("Shelf", "free"))}
        self.seen["Good.sku"] = {i: f.get("sku", i) for i, f in ents["Good"].items()}

    def handle(self, event, pack):
        if self.state[pack] == "Done":
            return []
        self.state[pack] = "Done"
        return [("Sent", pack)]

    def observe(self):
        return {"Pack.state": self.state, **self.seen}
