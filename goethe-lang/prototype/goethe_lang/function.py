# -*- coding: utf-8 -*-
"""2단계의 함수(제안 문서 6절, 17.3 의 가. C-54 가).

함수 파일은 머리줄 'function <이름>(<입력>: <타입>, …) : <결과 타입>[, refuses <사유>]     uses <어휘>  grammar: 2',
승인 줄(unapproved 나 approved: …), 그리고 절 requires, gives, always 의 차례다. gives 는 갈래 없는 식 하나이거나
'when <조건>: <식>' 과 'when <조건>: refused <사유>' 의 갈래들이다.

read 가 파일을 읽어 Function 을 만들고, 갈래 없는 gives 는 조건이 늘 참인 갈래 하나로 펼친다(8절 "핵심 꼴로 펼치기"의
"함수와 결정표", 2절의 다섯째 원칙, 결정 115). 판정(run_check)은 펼친 갈래만 본다.
  [1/3] 갈래: 범위가 연 값의 곱(12절의 "열거한 값") 가운데 requires 가 성립하는 입력마다 맞는 갈래가 정확히 하나다.
        맞는 입력이 없는 갈래는 공허하다(발견 19). 머리줄의 refuses 와 갈래의 refused 가 맞는다.
  [2/3] 담는 자리와 근거: since 가 없는 값은 입력의 선언된 전체에서 결과 타입에 담긴다(결정 133). since guard 의 값은
        선언된 전체 가운데 requires 와 그 갈래의 조건이 성립하는 입력마다 정해지고 결과 타입에 담긴다(결정 111).
        함수에 준 인자도 담는 자리라 since 가 없으면 입력 타입으로 확인한다(결정 133, 8절의 판정).
  [3/3] 명제: always 는 값을 내는 열거한 입력에서만 본다(평가 반복 1바퀴의 설계 변경 3, 6절).
기능은 같은 폴더에서 같은 어휘를 쓰는 함수를 부른다(attach). 거절할 수 있는 함수를 부르는 것은 오류이고(발견 20 의 가장
좁은 꼴, refusing_calls), requires 가 있는 함수는 부르는 쪽이 since 로 근거를 보이고, 함수에 준 인자는 입력 타입으로
확인한다(call_problems). 어휘의 정의와 효과는 함수를 부르지 못한다(define_calls). 함수는 기능을 부르거나 상태를 읽지 못하고, 서로
부르는 고리가 없다(6절). 기능이 부르는 함수 파일은 기능의 진술과 승인의 해시에 든다(ledger.called_files)."""
import os
import re
from itertools import product

from .errors import GoetheError, WDViolation
from .expr import Parser2
from .ir import walk
from .model import View, ev, show_value
from .numeric import (ANY, ENUM, VALUE_OF, Units, arguments_without_basis, callee, divisors_without_basis, fits,
                      grid, has_since, interval, is_member, members_text, multiple, places, resolve_calls, show,
                      value_kind, value_set, zero_divisors)
from .registry import diag, part
from .result import add, failed, finish, new
from .syntax import (Collect, bare_calls, check_place, find_vocab, grammar_mark, grammar_of, in_file,
                     need_file, numbered, parse_expr, parse_stmts, parse_vocab, parse_world, read_lines, rel, utf8_file)


# 이름은 식의 이름처럼 영문자, 숫자, _ 만 쓴다(expr 의 낱말과 같음). 그래야 부를 수 있다
HEADER = re.compile(r"^function\s+(\S+?)\s*\((.*)\)\s*:\s*(.+?)\s+uses\s+([A-Za-z_][A-Za-z0-9_]*)(?:\s+grammar:\s*\S*)?\s*$")
NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
SECTIONS = ("requires", "gives", "always")
# 함수에 아직 받지 않는 절(6절의 ensures, 7절의 결정표, 예시)
LATER = {"ensures": ("ensures 절(성질로 정의, 6절)", "4단계, 제안 문서 17.5"),
         "table": ("table 절(결정표, 7절)", "결정표는 decision 단위로 씁니다. 2단계의 나, 제안 문서 17.3"),
         "examples": ("examples 절(판별 질문의 답, 3절)", "함수의 판별 질문과 함께. 2단계의 마, 제안 문서 17.3")}
ENUMERATED_MAX = 200000     # 열거한 입력의 상한. 넘으면 범위를 줄이라고 알린다
DECLARED_MAX = 200000       # since guard 를 볼 선언된 전체의 입력의 상한


def first_word(path):
    """파일의 첫 줄의 첫 낱말(읽지 못하거나 비었으면 None). check 가 함수 파일을 가르는 데 쓴다. 보통 파일이 아니면(폴더,
    파이프, 장치) 열지 않는다(C-48: 파이프는 열면 기다리고 장치는 끝없이 읽힌다). 그런 경로는 예전처럼 load 가 알린다."""
    if not os.path.isfile(path):
        return None
    try:
        with open(path, "rb") as fh:
            words = fh.readline(4096).decode("utf-8", "replace").split()
    except OSError:
        return None
    return words[0] if words else None


class _Pure:
    """함수의 식을 평가하는 모형(model.ev 가 읽는 것만 둔다). 상태가 없다."""

    def __init__(self, vocab):
        self.vocab, self.oidx, self.enums, self.inames, self.calling = vocab, {}, vocab.enums, set(), []

    def place(self, err, at):
        return err

    def define_at(self, d):
        return None


