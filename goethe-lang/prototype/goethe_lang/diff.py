# -*- coding: utf-8 -*-
"""의미 diff(명령 diff).

두 진술의 동작의 차이, 보증의 변화, 두 진술의 자체 검사, 이전 예시와의 충돌을 보인다.
진술마다 자기 폴더의 어휘와 범위(주지 않으면 small.world, --world 를 주면 양쪽에 그것)를 읽는다(발견 13).

- 자체 검사: 두 진술을 각자의 어휘와 범위로 check 처럼 검사한다(닫힘, 유한 범위 탐색, 예시). 문제의 자리(location)가
  어느 쪽 파일인지 알려 준다. 어느 한쪽이라도 통과하지 못하면 "동치"라고 하지 않는다. 예전에는 새 진술만, 이전 진술의
  어휘와 범위로 검사해서 새 쪽 어휘와 범위의 변경을 보지 못했다(S/sound/s7, B1).
- 보증의 변화: 문장과 그 딸린 절(lifecycle 의 resting 포함)에 더해, 어휘 파일과 범위 파일의 내용이 바뀌었으면 '변경'으로
  보인다. 어휘와 범위의 변경을 강화와 약화로 나누는 규칙은 아직 없어서 보수적으로 '변경'(동치 아님)으로 둔다.
- 동작의 차이: 이전 범위에서 견준다. 새 진술은 새 어휘로 그 범위를 읽어 돌린다. 범위 자체의 변경은 위의 '변경'이다.

- 글의 변경: 동작의 비교가 보지 않는 글(handled by 의 대상, impossible since 의 근거, observes 의 목록, 예시의 추가와
  삭제와 변경, approved: 줄, 기능의 이름)도 견주어 '변경'(예시의 삭제는 '약화', 추가는 '추가')으로 보인다(PR #45 의 구멍 2).
- 이전 범위의 탐색: 범위가 바뀌었는데 새 어휘로 이전 범위를 읽지 못하면 새 진술을 이전 범위에서 탐색할 수 없으므로
  자체 검사의 오류로 둔다(PR #45 의 구멍 3).

자체 검사의 실패, 예시와의 충돌, 보증의 약화가 있으면 종료 코드 1이다. 판정 줄의 "동치"는 종료 코드 0일 때뿐이다.
"""
import difflib
import os

from .closure import closure
from .errors import GoetheError
from .explore import exploration_problems, explore, run_example
from .fmt import describe, fmt_trace
from .lint import check_example_orders, check_world_stocks, load
from .model import Model
from .questions import distinguish
from .registry import diag, part
from .result import add, failed, finish, new, place, warn
from .syntax import in_file, parse_world, read_lines, rel


def stmt_index(feat):
    """문장 번호 → (본문, 요구 증거, 딸린 절). diff 가 보증의 변화를 비교하는 단위."""
    def norm(s):
        return " ".join(s.split()) if s else None

    def names(xs):
        return ", ".join(sorted(xs)) or None

    # resting 은 lifecycle 의 딸린 절로 견준다(발견 13). 적은 차례는 뜻이 없으므로 정렬해 둔다
    idx = {"lifecycle": ("lifecycle", feat.lifecycle_requires,
                         {"resting": names(feat.resting),
                          "subject": ".".join(feat.subject) if feat.subject else None})}
    # 동작의 비교가 보지 않는 글도 견준다(PR #45 의 구멍 2). 기능의 머리, observes 의 목록, 예시다.
    # observes 의 state 는 검사기가 쓰지 않고, received 는 동작의 비교가 이전 진술의 것만 넣으며, emitted 는 닫힘
    # 검사만 본다. 그래서 목록이 바뀌면 동작이 같아도 '변경'으로 보인다
    idx["feature"] = ("feature", set(), {"name": feat.name, "uses": feat.uses, "approved": norm(feat.approval)})
    idx["observes"] = ("observes", set(), {"received": names(feat.received), "emitted": names(feat.emitted),
                                          "state": names(feat.observed_state)})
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
    # 예시는 사람이 답한 것이다. 지우면 '약화'(statement-removed), 더하면 '추가', 사건열이나 expect 를 바꾸면 '변경'이다
    for x in feat.examples:
        idx[x["id"]] = ("trace: " + ", ".join(f"{e}({o})" for e, o in x["trace"]), set(),
                        {"expect": norm(x["expect_text"])})
    return idx


def ending(r):
    """행의 끝(transition 이 아닌 행): (견주는 열쇠, 보이는 글). impossible 의 근거는 적은 차례에 뜻이 없다."""
    if r["kind"] == "impossible":
        return ("impossible", tuple(sorted(r["since"]))), "impossible since " + ", ".join(r["since"])
    if r["kind"] == "handled":
        return ("handled", r["handler"]), f"handled by {r['handler']}"
    return ("ignored",), "ignored"


