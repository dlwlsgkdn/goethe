# -*- coding: utf-8 -*-
"""함수와 결정표의 의미 diff(명령 diff. 2단계의 마, 제안 문서 17.3 의 할 일 9).

기능의 diff 와 같은 네 덩이와 판정 줄을 낸다(diff.verdict 를 함께 쓴다). 동작은 이전 판의 범위가 연 입력마다의 결과로 견준다.
  결과의 차이  두 진술이 함께 받는 입력에서 결과가 다른 것. (이전의 갈래, 이후의 갈래)마다 처음 입력 하나와 그 수를 적는다
  보증의 변화  머리줄(입력, 결과 타입, refuses), requires 가 받는 입력, always 의 명제와 examples(기능의 규칙 그대로. 지우면
               약화), 승인 줄, 어휘와 범위, 부른 단위의 파일
  자체 검사    두 진술을 각자의 어휘와 범위로 check 한 문제. 범위가 바뀌었으면 새 진술은 이전 범위로도 본다
  예시         이전 진술의 examples 를 새 진술로 돌린 충돌
갈래의 식을 고쳤는데 견준 입력에서 결과가 모두 같으면 그 사실을 참고로 적는다. 열거하지 않은 입력은 견주지 않았다는 뜻이다."""
import os
from itertools import product

from .decision import same
from .diff import approval_change, called_changes, file_change, verdict
from .errors import GoetheError, WDViolation
from .fn_examples import answer_text, example_holds
from .formatter import WRITE
from .function import declared, enumerated, examine, load, problems, unit_calls, values_problems
from .registry import diag
from .result import add, failed, finish, new, place
from .syntax import in_file, parse_world, rel


def typed(f, args):
    """args 가 저마다 f 의 입력 타입의 값인가."""
    return all(x in declared(f.ptypes[p], f.vocab) for p, x in zip(f.params, args))


def accepted(f, args):
    """입력 args 를 f 가 받는가(입력 타입의 값이고 requires 가 성립). 다른 진술에서 온 입력이라 타입의 갈래부터 다를 수 있다."""
    if not typed(f, args):
        return False
    try:
        f.admit(args)
    except WDViolation:
        return False
    return True


def head_text(f):
    """머리줄에서 부르는 쪽이 보는 것: 입력과 타입, 결과 타입, 거절 사유."""
    return f.name + "(" + ", ".join(f"{p}: {f.ptypes[p]}" for p in f.params) + f") : {f.result}" + \
        (f", refuses {', '.join(f.refuses)}" if f.refuses else "")


def branch_of(f, args):
    try:
        got = f.matched(dict(zip(f.params, args)))
    except WDViolation:     # 조건의 값이 정해지지 않음. 결과의 글(answer)과 자체 검사가 그 까닭을 적는다
        return "정해지지 않음"
    return f.branch_name(got[0]) if len(got) == 1 else f"맞는 {f.ROW} {len(got)}개"


def outcome(f, args):
    """입력 args 의 결과와 그것을 낸 갈래의 글."""
    got = f.answer(args)
    if got[0] == "none":
        return got, answer_text(got)
    return got, f"{answer_text(got)}  ({branch_of(f, args)})"


def by_input(old, g):
    """이전 진술의 입력의 차례로 둔 값들을 새 진술의 차례로 옮기는 함수. 두 진술의 입력의 이름이 같을 때만 쓴다. 입력은 이름으로 견준다(결정 483)."""
    at = [old.params.index(p) for p in g.params]
    return lambda args: tuple(args[i] for i in at)


def row_conds(b):
    """결정표의 행 b 의 칸마다의 조건. 읽을 때 any 가 아닌 칸의 조건을 왼쪽부터 and 로 이었으므로(decision.read_row) 그 수만큼 푼다."""
    cond, out = b["cond"], []
    for _ in range(sum(c != "any" for c in b["cells"]) - 1):
        _, cond, last = cond
        out.append(last)
    return out + [cond]


