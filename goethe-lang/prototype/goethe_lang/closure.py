# -*- coding: utf-8 -*-
"""닫힘 검사(정적): 상태와 사건의 모든 칸에 행이 있는지, 쓴 이름과 근거가 선언되어 있는지 본다.

탐색하지 않고 진술만 보며, 문제를 진단(registry.diag 의 사전)의 목록으로 돌려준다. check, test, diff 가 쓴다.
생애 주기 표는 표면의 행이 아니라 그것을 펼친 핵심 꼴(core.expand)로 본다(C-37 가, 결정 115).
"""
import re

from .core import Transition, expand, impossible_pair
from .ir import REQUIRED_SECTIONS, aside
from .model import Model
from .numeric import Units, basis_problems, instance_env
from .registry import diag, part
from .syntax import rel


YES, NO = ("var", "yes"), ("var", "no")


def other_pair(a, b):
    """G 와 not G 말고 구문만으로 서로 배타적이고 전체를 덮는 새 꼴의 조건 짝(결정 199. 평가 반복 3바퀴의 설계 변경 3-3).
    둘이다: 'X equals yes' 와 'X equals no'(예·아니오 값은 둘뿐이다. 결정 161. 2단계의 라부터 X 가 예·아니오를 내는 부름인
    'held(booking: booking) equals yes' 도 받으므로 같은 짝이다. 결정 260의 1), 'A equals V' 와 'A is not V'. 짝의 양쪽은
    글자 그대로 같은 식이어야 한다(차례와 쪽을 바꾼 꼴은 짝으로 보지 않는다. 가장 좁은 꼴). 조건이 없는 행(always, any)의
    조건은 None 이고 짝이 아니다. 짝이면 그 꼴의 이름("yes-no", "equals-is-not"), 아니면 None 이다.
    2단계의 다(결정 259)부터 닫힘 검사는 짝을 요구하지 않고(guard-pair 를 없앰), audit 의 "겹침·빈틈"만 이것으로 짝의 꼴을
    적는다(구문으로 아는 짝과 탐색으로 확인하는 갈래를 가른다)."""
    if not a or not b or a[0] != "cmp" or b[0] != "cmp" or a[2] != b[2]:
        return None
    if a[1] == b[1] == "equals":
        # 오른쪽이 호출이면 그 노드에 목록이 들어 있어 모음(set)으로 견주지 못한다(차례째 견줌)
        return "yes-no" if (a[3], b[3]) in ((YES, NO), (NO, YES)) else None
    return "equals-is-not" if {a[1], b[1]} == {"equals", "is not"} and a[3] == b[3] else None


