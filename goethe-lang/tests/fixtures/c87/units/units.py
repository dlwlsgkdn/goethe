class No(Exception):
    pass


def Half(n):
    if n > 4:
        raise No()
    return n


def Pick(n, m):
    if m > 4:
        raise No()
    return Half(n)
