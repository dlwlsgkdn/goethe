# -*- coding: utf-8 -*-
"""펼친 꼴을 보는 명령 expand(결정 106의 4, 제안 문서 8절 "핵심 꼴로 펼치기". 2단계의 마).

검사기가 판정하는 꼴을 그대로 보인다. 읽기만 하고 판정하지 않으므로 check 를 통과하지 못하는 진술도 펼치고, 종료 코드는 0 이다.
  기능      표의 행마다 전이 하나(조건, 갱신 묶음, 내보냄 목록, 다음 상태)나 전이 없는 끝 하나(core.expand 의 차례)
  함수      갈래마다 조건 하나와 결과 하나(또는 거절 하나)의 쌍
  결정표    행마다 같은 쌍. 조건은 칸 모두의 논리곱이다
내보냄은 행에 적은 차례로 적지만 그 차례에 뜻은 없다(결정 341. check 의 행별 시나리오는 글의 차례다). 갱신 묶음에는 내보낸 사건의 효과(어휘의 effect:)가
함께 들고, 그 갱신에는 어느 내보냄이 낳은 것인지 적는다. 효과가 읽는 사건의 인자와 값은 그 내보냄에 적은 것으로 바꾸어 적는다. impossible 행에는 근거로 든 문장의 글을 적는다.
기능의 머리 아래에는 적지 않아도 정해지는 것 둘(model.unwritten)을 한 번만 적는다(결정 337, C-64). 그 아래에 펼친 꼴을 읽는 법도
한 번만 적는다(reading, C-72)."""
from . import core
from .errors import GoetheError
from .formatter import Writer
from .function import is_unit, load as load_unit
from .ir import sentence_texts, walk
from .lint import load
from .model import unwritten, unwritten_lines
from .result import failed, finish, new, warn
from .table import REST

W = Writer()
EMPTY = "(없음)"


def value(e, foreach):
    """값의 식. core.EACH 는 for every 의 지금 원소다."""
    return foreach[0] if e == core.EACH else W.arg(e)


def every(foreach, var):
    """for every 의 머리. 6칸 행은 (이름, 대상의 목록 필드)이고 새 꼴은 (이름, 모음의 식)이다."""
    if foreach is None:
        return ""
    v, coll = foreach
    return f"for every {v} in {W.coll(coll) if isinstance(coll, tuple) else f'{var}.{coll}'}: "


def conditions(x, c, table, partner):
    """조건의 논리곱의 항들. 상태(reactions 표에는 없음), 사건, when 칸이다."""
    out = []
    if x.cond.states != (REST,):
        path = f"{c.var}.{c.state_field}"
        out.append(f"{path} equals {x.cond.states[0]}" if len(x.cond.states) == 1 else
                   f"{path} is one of {', '.join(x.cond.states)}")
    evs = x.cond.events
    out.append(f"사건 is {evs[0]}" if len(evs) == 1 else f"사건 is one of {', '.join(evs)}")
    if x.cond.guard is not None:
        out.append(W.prop(x.cond.guard))
    if partner:
        out.append(f"조건 행 {', '.join('#' + str(n) for n in partner)} 이(가) 하나도 성립하지 않음")
    return out


def emit_text(e, var):
    pairs = [f"{n}: {value(a, e.foreach)}" for n, a in e.args if e.named or n != core.LINE]
    pairs = pairs or [f"{var}: {var}"]      # 어휘에 선언하지 않은 사건(결정 190)은 대상 하나를 싣는다
    pairs += [f"{n}: {value(a, e.foreach)}" for n, a in e.values]
    return every(e.foreach, var) + f"{e.event}({', '.join(pairs)})"


def based(e):
    """식 e 와, 그 맨 바깥의 since 를 뗀 글(없으면 빈 글). 근거는 갱신의 새 값 전체의 것이라 줄 끝에 적는다."""
    return (e[1], f" since {', '.join(e[2])}") if e[0] == "since" else (e, "")


def reads(e):
    """식 e 가 맨 이름으로 읽는 것들. 인자 없는 정의도 이름만으로 적힌다."""
    return {n[1] for n in walk(e) if n[0] == "var" or n[0] == "call" and not n[2]}


def names(e):
    """식 e 에 적힌 이름들(읽는 것과 묶는 것)."""
    return reads(e) | {n[1] for n in walk(e) if n[0] in ("forall", "forsome")} | {n[2] for n in walk(e) if n[0] == "sum"}


