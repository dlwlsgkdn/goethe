"""나눔 창고의 규칙 셋의 구현의 틀린 판. 마른 물건이 이레 남은 날에 뒤 선반으로 보낸다(15장의 예)."""


class TooMany(Exception):
    """Left 의 refuses TooMany."""


class Expired(Exception):
    """Place 의 refuses Expired."""


def Allowance(people):
    if people == 1:
        return 2
    return 3 if people <= 3 else 5


def Left(people, asked):
    left = Allowance(people) - asked
    if left < 0:
        raise TooMany
    return left


def Place(kind, days):
    if days == 0:
        raise Expired
    if kind == "Cold":
        return "Fridge"
    return "Front" if days < 7 else "Back"
