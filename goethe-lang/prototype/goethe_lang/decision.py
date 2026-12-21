# -*- coding: utf-8 -*-
"""2단계의 결정표(제안 문서 7절, 17.3 의 나. C-54 나).

결정표 파일은 머리줄 'decision <이름>(<입력>: <타입>, …) : <결과 타입>     uses <어휘>  grammar: 2', 승인 줄, 그리고 절
table, always 의 차례다(부록의 decision. requires 와 refuses 는 없다). table 의 첫 줄은 머리 행 '| # | <살펴볼 식> | … |
result |' 이고, 그 아래 행마다 번호, 머리의 식마다 칸 하나, result 를 적는다.

칸은 'any'(보지 않음), '<비교> <항>'(at least, at most, more than, less than, equals, is not), 'is one of <값>, …', 결정표의
칸에 한해 'between <항> and <항> inclusive'(평가 반복 2바퀴의 설계 변경 3-2 의 (가)), 값 하나(열거 값, 정수 리터럴, yes, no.
equals 로 읽음)다. 머리가 조건이면(2-2 의 (가)) 칸은 yes, no, any 뿐이다. 머리의 식은 조건의 자리라 between, whenever,
exactly when 을 받지 않는다(결정 120, 137).

read 가 행마다 칸의 조건을 and 로 이은 조건 하나(칸이 모두 any 이면 None)와 result 하나로 펼친다(8절 "핵심 꼴로
펼치기"의 "함수와 결정표"). 판정은 function 의 것을 그대로 쓴다(Decision 은 Function 을 이어받는다). since guard 는 그 행의
칸 모두를 가리키고(결정 111) result 칸의 맨 바깥에 하나만 적는다(함수의 when 갈래의 값과 같은 가장 좁은 꼴).

선택 규칙(결정 118, 134): 살피는 식이 하나뿐이고 행이 다섯 이하인 결정표는 오류다(decision-choice). 살피는 식은 any 가
아닌 칸이 있는 머리의 식이다(모든 칸이 any 인 열은 보지 않으므로 세지 않음)."""
import re

from .errors import GoetheError
from .expr import BOOL_TAGS, Parser2
from .ir import walk
from .function import Function, NAME, read_always, read_header, read_vocab, result_kind, sections
from .numeric import BOOL, Units, resolve_calls, zero_divisors
from .registry import lookup, part
from .syntax import CONSTRUCTS, Collect, bare_calls, check_place, grammar_mark, grammar_of, numbered, read_lines

HEADER = re.compile(r"^decision\s+(\S+?)\s*\((.*)\)\s*:\s*(.+?)\s+uses\s+([A-Za-z_][A-Za-z0-9_]*)(?:\s+grammar:\s*\S*)?\s*$")
SECTIONS = ("table", "always")
# 결정표에 아직 받지 않는 절(판별 질문의 답)
LATER = {"examples": ("examples 절(판별 질문의 답, 3절)", "결정표의 판별 질문과 함께. 2단계의 마, 제안 문서 17.3")}
CHOICE_ROWS = 5     # 결정 134: 식 하나만 살피는 결정표는 행이 이보다 많아야 한다
# 칸의 첫 낱말. 비교와 is one of, between
CELL_WORDS = (("at", "least"), ("at", "most"), ("more", "than"), ("less", "than"), ("equals",), ("is", "not"),
              ("is", "one", "of"), ("between",))
LITERAL = re.compile(r"^-?\d+$")


