# -*- coding: utf-8 -*-
"""함수와 결정표의 판별 질문(명령 questions. 2단계의 마, 제안 문서 17.3 의 할 일 8).

진술을 한 군데씩 바꾼 변이를 만들고, 진술의 다른 문장이 기각하지 못하고 예시가 답하지 않은 변이마다 두 진술의 결과가 다른 입력
하나를 보이며 어느 쪽이 의도인지 묻는다. 기능의 questions 와 같은 차례이고, 탐색 대신 범위가 연 입력(12절의 "열거한 값")을 모두
넣는다. 변이 연산자는 다음과 같다. 새 낱말은 boundary 하나뿐이고 나머지는 questions 의 것을 그대로 쓴다.
  boundary  갈래의 조건과 결정표의 칸의 경계(at least, more than, at most, less than, between 의 한 끝)를 옮긴다. 비교 하나만
            바꾼 갈래는 늘 빈틈이나 겹침이라 이웃한 갈래를 함께 옮긴다(boundary.moved). 예·아니오인 값에 적은 조건의 경계는
            그 비교만 바꾼다
  as, value 갈래의 값의 as <단위>(결정 132)와 반올림 방향, larger of 와 smaller of(결정 172)
  as        requires, 갈래의 조건, 결정표의 머리의 식과 칸, 예시의 expect 의 as <단위>(결정 437). 기능의 표의 when 처럼 자리 하나만
            바꾸고 이웃한 갈래를 함께 고치지 않는다. 머리의 식은 한 번 적으므로 자리 하나이고, 바꾸면 그 열의 칸이 모두 따른다
  converse, iff, endpoint, either, as   always 의 명제에 쓴 구문(C-05)
as 를 붙인 자리는 기능에서처럼 목록으로도 늘 보인다(as_sites, 결정 170).
변이의 판정은 check 의 [1/3](정확히 한 갈래, 공허함)과 [3/3], 값의 한계를 열거한 입력에서 본 것이다. 선언된 전체에서 보는 근거
([2/3])는 변이마다 다시 보지 않는다.

경계를 옮긴 변이는 견주는 식이 경계의 값인 입력에서만 답이 다르다. 그런 입력이 범위에 없으면 질문이 되지 못한다. 양쪽 값이 범위에
다 있지는 않은 경계를 따로 늘어놓고, 질문을 만들지 못한 것은 그렇게 적는다(edges, 16.3 의 발견 19). 검사기가 값을 지어내지는
않는다(14절의 "경계값 자동 생성")."""
import copy
from fractions import Fraction
from itertools import product

from . import boundary
from .errors import GoetheError, WDViolation
from .fn_examples import answer_text, example_holds
from .formatter import WRITE
from .function import enumerated, examine, load, problems
from .ir import walk
from .questions import (CONSTRUCT_MUTATIONS, CONSTRUCT_WORDS, as_mutants, print_as_sites, replace_nth, shapes, sites_in,
                        stored_as)
from .registry import diag, part
from .result import add, failed, finish, new


def spot_name(f, b, s):
    """경계 s 가 있는 자리의 이름: 갈래 1 의 조건 'net less than 50000', 행 2 의 칸 'subtotal less than 50000'."""
    return f"{f.branch_name(b)} 의 {'칸' if f.KIND == 'decision' else '조건'} '{boundary.said(s)}'"


def changed(f):
    """갈래, 명제, 예시를 따로 고칠 수 있는 f 의 사본. 어휘와 부른 단위는 함께 쓴다."""
    g = copy.copy(f)
    g._basis = None
    g.branches = [dict(b) for b in f.branches]
    g.always = [dict(s) for s in f.always]
    g.examples = [dict(x) for x in f.examples]
    return g


