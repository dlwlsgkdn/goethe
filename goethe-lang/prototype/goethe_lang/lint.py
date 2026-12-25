# -*- coding: utf-8 -*-
"""읽어 들인 진술을 한 번 더 훑어, 해석은 되지만 쓴 사람의 뜻과 다르게 읽혔을 수 있는 곳을 경고한다.

명령은 syntax.load 대신 이 모듈의 load 를 불러 진술과 경고(registry.diag 의 사전 목록)를 함께 받는다.
경고는 종료 코드를 바꾸지 않는다. 예시가 범위에 없는 주문을 가리키는 것처럼 실행할 수 없는 것은 오류다.
(평가 보고서 v0.1.0 의 발견 13, goethe-playground 설계 5.1절의 G9)
"""
from .errors import GoetheError
from .ir import walk
from .model import Model, raised_caps
from .numeric import VALUE_OF, Units, interval, value_env
from .registry import diag
from .syntax import load as load_files, rel

FAR = 10 ** 30      # 횟수의 실제 값의 위 끝을 대신하는 수(count_mixed)
UNBOUND = {}        # 가정과 타이머가 묶은 사건이 없음(bounded_events 와 event_caps 의 빈 값)
EVIDENCE = ("proved", "checked", "tested", "monitored", "assumed")


def load(feature_path, world_path=None, legacy_within=False):
    """(어휘, 기능, 범위, 경고) 를 돌려준다. 읽지 못하면 GoetheError 다.
    legacy_within 은 diff 의 옛 쪽만 쓴다(결정 88 전의 'within <n> seconds' 를 읽음. syntax.deadline)."""
    vocab, feat, world = load_files(feature_path, world_path, legacy_within)
    return vocab, feat, world, warnings(vocab, feat, world)


def item_lookups(vocab, feat):
    """범위의 생애 주기 대상의 목록 항목에서 이 기능이 평가하는 식이 '<엔티티> of <경로>' 로 인스턴스를 찾는 이름 필드.
    [(항목에서 그 필드의 자리, 필드, 찾는 엔티티)] 를 차례대로 돌려준다. 경로의 끝이 항목 엔티티의 이름 필드(Sku 따위)인
    조회를 모은다. 경로의 앞이 가리키는 엔티티가 항목이 아니면(shelf.sku, 매개변수 s: Shelf 의 s.sku) 뺀다.

    경로의 앞의 엔티티는 적힌 타입으로 정한다: 정의의 매개변수의 타입(ptypes), for every·for some·sum of 가 도는
    모음의 엔티티(numeric.Units.coll_entity). 그것을 모르면 예전처럼 변수의 이름이 다른 엔티티의 소문자 이름일 때만
    뺀다. 보는 식은 기능의 행, 불변식, 기한, 예시와, 거기서 부르는 정의(부른 정의가 다시 부르는 것까지), 행이 내보내는
    사건의 효과다. 기능이 부르지 않는 정의와 내보내지 않는 사건의 효과는 평가되지 않으므로 보지 않는다(C-52의 독립 검토).

    예전에는 항목의 필드 이름이 sku 이면 어휘가 선언하지 않았어도 Stock 이라는 엔티티의 인스턴스와 견주었다(옛 PRELUDE 의
    이름). 그래서 재고를 Shelf 로 부르는 어휘는 맞는 범위도 거절되었다(평가 반복 10바퀴의 오류 1, C-52)."""
    from .numeric import Units
    subj = vocab.entities.get(vocab.subject)
    lst = subj.list_field() if subj is not None else None
    if not lst or subj.spec(lst)[1] not in vocab.entities:
        return []
    item = subj.spec(lst)[1]
    fields = [nm for nm, _ in vocab.entities[item].fields]
    names = {nm for nm, sp in vocab.entities[item].fields if sp[0] == "name"}
    units = Units(vocab, None)
    found = {}
    called = set()

    def owner_of(owner, env):
        ent = units.entity(owner, env)
        if ent is None and isinstance(owner, tuple) and owner[0] == "var" and owner[1] not in env:
            ent = vocab.names.lookups.get(owner[1])
        return ent

    def visit(x, env):
        if isinstance(x, list):
            for y in x:
                visit(y, env)
            return
        if isinstance(x, dict):
            for y in x.values():
                visit(y, env)
            return
        if not isinstance(x, tuple) or not x:
            return
        tag = x[0]
        if tag == "lookup" and len(x) == 3 and x[1] in vocab.entities:
            path = x[2]
            if isinstance(path, tuple) and len(path) == 3 and path[0] == "field" and path[2] in names:
                if owner_of(path[1], env) in (None, item):
                    found.setdefault((fields.index(path[2]), path[2], x[1]), None)
        if tag == "call" and len(x) > 1 and x[1] in vocab.defines and x[1] not in called:
            called.add(x[1])
            d = vocab.defines[x[1]]
            kinds = d.get("ptypes") or {}
            visit(d.get("expr"), {p: kinds.get(p) or vocab.names.lookups.get(p) for p in d.get("params", [])})
        if tag in ("forall", "forsome") and len(x) == 4:
            visit(x[2], env)
            visit(x[3], dict(env, **{x[1]: units.coll_entity(x[2], env)}))
        elif tag == "sum" and len(x) == 5:
            visit(x[3], env)
            inner = dict(env, **{x[2]: units.coll_entity(x[3], env)})
            visit(x[1], inner)
            visit(x[4], inner)
        else:
            for y in x[1:]:
                visit(y, env)

    visit([getattr(feat, key, None) for key in ("rows", "invariants", "within", "examples")], {})
    visit([vocab.events.get(e, {}).get("effect") for e in sorted(set(getattr(feat, "emitted", ()) or ()))], {})
    return sorted(found)


