"""size.goethe 의 틀린 구현. 거절하지 않고 거절의 글을 돌려준다."""


class Bad(Exception):
    pass


def Sized(n):
    if n > 8:
        return "refused Bad"
    return "Small" if n < 5 else "Large"
