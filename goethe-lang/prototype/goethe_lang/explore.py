# -*- coding: utf-8 -*-
"""유한 범위 탐색: 한 진술이 범위 안에서 도달하는 모든 상태를 너비 우선으로 훑으며 문제를 모은다.

상태 상한(MAX_STATES, --max-states)에 걸린 탐색은 통과의 근거가 되지 않는다.
사건의 횟수가 상한(Model.CAP)에 이른 뒤에도 일어나면 그 사건을 포화로 기록한다. check 가 주의로 보고한다.
"""
import copy
from array import array
from collections import Counter, deque
from heapq import heappop, heappush
from itertools import product, zip_longest

from .errors import GoetheError, WDViolation
from .fmt import fmt_ev, fmt_trace
from .ir import args_of, held_back, step_of, walk
from .core import impossible_pair
from .fn_cited import claimed
from .model import View, cites_call, ev, safe_step, show_value, state_reads
from .registry import diag, part
from .syntax import rel


MAX_STATES = 200000
REAL_STEPS = 20000      # 걸음. 상한 없이 더 걸어 실제 횟수의 시나리오를 찾는 탐색(real_search)의 크기(C-50)
REAL_SEEDS = 50         # 그 탐색을 시작하는 상태(횟수가 상한에 이른 탐색의 상태)의 수
INV_STEPS = 4000        # 불변식을 실제 횟수로 다시 거는 탐색의 걸음(invariant_notes). 성립하는 불변식은 늘 끝까지 걸으므로 작게 둔다(C-64)


def define_args(model, d):
    """새 꼴의 정의를 상태마다 평가해 볼 인자들. 옛 꼴은 explore 가 지금처럼 첫 매개변수만 묶는다. 새 꼴은 매개변수마다
    범위의 개체를 모두 짝지어 본다(결과 타입의 한계는 매개변수가 몇이든 담는 자리다, C-37 나)."""
    if not d["params"]:
        return [None]
    kinds = d.get("ptypes") or {}
    if len(d["params"]) > 1:
        return list(product(*(model.entities_for(p, kinds.get(p)) for p in d["params"])))
    return model.entities_for(d["params"][0], kinds.get(d["params"][0]))


def passed_over(model, name, err):
    """상태마다 정의 name 의 결과를 계산해 보다 난 err 가 이 기능의 잘못이 아닌가. 이 기능이 쓰지 않는 정의가 찾는 이름이 이 범위에 없는 것(결정 422,
    C-77)과, 이름을 받아 room of room 으로 찾는 정의에 개체를 넣어 본 것이다. 뒤엣것은 이 기능이 넘긴 꼴로는 읽는다고 읽을 때 이미 보았다."""
    d = err.diagnostics[0]
    return d.code in ("unknown-instance", "unknown-stock") and (
        name in getattr(model.f, "idle_defines", ()) or d.params.get("form") == "entity")


def within_holds(model, w, st, o):
    try:
        return model.truth(w["expr"], w["var"], o, st)
    except WDViolation:
        return False


def happened(r, evn, o):
    """사건 evn(인스턴스 o)의 걸음 r 에서 일어난 (사건, 인스턴스)들. 받은 사건은 표가 처리했을 때 일어난 것이다(count of 가 세는 것과 같음)."""
    return ([(evn, o)] if r.kind in ("transition", "ignored") else []) + [e[:2] for e in r.em]


class Awaited:
    """머물 수 없는 상태마다 기다리는 기한이 하나는 있는가(결정 477, 479).

    기다리는 기한은 기점 사건이 마지막으로 일어난 걸음의 뒤 상태부터 지금까지 조건이 한 번도 성립하지 않은 within 문장이다. 이것은 상태만으로 정해지지
    않는다. 같은 상태에 처음 들어왔을 때는 기다리고, 한 번 채워진 뒤 다시 들어왔을 때는 기다리지 않을 수 있다. 상태에 그 기억을 더하면 상태의 수와
    --max-states 의 뜻이 바뀌므로, 탐색(explore)은 그대로 두고 그 걸음들을 번호로 적어 두었다가 필요한 데만 따로 걷는다(lapsed).

    기한마다 인스턴스마다 비트 하나를 쓴다. 상태 i 의 open 은 시작되었고 지금 조건이 거짓인 것, met 은 시작되었고 지금 참인 것이다. 기다리는 것은 늘
    open 에 든다. 둘은 채워진 기한이 기점 없이 다시 거짓이 되는 걸음(met 에서 open 으로) 뒤에서만 갈린다. 그런 걸음이 없으면 걸을 것도 없다."""

    def __init__(self, model):
        self.model, self.ids, self.within = model, list(model.order_ids), model.f.within
        self.bit = {(k, o): 1 << (k * len(self.ids) + j) for k in range(len(self.within)) for j, o in enumerate(self.ids)}
        self.mine = {o: sum(self.bit[k, o] for k in range(len(self.within))) for o in self.ids}
        self.anchors = {}       # (기점 사건, 인스턴스) → 그 사건에서 시작하는 기한들의 비트
        for (k, o), b in self.bit.items():
            at = (self.within[k]["event"], o)
            self.anchors[at] = self.anchors.get(at, 0) | b
        init = model.initial()
        self.num, self.states, self.open, self.met = {init: 0}, [init], [], []
        self.up, self.via, self.depth = [0], [0], [0]               # 상태마다: 앞 상태, 그 걸음(steps 의 번호), 처음부터의 걸음 수
        self.steps, self.known, self.marks, self.mark = [], {}, [], {}
        self.first, self.to, self.by, self.starts = array("L"), array("L"), array("L"), array("L")
        self.nodes = []         # lapsed 의 마디: (상태, 기다리는 비트, 앞의 열쇠, 걸음). 마디 n 의 열쇠는 ~n 이고 상태의 열쇠는 그 번호다
        self.whole, self.real = None, {}

    def started(self, r, evn, o):
        """걸음 r 에서 기점 사건이 일어난 기한들의 비트."""
        out = 0
        for at in happened(r, evn, o):
            out |= self.anchors.get(at, 0)
        return out

    def unmet(self, model, st, bits):
        """기한들 bits 가운데 상태 st 에서 조건이 성립하지 않는 것."""
        return sum(b for (k, o), b in self.bit.items() if bits & b and not within_holds(model, self.within[k], st, o))

    def see(self, st):
        """탐색이 꺼낸 상태 st 의 open 과 met. 꺼내는 차례가 번호의 차례다."""
        begun = sum(b for (k, o), b in self.bit.items() if self.model.count(st, self.within[k]["event"], o) >= 1)
        self.open.append(self.unmet(self.model, st, begun))
        self.met.append(begun & ~self.open[-1])
        self.first.append(len(self.to))

    def edge(self, st, r, evn, o, args):
        """탐색이 지금 꺼낸 상태에서 사건 evn 으로 상태 st 에 닿았다."""
        i, j = len(self.open) - 1, self.num.get(st)
        step, began = (evn, o, args), self.started(r, evn, o)
        if step not in self.known:
            self.known[step] = len(self.steps)
            self.steps.append(step)
        if began not in self.mark:
            self.mark[began] = len(self.marks)
            self.marks.append(began)
        if j is None:
            j = self.num[st] = len(self.states)
            self.states.append(st)
            self.up.append(i)
            self.via.append(self.known[step])
            self.depth.append(self.depth[i] + 1)
        if j != i or began:     # 제자리이고 기점도 없으면 기다리는 것이 바뀌지 않는다
            self.to.append(j)
            self.by.append(self.known[step])
            self.starts.append(self.mark[began])

    def back(self, key):
        return self.nodes[~key][2:] if key < 0 else (self.up[key], self.via[key])

    def state(self, key):
        return self.states[self.nodes[~key][0] if key < 0 else key]

    def trace(self, key):
        out = []
        while key:
            key, step = self.back(key)
            out.append(step_of(*self.steps[step]))
        return out[::-1]

    def really(self, key):
        """열쇠 key 까지의 시나리오를 횟수의 상한 없이 걸은 (상태, 기다리는 기한들). 앞 마디의 것에서 한 걸음씩 이어 걷는다."""
        if self.whole is None:
            self.whole = self.model.uncapped()
            self.real[0] = self.whole.initial(), 0
        path = []
        while key not in self.real:
            path.append(key)
            key = self.back(key)[0]
        st, on = self.real[key]
        for key in reversed(path):
            evn, o, args = self.steps[self.back(key)[1]]
            r = safe_step(self.whole, st, evn, o, args)
            st = r.st
            on = self.unmet(self.whole, st, on | self.started(r, evn, o))
            self.real[key] = st, on
        return st, on

    def none(self, key, o):
        """기다리는 기한이 없어 보이는 열쇠 key 에서 정말 인스턴스 o 를 기다리는 기한이 없는가. 기한의 조건이 횟수를 읽으면 상한(Model.CAP)에서 멈춘 수로는
        이미 성립한 것으로 보일 수 있다(네 번째 Rang 과 세 번째 Stopped 가 3 과 3). 그래서 상한에 이른 횟수가 있으면 그 시나리오를 상한 없이 걸어, 거기서도
        같은 상태이고 기다리는 기한이 없을 때만 그렇다고 한다."""
        st = self.state(key)
        if not any(c >= self.model.CAP for c in st[2]):
            return True
        try:
            s, on = self.really(key)
        except GoetheError:
            return True
        return self.whole.ostate(s, o) == self.model.ostate(st, o) and not on & self.mine[o]

    def error(self, key, o):
        """열쇠 key 에서 인스턴스 o 를 기다리는 기한이 없다는 진단(no-deadline)의 (값들, 시나리오). 기한마다 까닭을 적는다."""
        model, st, tr = self.model, self.state(key), self.trace(key)
        if key in self.real:
            model, st = self.whole, self.real[key][0]
        why, cur = [], model.ostate(st, o)
        for w in self.within:
            form = "not-started" if model.count(st, w["event"], o) < 1 else "held" if within_holds(model, w, st, o) else "lapsed"
            why.append((form, part("no-deadline", form, id=w["id"], event=w["event"])))
        params = {"state": cur, "order": o, "why": ", ".join(text for _, text in why)}
        if not tr:      # 처음 상태다. 아무 사건도 없어 시작된 기한이 있을 수 없으므로 고칠 길이 하나다
            params["form"] = "initial"
        elif any(form == "lapsed" for form, _ in why):
            entry = self.entry(key, o)
            if entry is not None:
                params.update(form="again", enter=entry)
        return params, tr

    def entry(self, key, o):
        """인스턴스 o 가 지금 상태에 다시 들어온 사건. 떠난 적이 없거나 처음 들어왔으면 None 이다."""
        cur, event, left = self.model.ostate(self.state(key), o), None, False
        while key:
            key, step = self.back(key)
            here = self.model.ostate(self.state(key), o) == cur
            if event is None and not here:
                event = self.steps[step][0]
            elif event is not None and here:
                left = True
        return event if left else None

    def lapsed(self, want, limit):
        """한 번 채워진 뒤 기점 없이 다시 거짓이 된 기한만 있는 상태를 찾아 (상태의 이름, 열쇠, 인스턴스)로 낸다. want 는 찾을 상태의 이름들이고 찾으면
        뺀다. 인스턴스마다 limit 개의 마디까지 걷고, 넘으면 (None, None, 인스턴스)를 낸다.

        채워진 기한이 기점 없이 거짓이 되는 걸음에서만 시작한다. 그 앞 상태에서 기다리는 것은 많아야 open 이고, 기다리는 것이 적을수록 뒤에서도 적으므로
        open 으로 두고 걸어도 없는 오류를 내지 않는다. 같은 까닭으로 상태마다 가장 적게 기다리는 마디만 남긴다."""
        begin = [(i, e) for i, first in enumerate(self.first) if self.met[i]
                 for e in range(first, self.first[i + 1] if i + 1 < len(self.first) else len(self.to))
                 if self.met[i] & self.open[self.to[e]] & ~self.marks[self.starts[e]]]
        for o in self.ids if begin else ():
            mine, seen, heap, size = self.mine[o], {}, [], len(self.nodes)

            def put(key, on, e, depth):
                j = self.to[e]
                on = (on | self.marks[self.starts[e]]) & self.open[j] & mine
                if on != self.open[j] & mine and not any(m & on == m for m in seen.get(j, ())):
                    seen.setdefault(j, []).append(on)
                    self.nodes.append((j, on, key, self.by[e]))
                    heappush(heap, (depth, len(self.nodes) - 1))
            for i, e in begin:
                put(i, self.open[i], e, self.depth[i] + 1)
            while heap and want:
                if len(self.nodes) - size > limit:
                    yield None, None, o
                    break
                depth, n = heappop(heap)
                j, on, _, _ = self.nodes[n]
                cur = self.model.ostate(self.states[j], o)
                if not on and cur in want and self.none(~n, o):
                    want.discard(cur)
                    yield cur, ~n, o
                for e in range(self.first[j], self.first[j + 1] if j + 1 < len(self.first) else len(self.to)):
                    put(~n, on, e, depth + 1)


