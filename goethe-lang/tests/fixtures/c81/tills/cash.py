import service


class Service(service.Service):
    """이 기능이 바꾸지 않는 필드 둘을 여는 때에 틀리게 바꾼다."""

    FAULT = {"Unlock": {"Till.cash": 7, "Till.cap": 5}}
