"""경계값 버그가 하나 있는 구현. 재고와 수량이 같으면 맞지 않는다고 본다.

order_service.py 를 그대로 물려받고 Submit 의 비교 하나만 바꾼다(>= 대신 >).
적합성 묶음의 test 불일치 사례가 쓰는 고정 자료다.
"""
from order_service import Service as _Correct


class Service(_Correct):
    def _on_Submit(self, oid, o):
        if o["state"] != "Draft":
            return []
        fits = all(self.on_hand[sku] - self.reserved[sku] > qty for sku, qty in o["lines"])  # 버그
        if not fits:
            return [("OrderRejected", oid)]
        return super()._on_Submit(oid, o)