def closure(feat, vocab, core=None, world=None):
    """core 를 주지 않으면 feat 를 펼쳐서 본다(시험은 고친 펼친 꼴을 준다). world 는 부른 단위가 다른 단위의 명제를 인용한
    since 를 볼 범위다(function.cited_failures)."""
    if core is None:
        core = expand(feat, vocab)
    problems = []
    fpath = rel(feat.path)

    def at(**kw):
        d = {"file": fpath, "role": "feature"}
        d.update(kw)
        return d

    def sec(name):
        return at(section=name, line=feat.section_lines.get(name))

    table = getattr(feat, "table", "lifecycle")      # 상태 없는 feature 는 reactions 표다(결정 102, C-37 라)
    for s in [table if x == "lifecycle" else x for x in REQUIRED_SECTIONS]:
        if s == "policy" and getattr(feat, "grammar", 1) == 2:   # 새 꼴에는 policy 절이 없다(적으면 오류. 2단계의 바, 결정 273)
            continue
        if s not in feat.present:
            problems.append(diag("missing-section", at(section=s), section=s,
                                 **({"form": "observes"} if s == "observes" else {"form": "table"} if s == table else {})))
    ids = ({a["id"] for a in feat.assumptions} | {t["id"] for t in feat.timers}
           | {i["id"] for i in feat.invariants} | {w["id"] for w in feat.within})
    told_empty = set()
    told = set()    # 한 행에 한 번만 내는 (코드, 행, 이름). in 칸이 여러 상태라 펼쳐진 행이 같은 줄을 상태마다 냈다(평가 반복 10바퀴의 오류 7, C-52)

    def once(key, d):   # key 는 (코드, 행, 이름). 코드는 부르는 자리의 diag 에 글자 그대로 쓴다(test_diagnostics)
        if key not in told:
            told.add(key)
            problems.append(d)
    for x in core.entries:
        where = at(section=table, row=x.id, line=x.line)
        for s in x.cond.states:
            if s not in vocab.states:
                # 새 꼴은 읽을 때 table.check_rows 가 같은 코드로 막는다(결정 224). 이 검사는 옛 자리에 둔다
                problems.append(diag("unknown-state", where, rid=x.id, state=s,
                                     field=f"{vocab.subject}.{vocab.state_field}", states=", ".join(vocab.states)))
            for e in x.cond.events:
                if e not in feat.received:
                    # on 칸의 빈 항목과 빈 칸(평가 반복 9바퀴의 오류 5, C-50). 예전 글은 빈 이름을 찍었다. 표의 갈래를 적고
                    # (reactions #n), 빈 항목이 여럿이거나 in 칸이 여러 상태라 행이 펼쳐져도 행마다 한 번이다(독립 검토)
                    more = {} if e else {"form": "empty" if len(x.cond.events) > 1 else "blank"}
                    if more and (x.id, more["form"]) in told_empty:
                        continue
                    if more:
                        told_empty.add((x.id, more["form"]))
                    # 표의 이름은 표의 갈래다(평가 반복 11바퀴의 오류 1, C-55. 예전에는 늘 lifecycle #n)
                    once(("unknown-received", x.id, e), diag("unknown-received", where, rid=x.id, event=e, table=table,
                                                             **more))
        if isinstance(x, Transition):
            for e in x.emits:
                if e.event not in feat.emitted:
                    # 표의 이름을 적는다(194-1, C-56. unknown-received 와 같음)
                    once(("unknown-emitted", x.id, e.event), diag("unknown-emitted", where, rid=x.id, event=e.event,
                                                                  table=table))
            continue
        for ref in x.since:
            if ref not in ids:
                once(("unknown-basis", x.id, ref), diag("unknown-basis", where, rid=x.id, ref=ref, table=table,
                                                             **aside(feat, ref)))
        if x.kind == "handled":    # 표의 이름을 적는다(197-2, C-57)
            if not x.handler:
                problems.append(diag("handled-no-target", where, rid=x.id, table=table))
            elif not NAME.match(x.handler):
                problems.append(diag("handled-form", where, rid=x.id, text=x.handler, table=table))
            elif x.handler == feat.name:
                problems.append(diag("handled-self", where, rid=x.id, feature=feat.name,
                                     table=table))
    # 닫힘: 칸마다 끝이 하나이거나, 전이들의 조건이 정확히 하나 참이다. 2단계의 다(결정 259)부터 한 칸(reactions 표에서는
    # 한 사건)의 조건 행은 몇 개든 받고 구문 짝(G 와 not G, 결정 199의 두 짝)이 아니어도 받는다(예전의 guard-pair, "조건 확인
    # 필요"를 없앰). 정확히 하나가 성립하는지는 탐색이 도달한 값마다 본다(model.Model._step 의 guard-error, explore 의 guard).
    # 끝(ignored, impossible, handled by)이 전이와 섞인 칸은 겹침이다. 다만 조건 행과 impossible since 행 하나는 짝으로
    # 받는다(결정 263, core.impossible_pair)
    for s in vocab.states:
        for e in feat.received:
            xs = core.cells.get((s, e), [])
            if not xs and table == "reactions":
                problems.append(diag("reactions-missing", sec(table), event=e))
                continue
            if not xs:
                problems.append(diag("empty-cell", sec("lifecycle"), state=s, event=e))
                continue
            trans = [x for x in xs if x.kind == "transition"]
            if len(trans) != len(xs) and len(xs) > 1 and impossible_pair(xs) is None:
                problems.append(diag("overlap", at(section=table, row=xs[1].id, line=xs[1].line),
                                     state=s, event=e, rows=f"#{', #'.join(x.id for x in xs)}",
                                     rids=[x.id for x in xs]))
    used = {e.event for t in core.transitions for e in t.emits}
    for c in [a["constraint"] for a in feat.assumptions if a["constraint"]] + feat.timers:
        used.update(c["broken_emits"])
    for a in feat.assumptions:
        if a["broken"]:
            used.update(x.split()[1] for x in a["broken"].split(",") if x.strip().startswith("emit"))
    for name in feat.emitted:
        if name in ("none", "nothing") and name not in used:
            # 내보내는 사건이 없는 기능의 emitted 에 none 이나 nothing 을 적으면 사건 이름으로 읽혀 "none 을(를) 내보내는
            # 행이 없습니다"가 났다(평가 반복 3바퀴의 오류 6). none 을 받게 하지는 않고 그 줄을 빼라고 알린다
            problems.append(diag("emitted-none", at(section="observes",
                                                    line=getattr(feat, "emitted_line", None)
                                                    or feat.section_lines.get("observes")), word=name))
        elif name not in used:
            problems.append(diag("unused-emitted", sec("observes"), event=name))
    for a in feat.assumptions:
        # opaque 가정에는 drop 을 적지 않으므로(221-3 의 답, 결정 363, C-66) 낼 사건이 없으면 if broken 줄이 없다. 줄을 적고 비워
        # 둔 것은 여전히 오류다
        if not a["broken"] and not (feat.grammar == 2 and a["opaque"] and a["broken"] is None):
            problems.append(diag("no-if-broken", at(section="assumes", statement=a["id"], line=a.get("line")),
                                 what=part("no-if-broken", "assumption"), id=a["id"]))
    for t in feat.timers:
        if not t["broken"]:
            problems.append(diag("no-if-broken", at(section="observes", statement=t["id"], line=t.get("line")),
                                 what=part("no-if-broken", "timer"), id=t["id"]))
    for kind, c, line in ([("assumption", a["constraint"], a.get("line")) for a in feat.assumptions if a["constraint"]]
                          + [("timer", t, t.get("line")) for t in feat.timers]):
        if c["max"] > Model.MOST:   # 탐색이 다 세지 못하는 수는 통과의 근거가 없다(17-2 의 답 (가), 결정 334, C-63)
            problems.append(diag("assumption-over-cap",
                                 at(section="assumes" if kind == "assumption" else "observes", statement=c["id"],
                                    line=line), what=part("assumption-over-cap", kind), id=c["id"], max=c["max"],
                                 most=Model.MOST))
    non_resting = [s for s in vocab.states if s not in feat.resting]
    if non_resting and not (feat.timers and feat.within):
        form = {"form": "no-within"} if feat.timers else {"form": "no-timer"} if feat.within else {}
        problems.append(diag("no-exit", sec("lifecycle"), states=", ".join(non_resting),
                             state_list=non_resting, **form))
    for nm, d in vocab.defines.items():
        if d["has_sub"]:
            vat = {"file": rel(vocab.path), "role": "vocabulary", "line": d.get("line")}
            if not d["since"]:
                problems.append(diag("sub-no-since", vat, name=nm))
            else:
                fname, _, sid = d["since"].partition(".")
                if fname == feat.name and sid not in ids:
                    problems.append(diag("sub-unknown-basis", vat, name=nm, since=d["since"]))
    problems += references(feat, vocab, ids, at, world)
    if vocab.grammar == 2:     # 새 꼴의 근거(C-37 나, 결정 109, 111, 133)
        problems += basis_problems(feat, vocab, ids, core)
        from .function import call_problems     # requires 가 있는 함수를 since 없이 부름(C-54 가)
        problems += call_problems(feat, vocab, world)
    return problems


