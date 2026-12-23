# -*- coding: utf-8 -*-
"""경계를 한 자리 옮긴 변이(2단계의 마, 제안 문서 17.3 의 할 일 8).

함수의 갈래, 결정표의 행, 생애 주기 한 칸(reactions 표에서는 한 사건)의 여러 갈래는 "조건 하나와 결과 하나"의 쌍으로 펼친
것(8절)이라 경계도 같은 꼴로 옮긴다. 갈래 하나의 비교 하나(at least 와 more than, at most 와 less than, between 의 한 끝)를
맞바꾸면 그 갈래의 조건만 바뀌어 빈틈이나 겹침이 되고, 그런 변이는 늘 갈래의 검사가 기각한다. 사람에게 물을 것이 남지 않는다
(평가 보고서 2026-12-04 의 5절 (B)). 그래서 이웃한 갈래의 조건을 함께 옮긴다(moved).

  갈래 i 의 조건 C 에서 비교 하나를 바꾼 조건이 C' 이면 답이 바뀌는 곳은 견주는 식 x 가 경계의 값인 곳 가운데 C 와 C' 의 답이
  다른 곳뿐이다. 거기서 다른 갈래 j 의 조건 D 는 D* 로 바뀌고 나머지에서는 그대로다. D* 는 D 에서 이 경계의 식을 견준 비교들의
  답을 그 식이 경계 바로 건너편의 값일 때의 답으로 바꾼 것이다(shifted). x 를 읽는 다른 비교(x at least y 따위)는 제 값으로 본다.

이 경계의 식을 견준 비교인지는 글이 아니라 두 항의 차로 가린다(line). 차를 변하는 부분과 상수로 풀어 변하는 부분이 같으면 같은
식을 견준 것이다: n less than 10 과 n at least 10, n at most m 과 n at least (m + 1), (total + 5) at most 25 와 total at least 30.

경계 너머의 갈래가 없으면 빈틈이 남고 그 변이는 갈래의 검사가 기각한다. equals 와 is one of 에는 경계가 없어 옮기지 않는다.
비교는 and, or, not, whenever, exactly when 을 지나 찾고, 부름의 인자와 for every 의 몸에서는 찾지 않는다(가장 좁은 꼴)."""
from collections import namedtuple
from fractions import Fraction
from itertools import product
from math import gcd
from weakref import WeakKeyDictionary

from .errors import WDViolation
from .ir import walk
from .model import View, ev
from .numeric import ROUND, VALUE_OF, Units, callee, grid, interval, value_env

FLIP = {"at least": "more than", "more than": "at least",
        "at most": "less than", "less than": "at most"}
# 경계의 값이 두 항의 차가 작은 쪽으로 옮겨 가는 비교. at least 와 less than 의 경계는 같은 값 바로 아래에, at most 와 more than 은
# 바로 위에 있다
BELOW = ("at least", "less than")
JOINS = ("and", "or", "not", "implies", "iff")
TRUE = ("cmp", "equals", ("num", 0), ("num", 0))
TEST = {"at least": lambda d: d >= 0, "more than": lambda d: d > 0, "at most": lambda d: d <= 0, "less than": lambda d: d < 0,
        "equals": lambda d: d == 0, "is not": lambda d: d != 0}
SOME = 4_096        # 식이 가질 수 있는 값을 모두 세려고 넣어 볼 값의 짝의 상한. 넘으면 눈금과 양 끝으로 본다
SUMS = {"times": lambda a, b: a * b, "larger": max, "smaller": min, "rem": lambda a, b: a % abs(b), "div": None}
LIMIT = 20_000      # empty 가 넣어 볼 값의 짝의 상한

# 두 항의 차 left - right 를 k × 변하는 부분 + c 로 푼 것. name 은 변하는 부분의 이름, terms 는 그 식과 배수들이다
Line = namedtuple("Line", "name terms k c")


