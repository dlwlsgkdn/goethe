"""회의실 예약 구현. 시험 자료다(C-06). 진술 reserve_room.goethe 와 별개로 쓴 평범한 코드이며, 검사기를 참조하지 않는다.

검사기가 요구하는 접점은 세 가지다.
  Service(world)                 world["entities"] = {"Room": {id: {"capacity": n}},
                                                      "Reservation": {id: {"room": 방, "slot": n, "party": n}}}
  handle(event, reservation_id)  내보낸 사건의 목록을 돌려준다
  observe()                      {"Reservation.state": {id: 상태}}
"""


class Service:
    def __init__(self, world):
        ents = world["entities"]
        self.capacity = {rid: f["capacity"] for rid, f in ents["Room"].items()}
        self.res = {rid: dict(f, state="Requested", held=False, confirms=0, timeouts=0)
                    for rid, f in ents["Reservation"].items()}

    def observe(self):
        return {"Reservation.state": {rid: r["state"] for rid, r in self.res.items()}}

    def bookable(self, r):
        taken = any(o["room"] == r["room"] and o["slot"] == r["slot"]
                    for o in self.res.values() if o["state"] in ("Held", "Confirmed"))
        return not taken and self.capacity[r["room"]] >= r["party"]

    def handle(self, event, rid):
        r = self.res[rid]
        # 가정 A1 과 타이머 T1: 잡아 둔 뒤에, 한 번만. 깨지면 버리고 Alert.
        if event == "Confirm":
            if not r["held"] or r["confirms"] >= 1:
                return [("Alert", rid)]
            r["confirms"] += 1
        if event == "HoldTimeout":
            if not r["held"] or r["timeouts"] >= 1:
                return [("Alert", rid)]
            r["timeouts"] += 1
        state = r["state"]
        if state == "Requested":
            if event == "Request":
                if self.bookable(r):
                    r["state"], r["held"] = "Held", True
                    return [("HoldPlaced", rid)]
                return [("RequestDeclined", rid)]
            if event == "Cancel":
                r["state"] = "Cancelled"
        elif state == "Held":
            if event == "Confirm":
                r["state"] = "Confirmed"
                return [("ReservationConfirmed", rid)]
            if event == "Cancel":
                r["state"] = "Cancelled"
                return [("HoldReleased", rid)]
            if event == "HoldTimeout":
                r["state"] = "Expired"
                return [("HoldReleased", rid)]
        return []
