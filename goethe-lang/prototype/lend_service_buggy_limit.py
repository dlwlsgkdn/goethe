"""버그가 하나 있는 도서 대출 구현. 한도를 '빌린 수가 한도를 넘지 않음'으로 읽어 한 권을 더 내준다.

has_room 의 "at least 1이 아님"을 "1을 넘지 않음"으로 옮긴 하나 차이 버그다. 학생이 두 권, 교직원이
세 권까지 빌린다.
"""

from lend_service import Service as _Correct


class Service(_Correct):
    def _member_ok(self, mid):
        m = self.members[mid]
        limit = {"Student": 1, "Staff": 2}[m["kind"]]
        return m["on_loan"] <= limit and self._in_good_standing(mid)   # 버그: < 가 아니라 <=
