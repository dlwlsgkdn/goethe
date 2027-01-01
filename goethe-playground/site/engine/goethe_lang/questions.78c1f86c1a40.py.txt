# -*- coding: utf-8 -*-
"""변이와 판별 질문(명령 questions).

진술을 한 군데씩 바꾼 변이를 만들고, 진술 스스로나 예시가 배제하지 못한 것만 사람에게 묻는다.
변이 연산자는 열넷이다.
  flip      정의 안 부등호의 엄격성 뒤집기(flip_nth)
  emit      행의 emits 항목 하나 지우기
  update    새 꼴의 행의 does 갱신 하나 지우기(C-37 라, 결정 172)
  sign      새 꼴의 행의 does 에서 increases by 와 decreases by 를 맞바꾸기(C-37 라, 결정 172)
  value     새 꼴의 행의 does 에서 열거·예·아니오 필드의 becomes 가 담는 값의 이름을 그 타입의 다른 값으로(결정 183)
  next      전이 행의 다음 상태를 다른 상태로(C-20 비교, 발견 6)
  guard     조건이 붙은 칸의 조건을 모두 뒤집기. G 와 not G 의 짝이면 두 결과를 맞바꾼다(발견 6)
  boundary  한 칸의 갈래 사이의 경계 옮기기: 조건의 비교 하나를 맞바꾸고 이웃한 갈래를 함께 옮긴다(2단계의 마, boundary).
            구문으로 짝을 아는 두 갈래(G 와 not G, 결정 199의 두 짝)의 칸에서도 만든다(2단계의 바)
  ignore    전이나 handled by 로 적은 칸 하나를 ignored 로(발견 6)
  converse  한 방향 함의의 방향 바꾸기: whenever A: B → whenever B: A(C-05)
  iff       양방향과 한 방향 사이의 교체: whenever A: B → A exactly when B, A exactly when B → 두 방향 하나씩(C-05)
  endpoint  구간 끝의 포함과 배제 바꾸기: between 의 아래 끝이나 위 끝 하나를 뺀다(C-05)
  either    둘 가운데 하나를 둘 다로: either A or B → A and B(2단계의 마)
  as        단위를 바꿔 붙인 식(as <단위>) 안의 수 리터럴 하나를 1 올리거나 내리기(C-37 나, 결정 132). 새 꼴의
            정의, 어휘의 효과, 표의 행(when, does, emits), always, within 의 조건, expect 에서 바꾼다(결정 171).
            단위를 바꾸는 곳은 사람이 판정할 자리이기 때문이다. 효과는 그 기능이 내보내는 사건의 것만 바꾸고(결정 184),
            as 의 값을 step 이 1 보다 큰 타입에 담으면 1 대신 그 step 만큼 바꾼다(결정 187)
converse, iff, endpoint, either 는 그 구문을 쓸 수 있는 자리(always, within 의 조건, expect)의 문장을 바꾼다. 문장을 바꾼 변이를
그 문장 스스로가 기각하는 것은 그 문장이 다른 변이를 기각한 것으로 세지 않는다(비활성 보고가 약해지지 않게).
기각한 변이는 숨기지 않고 기각한 문장과 함께 보이며, 어떤 변이도 기각하지 못한 불변식과 기한은
"이 범위에서 비활성"으로 보고한다(발견 1). 이 범위에서 원본과 구별되지 않는 변이는 따로 센다.
두 진술의 동작이 갈리는 가장 짧은 시나리오를 찾는 distinguish 도 여기에 있다(diff 도 쓴다).
"""
import copy
from collections import Counter, deque

from . import boundary
from .closure import closure
from .errors import GoetheError
from .explore import MAX_STATES, conflict, example_steps, exploration_problems, explore, refutes, run_example, unanswered
from .fmt import describe, fmt_trace
from .function import is_unit
from .ir import step_of, trace_json, walk
from .lint import check_example_orders, check_world_stocks, load
from .model import NV, Model, safe_step, sent_places
from .numeric import Units
from .registry import diag, part
from .result import add, failed, finish, new, warn
from .syntax import rel
from .table import REST


# 변이들이 나눠 쓰는 사전(run_questions 의 memo)의 항목이 이 수를 넘으면 다음 변이를 시작할 때 비운다(평가 반복 50바퀴). 비우지 않으면 변이마다 본
# 상태가 명령이 끝날 때까지 쌓인다. 사전은 셈을 아끼려는 것뿐이라 비워도 판정과 출력은 같다
MEMO_MAX = 200000


# ───────────────────────── 변이 ─────────────────────────

FLIP = {"at least": "more than", "more than": "at least",
        "at most": "less than", "less than": "at most"}


def flip_nth(e, n, counter=None):
    """n번째 부등호의 엄격성을 뒤집은 새 식을 돌려준다."""
    counter = counter if counter is not None else [0]
    if isinstance(e, list):
        return [flip_nth(x, n, counter) for x in e]
    if not isinstance(e, tuple):
        return e
    if e[0] == "cmp" and e[1] in FLIP:
        mine = counter[0]
        counter[0] += 1
        rest = tuple(flip_nth(x, n, counter) for x in e[2:])
        return ("cmp", FLIP[e[1]] if mine == n else e[1]) + rest
    return (e[0],) + tuple(flip_nth(x, n, counter) for x in e[1:])


def cells(r):
    return [(s, e) for s in r["in"] for e in r["on"]]


def carve(rows, cell):
    """칸 cell 을 그 칸을 덮던 행들에서 떼어 내고 ignored 행 하나로 둔 새 행 목록과, 떼어 낸 첫 행을 돌려준다.
    떼어 낸 행의 나머지 칸은 같은 번호의 행으로 남는다."""
    out, first = [], None
    s, e = cell
    for r in rows:
        if cell not in cells(r):
            out.append(r)
            continue
        if len(r["in"]) > 1:
            out.append(dict(r, **{"in": [x for x in r["in"] if x != s]}))
        if len(r["on"]) > 1:
            out.append(dict(r, **{"in": [s], "on": [x for x in r["on"] if x != e]}))
        if first is None:
            first = r
            out.append(dict(r, **{"in": [s], "on": [e], "kind": "ignored", "guard": None, "guard_text": "always",
                                  "next": None, "emits": [], "since": [], "handler": None}))
    return out, first


def replace_nth(e, tag, n, fn, counter=None):
    """꼬리표가 tag 인 n번째 노드(walk 의 차례)를 fn(노드)로 바꾼 새 식을 돌려준다."""
    counter = counter if counter is not None else [0]
    if isinstance(e, list):
        return [replace_nth(x, tag, n, fn, counter) for x in e]
    if not isinstance(e, tuple):
        return e
    if e[0] == tag:
        mine = counter[0]
        counter[0] += 1
        if mine == n:
            return fn(e)
    return (e[0],) + tuple(replace_nth(x, tag, n, fn, counter) for x in e[1:])


# C-05 의 연산자가 바꾸는 노드마다 [(바꾼 것, 연산자, 바꾸는 함수)]. or(either A or B, 2단계의 라)는 마가 더했다(PR #205 의
# 넘길 것 7). 두 항을 둘 다로 바꾼 것 하나만 만든다(가장 좁은 꼴)
CONSTRUCT_MUTATIONS = {
    "implies": [("whenever A: B → whenever B: A", "converse", lambda n: ("implies", n[2], n[1])),
                ("whenever → exactly when", "iff", lambda n: ("iff", n[1], n[2]))],
    "iff": [("exactly when → whenever A: B", "iff", lambda n: ("implies", n[1], n[2])),
            ("exactly when → whenever B: A", "iff", lambda n: ("implies", n[2], n[1]))],
    "between": [("inclusive → 아래 끝을 뺌", "endpoint", lambda n: n[:4] + (not n[4], n[5])),
                ("inclusive → 위 끝을 뺌", "endpoint", lambda n: n[:5] + (not n[5],))],
    "or": [("either A or B → A and B", "either", lambda n: ("and", n[1], n[2]))],
}
CONSTRUCT_WORDS = {"implies": "whenever", "iff": "exactly when", "between": "between", "or": "either"}