class Decision(Function):
    """결정표 하나. heads 는 머리 행의 식 [{expr, text, cond}] 이고, branches 는 펼친 행 [{no, cond, value, refused,
    line, text, cells}] 이다. cells 는 머리마다 칸의 글(any 는 None)이다."""
    KIND, NOUN, ROW, WD = "decision", "결정표", "행", "dc"
    USES = {"head": "머리 행의 식", "cell": "칸", "always": "always 의 명제"}
    BARE = "칸이 모두 any 인 행의 result 칸"   # since guard 를 적지 못하는 값의 자리(function.divisor_place)

    def __init__(self, path):
        super().__init__(path)
        self.heads, self.table_line, self.head_line = [], None, None
        self.call_cells = []    # 부름인 머리 아래의 yes, no 칸 [(자리, 행, 글, 머리)]. 부름의 종류는 resolve 뒤에 본다

    def fpart(self, piece, **kw):
        """결정표의 조각이 있으면 그것을, 없으면 함수의 같은 조각(글이 같은 것)을 쓴다."""
        if piece in lookup("decision-form").parts:
            return part("decision-form", piece, **kw)
        return part("function-form", piece, **kw)

    def branch_name(self, b):
        return f"행 {b['no']}"

    def branch_at(self, b):
        return self.at(b["line"], section="table", row=str(b["no"]))

    def rows_at(self):
        return self.at(self.table_line, section="table", row=None)

    def head_at(self):
        """머리 행의 자리. 머리 행의 줄을 읽기 전(머리 행이 없음)에는 table 의 줄이다(독립 검토 RD-1: 예전에는 늘 table 의
        줄이었다)."""
        return self.at(self.head_line or self.table_line, section="table")

    def places(self):
        """머리 행의 식은 한 번(head), 행마다 칸의 항(cell)과 result(value), 그리고 always."""
        out = [(h["expr"], self.head_at(), f"머리 {h['text']}", None, "head") for h in self.heads]
        for b in self.branches:
            at, name = self.branch_at(b), self.branch_name(b)
            for e in operands(b["cond"], self.heads):
                out.append((e, at, f"{name} 의 칸", b, "cell"))
            out.append((b["value"], at, f"{name} 의 값", b, "value"))
        for s in self.always:
            out.append((s["expr"], self.at(s["line"], section="always", statement=s["id"]), f"명제 {s['id']}", s,
                        "always"))
        return out

    def resolve(self, errs):
        v = self.vocab
        for h in self.heads:
            with errs.item():
                h["expr"] = resolve_calls(h["expr"], v, self.head_at())
        for b in self.branches:
            with errs.item():
                at = self.branch_at(b)
                b["cond"] = resolve_calls(b["cond"], v, at) if b["cond"] is not None else None
                b["value"] = resolve_calls(b["value"], v, at)
        for s in self.always:
            with errs.item():
                s["expr"] = resolve_calls(s["expr"], v, self.at(s["line"], section="always", statement=s["id"]))

    def units(self, errs):
        """리터럴 0 으로 나눔을 자리마다 먼저 보고, 단위와 값의 갈래를 본다. 머리의 식은 한 번 보고, 행의 조건은 행마다
        본다(머리와 칸의 단위가 맞는가). 같은 탓은 한 번만 알린다."""
        for e, at, who, b, use in self.places():
            with errs.item():
                zero_divisors(e, at, f"{self.NOUN} {self.name} 의 {who}")
        v, env = self.vocab, self.env()
        for h in self.heads:
            with errs.item():
                u = Units(v, self.head_at())
                if h["cond"]:
                    u.cond(h["expr"], env)
                else:
                    u.u(h["expr"], env)
        if errs.errors:
            return
        told = set()        # 행마다 첫 칸 하나만 알린다(읽을 때 행의 첫 오류에서 멈추던 것과 같음. 재확인의 재확인 N2)
        for at, rid, text, h in self.call_cells:
            if rid in told:
                continue
            # 예·아니오를 내는 부름에 equals yes 를 붙이는 꼴은 아직 받지 않는다(결정 161, 260). 부르는 것이 무엇인지와
            # 무엇을 내는지는 resolve 와 머리의 확인 뒤에 알므로, 알 수 없는 이름이나 어휘의 정의는 그쪽의 진단이 먼저
            # 알린다(독립 검토의 재확인 SEM-2. 예전에는 읽을 때 머리가 부름의 꼴이기만 하면 이 글을 냈다)
            if Units(v, at).u(h["expr"], env) == BOOL:
                told.add(rid)
                with errs.item():
                    raise self.form_error(at, "call-cell", row=rid, text=text, head=h["text"])
        if errs.errors:
            return
        seen = set()
        for b in self.branches:
            at = self.branch_at(b)
            if b["cond"] is not None:
                try:
                    Units(v, at).cond(b["cond"], env)
                except GoetheError as e:
                    if str(e) not in seen:
                        seen.add(str(e))
                        errs.errors.append(e)
            with errs.item():
                result_kind(self, Units(v, at), b["value"])
        for s in self.always:
            with errs.item():
                Units(v, self.at(s["line"], section="always", statement=s["id"])).cond(s["expr"], self.env(result=True))


def operands(cond, heads):
    """행의 조건에서 칸이 적은 항들(머리의 식은 뺌): 비교의 오른쪽, between 의 두 끝."""
    exprs = [h["expr"] for h in heads]
    out = []

    def go(c):
        if c is None:
            return
        if c[0] == "and":
            go(c[1])
            go(c[2])
        elif c[0] == "cmp" and c[2] in exprs:
            out.append(c[3])
        elif c[0] == "between" and c[1] in exprs:
            out.extend([c[2], c[3]])
    go(cond)
    return [e for e in out if e[0] != "num"]


# ───────────────────────── 읽기 ─────────────────────────

