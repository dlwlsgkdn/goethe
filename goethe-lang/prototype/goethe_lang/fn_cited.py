# -*- coding: utf-8 -*-
"""함수와 결정표가 다른 단위의 명제를 근거로 인용하는 since(2단계의 마. 결정 111, 제안 문서 10절과 17.7).

  gives
    subtotal - Discount(subtotal: subtotal, kind: kind) since Discount.I1

꼴은 가장 좁게 둔다(function.sinces 가 읽을 때 본다). 값의 맨 바깥의 since 하나에 '<단위>.<명제>' 를 쉼표로 잇고, 인용하는
단위는 그 값이 바로 부르는 함수나 결정표다. guard 도 같은 목록에 함께 적는다(since guard, Discount.I1. 결정 313 의 2, C-60).

뜻은 결정 111 의 1 이다. 인용한 명제가 성립하는 모든 값에서 그 값이 정해지고 결과 타입에 담겨야 한다. 여기서 "모든 값"은 이
단위의 입력의 선언된 전체(requires 가 성립하는 것. 목록에 guard 가 있으면 그 갈래의 조건도 성립하는 것)와, 다른 단위를 부른
자리마다 그 결과 타입의 값 가운데 인용한 명제를 모두 지키는 것 전부다(인용하지 않은 단위의 부름은 결과 타입의 값 전부). 그
단위가 실제로 내는 값인지는 보지 않는다(근거는 명제이지 정의가 아니다).
- 그렇게 보이면 "인용한 명제로 확인"(how cited)이다.
- 가짓수가 상한을 넘거나 어긋나는 값이 있으면 범위가 연 입력에서 실제 값을 내어 본다. 그것이 "근거 대신 탐색으로 확인"(how
  explored)이고 check 와 audit 이 그렇게 적는다.
어느 쪽이든 범위가 연 입력에서 인용한 단위가 받는 인자마다 인용한 명제가 참인지 본다. 거짓이면 근거가 없는 것이므로 오류다
(cited-false). 인용한 단위의 check 는 그 단위의 범위가 연 입력에서만 그 명제를 보았기 때문이다(발견 18).
guard 와 섞은 목록에서 requires 가 있거나 거절할 수 있는 단위의 부름은 since guard 만 적었을 때와 같이 선언된 전체에서 보이지
못하면 오류다(obliged). 명제를 하나 더 적었다고 그 부름의 근거가 탐색으로 물러나지 않게 한다."""
from .boundary import swap
from .errors import GoetheError, WDViolation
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
    """갈래 b 의 값이 인용한 다른 단위의 명제들(적힌 차례). since 가 없거나 since guard 이면 빈 목록. 목록에 섞인 guard 는 뺀다."""
    n = outer_since(b["value"])
    return [] if n is None else [r for r in n[2] if r != "guard"]


def unit_of(f, name):
    """f 가 부르는 함수나 결정표 name. 읽지 않았으면 None."""
    d = callee(f.vocab, name)
    return d.get("function") if d else None


def whole_call(b):
    """갈래 b 의 값의 since 가 감싼 것이 부름 하나(as 는 지남)이면 그 부름, 아니면 None. requires 가 있거나 거절할 수 있는 단위의
    부름은 이 자리에서만 근거를 얻는다(function.covered)."""
    n = outer_since(b["value"])
    e = n[1] if n is not None else None
    while e is not None and e[0] == "as":
        e = e[1]
    return e if e is not None and e[0] == "call" else None


def check_refs(f, n, at):
    """since 노드 n 의 근거가 받는 꼴인가. guard 와, 그 값이 바로 부르는 단위의 명제들이다. 둘을 한 목록에 섞어 적어도 된다(결정
    313 의 2, C-60). guard 를 적을 수 있는 갈래인지는 function.sinces 가 본다."""
    called = {x[1] for x in walk(n[1]) if x[0] == "call"}
    for ref in n[2]:
        if ref == "guard":
            continue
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
    inner = admitted(f, n, env)
    for r in declared(g.result, g.vocab):
        if all(g.holds(p, dict(inner, result=r)) for p in props):
            lit = ("num", r) if isinstance(r, int) else ("var", r)
            yield from spread(f, swap(e, n, lit), env, units, chosen + (f"{g.name} 의 결과 {show_value(r)}",))


