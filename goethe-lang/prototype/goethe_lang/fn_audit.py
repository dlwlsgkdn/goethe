# -*- coding: utf-8 -*-
"""함수와 결정표의 audit(2단계의 마. 제안 문서 9절, 17.7, 16.3 의 발견 18 과 19 의 경계 쪽).

check 를 그 자리에서 다시 돌려 본다(실행 인자가 없어 장부의 기록 없이도 같은 것을 다시 만든다). 부른 단위의 check 도 같은 범위에서
함께 돌린다. "한 문장의 증거는 그 문장이 기대는 것보다 강할 수 없습니다"(9절)이므로 이 단위나 부른 단위의 check 가 통과하지 못하면 이
단위의 문장은 모두 미달이다. 장부(결정 316, C-60)의 증거는 기능처럼 믿지 않고 다시 만든 것과 견준다: 다른 판의 진술의 것이면
ledger-stale, checked 가 다시 돌린 결과와 다르거나 tested 를 다시 만들지 못하면 checked-void 와 tested-void 의 주의다. 장부에
checked 가 없어도 그 자리에서 만든 것으로 충족한다(예전 판정 그대로). 승인도 기능처럼 승인 기록(<단위>.approval)의 해시와 견준다.

"이 단위가 기대는 것"에 적는 것
  전수, 거절(거절 갈래로 가는 열거한 입력의 수), 겹침·빈틈, 타입 한계, since
  인용(이 단위가 since 로 인용한 다른 단위의 명제: 그 명제가 확인된 입력과 이 단위가 넘기는 인자가 얼마나 다른가. 발견 18)
  경계(갈래의 경계의 양쪽 값에 열거한 입력이 닿는가. 발견 19 의 경계 쪽)
  부른 단위와 그 단위가 기대는 것 가운데 스스로 숨을 수 없는 것(승인 안 됨, 탐색으로 확인한 since, 열거가 닿지 않는 경계)"""
from itertools import product

from .errors import GoetheError
from .fn_questions import edge_line, edges, required
from .function import (enumerated, examine, load, problems, resting_on, settled, unit_basis, unit_calls,
                       values_problems, why_explored)
from .ledger import (approval_hash, approval_load, approval_path, approval_world, impl_trouble, ledger_load, ledger_path,
                     unit_hashes)
from .registry import diag
from .result import add, failed, finish, new
from .syntax import rel
from .whole import beyond_lines, of_unit

NOUN = {"function": "함수", "decision": "결정표"}
MAKERS = {"checked": "check", "tested": "test", "monitored": "monitor"}     # 증거의 종류를 남기는 명령


def sinces(f, world=None):
    """값의 근거가 다른 단위의 명제인 갈래들의 [2/3] 항목(how 는 cited 나 explored). 기능의 audit 이 쓴다. 기능의 audit 은
    탐색을 다시 하지 않으므로 explored 의 입력의 수는 싣지 않는다. 범위 world 를 주면, 그 범위가 연 입력 가운데 그 갈래에 맞는 것이
    하나도 없는 explored 는 본 적이 없으므로 not-computed 로 바꾼다(결정 462). 그런 갈래는 그 단위의 check 가 공허함으로 알린다."""
    out = [{k: v for k, v in c.items() if k != "inputs" or c["how"] == "cited"} for c in unit_basis(f)[1]
           if c["how"] in ("cited", "explored")]
    if world is not None and any(c["how"] == "explored" for c in out) and not values_problems(f, world):
        met = {f.matched(dict(zip(f.params, args)))[0]["line"] for args in settled(f, world)}
        for c in out:
            if c["how"] == "explored" and c["line"] not in met:
                c["how"] = "not-computed"
    return out


def carried(g, world):
    """부른 단위 g 의 check 를 같은 범위에서 돌리고, 부르는 쪽의 보고에 따라 올라올 것을 모은다(9절의 여덟 가지)."""
    out = {"name": g.name, "kind": g.KIND, "file": rel(g.path), "approval": g.approval, "ok": False, "inputs": 0}
    out.update(since=[], edges=[])
    if values_problems(g, world):       # 부른 단위의 입력 타입에 이 범위의 values 줄이 없다
        return out, None
    got = examine(g, world)
    if problems(got):
        return out, None
    inputs = required(g, world)
    out.update(ok=True, inputs=len(inputs), since=[c for c in got["done"] if c["how"] == "explored"],
               edges=[e for e in edges(g, inputs) if e["missing"]])
    return out, inputs