GIVEN = re.compile(r"^(\w+)\.(\w+)$")
NAME = re.compile(r"^\w+$")     # 기능 이름의 꼴: 머리 줄 'feature <이름>' 과 같다


def state_lists(e, env, vocab):
    """식 e 의 '<경로>.<상태 필드의 이름> is one of …' 마다 (그 노드, 필드의 주인 엔티티). 주인을 모르면 None. env 는 이름이
    가리키는 엔티티다(numeric.instance_env 에 문장의 변수를 더한 것). for every, for some, sum of 의 변수는 그 안에서만 묶인다."""
    if isinstance(e, list):
        return [x for y in e for x in state_lists(y, env, vocab)]
    if not isinstance(e, tuple):
        return []
    units = Units(vocab, None)
    out = []
    if e[0] == "oneof" and e[1][0] == "field" and e[1][2] == vocab.state_field:
        out.append((e, units.entity(e[1][1], env)))
    if e[0] in ("forall", "forsome"):
        env = dict(env, **{e[1]: units.coll_entity(e[2], env)})
    if e[0] == "sum":
        env = dict(env, **{e[2]: units.coll_entity(e[3], env)})
    return out + [x for y in e[1:] for x in state_lists(y, env, vocab)]


def references(feat, vocab, ids, at, world=None):
    """기능 사이의 참조와 기한이 가리키는 이름을 본다(C-20 모델 단위, 평가 보고서 v0.1.0 의 발견 5와 8).

    given 은 '<기능>.<문장 번호>' 꼴이어야 하고, 이 기능 자신을 가리키면 그 문장이 있어야 하며 그 문장 자신이어서는
    안 된다. handled by 의 꼴과 자기 자신에게 넘기는 행은 closure 가 본다. 다른 기능을 가리키는 given 과 handled by 의
    대상이 있는지는 아직 보지 않는다(파일 사이의 참조 해석은 모듈 설계의 문제라 보류했다. 소유자 결정 2026-11-24).
    within 의 기점 사건은 observes 에 있어야 하고, 조건이 생애 주기의 상태 필드를 'is one of' 로 견주면
    그 이름들은 어휘의 상태여야 한다. 다른 엔티티의 같은 이름의 필드(visit.locker.state)는 보지 않는다. 그 값의 소속은 읽을 때
    (expr-kind) 그 필드의 타입으로 보았다(평가 반복 16바퀴의 오류 2, C-61. 예전에는 이 표의 상태와 견주어, 어휘에 있는 상태를
    없다고 했다).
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
                                sid=m.group(2), feature=feat.name, **aside(feat, m.group(2))))
            elif m.group(1) == feat.name and m.group(2) == i["id"]:
                out.append(diag("given-circular", where, id=i["id"], ref=ref))
    events = set(feat.received) | set(feat.emitted)
    inst = instance_env(vocab, feat, world)
    for w in feat.within:
        where = at(section="within", statement=w["id"], line=w.get("line"))
        if w["event"] not in events:
            out.append(diag("within-unknown-event", where, id=w["id"], event=w["event"]))
        seen = set()
        for n, owner in state_lists(w["expr"], dict(inst, **{w["var"]: vocab.subject}), vocab):
            if owner in (None, vocab.subject):
                for s in n[2]:
                    # 주인을 모르는 필드(여러 엔티티에 걸친 인스턴스의 이름 따위)는 어느 열거에도 없는 이름만 알린다
                    if s not in vocab.states and (owner is not None or s not in vocab.enums) and s not in seen:
                        seen.add(s)
                        out.append(diag("within-unknown-state", where, id=w["id"], state=s))
    return out
