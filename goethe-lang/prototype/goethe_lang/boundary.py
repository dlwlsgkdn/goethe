# -*- coding: utf-8 -*-
"""경계를 한 자리 옮긴 변이(2단계의 마, 제안 문서 17.3 의 할 일 8).

함수의 갈래, 결정표의 행, 생애 주기 한 칸(reactions 표에서는 한 사건)의 여러 갈래는 "조건 하나와 결과 하나"의 쌍으로 펼친
것(8절)이라 경계도 같은 꼴로 옮긴다. 갈래 하나의 비교 하나(at least 와 more than, at most 와 less than, between 의 한 끝)를
맞바꾸면 그 갈래의 조건만 바뀌어 빈틈이나 겹침이 되고, 그런 변이는 늘 갈래의 검사가 기각한다. 사람에게 물을 것이 남지 않는다
(평가 보고서 2026-12-04 의 5절 (B)). 그래서 이웃한 갈래의 조건을 함께 옮긴다(moved).

  갈래 i 의 조건 C 에서 비교 하나를 바꾼 조건이 C' 이면 답이 바뀌는 곳은 견주는 식 x 가 경계의 값인 곳 가운데 C 와 C' 의 답이
  다른 곳뿐이다. 거기서 다른 갈래 j 의 조건 D 는 D* 로 바뀌고 나머지에서는 그대로다. D* 는 D 가 x 를 견준 비교들의 답을 x 가
  경계 바로 건너편의 값일 때의 답으로 바꾼 것이다(shifted). x 를 읽는 다른 비교(x at least y 따위)는 제 값으로 본다.

경계 너머의 갈래가 없으면 빈틈이 남고 그 변이는 갈래의 검사가 기각한다. equals 와 is one of 에는 경계가 없어 옮기지 않는다.
비교는 and, or, not, whenever, exactly when 을 지나 찾고, 부름의 인자와 for every 의 몸에서는 찾지 않는다(가장 좁은 꼴)."""
from math import gcd

from .ir import walk
from .numeric import grid, interval, value_set

FLIP = {"at least": "more than", "more than": "at least",
        "at most": "less than", "less than": "at most"}
# 경계 R 을 L 이 넘는 쪽. at least 와 less than 의 경계는 R 바로 아래와 R 사이이고, at most 와 more than 은 R 과 R 바로 위 사이다
BELOW = ("at least", "less than")
MIRROR = {"at least": "at most", "at most": "at least", "more than": "less than", "less than": "more than"}
JOINS = ("and", "or", "not", "implies", "iff")
TRUE = ("cmp", "equals", ("num", 0), ("num", 0))
TEST = {"at least": lambda d: d >= 0, "more than": lambda d: d > 0, "at most": lambda d: d <= 0, "less than": lambda d: d < 0,
        "equals": lambda d: d == 0, "is not": lambda d: d != 0}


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
    """조건 e 안의 경계들(적힌 차례). 값의 자리에 적은 조건(예·아니오인 결과)은 since 를 뗀 것을 본다."""
    if e is None:
        return []
    if e[0] == "since":
        return spots(e[1], path + (1,))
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