def awaited(model, tr, o):
    """시나리오 tr 을 걸은 뒤 인스턴스 o 를 기다리는 기한들의 번호(결정 479)."""
    a, st, on = Awaited(model), model.initial(), 0
    for step in tr:
        r = safe_step(model, st, step[0], step[1], args_of(step))
        st = r.st
        on = a.unmet(model, st, on | a.started(r, step[0], step[1]))
    return [w["id"] for k, w in enumerate(a.within) if on & a.bit[k, o]]


def timer_steps(model, st, o):
    """st 에서 인스턴스 o 에 걸린 타이머의 (사건, 그 사건 뒤의 상태)들. ignored 행이 처리한 사건도 일어난 것으로 세므로(횟수가 하나 는다) 그 뒤의
    상태도 낸다(평가 반복 41바퀴의 41-1, C-103). 표가 처리하지 않은 걸음은 뒤의 상태가 없다: 넘긴 칸(handled by)은 다른 기능이 정하고, impossible 행과
    행이 없는 칸은 그 자체가 오류이며, 가정이 깨진 걸음은 allowed 가 거른다."""
    for t in model.f.timers:
        for tev in t["events"]:
            if model.allowed(st, tev, o):
                for args in model.inputs(tev):
                    r = safe_step(model, st, tev, o, args)
                    if r.kind in ("transition", "ignored"):
                        yield tev, r.st


def timer_holds(model, w, st, o):
    """st 에서 인스턴스 o 의 타이머 사건 가운데 하나가 기한 w 의 조건을 성립시키는가(explore 의 기한 확인)."""
    return any(within_holds(model, w, after, o) for _, after in timer_steps(model, st, o))


def undefined(model, expr, var, o, st):
    """상태 st 에서 식 expr 의 값이 정해지지 않는 까닭(0 으로 나눔 따위). 정해지면 None 이다. 값이 정해지지 않은 조건은 성립하지 않은 것으로
    보는데, 그 까닭을 말하지 않으면 거짓인 조건과 갈리지 않는다(평가 반복 20바퀴의 오류 4, C-76)."""
    try:
        model.truth(expr, var, o, st)
    except WDViolation as w:
        return str(w)
    return None


def broken_form(detail, counts):
    """성립하지 않은 조건의 진단에 덧붙이는 꼴: 값이 정해지지 않은 까닭 detail(undefined)과 포화된 횟수들 counts."""
    out = dict({"detail": detail} if detail else {}, **{"counts": ", ".join(counts)} if counts else {})
    return dict(out, form="-".join(["undefined"] * bool(detail) + ["saturated"] * bool(counts))) if out else {}


def within_params(model, w, st, o):
    """기한 w 의 위반(within)의 값들. 조건의 값이 이 상태에서나 걸린 타이머의 사건 뒤에 정해지지 않으면 그 까닭(detail)도 든다."""
    why = undefined(model, w["expr"], w["var"], o, st)
    for tev, after in () if why else timer_steps(model, st, o):
        late = undefined(model, w["expr"], w["var"], o, after)
        if late:
            why = part("within", "after", event=tev, detail=late)
            break
    return dict({"event": w["event"], "order": o, "state": model.ostate(st, o)}, **{"detail": why} if why else {})


def conflict(ex, at, why, lost=None):
    """예시 ex 의 충돌(example-conflict). why 는 run_example 이 적은 까닭들(진단에 덧붙이는 꼴)이다. lost 는 diff 가 이전 예시를 새
    진술에서 다시 돌리지 못한 까닭이다(결정 484)."""
    more = {"detail": lost, "form": "unconfirmed"} if lost else why[0] if why else {}
    return diag("example-conflict", dict(at, section="examples", statement=ex["id"]), trace=ex["trace"], id=ex["id"],
                trace_text=fmt_trace(ex["trace"]), expect=ex["expect_text"], **more)


def statement_cites(model, st):
    """상태 st 에서 불변식과 기한이 근거로 든 다른 단위의 명제 가운데, 그 문장이 넘긴 인자에서 거짓인 것들 [(열쇠, 인스턴스, 진단의
    값들)](결정 407, C-74). 기한은 기점 사건이 일어난 인스턴스에서만 본다(탐색이 그 조건을 보는 곳과 같음)."""
    for section, x in model.citing_statements:
        within = section == "within"
        for o in (model.order_ids if within else [None]):
            if within and model.count(st, x["event"], o) < 1:
                continue
            for ref, g, given, out in model.cites(x["expr"], x.get("var"), o, st):
                if not claimed(g, ref, given, out):
                    yield ("cited", section, x["id"], x.get("line"), ref), o, cited_params(ref, g, given, out)