def check_world_stocks(world, vocab, feat):
    """범위의 생애 주기 대상의 목록 항목이 '<엔티티> of <경로>' 로 찾는 인스턴스가 범위에 없으면 오류다(item_lookups).
    탐색하는 명령(check, test, questions, diff)이 부른다. 감시와 감사는 재고를 보지 않으므로 이전처럼 그대로 돈다.
    대상이 Order 이고 찾는 엔티티가 Stock 이면 예전 글(주문, 재고) 그대로이고, 그 밖에는 엔티티의 이름으로 적는다."""
    errors = []
    for at, _, kind in item_lookups(vocab, feat):
        have = world.ents.get(kind, {})
        for o, items in world.orders.items():
            for sku in sorted({it[at] for it in items if len(it) > at and it[at] not in have}, key=str):
                line = getattr(world, "order_lines", {}).get(o)
                where = {"file": rel(world.path), "role": "world", "line": line}
                if vocab.subject == "Order" and kind == "Stock":
                    errors.append(GoetheError("unknown-stock", where, world=world.name, order=o, sku=sku))
                else:
                    errors.append(GoetheError("unknown-stock", where, world=world.name, order=o, sku=sku,
                                              form="entity", subject=vocab.subject, entity=kind))
    if errors:
        raise GoetheError.collect(errors)


def check_example_orders(feat, world):
    """예시가 범위에 없는 주문을 가리키면 오류다. 예시를 돌리는 명령(check, questions, diff)이 부른다."""
    errors = []
    for ex in feat.examples:
        for o in sorted({o for _, o in ex["trace"] if o not in world.orders}):
            errors.append(GoetheError("unknown-order", {"file": rel(feat.path), "role": "feature",
                                                        "section": "examples", "statement": ex["id"],
                                                        "line": ex.get("line")},
                                      where=ex["id"], world=world.name or rel(world.path), order=o))
    if errors:
        raise GoetheError.collect(errors)


