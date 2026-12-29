import service


class Service(service.Service):
    """닫힌 가게의 Lock 을 무시하지 않고, 이 기능이 다른 걸음에서만 바꾸는 필드를 바꾼다."""

    FAULT = {"Lock": {"Shop.signs": 4}}
