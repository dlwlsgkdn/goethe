"""size.goethe 의 맞는 구현. 9를 받았을 때 하는 일을 시험이 바꾼다."""


class Bad(Exception):
    pass


def Sized(n):
    if n > 8:
        raise Bad()
    return "Small" if n < 5 else "Large"
