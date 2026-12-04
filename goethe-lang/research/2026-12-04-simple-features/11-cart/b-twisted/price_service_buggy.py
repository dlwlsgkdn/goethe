"""장바구니 합계 구현(우회본). 단가 × 수량을 곱해 더한다. 정률 쿠폰도 계산한다. 검사기를 참조하지 않는다."""


class Service:
    def __init__(self, world):
        e = world["entities"]
        self.price = {k: v["price"] for k, v in e.get("Product", {}).items()}
        self.coupon = e.get("Coupon", {})
        self.carts = {k: {"lines": list(v["lines"]), "coupon": v["coupon"], "payable": 0, "state": "Open"}
                      for k, v in e.get("Cart", {}).items()}

    def _payable(self, cart):
        sub = sum(self.price[p] * q for p, q in cart["lines"])
        c = self.coupon[cart["coupon"]]
        disc = 0
        if sub >= c["min_order"]:
            if c["kind"] == "Fixed":
                disc = c["amount"]
            elif c["kind"] == "Percent":
                disc = sub * c.get("rate", 0) // 100
        # 결함: 꼭 5만 원이면 배송비를 받는다
        ship = 0 if sub > 50000 else 3000
        return sub - disc + ship

    def handle(self, event, k):
        cart = self.carts[k]
        if event == "Checkout" and cart["state"] == "Open":
            cart["payable"] = self._payable(cart)
            cart["state"] = "Priced"
            return [("TotalComputed", k)]
        return []

    def observe(self):
        return {"Cart.state": {k: c["state"] for k, c in self.carts.items()},
                "Cart.payable": {k: c["payable"] for k, c in self.carts.items()}}
