# -*- coding: utf-8 -*-
"""명령 check: 닫힘 검사, 유한 범위 탐색, 행별 시나리오, 예시를 차례로 보인다.

모두 통과하면 'checked up to <범위>' 증거를 장부에 기록한다.
run_check 가 결과를 만들고 print_check 가 그것을 찍는다(result).
함수 파일(첫 낱말 function, C-54 가)과 결정표 파일(첫 낱말 decision, C-54 나)은 function.run_check 와
function.print_check 가 맡는다.
"""
from . import function
from .closure import closure
from .errors import GoetheError
from .explore import (bound_unreached_notes, conflict, exploration_problems, explore, invariant_notes, limit_notes, never_received_notes, run_example,
                      saturation_notes, scope_edge_notes, uncompared_notes, unreached_cell_notes)
from .fmt import describe, fmt_ev, fmt_trace
from .ir import trace_json
from .ledger import hashes, ledger_record
from .lint import check_example_orders, check_world_stocks, load
from .model import Model
from .registry import diag
from .result import add, failed, finish, new, warn
from .syntax import rel
from .unused import unused_notes


BAD_HANDLER = ("handled-no-target", "handled-form", "handled-self")


def row_order(rid):
    """행 번호의 차례. 수가 아닌 번호(8a 따위)는 수인 번호 뒤에 글자 차례로 둔다."""
    n = rid.lstrip("0")     # 자릿수와 글자로 견준다. 아주 큰 번호도 정수로 바꾸지 않는다(C-63)
    return (0, len(n), n) if rid.isdigit() else (1, 0, rid)