def rules(f):
    """갈래의 조건과 결과, requires 의 식. 두 진술의 식을 고쳤는지 볼 때 쓴다(줄바꿈, 빈칸, 남는 괄호, 인자의 차례는 보지 않는다). 갈래와
    행의 차례에는 뜻이 없으므로 보지 않고, 결정표의 행은 칸마다의 조건으로 보아 열의 차례도 보지 않는다(결정 483)."""
    return sorted(repr((sorted(repr(same(c)) for c in row_conds(b)) if "cells" in b else same(b["cond"]), b["refused"] or same(b["value"])))
                  for b in f.branches), same(f.requires)


def guarantees(old, g, at, inputs):
    """머리줄, 받는 입력, 명제, 승인 줄의 변화. 받는 입력이 줄거나 명제를 지우면 약화다."""
    out = []
    a, b = head_text(old), head_text(g)
    if a != b:
        out.append(diag("signature-changed", at, before=a, after=b))
    if inputs is not None:
        turn = by_input(old, g)
        lost = [x for x in inputs if accepted(old, x) and not accepted(g, turn(x))]
        more = [x for x in inputs if accepted(g, turn(x)) and not accepted(old, x)]
        if lost:
            out.append(diag("inputs-removed", dict(at, section="requires"), id="requires", n=len(lost),
                            input=old.shown(lost[0])))
        if more:
            out.append(diag("inputs-added", dict(at, section="requires"), id="requires", n=len(more),
                            input=old.shown(more[0])))
    io, inw = ({s["id"]: s for s in f.always} for f in (old, g))
    for sid in sorted(set(io) | set(inw)):
        where = dict(at, section="always", statement=sid)
        if sid not in inw:
            out.append(diag("statement-removed", where, id=sid, text=WRITE(io[sid]["expr"])))
        elif sid not in io:
            out.append(diag("statement-added", dict(where, line=inw[sid]["line"]), id=sid,
                            text=WRITE(inw[sid]["expr"])))
        elif same(io[sid]["expr"]) != same(inw[sid]["expr"]):
            out.append(diag("statement-changed", dict(where, line=inw[sid]["line"]), id=sid))
    before, after = ({u.name: u for u in unit_calls(x)} for x in (old, g))
    return out + answers(old, g, at) + approval_change(old, g, at) + called_changes(before, after)


def call_key(f, x):
    """예시 x 의 부름을 견줄 꼴: 입력의 이름과 값. call_text 는 머리줄의 차례로 적은 글이라 입력의 차례만 바꿔도 달라진다(결정 484, 49-2)."""
    return sorted(zip(f.params, x["args"]), key=lambda p: p[0])


def answers(old, g, at):
    """사람이 답한 예시의 변화. 기능의 예시와 같은 규칙이다(지우면 약화. diff.stmt_index)."""
    out = []
    a, b = ({x["id"]: x for x in f.examples} for f in (old, g))
    for sid in sorted(set(a) | set(b)):
        where = dict(at, section="examples", statement=sid)
        if sid not in b:
            out.append(diag("statement-removed", where, id=sid, text=a[sid]["call_text"]))
            continue
        where["line"] = b[sid]["line"]
        if sid not in a:
            out.append(diag("statement-added", where, id=sid, text=b[sid]["call_text"]))
            continue
        if call_key(old, a[sid]) != call_key(g, b[sid]):
            out.append(diag("statement-changed", where, id=sid))
        if a[sid]["expect_text"] != b[sid]["expect_text"]:
            out.append(diag("clause-changed", where, id=sid, clause="expect", before=a[sid]["expect_text"],
                            after=b[sid]["expect_text"]))
    return out