def linear(e):
    """식 e 를 ({식의 글: (식, 배수)}, 상수)로 푼 것. 더하기, 빼기, 리터럴을 곱한 times 만 풀고 나머지는 통째로 변하는 식이다."""
    if e[0] == "num":
        return {}, e[1]
    if e[0] in ("as", "since"):
        return linear(e[1])
    if e[0] == "bin":
        (a, c), (b, d), sign = linear(e[2]), linear(e[3]), 1 if e[1] == "+" else -1
        out = dict(a)
        for name, (x, k) in b.items():
            out[name] = (x, out.get(name, (x, 0))[1] + sign * k)
        return {n: (x, k) for n, (x, k) in out.items() if k}, c + sign * d
    if e[0] == "times":
        for a, b in ((e[1], e[2]), (e[2], e[1])):
            (one, k), (two, c) = linear(a), linear(b)
            if not one:
                return {n: (x, k * m) for n, (x, m) in two.items() if k}, k * c
    if e[0] in ("times", "larger", "smaller") and repr(e[2]) < repr(e[1]):      # a times b 와 b times a 는 같은 식이다
        return {repr((e[0], e[2], e[1]) + e[3:]): (e, 1)}, 0
    return {repr(e): (e, 1)}, 0


def line(left, right):
    """두 항의 차를 푼 Line. 변하는 부분이 같은 비교끼리 이름이 같도록 배수를 나누고 첫 배수를 양수로 둔다. 변하는 것이 없으면
    None."""
    terms, c = linear(("bin", "-", left, right))
    if not terms:
        return None
    terms = sorted(terms.items())
    k = 0
    for _, (_, m) in terms:
        k = gcd(k, m)
    k = k if terms[0][1][1] > 0 else -k
    return Line(tuple((n, m // k) for n, (_, m) in terms), tuple((x, m // k) for _, (x, m) in terms), k, c)


def zero(ln):
    """두 항이 같을 때의 변하는 부분의 값(나누어떨어지지 않으면 분수. 그런 값은 없다)."""
    return Fraction(-ln.c, ln.k)


class Spot:
    """조건 안의 경계 하나. path 는 이음(and, or, not 따위)을 지나는 자리의 차례, node 는 비교나 between, end 는 between 의
    끝("lo", "hi". 비교이면 None)이다. x 와 bound 는 견주는 식과 경계의 식, line 은 그 차를 푼 것, at 은 경계의 값에서 line 의
    변하는 부분의 값, below 는 경계의 값이 그 값이 작아지는 쪽으로 옮겨 가는가다."""

    def __init__(self, path, node, end=None):
        self.path, self.node, self.end = path, node, end
        if end is None:
            op, self.x, self.bound = node[1:4]
            # 견줄 식을 오른쪽에 둔 비교(10 at least n)는 왼쪽으로 옮겨 적는다
            if self.x[0] == "num" and self.bound[0] != "num":
                self.x, self.bound = self.bound, self.x
            self.line, below = line(*node[2:4]), op in BELOW
        else:
            self.x, self.bound = node[1], node[2 if end == "lo" else 3]
            self.line, below = line(self.x, self.bound), end == "lo"
        if self.line is not None:
            self.at, self.below = zero(self.line), below == (self.line.k > 0)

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
    """조건 e 안의 경계들(적힌 차례). 값의 자리에 적은 조건(예·아니오인 결과)은 since 를 뗀 것을 본다. 두 항의 차가 변하지 않는
    비교에는 경계가 없다."""
    if e is None:
        return []
    if e[0] == "since":
        return spots(e[1], path + (1,))
    if e[0] in JOINS:
        return [s for i, x in enumerate(e[1:], 1) for s in spots(x, path + (i,))]
    out = [Spot(path, e)] if e[0] == "cmp" and e[1] in FLIP else \
        [Spot(path, e, "lo"), Spot(path, e, "hi")] if e[0] == "between" else []
    return [s for s in out if s.line is not None]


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


class Values:
    """식 하나가 선언된 전체에서 가질 수 있는 값들. 셀 수 있으면 모두(some, 차례대로)이고, 아니면 first 에서 step 씩 떨어진 것
    가운데 lo 와 hi 사이의 것이다(모르는 끝은 None)."""

    def __init__(self, some=None, first=0, step=1, lo=None, hi=None):
        self.some, self.first, self.step, self.lo, self.hi = some, first, step, lo, hi

    def under(self, v, same=False):
        """v 보다 작은(same 이면 같은 것도) 값 가운데 가장 큰 것. 없으면 None."""
        if self.some is not None:
            return max((x for x in self.some if x < v or same and x == v), default=None)
        if self.hi is not None and v > self.hi:
            return self.hi
        x = self.first + (v - self.first) // self.step * self.step
        x = x - self.step if x == v and not same else x
        return x if self.lo is None or x >= self.lo else None

    def over(self, v, same=False):
        """v 보다 큰(same 이면 같은 것도) 값 가운데 가장 작은 것. 없으면 None."""
        if self.some is not None:
            return min((x for x in self.some if x > v or same and x == v), default=None)
        if self.lo is not None and v < self.lo:
            return self.lo
        x = self.first - (self.first - v) // self.step * self.step
        x = x + self.step if x == v and not same else x
        return x if self.hi is None or x <= self.hi else None


def number_type(e, env, vocab):
    """입력, 받은 값, 필드, 부름인 식의 수 타입. 모르면 None."""
    if e[0] == "var" and isinstance(env.get(e[1]), tuple):
        return vocab.types.get(env[e[1]][1])
    if e[0] == "field":
        owner = Units(vocab, None).entity(e[1], env)
        return vocab.types.get(vocab.field_types.get((owner, e[2]))) if owner else None
    if e[0] == "call":
        d = callee(vocab, e[1])
        return vocab.types.get((d.get("result") or "").split(",")[0].strip()) if d else None
    return None


def leaves(e, env, vocab, out):
    """셈으로 이은 식 e 의 끝(입력, 받은 값, 필드, 부름)의 타입을 out 에 {끝의 글: 타입}으로 모은다. 타입을 모르는 끝(횟수 따위)이
    있으면 False."""
    if e[0] == "num":
        return True
    if e[0] in ("as", "since"):
        return leaves(e[1], env, vocab, out)
    if e[0] in SUMS or e[0] == "bin":
        return all([leaves(x, env, vocab, out) for x in (e[2:4] if e[0] == "bin" else e[1:3])])
    ty = number_type(e, env, vocab)
    if ty is not None:
        out[repr(e)] = ty
    return ty is not None


def total(e, at):
    """셈으로 이은 식 e 의 값(걸음의 model.ev 와 같은 셈). at 은 {끝의 글: 값}이다. 0 으로 나누면 None."""
    if e[0] == "num":
        return e[1]
    if e[0] in ("as", "since"):
        return total(e[1], at)
    if e[0] not in SUMS and e[0] != "bin":
        return at[repr(e)]
    a, b = (total(x, at) for x in (e[2:4] if e[0] == "bin" else e[1:3]))
    if a is None or b is None or b == 0 and e[0] in ("div", "rem"):
        return None
    if e[0] == "bin":
        return a + b if e[1] == "+" else a - b
    return SUMS[e[0]](a, b) if e[0] != "div" else ROUND[e[3]](Fraction(a, b) / e[4]) * e[4]


def every_value(e, env, vocab):
    """식 e 가 선언된 전체에서 가질 수 있는 값 모두(차례대로). 끝마다 그 타입의 값을 모두 넣어 셈한다. 타입을 모르는 끝이 있거나 값의
    짝이 SOME 을 넘으면 None."""
    ends, n = {}, 1
    if not leaves(e, env, vocab, ends):
        return None
    for ty in ends.values():
        n *= len(ty.values) if ty.values else (ty.hi - ty.lo) // ty.step + 1
    if n > SOME:
        return None
    got = {total(e, dict(zip(ends, vs))) for vs in
           product(*(ty.values or range(ty.lo, ty.hi + 1, ty.step) for ty in ends.values()))}
    return sorted(got - {None})


def of_term(e, env, vocab):
    """변하는 식 하나의 값들."""
    ty = number_type(e, env, vocab)
    some = (ty.values and sorted(ty.values)) if ty is not None else every_value(e, env, vocab)
    if some:
        return Values(some)
    if ty is not None:
        whole = range(ty.lo, ty.hi + 1, ty.step)        # 넓은 타입의 len 은 OverflowError 라 양 끝으로 셈한다
        return Values(None, whole[0], ty.step, whole[0], whole[-1])
    step, whole = grid(e, env, vocab) or 1, interval(e, env, vocab)
    if whole is None:
        return Values(None, 0, step)
    lo, hi = -(-whole[0] // step) * step, whole[1] // step * step
    return Values(None, lo, step, lo, hi) if lo <= hi else Values([])


REACHED = WeakKeyDictionary()       # 어휘마다 센 값들 {(Line 의 이름, 환경): Values}. 같은 식을 조건마다 다시 세지 않는다


def reach(ln, env, vocab):
    """Line 의 변하는 부분이 선언된 전체에서 가질 수 있는 값들."""
    seen, key = REACHED.setdefault(vocab, {}), (ln.name, frozenset(env.items()))
    if key not in seen:
        seen[key] = reached(ln, env, vocab)
    return seen[key]


def reached(ln, env, vocab):
    ends = [{} for _ in ln.terms]
    for (x, _), got in zip(ln.terms, ends):
        leaves(x, env, vocab, got)
    if sum(map(len, ends)) > len({n for got in ends for n in got}):     # 항들이 같은 입력을 읽으면(price + price times qty) 함께 센다
        whole = ("num", 0)
        for x, k in ln.terms:
            whole = ("bin", "+", whole, ("times", ("num", k), x))
        some = every_value(whole, env, vocab)
        if some:
            return Values(some)
    parts, n = [], 1
    for x, k in ln.terms:
        got = of_term(x, env, vocab)
        parts.append((got, k))
        n = None if n is None or got.some is None and got.lo is None else \
            n * (len(got.some) if got.some is not None else (got.hi - got.lo) // got.step + 1)
    if n is not None and n <= SOME:
        lists = [[k * v for v in (g.some if g.some is not None else range(g.lo, g.hi + 1, g.step))] for g, k in parts]
        return Values(sorted({sum(vs) for vs in product(*lists)}))
    first, step, lo, hi = 0, 0, 0, 0
    for g, k in parts:
        if g.some is not None:
            first, a, b = first + k * g.some[0], g.some[0], g.some[-1]
            for v in g.some:
                step = gcd(step, k * (v - g.some[0]))
        else:
            first, a, b, step = first + k * g.first, g.lo, g.hi, gcd(step, k * g.step)
        a, b = (a, b) if k > 0 else (b, a)
        lo = None if lo is None or a is None else lo + k * a
        hi = None if hi is None or b is None else hi + k * b
    return Values(None, first, step, lo, hi)


def around(spot, env, vocab):
    """경계의 양쪽 값 (아래쪽, 위쪽): line 의 변하는 부분이 가질 수 있는 값 가운데 경계에 가장 가까운 것. 그쪽에 값이 없으면 None."""
    got = reach(spot.line, env, vocab)
    return (got.under(spot.at), got.over(spot.at, True)) if spot.below else (got.under(spot.at, True), got.over(spot.at))


def sides(spot, env, vocab):
    """경계의 양쪽 값 (작은 쪽, 큰 쪽). 경계의 식이 리터럴이면 견주는 식의 값이고, 아니면 견주는 식에서 경계의 식을 뺀 값이다."""
    ln = line(spot.x, spot.bound)
    add = ln.c + (spot.bound[1] if spot.bound[0] == "num" else 0)
    got = [None if v is None else ln.k * v + add for v in around(spot, env, vocab)]
    return tuple(got) if ln.k > 0 else tuple(got[::-1])


def across(spot, env, vocab):
    """경계의 값이 옮겨 가는 쪽에서 가장 가까운 값(line 의 변하는 부분의). 그쪽에 값이 없으면 한 자리 건너의 없는 값이다."""
    got = around(spot, env, vocab)[0 if spot.below else 1]
    return got if got is not None else spot.at + (-1 if spot.below else 1)


def shifted(e, spot, env, vocab):
    """조건 e 가 spot 의 식을 견준 비교마다, 그 식이 경계의 값일 때의 답을 경계 바로 건너편의 값일 때의 답으로 바꾼 조건. 바뀌는
    비교가 없으면 e 그대로(같은 객체)다. 같은 경계를 적은 비교는 포함과 배제만 바뀐다."""
    to = across(spot, env, vocab)
    here = ("cmp", "equals", spot.x, spot.bound)

    def fixed(node, was, now):
        return node if was == now else ("or", here, node) if now else ("and", node, ("not", here))

    def one(node):
        """비교 하나. spot 의 식을 견준 것이 아니면 그대로다."""
        ln = line(*node[2:4])
        if ln is None or ln.name != spot.line.name:
            return node
        test = TEST[node[1]]
        was, now = test(ln.k * spot.at + ln.c), test(ln.k * to + ln.c)
        flip = was != now and node[1] in FLIP and zero(ln) == spot.at
        return ("cmp", FLIP[node[1]]) + node[2:] if flip else fixed(node, was, now)

    def go(e):
        if e[0] in JOINS:
            new = tuple(go(x) for x in e[1:])
            return e if all(x is y for x, y in zip(new, e[1:])) else (e[0],) + new
        if e[0] == "cmp":
            return one(e)
        if e[0] == "between":
            ends = [("cmp", "at least" if e[4] else "more than", e[1], e[2]),
                    ("cmp", "at most" if e[5] else "less than", e[1], e[3])]
            new = [one(n) for n in ends]
            if all(a is b for a, b in zip(new, ends)):
                return e
            if all(n[0] == "cmp" for n in new):
                return e[:4] + (new[0][1] == "at least", new[1][1] == "at most")
            return ("and", new[0], new[1])
        if e[0] == "oneof" and all(isinstance(v, int) for v in e[2]):
            ln = line(e[1], ("num", 0))
            if ln is not None and ln.name == spot.line.name:
                return fixed(e, ln.k * spot.at + ln.c in e[2], ln.k * to + ln.c in e[2])
        return e
    return go(e)


def elsewhere(e, spot):
    """조건 e 가 이 경계의 식에 든 식 하나를 이 경계의 식을 견준 비교가 아닌 데서 읽으면(부름의 인자, 다른 식과의 비교) 그
    (식, 배수), 아니면 None. shifted 는 그런 데의 답을 바꾸지 못한다."""
    if e[0] in JOINS:
        return next((got for x in e[1:] for got in [elsewhere(x, spot)] if got), None)
    if e[0] == "between":
        return elsewhere(("cmp", "at least", e[1], e[2]), spot) or elsewhere(("cmp", "at most", e[1], e[3]), spot)
    ln = line(e[2], e[3]) if e[0] == "cmp" else line(e[1], ("num", 0)) if e[0] == "oneof" else None
    if ln is not None and ln.name == spot.line.name:
        return None
    return next(((x, k) for x, k in spot.line.terms if any(n == x for n in walk(e))), None)


def moved(conds, i, spot, env, vocab):
    """조건들 conds 에서 i 번째 조건의 경계 spot 을 옮긴 새 조건들. 없는 조건(None)은 참이다. 바뀌지 않는 조건은 그대로 둔다."""
    old = conds[i]
    new = put(old, spot.path, spot.flipped())
    gained, lost = ("and", new, ("not", old)), ("and", old, ("not", new))
    rest = {j: TRUE if c is None else c for j, c in enumerate(conds) if j != i}
    there = {j: shifted(c, spot, env, vocab) for j, c in rest.items()}
    # 갈래가 그 식을 다른 데서 읽으면(부름의 인자 Big(n: x) 따위) 그 답은 식을 건너편 값으로 바꿔 넣어 본다. 잃은 곳을 맡는
    # 갈래가 없을 때만이다
    blind = {j: got for j, c in rest.items() for got in [elsewhere(c, spot)] if got}
    far = across(spot, env, vocab) - spot.at
    out = []
    for j, c in enumerate(conds):
        if j == i:
            out.append(new)
        elif there[j] is rest[j] and not blind:
            out.append(c)
        else:
            take = there[j]
            if j in blind and far % blind[j][1] == 0:
                x, by = blind[j][0], int(far / blind[j][1])
                nobody = TRUE
                for d in there.values():
                    nobody = ("and", nobody, ("not", d))
                over = ("bin", "+" if by > 0 else "-", x, ("num", abs(by)))
                take = ("or", take, ("and", nobody, swap(rest[j], x, over)))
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
        if e[0] in ("cmp", "oneof"):    # 같은 식을 견준 곁의 비교는 경계의 값에서 답이 정해져 있다
            ln = line(e[2], e[3]) if e[0] == "cmp" else line(e[1], ("num", 0))
            if ln is not None and ln.name == spot.line.name:
                d = ln.k * spot.at + ln.c
                if (TEST[e[1]](d) if e[0] == "cmp" else d in e[2]) == yes:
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
    """경계 하나의 이름. 견주는 식의 변하는 부분, 경계의 값, 그 값이 어느 쪽으로 옮겨 가는가가 같으면 같은 경계다(at least 5 와
    less than 5)."""
    return spot.line.name, spot.at, spot.below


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


def empty(cond, env, vocab, types, given=None):
    """조건 cond 에 맞는 값이 선언된 전체에도 없음을 아는가. 견주는 식의 변하는 부분마다 답이 갈리는 구간의 값을 하나씩 넣어 본다.
    변하는 부분끼리와 읽지 못하는 조건은 서로 상관없다고 보므로, True 이면 정말로 없고 False 이면 없는지 모르는 것이다. types 는
    열거인 식의 타입(이름이나 값의 목록)을 주는 함수, given 은 늘 성립하는 조건(requires)이다."""
    from .function import declared
    cuts, names = {}, {}

    def named(e):
        """열거의 값의 이름인가. 입력과 받은 값의 이름은 env 에 있다."""
        return e[0] == "var" and e[1] not in env

    def pick(x, words):
        key = repr(x)
        names.setdefault(key, (x, set()))[1].update(words)
        return lambda v: v[key] in words

    def build(e):
        if e[0] == "not":
            a = build(e[1])
            return lambda v: not a(v)
        if e[0] in JOINS:
            a, b = build(e[1]), build(e[2])
            return {"and": lambda v: a(v) and b(v), "or": lambda v: a(v) or b(v), "implies": lambda v: not a(v) or b(v),
                    "iff": lambda v: a(v) == b(v)}[e[0]]
        if e[0] == "between":
            return build(("and", ("cmp", "at least" if e[4] else "more than", e[1], e[2]),
                          ("cmp", "at most" if e[5] else "less than", e[1], e[3])))
        if e[0] == "oneof" and not all(isinstance(v, int) for v in e[2]):
            return pick(e[1], set(e[2]))
        if e[0] == "oneof":
            got = [build(("cmp", "equals", e[1], ("num", v))) for v in e[2]]
            return lambda v: any(g(v) for g in got)
        if e[0] == "cmp" and named(e[3]) and e[1] in ("equals", "is not"):
            a = pick(e[2], {e[3][1]})
            return a if e[1] == "equals" else lambda v: not a(v)
        if e[0] == "cmp":
            ln, test = line(e[2], e[3]), TEST[e[1]]
            if ln is None:
                d = linear(("bin", "-", e[2], e[3]))[1]
                return lambda v: test(d)
            cuts.setdefault(ln.name, (ln, set()))[1].add(zero(ln))
            return lambda v: test(ln.k * v[ln.name] + ln.c)
        return pick(e, {"yes"})     # 예·아니오를 내는 식이나 읽지 못하는 조건. 맨 부름과 'equals yes' 는 같은 것을 읽는다
    holds = build(cond if given is None else ("and", given, cond))
    keys, values, n = [], [], 1
    for name, (ln, ats) in cuts.items():
        got = reach(ln, env, vocab)
        keys.append(name)
        values.append({x for at in ats for x in (got.under(at), got.under(at, True), got.over(at)) if x is not None})
    for key, (x, words) in names.items():
        ty = types(x)
        whole = ("yes", "no") if words <= {"yes", "no"} else ty if isinstance(ty, list) else \
            declared(ty, vocab) if ty is not None and ty not in vocab.types else None
        keys.append(key)
        values.append(set(whole) if whole is not None else words | {None})       # None 은 적지 않은 다른 값이다
    for vs in values:
        n *= len(vs)
    return n <= LIMIT and not any(holds(dict(zip(keys, vs))) for vs in product(*values))


def together(questions):
    """물을 것 가운데 같은 경계를 옮긴 것이고 입력(시나리오)과 두 답의 글까지 같은 것을 하나로 묶는다. 그 입력에 답한 예시는 그것들을
    모두 기각하므로 한 번만 묻는다. questions 는 [(경계의 이름이나 None, 묻는 글들의 짝, 대상, 나머지)] 이고, 둘 이상을 묶은
    것에는 나머지에 묶은 변이의 수(merged)를 적는다."""
    out, at = [], {}
    for name, shown, target, rest in questions:
        key = (name, shown)
        if name is not None and key in at:
            out[at[key]][0].append(target)
            continue
        at[key] = len(out)
        out.append(([target], rest))
    return [dict(rest, target=", ".join(targets), **({"merged": len(targets)} if len(targets) > 1 else {}))
            for targets, rest in out]


def merged_text(questions):
    """질문의 수 뒤에 붙이는 글: 한 질문에 묶은 변이가 있으면 물은 변이의 수. 없으면 빈 글이다."""
    n = sum(q.get("merged", 1) for q in questions)
    return "" if n == len(questions) else f"  (변이 {n}개. 같은 경계를 옮긴 것은 한 번만 묻습니다)"


def row_edges(model, reached):
    """기능의 표의 조건의 경계마다 탐색이 양쪽 값에 닿았는가(9절의 경계 줄, 2단계의 바). [{row, cond, expr, values, missing}].
    values 는 닿은 쪽, missing 은 닿지 않은 쪽의 값이다(타입에 없는 쪽은 적지 않는다). reached 는 탐색이 도달한 상태들이고, 조건은
    탐색처럼 그 행이 선 칸의 상태에서 가정 아래에서 일어날 수 있는 사건과 연 값에서만 본다. 같은 칸들의 갈래가 같은 경계를 적으면
    처음 적은 행에 한 번 적는다. 표의 조건에 바로 적은 경계만 본다(가장 좁은 꼴. 정의와 부른 단위 안의 경계는 보지 않음)."""
    from .formatter import WRITE
    found = {}
    for r in model.f.rows:
        if r["kind"] != "transition" or r["guard"] is None:
            continue
        env = value_env(model.vocab, r)
        where = tuple(sorted((s, e) for s in r["in"] for e in r["on"]))
        for s in spots(r["guard"]):
            found.setdefault((where, s.line.name, around(s, env, model.vocab)), (r, s, env, set()))
    by = {}
    for (where, _, _), (r, s, _, got) in found.items():
        for c in where:
            by.setdefault(c, []).append((r, s, got))
    for st in reached if by else ():
        seen = View(model, st)
        for o in model.order_ids:
            for evn in model.f.received:
                here = by.get((model.ostate(st, o), evn))
                if not here or not model.allowed(st, evn, o):
                    continue
                for args in model.inputs(evn):
                    env = dict(args, **{model.subj_var: model.ref(o)})
                    for _, s, got in here:
                        try:
                            got.add(ev(s.x, env, seen) - ev(s.bound, env, seen))
                        except WDViolation:     # 값이 정해지지 않는 곳은 check 가 짚는다
                            pass
    out = []
    for r, s, env, got in found.values():
        lit = s.bound[1] if s.bound[0] == "num" else None
        both = [d for d in sides(s, env, model.vocab) if d is not None]
        got = {d + (lit or 0) for d in got}
        out.append({"row": r["id"], "cond": said(s), "expr": WRITE(s.x if lit is not None else ("bin", "-", s.x, s.bound)),
                    "values": [d for d in both if d in got], "missing": [d for d in both if d not in got]})
    return out


def said(spot):
    """경계의 비교를 원문의 꼴로 적은 글."""
    from .formatter import WRITE
    return WRITE(spot.node)