def boundary_mutants(f, inputs):
    """갈래의 조건의 경계를 옮긴 변이. 이웃한 갈래가 저마다 적은 같은 경계(행 2 의 less than 50000 과 행 3 의 at least 50000)는
    변이 하나이고 대상에 함께 적는다."""
    conds, env, out = [b["cond"] for b in f.branches], f.env(), []
    for i, s, same in boundary.groups(conds, [env] * len(conds), f.vocab):
        g = changed(f)
        for x, c in zip(g.branches, boundary.moved(conds, i, s, env, f.vocab)):
            x["cond"] = c
        out.append({"target": ", ".join(spot_name(f, f.branches[j], t) for j, t in same), "op": "boundary", "unit": g,
                    "change": f"{s.change()} (이웃한 {f.ROW}도 함께 옮김)", "own": None, "cut": boundary.cut(s),
                    "at": at_bound(f, s, inputs)})
    return out


def at_bound(f, s, inputs):
    """열거한 입력 가운데 견주는 식이 경계의 값인 것들(값이 정해지지 않는 것도 든다). 경계를 옮긴 진술의 답은 여기서만 다르다."""
    def here(args):
        env = dict(zip(f.params, args))
        try:
            return f.ev(s.x, env) == f.ev(s.bound, env)
        except WDViolation:
            return True
    return [a for a in inputs if here(a)]


def result_spots(f):
    """예·아니오인 값의 조건에 적은 경계들 [(갈래의 자리, 경계)]. gives 의 total at least 100 이나 result 칸의 비교다."""
    return [(i, s) for i, b in enumerate(f.branches) if b["value"] is not None for s in boundary.spots(b["value"])]


def value_mutants(f, inputs):
    """갈래의 값의 as 와 반올림, larger of 와 smaller of 의 변이와, 예·아니오인 값의 조건의 경계를 옮긴 변이."""
    out, ty = [], f.vocab.types.get(f.result)
    for i, s in result_spots(f):
        g = changed(f)
        g.branches[i]["value"] = boundary.put(g.branches[i]["value"], s.path, s.flipped())
        out.append({"target": f"{f.branch_name(f.branches[i])} 의 값 '{boundary.said(s)}'", "change": s.change(),
                    "op": "boundary", "unit": g, "own": None, "at": at_bound(f, s, inputs)})
    for i, b in enumerate(f.branches):
        if b["value"] is None:
            continue
        who = f"{f.branch_name(b)} 의 값"
        got = [(f"{who} 의 {t}", change, "as", e) for t, change, e in as_mutants(b["value"], stored_as(b["value"], ty))]
        got += [(who, change, "value", e) for change, e in shapes(b["value"])]
        for target, change, op, e in got:
            g = changed(f)
            g.branches[i]["value"] = e
            out.append({"target": target, "change": change, "op": op, "unit": g, "own": None})
    return out


def cell_conds(b):
    """결정표의 행의 조건을 칸마다의 조건으로 되돌린다 [(머리의 자리, 조건)]. any 인 칸은 없다. decision.read_row 가 차례로 이었다."""
    cols, out, c = [k for k, x in enumerate(b["cells"]) if x != "any"], [], b["cond"]
    for k in reversed(cols[1:]):
        out.insert(0, (k, c[2]))
        c = c[1]
    return [(cols[0], c)] + out if cols else []


def joined(conds):
    out = None
    for _, c in conds:
        out = c if out is None else ("and", out, c)
    return out


def with_head(b, k, cond, new):
    """머리 k 의 식을 new 로 바꾼 행 b 의 조건. cond 는 그 머리가 조건인가(칸이 yes 나 no)이다."""
    def put(c):
        if cond:
            return ("not", new) if b["cells"][k] == "no" else new
        return c[:2] + (new,) + c[3:] if c[0] == "cmp" else (c[0], new) + c[2:]
    return joined([(j, put(c) if j == k else c) for j, c in cell_conds(b)])


def cell_operands(b, heads, new=None):
    """결정표의 행의 칸에 적은 항들(머리의 식은 뺌). new(같은 차례의 항들)를 주면 그것으로 바꾼 행의 조건이다."""
    out, fresh, conds = [], iter(new or ()), []
    for k, c in cell_conds(b):
        at = 0 if heads[k]["cond"] or c[0] == "oneof" else 3 if c[0] == "cmp" else 2      # is one of 의 값은 리터럴이다
        if at:
            out += c[at:]
            c = c[:at] + tuple(next(fresh) for _ in c[at:]) if new is not None else c
        conds.append((k, c))
    return out if new is None else joined(conds)


