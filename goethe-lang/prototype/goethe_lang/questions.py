# -*- coding: utf-8 -*-
"""변이와 판별 질문(명령 questions).

진술을 한 군데씩 바꾼 변이를 만들고, 진술 스스로나 예시가 배제하지 못한 것만 사람에게 묻는다.
변이 연산자는 둘이다: 정의 안 부등호의 엄격성 뒤집기(flip_nth), 행의 emits 항목 하나 지우기.
두 진술의 동작이 갈리는 가장 짧은 시나리오를 찾는 distinguish 도 여기에 있다(diff 도 쓴다).
"""
import copy
from collections import Counter, deque

from .errors import GoetheError
from .explore import MAX_STATES, exploration_problems, explore, run_example
from .fmt import describe, fmt_trace
from .ir import walk
from .lint import check_example_orders, check_world_stocks, load
from .model import Model, safe_step
from .registry import diag
from .result import add, failed, finish, new, warn
from .syntax import rel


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


def mutants(vocab, feat):
    out = []
    for nm, d in vocab.defines.items():
        sites = [n for n in walk(d["expr"]) if n[0] == "cmp" and n[1] in FLIP]
        for i, site in enumerate(sites):
            v2 = copy.deepcopy(vocab)
            v2.path = vocab.path
            v2.defines[nm]["expr"] = flip_nth(d["expr"], i)
            out.append((f"정의 {nm} 의 '{site[1]}'", f"{site[1]} → {FLIP[site[1]]}", v2, feat))
    for ri, r in enumerate(feat.rows):
        for ei, (name, per) in enumerate(r["emits"]):
            f2 = copy.deepcopy(feat)
            del f2.rows[ri]["emits"][ei]
            out.append((f"lifecycle #{r['id']} 의 emits {name}", f"{name} 을(를) 내보내지 않음", vocab, f2))
    return out


# ───────────────────────── 두 진술의 구별 ─────────────────────────

def distinguish(m1, m2, collect_all=False, max_states=MAX_STATES):
    """두 모델의 동작이 갈리는 가장 짧은 시나리오를 찾는다."""
    start = (m1.initial(), m2.initial())
    parent, q, found = {start: None}, deque([start]), {}

    def trace(p):
        out = []
        while parent[p] is not None:
            pp, e, o = parent[p]
            out.append((e, o))
            p = pp
        return out[::-1]

    while q:
        pair = q.popleft()
        a, b = pair
        for o in m1.order_ids:
            for evn in m1.f.received:
                # 가정을 깨는 사건도 넣는다. if broken 의 동작과 가정 자체의 변경이 여기서 갈린다.
                r1, r2 = safe_step(m1, a, evn, o), safe_step(m2, b, evn, o)
                if r1.kind == "handled" and r2.kind == "handled":
                    continue
                same = (r1.kind == r2.kind and Counter(r1.em) == Counter(r2.em)
                        and m1.observe(r1.st) == m2.observe(r2.st))
                if not same:
                    hit = (trace(pair) + [(evn, o)], a, b, r1, r2, o)
                    if not collect_all:
                        return hit
                    which = tuple(r.info if r.kind == "broken" else None for r in (r1, r2))
                    found.setdefault((r1.row, r2.row, r1.kind, r2.kind, which), hit)
                    continue
                nxt = (r1.st, r2.st)
                if nxt not in parent:
                    if len(parent) >= max_states:   # 끝내지 못한 비교로 "차이 없음"이라 할 수 없다
                        raise GoetheError("truncated", limit=max_states)
                    parent[nxt] = (pair, evn, o)
                    q.append(nxt)
    return list(found.values()) if collect_all else None


# ───────────────────────── 명령: questions ─────────────────────────

def instance_text(world, subject, o):
    """질문의 시나리오 옆에 붙이는 인스턴스의 범위 내용."""
    rec = world.ents[subject][o]
    parts = [f"{a} x {b}" for a, b in rec["items"]] + [f"{k} {v}" for k, v in rec["fields"].items()]
    if rec["items"] or not rec["fields"]:
        return f"{o} 의 주문 내용: {', '.join(parts)}"   # 주문 접수의 예전 문구
    return f"{o}: {', '.join(parts)}"