class Function:
    """함수 하나. branches 는 펼친 갈래 [{no, cond, value, refused, line, text}] 이고, 갈래 없는 gives 는 cond 가 None 인
    갈래 하나(no 는 None)다. always 는 [{id, expr, line}] 이다."""

    def __init__(self, path):
        self.path, self.name, self.uses, self.vocab = path, None, None, None
        self.params, self.ptypes, self.result, self.refuses = [], {}, None, []
        self.approval, self.line = "unapproved", 1
        self.requires, self.requires_line = None, None
        self.branches, self.always = [], []
        self._view = None

    # ── 자리와 글 ──
    def at(self, line=None, **more):
        return dict({"file": rel(self.path), "role": "function", "line": line}, **more)

    def facade(self):
        """vocab.functions 에 두는 꼴: 정의(vocab.defines 의 사전)와 같은 열쇠. 입력은 개체가 아니다."""
        return {"params": list(self.params), "ptypes": {p: None for p in self.params}, "result": self.result,
                "line": self.line, "function": self, "expr": None}

    def env(self, result=False):
        """단위와 갈래를 보는 환경(numeric.Units): 입력은 그 타입의 값이다. result 는 always 에서만 쓴다."""
        out = {p: (VALUE_OF, self.ptypes[p]) for p in self.params}
        if result:
            out["result"] = (VALUE_OF, self.result)
        return out

    def branch_name(self, b):
        return "gives" if b["no"] is None else f"갈래 {b['no']}"

    def shown(self, args):
        return "(" + ", ".join(f"{p} {show_value(x)}" for p, x in zip(self.params, args)) + ")"

    # ── 평가 ──
    def view(self):
        if self._view is None:
            self._view = View(_Pure(self.vocab), None)
        return self._view

    def ev(self, e, env):
        return ev(e, env, self.view())

    def holds(self, e, env):
        return e is None or bool(self.ev(e, env))

    def matched(self, env):
        return [b for b in self.branches if self.holds(b["cond"], env)]

    def stored(self, out, own=False):
        """결과는 담는 자리라 결과 타입의 값이어야 한다(결정 109, 173). 수 타입만 본다. own 은 이 함수의 판정(function-negative
        가 이미 '함수 이름 의 갈래' 를 앞에 붙임)이고, 아니면 부른 쪽의 글이라 함수의 이름을 적는다."""
        ty = self.vocab.types.get(self.result)
        if ty is None or not isinstance(out, int) or isinstance(out, bool):
            return
        if not ty.lo <= out <= ty.hi:
            if own:
                raise WDViolation("fn-result-limit", value=out, type=ty.name, lo=ty.lo, hi=ty.hi)
            raise WDViolation("limit", what=f"함수 {self.name} 의 결과", value=out, type=ty.name, lo=ty.lo, hi=ty.hi)
        if not is_member(ty, out):
            if own:
                raise WDViolation("fn-result-member", value=out, type=ty.name, allowed=members_text(ty))
            raise WDViolation("member", what=f"함수 {self.name} 의 결과", value=out, type=ty.name,
                              allowed=members_text(ty))

    def call(self, args, own=False):
        """기능이나 다른 함수가 부른 값. 인자가 입력 타입의 값이 아니거나, requires 가 거짓이거나, 맞는 갈래가 하나가
        아니거나, 거절하거나, 결과가 결과 타입 밖이면 값이 정해지지 않는다(WDViolation). own 은 stored 를 본다."""
        for p, x in zip(self.params, args):
            ty = self.ptypes[p]
            t = self.vocab.types.get(ty)
            if t is not None and isinstance(x, int) and not isinstance(x, bool) and not is_member(t, x):
                raise WDViolation("fn-argument", name=self.name, param=p, value=x, type=ty, allowed=members_text(t))
            vals = self.vocab.enum_types.get(ty)
            if vals is not None and x not in vals:
                raise WDViolation("fn-argument", name=self.name, param=p, value=show_value(x), type=ty,
                                  allowed=", ".join(vals))
        env = dict(zip(self.params, args))
        if not self.holds(self.requires, env):
            raise WDViolation("fn-requires", name=self.name, input=self.shown(args))
        got = self.matched(env)
        if len(got) != 1:
            raise WDViolation("fn-branches", name=self.name, input=self.shown(args), n=len(got))
        if got[0]["refused"]:
            raise WDViolation("fn-refused", name=self.name, input=self.shown(args), word=got[0]["refused"])
        out = self.ev(got[0]["value"], env)
        self.stored(out, own)
        return out

    # ── 식이 적힌 곳 ──
    def places(self):
        """(식, 자리, 이름, 갈래, 쓰는 자리) 의 목록. 쓰는 자리는 requires, cond, value, always 다."""
        out = []
        if self.requires is not None:
            out.append((self.requires, self.at(self.requires_line, section="requires"), "requires", None, "requires"))
        for b in self.branches:
            name = self.branch_name(b)
            if b["cond"] is not None:
                out.append((b["cond"], self.at(b["line"], section="gives"), f"{name} 의 조건", b, "cond"))
            if b["value"] is not None:
                out.append((b["value"], self.at(b["line"], section="gives"), f"{name} 의 값", b, "value"))
        for s in self.always:
            out.append((s["expr"], self.at(s["line"], section="always", statement=s["id"]), f"명제 {s['id']}", s,
                        "always"))
        return out


# ───────────────────────── 읽기 ─────────────────────────

def read(path, vocab=None):
    """함수 파일 하나를 읽는다. vocab 을 주면 그 어휘로 읽고(기능이 부르는 함수), 주지 않으면 머리줄의 uses 로 같은 폴더의
    어휘를 찾아 읽는다. 읽기의 오류는 모아 GoetheError 하나로 낸다."""
    f = Function(path)
    lines = read_lines(path)
    head = lines[0] if lines else numbered("", 1)
    m = HEADER.match(head.strip())
    if m is None or not NAME.match(m.group(1)):
        raise GoetheError("function-form", f.at(1), reason=part("function-form", "header", text=head.strip()))
    f.name, f.uses = m.group(1), m.group(4)
    mark = grammar_mark(head)
    if mark is None:    # 함수는 2단계의 꼴이다. 표지가 없는 옛 꼴은 없다
        raise GoetheError("function-form", f.at(1), reason=part("function-form", "mark", name=f.name))
    grammar_of(mark, f.at(1))
    if vocab is None:
        vocab = read_vocab(path, f.uses)
    f.vocab = vocab
    read_header(f, m, head)     # 머리줄이 틀리면 입력의 이름을 몰라 절을 읽지 않는다
    errs = Collect()
    read_body(f, lines[1:], errs)
    errs.check()
    return f


def read_vocab(path, name):
    """함수 파일 옆의 어휘 name. 새 꼴(grammar: 2)이어야 한다. 어휘의 오류는 모아 낸다."""
    vpath = in_file("function", path, find_vocab, path, name, True)
    with utf8_file(vpath, "vocabulary") as fh:
        vhead = fh.readline()
    vat = {"file": rel(vpath), "role": "vocabulary", "line": 1}
    if grammar_of(grammar_mark(vhead), vat) != 2:
        raise GoetheError("grammar-form", vat, name=name,
                          reason=part("grammar-form", "retired", what=part("grammar-form", "vocabulary"), name=name))
    verrs = Collect()
    vocab = parse_vocab(vpath, verrs)
    if verrs.errors:
        raise GoetheError.collect([e.locate(file=rel(vpath), role="vocabulary") for e in verrs.errors])
    return vocab


def type_ok(ty, v):
    """함수의 입력과 결과에 쓰는 타입: 어휘의 수 타입, 이름 붙은 열거 타입, 이름 붙은 예·아니오 타입, yes or no."""
    return ty in v.types or ty in v.enum_types or ty in v.bool_types or ty == "yes or no" or ty in v.broken_types


