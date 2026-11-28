"""나눔 창고의 꾸러미 구현. 진술(share_basket.goethe)을 읽고 쓴 평범한 코드이고, 검사기를 부르지 않는다.

검사기가 요구하는 접점은 셋이다.
  Service(world)            world["entities"] = {"Shelf": {"rice": {"on_hand": 2}, ...},
                                                 "Basket": {"b1": {"lines": [("rice", 2), ("beans", 1)]}, ...}}
  handle(event, basket_id)  내보낸 사건의 목록을 돌려준다
  observe()                 관찰 가능한 상태(Basket.state, Shelf.set_aside, Shelf.given)를 돌려준다

위임 D1(한 신청의 ItemHeld 차례)에서 고른 것: 꾸러미의 줄 차례대로 내보낸다.
위임 D2(저장의 꼴)에서 고른 것: 꾸러미와 선반마다 사전 하나를 둔다.
"""


class Service:
    def __init__(self, world):
        entities = world["entities"]
        self.shelves = {
            sid: {"on_hand": s["on_hand"], "set_aside": s.get("set_aside", 0), "given": s.get("given", 0)}
            for sid, s in entities.get("Shelf", {}).items()
        }
        self.baskets = {
            bid: {"lines": list(b["lines"]), "state": "Draft",
                  "noticed": False,   # PickupNotice 를 내보냈는가 (A1, T1 의 '그 뒤에만')
                  "collects": 0,      # 받아들인 Collect 의 수 (A1)
                  "expiries": 0}      # 받아들인 PickupExpired 의 수 (T1)
            for bid, b in entities.get("Basket", {}).items()
        }

    def observe(self):
        return {
            "Basket.state": {bid: b["state"] for bid, b in self.baskets.items()},
            "Shelf.set_aside": {sid: s["set_aside"] for sid, s in self.shelves.items()},
            "Shelf.given": {sid: s["given"] for sid, s in self.shelves.items()},
        }

    def handle(self, event, basket_id):
        return getattr(self, "_on_" + event)(basket_id, self.baskets[basket_id])

    def _free(self, item):
        s = self.shelves[item]
        return s["on_hand"] - s["set_aside"] - s["given"]

    def _per_line(self, event, bid, b, field, sign):
        out = []
        for item, quantity in b["lines"]:
            self.shelves[item][field] += sign * quantity
            out.append((event, bid, item, quantity))
        return out

    def _on_Submit(self, bid, b):
        if b["state"] != "Draft":
            return []
        if all(self._free(item) >= quantity for item, quantity in b["lines"]):
            b["state"] = "Ready"
            b["noticed"] = True
            return self._per_line("ItemHeld", bid, b, "set_aside", 1) + [("PickupNotice", bid)]
        return [("Refused", bid)]

    def _on_Cancel(self, bid, b):
        if b["state"] == "Draft":
            b["state"] = "Cancelled"
            return []
        if b["state"] == "Ready":
            b["state"] = "Cancelled"
            return self._per_line("ItemFreed", bid, b, "set_aside", -1)
        return []

    def _on_Collect(self, bid, b):
        # A1: Collect 는 PickupNotice 뒤에만, 모두 합쳐 한 번까지 온다. 어기면 버리고 경보를 낸다.
        if not b["noticed"] or b["collects"] >= 1:
            return [("Alarm", bid)]
        b["collects"] += 1
        if b["state"] == "Ready":
            b["state"] = "Collected"
            return (self._per_line("ItemFreed", bid, b, "set_aside", -1)
                    + self._per_line("ItemGiven", bid, b, "given", 1))
        return [("Refused", bid)]   # Cancelled: 알림 뒤에 물린 꾸러미

    def _on_PickupExpired(self, bid, b):
        # T1: PickupExpired 는 PickupNotice 뒤에만, 모두 합쳐 한 번까지 온다. 어기면 버리고 경보를 낸다.
        if not b["noticed"] or b["expiries"] >= 1:
            return [("Alarm", bid)]
        b["expiries"] += 1
        if b["state"] == "Ready":
            b["state"] = "Cancelled"
            return self._per_line("ItemFreed", bid, b, "set_aside", -1)
        return []