def as_places(f):
    """as 를 적을 수 있는 자리마다 (이름, 식, 새 식을 넣은 단위를 만드는 함수). 이름은 목록과 변이가 함께 쓴다(결정 171 의 3, 437).
    requires, 결정표의 머리, 갈래마다의 조건(결정표는 칸의 항들)과 값, always, 예시의 expect 의 차례다."""
    out = []

    def place(name, e, fix):
        def make(new):
            g = changed(f)
            fix(g, new)
            return g
        if e is not None:
            out.append((name, e, make))
    place("requires", f.requires, lambda g, new: setattr(g, "requires", new))
    heads = getattr(f, "heads", ())
    for k, h in enumerate(heads):
        def every_row(g, new, k=k, cond=h["cond"]):
            g.heads = [dict(x, expr=new) if j == k else x for j, x in enumerate(g.heads)]
            for x in g.branches:
                if x["cells"][k] != "any":
                    x["cond"] = with_head(x, k, cond, new)
        place(f"머리 '{h['text']}'", h["expr"], every_row)
    for i, b in enumerate(f.branches):
        who = f.branch_name(b)
        if f.KIND == "decision":
            place(f"{who} 의 칸", cell_operands(b, heads),
                  lambda g, new, i=i, b=b: g.branches[i].update(cond=cell_operands(b, heads, new)))
        else:
            place(f"{who} 의 조건", b["cond"], lambda g, new, i=i: g.branches[i].update(cond=new))
        place(f"{who} 의 값", b["value"], lambda g, new, i=i: g.branches[i].update(value=new))
    for i, s in enumerate(f.always):
        place(f"always {s['id']}", s["expr"], lambda g, new, i=i: g.always[i].update(expr=new))
    for i, x in enumerate(f.examples):
        place(f"examples {x['id']}", x["expr"], lambda g, new, i=i: g.examples[i].update(expr=new))
    return out


def as_sites(f):
    """단위를 바꿔 붙인 식의 자리 [{target, unit, mutated}]. 기능의 questions.as_sites 와 같은 꼴이고 자리마다 변이를 만든다."""
    return [x for name, e, _ in as_places(f) for x in sites_in(name, e)]


def unit_mutants(f):
    """조건의 자리(requires, 갈래의 조건, 결정표의 머리와 칸)와 예시의 expect 의 as 의 변이(결정 437). 값과 always 의 것은 그 자리의 다른
    변이와 함께 만든다(value_mutants, claim_mutants). requires 를 바꾼 변이에는 표지(requires)가 있다. 받는 입력이 달라지므로 범위가
    연 입력을 모두 다시 본다. expect 를 바꾼 변이는 기능에서처럼 그 예시가 바뀐 채로 돈다(C-05)."""
    conds, expects = [], []
    values = {f"{f.branch_name(b)} 의 값" for b in f.branches} | {f"always {s['id']}" for s in f.always}
    for name, e, make in as_places(f):
        if name in values:
            continue
        for t, change, new in as_mutants(e):
            m = {"target": f"{name} 의 {t}", "change": change, "op": "as", "unit": make(new), "own": None}
            (expects if name.startswith("examples ") else conds).append(dict(m, requires=True) if name == "requires" else m)
    return conds, expects


