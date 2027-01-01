"""대상을 선언의 그 자리에 한 번 더 실은 구현. C-105 앞의 검사기는 이 꼴만 받았다."""
from ring_service import Service as Ring


class Service(Ring):
    def handle(self, event, lamp_id, /, **values):
        got = super().handle(event, lamp_id, **values)
        return [(x[0], lamp_id, x[2], lamp_id, *x[3:]) if len(x) > 2 else x for x in got]
