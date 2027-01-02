# -*- coding: utf-8 -*-
"""조건식의 구문: 글을 토큰으로 나누고 식 트리로 해석한다.

when 칸, always·within 문장, 예시의 expect, 어휘의 define 과 사건의 효과가 모두 이 파서를 쓴다.
식 트리의 모양은 ir 의 머리말에 있다. 엔티티의 이름, 복수형, 목록 필드는 어휘에서 읽은 ir.Names 로 안다.
design.md §6 의 규칙 2·3 의 세 구문(whenever, exactly when, between … inclusive)도 여기서 읽는다(C-05).
쓸 수 있는 자리(결정 62)는 읽은 뒤에 syntax.check_place 가 본다. 파서는 자리를 모른다.
"""
import re

from .errors import GoetheError, whole
from .registry import part
from .ir import Entity, Names


TOK = re.compile(r"\s*(?:(\d+)|([A-Za-z_][A-Za-z0-9_]*)|(\S))")
CMP = [("at", "least"), ("at", "most"), ("more", "than"), ("less", "than"), ("equals",)]
# 어휘 없이 만든 파서가 아는 이름. 예전 검사기가 고정해 두었던 orders, stocks, stock of, lines of 다.
LEGACY_NAMES = Names({"Order": Entity("Order", [("lines", ("list", "OrderLine"))]),
                      "Stock": Entity("Stock"), "OrderLine": Entity("OrderLine")})


def tokenize(s):
    out, pos, s = [], 0, s.strip()
    while pos < len(s):
        m = TOK.match(s, pos)
        if not m:
            break
        pos = m.end()
        if m.group(1):
            out.append(("num", m.group(1)))
        elif m.group(2):
            out.append(("word", m.group(2)))
        else:
            out.append(("sym", m.group(3)))
    return out


def tokenize2(s):
    """새 꼴의 토큰(결정 149). 숫자에 붙여 쓴 '-' 는 음수 리터럴의 부호다. 앞이 식의 처음, 빈칸, '(', ',', ':' 이고 뒤에
    숫자가 바로 붙은 '-' 는 그 숫자와 함께 ("num", "-5") 하나다. 뺄셈은 양쪽을 띄운 '-' 만이다("sym", "-"). 그 밖의 '-'
    (한쪽만 붙임)는 ("sym", "-?") 로 남겨 Parser2.fail 이 'minus' 로 알린다. 나머지는 tokenize 와 같다."""
    out, pos, s = [], 0, s.strip()
    while pos < len(s):
        m = TOK.match(s, pos)
        if not m:
            break
        if m.group(3) != "-":
            out.append(("num", m.group(1)) if m.group(1) else ("word", m.group(2)) if m.group(2)
                       else ("sym", m.group(3)))
            pos = m.end()
            continue
        at = m.end() - 1                     # '-' 의 자리
        before = s[at - 1] if at else ""
        after = s[at + 1] if at + 1 < len(s) else ""
        digits = re.match(r"\d+", s[at + 1:])
        if digits and (not before or before.isspace() or before in "(,:"):
            out.append(("num", "-" + digits.group(0)))
            pos = at + 1 + digits.end()
            continue
        out.append(("sym", "-" if before.isspace() and after.isspace() else "-?"))
        pos = m.end()
    return out


# 식 하나의 괄호가 겹치는 상한(결정 384, C-70). 저장소에서 가장 깊은 식은 다섯 겹이고 그 열 배다. 검사기의 재귀는 식을 읽을 때
# 한 겹에 대여섯 번 깊어져, 가장 빠른 꼴이 160겹쯤에서 파이썬의 재귀 상한(1000)에 닿는다. 그 전에 읽을 때의 오류로 알린다
DEEPEST = 50