def store_step(ty):
    """담는 자리의 타입 ty 가 step 이 1 보다 큰 수 타입이면 그 step, 아니면 1(결정 187. one of 타입은 1)."""
    if ty is None or getattr(ty, "values", None) or getattr(ty, "step", 1) <= 1:
        return 1
    return ty.step


def stored_as(e, ty):
    """담는 자리의 식 e 가 바로 as 의 값이면(since 는 벗김) {그 as 노드의 id: 담는 타입의 step}(결정 187). as 가 다른 식
    안에 섞여 있으면 담는 식을 거슬러 찾지 않고 1 로 둔다(가장 좁은 꼴. 더하기·빼기로 섞였으면 step 만큼 바꿔도 눈금 위에
    남는다. 결정 187 의 3 이 사에서 다시 보기로 한 것을 사는 그대로 두었다. 그 PR의 남은 질문)."""
    step = store_step(ty)
    while isinstance(e, tuple) and e[0] == "since":
        e = e[1]
    if step > 1 and isinstance(e, tuple) and e[0] == "as":
        return {id(e): step}
    return {}


def added_nums(e):
    """식 e 의 값에 더하거나 빼기만 하는 수 리터럴의 id(결정 187). 그 리터럴을 step 만큼 바꾸면 값도 step 만큼 바뀐다."""
    if not isinstance(e, tuple):
        return set()
    if e[0] == "num":
        return {id(e)}
    if e[0] == "bin":
        return added_nums(e[2]) | added_nums(e[3])
    if e[0] in ("as", "since"):
        return added_nums(e[1])
    return set()


def as_mutants(e, steps=None):
    """식 e 의 as 노드마다 그 안의 수 리터럴 하나를 올리거나 내린 변이 [(대상, 바꾼 것, 새 식)](결정 132). 바꾸는 양은
    1 이고, 그 as 의 값을 step 이 1 보다 큰 타입에 담으면 값에 더하거나 빼기만 하는 리터럴은 그 step 이다(결정 187.
    steps 는 as 노드의 id 마다 step). 안에 리터럴이 없는 as(단위만 바꿔 붙임)는 그 값 전체에 그 양을 더하거나 뺀다."""
    sites = [n for n in walk(e) if n[0] == "as"]
    out = []
    for i, site in enumerate(sites):
        nums = [n for n in walk(site[1]) if n[0] == "num"]
        nth = f" {i + 1}번째" if len(sites) > 1 else ""
        size = (steps or {}).get(id(site), 1)
        added = added_nums(site[1]) if size > 1 else set()
        if not nums:
            for op in ("+", "-"):
                def shift(n, op=op):
                    return ("as", ("bin", op, n[1], ("num", size)), n[2])
                out.append((f"'as {site[2]}'{nth}", f"값 → 값 {op} {size}", replace_nth(e, "as", i, shift)))
        for j, num in enumerate(nums):
            d = size if id(num) in added else 1
            for delta in (d, -d):
                def bump(n, j=j, delta=delta):
                    return ("as", replace_nth(n[1], "num", j, lambda x: ("num", x[1] + delta)), n[2])
                out.append((f"'as {site[2]}'{nth}", f"{num[1]} → {num[1] + delta}", replace_nth(e, "as", i, bump)))
    return out


def statement_mutants(vocab, feat):
    """always 문장, within 문장의 조건, examples 의 expect 에 쓴 세 구문의 변이(C-05), either 의 변이(2단계의 마), as 의
    변이(C-37 나)."""
    out = []
    places = [("always", "invariants", "expr"), ("within", "within", "expr"), ("examples", "examples", "expect")]
    for sec, attr, key in places:
        for si, stmt in enumerate(getattr(feat, attr)):
            for target, change, new in as_mutants(stmt[key]):
                f2 = copy.deepcopy(feat)
                getattr(f2, attr)[si][key] = new
                out.append((f"{sec} {stmt['id']} 의 {target}", change, vocab, f2, "as", stmt["id"]))
            for tag, changes in CONSTRUCT_MUTATIONS.items():
                sites = [n for n in walk(stmt[key]) if n[0] == tag]
                for i, site in enumerate(sites):
                    nth = f" {i + 1}번째" if len(sites) > 1 else ""
                    target = f"{sec} {stmt['id']} 의 '{CONSTRUCT_WORDS[tag]}'{nth}"
                    for change, op, fn in changes:
                        f2 = copy.deepcopy(feat)
                        getattr(f2, attr)[si][key] = replace_nth(stmt[key], tag, i, fn)
                        out.append((target, change, vocab, f2, op, stmt["id"]))
    return out


def row_spots(r):
    """표의 행에서 as 를 찾는 식의 자리: when, does 의 양, 내보내는 값(이 차례로. as_sites 와 행의 as 변이가 함께 쓴다)."""
    spots = [("guard",)] if r.get("guard") is not None else []
    spots += [("does", k) for k in range(len(r.get("does", [])))]
    spots += [("send", si, ai) for si, snd in enumerate(r.get("sends", [])) for ai in range(len(snd["args"]))]
    return spots


def spot_expr(r, sp):
    if sp[0] == "guard":
        return r["guard"]
    if sp[0] == "does":
        return r["does"][sp[1]]["amount"]
    return r["sends"][sp[1]]["args"][sp[2]]["expr"]


def word_values(vocab, u, r):
    """행 r 의 becomes 갱신 u 가 열거·예·아니오 필드에 값의 이름을 담으면 그 타입의 다른 값들(결정 183. 적은 차례). 아니면
    빈 목록. 새 값이 경로나 받은 값이면 만들지 않는다(가장 좁은 꼴). 받은 값은 값의 이름과 같은 이름이어도 받은 값이다
    (행에서 묶인 이름이 먼저. numeric.Units.bare_enum 과 같음). 그래서 바꿔 넣을 값도 행에서 묶인 이름과 같으면 뺀다
    (맨 이름으로 넣으면 받은 값을 담게 된다)."""
    from .numeric import value_env
    from .table import word_field
    key = (vocab.subject, u["field"])
    if u["op"] != "=" or u["foreach"] or not word_field(vocab, *key):
        return []
    vals = ["yes", "no"] if key in vocab.bool_fields else list(Units(vocab, None).field_values(key) or [])
    e = u["amount"]
    env = value_env(vocab, r)
    if not (isinstance(e, tuple) and e[0] == "var" and e[1] in vals) or e[1] in env:
        return []
    return [x for x in vals if x != e[1] and x not in env]


def spot_type(vocab, r, sp):
    """행의 자리 sp 의 값을 담는 수 타입(결정 187): does 는 대상의 그 필드, 내보내는 값은 사건의 그 값의 타입. 조건은 없다."""
    if sp[0] == "does":
        return vocab.types.get(vocab.field_types.get((vocab.subject, r["does"][sp[1]]["field"])))
    if sp[0] == "send":
        return vocab.types.get(r["sends"][sp[1]]["args"][sp[2]].get("type"))
    return None


def put_spot(r, sp, e):
    """행 r 의 자리 sp 에 식 e 를 둔다. 내보내는 값은 args 와 values 가 같은 사전을 함께 쓴다(table.check_send)."""
    if sp[0] == "guard":
        r["guard"] = e
    elif sp[0] == "does":
        r["does"][sp[1]]["amount"] = e
    else:
        r["sends"][sp[1]]["args"][sp[2]]["expr"] = e


def sent_events(feat):
    """기능의 표가 내보내는 사건의 이름(6칸 행의 emits 와 새 꼴의 행의 sends). 효과의 as 는 이 사건의 것만 자리다(결정 184)."""
    out = set()
    for r in feat.rows:
        out.update(name for name, _ in r.get("emits", []))
        out.update(s["event"] for s in r.get("sends", []))
    return out