def run_check(args):
    if function.is_unit(args.feature):     # 2단계의 함수와 결정표(C-54 가, 나)
        return function.run_check(args)
    res = new("check")
    try:
        vocab, feat, world, ws = load(args.feature, args.world)
        warn(res, ws)
        check_world_stocks(world, vocab, feat)
        check_example_orders(feat, world)
    except GoetheError as e:
        return failed(res, e)
    res.update(feature=feat.name, vocabulary=vocab.name,
               world={"name": world.name, "orders": len(world.orders), "stocks": len(world.stocks)})
    problems = [add(res, p) for p in closure(feat, vocab, world=world)]
    res["closure"] = {"states": len(vocab.states), "received": len(feat.received), "problems": problems}
    if getattr(feat, "table", "lifecycle") == "reactions":      # 상태 없는 feature(C-37 라): 받는 사건마다 행이 있다
        res["closure"]["table"] = "reactions"
    model = Model(vocab, feat, world)
    try:
        rep = explore(model, args.max_states)
    except GoetheError as e:
        return failed(res, e)
    found = exploration_problems(model, rep)
    # 쓰지 않는 어휘의 줄(결정 367, C-67). diagnostics 에만 있다. 탐색은 결과에 한계가 있는 정의를 부르지 않아도 계산하므로(explore),
    # 그 답까지 본 뒤에 만든다
    for d in unused_notes(vocab, feat, world, res["diagnostics"] + found):
        add(res, d)
    probs = [add(res, p) for p in found]
    for d in saturation_notes(model, rep):   # 포화의 주의는 diagnostics 에만 있다(코드 saturated)
        add(res, d)
    for d in limit_notes(model, rep):   # 포화된 횟수를 읽은 담는 자리의 한계 확인(코드 saturated 의 limit, C-50)
        add(res, d)
    for d in invariant_notes(model, rep):   # 포화된 횟수를 읽은 불변식(코드 saturated 의 invariant, C-64)
        add(res, d)
    for d in scope_edge_notes(model, rep):   # 범위의 끝의 주의도 diagnostics 에만 있다(코드 scope-edge, C-37 다)
        add(res, d)
    for d in bound_unreached_notes(model, rep):   # bound 안에서 닿지 못한 행과 기한(결정 156의 (나), 1단계의 사)
        add(res, d)
    for d in unreached_cell_notes(model, rep):    # 행이 묶는 칸 가운데 닿지 않은 칸(10-1의 답 (나), 결정 254, C-52)
        add(res, d)
    for d in never_received_notes(model, rep):    # 탐색의 어느 상태에서도 오지 못한 받는 사건(결정 478)
        add(res, d)
    idle = [add(res, d)["location"]["statement"] for d in uncompared_notes(model, rep)]     # 한 번도 견주지 않은 문장(결정 450, 452)
    fpath = rel(feat.path)
    row_line = {r["id"]: r.get("line") for r in feat.rows}
    frontier = []
    # 넘겨받을 기능이 없거나(handled-no-target) 그 이름이 기능 이름이 아니거나(handled-form) 이 기능 자신인
    # (handled-self) 행은 닫힘 검사가 오류로 보고하므로, 다른 기능으로 넘겼다는 참고를 덧붙이지 않는다
    bad_handler = {p["location"]["row"] for p in problems if p["code"] in BAD_HANDLER}
    for row, handler in sorted(rep["frontier"].items(), key=lambda x: row_order(x[0])):
        if not handler or row in bad_handler:
            continue
        table = getattr(feat, "table", "lifecycle")     # 표의 이름을 적는다(197-2, C-57)
        frontier.append(add(res, diag("handed-off", {"file": fpath, "role": "feature", "section": table,
                                                     "row": row, "line": row_line.get(row)},
                                      rid=row, handler=handler, table=table)))
    res["exploration"] = {"truncated": rep["truncated"], "states": rep["states"], "edges": rep["edges"],
                          "invariants": len(feat.invariants), "within": len(feat.within),
                          "problems": probs, "frontier": frontier}
    res["rows"] = []
    for r in feat.rows:
        if r["id"] in rep["reached"]:
            tr, pre, got, o = rep["reached"][r["id"]]
            res["rows"].append({"row": r["id"], "line": r.get("line"), "trace": trace_json(tr),
                                "outcome": {"kind": got.kind, "order": o, "text": describe(model, pre, got, o)}})
    res["examples"] = []
    for ex in feat.examples:
        # 값이 정해지지 않아 상태를 바꾸지 않고 지나간 걸음(평가 반복 9바퀴의 오류 3, C-50)과, 거짓인 명제를 인용한 것(결정 407, C-74)
        skipped, cited, why = [], [], []
        try:            # 탐색이 상한에 걸려 들르지 않은 상태라면 예시의 걸음에서 평가 오류가 날 수 있다
            ok = run_example(model, ex, where={"file": fpath, "role": "feature"}, skipped=skipped, cited=cited, why=why)
        except GoetheError as e:
            return failed(res, e)
        item = {"id": ex["id"], "line": ex.get("line"), "ok": ok and not cited, "trace": trace_json(ex["trace"]),
                "expect": ex["expect_text"], "diagnostic": None}
        exat = {"file": fpath, "role": "feature", "section": "examples", "statement": ex["id"], "line": ex.get("line")}
        for k, step, detail in skipped:     # 주의는 diagnostics 에만 있다(예시의 항목은 예전 꼴 그대로)
            add(res, diag("example-step-skipped", exat, who=ex["id"], id=ex["id"], k=k, step=fmt_ev(step),
                          detail=detail))
        if not ok:
            item["diagnostic"] = add(res, conflict(ex, exat, why))
        for d in cited:
            item["diagnostic"] = item["diagnostic"] or d
            add(res, d)
        res["examples"].append(item)
    if problems or probs or not all(ex["ok"] for ex in res["examples"]):
        res["evidence"] = None
        return finish(res, 1)
    # 표의 증거는 표의 이름으로 적는다. reactions 표의 기능도 lifecycle 로 적던 것을 고쳤다(4바퀴의 오류 5, 1단계의 사)
    ids = [feat.table] + [s["id"] for s in feat.invariants + feat.within if s["id"] not in idle]
    res["evidence"] = {"kind": "checked", "detail": f"checked up to {world.name}", "statements": ids}
    try:
        ledger_record(args.feature, feat.name, hashes(feat, vocab, world),
                      "checked", res["evidence"]["detail"], ids,
                      meta={"checked_run": {"max_states": args.max_states}}, idle=idle)   # 감사가 다시 돌릴 때 쓴다
    except GoetheError as e:
        return failed(res, e)
    return finish(res, 0)