def cell_endings(feat):
    """칸(상태, 사건) → (행 번호, 열쇠, 글). transition 이 아닌 행 하나만 있는 칸만 둔다.
    행이 없거나 여럿인 칸은 자체 검사가 보이고, transition 의 칸은 동작의 비교가 본다."""
    rows = {}
    for r in feat.rows:
        for st in r["in"]:
            for ev in r["on"]:
                rows.setdefault((st, ev), []).append(r)
    out = {}
    for cell, rs in rows.items():
        if len(rs) == 1 and rs[0]["kind"] != "transition":
            key, text = ending(rs[0])
            out[cell] = (rs[0]["id"], key, text)
    return out


def cells_text(cells):
    """[(상태, 사건)…] → 'Paid 에서 Cancel, Submit; Draft 에서 …'. 상태는 표에 처음 나온 차례다."""
    by = {}
    for st, ev in cells:
        by.setdefault(st, []).append(ev)
    return "; ".join(f"{st} 에서 {', '.join(evs)}" for st, evs in by.items())


def ending_changes(old, new, at):
    """동작을 바꾸지 않을 수 있는 표의 글(handled by 의 대상, impossible since 의 근거, 칸의 끝)의 변경.
    동작은 동작의 비교가 보고, 이것은 글만 본다(PR #45 의 구멍 2). 같은 두 행 사이의 같은 변경은 한 줄로 묶는다."""
    eo, en = cell_endings(old), cell_endings(new)
    groups = {}
    for r in new.rows:            # 새 표의 차례로 늘어놓는다
        for st in r["in"]:
            for ev in r["on"]:
                cell = (st, ev)
                if cell in eo and cell in en and eo[cell][1] != en[cell][1]:
                    k = (eo[cell][0], eo[cell][2], en[cell][0], en[cell][2])
                    if cell not in groups.setdefault(k, []):
                        groups[k].append(cell)
    out = []
    for (ro, to, rn, tn), cells in groups.items():
        out.append(diag("ending-changed", dict(at, section="lifecycle", row=rn), id=f"lifecycle #{rn}",
                        cells=cells_text(cells), before=to if ro == rn else f"#{ro} {to}", after=tn))
    return out


def guarantee_changes(old, new, at):
    """보증의 변화를 진단의 목록으로. 문장 번호의 차례로 늘어놓는다."""
    out = []
    io, inw = stmt_index(old), stmt_index(new)
    for sid in sorted(set(io) | set(inw)):
        where = dict(at, statement=None if sid in ("lifecycle", "feature", "observes") else sid)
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
    return out + ending_changes(old, new, at)


def content(path):
    """파일의 뜻이 있는 줄들: 주석과 빈 줄을 빼고, 줄 머리의 들여쓰기는 그대로 두고 그 뒤의 빈칸을 하나로 줄인
    (원본의 줄 번호, 글). 들여쓰기는 어휘에서 줄이 새 블록인지 앞 블록에 이어지는지를 가르므로 뜻이 있다."""
    return [(ln.no, ln[:len(ln) - len(ln.lstrip())] + " ".join(ln.split())) for ln in read_lines(path) if ln.strip()]


def file_change(role, before, after):
    """어휘나 범위 파일의 내용이 바뀌었으면 (자리, 문안의 값), 아니면 None. 자리는 새 쪽 파일의 처음 바뀐 줄이다."""
    if os.path.abspath(before) == os.path.abspath(after):
        return None
    a, b = content(before), content(after)
    if [t for _, t in a] == [t for _, t in b]:
        return None
    sm = difflib.SequenceMatcher(None, [t for _, t in a], [t for _, t in b], autojunk=False)
    ops = [op for op in sm.get_opcodes() if op[0] != "equal"]
    n = sum(max(i2 - i1, j2 - j1) for _, i1, i2, j1, j2 in ops)
    j = ops[0][3]
    line = b[j][0] if j < len(b) else (b[-1][0] if b else None)
    return {"file": rel(after), "role": role, "line": line}, {"before": rel(before), "after": rel(after), "n": n}


def self_check(vocab, feat, world, max_states, skip=()):
    """check 와 같은 검사(닫힘, 유한 범위 탐색, 예시)의 문제들. 장부에는 쓰지 않는다. skip 은 견주지 않을 예시의 번호다."""
    check_world_stocks(world)
    check_example_orders(feat, world)
    probs = list(closure(feat, vocab))
    model = Model(vocab, feat, world)
    probs += exploration_problems(model, explore(model, max_states))
    fpath = rel(feat.path)
    for ex in feat.examples:
        if ex["id"] not in skip and not run_example(model, ex):
            probs.append(diag("example-conflict", {"file": fpath, "role": "feature", "section": "examples",
                                                   "statement": ex["id"], "line": ex.get("line")},
                              trace=ex["trace"], id=ex["id"], trace_text=fmt_trace(ex["trace"]),
                              expect=ex["expect_text"]))
    return probs