def read(path, vocab=None):
    """결정표 파일 하나를 읽는다. vocab 을 주면 그 어휘로 읽고(기능이나 함수가 부르는 결정표), 주지 않으면 머리줄의
    uses 로 같은 폴더의 어휘를 찾아 읽는다. 읽기의 오류는 모아 GoetheError 하나로 낸다."""
    f = Decision(path)
    lines = read_lines(path)
    head = lines[0] if lines else numbered("", 1)
    m = HEADER.match(head.strip())
    if m is None or not NAME.match(m.group(1)):
        raise GoetheError("decision-form", f.at(1), reason=part("decision-form", "header", text=head.strip()))
    f.name, f.uses = m.group(1), m.group(4)
    mark = grammar_mark(head)
    if mark is None:    # 결정표는 2단계의 꼴이다. 표지가 없는 옛 꼴은 없다
        raise GoetheError("decision-form", f.at(1), reason=part("decision-form", "mark", name=f.name))
    grammar_of(mark, f.at(1))
    if vocab is None:
        vocab = read_vocab(path, f.uses, "decision")
    f.vocab = vocab
    read_header(f, m, head)     # 머리줄이 틀리면 입력의 이름을 몰라 절을 읽지 않는다
    errs = Collect()
    buf = sections(f, lines[1:], errs, SECTIONS, LATER)
    if not errs.errors:
        f.table_line = f.section_lines["table"]
        read_table(f, buf["table"], errs)
        read_always(f, buf["always"], errs)
    errs.check()
    choice(f)
    return f


def split(f, ln):
    """표의 줄 하나의 칸들. '|' 로 시작하고 끝나야 한다."""
    text = str(ln).strip()
    if len(text) < 2 or not (text.startswith("|") and text.endswith("|")):
        raise f.form_error(f.at(ln.no, section="table"), "table-line", text=text)
    return [c.strip() for c in text[1:-1].split("|")]


def parser(f, text):
    p = Parser2(text, f.vocab.enums, f.vocab.names)
    p.bound = frozenset(f.params)
    return p


def is_cond(e):
    """머리의 식이 조건인가: 조건의 꼴(비교, and 따위)이다. 예·아니오 값(입력, 부름)은 그대로 조건이 되지 않으므로(결정
    161) 값의 머리이고, 칸의 yes 와 no 는 equals yes, equals no 로 읽는다."""
    return e[0] in BOOL_TAGS


def read_table(f, lines, errs):
    """머리 행과 행들. 행마다 칸의 조건을 이은 조건 하나와 result 하나로 펼친다."""
    v, bound = f.vocab, tuple(f.params)
    if lines:
        f.head_line = lines[0].no
    at = f.head_at()
    try:
        names = split(f, lines[0])
    except GoetheError as e:
        errs.errors.append(e)
        return
    if len(names) < 3 or names[0] != "#" or names[-1] != "result" or any(not x for x in names):
        errs.errors.append(f.form_error(at, "head", text=str(lines[0]).strip()))
        return
    for text in names[1:-1]:
        with errs.item():
            try:
                p = parser(f, text)
                e = p.prop()
                p.done()
            except GoetheError as err:
                raise err.locate(**at)
            e = bare_calls(e, v.names, bound)
            if any(n[0] == "between" for n in walk(e)):     # 칸으로 옮기라고 알린다(독립 검토 semantics-3)
                raise GoetheError("construct-place", at, form="decision-head", construct=CONSTRUCTS["between"],
                                  place=part("construct-place", "decision-head", name=f.name))
            check_place(e, "decision-head", at, name=f.name)
            f.heads.append({"expr": e, "text": text, "cond": is_cond(e)})
    if errs.errors:
        return
    if len(lines) < 2:
        errs.errors.append(f.form_error(at, "no-rows"))
        return
    seen = set()
    for ln in lines[1:]:
        with errs.item():
            f.branches.append(read_row(f, ln, names, seen))


def read_row(f, ln, names, seen):
    cells = split(f, ln)
    at = f.at(ln.no, section="table", row=cells[0] if cells else None)
    if len(cells) != len(names):
        raise f.form_error(at, "cells", row=cells[0], n=len(cells), want=len(names), exprs=len(names) - 2)
    rid = cells[0]
    if not re.match(r"^[1-9][0-9]*$", rid):
        raise f.form_error(at, "row-id", text=rid)
    if rid in seen:
        raise f.form_error(at, "row-twice", row=rid)
    seen.add(rid)
    if any(not c for c in cells):
        raise f.form_error(at, "blank", row=rid)
    conds = []
    for h, text in zip(f.heads, cells[1:-1]):
        c = read_cell(f, h, text, rid, at)
        if c is not None:
            conds.append(c)
    cond = None
    for c in conds:
        cond = c if cond is None else ("and", cond, c)
    rtext = cells[-1]
    if rtext.split()[0] == "refused":
        raise f.form_error(at, "refused", row=rid)
    try:
        p = parser(f, rtext)
        value = p.prop()
        p.done()
    except GoetheError as err:
        raise err.locate(**at)
    value = bare_calls(value, f.vocab.names, tuple(f.params))
    check_place(value, "decision-result", at, name=f.name, row=rid)     # 독립 검토 semantics-2
    return {"no": int(rid), "cond": cond, "value": value, "refused": None, "line": ln.no, "text": str(ln).strip(),
            "cells": cells[1:-1]}