def print_check(res):
    if "function" in res or "decision" in res:
        return function.print_check(res)
    if "feature" not in res:
        return
    w = res["world"]
    # 범위의 수는 표의 대상의 인스턴스 수다. JSON 의 키(orders, stocks)는 그대로 둔다(평가 반복 8바퀴의 오류 7, C-49)
    print(f"기능 {res['feature']}  (어휘 {res['vocabulary']}, 범위 {w['name']}: 대상의 인스턴스 {w['orders']}개)\n")

    print("[1/4] 닫힘 검사")
    c = res["closure"]
    for p in c["problems"]:
        print(f"  오류  {p['message']}")
    if not c["problems"] and c.get("table") == "reactions":
        print(f"  통과  받는 사건 {c['received']}개마다 reactions 표의 행이 있습니다")
    elif not c["problems"]:
        print(f"  통과  상태 {c['states']} × 수신 사건 {c['received']} = "
              f"{c['states'] * c['received']}칸이 모두 채워져 있습니다")

    for d in [d for d in res["diagnostics"] if d["code"] == "vocabulary-unused"]:
        print(f"  {d['label']}  {d['message']}")

    print("\n[2/4] 유한 범위 탐색")
    if "exploration" not in res:
        return
    x = res["exploration"]
    # at most 의 수가 탐색이 세는 상한을 넘으면(결정 334, C-63) 그 문장을 끝까지 지키지 못했으니 모두 보았다고 적지 않는다
    capped = any(d["code"] == "assumption-over-cap" for d in res["diagnostics"])
    if x["truncated"] or capped:
        print(f"  상태 {x['states']}개, 전이 {x['edges']}개까지만 확인했습니다")
    else:
        print(f"  도달 가능한 상태 {x['states']}개, 전이 {x['edges']}개를 모두 확인했습니다")
    for p in x["problems"]:
        print(f"  오류  [{p['who']}] {p['message']}")
        if p["trace"] is not None:
            print(f"        시나리오: {fmt_trace(p['trace'])}")
    idle = [d for d in res["diagnostics"] if d["code"] == "statement-uncompared"]
    if not x["problems"] and not capped:
        late = sum(1 for d in idle if d["location"]["section"] == "within")
        print(f"  통과  불변식 {x['invariants'] - len(idle) + late}개, 기한 {x['within'] - late}개의 조건, impossible 주장, 타이머 탈출, "
              f"담는 자리의 한계와 근거가 모든 상태에서 성립합니다")
    for d in [d for d in res["diagnostics"] if d["code"] in ("saturated", "scope-edge")]:
        print(f"  {d['label']}  {d['message']}")
        print(f"        시나리오: {fmt_trace(d['trace'])}")
    for d in [d for d in res["diagnostics"] if d["code"] == "bound-unreached"]:
        print(f"  {d['label']}  [{d['who']}] {d['message']}")
    for d in [d for d in res["diagnostics"] if d["code"] in ("unreached-cells", "never-received")] + idle:     # 글이 행이나 문장을 적는다(C-52)
        print(f"  {d['label']}  {d['message']}")
    for d in x["frontier"]:
        print(f"  {d['label']}  {d['message']}")

    print("\n[3/4] 행별 시나리오 (그 행이 실제로 쓰이는 가장 짧은 경우)")
    for r in res["rows"]:
        print(f"  #{r['row']:<3}{fmt_trace(r['trace'])}")
        print(f"       ⇒ {r['outcome']['text']}")

    print("\n[4/4] 예시 (사람이 답한 판별 질문)")
    for ex in res["examples"]:
        about = [d for d in res["diagnostics"] if d["location"].get("section") == "examples" and d["location"]["statement"] == ex["id"]]
        if ex["ok"]:
            print(f"  통과  {ex['id']}  {fmt_trace(ex['trace'])}  ⇒  {ex['expect']}")
        elif ex["diagnostic"]["code"] == "example-conflict":
            print(f"  {ex['diagnostic']['label']}  {ex['diagnostic']['message']}")
        for d in about:
            if d["code"] == "cited-false":      # expect 가 인용한 명제가 거짓이다(결정 407)
                print(f"  {d['label']}  [{ex['id']}] {d['message']}")
            elif d["code"] == "example-step-skipped":
                print(f"        {d['label']}  {d['message']}")
    if res["errors"]:
        return
    if not res["examples"]:
        print("  (없음)")

    if res["exit"]:
        print("\n결과: 실패. 위 오류를 해결해야 합니다.")
    else:
        print(f"\n결과: 통과. '{res['evidence']['detail']}' 증거를 장부에 기록했습니다.")