def explore(model, max_states=MAX_STATES):
    init, table = model.initial(), getattr(model.f, "table", "lifecycle")
    parent, q, order = {init: None}, deque([init]), []
    rep = {"errors": {}, "reached": {}, "frontier": {}, "inv": {}, "wd": {},
           "edges": 0, "truncated": False, "max_states": max_states,
           "within_hit": set(), "saturated": {}, "scope_edges": {}, "raised": set(), "raisers": set(), "inv_st": {},
           "at": {}, "cells": set(), "unwalked": False}

    # 머물 수 없는 상태가 있고 타이머와 within 이 다 있는 기능만 기다리는 기한을 본다(결정 477, 479). 둘 가운데 하나가 아예 없으면 닫힘 검사가 그런
    # 상태를 모두 적는다(no-exit)
    due = Awaited(model) if model.f.timers and model.f.within and any(s not in model.f.resting for s in model.vocab.states) else None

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
        for key, o, params in statement_cites(model, st):   # 불변식과 기한이 근거로 든 다른 단위의 명제가 거짓인가(결정 407)
            if key not in rep["errors"]:
                rep["errors"][key], rep["at"][key] = (params, trace(st)), (st, o)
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
                    except GoetheError as err:
                        if not passed_over(model, nm, err):
                            raise
        if due:
            due.see(st)
        for o in model.order_ids:
            cur = model.ostate(st, o)
            if cur in model.f.resting:
                continue
            if due and ("no-deadline", cur) not in rep["errors"] and not due.open[-1] & due.mine[o] and due.none(len(due.open) - 1, o):
                rep["errors"][("no-deadline", cur)] = due.error(len(due.open) - 1, o)
            if ("timer-exit", cur) in rep["errors"]:
                continue
            ok, sends = False, []       # sends: 걸린 타이머가 이 인스턴스를 보내는, 머무는 상태가 아닌 곳(C-63)
            for t in model.f.timers:
                for tev in t["events"]:
                    if model.allowed(st, tev, o):   # 그 사건을 제약하는 다른 가정과 타이머도 함께 본다
                        for args in model.inputs(tev):
                            r = safe_step(model, st, tev, o, args)
                            if r.kind != "transition":
                                continue
                            if model.ostate(r.st, o) in model.f.resting:
                                ok = True
                            else:
                                sends.append(part("timer-exit", "send", timer=t["id"], to=model.ostate(r.st, o)))
            if not ok:
                more = {"form": "not-resting", "sends": ", ".join(dict.fromkeys(sends))} if sends else {}
                rep["errors"][("timer-exit", cur)] = (dict({"state": cur, "order": o}, **more), trace(st))
                rep["at"][("timer-exit", cur)] = (st, o)
        # 기한의 조건. 모델에 시간이 없으므로 초 단위는 보지 못하고, 기점 사건이 일어난 뒤
        # 조건이 성립하지 않는 모든 상태에 그 조건을 성립시키는 타이머가 걸려 있는지만 본다.
        for w in model.f.within:
            if ("within", w["id"]) in rep["errors"]:
                continue
            for o in model.order_ids:
                if model.count(st, w["event"], o) < 1:
                    continue
                rep["within_hit"].add(w["id"])
                if within_holds(model, w, st, o) or timer_holds(model, w, st, o):
                    continue
                rep["errors"][("within", w["id"])] = (within_params(model, w, st, o), trace(st))
                rep["at"][("within", w["id"])] = (st, o)    # 그 상태. 기한이 읽은 횟수의 포화를 본다(C-50)
                break
        for o in model.order_ids:
            for evn, args in ((e, a) for e in model.f.received for a in model.inputs(e)):
                if not model.allowed(st, evn, o):
                    continue  # 가정 아래에서는 일어나지 않는 사건(그 사건에 걸린 가정과 타이머 가운데 하나라도 깨짐)
                rep["cells"].add((model.ostate(st, o), evn))    # 탐색이 닿은 칸(상태, 사건). 닿지 않은 칸의 주의(C-52)
                # 받은 사건의 값을 표가 읽으면 열린 값마다 가른다(C-37 라, Model.inputs). 읽지 않으면 한 번이다
                r = safe_step(model, st, evn, o, args)
                rep["edges"] += 1

                def tr():   # 시나리오는 처음 기록할 때만 만든다(변이마다 탐색하는 questions 가 빨라진다)
                    return trace(st) + [step_of(evn, o, args)]
                for sat in model.last_saturated:
                    if sat not in rep["saturated"] and sat not in model.unread:
                        rep["saturated"][sat] = (o, tr())
                # 이 걸음에서 셈한 when, does, emits 가 근거로 든 다른 단위의 명제가 넘긴 인자에서 거짓인가(결정 313 의 2, 314, 407.
                # C-60, C-74). 값이 정해지지 않은 걸음(wd)도 그 앞에 셈한 부름은 본다. 근거가 거짓인 것이 탓일 수 있기 때문이다
                for t, ref, g, given, out in model.last_cited:
                    key = ("cited", table, t.id, t.line, ref)
                    if key not in rep["errors"] and not claimed(g, ref, given, out):
                        rep["errors"][key] = (cited_params(ref, g, given, out), tr())
                        rep["at"][key] = (st, o, args)      # 인자가 읽은 횟수의 포화를 본다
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
                        rep["at"][key] = (st, o, args)      # 그 걸음의 앞 상태. 조건이 읽은 횟수의 포화를 본다(C-50)
                    continue
                if r.row and r.row not in rep["reached"]:
                    rep["reached"][r.row] = (tr(), st, r, o)
                rep["raised"].update(e[0] for e in r.em)    # 효과를 셈한 사건(audit 의 since, 결정 111의 1)
                rep["raisers"].update((r.row, e[0]) for e in r.em)      # 그 사건을 내보낸 행(결정 462)
                if model.bounds and beyond_bounds(model, r.st, rep, tr):
                    continue        # 범위의 끝: 그 자리에서 탐색을 끊는다(결정 138). 행은 쓰인 것으로 친다
                if r.st not in parent:
                    if len(parent) >= max_states:
                        rep["truncated"] = True
                        continue
                    parent[r.st] = (st, evn, o, args)
                    q.append(r.st)
                if due:
                    due.edge(r.st, r, evn, o, args)
    if due:     # 다시 들어온 상태를 기다리는 기한(결정 479). 탐색이 상한에서 끊겼으면 닿은 데까지만 본다
        want = {model.ostate(st, o) for st in order for o in model.order_ids} - set(model.f.resting) - {k[1] for k in rep["errors"] if k[0] == "no-deadline"}
        for cur, key, o in due.lapsed(want, max_states):
            if cur is None:
                rep["unwalked"] = True
            else:
                rep["errors"][("no-deadline", cur)] = due.error(key, o)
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


def unanswered(model, st, item, k, r):
    """예시의 k번째 걸음 item(상태 st 에서의 결과 r)에 진술이 답을 정하지 않았으면 까닭의 글, 정했으면 None(결정 484, 486). 탐색이 닿으면
    오류로 보는 것(맞는 행이 없거나 둘 이상, impossible, 값이 정해지지 않음)이다. 예시의 걸음은 범위의 values 밖의 값도 실으므로 탐색이 보지 못한
    자리에 닿는다.

    ignored, handled by, 깨진 가정의 if broken 은 진술이 정한 답이다. drop 없는 가정을 깬 걸음은 표대로 처리하므로, 조건이 하나만 성립하지
    않거나 값이 정해지지 않으면 monitor 처럼(monitor.undefined_step) 답이 없다. 그 걸음이 impossible 행이나 행이 하나도 없는 칸에 닿으면 상태를 그대로
    두고 경보만 내는 것이 답이다(결정 281, C-63)."""
    kind = {"guard-error": "overlap" if r.info else "no-row", "wd": "undefined"}.get(r.kind, r.kind)
    if kind not in ("no-row", "overlap", "impossible", "undefined") or r.kind in ("no-row", "impossible") and not model.allowed(st, item[0], item[1]):
        return None
    more = {"overlap": lambda: {"rows": ", ".join(f"#{x}" for x in r.info)}, "impossible": lambda: {"row": r.row},
            "undefined": lambda: {"detail": r.info}}.get(kind, dict)()
    return part("example-conflict", kind, k=k, step=fmt_ev(item), **more)


def example_steps(model, trace):
    """예시의 사건열 trace 를 상한 없는 모형 model 에서 걸은 것: (마지막 상태, {걸음 번호: 답이 없는 까닭}). 답이 없는 걸음은 상태를 바꾸지 않고
    지나간다."""
    st, out = model.initial(), {}
    for k, item in enumerate(trace, 1):
        r = safe_step(model, st, item[0], item[1], args_of(item))
        gap = unanswered(model, st, item, k, r)
        if gap:
            out[k] = gap
        st = r.st
    return st, out


def run_example(model, ex, where=None, cited=None, why=None, known=()):
    """예시 ex 의 걸음을 돌리고 expect 의 참거짓을 돌려준다. 평가 오류는 False(충돌)다. why 에 목록을 주면 그 까닭(충돌의 진단에 덧붙이는 꼴)을
    더한다. where 는 그 예시가 적힌 기능의 자리다. 예시를 그 진술의 모형에서 돌리는 check 와 diff 의 자체 검사가 넘긴다. 그때 모음이 아닌 것을 도는
    식(not-collection)은 식을 잘못 쓴 것이라 사람이 답한 예시와의 충돌이 아니므로, 그 예시의 자리를 붙여 오류 한 줄로
    낸다(평가 반복 3바퀴의 멈춤 가. 예전에는 TypeError 로 멈췄다). 어휘의 정의 안에서 났으면 정의의 자리 그대로다
    (model.place). diff 가 이전 예시를 새 진술의 모형에서 다시 돌릴 때와 questions 가 예시를 변이의 모형에서 돌릴 때는
    where 가 없어 다른 평가 오류처럼 False 다. 그 모형이 그 식을 처음 평가하게 할 수 있어, 자기 모형에서는 통과하는
    예시로 멈추지 않는다.

    예시의 걸음은 사건의 횟수를 상한(Model.CAP) 없이 센다(결정 247). 상한은 탐색을 유한하게 두려는 것이고 예시의
    trace 는 이미 유한하다. expect 와 걸음의 행의 조건, 가정은 실제 횟수를 읽는다. 탐색(always, within)은 그대로 멈춘다.

    맞는 행이 없거나 둘 이상이거나, impossible 이거나, 값이 정해지지 않는(담는 자리의 한계를 넘음, 0 으로 나눔 따위) 걸음이 있으면 expect 를
    보지 않고 False 다. 확인하지 못한 예시를 통과로 말하지 않는다(결정 486, C-106. 예전에는 앞의 셋을 말없이 지나가, 범위의 values 밖의 값을 적은
    예시가 통과하고 증거가 남았다. 값이 정해지지 않는 걸음은 C-50 부터 주의만 내고 통과시켰다). known 은 그렇게 보지 않고 상태를 바꾸지 않은 채
    지나갈 걸음의 번호들이다. diff 는 이전 진술도 답하지 않은 걸음을 넘긴다. 변이에서 돌리는 questions 는 refutes 로 본다.

    cited 에 목록을 주면 expect 가 근거로 든 다른 단위의 명제 가운데 거짓인 것의 진단(cited-false)을 더한다(결정 407, C-74). 답은
    expect 의 참거짓 그대로다. 그 진술의 예시를 그 진술의 모형에서 보는 check, questions, diff 의 자체 검사가 넘긴다."""
    model = model.uncapped()
    st, gaps = example_steps(model, ex["trace"])
    open_ = next((text for k, text in gaps.items() if k not in known), None)
    if open_:
        if why is not None:
            why.append({"detail": open_, "form": "unanswered"})
        return False
    if cited is not None and cites_call(ex["expect"]):
        told, at = set(), dict(where or {}, section="examples", statement=ex["id"], line=ex.get("line"))
        for ref, g, given, out in model.cites(ex["expect"], None, None, st):
            if ref not in told and not claimed(g, ref, given, out):
                told.add(ref)
                cited.append(diag("cited-false", at, who=ex["id"], trace=ex["trace"], form="example",
                                  **cited_params(ref, g, given, out)))
    try:
        return bool(ev(ex["expect"], {}, View(model, st)))
    except GoetheError as e:
        if where is not None and e.code == "not-collection":
            raise model.place(e, dict(where, section="examples", statement=ex["id"], line=ex.get("line")))
        if why is not None:
            why.append(broken_form(str(e), ()))
        return False
    except WDViolation as w:
        if why is not None:
            why.append(broken_form(str(w), ()))
        return False


