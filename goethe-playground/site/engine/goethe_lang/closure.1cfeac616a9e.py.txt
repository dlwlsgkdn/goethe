# -*- coding: utf-8 -*-
"""닫힘 검사(정적): 상태와 사건의 모든 칸에 행이 있는지, 쓴 이름과 근거가 선언되어 있는지 본다.

탐색하지 않고 진술만 보며, 문제를 진단(registry.diag 의 사전)의 목록으로 돌려준다. check, test, diff 가 쓴다.
"""
import re

from .ir import REQUIRED_SECTIONS, walk
from .registry import diag, part
from .syntax import rel


def closure(feat, vocab):
    problems = []
    fpath = rel(feat.path)

    def at(**kw):
        d = {"file": fpath, "role": "feature"}
        d.update(kw)
        return d

    def sec(name):
        return at(section=name, line=feat.section_lines.get(name))

    def row_at(r):
        return at(section="lifecycle", row=r["id"], line=r.get("line"))

    for s in REQUIRED_SECTIONS:
        if s not in feat.present:
            problems.append(diag("missing-section", at(section=s), section=s))
    ids = ({a["id"] for a in feat.assumptions} | {t["id"] for t in feat.timers}
           | {i["id"] for i in feat.invariants} | {w["id"] for w in feat.within})
    by_cell = {}
    for r in feat.rows:
        for s in r["in"]:
            if s not in vocab.states:
                problems.append(diag("unknown-state", row_at(r), rid=r["id"], state=s))
            for e in r["on"]:
                if e not in feat.received:
                    problems.append(diag("unknown-received", row_at(r), rid=r["id"], event=e))
                by_cell.setdefault((s, e), []).append(r)
        for name, _ in r["emits"]:
            if name not in feat.emitted:
                problems.append(diag("unknown-emitted", row_at(r), rid=r["id"], event=name))
        for ref in r["since"]:
            if ref not in ids:
                problems.append(diag("unknown-basis", row_at(r), rid=r["id"], ref=ref))
        if r["kind"] == "handled":
            if not r["handler"]:
                problems.append(diag("handled-no-target", row_at(r), rid=r["id"]))
            elif not NAME.match(r["handler"]):
                problems.append(diag("handled-form", row_at(r), rid=r["id"], text=r["handler"]))
            elif r["handler"] == feat.name:
                problems.append(diag("handled-self", row_at(r), rid=r["id"], feature=feat.name))
    for s in vocab.states:
        for e in feat.received:
            rows = by_cell.get((s, e), [])
            if not rows:
                problems.append(diag("empty-cell", sec("lifecycle"), state=s, event=e))
                continue
            trans = [r for r in rows if r["kind"] == "transition"]
            if len(trans) != len(rows) and len(rows) > 1:
                problems.append(diag("overlap", row_at(rows[1]), state=s, event=e,
                                     rows=f"#{', #'.join(r['id'] for r in rows)}",
                                     rids=[r["id"] for r in rows]))
            elif len(trans) > 1:
                gs = [r["guard"] for r in trans]
                complementary = (len(gs) == 2 and
                                 (gs[0] == ("not", gs[1]) or gs[1] == ("not", gs[0])))
                if not complementary:
                    problems.append(diag("guard-pair", row_at(trans[0]), state=s, event=e,
                                         rids=[r["id"] for r in trans]))
    used = {name for r in feat.rows for name, _ in r["emits"]}
    for c in [a["constraint"] for a in feat.assumptions if a["constraint"]] + feat.timers:
        used.update(c["broken_emits"])
    for a in feat.assumptions:
        if a["broken"]:
            used.update(x.split()[1] for x in a["broken"].split(",") if x.strip().startswith("emit"))
    for name in feat.emitted:
        if name not in used:
            problems.append(diag("unused-emitted", sec("observes"), event=name))
    for a in feat.assumptions:
        if not a["broken"]:
            problems.append(diag("no-if-broken", at(section="assumes", statement=a["id"], line=a.get("line")),
                                 what=part("no-if-broken", "assumption"), id=a["id"]))
    for t in feat.timers:
        if not t["broken"]:
            problems.append(diag("no-if-broken", at(section="observes", statement=t["id"], line=t.get("line")),
                                 what=part("no-if-broken", "timer"), id=t["id"]))
    non_resting = [s for s in vocab.states if s not in feat.resting]
    if non_resting and not (feat.timers and feat.within):
        problems.append(diag("no-exit", sec("lifecycle"), states=", ".join(non_resting),
                             state_list=non_resting))
    for nm, d in vocab.defines.items():
        if d["has_sub"]:
            vat = {"file": rel(vocab.path), "role": "vocabulary", "line": d.get("line")}
            if not d["since"]:
                problems.append(diag("sub-no-since", vat, name=nm))
            else:
                fname, _, sid = d["since"].partition(".")
                if fname == feat.name and sid not in ids:
                    problems.append(diag("sub-unknown-basis", vat, name=nm, since=d["since"]))
    problems += references(feat, vocab, ids, at)
    return problems


GIVEN = re.compile(r"^(\w+)\.(\w+)$")
NAME = re.compile(r"^\w+$")     # 기능 이름의 꼴: 머리 줄 'feature <이름>' 과 같다


def references(feat, vocab, ids, at):
    """기능 사이의 참조와 기한이 가리키는 이름을 본다(C-20 모델 단위, 평가 보고서 v0.1.0 의 발견 5와 8).

    given 은 '<기능>.<문장 번호>' 꼴이어야 하고, 이 기능 자신을 가리키면 그 문장이 있어야 하며 그 문장 자신이어서는
    안 된다. handled by 의 꼴과 자기 자신에게 넘기는 행은 closure 가 본다. 다른 기능을 가리키는 given 과 handled by 의
    대상이 있는지는 아직 보지 않는다(파일 사이의 참조 해석은 모듈 설계의 문제라 보류했다. 소유자 결정 2026-11-24).
    within 의 기점 사건은 observes 에 있어야 하고, 조건이 생애 주기의 상태 필드를 'is one of' 로 견주면
    그 이름들은 어휘의 상태여야 한다.
    """
    out = []
    for i in feat.invariants:
        if i["given"] is None:
            continue
        where = at(section="always", statement=i["id"], line=i.get("line"))
        for ref in [x.strip() for x in i["given"].split(",")]:
            m = GIVEN.match(ref)
            if not m:
                out.append(diag("given-form", where, id=i["id"], text=ref))
            elif m.group(1) == feat.name and m.group(2) not in ids:
                out.append(diag("given-unknown-statement", where, id=i["id"], ref=ref,
                                sid=m.group(2), feature=feat.name))
            elif m.group(1) == feat.name and m.group(2) == i["id"]:
                out.append(diag("given-circular", where, id=i["id"], ref=ref))
    events = set(feat.received) | set(feat.emitted)
    for w in feat.within:
        where = at(section="within", statement=w["id"], line=w.get("line"))
        if w["event"] not in events:
            out.append(diag("within-unknown-event", where, id=w["id"], event=w["event"]))
        seen = set()
        for n in walk(w["expr"]):
            if n[0] == "oneof" and n[1][0] == "field" and n[1][2] == vocab.state_field:
                for s in n[2]:
                    if s not in vocab.states and s not in seen:
                        seen.add(s)
                        out.append(diag("within-unknown-state", where, id=w["id"], state=s))
    return out
