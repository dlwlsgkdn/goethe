# -*- coding: utf-8 -*-
"""유한 범위 탐색: 한 진술이 범위 안에서 도달하는 모든 상태를 너비 우선으로 훑으며 문제를 모은다.

상태 상한(MAX_STATES, --max-states)에 걸린 탐색은 통과의 근거가 되지 않는다.
사건의 횟수가 상한(Model.CAP)에 이른 뒤에도 일어나면 그 사건을 포화로 기록한다. check 가 주의로 보고한다.
"""
from collections import deque
from itertools import product

from .errors import GoetheError, WDViolation
from .ir import args_of, step_of
from .model import View, ev, safe_step
from .registry import diag, part
from .syntax import rel


MAX_STATES = 200000


def define_args(model, d):
    """새 꼴의 정의를 상태마다 평가해 볼 인자들. 옛 꼴은 explore 가 지금처럼 첫 매개변수만 묶는다. 새 꼴은 매개변수마다
    범위의 개체를 모두 짝지어 본다(결과 타입의 한계는 매개변수가 몇이든 담는 자리다, C-37 나)."""
    if not d["params"]:
        return [None]
    kinds = d.get("ptypes") or {}
    if len(d["params"]) > 1:
        return list(product(*(model.entities_for(p, kinds.get(p)) for p in d["params"])))
    return model.entities_for(d["params"][0], kinds.get(d["params"][0]))


def within_holds(model, w, st, o):
    try:
        return model.truth(w["expr"], w["var"], o, st)
    except WDViolation:
        return False


def explore(model, max_states=MAX_STATES):
    init = model.initial()
    parent, q, order = {init: None}, deque([init]), []
    rep = {"errors": {}, "reached": {}, "frontier": {}, "inv": {}, "wd": {},
           "edges": 0, "truncated": False, "max_states": max_states,
           "within_hit": set(), "saturated": {}, "scope_edges": {}, "raised": set(), "inv_st": {}}

    def trace(st):
        out = []
        while parent[st] is not None:
            p, e, o, args = parent[st]
            out.append(step_of(e, o, args))
            st = p
        return out[::-1]

    while q:
        st = q.popleft()
        order.append(st)
        v = View(model, st)
        for inv in model.f.invariants:
            if inv["id"] in rep["inv"]:
                continue
            try:
                ok = model.truth(inv["expr"], None, None, st)
            except WDViolation:
                ok = False
            if not ok:
                rep["inv"][inv["id"]] = trace(st)
                rep["inv_st"][inv["id"]] = st      # 위반한 상태. 그 문장이 읽은 횟수의 포화를 본다(C-48)
        for nm, d in model.vocab.defines.items():
            # 옛 꼴은 뺄셈이 있는 정의, 새 꼴은 결과 타입의 한계가 있는 정의(C-37 나, 결정 109, 111)
            if (d["has_sub"] or d.get("bounds")) and nm not in rep["wd"]:
                # 옛 꼴은 지금 그대로다(매개변수가 없는 정의에서 멈추는 것까지, 결정 140)
                for ent in (define_args(model, d) if model.vocab.grammar == 2 else model.entities_for(d["params"][0])):
                    try:
                        model.defined(nm, d, ent, st, v)
                    except WDViolation as w:
                        rep["wd"][nm] = (str(w), trace(st))
                        break
        for o in model.order_ids:
            cur = model.ostate(st, o)
            if cur in model.f.resting or ("timer-exit", cur) in rep["errors"]:
                continue
            ok = False
            for t in model.f.timers:
                for tev in t["events"]:
                    if model.allowed(st, tev, o):   # 그 사건을 제약하는 다른 가정과 타이머도 함께 본다
                        for args in model.inputs(tev):
                            r = safe_step(model, st, tev, o, args)
                            if r.kind == "transition" and model.ostate(r.st, o) in model.f.resting:
                                ok = True
            if not ok:
                rep["errors"][("timer-exit", cur)] = ({"state": cur, "order": o}, trace(st))
        # 기한의 조건. 모델에 시간이 없으므로 초 단위는 보지 못하고, 기점 사건이 일어난 뒤
        # 조건이 성립하지 않는 모든 상태에 그 조건을 성립시키는 타이머가 걸려 있는지만 본다.
        for w in model.f.within:
            if ("within", w["id"]) in rep["errors"]:
                continue
            for o in model.order_ids:
                if model.count(st, w["event"], o) < 1:
                    continue
                rep["within_hit"].add(w["id"])
                if within_holds(model, w, st, o):
                    continue
                ok = False
                for t in model.f.timers:
                    for tev in t["events"]:
                        if model.allowed(st, tev, o):
                            for args in model.inputs(tev):
                                r = safe_step(model, st, tev, o, args)
                                if r.kind == "transition" and within_holds(model, w, r.st, o):
                                    ok = True
                if not ok:
                    rep["errors"][("within", w["id"])] = (
                        {"event": w["event"], "order": o, "state": model.ostate(st, o)}, trace(st))
                    break
        for o in model.order_ids:
            for evn, args in ((e, a) for e in model.f.received for a in model.inputs(e)):
                if not model.allowed(st, evn, o):
                    continue  # 가정 아래에서는 일어나지 않는 사건(그 사건에 걸린 가정과 타이머 가운데 하나라도 깨짐)
                # 받은 사건의 값을 표가 읽으면 열린 값마다 가른다(C-37 라, Model.inputs). 읽지 않으면 한 번이다
                r = safe_step(model, st, evn, o, args)
                rep["edges"] += 1

                def tr():   # 시나리오는 처음 기록할 때만 만든다(변이마다 탐색하는 questions 가 빨라진다)
                    return trace(st) + [step_of(evn, o, args)]
                for sat in model.last_saturated:
                    if sat not in rep["saturated"]:
                        rep["saturated"][sat] = (o, tr())
                if r.kind == "handled":
                    rep["frontier"].setdefault(r.row, r.info)
                    continue
                key = None
                if r.kind == "impossible":
                    key, params = ("impossible", r.row), {"rid": r.row}
                elif r.kind == "no-row":
                    key, params = ("no-row", r.info), {"state": r.info[0], "event": r.info[1]}
                elif r.kind == "guard-error":
                    key = ("guard", model.ostate(st, o), evn)
                    params = {"n": len(r.info), "state": model.ostate(st, o), "event": evn, "rids": r.info}
                elif r.kind == "wd":
                    key, params = ("wd", r.info), {"detail": r.info}
                if key is not None:
                    if key not in rep["errors"]:
                        rep["errors"][key] = (params, tr())
                    continue
                if r.row and r.row not in rep["reached"]:
                    rep["reached"][r.row] = (tr(), st, r, o)
                rep["raised"].update(e[0] for e in r.em)    # 효과를 셈한 사건(audit 의 since, 결정 111의 1)
                if model.bounds and beyond_bounds(model, r.st, rep, tr):
                    continue        # 범위의 끝: 그 자리에서 탐색을 끊는다(결정 138). 행은 쓰인 것으로 친다
                if r.st not in parent:
                    if len(parent) >= max_states:
                        rep["truncated"] = True
                        continue
                    parent[r.st] = (st, evn, o, args)
                    q.append(r.st)
    rep["order"], rep["trace"], rep["states"] = order, trace, len(order)
    return rep