def run_diff(args):
    res = new("diff")
    try:
        vocab, old, world, ws = load(args.old, args.world)
        warn(res, ws)
        vocab_new, new_, world_new, ws = load(args.new, args.world)
        def wkey(w):
            return w["code"], w["message"], w["location"]["file"], w["location"]["line"]
        seen = {wkey(w) for w in res["warnings"]}   # 같은 어휘와 범위는 두 번 읽힌다. 자리까지 같은 것만 뺀다
        warn(res, [w for w in ws if wkey(w) not in seen])
        check_world_stocks(world)
        check_example_orders(old, world)      # 이전 예시를 새 진술로 돌린다
        # 어휘와 범위의 변경(발견 13). 내용이 같으면 이전 것을 양쪽에 쓴다
        changes = []
        c = file_change("vocabulary", vocab.path, vocab_new.path)
        if c:
            changes.append(diag("vocabulary-changed", c[0], **c[1]))
        c = file_change("world", world.path, world_new.path)
        if c:
            changes.append(diag("world-changed", c[0], **c[1]))
        vocab_own, world_cmp, uncompared, read_old = vocab_new, world, None, True
        if changes and changes[0]["code"] == "vocabulary-changed":
            try:       # 새 진술은 새 어휘로 이전 범위를 읽어 견준다
                world_read = in_file("world", world.path, parse_world, world.path, vocab_new)
                world_read.path = world.path
                world_cmp = world_read
                check_example_orders(old, world_cmp)
            except GoetheError as e:
                uncompared = e.diagnostics[0].message
                read_old = world_cmp is not world      # 범위는 읽었고 이전 예시의 개체가 없는 경우
            else:
                # 새 어휘가 생애 주기의 대상을 바꾸면 이전 범위의 인스턴스가 달라져 같은 사건열을 견줄 수 없다
                if sorted(world_cmp.orders) != sorted(world.orders):
                    uncompared = part("behaviour-uncompared", "instances", before=", ".join(sorted(world.orders)),
                                      after=", ".join(sorted(world_cmp.orders)) or "없음")
        else:
            vocab_new = vocab
    except GoetheError as e:
        return failed(res, e)
    res.update(old=os.path.basename(args.old), new=os.path.basename(args.new))
    new_at = {"file": rel(new_.path), "role": "feature"}
    hits = []
    if uncompared is None:
        m_old = Model(vocab, old, world)
        m_new = Model(vocab_new, new_, world_cmp, extra_tracked=m_old.tracked)
        m_old = Model(vocab, old, world, extra_tracked=m_new.tracked)
        try:
            hits = distinguish(m_old, m_new, collect_all=True, max_states=args.max_states)
        except GoetheError as e:
            return failed(res, e)
    res["behaviour"] = []
    for tr, a, b, r1, r2, o in sorted(hits, key=lambda h: len(h[0])):
        d = add(res, diag("behaviour-changed", new_at, trace=tr, trace_text=fmt_trace(tr)))
        res["behaviour"].append({"trace": [list(x) for x in tr], "before": describe(m_old, a, r1, o),
                                 "after": describe(m_new, b, r2, o), "diagnostic": d})
    if uncompared is not None:
        res["behaviour"] = None
        add(res, diag("behaviour-uncompared", new_at, world=rel(world.path), reason=uncompared))
    res["guarantees"] = [add(res, d) for d in guarantee_changes(old, new_, new_at) + changes]
    changed = bool(hits) or bool(res["guarantees"])
    res["self_check"] = None
    # 두 진술을 각자의 어휘와 범위로 검사한다. 같은 문제(같은 어휘 파일의 오류 따위)는 한 번만 둔다.
    # 이전 예시와 같은 새 예시는, 새 쪽의 범위가 견준 범위와 같으면 아래의 충돌이 보이므로 여기서 다시 보지 않는다.
    # 충돌은 판정 줄과 종료 코드에 들므로, 건너뛴 예시가 새 진술의 check 를 깨면 "동치"가 되지 않는다(PR #45 의 구멍 1).
    same = {(x["id"], repr(x["trace"]), x["expect_text"]) for x in old.examples}
    skip = () if uncompared is not None or any(c["code"] == "world-changed" for c in changes) else \
        {x["id"] for x in new_.examples if (x["id"], repr(x["trace"]), x["expect_text"]) in same}
    try:
        found = self_check(vocab, old, world, args.max_states)
        found += self_check(vocab_own, new_, world_new, args.max_states, skip)
        if any(c["code"] == "world-changed" for c in changes):
            # 범위를 바꾼 새 진술은 이전 범위(동작을 견준 범위)에서도 탐색한다. 범위를 줄여 실패를 감추지 못하게 한다.
            # 예전 diff 가 새 진술을 이전 범위로 검사하던 보증을 그대로 둔다
            if read_old:     # 동작을 견주지 못했어도(생애 주기 대상의 인스턴스가 달라짐) 새 어휘로 읽은 이전 범위에서 탐색한다
                m_cmp = Model(vocab_own, new_, world_cmp)
                found += exploration_problems(m_cmp, explore(m_cmp, args.max_states))
            else:
                # 새 어휘로 이전 범위를 읽지 못하면 이전 범위에서 탐색할 수 없다. 예전에는 새 범위에서만 검사하고 지나가서,
                # 어휘와 범위를 함께 바꿔 실패를 감출 수 있었다(PR #45 의 구멍 3). 감췄는지 알 수 없으므로 실패로 둔다
                found.append(diag("old-world-unexplored", new_at, world=rel(world.path), reason=uncompared))
    except GoetheError as e:
        return failed(res, e)
    probs, keys = [], set()
    for p in found:
        k = (p["code"], p["message"], p["location"]["file"], p["location"]["line"], p["who"])
        if k not in keys:
            keys.add(k)
            probs.append(add(res, p))
    res["self_check"] = probs
    res["conflicts"] = []
    if uncompared is None:
        m_conf, olds = m_new, old.examples
    else:   # 이전 범위를 견주지 못했으면 이전 예시를 새 진술의 범위에서 돌린다. 그 범위에 없는 개체의 예시는 돌리지 않는다
        m_conf = Model(vocab_own, new_, world_new)
        olds = [x for x in old.examples if all(o in world_new.orders for _, o in x["trace"])]
    for ex in olds:
        try:
            ok = run_example(m_conf, ex)
        except GoetheError as e:
            return failed(res, e)
        if not ok:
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
    if res["behaviour"] is None:
        for d in res["diagnostics"]:
            if d["code"] == "behaviour-uncompared":
                print(f"  {d['label']}  {d['message']}")
    for x in res["behaviour"] or []:
        print(f"  시나리오: {fmt_trace(x['trace'])}")
        print(f"    이전: {x['before']}")
        print(f"    이후: {x['after']}")
    if res["behaviour"] == []:
        print("  없음. 이 범위에서 두 진술은 같은 동작을 허용합니다.")

    print("\n보증의 변화")
    for d in res["guarantees"]:
        print(f"  {d['label']}  {d['message']}")
    if not res["guarantees"]:
        print("  없음")

    hint = "각자의 어휘와 범위로"
    if any(d["code"] == "world-changed" for d in res["guarantees"]) and \
            not any(p["code"] == "old-world-unexplored" for p in res["self_check"] or []):
        hint += ". 범위가 바뀌어 새 진술은 이전 범위에서도 탐색함"
    print(f"\n두 진술의 자체 검사 ({hint})")
    if res["self_check"] is None:
        return
    for p in res["self_check"]:     # 줄머리의 파일:줄이 어느 진술의 문제인지 알려 준다
        if p["who"] is None:
            print(f"  {p['label']}  {place(p)}{p['message']}")
        else:
            print(f"  {p['label']}  {place(p)}[{p['who']}] {p['message']}"
                  + (f"   시나리오: {fmt_trace(p['trace'])}" if p["trace"] else ""))
    if not res["self_check"]:
        print("  통과")

    print("\n사람이 이전에 답한 예시와의 충돌")
    for d in res["conflicts"]:
        print(f"  {d['label']}  {d['message']}")
    if not res["conflicts"]:
        print("  없음")

    print(f"\n판정: {verdict(res)}" + (" (사람의 재승인이 필요합니다)" if res["changed"] else ""))


def verdict(res):
    """판정 줄의 글. 아래 차례로 보아 처음 맞는 것 하나다. "동치"는 종료 코드가 0이고 달라진 것이 없을 때뿐이다."""
    if res.get("weakened"):
        return f"보증이 약해졌습니다 ({', '.join(res['weakened'])})"
    if res["changed"]:
        return "동작 또는 보증이 달라졌습니다"
    if res["self_check"]:      # 어느 한쪽이라도 check 를 통과하지 못하면 "동치"라고 하지 않는다(발견 13)
        return "check 를 통과하지 못한 진술이 있어 동치를 판정하지 않습니다 (위의 자체 검사)"
    if res["conflicts"]:       # 예전에는 충돌이 있어도 "동치"를 찍고 종료 코드 1로 끝났다(PR #45 의 구멍 1)
        ids = sorted({d["params"]["id"] for d in res["conflicts"]})
        return f"사람이 이전에 답한 예시와 충돌해 동치를 판정하지 않습니다 ({', '.join(ids)})"
    return "동치"