def claim_mutants(f):
    """always 의 명제에 쓴 구문의 변이. 예시의 expect 의 구문은 사람이 답한 것이라 바꾸지 않는다(as 만 바꾼다. unit_mutants)."""
    out = []
    for i, s in enumerate(f.always):
        got = [(t, change, "as", e) for t, change, e in as_mutants(s["expr"])]
        for tag, changes in CONSTRUCT_MUTATIONS.items():
            sites = [n for n in walk(s["expr"]) if n[0] == tag]
            for k in range(len(sites)):
                nth = f" {k + 1}번째" if len(sites) > 1 else ""
                got += [(f"'{CONSTRUCT_WORDS[tag]}'{nth}", change, op, replace_nth(s["expr"], tag, k, fn))
                        for change, op, fn in changes]
        for t, change, op, e in got:
            g = changed(f)
            g.always[i]["expr"] = e
            out.append({"target": f"always {s['id']} 의 {t}", "change": change, "op": op, "unit": g, "own": s["id"]})
    return out


def mutants(f, inputs):
    """[{target, change, op(변이 연산자), unit(바꾼 단위), own(스스로 바뀐 명제의 번호나 None)}]. 경계를 옮긴 변이에는 답이 바뀔
    수 있는 입력들(at)이, 갈래의 조건을 옮긴 것에는 경계의 이름(cut)도 있다."""
    conds, expects = unit_mutants(f)
    return boundary_mutants(f, inputs) + conds + value_mutants(f, inputs) + claim_mutants(f) + expects


OUTSIDE = ("outside", None, None)       # requires 가 받지 않는 입력의 결과(requires 의 as 를 바꾼 변이와 견줄 때만 나온다)


def matched(g, env):
    """조건이 성립하는 갈래들의 자리. 경계를 옮긴 조건은 부름의 인자를 경계 건너편 값으로 바꿔 넣기도 하므로, 그 값이 부른 단위의
    입력이 아니면 성립하지 않는 것으로 본다."""
    out = []
    for i, b in enumerate(g.branches):
        try:
            if g.holds(b["cond"], env):
                out.append(i)
        except WDViolation:
            pass
    return out


def none_at_all(g, cond):
    """조건 cond 에 맞는 입력이 선언된 전체에도 없음을 아는가."""
    return boundary.empty(cond, g.env(), g.vocab, lambda x: g.ptypes.get(x[1]) if x[0] == "var" else None, g.requires)


def settled(g, args, m):
    """변이 m 의 단위 g 가 입력 args 에 낸 결과 (갈래, 답, 갈래의 자리)와 None. 답이 정해지지 않으면(맞는 갈래가 하나가 아니거나 값이 정해지지 않음)
    None 과 그것이 걸린 것의 이름이다. 받지 않는 입력은 OUTSIDE 다. requires 를 바꾼 변이만 그것을 다시 본다."""
    env = dict(zip(g.params, args))
    if m.get("requires"):
        try:
            if not g.holds(g.requires, env):
                return OUTSIDE, None
        except WDViolation:
            return None, "requires"
    at = matched(g, env)
    if len(at) != 1:
        return None, "table" if g.KIND == "decision" else "gives"
    b = g.branches[at[0]]
    if b["refused"]:
        return ("refused", b["refused"], at[0]), None
    try:
        out = g.ev(b["value"], env)
        out = {True: "yes", False: "no"}[out] if isinstance(out, bool) else out
        g.stored(out, own=True)
    except WDViolation:
        return None, g.branch_name(b)
    return ("value", out, at[0]), None


def refuting(g, m, answers):
    """변이 m 의 단위 g 를 물리친 예시들의 번호. 그 입력의 답이 변이에 있는데 사람이 답한 것과 다른 것이다. 거절과 받지 않음(requires)도 답이다. 변이의 답이
    정해지지 않는 입력의 예시는 사람이 그 변이를 물리친 것이 아니다(결정 486의 4. 기능의 explore.refutes 와 같다). 범위가 연 입력이면 그런 변이는
    이미 기각되었으므로, 범위 밖의 값을 적은 예시에서만 그렇다. answers 는 이미 본 입력들의 결과다."""
    out = []
    for x in g.examples:
        args = tuple(x["args"])
        got = answers.get(args) or settled(g, args, m)[0]
        if got is not None and (got == OUTSIDE or not example_holds(g, x, got=got[:2])):
            out.append(x["id"])
    return out