def beyond_bounds(model, st, rep, tr):
    """상태 st 의 수 필드가 범위의 bound 를 넘으면 그 필드마다 범위의 끝을 세고 True(C-37 다, 결정 138).
    rep["scope_edges"] 는 {(엔티티, 필드): [끊은 곳의 수, 처음 끊은 시나리오, 그때의 값]} 이다."""
    over = [(j, st[1][j]) for j, n in model.bounds.items() if st[1][j] > n]
    for j, val in over:
        k, _, f = model.dyn[j]
        edge = rep["scope_edges"].get((k, f))
        if edge is None:
            rep["scope_edges"][(k, f)] = [1, tr(), val]
        else:
            edge[0] += 1
    return bool(over)


def run_example(model, ex, where=None):
    """예시 ex 의 걸음을 돌리고 expect 의 참거짓을 돌려준다. 평가 오류는 False(충돌)다. where 는 그 예시가 적힌 기능의
    자리다. 예시를 그 진술의 모형에서 돌리는 check 와 diff 의 자체 검사가 넘긴다. 그때 모음이 아닌 것을 도는
    식(not-collection)은 식을 잘못 쓴 것이라 사람이 답한 예시와의 충돌이 아니므로, 그 예시의 자리를 붙여 오류 한 줄로
    낸다(평가 반복 3바퀴의 멈춤 가. 예전에는 TypeError 로 멈췄다). 어휘의 정의 안에서 났으면 정의의 자리 그대로다
    (model.place). diff 가 이전 예시를 새 진술의 모형에서 다시 돌릴 때와 questions 가 예시를 변이의 모형에서 돌릴 때는
    where 가 없어 다른 평가 오류처럼 False 다. 그 모형이 그 식을 처음 평가하게 할 수 있어, 자기 모형에서는 통과하는
    예시로 멈추지 않는다.

    예시의 걸음은 사건의 횟수를 상한(Model.CAP) 없이 센다(결정 247). 상한은 탐색을 유한하게 두려는 것이고 예시의
    trace 는 이미 유한하다. expect 와 걸음의 행의 조건, 가정은 실제 횟수를 읽는다. 탐색(always, within)은 그대로 멈춘다."""
    model = model.uncapped()
    st = model.initial()
    for item in ex["trace"]:
        st = safe_step(model, st, item[0], item[1], args_of(item)).st
    try:
        return bool(ev(ex["expect"], {}, View(model, st)))
    except GoetheError as e:
        if where is not None and e.code == "not-collection":
            raise model.place(e, dict(where, section="examples", statement=ex["id"], line=ex.get("line")))
        return False
    except WDViolation:
        return False


