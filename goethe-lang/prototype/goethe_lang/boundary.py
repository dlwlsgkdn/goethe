# -*- coding: utf-8 -*-
"""경계를 한 자리 옮긴 변이(2단계의 마, 제안 문서 17.3 의 할 일 8).

함수의 갈래, 결정표의 행, 생애 주기 한 칸(reactions 표에서는 한 사건)의 여러 갈래는 "조건 하나와 결과 하나"의 쌍으로 펼친
것(8절)이라 경계도 같은 꼴로 옮긴다. 갈래 하나의 비교 하나(at least 와 more than, at most 와 less than, between 의 한 끝)를
맞바꾸면 그 갈래의 조건만 바뀌어 빈틈이나 겹침이 되고, 그런 변이는 늘 갈래의 검사가 기각한다. 사람에게 물을 것이 남지 않는다
(평가 보고서 2026-12-04 의 5절 (B)). 그래서 이웃한 갈래의 조건을 함께 옮긴다.

  갈래 i 의 조건 C 에서 비교 하나를 바꾼 조건이 C' 일 때, 새로 맞게 된 곳은 얻은 = C' and not C, 더는 맞지 않는 곳은
  잃은 = C and not C' 다. 다른 갈래 j 의 조건 D 는 (D and not 얻은) or (잃은 and D[경계 너머]) 가 된다. D[경계 너머]는 견주는
  식을 경계의 바로 건너편 값으로 바꾼 D 다. 잃은 곳을 경계 너머의 갈래가 넘겨받는다는 뜻이다.

경계 너머의 갈래가 없으면 빈틈이 남고 그 변이는 갈래의 검사가 기각한다. equals 와 is one of 에는 경계가 없어 옮기지 않는다.
비교는 and, or, not, whenever, exactly when 을 지나 찾고, 부름의 인자와 for every 의 몸에서는 찾지 않는다(가장 좁은 꼴)."""
from math import gcd

from .numeric import VALUE_OF, grid

FLIP = {"at least": "more than", "more than": "at least",
        "at most": "less than", "less than": "at most"}
# 경계 R 을 L 이 넘는 쪽. at least 와 less than 의 경계는 R 바로 아래와 R 사이이고, at most 와 more than 은 R 과 R 바로 위 사이다
BELOW = ("at least", "less than")
JOINS = ("and", "or", "not", "implies", "iff")
TRUE = ("cmp", "equals", ("num", 0), ("num", 0))


class Spot:
    """조건 안의 경계 하나. path 는 이음(and, or, not 따위)을 지나는 자리의 차례, node 는 비교나 between, end 는 between 의
    끝("lo", "hi". 비교이면 None)이다. x 는 견주는 식, bound 는 경계의 식, below 는 경계가 bound 바로 아래와 bound 사이인가다."""

    def __init__(self, path, node, end=None):
        self.path, self.node, self.end = path, node, end
        if end is None:
            op, left, right = node[1], node[2], node[3]
            below = op in BELOW
            # 견줄 식을 오른쪽에 둔 비교(10 at least n)는 왼쪽으로 옮겨 본다
            if left[0] == "num" and right[0] != "num":
                left, right, below = right, left, not below
            self.x, self.bound, self.below = left, right, below
        else:
            self.x, self.bound, self.below = node[1], node[2 if end == "lo" else 3], end == "lo"

    def flipped(self):
        """이 경계의 값을 넣거나 뺀 새 노드."""
        n = self.node
        if self.end is None:
            return ("cmp", FLIP[n[1]]) + n[2:]
        return n[:4] + ((not n[4], n[5]) if self.end == "lo" else (n[4], not n[5]))

    def change(self):
        """바꾼 것의 글(questions 의 flip 과 endpoint 의 꼴)."""
        if self.end is None:
            return f"{self.node[1]} → {FLIP[self.node[1]]}"
        return "inclusive → 아래 끝을 뺌" if self.end == "lo" else "inclusive → 위 끝을 뺌"


def spots(e, path=()):
    """조건 e 안의 경계들(적힌 차례)."""
    if e is None:
        return []
    if e[0] in JOINS:
        return [s for i, x in enumerate(e[1:], 1) for s in spots(x, path + (i,))]
    if e[0] == "cmp" and e[1] in FLIP and (e[2][0] != "num" or e[3][0] != "num"):
        return [Spot(path, e)]
    if e[0] == "between" and e[1][0] != "num":
        return [Spot(path, e, "lo"), Spot(path, e, "hi")]
    return []


