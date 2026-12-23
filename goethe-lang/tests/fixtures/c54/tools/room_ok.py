"""Room 의 구현: 거절은 사유와 같은 이름의 예외다."""


class Full(Exception):
    pass


def Room(total):
    if total >= 30:
        raise Full(total)
    return 0 if total < 10 else 60 - total
