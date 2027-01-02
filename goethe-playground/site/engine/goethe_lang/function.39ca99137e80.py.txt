# -*- coding: utf-8 -*-
"""2단계의 함수(제안 문서 6절, 17.3 의 가. C-54 가).

함수 파일은 머리줄 'function <이름>(<입력>: <타입>, …) : <결과 타입>[, refuses <사유>]     uses <어휘>  grammar: 2',
승인 줄(unapproved 나 approved: …), 그리고 절 requires, gives, always 와 적지 않아도 되는 examples(2단계의 마, fn_examples)의
차례다. gives 는 갈래 없는 식 하나이거나
'when <조건>: <식>' 과 'when <조건>: refused <사유>' 의 갈래들이다.

read 가 파일을 읽어 Function 을 만들고, 갈래 없는 gives 는 조건이 늘 참인 갈래 하나로 펼친다(8절 "핵심 꼴로 펼치기"의
"함수와 결정표", 2절의 다섯째 원칙, 결정 115). 판정(run_check)은 펼친 갈래만 본다.
  [1/3] 갈래: 범위가 연 값의 곱(12절의 "열거한 값") 가운데 requires 가 성립하는 입력마다 맞는 갈래가 정확히 하나다.
        맞는 입력이 없는 갈래는 공허하다(발견 19). 머리줄의 refuses 와 갈래의 refused 가 맞는다.
  [2/3] 담는 자리와 근거: since 가 없는 값은 입력의 선언된 전체에서 결과 타입에 담긴다(결정 133). since guard 의 값은
        선언된 전체 가운데 requires 와 그 갈래의 조건이 성립하는 입력마다 정해지고 결과 타입에 담긴다(결정 111).
        함수에 준 인자도 담는 자리라 since 가 없으면 입력 타입으로 확인한다(결정 133, 8절의 판정).
        since <단위>.<명제> 의 값은 인용한 명제가 성립하는 모든 값에서, 그렇게 보이지 못하면 범위가 연 입력에서 본다
        (2단계의 마, fn_cited).
  [3/3] 명제: always 는 값을 내는 열거한 입력에서만 본다(평가 반복 1바퀴의 설계 변경 3, 6절).
기능은 같은 폴더에서 같은 어휘를 쓰는 함수를 부른다(attach). 거절할 수 있는 함수를 부르는 것은 오류이고(발견 20 의 가장
좁은 꼴, refusing_calls), requires 가 있는 함수는 부르는 쪽이 since 로 근거를 보이고, 함수에 준 인자는 입력 타입으로
확인한다(call_problems). 어휘의 정의와 효과는 함수를 부르지 못한다(define_calls). 함수는 기능을 부르거나 상태를 읽지 못하고, 서로
부르는 고리가 없다(6절). 기능이 부르는 함수 파일은 기능의 진술과 승인의 해시에 든다(ledger.called_files).

결정표(decision, C-54 나)는 decision.Decision 이 Function 을 이어받아 행마다 칸의 조건을 이은 갈래 하나로 펼친다(8절).
판정과 같은 폴더의 부름은 여기의 것을 그대로 쓰고, 코드와 글은 종류(KIND, NOUN)에 따라 가른다(f.code). 소유자의 답
(사용자가 2026-12-19 에 정함): values 줄이 없는 예·아니오와 열거 타입의 입력은 선언된 전체로 열고(196-3, values_problems),
넓은 타입의 since guard 는 단순한 비교로 좁힌 구간에서 확인하며(196-9, narrowed), 거절할 수 있는 함수의 부름은 since 바로
안에서 받는다(196-1, unguarded 의 want="refuses")."""
import os
import re
from itertools import product, takewhile

from .errors import GoetheError, WDViolation
from .expr import Parser2
from .ir import held_back, walk
from .ledger import ledger_record, unit_hashes
from .model import View, ev, show_value
from .numeric import (ANY, CONDS, ENUM, VALUE_OF, Units, arguments_without_basis, callee, divisors_without_basis, fits,
                      grid, has_since, interval, is_member, may_be_zero, members_text, multiple, places, resolve_calls, show,
                      value_kind, value_set, zero_divisors)
from .registry import ENTRIES, diag, part
from .fn_cited import basis_entry, check_refs, cited_refs, outer_since, reached
from .fn_examples import conflict, example_holds, example_item, print_examples, read_examples

# 함수와 결정표가 함께 쓰는 진단. 코드는 글자 그대로 적는다(tests/test_diagnostics.py 의 NoBypassStaticTest). 종류마다
# 코드가 다르므로 (종류, 진단) 으로 찾는다
ERROR = {
    ("function", "form"): lambda at, kw: GoetheError("function-form", at, **kw),
    ("decision", "form"): lambda at, kw: GoetheError("decision-form", at, **kw),
    ("function", "reads"): lambda at, kw: GoetheError("function-reads", at, **kw),
    ("decision", "reads"): lambda at, kw: GoetheError("decision-reads", at, **kw),
    ("function", "values"): lambda at, kw: GoetheError("function-values", at, **kw),
    ("decision", "values"): lambda at, kw: GoetheError("decision-values", at, **kw),
}
PROBLEM = {
    ("function", "overlap"): lambda at, kw: diag("function-overlap", at, **kw),
    ("decision", "overlap"): lambda at, kw: diag("decision-overlap", at, **kw),
    ("function", "gap"): lambda at, kw: diag("function-gap", at, **kw),
    ("decision", "gap"): lambda at, kw: diag("decision-gap", at, **kw),
    ("function", "vacuous"): lambda at, kw: diag("function-vacuous", at, **kw),
    ("decision", "vacuous"): lambda at, kw: diag("decision-vacuous", at, **kw),
    ("function", "negative"): lambda at, kw: diag("function-negative", at, **kw),
    ("decision", "negative"): lambda at, kw: diag("decision-negative", at, **kw),
    ("function", "always"): lambda at, kw: diag("function-always", at, **kw),
    ("decision", "always"): lambda at, kw: diag("decision-always", at, **kw),
    ("function", "refuses"): lambda at, kw: diag("function-refuses", at, **kw),
    ("decision", "refuses"): lambda at, kw: diag("decision-refuses", at, **kw),     # C-59(14-1 의 답 (가))
}
REASON = {
    ("function", "form"): lambda piece, kw: part("function-form", piece, **kw),
    ("decision", "form"): lambda piece, kw: part("decision-form", piece, **kw),
    ("function", "reads"): lambda piece, kw: part("function-reads", piece, **kw),
    ("decision", "reads"): lambda piece, kw: part("decision-reads", piece, **kw),
    ("function", "values"): lambda piece, kw: part("function-values", piece, **kw),
    ("decision", "values"): lambda piece, kw: part("decision-values", piece, **kw),
    ("function", "negative"): lambda piece, kw: part("function-negative", piece, **kw),
    ("decision", "negative"): lambda piece, kw: part("decision-negative", piece, **kw),
    ("function", "refuses"): lambda piece, kw: part("function-refuses", piece, **kw),
    ("decision", "refuses"): lambda piece, kw: part("decision-refuses", piece, **kw),
}
# 부른 함수나 결정표의 값이 정해지지 않음(model 의 negative 의 조각)
VIOLATION = {
    ("fn", "argument"): lambda kw: WDViolation("fn-argument", **kw),
    ("dc", "argument"): lambda kw: WDViolation("dc-argument", **kw),
    ("fn", "branches"): lambda kw: WDViolation("fn-branches", **kw),
    ("dc", "branches"): lambda kw: WDViolation("dc-branches", **kw),
    ("fn", "refused"): lambda kw: WDViolation("fn-refused", **kw),
    ("dc", "refused"): lambda kw: WDViolation("dc-refused", **kw),     # C-59(14-1 의 답 (가))
}
from .result import add, failed, finish, new
from .syntax import (Collect, approval_fault, bare_calls, check_none, check_place, check_requires, check_twice, check_where,
                     find_vocab, grammar_mark, grammar_of, in_file, need_file, numbered, parse_expr, parse_stmts, parse_vocab,
                     parse_world, read_lines, rel, utf8_file)


# 이름은 식의 이름처럼 영문자, 숫자, _ 만 쓴다(expr 의 낱말과 같음). 그래야 부를 수 있다
HEADER = re.compile(r"^function\s+(\S+?)\s*\((.*)\)\s*:\s*(.+?)\s+uses\s+([A-Za-z_][A-Za-z0-9_]*)(?:\s+grammar:\s*\S*)?\s*$")
NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
SECTIONS = ("requires", "gives", "always", "examples")
OPTIONAL = ("examples",)    # 적지 않아도 되는 절(부록의 [ examples ]). 적었으면 비우지 않는다
# 함수에 아직 받지 않는 절(6절의 ensures, 7절의 결정표)
LATER = {"ensures": ("ensures 절(성질로 정의)", "4단계, 제안 문서 goethe-2-core-grammar.md 17.5절"),
         "table": ("table 절(결정표)", "결정표는 머리줄이 decision 인 결정표 파일에 씁니다(언어 안내서 15장)")}
ENUMERATED_MAX = 200000     # 열거한 입력의 상한. 넘으면 범위를 줄이라고 알린다
DECLARED_MAX = 200000       # since guard 를 볼 선언된 전체의 입력의 상한
# 단순한 비교(196-9 의 답의 가장 좁은 꼴): 수 입력과 정수 리터럴을 견주는 다섯 비교. 열거와 예·아니오의 입력은 값 하나와
# equals 로 견준 것만 받는다. 199-1 의 답 (가)(사용자가 2026-12-20 에 정함, 결정 283)로 결정표의 칸의 수 입력의
# between <정수> and <정수> inclusive 와 열거 입력의 is one of 를 더했다. is not, 입력끼리의 비교, not, or 는 받지 않는다(그때는 열거)
SIMPLE = ("at least", "at most", "more than", "less than", "equals")


def first_word(path):
    """파일의 첫 줄의 첫 낱말(읽지 못하거나 비었으면 None). check 가 함수와 결정표 파일을 가르는 데 쓴다. 보통 파일이 아니면(폴더,
    파이프, 장치) 열지 않는다(C-48: 파이프는 열면 기다리고 장치는 끝없이 읽힌다). 그런 경로는 예전처럼 load 가 알린다."""
    if not os.path.isfile(path):
        return None
    try:
        with open(path, "rb") as fh:
            words = fh.readline(4096).decode("utf-8", "replace").split()
    except OSError:
        return None
    return words[0] if words else None