def sites_in(where, e):
    """식(이나 식의 목록) e 의 as 마다 목록의 항목 {target, unit, mutated}. 이름은 as_mutants 의 것과 같다."""
    sites = [n for n in walk(e) if n[0] == "as"]
    return [{"target": f"{where} 의 'as {n[2]}'" + (f" {i}번째" if len(sites) > 1 else ""), "unit": n[2], "mutated": True}
            for i, n in enumerate(sites, 1)]


def as_sites(vocab, feat):
    """단위를 바꿔 붙인 식(as <단위>)의 자리 [{target, unit, mutated}](결정 132, 170, 171). questions 가 늘 보인다. 정의,
    어휘의 효과, 표의 행(when, does, emits), 문장(always, within 의 조건, expect)의 자리마다 변이를 만든다(결정 171).
    어휘의 효과는 이 기능이 내보내는 사건의 것만 올린다(결정 184. 내보내지 않는 사건의 효과는 이 기능에서 돌지 않는다).
    mutated 는 --json 의 꼴을 지키려고 남긴 칸이고 늘 참이다."""
    out = []
    for nm, d in vocab.defines.items():
        out += sites_in(f"정의 {nm}", d["expr"])
    sent = sent_events(feat)
    for evn, d in vocab.events.items():
        if d.get("effect") and evn in sent:
            out += sites_in(f"사건 {evn} 의 효과", d["effect"]["amount"])
    table = getattr(feat, "table", "lifecycle")
    for r in feat.rows:
        out += sites_in(f"{table} #{r['id']}", [spot_expr(r, sp) for sp in row_spots(r)])
    for sec, attr, key in (("always", "invariants", "expr"), ("within", "within", "expr"),
                           ("examples", "examples", "expect")):
        for stmt in getattr(feat, attr):
            out += sites_in(f"{sec} {stmt['id']}", stmt[key])
    return out


def mutants(vocab, feat):
    """변이의 목록 [(대상, 바꾼 것, 어휘, 기능)]. goethe-playground 가 변이의 수를 세려고 부른다(runner.mutant_count)."""
    return [m[:4] for m in mutants_with_operator(vocab, feat)]


# 1단계의 사(17.2의 할 일 13): 반올림의 방향은 한 자리에 변이 하나로 바꾼다(가장 좁은 꼴. PR의 남은 질문)
ROUND_FLIP = {"down": "up", "up": "down", "half up": "half even", "half even": "half up", "toward zero": "up"}


def shapes(e):
    """식 e 의 반올림과 larger·smaller 의 변이 [(바꾼 것, 새 식)]. 표의 행의 값과, 함수와 결정표의 값(fn_questions)이 쓴다."""
    got = []
    divs = [n for n in walk(e) if n[0] == "div"]
    for i, n in enumerate(divs):
        to = ROUND_FLIP.get(n[3])
        if to:
            nth = f" {i + 1}번째" if len(divs) > 1 else ""
            got.append((f"rounded {n[3]}{nth} → rounded {to}",
                        replace_nth(e, "div", i, lambda x, to=to: x[:3] + (to,) + x[4:])))
    for tag, other in (("larger", "smaller"), ("smaller", "larger")):
        sites = [n for n in walk(e) if n[0] == tag]
        for i, _ in enumerate(sites):
            nth = f" {i + 1}번째" if len(sites) > 1 else ""
            got.append((f"{tag} of{nth} → {other} of",
                        replace_nth(e, tag, i, lambda x, other=other: (other,) + x[1:])))
    return got


def value_mutants(vocab, feat, table, sent):
    """does 의 식과 내보내는 값의 반올림 방향, larger of 와 smaller of 를 맞바꾸는 변이, 그리고 갱신과 어휘의 효과의
    양(increases by, decreases by 뒤의 식)을 담는 타입의 step(1보다 크지 않으면 1)만큼 늘이고 줄이는 변이(17.2의 할 일
    13, 1단계의 사). 효과는 이 기능이 내보내는 사건의 것만 바꾼다(결정 184와 같음)."""
    out = []

    def amounts(e, step):
        return [(f"양 → 양 {op} {step}", ("bin", op, e, ("num", step))) for op in ("+", "-")]
    for ri, r in enumerate(feat.rows):
        for ui, u in enumerate(r.get("does", [])):
            target = f"{table} #{r['id']} 의 does {u['var']}.{u['field']}"
            edits = shapes(u["amount"])
            if u["op"] in ("+", "-"):
                ty = vocab.types.get(vocab.field_types.get((vocab.subject, u["field"])))
                edits += amounts(u["amount"], store_step(ty))
            for change, new in edits:
                f2 = copy.deepcopy(feat)
                f2.rows[ri]["does"][ui]["amount"] = new
                out.append((target, change, vocab, f2, "amount" if change.startswith("양") else "value-shape"))
        for si, snd in enumerate(r.get("sends", [])):
            for ai, a in enumerate(snd["args"]):
                for change, new in shapes(a["expr"]):
                    f2 = copy.deepcopy(feat)
                    f2.rows[ri]["sends"][si]["args"][ai]["expr"] = new
                    name = a.get("name") or str(ai + 1)
                    out.append((f"{table} #{r['id']} 의 emits {snd['event']} 의 {name}", change, vocab, f2,
                                "value-shape"))
    for evn, d in vocab.events.items():
        eff = d.get("effect")
        if not eff or evn not in sent:
            continue
        ty = vocab.types.get(vocab.field_types.get((eff.get("kind"), eff.get("field"))))
        for change, new in shapes(eff["amount"]) + amounts(eff["amount"], store_step(ty)):
            v2 = copy.deepcopy(vocab)
            v2.path = vocab.path
            v2.events[evn]["effect"]["amount"] = new
            out.append((f"사건 {evn} 의 효과", change, v2, feat, "amount" if change.startswith("양") else "value-shape"))
    return out


def boundary_mutants(vocab, feat, table):
    """한 칸의 여러 갈래 사이의 경계를 옮긴 변이(2단계의 마, 17.3 의 할 일 8 과 PR #202 의 넘길 것 6). 갈래가 둘 이상인 칸마다
    만든다. 구문으로 짝을 아는 두 갈래(G 와 not (G) 따위)에도 넣는다(2단계의 바, PR #208 의 남은 질문 1 의 (가)). 조건을 뒤집는
    guard 는 두 갈래의 조건을 통째로 맞바꾸므로 경계의 값 하나를 묻지 않고, 세 갈래 이상이면 스스로 기각된다. 조건 행과 짝인
    impossible 행(결정 263)은 조건 행을 따라 저절로 옮겨진다."""
    from .numeric import value_env
    from .whole import cell_types
    rows = {id(r): i for i, r in enumerate(feat.rows)}
    by = {}
    for r in feat.rows:
        if r["kind"] == "transition" and r["guard"] is not None:
            for c in cells(r):
                by.setdefault(c, []).append(r)
    groups = {}     # 같은 갈래들이 선 칸들
    for c, rs in by.items():
        groups.setdefault(tuple(rows[id(r)] for r in rs), []).append(c)
    out = []
    for ids, where in groups.items():
        rs = [feat.rows[i] for i in ids]
        conds = [r["guard"] for r in rs]
        if len(rs) < 2:
            continue
        # 갈래마다 묶는 받은 값이 다를 수 있다(사건 여럿을 덮는 행은 그 모두가 싣는 값만). 이 칸의 사건은 그 모두를 싣는다
        env = {n: x for r in rs for n, x in value_env(vocab, r).items()}
        for k, s, same in boundary.groups(conds, [env] * len(rs), vocab):       # 이웃한 갈래가 저마다 적은 같은 경계는 변이 하나다
            f2 = copy.deepcopy(feat)
            f2.rows = replace_guards(f2.rows, dict(zip(ids, boundary.moved(conds, k, s, env, vocab))), where)
            f2.cut = boundary.cut(s)
            # 옮긴 조건에 맞는 값이 범위에만 없는 행. 공허해져도 진술이 기각한 것이 아니다(기각은 선언된 전체에도 없을 때)
            types, moved = cell_types(vocab, [e for _, e in where], [st for st, _ in where]), {x["id"] for x in rs}
            f2.moved = moved
            f2.narrow = {r["id"] for r in f2.rows if r["id"] in moved and not boundary.empty(r["guard"], env, vocab, types)}
            more = "" if len(groups) == 1 or all(len(where) == len(cells(rs[j])) for j, _ in same) else (
                " (" + ", ".join(e if st == REST else f"{st}, {e}" for st, e in where) + ")")
            out.append((", ".join(f"{table} #{rs[j]['id']} 의 조건 '{boundary.said(t)}'" for j, t in same) + more,
                        f"{s.change()} (이웃한 갈래도 함께 옮김)", vocab, f2, "boundary"))
    return out


