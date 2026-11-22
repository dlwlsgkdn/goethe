# -*- coding: utf-8 -*-
"""유한 범위 탐색: 한 진술이 범위 안에서 도달하는 모든 상태를 너비 우선으로 훑으며 문제를 모은다.

상태 상한(MAX_STATES, --max-states)에 걸린 탐색은 통과의 근거가 되지 않는다.
"""
from collections import deque

from .errors import GoetheError, WDViolation
from .model import View, ev, safe_step


MAX_STATES = 200000


def truncated_msg(limit):
    return (f"탐색이 상태 상한 {limit}개에 걸려 끝나지 않았습니다. "
            f"범위를 줄이거나 --max-states 를 늘려야 합니다")


def within_holds(model, w, st, o):
    try:
        return bool(ev(w["expr"], {w["var"]: ("order", o)}, View(model, st)))
    except WDViolation:
        return False


def explore(model, max_states=MAX_STATES):
    init = model.initial()
    parent, q, order = {init: None}, deque([init]), []
    rep = {"errors": {}, "reached": {}, "frontier": {}, "inv": {}, "wd": {},
           "edges": 0, "truncated": False, "max_states": max_states}

    def trace(st):
        out = []
        while parent[st] is not None:
            p, e, o = parent[st]
            out.append((e, o))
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
                ok = ev(inv["expr"], {}, v)
            except WDViolation:
                ok = False
            if not ok:
                rep["inv"][inv["id"]] = trace(st)
        for nm, d in model.vocab.defines.items():
            if d["has_sub"] and nm not in rep["wd"]:
                for ent in model.entities_for(d["params"][0]):
                    try:
                        ev(d["expr"], {d["params"][0]: ent}, v)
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
                    if model.constraint_ok(st, t, o):
                        r = safe_step(model, st, tev, o)
                        if r.kind == "transition" and model.ostate(r.st, o) in model.f.resting:
                            ok = True
            if not ok:
                rep["errors"][("timer-exit", cur)] = (
                    f"상태 {cur} 에서 벗어나게 해 줄 타이머가 걸려 있지 않습니다 (주문 {o})", trace(st))
        # 기한의 조건. 모델에 시간이 없으므로 초 단위는 보지 못하고, 기점 사건이 일어난 뒤
        # 조건이 성립하지 않는 모든 상태에 그 조건을 성립시키는 타이머가 걸려 있는지만 본다.
        for w in model.f.within:
            if ("within", w["id"]) in rep["errors"]:
                continue
            for o in model.order_ids:
                if model.count(st, w["event"], o) < 1 or within_holds(model, w, st, o):
                    continue
                ok = False
                for t in model.f.timers:
                    for tev in t["events"]:
                        if model.constraint_ok(st, t, o):
                            r = safe_step(model, st, tev, o)
                            if r.kind == "transition" and within_holds(model, w, r.st, o):
                                ok = True
                if not ok:
                    rep["errors"][("within", w["id"])] = (
                        f"{w['event']}({o}) 뒤에 기한의 조건이 성립하지 않는데, 그것을 성립시킬 "
                        f"타이머가 걸려 있지 않습니다 ({o} 의 상태 {model.ostate(st, o)})", trace(st))
                    break
        for o in model.order_ids:
            for evn in model.f.received:
                c = model.constraint_for.get(evn)
                if c and not model.constraint_ok(st, c, o):
                    continue  # 가정 아래에서는 일어나지 않는 사건
                r = safe_step(model, st, evn, o)
                rep["edges"] += 1
                tr = trace(st) + [(evn, o)]
                if r.kind == "handled":
                    rep["frontier"].setdefault(r.row, r.info)
                    continue
                if r.kind == "impossible":
                    rep["errors"].setdefault(("impossible", r.row), (
                        f"lifecycle #{r.row} 은 impossible 이라고 했지만 도달할 수 있습니다", tr))
                    continue
                if r.kind == "no-row":
                    rep["errors"].setdefault(("no-row", r.info), (
                        f"빈칸에 도달: 상태 {r.info[0]} 에서 사건 {r.info[1]}", tr))
                    continue
                if r.kind == "guard-error":
                    rep["errors"].setdefault(("guard", model.ostate(st, o), evn), (
                        f"조건이 정확히 하나만 성립해야 하는데 {len(r.info)}개가 성립합니다", tr))
                    continue
                if r.kind == "wd":
                    rep["errors"].setdefault(("wd", r.info), (f"잘 정의되지 않음: {r.info}", tr))
                    continue
                if r.row and r.row not in rep["reached"]:
                    rep["reached"][r.row] = (tr, st, r, o)
                if r.st not in parent:
                    if len(parent) >= max_states:
                        rep["truncated"] = True
                        continue
                    parent[r.st] = (st, evn, o)
                    q.append(r.st)
    rep["order"], rep["trace"], rep["states"] = order, trace, len(order)
    return rep


def run_example(model, ex):
    st = model.initial()
    for evn, o in ex["trace"]:
        st = safe_step(model, st, evn, o).st
    try:
        return bool(ev(ex["expect"], {}, View(model, st)))
    except (WDViolation, GoetheError):
        return False


def exploration_problems(model, rep):
    """탐색에서 드러난 문제를 (문장, 설명, 시나리오) 목록으로 모은다."""
    out = []
    if rep["truncated"]:      # 끝내지 못한 탐색은 통과의 근거가 될 수 없다
        out.append(("탐색", truncated_msg(rep["max_states"]), None))
    for key, (msg, tr) in rep["errors"].items():
        if key[0] == "timer-exit":
            who = ", ".join(w["id"] for w in model.f.within)
        else:
            who = key[1] if key[0] == "within" else "lifecycle"
        out.append((who, msg, tr))
    for iid, tr in rep["inv"].items():
        out.append((iid, "불변식이 깨집니다", tr))
    for nm, (msg, tr) in rep["wd"].items():
        out.append((f"define {nm}", msg, tr))
    live = [r for r in model.f.rows if r["kind"] in ("transition", "ignored")]
    for r in live:
        if r["id"] not in rep["reached"] and not rep["truncated"]:
            out.append((f"lifecycle #{r['id']}", "공허함: 이 행에 도달하는 시나리오가 없습니다", None))
    return out