def filled(e, given):
    """식 e 가 읽는 이름을 given(이름 → 식)으로 바꾼 식. e 안의 sum of 와 for every, for some 이 묶는 이름은 그대로이고, 넣는
    식이 그 이름을 읽으면 묶는 쪽의 이름을 바꾼다."""
    if isinstance(e, list):
        return [filled(x, given) for x in e]
    if not isinstance(e, tuple) or not e:
        return e
    if e[0] == "var":
        return given.get(e[1], e)
    if e[0] in ("sum", "forall", "forsome"):
        bound = e[2] if e[0] == "sum" else e[1]
        body = (e[1], e[4]) if e[0] == "sum" else (e[3],)
        name, inside = bound, {k: x for k, x in given.items() if k != bound}
        # 새 이름은 넣는 식이 읽는 이름도, 몸이 이미 쓰는 이름도 아니어야 한다
        while any(name in reads(x) for x in inside.values()) or \
                name != bound and any(name in names(x) for x in body if x is not None):
            name += "2"
        if name != bound:
            inside[bound] = ("var", name)
        if e[0] == "sum":
            return ("sum", filled(e[1], inside), name, filled(e[3], given), filled(e[4], inside))
        return (e[0], name, filled(e[2], given), filled(e[3], inside))
    return tuple(filled(x, given) for x in e)


def effect(u, emit, form, updates):
    """내보냄 emit 의 효과 u 의 (대상, 양, for every 의 이름과 모음). 효과는 어휘의 것이라 사건의 인자와 값의 이름으로 적혀 있다.
    걸음(model)과 같게 그 내보냄에 적은 식을 넣는다. 지금 문법(6칸 행)의 효과는 인자만 이름으로 읽는다. 이 내보냄의 효과들
    (updates)이 읽는 인자 없는 정의가 for every 의 이름과 같으면 그 이름을 바꾼다."""
    args = emit.args + (emit.values if form == 2 else ())
    loop, new = emit.foreach, emit.foreach and emit.foreach[0]
    if loop is not None:
        free = {n for v in updates if v.via == u.via for e in (v.target, v.amount) for n in reads(e)} - {n for n, _ in args}
        taken = {n for _, a in args if a != core.EACH for n in names(a)}
        while new in free or new != loop[0] and new in taken:
            new += "2"
    each = {} if loop is None or new == loop[0] else {loop[0]: ("var", new)}
    given = {n: ("var", new) if a == core.EACH else filled(based(a)[0], each) for n, a in args}
    return filled(u.target, given), filled(u.amount, given), loop and (new, loop[1])


def update_texts(x, var):
    """갱신 묶음의 줄들. 같게 적은 대상의 같은 필드에 닿는 늘림과 줄임은 한 갱신으로 더한다(결정 114)."""
    out, at = [], {}
    for u in x.updates:
        emit = x.emits[u.via] if u.via is not None else None
        target, amount, loop = (u.target, u.amount, None) if emit is None else effect(u, emit, x.form, x.updates)
        field = W.term(("field", target, u.field))
        why = f"  ({emit.event} 의 효과)" if emit is not None else ""
        amount, since = based(amount)
        why = since + why
        if u.op == "=":
            out.append({"field": field, "loop": "", "value": W.prop(amount), "why": why})
            continue
        amount = W.term(amount) if u.foreach is None else \
            f"(sum of {W.term(amount)} for {u.foreach[0]} in {W.coll(u.foreach[1])})"
        key = (field, every(loop, var))
        if key in at:
            at[key]["value"] += f" {u.op} {amount}"
            at[key]["why"] += "" if why in at[key]["why"] else why
        else:
            at[key] = {"field": field, "loop": key[1], "value": f"{field} {u.op} {amount}", "why": why}
            out.append(at[key])
    return [f"{o['loop']}{o['field']} := {o['value']}{o['why']}" for o in out]


def entry(x, feat, c, texts):
    """표의 행 하나의 펼친 꼴."""
    name = f"{feat.name}#{x.id}"
    if isinstance(x, core.End):
        partner = None
        if x.kind == "impossible":
            cells = [c.cells[s, e] for s in x.cond.states for e in x.cond.events]
            if any(core.impossible_pair(cell) is x for cell in cells):
                partner = sorted({t.id for cell in cells for t in cell if t is not x}, key=int)
        out = {"id": x.id, "kind": x.kind, "name": name, "line": x.line,
               "condition": conditions(x, c, feat.table, partner)}
        if x.kind == "impossible":
            out["since"] = [{"id": s, "text": texts.get(s, "")} for s in x.since]
        else:
            out["handler"] = x.handler
        return out
    nxt = None if feat.table == "reactions" else f"{c.var}.{c.state_field} := {x.next}" if x.next is not None else ""
    return {"id": x.id, "kind": x.kind, "name": name, "line": x.line, "condition": conditions(x, c, feat.table, None),
            "updates": update_texts(x, c.var), "emits": [emit_text(e, c.var) for e in x.emits], "next": nxt}


