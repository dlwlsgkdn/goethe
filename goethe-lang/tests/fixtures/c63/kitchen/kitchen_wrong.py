"""가정을 깬 Pickup 에서만 틀린 구현. 경보를 내지 않고 배달이 끝났다고 적는다(평가 반복 17바퀴의 오류 5)."""
from kitchen_right import Service as Right


class Service(Right):
    def early(self, order):
        self.state[order] = "Delivered"
        return []
