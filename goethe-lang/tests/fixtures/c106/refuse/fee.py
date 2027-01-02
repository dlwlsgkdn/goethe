"""Fee 의 구현: 진술의 표와 같다. 예시 E2 와는 어긋난다."""


def Fee(got, was):
    return 0 if got < 3 else 3 if was < 3 else got