def warnings(vocab, feat, world):
    out = []
    fpath = rel(feat.path)

    def at(**kw):
        d = {"file": fpath, "role": "feature"}
        d.update(kw)
        return d

    events = set(feat.received) | set(feat.emitted)
    # 불변식, 기한, 행의 조건은 탐색이 멈춘 횟수로 평가한다(bounded_events). 예시는 횟수를 상한 없이 세므로(결정 247)
    # 예시의 expect 에는 포화의 주의가 없다. 예시를 돌릴 때 평가하는 행의 조건도 실제 횟수를 읽는다
    exact, caps = bounded_events(feat), event_caps(feat)

    def cap_at(names=()):   # 주의에 적는 상한: 멈추는 횟수들의 상한 가운데 가장 작은 것
        return min([caps.get(e, Model.CAP) for e in names if e not in exact] or [Model.CAP])
    # 예시의 trace 에 받지 않는 사건을 적으면 읽을 때의 오류다(example-trace, 1단계의 사. 예전에는 여기의 주의)

    # 식 안의 횟수: 없는 사건과 포화(Model.CAP)
    exprs = [(i["expr"], i["id"], at(section="always", statement=i["id"], line=i.get("line")))
             for i in feat.invariants]
    exprs += [(w["expr"], w["id"], at(section="within", statement=w["id"], line=w.get("line")))
              for w in feat.within]
    exprs += [(e["expect"], e["id"], at(section="examples", statement=e["id"], line=e.get("line")))
              for e in feat.examples]
    # 행의 이름은 표의 갈래를 따른다(reactions 표의 행은 reactions #n. C-50에서 바로잡음. 예전에는 늘 lifecycle #n)
    table = getattr(feat, "table", "lifecycle")
    # 자리(location)의 section 도 표의 갈래다(explore 의 공허함과 같음. C-50의 독립 검토)
    exprs += [(r["guard"], f"{table} #{r['id']}", at(section=table, row=r["id"], line=r.get("line")))
              for r in feat.rows if r["guard"] is not None]
    envs = {id(r["guard"]): value_env(vocab, r) for r in feat.rows if r["guard"] is not None}
    uncapped = {id(x["expect"]) for x in feat.examples}
    for e, who, where in exprs:
        seen, ways = set(), {}
        polarity(e, 0 if where["section"] == table else 1, envs.get(id(e), {}), vocab, ways)
        for n in walk(e):
            if n[0] == "count" and n[1] not in events and n[1] not in seen:
                seen.add(n[1])
                out.append(diag("count-unknown-event", where, where=who, event=n[1]))
            if id(e) in uncapped:
                continue
            if n[0] == "cmp" and over_cap(n, caps):
                op, num = n[1], (n[3] if n[3][0] == "num" else n[2])[1]
                out.append(diag("count-over-cap", where, where=who, cap=cap_at([over_cap(n, caps)]), op=op, n=num))
            elif n[0] == "cmp" and count_terms(n, exact, caps):   # 횟수끼리 견주거나 횟수를 더한 비교(C-48)
                names = count_terms(n, exact, caps)
                out.append(diag("count-over-cap", where, where=who, cap=cap_at(names), op=n[1],
                                events=", ".join(names), form="terms"))
            elif n[0] == "cmp" and count_field(n, exact):   # 횟수와 필드의 비교(평가 반복 9바퀴의 오류 1, C-50)
                names = count_field(n, exact)
                out.append(diag("count-over-cap", where, where=who, cap=cap_at(names), op=n[1],
                                events=", ".join(names), form="field"))
            elif n[0] == "cmp" and count_mixed(n, ways[id(n)], vocab, exact, caps):   # 횟수와 필드가 같은 쪽(2단계의 마)
                names = count_mixed(n, ways[id(n)], vocab, exact, caps)
                out.append(diag("count-over-cap", where, where=who, cap=cap_at(names), op=n[1],
                                events=", ".join(names), form="mixed"))
            elif n[0] == "oneof" and count_oneof(n, ways[id(n)][0], exact, caps):     # 손으로 쓴 '횟수 is one of 수들'(2단계의 바)
                out.append(diag("count-over-cap", where, where=who, cap=cap_at([n[1][1]]), op="is one of",
                                n=", ".join(map(str, n[2]))))
            if n[0] == "between":   # 두 끝을 각각 비교로 본다(C-05). 아래 끝은 at least, 위 끝은 at most 다
                for op, end, text in (("at least" if n[4] else "more than", n[2], "between"),
                                      ("at most" if n[5] else "less than", n[3], "between … and")):
                    c = ("cmp", op, n[1], end)
                    if over_cap(c, caps):   # 수는 횟수가 아닌 쪽이다(x 가 수이고 끝이 횟수일 수도 있다)
                        num = (c[3] if c[3][0] == "num" else c[2])[1]
                        out.append(diag("count-over-cap", where, where=who, cap=cap_at([over_cap(c, caps)]), op=text, n=num))
                    elif count_terms(c, exact, caps):
                        names = count_terms(c, exact, caps)
                        out.append(diag("count-over-cap", where, where=who, cap=cap_at(names), op=text,
                                        events=", ".join(names), form="terms"))
                    elif count_field(c, exact):     # at most 와 같다(C-50의 독립 검토)
                        names = count_field(c, exact)
                        out.append(diag("count-over-cap", where, where=who, cap=cap_at(names), op=text,
                                        events=", ".join(names), form="field"))
                    elif count_mixed(c, ways[id(n)], vocab, exact, caps):
                        names = count_mixed(c, ways[id(n)], vocab, exact, caps)
                        out.append(diag("count-over-cap", where, where=who, cap=cap_at(names), op=text,
                                        events=", ".join(names), form="mixed"))

    # does 와 emits 칸의 식이 읽는 횟수도 탐색이 센다(model.table_exprs, C-49). 없는 사건의 횟수는 늘 0 이므로 행의 조건과
    # 같은 주의를 낸다. 예전에는 그 자리의 횟수가 untracked-count 로 멈췄다(독립 검토가 찾음)
    for r in feat.rows:
        told = {n[1] for n in walk(r["guard"]) if n[0] == "count"} if r["guard"] is not None else set()
        where = at(section=table, row=r["id"], line=r.get("line"))
        cells = [u["amount"] for u in r.get("does", [])] + [u["foreach"][1] for u in r.get("does", []) if u["foreach"]]
        cells += [a["expr"] for s in r.get("sends", []) for a in s["args"]]
        cells += [s["foreach"][1] for s in r.get("sends", []) if s["foreach"]]
        for e in cells:
            for n in walk(e):
                if n[0] == "count" and n[1] not in events and n[1] not in told:
                    told.add(n[1])
                    out.append(diag("count-unknown-event", where, where=f"{table} #{r['id']}", event=n[1]))
        # does 와 emits 칸(담는 자리의 값)이 읽는 횟수도 탐색은 상한에서 멈춘 수로 셈한다. 필드의 값, 내보낸 사건의 값과 그
        # 한계 확인이 실제와 달라질 수 있다(평가 반복 9바퀴의 오류 1, C-50). 가정이 상한 아래로 묶은 사건의 횟수는 뺀다
        for cell, exprs_ in (("does", [u["amount"] for u in r.get("does", [])]),
                             ("emits", [a["expr"] for s in r.get("sends", []) for a in s["args"]])):
            names = [n[1] for e in exprs_ for n in walk(e) if n[0] == "count" and n[1] not in exact]
            if names:
                out.append(diag("count-over-cap", where, where=f"{table} #{r['id']}", cap=cap_at(names), cell=cell,
                                events=", ".join(dict.fromkeys(names)), form="cell"))
    # 내보내는 사건의 어휘 effect: 도 걸음에서 평가한다. 그 양이 읽는 횟수도 같다
    for nm in dict.fromkeys(feat.emitted):
        eff = vocab.events.get(nm, {}).get("effect")
        if not eff:
            continue
        told = set()
        where = {"file": rel(vocab.path) if vocab.path else None, "role": "vocabulary",
                 "line": getattr(eff["text"], "no", None)}
        for e in (eff["target"], eff["amount"]):
            for n in walk(e):
                if n[0] == "count" and n[1] not in events and n[1] not in told:
                    told.add(n[1])
                    out.append(diag("count-unknown-event", where, where=f"{nm} 의 effect", event=n[1]))

    # 받는 사건과 쉬는 상태의 목록의 겹침(1단계의 사, 3-1)
    from .registry import part
    lists = [("received", feat.received, at(section="observes", line=getattr(feat, "received_line", None))),
             ("resting", feat.resting, at(section="lifecycle", line=feat.section_lines.get("lifecycle")))]
    for key, names, where in lists:
        for nm in sorted({x for x in names if names.count(x) > 1}):
            out.append(diag("listed-twice", where, where=part("listed-twice", key), name=nm))

    # 가정과 타이머의 콜론 앞에 겹쳐 적은 이름(194-2, 결정 276, C-56). 그 사건은 적은 수만큼 셈에 들어간다. 판정은 그대로다
    cons = [("assumption", x["constraint"], at(section="assumes", statement=x["id"], line=x.get("line")))
            for x in feat.assumptions if x.get("constraint")]
    cons += [("timer", x, at(section="observes", statement=x["id"], line=x.get("line"))) for x in feat.timers]
    for kind, c, where in cons:
        evs = c["events"]
        for nm in dict.fromkeys(x for x in evs if x and evs.count(x) > 1):
            out.append(diag("assumption-twice", where, what=part("assumption-twice", kind), id=c["id"], name=nm,
                            n=evs.count(nm), max=c["max"]))

    # 겹친 문장 번호는 읽을 때의 오류다(syntax.check_statement_ids, 1단계의 사). 겹친 행 번호도 읽을 때의 오류다
    # (table.check_rows 의 duplicate-row-id, 1단계의 사, PR #180 남은 질문 35, 결정 225. 예전에는 여기의 주의)

    # next 칸의 모르는 상태는 읽을 때의 오류다(table.check_rows 의 next-unknown-state, 1단계의 사)

    reqs = [(feat.table, feat.table, feat.lifecycle_requires, feat.section_lines.get(feat.table))]
    reqs += [(a["id"], "assumes", a["requires"], a.get("line")) for a in feat.assumptions]
    reqs += [(i["id"], "always", i["requires"], i.get("line")) for i in feat.invariants]
    reqs += [(w["id"], "within", w["requires"], w.get("line")) for w in feat.within]
    for sid, sec, req, line in reqs:
        for k in sorted(req):
            if k not in EVIDENCE:
                out.append(diag("requires-unknown-kind",
                                at(section=sec, statement=None if sid == feat.table else sid, line=line),
                                id=sid, kind=k))

    for role, path in (("vocabulary", vocab.path), ("feature", feat.path), ("world", world.path)):
        with open(path, encoding="utf-8") as fh:
            for no, raw in enumerate(fh, 1):
                i = raw.find("--")          # 주석은 첫 -- 에서 시작한다
                if i > 0 and not raw[i - 1].isspace():
                    out.append(diag("comment-in-text", {"file": rel(path), "role": role, "line": no},
                                    file=rel(path), line=no, text=raw.strip()))
    return out


