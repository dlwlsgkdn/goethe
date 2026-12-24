"""Cut 의 구현."""


def Cut(total, grade):
    return 10 if grade == "Gold" and total >= 30 else 0