def run_unit_diff(args):
    res = new("diff")
    try:
        old, world = load(args.old, args.world)
        g, world_new = load(args.new, args.world)
        changes, cmp_world, unread = [], world, None
        c = file_change("vocabulary", old.vocab.path, g.vocab.path)
        if c:
            changes.append(diag("vocabulary-changed", c[0], **c[1]))
        c = file_change("world", world.path, world_new.path)
        if c:
            changes.append(diag("world-changed", c[0], **c[1]))
        if any(c["code"] == "vocabulary-changed" for c in changes):
            try:        # 새 진술은 새 어휘로 이전 범위를 읽어 이전 범위에서도 검사한다
                cmp_world = in_file("world", world.path, parse_world, world.path, g.vocab, True)
                cmp_world.path = world.path
            except GoetheError as e:
                unread = e.diagnostics[0].message
        same_inputs = sorted(old.params) == sorted(g.params)      # 차례만 다르면 견준다(결정 483. 예전에는 입력이 다르다며 견주지 않았다)
        inputs = list(product(*[enumerated(old, p, world) for p in old.params])) if same_inputs else None
    except GoetheError as e:
        return failed(res, e)
    res.update(old=os.path.basename(args.old), new=os.path.basename(args.new), unit={"kind": g.KIND, "name": g.name})
    at = {"file": rel(g.path), "role": "feature"}
    res["behaviour"], res["compared"] = None, None
    differ = False
    if inputs is None:
        add(res, diag("behaviour-uncompared", at, form="signature", before=head_text(old), after=head_text(g)))
    else:
        turn = by_input(old, g)
        both = [x for x in inputs if accepted(old, x) and accepted(g, turn(x))]
        found = {}
        for x in both:
            (a, before), (b, after) = outcome(old, x), outcome(g, turn(x))
            if a != b:
                key = (branch_of(old, x), branch_of(g, turn(x)))
                item = found.setdefault(key, {"input": dict(zip(old.params, x)), "input_text": old.shown(x),
                                              "before": before, "after": after, "inputs": 0})
                item["inputs"] += 1
        res["behaviour"], res["compared"] = list(found.values()), len(both)
        for item in res["behaviour"]:
            item["diagnostic"] = add(res, diag("behaviour-changed", at, trace_text=item["input_text"]))
        differ = bool(found)
        same_but = not found and both and rules(old) != rules(g)
        res["rules_only"] = add(res, diag("rules-changed", at, noun=g.ROW, n=len(both))) if same_but else None
    res["guarantees"] = [add(res, d) for d in guarantees(old, g, at, inputs) + changes]
    changed = differ or any(d["code"] != "approval-reset" for d in res["guarantees"])
    probs = problems(examine(old, world))
    conflicts = []      # 이전 예시를 새 진술로 본 충돌 (예시, 새 진술의 결과). 자체 검사보다 먼저 셈하고 뒤에 적는다
    for x in old.examples:
        text = "입력이 달라 부르지 못함"
        if sorted(old.params) == sorted(g.params):
            given = dict(zip(old.params, x["args"]))
            y = dict(x, args=[given[p] for p in g.params])
            out = [p for p in g.params if given[p] not in declared(g.ptypes[p], g.vocab)]
            if not out:
                if example_holds(g, y, old):
                    continue
                text = answer_text(g.answer(y["args"]))
            else:       # 입력은 같은데 값이 새 타입에 없음. 예전에는 입력이 다르다고 했다(결정 484)
                text += f"({', '.join(f'{p} 의 값 {given[p]} 은(는) 새 타입 {g.ptypes[p]} 의 값이 아님' for p in out)})"
        conflicts.append((x, text))
    # 이전 예시와 같은 새 예시는 충돌로 적을 것만 여기서 다시 적지 않는다(기능의 diff 와 같음). 이전 예시의 expect 는 이전 쪽의 단위로 읽으므로
    # (example_holds), 그 단위의 셈이 바뀌어 새 check 에서만 어긋나는 예시는 여기서 나온다(결정 484. 예전에는 어디에도 나오지 않았다)
    told = [(x["id"], call_key(old, x), x["expect_text"]) for x, _ in conflicts]
    mine = examine(g, world_new)
    mine["examples"] = [(x, d) for x, d in mine["examples"] if (x["id"], call_key(g, x), x["expect_text"]) not in told]
    probs += problems(mine)
    if any(c["code"] == "world-changed" for c in changes):
        # 범위를 줄여 실패를 감추지 못하게 새 진술을 이전 범위에서도 본다(기능의 diff 와 같음)
        if unread is None:      # 이전 범위가 새 진술의 입력 타입을 열지 않을 수 있다(입력의 타입을 바꾼 경우 따위)
            unread = next((e.diagnostics[0].message for e in values_problems(g, cmp_world)), None)
        if unread is None:
            probs += problems(dict(examine(g, cmp_world), examples=[]))
        else:
            probs.append(diag("old-world-unexplored", at, world=rel(world.path), reason=unread))
    res["self_check"], keys = [], set()
    for p in probs:
        k = (p["code"], p["message"], p["location"]["file"], p["location"]["line"])
        if k not in keys:
            keys.add(k)
            res["self_check"].append(add(res, p))
    res["conflicts"] = [add(res, diag("example-conflict", dict(at, section="examples", statement=x["id"]), id=x["id"],
                                      trace_text=x["call_text"], expect=x["expect_text"], actual=text)) for x, text in conflicts]
    res["changed"] = changed
    res["weakened"] = sorted({d["params"]["id"] for d in res["guarantees"] if d["label"] == "약화"})
    return finish(res, 1 if (res["self_check"] or res["conflicts"] or res["weakened"]) else 0)


