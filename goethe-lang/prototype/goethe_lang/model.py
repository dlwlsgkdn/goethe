# -*- coding: utf-8 -*-
"""진술의 실행 의미: 식의 평가(ev)와, 상태 하나에 사건 하나를 넣은 결과(Model.step).

상태는 (생애 주기 대상의 인스턴스마다의 상태, 사건의 효과가 바꾸는 필드의 값, 추적하는 사건의 횟수)의 튜플이다.
주문 접수라면 (주문마다의 상태, 재고마다의 예약 수, 사건의 횟수)다.
탐색, 구현 대조, 변이, diff, 감시가 모두 이 모델 위에서 돈다.
"""
from collections import namedtuple

from .errors import GoetheError, WDViolation
from .ir import ITEM, walk


# ───────────────────────── 식의 평가 ─────────────────────────

def ev(e, env, v):
    k = e[0]
    if k == "num":
        return e[1]
    if k == "var":
        n = e[1]
        if n in env:
            return env[n]
        if n in v.m.oidx:
            return v.m.ref(n)
        if n in v.m.enums or n in v.m.inames:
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
        x = ev(e[2], env, v)
        return v.m.count(v.st, e[1], x[1] if isinstance(x, tuple) else x)
    if k == "sum":
        total = 0
        for x in v.m.coll(v.st, e[3], env, v):
            env2 = {**env, e[2]: x}
            if e[4] is None or ev(e[4], env2, v):
                total += ev(e[1], env2, v)
        return total
    if k == "lookup":
        return v.m.lookup(e[1], ev(e[2], env, v))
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
        self.subject, self.state_field, self.subj_var = vocab.subject, vocab.state_field, vocab.subject_var
        self.order_ids = list(world.orders)          # 생애 주기 대상의 인스턴스 (주문 접수라면 주문)
        self.oidx = {o: i for i, o in enumerate(self.order_ids)}
        self.inames = {i for recs in world.ents.values() for i in recs}   # 범위의 모든 인스턴스 이름
        subj = vocab.entities[self.subject]
        self.list_field = subj.list_field()
        self.item_fields = self.elem_fields(self.subject, self.list_field) if self.list_field else []
        self.per_line = {name for r in feat.rows for name, per in r["emits"] if per}
        # 사건의 효과가 바꾸는 필드의 칸. 주문 접수라면 재고마다의 reserved 다.
        self.dyn = [(k, i, f) for k, f in vocab.dynamic for i in world.ents.get(k, {})]
        self.didx = {d: j for j, d in enumerate(self.dyn)}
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
        self.last_saturated = []   # 마지막 step 에서 상한 CAP 에 이른 뒤에도 일어난 사건들(포화). 탐색이 보고한다
        self.rows = {}
        for r in feat.rows:
            for s in r["in"]:
                for e in r["on"]:
                    self.rows.setdefault((s, e), []).append(r)

    def elem_fields(self, kind, list_field):
        """목록 필드의 항목 엔티티의 필드 이름들(선언 순서)."""
        return [nm for nm, _ in self.vocab.entities[self.vocab.entities[kind].spec(list_field)[1]].fields]

    def ref(self, o):
        """생애 주기 대상의 인스턴스 o 를 가리키는 값."""
        return (self.subject, o)

    def initial(self):
        return (tuple(self.vocab.states[0] for _ in self.order_ids),
                tuple(self.world.ents[k][i]["fields"].get(f, 0) for k, i, f in self.dyn),
                tuple(0 for _ in self.cidx))

    def ostate(self, st, o):
        return st[0][self.oidx[o]]

    def count(self, st, evn, o):
        i = self.cidx.get((evn, o))
        if i is None:
            raise GoetheError("untracked-count", event=evn)
        return st[2][i]

    def observe(self, st):
        """관찰 가능한 상태: ({인스턴스: 상태}, {"<엔티티>.<필드>": {인스턴스: 값}})."""
        dyn = {f"{k}.{f}": {} for k, f in self.vocab.dynamic}
        for (k, i, f), val in zip(self.dyn, st[1]):
            dyn[f"{k}.{f}"][i] = val
        return ({o: self.ostate(st, o) for o in self.order_ids}, dyn)

    def lookup(self, kind, name):
        """'<엔티티> of <이름>': 그 이름의 인스턴스."""
        if name not in self.world.ents.get(kind, {}):
            raise GoetheError("unknown-instance", kind=kind, name=name)
        return (kind, name)

    def field(self, st, val, name):
        if isinstance(val, tuple) and val[0] == ITEM:
            owner = val[1]
            fields = self.elem_fields(owner[0], val[2])
            if name in fields:
                return self.world.ents[owner[0]][owner[1]]["items"][val[3]][fields.index(name)]
        elif isinstance(val, tuple):
            kind, iid = val
            if kind == self.subject and name == self.state_field:
                return self.ostate(st, iid)
            j = self.didx.get((kind, iid, name))
            if j is not None:
                return st[1][j]
            rec = self.world.ents[kind][iid]
            sp = self.vocab.entities[kind].spec(name)
            if sp is not None and sp[0] == "list":
                return [(ITEM, val, name, i) for i in range(len(rec["items"]))]
            if name in rec["fields"]:
                return rec["fields"][name]
            if sp is not None and sp[0] == "num" and self.vocab.entities[kind].implicit:
                return 0   # 예전 꼴(ir.PRELUDE)의 Stock.reserved: 효과가 없으면 늘 0
            if (sp is not None and sp[0] == "name") or (sp is None and name == "id"):
                return iid   # 이름 타입의 필드(Stock 의 sku)를 범위 파일에 적지 않으면 인스턴스의 이름이다
        raise GoetheError("unknown-field", name=name)

    def coll(self, st, c, env, v):
        if c[0] == "ents":
            if c[2] is not None and c[1] != self.subject:
                raise GoetheError("bad-collection", entity=c[1])
            if c[1] == self.subject:
                return [self.ref(o) for o in self.order_ids if c[2] is None or self.ostate(st, o) in c[2]]
            return [(c[1], i) for i in self.world.ents.get(c[1], {})]
        if c[0] == "listof":
            return [ln for x in self.coll(st, c[2], env, v) for ln in self.field(st, x, c[1])]
        return ev(c[1], env, v)

    def entities_for(self, param):
        if param == self.subj_var:
            return [self.ref(o) for o in self.order_ids]
        kind = self.vocab.names.lookups.get(param)
        return [(kind, i) for i in self.world.ents.get(kind, {})] if kind else []

    def constraint_ok(self, st, c, o):
        return (self.count(st, c["after"], o) >= 1
                and sum(self.count(st, e, o) for e in c["events"]) < c["max"])

    def step(self, st, evn, o, constraints=True):
        """st 에 사건 evn(인스턴스 o)을 넣은 결과. constraints 가 거짓이면 가정과 타이머를 보지 않는다."""
        os_, rs, cs = list(st[0]), list(st[1]), list(st[2])
        self.last_saturated = []

        def bump(e):
            i = self.cidx.get((e, o))
            if i is not None:
                if cs[i] >= self.CAP:
                    self.last_saturated.append(e)
                cs[i] = min(self.CAP, cs[i] + 1)

        c = self.constraint_for.get(evn) if constraints else None
        if c and not self.constraint_ok(st, c, o):
            em = [(a, o) for a in c["broken_emits"]]
            for a, _ in em:
                bump(a)
            if c.get("drop", True):
                return Res((st[0], st[1], tuple(cs)), em, None, "broken", c["id"])
            # drop 이 없으면 깨진 사건도 표대로 처리하고, if broken 의 사건을 함께 내보낸다(C-20 비교, 발견 12)
            sat = self.last_saturated
            r = self.step((st[0], st[1], tuple(cs)), evn, o, constraints=False)
            self.last_saturated = sat + self.last_saturated
            if r.kind in ("transition", "ignored"):
                return Res(r.st, em + r.em, r.row, r.kind, c["id"])
            return r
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
        me = self.ref(o)
        v, env = View(self, st), {self.subj_var: me}
        hit = [r for r in rows if r["guard"] is None or ev(r["guard"], env, v)]
        if len(hit) != 1:
            return Res(st, [], None, "guard-error", [r["id"] for r in hit])
        r = hit[0]
        bump(evn)
        os_[self.oidx[o]] = r["next"]
        em = []
        for name, per in r["emits"]:
            if per and not self.list_field:
                raise GoetheError("per-line-list", {"section": "lifecycle", "row": r["id"], "line": r.get("line")},
                                 rid=r["id"], entity=self.subject)
            lines = self.field(st, me, self.list_field) if per else [None]
            decl = self.vocab.events.get(name, {})
            params = decl.get("params", [])
            for ln in lines:
                env2 = dict(env)
                if params:
                    env2[params[0]] = me
                if ln is not None:
                    env2["line"] = ln
                    if len(params) > 1:
                        env2[params[1]] = ln
                    em.append((name, o) + tuple(self.field(st, ln, f) for f in self.item_fields))
                else:
                    em.append((name, o))
                bump(name)
                eff = decl.get("effect")
                if eff:
                    target = ev(eff["target"], env2, v)
                    if not isinstance(target, tuple):   # 다른 엔티티를 가리키는 필드의 값은 이름이다
                        target = self.lookup(eff["kind"], target)
                    i = self.didx[(eff["kind"], target[1], eff["field"])]
                    rs[i] += eff["sign"] * ev(eff["amount"], env2, v)
                    if rs[i] < 0:
                        raise WDViolation("field", kind=eff["kind"], id=target[1], field=eff["field"])
        return Res((tuple(os_), tuple(rs), tuple(cs)), em, r["id"], "transition", None)


def safe_step(m, st, evn, o):
    try:
        return m.step(st, evn, o)
    except WDViolation as w:
        return Res(st, [], None, "wd", str(w))
