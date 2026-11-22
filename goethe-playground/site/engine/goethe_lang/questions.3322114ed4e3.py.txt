# -*- coding: utf-8 -*-
"""변이와 판별 질문(명령 questions).

진술을 한 군데씩 바꾼 변이를 만들고, 진술 스스로나 예시가 배제하지 못한 것만 사람에게 묻는다.
변이 연산자는 둘이다: 정의 안 부등호의 엄격성 뒤집기(flip_nth), 행의 emits 항목 하나 지우기.
두 진술의 동작이 갈리는 가장 짧은 시나리오를 찾는 distinguish 도 여기에 있다(diff 도 쓴다).
"""
import copy
from collections import Counter, deque

from .errors import GoetheError
from .explore import MAX_STATES, exploration_problems, explore, run_example, truncated_msg
from .fmt import describe, fmt_trace
from .ir import walk
from .model import Model, safe_step
from .syntax import load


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
                        raise GoetheError(truncated_msg(max_states))
                    parent[nxt] = (pair, evn, o)
                    q.append(nxt)
    return list(found.values()) if collect_all else None


# ───────────────────────── 명령: questions ─────────────────────────

def cmd_questions(args):
    vocab, feat, world = load(args.feature, args.world)
    base = Model(vocab, feat, world)
    tracked = base.tracked
    ms = mutants(vocab, feat)
    print(f"기능 {feat.name}: 진술을 한 군데씩 바꾼 변이 {len(ms)}개를 만들었습니다.\n")
    auto, answered, open_q = [], [], []
    for target, change, v2, f2 in ms:
        m2 = Model(v2, f2, world, extra_tracked=tracked)
        rep2 = explore(m2, args.max_states)
        if rep2["truncated"]:
            raise GoetheError(truncated_msg(args.max_states))
        probs = exploration_problems(m2, rep2)
        if probs:
            who = sorted({p[0] for p in probs})
            stated = [w for w in who if not w.startswith("lifecycle")]   # 불변식과 기한을 먼저 보인다
            auto.append((target, change, stated or who))
            continue
        killers = [ex["id"] for ex in feat.examples if not run_example(m2, ex)]
        hit = distinguish(base, m2, max_states=args.max_states)
        if killers:
            answered.append((target, change, killers))
        elif hit:
            open_q.append((target, change, hit, m2))
        else:
            auto.append((target, change, ["이 범위에서는 원본과 구별되지 않음"]))
    print(f"진술 스스로 배제한 변이 {len(auto)}개  (사람에게 묻지 않습니다)")
    for target, change, who in auto:
        print(f"  - {target}: {change}  ⇒  {', '.join(who)} 위반")
    print(f"\n이미 답한 변이 {len(answered)}개  (examples 가 배제합니다)")
    for target, change, killers in answered:
        print(f"  - {target}: {change}  ⇒  {', '.join(killers)}")
    print(f"\n사람이 답해야 하는 질문 {len(open_q)}개")
    for n, (target, change, hit, m2) in enumerate(open_q, 1):
        tr, a, b, r1, r2, o = hit
        lines = ", ".join(f"{s} x {q}" for s, q in world.orders[o])
        print(f"\n  질문 {n} / {len(open_q)}     대상: {target}")
        print(f"    시나리오 : {fmt_trace(tr)}      [{o} 의 주문 내용: {lines}]")
        print(f"    현재 진술: {describe(base, a, r1, o)}")
        print(f"    변이     : {describe(m2, b, r2, o)}      ({change})")
        print("    어느 쪽이 의도입니까?   [현재 진술]   [변이]   [둘 다 아님]")
    return 0
