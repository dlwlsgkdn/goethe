# -*- coding: utf-8 -*-
"""진술의 실행 의미: 식의 평가(ev)와, 상태 하나에 사건 하나를 넣은 결과(Model.step).

상태는 (주문마다의 상태, 재고마다의 예약 수, 추적하는 사건의 횟수)의 튜플이다.
탐색, 구현 대조, 변이, diff, 감시가 모두 이 모델 위에서 돈다.
"""
from collections import namedtuple

from .errors import GoetheError, WDViolation
from .ir import walk


# ───────────────────────── 식의 평가 ─────────────────────────

def ev(e, env, v):
    k = e[0]
    if k == "num":
        return e[1]
    if k == "var":
        n = e[1]
        if n in env:
            return env[n]
        if n in v.m.world.orders:
            return ("order", n)
        if n in v.m.enums or n in v.m.world.stocks:
            return n
        raise GoetheError("unknown-name", name=n)
    if k == "field":
        return v.m.field(v.st, ev(e[1], env, v), e[2])
    if k == "bin":
        a, b = ev(e[2], env, v), ev(e[3], env, v)
        if e[1] == "+":
            return a + b
        if a - b < 0:
            raise WDViolation("subtraction", a=a, b=b)
        return a - b
    if k == "cmp":
        a, b = ev(e[2], env, v), ev(e[3], env, v)
        op = e[1]
        if op == "equals":
            return a == b
        return {"at least": a >= b, "at most": a <= b, "more than": a > b, "less than": a < b}[op]
    if k == "oneof":
        return ev(e[1], env, v) in e[2]
    if k == "not":
        return not ev(e[1], env, v)
    if k == "and":
        return ev(e[1], env, v) and ev(e[2], env, v)
    if k in ("forall", "forsome"):
        items = v.m.coll(v.st, e[2], env, v)
        f = all if k == "forall" else any
        return f(ev(e[3], {**env, e[1]: x}, v) for x in items)
    if k == "count":
        return v.m.count(v.st, e[1], ev(e[2], env, v)[1])
    if k == "sum":
        total = 0
        for x in v.m.coll(v.st, e[3], env, v):
            env2 = {**env, e[2]: x}
            if e[4] is None or ev(e[4], env2, v):
                total += ev(e[1], env2, v)
        return total
    if k == "stockof":
        return ("stock", ev(e[1], env, v))
    if k == "call":
        d = v.m.vocab.defines.get(e[1])
        if d is None:
            raise GoetheError("unknown-define", name=e[1])
        args = [ev(a, env, v) for a in e[2]]
        return ev(d["expr"], dict(zip(d["params"], args)), v)
    raise GoetheError("bad-node", node=k)


# ───────────────────────── 모델 ─────────────────────────

Res = namedtuple("Res", "st em row kind info")


class View:
    def __init__(self, model, st):
        self.m, self.st = model, st