def read_cell(f, h, text, rid, at):
    """칸 하나의 조건(any 는 None). 머리가 조건이면 yes 는 그 조건, no 는 그 부정이다. 그 밖의 칸은 머리의 식을 괄호로
    두른 비교로 읽고, 그 결과가 머리의 식에 대한 비교, is one of, between 하나인지 본다."""
    if text == "any":
        return None
    if h["cond"]:
        if text not in ("yes", "no"):
            raise f.form_error(at, "condition-cell", row=rid, text=text, head=h["text"])
        return h["expr"] if text == "yes" else ("not", h["expr"])
    words = text.split()
    if "since" in words:        # 칸의 since 는 머리의 since 와 같은 글로 알린다(독립 검토 RD-4)
        raise f.form_error(at, "since-place", where=f.use_name("cell"))
    if any(tuple(words[:len(w)]) == w for w in CELL_WORDS):
        full = f"({h['text']}) {text}"
    elif len(words) == 1 and (LITERAL.match(text) or text in f.vocab.enums or text in ("yes", "no")):
        if text in ("yes", "no") and h["expr"][0] == "call":
            f.call_cells.append((at, rid, text, h))     # 독립 검토 RD-2, 재확인 SEM-2: Decision.units 가 본다
        full = f"({h['text']}) equals {text}"
    elif len(words) == 1:
        raise f.form_error(at, "value-cell", row=rid, text=text)
    else:
        raise f.form_error(at, "cell", row=rid, text=text)
    try:
        p = parser(f, full)
        c = p.cond()
        p.done()
    except GoetheError as err:
        # 머리를 괄호로 두른 글은 사람이 적지 않았으므로 해석하지 못한 칸은 칸에 적은 글로 알린다(독립 검토 RD-4.
        # and 나 or 로 이은 칸 따위). 해석기가 댄 까닭(정수가 아닌 수 따위)은 그대로 싣는다(재확인 SEM-1)
        if err.code == "expr-syntax":
            # and 나 or 로 이은 칸에는 해석기의 까닭('괄호가 필요함')이 맞지 않는다. 괄호로도 고쳐지지 않으므로 칸의 규칙만
            # 알린다(재확인의 재확인 N1. between 의 and 하나는 칸의 꼴이다)
            if "or" in words or words.count("and") > (words[0] == "between"):
                raise f.form_error(at, "cell", row=rid, text=text)
            raise f.form_error(at, "cell-syntax", row=rid, text=text, why=err.diagnostics[0].params["reason"])
        raise err.locate(**at)
    c = bare_calls(c, f.vocab.names, tuple(f.params))
    left = c[2] if c[0] == "cmp" else c[1] if c[0] in ("oneof", "between") else None
    if left != h["expr"]:
        raise f.form_error(at, "cell", row=rid, text=text)
    return c


def same(e):
    """식을 견줄 열쇠. 부름의 이름 붙은 인자는 이름의 차례로 놓는다(독립 검토의 재확인 SEM-5. 인자를 매개변수 차례로
    다시 놓는 resolve_calls 는 선택 규칙보다 뒤에 돈다)."""
    if isinstance(e, list):
        return tuple(same(x) for x in e)
    if not isinstance(e, tuple):
        return e
    if e[0] == "call" and len(e) >= 4:
        return ("call", e[1], tuple(sorted(zip(e[3], (same(a) for a in e[2])), key=lambda x: x[0])))
    return tuple(same(x) for x in e)


def choice(f):
    """선택 규칙(결정 118, 134): 살피는 식이 하나 이하이고 행이 다섯 이하이면 오류. 세는 것은 열이 아니라 식이다. 같은 식
    (같은 나무로 읽히는 것. n 과 (n), 인자의 차례만 다른 부름 따위)을 머리에 두 번 적은 열은 하나로 센다(독립 검토
    semantics-1, 재확인 SEM-5)."""
    examined = []
    for i, h in enumerate(f.heads):
        if any(b["cells"][i] != "any" for b in f.branches) and all(same(h["expr"]) != same(x["expr"]) for x in examined):
            examined.append(h)
    if len(examined) <= 1 and len(f.branches) <= CHOICE_ROWS:
        exprs = f"{examined[0]['text']} 하나" if examined else "0개"
        raise GoetheError("decision-choice", f.at(f.table_line, section="table"), name=f.name, exprs=exprs,
                          rows=len(f.branches))