UNEXAMINED = {"values": "이 범위가 그 단위의 입력 타입을 모두 열지 않아", "limit": "열거할 입력이 상한을 넘어",
              "check": "이 범위에서 그 단위의 check 가 통과하지 않아"}


def hidden(g, world):
    """기능의 audit 이 부른 단위 g 에 대해 적는, 스스로 숨을 수 없는 것 가운데 since 말고의 둘(평가 반복 16바퀴의 오류 7, C-61.
    함수의 audit 과 같은 둘이다): 승인 줄, 그리고 그 단위의 열거(이 범위)가 닿지 않는 경계들. 이 범위에서 그 단위를 열거하지
    못하면 경계는 None 이고 까닭(unexamined)을 함께 준다: values(입력 타입의 values 줄이 없음), limit(열거할 입력이 상한을 넘음),
    check(check 를 통과하지 못함)."""
    out = {"approval": g.approval, "edges": None}
    probs = values_problems(g, world)
    if probs:
        return dict(out, unexamined="limit" if probs[0].diagnostics[0].params.get("form") == "too-many" else "values")
    got, inputs = carried(g, world)
    return dict(out, edges=got["edges"]) if inputs is not None else dict(out, unexamined="check")


def hidden_lines(c, noun):
    """hidden 의 항목 하나의 줄들: 단위와 그 승인 줄, 열거가 닿지 않는 경계들."""
    out = [f"{noun} {c['name']} ({c['file']}): {c['approval']}"]
    if c["edges"] is None:
        return out + [f"  경계: {UNEXAMINED[c['unexamined']]} 열거가 닿는지 보지 못함"]
    return out + [f"  {edge_line(e)}" for e in c["edges"]]


def refusals(f, inputs):
    """사유마다 그 사유로 거절하는 열거한 입력의 수와 갈래의 번호들(refuses 에 적은 차례)."""
    out = {w: {"reason": w, "count": 0, "branches": []} for w in f.refuses}
    for b in f.branches:
        if b["refused"]:
            out[b["refused"]]["branches"].append(f.branch_name(b))
    for args in inputs:
        b = f.matched(dict(zip(f.params, args)))[0]
        if b["refused"]:
            out[b["refused"]]["count"] += 1
    return list(out.values())


def unit_reliance(f, world, got, units):
    """이 단위가 기대는 것의 사전. units 는 {이름: (carried 의 항목, 그 단위의 열거한 입력들이나 None)}."""
    inputs = required(f, world)
    out = {"inputs": [{"name": p, "type": f.ptypes[p], "values": list(enumerated(f, p, world)),
                       "opened": "declared" if p in f.opened else "values"} for p in f.params],
           "enumerated": got["summary"]["inputs"], "required": len(inputs), "refusals": refusals(f, inputs),
           "whole": of_unit(f), "since": got["done"], "cited": [], "edges": edges(f, inputs),
           "calls": [u for u, _ in units.values()]}
    for (_, ref), at in got["cited"].items():
        known = set(units[at["unit"].name][1] or ())
        beyond = [a for a in at["args"] if a not in known]
        out["cited"].append({"branch": at["branch"], "ref": ref, "unit": at["unit"].name, "kind": at["unit"].KIND,
                             "checked": len(known), "passed": len(at["args"]), "beyond": len(beyond),
                             "example": at["unit"].shown(beyond[0]) if beyond else None})
    return out