def read_header(f, m, head):
    v, at = f.vocab, f.at(1)
    for piece in [x.strip() for x in m.group(2).split(",")] if m.group(2).strip() else []:
        name, colon, ty = piece.partition(":")
        name, ty = name.strip(), " ".join(ty.split())
        if not NAME.match(name):
            raise GoetheError("function-form", at, reason=part("function-form", "header", text=head.strip()))
        if not colon or not ty:
            raise GoetheError("function-form", at, reason=part("function-form", "param", param=name))
        if name in f.ptypes:
            raise GoetheError("function-form", at, reason=part("function-form", "param-twice", param=name))
        what = (f"열거 값 {name}" if name in v.enums else f"값의 이름 {name}" if name in ("yes", "no")
                else name if name in ("result", "now") else None)
        if what:
            raise GoetheError("function-form", at, reason=part("function-form", "param-clash", param=name, what=what))
        if not type_ok(ty, v):
            raise GoetheError("function-form", at, reason=part("function-form", "type", what=f"입력 {name}", type=ty,
                                                               vocab=v.name))
        f.params.append(name)
        f.ptypes[name] = ty
    res = [x.strip() for x in m.group(3).split(",")]
    if len(res) > 2:    # 부록의 머리줄은 [ "," "refuses" Name ] 하나만 받는다
        raise GoetheError("function-form", at, reason=part("function-form", "header", text=head.strip()))
    f.result = " ".join(res[0].split())
    if not type_ok(f.result, v):
        raise GoetheError("function-form", at, reason=part("function-form", "type", what="결과", type=f.result,
                                                           vocab=v.name))
    for x in res[1:]:
        mm = re.match(r"^refuses\s+([A-Za-z_][A-Za-z0-9_]*)$", x)
        if mm is None:
            raise GoetheError("function-form", at, reason=part("function-form", "header", text=head.strip()))
        f.refuses.append(mm.group(1))
    what = ("정의" if f.name in v.defines else "사건" if f.name in v.events else "엔티티" if f.name in v.entities
            else "타입" if type_ok(f.name, v) else "열거 값" if f.name in v.enums else None)
    if what:
        raise GoetheError("function-form", at, reason=part("function-form", "clash", name=f.name, vocab=v.name,
                                                           what=f"{what} {f.name}"))


def read_body(f, lines, errs):
    """승인 줄과 절. 절은 requires, gives, always 의 차례로 하나씩 있다."""
    present, buf, sec, skipping, first = [], {s: [] for s in SECTIONS}, None, False, True
    sec_line = {}
    for ln in lines:
        if not ln.strip():
            continue
        if first:       # 머리줄 다음의 첫 줄은 승인 줄이다
            first = False
            word = ln.split()[0].rstrip(":")
            if not ln[0].isspace() and word in ("approved", "unapproved"):
                f.approval = ln.strip()
                continue
            errs.errors.append(GoetheError("function-form", f.at(ln.no),
                                           reason=part("function-form", "approval", text=ln.strip())))
        if not ln[0].isspace():
            w = ln.split()[0]
            skipping, sec = True, None
            if w in SECTIONS:
                if w in present or (present and SECTIONS.index(w) < SECTIONS.index(present[-1])):
                    errs.errors.append(GoetheError("function-form", f.at(ln.no),
                                                   reason=part("function-form", "section-order", name=w)))
                    continue
                present.append(w)
                sec_line[w] = ln.no
                sec, skipping = w, False
                if ln.strip() != w:     # 절 머리 뒤의 글
                    errs.errors.append(GoetheError("function-form", f.at(ln.no),
                                                   reason=part("function-form", "outside", text=ln.strip())))
                continue
            if w in LATER:
                errs.errors.append(GoetheError("function-form", f.at(ln.no),
                                               reason=part("function-form", "not-yet", what=LATER[w][0],
                                                           later=LATER[w][1])))
                continue
            errs.errors.append(GoetheError("function-form", f.at(ln.no),
                                           reason=part("function-form", "section-unknown", name=w)))
            continue
        if sec is None:
            if not skipping:
                errs.errors.append(GoetheError("function-form", f.at(ln.no),
                                               reason=part("function-form", "outside", text=ln.strip())))
            skipping = True
            continue
        buf[sec].append(numbered(ln.strip(), ln.no))
    for s in SECTIONS:
        if s not in present or not buf[s]:
            errs.errors.append(GoetheError("function-form", f.at(sec_line.get(s)),
                                           reason=part("function-form", "section-missing", name=s)))
    if errs.errors:
        return
    v, bound = f.vocab, tuple(f.params)
    # requires: 부를 수 있는 입력의 조건(6절). 명제의 자리라 whenever, exactly when, between 을 받는다(결정 120)
    text = " ".join(buf["requires"])
    f.requires_line = buf["requires"][0].no
    if text != "none":
        with errs.item():
            at = f.at(f.requires_line, section="requires")
            f.requires = parse_expr(text, v.enums, at=at, names=v.names, grammar=2, cond=True, bound=bound)
    with errs.item():
        read_gives(f, buf["gives"])
    for s in parse_stmts(buf["always"], "always", errs):
        with errs.item():
            at = f.at(s["line"], section="always", statement=s["id"])
            for clause in s["clauses"]:
                if clause != "requires":
                    raise GoetheError("function-form", at, reason=part("function-form", "clause", id=s["id"],
                                                                       clause=clause))
            if {x.strip() for x in s["clauses"].get("requires", "").split(",") if x.strip()} != {"checked"}:
                raise GoetheError("function-form", at, reason=part("function-form", "evidence", id=s["id"]))
            if any(x["id"] == s["id"] for x in f.always):     # 기능의 check_statement_ids 와 같다
                raise GoetheError("duplicate-statement-id", at, form="function", id=s["id"])
            e = parse_expr(s["text"], v.enums, at=at, names=v.names, grammar=2, cond=True, bound=bound + ("result",))
            f.always.append({"id": s["id"], "expr": e, "line": s["line"]})


def read_gives(f, lines):
    v, bound = f.vocab, tuple(f.params)
    whens = [s.split()[0] == "when" for s in lines]
    if any(whens) and not all(whens):
        bad = lines[whens.index(False)] if whens[0] else lines[whens.index(True)]
        raise GoetheError("function-form", f.at(bad.no, section="gives"), reason=part("function-form", "gives-mixed"))
    if not whens[0]:        # 갈래 없는 gives: 조건이 늘 참인 갈래 하나(8절)
        text = " ".join(lines)
        at = f.at(lines[0].no, section="gives")
        if text.split()[0] == "refused":
            raise GoetheError("function-form", at, reason=part("function-form", "refused-bare"))
        value = parse_expr(text, v.enums, at=at, names=v.names, grammar=2, cond=False, bound=bound)
        f.branches.append({"no": None, "cond": None, "value": value, "refused": None, "line": lines[0].no,
                           "text": text})
        return
    for i, s in enumerate(lines, 1):
        at = f.at(s.no, section="gives")
        body = s[len("when"):].strip()
        try:
            p = Parser2(body, v.enums, v.names)
            p.bound = frozenset(bound)
            cond = p.cond()
            p.need(":")
            if p.take("refused"):
                word, value = p.name(), None
            else:
                word, value = None, p.prop()
            p.done()
        except GoetheError as err:
            raise err.locate(**at)
        cond = bare_calls(cond, v.names, bound)
        check_place(cond, "function-when", at, name=f.name)
        if value is not None:
            value = bare_calls(value, v.names, bound)
        f.branches.append({"no": i, "cond": cond, "value": value, "refused": word, "line": s.no, "text": s})


