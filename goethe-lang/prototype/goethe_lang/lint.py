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


def check_world_stocks(world):
    """범위의 주문이 범위에 없는 재고를 가리키면 오류다. 탐색하는 명령(check, test, questions, diff)이 부른다.

    감시와 감사는 재고를 보지 않으므로 이전처럼 그대로 돈다.
    """
    errors = []
    sku_at = getattr(world, "sku_index", 0)   # 항목에서 sku 의 자리. 주문 접수 꼴이 아니면 None (C-06)
    if sku_at is None:
        return
    for o, items in world.orders.items():
        for sku in sorted({it[sku_at] for it in items if it[sku_at] not in world.stocks}):
            line = getattr(world, "order_lines", {}).get(o)
            errors.append(GoetheError("unknown-stock", {"file": rel(world.path), "role": "world", "line": line},
                                      world=world.name, order=o, sku=sku))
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
    for ex in feat.examples:
        where = at(section="examples", statement=ex["id"], line=ex.get("line"))
        for e in sorted({e for e, _ in ex["trace"] if e not in feat.received}):
            out.append(diag("example-unknown-event", where, id=ex["id"], event=e))

    # 식 안의 횟수: 없는 사건과 포화(Model.CAP)
    exprs = [(i["expr"], i["id"], at(section="always", statement=i["id"], line=i.get("line")))
             for i in feat.invariants]
    exprs += [(w["expr"], w["id"], at(section="within", statement=w["id"], line=w.get("line")))
              for w in feat.within]
    exprs += [(e["expect"], e["id"], at(section="examples", statement=e["id"], line=e.get("line")))
              for e in feat.examples]
    exprs += [(r["guard"], f"lifecycle #{r['id']}", at(section="lifecycle", row=r["id"], line=r.get("line")))
              for r in feat.rows if r["guard"] is not None]
    for e, who, where in exprs:
        seen = set()
        for n in walk(e):
            if n[0] == "count" and n[1] not in events and n[1] not in seen:
                seen.add(n[1])
                out.append(diag("count-unknown-event", where, where=who, event=n[1]))
            if n[0] == "cmp" and over_cap(n):
                op, num = n[1], (n[3] if n[3][0] == "num" else n[2])[1]
                out.append(diag("count-over-cap", where, where=who, cap=Model.CAP, op=op, n=num))
            if n[0] == "between":   # 두 끝을 각각 비교로 본다(C-05). 아래 끝은 at least, 위 끝은 at most 다
                for op, end, text in (("at least" if n[4] else "more than", n[2], "between"),
                                      ("at most" if n[5] else "less than", n[3], "between … and")):
                    c = ("cmp", op, n[1], end)
                    if over_cap(c):   # 수는 횟수가 아닌 쪽이다(x 가 수이고 끝이 횟수일 수도 있다)
                        num = (c[3] if c[3][0] == "num" else c[2])[1]
                        out.append(diag("count-over-cap", where, where=who, cap=Model.CAP, op=text, n=num))

    # 번호의 중복
    seen = set()
    for r in feat.rows:
        if r["id"] in seen:
            out.append(diag("duplicate-row-id", at(section="lifecycle", row=r["id"], line=r.get("line")), rid=r["id"]))
        seen.add(r["id"])
    seen = set()
    groups = [("assumes", feat.assumptions), ("observes", feat.timers), ("always", feat.invariants),
              ("within", feat.within), ("delegated", feat.delegated), ("outside", feat.outside),
              ("examples", feat.examples)]
    for sec, group in groups:
        for s in group:
            if s["id"] in seen:
                out.append(diag("duplicate-statement-id", at(section=sec, statement=s["id"], line=s.get("line")),
                                id=s["id"]))
            seen.add(s["id"])

    for r in feat.rows:
        if r["kind"] == "transition" and r["next"] not in vocab.states:
            out.append(diag("next-unknown-state", at(section="lifecycle", row=r["id"], line=r.get("line")),
                            rid=r["id"], state=r["next"]))

    reqs = [("lifecycle", "lifecycle", feat.lifecycle_requires, feat.section_lines.get("lifecycle"))]
    reqs += [(a["id"], "assumes", a["requires"], a.get("line")) for a in feat.assumptions]
    reqs += [(i["id"], "always", i["requires"], i.get("line")) for i in feat.invariants]
    reqs += [(w["id"], "within", w["requires"], w.get("line")) for w in feat.within]
    for sid, sec, req, line in reqs:
        for k in sorted(req):
            if k not in EVIDENCE:
                out.append(diag("requires-unknown-kind",
                                at(section=sec, statement=None if sid == "lifecycle" else sid, line=line),
                                id=sid, kind=k))

    for role, path in (("vocabulary", vocab.path), ("feature", feat.path), ("world", world.path)):
        with open(path, encoding="utf-8") as fh:
            for no, raw in enumerate(fh, 1):
                i = raw.find("--")          # 주석은 첫 -- 에서 시작한다
                if i > 0 and not raw[i - 1].isspace():
                    out.append(diag("comment-in-text", {"file": rel(path), "role": role, "line": no},
                                    file=rel(path), line=no, text=raw.strip()))
    return out


def over_cap(n):
    """횟수와 수의 비교 가운데 포화 때문에 실제 횟수와 답이 달라질 수 있는 것."""
    a, b = n[2], n[3]
    if a[0] == "count" and b[0] == "num":
        op, k = n[1], b[1]
    elif b[0] == "count" and a[0] == "num":
        op, k = {"at least": "at most", "at most": "at least", "more than": "less than",
                 "less than": "more than", "equals": "equals", "is not": "is not"}[n[1]], a[1]
    else:
        return False
    cap = Model.CAP
    # 횟수 c 는 min(실제, cap) 이다. c 로 본 답과 실제로 본 답이 갈리는 비교를 찾는다.
    return {"at least": k > cap, "more than": k >= cap, "at most": k >= cap,
            "less than": k > cap, "equals": k >= cap, "is not": k >= cap}[op]   # is not: 새 꼴(C-37 나)