def kept(probs, f2):
    """변이 f2 의 문제들 가운데 진술이 기각한 것. 경계를 옮긴 변이(boundary_mutants)에서 옮긴 행에 맞는 값이 범위에만 없으면
    (narrow) 그 행이 닿지 않는 것은 기각이 아니다. 그 행을 거쳐야 닿는 다른 칸의 행이 닿지 않는 것도 그렇다. 행이 인용한 다른
    단위의 명제가 변이에서 거짓이 된 것(cited-false)도 기각이 아니다. 근거의 글이 틀렸을 뿐 변이의 동작은 멀쩡하므로 묻는다(함수와
    결정표의 questions 가 근거를 변이마다 다시 보지 않는 것과 같다. C-60)."""
    idle = {p["location"]["row"] for p in probs if p["code"] == "vacuous"}
    narrow = getattr(f2, "narrow", set())
    spared = narrow if not idle & narrow else narrow | idle - f2.moved
    return [p for p in probs if p["code"] != "cited-false"
            and (p["code"] != "vacuous" or p["location"]["row"] not in spared)]


def replace_guards(rows, guards, where):
    """번호가 guards 에 있는 행의 조건을 칸들 where 에서만 새 조건으로 바꾼 행 목록. 행이 다른 칸도 덮으면 그 칸은 예전 조건의
    행으로 남긴다(carve 처럼 같은 번호의 행). 새 조건은 이웃한 행의 조건도 읽으므로 그 행들이 묶는 받은 값을 함께 묶는다."""
    out, binds = [], list(dict.fromkeys(n for i in guards for n in rows[i].get("binds", ())))
    for i, r in enumerate(rows):
        if i not in guards:
            out.append(r)
            continue
        rest = [c for c in cells(r) if c not in where]
        new = dict(r, guard=guards[i], guard_text=f"{r['guard_text']} (경계를 옮김)", binds=binds)
        if not rest:
            out.append(new)
            continue
        out += [dict(new, **{"in": [s], "on": [e]}) for s, e in cells(r) if (s, e) in where]
        out += [dict(r, **{"in": [s], "on": [e]}) for s, e in rest]
    return out


def mutants_with_operator(vocab, feat):
    """변이의 목록 [(대상, 바꾼 것, 어휘, 기능, 연산자, 바꾼 문장)]. 바꾼 문장은 C-05 의 연산자만 적고 나머지는 None 이다."""
    out = []
    for nm, d in vocab.defines.items():
        sites = [n for n in walk(d["expr"]) if n[0] == "cmp" and n[1] in FLIP]
        for i, site in enumerate(sites):
            v2 = copy.deepcopy(vocab)
            v2.path = vocab.path
            v2.defines[nm]["expr"] = flip_nth(d["expr"], i)
            out.append((f"정의 {nm} 의 '{site[1]}'", f"{site[1]} → {FLIP[site[1]]}", v2, feat, "flip"))
        # 새 꼴의 as(C-37 나, 결정 132). 정의의 결과는 담는 자리다(결정 187)
        for target, change, new in as_mutants(d["expr"], stored_as(d["expr"], d.get("bounds"))):
            v2 = copy.deepcopy(vocab)
            v2.path = vocab.path
            v2.defines[nm]["expr"] = new
            out.append((f"정의 {nm} 의 {target}", change, v2, feat, "as"))
    table = getattr(feat, "table", "lifecycle")
    for ri, r in enumerate(feat.rows):
        for ei, (name, per) in enumerate(r["emits"]):
            f2 = copy.deepcopy(feat)
            del f2.rows[ri]["emits"][ei]
            out.append((f"{table} #{r['id']} 의 emits {name}", f"{name} 을(를) 내보내지 않음", vocab, f2, "emit"))
        for ei, snd in enumerate(r.get("sends", [])):      # 새 꼴의 행(C-37 라)
            f2 = copy.deepcopy(feat)
            del f2.rows[ri]["sends"][ei]
            name = snd["event"]
            out.append((f"{table} #{r['id']} 의 emits {name}", f"{name} 을(를) 내보내지 않음", vocab, f2, "emit"))
    # 새 꼴의 행의 does(C-37 라, 결정 172): 갱신 하나를 지우고, increases by 와 decreases by 를 맞바꾼다. for every 의
    # 갱신은 하나로 센다. 수 필드의 becomes 는 지우는 변이만 만든다(열거·예·아니오 필드는 아래의 value 도, 결정 183)
    words = {"+": "increases by", "-": "decreases by"}
    for ri, r in enumerate(feat.rows):
        for ui, u in enumerate(r.get("does", [])):
            target = f"{table} #{r['id']} 의 does {u['var']}.{u['field']}"
            f2 = copy.deepcopy(feat)
            del f2.rows[ri]["does"][ui]
            out.append((target, f"{u['var']}.{u['field']} 을(를) 바꾸지 않음", vocab, f2, "update"))
            if u["op"] in words:
                other = "-" if u["op"] == "+" else "+"
                f2 = copy.deepcopy(feat)
                f2.rows[ri]["does"][ui]["op"] = other
                out.append((target, f"{words[u['op']]} → {words[other]}", vocab, f2, "sign"))
            # 열거·예·아니오 필드의 becomes 는 그 타입의 다른 값으로 바꾼다(결정 183). 새 값이 값의 이름일 때만 만든다
            for other in word_values(vocab, u, r):
                f2 = copy.deepcopy(feat)
                f2.rows[ri]["does"][ui]["amount"] = ("var", other)
                f2.rows[ri]["does"][ui]["text"] = f"{u['var']}.{u['field']} becomes {other}"
                out.append((target, f"{u['amount'][1]} → {other}", vocab, f2, "value"))
    # 어휘의 효과와 표의 행의 as(결정 171). 행의 식은 as_sites 와 같은 차례의 한 목록으로 보고 같은 이름을 붙인다.
    # 효과는 이 기능이 내보내는 사건의 것만 바꾼다(결정 184)
    sent = sent_events(feat)
    for evn, d in vocab.events.items():
        if d.get("effect") and evn in sent:
            eff = d["effect"]
            ty = vocab.types.get(vocab.field_types.get((eff.get("kind"), eff.get("field"))))
            for target, change, new in as_mutants(eff["amount"], stored_as(eff["amount"], ty)):
                v2 = copy.deepcopy(vocab)
                v2.path = vocab.path
                v2.events[evn]["effect"]["amount"] = new
                out.append((f"사건 {evn} 의 효과 의 {target}", change, v2, feat, "as"))
    for ri, r in enumerate(feat.rows):
        spots = row_spots(r)
        steps = {}
        for sp in spots:
            steps.update(stored_as(spot_expr(r, sp), spot_type(vocab, r, sp)))
        for target, change, new in as_mutants([spot_expr(r, sp) for sp in spots], steps):
            f2 = copy.deepcopy(feat)
            for sp, e in zip(spots, new):
                put_spot(f2.rows[ri], sp, e)
            out.append((f"{table} #{r['id']} 의 {target}", change, vocab, f2, "as"))
    out += value_mutants(vocab, feat, table, sent)
    # C-20 비교(발견 6): 다음 상태, 조건, 칸 종류
    for ri, r in enumerate(feat.rows):
        if r["kind"] != "transition":
            continue
        for s in vocab.states:
            if s != r["next"]:
                f2 = copy.deepcopy(feat)
                f2.rows[ri]["next"] = s
                out.append((f"{table} #{r['id']} 의 다음 상태", f"{r['next']} → {s}", vocab, f2, "next"))
    seen = set()
    for r in feat.rows:
        if r["kind"] != "transition" or r["guard"] is None:
            continue
        # 칸을 함께 쓰는 조건 행들을 사슬 끝까지 모은다(A 가 E1, E2 를, B 가 E1 을, C 가 E2 를 나눠 가지면 셋 모두)
        guarded = [j for j, x in enumerate(feat.rows) if x["kind"] == "transition" and x["guard"] is not None]
        mine, group = set(cells(r)), set()
        grew = True
        while grew:
            grew = False
            for j in guarded:
                if j not in group and mine & set(cells(feat.rows[j])):
                    group.add(j)
                    mine |= set(cells(feat.rows[j]))
                    grew = True
        group = sorted(group)
        if tuple(group) in seen:
            continue
        seen.add(tuple(group))
        f2 = copy.deepcopy(feat)
        for j in group:
            f2.rows[j]["guard"] = ("not", f2.rows[j]["guard"])
            f2.rows[j]["guard_text"] = f"not ({f2.rows[j]['guard_text']})"
        ids = ", ".join("#" + feat.rows[j]["id"] for j in group)
        out.append((f"{table} {ids} 의 조건", "조건을 뒤집음", vocab, f2, "guard"))
    out += boundary_mutants(vocab, feat, table)
    done = []
    for r in feat.rows:
        if r["kind"] not in ("transition", "handled"):
            continue
        for cell in cells(r):
            if cell in done:
                continue
            done.append(cell)
            f2 = copy.deepcopy(feat)
            f2.rows, first = carve(f2.rows, cell)
            # reactions 표의 칸은 받는 사건 하나다(상태 자리 REST 는 적지 않는다)
            where = cell[1] if cell[0] == REST else f"{cell[0]}, {cell[1]}"
            out.append((f"{table} #{first['id']} 의 칸 {where}", "무시(ignored)로 바꿈", vocab, f2, "ignore"))
    out = [m + (None,) for m in out]
    return out + statement_mutants(vocab, feat)