# ───────────────────────── 같은 폴더의 함수 ─────────────────────────

def folder_index(path):
    """path 가 있는 폴더의 .goethe 파일의 첫 줄: ({함수 이름: [(경로, 어휘)…]}, {기능 이름…})."""
    d = os.path.dirname(os.path.abspath(path))
    fns, feats = {}, set()
    try:
        names = sorted(os.listdir(d))
    except OSError:
        return fns, feats
    for fn in names:
        p = os.path.join(d, fn)
        if not (fn.endswith(".goethe") and os.path.isfile(p)):
            continue
        try:
            with open(p, "rb") as fh:
                first = fh.readline().decode("utf-8", "replace")
        except OSError:
            continue
        m = re.match(r"\s*(function|feature)\s+([A-Za-z_][A-Za-z0-9_]*)\b", first)
        if m is None:
            continue
        if m.group(1) == "feature":
            feats.add(m.group(2))
            continue
        uses = re.search(r"\buses\s+([A-Za-z_][A-Za-z0-9_]*)", first)
        fns.setdefault(m.group(2), []).append((p, uses.group(1) if uses else None))
    return fns, feats


class Library:
    """한 폴더에서 부른 함수들. 부른 이름만 읽고(read), 읽은 함수의 부름을 따라간다(link). vocab.functions 에 둔다."""

    def __init__(self, anchor, vocab):
        self.vocab = vocab
        self.index, self.features = folder_index(anchor)
        self.loaded = {}
        self.errors = []
        if getattr(vocab, "functions", None) is None:
            vocab.functions = {}

    def add(self, f):
        """읽은 함수를 둔다. 같은 폴더의 기능과 이름이 같으면 부름이 어느 쪽인지 갈리지 않으므로 오류다."""
        if f.name in self.features:
            raise GoetheError("function-form", f.at(1), reason=part("function-form", "clash-feature", name=f.name))
        self.loaded[f.name] = f
        self.vocab.functions[f.name] = f.facade()

    def candidate(self, name):
        """같은 폴더에서 이 어휘를 쓰는 함수 name 의 파일. 없으면 None. 둘 이상이면 function-form(twice), 다른 어휘를 쓰는
        파일만 있으면 function-reads(vocabulary) 의 까닭(사전), 머리줄에 uses 가 없는 파일만 있으면 그 파일의 머리줄 오류다."""
        entries = self.index.get(name, [])
        cands = [p for p, u in entries if u == self.vocab.name]
        if len(cands) > 1:
            raise GoetheError("function-form", {"file": rel(cands[1]), "role": "function", "line": 1},
                              reason=part("function-form", "twice", name=name,
                                          files=", ".join(os.path.basename(p) for p in cands)))
        if cands:
            return cands[0]
        others = [u for _, u in entries if u]
        if others:
            return {"uses": others[0]}
        if entries:     # uses 가 없는 머리줄: 그 파일을 읽어 머리줄의 오류를 낸다
            read(entries[0][0], self.vocab)
        return None

    def load(self, path):
        g = read(path, self.vocab)
        self.add(g)
        self.link(g)
        return g

    def find(self, name, f, at):
        """f 가 부른 이름 name 의 함수. 같은 폴더에서 같은 어휘를 쓰는 함수 파일이 정확히 하나여야 한다."""
        if name in self.loaded:
            return self.loaded[name]
        got = self.candidate(name)
        if isinstance(got, dict):
            raise GoetheError("function-reads", at, name=f.name, reason=part(
                "function-reads", "vocabulary", text=name, uses=got["uses"], vocab=self.vocab.name))
        if got is None:
            if name in self.features:
                raise GoetheError("function-reads", at, name=f.name, reason=part("function-reads", "feature", text=name))
            raise GoetheError("function-reads", at, name=f.name, reason=part("function-reads", "unknown", text=name))
        return self.load(got)

    def link(self, f):
        """f 의 식이 부르는 것을 본다. 함수는 다른 함수만 부르고, 정의와 기능을 부르지 못한다(6절, 17.3). 이름이 같은 함수와
        기능이 함께 있으면 함수를 읽을 때(add) 알린다."""
        errs = Collect()
        for e, at, who, _, _ in f.places():
            for n in walk(e):
                if n[0] != "call":
                    continue
                with errs.item():
                    if n[1] in self.vocab.defines:
                        raise GoetheError("function-reads", at, name=f.name,
                                          reason=part("function-reads", "define", text=n[1]))
                    self.find(n[1], f, at)
        self.errors += errs.errors


def calls(f):
    """f 가 부르는 함수의 이름들."""
    return sorted({n[1] for e, _, _, _, _ in f.places() for n in walk(e) if n[0] == "call"})


def cycle(f, loaded):
    """f 에서 시작해 f 로 돌아오는 가장 짧은 부름의 고리(이름의 목록) 또는 None."""
    queue, seen = [[f.name]], {f.name}
    while queue:
        path = queue.pop(0)
        g = loaded.get(path[-1])
        for c in calls(g) if g else []:
            if c == f.name:
                return path + [c]
            if c not in seen and c in loaded:
                seen.add(c)
                queue.append(path + [c])
    return None


# ───────────────────────── 읽을 때의 검사 ─────────────────────────

def reads(f, e, at, use):
    """함수의 식이 입력만 읽는가(6절). 상태(필드, 횟수, 모음, 조회), now, 모르는 이름을 읽으면 오류다."""
    allowed = set(f.params) | ({"result"} if use == "always" else set())

    def bad(why, **kw):
        return GoetheError("function-reads", at, name=f.name, reason=part("function-reads", why, **kw))
    for n in walk(e):
        tag = n[0]
        if tag == "field":
            raise bad("field", text=show(n))
        if tag == "count":
            raise bad("count")
        if tag in ("ents", "pathcoll", "listof", "sum", "forall", "forsome"):
            raise bad("collection", text=show(n))
        if tag == "lookup":
            raise bad("lookup", text=f"{n[1]} of …")
        if tag == "var":
            nm = n[1]
            if nm in allowed or nm in f.vocab.enums or nm in ("yes", "no"):
                continue
            if nm == "now":
                raise bad("now")
            if nm == "result":
                raise bad("result")
            raise bad("name", text=nm)