def run_questions(args, progress=None):
    """progress 를 주면 변이 하나를 끝낼 때마다 {command, done, total, target, change} 로 부른다(G7).
    goethe.run(argv, progress=…) 가 넘긴다. 명령줄은 넘기지 않으므로 CLI 의 표면은 그대로다."""
    res = new("questions")
    try:
        vocab, feat, world, ws = load(args.feature, args.world)
        warn(res, ws)
        check_world_stocks(world)
        check_example_orders(feat, world)
    except GoetheError as e:
        return failed(res, e)
    base = Model(vocab, feat, world)
    tracked = base.tracked
    ms = mutants(vocab, feat)
    res.update(feature=feat.name, mutants=len(ms))
    auto, answered, open_q = [], [], []

    def done(n, target, change):
        if progress is not None:
            progress({"command": "questions", "done": n, "total": len(ms), "target": target, "change": change})

    try:
        for n, (target, change, v2, f2) in enumerate(ms, 1):
            m2 = Model(v2, f2, world, extra_tracked=tracked)
            rep2 = explore(m2, args.max_states)
            if rep2["truncated"]:
                raise GoetheError("truncated", {"file": rel(world.path), "role": "world"}, limit=args.max_states)
            probs = exploration_problems(m2, rep2)
            if probs:
                who = sorted({p["who"] for p in probs})
                stated = [w for w in who if not w.startswith("lifecycle")]   # 불변식과 기한을 먼저 보인다
                auto.append({"target": target, "change": change, "by": stated or who})
                done(n, target, change)
                continue
            killers = [ex["id"] for ex in feat.examples if not run_example(m2, ex)]
            hit = distinguish(base, m2, max_states=args.max_states)
            if killers:
                answered.append({"target": target, "change": change, "examples": killers})
            elif hit:
                open_q.append((target, change, hit, m2))
            else:
                auto.append({"target": target, "change": change, "by": None})
            done(n, target, change)
    except GoetheError as e:
        return failed(res, e)
    res["excluded"], res["answered"], res["open"] = auto, answered, []
    fpath = rel(feat.path)
    for n, (target, change, hit, m2) in enumerate(open_q, 1):
        tr, a, b, r1, r2, o = hit
        q = {"n": n, "target": target, "change": change, "trace": [list(x) for x in tr], "order": o,
             "lines": ", ".join(f"{s} x {q}" for s, q in world.orders[o]),
             "current": describe(base, a, r1, o), "mutant": describe(m2, b, r2, o)}
        if not world.ents[base.subject][o]["items"] and world.ents[base.subject][o]["fields"]:
            q["instance"] = instance_text(world, base.subject, o)   # 주문 내용이 아닌 범위의 필드(C-06)
        q["diagnostic"] = add(res, diag("open-question", {"file": fpath, "role": "feature"}, trace=tr,
                                        target=target, change=change))
        res["open"].append(q)
    return finish(res, 0)


def print_questions(res):
    if "mutants" not in res:
        return
    print(f"기능 {res['feature']}: 진술을 한 군데씩 바꾼 변이 {res['mutants']}개를 만들었습니다.\n")
    if "open" not in res:
        return
    auto, answered, open_q = res["excluded"], res["answered"], res["open"]
    print(f"진술 스스로 배제한 변이 {len(auto)}개  (사람에게 묻지 않습니다)")
    for x in auto:
        who = x["by"] or ["이 범위에서는 원본과 구별되지 않음"]
        print(f"  - {x['target']}: {x['change']}  ⇒  {', '.join(who)} 위반")
    print(f"\n이미 답한 변이 {len(answered)}개  (examples 가 배제합니다)")
    for x in answered:
        print(f"  - {x['target']}: {x['change']}  ⇒  {', '.join(x['examples'])}")
    print(f"\n사람이 답해야 하는 질문 {len(open_q)}개")
    for q in open_q:
        print(f"\n  질문 {q['n']} / {len(open_q)}     대상: {q['target']}")
        print(f"    시나리오 : {fmt_trace(q['trace'])}      [{q.get('instance') or q['order'] + ' 의 주문 내용: ' + q['lines']}]")
        print(f"    현재 진술: {q['current']}")
        print(f"    변이     : {q['mutant']}      ({q['change']})")
        print("    어느 쪽이 의도입니까?   [현재 진술]   [변이]   [둘 다 아님]")
