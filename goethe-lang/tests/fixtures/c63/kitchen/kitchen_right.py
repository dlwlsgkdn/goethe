"""kitchen_alert.goethe 의 바른 구현. Ready 가 아닌 상태의 Pickup 은 경보만 내고 상태를 두며, drop 이 없는 가정이라 Ready 에서 두 번째
Pickup 이 오면 경보와 함께 표대로 처리한다."""


class Service:
    def __init__(self, world):
        self.state = {o: "Placed" for o in world["entities"]["Order"]}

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
        return []

    def early(self, order):
        return [("AssumptionAlert", order)]

    def observe(self):
        return {"Order.state": dict(self.state)}