def constraints(feat):
    return [a["constraint"] for a in feat.assumptions if a["constraint"]] + list(feat.timers)


def bounded_events(feat):
    """가정과 타이머의 'at most N in total' 이 묶는 받는 사건들과 그 횟수가 이를 수 있는 가장 큰 수. 탐색은 가정을 깨는 사건을
    넣지 않고(explore 의 allowed) N 이 Model.CAP 보다 크면 그 사건을 N 까지 세므로(model.raised_caps, 결정 334) 이 사건의 횟수는
    멈추지 않고 실제 횟수와 같다. 표가 내보내기도 하는 사건과 Model.MOST 를 넘는 수로 묶은 사건은 뺀다(C-48). 예시의 trace 는
    가정을 깨는 사건을 넣을 수 있지만, 예시는 횟수를 상한 없이 세므로(결정 247) 따로 보지 않는다."""
    emitted = set(feat.emitted)
    out = {}
    for c in constraints(feat):
        if c["max"] <= Model.MOST:
            for e in c["events"]:
                if e not in emitted:
                    out[e] = min(out.get(e, FAR), c["max"])
    return out


def event_caps(feat):
    """상한이 Model.CAP 이 아닌 사건마다의 상한 {사건: 수}(결정 334). 멈추지 않는 사건(bounded_events)은 FAR 다."""
    return dict(raised_caps(constraints(feat)), **{e: FAR for e in bounded_events(feat)})


