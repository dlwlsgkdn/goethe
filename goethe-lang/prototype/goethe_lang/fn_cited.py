# -*- coding: utf-8 -*-
"""함수와 결정표가 다른 단위의 명제를 근거로 인용하는 since(2단계의 마. 결정 111, 제안 문서 10절과 17.7).

  gives
    subtotal - Discount(subtotal: subtotal, kind: kind) since Discount.I1

꼴은 가장 좁게 둔다(function.sinces 가 읽을 때 본다). 값의 맨 바깥의 since 하나에 '<단위>.<명제>' 를 쉼표로 잇고, 인용하는
단위는 그 값이 바로 부르는 함수나 결정표다. guard 와 섞지 못한다.

뜻은 결정 111 의 1 이다. 인용한 명제가 성립하는 모든 값에서 그 값이 정해지고 결과 타입에 담겨야 한다. 여기서 "모든 값"은 이
단위의 입력의 선언된 전체(requires 가 성립하는 것)와, 다른 단위를 부른 자리마다 그 결과 타입의 값 가운데 인용한 명제를 모두
지키는 것 전부다(인용하지 않은 단위의 부름은 결과 타입의 값 전부). 그 단위가 실제로 내는 값인지는 보지 않는다(근거는 명제이지
정의가 아니다).
- 그렇게 보이면 "인용한 명제로 확인"(how cited)이다.
- 가짓수가 상한을 넘거나 어긋나는 값이 있으면 범위가 연 입력에서 실제 값을 내어 본다. 그것이 "근거 대신 탐색으로 확인"(how
  explored)이고 check 와 audit 이 그렇게 적는다.
어느 쪽이든 범위가 연 입력에서 인용한 단위가 받는 인자마다 인용한 명제가 참인지 본다. 거짓이면 근거가 없는 것이므로 오류다
(cited-false). 인용한 단위의 check 는 그 단위의 범위가 연 입력에서만 그 명제를 보았기 때문이다(발견 18)."""
from itertools import product

from .boundary import swap
from .errors import WDViolation
from .ir import walk
from .model import show_value
from .numeric import callee
from .registry import diag


def outer_since(e):
    """값 e 의 맨 바깥(as 를 지나)의 since 노드. 없으면 None."""
    while e is not None and e[0] == "as":
        e = e[1]
    return e if e is not None and e[0] == "since" else None


def cited_refs(b):
    """갈래 b 의 값이 인용한 다른 단위의 명제들(적힌 차례). since 가 없거나 since guard 이면 빈 목록."""
    n = outer_since(b["value"])
    return [] if n is None else [r for r in n[2] if r != "guard"]


def unit_of(f, name):
    """f 가 부르는 함수나 결정표 name. 읽지 않았으면 None."""
    d = callee(f.vocab, name)
    return d.get("function") if d else None


def check_refs(f, n, at):
    """since 노드 n 의 근거가 받는 꼴인가. guard 하나이거나, 그 값이 바로 부르는 단위의 명제들이다."""
    refs = list(n[2])
    if refs == ["guard"]:
        return
    called = {x[1] for x in walk(n[1]) if x[0] == "call"}
    for ref in refs:
        if ref == "guard":
            raise f.form_error(at, "since-mixed", ref=", ".join(refs))
        unit, dot, sid = ref.partition(".")
        if not dot:
            raise f.form_error(at, "since-ref", ref=ref, noun=f.NOUN)
        if unit not in called:
            raise f.form_error(at, "since-unit", ref=ref, unit=unit)
        g = unit_of(f, unit)
        ids = [s["id"] for s in g.always] if g is not None else []
        if g is not None and sid not in ids:
            raise f.form_error(at, "since-statement", ref=ref, noun=g.NOUN, unit=unit, id=sid,
                               ids=", ".join(ids) or "없음")


def cited_units(f, refs, e=None):
    """인용한 단위의 이름 → (단위, 인용한 명제들의 식). e 를 주면 그 식이 부르는, 인용하지 않은 단위도 빈 명제로 든다(그 값은
    결과 타입만 안다)."""
    out = {n[1]: (unit_of(f, n[1]), []) for n in walk(e) if n[0] == "call" and unit_of(f, n[1])} if e is not None else {}
    for ref in refs:
        unit, _, sid = ref.partition(".")
        g = unit_of(f, unit)
        out.setdefault(unit, (g, []))[1].extend(s["expr"] for s in g.always if s["id"] == sid)
    return out


def cited_calls(e, units):
    """식 e 가 units 의 단위를 부른 자리들. 겹치지 않게, 나온 차례다(바깥이 먼저)."""
    out = []
    for n in walk(e):
        if n[0] == "call" and n[1] in units and n not in out:
            out.append(n)
    return out