# 변이 하나를 기각할 때까지 탐색하는 상태의 수. 이 안에서 문제가 드러난 변이는 탐색을 끝내지 않고 기각한다.
# 드러나지 않았으면 상한(--max-states)까지 다시 탐색한다. 다음 상태를 바꾼 변이가 상태를 크게 늘리기 때문이다.
MUTANT_BUDGET = 5000


def judge(m2, max_states):
    """변이 모델 m2 를 탐색해 (문제 목록, 탐색을 끝냈는지) 를 돌려준다. 끝내지 못했어도 그때까지 드러난 문제는 기각의 근거다(닿은
    상태에서 난 것이다. 닿지 않은 것을 말하는 공허함은 끝낸 탐색만 낸다). 상한에 걸렸고 드러난 문제가 없으면 ([], False) 이고,
    기각하는 문장이 더 있는지 모른다(18-2 의 답, C-66. 예전에는 GoetheError(truncated) 로 명령이 멈췄다)."""
    probs = []
    for limit in dict.fromkeys((min(MUTANT_BUDGET, max_states), max_states)):
        rep = explore(m2, limit)
        probs = exploration_problems(m2, rep, notes=False)      # 기각한 문장만 쓰므로 포화의 알림은 짓지 않는다(C-50)
        if not rep["truncated"] and not rep["unwalked"]:
            return probs, True
        # 다시 들어온 상태의 기한만 다 보지 못했으면(결정 479) 탐색은 끝났으므로 인용한 명제의 거짓은 그대로 기각의 근거다
        probs = [p for p in probs if p["code"] != "truncated" and (p["code"] != "cited-false" or not rep["truncated"])]
        if probs:
            break
    return probs, False


def compared(base, m2, max_states, cuts, recordable=False):
    """원본과 변이의 동작이 갈리는 (걸음 또는 None, 끝까지 견주었는지). 상한에 걸리면 (None, False) 이다(18-2 의 답, C-66)."""
    try:
        return distinguish(base, m2, max_states=max_states, cuts=cuts, recordable=recordable), True
    except GoetheError as e:
        if e.diagnostics[0].code != "truncated":
            raise
        return None, False


def values_only(m1, m2, r1, r2):
    """갈리는 걸음의 두 결과가 내보낸 사건에 실은 것만 다르면 그 까닭의 글, 아니면 None. expect 는 상태와 필드, 사건의 횟수만
    읽으므로 그런 답은 예시로 남길 수 없다(평가 반복 18바퀴의 오류 9 의 출력 쪽, C-66). 사건이 실은 값(NV)이 다르면 그 값을 내는 식을
    함수로 옮겨 그 함수의 예시로 남길 수 있다. 엔티티 인자만 다르면 함수의 결과가 될 수 없으므로 그 말은 적지 않는다."""
    def heads(em):
        return Counter(x[:2] for x in em)       # (사건, 인스턴스). 횟수는 이것마다 센다

    def values(em):
        return Counter(x[:2] + tuple(y for y in x[2:] if isinstance(y, NV)) for x in em)
    if r1.kind not in HANDLED_HERE or r2.kind not in HANDLED_HERE or Counter(r1.em) == Counter(r2.em):
        return None
    if heads(r1.em) != heads(r2.em) or not same_seen(m1, m2)(r1.st, r2.st):
        return None
    return part("open-question", "entities-only" if values(r1.em) == values(r2.em) else "values-only")


def unkept(m1, m2, hit):
    """갈리는 시나리오 hit 의 답을 예시로 남길 수 없으면 그 까닭의 글, 아니면 None. 두 선택지가 내보낸 사건에 실은 것만 다르거나(values_only),
    지금 진술 m1 이 그 시나리오의 어느 걸음에 답하지 않는 것이다(결정 486의 5). 답이 없는 걸음이 든 예시는 check 의 충돌이라 진술을 고치기 전에는
    남길 수 없다. 탐색은 가정을 깬 걸음을 넣지 않으므로 check 를 통과한 진술에도 거기에는 답이 없을 수 있다."""
    tr, a, _b, r1, r2, _o = hit
    note = values_only(m1, m2, r1, r2)
    if note:
        return note
    if unanswered(m1, a, tr[-1], len(tr), r1):
        return part("open-question", "unanswered")
    early = example_steps(m1, tr[:-1])[1]       # 두 진술이 모두 답하지 않아 갈리지 않고 지나온 걸음
    return part("open-question", "unanswered-before", k=min(early)) if early else None


# ───────────────────────── 두 진술의 구별 ─────────────────────────

def both_inputs(m1, m2, evn):
    """두 모델에 함께 넣는 받은 사건 evn 의 값의 조합. 두 표가 읽는 값을 합치고, 값의 선언과 열거는 그 값을 선언한 모델의
    것을 쓴다. 새 판에서만 선언하고 읽는 값도 새 판에 넘긴다(독립 검토 5. 예전에는 옛 판의 선언으로만 조합을 만들어 새 판이
    '알 수 없는 이름'으로 멈췄다)."""
    xs = m1.inputs(evn, m2.reads.get(evn, ()))
    have = {n for c in xs for n, _ in c}
    extra = sorted({tuple(p for p in c if p[0] not in have) for c in m2.inputs(evn, m1.reads.get(evn, ()))})
    if extra == [()]:
        return xs
    return [c + e for c in xs for e in extra]