def run_unit_audit(args):
    res = new("audit")
    try:
        f, world = load(args.feature, args.world)
    except GoetheError as e:
        return failed(res, e)
    called = unit_calls(f)
    approved, record = f.approval.startswith("approved"), None
    try:        # 기능의 audit 처럼 기록이나 장부가 깨졌으면 여기서 오류로 멈춘다
        try:
            ahash = approval_hash(f, f.vocab, approval_world(args.feature, world.path), called)
        except GoetheError as e:
            raise e.locate(role="world")
        if approved:
            record = approval_load(args.feature)
        entry = ledger_load(args.feature, f.name, f.NOUN).get(f.name, {})
    except GoetheError as e:
        return failed(res, e)
    res["unit"] = {"kind": f.KIND, "name": f.name}
    res["spec_hash"] = unit_hashes(f, called, world)
    res["approval"], res["world"] = f.approval, {"name": world.name}
    got = examine(f, world)
    wrong = problems(got)
    res["problems"] = []        # 열쇠의 자리만 잡는다. 글은 장부의 주의 뒤에 담는다
    units = {g.name: carried(g, world) for g in called}
    broken = [u for u, _ in units.values() if not u["ok"]]
    ok = not wrong and not broken
    where = {"file": rel(f.path), "role": f.KIND, "section": "always"}
    idle = {} if wrong else uncompared(got["notes"])      # 한 번도 견주지 않은 명제(결정 450, C-85)
    again = {s["id"]: f"checked up to {world.name}" for s in f.always if not wrong and s["id"] not in idle}
    checked = again if ok else {}       # 부른 단위의 check 가 실패하면 이 단위의 문장도 미달이다. 장부의 글은 again 과 견준다
    tested = from_ledger(res, args, entry, again, idle)
    res["verified"] = [k for k, m in (("checked", checked), ("tested", tested)) if m]
    res["problems"] = [add(res, d) for d in wrong]      # 사람용 출력처럼 장부의 주의 뒤다
    res["rows"] = []
    for s in f.always:
        met = s["id"] in checked
        row = {"statement": s["id"], "requires": ["checked"], "ok": met, "status": "met" if met else "unmet",
               "evidence": [m[s["id"]] for m in (checked, tested) if s["id"] in m], "diagnostic": None}
        if not met:
            row["diagnostic"] = add(res, unmet_diag(dict(where, line=s["line"], statement=s["id"]), s["id"], ["checked"], {"checked": idle}))
        res["rows"].append(row)
    res["unmet"] = sum(1 for r in res["rows"] if not r["ok"])
    if not wrong:
        res["reliance"] = unit_reliance(f, world, got, units)
    approvals(res, args.feature, {"file": rel(f.path), "role": f.KIND, "line": None}, approved, record, ahash,
              "unit" if called else None)
    return finish(res, 0 if ok and not res["unmet"] and approved and not res["approval_stale"] else 1)


def from_ledger(res, args, entry, checked, idle=()):
    """장부의 항목 entry 를 다시 만든 것과 견주어 무효로 한 것(stale, void, voids)을 결과에 적고, 다시 만든 tested 의 {문장: 글}을
    돌려준다. checked 는 그 자리에서 다시 돌린 이 단위만의 check 가 만든 것이고(부른 단위의 실패는 장부의 탓이 아니다), idle 은 그 check 가 견주지
    않은 명제다."""
    from .evidence import rerun_unit, _void
    at = {"file": rel(ledger_path(args.feature)), "role": "ledger"}
    res.update(stale=None, void=None, voids=[])
    items, tested = entry.get("items", {}), {}
    if entry and entry.get("spec_hash") != res["spec_hash"]:
        res["stale"] = add(res, diag("ledger-stale", at))
        items = {}
    why = impl_trouble(args.feature, entry) if any("tested" in got for got in items.values()) else None
    if why:
        res["void"] = add(res, diag("tested-void", at, reason=why))
        items = {sid: {k: d for k, d in got.items() if k != "tested"} for sid, got in items.items()}
    if items:
        tested, voids = rerun_unit(args, entry, items, checked, idle)
        res["voids"] = [add(res, _void(kind, at, w)) for kind, w in voids]
    return tested


def uncompared(diagnostics):
    """check, test, monitor 의 진단에서 견주지 않았거나 성립하지 않아 증거를 남기지 않은 문장들 {문장: 그 진단}(결정 450, 452, 454). 뒤의 두 코드는
    견주지 않은 까닭이 있을 때만 그렇다(statement-unheld-example 은 check 의 checked 를 거두지 않는다, 결정 455)."""
    return {d["location"]["statement"]: d for d in diagnostics
            if d["code"] in ("statement-uncompared", "statement-unheld")
            or d["code"] in ("statement-unexercised", "statement-unheld-example") and "reason" in d["params"]}


def gate(reason):
    """견주지 않은 까닭의 글이 말하는 막은 곳(ir.held_back 의 갈래). 다시 돌린 test 의 결과는 JSON 으로만 오므로 글에서 읽는다."""
    return next((g for g in ("whenever 의", "for every 로") if g in reason), None)