def refutes(model, ex, asked=None):
    """사람이 답한 예시 ex 가 변이의 모형 model 을 물리치는가. 걸음마다 변이에 답이 있는데 expect 가 참이 아닌 것이다. 그러면 questions 가 그 변이를 묻지
    않는다.

    변이가 답하지 않는 걸음이 든 예시는 물리친 것이 아니다. 그 걸음을 지나간 뒤의 상태는 변이의 답이 아니어서, 그 상태로 expect 가 거짓이어도 사람이 그
    변이를 물리쳤다고 할 수 없다(결정 486의 4. 예전에는 거짓이면 물리친 것으로 세어, 답한 적이 없는 질문을 거뒀다. 평가 반복 50바퀴의 50-1).

    asked 는 그 변이를 물을 시나리오의 마지막 걸음에 변이의 답이 없을 때의 그 시나리오다(가정을 깬 걸음에서만 그렇다. 나머지는 탐색이 변이를 기각한다).
    예시가 그 시나리오로 시작하면 바로 그 물음에 답한 것이므로 지나가고 expect 를 본다. 그러지 않으면 답을 적어도 같은 질문이 되풀이된다."""
    why = []
    if run_example(model, ex, why=why):
        return False
    if not why or why[0].get("form") != "unanswered":
        return True
    trace = ex["trace"]
    return (asked is not None and len(trace) >= len(asked)
            and all(x[:2] == y[:2] and set(args_of(y)) <= set(args_of(x)) for x, y in zip(trace, asked))
            and not run_example(model, ex, known=range(1, len(trace) + 1)))


def failing_examples(model):
    """기능의 예시를 그 진술의 모형에서 돌려, check 를 실패시키는 진단들(충돌과, 거짓인 명제를 인용한 것)을 적힌 차례로 돌려준다. test 의 앞 검사다."""
    out, file = [], {"file": rel(model.f.path), "role": "feature"}
    for ex in model.f.examples:
        why, cited = [], []
        if not run_example(model, ex, where=file, cited=cited, why=why):
            out.append(conflict(ex, dict(file, line=ex.get("line")), why))
        out += cited
    return out


CODES = {"timer-exit": "timer-exit", "no-deadline": "no-deadline", "within": "within", "impossible": "impossible-reached",
         "no-row": "empty-cell-reached", "guard": "guard", "wd": "negative-reached", "cited": "cited-false"}


def exploration_problems(model, rep, notes=True):
    """탐색에서 드러난 문제를 진단의 목록으로 모은다. 진단의 who 는 문제가 걸린 문장이다.

    notes 가 거짓이면 포화된 횟수를 읽은 판정의 알림(상한 없이 다시 걷기, C-50)을 짓지 않는다. 문제의 갈래와 문장만 쓰는
    쪽(questions 의 변이 기각, test 의 앞 검사)이 그 걷기의 값을 치르지 않게 한다. 진단의 코드와 who 는 같다."""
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
    elif rep["unwalked"]:       # 다시 들어온 상태의 기한을 다 보지 못했다(결정 479)
        out.append(diag("truncated", {"file": rel(model.world.path), "role": "world"}, who="탐색", limit=rep["max_states"], form="deadlines"))
    withins = {w["id"]: w for w in f.within}
    for key, (params, tr) in rep["errors"].items():
        more = {}
        if key[0] == "timer-exit":
            # 그 상태에서 기다리는 기한만 적는다. 예전에는 상관없는 기한도 모두 적었다(결정 477). 없으면 표(4바퀴의 오류 5)
            who, where = ", ".join(awaited(model, tr, rep["at"][key][1])) or table, lifecycle
        elif key[0] == "within":
            who, where = key[1], at(section="within", statement=key[1], line=stmt_line.get(key[1]))
            # 기한의 조건이 포화된 횟수를 읽어 난 위반이면 불변식처럼 덧붙인다(평가 반복 9바퀴의 오류 2, C-50).
            # 처음 찾은 위반이 포화 때문이면 실제 횟수로도 어긋나는 같은 기한의 위반을 찾아 그것을 대신 보인다(C-50의 독립 검토)
            st, o = rep.get("at", {}).get(key, (None, None))
            w = withins[key[1]]
            sat = saturated_reads(model, w["expr"], st, tr, w["var"], o) if notes else []
            other = other_within(model, rep, w) if sat else None
            if other is not None:
                params, tr = other
                sat = []
            params, more = {k: v for k, v in params.items() if k != "detail"}, broken_form(params.get("detail"), sat)
        elif key[0] == "impossible":
            who, where = table, at(section=table, row=key[1], line=row_line.get(key[1]))
            more = {"table": table}     # 글이 표의 이름을 쓴다(194-1, C-56. 예전에는 늘 lifecycle #n)
        elif key[0] == "cited":     # 행(C-60)이나 문장(C-74)이 근거로 든 다른 단위의 명제가 거짓이다
            _, section, nm, line, _ = key
            row = section == table
            who = f"{table} #{nm}" if row else nm
            where = at(section=section, **{"row" if row else "statement": nm}, line=line)
            # 넘긴 인자가 포화된 횟수를 읽어 난 것이면 값이 정해지지 않는 걸음(wd)처럼 덧붙인다. 판정은 그대로다
            here = rep.get("at", {}).get(key)
            sat = (saturated_cited if row else saturated_statement)(model, here, tr, key) if notes else []
            other = (other_cited if row else other_statement)(model, rep, key) if sat else None
            if other is not None:
                params, tr = other
                sat = []
            form = "row" if row else "statement"
            more = {"form": form + "-saturated", "counts": ", ".join(sat)} if sat else {"form": form}
        elif key[0] == "wd":
            # 값이 정해지지 않는 걸음: 그 걸음을 다시 걸어 조건이 성립한 행을 자리에 적고(포화되지 않았을 때도), 그 행이 포화된
            # 횟수를 읽어 난 것이면 덧붙인다(평가 반복 10바퀴의 오류 4, C-52. 판정은 그대로다). 예전에는 표의 머리만 가리켰다
            who, where, more = table, lifecycle, {}
            here = rep.get("at", {}).get(key)
            rid = fired_row(model, here[0], tr[-1][0], here[1], here[2], guard=True) if here is not None else None
            if notes and here is not None:
                sat = saturated_wd(model, here, tr)
                other = other_wd(model, rep, key) if sat else None     # 조건과 기한과 같다(C-50의 독립 검토)
                if other is not None:
                    here, tr = other
                    rid = fired_row(model, here[0], tr[-1][0], here[1], here[2], guard=True)
                    sat = []
                more = {"form": "saturated", "counts": ", ".join(sat)} if sat else {}
            if rid is not None:
                who, where = f"{table} #{rid}", at(section=table, row=rid, line=row_line.get(rid))
        else:
            who, where = table, lifecycle
            if key[0] == "guard" and notes:     # 조건이 포화된 횟수를 읽어 난 것이면 덧붙인다(평가 반복 9바퀴의 오류 1, C-50)
                sat = saturated_guard(model, rep.get("at", {}).get(key), tr)
                other = other_guard(model, rep, key) if sat else None    # 기한과 같다(C-50의 독립 검토)
                if other is not None:
                    params, tr = other
                    sat = []
                more = {"form": "saturated", "counts": ", ".join(sat)} if sat else {}
        out.append(diag(CODES[key[0]], where, who=who, trace=tr, **params, **more))
    exprs = {i["id"]: i["expr"] for i in f.invariants}
    for iid, tr in rep["inv"].items():
        st = rep.get("inv_st", {}).get(iid)
        sat = saturated_reads(model, exprs[iid], st, tr) if notes else []
        why = undefined(model, exprs[iid], None, None, st) if st is not None else None
        out.append(diag("invariant-broken", at(section="always", statement=iid, line=stmt_line.get(iid)),
                        who=iid, trace=tr, **broken_form(why, sat)))
    for nm, (msg, tr) in rep["wd"].items():
        vat = {"file": rel(model.vocab.path), "role": "vocabulary",
               "line": model.vocab.defines[nm].get("line")}
        out.append(diag("negative", vat, who=f"define {nm}", trace=tr, detail=msg, define=nm))
    # 끊은 탐색(상태의 수나 범위의 끝, 결정 138)은 그 너머에서 쓰일 행과 기한을 모르므로 공허함을 판정하지 않는다
    cut = rep["truncated"] or bool(rep["scope_edges"])
    unreached = [t for t in model.core.transitions if t.id not in rep["reached"]] if not cut else []
    # 조건이 포화된 횟수를 읽어 닿지 못한 행이면 덧붙인다. 상한 없이 더 걸어 그 행에 닿는 시나리오를 찾았을 때만이다
    # (평가 반복 9바퀴의 오류 1, C-50. 판정은 그대로다)
    real = saturated_rows(model, rep, unreached) if unreached and notes else {}
    for t in unreached:    # 처리하거나 ignored 로 끝나는 행(펼친 꼴의 전이)
        more = {"form": "saturated", "counts": ", ".join(real[t.id])} if t.id in real else {}
        out.append(diag("vacuous", at(section=table, row=t.id, line=t.line),
                        who=f"{table} #{t.id}", rid=t.id, **more))
    # 기점 사건이 한 번도 일어나지 않은 기한은 시험되지 않았다(발견 8). observes 에 없는 사건은 닫힘 검사가 보고한다.
    events = set(f.received) | set(f.emitted)
    for w in f.within:
        if w["id"] not in rep["within_hit"] and w["event"] in events and not cut:
            out.append(diag("within-vacuous", at(section="within", statement=w["id"], line=stmt_line.get(w["id"])),
                            who=w["id"], event=w["event"]))
    return out