def put(e, path, new):
    """조건 e 의 자리 path 에 new 를 둔 새 조건."""
    if not path:
        return new
    i = path[0]
    return e[:i] + (put(e[i], path[1:], new),) + e[i + 1:]


def swap(e, old, new):
    """식 e 안의 식 old 를 모두 new 로 바꾼 새 식."""
    if e == old:
        return new
    if isinstance(e, tuple):
        return tuple(swap(x, old, new) for x in e)
    if isinstance(e, list):
        return [swap(x, old, new) for x in e]
    return e


def step_between(x, bound, env, vocab):
    """식 x 와 경계 bound 의 차가 늘 그 배수인 수(1 이상). 경계의 바로 건너편은 이만큼 떨어져 있다."""
    return gcd(grid(x, env, vocab), grid(bound, env, vocab)) or 1


def input_type(x, env, vocab):
    """식 x 가 입력(받은 값)이나 필드 하나이면 그 수 타입, 아니면 None."""
    if x[0] == "var" and isinstance(env.get(x[1]), tuple) and env[x[1]][0] == VALUE_OF:
        return vocab.types.get(env[x[1]][1])
    return None


def sides(spot, env, vocab):
    """경계의 양쪽 값 (아래쪽, 위쪽). 경계의 식이 정수 리터럴이고 견주는 식이 수 타입의 입력 하나일 때만 센다. 타입에 그쪽
    값이 없으면 그쪽은 None 이고, 셀 수 없으면 통째로 None 이다."""
    ty = input_type(spot.x, env, vocab)
    if ty is None or spot.bound[0] != "num":
        return None
    k = spot.bound[1]
    if ty.values:
        low = [v for v in ty.values if (v < k if spot.below else v <= k)]
        high = [v for v in ty.values if (v >= k if spot.below else v > k)]
        return (max(low) if low else None), (min(high) if high else None)
    first = k if spot.below else k + 1                      # 위쪽의 가장 작은 정수
    high = ty.lo + max(0, -(-(first - ty.lo) // ty.step)) * ty.step
    low = ty.lo + ((first - 1 - ty.lo) // ty.step) * ty.step
    low = min(low, ty.lo + ((ty.hi - ty.lo) // ty.step) * ty.step)
    return (low if low >= ty.lo else None), (high if high <= ty.hi else None)


def across(spot, env, vocab):
    """경계의 값이 빠진 곳에서 경계 너머를 보는 식: 견주는 식 x 를 바꿔 넣을 식. 넘어갈 값이 타입에 없으면 None."""
    got = sides(spot, env, vocab)
    if got is not None:
        v = got[0] if spot.below else got[1]
        return None if v is None else ("num", v)
    return ("bin", "-" if spot.below else "+", spot.x, ("num", step_between(spot.x, spot.bound, env, vocab)))


def moved(conds, i, spot, env, vocab):
    """조건들 conds 에서 i 번째 조건의 경계 spot 을 옮긴 새 조건들. 없는 조건(None)은 참이다."""
    old = conds[i]
    new = put(old, spot.path, spot.flipped())
    gained, lost = ("and", new, ("not", old)), ("and", old, ("not", new))
    over = across(spot, env, vocab)
    out = []
    for j, c in enumerate(conds):
        if j == i:
            out.append(new)
            continue
        c = TRUE if c is None else c
        kept = ("and", c, ("not", gained))
        out.append(kept if over is None else ("or", kept, ("and", lost, swap(c, spot.x, over))))
    return out


def lone(c):
    """조건이 비교나 between 하나(또는 그 부정)이면 그것이 견주는 식, 아니면 None."""
    while c is not None and c[0] == "not":
        c = c[1]
    got = spots(c)
    return got[0].x if got and not got[0].path else None


def same_line(conds):
    """조건들이 모두 같은 식 하나를 견준 비교 하나씩인가. 그러면 같은 경계를 어느 갈래에서 옮겨도 같은 변이다."""
    xs = [lone(c) for c in conds]
    return xs[0] is not None and all(x == xs[0] for x in xs)


def paired(conds, grammar=2):
    """한 칸의 두 조건이 구문으로 배타와 덮음을 아는 짝인가(G 와 not G, 결정 199의 두 짝. audit 의 "겹침·빈틈"과 같은 잣대)."""
    from .closure import other_pair
    if len(conds) != 2:
        return False
    a, b = conds
    return a == ("not", b) or b == ("not", a) or (grammar == 2 and bool(other_pair(a, b)))


def said(spot):
    """경계의 비교를 원문의 꼴로 적은 글."""
    from .function import spelled
    return spelled(spot.node)