def unmet_diag(where, sid, missing, idle):
    """요구한 증거 missing 이 없는 문장 sid 의 미달. 다시 돌린 명령이 그 문장을 견주지 않았거나 성립하지 않는 것을 보았으면(idle: {종류: uncompared 의
    답}) 그 까닭도 적는다(결정 450, 452, 454). 견주지 않은 까닭은 증거의 차례로 앞의 것이다. 뒤의 명령이 다른 곳에서 막혔으면 앞의 까닭은 그 명령에
    맞지 않으므로 따로 적는다. 앞의 명령은 견주지 않고 test 는 성립하지 않는 것을 보았으면 둘 다 적는다(평가 반복 26바퀴의 오류 4)."""
    why = [(MAKERS[k], idle[k][sid]) for k in MAKERS if k in missing and sid in idle.get(k, {})]
    never = [(c, d["params"]) for c, d in why if d["code"] != "statement-unheld"]
    more = {}
    if never:
        first = never[0][1]
        more = {"form": "uncompared", "by": " 와 ".join(c for c, _ in never), "reason": first["reason"]}
        if first.get("form") == "input-only":     # 함수와 결정표의 check 가 예시의 입력에서만 견준 명제(결정 455)
            more["form"] = "input-only"
        elif len(never) < len(why):
            more["form"] = "uncompared-unheld"
        elif gate(never[-1][1]["reason"]) != gate(first["reason"]):
            more.update(form="uncompared-apart", by=never[0][0], other=never[-1][0], other_reason=never[-1][1]["reason"])
    elif why:
        more = {"form": "unheld"}
    return diag("evidence-unmet", where, id=sid, missing=", ".join(missing), kinds=missing, **more)


def explained(d):
    """미달의 진단 d 가 표 아래에 까닭을 적는 것인가(견주지 않았거나 성립하지 않은 문장, 결정 450, 452, 454)."""
    return d is not None and "form" in d["params"]


def approvals(res, path, where, approved, record, ahash, form):
    """승인의 판정을 결과에 적는다: 머리의 승인 줄(approved), 그 옆의 승인 기록(record. 없으면 None)의 해시가 지금의 것(ahash)과
    같은가. form 은 approval-stale 의 꼴(해시에 드는 부른 단위가 있을 때)이다. 기능과 단위의 audit 이 함께 쓴다."""
    apath = rel(approval_path(path))
    res["approved"] = approved
    res["unapproved"] = res["unbound"] = res["approval_stale"] = None
    res["approval_record"] = {"path": apath, "exists": False, "hash": None, "current_hash": ahash, "bound": False}
    at = {"file": apath, "role": "approval"}
    if not approved:
        res["unapproved"] = add(res, diag("unapproved", where))
    elif record is None:      # P-10 까지는 주의만 찍는다(소유자가 PR #20 에서 정함)
        res["unbound"] = add(res, diag("approval-unbound", at, path=apath, hash=ahash))
    else:
        res["approval_record"].update(exists=True, hash=record["hash"], bound=record["hash"] == ahash)
        if record["hash"] != ahash:
            res["approval_stale"] = add(res, diag("approval-stale", at, path=apath, recorded=record["hash"],
                                                  current=ahash, **({"form": form} if form else {})))


def values_text(i):
    vals = i["values"]
    text = ", ".join(map(str, vals)) if len(vals) <= 12 else f"{vals[0]}부터 {vals[-1]}까지 {len(vals)}개"
    if i["opened"] == "declared":
        return f"입력 {i['name']}: 선언된 전체 {text} (values 줄 없이 엶)"
    return f"입력 {i['name']}: 열거한 값 {text}"


def since_lines(done):
    """담는 자리와 근거의 항목들(check 의 [2/3])을 근거의 갈래마다 한 줄로."""
    def named(how):
        return ", ".join(c["branch"] for c in done if c["how"] == how)
    out = []
    for how, text in (("type", "타입으로 확인"), ("kind", "결과 타입의 값"),
                      ("interval", "근거(guard)의 조건으로 좁힌 입력의 구간에서"),
                      ("since", "근거(guard)가 성립하는 선언된 전체의 입력에서")):
        if named(how):
            out.append(f"{named(how)}: {text}")
    calls = {}
    for c in done:
        if c["how"] == "call":
            calls.setdefault(", ".join(c["calls"]), []).append(c["branch"])
        elif c["how"] == "cited":
            out.append(f"{c['branch']}: 근거 {', '.join(c['refs'])} 이(가) 성립하는 모든 값에서{resting_on(c)}")
        elif c["how"] == "explored":
            out.append(f"{c['branch']}: 근거 {', '.join(c['refs'])} 대신 탐색으로 확인(열거한 입력 {c['inputs']}가지에서. "
                       f"{why_explored(c)})")
    return out + [f"{', '.join(b)}: 부른 {n} 의 check 에 기댐" for n, b in calls.items()]


