"""C-20 비교(발견 7, PR #27 의 독립 검토): 앞선 대조에 기대어(전역 카운터) 프로세스를 끝내는 구현.

사건을 하나씩 다시 넣으면 끝나지 않아 끝나게 한 시나리오를 댈 수 없다. 그래도 통과해서는 안 되고 impl-unstable 이다.
"""
import os

from order_service import Service as _Correct

_handled = [0]


class Service(_Correct):
    def handle(self, event, order_id):
        _handled[0] += 1
        if _handled[0] == 30000:
            os._exit(9)
        return super().handle(event, order_id)