class Parser:
    LEX = staticmethod(tokenize)        # 새 꼴(Parser2)은 tokenize2 로 나눈다(결정 149)

    def __init__(self, text, enums, names=None):
        self.text, self.t, self.i, self.enums = text, self.LEX(text), 0, enums
        for j, (k, v) in enumerate(self.t):   # 한글 따위의 이름은 기호 하나하나로 갈려 엉뚱한 이유로 실패한다(발견 13)
            if k == "sym" and v.isalpha():
                self.i = j
                name = re.match(r"\w+", text[text.index(v):]).group(0)
                self.fail("ascii-name", name=name)
        self.names = names if names is not None else LEGACY_NAMES
        self.check_depth()

    def check_depth(self):
        """괄호가 DEEPEST 보다 깊은 식은 읽지 않는다(결정 384, C-70). 예전에는 RecursionError 로 멈췄다(내부 오류). 묶는 괄호와 부름의
        괄호를 함께 센다."""
        depth = 0
        for self.i, tok in enumerate(self.t):
            depth += (tok == ("sym", "(")) - (tok == ("sym", ")"))
            if depth > DEEPEST:     # 수백 겹일 수 있는 식의 글은 앞만 싣는다
                raise GoetheError("expr-syntax", reason=part("expr-syntax", "too-deep", n=DEEPEST), why="too-deep",
                                  text=self.text if len(self.text) <= 120 else self.text[:120] + "…", pos=self.i)
        self.i = 0

    def peek(self, k=0):
        j = self.i + k
        return self.t[j] if j < len(self.t) else ("end", "")

    def take(self, *ws):
        if all(self.peek(k) == ("word", w) for k, w in enumerate(ws)):
            self.i += len(ws)
            return True
        return False

    def sym(self, c):
        if self.peek() == ("sym", c):
            self.i += 1
            return True
        return False

    def need(self, c):
        if not self.sym(c):
            self.fail("need-symbol", c=c)

    def need_word(self, w):
        if not self.take(w):
            self.fail("need-word", c=w)

    def name(self):
        k, v = self.peek()
        if k != "word":
            self.fail("need-name")
        self.i += 1
        return v

    def fail(self, reason, **params):
        raise GoetheError("expr-syntax", reason=part("expr-syntax", reason, **params), why=reason,
                          text=self.text, pos=self.i)

    def done(self):
        if self.i != len(self.t):
            self.fail("trailing")

    def bool(self):
        for q, tag in (("every", "forall"), ("some", "forsome")):
            if self.take("for", q):
                var = self.name()
                self.need_word("in")
                coll = self.coll(loop=True)
                self.need(":")
                return (tag, var, coll, self.bool())
        # whenever A: B 는 한 방향 함의다. A 는 and 의 단계까지이고, B 는 양화처럼 문장 끝까지 간다(design.md §6).
        if self.take("whenever"):
            a = self.conj()
            self.need(":")
            return ("implies", a, self.bool())
        left = self.conj()
        # A exactly when B 는 양방향 함의다. 양쪽 모두 and 의 단계이고 이어 쓰지 않는다(이으려면 괄호를 쓴다).
        if self.take("exactly", "when"):
            return ("iff", left, self.conj())
        return left

    def conj(self):
        left = self.neg()
        while self.take("and"):
            left = ("and", left, self.neg())
        return left

    def neg(self):
        if self.take("not"):
            return ("not", self.neg())
        return self.cmp()

    def cmp(self):
        a = self.arith()
        for ws in CMP:
            if self.take(*ws):
                return ("cmp", " ".join(ws), a, self.arith())
        # between A and B inclusive 는 양 끝을 포함하는 구간이다. inclusive 를 빼면 오류다(기본값 없음, 규칙 1).
        # 끝마다의 포함 여부를 노드에 두는 것은 변이(questions 의 endpoint)가 한쪽 끝을 뺄 수 있게 하려는 것이다.
        if self.take("between"):
            lo = self.arith()
            self.need_word("and")
            hi = self.arith()
            self.need_word("inclusive")
            return ("between", a, lo, hi, True, True)
        if self.take("is", "one", "of"):
            names = [self.name()]
            while self.sym(","):
                names.append(self.name())
            return ("oneof", a, names)
        return a

    def arith(self):
        t = self.term()
        while self.peek() in (("sym", "+"), ("sym", "-")):
            op = self.peek()[1]
            self.i += 1
            t = ("bin", op, t, self.term())
        return t

    def term(self):
        k, v = self.peek()
        if k == "num":
            self.i += 1
            return ("num", whole(v))
        if self.sym("("):
            e = self.bool()
            self.need(")")
            return e
        if self.take("count", "of"):
            evn = self.name()
            self.need("(")
            arg = self.arith()
            self.need(")")
            return ("count", evn, arg)
        if self.take("sum", "of"):
            e = self.arith()
            self.need_word("for")
            var = self.name()
            self.need_word("in")
            coll, cond = self.coll(), None
            if self.take("where"):
                cond = self.bool()
            return ("sum", e, var, coll, cond)
        if k == "word" and self.peek(1) == ("word", "of") and v in self.names.lookups:
            self.i += 2
            return ("lookup", self.names.lookups[v], self.path())
        if k == "word":
            if self.peek(1) == ("sym", "("):
                nm = self.name()
                self.need("(")
                args = []
                if not self.sym(")"):
                    args.append(self.arith())
                    while self.sym(","):
                        args.append(self.arith())
                    self.need(")")
                return ("call", nm, args)
            return self.path()
        self.fail("need-term")

    def path(self):
        e = ("var", self.name())
        while self.sym("."):
            e = ("field", e, self.name())
        return e

    def state_at(self, i, loop):
        """모음의 in 이나 그 뒤의 쉼표 다음의 낱말(peek(i))을 상태의 자리로 읽는가. 어휘의 열거 값이면 그렇다."""
        return self.peek(i)[1] in self.enums

    def coll(self, loop=False):
        """for every, for some, sum of 의 in 뒤의 모음. loop 는 모음 뒤에 ':' 가 오는 자리(for every, for some)인가다."""
        k, w = self.peek()
        if k == "word" and self.peek(1) == ("word", "of") and w in self.names.lists:
            self.i += 2
            return ("listof", w, self.coll(loop))
        if k == "word" and w in self.names.plurals:
            self.i += 1
            states = None
            if self.peek() == ("word", "in") and self.state_at(1, True):
                self.i += 1
                states = [self.name()]
                while self.peek() == ("sym", ",") and self.state_at(1, loop):
                    self.i += 1
                    states.append(self.name())
            return ("ents", self.names.plurals[w], states)
        # 모르는 이름 뒤에 'in <상태>' 가 오면 상태로 고른 모음을 쓰려던 것이다. 이름을 모르면 상태로 고를 수 없어 예전에는
        # "':' 가 필요함"이 났다. 'in <상태>' 가 없는 꼴(평가 때의 unknown-name)처럼 모음 이름의 규칙을 알린다(평가 반복
        # 8바퀴의 오류 6, C-49). 그 상태도 모르는 이름이면 모음의 이름부터 알린다(C-112)
        if (k == "word" and w not in getattr(self, "bound", ()) and self.peek(1) == ("word", "in")
                and self.peek(2)[0] == "word" and self.state_at(2, True)):
            raise GoetheError("unknown-name", name=w, form="collection")
        return ("pathcoll", self.path())