def same_seen(m1, m2):
    """두 모델의 상태 (a, b) 에서 관찰이 같은지 보는 함수. 관찰하는 자리(인스턴스와 바뀌는 필드)가 같으면 상태의 앞 두 칸을 바로
    견준다(Model.observe 의 같음과 같다. 걸음마다 관찰의 사전을 짓지 않는다, C-62). 한쪽 진술만 바꾸는 필드는 다른 쪽에서
    바뀌지 않으므로, 자리가 없는 쪽의 값은 처음 값(범위에 적힌 값)이다(평가 반복 17바퀴의 오류 2, C-63. 예전에는 관찰의 열쇠가
    달라 모든 걸음이 차이였다)."""
    if m1.order_ids == m2.order_ids and m1.dyn == m2.dyn:
        return lambda a, b: a[:2] == b[:2]
    s1, s2 = m1.initial()[1], m2.initial()[1]
    places = [(m1.didx.get(d), m2.didx.get(d)) for d in dict.fromkeys(m1.dyn + m2.dyn)]
    pairs = [(j, k) for j, k in places if j is not None and k is not None]
    only1, only2 = [j for j, k in places if k is None], [k for j, k in places if j is None]

    def same(a, b):
        return ({o: m1.ostate(a, o) for o in m1.order_ids} == {o: m2.ostate(b, o) for o in m2.order_ids}
                and all(a[1][j] == b[1][k] for j, k in pairs)
                and all(a[1][j] == s1[j] for j in only1) and all(b[1][k] == s2[k] for k in only2))
    return same


def same_sent(m1, m2):
    """두 모델의 걸음이 내보낸 사건들이 같은지 보는 함수. 한 걸음이 낸 사건들의 차례에는 뜻이 없다(결정 341). 두 어휘가 사건의 인자를 다르게
    선언했으면 인자를 자리가 아니라 이름으로 견준다(결정 483, 48-1. 예전에는 선언의 차례만 바꿔도 걸음마다 차이였고, 그 너머의 진짜 차이를
    보지 않았다)."""
    both = set(m1.vocab.events) & set(m2.vocab.events)

    def declared(m):
        return {e: (sent_places(m.vocab, e), [x["name"] for x in m.vocab.events[e]["values"]]) for e in both}

    def by_name(m):
        """내보낸 사건 하나(Model.step_new 가 내는 꼴)에서 선언의 차례를 지운 꼴로 바꾸는 함수."""
        places = {e: sent_places(m.vocab, e) for e in both}

        def named(x):
            ents = tuple(y for y in x[2:] if not isinstance(y, NV))
            names = places.get(x[0], ())        # if broken 의 사건처럼 대상만 낸 것은 붙일 것이 없다
            return (x[:2], tuple(sorted(zip(names, ents), key=lambda p: p[0])) if len(names) == len(ents) else ents,
                    tuple(sorted((y for y in x[2:] if isinstance(y, NV)), key=lambda y: y.name)))
        return named
    if (m1.vocab.grammar, m2.vocab.grammar) != (2, 2) or m1.vocab.events is m2.vocab.events or declared(m1) == declared(m2):
        return lambda a, b: a == b or Counter(a) == Counter(b)
    n1, n2 = by_name(m1), by_name(m2)
    return lambda a, b: Counter(map(n1, a)) == Counter(map(n2, b))


# 표가 처리한 걸음의 끝. ignored 는 갱신과 내보냄이 비고 상태가 그대로인 전이다(제안 문서 8절의 "처리하지 않는 끝")
HANDLED_HERE = ("transition", "ignored")


def distinguish(m1, m2, collect_all=False, max_states=MAX_STATES, cuts=None, recordable=False):
    """두 모델의 동작이 갈리는 가장 짧은 시나리오를 찾는다. cuts 를 주면 범위의 끝에서 끊은 걸음의 수를
    cuts[0] 에 더한다(1단계의 사, PR #169의 남은 질문 (5)의 11).

    동작은 다음 상태, 바뀌는 필드의 값, 내보낸 사건이다. 아무 일도 하지 않는 전이와 ignored 는 같은 동작이다(평가 반복 17바퀴의
    오류 4, C-63. 예전에는 행의 끝의 종류까지 견주어 동작이 같은 시나리오로 물었다). 버린 걸음(broken)과 impossible 행에 닿은
    걸음처럼 그 밖의 끝은 여전히 가른다. recordable 을 주면 답을 예시로 남길 수 있는 시나리오만 찾는다. 내보낸 사건에 실은 것만
    갈리는 걸음은 지나가고(C-66), m1 이 답하지 않는 걸음은 그 뒤로도 나아가지 않는다(결정 486의 5. 그 걸음이 든 예시는 모두 충돌이다)."""
    start = (m1.initial(), m2.initial())
    parent, q, found = {start: None}, deque([start]), {}
    cases = {}
    seen_alike, sent_alike = same_seen(m1, m2), same_sent(m1, m2)

    def inputs(evn):
        """받은 사건 evn 의 값의 조합마다 (조합, m1 의 표가 읽는 값, m2 의 표가 읽는 값). 상태와 무관해 한 번만 셈한다(C-62)."""
        got = cases.get(evn)
        if got is None:
            got = cases[evn] = [(x, m1.own(evn, x), m2.own(evn, x)) for x in both_inputs(m1, m2, evn)]
        return got

    def trace(p):
        out = []
        while parent[p] is not None:
            pp, e, o, args = parent[p]
            out.append(step_of(e, o, args))
            p = pp
        return out[::-1]

    while q:
        pair = q.popleft()
        a, b = pair
        for o in m1.order_ids:
            # 두 표가 읽는 받은 사건의 값을 합친 조합마다 넣는다(C-37 라). 모델마다 제 표가 읽는 값만 받는다
            for evn, (args, own1, own2) in ((e, x) for e in m1.f.received for x in inputs(e)):
                # 가정을 깨는 사건도 넣는다. if broken 의 동작과 가정 자체의 변경이 여기서 갈린다.
                r1, r2 = safe_step(m1, a, evn, o, own1), safe_step(m2, b, evn, o, own2)
                if recordable and unanswered(m1, a, step_of(evn, o, args), 0, r1):
                    continue
                # 둘 다 다른 기능에 넘긴 걸음(handled by)은 그 걸음이 내는 if broken 의 경보만 견주고, 넘긴 뒤로는 나아가지 않는다.
                # 예전에는 경보도 견주지 않아 경보만 다른 두 진술을 "동작의 차이: 없음"이라 적었다(C-67)
                handed = r1.kind == "handled" and r2.kind == "handled"
                same = ((r1.kind == r2.kind or r1.kind in HANDLED_HERE and r2.kind in HANDLED_HERE)
                        and sent_alike(r1.em, r2.em) and (handed or seen_alike(r1.st, r2.st)))
                if not same and not (recordable and values_only(m1, m2, r1, r2)):
                    hit = (trace(pair) + [step_of(evn, o, args)], a, b, r1, r2, o)
                    if not collect_all:
                        return hit
                    which = tuple(r.info if r.kind == "broken" else None for r in (r1, r2))
                    found.setdefault((r1.row, r2.row, r1.kind, r2.kind, which), hit)
                    continue
                if handed:
                    continue
                nxt = (r1.st, r2.st)
                if m1.beyond(r1.st) or m2.beyond(r2.st):
                    if cuts is not None:
                        cuts[0] += 1
                    continue        # 범위의 끝: explore 처럼 bound 를 넘는 상태로는 나아가지 않는다(결정 138)
                if nxt not in parent:
                    if len(parent) >= max_states:   # 끝내지 못한 비교로 "차이 없음"이라 할 수 없다
                        raise GoetheError("truncated", limit=max_states)
                    parent[nxt] = (pair, evn, o, args)
                    q.append(nxt)
    return list(found.values()) if collect_all else None


# ───────────────────────── 명령: questions ─────────────────────────

def refuting(m2, f2, hit):
    """변이의 모형 m2 를 물리친 예시들의 번호. hit 은 그 변이를 물을 시나리오다(없으면 None). 그 마지막 걸음에 변이의 답이 없으면 그 시나리오를
    적은 예시가 답이다(explore.refutes)."""
    silent = hit[0] if hit and unanswered(m2, hit[2], hit[0][-1], len(hit[0]), hit[4]) else None
    return [ex["id"] for ex in f2.examples if refutes(m2, ex, silent)]