def sides(spot, env, vocab):
    """경계의 양쪽 값 (아래쪽, 위쪽): 견주는 식이 가질 수 있는 값 가운데 경계에 가장 가까운 것. 그쪽에 값이 없으면 그쪽은 None 이다.
    경계의 식이 정수 리터럴일 때만 세고, 아니면 통째로 None 이다. 가질 수 있는 값은 value_set(one of 타입)이나, 눈금(grid)과
    한계(interval)에서 읽는다."""
    if spot.bound[0] != "num":
        return None
    first = spot.bound[1] if spot.below else spot.bound[1] + 1      # 위쪽의 가장 작은 정수
    values = value_set(spot.x, env, vocab)
    if values is not None:
        low, high = [v for v in values if v < first], [v for v in values if v >= first]
        return (max(low) if low else None), (min(high) if high else None)
    step, whole = grid(spot.x, env, vocab) or 1, interval(spot.x, env, vocab)
    low, high = (first - 1) // step * step, -(-first // step) * step
    if whole is not None:       # 한계 밖의 값은 없는 값이다. 경계가 한계 밖이면 가장 가까운 끝까지 당긴다
        low, high = min(low, whole[1] // step * step), max(high, -(-whole[0] // step) * step)
        return (low if low >= whole[0] else None), (high if high <= whole[1] else None)
    return low, high


def across(spot, env, vocab):
    """경계의 값이 옮겨 가는 쪽에서 가장 가까운 값(리터럴 경계). 그쪽에 값이 없으면 한 자리 건너의 없는 값이다."""
    got = sides(spot, env, vocab)[0 if spot.below else 1]
    return got if got is not None else spot.bound[1] + (-1 if spot.below else 1)


def shifted(e, spot, env, vocab):
    """조건 e 가 spot 의 식 x 를 견준 비교마다, x 가 경계의 값일 때의 답을 경계 바로 건너편의 값일 때의 답으로 바꾼 조건. 바뀌는
    비교가 없으면 e 그대로(같은 객체)다. 같은 경계를 적은 비교는 포함과 배제만 바뀐다."""
    literal = spot.bound[0] == "num"
    at = spot.bound[1] if literal else 0
    to = across(spot, env, vocab) if literal else -1 if spot.below else 1
    here = ("cmp", "equals", spot.x, spot.bound)

    def fixed(node, was, now):
        return node if was == now else ("or", here, node) if now else ("and", node, ("not", here))

    def one(op, left, right):
        """비교 하나. spot 의 식을 견준 것이 아니면 None."""
        turned = {} if left == spot.x else MIRROR
        x, y = (left, right) if left == spot.x else (right, left)
        if x != spot.x or (y[0] != "num" if literal else y != spot.bound):
            return None
        test, k = TEST[turned.get(op, op)], y[1] if literal else 0
        was, now = test(at - k), test(to - k)
        node = ("cmp", op, left, right)
        return ("cmp", FLIP[op], left, right) if was != now and op in FLIP and k == at else fixed(node, was, now)

    def go(e):
        if e[0] in JOINS:
            new = tuple(go(x) for x in e[1:])
            return e if all(x is y for x, y in zip(new, e[1:])) else (e[0],) + new
        if e[0] == "cmp":
            new = one(*e[1:4])
            return e if new is None or new == e else new
        if e[0] == "between" and e[1] == spot.x:
            ends = [("at least" if e[4] else "more than", e[2]), ("at most" if e[5] else "less than", e[3])]
            new = [one(op, e[1], k) or ("cmp", op, e[1], k) for op, k in ends]
            if all(n == ("cmp", op, e[1], k) for n, (op, k) in zip(new, ends)):
                return e
            if all(n[0] == "cmp" for n in new):
                return e[:4] + (new[0][1] == "at least", new[1][1] == "at most")
            return ("and", new[0], new[1])
        if e[0] == "oneof" and e[1] == spot.x and literal:
            new = fixed(e, at in e[2], to in e[2])
            return e if new == e else new
        return e
    return go(e)


def plain(e, x):
    """조건 e 가 식 x 를 비교의 한쪽으로만 읽는가. 부름의 인자 따위로 읽으면 shifted 가 그 답을 바꾸지 못한다."""
    if e[0] in JOINS:
        return all(plain(y, x) for y in e[1:])
    if e[0] in ("cmp", "between", "oneof"):
        parts = {"cmp": e[2:4], "between": e[1:4], "oneof": e[1:2]}[e[0]]
        return all(p == x or not any(n == x for n in walk(p)) for p in parts)
    return not any(n == x for n in walk(e))


def moved(conds, i, spot, env, vocab):
    """조건들 conds 에서 i 번째 조건의 경계 spot 을 옮긴 새 조건들. 없는 조건(None)은 참이다. 바뀌지 않는 조건은 그대로 둔다."""
    old = conds[i]
    new = put(old, spot.path, spot.flipped())
    gained, lost = ("and", new, ("not", old)), ("and", old, ("not", new))
    rest = {j: TRUE if c is None else c for j, c in enumerate(conds) if j != i}
    there = {j: shifted(c, spot, env, vocab) for j, c in rest.items()}
    # 갈래가 x 를 부름의 인자로 읽으면(Big(n: x)) 그 답은 x 를 건너편 값으로 바꿔 넣어 본다. 잃은 곳을 맡는 갈래가 없을 때만이다
    over = ("num", across(spot, env, vocab)) if spot.bound[0] == "num" else \
        ("bin", "-" if spot.below else "+", spot.x, ("num", step_between(spot.x, spot.bound, env, vocab)))
    blind = {j for j, c in rest.items() if not plain(c, spot.x)}
    out = []
    for j, c in enumerate(conds):
        if j == i:
            out.append(new)
        elif there[j] is rest[j] and not blind:
            out.append(c)
        else:
            take = there[j]
            if j in blind:
                nobody = TRUE
                for d in there.values():
                    nobody = ("and", nobody, ("not", d))
                take = ("or", take, ("and", nobody, swap(rest[j], spot.x, over)))
            out.append(("or", ("and", rest[j], ("not", ("or", gained, lost))), ("and", lost, take)))
    return out


def other_end(spot):
    """between 의 한 끝을 옮길 때 남는 다른 끝의 비교. between 이 아니면 None."""
    n = spot.node
    if spot.end is None:
        return None
    return ("cmp", "at most" if n[5] else "less than", n[1], n[3]) if spot.end == "lo" else \
        ("cmp", "at least" if n[4] else "more than", n[1], n[2])


def sole(spot, cond):
    """조건 cond 에서 경계 spot 만 답을 가르는 곳의 조건들(글의 모음). 이음을 지나며, 이 비교의 답이 전체의 답을 바꾸려면 곁의
    조건이 어떠해야 하는지를 모은다. 경계의 값이 답을 정하는 곁의 비교는 뺀다."""
    out = set()

    def need(e, yes):
        if e[0] == "not":
            return need(e[1], not yes)
        if e[0] == ("and" if yes else "or"):
            need(e[1], yes)
            return need(e[2], yes)
        if spot.bound[0] == "num":      # 같은 식을 리터럴과 견준 곁의 비교는 경계의 값에서 답이 정해져 있다
            k = spot.bound[1]
            if e[0] == "cmp" and e[2] == spot.x and e[3][0] == "num" and TEST[e[1]](k - e[3][1]) == yes:
                return None
            if e[0] == "oneof" and e[1] == spot.x and (k in e[2]) == yes:
                return None
        out.add((yes, repr(e)))
        return None

    def go(e, path):
        if not path:
            return need(other_end(spot), True) if spot.end is not None else None
        k, at = e[0], path[0]
        if k in ("and", "or", "implies"):
            need(e[3 - at], k == "and" or k == "implies" and at == 2)
        return go(e[at], path[1:])
    go(cond, spot.path)
    return frozenset(out)


def cut(spot):
    """경계 하나의 이름. 견주는 식, 경계의 식, 경계의 값이 어느 쪽으로 옮겨 가는가가 같으면 같은 경계다(at least 5 와 less than 5)."""
    a, b, below = repr(spot.x), repr(spot.bound), spot.below
    return (a, b, below) if spot.bound[0] == "num" or a <= b else (b, a, not below)


def alone(spot, cond, env, vocab):
    """조건 cond 에서 경계의 값과 그 건너편의 값을 가르는 비교가 이 경계 하나인가."""
    rest = put(cond, spot.path, other_end(spot) or TRUE)
    return shifted(rest, spot, env, vocab) is rest


def groups(conds, envs, vocab):
    """조건들의 경계를 같은 변이끼리 묶은 것 [(갈래의 자리, 경계, [(갈래의 자리, 경계)…])]. 같은 경계를 이웃한 갈래가 저마다 적으면
    어느 쪽에서 옮겨도 같은 변이다. 같은 경계이고 그 경계만 답을 가르는 곳(sole)도 같을 때만 묶는다. 한 조건에 경계의 두 값을
    가르는 비교가 더 있으면(alone) 묶지 않는다. envs 는 조건마다의 환경이다."""
    out = {}
    for i, (c, env) in enumerate(zip(conds, envs)):
        for k, s in enumerate(spots(c)):
            key = (cut(s), sole(s, c)) if alone(s, c, env, vocab) else (i, k)
            out.setdefault(key, []).append((i, s))
    return [(*got[0], got) for got in out.values()]


def together(questions):
    """물을 것 가운데 같은 경계를 옮긴 것이고 입력(시나리오)과 두 답의 글까지 같은 것을 하나로 묶는다. 그 입력에 답한 예시는 그것들을
    모두 기각하므로 한 번만 묻는다. questions 는 [(경계의 이름이나 None, 묻는 글들의 짝, 대상, 나머지)] 다."""
    out, at = [], {}
    for name, shown, target, rest in questions:
        key = (name, shown)
        if name is not None and key in at:
            out[at[key]][0].append(target)
            continue
        at[key] = len(out)
        out.append(([target], rest))
    return [(", ".join(targets), rest) for targets, rest in out]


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
