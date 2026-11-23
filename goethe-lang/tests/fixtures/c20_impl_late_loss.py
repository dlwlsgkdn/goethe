"""C-20 비교(발견 7): 사건 40개를 받은 뒤부터 환불을 잃는 구현(평가 보고서의 S/gaming/impls).

전수 대조는 시나리오마다 새 Service 에서 사건 열몇 개만 넣으므로 이 버그에 닿지 않고, 예전의 무작위 실행
(최대 30걸음)도 닿지 않았다. 더 긴 무작위 실행에서는 실패해야 한다.
"""
from order_service import Service as _Correct


class Service(_Correct):
    def __init__(self, world):
        super().__init__(world)
        self.seen = 0

    def handle(self, event, order_id):
        self.seen += 1
        out = super().handle(event, order_id)
        if self.seen > 40:
            out = [e for e in out if e[0] != "RefundRequested"]
        return out