def judge(g, inputs, base=None, m=None):
    """변이 g 를 기각한 것들의 이름(차례대로, 겹치지 않게)과, 입력마다의 결과 (갈래, 답, 갈래의 자리). 변이 m 이 답을 바꿀 수 있는
    입력을 알면(at) 나머지는 원본의 결과 base 를 그대로 쓴다. 원본은 check 를 통과했으므로 거기서 기각되는 것은 없다."""
    m = m or {}
    look_at = inputs if m.get("at") is None else m["at"]
    by, got = [], {} if m.get("at") is None else dict(base)

    def reject(name):
        if name not in by:
            by.append(name)
    for args in look_at:
        got.pop(args, None)
        answer, who = settled(g, args, m)
        if answer is None:
            reject(who)
            continue
        got[args] = answer
        for s in g.always if answer[0] == "value" else ():
            try:
                ok = s["id"] in by or g.holds(s["expr"], dict(zip(g.params, args), result=answer[1]))
            except WDViolation:
                ok = False
            if not ok:
                reject(s["id"])
    # 맞는 입력이 없는 갈래. 경계를 옮긴 변이에서는 범위가 좁아 그럴 수 있다. 선언된 전체에도 없을 때만 진술이 기각한 것이고,
    # 아니면 원본과 답이 다른 입력이 있으므로 묻는다
    hit = {x[2] for x in got.values()}
    for i, b in enumerate(g.branches):
        if not by and i not in hit and (m.get("op") != "boundary" or none_at_all(g, b["cond"])):
            reject(g.branch_name(b))
    return by, got


def edges(f, inputs):
    """갈래의 조건(과 예·아니오인 값)의 경계마다 양쪽 값이 열거한 입력에 있는가(16.3 의 발견 19 의 경계 쪽. 판정이 아니라 보고다).
    [{where, expr, values, missing, asked}]. values 는 있는 쪽, missing 은 없는 쪽의 값이고, asked 는 이 경계를 옮긴 변이가 답을
    바꾸는 입력(견주는 식이 경계의 값인 것)이 있는가다. requires 가 받지 않는 값은 범위에 더해도 쓰이지 않으므로 없다고 적지
    않는다. 여러 갈래가 같은 경계를 적으면(less than 10 과 at least 10, at most 9 와 at least 10) 처음 적힌 자리에 한 번 적는다."""
    out, told, env = [], {}, f.env()
    found = [(b, s, spot_name(f, b, s)) for b in f.branches for s in boundary.spots(b["cond"])]
    found += [(f.branches[i], s, f"{f.branch_name(f.branches[i])} 의 값 '{boundary.said(s)}'") for i, s in result_spots(f)]
    for b, s, where in found:
        key = (s.line.name, boundary.around(s, env, f.vocab))
        if key not in told:
            lit = s.bound[1] if s.bound[0] == "num" else None
            diff, reached = s.x if lit is not None else ("bin", "-", s.x, s.bound), set()
            for args in inputs:
                try:
                    reached.add(f.ev(s.x, dict(zip(f.params, args))) - f.ev(s.bound, dict(zip(f.params, args))) + (lit or 0))
                except WDViolation:
                    pass
            both = [d for d in boundary.sides(s, env, f.vocab) if d is not None]
            told[key] = ({"where": where, "line": b["line"],
                          "expr": WRITE(s.x) if lit is not None else WRITE(("bin", "-", s.x, s.bound)),
                          "values": [d for d in both if d in reached],
                          "missing": [d for d in both if d not in reached and not (
                              f.requires is not None and none_at_all(f, ("cmp", "equals", diff, ("num", d))))],
                          "asked": False}, {(d - (lit or 0) - boundary.line(s.x, s.bound).c)
                                            / Fraction(boundary.line(s.x, s.bound).k) for d in reached})
            out.append(told[key][0])
        told[key][0]["asked"] = told[key][0]["asked"] or s.at in told[key][1]
    return out


def input_json(f, args):
    return dict(zip(f.params, args))


