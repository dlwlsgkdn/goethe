class No(Exception):
    pass


def Half(n):
    if n > 4:
        raise No()
    return n


def Never(n, m):
    raise No()