def branch(f, b):
    """함수의 갈래나 결정표의 행 하나의 펼친 꼴."""
    items = []

    def split(e):       # 칸(과 and 로 이은 갈래의 조건)의 항들
        if e[0] == "and":
            split(e[1])
            split(e[2])
        else:
            items.append(W.prop(e))
    if b["cond"] is not None:
        split(b["cond"])
    return {"id": str(b["no"]) if b["no"] is not None else None, "kind": f.KIND, "line": b["line"],
            "name": f.name + (f"#{b['no']}" if b["no"] is not None else ""), "condition": items,
            "result": None if b["refused"] else W.prop(b["value"]), "refused": b["refused"]}


def run_expand(args):
    res = new("expand")
    try:
        if is_unit(args.feature):
            f, _ = load_unit(args.feature, args.world)
            res["unit"] = {"kind": f.KIND, "name": f.name}
            res["entries"] = [branch(f, b) for b in f.branches]
            return finish(res, 0)
        vocab, feat, world, ws = load(args.feature, args.world)
    except GoetheError as e:
        return failed(res, e)
    warn(res, ws)
    c = core.expand(feat, vocab)
    res["feature"], res["table"] = feat.name, feat.table
    law = unwritten(vocab, world)
    if law:
        res["unwritten"] = law
    texts = sentence_texts(feat)
    res["entries"] = [entry(x, feat, c, texts) for x in c.entries]
    return finish(res, 0)


def print_block(label, lines):
    """이름표와 그 줄들. 이름표는 한글이라 두 칸씩 세어 맞춘다."""
    pad = " " * (11 - 2 * len(label.replace(" ", "")) - label.count(" "))
    for i, s in enumerate(lines or [EMPTY]):
        print(f"  {label}{pad}{s}" if i == 0 else " " * 13 + s)


def reading(entries):
    """펼친 꼴을 읽는 법의 줄들. 그것이 걸리는 전이가 있을 때만 적는다(C-72, 평가 반복 19바퀴의 오류 10). 한 갱신 묶음의 줄은 저마다
    "새 값 := 이전 값 + 양" 이라, 같은 필드에 닿는 줄이 여럿이거나 for every 가 같은 필드에 여러 번 닿으면 하나만 남는 것처럼 읽힌다
    (결정 114. 부록 바의 4). 내보냄의 번호는 차례처럼 읽힌다(결정 341. 부록 바의 5)."""
    out = []
    if any(len(x.get("updates") or ()) > 1 or any(u.startswith("for every ") for u in x.get("updates") or ()) for x in entries):
        out.append("한 갱신 묶음이 같은 필드에 여러 번 닿으면(줄이 여럿이거나 for every) 늘리고 줄인 양을 모두 더합니다")
    if any(len(x.get("emits") or ()) > 1 for x in entries):
        out.append("내보냄의 번호는 차례가 아닙니다. 한 행이 내보내는 사건들의 차례에는 뜻이 없습니다")
    return out


def joined(items):
    """조건의 항들을 and 로 이은 줄들. 항이 하나면 괄호 없이 적는다."""
    if len(items) <= 1:
        return items or ["참"]
    return [("and " if i else "") + f"({x})" for i, x in enumerate(items)]


def print_expand(res):
    if "entries" not in res:
        return
    unit = res.get("unit")
    if unit:
        print({"function": "함수 ", "decision": "결정표 "}[unit["kind"]] + unit["name"] + "  (조건과 결과의 쌍)")
    else:
        print(f"기능 {res['feature']}  ({res['table']} 표를 펼친 꼴)")
        if res.get("unwritten"):
            print_block("적지 않음", unwritten_lines(res["unwritten"]))
        how = reading(res["entries"])
        if how:
            print_block("읽는 법", how)
    for x in res["entries"]:
        kind = {"transition": "전이", "ignored": "전이", "impossible": "끝", "handled": "끝", "function": "갈래",
                "decision": "행"}[x["kind"]]
        print(f"\n{kind} {x['name']}" + (f"  ({x['kind']})" if x["kind"] in ("ignored", "impossible", "handled") else ""))
        print_block("조건", joined(x["condition"]))
        if x["kind"] in ("function", "decision"):
            print_block("거절" if x["refused"] else "결과", [x["refused"] or x["result"]])
        elif x["kind"] == "impossible":
            print_block("의무", ["근거가 성립하는 모든 상태에서 조건이 거짓입니다. 전이가 없습니다"])
            print_block("근거", [f"{s['id']}  {s['text']}".rstrip() for s in x["since"]])
        elif x["kind"] == "handled":
            print_block("의무", [f"기능 {x['handler']} 이(가) 같은 칸을 처리합니다. 전이가 없습니다"])
        else:
            print_block("갱신 묶음", x["updates"])
            print_block("내보냄", [f"{i}. {t}" for i, t in enumerate(x["emits"], 1)])
            if x["next"] is not None:
                print_block("다음 상태", [x["next"] or "이전 상태 그대로"])
