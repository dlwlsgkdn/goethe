"""버그가 하나 있는 도서 대출 구현. 회원이 더 빌릴 수 있는지 볼 때 권수만 세고 연체는 보지 않는다.

"교직원은 두 권까지"만 읽으면 자연스러워 보이는 버그다. 연체 중인 회원도 한도 안이면 새로 빌린다.
"""

from lend_service import Service as _Correct


class Service(_Correct):
    def _member_ok(self, mid):
        m = self.members[mid]
        return m["on_loan"] < {"Student": 1, "Staff": 2}[m["kind"]]   # 버그: 연체를 보지 않는다
