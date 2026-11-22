# -*- coding: utf-8 -*-
"""의미 diff(명령 diff).

두 진술의 동작의 차이, 보증의 변화, 새 진술의 자체 검사, 이전 예시와의 충돌을 보인다.
어휘와 범위는 이전 진술의 것을 양쪽에 쓴다.
"""
import os

from .closure import closure
from .explore import exploration_problems, explore, run_example
from .fmt import describe, fmt_trace
from .model import Model
from .questions import distinguish
from .syntax import load


def stmt_index(feat):
    """문장 번호 → (본문, 요구 증거, 딸린 절). diff 가 보증의 변화를 비교하는 단위."""
    def norm(s):
        return " ".join(s.split()) if s else None

    idx = {"lifecycle": ("lifecycle", feat.lifecycle_requires, {})}
    for a in feat.assumptions:
        idx[a["id"]] = (norm(a["text"]), a["requires"], {"if broken": norm(a["broken"])})
    for t in feat.timers:
        idx[t["id"]] = (norm(t["text"]), set(), {"if broken": norm(t["broken"])})
    for i in feat.invariants:
        idx[i["id"]] = (norm(i["text"]), i["requires"], {"given": norm(i["given"])})
    for w in feat.within:
        idx[w["id"]] = (norm(w["text"]), w["requires"], {})
    for d in feat.delegated + feat.outside:
        idx[d["id"]] = (norm(d["text"]), set(), {})
    return idx


def cmd_diff(args):
    vocab, old, world = load(args.old, args.world)
    _, new, _ = load(args.new, args.world)
    m_old = Model(vocab, old, world)
    m_new = Model(vocab, new, world, extra_tracked=m_old.tracked)
    m_old = Model(vocab, old, world, extra_tracked=m_new.tracked)
    print(f"의미 diff: {os.path.basename(args.old)} → {os.path.basename(args.new)}\n")
    changed = False

    print("동작의 차이")
    hits = distinguish(m_old, m_new, collect_all=True, max_states=args.max_states)
    for tr, a, b, r1, r2, o in sorted(hits, key=lambda h: len(h[0])):
        changed = True
        print(f"  시나리오: {fmt_trace(tr)}")
        print(f"    이전: {describe(m_old, a, r1, o)}")
        print(f"    이후: {describe(m_new, b, r2, o)}")
    if not hits:
        print("  없음. 이 범위에서 두 진술은 같은 동작을 허용합니다.")

    print("\n보증의 변화")
    io, inw, any_g = stmt_index(old), stmt_index(new), False
    for sid in sorted(set(io) | set(inw)):
        if sid not in inw:
            print(f"  약화  {sid} 이(가) 삭제되었습니다: {io[sid][0]}")
            any_g = True
        elif sid not in io:
            print(f"  추가  {sid}: {inw[sid][0]}")
            any_g = True
        else:
            lost, gained = io[sid][1] - inw[sid][1], inw[sid][1] - io[sid][1]
            if lost:
                print(f"  약화  {sid}: 요구 증거에서 {', '.join(sorted(lost))} 이(가) 빠졌습니다")
                any_g = True
            if gained:
                print(f"  강화  {sid}: 요구 증거에 {', '.join(sorted(gained))} 이(가) 추가되었습니다")
                any_g = True
            if io[sid][0] != inw[sid][0]:
                print(f"  변경  {sid}: 문장이 바뀌었습니다")
                any_g = True
            for clause in sorted(set(io[sid][2]) | set(inw[sid][2])):
                before, after = io[sid][2].get(clause), inw[sid][2].get(clause)
                if before != after:
                    print(f"  변경  {sid}: {clause} 이(가) 바뀌었습니다: "
                          f"{before or '(없음)'} → {after or '(없음)'}")
                    any_g = True
    if not any_g:
        print("  없음")
    changed |= any_g

    print("\n새 진술의 자체 검사")
    probs = closure(new, vocab)
    probs2 = exploration_problems(m_new, explore(m_new, args.max_states))
    for p in probs:
        print(f"  오류  {p}")
    for who, msg, tr in probs2:
        print(f"  오류  [{who}] {msg}" + (f"   시나리오: {fmt_trace(tr)}" if tr else ""))
    if not probs and not probs2:
        print("  통과")

    print("\n사람이 이전에 답한 예시와의 충돌")
    conflicts = [ex for ex in old.examples if not run_example(m_new, ex)]
    for ex in conflicts:
        print(f"  충돌  {ex['id']}  {fmt_trace(ex['trace'])}  ⇒  {ex['expect_text']}")
    if not conflicts:
        print("  없음")

    verdict = "동치" if not changed else "동작 또는 보증이 달라졌습니다"
    print(f"\n판정: {verdict}" + (" (사람의 재승인이 필요합니다)" if changed else ""))
    return 1 if (probs or probs2 or conflicts) else 0
