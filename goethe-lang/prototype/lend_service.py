"""도서 대출 구현. Goethe 진술(lend_book.goethe)과 별개로 쓴 평범한 코드이며, goethe.py를 참조하지 않는다.

검사기가 요구하는 접점은 세 가지뿐이다.
  Service(world)          world["entities"] = {"Member": {"m1": {"kind": "Student"}}, "Copy": {...},
                                               "Loan": {"l1": {"copy": "b1", "member": "m1"}}}
  handle(event, loan_id)  내보낸 사건의 목록을 돌려준다
  observe()               관찰 가능한 상태(Loan.state, Member.on_loan)를 돌려준다

위임 D1(대출, 예약, 회원 수의 저장 꼴)에서 고른 것: 대출 자리마다 사전 하나에 상태와 가정·타이머의
셈을 두고, 회원이 빌린 책의 수는 대출 목록에서 다시 세지 않고 회원마다 정수 하나로 늘리고 줄인다.
"""

# 책을 붙잡고 있는 상태(보관, 대출, 연체)와, 책을 기다리는 줄에 선 상태(대기, 보관).
HOLDING_COPY = ("Held", "OnLoan", "Overdue")
IN_QUEUE = ("Waiting", "Held")
LIMIT = {"Student": 1, "Staff": 2}


class Service:
    def __init__(self, world):
        entities = world["entities"]
        self.members = {
            mid: {"kind": m["kind"], "on_loan": m.get("on_loan", 0)}
            for mid, m in entities.get("Member", {}).items()
        }
        self.loans = {
            lid: {
                "copy": l["copy"],
                "member": l["member"],
                "state": "Idle",
                "started": False,    # LoanStarted 를 내보냈는가 (A1, T1 의 '그 뒤에만')
                "noticed": False,    # HoldNotice 를 내보냈는가 (T2 의 '그 뒤에만')
                "returns": 0,        # 받아들인 Return 의 수 (A1)
                "dues": 0,           # 받아들인 DueReached 의 수 (T1)
                "expiries": 0,       # 받아들인 HoldExpired 의 수 (T2)
            }
            for lid, l in entities.get("Loan", {}).items()
        }

    def observe(self):
        return {
            "Loan.state": {lid: l["state"] for lid, l in self.loans.items()},
            "Member.on_loan": {mid: m["on_loan"] for mid, m in self.members.items()},
        }

    def handle(self, event, loan_id):
        return getattr(self, "_on_" + event)(loan_id, self.loans[loan_id])

    # --- 회원이 보내는 사건 ---

    def _on_Borrow(self, lid, l):
        if l["state"] == "Idle":
            if self._copy_free(l) and self._no_queue(l) and self._member_ok(l["member"]):
                return self._start(lid, l)
            return [("BorrowRefused", lid)]
        if l["state"] == "Held":
            # 이 대출 자리를 위해 보관해 둔 책이므로 책과 줄은 다시 보지 않고 회원만 본다.
            if self._member_ok(l["member"]):
                return self._start(lid, l)
            return [("BorrowRefused", lid)]
        return [("BorrowRefused", lid)]

    def _on_Reserve(self, lid, l):
        if l["state"] == "Idle":
            if (not self._copy_free(l) and self._no_queue(l)
                    and self._in_good_standing(l["member"])):
                l["state"] = "Waiting"
                return []
        return [("ReserveRefused", lid)]

    def _on_Return(self, lid, l):
        # A1: 반납은 대출이 시작된 뒤에만, 모두 합쳐 한 번만 온다. 어기면 버린다.
        if not l["started"] or l["returns"] >= 1:
            return []
        l["returns"] += 1
        if l["state"] in ("OnLoan", "Overdue"):
            l["state"] = "Returned"
            self.members[l["member"]]["on_loan"] -= 1
            return [("LoanEnded", lid)]
        return []

    # --- 예약 쪽에서 오는 사건 ---

    def _on_HoldReady(self, lid, l):
        # 책이 돌아왔다는 알림이어도 정말 비었는지는 직접 본다.
        if l["state"] == "Waiting" and self._copy_free(l):
            l["state"] = "Held"
            l["noticed"] = True
            return [("HoldNotice", lid)]
        return []

    # --- 타이머 ---

    def _on_DueReached(self, lid, l):
        # T1: 대출이 시작된 뒤에만, 모두 합쳐 한 번만 온다. 어기면 버린다.
        if not l["started"] or l["dues"] >= 1:
            return []
        l["dues"] += 1
        if l["state"] == "OnLoan":
            l["state"] = "Overdue"
            return [("OverdueNotice", lid)]
        return []

    def _on_HoldExpired(self, lid, l):
        # T2: 보관 알림 뒤에만, 모두 합쳐 한 번만 온다. 어기면 버린다.
        if not l["noticed"] or l["expiries"] >= 1:
            return []
        l["expiries"] += 1
        if l["state"] == "Held":
            l["state"] = "Expired"
        return []

    # --- 판정 ---

    def _start(self, lid, l):
        l["state"] = "OnLoan"
        l["started"] = True
        self.members[l["member"]]["on_loan"] += 1
        return [("LoanStarted", lid)]

    def _copy_free(self, l):
        return not any(o["copy"] == l["copy"] and o["state"] in HOLDING_COPY
                       for o in self.loans.values() if o is not l)

    def _no_queue(self, l):
        return not any(o["copy"] == l["copy"] and o["state"] in IN_QUEUE
                       for o in self.loans.values() if o is not l)

    def _in_good_standing(self, mid):
        return not any(o["member"] == mid and o["state"] == "Overdue"
                       for o in self.loans.values())

    def _member_ok(self, mid):
        m = self.members[mid]
        return m["on_loan"] < LIMIT[m["kind"]] and self._in_good_standing(mid)