def count_terms(n, exact=UNBOUND, caps=UNBOUND):
    """비교 n 이 횟수끼리 견주거나 횟수를 더해, 포화 때문에 실제 횟수와 답이 달라질 수 있으면 그 사건들(적힌 차례, 겹침
    없이), 아니면 빈 목록(C-48). 횟수 하나와 수의 비교는 over_cap 이 본다.

    횟수는 상한(Model.CAP)에서 멈추므로 횟수를 더하거나(sum of 포함) 견주는 비교는 거짓 위반이 날 수 있다(평가 반복 7바퀴의
    오류 1). 다만 가정이 묶어 멈추지 않는 사건(exact, bounded_events)의 횟수는 실제와 같다. 쓰인 횟수가 모두 그렇거나, 맨
    횟수끼리의 비교에서 한쪽이 그러하고 다른 쪽의 상한(caps, event_caps)보다 작으면 답이 달라지지 않으므로 알리지 않는다."""
    names, many = [], False
    for side in (n[2], n[3]):
        for x in walk(side):
            if x[0] == "count":
                names.append(x[1])
            elif x[0] == "sum" and any(y[0] == "count" for y in walk(x[1])):
                many = True
    if len(names) < 2 and not many:
        return []
    if all(e in exact for e in names):
        return []
    if not many and n[2][0] == "count" and n[3][0] == "count" and any(
            a in exact and exact[a] < caps.get(b, Model.CAP) for a, b in (names, names[::-1])):
        return []
    # 횟수만 더한 쪽과 수의 비교는 한 횟수와 수의 비교와 같은 문턱에서만 답이 갈린다(합의 각 항이 상한 아래면 멈추지 않음)
    least = min(caps.get(e, Model.CAP) for e in names if e not in exact)
    for side, num, op in ((n[2], n[3], n[1]), (n[3], n[2], FLIP[n[1]])):
        if num[0] == "num" and added_counts(side) and not differs(op, num[1], least):
            return []
    return list(dict.fromkeys(names))