def does_fields(other, r_other, r_mine):
    """같은 새 꼴의 행이 걸었으면 다른 쪽 모델의 그 행의 does 가 바꾸는 필드들. 갱신을 지운 변이와 원본의 두 줄에 그 필드를
    함께 보인다(결정 172. 지운 쪽은 'credit 500 → 500')."""
    if r_other.kind != "transition" or r_mine.kind != "transition" or r_other.row != r_mine.row:
        return ()
    t = other.by_id.get(r_other.row)
    if t is None or getattr(t, "form", 1) != 2:
        return ()
    return tuple(u.field for u in t.updates if u.via is None)


def instance_text(world, subject, o):
    """질문의 시나리오 옆에 붙이는 인스턴스의 범위 내용."""
    rec = world.ents[subject][o]
    parts = [f"{a} x {b}" for a, b in rec["items"]] + [f"{k} {v}" for k, v in rec["fields"].items()]
    if rec["items"] or not rec["fields"]:
        return f"{o} 의 주문 내용: {', '.join(parts)}"   # 주문 접수의 예전 문구
    return f"{o}: {', '.join(parts)}"


def run_questions(args, progress=None):
    """progress 를 주면 변이 하나를 끝낼 때마다 {command, done, total, target, change} 로 부른다(G7).
    goethe.run(argv, progress=…) 가 넘긴다. 명령줄은 넘기지 않으므로 CLI 의 표면은 그대로다. 함수와 결정표 파일이면
    fn_questions 가 맡는다(2단계의 마)."""
    if is_unit(args.feature):
        from .fn_questions import run_unit_questions
        return run_unit_questions(args, progress)
    res = new("questions")
    try:
        vocab, feat, world, ws = load(args.feature, args.world)
        warn(res, ws)
        check_world_stocks(world, vocab, feat)
        check_example_orders(feat, world)
    except GoetheError as e:
        return failed(res, e)
    memo = {}   # 변이들이 나눠 쓰는 식의 참거짓과 걸음(Model.truth, Model.step)
    base = Model(vocab, feat, world, memo=memo)
    # 변이를 돌기 전에 원본 모형에서 예시를 돌린다(평가 반복 4바퀴의 오류 3). 원본에서 이미 거짓이거나 평가되지 않는
    # 예시는 변이마다 거짓이라 "이미 답한" 근거로 세어져, 질문 0개와 종료 코드 0 을 냈다. check 와 같은 충돌 진단으로 끝낸다
    fpath = rel(feat.path)
    conflicts, cited = [], []
    try:
        for ex in feat.examples:
            why = []
            if not run_example(base, ex, where={"file": fpath, "role": "feature"}, cited=cited, why=why):
                conflicts.append(add(res, conflict(ex, {"file": fpath, "role": "feature", "line": ex.get("line")}, why)))
    except GoetheError as e:
        return failed(res, e)
    if conflicts:
        res.update(feature=feat.name, conflicts=conflicts)
        return finish(res, 1)
    # 닫힘 검사나 탐색을 통과하지 못하는 원본에서도 변이를 만들지 않는다(평가 반복 16바퀴의 오류 1, C-61. 함수의 questions 와
    # 기능의 test 와 같은 앞 검사). 원본의 문제가 변이마다 그대로 남아 모두 기각으로 세어지고, 질문 0개와 종료 코드 0 을 냈다
    try:
        wrong = list(closure(feat, vocab, world=world))
        wrong += exploration_problems(base, explore(base, args.max_states)) + cited
    except GoetheError as e:
        return failed(res, e)
    # 원본의 탐색이 상한에 걸리기만 했으면 진술이 틀린 것이 아니다. 예전처럼 아래에서 truncated(종료 코드 2)로 멈춘다
    cut = bool(wrong) and all(d["code"] == "truncated" for d in wrong)
    if wrong and not cut:
        res["feature"] = feat.name
        res["refusal"] = add(res, diag("spec-not-checked", {"file": fpath, "role": "feature"}))
        res["problems"] = [add(res, d) for d in wrong]
        return finish(res, 1)
    tracked = base.tracked
    ms = mutants_with_operator(vocab, feat)
    res.update(feature=feat.name, mutants=len(ms))
    sites = as_sites(vocab, feat)
    if sites:       # 단위를 바꿔 붙인 식이 없으면 지금 출력 그대로다
        res["as_sites"] = sites
    if cut:
        return failed(res, GoetheError("truncated", {"file": rel(world.path), "role": "world"}, **wrong[0]["params"]))
    auto, same, answered, open_q, unfinished = [], [], [], [], []
    unjudged = []       # 탐색을 끝내지 못했고 기각한 문장도 드러나지 않은 변이마다 바꾼 문장(own)
    early = []          # 문제가 드러난 뒤 탐색을 끝내지 않은 변이마다 바꾼 문장
    stated_ids = [i["id"] for i in feat.invariants] + [w["id"] for w in feat.within]
    kills = {sid: 0 for sid in stated_ids}

    def done(n, target, change):
        if progress is not None:
            progress({"command": "questions", "done": n, "total": len(ms), "target": target, "change": change})

    cuts = [0]      # 변이와 견주다가 범위의 끝에서 끊은 걸음의 수(1단계의 사)
    try:
        for n, (target, change, v2, f2, op, own) in enumerate(ms, 1):
            if len(memo) > MEMO_MAX:
                memo.clear()
            m2 = Model(v2, f2, world, extra_tracked=tracked, memo=memo)
            probs, whole = judge(m2, args.max_states)
            probs = kept(probs, f2)
            if probs:
                # timer-exit 의 who 는 기한들을 쉼표로 이은 글이다
                who = sorted({w for p in probs for w in p["who"].split(", ")})
                stated = [w for w in who if not w.startswith(("lifecycle", "reactions"))]   # 불변식과 기한을 먼저 보인다
                for w in who:
                    if w in kills and w != own:   # 바꾼 문장 스스로의 기각은 세지 않는다(C-05)
                        kills[w] += 1
                x = {"target": target, "change": change, "operator": op, "by": stated or who}
                if not whole:
                    x["partial"] = True   # 문제가 드러난 뒤 탐색을 끝내지 않았다. 기각한 문장이 더 있을 수 있다
                    early.append(own)
                auto.append(x)
                done(n, target, change)
                continue
            # 예시는 변이의 것으로 돌린다. 바꾼 것이 expect 이면 그 예시가 바뀐 채로 돈다(C-05). 그 밖의 변이는 예시가 같다.
            hit, ended = compared(base, m2, args.max_states, cuts)
            killers, note = refuting(m2, f2, hit), None
            if hit and not killers:
                note = unkept(base, m2, hit)
                if note:        # 답을 예시로 남길 수 있는 다른 시나리오가 있으면 그것으로 묻는다(C-66 의 독립 검토). 그것에 답한 예시도 답이다
                    other, _ = compared(base, m2, args.max_states, None, recordable=True)
                    if other:
                        hit, note = other, None
                        killers = refuting(m2, f2, hit)
            if not whole:
                unjudged.append(own)
            if killers:
                answered.append({"target": target, "change": change, "operator": op, "examples": killers})
            elif hit:
                open_q.append((target, change, op, hit, m2, note))
            elif ended:         # 끝까지 견주어 갈리지 않았으면 변이의 탐색이 상한에 걸렸어도 구별되지 않는 변이다
                same.append({"target": target, "change": change, "operator": op})
            # 변이 하나가 상한에 걸리면 그 변이만 따로 알린다. 갈리는 시나리오를 찾았으면 묻기도 한다(18-2 의 답, C-66)
            if not killers and (hit and not whole or not hit and not ended):
                unfinished.append({"target": target, "change": change, "operator": op, "asked": bool(hit)})
            done(n, target, change)
    except GoetheError as e:
        return failed(res, e)
    res["excluded"], res["indistinguishable"], res["answered"], res["open"] = auto, same, answered, []
    res["scope_edges"] = cuts[0]
    if cuts[0]:
        add(res, diag("scope-edge-compare", {"file": rel(world.path), "role": "world"}, count=cuts[0],
                      what=part("scope-edge-compare", "questions")))
    fpath = rel(feat.path)
    line = {s["id"]: s.get("line") for s in feat.invariants + feat.within}
    section = {s["id"]: sec for sec, ss in (("always", feat.invariants), ("within", feat.within)) for s in ss}
    res["inactive"] = []
    # 그 문장을 바꾼 변이(C-05)는 그 문장이 기각할 수 있는 변이로 세지 않는다. 수에서도 뺀다
    own_count = Counter(m[5] for m in ms if m[5] is not None)
    for sid in stated_ids:
        # 탐색을 끝내지 않은 변이는 그 문장이 기각하는지 모르므로 세지 않는다(C-66). 그런 변이뿐이면 비활성이라 하지 않는다
        unknown = sum(1 for own in unjudged + early if own is None or own != sid)
        n = len(ms) - own_count[sid] - unknown
        if kills[sid] == 0 and (n or not unknown):
            res["inactive"].append(add(res, diag(
                "statement-inactive", {"file": fpath, "role": "feature", "section": section[sid], "statement": sid,
                                       "line": line[sid]}, who=sid, id=sid, n=n)))
    if unfinished:
        for x in unfinished:
            add(res, diag("mutant-unfinished", {"file": rel(world.path), "role": "world"}, limit=args.max_states,
                          target=x["target"], change=x["change"], **({"form": "asked"} if x["asked"] else {})))
        res["unfinished"] = unfinished
    if unjudged:
        res["unjudged"] = len(unjudged)
    asked, traces = [], {}
    for target, change, op, hit, m2, note in open_q:
        tr, a, b, r1, r2, o = hit
        q = {"n": 0, "target": target, "change": change, "operator": op, "trace": trace_json(tr), "order": o,
             "lines": ", ".join(f"{s} x {q}" for s, q in world.orders[o]),
             "current": describe(base, a, r1, o, also=does_fields(m2, r2, r1)),
             "mutant": describe(m2, b, r2, o, also=does_fields(base, r1, r2))}
        if note:
            q["recordable"], q["note"] = False, note
        if not world.ents[base.subject][o]["items"] and world.ents[base.subject][o]["fields"]:
            q["instance"] = instance_text(world, base.subject, o)   # 주문 내용이 아닌 범위의 필드(C-06)
        traces[repr(q["trace"])] = tr
        asked.append((getattr(m2.f, "cut", None), (repr(tr), o, q["current"], q["mutant"]), target, q))
    for n, q in enumerate(boundary.together(asked), 1):
        q["n"] = n
        q["diagnostic"] = add(res, diag("open-question", {"file": fpath, "role": "feature"}, trace=traces[repr(q["trace"])],
                                        target=q["target"], change=q["change"]))
        res["open"].append(q)
    return finish(res, 0)