def told(f, got):
    """결과 하나의 글: 값(거절이면 refused <사유>)과 그것을 낸 갈래. requires 가 받지 않는 입력이면 그렇게 적는다."""
    if got == OUTSIDE:
        return "받지 않음  (requires)"
    return f"{answer_text(got[:2])}  ({f.branch_name(f.branches[got[2]])})"


def run_unit_questions(args, progress=None):
    res = new("questions")
    try:
        f, world = load(args.feature, args.world)
    except GoetheError as e:
        return failed(res, e)
    res["unit"] = {"kind": f.KIND, "name": f.name}
    got = examine(f, world)
    wrong = problems(got)
    if wrong:       # 원본이 check 를 통과하지 않으면 변이의 기각이 무엇 탓인지 갈리지 않는다. 기능의 예시의 충돌과 같은 까닭이다
        res["refusal"] = add(res, diag("spec-not-checked", f.at(f.line)))
        res["problems"] = [add(res, d) for d in wrong]
        return finish(res, 1)
    inputs = required(f, world)
    base = judge(f, inputs)[1]
    ms = mutants(f, inputs)
    res["mutants"] = len(ms)
    sites = as_sites(f)
    if sites:       # 기능처럼 단위를 바꿔 붙인 식이 없으면 두지 않는다(결정 170)
        res["as_sites"] = sites
    every = opened(f, world) if any(m.get("requires") for m in ms) else []
    whole = {a: base.get(a, OUTSIDE) for a in every}
    res["excluded"], res["indistinguishable"], res["answered"], found = [], [], [], []
    kills = {s["id"]: 0 for s in f.always}
    for n, m in enumerate(ms, 1):
        g, own = m["unit"], m["own"]
        seen, was = (every, whole) if m.get("requires") else (inputs, base)
        by, answers = judge(g, seen, was, m)
        x = {"target": m["target"], "change": m["change"], "operator": m["op"]}
        for sid in by:
            if sid in kills and sid != own:
                kills[sid] += 1
        if by:
            named = [w for w in by if w in kills]       # 기능처럼 번호 붙은 명제를 먼저 보인다
            res["excluded"].append(dict(x, by=named or by))
        else:
            killers = refuting(g, m, answers)
            apart = [a for a in seen if answers[a][:2] != was[a][:2]]
            # 답을 예시로 남길 수 있는 입력(현재 진술이 받는 입력)이 있으면 그것으로 묻는다(기능의 values_only 와 같은 까닭)
            diff = next((a for a in apart if was[a] != OUTSIDE), apart[0] if apart else None)
            if killers:
                res["answered"].append(dict(x, examples=killers))
            elif diff is None:
                res["indistinguishable"].append(x)
            else:
                q = {"input": input_json(f, diff), "input_text": f.shown(diff), "current": told(f, was[diff]),
                     "mutant": told(g, answers[diff])}
                if was[diff] == OUTSIDE:
                    q["recordable"], q["note"] = False, part("open-question", "outside")
                elif answers[diff] == OUTSIDE:
                    q["note"] = part("open-question", "outside-variant")
                found.append((m.get("cut"), (diff, q["current"], q["mutant"]), m["target"], dict(x, n=0, **q)))
        if progress is not None:
            progress({"command": "questions", "done": n, "total": len(ms), "target": m["target"],
                      "change": m["change"]})
    res["open"] = boundary.together(found)
    for n, q in enumerate(res["open"], 1):
        q["n"] = n
        q["diagnostic"] = add(res, diag("open-question", f.at(f.line), target=q["target"], change=q["change"]))
    res["inactive"] = []
    for s in f.always:
        if not kills[s["id"]]:
            res["inactive"].append(add(res, diag(
                "statement-inactive", f.at(s["line"], section="always", statement=s["id"]), who=s["id"], id=s["id"],
                n=len(ms) - sum(1 for m in ms if m["own"] == s["id"]))))
    res["edges"] = edges(f, inputs)
    return finish(res, 0)