# ───────────────────────── 새 꼴(grammar: 2)의 식 (C-37 나) ─────────────────────────
# 제안 문서 docs/proposals/goethe-2-core-grammar.md 10절과 부록의 '식', '조건', '명제'. 머리줄에 grammar: 2 를 단
# 파일만 이 파서로 읽고, 표지가 없는 파일은 위의 Parser(옛 문법) 그대로다(결정 140).
#   연산 사이에 우선순위가 없다. + 와 - 만 이어 쓰고, 다른 연산을 섞으면 괄호가 필수다(10절의 괄호 규칙).
#   비교와 술어(is one of, between)는 항(term)끼리 견주므로 산술과 섞으면 괄호가 필수이고, and 의 짝은 괄호, not,
#   호출이어야 한다(결정 117, 137). 호출의 인자에는 늘 이름을 붙인다(결정 116).
#   either A or B 의 두 항도 괄호, not, 호출이고 정확히 둘이며, 다른 조건과 섞으면 괄호가 필수다(2단계의 라).
#   식 안의 수와 반올림 단위는 정수다(결정 145).
# 노드는 옛 식 트리(ir 의 머리말)에 다음을 더한다.
#   ("times", 식, 식)  ("div", 식, 식, 방향, 단위)  ("rem", 식, 식)  ("larger", 식, 식)  ("smaller", 식, 식)
#   ("as", 식, 단위)  ("since", 식, [근거…])  ("cmp", "is not", 식, 식)  ("call", 정의 이름, [식…], [인자 이름…])
#   ("or", 조건, 조건)(either A or B, 2단계의 라)
#   call 의 인자는 syntax.resolve_calls 가 정의의 매개변수 차례로 다시 놓는다.
CMP2 = CMP + [("is", "not")]
DIRECTIONS = [("toward", "zero"), ("half", "up"), ("half", "even"), ("down",), ("up",)]
ARITH_NEXT = [("sym", "+"), ("sym", "-"), ("word", "times"), ("word", "divided")]
# 식과 표의 칸에서 문법이 읽는 낱말과 그 낱말을 쓰는 꼴(평가 반복 60바퀴의 60-2, C-113). 이름으로 잘못 읽힌 낱말의 오류가 이 꼴을 보인다
# (Parser2.fail). 꼴의 셈은 비교 안에도 그대로 쓰도록 괄호로 묶어 적는다. whenever 와 for every 는 괄호 없이 다른 조건 안에 들었을 때만 이름으로
# 읽히므로 괄호의 글(nested-rule)이 따로 있고, either 와 or 도 그렇다(either-form). 튜플의 첫 글은 식의 표지로 읽히므로(C-110 의 시험) 사전으로 적는다
WORD_USES = {word: use for words, use in {
    "whenever": "'whenever <조건>: <결과>'",
    "for every some in": "'for every <변수> in <모음>: <조건>' 이나 'for some <변수> in <모음>: <조건>'",
    "exactly when": "'A exactly when B'",
    "either or": "'either (A) or (B)'",
    "and": "'(A) and (B)'",
    "not": "'not (A)'",
    "equals": "'A equals B'",
    "is one": "'A is not B' 나 'A is one of X, Y'",
    "at least most": "'A at least B' 나 'A at most B'",
    "more less than": "'A more than B' 나 'A less than B'",
    "between inclusive": "'A between B and C inclusive'",
    "count of": "'(count of <사건>(<변수>))'",
    "sum": "'(sum of <식> for <변수> in <모음>)'",
    "where": "'(sum of <식> for <변수> in <모음> where <조건>)'",
    "remainder by": "'(remainder of A by B)'",
    "larger": "'(larger of A and B)'",
    "smaller": "'(smaller of A and B)'",
    "times": "'(A times B)'",
    "divided rounded to down up half even toward zero": "'(A divided by B rounded <방향> to <단위>)'",
    "as": "'(<식>) as <단위>'",
    "since guard": "'(<식>) since <근거>'",
    "any": "when 칸에 혼자 적는 'any'",
    "nothing": "does 나 emits 칸에 혼자 적는 'nothing'",
    "becomes": "does 칸의 '<대상>.<필드> becomes <식>'",
    "increases": "does 칸의 '<대상>.<필드> increases by <식>'",
    "decreases": "does 칸의 '<대상>.<필드> decreases by <식>'"}.items() for word in words.split()}