def recording(model):
    """model 의 사본. 식과 걸음이 count 로 읽은 횟수의 (사건, 인스턴스)를 읽은 차례로 seen 에 모은다. 판정은 같다. memo 는
    쓰지 않는다(모아 둔 참거짓을 꺼내면 그 식이 읽는 횟수를 보지 못함). 상한 없는 사본(Model.uncapped)에도 쓴다(C-50)."""
    m = copy.copy(model)
    m.memo, m.own_memo, m.last_saturated, m.seen = None, None, [], []
    base = type(model).count

    def count(st, evn, o):
        if (evn, o) not in m.seen:
            m.seen.append((evn, o))
        return base(m, st, evn, o)
    m.count = count
    return m


def walk_real(real, tr):
    """상한 없는 사본 real 로 시나리오 tr 을 처음부터 걸은 상태. 값이 정해지지 않는 걸음은 상태를 바꾸지 않는다(safe_step)."""
    s = real.initial()
    for step in tr:
        s = safe_step(real, s, step[0], step[1], args_of(step)).st
    return s


def over_cap(model, reads, st, s):
    """읽은 횟수 reads 가운데 탐색의 상태 st 에서 상한에 있고(st 가 None 이면 보지 않음) 상한 없이 걸은 상태 s 에서 상한을
    넘은 것들("사건(인스턴스)", 읽은 차례)."""
    cap = model.CAP
    return [f"{e}({o})" for e, o in reads
            if (st is None or st[2][model.count_index(e, o)] >= cap) and s[2][model.count_index(e, o)] > cap]


def saturated_reads(model, expr, st, tr, var=None, o=None):
    """불변식이나 기한의 조건 expr 이 위반한 상태 st 에서 읽은 횟수 가운데 포화된 것들("사건(인스턴스)", 읽은 차례). 판정은
    바꾸지 않는다. 기한은 var 에 인스턴스 o 를 둔다(평가 반복 9바퀴의 오류 2, C-50).

    상태의 횟수는 상한(Model.CAP)에서 멈춘 수다. 그 문장이 읽은 횟수가 상한에 있으면 시나리오 tr 을 상한 없이 다시 걸어
    실제 횟수를 세고, 상한을 넘은 것만 고른다. 횟수끼리 더하거나 견주는 문장은 그래서 거짓 위반이 날 수 있다
    (평가 반복 7바퀴의 오류 1, C-48). 상한에 이른 횟수가 없으면 다시 걷지 않는다.

    다시 걸은 상태에서 그 문장이 참일 때만 고른다. 실제 횟수로도 거짓이면 진짜 위반이라 알리지 않는다. 상한 없는 사본은
    행의 조건과 가정도 실제 횟수로 다시 가르므로 탐색이 걷지 않은 길로 갈 수 있다. 그 길에서 평가가 멈추면(0 으로
    나누는 따위) 알리지 않을 뿐 판정은 그대로다(C-48 의 독립 검토)."""
    cap = model.CAP
    if st is None or not any(c >= cap for c in st[2]):
        return []       # 횟수는 줄지 않으므로 이 상태까지 어느 횟수도 상한을 넘은 적이 없다
    reads = recording(model)
    try:
        reads.truth(expr, var, o, st)
    except (WDViolation, GoetheError):
        pass        # 위반이 평가의 멈춤이었어도 그때까지 읽은 횟수를 본다
    real = model.uncapped()
    try:
        s = walk_real(real, tr)
        if not real.truth(expr, var, o, s):
            return []
    except (WDViolation, GoetheError):
        return []
    # 그 문장이 읽은 횟수가 상한을 넘었으면 그것을, 아니면 앞 걸음에서 포화된 횟수를 읽어 갈린 자리를 적는다(필드나 상태가
    # 갈린 뒤의 문장. C-50의 독립 검토)
    return over_cap(model, reads.seen, st, s) or diverged(model, tr)


def saturated_guard(model, at, tr):
    """'조건이 정확히 하나만' 의 걸음(at = 앞 상태, 인스턴스, 값)에서 행의 조건이 읽은 횟수 가운데 포화된 것들. 시나리오 tr 을
    상한 없이 다시 걸어 그 걸음의 조건이 정확히 하나만 성립할 때만 고른다(saturated_reads 와 같은 다시 걷기, 평가 반복
    9바퀴의 오류 1, C-50). 판정은 바꾸지 않는다."""
    if at is None or not any(c >= model.CAP for c in at[0][2]):
        return []
    st, o, args = at
    reads = recording(model)
    try:
        reads.step(st, tr[-1][0], o, args=args)
    except (WDViolation, GoetheError):
        pass
    real = model.uncapped()
    try:
        s = walk_real(real, tr[:-1])
        r = safe_step(real, s, tr[-1][0], o, args)
    except GoetheError:
        return []
    # 실제 횟수로도 조건이 정확히 하나가 아니면 포화 때문이 아니다. 조건 행과 impossible 행이 짝인 칸(결정 263)에서 실제 횟수로는
    # 조건이 하나도 성립하지 않아 impossible 행에 닿아도 그 걸음은 여전히 오류다(C-54 다)
    if r.kind in ("guard-error", "impossible"):
        return []
    return over_cap(model, reads.seen, st, s) or diverged(model, tr)


def saturated_wd(model, at, tr):
    """값이 정해지지 않는 걸음(at = 앞 상태, 인스턴스, 값)에서 읽은 횟수 가운데 포화된 것들. 시나리오 tr 을 상한 없이 다시 걸어
    그 걸음의 값이 정해질 때만 고른다(saturated_guard 와 같은 다시 걷기, 평가 반복 10바퀴의 오류 4, C-52). 판정은 바꾸지
    않는다."""
    if at is None or not any(c >= model.CAP for c in at[0][2]):
        return []
    st, o, args = at
    reads = recording(model)
    try:
        reads.step(st, tr[-1][0], o, args=args)
    except (WDViolation, GoetheError):
        pass        # 값이 정해지지 않은 걸음이어도 그때까지 읽은 횟수를 본다
    real = model.uncapped()
    try:
        s = walk_real(real, tr[:-1])
        r = safe_step(real, s, tr[-1][0], o, args)
    except GoetheError:
        return []
    if r.kind in ("wd", "guard-error", "impossible"):
        return []
    return over_cap(model, reads.seen, st, s) or diverged(model, tr)


def cited_params(ref, g, given, out):
    """인자 given 에 out 을 낸 단위 g 의 명제 ref 가 거짓이라는 진단의 값들."""
    return {"ref": ref, "noun": g.NOUN, "name": g.name, "input": g.shown(given), "result": show_value(out)}


def false_cites(model, key):
    """마지막 걸음에서 열쇠 key(행, 근거)의 인용이 거짓인 부름들 [(단위, 인자, 결과)]."""
    return [(g, given, out) for t, ref, g, given, out in model.last_cited
            if (t.id, t.line, ref) == key[2:] and not claimed(g, ref, given, out)]


def saturated_cited(model, at, tr, key):
    """인용한 명제가 거짓인 걸음(at = 앞 상태, 인스턴스, 값)에서 읽은 횟수 가운데 포화된 것들. 시나리오 tr 을 상한 없이 다시 걸어
    그 걸음의 인용이 참일 때만 고른다(saturated_wd 와 같은 다시 걷기, C-60)."""
    if at is None or not any(c >= model.CAP for c in at[0][2]):
        return []
    st, o, args = at
    reads = recording(model)
    try:
        reads.step(st, tr[-1][0], o, args=args)
    except (WDViolation, GoetheError):
        pass
    real = model.uncapped()
    try:
        s = walk_real(real, tr[:-1])
        r = safe_step(real, s, tr[-1][0], o, args)
    except GoetheError:
        return []
    if r.kind in ("wd", "guard-error", "impossible") or false_cites(real, key):
        return []
    return over_cap(model, reads.seen, st, s) or diverged(model, tr)


def saturated_statement(model, at, tr, key):
    """불변식이나 기한이 인용한 명제가 거짓인 상태(at = 상태, 인스턴스)에서 그 문장이 읽은 횟수 가운데 포화된 것들. 시나리오 tr 을
    상한 없이 다시 걸은 상태에서 그 문장의 그 인용이 참일 때만 고른다(saturated_cited 와 같음, C-74)."""
    if at is None or not any(c >= model.CAP for c in at[0][2]):
        return []
    st, o = at
    x = next(x for section, x in model.citing_statements if (section, x["id"], x.get("line")) == key[1:4])
    reads, real = recording(model), model.uncapped()
    reads.cites(x["expr"], x.get("var"), o, st)
    try:
        s = walk_real(real, tr)
    except GoetheError:
        return []
    if any(ref == key[-1] and not claimed(g, ref, given, out) for ref, g, given, out in real.cites(x["expr"], x.get("var"), o, s)):
        return []
    return over_cap(model, reads.seen, st, s) or diverged(model, tr)


def diverged(model, tr):
    """시나리오 tr 을 횟수를 상한(Model.CAP)에서 멈춰 세는 model 과 상한 없는 사본으로 나란히 걸어, 처음 갈린 걸음(결과의
    갈래나 행이나 내보낸 사건이 다르거나, 횟수 밖의 상태인 상태와 필드가 다름)에서 읽어 상한을 넘은 횟수들("사건(인스턴스)",
    읽은 차례). 갈리지 않았으면 빈 목록이다. 두 모델은 상한을 넘은 횟수만 다르므로 처음 갈린 걸음은 그런 횟수를 읽은
    걸음이다. 포화된 횟수를 읽은 칸이 정한 필드나 상태를 뒤의 걸음이 읽어 난 판정의 까닭을 적는다(C-50의 독립 검토)."""
    real = model.uncapped()
    c, s = model.initial(), real.initial()
    for step in tr:
        evn, o, args = step[0], step[1], args_of(step)
        rec = recording(real)
        try:
            rr = safe_step(rec, s, evn, o, args)
            cr = safe_step(model, c, evn, o, args)
        except GoetheError:
            return []
        if (rr.kind, rr.row) != (cr.kind, cr.row) or Counter(rr.em) != Counter(cr.em) or rr.st[:2] != cr.st[:2]:
            return over_cap(model, rec.seen, None, s)
        c, s = cr.st, rr.st
    return []