def count_field(n, exact=UNBOUND):
    """비교 n 의 한쪽이 횟수를 읽고 다른 쪽이 횟수 없이 필드를 읽으면 그 횟수의 사건들(적힌 차례, 겹침 없이), 아니면 빈
    목록(평가 반복 9바퀴의 오류 1, C-50). 필드의 값은 범위마다 달라 상한을 넘는지 미리 알 수 없으므로 늘 알린다. 가정이
    묶은 사건(exact)의 횟수는 뺀다. 횟수끼리의 비교와 횟수와 수의 비교는 count_terms 와 over_cap 이 본다."""
    sides = []
    for side in (n[2], n[3]):
        nodes = list(walk(side))
        sides.append(([x[1] for x in nodes if x[0] == "count"], any(x[0] == "field" for x in nodes)))
    for (counts, _), (other, field) in ((sides[0], sides[1]), (sides[1], sides[0])):
        if counts and not other and field:
            names = [e for e in counts if e not in exact]
            return list(dict.fromkeys(names))
    return []


def count_mixed(n, place, vocab, exact=UNBOUND, caps=UNBOUND):
    """횟수와 필드가 한쪽에 섞인 비교 n(count_terms 와 count_field 가 보지 않는 것)에서, 상한에서 멈춘 횟수로는 참이고 실제
    횟수로는 거짓일 수 있는 횟수의 사건들(적힌 차례, 겹침 없이). 2단계의 마가 더했다(PR #205 의 넘길 것 6). count_field 처럼
    비교에 바로 적은 필드만 본다. 횟수를 부름, 받은 값, 수와만 셈한 비교는 탐색의 포화 줄이 맡는다.

    멈춘 횟수는 실제보다 작기만 하다. 그래서 왼쪽 - 오른쪽에 더해지는 횟수는 at most 와 less than 을, 빼지는 횟수는 at least 와
    more than 을 거짓으로 통과시킨다. place 는 문장 안에서 비교가 놓인 쪽과 변수의 환경이다(polarity). 쪽이 -1 이면 비교가 참인
    것이 문장을 깨는 쪽이라 거꾸로 보고, 0 이면(양쪽 다 쓰임) 어느 쪽이든 알린다. 필드의 타입의 한계 안에서는 그런 일이 없으면
    알리지 않는다(횟수 더하기 0 이상인 필드가 2 인 것은 횟수가 3 에 닿은 뒤 참일 수 없다). 거짓으로 깨지기만 하는 비교에도 내지
    않는다. 위반은 탐색이 시나리오와 함께 보이고 그 줄이 포화를 적는다(C-48)."""
    nodes = list(walk(n))
    if not any(x[0] == "field" for x in nodes) or not any(x[0] == "count" for x in nodes):
        return []
    way, env = place
    grows = {"at most": 1, "less than": 1, "at least": -1, "more than": -1}.get(n[1], 0)
    out = []
    for event, sign in count_signs(n[2], 1, env, vocab) + count_signs(n[3], -1, env, vocab):
        if event in exact or event in out:
            continue
        for holds in ((True, False) if not way else (way > 0,)):    # 멈춘 수로 본 비교의 답
            if grows and sign and (sign == grows) != holds:
                continue
            # 멈춘 수(상한)로는 답이 holds 이고 실제 수(상한 너머)로는 그 반대일 수 있어야 한다
            other = ("cmp", CONTRARY[n[1]]) + tuple(n[2:])
            if can_hold(n if holds else other, event, True, env, vocab, exact, caps) and \
                    can_hold(other if holds else n, event, False, env, vocab, exact, caps):
                out.append(event)
                break
    return out