def sinces(f, e, at, use):
    """함수의 since 는 when 갈래의 값의 맨 바깥(as 를 지나)에만 적고, 근거는 guard 뿐이다(결정 168, 169. 다른 단위의
    명제는 다음 단위). 식 안쪽의 since 는 [2/3] 이 선언된 전체에서 보지 않으므로 받지 않는다(가장 좁은 꼴)."""
    found = [n for n in walk(e) if n[0] == "since"]
    if not found:
        return
    if use != "value":
        raise GoetheError("function-form", at, reason=part("function-form", "since-place", where=use_name(use)))
    for n in found:
        for ref in n[2]:
            if ref != "guard":
                raise GoetheError("function-form", at, reason=part("function-form", "since-ref", ref=ref))
    if f.branches[0]["no"] is None:
        raise GoetheError("function-form", at, reason=part("function-form", "since-guard"))
    outer = e
    while outer[0] == "as":
        outer = outer[1]
    if len(found) > 1 or outer[0] != "since":
        raise GoetheError("function-form", at, reason=part("function-form", "since-inner"))


def use_name(use):
    return {"requires": "requires", "cond": "when 갈래의 조건", "always": "always 의 명제"}.get(use, use)


def refusing(vocab, e, at, where):
    """e 가 거절할 수 있는 함수를 부르면 function-call 오류(발견 20 의 가장 좁은 꼴)."""
    for n in walk(e):
        if n[0] == "call":
            d = callee(vocab, n[1])
            fn = d.get("function") if d else None
            if fn is not None and fn.refuses:
                raise GoetheError("function-call", at, where=where, name=n[1])


def static(f, lib, cycles):
    """읽은 함수 f 의 읽을 때의 검사: 부름의 고리, 읽는 이름, since 의 자리, 거절하는 함수의 부름, 인자, 리터럴 0 으로
    나눔, 단위와 값의 갈래. 오류(GoetheError)의 목록. cycles 는 이미 알린 고리(이름의 모임)다."""
    errs = Collect()
    v = f.vocab
    path = cycle(f, lib.loaded)
    if path:
        if frozenset(path) in cycles:
            return []
        cycles.add(frozenset(path))
        return [GoetheError("function-form", f.at(f.line), reason=part("function-form", "cycle", name=f.name,
                                                                        path=" → ".join(path)))]
    for e, at, who, b, use in f.places():
        with errs.item():
            reads(f, e, at, use)
            sinces(f, e, at, use)
            refusing(v, e, at, f"함수 {f.name} 의 {who}")
    if errs.errors:
        return errs.errors
    # 이름 붙인 인자를 입력의 차례로 놓는다(결정 116). 평가와 단위의 검사가 그 차례를 쓴다
    if f.requires is not None:
        with errs.item():
            f.requires = resolve_calls(f.requires, v, f.at(f.requires_line, section="requires"))
    for b in f.branches:
        with errs.item():
            at = f.at(b["line"], section="gives")
            b["cond"] = resolve_calls(b["cond"], v, at) if b["cond"] is not None else None
            b["value"] = resolve_calls(b["value"], v, at) if b["value"] is not None else None
    for s in f.always:
        with errs.item():
            s["expr"] = resolve_calls(s["expr"], v, f.at(s["line"], section="always", statement=s["id"]))
    if errs.errors:
        return errs.errors
    for e, at, who, b, use in f.places():
        with errs.item():
            zero_divisors(e, at, f"함수 {f.name} 의 {who}")
            u = Units(v, at)
            if use in ("requires", "cond"):
                u.cond(e, f.env())
            elif use == "always":
                u.cond(e, f.env(result=True))
            else:
                result_kind(f, u, e)
    return errs.errors


def result_kind(f, u, e):
    """갈래의 값이 결과 타입의 값인가. 결과가 yes or no 이면 gives 에 조건을 적는다(평가 반복 2바퀴의 설계 변경 2-2 의
    (가)). 열거 타입이면 그 열거의 값이고, 수 타입이면 담는 자리처럼 단위를 본다(결정 131)."""
    v, env = f.vocab, f.env()
    kind = value_kind(f.result, v)
    if kind is None:
        ty = v.types.get(f.result)
        u.store(e, env, ty.unit if ty else None, f"함수 {f.name} 의 결과 {f.result}")
    elif kind[0] != ENUM:
        u.cond(e, env)
    else:
        got = u.u(e, env)
        if got not in (ANY, ENUM) or (got == ENUM and not u.enum_fits(e, env, v.enum_types.get(f.result))):
            raise GoetheError("expr-kind", u.at, reason=part("expr-kind", "fn-result", text=show(e), name=f.name,
                                                             type=f.result))


def load(path, world_path=None):
    """함수 파일 path 와 그 어휘, 범위, 부른 함수를 읽는다. (함수, 범위)."""
    need_file("function", path)
    f = read(path)
    lib = Library(path, f.vocab)
    lib.add(f)      # 같은 폴더의 기능과 이름이 같으면 여기서 멈춘다
    lib.link(f)
    errors = list(lib.errors)
    if not errors:
        cycles = set()
        for g in [f] + [g for n, g in lib.loaded.items() if n != f.name]:
            errors += static(g, lib, cycles)
    if world_path is None:
        world_path = os.path.join(os.path.dirname(os.path.abspath(path)), "small.world")
    world = None
    try:
        need_file("world", world_path)
        world = in_file("world", world_path, parse_world, world_path, f.vocab)
        world.path = world_path
    except GoetheError as e:
        errors.append(e)
    if world is not None and not errors:
        errors += values_problems(f, world)
    if errors:
        raise GoetheError.collect(errors)
    return f, world


def values_problems(f, world):
    """입력 타입마다 범위가 연 값(12절의 "열거한 값"). 수 타입과 열거 타입은 values 줄이 있어야 하고(결정 108), 예·아니오
    타입은 아직 열지 못한다(발견 22 의 가장 좁은 꼴)."""
    out = []
    for p in f.params:
        ty = f.ptypes[p]
        at = f.at(f.line)
        if ty == "yes or no" or ty in f.vocab.bool_types:
            out.append(GoetheError("function-values", at, name=f.name, param=p,
                                   reason=part("function-values", "yesno", type=ty)))
        elif ty not in world.values:
            out.append(GoetheError("function-values", at, name=f.name, param=p,
                                   reason=part("function-values", "missing", type=ty, world=world.name)))
    if not out:
        n = 1
        for p in f.params:
            n *= len(world.values[f.ptypes[p]])
        if n > ENUMERATED_MAX:
            out.append(GoetheError("function-values", f.at(f.line), form="too-many", name=f.name, n=n,
                                   cap=ENUMERATED_MAX))
    return out


# ───────────────────────── 판정 ─────────────────────────

def declared(ty, v):
    """입력 타입의 선언된 전체(12절, 결정 173)의 값들. 수 타입은 range 라 만들 때 값을 펼치지 않는다(declared_size)."""
    if ty in v.enum_types:
        return list(v.enum_types[ty])
    if ty == "yes or no" or ty in v.bool_types:
        return ["yes", "no"]
    t = v.types[ty]
    return sorted(t.values) if t.values else range(t.lo, t.hi + 1, t.step)


