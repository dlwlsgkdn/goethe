import service


class Service(service.Service):
    """observe 가 state 줄의 Locker.state 를 돌려주지 않는다. 그 필드는 꼭 돌려줘야 하므로 불일치다."""

    def observe(self):
        return {}
