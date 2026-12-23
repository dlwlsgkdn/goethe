# -*- coding: utf-8 -*-
"""함수와 결정표의 audit(2단계의 마. 제안 문서 9절, 17.7, 16.3 의 발견 18 과 19 의 경계 쪽).

함수와 결정표의 증거는 장부에 적지 않으므로(C-54 가, 나) check 를 그 자리에서 다시 돌려 본다. 부른 단위의 check 도 같은 범위에서
함께 돌린다. "한 문장의 증거는 그 문장이 기대는 것보다 강할 수 없습니다"(9절)이므로 이 단위나 부른 단위의 check 가 통과하지 못하면 이
단위의 문장은 모두 미달이다. 승인은 진술의 머리에 적힌 줄만 본다. 단위마다의 승인 기록(.approval)은 아직 없어 그렇게 적는다.

"이 단위가 기대는 것"에 적는 것
  전수, 거절(거절 갈래로 가는 열거한 입력의 수), 겹침·빈틈, 타입 한계, since
  인용(이 단위가 since 로 인용한 다른 단위의 명제: 그 명제가 확인된 입력과 이 단위가 넘기는 인자가 얼마나 다른가. 발견 18)
  경계(갈래의 경계의 양쪽 값에 열거한 입력이 닿는가. 발견 19 의 경계 쪽)
  부른 단위와 그 단위가 기대는 것 가운데 스스로 숨을 수 없는 것(승인 안 됨, 탐색으로 확인한 since, 열거가 닿지 않는 경계)"""
from itertools import product

from .errors import GoetheError
from .fn_questions import edge_line, edges, required
from .function import (enumerated, examine, load, problems, resting_on, unit_basis, unit_calls, values_problems,
                       why_explored)
from .ledger import spec_hash
from .registry import diag
from .result import add, failed, finish, new
from .syntax import rel
from .whole import beyond_lines, of_unit

NOUN = {"function": "함수", "decision": "결정표"}


def sinces(f):
    """값의 근거가 다른 단위의 명제인 갈래들의 [2/3] 항목(how 는 cited 나 explored). 기능의 audit 이 쓴다. 기능의 audit 은
    탐색을 다시 하지 않으므로 explored 의 입력의 수는 싣지 않는다."""
    return [{k: v for k, v in c.items() if k != "inputs" or c["how"] == "cited"} for c in unit_basis(f)[1]
            if c["how"] in ("cited", "explored")]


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
    res["unit"] = {"kind": f.KIND, "name": f.name}
    res["spec_hash"] = spec_hash(f.path, f.vocab.path, world.path, *sorted(g.path for g in called))
    res["approval"], res["world"] = f.approval, {"name": world.name}
    got = examine(f, world)
    wrong = problems(got)
    res["problems"] = [add(res, d) for d in wrong]
    units = {g.name: carried(g, world) for g in called}
    broken = [u for u, _ in units.values() if not u["ok"]]
    ok = not wrong and not broken
    where = {"file": rel(f.path), "role": f.KIND, "section": "always"}
    res["rows"] = []
    for s in f.always:
        row = {"statement": s["id"], "requires": ["checked"], "ok": ok, "status": "met" if ok else "unmet",
               "evidence": [f"checked up to {world.name}"] if ok else [], "diagnostic": None}
        if not ok:
            row["diagnostic"] = add(res, diag("evidence-unmet", dict(where, line=s["line"], statement=s["id"]),
                                              id=s["id"], missing="checked", kinds=["checked"]))
        res["rows"].append(row)
    res["unmet"] = sum(1 for r in res["rows"] if not r["ok"])
    if not wrong:
        res["reliance"] = unit_reliance(f, world, got, units)
    res["approved"] = f.approval.startswith("approved")
    res["unapproved"] = None if res["approved"] else \
        add(res, diag("unapproved", {"file": rel(f.path), "role": f.KIND, "line": None}))
    return finish(res, 0 if ok and res["approved"] else 1)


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
    r = res.get("reliance")
    if r:
        print_reliance(r, noun, res["unit"]["kind"])
    if res["unapproved"]:
        print(f"\n  {res['unapproved']['label']}  {res['unapproved']['message']}")
    else:
        print(f"\n  승인은 진술에 적힌 줄만 봅니다. {noun}의 승인 기록(.approval)은 아직 없어 승인 뒤에 바뀌었는지는 알 수 없습니다.")
    broken = [u for u in (r["calls"] if r else []) if not u["ok"]]
    if res["exit"]:
        why = ["check 를 통과하지 못했습니다."] if res["problems"] else []
        why += [f"부른 단위 {len(broken)}개가 check 를 통과하지 못했습니다."] if broken else []
        why += [f"요구 증거 미달 {res['unmet']}건."] if res["unmet"] else []
        why += ["승인되지 않은 진술입니다."] if res["unapproved"] else []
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
    print_block("겹침·빈틈", [f"열거한 입력 {r['required']}가지에서 저마다 {row} 하나에 맞음"] + beyond_lines(w, row)
          + (["선언된 전체에서도 저마다 하나에 맞음(조건이 모두 리터럴과의 비교임)"]
             if w and not w["gap"] and not w["overlap"] else []))
    print_block("since", since_lines(r["since"]))
    print_block("인용", [cited_line(c) for c in r["cited"]])
    print_block("경계", [edge_line(e) for e in r["edges"]])
    print_block("부른 단위", call_lines(r["calls"]))