def spread(f, e, env, units, chosen=()):
    """값 e 안의 다른 단위의 부름을, 인용한 명제를 지키는 결과 타입의 값 하나로 바꾼 식들. (식, 고른 값들)을 낸다. 인자 안에
    이런 부름이 없는 것부터 바꾼다(인자도 명제가 말하는 값으로 셈하게). 인자가 그 단위의 입력이 아니면 WDViolation 이다."""
    from .function import declared
    found = cited_calls(e, units)
    if not found:
        yield e, chosen
        return
    n = next(c for c in found if not any(cited_calls(a, units) for a in c[2]))
    g, props = units[n[1]]
    inner = g.admit([f.ev(a, env) for a in n[2]])
    for r in declared(g.result, g.vocab):
        if all(g.holds(p, dict(inner, result=r)) for p in props):
            lit = ("num", r) if isinstance(r, int) else ("var", r)
            yield from spread(f, swap(e, n, lit), env, units, chosen + (f"{g.name} 의 결과 {show_value(r)}",))


def basis_entry(f, b, probs, flagged):
    """[2/3] 의 항목 하나: 인용한 명제가 성립하는 모든 값에서 보였으면 how cited, 아니면 how explored 와 까닭(why).
    explored 의 입력의 수는 check 가 범위가 연 입력에서 값을 낸 뒤에 적는다(function.outcomes). requires 의 값이 정해지지 않는
    입력은 since guard 와 같이 그 자리에 한 번 알린다(function.guarded 의 probs 와 flagged)."""
    from .function import DECLARED_MAX, declared, declared_size
    refs = cited_refs(b)
    entry = {"branch": f.branch_name(b), "line": b["line"], "how": "explored", "refs": refs, "inputs": 0,
             "type": f.result}
    units = cited_units(f, refs, b["value"])
    others = [f"{g.NOUN} {g.name}" for nm, (g, _) in units.items() if nm not in {r.partition(".")[0] for r in refs}]
    if others:      # 인용하지 않고 부른 단위. 그 값은 결과 타입만 보고 셈한다(결정 280 의 2)
        entry["calls"] = others
    if any(g.vocab.types.get(g.result) is None and g.result not in g.vocab.enum_types for g, _ in units.values()):
        return dict(entry, why="kind")      # 예·아니오의 결과는 값으로 바꿔 넣지 않는다(가장 좁은 꼴)
    n = 1
    for p in f.params:
        n *= declared_size(f.ptypes[p], f.vocab)
    for c in cited_calls(b["value"], units):
        g = units[c[1]][0]
        n *= declared_size(g.result, g.vocab)
    if n > DECLARED_MAX:
        return dict(entry, why="too-many", n=n)
    count = 0
    for args in product(*[declared(f.ptypes[p], f.vocab) for p in f.params]):
        env = dict(zip(f.params, args))
        try:
            if not f.holds(f.requires, env):
                continue
        except WDViolation as w:    # 부른 단위의 빈틈 따위. 열거하지 않은 입력이라 [1/3] 이 보지 못했다
            if ("requires", None) not in flagged:
                flagged.add(("requires", None))
                probs.append(f.problem("negative", f.at(f.requires_line, section="requires"), name=f.name,
                                       where="requires", input=f.shown(args), detail=str(w)))
            continue
        count += 1
        chosen = ()
        try:
            for e, chosen in spread(f, b["value"], env, units):
                f.stored(f.ev(e, env), own=True)
        except WDViolation as w:
            return dict(entry, why="open", input=f.shown(args), chosen=list(chosen), detail=str(w))
    return dict(entry, how="cited", inputs=count)


def reached(f, values):
    """범위가 연 입력들 values(값을 내는 것)에서 인용한 단위가 받는 인자들과, 그 인자에서 인용한 명제가 거짓인 곳.
    (진단들, {(갈래의 줄, 근거): {"branch", "unit", "args": [겹치지 않게]}})."""
    probs, seen, told = [], {}, set()
    cites = [b for b in f.branches if b["value"] is not None and cited_refs(b)]
    if not cites:
        return probs, seen
    for args in values:
        env = dict(zip(f.params, args))
        b = f.matched(env)[0]
        if not any(b is x for x in cites):
            continue
        refs = cited_refs(b)
        for n in cited_calls(b["value"], cited_units(f, refs)):
            g = unit_of(f, n[1])
            try:
                got = [f.ev(a, env) for a in n[2]]
                out = g.call(got)
            except WDViolation:     # 값이 정해지지 않는 입력은 outcomes 가 알린다
                continue
            inner = dict(zip(g.params, got), result=("yes" if out else "no") if isinstance(out, bool) else out)
            for ref in refs:
                unit, _, sid = ref.partition(".")
                if unit != n[1]:
                    continue
                at = seen.setdefault((b["line"], ref), {"branch": f.branch_name(b), "unit": g, "args": []})
                if tuple(got) not in at["args"]:
                    at["args"].append(tuple(got))
                prop = next(s["expr"] for s in g.always if s["id"] == sid)
                try:
                    ok = g.holds(prop, inner)
                except WDViolation:
                    ok = False
                if not ok and (b["line"], ref) not in told:
                    told.add((b["line"], ref))
                    probs.append(diag("cited-false", f.branch_at(b), where=f"{f.NOUN} {f.name} 의 {f.branch_name(b)} 의 값",
                                      ref=ref, noun=g.NOUN, name=g.name, input=g.shown(got), result=show_value(out),
                                      caller=f.shown(args)))
    return probs, seen