def opened(f, world):
    """범위가 연 입력들(requires 가 받지 않는 것도)."""
    return list(product(*[enumerated(f, p, world) for p in f.params]))


def required(f, world):
    """범위가 연 입력 가운데 requires 가 성립하는 것들(판정이 통과한 단위에서만 부른다)."""
    return [a for a in opened(f, world) if f.holds(f.requires, dict(zip(f.params, a)))]


def edge_line(e):
    """경계 하나의 글. 양쪽 값이 있으면 그 값들, 없는 쪽이 있으면 없다고 적는다."""
    text = f"{e['where']}: {e['expr']} 의 값 "
    have, lack = ", ".join(map(str, e["values"])), ", ".join(map(str, e["missing"]))
    if not lack:
        return text + f"{have} 에 닿음"
    return text + f"{lack} 에 닿는 입력이 범위에 없음" + (f" ({have} 에는 닿음)" if have else "") + \
        ("" if e["asked"] else ". 이 경계의 질문을 만들지 못함")


def reached_text(e):
    """기능의 조건의 경계 하나(boundary.row_edges 의 항목)의 글. 탐색이 닿지 않은 쪽이 있으면 적는다."""
    have, lack = ", ".join(map(str, e["values"])), ", ".join(map(str, e["missing"]))
    if not lack:
        return f"{e['expr']} 의 값 {have} 에 닿음"
    return f"{e['expr']} 의 값 {lack} 에 탐색이 닿지 않음" + (f" ({have} 에는 닿음)" if have else "")


def print_unit_questions(res):
    noun = {"function": "함수", "decision": "결정표"}[res["unit"]["kind"]]
    name = f"{noun} {res['unit']['name']}"
    if "problems" in res:
        print(f"{name}: {res['refusal']['message']}\n")
        for d in res["problems"]:
            print(f"  {d['label']}  {d['message']}")
        print("\n결과: 실패. 위 오류를 해결해야 합니다.")
        return
    print(f"{name}: 진술을 한 군데씩 바꾼 변이 {res['mutants']}개를 만들었습니다.\n")
    print_as_sites(res)
    print(f"검토되지 않은 문장이 기각한 변이 {len(res['excluded'])}개  (사람에게 묻지 않습니다)")
    for x in res["excluded"]:
        print(f"  - {x['target']}: {x['change']}  ⇒  {', '.join(x['by'])} 위반")
    if res["inactive"]:
        print(f"\n변이를 하나도 기각하지 못한 문장 {len(res['inactive'])}개  (이 범위에서 비활성)")
        for d in res["inactive"]:
            print(f"  {d['label']}  {d['message']}")
    if res["indistinguishable"]:
        print(f"\n이 범위에서 원본과 구별되지 않는 변이 {len(res['indistinguishable'])}개  (묻지 않습니다)")
        for x in res["indistinguishable"]:
            print(f"  - {x['target']}: {x['change']}")
    lack = [e for e in res["edges"] if e["missing"]]
    if lack:
        print(f"\n양쪽 값이 범위에 다 있지는 않은 경계 {len(lack)}개  (범위의 values 줄은 사람이 정합니다)")
        for e in lack:
            print(f"  - {edge_line(e)}")
    print(f"\n이미 답한 변이 {len(res['answered'])}개  (examples 가 배제합니다)")
    for x in res["answered"]:
        print(f"  - {x['target']}: {x['change']}  ⇒  {', '.join(x['examples'])}")
    print(f"\n사람이 답해야 하는 질문 {len(res['open'])}개{boundary.merged_text(res['open'])}")
    for q in res["open"]:
        print(f"\n  질문 {q['n']} / {len(res['open'])}     대상: {q['target']}")
        print(f"    입력     : {q['input_text']}")
        print(f"    현재 진술: {q['current']}")
        print(f"    변이     : {q['mutant']}      ({q['change']})")
        print("    어느 쪽이 의도입니까?   [현재 진술]   [변이]   [둘 다 아님]")
        if q.get("note"):
            print(f"    {q['note']}")