class Model:
    CAP = 3  # 사건 횟수는 여기서 포화시킨다. 탐색을 유한하게 유지하기 위한 프로토타입의 제한.

    def __init__(self, vocab, feat, world, extra_tracked=()):
        self.vocab, self.f, self.world, self.enums = vocab, feat, world, vocab.enums
        self.order_ids, self.skus = list(world.orders), list(world.stocks)
        self.oidx = {o: i for i, o in enumerate(self.order_ids)}
        self.sidx = {s: i for i, s in enumerate(self.skus)}
        self.constraints = [a["constraint"] for a in feat.assumptions if a["constraint"]] + feat.timers
        tracked = set(extra_tracked)
        for c in self.constraints:
            tracked.update(c["events"])
            tracked.add(c["after"])
        exprs = [i["expr"] for i in feat.invariants] + [w["expr"] for w in feat.within]
        exprs += [e["expect"] for e in feat.examples]
        for e in exprs:
            tracked.update(n[1] for n in walk(e) if n[0] == "count")
        tracked.update(w["event"] for w in feat.within)
        self.tracked = sorted(tracked)
        self.cidx = {(e, o): i for i, (e, o) in
                     enumerate((e, o) for e in self.tracked for o in self.order_ids)}
        self.constraint_for = {e: c for c in self.constraints for e in c["events"]}
        self.rows = {}
        for r in feat.rows:
            for s in r["in"]:
                for e in r["on"]:
                    self.rows.setdefault((s, e), []).append(r)

    def initial(self):
        return (tuple(self.vocab.states[0] for _ in self.order_ids),
                tuple(0 for _ in self.skus), tuple(0 for _ in self.cidx))

    def ostate(self, st, o):
        return st[0][self.oidx[o]]

    def reserved(self, st, sku):
        return st[1][self.sidx[sku]]

    def count(self, st, evn, o):
        i = self.cidx.get((evn, o))
        if i is None:
            raise GoetheError("untracked-count", event=evn)
        return st[2][i]

    def observe(self, st):
        return ({o: self.ostate(st, o) for o in self.order_ids},
                {s: self.reserved(st, s) for s in self.skus})

    def field(self, st, val, name):
        kind = val[0] if isinstance(val, tuple) else None
        if kind == "order":
            if name == "state":
                return self.ostate(st, val[1])
            if name == "lines":
                return [("line", val[1], i) for i in range(len(self.world.orders[val[1]]))]
        if kind == "line":
            sku, qty = self.world.orders[val[1]][val[2]]
            if name == "sku":
                return sku
            if name == "quantity":
                return qty
        if kind == "stock":
            if name == "sku":
                return val[1]
            if name == "on_hand":
                return self.world.stocks[val[1]]
            if name == "reserved":
                return self.reserved(st, val[1])
        raise GoetheError("unknown-field", name=name)

    def coll(self, st, c, env, v):
        if c[0] == "orders":
            return [("order", o) for o in self.order_ids if c[1] is None or self.ostate(st, o) in c[1]]
        if c[0] == "stocks":
            return [("stock", s) for s in self.skus]
        if c[0] == "linesof":
            return [ln for o in self.coll(st, c[1], env, v) for ln in self.field(st, o, "lines")]
        return ev(c[1], env, v)

    def entities_for(self, param):
        if param == "stock":
            return [("stock", s) for s in self.skus]
        if param == "order":
            return [("order", o) for o in self.order_ids]
        return []

    def constraint_ok(self, st, c, o):
        return (self.count(st, c["after"], o) >= 1
                and sum(self.count(st, e, o) for e in c["events"]) < c["max"])

    def step(self, st, evn, o):
        os_, rs, cs = list(st[0]), list(st[1]), list(st[2])

        def bump(e):
            i = self.cidx.get((e, o))
            if i is not None:
                cs[i] = min(self.CAP, cs[i] + 1)

        c = self.constraint_for.get(evn)
        if c and not self.constraint_ok(st, c, o):
            em = [(a, o) for a in c["broken_emits"]]
            for a, _ in em:
                bump(a)
            return Res((st[0], st[1], tuple(cs)), em, None, "broken", c["id"])
        cur = os_[self.oidx[o]]
        rows = self.rows.get((cur, evn), [])
        if not rows:
            return Res(st, [], None, "no-row", (cur, evn))
        special = [r for r in rows if r["kind"] != "transition"]
        if special:
            r = special[0]
            if r["kind"] == "ignored":
                bump(evn)
                return Res((st[0], st[1], tuple(cs)), [], r["id"], "ignored", None)
            return Res(st, [], r["id"], r["kind"], r.get("handler"))
        v, env = View(self, st), {"order": ("order", o)}
        hit = [r for r in rows if r["guard"] is None or ev(r["guard"], env, v)]
        if len(hit) != 1:
            return Res(st, [], None, "guard-error", [r["id"] for r in hit])
        r = hit[0]
        bump(evn)
        os_[self.oidx[o]] = r["next"]
        em = []
        for name, per in r["emits"]:
            lines = self.field(st, ("order", o), "lines") if per else [None]
            for ln in lines:
                env2 = dict(env)
                if ln is not None:
                    env2["line"] = ln
                    em.append((name, o, self.field(st, ln, "sku"), self.field(st, ln, "quantity")))
                else:
                    em.append((name, o))
                bump(name)
                eff = self.vocab.events.get(name, {}).get("effect")
                if eff:
                    sku = ev(eff[0], env2, v)
                    i = self.sidx[sku]
                    rs[i] += eff[1] * ev(eff[2], env2, v)
                    if rs[i] < 0:
                        raise WDViolation("reserved", sku=sku)
        return Res((tuple(os_), tuple(rs), tuple(cs)), em, r["id"], "transition", None)


def safe_step(m, st, evn, o):
    try:
        return m.step(st, evn, o)
    except WDViolation as w:
        return Res(st, [], None, "wd", str(w))
