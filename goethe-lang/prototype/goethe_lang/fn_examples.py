# -*- coding: utf-8 -*-
"""함수와 결정표의 examples 절: 사람이 판별 질문에 답한 기록(2단계의 마. 제안 문서 3절, 9절).

  examples
    E1  call: Discount(subtotal: 50000, kind: Rate)
        expect: result equals 5000
    E2  call: Divide(a: 1, b: 0)
        expect: refused DivisionByZero

기능의 예시(trace 와 expect)와 짝이다. 부르는 꼴은 식의 부름과 같아 인자마다 이름을 붙이고(결정 116), 값은 리터럴(정수, 열거
값, yes, no)이며 입력 타입의 값이어야 한다. expect 는 always 의 명제처럼 입력과 result 를 읽는 조건이거나 'refused <사유>' 다.
절은 적지 않아도 된다(부록의 [ examples ]). 범위가 열지 않은 입력도 적을 수 있다. 사람이 답한 것이므로 진술을 고칠 때 이
절은 고치지 않는다(guide-ai.md 8절의 금지되는 수리)."""
import re

from .errors import GoetheError, WDViolation
from .model import show_value
from .registry import diag
from .result import add
from .syntax import check_none, check_twice, parse_expr, parse_stmts


def read_examples(f, lines, errs):
    """examples 절의 줄들을 읽어 f.examples 에 [{id, line, args, call_text, expr, refused, expect_text, expect_line}] 로 둔다."""
    v = f.vocab
    check_none(lines, "examples", errs, f.at(None))
    for s in parse_stmts(lines, "examples", errs):
        with errs.item():
            at = f.at(s["line"], section="examples", statement=s["id"])
            m = re.match(r"^call:\s*(\S.*)$", s["text"])
            if m is None or set(s["clauses"]) != {"expect"} or not s["clauses"]["expect"]:
                raise f.form_error(at, "example-form", id=s["id"], name=f.name)
            check_twice(s, at, errs)
            if any(x["id"] == s["id"] for x in f.always + f.examples):
                raise GoetheError("duplicate-statement-id", at, form=f.KIND, id=s["id"])
            args = read_call(f, m.group(1), s["id"], at)
            text = s["clauses"]["expect"]
            eat = dict(at, line=s["clause_lines"].get("expect"))
            x = {"id": s["id"], "line": s["line"], "args": args, "expr": None, "refused": None, "expect_text": text,
                 "call_text": call_text(f, args), "expect_line": eat["line"]}
            word = re.match(r"^refused\b\s*(.*)$", text)
            if word:
                if word.group(1) not in f.refuses:
                    raise f.form_error(eat, "example-refused", id=s["id"], word=word.group(1) or "(없음)",
                                       words=", ".join(f.refuses) or "없음")
                x["refused"] = word.group(1)
            else:
                x["expr"] = parse_expr(text, v.enums, at=eat, names=v.names, grammar=2, cond=True,
                                       bound=tuple(f.params) + ("result",))
            f.examples.append(x)


def read_call(f, text, sid, at):
    """'<이름>(<입력>: <값>, …)' 의 값들(입력의 차례)."""
    from .function import declared
    v = f.vocab

    def bad(why, **kw):
        return f.form_error(at, "example-" + why, id=sid, name=f.name, **kw)
    e = parse_expr(text, v.enums, at=at, names=v.names, grammar=2, cond=False, bound=tuple(f.params))
    if e[0] != "call" or e[1] != f.name or len(e) < 4 or sorted(map(str, e[3])) != sorted(f.params):
        raise bad("call", params=", ".join(f"{p}: <값>" for p in f.params))
    given = dict(zip(e[3], e[2]))
    out = []
    for p in f.params:
        a, ty = given[p], f.ptypes[p]
        x = a[1] if a[0] in ("num", "var") else None
        if x is None or ty not in v.broken_types and x not in declared(ty, v):      # 읽지 못한 타입의 선언은 어휘가 알린다
            raise bad("value", param=p, type=ty)
        out.append(x)
    return out


def call_text(f, args):
    return f"{f.name}(" + ", ".join(f"{p}: {x}" for p, x in zip(f.params, args)) + ")"


def answer_text(got):
    """f.answer 의 결과를 적는 글: 값, 'refused <사유>', '값이 정해지지 않음: …'."""
    kind, x = got
    return show_value(x) if kind == "value" else f"refused {x}" if kind == "refused" else f"값이 정해지지 않음: {x}"


def comparable(written, f, out):
    """진술 f 의 결과 out 을 진술 written 의 결과 타입의 값과 견줄 수 있는가. 수는 수끼리, 이름은 같은 타입이거나 그 타입에 있는
    이름일 때다. 'result is not 0' 은 이름과 견주면 늘 참이라 타입이 달라진 것을 알리지 못한다."""
    from .function import declared
    if (written.result in written.vocab.types) != isinstance(out, int):
        return False
    return isinstance(out, int) or written.result == f.result or out in declared(written.result, written.vocab)


def example_holds(f, x, written=None, got=None):
    """예시 x 가 진술 f 에서 성립하는가. written 은 예시를 적은 진술이다(없으면 f). diff 가 이전 진술의 예시를 새 진술로 볼 때 expect
    의 식은 적은 쪽의 어휘와 부른 단위로 읽는다(새 진술이 그 단위를 부르지 않을 수 있음). 결과의 타입이 달라져 견줄 수 없으면
    성립하지 않는다. got 은 그 입력의 결과 (갈래, 답)를 이미 셈했을 때의 것이다."""
    kind, out = got or f.answer(x["args"])
    if x["refused"] is not None:
        return kind == "refused" and out == x["refused"]
    if kind != "value" or written is not None and not comparable(written, f, out):
        return False
    try:
        return (written or f).holds(x["expr"], dict(zip(f.params, x["args"]), result=out))
    except (WDViolation, GoetheError):
        return False


def conflict(f, x):
    """예시 x 가 성립하지 않음을 알리는 진단. 기능의 예시와 같은 example-conflict 다."""
    return diag("example-conflict", f.at(x["line"], section="examples", statement=x["id"]), id=x["id"],
                trace_text=x["call_text"], expect=x["expect_text"], actual=answer_text(f.answer(x["args"])))


def example_item(res, x, d):
    """결과의 examples 의 항목. d 는 충돌의 진단이나 None 이다."""
    return {"id": x["id"], "line": x["line"], "ok": d is None, "call": x["call_text"], "expect": x["expect_text"],
            "diagnostic": None if d is None else add(res, d)}


def print_examples(items):
    """예시마다 통과나 충돌 한 줄. 충돌이면 지금 진술의 결과를 그 아래에 적는다."""
    for x in items:
        if x["ok"]:
            print(f"  통과  {x['id']}  {x['call']}  ⇒  {x['expect']}")
        else:
            d = x["diagnostic"]
            print(f"  {d['label']}  {d['message']}")
            print(f"        지금 진술: {d['params']['actual']}")