def declared_size(ty, v):
    """입력 타입의 선언된 전체의 값의 수. 값을 펼치지 않고 센다(넓은 타입에서 메모리를 쓰지 않음)."""
    return len(declared(ty, v))


def branches(f, world):
    """[1/3] 갈래: 열거한 입력마다 맞는 갈래가 정확히 하나인가. (진단들, 요약, 값을 내는 입력들)."""
    probs, at = [], f.at(f.line, section="gives")
    combos = list(product(*[world.values[f.ptypes[p]] for p in f.params]))
    hits = {id(b): 0 for b in f.branches}
    gap, overlap, values, refused, total = [], [], [], 0, 0
    for args in combos:
        env = dict(zip(f.params, args))
        try:
            if not f.holds(f.requires, env):
                continue
        except WDViolation as w:
            probs.append(diag("function-negative", f.at(f.requires_line, section="requires"), name=f.name,
                              where="requires", input=f.shown(args), detail=str(w)))
            return probs, {"inputs": len(combos)}, None
        total += 1
        got = []
        for b in f.branches:
            try:
                ok = f.holds(b["cond"], env)
            except WDViolation as w:
                probs.append(diag("function-negative", f.at(b["line"], section="gives"), name=f.name,
                                  where=f"{f.branch_name(b)} 의 조건", input=f.shown(args), detail=str(w)))
                return probs, {"inputs": len(combos)}, None
            if ok:
                got.append(b)
                hits[id(b)] += 1
        if not got:
            gap.append(args)
        elif len(got) > 1:
            overlap.append((args, got))
        elif got[0]["refused"]:
            refused += 1
        else:
            values.append(args)
    for word in sorted({b["refused"] for b in f.branches if b["refused"]} - set(f.refuses)):
        b = next(b for b in f.branches if b["refused"] == word)
        probs.append(diag("function-refuses", f.at(b["line"], section="gives"), name=f.name,
                          reason=part("function-refuses", "undeclared", branch=b["no"], word=word)))
    for word in [w for w in f.refuses if w not in {b["refused"] for b in f.branches}]:
        probs.append(diag("function-refuses", f.at(f.line), name=f.name,
                          reason=part("function-refuses", "unused", word=word)))
    if overlap:
        args, got = overlap[0]
        probs.append(diag("function-overlap", f.at(got[0]["line"], section="gives"), name=f.name,
                          input=f.shown(args), n=len(got), branches=", ".join(str(b["no"]) for b in got),
                          count=len(overlap)))
    if gap:
        probs.append(diag("function-gap", at, name=f.name, input=f.shown(gap[0]), count=len(gap)))
    for b in f.branches:
        if not hits[id(b)]:
            probs.append(diag("function-vacuous", f.at(b["line"], section="gives"), name=f.name,
                              branch=b["no"] if b["no"] is not None else "gives"))
    summary = {"inputs": len(combos), "required": total, "branches": len(f.branches), "refused": refused,
               "values": len(values)}
    return probs, summary, values


def since_form(f, b, use):
    """requires-since 의 꼴: 함수에서 since 를 적을 수 있는 자리는 when 갈래의 값의 맨 바깥뿐이다(sinces). 값 끝에 since guard
    가 이미 있으면 부름이 값의 안쪽에 있는 것이다(inner)."""
    if use != "value":
        return "nowhere"
    if b["no"] is None:
        return "bare"
    return "inner" if has_since(b["value"]) else "guard"


def basis(f):
    """[2/3] 담는 자리와 근거. (진단들, 확인한 것들 [{branch, line, how, …}]). 근거 문제가 난 갈래의 값은 통과로 적지
    않는다."""
    probs, done, v = [], [], f.vocab
    ty = v.types.get(f.result)
    bad = set()     # 근거 문제가 난 갈래(id)
    flagged = set()     # 근거 문제가 난 requires 와 조건의 자리 (쓰는 자리, 갈래의 id). guarded 가 같은 탓을 두 번 적지 않게
    for e, at, who, b, use in f.places():
        env = f.env(result=use == "always")
        where = f"함수 {f.name} 의 {who}"
        found = []
        for nm in unguarded(e, v):      # requires 가 있는 함수는 부르는 쪽이 since 로 근거를 보인다(6절)
            form = since_form(f, b, use)
            more = {"place": use_name(use)} if form == "nowhere" else {}
            found.append(diag("requires-since", at, form=form, where=where, name=nm, **more))
        for d in divisors_without_basis(e, env, v):     # 0 일 수 있는 수로 나눔(결정 111)
            found.append(diag("no-basis", at, where=where, reason=part("no-basis", "divisor", text=show(d))))
        hint = part("no-basis", "function-hint")
        for got in arguments_without_basis(e, env, v):  # 함수에 준 인자도 담는 자리다(결정 133, 8절의 판정)
            found.append(diag("no-basis", at, where=where, reason=argument_reason(*got, hint=hint)))
        if found and use == "value":
            bad.add(id(b))
        if found and use in ("requires", "cond"):
            flagged.add((use, id(b) if b is not None else None))
        probs += found
    for b in f.branches:
        if b["value"] is None:
            continue
        name, at = f.branch_name(b), f.at(b["line"], section="gives")
        who = f"{name} 의 값"
        if has_since(b["value"]):
            got = guarded(f, b, probs, flagged)
            if id(b) not in bad:    # 그 값의 자리에 근거 문제가 났으면 통과로 적지 않는다
                done.append(got)
            continue
        if ty is None:      # 열거와 예·아니오의 결과는 읽을 때 그 타입의 값인지 보았다
            if id(b) not in bad:
                done.append({"branch": name, "line": b["line"], "how": "kind"})
            continue
        env = f.env()
        r = interval(b["value"], env, v)
        g = grid(b["value"], env, v)
        why = fits(ty, r, g, value_set(b["value"], env, v))
        shown = f"{r[0]}~{r[1]}" if r else part("no-basis", "unknown-range")
        if why == "member":
            probs.append(diag("no-basis", at, where=f"함수 {f.name} 의 {who}", reason=part(
                "no-basis", "function-member", type=ty.name, allowed=members_text(ty), range=shown, grid=multiple(g))))
        elif why:
            probs.append(diag("no-basis", at, where=f"함수 {f.name} 의 {who}", reason=part(
                "no-basis", "function", type=ty.name, lo=ty.lo, hi=ty.hi, range=shown)))
        elif id(b) not in bad:
            done.append({"branch": name, "line": b["line"], "how": "type", "range": shown, "type": ty.name})
    return probs, done


def argument_reason(name, param, ty, rng, g, why, hint=""):
    """함수 name 의 입력 param(타입 ty)에 준 인자가 그 타입에 담긴다고 확인되지 않은 까닭(no-basis 의 조각). hint 는 함수
    안에서 근거를 적는 곳의 안내(기능이면 빈 글)."""
    shown = f"{rng[0]}~{rng[1]}" if rng else part("no-basis", "unknown-range")
    if why == "member":
        return part("no-basis", "function-argument-member", name=name, param=param, type=ty.name,
                    allowed=members_text(ty), range=shown, grid=multiple(g), hint=hint)
    return part("no-basis", "function-argument", name=name, param=param, type=ty.name, lo=ty.lo, hi=ty.hi,
                range=shown, hint=hint)