def admitted(f, call, env):
    """f 의 부름 call 이 그 단위가 값을 내는 입력을 넘기는가: 인자가 입력 타입의 값이고 requires 가 성립하며 거절하는 갈래에 맞지
    않는다. 아니면 WDViolation, 맞으면 그 단위의 입력의 환경이다."""
    g = unit_of(f, call[1])
    args = [f.ev(a, env) for a in call[2]]
    inner = g.admit(args)
    got = g.matched(inner) if g.refuses else []
    if len(got) == 1 and got[0]["refused"]:
        raise g.violation("refused", name=g.name, input=g.shown(args), word=got[0]["refused"])
    return inner


def obliged(f, b, probs, flagged):
    """guard 가 든 목록의 값이 requires 가 있거나 거절할 수 있는 단위의 부름이면, 그 부름이 갈래의 조건이 성립하는 선언된 전체의
    입력에서 늘 받아지는지 본다. since guard 하나와 같은 의무라 보이지 못하면 [2/3] 의 오류이고 그 항목이다. 지킬 의무가 없거나
    보였으면 None 이다."""
    from .function import holding, too_many
    call = whole_call(b)
    g = unit_of(f, call[1]) if call is not None else None
    if g is None or (g.requires is None and not g.refuses):
        return None
    got = too_many(f, b, probs)
    if got is not None:
        return got
    name = f.branch_name(b)
    for count, (args, env) in enumerate(holding(f, b, probs, flagged), 1):
        try:
            f.ev(call, env)     # 실제로 불러 본다. 맞는 갈래가 하나가 아닌 입력(빈틈, 거절 갈래와의 겹침)도 받아지지 않는 것이다
        except WDViolation as w:
            probs.append(f.problem("negative", f.branch_at(b), name=f.name, where=f"{name} 의 값", input=f.shown(args),
                                   detail=str(w)))
            return {"branch": name, "line": b["line"], "how": "failed", "inputs": count}
    return None


def basis_entry(f, b, probs, flagged):
    """[2/3] 의 항목 하나: 인용한 명제가 성립하는 모든 값에서 보였으면 how cited, 아니면 how explored 와 까닭(why). 목록에 guard 가
    있으면 갈래의 조건도 성립하는 입력만 본다.
    explored 의 입력의 수는 check 가 범위가 연 입력에서 값을 낸 뒤에 적는다(function.outcomes). requires 의 값이 정해지지 않는
    입력은 since guard 와 같이 그 자리에 한 번 알리고(function.holding 의 probs 와 flagged), 목록에 guard 가 있으면 조건도 그렇다.
    어느 명제를 들었든, 명제로 보이지 못해 탐색으로 물러나는 갈래에서도 같게 알리도록 먼저 끝까지 본다(16-1 의 답 (가), 결정
    322). 선언된 전체가 상한을 넘으면 보지 못한다."""
    from .function import DECLARED_MAX, declared_inputs, declared_size, holding
    refs = cited_refs(b)
    guard = "guard" in outer_since(b["value"])[2]
    if guard:
        got = obliged(f, b, probs, flagged)
        if got is not None:
            return got
    seen = ("requires", "seen")     # requires 를 끝까지 본 단위. 조건을 보지 않는 다음 갈래는 같은 것을 다시 훑지 않는다
    if (guard or f.requires is not None and seen not in flagged) and declared_inputs(f) <= DECLARED_MAX:
        for _ in holding(f, b, probs, flagged, cond=guard):
            pass
        flagged.add(seen)
    entry = {"branch": f.branch_name(b), "line": b["line"], "how": "explored", "refs": list(outer_since(b["value"])[2]),
             "inputs": 0, "type": f.result}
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
    for args, env in holding(f, b, probs, flagged, cond=guard):
        count += 1
        chosen = ()
        try:
            for e, chosen in spread(f, b["value"], env, units):
                f.stored(f.ev(e, env), own=True)
        except WDViolation as w:
            return dict(entry, why="open", input=f.shown(args), chosen=list(chosen), detail=str(w))
    return dict(entry, how="cited", inputs=count)


