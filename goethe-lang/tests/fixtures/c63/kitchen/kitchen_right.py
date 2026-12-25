"""kitchen_alert.goethe 의 바른 구현. Ready 가 아닌 상태의 Pickup 은 경보만 내고 상태를 둔다. Ready 의 Pickup 은 다른 기능(RiderFlow)에
넘긴 칸이고, 두 번째부터는 가정 A1(at most 1 in total)을 깨므로 경보를 낸다."""


class Service:
    def __init__(self, world):
        self.state = {o: "Placed" for o in world["entities"]["Order"]}
        self.picked = {o: 0 for o in self.state}

    def handle(self, event, order):
        s = self.state[order]
        if event == "Accept" and s == "Placed":
            self.state[order] = "Cooking"
            return [("Accepted", order)]
        if event == "Finish" and s == "Cooking":
            self.state[order] = "Ready"
            return [("FoodReady", order)]
        if event == "Cancel" and s in ("Placed", "Cooking"):
            self.state[order] = "Cancelled"
            return [("OrderCancelled", order)]
        if event == "Pickup" and s != "Ready":
            return self.early(order)
        if event == "Pickup":
            self.picked[order] += 1
            return [("AssumptionAlert", order)] if self.picked[order] > 1 else []
        return []

    def early(self, order):
        return [("AssumptionAlert", order)]

    def observe(self):
        return {"Order.state": dict(self.state)}