def unguarded(e, v, guarded=False):
    """식 e 에서 since 바로 안(as 는 지난다)에 있지 않은 부름 가운데 requires 가 있는 함수의 이름들(6절: 부르는 쪽이
    since 로 근거를 댐)."""
    if isinstance(e, list):
        return [x for a in e for x in unguarded(a, v)]
    if not isinstance(e, tuple) or not e:
        return []
    out = []
    if e[0] == "call":
        d = callee(v, e[1])
        fn = d.get("function") if d else None
        if fn is not None and fn.requires is not None and not guarded:
            out.append(e[1])
    if e[0] == "since":
        return out + unguarded(e[1], v, True)
    if e[0] == "as":
        return out + unguarded(e[1], v, guarded) + [x for a in e[2:] for x in unguarded(a, v)]
    return out + [x for a in e[1:] for x in unguarded(a, v)]


def guarded(f, b, probs, flagged):
    """since guard 의 값: 선언된 전체 가운데 requires 와 갈래의 조건이 성립하는 입력마다 값이 정해지고 결과 타입에 담기는가
    (결정 111, 12절의 "선언된 전체"). requires 나 조건의 값이 정해지지 않는 입력은 값의 탓으로 적지 않고 그 자리에 한 번
    알린다. 그 자리에 근거 문제(no-basis, requires-since)가 이미 났으면(flagged) 그것이 탓이므로 다시 적지 않는다."""
    v, name = f.vocab, f.branch_name(b)
    at = f.at(b["line"], section="gives")
    n = 1
    for p in f.params:      # 펼치기 전에 센다
        n *= declared_size(f.ptypes[p], v)
    if n > DECLARED_MAX:
        probs.append(diag("function-negative", at, form="too-many", name=f.name, where=f"{name} 의 값", n=n,
                          cap=DECLARED_MAX))
        return {"branch": name, "line": b["line"], "how": "unchecked", "inputs": n}
    count = 0
    for args in product(*[declared(f.ptypes[p], v) for p in f.params]):
        env = dict(zip(f.params, args))
        held = True
        for use, e, key, where, place in (
                ("requires", f.requires, None, "requires", f.at(f.requires_line, section="requires")),
                ("cond", b["cond"], id(b), f"{name} 의 조건", at)):
            try:
                if not f.holds(e, env):
                    held = False
                    break
            except WDViolation as w:    # 부른 함수의 빈틈 따위. 열거하지 않은 입력이라 [1/3] 이 보지 못했다
                if (use, key) not in flagged:
                    flagged.add((use, key))
                    probs.append(diag("function-negative", place, name=f.name, where=where, input=f.shown(args),
                                      detail=str(w)))
                held = False
                break
        if not held:
            continue
        count += 1
        try:
            f.stored(f.ev(b["value"], env), own=True)
        except WDViolation as w:
            probs.append(diag("function-negative", at, name=f.name, where=f"{name} 의 값", input=f.shown(args),
                              detail=str(w)))
            return {"branch": name, "line": b["line"], "how": "failed", "inputs": count}
    return {"branch": name, "line": b["line"], "how": "since", "inputs": count, "type": f.result}


def outcomes(f, values, done):
    """값을 내는 갈래에 맞는 열거한 입력마다 값을 낸다. (진단들, [(입력, 결과)…]). [2/3] 이 통과로 본 since 없는 값(done 의
    how 가 type 이나 kind)이 그래도 정해지지 않으면(부른 함수가 그 입력에서 값을 내지 못함 따위) 그 갈래마다 첫 입력을
    알리고(열거한 입력에서 찾았다고 적음), 그 갈래를 통과에서 뺀다. since 가 있는 값은 [2/3] 이 선언된 전체에서 보았고,
    타입으로 확인되지 않은 값은 [2/3] 이 no-basis 로 알렸으므로 건너뛴다."""
    probs, inputs, told = [], [], set()
    passed = {c["line"]: c for c in done if c["how"] in ("type", "kind")}
    for args in values:
        try:
            inputs.append((args, f.call(args, own=True)))
        except WDViolation as w:
            b = f.matched(dict(zip(f.params, args)))[0]
            if b["line"] not in passed or id(b) in told:
                continue
            told.add(id(b))
            passed[b["line"]]["how"] = "failed"
            probs.append(diag("function-negative", f.at(b["line"], section="gives"), form="enumerated", name=f.name,
                              where=f"{f.branch_name(b)} 의 값", input=f.shown(args), detail=str(w)))
    return probs, inputs


def propositions(f, inputs):
    """[3/3] 명제: always 를 값을 내는 열거한 입력에서만 본다(평가 반복 1바퀴의 설계 변경 3). 진단들."""
    probs = []
    for s in f.always:
        at = f.at(s["line"], section="always", statement=s["id"])
        for args, out in inputs:
            env = dict(zip(f.params, args), result=("yes" if out else "no") if isinstance(out, bool) else out)
            try:
                ok = f.holds(s["expr"], env)
            except WDViolation as w:
                probs.append(diag("function-negative", at, who=s["id"], name=f.name, where=f"명제 {s['id']}",
                                  input=f.shown(args), detail=str(w)))
                break
            if not ok:
                probs.append(diag("function-always", at, who=s["id"], name=f.name, id=s["id"], input=f.shown(args),
                                  result=show_value(out)))
                break
    return probs


def run_check(args):
    """명령 check 가 함수 파일을 받았을 때(cli 는 기능과 같은 check 를 부르고 check.run_check 가 여기로 넘긴다)."""
    res = new("check")
    try:
        f, world = load(args.feature, args.world)
    except GoetheError as e:
        return failed(res, e)
    res.update(function=f.name, vocabulary=f.vocab.name, world={"name": world.name})
    probs, summary, values = branches(f, world)     # values 가 None 이면 조건을 평가하지 못해 멈췄다
    res["branches"] = dict(summary, problems=[add(res, p) for p in probs])
    res["world"]["inputs"] = summary["inputs"]
    bprobs, done = basis(f) if values is not None else ([], [])
    oprobs, inputs = outcomes(f, values, done) if values is not None else ([], [])
    bprobs += oprobs
    res["places"] = {"checked": done, "problems": [add(res, p) for p in bprobs]}
    aprobs = propositions(f, inputs)
    res["always"] = {"statements": len(f.always), "inputs": len(inputs), "problems": [add(res, p) for p in aprobs]}
    res["evidence"] = None      # 함수의 증거는 아직 장부에 적지 않는다(C-54 가. 감사는 2단계의 마)
    return finish(res, 1 if probs or bprobs or aprobs else 0)


