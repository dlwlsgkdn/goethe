# -*- coding: utf-8 -*-
"""닫힘 검사(정적): 상태와 사건의 모든 칸에 행이 있는지, 쓴 이름과 근거가 선언되어 있는지 본다.

탐색하지 않고 진술만 보며, 문제를 문장의 목록으로 돌려준다. check, test, diff 가 쓴다.
"""
from .ir import REQUIRED_SECTIONS


def closure(feat, vocab):
    problems = []
    for s in REQUIRED_SECTIONS:
        if s not in feat.present:
            problems.append(f"절 '{s}' 이(가) 없습니다. 내용이 없으면 none 이라고 적어야 합니다.")
    ids = ({a["id"] for a in feat.assumptions} | {t["id"] for t in feat.timers}
           | {i["id"] for i in feat.invariants} | {w["id"] for w in feat.within})
    by_cell = {}
    for r in feat.rows:
        for s in r["in"]:
            if s not in vocab.states:
                problems.append(f"lifecycle #{r['id']}: 어휘에 없는 상태 {s}")
            for e in r["on"]:
                if e not in feat.received:
                    problems.append(f"lifecycle #{r['id']}: observes 에 없는 수신 사건 {e}")
                by_cell.setdefault((s, e), []).append(r)
        for name, _ in r["emits"]:
            if name not in feat.emitted:
                problems.append(f"lifecycle #{r['id']}: observes 에 없는 송신 사건 {name}")
        for ref in r["since"]:
            if ref not in ids:
                problems.append(f"lifecycle #{r['id']}: 근거 {ref} 이(가) 이 기능에 없습니다")
    for s in vocab.states:
        for e in feat.received:
            rows = by_cell.get((s, e), [])
            if not rows:
                problems.append(f"빈칸: 상태 {s} 에서 사건 {e} 에 대한 행이 없습니다")
                continue
            trans = [r for r in rows if r["kind"] == "transition"]
            if len(trans) != len(rows) and len(rows) > 1:
                problems.append(f"겹침: {s} × {e} 에 행이 여럿입니다 "
                                f"(#{', #'.join(r['id'] for r in rows)})")
            elif len(trans) > 1:
                gs = [r["guard"] for r in trans]
                complementary = (len(gs) == 2 and
                                 (gs[0] == ("not", gs[1]) or gs[1] == ("not", gs[0])))
                if not complementary:
                    problems.append(f"조건 확인 필요: {s} × {e} 의 조건들이 서로 배타적이고 "
                                    f"전체를 덮는지 구문만으로는 알 수 없습니다")
    used = {name for r in feat.rows for name, _ in r["emits"]}
    for c in [a["constraint"] for a in feat.assumptions if a["constraint"]] + feat.timers:
        used.update(c["broken_emits"])
    for a in feat.assumptions:
        if a["broken"]:
            used.update(x.split()[1] for x in a["broken"].split(",") if x.strip().startswith("emit"))
    for name in feat.emitted:
        if name not in used:
            problems.append(f"observes 의 송신 사건 {name} 을(를) 내보내는 행이 없습니다")
    for a in feat.assumptions:
        if not a["broken"]:
            problems.append(f"가정 {a['id']}: 깨졌을 때의 동작(if broken)이 없습니다")
    for t in feat.timers:
        if not t["broken"]:
            problems.append(f"타이머 {t['id']}: 깨졌을 때의 동작(if broken)이 없습니다")
    non_resting = [s for s in vocab.states if s not in feat.resting]
    if non_resting and not (feat.timers and feat.within):
        problems.append(f"머물 수 있다고 선언하지 않은 상태 {', '.join(non_resting)} 에 "
                        f"타이머와 within 문장이 없습니다")
    for nm, d in vocab.defines.items():
        if d["has_sub"]:
            if not d["since"]:
                problems.append(f"정의 {nm}: 뺄셈에 since 근거가 없습니다")
            else:
                fname, _, sid = d["since"].partition(".")
                if fname == feat.name and sid not in ids:
                    problems.append(f"정의 {nm}: 근거 {d['since']} 이(가) 없습니다")
    return problems
