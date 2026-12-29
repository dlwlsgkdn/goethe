class Service:
    """받는 사건이 없는 기능(quiet.goethe)의 구현. handle 이 불리지 않아야 한다."""

    def __init__(self, world):
        self.world = world

    def handle(self, event, visitor):
        raise AssertionError(event)

    def observe(self):
        return {}
