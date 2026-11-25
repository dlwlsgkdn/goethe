# -*- coding: utf-8 -*-
"""조건식의 구문: 글을 토큰으로 나누고 식 트리로 해석한다.

when 칸, always·within 문장, 예시의 expect, 어휘의 define 과 사건의 효과가 모두 이 파서를 쓴다.
식 트리의 모양은 ir 의 머리말에 있다. 엔티티의 이름, 복수형, 목록 필드는 어휘에서 읽은 ir.Names 로 안다.
design.md §6 의 규칙 2·3 의 세 구문(whenever, exactly when, between … inclusive)도 여기서 읽는다(C-05).
쓸 수 있는 자리(결정 62)는 읽은 뒤에 syntax.check_place 가 본다. 파서는 자리를 모른다.
"""
import re

from .errors import GoetheError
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


class Parser:
    def __init__(self, text, enums, names=None):
        self.text, self.t, self.i, self.enums = text, tokenize(text), 0, enums
        for j, (k, v) in enumerate(self.t):   # 한글 따위의 이름은 기호 하나하나로 갈려 엉뚱한 이유로 실패한다(발견 13)
            if k == "sym" and v.isalpha():
                self.i = j
                name = re.match(r"\w+", text[text.index(v):]).group(0)
                self.fail("ascii-name", name=name)
        self.names = names if names is not None else LEGACY_NAMES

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
                coll = self.coll()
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
            return ("num", int(v))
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

    def coll(self):
        k, w = self.peek()
        if k == "word" and self.peek(1) == ("word", "of") and w in self.names.lists:
            self.i += 2
            return ("listof", w, self.coll())
        if k == "word" and w in self.names.plurals:
            self.i += 1
            states = None
            if self.peek() == ("word", "in") and self.peek(1)[1] in self.enums:
                self.i += 1
                states = [self.name()]
                while self.peek() == ("sym", ",") and self.peek(1)[1] in self.enums:
                    self.i += 1
                    states.append(self.name())
            return ("ents", self.names.plurals[w], states)
        return ("pathcoll", self.path())