def print_unit_diff(res):
    print(f"의미 diff: {res['old']} → {res['new']}\n")
    print("결과의 차이")
    for d in res["diagnostics"]:
        if d["code"] == "behaviour-uncompared":
            print(f"  {d['label']}  {d['message']}")
    for x in res["behaviour"] or []:
        print(f"  입력: {x['input_text']}" + (f"  (이런 입력 {x['inputs']}가지)" if x["inputs"] > 1 else ""))
        print(f"    이전: {x['before']}")
        print(f"    이후: {x['after']}")
    if res["behaviour"] == [] and not res["compared"]:
        print("  견줄 입력이 없습니다. 이전 범위가 연 입력 가운데 두 진술이 함께 받는 것이 없습니다.")
    elif res["behaviour"] == []:
        print(f"  없음. 두 진술이 함께 받는 열거한 입력 {res['compared']}가지에서 결과가 같습니다.")
    if res.get("rules_only"):
        print(f"  {res['rules_only']['label']}  {res['rules_only']['message']}")
    print("\n보증의 변화")
    for d in res["guarantees"]:
        print(f"  {d['label']}  {d['message']}")
    if not res["guarantees"]:
        print("  없음")
    hint = "각자의 어휘와 범위로"
    if any(d["code"] == "world-changed" for d in res["guarantees"]) and \
            not any(p["code"] == "old-world-unexplored" for p in res["self_check"]):
        hint += ". 범위가 바뀌어 새 진술은 이전 범위로도 봄"
    print(f"\n두 진술의 자체 검사 ({hint})")
    for p in res["self_check"]:
        print(f"  {p['label']}  {place(p)}{p['message']}")
    if not res["self_check"]:
        print("  통과")
    print("\n사람이 이전에 답한 예시와의 충돌")
    for d in res["conflicts"]:
        print(f"  {d['label']}  {d['message']}")
        print(f"        새 진술: {d['params']['actual']}")
    if not res["conflicts"]:
        print("  없음")
    said = verdict(res)
    if said == "동치":      # 열거하지 않은 입력은 견주지 않았다(위의 참고)
        said += f" (열거한 입력 {res['compared']}가지에서)"
    print(f"\n판정: {said}" + (" (사람의 재승인이 필요합니다)" if res["changed"] else ""))