CODES = {"timer-exit": "timer-exit", "within": "within", "impossible": "impossible-reached",
         "no-row": "empty-cell-reached", "guard": "guard", "wd": "negative-reached"}


def exploration_problems(model, rep):
    """탐색에서 드러난 문제를 진단의 목록으로 모은다. 진단의 who 는 문제가 걸린 문장이다."""
    f = model.f
    fpath = rel(f.path)
    stmt_line = {s["id"]: s.get("line") for s in f.invariants + f.within}
    row_line = {r["id"]: r.get("line") for r in f.rows}

    def at(**kw):
        d = {"file": fpath, "role": "feature"}
        d.update(kw)
        return d

    table = getattr(f, "table", "lifecycle")       # 상태 없는 feature 는 reactions 표다(C-37 라)
    lifecycle = at(section=table, line=f.section_lines.get(table))
    out = []
    if rep["truncated"]:      # 끝내지 못한 탐색은 통과의 근거가 될 수 없다
        out.append(diag("truncated", {"file": rel(model.world.path), "role": "world"}, who="탐색",
                        limit=rep["max_states"]))
    for key, (params, tr) in rep["errors"].items():
        if key[0] == "timer-exit":
            who, where = ", ".join(w["id"] for w in f.within) or table, lifecycle   # 기한 문장이 없으면 표(4바퀴의 오류 5)
        elif key[0] == "within":
            who, where = key[1], at(section="within", statement=key[1], line=stmt_line.get(key[1]))
        elif key[0] == "impossible":
            who, where = table, at(section=table, row=key[1], line=row_line.get(key[1]))
        else:
            who, where = table, lifecycle
        out.append(diag(CODES[key[0]], where, who=who, trace=tr, **params))
    exprs = {i["id"]: i["expr"] for i in f.invariants}
    for iid, tr in rep["inv"].items():
        sat = saturated_reads(model, exprs[iid], rep.get("inv_st", {}).get(iid), tr)
        more = {"form": "saturated", "counts": ", ".join(sat)} if sat else {}
        out.append(diag("invariant-broken", at(section="always", statement=iid, line=stmt_line.get(iid)),
                        who=iid, trace=tr, **more))
    for nm, (msg, tr) in rep["wd"].items():
        vat = {"file": rel(model.vocab.path), "role": "vocabulary",
               "line": model.vocab.defines[nm].get("line")}
        out.append(diag("negative", vat, who=f"define {nm}", trace=tr, detail=msg, define=nm))
    # 끊은 탐색(상태의 수나 범위의 끝, 결정 138)은 그 너머에서 쓰일 행과 기한을 모르므로 공허함을 판정하지 않는다
    cut = rep["truncated"] or bool(rep["scope_edges"])
    for t in model.core.transitions:    # 처리하거나 ignored 로 끝나는 행(펼친 꼴의 전이)
        if t.id not in rep["reached"] and not cut:
            out.append(diag("vacuous", at(section=table, row=t.id, line=t.line),
                            who=f"{table} #{t.id}", rid=t.id))
    # 기점 사건이 한 번도 일어나지 않은 기한은 시험되지 않았다(발견 8). observes 에 없는 사건은 닫힘 검사가 보고한다.
    events = set(f.received) | set(f.emitted)
    for w in f.within:
        if w["id"] not in rep["within_hit"] and w["event"] in events and not cut:
            out.append(diag("within-vacuous", at(section="within", statement=w["id"], line=stmt_line.get(w["id"])),
                            who=w["id"], event=w["event"]))
    return out


class _Reads:
    """모델을 그대로 따르되 식이 읽은 횟수의 (사건, 인스턴스) 를 모은다(saturated_reads)."""

    def __init__(self, model):
        self._m, self.seen = model, []

    def __getattr__(self, name):
        return getattr(self._m, name)

    def count(self, st, evn, o):
        if (evn, o) not in self.seen:
            self.seen.append((evn, o))
        return self._m.count(st, evn, o)