NO_WORD = frozenset({"if", "implies"})     # 문법에 없는 낱말. whenever 를 안내한다(부록 나의 5절)
# 식에 쓰지 않는 문법의 낱말(부록 나의 1~3절). 부름처럼 적었는데 그 이름의 정의나 함수가 없으면 부름의 꼴을 보이지 않는다
OTHER_WORDS = frozenset("""
    vocabulary owner human type integer step entity list changes define yes no event effect grammar world x values all bound id
    feature uses function decision refuses unapproved approved
    assumes observes lifecycle reactions always within delegated outside examples policy none broken requires given expect only after
    total opaque drop emit received emitted state timer resting on next does emits ignored impossible handled
    seconds minutes hours days weeks trace proved checked tested monitored assumed
    gives table result refused call now
""".split())
# 새 꼴은 조건과 수를 자리마다 가른다(부록의 cond 와 expr). 호출, 경로, 조회는 이름을 풀어야 알므로 가르지 않는다
BOOL_TAGS = {"cmp", "oneof", "between", "and", "or", "not", "implies", "iff", "forall", "forsome"}
NUM_TAGS = {"num", "bin", "times", "div", "rem", "larger", "smaller", "sum", "count", "as"}


def kind_of(e):
    """식 트리가 조건이면 "bool", 수면 "num", 알 수 없으면 None."""
    while e[0] == "since":
        e = e[1]
    return "bool" if e[0] in BOOL_TAGS else "num" if e[0] in NUM_TAGS else None