def cited_line(c):
    noun = NOUN[c["kind"]]
    text = f"{c['branch']} 의 {c['ref']}: {noun} {c['unit']} 의 check 는 열거한 입력 {c['checked']}가지에서 확인함. "
    if not c["beyond"]:
        return text + f"이 단위가 넘긴 인자 {c['passed']}가지는 모두 그 안에 듦"
    return text + (f"이 단위가 넘긴 인자 {c['passed']}가지 가운데 {c['beyond']}가지는 그 밖이고(예 {c['example']}) 거기서도 "
                   "성립함을 이 단위의 check 가 봄")


def call_lines(calls):
    out = []
    for u in calls:
        state = f"check 통과(열거한 입력 {u['inputs']}가지)" if u["ok"] else "이 범위에서 check 를 통과하지 못함"
        out.append(f"{NOUN[u['kind']]} {u['name']} ({u['file']}): {state}, {u['approval']}")
        out += [f"  {c['branch']} 의 since: 근거 {', '.join(c['refs'])} 대신 탐색으로 확인" for c in u["since"]]
        out += [f"  {edge_line(e)}" for e in u["edges"]]
    return out


def print_unit_audit(res):
    if "unit" not in res:
        return
    noun = NOUN[res["unit"]["kind"]]
    print(f"감사 보고: {noun} {res['unit']['name']}   진술 해시 {res['spec_hash']}   {res['approval']}")
    for d in [res["stale"], res["void"]] + res["voids"]:
        if d:
            print(f"  {d['label']}  {d['message']}")
    if res["problems"]:
        print("\n  check 를 다시 돌렸더니 통과하지 않습니다")
        for d in res["problems"]:
            print(f"  {d['label']}  {d['message']}")
    print(f"\n  {'문장':<8}{'요구':<18}{'상태':<4}달성한 증거")
    for r in res["rows"]:
        print(f"  {r['statement']:<10}{', '.join(r['requires']):<20}{'충족' if r['ok'] else '미달'}  "
              f"[{'; '.join(r['evidence']) or '없음'}]")
    if not res["rows"]:
        print("  (없음)")
    why = [r["diagnostic"] for r in res["rows"] if explained(r["diagnostic"])]
    if why:
        print()
    for d in why:
        print(f"  {d['label']}  {d['message']}")
    r = res.get("reliance")
    if r:
        print_reliance(r, noun, res["unit"]["kind"])
    for key in ("unapproved", "unbound", "approval_stale"):
        if res[key]:
            print(f"\n  {res[key]['label']}  {res[key]['message']}")
    broken = [u for u in (r["calls"] if r else []) if not u["ok"]]
    if res["exit"]:
        why = ["check 를 통과하지 못했습니다."] if res["problems"] else []
        why += [f"부른 단위 {len(broken)}개가 check 를 통과하지 못했습니다."] if broken else []
        why += [f"요구 증거 미달 {res['unmet']}건."] if res["unmet"] else []
        why += ["승인되지 않은 진술입니다."] if res["unapproved"] else []
        why += ["승인 뒤에 진술이 바뀌었습니다."] if res["approval_stale"] else []
        print(f"\n결과: 실패. {' '.join(why)}")
    else:
        print("\n결과: 통과. 모든 문장이 요구한 증거를 갖췄습니다.")


def print_reliance(r, noun, kind):
    print("\n이 단위가 기대는 것")

    def print_block(label, lines):
        pad = " " * max(2, 10 - sum(2 if c > "\u1100" else 1 for c in label))
        for i, s in enumerate(lines or ["없음"]):
            print(f"  {label}{pad}{s}" if i == 0 else " " * 12 + s)
    row = "갈래" if kind == "function" else "행"
    print_block("전수", [values_text(i) for i in r["inputs"]]
          + ([f"requires 가 성립하는 입력 {r['required']}가지만 봄(모두 {r['enumerated']}가지)"]
             if r["required"] != r["enumerated"] else []))
    print_block("거절", [f"{x['reason']}: 열거한 입력 {r['required']}가지 가운데 {x['count']}가지가 {', '.join(x['branches'])} 에 맞음"
                 for x in r["refusals"]])
    w = r["whole"]
    print_block("겹침·빈틈", [f"열거한 입력 {r['required']}가지에서 저마다 {row} 하나에 맞음"] + beyond_lines(w, row, "연 값"))
    print_block("since", since_lines(r["since"]))
    print_block("인용", [cited_line(c) for c in r["cited"]])
    print_block("경계", [edge_line(e) for e in r["edges"]])
    print_block("부른 단위", call_lines(r["calls"]))