def saturated_reads(model, expr, st, tr):
    """불변식 expr 이 위반한 상태 st 에서 읽은 횟수 가운데 포화된 것들("사건(인스턴스)", 읽은 차례). 판정은 바꾸지 않는다.

    상태의 횟수는 상한(Model.CAP)에서 멈춘 수다. 그 문장이 읽은 횟수가 상한에 있으면 시나리오 tr 을 상한 없이 다시 걸어
    실제 횟수를 세고, 상한을 넘은 것만 고른다. 횟수끼리 더하거나 견주는 문장은 그래서 거짓 위반이 날 수 있다
    (평가 반복 7바퀴의 오류 1, C-48). 상한에 이른 횟수가 없으면 다시 걷지 않는다.

    다시 걸은 상태에서 그 문장이 참일 때만 고른다. 실제 횟수로도 거짓이면 진짜 위반이라 알리지 않는다. 상한 없는 사본은
    행의 조건과 가정도 실제 횟수로 다시 가르므로 탐색이 걷지 않은 길로 갈 수 있다. 그 길에서 평가가 멈추면(평가할 때만 나는
    unknown-field 따위. C-49 전에는 탐색이 추적하지 않는 횟수도) 알리지 않을 뿐 판정은 그대로다(C-48 의 독립 검토)."""
    cap = model.CAP
    if st is None or not any(c >= cap for c in st[2]):
        return []
    reads = _Reads(model)
    try:
        ev(expr, {}, View(reads, st))
    except (WDViolation, GoetheError):
        pass        # 위반이 평가의 멈춤이었어도 그때까지 읽은 횟수를 본다
    full = [(e, o) for e, o in reads.seen if model.count(st, e, o) >= cap]
    if not full:
        return []
    real = model.uncapped()
    try:
        s = real.initial()
        for step in tr:
            s = safe_step(real, s, step[0], step[1], args_of(step)).st
        if not real.truth(expr, None, None, s):
            return []
        return [f"{e}({o})" for e, o in full if real.count(s, e, o) > cap]
    except (WDViolation, GoetheError):
        return []


def scope_edge_notes(model, rep):
    """범위의 끝에서 끊은 탐색의 주의(결정 138). 통과와 실패는 바꾸지 않는다. 시나리오는 처음 끊은 걸음까지다."""
    w = model.world
    return [diag("scope-edge", {"file": rel(w.path), "role": "world", "line": w.bound_lines[(k, f)].no},
                 who="탐색", trace=tr, entity=k, field=f, n=w.bounds[(k, f)], count=count)
            for (k, f), (count, tr, _) in sorted(rep["scope_edges"].items())]


def bound_unreached_notes(model, rep):
    """범위의 끝에서만 끊은 탐색(상태의 수로는 끊지 않음)에서 bound 안에서 닿지 못한 행과 기한의 주의(결정 156의 (나),
    1단계의 사). 끊은 탐색은 공허함을 판정하지 않으므로(결정 138, 156) 실패가 아니고, 어디에 닿지 못했는지만 적는다."""
    if rep["truncated"] or not rep["scope_edges"]:
        return []
    f, out = model.f, []
    table = getattr(f, "table", "lifecycle")
    fpath = rel(f.path)
    for t in model.core.transitions:
        if t.id not in rep["reached"]:
            out.append(diag("bound-unreached", {"file": fpath, "role": "feature", "section": table, "row": t.id,
                                                "line": t.line},
                            who=f"{table} #{t.id}", what=part("bound-unreached", "row", table=table, rid=t.id)))
    events = set(f.received) | set(f.emitted)
    lines = {w["id"]: w.get("line") for w in f.within}
    for w in f.within:
        if w["id"] not in rep["within_hit"] and w["event"] in events:
            out.append(diag("bound-unreached", {"file": fpath, "role": "feature", "section": "within",
                                                "statement": w["id"], "line": lines.get(w["id"])},
                            who=w["id"], what=part("bound-unreached", "within", id=w["id"], event=w["event"])))
    return out


def saturation_notes(model, rep):
    """탐색 중에 실제로 포화된 사건의 주의(발견 13). 통과와 실패는 바꾸지 않는다.

    식에 적은 비교가 상한을 넘는지(lint 의 count-over-cap)가 아니라, 탐색이 도달한 상태에서
    횟수가 상한에 이른 뒤에도 그 사건이 일어난 경우다. 시나리오는 처음 포화된 걸음까지다.
    """
    at = {"file": rel(model.f.path), "role": "feature", "section": "lifecycle",
          "line": model.f.section_lines.get("lifecycle")}
    return [diag("saturated", at, who="탐색", trace=tr, event=e, order=o, cap=model.CAP)
            for e, (o, tr) in sorted(rep["saturated"].items())]