def real_search(model, rep, seeds, goal, wanted, reads=None, limit=REAL_STEPS):
    """상한 없는 사본으로 탐색의 상태 seeds 의 시나리오 끝에서 너비 우선으로 더 걷는다. 걸음마다 goal(real, s, 사건, 인스턴스,
    값, 결과)가 돌려준 열쇠(하나나 목록. None 이 아니고 wanted 에 든 것)마다 처음 찾은 (시나리오, 포화된 횟수들, 결과)의 사전이다. 포화된
    횟수는 그 걸음에서 읽어 상한을 넘은 횟수이고, 없으면 그 시나리오에서 상한 있는 걸음과 처음 갈린 걸음의 것이다(diverged).
    limit 걸음에서 그친다. 탐색처럼 가정 아래의 사건만 넣고, 범위의 끝을 넘은 상태에서는 더 걷지 않는다(C-50).

    탐색의 상태는 사건의 횟수를 상한(Model.CAP)에서 멈춰 세므로 상한 너머의 횟수를 읽는 조건과 칸은 거기서 갈리지 않는다.
    그래서 공허함이나 담는 자리의 한계처럼 '그런 걸음이 없다'는 판정은 실제 횟수로 다시 걸어 보아야 한다. 시나리오는 앞
    걸음을 가리키는 고리로 두고 찾았을 때만 잇는다(걸음마다 시나리오를 베끼면 깊이의 제곱으로 느려짐. C-50의 독립 검토).
    reads(real, 열쇠, 결과)를 주면 포화된 횟수를 그 걸음 대신 걸음 뒤의 상태에서 읽은 것으로 본다(불변식, C-64)."""
    real = model.uncapped()
    real.own_memo = {}      # 걸음의 수가 limit 로 묶여 있으므로 모아도 된다. 식이 읽는 것이 같은 상태에서 다시 셈하지 않는다(C-64)
    found, q, seen = {}, deque(), set()

    def path(node, last):
        steps = [last]
        while node[0] is not None:
            node, step = node
            steps.append(step)
        return list(node[1]) + steps[::-1]
    for st in seeds:
        tr = rep["trace"](st)
        try:
            s = walk_real(real, tr)
        except GoetheError:
            continue
        if s not in seen:
            seen.add(s)
            q.append((s, (None, tuple(tr))))
    steps = 0
    while q and len(found) < len(wanted):
        s, node = q.popleft()
        for o in real.order_ids:
            for evn in real.f.received:
                for args in real.inputs(evn):
                    if steps >= limit or len(found) == len(wanted):
                        return found
                    steps += 1
                    try:
                        if not real.allowed(s, evn, o):
                            continue
                        r = safe_step(real, s, evn, o, args)
                        key = goal(real, s, evn, o, args, r)
                    except GoetheError:
                        continue
                    step = step_of(evn, o, args)
                    for k in key if isinstance(key, list) else [key]:
                        if k is None or k not in wanted or k in found:
                            continue
                        tr = path(node, step)
                        if reads is not None:
                            names = reads(real, k, r) or diverged(model, tr)
                        else:
                            rec = recording(real)
                            try:
                                rec.step(s, evn, o, args=args)
                            except (WDViolation, GoetheError):
                                pass
                            names = over_cap(model, rec.seen, None, s) or diverged(model, tr)
                        if names:
                            found[k] = (tr, names, r)
                    if r.kind in ("transition", "ignored", "broken") and not real.beyond(r.st) and r.st not in seen:
                        seen.add(r.st)
                        q.append((r.st, (node, step)))
    return found


OTHER_TRIES = 50        # 포화 때문인 첫 오류 대신 실제 횟수로도 나는 같은 오류를 찾을 때 다시 걸어 볼 수(C-50)


def other_guard(model, rep, key):
    """'조건이 정확히 하나만' 의 열쇠 key(상태, 사건)에서 처음 찾은 것이 포화 때문일 때, 탐색의 상태를 너비 우선의 차례로 다시
    보아 실제 횟수로도 조건이 정확히 하나가 아닌 걸음(params, 시나리오)을 찾는다. 없으면 None. 포화된 걸음을 다시 걸어 보는
    것은 OTHER_TRIES 번까지다. 열쇠마다 처음 찾은 것 하나만 보이므로, 그것이 포화 때문이면 같은 열쇠의 진짜 오류가 그 알림
    뒤에 가려진다(C-50의 독립 검토)."""
    _, state, evn = key
    tries = 0
    for st in rep["order"]:
        for o in model.order_ids:
            if model.ostate(st, o) != state or not model.allowed(st, evn, o):
                continue
            for args in model.inputs(evn):
                r = safe_step(model, st, evn, o, args)
                if r.kind != "guard-error":
                    continue
                tr = rep["trace"](st) + [step_of(evn, o, args)]
                if not saturated_guard(model, (st, o, args), tr):
                    return {"n": len(r.info), "state": state, "event": evn, "rids": r.info}, tr
                tries += 1
                if tries >= OTHER_TRIES:
                    return None
    return None


def other_wd(model, rep, key):
    """값이 정해지지 않는 걸음의 열쇠 key 에서 처음 찾은 것이 포화 때문일 때 실제 횟수로도 값이 정해지지 않는 같은 걸음((앞
    상태, 인스턴스, 값), 시나리오)을 찾는다(other_guard 와 같음, C-52). 없으면 None."""
    tries = 0
    for st in rep["order"]:
        for o in model.order_ids:
            for evn in model.f.received:
                if not model.allowed(st, evn, o):
                    continue
                for args in model.inputs(evn):
                    r = safe_step(model, st, evn, o, args)
                    if r.kind != "wd" or r.info != key[1]:
                        continue
                    tr = rep["trace"](st) + [step_of(evn, o, args)]
                    if not saturated_wd(model, (st, o, args), tr):
                        return (st, o, args), tr
                    tries += 1
                    if tries >= OTHER_TRIES:
                        return None
    return None


def other_cited(model, rep, key):
    """거짓인 인용의 열쇠 key 에서 처음 찾은 것이 포화 때문일 때 실제 횟수로도 거짓인 걸음(params, 시나리오)을 찾는다(other_guard 와
    같음, C-60). 없으면 None."""
    tries = 0
    for st in rep["order"]:
        for o in model.order_ids:
            for evn in model.f.received:
                if not model.allowed(st, evn, o):
                    continue
                for args in model.inputs(evn):
                    safe_step(model, st, evn, o, args)
                    bad = false_cites(model, key)
                    if not bad:
                        continue
                    tr = rep["trace"](st) + [step_of(evn, o, args)]
                    if not saturated_cited(model, (st, o, args), tr, key):
                        return cited_params(key[-1], *bad[0]), tr
                    tries += 1
                    if tries >= OTHER_TRIES:
                        return None
    return None


def other_statement(model, rep, key):
    """불변식이나 기한의 거짓인 인용의 열쇠 key 에서 처음 찾은 것이 포화 때문일 때 실제 횟수로도 거짓인 상태(params, 시나리오)를
    찾는다(other_cited 와 같음, C-74). 없으면 None."""
    tries = 0
    for st in rep["order"]:
        for k, o, params in statement_cites(model, st):
            if k != key:
                continue
            tr = rep["trace"](st)
            if not saturated_statement(model, (st, o), tr, key):
                return params, tr
            tries += 1
            if tries >= OTHER_TRIES:
                return None
    return None


def other_within(model, rep, w):
    """기한 w 의 위반에서 처음 찾은 것이 포화 때문일 때 실제 횟수로도 어긋나는 위반(params, 시나리오)을 찾는다(other_guard 와
    같음). 없으면 None."""
    tries = 0
    for st in rep["order"]:
        for o in model.order_ids:
            if (model.count(st, w["event"], o) < 1 or within_holds(model, w, st, o)
                    or timer_holds(model, w, st, o)):
                continue
            tr = rep["trace"](st)
            if not saturated_reads(model, w["expr"], st, tr, w["var"], o):
                return within_params(model, w, st, o), tr
            tries += 1
            if tries >= OTHER_TRIES:
                return None
    return None


def capped_seeds(model, rep, events=None):
    """상한 없이 더 걸어 볼 탐색의 상태들(너비 우선의 차례, REAL_SEEDS 개까지): 사건의 횟수가 상한에 이른 상태다. events 를
    주면 그 사건들의 횟수가 상한에 이른 상태만이다."""
    cap, out = model.CAP, []
    idx = [i for (e, _), i in model.cidx.items() if events is None or e in events]
    for st in rep["order"]:
        if any(st[2][i] >= cap for i in idx):
            out.append(st)
            if len(out) >= REAL_SEEDS:
                break
    return out