def print_check(res):
    print(f"함수 {res['function']}  (어휘 {res['vocabulary']}, 범위 {res['world']['name']}: "
          f"열거한 입력 {res['world']['inputs']}가지)\n")
    print("[1/3] 갈래 (열거한 값)")
    b = res["branches"]
    for p in b["problems"]:
        print(f"  오류  {p['message']}")
    if not b["problems"]:
        req = "" if b["required"] == b["inputs"] else f" 가운데 requires 가 성립하는 {b['required']}가지"
        refused = f", 거절 {b['refused']}가지" if b["refused"] else ""
        print(f"  통과  열거한 입력 {b['inputs']}가지{req}가 저마다 갈래 하나에 맞습니다 "
              f"(갈래 {b['branches']}개{refused})")
    if "required" in b:
        print_rest(res)
    print("\n결과: " + ("실패. 위 오류를 해결해야 합니다." if res["exit"] else
                       "통과. 함수의 증거는 아직 장부에 기록하지 않습니다."))


def print_rest(res):
    print("\n[2/3] 담는 자리와 근거 (선언된 전체)")
    pl = res["places"]
    for p in pl["problems"]:
        print(f"  오류  {p['message']}")
    for c in pl["checked"]:
        if c["how"] == "type":
            print(f"  통과  {c['branch']} 의 값: 타입으로 확인 (식의 범위 {c['range']}, {c['type']} 에 담김)")
        elif c["how"] == "since":
            print(f"  통과  {c['branch']} 의 값: since guard 가 성립하는 선언된 전체의 입력 {c['inputs']}가지에서 값이 "
                  f"정해지고 {c['type']} 에 담깁니다")
        elif c["how"] == "kind":
            print(f"  통과  {c['branch']} 의 값: 결과 타입의 값입니다")
    print("\n[3/3] 명제 (값을 내는 열거한 입력)")
    a = res["always"]
    for p in a["problems"]:
        print(f"  오류  [{p['who']}] {p['message']}")
    if not a["problems"] and a["statements"]:
        print(f"  통과  명제 {a['statements']}개가 값을 내는 입력 {a['inputs']}가지에서 성립합니다")
    if not a["statements"]:
        print("  (없음)")


# ───────────────────────── 기능이 부르는 함수 ─────────────────────────

def called_names(x, out):
    """식 트리와 그것을 담은 사전·목록에서 부른 이름들."""
    if isinstance(x, dict):
        for y in x.values():
            called_names(y, out)
    elif isinstance(x, (list, set, frozenset)):
        for y in x:
            called_names(y, out)
    elif isinstance(x, tuple) and x:
        if x[0] == "call" and len(x) >= 3 and isinstance(x[1], str):
            out.add(x[1])
        for y in x[1:]:
            called_names(y, out)
    return out


def attach(feature_path, vocab, feat):
    """기능이 부르는, 어휘에 없는 이름 가운데 같은 폴더의 함수를 읽어 vocab.functions 에 둔다. 읽기의 오류의 목록.
    함수 파일이 없는 이름은 그대로 둔다(예전처럼 평가할 때 unknown-define). 다른 어휘를 쓰는 함수 파일만 있으면 그 까닭을
    알린다(함수가 함수를 부를 때와 같은 function-reads). 어휘의 정의와 효과는 함수를 부르지 못한다(define_calls)."""
    vocab.functions = {}
    names = sorted(n for n in called_names(vars(feat), set()) if n not in vocab.defines)
    if not names:
        return []
    lib = Library(feature_path, vocab)
    if not any(n in lib.index for n in names):
        return []
    errors = []
    fat = {"file": rel(feature_path), "role": "feature", "line": None}
    for n in names:
        if n not in lib.index or n in lib.loaded:
            continue
        try:
            got = lib.candidate(n)
            if isinstance(got, dict):
                raise GoetheError("function-reads", fat, form="feature", name=feat.name, reason=part(
                    "function-reads", "vocabulary", text=n, uses=got["uses"], vocab=vocab.name))
            if got is not None:
                lib.load(got)
        except GoetheError as e:
            errors.append(e)
    errors += lib.errors
    if not errors:
        cycles = set()
        for g in list(lib.loaded.values()):
            errors += static(g, lib, cycles)
    if not errors:
        errors += define_calls(vocab)
    return errors


def define_calls(vocab):
    """어휘의 정의나 사건의 effect: 가 같은 폴더의 함수를 부르면 오류다. 어휘의 글은 함수를 부르지 못한다(17.3 은 기능이
    함수를 부르는 것만 연다). 정의와 효과를 평가할 때(model.ev)도 함수를 찾지 않으므로, 기능이 그 함수를 따로 부르든
    아니든 판정이 같다(같은 unknown-define)."""
    def calls(exprs):
        return next((n[1] for e in exprs for n in walk(e)
                     if n[0] == "call" and n[1] not in vocab.defines and n[1] in vocab.functions), None)

    out = []
    for nm, d in vocab.defines.items():
        name = calls([d["expr"]])
        if name is not None:
            out.append(GoetheError("unknown-define", {"file": rel(vocab.path), "role": "vocabulary",
                                                      "line": d.get("line")}, name=name))
    for nm, ev_ in vocab.events.items():
        eff = ev_.get("effect") if isinstance(ev_, dict) else None
        name = calls([eff["target"], eff["amount"]]) if eff else None
        if name is not None:
            out.append(GoetheError("unknown-define", {"file": rel(vocab.path), "role": "vocabulary",
                                                      "line": getattr(eff["text"], "no", None)}, name=name))
    return out


def refusing_calls(vocab, feat, world):
    """기능의 식이 거절할 수 있는 함수를 부르면 오류다(발견 20 의 가장 좁은 꼴: 부른 쪽이 거절을 받는 꼴이 정해지기 전)."""
    if not getattr(vocab, "functions", None):
        return []
    out = []
    for (holder, key), env, at, who in places(vocab, feat, world):
        try:
            refusing(vocab, holder[key], at, who)
        except GoetheError as e:
            out.append(e)
    return out


def call_problems(feat, vocab):
    """기능이 함수를 부른 곳의 근거. requires 가 있는 함수를 since 없이 부른 곳(6절: 부르는 쪽이 since 로 근거를 댐)과,
    since 없이 준 인자가 입력의 수 타입에 담긴다고 타입으로 확인되지 않는 곳(결정 133 의 담는 자리, 8절의 판정의 호출의
    인자). 닫힘 검사의 진단들."""
    if not getattr(vocab, "functions", None):
        return []
    out = []
    for (holder, key), env, at, who in places(vocab, feat):
        for nm in unguarded(holder[key], vocab):
            out.append(diag("requires-since", at, where=who, name=nm))
        for got in arguments_without_basis(holder[key], env, vocab):
            out.append(diag("no-basis", at, where=who, reason=argument_reason(*got)))
    return out
