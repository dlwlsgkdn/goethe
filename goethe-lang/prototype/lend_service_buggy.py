"""버그가 하나 있는 도서 대출 구현. 예약 도착 알림(HoldReady)을 믿고 책이 비었는지 다시 보지 않는다.

가정 A2("책이 반납되면 그 대기 예약에 HoldReady가 온다")를 거꾸로 읽어 "HoldReady가 왔으면 책은
반납되었다"로 믿는 버그다. A2는 opaque라 기계가 확인하지 않으므로, 책이 아직 나가 있는데 온 알림에도
보관으로 넘어가 같은 책을 두 사람에게 내준다.
"""

from lend_service import Service as _Correct


class Service(_Correct):
    def _on_HoldReady(self, lid, l):
        if l["state"] == "Waiting":          # 버그: copy_free 를 보지 않는다
            l["state"] = "Held"
            l["noticed"] = True
            return [("HoldNotice", lid)]
        return []