def seeds_of_each(model, rep, events):
    """capped_seeds 를 사건마다 고르게 나눈 것. 사건마다 그 횟수가 상한에 이른 처음 상태들을 번갈아 둔다. 한데 모아 고르면 얕은 상태에서
    상한에 이르는 사건이 자리를 다 차지해, 바로 다음 걸음에서 깨지는 불변식도 찾지 못한다(C-64 의 독립 검토)."""
    each = [capped_seeds(model, rep, {e})[:max(1, REAL_SEEDS // len(events))] for e in sorted(events)]
    out = [st for group in zip_longest(*each) for st in group if st is not None]
    return list(dict.fromkeys(out))


def saturated_rows(model, rep, rows):
    """닿지 못한 행들(rows) 가운데 상한 없이 더 걸으면 닿는 것과 그 걸음이 읽어 상한을 넘은 횟수들 {행 번호: ["사건(인스턴스)"]}.
    탐색에서 사건이 포화되지 않았으면 횟수는 실제와 같으므로 걷지 않는다(평가 반복 9바퀴의 오류 1, C-50)."""
    if not rep["saturated"]:
        return {}
    wanted = {t.id for t in rows}

    def goal(real, s, evn, o, args, r):
        if r.row in wanted and r.kind in ("transition", "ignored"):
            return r.row
        return None
    found = real_search(model, rep, capped_seeds(model, rep), goal, wanted)
    return {rid: names for rid, (_, names, _) in found.items()}


def cell_counts(model):
    """does 와 emits 칸(담는 자리의 값)이 횟수를 읽는 행들 {행 번호: 읽는 사건들}. 새 꼴의 행만 본다(C-50)."""
    out = {}
    for t in model.core.transitions:
        if getattr(t, "form", 1) != 2:
            continue
        exprs = [u.amount for u in t.updates] + [x for e in t.emits for _, x in e.values]
        names = {n[1] for e in exprs if e is not None for n in walk(e) if n[0] == "count"}
        if names:
            out[t.id] = names
    return out


def limit_notes(model, rep):
    """does 와 emits 칸이 포화된 횟수를 읽어, 탐색에서는 담는 자리의 한계 안이었지만 실제 횟수로는 한계를 넘는 걸음의
    주의(평가 반복 9바퀴의 오류 1의 a, C-50). 통과와 실패는 바꾸지 않는다. 상한 없이 더 걸어 그런 걸음을 찾았을 때만 내고,
    시나리오는 그 걸음까지다. 탐색이 끊겼거나 이미 값이 정해지지 않는 걸음을 보고했으면 보지 않는다."""
    cells = cell_counts(model)
    if not cells or not rep["saturated"] or rep["truncated"] or any(k[0] == "wd" for k in rep["errors"]):
        return []
    events = {e for names in cells.values() for e in names}
    wanted = set(cells)

    def goal(real, s, evn, o, args, r):
        if r.kind != "wd":
            return None
        rid = fired_row(real, s, evn, o, args)
        return rid if rid in wanted else None
    found = real_search(model, rep, capped_seeds(model, rep, events), goal, wanted)
    f = model.f
    table = getattr(f, "table", "lifecycle")
    out = []
    for rid in sorted(found, key=lambda x: [t.id for t in model.core.transitions].index(x)):
        tr, names, r = found[rid]
        t = model.by_id[rid]
        out.append(diag("saturated", {"file": rel(f.path), "role": "feature", "section": table, "row": rid,
                                      "line": t.line},
                        who=f"{table} #{rid}", trace=tr, form="limit", table=table, rid=rid,
                        counts=", ".join(names), detail=r.info))
    return out


def within_reach(real, tr):
    """시나리오 tr 이 상한 없는 사본 real 에서도 가정 아래의 것이고 범위의 끝(bound)을 넘은 상태를 지나 더 걷지 않는가. 탐색은 멈춘
    횟수로 그렇게 골랐으므로, 횟수를 읽는 칸이 갈리면 실제로는 가정이 막는 걸음이 들 수 있다(C-64 의 독립 검토)."""
    s = real.initial()
    for step in tr:
        if real.beyond(s) or not real.allowed(s, step[0], step[1]):
            return False
        try:
            s = safe_step(real, s, step[0], step[1], args_of(step)).st
        except GoetheError:
            return False
    return not real.beyond(s)


def invariant_notes(model, rep):
    """포화된 횟수를 읽어 탐색에서는 깨지지 않았지만 실제 횟수로는 깨지는 불변식의 주의(219-2 의 답에 딸린 일, 결정 334, C-64).
    탐색이 한 번도 견주지 않은 것(uncompared_notes 와 같은 셈)은 성립했다고 하지 않고 꼴 invariant-uncompared 로 적는다(C-100).
    limit_notes 처럼 통과와 실패는 바꾸지 않는다. 상한 없이 더 걸어 깨지는 상태를 찾았을 때만 내고, 시나리오는 그 상태까지다.
    찾지 못한 것이 성립한다는 뜻은 아니다(real_search 의 크기만큼만 걷는다). 그 사건의 포화의 주의는 그대로 함께 난다.
    탐색이 끊겼으면 보지 않고, 탐색에서 이미 깨진 불변식은 그 오류(invariant-broken)가 알린다."""
    if not rep["saturated"] or rep["truncated"]:
        return []
    f, watched, events = model.f, {}, set()
    for inv in f.invariants:
        if inv["id"] in rep["inv"]:
            continue
        got = state_reads(inv["expr"], model.vocab, model.state_field)
        counts = set(rep["saturated"]) if got is None else got[2] & set(rep["saturated"])
        if counts:
            watched[inv["id"]] = inv
            events |= counts
    if not watched:
        return []
    held = set()        # 이미 본 상태. 같은 상태에 여러 걸음이 닿는다

    def goal(real, s, evn, o, args, r):
        # 범위의 끝(bound)을 넘은 상태의 불변식은 탐색도 보지 않는다. 거기서 깨진 것은 포화 때문이 아니다(C-64 의 독립 검토)
        if r.kind not in ("transition", "ignored", "broken") or r.st in held or real.beyond(r.st):
            return None
        held.add(r.st)
        return [iid for iid, inv in watched.items() if not holds(real, inv["expr"], r.st)]

    def reads(real, iid, r):
        rec = recording(real)
        try:
            rec.truth(watched[iid]["expr"], None, None, r.st)
        except (WDViolation, GoetheError):
            pass
        return over_cap(model, rec.seen, None, r.st)
    plain = model.uncapped()
    seeds = [st for st in seeds_of_each(model, rep, events) if within_reach(plain, rep["trace"](st))]
    found = real_search(model, rep, seeds, goal, set(watched), reads, INV_STEPS)
    idle = left_uncompared(model, rep["order"], [inv for iid, inv in watched.items() if iid in found])
    return [diag("saturated", {"file": rel(f.path), "role": "feature", "section": "always", "statement": iid,
                               "line": inv.get("line")},
                 who=iid, trace=found[iid][0], form="invariant-uncompared" if iid in idle else "invariant", id=iid, counts=", ".join(found[iid][1]))
            for iid, inv in watched.items() if iid in found]


def holds(model, expr, st):
    """불변식의 식이 상태 st 에서 성립하는가. 탐색처럼 값이 정해지지 않으면 깨진 것으로 본다."""
    try:
        return model.truth(expr, None, None, st)
    except WDViolation:
        return False


def fired_row(model, st, evn, o, args, guard=False):
    """st 에서 사건 evn(인스턴스 o, 값 args)에 조건이 성립하는 행이 하나뿐이면 그 행 번호, 아니면 None. 값이 정해지지 않아
    걸음의 결과에 행이 없는 때(safe_step 의 wd) 어느 행이었는지 본다. guard 가 참이면 조건을 평가하다 값이 정해지지 않은
    행(Model._step 처럼 적힌 차례로 조건을 모두 평가하므로 처음 그런 행)의 번호를 돌려준다. 값이 정해지지 않는 걸음의 자리를
    적을 때 쓴다(C-52의 독립 검토). 예전에는 None 이라 표의 머리만 가리켰다."""
    entries = model.core.cells.get((model.ostate(st, o), evn), [])
    if impossible_pair(entries) is not None:    # 조건 행과 짝인 impossible 행에는 조건이 없다(결정 263)
        entries = [t for t in entries if t.kind == "transition"]
    hit = []
    for t in entries:
        if t.kind != "transition":
            return None
        mine = args if getattr(t, "form", 1) != 2 else tuple(x for x in args if x[0] in t.binds)
        try:
            if t.cond.guard is None or model.truth(t.cond.guard, model.subj_var, o, st, mine):
                hit.append(t.id)
        except WDViolation:
            return t.id if guard else None
        except GoetheError:
            return None
    return hit[0] if len(hit) == 1 else None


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


def held_at(model, s, st):
    """상태 st 에서 불변식이나 기한 s 를 견준 것마다의 held_back 의 답들. 기한은 기점 사건이 일어난 인스턴스마다 본다(explore 가 그 조건을 보는
    곳과 같음). 조건의 값이 정해지지 않은 것은 성립하지 않은 것으로 판정하므로(within_holds) 견준 것이다."""
    v, out = View(model, st), []
    envs = [{s["var"]: model.ref(o)} for o in model.order_ids if model.count(st, s["event"], o) >= 1] if "event" in s else [{}]
    for env in envs:
        try:
            out.append(held_back(s["expr"], env, lambda e, env: ev(e, env, v), lambda c, env: model.coll(st, c, env, v)))
        except WDViolation:
            out.append(None)
    return out


def left_uncompared(model, states, statements):
    """문장들 statements 가운데 상태 states 어디에서도 견주지 않은 것 {이름: (문장, (깊이, 막은 갈래))}. 갈래는 가장 멀리 이른 자리의 것이고, 기점
    사건이 일어나지 않은 기한은 anchor 다."""
    left = {s["id"]: (s, (-1, "anchor" if "event" in s else "every")) for s in statements}
    for st in states:
        if not left:
            break
        for sid, (s, far) in list(left.items()):
            held = held_at(model, s, st)
            if None in held:
                del left[sid]
            else:
                left[sid] = (s, max([far, *held]))
    return left


def uncompared_note(model, s, why, kind, **form):
    """불변식이나 기한 s 를 한 번도 견주지 않아 kind 증거를 남기지 않는다는 주의."""
    within = "event" in s
    reason = part("statement-uncompared", "whenever-after" if within and why == "whenever" else why, event=s.get("event"))
    return diag("statement-uncompared", {"file": rel(model.f.path), "role": "feature", "section": "within" if within else "always",
                                         "statement": s["id"], "line": s.get("line")},
                who=s["id"], id=s["id"], kind=kind, reason=reason, **form)


def uncompared_notes(model, rep):
    """always 와 within 의 문장 가운데 이 탐색이 한 번도 견주지 않은 것의 주의(결정 450, 452). check 는 그런 문장에 checked 증거를 남기지 않는다.
    통과와 실패는 바꾸지 않는다. 상태의 수로 끊은 탐색은 check 가 통과하지 못하므로 보지 않고, 깨진 문장은 견준 것이다. 기점 사건이 일어나지 않은
    기한은 탐색을 범위의 끝에서 끊었을 때만 든다. 끊지 않았으면 공허함의 오류(within-vacuous)다."""
    if rep["truncated"]:
        return []
    f = model.f
    events = set(f.received) | set(f.emitted) if rep["scope_edges"] else set()
    seen = [s for s in f.invariants if s["id"] not in rep["inv"]]
    seen += [w for w in f.within if ("within", w["id"]) not in rep["errors"] and (w["id"] in rep["within_hit"] or w["event"] in events)]
    return [uncompared_note(model, s, far[1], "checked") for s, far in left_uncompared(model, rep["order"], seen).values()]


def untested_notes(model, rep, real, walks):
    """test 가 tested 증거를 남기지 않을 불변식의 주의(결정 452, 454). walks 는 상한 없는 사본 real 로 걸은 무작위 실행들의 걸음 (사건, 인스턴스, 앞 상태,
    결과, 값)이다. 범위의 끝(bound)을 넘은 상태는 탐색처럼 보지 않는다. 기한은 test 가 견주지 않고 tested 도 남기지 않는다.

    탐색이 견주지 않은 불변식은 무작위 실행이 지난 상태에서도 견준 것이 없거나, 견주었지만 성립하지 않은 것이 있으면 남기지 않는다(C-86). 탐색에서 성립한
    불변식은 무작위 실행에서 성립하지 않으면(unheld) 남기지 않는다(C-87)."""
    left, notes = left_uncompared(model, rep["order"], model.f.invariants), {}
    at = {}             # 무작위 실행이 지난 상태 → 거기에 처음(가장 적은 걸음으로) 이른 자리
    for w, n in by_depth(walks) if left else ():
        st = walks[w][n][3].st
        if st not in at and not real.beyond(st):
            at[st] = (w, n)
    bad = unheld(model, rep, real, walks, [s for s in model.f.invariants if s["id"] not in left])
    for s, far in left.values():
        seen, first = False, far[1]     # 무작위 실행에서 견준 것이 있는가. 탐색이 견주지 않은 까닭(26바퀴의 오류 5. 아래에서 far 는 더 멀리 간다)
        for st, where in at.items():
            try:
                held = held_at(real, s, st)[0]
                ok = held is not None or holds(real, s["expr"], st)
            except GoetheError:     # 탐색이 닿지 않은 상태에서 난 평가 오류. 견준 것으로 세지 않는다
                continue
            far, seen = far if held is None else max(far, held), seen or held is None
            if not ok:
                bad[s["id"]] = where
                break
        if not seen:
            notes[s["id"]] = uncompared_note(model, s, far[1], "tested")
        elif s["id"] in bad:
            notes[s["id"]] = unheld_note(model, s, walks, bad[s["id"]], form="walks-only", reason=part("statement-uncompared", first))
    for s in model.f.invariants:
        if s["id"] in bad and s["id"] not in left:
            notes[s["id"]] = unheld_note(model, s, walks, bad[s["id"]])
    return [notes[s["id"]] for s in model.f.invariants if s["id"] in notes]


def by_depth(walks):
    """무작위 실행들의 걸음의 자리 (실행, 걸음)를 걸음의 수가 적은 것부터. 처음 찾은 자리의 시나리오가 그 실행들 가운데 가장 짧다."""
    return ((w, n) for n in range(max(map(len, walks), default=0)) for w in range(len(walks)) if n < len(walks[w]))


def unheld(model, rep, real, walks, invariants):
    """탐색에서 성립한 불변식들 invariants 가운데 무작위 실행이 지난 상태에서 성립하지 않는 것 {이름: (실행, 걸음)}(결정 454, C-87).

    불변식은 가정 아래의 주장인데 무작위 실행은 가정과 타이머를 깨는 사건도 넣는다. 그래서 지난 상태에서도, 같은 걸음에서 그런 사건을 뺀 상태(kept)에서도
    성립하지 않는 것만 센다. 뺀 걸음은 가정 아래의 것이라 탐색과 다른 것은 횟수의 상한뿐이다. 식이 읽는 횟수가 상한에 걸린 적이 없는
    탐색(rep["saturated"]가 빔)은 그 걸음을 모두 지났으므로 다시 보지 않는다."""
    if not rep["saturated"]:
        return {}
    def false_at(s, st):
        try:
            return not holds(real, s["expr"], st)
        except GoetheError:     # 탐색이 닿지 않은 상태에서 난 평가 오류. 견준 것으로 세지 않는다
            return False
    kept, bad, false = [real.initial()] * len(walks), {}, {}        # false: 뺀 상태마다 거기서 성립하지 않는 것들
    for w, n in by_depth(walks):
        if len(bad) == len(invariants):
            break
        evn, o, pre, r, vals = walks[w][n]
        if real.allowed(kept[w], evn, o):
            own = r if kept[w] == pre else safe_step(real, kept[w], evn, o, real.own(evn, vals))
            if own.kind in ("transition", "ignored"):
                kept[w] = own.st
        st = kept[w]
        if st not in false:
            false[st] = [] if real.beyond(st) else [s for s in invariants if s["id"] not in bad and false_at(s, st)]
        for s in false[st]:
            if s["id"] not in bad and (r.st == st or not real.beyond(r.st) and false_at(s, r.st)):
                bad[s["id"]] = (w, n)
    return bad


def unheld_note(model, s, walks, where, **more):
    """불변식 s 가 무작위 실행의 자리 where(실행, 걸음)의 상태에서 성립하지 않아 tested 증거를 남기지 않는다는 주의. 시나리오는 그 상태까지다."""
    w, n = where
    return diag("statement-unheld", {"file": rel(model.f.path), "role": "feature", "section": "always", "statement": s["id"], "line": s.get("line")},
                who=s["id"], trace=[step_of(evn, o, vals) for evn, o, _, _, vals in walks[w][:n + 1]], id=s["id"], kind="tested", **more)


def unreached_cells(model, rep):
    """한 행이 묶는 칸(in 칸의 상태와 on 칸의 사건의 짝) 가운데 탐색이 닿지 않은 칸들 [(행 번호, [(상태, 사건)])]. 칸의 일부에만
    닿은 행을 적는다(평가 반복 10바퀴의 설계 변경 10-1의 답 (나), C-52). 하나에도 닿지 않은 전이 행과 ignored 행은 공허함
    (vacuous)이 알리므로 적지 않는다. 넘긴 행(handled by)은 공허함이 보지 않으므로 하나에도 닿지 않은 행도 적는다(PR #191 의
    남은 질문 4의 답, 결정 267, C-55. 예전에는 말이 없었다).
    impossible 행은 닿지 않는 것이 그 주장이라 보지 않는다. 끊은 탐색(상태의 수나 범위의 끝)은 그 너머에서 닿을 칸을 모르므로
    보지 않는다(공허함과 같음). 칸은 가정 아래에서 그 상태에 그 사건을 넣어 본 것이면 닿은 것이다(어느 행이 받았든)."""
    if rep["truncated"] or rep["scope_edges"]:
        return []
    f, states, out = model.f, set(model.vocab.states), []
    received = set(f.received)
    for r in f.rows:
        if r["kind"] == "impossible":
            continue
        cells = [(s, e) for s in r["in"] for e in r["on"] if s in states and e in received]
        miss = [c for c in cells if c not in rep["cells"]]
        if miss and (len(miss) < len(cells) or r["kind"] == "handled"):
            out.append((r["id"], miss))
    return out


def unreached_cell_notes(model, rep):
    """unreached_cells 의 주의. 판정과 종료 코드는 바꾸지 않는다(10-1의 답 (나), C-52)."""
    f = model.f
    table = getattr(f, "table", "lifecycle")
    lines = {r["id"]: r.get("line") for r in f.rows}
    out = []
    for rid, miss in unreached_cells(model, rep):
        if table == "reactions":    # reactions 표의 칸은 받는 사건 하나다(상태 자리 REST 는 적지 않는다. C-52의 독립 검토)
            cells = "사건 " + ", ".join(e for _, e in miss)
        else:
            by = {}
            for s, e in miss:
                by.setdefault(s, []).append(e)
            cells = ", ".join(f"상태 {s} 에서 사건 {', '.join(es)}" for s, es in by.items())
        out.append(diag("unreached-cells", {"file": rel(f.path), "role": "feature", "section": table, "row": rid,
                                            "line": lines.get(rid)},
                        who=f"{table} #{rid}", table=table, rid=rid, cells=cells))
    return out


def never_received_notes(model, rep):
    """받는 사건 가운데 탐색의 어느 상태에서도 오지 못한 것의 주의(평가 반복 40바퀴의 40-2, C-102). 판정과 증거는 바꾸지 않는다. 가정들이 서로를 막거나
    범위에 그 사건을 일으킬 것이 없으면 아무 일도 일어나지 않은 탐색이 말없이 통과한다. 그 사건의 행이 닿지 않은 것을 공허함(vacuous)이나
    unreached-cells 가 이미 알리는 사건은 뺀다. 그래서 칸이 모두 impossible 인 사건이 남는다. 끊은 탐색(상태의 수나 범위의 끝)은 그 너머에서 올 사건을
    모르므로 보지 않는다(결정 478)."""
    if rep["truncated"] or rep["scope_edges"]:
        return []
    f = model.f
    came = {e for _, e in rep["cells"]} | {e for r in f.rows if r["kind"] != "impossible" for e in r["on"]}
    at = {"file": rel(f.path), "role": "feature", "section": "observes", "line": getattr(f, "received_line", None)}
    out = []
    for e in dict.fromkeys(f.received):
        by = [c["id"] for c in model.constraints_for.get(e, ())]
        if e not in came and by:
            out.append(diag("never-received", at, event=e, by=", ".join(by)))
    return out


def saturation_notes(model, rep):
    """탐색 중에 실제로 포화된 사건의 주의(발견 13). 통과와 실패는 바꾸지 않는다.

    식에 적은 비교가 상한을 넘는지(lint 의 count-over-cap)가 아니라, 탐색이 도달한 상태에서
    횟수가 상한에 이른 뒤에도 그 사건이 일어난 경우다. 시나리오는 처음 포화된 걸음까지다.
    """
    at = {"file": rel(model.f.path), "role": "feature", "section": "lifecycle",
          "line": model.f.section_lines.get("lifecycle")}
    return [diag("saturated", at, who="탐색", trace=tr, event=e, order=o, cap=model.CAP,
                 **({"form": "raised", "most": model.raised[e]} if e in model.raised else {}))
            for e, (o, tr) in sorted(rep["saturated"].items())]