class Parser2(Parser):
    """새 꼴의 식. 표의 when 칸, 문장, 정의의 본문, 효과의 양이 모두 prop 에서 시작한다.

    조건과 명제의 자리 제한(whenever, exactly when, between)은 옛 파서처럼 읽은 뒤에 syntax.check_place 가 본다.
    조건 자리(cond)에 수를, 수 자리(expr)에 조건을 쓰면 오류다(부록의 cond 와 expr).
    숫자에 붙여 쓴 '-' 는 음수 리터럴이고 뺄셈은 양쪽을 띄운 '-' 만이다(결정 149, tokenize2).
    괄호 없이 적은 매개변수 없는 정의의 이름(names.bare)은 호출과 같은 항이다(결정 158). bound 는 그 이름보다 먼저인 이름
    (정의의 매개변수, within 의 변수와 읽고 있는 for every·for some 의 변수)이다. 노드를 call 로 바꾸는 것은 sum of 의 변수를
    다 읽은 뒤에 syntax.bare_calls 가 한다."""
    bound = frozenset()
    LEX = staticmethod(tokenize2)

    def state_at(self, i, loop):
        """모르는 낱말도 상태로 읽어 둔다(평가 반복 59바퀴의 59-2, C-112). 모음의 in 뒤에는 상태만 오므로, 상태가 아니라고 알리는 것은 기능의 식이면
        syntax.check_state_filters, 어휘의 효과면 parse_vocab 이다. 예전에는 "':' 가 필요함"이나 "')' 가 필요함"이었다. 점이나 여는 괄호가
        붙은 글은 이름 하나가 아니고, sum of 의 쉼표 뒤에서 콜론이 붙은 낱말은 부름이나 내보냄의 다음 인자의 이름이다."""
        after = self.peek(i + 1)
        return super().state_at(i, loop) or (self.peek(i)[0] == "word" and after not in (("sym", "."), ("sym", "("))
                                             and (loop or after != ("sym", ":")))

    def cond(self):
        """조건 자리(표의 when 칸, 문장, sum 의 where)의 식."""
        return self.condition(self.prop())

    def expr(self):
        """수 자리(효과의 양)의 식."""
        return self.number(self.prop())

    def condition(self, e):
        if kind_of(e) == "num":
            self.kind_error("condition")
        return e

    def number(self, e):
        if kind_of(e) == "bool":
            self.kind_error("number")
        return e

    def term_of(self, e):
        if kind_of(e) == "bool":
            self.kind_error("term")
        return e

    def fail(self, reason, **params):
        """either A or B 는 조건 자리에서만 읽는다(prop, 2단계의 라). 항으로 읽은 either(a equals either (b) or (c) 따위)를
        호출로 읽어 인자에 이름을 붙이라는 엉뚱한 안내를 내지 않고 either … or 의 꼴을 알린다(C-40 의 발견 10. 2단계의 라
        전에는 "either … or 는 아직 받지 않는 꼴임"이었다). 받지 않는 식만 고쳐 알리므로 받던 식은 그대로다. 항으로 읽은
        either 뒤에 괄호나 낱말이 오고 그 뒤에 낱말 or 가 있을 때만 가른다(either 와 or 를 이름으로 쓴 식은 받던 대로 받음)."""
        reason, params = self.misread(reason, params)
        # 한쪽만 붙인 '-'(a- 1, a-1, -x)와 항 자리의 '-'(at least - 1)는 음수와 뺄셈의 꼴을 알린다(결정 149)
        if self.peek() == ("sym", "-?") or (self.peek() == ("sym", "-") and reason == "need-term"):
            reason, params = "minus", {}
        cmp = self.symbol_compare()
        if cmp:     # 기호로 쓴 비교(<=, ==, >= 따위)는 낱말의 꼴을 알린다(평가 반복 8바퀴의 오류 11, C-49)
            reason, params = "symbol-compare", cmp
        j = getattr(self, "either_at", None)
        if reason not in ("either-form", "minus", "symbol-compare") and j is not None:
            t = self.t
            nxt = t[j + 1] if j + 1 < len(t) else ("", "")
            if (nxt == ("sym", "(") or nxt[0] == "word") and ("word", "or") in t[j + 2:]:
                self.i = j
                reason, params = "either-form", {}
        super().fail(reason, **params)

    word_at, where, since_at = None, False, None     # 이름으로 읽은 마지막 문법의 낱말, sum of 의 where 안인가, 마지막 since 의 끝

    def declared(self, name):
        """name 이 이 어휘의 정의이거나 같은 폴더의 함수나 결정표인가. 실패를 알릴 때만 부른다. 어휘 없이 만든 파서는 모르므로 None 이다."""
        from .function import folder_index
        names = getattr(self.names, "defined", None)
        return None if names is None else name in names or name in folder_index(self.names.path)[0]

    def misread(self, reason, params):
        """문법의 낱말이 이름으로 읽혀 난 오류에는 그 낱말의 꼴을 보인다(평가 반복 60바퀴의 60-2, C-113). 예전에는 부름으로 읽어 인자에 이름을 붙이라고
        하거나("whenever 의 인자에 이름이 필요함". 그런 꼴은 없다) "해석되지 않은 부분이 남음"이라고만 했다. 받지 않는 식만 고쳐 알리므로 받던 식은
        그대로다. 그 이름의 정의나 함수가 있으면 그것을 부른 것일 수 있어 예전의 글이다."""
        if reason == "need-paren" and self.where and self.since_at == self.i and self.peek()[0] != "word":
            return "where-since", {}
        if reason not in {"positional", "trailing", "need-symbol", "need-word", "need-paren"}:
            return reason, params
        at, here = self.word_at, self.peek()
        name = params["name"] if reason == "positional" else self.t[at][1] if at is not None and at == self.i - 1 else None
        if name is None:        # 조건 하나가 끝난 자리에 온 낱말
            if here == ("word", "or"):
                return "either-form", {}
            if here == ("word", "whenever"):
                return "word-use", {"name": here[1], "use": WORD_USES[here[1]]}
            return ("no-word", {"name": here[1]}) if here[0] == "word" and here[1] in NO_WORD else (reason, params)
        if reason != "positional" and (here[0] not in ("word", "num") or here[1] in self.EITHER_NAME_NEXT) or self.declared(name):
            return reason, params      # 뒤에 연산의 낱말이 오면 이름으로 쓴 것이라, 어긋난 곳은 그 뒤다
        if name in NO_WORD:
            return "no-word", {"name": name}
        if name == "whenever":
            return "nested-rule", {"name": name, "use": "'whenever A: (whenever B: C)'"}
        if name == "for" and here in (("word", "every"), ("word", "some")):
            return "nested-rule", {"name": f"for {here[1]}", "use": f"'(A) and (for {here[1]} x in xs: B)'"}
        if name in {"either", "or"}:
            return "either-form", {}
        if name in WORD_USES:
            return "word-use", {"name": name, "use": WORD_USES[name]}
        if reason == "positional" and name in OTHER_WORDS and self.declared(name) is False:
            return "not-a-word", {"name": name}
        return reason, params

    # 기호로 쓴 비교와 그 낱말의 꼴. 두 글자 기호는 토큰 둘(< 와 =)로 갈린다
    SYMBOL_COMPARE = {"<=": "at most", "≤": "at most", ">=": "at least", "≥": "at least", "==": "equals",
                      "=": "equals", "<": "less than", ">": "more than", "!=": "A is not B",
                      "≠": "A is not B", "<>": "A is not B"}     # 수에도 쓴다(평가 반복 9바퀴의 오류 6, C-50)

    def symbol_compare(self):
        """지금 토큰이 기호로 쓴 비교이면 그 기호와 낱말의 꼴, 아니면 None. 실패를 알릴 때만 부른다."""
        k, a = self.peek()
        if k != "sym":
            return None
        k2, b = self.peek(1)
        both = a + b if k2 == "sym" else None
        if both is not None and both not in self.SYMBOL_COMPARE and b in "<>=!":
            return None     # =< 나 => 처럼 표에 없는 두 글자 기호: 앞 글자만 보고 뜻이 다른 낱말을 권하지 않는다
        sym = both if both in self.SYMBOL_COMPARE else a if a in self.SYMBOL_COMPARE else None
        if sym is None:
            return None
        words = self.SYMBOL_COMPARE[sym]
        use = f"'{words}'" if "A" in words else f"'A {words} B'"
        return {"sym": sym, "use": use}

    def kind_error(self, want):
        """조건과 수의 자리가 맞지 않음(expr-kind). 경로와 호출처럼 꼴로 가를 수 없는 것은 numeric.Units 가 같은 코드로 본다."""
        raise GoetheError("expr-kind", reason=part("expr-kind", want, text=f"'{self.text}' 의 토큰 {self.i} 앞"),
                          why=want)

    def nterm(self):
        return self.number(self.term())

    def prop(self):
        q = self.quant()
        if q is not None:
            return q
        if self.take("whenever"):
            a = self.condition(self.pitem())
            self.whenever_and()
            self.need(":")
            b = self.condition(self.pitem())
            self.whenever_and()
            return ("implies", a, b)
        if self.either_here():
            return self.either()
        first, atom = self.unit()
        if self.take("exactly", "when"):
            both = ("iff", self.condition(first), self.condition(self.pitem()))
            if self.peek() == ("word", "and"):
                self.fail("exactly-and")
            return both
        if self.peek() == ("word", "and"):
            if not atom:
                self.fail("need-paren")
            self.condition(first)
            while self.take("and"):
                right, atom = self.unit()
                if not atom:
                    self.fail("need-paren")
                first = ("and", first, self.condition(right))
            # exactly when 의 양쪽도 whenever 처럼 한 칸(pitem)이다. 안내만 바꾼다(평가 반복 16바퀴의 오류 8, C-61)
            if self.peek() == ("word", "exactly") and self.peek(1) == ("word", "when"):
                self.fail("exactly-and")
        return first

    # either 바로 뒤에 오면 either 를 이름(항)으로 읽는 낱말. either equals 1, either at most 3, either or … 따위
    EITHER_NAME_NEXT = {"equals", "is", "at", "more", "less", "between", "times", "divided", "as", "since", "and", "or",
                        "exactly", "of", "in", "by", "rounded", "inclusive", "when"}

    def either_here(self):
        """지금 토큰이 'either <묶음> or <묶음>' 의 either 인가(2단계의 라, 10절, 부록의 cond). 이름으로 쓴 either(경로
        either.credit, either equals 1, 호출 either(x: …))는 지금처럼 항이다. 괄호로 묶은 조건은 '<이름>:' 으로 시작하지
        못하므로 either( 뒤에 '<이름>:' 이 오면 호출이다. 같은 괄호 깊이에서 ',', ':' 나 짝 없는 ')' 보다 먼저 낱말 or 가
        있어야 한다. 이름이 either 인 묶은 변수나 매개변수가 있어도 이 꼴은 either … or 이다(그 이름을 쓰는 꼴은 위의 셋
        가운데 하나라 가를 수 있음)."""
        if self.peek() != ("word", "either"):
            return False
        nxt = self.peek(1)
        if nxt == ("sym", "("):
            if self.peek(2)[0] == "word" and self.peek(3) == ("sym", ":"):
                return False
        elif nxt[0] != "word" or nxt[1] in self.EITHER_NAME_NEXT:
            return False
        depth = 0
        for tok in self.t[self.i + 1:]:
            if tok == ("sym", "("):
                depth += 1
            elif tok == ("sym", ")"):
                depth -= 1
                if depth < 0:
                    return False
            elif depth == 0 and tok in (("sym", ","), ("sym", ":")):
                return False
            elif depth == 0 and tok == ("word", "or"):
                return True
        return False

    def either(self):
        """either <묶음> or <묶음>: 두 항은 묶음(괄호로 묶은 조건, not, 부름. 부록의 atom)이고 정확히 둘이다. 다른 조건과
        잇거나(and, 셋째 or) exactly when 의 왼쪽에 두려면 괄호로 묶는다(10절의 괄호 규칙, 결정 117). 노드는 ("or", A, B)
        이다. 평가는 and 처럼 앞쪽이 참이면 뒤쪽을 평가하지 않는다(model.ev)."""
        self.i += 1
        a = self.either_side()
        if not self.take("or"):
            if self.peek() in (("word", "and"), ("word", "exactly")):
                self.fail("either-mix")
            self.fail("need-word", c="or")
        b = self.either_side()
        if self.peek() in (("word", "and"), ("word", "or"), ("word", "exactly")):
            self.fail("either-mix")
        return ("or", a, b)

    def either_side(self):
        a, atom = self.unit()
        if not atom:
            self.fail("either-atom")
        return self.condition(a)

    def whenever_and(self):
        """whenever 의 조건과 결과는 한 칸(pitem)이라 and 로 이은 조건은 괄호를 한 겹 더 두른다(부록의 prop). 예전에는
        whenever (A) and (B): … 가 "':' 가 필요함", whenever A: (B) and (C) 가 "해석되지 않은 부분이 남음"이라고만 했다
        (평가 반복 3바퀴의 오류 7). 판정은 그대로이고 안내만 바꾼다."""
        if self.peek() == ("word", "and"):
            self.fail("whenever-and")

    def quant(self):
        for q, tag in (("every", "forall"), ("some", "forsome")):
            if self.take("for", q):
                var = self.name()
                self.need_word("in")
                coll = self.coll(loop=True)
                self.need(":")
                outer, self.bound = self.bound, self.bound | {var}
                try:
                    return (tag, var, coll, self.condition(self.prop()))
                finally:
                    self.bound = outer
        return None

    def pitem(self):
        q = self.quant()
        return q if q is not None else self.unit()[0]

    def unit(self):
        """조건의 한 칸: (노드, 짝이 될 수 있는가). 짝이 될 수 있는 것은 괄호, not, 호출이다(부록의 atom).
        한 칸의 자리(and 의 짝, not, whenever 와 exactly when 의 항, either 의 항)에 온 either … or 는 괄호로 묶는다."""
        if self.either_here():
            self.fail("either-mix")
        if self.take("not"):
            a, atom = self.unit()
            if not atom:
                self.fail("need-paren")
            return ("not", self.condition(a)), True
        left, bare, kind = self.operand()
        for ws in CMP2:
            if self.take(*ws):
                if bare:
                    self.fail("need-paren")
                # equals 와 is not 은 같은 갈래의 항끼리 견준다(numeric.Units). 괄호 친 조건은 항이 아니다(부록의 term)
                check = self.number if ws not in (("equals",), ("is", "not")) else self.term_of
                check(left)
                right, rbare, _ = self.operand()
                if rbare:
                    self.fail("need-paren")
                return ("cmp", " ".join(ws), left, check(right)), False
        if self.take("is", "one", "of"):
            if bare:
                self.fail("need-paren")
            # 목록은 모두 열거 값의 이름이거나 모두 정수 리터럴이다(결정 175. 음수 리터럴은 결정 149). 섞지 않는다
            number = self.peek()[0] == "num"
            names = [self.integer() if number else self.name()]
            while self.sym(","):
                if (self.peek()[0] == "num") != number:
                    self.fail("oneof-values")
                names.append(self.integer() if number else self.name())
            return ("oneof", left, names), False
        if self.take("between"):
            if bare:
                self.fail("need-paren")
            self.number(left)
            lo = self.nterm()
            self.need_word("and")
            hi = self.nterm()
            self.need_word("inclusive")
            return ("between", left, lo, hi, True, True), False
        return left, not bare and kind in ("paren", "call")

    def operand(self):
        """산술 하나와 뒤의 as, since: (노드, 연산이 괄호 밖에 드러났는가, 항이면 그 갈래)."""
        bare, kind = True, None
        if self.take("remainder", "of"):
            a = self.nterm()
            self.need_word("by")
            node = ("rem", a, self.nterm())
        elif self.take("larger", "of") or self.take("smaller", "of"):
            tag = self.t[self.i - 2][1]
            a = self.nterm()
            self.need_word("and")
            node = (tag, a, self.nterm())
        elif self.take("sum", "of"):
            e = self.nterm()
            self.need_word("for")
            var = self.name()
            self.need_word("in")
            coll, cond = self.coll(), None
            if self.take("where"):
                outer, self.bound, self.where = (self.bound, self.where), self.bound | {var}, True
                try:
                    cond = self.cond()
                finally:
                    self.bound, self.where = outer
            node = ("sum", e, var, coll, cond)
        elif self.take("count", "of"):
            evn = self.name()
            self.need("(")
            arg = self.term()
            self.need(")")
            node = ("count", evn, arg)
        else:
            t, kind = self.term2()
            if self.peek() in (("sym", "+"), ("sym", "-")):
                self.number(t)
                while self.peek() in (("sym", "+"), ("sym", "-")):
                    op = self.peek()[1]
                    self.i += 1
                    t = ("bin", op, t, self.nterm())
                node = t
            elif self.take("times"):
                node = ("times", self.number(t), self.nterm())
            elif self.take("divided", "by"):
                self.number(t)
                b = self.nterm()
                self.need_word("rounded")
                d = self.direction()
                self.need_word("to")
                n = self.integer()
                if n < 1:     # 반올림 단위는 결과를 맞출 간격이다. 0 이면 뜻이 없다(결정 145의 정수 단위)
                    self.fail("round-unit", n=n)
                node = ("div", t, b, d, n)
            else:
                node, bare = t, False
        if bare and self.peek() in ARITH_NEXT:
            self.fail("need-paren")
        if self.take("as"):
            node, bare = ("as", self.number(node), self.name()), True
        if self.take("since"):
            refs = [self.ref()]
            # 호출의 인자 목록 안에서는 ', <이름>:' 이 다음 인자다(부록: call 의 인자는 expr 이고 expr 은 since 를 가짐)
            while self.peek() == ("sym", ",") and not (self.peek(1)[0] == "word" and self.peek(2) == ("sym", ":")):
                self.i += 1
                refs.append(self.ref())
            node, bare, self.since_at = ("since", node, refs), True, self.i
        return node, bare, kind

    def ref(self):
        r = self.name()
        if self.sym("."):
            r += "." + self.name()
        return r

    def direction(self):
        for ws in DIRECTIONS:
            if self.take(*ws):
                return " ".join(ws)
        self.fail("direction")

    def integer(self):
        k, v = self.peek()
        if k != "num":
            self.fail("need-term")
        self.i += 1
        self.no_fraction(v)
        return whole(v)

    def no_fraction(self, v):
        if self.peek() == ("sym", ".") and self.peek(1)[0] == "num":
            self.fail("fraction", text=f"{v}.{self.peek(1)[1]}")

    def term(self):
        return self.term2()[0]

    def term2(self):
        t = self.term3()
        k, v = self.peek()
        if k == "num" and v.startswith("-"):    # 'a -1': 항 뒤에 바로 온 음수는 한쪽만 붙인 뺄셈이다(결정 149)
            self.fail("minus")
        return t

    def term3(self):
        k, v = self.peek()
        if k == "num":
            self.i += 1
            self.no_fraction(v)
            return ("num", whole(v)), "num"
        if self.sym("("):
            e = self.prop()
            self.need(")")
            return e, "paren"
        if k == "word" and self.peek(1) == ("word", "of") and v in self.names.lookups:
            self.i += 2
            return ("lookup", self.names.lookups[v], self.path()), "lookup"
        if k == "word":
            if v == "either" and not hasattr(self, "either_at"):
                self.either_at = self.i   # 항으로 읽은 첫 either 의 자리(아래 fail)
            if self.peek(1) == ("sym", "("):
                return self.call(), "call"
            if (v in getattr(self.names, "bare", ()) and v not in self.bound
                    and self.peek(1) != ("sym", ".")):     # 괄호 없는 정의의 부름은 호출이다(결정 158)
                self.i += 1
                return ("var", v), "call"
            if (v in WORD_USES or v in NO_WORD) and v not in self.bound and v not in self.enums:
                self.word_at = self.i
            return self.path(), "path"
        self.fail("need-term")

    def call(self):
        at = self.i
        nm = self.name()
        self.need("(")
        args, names = [], []
        if not self.sym(")"):
            while True:
                if not (self.peek()[0] == "word" and self.peek(1) == ("sym", ":")):
                    if nm == "either" and not names:
                        # 같은 깊이에 or 가 없는 either ( … )(either (A), either (A) and (B)). 새 꼴의 부름은 늘 인자에
                        # 이름을 붙이므로 either 의 꼴을 알린다(PR #205 의 남은 질문 12, C-59). 판정은 그대로이고, 예전에는
                        # 'either 의 인자에 이름이 필요함' 이었다
                        self.i = at
                        self.fail("either-form")
                    self.fail("positional", name=nm)
                names.append(self.name())
                self.need(":")
                args.append(self.prop())
                if not self.sym(","):
                    break
            self.need(")")
        return ("call", nm, args, names)
