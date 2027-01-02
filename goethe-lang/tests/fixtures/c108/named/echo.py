"""echo.goethe 의 틀린 구현. 이름 7 을 정수로 바꾼다."""


def Echo(tag):
    return int(tag) if tag.isdigit() else tag