def print_as_sites(res):
    """단위를 바꿔 붙인 식의 목록(결정 170: 단위를 바꾸는 곳은 사람이 판정할 자리라 늘 보인다). 함수와 결정표도 쓴다(결정 437)."""
    if res.get("as_sites"):
        print(f"단위를 바꿔 붙인 식 {len(res['as_sites'])}개  (사람이 판정할 자리. 자리마다 변이를 만듭니다)")
        for x in res["as_sites"]:
            print(f"  - {x['target']}")
        print()


def print_questions(res):
    if "unit" in res:       # 함수와 결정표(2단계의 마)
        from .fn_questions import print_unit_questions
        return print_unit_questions(res)
    if res.get("conflicts"):    # 원본에서 어긋나는 예시(평가 반복 4바퀴의 오류 3). check 의 [4/4] 와 같은 줄로 알린다
        print(f"기능 {res['feature']}: 원본 진술에서 어긋나는 예시가 있어 변이를 만들지 않았습니다.\n")
        print("예시 (사람이 답한 판별 질문)")
        for d in res["conflicts"]:
            print(f"  {d['label']}  {d['message']}")
        print("\n결과: 실패. 위 오류를 해결해야 합니다.")
        return
    if res.get("refusal"):      # check 를 통과하지 못하는 원본(평가 반복 16바퀴의 오류 1). 문제는 check 와 같은 줄로 알린다
        print(f"기능 {res['feature']}: {res['refusal']['message']}\n")
        for d in res["problems"]:
            who = f"[{d['who']}] " if d["who"] else ""
            print(f"  {d['label']}  {who}{d['message']}")
            if d["trace"] is not None:
                print(f"        시나리오: {fmt_trace(d['trace'])}")
        print("\n결과: 실패. 위 오류를 해결해야 합니다.")
        return
    if "mutants" not in res:
        return
    print(f"기능 {res['feature']}: 진술을 한 군데씩 바꾼 변이 {res['mutants']}개를 만들었습니다.\n")
    print_as_sites(res)
    if "open" not in res:
        return
    auto, answered, open_q = res["excluded"], res["answered"], res["open"]
    print(f"검토되지 않은 문장이 기각한 변이 {len(auto)}개  (사람에게 묻지 않습니다)")
    for x in auto:
        print(f"  - {x['target']}: {x['change']}  ⇒  {', '.join(x['by'])} 위반"
              + ("  (탐색을 일찍 멈춤)" if x.get("partial") else ""))
    if res["inactive"]:
        print(f"\n변이를 하나도 기각하지 못한 문장 {len(res['inactive'])}개  (이 범위에서 비활성)")
        for d in res["inactive"]:
            print(f"  {d['label']}  {d['message']}")
        partial = sum(1 for x in auto if x.get("partial"))
        if partial:
            print(f"  탐색을 일찍 멈춘 변이 {partial}개는 기각한 문장을 일부만 알아 위의 수에서 뺐습니다")
        if res.get("unjudged"):
            print(f"  탐색을 끝내지 못한 변이 {res['unjudged']}개는 기각하는 문장이 있는지 몰라 세지 않았습니다")
    if res.get("unfinished"):       # 18-2 의 답(C-66). 예전에는 변이 하나가 상한에 걸리면 명령이 멈췄다
        print(f"\n탐색을 끝내지 못한 변이 {len(res['unfinished'])}개  (진술이 기각하는지 모릅니다)")
        for d in res["diagnostics"]:
            if d["code"] == "mutant-unfinished":
                print(f"  {d['label']}  {d['message']}")
    if res["indistinguishable"]:
        print(f"\n이 범위에서 원본과 구별되지 않는 변이 {len(res['indistinguishable'])}개  (묻지 않습니다)")
        for x in res["indistinguishable"]:
            print(f"  - {x['target']}: {x['change']}")
    for d in [d for d in res["diagnostics"] if d["code"] == "scope-edge-compare"]:
        print(f"\n  {d['label']}  {d['message']}")
    print(f"\n이미 답한 변이 {len(answered)}개  (examples 가 배제합니다)")
    for x in answered:
        print(f"  - {x['target']}: {x['change']}  ⇒  {', '.join(x['examples'])}")
    print(f"\n사람이 답해야 하는 질문 {len(open_q)}개{boundary.merged_text(open_q)}")
    for q in open_q:
        print(f"\n  질문 {q['n']} / {len(open_q)}     대상: {q['target']}")
        # 범위에 적은 것이 없는 인스턴스(필드도 항목도 없음)는 대괄호를 붙이지 않는다(평가 반복 9바퀴의 오류 6, C-50)
        shown = q.get("instance") or (q["order"] + " 의 주문 내용: " + q["lines"] if q["lines"] else None)
        print(f"    시나리오 : {fmt_trace(q['trace'])}" + (f"      [{shown}]" if shown else ""))
        print(f"    현재 진술: {q['current']}")
        print(f"    변이     : {q['mutant']}      ({q['change']})")
        print("    어느 쪽이 의도입니까?   [현재 진술]   [변이]   [둘 다 아님]")
        if q.get("note"):
            print(f"    {q['note']}")
