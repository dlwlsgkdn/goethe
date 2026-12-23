"""Cut 의 틀린 구현: 경계 30 을 넘어야 깎는다."""


def Cut(total, grade):
    return 10 if grade == "Gold" and total > 30 else 0