def claimed(g, ref, args, out):
    """단위 g 의 명제 ref('<단위>.<명제>')가 g 가 인자 args 에 낸 결과 out 에서 참인가. 그 값에서 정해지지 않으면 참이 아니다.
    없는 명제는 읽을 때나 닫힘 검사가 알리므로 여기서는 참으로 둔다."""
    prop = next((s["expr"] for s in g.always if s["id"] == ref.partition(".")[2]), None)
    env = dict(zip(g.params, args), result=("yes" if out else "no") if isinstance(out, bool) else out)
    try:
        return prop is None or bool(g.holds(prop, env))
    except WDViolation:
        return False


def row_ref(e, ref, functions, names):
    """기능 표의 does 나 emits 의 since 가 감싼 식 e 에 적은 근거 ref('<이름>.<명제>')의 문제: 이름이 같은 폴더의 함수나 결정표
    (names)인데 그 식이 바로 부르지 않거나, 그 단위에 그 명제가 없으면 since-unknown 의 값들이다. 받는 꼴이거나 이름이 단위가
    아니면(다른 기능의 문장은 아직 보지 않음) None 이다(결정 313 의 2, C-60). functions 는 기능이 부르는 단위들(vocab.functions),
    names 는 폴더의 단위의 이름들을 내는 함수다(부르지 않은 단위가 있을 때만 폴더를 본다)."""
    unit, _, sid = ref.partition(".")
    d = functions.get(unit)
    if d is None and unit not in names():
        return None
    if not any(n[0] == "call" and n[1] == unit for n in walk(e)):
        return {"form": "unit-uncalled", "unit": unit}
    ids = [s["id"] for s in d["function"].always] if d is not None else [sid]
    if sid in ids:
        return None
    g = d["function"]
    return {"form": "unit-statement", "noun": g.NOUN, "unit": unit, "id": sid, "ids": ", ".join(ids) or "없음"}


def lost_ref(ref, functions, entries, vocab):
    """행의 does 와 emits 밖(when, 불변식, 정의의 본문 따위)의 since 에 적은 근거 ref('<이름>.<명제>')의 문제(결정 402, C-73): 이름이
    같은 폴더의 함수나 결정표인데 그 단위에 그 명제가 없으면 since-unknown 의 값들이다. 예전에는 말없이 받았다. 그 식이 그 단위를
    부르지 않는 것은 row_ref 와 달리 받는다. 부르면 그 명제가 그 값에서 참인지는 탐색이 본다(explore, 결정 407). entries 는 폴더의 단위의 이름과
    파일들({이름: [(경로, 어휘)…]}, function.folder_index)을 내는 함수다. 부르지 않은 단위는 그 파일을 읽어 본다. 읽지 못하는 파일의
    잘못은 그 파일을 검사할 때 알리므로 넘긴다."""
    from .function import read_unit
    unit, _, sid = ref.partition(".")
    d = functions.get(unit)
    units = [d["function"]] if d is not None else []
    for path, uses in entries().get(unit, []) if d is None else []:
        try:
            units.append(read_unit(path, vocab if uses == vocab.name else None))
        except GoetheError:
            return None
    if not units or any(s["id"] == sid for g in units for s in g.always):
        return None
    g = units[0]
    return {"form": "unit-statement", "noun": g.NOUN, "unit": unit, "id": sid,
            "ids": ", ".join(s["id"] for s in g.always) or "없음"}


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
            for ref in refs:
                if ref.partition(".")[0] != n[1]:
                    continue
                at = seen.setdefault((b["line"], ref), {"branch": f.branch_name(b), "unit": g, "args": []})
                if tuple(got) not in at["args"]:
                    at["args"].append(tuple(got))
                if (b["line"], ref) not in told and not claimed(g, ref, got, out):
                    told.add((b["line"], ref))
                    probs.append(diag("cited-false", f.branch_at(b), where=f"{f.NOUN} {f.name} 의 {f.branch_name(b)} 의 값",
                                      ref=ref, noun=g.NOUN, name=g.name, input=g.shown(got), result=show_value(out),
                                      caller=f.shown(args)))
    return probs, seen