def is_unit(path):
    """함수나 결정표 파일인가. 명령마다 맨 앞에서 기능과 가른다(2단계의 마)."""
    return first_word(path) in ("function", "decision")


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
    갈래 하나(no 는 None)다. always 는 [{id, expr, line}] 이다. KIND 따위는 결정표(decision.Decision)가 바꾼다."""
    KIND, NOUN, ROW, WD = "function", "함수", "갈래", "fn"
    USES = {"requires": "requires", "cond": "when 갈래의 조건", "always": "always 의 명제"}
    BARE = "갈래 없는 gives 의 값"   # since guard 를 적지 못하는 값의 자리(divisor_place)

    def __init__(self, path):
        self.path, self.name, self.uses, self.vocab = path, None, None, None
        self.params, self.ptypes, self.result, self.refuses = [], {}, None, []
        self.approval, self.line = "unapproved", 1
        self.requires, self.requires_line = None, None
        self.branches, self.always, self.examples = [], [], []
        self.opened = {}    # values 줄 없이 선언된 전체로 연 입력(196-3): {입력: 값들}
        self._view = None

    # ── 자리와 글 ──
    def at(self, line=None, **more):
        return dict({"file": rel(self.path), "role": self.KIND, "line": line}, **more)

    def error(self, x, at, **kw):
        """종류에 맞는 코드(function-x 나 decision-x)의 GoetheError."""
        return ERROR[self.KIND, x](at, kw)

    def problem(self, x, at, **kw):
        """종류에 맞는 코드의 진단(판정의 문제)."""
        return PROBLEM[self.KIND, x](at, kw)

    def reason(self, x, piece, **kw):
        """종류에 맞는 코드의 조각."""
        return REASON[self.KIND, x](piece, kw)

    def violation(self, x, **kw):
        """부른 쪽에서 이 함수의 값이 정해지지 않음."""
        return VIOLATION[self.WD, x](kw)

    def fpart(self, piece, **kw):
        return part("function-form", piece, **kw)

    def form_error(self, at, piece, **kw):
        return self.error("form", at, reason=self.fpart(piece, **kw))

    def branch_at(self, b):
        return self.at(b["line"], section="gives")

    def rows_at(self):
        """갈래 전체의 자리(빈틈)."""
        return self.at(self.line, section="gives")

    def use_name(self, use):
        return self.USES.get(use, use)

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
            raise WDViolation("limit", what=f"{self.NOUN} {self.name} 의 결과", value=out, type=ty.name, lo=ty.lo,
                              hi=ty.hi)
        if not is_member(ty, out):
            if own:
                raise WDViolation("fn-result-member", value=out, type=ty.name, allowed=members_text(ty))
            raise WDViolation("member", what=f"{self.NOUN} {self.name} 의 결과", value=out, type=ty.name,
                              allowed=members_text(ty))

    def admit(self, args):
        """받는 입력인가: 인자가 입력 타입의 값이고 requires 가 성립한다. 아니면 WDViolation, 맞으면 그 입력의 환경이다."""
        for p, x in zip(self.params, args):
            ty = self.ptypes[p]
            t = self.vocab.types.get(ty)
            if t is not None and isinstance(x, int) and not isinstance(x, bool) and not is_member(t, x):
                raise self.violation("argument", name=self.name, param=p, value=x, type=ty,
                                  allowed=members_text(t))
            vals = self.vocab.enum_types.get(ty)
            if vals is not None and x not in vals:
                raise self.violation("argument", name=self.name, param=p, value=show_value(x), type=ty,
                                  allowed=", ".join(vals))
        env = dict(zip(self.params, args))
        if not self.holds(self.requires, env):
            raise WDViolation("fn-requires", name=self.name, input=self.shown(args))
        return env

    def call(self, args, own=False):
        """기능이나 다른 함수가 부른 값. 인자가 입력 타입의 값이 아니거나, requires 가 거짓이거나, 맞는 갈래가 하나가
        아니거나, 거절하거나, 결과가 결과 타입 밖이면 값이 정해지지 않는다(WDViolation). own 은 stored 를 본다."""
        env = self.admit(args)
        got = self.matched(env)
        if len(got) != 1:
            raise self.violation("branches", name=self.name, input=self.shown(args), n=len(got))
        if got[0]["refused"]:
            raise self.violation("refused", name=self.name, input=self.shown(args), word=got[0]["refused"])
        out = self.ev(got[0]["value"], env)
        # 결과가 yes or no 인 함수와 결정표의 값은 한 가지(참과 거짓)로 낸다. 갈래의 값에 적은 yes, no(13-2 의 답 (가), 사용자가
        # 2026-12-22 에 정함)는 글로 평가되므로 맞춘다. 맞추지 않으면 부르는 쪽의 not 이 글 "no" 를 참으로 읽는다
        kind = value_kind(self.result, self.vocab)
        if out in ("yes", "no") and kind is not None and kind[0] != ENUM:
            out = out == "yes"
        self.stored(out, own)
        return out

    def answer(self, args):
        """입력 args 의 결과: ("value", 값)(예·아니오는 yes, no), ("refused", 사유), ("none", 값이 정해지지 않는 까닭)."""
        try:
            env = self.admit(args)
            got = self.matched(env)
            if len(got) == 1 and got[0]["refused"]:
                return "refused", got[0]["refused"]
            out = self.call(args, own=True)
        except WDViolation as w:
            return "none", str(w)
        return "value", ("yes" if out else "no") if isinstance(out, bool) else out

    # ── 식이 적힌 곳 ──
    def claims(self):
        """입력과 result 를 읽는 문장들: always 의 명제와 예시의 expect. (문장, 자리, 이름) 의 목록."""
        out = [(s, self.at(s["line"], section="always", statement=s["id"]), f"명제 {s['id']}") for s in self.always]
        return out + [(x, self.at(x["expect_line"], section="examples", statement=x["id"]), f"예시 {x['id']} 의 expect")
                      for x in self.examples if x["expr"] is not None]

    def places(self):
        """(식, 자리, 이름, 갈래, 쓰는 자리) 의 목록. 쓰는 자리는 requires, cond, value, always 다(결정표는 head, cell,
        value, always)."""
        out = []
        if self.requires is not None:
            out.append((self.requires, self.at(self.requires_line, section="requires"), "requires", None, "requires"))
        for b in self.branches:
            name = self.branch_name(b)
            if b["cond"] is not None:
                out.append((b["cond"], self.at(b["line"], section="gives"), f"{name} 의 조건", b, "cond"))
            if b["value"] is not None:
                out.append((b["value"], self.at(b["line"], section="gives"), f"{name} 의 값", b, "value"))
        return out + [(s["expr"], at, name, s, "always") for s, at, name in self.claims()]

    def resolve(self, errs):
        """이름 붙인 인자를 입력의 차례로 놓는다(결정 116). 평가와 단위의 검사가 그 차례를 쓴다."""
        v = self.vocab
        if self.requires is not None:
            with errs.item():
                self.requires = resolve_calls(self.requires, v, self.at(self.requires_line, section="requires"))
        for b in self.branches:
            with errs.item():
                at = self.branch_at(b)
                b["cond"] = resolve_calls(b["cond"], v, at) if b["cond"] is not None else None
                b["value"] = resolve_calls(b["value"], v, at) if b["value"] is not None else None
        for s, at, _ in self.claims():
            with errs.item():
                s["expr"] = resolve_calls(s["expr"], v, at)

    def units(self, errs):
        """리터럴 0 으로 나눔과 단위와 값의 갈래(numeric.Units). 자리마다 0 으로 나눔을 먼저 보고 그 자리에 그것이 없을
        때만 단위를 본다. 자리의 차례로 알린다(59fadcb 의 함수와 같은 진단. 독립 검토 INT-2)."""
        for e, at, who, b, use in self.places():
            with errs.item():
                zero_divisors(e, at, f"{self.NOUN} {self.name} 의 {who}")
                u = Units(self.vocab, at)
                if use in ("requires", "cond"):
                    u.cond(e, self.env())
                elif use == "always":
                    u.cond(e, self.env(result=True))
                else:
                    result_kind(self, u, e)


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
    choice(f)
    return f


CHOICE_BRANCHES = 5     # 결정 134: 식 하나만 살피는 함수는 갈래가 이보다 많지 않아야 한다(많으면 결정표)


def literal(e, v):
    """정수 리터럴과 열거 값, yes, no(200-7 의 답 (가)). 입력의 이름은 열거 값이나 yes, no 와 같지 못하다(param-clash)."""
    return e[0] == "num" or (e[0] == "var" and (e[1] in v.enums or e[1] in ("yes", "no")))


def examined(cond, out, v):
    """when 갈래의 조건이 살피는 식들(199-2 의 답 (가), 사용자가 2026-12-20 에 정함, 결정 284): 비교, is one of, between 의
    왼쪽 식과, 그대로 조건으로 쓴 예·아니오 값(입력, 부름). and, or, not 은 그 안을 본다. 리터럴(정수, 열거 값, yes, no)은
    살피는 식으로 세지 않고, 비교의 왼쪽이 리터럴이면 오른쪽을 센다(200-7 의 답 (가), 사용자가 2026-12-21 에 정함. 예전에는
    when 0 equals n 의 0 도 세어 둘이었다). 그 밖의 비교는 지금처럼 왼쪽만 센다(14-1 의 답: 견줄 대상을 왼쪽에 둔다)."""
    if cond is None:
        return out
    if cond[0] in ("and", "or", "implies", "iff"):
        examined(cond[1], out, v)
        examined(cond[2], out, v)
    elif cond[0] == "not":
        examined(cond[1], out, v)
    elif cond[0] == "cmp":
        out += [x for x in ([cond[3]] if literal(cond[2], v) else [cond[2]]) if not literal(x, v)]
    elif cond[0] in ("oneof", "between"):
        out += [] if literal(cond[1], v) else [cond[1]]
    elif not literal(cond, v):
        out.append(cond)
    return out


ATOMS = ("num", "var", "field", "call", "lookup", "count")
SPELLED = {"times": "{a} times {b}", "rem": "remainder of {a} by {b}", "larger": "larger of {a} and {b}",
           "smaller": "smaller of {a} and {b}", "and": "{a} and {b}", "or": "either {a} or {b}",
           "iff": "{a} exactly when {b}"}     # or 는 either … or 로 적는다(맨 or 는 받지 않음. PR #205 의 넘길 것 1, C-59)


def spelled(e):
    """선택 규칙의 글에 적는 식(PR #200 의 남은 질문 4 의 권고, C-58). 부름은 인자째로 'IsBig(n: m)' 처럼 적는다. 읽은 나무에서
    다시 쓰므로 괄호는 겹친 식에만 붙고 사이 띄기는 한 칸이다. 이 글이 다루지 않는 식(for every, whenever)은 '조건식' 이다. 예전에는
    부름을 'IsBig(…)' 로 줄여 인자만 다른 두 부름이 똑같이 찍혔고, count of 와 sum of 와 '<엔티티> of' 는 '식' 이라고만 찍혔다(평가 반복
    20바퀴의 오류 9, C-76)."""
    def inner(x):
        return spelled(x) if x[0] in ATOMS else f"({spelled(x)})"
    k = e[0]
    if k == "num":
        return str(e[1])
    if k == "var":
        return e[1]
    if k == "field":
        return f"{spelled(e[1])}.{e[2]}" if e[1][0] != "lookup" else f"({spelled(e[1])}).{e[2]}"
    if k in ("lookup", "count", "sum"):
        from .formatter import WRITE    # formatter 는 이 모듈을 부른다
        return WRITE(e)
    if k == "call" and len(e) >= 4:
        return f"{e[1]}({', '.join(f'{n}: {spelled(x)}' for n, x in zip(e[3], e[2]))})"
    if k == "bin":
        return f"{inner(e[2])} {e[1]} {inner(e[3])}"
    if k in SPELLED:
        return SPELLED[k].format(a=inner(e[1]), b=inner(e[2]))
    if k == "div":
        return f"{inner(e[1])} divided by {inner(e[2])} rounded {e[3]} to {e[4]}"
    if k == "as":
        return f"{inner(e[1])} as {e[2]}"
    if k == "since":
        return f"{inner(e[1])} since {', '.join(e[2])}"
    if k == "cmp":
        return f"{inner(e[2])} {e[1]} {inner(e[3])}"
    if k == "oneof":
        return f"{inner(e[1])} is one of {', '.join(map(str, e[2]))}"
    if k == "between":
        return f"{inner(e[1])} between {inner(e[2])} and {inner(e[3])} inclusive"
    if k == "not":
        return f"not {inner(e[1])}"
    return "조건식" if k in CONDS else "식"


def choice(f):
    """함수 쪽의 선택 규칙(결정 118, 134): when 갈래의 조건이 살피는 식이 둘 이상이거나 갈래가 다섯을 넘으면 결정표로
    쓴다(199-2 의 답 (가), 결정 284). 같은 식(같은 나무로 읽히는 것, 이름 붙은 인자의 차례만 다른 부름)은 하나로 센다.
    결정표의 선택 규칙(decision.choice)과 짝이다. 갈래 없는 gives 는 살피는 식이 없다."""
    if f.KIND != "function" or not f.branches or f.branches[0]["cond"] is None:
        return
    from .decision import same
    seen, keys = [], set()
    for b in f.branches:
        for e in examined(b["cond"], [], f.vocab):
            k = same(e)
            if k not in keys:
                keys.add(k)
                seen.append(e)
    if len(seen) >= 2 or len(f.branches) > CHOICE_BRANCHES:
        # 거절이 있는 함수는 고칠 길을 함께 적는다(꼴 refuses). 결정 292 는 거절을 함수에 두게 했으나, 결정 304 부터 결정표도
        # 거절하므로 결정표의 result 칸의 refused <사유> 와 머리줄의 refuses <사유> 를 안내한다(PR #205 의 남은 질문 3)
        more = {"form": "refuses"} if f.refuses or any(b["refused"] for b in f.branches) else {}
        raise GoetheError("function-choice", f.at(f.section_lines.get("gives"), section="gives"), name=f.name,
                          exprs=", ".join(spelled(e) for e in seen), n=len(seen), rows=len(f.branches), **more)


def read_unit(path, vocab=None):
    """같은 폴더에서 부른 함수나 결정표 파일 하나를 첫 낱말로 갈라 읽는다(C-54 나)."""
    if first_word(path) == "decision":
        from .decision import read as read_decision
        return read_decision(path, vocab)
    return read(path, vocab)


def read_vocab(path, name, role="function"):
    """함수나 결정표 파일 옆의 어휘 name. 새 꼴(grammar: 2)이어야 한다. 어휘의 오류는 모아 낸다."""
    vpath = in_file(role, path, find_vocab, path, name, True)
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


ONE_OF = re.compile(r"one\s+of\b")


def whole_type(ty, rest):
    """받지 않는 타입 ty 를 오류에 적을 글. 머리줄을 쉼표에서 가르므로 바로 적은 'one of X, Y' 는 값 하나만 남아 있다. 뒤따르는 값들(rest 의
    앞쪽에서 이름 하나뿐인 것)을 이어 적은 대로 보인다(평가 반복 60바퀴의 작은 것 2, C-113)."""
    values = list(takewhile(NAME.match, rest)) if ONE_OF.match(ty) else []
    return ", ".join([" ".join(ty.split()), *values])


def read_header(f, m, head):
    """머리줄의 입력, 결과 타입, refuses. 결정표도 refuses 를 적는다(14-1 의 답 (가), 사용자가 2026-12-22 에 정함)."""
    v, at = f.vocab, f.at(1)
    if not m.group(2).strip():  # 부록의 function 과 decision 은 입력을 하나 이상 받는다(13-1 의 답 (가), 사용자가 2026-12-20 에
        # 정함, 결정 278). 입력 없는 값은 어휘의 매개변수 없는 define 이다. 예전에는 입력 없는 함수를 받았다
        raise f.form_error(at, "no-param", name=f.name)
    pieces = [x.strip() for x in m.group(2).split(",")]
    for i, piece in enumerate(pieces):
        name, colon, ty = piece.partition(":")
        name, ty = name.strip(), " ".join(ty.split())
        if not NAME.match(name):
            raise f.form_error(at, "header", text=head.strip())
        if not colon or not ty:
            raise f.form_error(at, "param", param=name)
        if name in f.ptypes:
            raise f.form_error(at, "param-twice", param=name)
        what = (f"열거 값 {name}" if name in v.enums else f"값의 이름 {name}" if name in ("yes", "no")
                else name if name in ("result", "now") else None)
        if what:
            raise f.form_error(at, "param-clash", param=name, what=what)
        if not type_ok(ty, v):
            raise f.form_error(at, "type", what=f"입력 {name}", type=whole_type(ty, pieces[i + 1:]), vocab=v.name)
        f.params.append(name)
        f.ptypes[name] = ty
    res = [x.strip() for x in m.group(3).split(",")]
    if ONE_OF.match(res[0]):
        raise f.form_error(at, "type", what="결과", type=whole_type(res[0], res[1:]), vocab=v.name)
    if len(res) > 2:    # 부록의 머리줄은 [ "," "refuses" Name ] 하나만 받는다
        raise f.form_error(at, "header", text=head.strip())
    f.result = " ".join(res[0].split())
    if not type_ok(f.result, v):
        raise f.form_error(at, "type", what="결과", type=f.result, vocab=v.name)
    for x in res[1:]:
        mm = re.match(r"^refuses\s+([A-Za-z_][A-Za-z0-9_]*)$", x)
        if mm is None:
            raise f.form_error(at, "header", text=head.strip())
        f.refuses.append(mm.group(1))
    what = ("정의" if f.name in v.defines else "사건" if f.name in v.events else "엔티티" if f.name in v.entities
            else "타입" if type_ok(f.name, v) else "열거 값" if f.name in v.enums else None)
    if what:
        raise f.form_error(at, "clash", name=f.name, vocab=v.name, what=f"{what} {f.name}")


def sections(f, lines, errs, names, later):
    """승인 줄과 절(names 의 차례로 하나씩). {절: 줄들}. 함수와 결정표가 함께 쓴다. 오류는 errs 에 모은다."""
    present, buf, sec, skipping, first = [], {s: [] for s in names}, None, False, True
    sec_line = {}
    for ln in lines:
        if not ln.strip():
            continue
        if first:       # 머리줄 다음의 첫 줄은 승인 줄이다
            first = False
            word = ln.split()[0].rstrip(":")
            if not ln[0].isspace() and word in ("approved", "unapproved"):
                f.approval = ln.strip()
                if approval_fault(ln):      # 콜론을 빠뜨린 approved(결정 371의 3, C-67)와 글이 없는 approved:, 글이 붙은 unapproved(C-70)
                    errs.errors.append(f.form_error(f.at(ln.no), "approval", text=ln.strip()))
                continue
            errs.errors.append(f.form_error(f.at(ln.no), "approval", text=ln.strip()))
        if not ln[0].isspace():
            w = ln.split()[0]
            skipping, sec = True, None
            if w in names:
                if w in present or (present and names.index(w) < names.index(present[-1])):
                    errs.errors.append(f.form_error(f.at(ln.no), "section-order", name=w))
                    continue
                present.append(w)
                sec_line[w] = ln.no
                sec, skipping = w, False
                if ln.strip() != w:     # 절 머리 뒤의 글
                    errs.errors.append(f.form_error(f.at(ln.no), "outside", text=ln.strip()))
                continue
            if w in later:
                errs.errors.append(f.form_error(f.at(ln.no), "not-yet", what=later[w][0], later=later[w][1]))
                continue
            errs.errors.append(f.form_error(f.at(ln.no), "section-unknown", name=w))
            continue
        if sec is None:
            if not skipping:
                errs.errors.append(f.form_error(f.at(ln.no), "outside", text=ln.strip()))
            skipping = True
            continue
        buf[sec].append(numbered(ln.strip(), ln.no))
    for s in names:
        if s in OPTIONAL and s not in present:
            continue
        if s not in present or not buf[s]:
            # 머리만 둔 절과 없는 절을 가르고, 절마다 적을 것이 다르면 그 절의 글을 쓴다(C-72, 평가 반복 19바퀴의 오류 6. 예전에는
            # gives 에도 none 을 적으라고 했다)
            piece = "section-blank" if s in present else "section-missing"
            own = f"{piece}-{s}"
            errs.errors.append(f.form_error(f.at(sec_line.get(s)), own if own in ENTRIES[f"{f.KIND}-form"].parts else piece, name=s))
    f.section_lines = sec_line
    return buf


def read_always(f, lines, errs):
    """always 의 명제. 증거 줄은 requires checked 뿐이다. 함수와 결정표가 함께 쓴다."""
    v, bound = f.vocab, tuple(f.params)
    check_none(lines, "always", errs, f.at(None))
    for s in parse_stmts(lines, "always", errs):
        with errs.item():
            at = f.at(s["line"], section="always", statement=s["id"])
            for clause in s["clauses"]:
                if clause != "requires":
                    raise f.form_error(at, "clause", id=s["id"], clause=clause)
            check_twice(s, at, errs, {"requires": "fn-requires"})
            if not all([check_requires(s["id"], text, dict(at, line=no or s["line"]), errs, form="fn")
                        for name, no, text in s["written"] if name == "requires"]):
                continue
            if {x.strip() for x in s["clauses"].get("requires", "").split(",") if x.strip()} != {"checked"}:
                raise f.form_error(at, "evidence", id=s["id"])
            if any(x["id"] == s["id"] for x in f.always):     # 기능의 check_statement_ids 와 같다
                raise GoetheError("duplicate-statement-id", at, form=f.KIND, id=s["id"])
            e = parse_expr(s["text"], v.enums, at=at, names=v.names, grammar=2, cond=True, bound=bound + ("result",))
            f.always.append({"id": s["id"], "expr": e, "line": s["line"]})


def read_body(f, lines, errs):
    """승인 줄과 절. 절은 requires, gives, always 의 차례로 하나씩 있고, 끝에 examples 를 적을 수 있다."""
    buf = sections(f, lines, errs, SECTIONS, LATER)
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
    read_always(f, buf["always"], errs)
    read_examples(f, buf["examples"], errs)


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
        check_place(value, "function-gives", at, name=f.name, branch="gives")     # 199-11, 결정 286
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
        # when 갈래의 조건은 between A and B inclusive 를 받는다(15-1 의 답 (가), 사용자가 2026-12-22 에 정함). whenever 와
        # exactly when 은 지금처럼 받지 않는다. 예전에는 between 도 construct-place 였다
        check_place(cond, "function-when", at, allow=("between",), name=f.name)
        # 갈래의 조건 안의 sum of … where 의 조건은 따로 조건의 자리라 between 을 지금처럼 받지 않는다(결정 300 은 갈래의
        # 조건만 열었다. C-59 의 독립 검토 parse-2)
        check_where(cond, at, f"함수 {f.name} 의 when 갈래")
        if value is not None:
            value = bare_calls(value, v.names, bound)
            # 갈래의 값은 값의 자리다. 결과가 예·아니오이면 조건으로 읽지만 명제의 구문(whenever, exactly when, between)은
            # 받지 않는다(199-11 의 답 (가), 사용자가 2026-12-20 에 정함, 결정 286. 결정표의 result 칸과 같은 검사)
            check_place(value, "function-gives", at, name=f.name, branch=f"갈래 {i}")
        f.branches.append({"no": i, "cond": cond, "value": value, "refused": word, "line": s.no, "text": s})


# ───────────────────────── 같은 폴더의 함수 ─────────────────────────

def folder_index(path):
    """path 가 있는 폴더의 .goethe 파일의 첫 줄: ({함수와 결정표의 이름: [(경로, 어휘)…]}, {기능 이름…}). 함수와 결정표는
    부르는 꼴이 같아 이름을 함께 쓴다(C-54 나)."""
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
        m = re.match(r"\s*(function|decision|feature)\s+([A-Za-z_][A-Za-z0-9_]*)\b", first)
        if m is None:
            continue
        if m.group(1) == "feature":
            feats.add(m.group(2))
            continue
        uses = re.search(r"\buses\s+([A-Za-z_][A-Za-z0-9_]*)", first)
        fns.setdefault(m.group(2), []).append((p, uses.group(1) if uses else None))
    return fns, feats


class Library:
    """한 폴더에서 부른 함수와 결정표들. 부른 이름만 읽고(read_unit), 읽은 것의 부름을 따라간다(link). vocab.functions
    에 둔다."""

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
            raise f.form_error(f.at(1), "clash-feature", name=f.name)
        self.loaded[f.name] = f
        self.vocab.functions[f.name] = f.facade()

    def candidate(self, name):
        """같은 폴더에서 이 어휘를 쓰는 함수 name 의 파일. 없으면 None. 둘 이상이면 function-form(twice), 다른 어휘를 쓰는
        파일만 있으면 function-reads(vocabulary) 의 까닭(사전), 머리줄에 uses 가 없는 파일만 있으면 그 파일의 머리줄 오류다."""
        entries = self.index.get(name, [])
        cands = [p for p, u in entries if u == self.vocab.name]
        if len(cands) > 1:     # 결정표가 끼면 결정표의 글("함수나 결정표")이고 결정표 파일을 가리킨다(독립 검토 INT-3)
            decisions = [p for p in cands if first_word(p) == "decision"]
            kind, at = ("decision", decisions[-1]) if decisions else ("function", cands[1])
            raise ERROR[kind, "form"]({"file": rel(at), "role": first_word(at), "line": 1},
                                      {"reason": REASON[kind, "form"]("twice", {"name": name, "files": ", ".join(
                                          os.path.basename(p) for p in cands)})})
        if cands:
            return cands[0]
        others = [(p, u) for p, u in entries if u]
        if others:      # 다른 어휘를 쓰는 파일. 결정표이면 결정표의 글이다(독립 검토 INT-3)
            return {"uses": others[0][1], "decision": first_word(others[0][0]) == "decision"}
        if entries:     # uses 가 없는 머리줄: 그 파일을 읽어 머리줄의 오류를 낸다
            read_unit(entries[0][0], self.vocab)
        return None

    def load(self, path):
        g = read_unit(path, self.vocab)
        self.add(g)
        self.link(g)
        return g

    def find(self, name, f, at):
        """f 가 부른 이름 name 의 함수나 결정표. 같은 폴더에서 같은 어휘를 쓰는 파일이 정확히 하나여야 한다."""
        if name in self.loaded:
            return self.loaded[name]
        got = self.candidate(name)
        if isinstance(got, dict):   # 결정표의 글은 부르는 쪽이 결정표이면 이미 "함수와 결정표"다
            piece = "decision-vocabulary" if got["decision"] and f.KIND == "function" else "vocabulary"
            raise f.error("reads", at, name=f.name, reason=f.reason("reads", piece, text=name, uses=got["uses"],
                                                                   vocab=self.vocab.name))
        if got is None:
            if name in self.features:
                raise f.error("reads", at, name=f.name, reason=f.reason("reads", "feature", text=name))
            raise f.error("reads", at, name=f.name, reason=f.reason("reads", "unknown", text=name))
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
                        raise f.error("reads", at, name=f.name, reason=f.reason("reads", "define", text=n[1]))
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
        return f.error("reads", at, name=f.name, reason=f.reason("reads", why, **kw))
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
            raise bad("none") if e == ("var", "none") and use == "value" else bad("name", text=nm)


def sinces(f, e, at, use, b=None):
    """함수의 since 는 갈래의 값의 맨 바깥(as 를 지나)에 하나만 적고, 근거는 guard 와 그 값이 부르는 단위의 명제다(결정 168,
    169. 다른 단위의 명제는 2단계의 마, fn_cited. 둘을 섞은 목록은 결정 313 의 2, C-60). guard 는 when 갈래에만 적는다. 식
    안쪽의 since 는 [2/3] 이 선언된 전체에서 보지 않으므로 받지 않는다(가장 좁은 꼴). 결정표는 result 칸의 맨 바깥이고, 칸이
    모두 any 인 행에는 근거가 될 조건이 없다(C-54 나)."""
    found = [n for n in walk(e) if n[0] == "since"]
    if not found:
        return
    if use != "value":
        raise f.form_error(at, "since-place", where=f.use_name(use))
    for n in found:
        check_refs(f, n, at)
    # 갈래 없는 gives(함수)나 칸이 모두 any 인 행(결정표)
    if b is not None and b["cond"] is None and any("guard" in n[2] for n in found):
        raise f.form_error(at, "since-guard" if b["no"] is None else "since-any", row=b["no"])
    outer = e
    while outer[0] == "as":
        outer = outer[1]
    if len(found) > 1 or outer[0] != "since":
        inner = next(n for n in found if n is not outer)
        raise f.form_error(at, "since-inner", refs=", ".join(inner[2]))


def refusing(f, e, at, where, b, use):
    """e 가 since 바로 안(as 는 지남)이 아닌 곳에서 거절할 수 있는 함수나 결정표(결정 304)를 부르면 function-call 오류(196-1
    의 답, 사용자가 2026-12-19 에 정함. 발견 20). since 바로 안의 부름은 [2/3] 이 선언된 전체에서 거절 갈래에 닿지 않는지 본다."""
    for nm, cover in unguarded(e, f.vocab, want="refuses"):
        form = since_form(f, b, use, cover)
        more = {"place": f.use_name(use)} if form.endswith("nowhere") else {}
        raise GoetheError("function-call", at, form=form, where=where, name=nm, **more, **decision_callee(f.vocab, nm))


def static(f, lib, cycles):
    """읽은 함수나 결정표 f 의 읽을 때의 검사: 부름의 고리, 읽는 이름, since 의 자리, 거절하는 함수의 부름, 인자, 리터럴
    0 으로 나눔, 단위와 값의 갈래. 오류(GoetheError)의 목록. cycles 는 이미 알린 고리(이름의 모임)다."""
    errs = Collect()
    path = cycle(f, lib.loaded)
    if path:
        if frozenset(path) in cycles:
            return []
        cycles.add(frozenset(path))
        return [f.form_error(f.at(f.line), "cycle", name=f.name, path=" → ".join(path))]
    for e, at, who, b, use in f.places():
        with errs.item():
            reads(f, e, at, use)
            sinces(f, e, at, use, b if use == "value" else None)
            refusing(f, e, at, f"{f.NOUN} {f.name} 의 {who}", b, use)
    if errs.errors:
        return errs.errors
    f.resolve(errs)
    if errs.errors:
        return errs.errors
    f.units(errs)
    return errs.errors


def result_kind(f, u, e):
    """갈래의 값이 결과 타입의 값인가. 결과가 yes or no 이면 값은 yes, no 나 조건이다(평가 반복 2바퀴의 설계 변경 2-2 의
    (가), 결정 303. 조건으로만 적게 한 결정 279 를 대체). 열거 타입이면 그 열거의 값이고, 수 타입이면 담는 자리처럼 단위를 본다(결정 131)."""
    v, env = f.vocab, f.env()
    kind = value_kind(f.result, v)
    if kind is None:
        ty = v.types.get(f.result)
        u.store(e, env, ty.unit if ty else None, f"{f.NOUN} {f.name} 의 결과 {f.result}")
    elif kind[0] != ENUM:
        bare = e[1] if e[0] == "since" else e     # 갈래의 값의 맨 바깥에 적은 since guard 는 지나 본다
        if bare[0] == "var" and bare[1] in ("yes", "no") and bare[1] not in env:
            # 결과가 yes or no 인 함수의 갈래의 값과 결정표의 result 칸은 yes, no 를 값으로 받는다(13-2 의 답 (가), 사용자가
            # 2026-12-22 에 정함. 결정 279 를 대체). 예전에는 조건만 받아 expr-kind(fn-yesno, dc-yesno)였다. 값은
            # Function.call 이 참과 거짓으로 맞춘다
            return
        u.cond(e, env)
    else:
        got = u.u(e, env)
        if got not in (ANY, ENUM) or (got == ENUM and not u.enum_fits(e, env, v.enum_types.get(f.result))):
            raise GoetheError("expr-kind", u.at, reason=part("expr-kind", "fn-result", text=show(e), name=f.name,
                                                             type=f.result, noun=f.NOUN))


def load(path, world_path=None):
    """함수나 결정표 파일 path 와 그 어휘, 범위, 부른 함수를 읽는다. (함수나 결정표, 범위)."""
    need_file("feature", path)      # 없는 파일의 종류는 모르므로 다른 명령과 같은 글이다
    f = read_unit(path)
    lib = Library(path, f.vocab)
    # 같은 폴더에 같은 어휘를 쓰는 같은 이름의 함수나 결정표가 또 있으면 그 파일의 check 도 부르는 쪽과 같은 twice 오류다
    # (평가 반복 13바퀴의 오류 3, C-57). 예전에는 부르는 쪽만 알리고 그 파일의 check 는 통과했다
    lib.candidate(f.name)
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
        world = in_file("world", world_path, parse_world, world_path, f.vocab, True)   # True: 상태 필드를 적었든 적지 않았든 받음(check_world)
        world.path = world_path
    except GoetheError as e:
        errors.append(e)
    if world is not None and not errors:
        errors += values_problems(f, world)
    if errors:
        raise GoetheError.collect(errors)
    return f, world


def values_problems(f, world):
    """입력 타입마다 범위가 연 값(12절의 "열거한 값"). 수 타입은 values 줄이 있어야 한다(결정 108). values 줄이 없는
    예·아니오와 이름 붙은 열거 타입의 입력은 선언된 전체로 연다(196-3 의 답, 사용자가 2026-12-19 에 정함. 발견 22,
    받는 사건의 값의 결정 150 과 같은 길). 연 입력은 f.opened 에 둔다."""
    out, v = [], f.vocab
    f.opened = {}
    for p in f.params:
        ty = f.ptypes[p]
        if ty in world.values:
            continue
        if ty == "yes or no" or ty in v.bool_types or ty in v.enum_types:
            f.opened[p] = list(declared(ty, v))
        else:
            out.append(f.error("values", f.at(f.line), name=f.name, param=p,
                                   reason=f.reason("values", "missing", type=ty, world=world.name)))
    if not out:
        n = 1
        for p in f.params:
            n *= len(enumerated(f, p, world))
        if n > ENUMERATED_MAX:
            out.append(f.error("values", f.at(f.line), form="too-many", name=f.name, n=n,
                                   cap=ENUMERATED_MAX))
    return out


def enumerated(f, p, world):
    """입력 p 의 열거한 값: 범위의 values 줄이나, 그 줄이 없어 연 선언된 전체(196-3)."""
    ty = f.ptypes[p]
    return world.values[ty] if ty in world.values else f.opened[p]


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
    got = declared(ty, v)       # range 의 len 은 2의 63제곱을 넘으면 OverflowError 다
    return max(0, (got.stop - got.start + got.step - 1) // got.step) if isinstance(got, range) else len(got)


def branches(f, world):
    """[1/3] 갈래(결정표는 행): 열거한 입력마다 맞는 갈래가 정확히 하나인가. (진단들, 요약, 값을 내는 입력들)."""
    probs, at = [], f.rows_at()
    combos = list(product(*[enumerated(f, p, world) for p in f.params]))
    opened = [{"input": p, "type": f.ptypes[p], "values": list(f.opened[p])} for p in f.params if p in f.opened]
    hits = {id(b): 0 for b in f.branches}
    gap, overlap, values, refused, total = [], [], [], 0, 0
    for args in combos:
        env = dict(zip(f.params, args))
        try:
            if not f.holds(f.requires, env):
                continue
        except WDViolation as w:
            probs.append(f.problem("negative", f.at(f.requires_line, section="requires"), name=f.name,
                              where="requires", input=f.shown(args), detail=str(w)))
            return probs, {"inputs": len(combos)}, None
        total += 1
        got = []
        for b in f.branches:
            try:
                ok = f.holds(b["cond"], env)
            except WDViolation as w:
                probs.append(f.problem("negative", f.branch_at(b), name=f.name,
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
        probs.append(f.problem("refuses", f.branch_at(b), name=f.name,
                               reason=f.reason("refuses", "undeclared", branch=b["no"], word=word)))
    for word in [w for w in f.refuses if w not in {b["refused"] for b in f.branches}]:
        probs.append(f.problem("refuses", f.at(f.line), name=f.name, reason=f.reason("refuses", "unused", word=word)))
    if overlap:
        args, got = overlap[0]
        probs.append(f.problem("overlap", f.branch_at(got[0]), name=f.name, input=f.shown(args), n=len(got),
                          branches=", ".join(str(b["no"]) for b in got), count=len(overlap)))
    if gap:
        probs.append(f.problem("gap", at, name=f.name, input=f.shown(gap[0]), count=len(gap)))
    for b in f.branches:
        if not hits[id(b)]:
            probs.append(f.problem("vacuous", f.branch_at(b), name=f.name,
                              branch=b["no"] if b["no"] is not None else "gives"))
    summary = {"inputs": len(combos), "required": total, "branches": len(f.branches), "refused": refused,
               "values": len(values)}
    if opened:      # values 줄 없이 선언된 전체로 연 입력이 있을 때만 싣는다(196-3. 예전 JSON 은 그대로)
        summary["declared"] = opened
    return probs, summary, values


def since_form(f, b, use, cover):
    """requires-since 와 function-call 의 꼴: 함수에서 since 를 적을 수 있는 자리는 when 갈래의 값의 맨 바깥뿐이다
    (sinces). 값 끝에 since 가 이미 있으면 부름이 값의 안쪽에 있는 것이다(inner). 다만 그 since 가 이 부름을 바로 감싸고(cover 가
    covered 의 other) 목록에 guard 가 없으면(since Fee.I1) guard 를 더하면 된다(guard. C-60). 결정표는 result 칸의 맨 바깥이고
    꼴의 이름 앞에 decision- 을 붙인다. 칸이 모두 any 인 행에는 근거가 될 조건이 없다(decision-any)."""
    pre = "decision-" if f.KIND == "decision" else ""
    if use != "value":
        return pre + "nowhere"
    if b["cond"] is None:
        return "decision-any" if pre else "bare"
    return pre + ("inner" if has_since(b["value"]) and cover != "other" else "guard")


def divisor_reason(d):
    """since 근거 없이 0 일 수 있는 나누는 수 d 의 글. 나누는 수는 원문의 꼴로 적는다(예전에는 경로와 수가 아니면 '식' 이라는 낱말이
    찍혔다. 평가 반복 19바퀴의 오류 3의 곁의 글, C-72). 나누는 수에 바로 적은 since 는 나눗셈의 근거가 아니므로 옮길 자리를
    알린다."""
    bare = d
    while bare[0] in ("since", "as"):
        bare = bare[1]
    if has_since(d):
        refs = next(n[2] for n in walk(d) if n[0] == "since")
        return part("no-basis", "divisor-since", text=spelled(bare), refs=", ".join(refs))
    return part("no-basis", "divisor", text=spelled(d))


def divisor_place(noun, d, place, piece="divisor-place"):
    """since 를 적지 못하는 자리의 나누는 수 d 의 글(평가 반복 14바퀴의 오류 4). 조건, requires, always, 머리, 칸과, 근거가 될
    조건이 없는 값(갈래 없는 gives, 칸이 모두 any 인 행의 result 칸. sinces 가 since guard 를 받지 않음)이다. 고칠 길의 식은
    나누는 수를 원문의 꼴로 적고(spelled), 겹친 식은 괄호로 묶는다. 원문의 꼴로 옮기지 못하는 식이면 자리표시를 쓴다.
    noun 은 자리의 주인(함수, 결정표)이다. 기능에서 since 를 적지 못하는 자리는 사건의 효과뿐이고 그 글은 piece 의
    divisor-effect 다(PR #203 의 넘길 것 4, C-59. numeric.basis_problems)."""
    said = spelled(d)
    cue = said if d[0] in ATOMS else f"({said})"
    if "식" in said or "…" in said:
        cue = "<나누는 수>"
    return part("no-basis", piece, text=said, cue=cue, noun=noun, place=place)


def basis(f):
    """[2/3] 담는 자리와 근거. (진단들, 확인한 것들 [{branch, line, how, …}]). 근거 문제가 난 갈래의 값은 통과로 적지
    않는다."""
    probs, done, v = [], [], f.vocab
    ty = v.types.get(f.result)
    bad = set()     # 근거 문제가 난 갈래(id)
    flagged = set()     # 근거 문제가 난 requires 와 조건의 자리 (쓰는 자리, 갈래의 id). guarded 가 같은 탓을 두 번 적지 않게
    hint = part("no-basis", f"{f.KIND}-hint")
    for e, at, who, b, use in f.places():
        env = f.env(result=use == "always")
        where = f"{f.NOUN} {f.name} 의 {who}"
        place = "examples 의 expect" if at.get("section") == "examples" else f.use_name(use)     # expect 도 use 는 always 다
        found = []
        for nm, cover in unguarded(e, v):       # requires 가 있는 함수는 부르는 쪽이 since 로 근거를 보인다(6절)
            form = since_form(f, b, use, cover)
            more = {"place": place} if form.endswith("nowhere") else {}
            found.append(diag("requires-since", at, form=form, where=where, name=nm, **more))
        for d in divisors_without_basis(e, env, v):     # 0 일 수 있는 수로 나눔(결정 111)
            if use == "value" and b["cond"] is not None:
                reason = divisor_reason(d)
            else:   # since 를 적지 못하는 자리(평가 반복 14바퀴의 오류 4. 예전에는 값의 자리처럼 since 근거가 없다고만 적었다)
                reason = divisor_place(f.NOUN, d, f.BARE if use == "value" else place)
            found.append(diag("no-basis", at, where=where, reason=reason))
        for got in arguments_without_basis(e, env, v):  # 함수에 준 인자도 담는 자리다(결정 133, 8절의 판정)
            reason = argument_reason(*got, hint=hint) if use == "value" else \
                argument_place(*got, owner=f.NOUN, place=place, cue=capped(got[-1], got[2], env, v))
            found.append(diag("no-basis", at, where=where, reason=reason))
        if found and use == "value":
            bad.add(id(b))
        if found and use in ("requires", "cond", "cell"):    # 결정표의 칸은 그 행의 조건이다
            flagged.add(("requires" if use == "requires" else "cond", id(b) if b is not None else None))
        if found and use == "head":     # 결정표의 머리 행의 식은 모든 행의 조건에 든다
            flagged.update(("cond", id(x)) for x in f.branches)
        probs += found
    for b in f.branches:
        if b["value"] is None:
            continue
        name, at = f.branch_name(b), f.branch_at(b)
        who = f"{name} 의 값"
        if has_since(b["value"]):
            got = guarded(f, b, probs, flagged)
            if id(b) not in bad:    # 그 값의 자리에 근거 문제가 났으면 통과로 적지 않는다
                done.append(got)
            continue
        if ty is None:      # 열거와 예·아니오의 결과는 읽을 때 그 타입의 값인지 보았다
            if id(b) not in bad:
                names = call_names(v, b["value"])
                if names:   # 부름이 든 값은 결과의 종류와 상관없이 부른 단위의 check 에 기댄다(결정 280 의 2. 평가 반복
                    # 14바퀴의 오류 1: 예전에는 열거와 예·아니오의 결과를 부른 값도 "결과 타입의 값입니다"와 how kind 로 적었다)
                    done.append({"branch": name, "line": b["line"], "how": "call", "calls": names, "type": f.result})
                else:
                    done.append({"branch": name, "line": b["line"], "how": "kind"})
            continue
        env = f.env()
        r = interval(b["value"], env, v)
        g = grid(b["value"], env, v)
        why = fits(ty, r, g, value_set(b["value"], env, v))
        shown = f"{r[0]}~{r[1]}" if r else part("no-basis", "unknown-range")
        if why == "member":
            probs.append(diag("no-basis", at, where=f"{f.NOUN} {f.name} 의 {who}", reason=part(
                "no-basis", f"{f.KIND}-member", type=ty.name, allowed=members_text(ty), range=shown,
                grid=multiple(g))))
        elif why:
            probs.append(diag("no-basis", at, where=f"{f.NOUN} {f.name} 의 {who}", reason=part(
                "no-basis", f.KIND, type=ty.name, lo=ty.lo, hi=ty.hi, range=shown)))
        elif id(b) not in bad:
            names = call_names(v, b["value"])
            if names:   # 부른 단위의 결과 타입으로 확인한 것은 그 단위의 check 에 기댄다(13-3 의 답 (가), 결정 280)
                done.append({"branch": name, "line": b["line"], "how": "call", "calls": names, "range": shown,
                             "type": ty.name})
            else:
                done.append({"branch": name, "line": b["line"], "how": "type", "range": shown, "type": ty.name})
    return probs, done


def unit_basis(g):
    """부른 함수나 결정표 g 의 [2/3] 담는 자리와 근거(basis). 한 번만 돌린다(기능과 다른 단위가 여러 번 부름)."""
    if getattr(g, "_basis", None) is None:
        g._basis = basis(g)
    return g._basis


def cited_failures(g, world):
    """다른 단위의 명제를 인용한 since 의 값(2단계의 마)이 범위 world 가 연 입력에서 담기지 않거나 인용한 명제가 거짓이면 그
    진단들. 이 근거는 선언된 전체에서 다 보지 못하므로(how explored, 발견 18) 부르는 쪽도 제 범위에서 함께 본다. 그 범위가 g 의
    입력을 열지 않으면 확인하지 못한 것이므로 그 까닭이다. 갈래가 하나로 정해지지 않는 입력은 g 의 check 의 몫이라 건너뛰고
    나머지를 본다. 범위를 모르면(닫힘만 보는 시험) 빈 목록이다."""
    if world is None or not any(b["value"] is not None and cited_refs(b) for b in g.branches):
        return []
    seen = g.__dict__.setdefault("_cited", {})
    if id(world) not in seen:
        closed = values_problems(g, world)
        seen[id(world)] = [e.diagnostics[0].to_dict() for e in closed]
        if not closed:
            values = settled(g, world)
            done = [dict(c) for c in unit_basis(g)[1] if c["how"] in ("cited", "explored")]
            seen[id(world)] = outcomes(g, values, done)[0] + reached(g, values)[0]
    return seen[id(world)]


def settled(g, world):
    """범위 world 가 연 입력 가운데 requires 가 성립하고 값을 내는 갈래 하나에 맞는 것들."""
    out = []
    for args in product(*[enumerated(g, p, world) for p in g.params]):
        env = dict(zip(g.params, args))
        try:
            got = g.matched(env) if g.holds(g.requires, env) else []
        except WDViolation:
            continue
        if len(got) == 1 and not got[0]["refused"]:
            out.append(args)
    return out


def failing(vocab, name, world=None, seen=None):
    """부른 함수나 결정표 name 의 담는 자리와 근거([2/3], 선언된 전체)가 통과하지 않으면 (탓인 단위, 그 첫 진단), 통과하면
    None. name 이 부르는 단위의 것도 본다(13-3 의 답 (가), 사용자가 2026-12-20 에 정함, 결정 280). 부른 단위의 [1/3] 갈래와
    [3/3] 명제는 보지 않는다(가장 좁은 꼴. 그것은 그 파일의 check 에 기댐). world 는 인용한 since 를 볼 범위다."""
    d = callee(vocab, name)
    g = d.get("function") if d else None
    seen = set() if seen is None else seen
    if g is None or name in seen:
        return None
    seen.add(name)
    probs = unit_basis(g)[0] or cited_failures(g, world)
    if probs:
        return g, probs[0]
    for c in calls(g):
        got = failing(vocab, c, world, seen)
        if got:
            return got
    return None


def callee_diag(vocab, name, at, where, world=None):
    """부른 단위 name(이나 그것이 부르는 단위)의 [2/3] 이 통과하지 않으면 그것을 알리는 callee-basis 진단, 아니면 None."""
    got = failing(vocab, name, world)
    if got is None:
        return None
    g, first = got
    noun = vocab.functions[name]["function"].NOUN
    more = {} if g.name == name else {"form": "nested", "inner": g.name, "inner_noun": g.NOUN}
    if first["code"] in ("function-values", "decision-values"):      # 그 단위가 아니라 이 범위의 탓이다(cited_failures)
        more = {"form": "unopened", "inner": g.name, "inner_noun": g.NOUN}
    return diag("callee-basis", at, where=where, noun=noun, name=name, file=rel(g.path), detail=first["message"],
                **more)


def callee_problems(f, world):
    """함수나 결정표 f 가 부른 단위의 담는 자리와 근거([2/3])를 함께 본다(13-3 의 답 (가), 결정 280). 값의 자리(갈래와 행의
    값)는 그 자리마다 알리고 [2/3] 의 통과에서 뺀다. 값이 아닌 자리(requires, 조건, 머리, 칸, 명제)는 부른 이름마다 처음 부른
    자리에 한 번 알린다(같은 머리의 부름이 행마다 되풀이되지 않게). (진단들, 값의 자리에서 진단이 난 갈래의 id 들)."""
    probs, told, bad = [], set(), set()
    for e, at, who, b, use in f.places():
        for n in walk(e):
            if n[0] != "call":
                continue
            key = (n[1], id(b) if use == "value" else None)
            if key in told:
                continue
            told.add(key)
            d = callee_diag(f.vocab, n[1], at, f"{f.NOUN} {f.name} 의 {who}", world)
            if d is not None:
                probs.append(d)
                if use == "value":
                    bad.add(id(b))
    return probs, bad


def unit_calls(f):
    """함수나 결정표 f 가 부르는 단위들. 부른 단위가 부르는 것까지 처음 부른 차례로(audit 이 따라 올릴 것, 2단계의 마)."""
    out, todo = [], [f]
    while todo:
        for e, *_ in todo.pop(0).places():
            for n in walk(e):
                d = callee(f.vocab, n[1]) if n[0] == "call" else None
                g = d.get("function") if d else None
                if g is not None and g is not f and g not in out:
                    out.append(g)
                    todo.append(g)
    return out


def call_names(vocab, e):
    """식 e 가 부른 함수와 결정표를 '함수 이름', '결정표 이름' 으로(나온 차례, 겹치지 않게)."""
    out = []
    for n in walk(e):
        if n[0] == "call":
            d = callee(vocab, n[1])
            g = d.get("function") if d else None
            if g is not None and f"{g.NOUN} {g.name}" not in out:
                out.append(f"{g.NOUN} {g.name}")
    return out


def capped(e, ty, env, v):
    """수 타입 ty 의 한계 안으로 묶은 식 e 의 글(larger of (n - 1) and 0). 아래 끝만, 위 끝만, 두 끝을 묶은 차례로 보고, 타입으로 담긴다고
    확인되는 첫째다. 그런 것이 없거나(step 이나 one of 의 눈금을 벗어남) 원문의 꼴로 옮기지 못하는 식이면 None 이다."""
    low = ("smaller", e, ("num", ty.hi))
    for x in (("larger", e, ("num", ty.lo)), low, ("larger", low, ("num", ty.lo))):
        if fits(ty, interval(x, env, v), grid(x, env, v), value_set(x, env, v)) is None:
            said = spelled(x)
            return None if "식" in said or "…" in said else said
    return None


def argument_place(name, param, ty, rng, g, why, noun, e, *, owner, place, cue):
    """since 를 적지 못하는 자리(함수의 when 조건, 결정표의 머리와 칸, requires, always)에서 준 인자의 글(평가 반복 21바퀴의 오류 4, C-78).
    owner 는 자리의 주인(함수, 결정표), cue 는 한계 안으로 묶은 식(capped)이다. divisor_place 와 같은 결이다."""
    more = {"name": name, "param": param, "type": ty.name, "noun": noun, "owner": owner, "place": place,
            "range": f"{rng[0]}~{rng[1]}" if rng else part("no-basis", "unknown-range")}
    if cue is None:
        return part("no-basis", "function-argument-open", allowed=members_text(ty), grid=multiple(g) if why == "member" else "", **more)
    return part("no-basis", "function-argument-place", lo=ty.lo, hi=ty.hi, cue=cue, **more)


def argument_reason(name, param, ty, rng, g, why, noun="함수", e=None, *, hint):
    """함수나 결정표 name 의 입력 param(타입 ty)에 준 인자 e 가 그 타입에 담긴다고 확인되지 않은 까닭(no-basis 의 조각).
    hint 는 근거를 적는 곳의 안내다."""
    shown = f"{rng[0]}~{rng[1]}" if rng else part("no-basis", "unknown-range")
    if why == "member":
        return part("no-basis", "function-argument-member", name=name, param=param, type=ty.name,
                    allowed=members_text(ty), range=shown, grid=multiple(g), hint=hint, noun=noun)
    return part("no-basis", "function-argument", name=name, param=param, type=ty.name, lo=ty.lo, hi=ty.hi,
                range=shown, hint=hint, noun=noun)


def covered(e, v, want, cover=None):
    """식 e 의 부름 가운데 requires 가 있는 함수(want 가 "requires")나 거절할 수 있는 함수(want 가 "refuses")의 것마다
    (이름, 그 부름을 바로 감싼 since 의 꼴). 꼴은 guard(since guard), list(since guard, I1 처럼 guard 가 다른 근거와 함께
    있음), other(since I1 따위), None(since 바로 안이 아님)이다. as 는 지난다."""
    if isinstance(e, list):
        return [x for a in e for x in covered(a, v, want)]
    if not isinstance(e, tuple) or not e:
        return []
    out = []
    if e[0] == "call":
        d = callee(v, e[1])
        fn = d.get("function") if d else None
        if fn is not None and (fn.requires is not None if want == "requires" else bool(fn.refuses)):
            out.append((e[1], cover))
    if e[0] == "since":
        refs = list(e[2])
        kind = "guard" if refs == ["guard"] else "list" if "guard" in refs else "other"
        return out + covered(e[1], v, want, kind)
    if e[0] == "as":
        return out + covered(e[1], v, want, cover) + [x for a in e[2:] for x in covered(a, v, want)]
    return out + [x for a in e[1:] for x in covered(a, v, want)]


# 부름의 근거로 받는 since 의 꼴. requires 가 있는 함수는 since guard 와, since guard, I1 처럼 guard 가 다른 근거와 함께 든
# 목록을 받는다(199-10 의 답 (가), 사용자가 2026-12-20 에 정함, 결정 285. 예전에는 기능에서 since <문장> 도 받았다. 목록은 200-2 의
# 답 (가), 사용자가 2026-12-21 에 정함. 예전에는 꼴 guard-list 로 알렸다). 거절할 수 있는 함수도 같다(196-1 의 답, 199-13 의 답
# (가), 결정 287). 함수와 결정표 안의 since guard, Fee.I1 도 같다(결정 313 의 2, C-60)
ACCEPTED = {"requires": ("guard", "list"), "refuses": ("guard", "list")}


def unguarded(e, v, want="requires"):
    """식 e 에서 근거로 받는 since(ACCEPTED) 바로 안에 있지 않은 부름 가운데 requires 가 있는 함수(want 가 "requires")나
    거절할 수 있는 함수(want 가 "refuses")의 것마다 (이름, covered 의 꼴)(6절: 부르는 쪽이 since 로 근거를 댐)."""
    return [(nm, c) for nm, c in covered(e, v, want) if c not in ACCEPTED[want]]


def guarded(f, b, probs, flagged):
    """since guard 의 값: 선언된 전체 가운데 requires 와 갈래의 조건이 성립하는 입력마다 값이 정해지고 결과 타입에 담기는가
    (결정 111, 12절의 "선언된 전체"). requires 나 조건의 값이 정해지지 않는 입력은 값의 탓으로 적지 않고 그 자리에 한 번
    알린다. 그 자리에 근거 문제(no-basis, requires-since)가 이미 났으면(flagged) 그것이 탓이므로 다시 적지 않는다.
    선언된 전체가 상한을 넘으면 조건이 단순한 비교일 때 좁힌 구간으로 확인하고(196-9 의 답, narrowed), 아니면 알린다.
    다른 단위의 명제를 인용한 since 는 fn_cited 가 본다(2단계의 마)."""
    if cited_refs(b):
        return basis_entry(f, b, probs, flagged)
    name, at = f.branch_name(b), f.branch_at(b)
    if declared_inputs(f) > DECLARED_MAX:
        got = narrowed(f, b, probs)
        return got if got is not None else too_many(f, b, probs)
    count = 0
    for args, env in holding(f, b, probs, flagged):
        count += 1
        try:
            f.stored(f.ev(b["value"], env), own=True)
        except WDViolation as w:
            probs.append(f.problem("negative", at, name=f.name, where=f"{name} 의 값", input=f.shown(args),
                              detail=str(w)))
            return {"branch": name, "line": b["line"], "how": "failed", "inputs": count}
    return {"branch": name, "line": b["line"], "how": "since", "inputs": count, "type": f.result}


def declared_inputs(f):
    """선언된 전체의 입력의 가짓수(펼치기 전에 센다)."""
    n = 1
    for p in f.params:
        n *= declared_size(f.ptypes[p], f.vocab)
    return n


def too_many(f, b, probs):
    """갈래 b 의 조건을 볼 선언된 전체의 입력이 상한을 넘으면 그 문제를 probs 에 더하고 [2/3] 의 항목을, 아니면 None 을 낸다."""
    n, name = declared_inputs(f), f.branch_name(b)
    if n <= DECLARED_MAX:
        return None
    probs.append(f.problem("negative", f.branch_at(b), form="too-many", name=f.name, where=f"{name} 의 값", n=n,
                           cap=DECLARED_MAX))
    return {"branch": name, "line": b["line"], "how": "unchecked", "inputs": n}


def holding(f, b, probs, flagged, cond=True):
    """선언된 전체의 입력 가운데 requires 와 (cond 이면) 갈래 b 의 조건이 성립하는 것마다 (입력, 그 환경). requires 나 조건의 값이
    정해지지 않는 입력은 그 자리에 한 번 알리고 건너뛴다(guarded 의 설명). 다른 단위의 명제만 인용한 since 는 조건을 보지
    않는다(fn_cited.basis_entry)."""
    name = f.branch_name(b)
    uses = [("requires", f.requires, None, "requires", f.at(f.requires_line, section="requires"))]
    if cond:
        uses.append(("cond", b["cond"], id(b), f"{name} 의 조건", f.branch_at(b)))
    for args in product(*[declared(f.ptypes[p], f.vocab) for p in f.params]):
        env = dict(zip(f.params, args))
        held = True
        for use, e, key, where, place in uses:
            try:
                held = f.holds(e, env)
            except WDViolation as w:    # 부른 함수의 빈틈 따위. 열거하지 않은 입력이라 [1/3] 이 보지 못했다
                if (use, key) not in flagged:
                    flagged.add((use, key))
                    probs.append(f.problem("negative", place, name=f.name, where=where, input=f.shown(args),
                                      detail=str(w)))
                held = False
            if not held:
                break
        if held:
            yield args, env


def conjuncts(e):
    """and 로 이은 조건의 낱낱. 조건이 없으면(None) 빈 목록."""
    if e is None:
        return []
    if e[0] == "and":
        return conjuncts(e[1]) + conjuncts(e[2])
    return [e]


def snap(t, lo, hi):
    """수 타입 t 의 값 가운데 lo~hi 안의 가장 작은 값과 가장 큰 값(없으면 lo 가 hi 보다 큼). step 의 눈금은 아래 한계에서
    센다(numeric.declared 와 같음)."""
    if t.values:
        xs = [x for x in t.values if lo <= x <= hi]
        return (min(xs), max(xs)) if xs else (1, 0)
    return t.lo - (-(lo - t.lo) // t.step) * t.step, t.lo + ((hi - t.lo) // t.step) * t.step


def narrowed(f, b, probs):
    """넓은 타입에서 since guard 의 값을 좁힌 구간으로 확인한다(196-9 의 답, 사용자가 2026-12-19 에 정함). requires 와
    갈래(행)의 조건을 and 로 나눈 낱낱이 모두 단순한 비교(SIMPLE)여야 한다: 수 입력과 정수 리터럴의 비교, 열거나 예·아니오
    입력과 그 값 하나의 equals, 결정표의 칸과 함수의 when 갈래의 between <정수> and <정수> inclusive(결정 283, 300), 열거 입력의 is one of(199-1). 값에 부름이 있거나, 나누는 수나 값의 범위를 구간으로 셀 수 없으면 좁히지 않는다. 좁히지
    못하면 None(지금처럼 열거하고 상한을 넘으면 알림). 확인한 것은 [{how: interval, ranges, range}] 이다."""
    v, name, at = f.vocab, f.branch_name(b), f.branch_at(b)
    nums, sets = {}, {}
    for p in f.params:
        t = v.types.get(f.ptypes[p])
        if t is not None:
            nums[p] = (t.lo, t.hi)
        else:
            sets[p] = list(declared(f.ptypes[p], v))
    # 결정표의 칸과 함수의 when 갈래의 조건(결정 300. 두 비교의 and 와 같은 뜻이므로 같이 좁힌다. C-59 의 독립 검토
    # decision-1). 함수의 requires 의 between 은 아직 받지 않는다
    cells = conjuncts(b["cond"])
    for c in conjuncts(f.requires) + conjuncts(b["cond"]):
        if c[0] == "between" and any(c is x for x in cells) and c[1][0] == "var" and c[1][1] in nums \
                and c[2][0] == "num" and c[3][0] == "num" and c[4] and c[5]:
            # 결정표의 칸과 함수의 when 갈래의 between A and B inclusive(199-1 의 답 (가), 결정 283, 300. 함수의 requires 의
            # between 은 아직 받지 않음)
            p = c[1][1]
            nums[p] = (max(nums[p][0], c[2][1]), min(nums[p][1], c[3][1]))
            continue
        if c[0] == "oneof" and c[1][0] == "var" and f.ptypes.get(c[1][1]) in v.enum_types and all(
                isinstance(x, str) and x in declared(f.ptypes[c[1][1]], v) for x in c[2]):
            p = c[1][1]         # 열거 입력의 is one of(199-1 의 답 (가), 결정 283)
            sets[p] = [x for x in sets[p] if x in c[2]]
            continue
        if c[0] != "cmp" or c[1] not in SIMPLE or c[2][0] != "var" or c[2][1] not in f.ptypes:
            return None
        p, k = c[2][1], c[3]
        if p in nums:
            if k[0] != "num":
                return None
            lo, hi, x = nums[p][0], nums[p][1], k[1]
            nums[p] = {"at least": (max(lo, x), hi), "at most": (lo, min(hi, x)), "more than": (max(lo, x + 1), hi),
                       "less than": (lo, min(hi, x - 1)), "equals": (max(lo, x), min(hi, x))}[c[1]]
        elif c[1] == "equals" and k[0] == "var" and k[1] in declared(f.ptypes[p], v):
            # 이미 다른 값으로 좁힌 입력이면 남는 값이 없다(조건이 성립하는 입력이 없음. 독립 검토의 재확인 SEM-6: 예전에는
            # 좁히지 못한 것으로 보아 '단순한 비교가 아님' 이라는 틀린 까닭을 냈다)
            sets[p] = [x for x in sets[p] if x == k[1]]
        else:
            return None
    if any(n[0] == "call" for n in walk(b["value"])):
        return None
    for p in nums:
        nums[p] = snap(v.types[f.ptypes[p]], *nums[p])
    full = {p: list(declared(f.ptypes[p], v)) for p in sets}

    def span(p):       # 조건이 성립하는 값이 없는 입력은 거꾸로 된 끝 대신 '값 없음'(독립 검토 RD-7)
        if p in nums:
            return f"{p} {nums[p][0]}~{nums[p][1]}" if nums[p][0] <= nums[p][1] else f"{p} 값 없음"
        return f"{p} {sets[p][0]}" if sets[p] else f"{p} 값 없음"
    ranges = ", ".join(span(p) for p in f.params
                       if p in nums or not sets[p] or (len(sets[p]) == 1 and len(full[p]) > 1))
    entry = {"branch": name, "line": b["line"], "how": "interval", "ranges": ranges, "range": None, "type": f.result}
    if any(lo > hi for lo, hi in nums.values()) or any(not xs for xs in sets.values()):
        return dict(entry, empty=True)      # 조건이 성립하는 입력이 없다. 값은 쓰이지 않는다
    env = {p: (VALUE_OF, f.ptypes[p], nums[p]) if p in nums else (VALUE_OF, f.ptypes[p]) for p in f.params}

    def fail(piece, **kw):
        probs.append(f.problem("negative", at, form="interval", name=f.name, where=f"{name} 의 값", ranges=ranges,
                          detail=f.reason("negative", piece, **kw)))
        return dict(entry, how="failed")
    unknown = False     # 0 이 아닌 리터럴로 나누는 것은 읽을 때 보았다(zero_divisors)
    for n in walk(b["value"]):      # 바깥의 나누는 수를 셀 수 없는 것은 그 안의 나누는 수가 0 을 품어서일 수 있어, 모두 본다
        if n[0] in ("div", "rem") and n[2][0] != "num":
            r = interval(n[2], env, v)
            if r is None:
                unknown = True
            elif may_be_zero(n[2], r, env, v):
                return fail("interval-zero", text=spelled(n[2]), range=f"{r[0]}~{r[1]}")
    if unknown:
        return None
    ty = v.types.get(f.result)
    if ty is None:      # 열거와 예·아니오의 결과는 읽을 때 그 타입의 값인지 보았다
        return entry
    r = interval(b["value"], env, v)
    if r is None:
        return None
    g = grid(b["value"], env, v)
    why = fits(ty, r, g, value_set(b["value"], env, v))
    shown = f"{r[0]}~{r[1]}"
    if why == "member":
        return fail("interval-member", type=ty.name, allowed=members_text(ty), range=shown, grid=multiple(g))
    if why:
        return fail("interval-limit", type=ty.name, lo=ty.lo, hi=ty.hi, range=shown)
    return dict(entry, range=shown)


def outcomes(f, values, done):
    """값을 내는 갈래에 맞는 열거한 입력마다 값을 낸다. (진단들, [(입력, 결과)…]). [2/3] 이 통과로 본 since 없는 값(done 의
    how 가 type 이나 kind)이 그래도 정해지지 않으면(부른 함수가 그 입력에서 값을 내지 못함 따위) 그 갈래마다 첫 입력을
    알리고(열거한 입력에서 찾았다고 적음), 그 갈래를 통과에서 뺀다. since guard 가 있는 값은 [2/3] 이 선언된 전체에서
    보았고, 타입으로 확인되지 않은 값은 [2/3] 이 no-basis 로 알렸으므로 건너뛴다. 다른 단위의 명제를 인용한 값(how 가 cited 나
    explored)은 인용한 단위가 실제로 내는 값을 여기서 처음 보므로 함께 보고, explored 는 여기서 본 입력의 수를 센다."""
    probs, inputs, told = [], [], set()
    passed = {c["line"]: c for c in done if c["how"] in ("type", "call", "kind", "cited", "explored")}
    explored = any(c["how"] == "explored" for c in done)
    for args in values:
        try:
            inputs.append((args, f.call(args, own=True)))
            if explored:
                c = passed.get(f.matched(dict(zip(f.params, args)))[0]["line"])
                if c is not None and c["how"] == "explored":
                    c["inputs"] += 1
        except WDViolation as w:
            b = f.matched(dict(zip(f.params, args)))[0]
            if b["line"] not in passed or id(b) in told:
                continue
            told.add(id(b))
            passed[b["line"]]["how"] = "failed"
            probs.append(f.problem("negative", f.branch_at(b), form="enumerated", name=f.name,
                              where=f"{f.branch_name(b)} 의 값", input=f.shown(args), detail=str(w)))
    return probs, inputs


def propositions(f, inputs, refused=0):
    """[3/3] 명제: always 를 값을 내는 열거한 입력에서만 본다(평가 반복 1바퀴의 설계 변경 3). 진단들. refused 는 거절한
    열거한 입력의 수다. 거절한 결정표는 함수처럼 "값을 내는 열거한 입력"이라 적는다(결정 304, C-59 의 독립 검토 decision-2)."""
    probs = []
    form = {"form": "refusing"} if f.KIND == "decision" and refused else {}
    for s in f.always:
        at = f.at(s["line"], section="always", statement=s["id"])
        for args, out in inputs:
            env = dict(zip(f.params, args), result=("yes" if out else "no") if isinstance(out, bool) else out)
            try:
                ok = f.holds(s["expr"], env)
            except WDViolation as w:
                probs.append(f.problem("negative", at, who=s["id"], name=f.name, where=f"명제 {s['id']}",
                                  input=f.shown(args), detail=str(w)))
                break
            if not ok:
                probs.append(f.problem("always", at, who=s["id"], name=f.name, id=s["id"], input=f.shown(args),
                                  result=show_value(out), **form))
                break
    return probs


def compared_at(f, s, args, got):
    """명제 s 를 입력 args 와 그 결과 got 에서 견주었으면 성립하는가(참거짓), 견주지 않았으면 None(결정 450). 함수와 결정표에는 도는 모음이 없어 whenever 의
    조건만 본다. 값이 정해지지 않은 명제는 성립하지 않은 것으로 본다."""
    env = dict(zip(f.params, args), result=("yes" if got else "no") if isinstance(got, bool) else got)
    try:
        return f.holds(s["expr"], env) if held_back(s["expr"], env, f.holds, lambda c, env: ()) is None else None
    except WDViolation:
        return False


def unopened(f, opened):
    """범위가 연 입력 opened 에 없는 예시의 입력들 가운데 진술이 값을 내는 것: [(예시의 번호들, 입력, 결과)]. 거절하거나 값이 정해지지 않는 입력에는 견줄
    결과가 없다."""
    out = {}
    for x in f.examples:
        given = tuple(x["args"])
        if given not in opened and f.answer(given)[0] == "value":
            out.setdefault(given, []).append(x["id"])
    return [(ids, given, f.call(given, own=True)) for given, ids in out.items()]


def fails_at(f, s, extra):
    """명제 s 가 성립하지 않는 예시의 번호들. extra 는 unopened 의 답이다."""
    return [i for ids, args, got in extra if compared_at(f, s, args, got) is False for i in ids]


def proposition_notes(f, inputs, extra, broken=()):
    """통과한 명제의 주의들(적힌 차례). 값을 내는 열거한 입력 inputs 에서 한 번도 견주지 않아 checked 증거를 남기지 않는 것(결정 450. 기능의
    explore.uncompared_notes)과, 범위가 열지 않은 예시의 입력 extra 에서 성립하지 않는 것(결정 455)이다. 뒤의 것은 알리기만 하고 증거를 거두지 않는다.
    둘 다인 명제에는 한 줄로 적는다. 꼴 input-only 는 extra 에서만 견준 명제다. broken 은 열거한 입력에서 성립하지 않은 명제들이다."""
    out = []
    for s in f.always:
        if s["id"] in broken:
            continue
        idle = all(compared_at(f, s, *x) is None for x in inputs)
        bad = fails_at(f, s, extra)
        if bad:
            form = {"form": "input-only", "kind": "checked", "reason": why_uncompared(inputs)} if idle else {}
            out.append(diag("statement-unheld-example", f.at(s["line"], section="always", statement=s["id"]), who=s["id"], id=s["id"],
                            examples=", ".join(bad), **form))
        elif idle:
            only = any(compared_at(f, s, args, got) is not None for _, args, got in extra)
            out.append(uncompared_note(f, s, "checked", inputs, **({"form": "input-only"} if only else {})))
    return out


def unrecorded(notes):
    """proposition_notes 의 진단들 가운데 checked 증거를 남기지 않는 명제의 번호들. 견주지 않은 까닭(reason)이 든 것이다."""
    return [d["location"]["statement"] for d in notes if "reason" in d["params"]]


def why_uncompared(inputs):
    return part("statement-uncompared", "whenever-input" if inputs else "no-input")


def uncompared_note(f, s, kind, inputs, **form):
    return diag("statement-uncompared", f.at(s["line"], section="always", statement=s["id"]), who=s["id"], id=s["id"], kind=kind,
                reason=why_uncompared(inputs), **form)


def untested_notes(f, inputs, extra):
    """test 가 tested 증거를 남기지 않을 명제의 주의(결정 452, 454. 기능의 explore.untested_notes). extra 는 test 가 더 견주는, 범위가 열지 않은 예시의
    입력들(unopened)이다. 거기서 성립하지 않은 명제와, 열거한 입력에서도 거기서도 견주지 않은 명제에는 남기지 않는다. 열거한
    입력에서 성립하지 않는 명제는 check 가 막으므로 여기에 오지 않는다."""
    out = []
    for s in f.always:
        seen = any(compared_at(f, s, *x) is not None for x in inputs)
        bad = fails_at(f, s, extra)
        if bad:
            form = {"form": "input"} if seen else {"form": "input-only", "reason": why_uncompared(inputs)}
            out.append(diag("statement-unheld", f.at(s["line"], section="always", statement=s["id"]), who=s["id"], id=s["id"], kind="tested",
                            examples=", ".join(bad), **form))
        elif not seen and all(compared_at(f, s, args, got) is None for _, args, got in extra):
            out.append(uncompared_note(f, s, "tested", inputs or extra))
    return out


def examine(f, world):
    """함수나 결정표 하나의 판정 전부([1/3], [2/3], [3/3], 예시). check 와, 원본이나 두 진술이 check 를 통과하는지 보는 다른
    명령(2단계의 마의 questions, test, diff, audit)이 함께 쓴다. 문제마다 진단이고, values 가 None 이면 조건을 평가하지 못해
    멈춘 것이다."""
    probs, summary, values = branches(f, world)
    out = {"branches": probs, "summary": summary, "values": values, "places": [], "done": [], "inputs": [], "always": [], "notes": [],
           "cited": {}, "examples": [(x, None if example_holds(f, x) else conflict(f, x)) for x in f.examples]}
    if values is None:
        return out
    bprobs, done = basis(f)
    # 부른 함수와 결정표의 담는 자리와 근거도 본다(13-3 의 답 (가), 결정 280)
    cprobs, cbad = callee_problems(f, world)
    lines = {b["line"] for b in f.branches if id(b) in cbad}
    done = [c for c in done if c["line"] not in lines]
    oprobs, inputs = outcomes(f, values, done)
    for c in done:      # 열거한 입력이 그 갈래의 값을 낸 적이 없으면 탐색으로 확인한 것이 아니다(결정 464, C-95)
        if c["how"] == "explored" and not c["inputs"]:
            c["how"] = "not-computed"
    wrong, out["cited"] = reached(f, values)    # 인용한 명제가 부른 인자마다 참인가(발견 18, 2단계의 마)
    out["done"] = [c for c in done if c["line"] not in {p["location"]["line"] for p in wrong}]
    out["places"] = bprobs + cprobs + oprobs + wrong
    out["inputs"] = inputs
    out["always"] = propositions(f, inputs, summary["refused"])
    out["notes"] = proposition_notes(f, inputs, unopened(f, values), {p["location"]["statement"] for p in out["always"]})
    return out


def problems(got):
    """examine 의 결과에서 check 를 실패시키는 진단들(나온 차례)."""
    return got["branches"] + got["places"] + got["always"] + [d for _, d in got["examples"] if d is not None]


def run_check(args):
    """명령 check 가 함수나 결정표 파일을 받았을 때(cli 는 기능과 같은 check 를 부르고 check.run_check 가 여기로
    넘긴다). 결정표의 결과는 열쇠 decision 과 rows 를 쓴다(C-54 나)."""
    res = new("check")
    try:
        f, world = load(args.feature, args.world)
    except GoetheError as e:
        return failed(res, e)
    res[f.KIND] = f.name
    res.update(vocabulary=f.vocab.name, world={"name": world.name})
    got = examine(f, world)
    summary = got["summary"]
    res["branches" if f.KIND == "function" else "rows"] = dict(summary, problems=[add(res, p) for p in got["branches"]])
    res["world"]["inputs"] = summary["inputs"]
    res["places"] = {"checked": got["done"], "problems": [add(res, p) for p in got["places"]]}
    res["always"] = {"statements": len(f.always), "inputs": len(got["inputs"]),
                     "problems": [add(res, p) for p in got["always"]]}
    idle = unrecorded([add(res, d) for d in got["notes"]])
    if f.examples:      # 예시가 있을 때만 싣는다(2단계의 마. 예전 JSON 은 그대로)
        res["examples"] = [example_item(res, x, d) for x, d in got["examples"]]
    if problems(got):
        res["evidence"] = None
        return finish(res, 1)
    return recorded(res, args.feature, f, world, "checked", f"checked up to {world.name}", idle=idle)


def recorded(res, path, f, world, kind, detail, **more):
    """통과한 check 나 test 의 증거를 결과와 장부에 적고 결과를 끝낸다(결정 316, C-60. 기능의 것과 같은 장부, 같은 꼴이고 이름은
    단위의 이름이다). 문장은 always 의 명제들이다. 명제가 없으면 적을 증거가 없으므로 장부를 건드리지 않는다. more 는 impl_hash(결과에
    실음)와 meta(다시 돌릴 실행의 기록), idle(한 번도 견주지 않아 증거를 남기지 않는 명제들, 결정 450)이다."""
    meta, idle = more.pop("meta", None), more.pop("idle", ())
    ids = [s["id"] for s in f.always if s["id"] not in idle]
    res["evidence"] = {"kind": kind, "detail": detail, "statements": ids, **more}
    try:
        if f.always:
            ledger_record(path, f.name, unit_hashes(f, unit_calls(f), world), kind, detail, ids, meta=meta, noun=f.NOUN,
                          idle=idle)
    except GoetheError as e:
        return failed(res, e)
    return finish(res, 0)


def recorded_line(ev, stated=0, unheld=False):
    """통과한 check 나 test 의 결과 줄. stated 는 적힌 명제의 수다(test 는 견주지 않은 명제의 수). unheld 는 test 의 입력에서 성립하지 않은 명제가 있는가다."""
    if not ev["statements"] and unheld:
        return f"\n결과: 통과. {ev['kind']} 증거를 남길 명제가 없어 장부에 기록하지 않았습니다."
    if not ev["statements"]:
        return f"\n결과: 통과. {'견준 ' if stated else ''}명제가 없어 장부에 기록할 증거가 없습니다."
    return f"\n결과: 통과. '{ev['detail']}' 증거를 장부에 기록했습니다."


def print_check(res):
    dc = "decision" in res
    noun, row = ("결정표", "행") if dc else ("함수", "갈래")
    print(f"{noun} {res['decision' if dc else 'function']}  (어휘 {res['vocabulary']}, 범위 {res['world']['name']}: "
          f"열거한 입력 {res['world']['inputs']}가지)\n")
    print(f"[1/3] {row} (열거한 값)")
    b = res["rows" if dc else "branches"]
    for d in b.get("declared", []):     # 196-3 의 답: values 줄이 없어 선언된 전체로 연 입력. 판정이 아니라 탐색의 "도달 가능한
        # 상태 …" 줄처럼 라벨 없이 찍는다(라벨이 붙은 줄은 레지스트리의 진단이어야 함, tests/test_diagnostics.py)
        print(f"  입력 {d['input']} 은(는) 범위에 {d['type']} 의 values 줄이 없어 선언된 전체"
              f"({', '.join(d['values'])})로 열었습니다")
    for p in b["problems"]:
        print(f"  오류  {p['message']}")
    if not b["problems"]:
        req = "" if b["required"] == b["inputs"] else f" 가운데 requires 가 성립하는 {b['required']}가지"
        refused = f", 거절 {b['refused']}가지" if b["refused"] else ""
        print(f"  통과  열거한 입력 {b['inputs']}가지{req}가 저마다 {row} 하나에 맞습니다 "
              f"({row} {b['branches']}개{refused})")
    if "required" in b:
        print_rest(res, dc)
    if res.get("examples"):
        print("\n예시 (사람이 답한 판별 질문)")
        print_examples(res["examples"])
    if not res["errors"]:       # 장부에 쓰지 못했으면(ledger-write) 기능의 check 처럼 결과 줄을 찍지 않는다
        print("\n결과: 실패. 위 오류를 해결해야 합니다." if res["exit"] else
              recorded_line(res["evidence"], res["always"]["statements"]))


def resting_on(c):
    """인용하지 않고 부른 단위가 있으면(fn_cited.basis_entry 의 calls) 그 값은 결과 타입만 보고 셈했다는 글. 없으면 빈 글."""
    return f" (인용하지 않은 {', '.join(c['calls'])} 의 값은 결과 타입의 값 전부로 봄)" if c.get("calls") else ""


def why_explored(c):
    """근거만으로 보지 못해 탐색으로 보는 까닭(fn_cited.basis_entry 의 why)."""
    if c["why"] == "too-many":
        return f"입력과 부른 단위의 결과의 짝이 {c['n']}가지로 상한 {DECLARED_MAX} 을(를) 넘음"
    if c["why"] == "kind":
        return "부른 단위의 결과가 예·아니오임"
    return f"근거만으로는 입력 {c['input']}" + "".join(f", {x}" for x in c["chosen"]) + f" 에서 {c['detail']}"


def print_rest(res, dc=False):
    print("\n[2/3] 담는 자리와 근거 (선언된 전체)")
    pl = res["places"]
    for p in pl["problems"]:
        print(f"  오류  {p['message']}")
    for c in pl["checked"]:
        if c["how"] == "type":
            print(f"  통과  {c['branch']} 의 값: 타입으로 확인 (식의 범위 {c['range']}, {c['type']} 에 담김)")
        elif c["how"] == "call" and "range" not in c:   # 결과가 열거나 예·아니오인 값의 부름(평가 반복 14바퀴의 오류 1)
            print(f"  통과  {c['branch']} 의 값: 부른 {', '.join(c['calls'])} 의 check 에 기댐 (결과 타입 {c['type']} 의 값)")
        elif c["how"] == "call":    # 13-3 의 답 (가): 부른 단위의 결과 타입으로 확인한 것
            print(f"  통과  {c['branch']} 의 값: 부른 {', '.join(c['calls'])} 의 check 에 기댐 (식의 범위 {c['range']}, "
                  f"{c['type']} 에 담김)")
        elif c["how"] == "since":
            print(f"  통과  {c['branch']} 의 값: since guard 가 성립하는 선언된 전체의 입력 {c['inputs']}가지에서 값이 "
                  f"정해지고 {c['type']} 에 담깁니다")
        elif c["how"] == "cited":       # 다른 단위의 명제를 인용한 since(2단계의 마)
            print(f"  통과  {c['branch']} 의 값: 근거 {', '.join(c['refs'])} 이(가) 성립하는 모든 값에서(선언된 전체의 입력 "
                  f"{c['inputs']}가지) 값이 정해지고 {c['type']} 에 담깁니다{resting_on(c)}")
        elif c["how"] == "explored":
            print(f"  통과  {c['branch']} 의 값: 근거 {', '.join(c['refs'])} 대신 탐색으로 확인 (열거한 입력 {c['inputs']}가지에서 "
                  f"{c['type']} 에 담김. {why_explored(c)})")
        elif c["how"] == "not-computed":     # 결정 464. 그런 갈래는 [1/3] 의 오류(공허함, 겹침)가 함께 알린다
            print(f"  확인하지 않음  {c['branch']} 의 값: 근거 {', '.join(c['refs'])} 만으로는 보이지 못하고, 열거한 입력 가운데 그 값을 낸 "
                  f"것이 없습니다 ({why_explored(c)})")
        elif c["how"] == "interval":    # 196-9 의 답: 단순한 비교로 좁힌 구간
            got = (f"식의 범위 {c['range']} 가 {c['type']} 에 담깁니다" if c["range"] else
                   "조건이 성립하는 입력이 없습니다" if c.get("empty") else "결과 타입의 값입니다")
            print(f"  통과  {c['branch']} 의 값: since guard 의 조건으로 좁힌 입력의 구간({c['ranges']})에서 {got}")
        elif c["how"] == "kind":
            print(f"  통과  {c['branch']} 의 값: 결과 타입의 값입니다")
    # 거절한 결정표는 거절한 입력을 빼고 본다(결정 304, C-59 의 독립 검토 decision-2)
    print("\n[3/3] 명제 (" + ("열거한 입력)" if dc and not res["rows"]["refused"] else "값을 내는 열거한 입력)"))
    a = res["always"]
    for p in a["problems"]:
        print(f"  오류  [{p['who']}] {p['message']}")
    notes = [d for d in res["diagnostics"] if d["code"] in ("statement-uncompared", "statement-unheld-example")]
    held = a["statements"] - len(unrecorded(notes))
    if not a["problems"] and held:
        print(f"  통과  명제 {held}개가 값을 내는 입력 {a['inputs']}가지에서 성립합니다")
    for d in notes:
        print(f"  {d['label']}  {d['message']}")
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
    wrong = define_calls(feature_path, vocab)
    names = sorted(n for n in called_names(vars(feat), set()) if n not in vocab.defines)
    if not names:
        return wrong
    lib = Library(feature_path, vocab)
    if not any(n in lib.index for n in names):
        return wrong
    errors = []
    fat = {"file": rel(feature_path), "role": "feature", "line": None}
    for n in names:
        if n not in lib.index or n in lib.loaded:
            continue
        try:
            got = lib.candidate(n)
            if isinstance(got, dict):
                raise GoetheError("function-reads", fat, form="feature", name=feat.name, reason=part(
                    "function-reads", "decision-vocabulary" if got["decision"] else "vocabulary", text=n,
                    uses=got["uses"], vocab=vocab.name))
            if got is not None:
                lib.load(got)
        except GoetheError as e:
            errors.append(e)
    errors += lib.errors
    if not errors:
        cycles = set()
        for g in list(lib.loaded.values()):
            errors += static(g, lib, cycles)
    return errors + wrong


def define_calls(feature_path, vocab):
    """어휘의 정의나 사건의 effect: 가 같은 폴더의 함수나 결정표를 부르면 오류다. 어휘의 글은 함수를 부르지 못한다(17.3 은 기능이
    함수를 부르는 것만 연다). 정의와 효과를 평가할 때(model.ev)도 함수를 찾지 않으므로, 기능이 그 함수를 따로 부르든
    아니든 같은 오류다. 그 식의 since 보다 먼저 본다. 인자의 since 를 지워도 부를 수 없기 때문이다. 예전에는 폴더에 있는 이름을 두고
    어휘에 없는 정의라고만 했고, since 를 붙이면 엔티티에는 한계가 없다고 했다(평가 반복 20바퀴의 오류 8, C-76)."""
    def calls(exprs):
        return [n[1] for e in exprs for n in walk(e) if n[0] == "call" and n[1] not in vocab.defines]

    found = [(d.get("line"), "define", calls([d["expr"]])) for d in vocab.defines.values()]
    for ev_ in vocab.events.values():
        eff = ev_.get("effect") if isinstance(ev_, dict) else None
        if eff:
            found.append((getattr(eff["text"], "no", None), "effect", calls([eff["target"], eff["amount"]])))
    if not any(names for _, _, names in found):
        return []
    units = folder_index(feature_path)[0]
    at = {"file": rel(vocab.path), "role": "vocabulary"}
    return [GoetheError("unknown-define", dict(at, line=line), form="unit", name=name, place=part("unknown-define", place))
            for line, place, names in found for name in dict.fromkeys(names) if name in units]


def since_owners(feat):
    """since guard 를 쓸 수 있는 자리(결정 169): 새 꼴의 표에서 transition 행의 does 와 emits 의 식. {id(식을 담은 것): 행}."""
    owner = {}
    for r in getattr(feat, "rows", None) or []:
        if r.get("form") == 2 and r["kind"] == "transition":
            for x in r["does"] + [a for s_ in r["sends"] for a in s_["args"]]:
                owner[id(x)] = r
    return owner


def feature_form(owner, holder, at):
    """기능에서 근거 없이 부른 곳의 글의 꼴. since guard 를 쓸 수 없는 자리(feature-nowhere), 조건 없는 행(feature-any),
    그 밖(None: 부름 바로 뒤에 since guard 를 적음). guard 가 든 근거 목록(since guard, I1)은 requires 와 거절 모두 받으므로
    (결정 287, 200-2 의 답 (가)) 꼴 guard-list 는 없앴다."""
    row = owner.get(id(holder)) if at["role"] == "feature" else None
    if row is None:
        return "feature-nowhere"
    if row["guard"] is None:
        return "feature-any"    # 조건 없는 행: 행을 when 으로 나누면 since guard 를 쓸 수 있다
    return None


def refusing_calls(vocab, feat, world):
    """기능의 식이 since guard 바로 안(as 는 지남)이 아닌 곳에서 거절할 수 있는 함수나 결정표(결정 304)를 부르면 오류다(196-1
    의 답, 사용자가 2026-12-19 에 정함. 발견 20). since guard 바로 안의 부름은 탐색이 도달한 값에서 거절 갈래에 닿지 않는지 본다
    (Function.call 의 fn-refused, explore 의 negative-reached)."""
    if not getattr(vocab, "functions", None):
        return []
    # since guard 를 쓸 수 있는 자리(결정 169): 새 꼴의 표에서 when 이 있는 행의 does 와 emits. 그 밖의 자리에서는 고칠 길이
    # since guard 가 아니므로 다른 글로 알린다(독립 검토의 재확인 SEM-3). guard 가 다른 근거와 함께 있는 목록(since guard, I1)은
    # 199-13 의 답 (가)(사용자가 2026-12-20 에 정함, 결정 287)로 받는다. 예전에는 꼴 guard-list 로 알렸다
    owner = since_owners(feat)
    out = []
    for (holder, key), env, at, who in places(vocab, feat, world):
        for nm, _ in [x for x in covered(holder[key], vocab, "refuses") if x[1] not in ACCEPTED["refuses"]][:1]:
            form = feature_form(owner, holder, at)
            out.append(GoetheError("function-call", at, where=who, name=nm, **({"form": form} if form else {}),
                                   **decision_callee(vocab, nm)))
    return out


def decision_callee(vocab, nm):
    """부른 것이 결정표이면 {callee: decision}(글이 '결정표' 라 적음. 14-1 의 답 (가), C-59). 함수이면 예전처럼 값을 더하지
    않는다."""
    c = callee(vocab, nm)
    fn = (c or {}).get("function")
    return {"callee": "decision"} if fn is not None and fn.KIND == "decision" else {}


def call_problems(feat, vocab, world=None):
    """기능이 함수를 부른 곳의 근거. requires 가 있는 함수를 since 없이 부른 곳(6절: 부르는 쪽이 since 로 근거를 댐)과,
    since 없이 준 인자가 입력의 수 타입에 담긴다고 타입으로 확인되지 않는 곳(결정 133 의 담는 자리, 8절의 판정의 호출의
    인자). 닫힘 검사의 진단들."""
    if not getattr(vocab, "functions", None):
        return []
    out, owner = [], since_owners(feat)
    for (holder, key), env, at, who in places(vocab, feat):
        # since guard 바로 안이 아닌 부름(199-10 의 답 (가), 결정 285). 글은 자리에 따라 다르다(거절할 수 있는 함수와 같음)
        for nm, cover in covered(holder[key], vocab, "requires"):
            if cover not in ACCEPTED["requires"]:
                form = feature_form(owner, holder, at)
                out.append(diag("requires-since", at, where=who, name=nm, **({"form": form} if form else {})))
        for got in arguments_without_basis(holder[key], env, vocab):
            hint = part("no-basis", "argument-hint", name=got[0], param=got[1])
            out.append(diag("no-basis", at, where=who, reason=argument_reason(*got, hint=hint)))
    # 부른 함수와 결정표의 담는 자리와 근거도 본다(13-3 의 답 (가), 사용자가 2026-12-20 에 정함, 결정 280). 부른 이름마다
    # 처음 부른 자리에 한 번 알린다. 예전에는 부른 단위의 check 가 실패해도 기능의 check 는 통과했다
    told = set()
    for (holder, key), env, at, who in places(vocab, feat):
        for n in walk(holder[key]):
            if n[0] == "call" and n[1] not in told and callee(vocab, n[1]) and callee(vocab, n[1]).get("function"):
                told.add(n[1])
                d = callee_diag(vocab, n[1], at, who, world)
                if d is not None:
                    out.append(d)
    return out