def count_oneof(n, way, exact=UNBOUND, caps=UNBOUND):
    """'횟수 is one of 수들'(n)이 상한에서 멈춘 횟수로는 문장을 지키고 실제 횟수로는 깨뜨릴 수 있는가(PR #208 의 남은 질문 19 의
    뒤쪽, 2단계의 바). 멈춘 횟수 cap 은 cap 과 그보다 큰 모든 수를 대신한다. 목록에 cap 이 있으면 참이라 답하지만 더 큰 수는 목록에
    없을 수 있고, cap 없이 더 큰 수가 있으면 거짓이라 답하지만 참일 수 있다. way(polarity)가 1 이면 앞의 것만, -1 이면 뒤의 것만
    거짓 통과이고, 0 이면 둘 다 알린다. 거짓으로 깨지기만 하는 쪽에는 내지 않는다(count_mixed 와 같음). 왼쪽이 횟수 하나인 것만
    본다(가장 좁은 꼴). 가정이 묶은 사건(exact)의 횟수는 멈추지 않는다."""
    if n[1][0] != "count" or n[1][1] in exact or not all(isinstance(v, int) for v in n[2]):
        return False
    cap = caps.get(n[1][1], Model.CAP)
    stuck = cap in n[2]
    return stuck and way >= 0 or not stuck and way <= 0 and any(v > cap for v in n[2])


CONTRARY = {"at most": "more than", "more than": "at most", "less than": "at least", "at least": "less than",
            "equals": "is not", "is not": "equals"}


def can_hold(n, event, capped, env, vocab, exact, caps):
    """사건 event 의 횟수가 상한에 멈췄을 때(capped 가 거짓이면 상한을 넘은 실제 횟수일 때) 비교 n 이 타입의 한계 안에서 참일 수
    있는가. 다른 횟수는 0 부터이고, 가정이 묶어 멈추지 않는 것(exact)은 묶은 수까지다. 범위를 모르는 식이 있으면 그럴 수 있다고 본다. 필드의
    값은 부를 때마다 따로 보므로, 횟수에 필드를 곱한 식에서는 같은 필드 값으로 두 답이 갈리지 않아도 알릴 수 있다."""
    def cap(e):
        return caps.get(e, Model.CAP)
    names = {x[1] for x in walk(n) if x[0] == "count"}
    env = dict(env, **{f"count {e}": (VALUE_OF, None, (0, exact.get(e, cap(e) if capped else FAR))) for e in names})
    env[f"count {event}"] = (VALUE_OF, None, (cap(event), cap(event)) if capped else (cap(event) + 1, FAR))

    def named(e):
        if isinstance(e, tuple):
            return ("var", f"count {e[1]}") if e and e[0] == "count" else tuple(named(x) for x in e)
        return [named(x) for x in e] if isinstance(e, list) else e

    a, b = interval(named(n[2]), env, vocab), interval(named(n[3]), env, vocab)
    if a is None or b is None:
        return True
    return {"at most": a[0] <= b[1], "less than": a[0] < b[1], "at least": a[1] >= b[0], "more than": a[1] > b[0],
            "equals": a[0] <= b[1] and b[0] <= a[1], "is not": not (a[0] == a[1] == b[0] == b[1])}[n[1]]


