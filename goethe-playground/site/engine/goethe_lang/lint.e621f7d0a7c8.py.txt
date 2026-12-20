# -*- coding: utf-8 -*-
"""읽어 들인 진술을 한 번 더 훑어, 해석은 되지만 쓴 사람의 뜻과 다르게 읽혔을 수 있는 곳을 경고한다.

명령은 syntax.load 대신 이 모듈의 load 를 불러 진술과 경고(registry.diag 의 사전 목록)를 함께 받는다.
경고는 종료 코드를 바꾸지 않는다. 예시가 범위에 없는 주문을 가리키는 것처럼 실행할 수 없는 것은 오류다.
(평가 보고서 v0.1.0 의 발견 13, goethe-playground 설계 5.1절의 G9)
"""
from .errors import GoetheError
from .ir import walk
from .model import Model
from .registry import diag
from .syntax import load as load_files, rel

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
    exact = bounded_events(feat)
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
    uncapped = {id(x["expect"]) for x in feat.examples}
    for e, who, where in exprs:
        seen = set()
        for n in walk(e):
            if n[0] == "count" and n[1] not in events and n[1] not in seen:
                seen.add(n[1])
                out.append(diag("count-unknown-event", where, where=who, event=n[1]))
            if id(e) in uncapped:
                continue
            if n[0] == "cmp" and over_cap(n):
                op, num = n[1], (n[3] if n[3][0] == "num" else n[2])[1]
                out.append(diag("count-over-cap", where, where=who, cap=Model.CAP, op=op, n=num))
            elif n[0] == "cmp" and count_terms(n, exact):   # 횟수끼리 견주거나 횟수를 더한 비교(C-48)
                out.append(diag("count-over-cap", where, where=who, cap=Model.CAP, op=n[1],
                                events=", ".join(count_terms(n, exact)), form="terms"))
            elif n[0] == "cmp" and count_field(n, exact):   # 횟수와 필드의 비교(평가 반복 9바퀴의 오류 1, C-50)
                out.append(diag("count-over-cap", where, where=who, cap=Model.CAP, op=n[1],
                                events=", ".join(count_field(n, exact)), form="field"))
            if n[0] == "between":   # 두 끝을 각각 비교로 본다(C-05). 아래 끝은 at least, 위 끝은 at most 다
                for op, end, text in (("at least" if n[4] else "more than", n[2], "between"),
                                      ("at most" if n[5] else "less than", n[3], "between … and")):
                    c = ("cmp", op, n[1], end)
                    if over_cap(c):   # 수는 횟수가 아닌 쪽이다(x 가 수이고 끝이 횟수일 수도 있다)
                        num = (c[3] if c[3][0] == "num" else c[2])[1]
                        out.append(diag("count-over-cap", where, where=who, cap=Model.CAP, op=text, n=num))
                    elif count_terms(c, exact):
                        out.append(diag("count-over-cap", where, where=who, cap=Model.CAP, op=text,
                                        events=", ".join(count_terms(c, exact)), form="terms"))
                    elif count_field(c, exact):     # at most 와 같다(C-50의 독립 검토)
                        out.append(diag("count-over-cap", where, where=who, cap=Model.CAP, op=text,
                                        events=", ".join(count_field(c, exact)), form="field"))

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
                out.append(diag("count-over-cap", where, where=f"{table} #{r['id']}", cap=Model.CAP, cell=cell,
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


def bounded_events(feat):
    """가정과 타이머의 'at most N in total' 이 N < Model.CAP 으로 묶는 받는 사건들. 탐색은 가정을 깨는 사건을 넣지 않으므로
    (explore 의 allowed) 이 사건의 횟수는 상한에 닿지 않고, 멈춘 수가 실제 횟수와 같다. 표가 내보내기도 하는 사건은 뺀다(C-48).
    예시의 trace 는 가정을 깨는 사건을 넣을 수 있지만, 예시는 횟수를 상한 없이 세므로(결정 247) 따로 보지 않는다."""
    emitted = set(feat.emitted)
    out = set()
    for c in [a["constraint"] for a in feat.assumptions if a["constraint"]] + list(feat.timers):
        if c["max"] < Model.CAP:
            out.update(e for e in c["events"] if e not in emitted)
    return out


def count_terms(n, exact=frozenset()):
    """비교 n 이 횟수끼리 견주거나 횟수를 더해, 포화 때문에 실제 횟수와 답이 달라질 수 있으면 그 사건들(적힌 차례, 겹침
    없이), 아니면 빈 목록(C-48). 횟수 하나와 수의 비교는 over_cap 이 본다.

    횟수는 상한(Model.CAP)에서 멈추므로 횟수를 더하거나(sum of 포함) 견주는 비교는 거짓 위반이 날 수 있다(평가 반복 7바퀴의
    오류 1). 다만 가정이 상한 아래로 묶은 사건(exact, bounded_events)의 횟수는 멈추지 않는다. 쓰인 횟수가 모두 그렇거나,
    맨 횟수끼리의 비교에서 한쪽이 그러면 답이 달라지지 않으므로 알리지 않는다."""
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
    if not many and n[2][0] == "count" and n[3][0] == "count" and (n[2][1] in exact or n[3][1] in exact):
        return []
    # 횟수만 더한 쪽과 수의 비교는 한 횟수와 수의 비교와 같은 문턱에서만 답이 갈린다(합의 각 항이 상한 아래면 멈추지 않음)
    for side, num, op in ((n[2], n[3], n[1]), (n[3], n[2], FLIP[n[1]])):
        if num[0] == "num" and added_counts(side) and not differs(op, num[1]):
            return []
    return list(dict.fromkeys(names))


def count_field(n, exact=frozenset()):
    """비교 n 의 한쪽이 횟수를 읽고 다른 쪽이 횟수 없이 필드를 읽으면 그 횟수의 사건들(적힌 차례, 겹침 없이), 아니면 빈
    목록(평가 반복 9바퀴의 오류 1, C-50). 필드의 값은 범위마다 달라 상한을 넘는지 미리 알 수 없으므로 늘 알린다. 가정이
    상한 아래로 묶은 사건(exact)의 횟수는 뺀다. 횟수끼리의 비교와 횟수와 수의 비교는 count_terms 와 over_cap 이 본다."""
    sides = []
    for side in (n[2], n[3]):
        nodes = list(walk(side))
        sides.append(([x[1] for x in nodes if x[0] == "count"], any(x[0] == "field" for x in nodes)))
    for (counts, _), (other, field) in ((sides[0], sides[1]), (sides[1], sides[0])):
        if counts and not other and field:
            names = [e for e in counts if e not in exact]
            return list(dict.fromkeys(names))
    return []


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


def over_cap(n):
    """횟수와 수의 비교 가운데 포화 때문에 실제 횟수와 답이 달라질 수 있는 것."""
    a, b = n[2], n[3]
    if a[0] == "count" and b[0] == "num":
        op, k = n[1], b[1]
    elif b[0] == "count" and a[0] == "num":
        op, k = FLIP[n[1]], a[1]
    else:
        return False
    return differs(op, k)


def differs(op, k):
    """횟수(또는 횟수만 더한 합) op k 의 답이 멈춘 수와 실제 수에서 갈릴 수 있는가."""
    cap = Model.CAP
    # 횟수 c 는 min(실제, cap) 이다. c 로 본 답과 실제로 본 답이 갈리는 비교를 찾는다.
    return {"at least": k > cap, "more than": k >= cap, "at most": k >= cap,
            "less than": k > cap, "equals": k >= cap, "is not": k >= cap}[op]   # is not: 새 꼴(C-37 나)
