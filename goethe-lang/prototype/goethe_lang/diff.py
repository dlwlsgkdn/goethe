# -*- coding: utf-8 -*-
"""의미 diff(명령 diff).

두 진술의 동작의 차이, 보증의 변화, 새 진술의 자체 검사, 이전 예시와의 충돌을 보인다.
어휘와 범위는 이전 진술의 것을 양쪽에 쓴다. 자체 검사의 실패, 예시와의 충돌, 보증의 약화가 있으면 종료 코드 1이다.
"""
import os

from .closure import closure
from .errors import GoetheError
from .explore import exploration_problems, explore, run_example
from .fmt import describe, fmt_trace
from .lint import check_example_orders, check_world_stocks, load
from .model import Model
from .questions import distinguish
from .registry import diag
from .result import add, failed, finish, new, warn
from .syntax import rel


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


def guarantee_changes(old, new, at):
    """보증의 변화를 진단의 목록으로. 문장 번호의 차례로 늘어놓는다."""
    out = []
    io, inw = stmt_index(old), stmt_index(new)
    for sid in sorted(set(io) | set(inw)):
        where = dict(at, statement=None if sid == "lifecycle" else sid)
        if sid not in inw:
            out.append(diag("statement-removed", where, id=sid, text=io[sid][0]))
        elif sid not in io:
            out.append(diag("statement-added", where, id=sid, text=inw[sid][0]))
        else:
            lost, gained = io[sid][1] - inw[sid][1], inw[sid][1] - io[sid][1]
            if lost:
                out.append(diag("requires-lowered", where, id=sid, kinds=", ".join(sorted(lost))))
            if gained:
                out.append(diag("requires-raised", where, id=sid, kinds=", ".join(sorted(gained))))
            if io[sid][0] != inw[sid][0]:
                out.append(diag("statement-changed", where, id=sid))
            for clause in sorted(set(io[sid][2]) | set(inw[sid][2])):
                before, after = io[sid][2].get(clause), inw[sid][2].get(clause)
                if before != after:
                    out.append(diag("clause-changed", where, id=sid, clause=clause,
                                    before=before or "(없음)", after=after or "(없음)"))
    return out


def run_diff(args):
    res = new("diff")
    try:
        vocab, old, world, ws = load(args.old, args.world)
        warn(res, ws)
        _, new_, _, ws = load(args.new, args.world)
        seen = {(w["code"], w["message"]) for w in res["warnings"]}   # 어휘와 범위는 두 번 읽힌다
        warn(res, [w for w in ws if (w["code"], w["message"]) not in seen])
        check_world_stocks(world)
        check_example_orders(old, world)      # 이전 예시를 새 진술로 돌린다
    except GoetheError as e:
        return failed(res, e)
    m_old = Model(vocab, old, world)
    m_new = Model(vocab, new_, world, extra_tracked=m_old.tracked)
    m_old = Model(vocab, old, world, extra_tracked=m_new.tracked)
    res.update(old=os.path.basename(args.old), new=os.path.basename(args.new))
    new_at = {"file": rel(new_.path), "role": "feature"}
    try:
        hits = distinguish(m_old, m_new, collect_all=True, max_states=args.max_states)
    except GoetheError as e:
        return failed(res, e)
    res["behaviour"] = []
    for tr, a, b, r1, r2, o in sorted(hits, key=lambda h: len(h[0])):
        d = add(res, diag("behaviour-changed", new_at, trace=tr, trace_text=fmt_trace(tr)))
        res["behaviour"].append({"trace": [list(x) for x in tr], "before": describe(m_old, a, r1, o),
                                 "after": describe(m_new, b, r2, o), "diagnostic": d})
    res["guarantees"] = [add(res, d) for d in guarantee_changes(old, new_, new_at)]
    changed = bool(hits) or bool(res["guarantees"])
    res["self_check"] = None
    try:
        probs = [add(res, p) for p in closure(new_, vocab)]
        probs += [add(res, p) for p in exploration_problems(m_new, explore(m_new, args.max_states))]
    except GoetheError as e:
        return failed(res, e)
    res["self_check"] = probs
    res["conflicts"] = []
    for ex in old.examples:
        if not run_example(m_new, ex):
            res["conflicts"].append(add(res, diag(
                "example-conflict", dict(new_at, section="examples", statement=ex["id"]), trace=ex["trace"],
                id=ex["id"], trace_text=fmt_trace(ex["trace"]), expect=ex["expect_text"])))
    res["changed"] = changed
    # "약화"(문장 삭제, 요구 증거를 낮춤)도 실패로 끝낸다. 예전에는 자체 검사와 예시가 통과하면 0 이었다(C-20 비교, 발견 13)
    res["weakened"] = sorted({d["params"]["id"] for d in res["guarantees"] if d["label"] == "약화"})
    return finish(res, 1 if (probs or res["conflicts"] or res["weakened"]) else 0)


def print_diff(res):
    if "old" not in res:
        return
    print(f"의미 diff: {res['old']} → {res['new']}\n")
    print("동작의 차이")
    if "behaviour" not in res:
        return
    for x in res["behaviour"]:
        print(f"  시나리오: {fmt_trace(x['trace'])}")
        print(f"    이전: {x['before']}")
        print(f"    이후: {x['after']}")
    if not res["behaviour"]:
        print("  없음. 이 범위에서 두 진술은 같은 동작을 허용합니다.")

    print("\n보증의 변화")
    for d in res["guarantees"]:
        print(f"  {d['label']}  {d['message']}")
    if not res["guarantees"]:
        print("  없음")

    print("\n새 진술의 자체 검사")
    if res["self_check"] is None:
        return
    for p in res["self_check"]:
        if p["who"] is None:
            print(f"  오류  {p['message']}")
        else:
            print(f"  오류  [{p['who']}] {p['message']}" + (f"   시나리오: {fmt_trace(p['trace'])}" if p["trace"] else ""))
    if not res["self_check"]:
        print("  통과")

    print("\n사람이 이전에 답한 예시와의 충돌")
    for d in res["conflicts"]:
        print(f"  {d['label']}  {d['message']}")
    if not res["conflicts"]:
        print("  없음")

    if res.get("weakened"):
        verdict = f"보증이 약해졌습니다 ({', '.join(res['weakened'])})"
    else:
        verdict = "동치" if not res["changed"] else "동작 또는 보증이 달라졌습니다"
    print(f"\n판정: {verdict}" + (" (사람의 재승인이 필요합니다)" if res["changed"] else ""))