def count_signs(e, s, env, vocab):
    """식 e 가 읽는 횟수마다 (사건, 부호). 횟수가 늘면 e 가 늘거나 그대로이면 s, 줄거나 그대로이면 -s, 모르면 0 이다."""
    def go(e, s):
        k = e[0]
        if k == "count":
            return [(e[1], s)]
        if k == "bin":
            return go(e[2], s) + go(e[3], s if e[1] == "+" else -s)
        if k in ("larger", "smaller"):
            return go(e[1], s) + go(e[2], s)
        if k in ("as", "since"):
            return go(e[1], s)
        if k == "times" and not (reads(e[1]) and reads(e[2])):      # 곱하는 쪽이 타입의 한계 안에서 한 부호이면 안다
            x, by = (e[1], e[2]) if reads(e[1]) else (e[2], e[1])
            return go(x, s * side(by))
        if k == "div" and not reads(e[2]):
            return go(e[1], s * side(e[2]))
        if k == "sum":      # 더하는 식만 안다. where 의 조건이 읽는 횟수는 모른다
            return go(e[1], s) + [(n[1], 0) for x in e[2:] if isinstance(x, tuple) for n in walk(x) if n[0] == "count"]
        return [(n[1], 0) for n in walk(e) if n[0] == "count"]

    def reads(e):
        return any(n[0] == "count" for n in walk(e))

    def side(e):
        got = interval(e, env, vocab)
        return 0 if got is None else 1 if got[0] >= 0 else -1 if got[1] <= 0 else 0
    return go(e, s)


def polarity(e, way, env, vocab, out):
    """식 e 안의 비교와 between, is one of 마다(id) 그것이 참일 때 문장이 참인 쪽인가와 그 자리의 환경(변수 → 엔티티)을 out 에 적는다.
    쪽은 1 이면 그렇고, -1 이면 거꾸로이고, 0 이면 모르거나 양쪽 다다(exactly when 의 양쪽, where 의 조건, 표의 when 칸)."""
    if isinstance(e, list):
        for x in e:
            polarity(x, 0, env, vocab, out)
        return
    if not isinstance(e, tuple) or not e:
        return
    k = e[0]
    if k in ("cmp", "between", "oneof"):
        out[id(e)] = (way, env)
    if k in ("forall", "forsome"):
        polarity(e[3], way, dict(env, **{e[1]: Units(vocab, None).coll_entity(e[2], env)}), vocab, out)
        return
    if k == "sum":
        env = dict(env, **{e[2]: Units(vocab, None).coll_entity(e[3], env)})
    ways = {"and": (way, way), "or": (way, way), "not": (-way,), "implies": (-way, way)}.get(k, ())
    for i, x in enumerate(e[1:]):
        polarity(x, ways[i] if i < len(ways) else 0, env, vocab, out)


def added_counts(e):
    """e 가 횟수만 더한 식(횟수, 그 + , 횟수를 더하는 sum of)인가."""
    if e[0] == "count":
        return True
    if e[0] == "bin" and e[1] == "+":
        return added_counts(e[2]) and added_counts(e[3])
    return e[0] == "sum" and added_counts(e[1])


# 양쪽을 바꿔 적은 비교의 연산(수 op 횟수 → 횟수 op' 수)
FLIP = {"at least": "at most", "at most": "at least", "more than": "less than",
        "less than": "more than", "equals": "equals", "is not": "is not"}


def over_cap(n, caps):
    """횟수와 수의 비교 n 이 포화 때문에 실제 횟수와 답이 달라질 수 있으면 그 사건, 아니면 None."""
    a, b = n[2], n[3]
    if a[0] == "count" and b[0] == "num":
        op, k, event = n[1], b[1], a[1]
    elif b[0] == "count" and a[0] == "num":
        op, k, event = FLIP[n[1]], a[1], b[1]
    else:
        return None
    return event if differs(op, k, caps.get(event, Model.CAP)) else None


def differs(op, k, cap):
    """상한 cap 에서 멈추는 횟수(또는 횟수만 더한 합) op k 의 답이 멈춘 수와 실제 수에서 갈릴 수 있는가."""
    # 횟수 c 는 min(실제, cap) 이다. c 로 본 답과 실제로 본 답이 갈리는 비교를 찾는다.
    return {"at least": k > cap, "more than": k >= cap, "at most": k >= cap,
            "less than": k > cap, "equals": k >= cap, "is not": k >= cap}[op]   # is not: 새 꼴(C-37 나)
