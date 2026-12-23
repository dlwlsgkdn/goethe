"""Room 의 틀린 구현: 가득 찼을 때 거절하지 않고 0 을 낸다."""


def Room(total):
    return 60 - total if 10 <= total < 30 else 0
