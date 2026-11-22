#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Goethe 프로토타입 검사기.

설계안의 일부를 실제로 돌려 보기 위한 최소 구현이다. 표준 라이브러리만 쓴다.

  check      닫힘 검사, 유한 범위 탐색, 불변식, 행별 시나리오, 예시
  test       구현을 진술과 대조 (전수 전이 대조 + 무작위 실행)
  questions  진술의 변이를 만들어 판별 질문 생성
  diff       두 진술의 의미 차이
  monitor    사건 로그를 진술과 대조하고 가정과 기한을 감시
  audit      문장별 요구 증거와 달성 증거, 신뢰 목록
"""
import argparse
import copy
import hashlib
import importlib.util
import json
import os
import random
import re
import sys
from collections import Counter, deque, namedtuple


class GoetheError(Exception):
    """line, path 는 편집기가 표시할 원본의 자리다. 모르면 None."""

    def __init__(self, msg, line=None, path=None, code=None):
        super().__init__(msg)
        self.line, self.path, self.code = line, path, code


ERROR_KINDS = {"truncated": "limit", "unknown-name": "eval", "unknown-define": "eval", "bad-node": "eval",
               "untracked-count": "eval", "unknown-field": "eval", "bad-collection": "eval"}


class Line(str):
    """원본의 줄 번호(no)를 달고 다니는 문자열."""
    no = None


def numbered(text, no):
    s = Line(text)
    s.no = no
    return s


class Problem(str):
    """닫힘 검사의 문제 한 건. 문자열로는 사람이 읽는 설명이고, ref 는 그것이 가리키는 자리다."""
    ref = None
    code = None


def problem(code, msg, kind, ident=None):
    p = Problem(msg)
    p.code, p.ref = code, [kind, ident]
    return p


class Found(tuple):
    """탐색에서 드러난 문제 한 건: (문장, 설명, 시나리오). ref 는 그것이 가리키는 자리다."""
    ref = None
    code = None


def found(code, who, msg, tr, kind, ident=None):
    x = Found((who, msg, tr))
    x.code, x.ref = code, [kind, ident]
    return x


class WDViolation(Exception):
    """잘 정의되지 않은 산술 (Count가 음수가 됨)."""


# ───────────────────────── 표현식: 토큰, 파서, 평가 ─────────────────────────

TOK = re.compile(r"\s*(?:(\d+)|([A-Za-z_][A-Za-z0-9_]*)|(\S))")
CMP = [("at", "least"), ("at", "most"), ("more", "than"), ("less", "than"), ("equals",)]
FLIP = {"at least": "more than", "more than": "at least",
        "at most": "less than", "less than": "at most"}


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
    def __init__(self, text, enums):
        self.text, self.t, self.i, self.enums = text, tokenize(text), 0, enums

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
            self.fail(f"'{c}' 가 필요함")

    def need_word(self, w):
        if not self.take(w):
            self.fail(f"'{w}' 가 필요함")

    def name(self):
        k, v = self.peek()
        if k != "word":
            self.fail("이름이 필요함")
        self.i += 1
        return v

    def fail(self, msg):
        raise GoetheError(f"식을 해석하지 못했습니다 ({msg}): {self.text!r}, 토큰 {self.i}", code="expr-syntax")

    def done(self):
        if self.i != len(self.t):
            self.fail("해석되지 않은 부분이 남음")

    def bool(self):
        for q, tag in (("every", "forall"), ("some", "forsome")):
            if self.take("for", q):
                var = self.name()
                self.need_word("in")
                coll = self.coll()
                self.need(":")
                return (tag, var, coll, self.bool())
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
        if k == "word" and self.peek(1) == ("word", "of"):
            kind = self.name()
            self.i += 1
            return ("stockof", self.path(), kind)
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
        self.fail("항이 필요함")

    def path(self):
        e = ("var", self.name())
        while self.sym("."):
            e = ("field", e, self.name())
        return e

    def coll(self):
        if self.take("lines", "of"):
            return ("linesof", self.coll())
        if (self.peek()[0] == "word" and self.peek(1) == ("word", "in")
                and self.peek(2)[1] in self.enums):
            nm = self.name()
            self.i += 1
            states = [self.name()]
            while self.peek() == ("sym", ",") and self.peek(1)[1] in self.enums:
                self.i += 1
                states.append(self.name())
            return ("ents", nm, states)
        return ("pathcoll", self.path())


def walk(e):
    """식의 모든 노드를 순회한다."""
    if isinstance(e, tuple):
        yield e
        for x in e[1:]:
            yield from walk(x)
    elif isinstance(e, list):
        for x in e:
            yield from walk(x)


def flip_nth(e, n, counter=None):
    """n번째 부등호의 엄격성을 뒤집은 새 식을 돌려준다."""
    counter = counter if counter is not None else [0]
    if isinstance(e, list):
        return [flip_nth(x, n, counter) for x in e]
    if not isinstance(e, tuple):
        return e
    if e[0] == "cmp" and e[1] in FLIP:
        mine = counter[0]
        counter[0] += 1
        rest = tuple(flip_nth(x, n, counter) for x in e[2:])
        return ("cmp", FLIP[e[1]] if mine == n else e[1]) + rest
    return (e[0],) + tuple(flip_nth(x, n, counter) for x in e[1:])


def ev(e, env, v):
    k = e[0]
    if k == "num":
        return e[1]
    if k == "var":
        n = e[1]
        if n in env:
            return env[n]
        if n in v.m.world.orders:
            return ("order", n)
        if n in v.m.enums or any(n in d for d in v.m.world.ents.values()):
            return n
        raise GoetheError(f"알 수 없는 이름: {n}", code="unknown-name")
    if k == "field":
        return v.m.field(v.st, ev(e[1], env, v), e[2])
    if k == "bin":
        a, b = ev(e[2], env, v), ev(e[3], env, v)
        if e[1] == "+":
            return a + b
        if a - b < 0:
            raise WDViolation(f"뺄셈 결과가 음수입니다 ({a} - {b})")
        return a - b
    if k == "cmp":
        a, b = ev(e[2], env, v), ev(e[3], env, v)
        op = e[1]
        if op == "equals":
            return a == b
        return {"at least": a >= b, "at most": a <= b, "more than": a > b, "less than": a < b}[op]
    if k == "oneof":
        return ev(e[1], env, v) in e[2]
    if k == "not":
        return not ev(e[1], env, v)
    if k == "and":
        return ev(e[1], env, v) and ev(e[2], env, v)
    if k in ("forall", "forsome"):
        items = v.m.coll(v.st, e[2], env, v)
        f = all if k == "forall" else any
        return f(ev(e[3], {**env, e[1]: x}, v) for x in items)
    if k == "count":
        return v.m.count(v.st, e[1], ev(e[2], env, v)[1])
    if k == "sum":
        total = 0
        for x in v.m.coll(v.st, e[3], env, v):
            env2 = {**env, e[2]: x}
            if e[4] is None or ev(e[4], env2, v):
                total += ev(e[1], env2, v)
        return total
    if k == "stockof":
        return ("order" if e[2] == v.m.subj else e[2], ev(e[1], env, v))
    if k == "call":
        d = v.m.vocab.defines.get(e[1])
        if d is None:
            raise GoetheError(f"어휘에 없는 정의: {e[1]}", code="unknown-define")
        args = [ev(a, env, v) for a in e[2]]
        return ev(d["expr"], dict(zip(d["params"], args)), v)
    raise GoetheError(f"평가할 수 없는 노드: {k}", code="bad-node")


# ───────────────────────── 파일 읽기 ─────────────────────────

SECTIONS = ["assumes", "observes", "lifecycle", "always", "within",
            "policy", "delegated", "outside", "examples"]
REQUIRED_SECTIONS = SECTIONS[:8]


def read_lines(path):
    out = []
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            ln = raw.rstrip("\n")
            i = ln.find("--")
            if i >= 0:
                ln = ln[:i]
            out.append(ln.rstrip())
    return out


class Vocab:
    def __init__(self):
        self.name, self.enums, self.states = None, set(), []
        self.defines, self.events, self.path = {}, {}, None
        self.entities, self.state_fields = {}, {}
        self.subject, self.state_field = "Order", "state"


class Feature:
    pass


class World:
    def __init__(self):
        self.name, self.stocks, self.orders, self.ents = None, {}, {}, {}


def parse_world(path, vocab):
    w = World()
    kinds = {e.lower() for e in vocab.entities}
    for no, ln in enumerate(read_lines(path), 1):
        s = ln.strip()
        if not s:
            continue
        if s.startswith("world"):
            w.name = s.split()[1]
            continue
        m = re.match(r"(\w+) (\w+):\s*(.*)$", s)
        if not m or m.group(1) not in kinds:
            raise GoetheError(f"세계 파일을 해석하지 못했습니다: {s}", no, code="world-syntax")
        rec = {"fields": {}, "lines": []}
        for item in [x.strip() for x in m.group(3).split(",") if x.strip()]:
            ml, mf = re.match(r"(\w+) x (\d+)$", item), re.match(r"(\w+) (\w+)$", item)
            if ml:
                rec["lines"].append((ml.group(1), int(ml.group(2))))
            elif mf:
                rec["fields"][mf.group(1)] = int(mf.group(2)) if mf.group(2).isdigit() else mf.group(2)
            else:
                raise GoetheError(f"세계 파일을 해석하지 못했습니다: {s}", no, code="world-syntax")
        w.ents.setdefault(m.group(1), {})[m.group(2)] = rec
    w.orders = {i: r["lines"] for i, r in w.ents.get(vocab.subject.lower(), {}).items()}
    w.stocks = {i: r["fields"].get("on_hand", 0) for i, r in w.ents.get("stock", {}).items()}
    return w


def parse_vocab(path):
    v = Vocab()
    v.path = path
    blocks, cur = [], None
    for ln in read_lines(path):
        if not ln.strip():
            continue
        if not ln[0].isspace():
            cur = [ln.strip()]
            blocks.append(cur)
        elif cur is not None:
            cur.append(ln.strip())
    raw_defs, raw_events = [], []
    for b in blocks:
        head = b[0]
        if head.startswith("vocabulary"):
            v.name = head.split()[1]
        elif head.startswith("entity"):
            ent = head.split()[1]
            v.entities[ent] = {}
            for f in b[1:]:
                nm, _, ty = f.partition(":")
                ty = ty.strip()
                v.entities[ent][nm.strip()] = ty
                if ty.startswith("one of"):
                    vals = [x.strip() for x in ty[len("one of"):].split(",")]
                    v.enums.update(vals)
                    v.state_fields[(ent, nm.strip())] = vals
        elif head.startswith("define"):
            m = re.match(r"define\s+(\w+)\(([\w, ]*)\)", head)
            body, since, in_body = [], None, False
            for l in b[1:]:
                if l.startswith("since"):
                    since, in_body = l.split(None, 1)[1].strip(), False
                elif l.startswith("is "):
                    body.append(l[3:])
                    in_body = True
                elif in_body:
                    body.append(l)
            params = [p.strip() for p in m.group(2).split(",") if p.strip()]
            raw_defs.append((m.group(1), params, " ".join(body), since))
        elif head.startswith("event"):
            m = re.match(r"event\s+(\w+)", head)
            eff = None
            for l in b[1:]:
                if l.startswith("effect:"):
                    eff = l[len("effect:"):].strip()
            raw_events.append((m.group(1), eff))
    for nm, params, text, since in raw_defs:
        p = Parser(text, v.enums)
        e = p.bool()
        p.done()
        has_sub = any(n[0] == "bin" and n[1] == "-" for n in walk(e))
        v.defines[nm] = {"params": params, "expr": e, "since": since, "text": text, "has_sub": has_sub}
    for nm, eff in raw_events:
        d = {"effect": None}
        if eff:
            m = re.match(r"stock of ([\w.]+) reserved (increases|decreases) by (.+)$", eff)
            if not m:
                raise GoetheError(f"효과를 해석하지 못했습니다: {eff}", code="effect-syntax")
            d["effect"] = (Parser(m.group(1), v.enums).path(),
                           1 if m.group(2) == "increases" else -1,
                           Parser(m.group(3), v.enums).arith())
        v.events[nm] = d
    return v


def parse_stmts(lines):
    stmts, cur = [], None
    for s in lines:
        no = getattr(s, "no", None)
        m = re.match(r"^([A-Z]\d+)\s+(.*)$", s)
        if m:
            cur = {"id": m.group(1), "text": m.group(2).strip(), "clauses": {},
                   "line": no, "end_line": no, "clause_lines": {}}
            stmts.append(cur)
            continue
        if s == "none":
            continue
        if cur is None:
            raise GoetheError(f"문장 번호 없이 시작한 줄: {s}", no, code="no-statement-id")
        cur["end_line"] = no
        mc = re.match(r"^(if broken|requires|given|expect|since)\b\s*:?\s*(.*)$", s)
        if mc:
            cur["clauses"][mc.group(1)] = mc.group(2).strip()
            cur["clause_lines"][mc.group(1)] = no
        else:
            cur["text"] += " " + s
    return stmts


def parse_expr(text, enums, line=None):
    p = Parser(text, enums)
    try:
        e = p.bool()
        p.done()
    except GoetheError as err:
        err.line = line
        raise
    return e


def req_set(clause):
    return {x.strip() for x in clause.split(",") if x.strip()} if clause else set()


def parse_constraint(cid, text, broken, line=None):
    m = re.match(r"^([\w, ]+?):\s*only after (\w+), at most (\d+) in total$", text)
    if not m:
        raise GoetheError(f"{cid}: 가정의 형식을 해석하지 못했습니다: {text!r}", line, code="assumption-form")
    emits = []
    if broken:
        emits = [x.split()[1] for x in broken.split(",") if x.strip().startswith("emit")]
    return {"id": cid, "text": text, "events": [x.strip() for x in m.group(1).split(",")],
            "after": m.group(2), "max": int(m.group(3)), "broken": broken, "broken_emits": emits,
            "line": line}


def parse_feature(path, enums):
    try:
        return parse_feature_lines(path, enums)
    except GoetheError as e:
        e.path = e.path or path
        raise


def parse_feature_lines(path, enums):
    f = Feature()
    f.path, f.name, f.uses, f.approval = path, None, None, "unapproved"
    f.present, headers, sec = [], {}, None
    f.section_lines = {}
    buf = {s: [] for s in SECTIONS}
    for no, ln in enumerate(read_lines(path), 1):
        if not ln.strip():
            continue
        if not ln[0].isspace():
            w = ln.split()[0]
            if w == "feature":
                m = re.match(r"feature\s+(\w+)\s+uses\s+(\w+)", ln)
                f.name, f.uses = m.group(1), m.group(2)
            elif w.rstrip(":") in ("approved", "unapproved"):
                f.approval = ln.strip()
            elif w in SECTIONS:
                sec = w
                f.present.append(w)
                headers[w] = ln.strip()
                f.section_lines[w] = no
            else:
                raise GoetheError(f"알 수 없는 절: {ln.strip()}", no, code="unknown-section")
        else:
            if sec is None:
                raise GoetheError(f"절 밖에 있는 줄: {ln.strip()}", no, code="outside-section")
            buf[sec].append(numbered(ln.strip(), no))

    # assumes
    f.assumptions = []
    for s in parse_stmts(buf["assumes"]):
        opaque = s["text"].startswith("opaque:")
        broken = s["clauses"].get("if broken")
        f.assumptions.append({
            "id": s["id"], "text": s["text"], "opaque": opaque, "broken": broken,
            "constraint": None if opaque else parse_constraint(s["id"], s["text"], broken, s["line"]),
            "requires": req_set(s["clauses"].get("requires")), "line": s["line"]})

    # observes
    f.received, f.emitted, f.observed_state, f.timers = [], [], [], []
    for l in buf["observes"]:
        if l.startswith("timer"):
            m = re.match(r"timer\s+(\w+)\s*:\s*(.*)$", l)
            body, _, br = m.group(2).partition("; if broken:")
            f.timers.append(parse_constraint(m.group(1), body.strip(), br.strip() or None, l.no))
        else:
            key, _, val = l.partition(":")
            vals = [x.strip() for x in val.split(",") if x.strip()]
            if key.strip() == "received":
                f.received = vals
            elif key.strip() == "emitted":
                f.emitted = vals
            elif key.strip() == "state":
                f.observed_state = vals

    # lifecycle
    m = re.search(r"resting:\s*(.*)$", headers.get("lifecycle", ""))
    f.resting = [x.strip() for x in m.group(1).split(",")] if m else []
    m = re.match(r"lifecycle\s+(\w+)\.(\w+)", headers.get("lifecycle", ""))
    f.subject = (m.group(1), m.group(2)) if m else ("Order", "state")
    f.rows, f.lifecycle_requires = [], set()
    for l in buf["lifecycle"]:
        if l.startswith("requires"):
            f.lifecycle_requires = req_set(l[len("requires"):])
            continue
        if not l.startswith("|"):
            raise GoetheError(f"lifecycle 안의 알 수 없는 줄: {l}", l.no, code="lifecycle-line")
        cells = [c.strip() for c in l.strip().strip("|").split("|")]
        if cells[0] == "#":
            continue
        row = {"id": cells[0], "in": [x.strip() for x in cells[1].split(",")],
               "on": [x.strip() for x in cells[2].split(",")],
               "guard": None, "guard_text": "always", "next": None, "emits": [],
               "since": [], "handler": None, "line": l.no}
        if len(cells) == 6:
            row["kind"] = "transition"
            row["guard_text"] = cells[3]
            if cells[3] != "always":
                row["guard"] = parse_expr(cells[3], enums, l.no)
            row["next"] = cells[4]
            if cells[5] != "nothing":
                for item in cells[5].split(","):
                    item = item.strip()
                    per = item.endswith(" per line")
                    row["emits"].append((item[:-len(" per line")].strip() if per else item, per))
        elif len(cells) == 4:
            out = cells[3]
            if out == "ignored":
                row["kind"] = "ignored"
            elif out.startswith("impossible since"):
                row["kind"] = "impossible"
                row["since"] = [x.strip() for x in out[len("impossible since"):].split(",")]
            elif out.startswith("handled by"):
                row["kind"] = "handled"
                row["handler"] = out[len("handled by"):].strip()
            else:
                raise GoetheError(f"lifecycle #{cells[0]}: 알 수 없는 결과 {out!r}", l.no, code="unknown-ending")
        else:
            raise GoetheError(f"lifecycle #{cells[0]}: 칸 수가 맞지 않습니다 ({len(cells)})", l.no, code="cell-count")
        f.rows.append(row)

    # always
    f.invariants = []
    for s in parse_stmts(buf["always"]):
        f.invariants.append({"id": s["id"], "text": s["text"],
                             "expr": parse_expr(s["text"], enums, s["line"]),
                             "given": s["clauses"].get("given"),
                             "requires": req_set(s["clauses"].get("requires")), "line": s["line"]})

    # within
    f.within = []
    for s in parse_stmts(buf["within"]):
        m = re.match(r"within (\d+) seconds of (\w+)\((\w+)\):\s*(.*)$", s["text"])
        if not m:
            raise GoetheError(f"{s['id']}: within 문장을 해석하지 못했습니다", s["line"], code="within-form")
        f.within.append({"id": s["id"], "text": s["text"], "seconds": int(m.group(1)),
                         "event": m.group(2), "var": m.group(3),
                         "expr": parse_expr(m.group(4), enums, s["line"]),
                         "requires": req_set(s["clauses"].get("requires")), "line": s["line"]})

    f.policy_none = all(l == "none" for l in buf["policy"])
    if not f.policy_none:
        raise GoetheError("policy 결정표는 아직 지원하지 않습니다. 지금은 none 이라고만 적을 수 있습니다.",
                          f.section_lines.get("policy"), code="policy-unsupported")
    f.delegated = parse_stmts(buf["delegated"])
    f.outside = parse_stmts(buf["outside"])

    # examples
    f.examples = []
    for s in parse_stmts(buf["examples"]):
        if not s["text"].startswith("trace:") or "expect" not in s["clauses"]:
            raise GoetheError(f"{s['id']}: 예시에는 trace 와 expect 가 필요합니다", s["line"], code="example-form")
        f.examples.append({"id": s["id"], "trace": re.findall(r"(\w+)\((\w+)\)", s["text"]),
                           "expect": parse_expr(s["clauses"]["expect"], enums, s["clause_lines"]["expect"]),
                           "expect_text": s["clauses"]["expect"], "line": s["line"]})
    return f


def source_map(feat):
    """절 이름, 행 번호, 문장 번호 → 기능 파일의 줄 번호."""
    sm = {"sections": dict(feat.section_lines), "rows": {r["id"]: r["line"] for r in feat.rows},
          "statements": {}}
    for group in (feat.assumptions, feat.timers, feat.invariants, feat.within,
                  feat.delegated, feat.outside, feat.examples):
        for s in group:
            sm["statements"][s["id"]] = s["line"]
    return sm


def ref_line(feat, ref):
    """문제가 가리키는 자리 → 기능 파일의 줄 번호. 기능 파일 안의 자리가 아니면 None."""
    kind, ident = ref
    sm = source_map(feat)
    if kind == "row":
        return sm["rows"].get(ident)
    if kind == "statement":
        return sm["statements"].get(ident)
    if kind in ("cell", "observes"):
        ident = "lifecycle" if kind == "cell" else "observes"
    return sm["sections"].get(ident)


def find_vocab(feature_path, name):
    d = os.path.dirname(os.path.abspath(feature_path))
    for fn in sorted(os.listdir(d)):
        if fn.endswith(".goethe"):
            with open(os.path.join(d, fn), encoding="utf-8") as fh:
                first = fh.readline().split()
            if first[:2] == ["vocabulary", name]:
                return os.path.join(d, fn)
    raise GoetheError(f"어휘 {name} 을(를) 찾지 못했습니다", code="vocabulary-not-found")


def in_file(role, fn, *a):
    """해석 오류에 그것이 난 파일의 구실(feature, vocabulary, world)을 붙인다."""
    try:
        return fn(*a)
    except GoetheError as e:
        e.path = e.path or role
        raise


def load(feature_path, world_path=None):
    with open(feature_path, encoding="utf-8") as fh:
        m = re.search(r"uses\s+(\w+)", fh.readline())
    vocab = in_file("vocabulary", parse_vocab, find_vocab(feature_path, m.group(1)))
    feat = in_file("feature", parse_feature, feature_path, vocab.enums)
    if feat.subject not in vocab.state_fields:
        raise GoetheError(f"lifecycle 의 대상 {'.'.join(feat.subject)} 이(가) 어휘에 없습니다", code="unknown-subject")
    vocab.subject, vocab.state_field = feat.subject
    vocab.states = vocab.state_fields[feat.subject]
    if world_path is None:
        world_path = os.path.join(os.path.dirname(os.path.abspath(feature_path)), "small.world")
    world = in_file("world", parse_world, world_path, vocab)
    world.path = world_path
    return vocab, feat, world


def spec_hash(*paths):
    h = hashlib.sha256()
    for p in paths:
        for ln in read_lines(p):
            norm = " ".join(ln.split())
            if norm:
                h.update(norm.encode("utf-8") + b"\n")
    return h.hexdigest()[:12]


# ───────────────────────── 모델: 진술의 실행 의미 ─────────────────────────

Res = namedtuple("Res", "st em row kind info")


class View:
    def __init__(self, model, st):
        self.m, self.st = model, st


class Model:
    CAP = 3  # 사건 횟수는 여기서 포화시킨다. 탐색을 유한하게 유지하기 위한 프로토타입의 제한.

    def __init__(self, vocab, feat, world, extra_tracked=()):
        self.vocab, self.f, self.world, self.enums = vocab, feat, world, vocab.enums
        self.order_ids, self.skus = list(world.orders), list(world.stocks)
        self.subj = vocab.subject.lower()
        self.plurals = {e.lower() + "s": e.lower() for e in vocab.entities}
        self.oidx = {o: i for i, o in enumerate(self.order_ids)}
        self.sidx = {s: i for i, s in enumerate(self.skus)}
        self.constraints = [a["constraint"] for a in feat.assumptions if a["constraint"]] + feat.timers
        tracked = set(extra_tracked)
        for c in self.constraints:
            tracked.update(c["events"])
            tracked.add(c["after"])
        exprs = [i["expr"] for i in feat.invariants] + [w["expr"] for w in feat.within]
        exprs += [e["expect"] for e in feat.examples]
        for e in exprs:
            tracked.update(n[1] for n in walk(e) if n[0] == "count")
        tracked.update(w["event"] for w in feat.within)
        self.tracked = sorted(tracked)
        self.cidx = {(e, o): i for i, (e, o) in
                     enumerate((e, o) for e in self.tracked for o in self.order_ids)}
        self.constraint_for = {e: c for c in self.constraints for e in c["events"]}
        self.rows = {}
        for r in feat.rows:
            for s in r["in"]:
                for e in r["on"]:
                    self.rows.setdefault((s, e), []).append(r)

    def initial(self):
        return (tuple(self.vocab.states[0] for _ in self.order_ids),
                tuple(0 for _ in self.skus), tuple(0 for _ in self.cidx))

    def ostate(self, st, o):
        return st[0][self.oidx[o]]

    def reserved(self, st, sku):
        return st[1][self.sidx[sku]]

    def count(self, st, evn, o):
        i = self.cidx.get((evn, o))
        if i is None:
            raise GoetheError(f"횟수를 추적하지 않는 사건: {evn}", code="untracked-count")
        return st[2][i]

    def observe(self, st):
        return ({o: self.ostate(st, o) for o in self.order_ids},
                {s: self.reserved(st, s) for s in self.skus})

    def field(self, st, val, name):
        kind = val[0] if isinstance(val, tuple) else None
        if kind == "order":
            if name == self.vocab.state_field:
                return self.ostate(st, val[1])
            if name == "lines":
                return [("line", val[1], i) for i in range(len(self.world.orders[val[1]]))]
        if kind == "line":
            sku, qty = self.world.orders[val[1]][val[2]]
            if name == "sku":
                return sku
            if name == "quantity":
                return qty
        if kind == "stock":
            if name == "sku":
                return val[1]
            if name == "on_hand":
                return self.world.stocks[val[1]]
            if name == "reserved":
                return self.reserved(st, val[1])
        rec = self.world.ents.get(self.subj if kind == "order" else kind, {}).get(val[1]) if kind else None
        if rec is not None and name in rec["fields"]:
            return rec["fields"][name]
        if rec is not None and name == "id":
            return val[1]
        raise GoetheError(f"알 수 없는 필드: {name}", code="unknown-field")

    def coll(self, st, c, env, v):
        if c[0] == "ents":
            if self.plurals.get(c[1]) != self.subj:
                raise GoetheError(f"상태로 고를 수 없는 모음: {c[1]}", code="bad-collection")
            return [("order", o) for o in self.order_ids if self.ostate(st, o) in c[2]]
        if c[0] == "linesof":
            return [ln for o in self.coll(st, c[1], env, v) for ln in self.field(st, o, "lines")]
        if c[1][0] == "var" and c[1][1] not in env and c[1][1] in self.plurals:
            kind = self.plurals[c[1][1]]
            if kind == self.subj:
                return [("order", o) for o in self.order_ids]
            return [(kind, i) for i in self.world.ents.get(kind, {})]
        return ev(c[1], env, v)

    def entities_for(self, param):
        if param == self.subj:
            return [("order", o) for o in self.order_ids]
        return [(param, i) for i in self.world.ents.get(param, {})]

    def constraint_ok(self, st, c, o):
        return (self.count(st, c["after"], o) >= 1
                and sum(self.count(st, e, o) for e in c["events"]) < c["max"])

    def step(self, st, evn, o):
        os_, rs, cs = list(st[0]), list(st[1]), list(st[2])

        def bump(e):
            i = self.cidx.get((e, o))
            if i is not None:
                cs[i] = min(self.CAP, cs[i] + 1)

        c = self.constraint_for.get(evn)
        if c and not self.constraint_ok(st, c, o):
            em = [(a, o) for a in c["broken_emits"]]
            for a, _ in em:
                bump(a)
            return Res((st[0], st[1], tuple(cs)), em, None, "broken", c["id"])
        cur = os_[self.oidx[o]]
        rows = self.rows.get((cur, evn), [])
        if not rows:
            return Res(st, [], None, "no-row", (cur, evn))
        special = [r for r in rows if r["kind"] != "transition"]
        if special:
            r = special[0]
            if r["kind"] == "ignored":
                bump(evn)
                return Res((st[0], st[1], tuple(cs)), [], r["id"], "ignored", None)
            return Res(st, [], r["id"], r["kind"], r.get("handler"))
        v, env = View(self, st), {self.subj: ("order", o)}
        hit = [r for r in rows if r["guard"] is None or ev(r["guard"], env, v)]
        if len(hit) != 1:
            return Res(st, [], None, "guard-error", [r["id"] for r in hit])
        r = hit[0]
        bump(evn)
        os_[self.oidx[o]] = r["next"]
        em = []
        for name, per in r["emits"]:
            lines = self.field(st, ("order", o), "lines") if per else [None]
            for ln in lines:
                env2 = dict(env)
                if ln is not None:
                    env2["line"] = ln
                    em.append((name, o, self.field(st, ln, "sku"), self.field(st, ln, "quantity")))
                else:
                    em.append((name, o))
                bump(name)
                eff = self.vocab.events.get(name, {}).get("effect")
                if eff:
                    sku = ev(eff[0], env2, v)
                    i = self.sidx[sku]
                    rs[i] += eff[1] * ev(eff[2], env2, v)
                    if rs[i] < 0:
                        raise WDViolation(f"Stock({sku}).reserved 가 음수가 됩니다")
        return Res((tuple(os_), tuple(rs), tuple(cs)), em, r["id"], "transition", None)


def fmt_ev(e):
    return f"{e[0]}({e[1]})"


def fmt_em(t):
    return f"{t[0]}({', '.join(str(x) for x in t[1:])})"


def fmt_ems(em):
    return ", ".join(sorted(fmt_em(x) for x in em)) or "nothing"


def fmt_trace(tr):
    return " → ".join(fmt_ev(e) for e in tr) if tr else "(시작 상태)"


def describe(m, pre, r, o):
    if r.kind == "broken":
        return f"가정 {r.info} 위반으로 처리: 사건을 버리고 emits {fmt_ems(r.em)}"
    if r.kind == "ignored":
        return f"무시  (lifecycle #{r.row})"
    if r.kind == "transition":
        return (f"{o}: {m.ostate(pre, o)} → {m.ostate(r.st, o)}, emits {fmt_ems(r.em)}"
                f"  (lifecycle #{r.row})")
    if r.kind == "handled":
        return f"{r.info} 기능이 처리  (lifecycle #{r.row})"
    if r.kind == "impossible":
        return f"일어날 수 없다고 진술한 칸  (lifecycle #{r.row})"
    if r.kind == "wd":
        return f"잘 정의되지 않음: {r.info}"
    return f"{r.kind} {r.info}"


def safe_step(m, st, evn, o):
    try:
        return m.step(st, evn, o)
    except WDViolation as w:
        return Res(st, [], None, "wd", str(w))


# ───────────────────────── 닫힘 검사 (정적) ─────────────────────────

def closure(feat, vocab):
    problems = []
    for s in REQUIRED_SECTIONS:
        if s not in feat.present:
            problems.append(problem("missing-section", f"절 '{s}' 이(가) 없습니다. 내용이 없으면 none 이라고 적어야 합니다.",
                                    "missing-section", s))
    ids = ({a["id"] for a in feat.assumptions} | {t["id"] for t in feat.timers}
           | {i["id"] for i in feat.invariants} | {w["id"] for w in feat.within})
    by_cell = {}
    for r in feat.rows:
        for s in r["in"]:
            if s not in vocab.states:
                problems.append(problem("unknown-state", f"lifecycle #{r['id']}: 어휘에 없는 상태 {s}", "row", r["id"]))
            for e in r["on"]:
                if e not in feat.received:
                    problems.append(problem("unknown-received", f"lifecycle #{r['id']}: observes 에 없는 수신 사건 {e}",
                                            "row", r["id"]))
                by_cell.setdefault((s, e), []).append(r)
        for name, _ in r["emits"]:
            if name not in feat.emitted:
                problems.append(problem("unknown-emitted", f"lifecycle #{r['id']}: observes 에 없는 송신 사건 {name}",
                                        "row", r["id"]))
        for ref in r["since"]:
            if ref not in ids:
                problems.append(problem("unknown-basis", f"lifecycle #{r['id']}: 근거 {ref} 이(가) 이 기능에 없습니다",
                                        "row", r["id"]))
    for s in vocab.states:
        for e in feat.received:
            rows = by_cell.get((s, e), [])
            if not rows:
                problems.append(problem("empty-cell", f"빈칸: 상태 {s} 에서 사건 {e} 에 대한 행이 없습니다", "cell", [s, e]))
                continue
            trans = [r for r in rows if r["kind"] == "transition"]
            if len(trans) != len(rows) and len(rows) > 1:
                problems.append(problem("overlap", f"겹침: {s} × {e} 에 행이 여럿입니다 "
                                        f"(#{', #'.join(r['id'] for r in rows)})", "row", rows[0]["id"]))
            elif len(trans) > 1:
                gs = [r["guard"] for r in trans]
                complementary = (len(gs) == 2 and
                                 (gs[0] == ("not", gs[1]) or gs[1] == ("not", gs[0])))
                if not complementary:
                    problems.append(problem("guard-pair", f"조건 확인 필요: {s} × {e} 의 조건들이 서로 배타적이고 "
                                            f"전체를 덮는지 구문만으로는 알 수 없습니다", "row", trans[0]["id"]))
    used = {name for r in feat.rows for name, _ in r["emits"]}
    for c in [a["constraint"] for a in feat.assumptions if a["constraint"]] + feat.timers:
        used.update(c["broken_emits"])
    for a in feat.assumptions:
        if a["broken"]:
            used.update(x.split()[1] for x in a["broken"].split(",") if x.strip().startswith("emit"))
    for name in feat.emitted:
        if name not in used:
            problems.append(problem("unused-emitted", f"observes 의 송신 사건 {name} 을(를) 내보내는 행이 없습니다",
                                    "observes", name))
    for a in feat.assumptions:
        if not a["broken"]:
            problems.append(problem("no-if-broken", f"가정 {a['id']}: 깨졌을 때의 동작(if broken)이 없습니다",
                                    "statement", a["id"]))
    for t in feat.timers:
        if not t["broken"]:
            problems.append(problem("no-if-broken", f"타이머 {t['id']}: 깨졌을 때의 동작(if broken)이 없습니다",
                                    "statement", t["id"]))
    non_resting = [s for s in vocab.states if s not in feat.resting]
    if non_resting and not (feat.timers and feat.within):
        problems.append(problem("no-exit", f"머물 수 있다고 선언하지 않은 상태 {', '.join(non_resting)} 에 "
                                f"타이머와 within 문장이 없습니다", "lifecycle"))
    for nm, d in vocab.defines.items():
        if d["has_sub"]:
            if not d["since"]:
                problems.append(problem("sub-no-since", f"정의 {nm}: 뺄셈에 since 근거가 없습니다", "define", nm))
            else:
                fname, _, sid = d["since"].partition(".")
                if fname == feat.name and sid not in ids:
                    problems.append(problem("unknown-basis", f"정의 {nm}: 근거 {d['since']} 이(가) 없습니다", "define", nm))
    return problems


# ───────────────────────── 유한 범위 탐색 ─────────────────────────

MAX_STATES = 200000


def truncated_msg(limit):
    return (f"탐색이 상태 상한 {limit}개에 걸려 끝나지 않았습니다. "
            f"범위를 줄이거나 --max-states 를 늘려야 합니다")


def within_holds(model, w, st, o):
    try:
        return bool(ev(w["expr"], {w["var"]: ("order", o)}, View(model, st)))
    except WDViolation:
        return False


def explore(model, max_states=MAX_STATES):
    init = model.initial()
    parent, q, order = {init: None}, deque([init]), []
    rep = {"errors": {}, "reached": {}, "frontier": {}, "inv": {}, "wd": {},
           "edges": 0, "truncated": False, "max_states": max_states}

    def trace(st):
        out = []
        while parent[st] is not None:
            p, e, o = parent[st]
            out.append((e, o))
            st = p
        return out[::-1]

    while q:
        st = q.popleft()
        order.append(st)
        v = View(model, st)
        for inv in model.f.invariants:
            if inv["id"] in rep["inv"]:
                continue
            try:
                ok = ev(inv["expr"], {}, v)
            except WDViolation:
                ok = False
            if not ok:
                rep["inv"][inv["id"]] = trace(st)
        for nm, d in model.vocab.defines.items():
            if d["has_sub"] and nm not in rep["wd"]:
                for ent in model.entities_for(d["params"][0]):
                    try:
                        ev(d["expr"], {d["params"][0]: ent}, v)
                    except WDViolation as w:
                        rep["wd"][nm] = (str(w), trace(st))
                        break
        for o in model.order_ids:
            cur = model.ostate(st, o)
            if cur in model.f.resting or ("timer-exit", cur) in rep["errors"]:
                continue
            ok = False
            for t in model.f.timers:
                for tev in t["events"]:
                    if model.constraint_ok(st, t, o):
                        r = safe_step(model, st, tev, o)
                        if r.kind == "transition" and model.ostate(r.st, o) in model.f.resting:
                            ok = True
            if not ok:
                rep["errors"][("timer-exit", cur)] = (
                    f"상태 {cur} 에서 벗어나게 해 줄 타이머가 걸려 있지 않습니다 (주문 {o})", trace(st))
        # 기한의 조건. 모델에 시간이 없으므로 초 단위는 보지 못하고, 기점 사건이 일어난 뒤
        # 조건이 성립하지 않는 모든 상태에 그 조건을 성립시키는 타이머가 걸려 있는지만 본다.
        for w in model.f.within:
            if ("within", w["id"]) in rep["errors"]:
                continue
            for o in model.order_ids:
                if model.count(st, w["event"], o) < 1 or within_holds(model, w, st, o):
                    continue
                ok = False
                for t in model.f.timers:
                    for tev in t["events"]:
                        if model.constraint_ok(st, t, o):
                            r = safe_step(model, st, tev, o)
                            if r.kind == "transition" and within_holds(model, w, r.st, o):
                                ok = True
                if not ok:
                    rep["errors"][("within", w["id"])] = (
                        f"{w['event']}({o}) 뒤에 기한의 조건이 성립하지 않는데, 그것을 성립시킬 "
                        f"타이머가 걸려 있지 않습니다 ({o} 의 상태 {model.ostate(st, o)})", trace(st))
                    break
        for o in model.order_ids:
            for evn in model.f.received:
                c = model.constraint_for.get(evn)
                if c and not model.constraint_ok(st, c, o):
                    continue  # 가정 아래에서는 일어나지 않는 사건
                r = safe_step(model, st, evn, o)
                rep["edges"] += 1
                tr = trace(st) + [(evn, o)]
                if r.kind == "handled":
                    rep["frontier"].setdefault(r.row, r.info)
                    continue
                if r.kind == "impossible":
                    rep["errors"].setdefault(("impossible", r.row), (
                        f"lifecycle #{r.row} 은 impossible 이라고 했지만 도달할 수 있습니다", tr))
                    continue
                if r.kind == "no-row":
                    rep["errors"].setdefault(("no-row", r.info), (
                        f"빈칸에 도달: 상태 {r.info[0]} 에서 사건 {r.info[1]}", tr))
                    continue
                if r.kind == "guard-error":
                    rep["errors"].setdefault(("guard", model.ostate(st, o), evn), (
                        f"조건이 정확히 하나만 성립해야 하는데 {len(r.info)}개가 성립합니다", tr))
                    continue
                if r.kind == "wd":
                    rep["errors"].setdefault(("wd", r.info), (f"잘 정의되지 않음: {r.info}", tr))
                    continue
                if r.row and r.row not in rep["reached"]:
                    rep["reached"][r.row] = (tr, st, r, o)
                if r.st not in parent:
                    if len(parent) >= max_states:
                        rep["truncated"] = True
                        continue
                    parent[r.st] = (st, evn, o)
                    q.append(r.st)
    rep["order"], rep["trace"], rep["states"] = order, trace, len(order)
    return rep


def run_example(model, ex):
    st = model.initial()
    for evn, o in ex["trace"]:
        st = safe_step(model, st, evn, o).st
    try:
        return bool(ev(ex["expect"], {}, View(model, st)))
    except (WDViolation, GoetheError):
        return False


def exploration_problems(model, rep):
    """탐색에서 드러난 문제를 (문장, 설명, 시나리오) 목록으로 모은다."""
    out = []
    if rep["truncated"]:      # 끝내지 못한 탐색은 통과의 근거가 될 수 없다
        out.append(found("truncated", "탐색", truncated_msg(rep["max_states"]), None, "world"))
    for key, (msg, tr) in rep["errors"].items():
        if key[0] == "timer-exit":
            who, ref = ", ".join(w["id"] for w in model.f.within), ("lifecycle", key[1])
        elif key[0] == "within":
            who, ref = key[1], ("statement", key[1])
        else:
            who = "lifecycle"
            ref = (("row", key[1]) if key[0] == "impossible" else
                   ("cell", list(key[1])) if key[0] == "no-row" else ("lifecycle", None))
        code = {"impossible": "impossible-reached", "no-row": "empty-cell-reached",
                "wd": "negative-reached"}.get(key[0], key[0])
        out.append(found(code, who, msg, tr, *ref))
    for iid, tr in rep["inv"].items():
        out.append(found("invariant-broken", iid, "불변식이 깨집니다", tr, "statement", iid))
    for nm, (msg, tr) in rep["wd"].items():
        out.append(found("negative", f"define {nm}", msg, tr, "define", nm))
    live = [r for r in model.f.rows if r["kind"] in ("transition", "ignored")]
    for r in live:
        if r["id"] not in rep["reached"] and not rep["truncated"]:
            out.append(found("vacuous", f"lifecycle #{r['id']}", "공허함: 이 행에 도달하는 시나리오가 없습니다", None,
                             "row", r["id"]))
    return out


# ───────────────────────── 증거 장부 ─────────────────────────

def ledger_path(feature_path):
    return os.path.join(os.path.dirname(os.path.abspath(feature_path)), ".goethe-evidence.json")


def ledger_load(feature_path):
    p = ledger_path(feature_path)
    if os.path.exists(p):
        with open(p, encoding="utf-8") as fh:
            return json.load(fh)
    return {}


def file_hash(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()[:12]


def ledger_record(feature_path, feat_name, shash, kind, detail, stmt_ids, meta=None):
    led = ledger_load(feature_path)
    entry = led.get(feat_name)
    if not entry or entry.get("spec_hash") != shash:
        entry = {"spec_hash": shash, "items": {}}   # 진술이 바뀌면 이전 증거는 무효
    entry.update(meta or {})
    for sid in stmt_ids:
        entry["items"].setdefault(sid, {})[kind] = detail
    led[feat_name] = entry
    with open(ledger_path(feature_path), "w", encoding="utf-8") as fh:
        json.dump(led, fh, ensure_ascii=False, indent=2)


def hashes(feat, vocab, world):
    return spec_hash(feat.path, vocab.path, world.path)


# ───────────────────────── 명령: check ─────────────────────────

def outcome(m, pre, r, o):
    """한 걸음의 결과를 구조로. text 는 describe 가 만드는, 사람이 읽는 문장이다."""
    d = {"kind": r.kind, "order": o, "row": r.row, "emits": [list(x) for x in r.em],
         "info": r.info, "text": describe(m, pre, r, o)}
    if r.kind == "transition":
        d["from"], d["to"] = m.ostate(pre, o), m.ostate(r.st, o)
    return d


def failed(res, e):
    res["error"] = {"code": e.code, "kind": ERROR_KINDS.get(e.code, "syntax"),
                    "message": str(e), "line": e.line, "path": e.path}
    res["exit"] = 2
    return res


def print_error(res):
    print(f"오류: {res['error']['message']}")
    return 2


def located(feat, probs):
    return [{"code": p.code, "who": who, "message": msg, "trace": tr, "ref": p.ref,
             "line": ref_line(feat, p.ref)}
            for p in probs for who, msg, tr in [p]]


def run_check(args):
    vocab, feat, world = load(args.feature, args.world)
    res = {"command": "check", "exit": 1, "feature": feat.name, "vocabulary": vocab.name,
           "world": {"name": world.name, "orders": len(world.orders), "stocks": len(world.stocks)},
           "source": source_map(feat)}
    problems = closure(feat, vocab)
    res["closure"] = {"states": len(vocab.states), "received": len(feat.received),
                      "problems": [{"code": p.code, "message": str(p), "ref": p.ref, "line": ref_line(feat, p.ref)}
                                   for p in problems]}
    try:
        model = Model(vocab, feat, world)
        rep = explore(model, args.max_states)
        probs = exploration_problems(model, rep)
    except GoetheError as e:
        return failed(res, e)
    res["exploration"] = {
        "truncated": rep["truncated"], "states": rep["states"], "edges": rep["edges"],
        "invariants": len(feat.invariants), "within": len(feat.within),
        "problems": located(feat, probs),
        "frontier": [{"row": row, "handler": handler}
                     for row, handler in sorted(rep["frontier"].items(), key=lambda x: int(x[0]))]}
    res["rows"] = []
    for r in feat.rows:
        if r["id"] in rep["reached"]:
            tr, pre, got, o = rep["reached"][r["id"]]
            res["rows"].append({"row": r["id"], "line": r["line"], "trace": tr,
                                "outcome": outcome(model, pre, got, o)})
    res["examples"] = [{"id": ex["id"], "line": ex["line"], "ok": run_example(model, ex),
                        "trace": ex["trace"], "expect": ex["expect_text"]} for ex in feat.examples]
    if problems or probs or not all(ex["ok"] for ex in res["examples"]):
        return res
    ids = ["lifecycle"] + [i["id"] for i in feat.invariants] + [w["id"] for w in feat.within]
    res["exit"], res["evidence"] = 0, {"kind": "checked", "detail": f"checked up to {world.name}",
                                       "statements": ids}
    ledger_record(args.feature, feat.name, hashes(feat, vocab, world), "checked",
                  res["evidence"]["detail"], ids)
    return res


def print_check(res):
    w = res["world"]
    print(f"기능 {res['feature']}  (어휘 {res['vocabulary']}, 범위 {w['name']}: "
          f"주문 {w['orders']}개, 재고 {w['stocks']}종)\n")

    print("[1/4] 닫힘 검사")
    c = res["closure"]
    for p in c["problems"]:
        print(f"  오류  {p['message']}")
    if not c["problems"]:
        print(f"  통과  상태 {c['states']} × 수신 사건 {c['received']} = "
              f"{c['states'] * c['received']}칸이 모두 채워져 있습니다")

    print("\n[2/4] 유한 범위 탐색")
    if "exploration" not in res:
        return print_error(res)
    x = res["exploration"]
    if x["truncated"]:
        print(f"  상태 {x['states']}개, 전이 {x['edges']}개까지만 확인했습니다")
    else:
        print(f"  도달 가능한 상태 {x['states']}개, 전이 {x['edges']}개를 모두 확인했습니다")
    for p in x["problems"]:
        print(f"  오류  [{p['who']}] {p['message']}")
        if p["trace"] is not None:
            print(f"        시나리오: {fmt_trace(p['trace'])}")
    if not x["problems"]:
        print(f"  통과  불변식 {x['invariants']}개, 기한 {x['within']}개의 조건, impossible 주장, 타이머 탈출, "
              f"뺄셈의 근거가 모든 상태에서 성립합니다")
    for fr in x["frontier"]:
        print(f"  참고  lifecycle #{fr['row']} 은 {fr['handler']} 기능으로 넘겨서 이 탐색에서 따라가지 않았습니다")

    print("\n[3/4] 행별 시나리오 (그 행이 실제로 쓰이는 가장 짧은 경우)")
    for r in res["rows"]:
        print(f"  #{r['row']:<3}{fmt_trace(r['trace'])}")
        print(f"       ⇒ {r['outcome']['text']}")

    print("\n[4/4] 예시 (사람이 답한 판별 질문)")
    for ex in res["examples"]:
        print(f"  {'통과' if ex['ok'] else '충돌'}  {ex['id']}  {fmt_trace(ex['trace'])}  ⇒  {ex['expect']}")
    if not res["examples"]:
        print("  (없음)")

    if res["exit"]:
        print("\n결과: 실패. 위 오류를 해결해야 합니다.")
        return 1
    print(f"\n결과: 통과. '{res['evidence']['detail']}' 증거를 장부에 기록했습니다.")
    return 0


# ───────────────────────── 명령: test ─────────────────────────

def load_impl(path):
    path = os.path.abspath(path)
    sys.path.insert(0, os.path.dirname(path))
    spec = importlib.util.spec_from_file_location("goethe_impl_" + os.path.basename(path)[:-3], path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.Service


def world_dict(world):
    return {"stocks": dict(world.stocks), "orders": {o: list(l) for o, l in world.orders.items()},
            "entities": {k: {i: dict(r["fields"]) for i, r in d.items()} for k, d in world.ents.items()}}


def compare(model, r, got, obs):
    exp_os, exp_rs = model.observe(r.st)
    if Counter(r.em) != Counter(tuple(x) for x in got):
        return {"kind": "emits", "emits": [list(x) for x in got],
                "text": f"emits {fmt_ems([tuple(x) for x in got])}"}
    if obs["order_state"] != exp_os or obs["reserved"] != exp_rs:
        return {"kind": "state", "order_state": obs["order_state"], "reserved": obs["reserved"],
                "text": f"사건은 같지만 상태가 다릅니다: 주문 {obs['order_state']}, 예약 {obs['reserved']}"}
    return None


def run_test(args):
    vocab, feat, world = load(args.feature, args.world)
    model = Model(vocab, feat, world)
    rep = explore(model, args.max_states)
    res = {"command": "test", "exit": 1, "feature": feat.name, "spec_ok": True}
    if closure(feat, vocab) or exploration_problems(model, rep):
        res["spec_ok"] = False
        return res
    Service = load_impl(args.impl)
    res["impl"] = os.path.basename(args.impl)
    wd = world_dict(world)
    skip = ("handled", "impossible", "no-row", "guard-error", "wd")

    def fail(tr, pre, r, o, what):
        res["mismatch"] = {"trace": tr, "expected": outcome(model, pre, r, o), "actual": what}
        return res

    def compare_all():
        cases = 0
        for st in rep["order"]:                      # 너비 우선 순서라 처음 찾은 반례가 가장 짧다
            tr = rep["trace"](st)
            for o in model.order_ids:
                for evn in feat.received:            # 가정을 깨는 사건도 포함한다 (if broken 대조)
                    r = safe_step(model, st, evn, o)
                    if r.kind in skip:
                        continue
                    svc = Service(wd)
                    for e, oo in tr:
                        svc.handle(e, oo)
                    what = compare(model, r, svc.handle(evn, o), svc.observe())
                    cases += 1
                    if what:
                        return fail(tr + [(evn, o)], st, r, o, what)
        exhaustive = cases
        rng = random.Random(args.seed)
        for _ in range(args.walks):
            svc, st, tr = Service(wd), model.initial(), []
            for _ in range(args.length):
                o, evn = rng.choice(model.order_ids), rng.choice(feat.received)
                r = safe_step(model, st, evn, o)
                if r.kind in skip:
                    continue
                what = compare(model, r, svc.handle(evn, o), svc.observe())
                cases += 1
                if what:
                    return fail(tr + [(evn, o)], st, r, o, what)
                tr.append((evn, o))
                st = r.st
        res.update(states=rep["states"], exhaustive=exhaustive, random=cases - exhaustive,
                   cases=cases, walks=args.walks, length=args.length)
        return res

    try:
        compare_all()
    except GoetheError as e:
        return failed(res, e)
    if "mismatch" in res:
        return res
    ih = file_hash(args.impl)
    ids = ["lifecycle"] + [i["id"] for i in feat.invariants]
    rel = os.path.relpath(os.path.abspath(args.impl), os.path.dirname(ledger_path(args.feature)))
    detail = f"tested {res['cases']} cases, {os.path.basename(args.impl)}@{ih}"
    ledger_record(args.feature, feat.name, hashes(feat, vocab, world), "tested", detail, ids,
                  meta={"tested_impl": {"path": rel, "hash": ih}})
    res.update(exit=0, impl_hash=ih, evidence={"kind": "tested", "detail": detail, "statements": ids})
    return res


def print_test(res):
    if not res["spec_ok"]:
        print("진술 자체가 check 를 통과하지 못합니다. 먼저 check 를 실행해 고쳐야 합니다.")
        return 1
    print(f"구현 {res['impl']} 을(를) 기능 {res['feature']} 와(과) 대조\n")
    if "error" in res:
        return print_error(res)
    mm = res.get("mismatch")
    if mm:
        print(f"불일치 발견  (가장 짧은 반례, 사건 {len(mm['trace'])}개)")
        print(f"  시나리오          : {fmt_trace(mm['trace'])}")
        print(f"  진술이 요구하는 것: {mm['expected']['text']}")
        print(f"  구현이 한 것      : {mm['actual']['text']}")
        print("\n결과: 실패. 증거를 기록하지 않았습니다.")
        return 1
    print(f"  전수 대조  : 도달 가능한 상태 {res['states']}개 × 모든 사건 = {res['exhaustive']}건")
    print(f"  무작위 실행: {res['walks']}회 × 최대 {res['length']}걸음 = {res['random']}건")
    print(f"  위임 D1(예약 사건의 순서)은 순서를 무시하고 비교했습니다")
    print(f"\n결과: 통과. 'tested {res['cases']} cases' 증거를 구현 해시 {res['impl_hash']} 에 묶어 기록했습니다.")
    return 0


# ───────────────────────── 변이와 구별 ─────────────────────────

def mutants(vocab, feat):
    out = []
    for nm, d in vocab.defines.items():
        sites = [n for n in walk(d["expr"]) if n[0] == "cmp" and n[1] in FLIP]
        for i, site in enumerate(sites):
            v2 = copy.deepcopy(vocab)
            v2.path = vocab.path
            v2.defines[nm]["expr"] = flip_nth(d["expr"], i)
            out.append((f"정의 {nm} 의 '{site[1]}'", f"{site[1]} → {FLIP[site[1]]}", v2, feat,
                        {"kind": "define", "name": nm, "index": i, "from": site[1], "to": FLIP[site[1]]}))
    for ri, r in enumerate(feat.rows):
        for ei, (name, per) in enumerate(r["emits"]):
            f2 = copy.deepcopy(feat)
            del f2.rows[ri]["emits"][ei]
            out.append((f"lifecycle #{r['id']} 의 emits {name}", f"{name} 을(를) 내보내지 않음", vocab, f2,
                        {"kind": "row", "row": r["id"], "line": r["line"], "emit": name}))
    return out


def distinguish(m1, m2, collect_all=False, max_states=MAX_STATES):
    """두 모델의 동작이 갈리는 가장 짧은 시나리오를 찾는다."""
    start = (m1.initial(), m2.initial())
    parent, q, found = {start: None}, deque([start]), {}

    def trace(p):
        out = []
        while parent[p] is not None:
            pp, e, o = parent[p]
            out.append((e, o))
            p = pp
        return out[::-1]

    while q:
        pair = q.popleft()
        a, b = pair
        for o in m1.order_ids:
            for evn in m1.f.received:
                # 가정을 깨는 사건도 넣는다. if broken 의 동작과 가정 자체의 변경이 여기서 갈린다.
                r1, r2 = safe_step(m1, a, evn, o), safe_step(m2, b, evn, o)
                if r1.kind == "handled" and r2.kind == "handled":
                    continue
                same = (r1.kind == r2.kind and Counter(r1.em) == Counter(r2.em)
                        and m1.observe(r1.st) == m2.observe(r2.st))
                if not same:
                    hit = (trace(pair) + [(evn, o)], a, b, r1, r2, o)
                    if not collect_all:
                        return hit
                    which = tuple(r.info if r.kind == "broken" else None for r in (r1, r2))
                    found.setdefault((r1.row, r2.row, r1.kind, r2.kind, which), hit)
                    continue
                nxt = (r1.st, r2.st)
                if nxt not in parent:
                    if len(parent) >= max_states:   # 끝내지 못한 비교로 "차이 없음"이라 할 수 없다
                        raise GoetheError(truncated_msg(max_states), code="truncated")
                    parent[nxt] = (pair, evn, o)
                    q.append(nxt)
    return list(found.values()) if collect_all else None


def run_questions(args):
    vocab, feat, world = load(args.feature, args.world)
    base = Model(vocab, feat, world)
    tracked = base.tracked
    ms = mutants(vocab, feat)
    res = {"command": "questions", "exit": 0, "feature": feat.name, "mutants": len(ms)}
    auto, answered, open_q = [], [], []
    try:
        for n, (target, change, v2, f2, site) in enumerate(ms):
            q = {"target": target, "change": change, "site": site}
            if PROGRESS:
                PROGRESS({"command": "questions", "done": n, "total": len(ms), "target": target})
            m2 = Model(v2, f2, world, extra_tracked=tracked)
            rep2 = explore(m2, args.max_states)
            if rep2["truncated"]:
                raise GoetheError(truncated_msg(args.max_states), code="truncated")
            probs = exploration_problems(m2, rep2)
            if probs:
                who = sorted({p[0] for p in probs})
                stated = [w for w in who if not w.startswith("lifecycle")]   # 불변식과 기한을 먼저 보인다
                auto.append(dict(q, violates=stated or who))
                continue
            killers = [ex["id"] for ex in feat.examples if not run_example(m2, ex)]
            hit = distinguish(base, m2, max_states=args.max_states)
            if killers:
                answered.append(dict(q, examples=killers))
            elif hit:
                tr, a, b, r1, r2, o = hit
                open_q.append(dict(q, trace=tr, order=o, order_lines=world.orders[o],
                                   current=outcome(base, a, r1, o), mutant=outcome(m2, b, r2, o)))
            else:
                auto.append(dict(q, violates=["이 범위에서는 원본과 구별되지 않음"], equivalent=True))
    except GoetheError as e:
        return failed(res, e)
    res.update(excluded=auto, answered=answered, open=open_q)
    return res


def print_questions(res):
    print(f"기능 {res['feature']}: 진술을 한 군데씩 바꾼 변이 {res['mutants']}개를 만들었습니다.\n")
    if "error" in res:
        return print_error(res)
    print(f"진술 스스로 배제한 변이 {len(res['excluded'])}개  (사람에게 묻지 않습니다)")
    for q in res["excluded"]:
        print(f"  - {q['target']}: {q['change']}  ⇒  {', '.join(q['violates'])} 위반")
    print(f"\n이미 답한 변이 {len(res['answered'])}개  (examples 가 배제합니다)")
    for q in res["answered"]:
        print(f"  - {q['target']}: {q['change']}  ⇒  {', '.join(q['examples'])}")
    n_open = len(res["open"])
    print(f"\n사람이 답해야 하는 질문 {n_open}개")
    for n, q in enumerate(res["open"], 1):
        lines = ", ".join(f"{s} x {k}" for s, k in q["order_lines"])
        print(f"\n  질문 {n} / {n_open}     대상: {q['target']}")
        print(f"    시나리오 : {fmt_trace(q['trace'])}      [{q['order']} 의 주문 내용: {lines}]")
        print(f"    현재 진술: {q['current']['text']}")
        print(f"    변이     : {q['mutant']['text']}      ({q['change']})")
        print("    어느 쪽이 의도입니까?   [현재 진술]   [변이]   [둘 다 아님]")
    return 0


# ───────────────────────── 명령: diff ─────────────────────────

def stmt_index(feat):
    """문장 번호 → (본문, 요구 증거, 딸린 절). diff 가 보증의 변화를 비교하는 단위."""
    def norm(s):
        return " ".join(s.split()) if s else None

    idx = {"lifecycle": ("lifecycle", feat.lifecycle_requires, {})}
    for a in feat.assumptions:
        idx[a["id"]] = (norm(a["text"]), a["requires"], {"if broken": norm(a["broken"])})
    for t in feat.timers:
        idx[t["id"]] = (norm(t["text"]), set(), {"if broken": norm(t["broken"])})
    for i in feat.invariants:
        idx[i["id"]] = (norm(i["text"]), i["requires"], {"given": norm(i["given"])})
    for w in feat.within:
        idx[w["id"]] = (norm(w["text"]), w["requires"], {})
    for d in feat.delegated + feat.outside:
        idx[d["id"]] = (norm(d["text"]), set(), {})
    return idx


def guarantee_changes(old, new):
    """보증의 변화를 {종류, 문장 번호, 설명} 목록으로."""
    io, inw, out = stmt_index(old), stmt_index(new), []

    def add(kind, sid, msg):
        out.append({"kind": kind, "id": sid, "message": msg})

    for sid in sorted(set(io) | set(inw)):
        if sid not in inw:
            add("약화", sid, f"{sid} 이(가) 삭제되었습니다: {io[sid][0]}")
        elif sid not in io:
            add("추가", sid, f"{sid}: {inw[sid][0]}")
        else:
            lost, gained = io[sid][1] - inw[sid][1], inw[sid][1] - io[sid][1]
            if lost:
                add("약화", sid, f"{sid}: 요구 증거에서 {', '.join(sorted(lost))} 이(가) 빠졌습니다")
            if gained:
                add("강화", sid, f"{sid}: 요구 증거에 {', '.join(sorted(gained))} 이(가) 추가되었습니다")
            if io[sid][0] != inw[sid][0]:
                add("변경", sid, f"{sid}: 문장이 바뀌었습니다")
            for clause in sorted(set(io[sid][2]) | set(inw[sid][2])):
                before, after = io[sid][2].get(clause), inw[sid][2].get(clause)
                if before != after:
                    add("변경", sid, f"{sid}: {clause} 이(가) 바뀌었습니다: "
                                   f"{before or '(없음)'} → {after or '(없음)'}")
    return out


def run_diff(args):
    vocab, old, world = load(args.old, args.world)
    _, new, _ = load(args.new, args.world)
    m_old = Model(vocab, old, world)
    m_new = Model(vocab, new, world, extra_tracked=m_old.tracked)
    m_old = Model(vocab, old, world, extra_tracked=m_new.tracked)
    res = {"command": "diff", "exit": 1, "old": os.path.basename(args.old), "new": os.path.basename(args.new)}
    try:
        hits = distinguish(m_old, m_new, collect_all=True, max_states=args.max_states)
    except GoetheError as e:
        return failed(res, e)
    res["behaviour"] = [{"trace": tr, "order": o, "before": outcome(m_old, a, r1, o),
                         "after": outcome(m_new, b, r2, o)}
                        for tr, a, b, r1, r2, o in sorted(hits, key=lambda h: len(h[0]))]
    res["guarantees"] = guarantee_changes(old, new)
    res["changed"] = bool(res["behaviour"] or res["guarantees"])
    try:
        probs = closure(new, vocab)
        probs2 = exploration_problems(m_new, explore(m_new, args.max_states))
    except GoetheError as e:
        return failed(res, e)
    res["self_check"] = {"closure": [{"message": str(p), "ref": p.ref, "line": ref_line(new, p.ref)}
                                     for p in probs],
                         "exploration": located(new, probs2)}
    res["conflicts"] = [{"id": ex["id"], "trace": ex["trace"], "expect": ex["expect_text"]}
                        for ex in old.examples if not run_example(m_new, ex)]
    res["exit"] = 1 if (probs or probs2 or res["conflicts"]) else 0
    return res


def print_diff(res):
    print(f"의미 diff: {res['old']} → {res['new']}\n")

    print("동작의 차이")
    if "behaviour" not in res:
        return print_error(res)
    for h in res["behaviour"]:
        print(f"  시나리오: {fmt_trace(h['trace'])}")
        print(f"    이전: {h['before']['text']}")
        print(f"    이후: {h['after']['text']}")
    if not res["behaviour"]:
        print("  없음. 이 범위에서 두 진술은 같은 동작을 허용합니다.")

    print("\n보증의 변화")
    for g in res["guarantees"]:
        print(f"  {g['kind']}  {g['message']}")
    if not res["guarantees"]:
        print("  없음")

    print("\n새 진술의 자체 검사")
    if "self_check" not in res:
        return print_error(res)
    sc = res["self_check"]
    for p in sc["closure"]:
        print(f"  오류  {p['message']}")
    for p in sc["exploration"]:
        print(f"  오류  [{p['who']}] {p['message']}" + (f"   시나리오: {fmt_trace(p['trace'])}" if p["trace"] else ""))
    if not sc["closure"] and not sc["exploration"]:
        print("  통과")

    print("\n사람이 이전에 답한 예시와의 충돌")
    for ex in res["conflicts"]:
        print(f"  충돌  {ex['id']}  {fmt_trace(ex['trace'])}  ⇒  {ex['expect']}")
    if not res["conflicts"]:
        print("  없음")

    verdict = "동치" if not res["changed"] else "동작 또는 보증이 달라졌습니다"
    print(f"\n판정: {verdict}" + (" (사람의 재승인이 필요합니다)" if res["changed"] else ""))
    return res["exit"]


# ───────────────────────── 명령: monitor ─────────────────────────

def run_monitor(args):
    vocab, feat, world = load(args.feature, args.world)
    model = Model(vocab, feat, world)
    st, expected, last_in, findings = model.initial(), Counter(), None, []
    deadlines, t = [], 0
    n_in = n_out = 0
    exercised = set()   # 이 로그가 실제로 시험한 문장. 증거는 여기에 든 문장에만 기록한다.

    def find(kind, msg, line, statement=None):
        findings.append({"kind": kind, "message": msg, "line": line, "statement": statement})

    def flush():
        missing = +expected
        if missing:
            find("missing-output", f"t={last_in[0]}s {fmt_ev(last_in[1:3])}: 진술이 요구한 출력이 없습니다: "
                 f"{fmt_ems(list(missing.elements()))}", last_in[3])
        expected.clear()

    def check_deadlines(now, line, final=False):
        for d in list(deadlines):
            if now > d["due"] or (final and now >= d["due"]):
                env = {d["w"]["var"]: ("order", d["o"])}
                if not ev(d["w"]["expr"], env, View(model, st)):
                    find("deadline", f"기한 {d['w']['id']} 위반: {d['o']} 가 {d['start']}s 의 "
                         f"{d['w']['event']} 이후 {d['w']['seconds']}초 안에 조건을 만족하지 못했습니다 "
                         f"(t={d['due']}s 시점 상태 {model.ostate(st, d['o'])})", line, d["w"]["id"])
                exercised.add(d["w"]["id"])
                deadlines.remove(d)

    no = 0
    with open(args.log, encoding="utf-8") as fh:
        for no, line in enumerate(fh, 1):
            if not line.strip():
                continue
            rec = json.loads(line)
            t = rec["t"]
            check_deadlines(t, no)
            if rec["dir"] == "in":
                flush()
                n_in += 1
                evn, o = rec["event"], rec["order"]
                last_in = (t, evn, o, no)
                c = model.constraint_for.get(evn)
                if c:
                    exercised.add(c["id"])
                if c and not model.constraint_ok(st, c, o):
                    find("assumption-broken", f"t={t}s {fmt_ev((evn, o))}: 가정 {c['id']} 이(가) 깨진 것이 관측되었습니다",
                         no, c["id"])
                r = safe_step(model, st, evn, o)
                if r.kind == "handled":
                    continue
                st = r.st
                expected.update(r.em)
                for em in r.em:
                    for w in feat.within:
                        if em[0] == w["event"]:
                            deadlines.append({"w": w, "o": em[1], "start": t, "due": t + w["seconds"]})
            else:
                n_out += 1
                tup = tuple([rec["event"], rec["order"]] + ([rec["sku"], rec["qty"]] if "sku" in rec else []))
                if expected[tup] > 0:
                    expected[tup] -= 1
                else:
                    find("unexpected-output", f"t={t}s: 진술에 없는 출력 {fmt_em(tup)}", no)
    flush()
    check_deadlines(t, no, final=True)
    res = {"command": "monitor", "exit": 1, "feature": feat.name, "log": os.path.basename(args.log),
           "received": n_in, "emitted": n_out, "findings": findings, "undecided": len(deadlines)}
    if findings:
        return res
    ids = [a["id"] for a in feat.assumptions if a["constraint"]] + [w["id"] for w in feat.within]
    res.update(exit=0, seen=[i for i in ids if i in exercised], unseen=[i for i in ids if i not in exercised])
    if res["seen"]:
        ledger_record(args.feature, feat.name, hashes(feat, vocab, world), "monitored",
                      f"monitored, {os.path.basename(args.log)}", res["seen"])
    return res


def print_monitor(res):
    print(f"로그 {res['log']}: 수신 사건 {res['received']}개, 송신 사건 {res['emitted']}개를 "
          f"기능 {res['feature']} 와(과) 대조\n")
    for f_ in res["findings"]:
        print(f"  발견  {f_['message']}")
    if res["undecided"]:
        print(f"  참고  로그가 끝나서 판정하지 못한 기한 {res['undecided']}건")
    if res["findings"]:
        print("\n결과: 위반이 관측되었습니다.")
        return 1
    if not res["seen"]:
        print("  위반 없음. 다만 이 로그에는 감시 대상 문장을 시험하는 사건이 하나도 없습니다.")
        print("\n결과: 위반은 없지만 증거도 없습니다. 장부에 기록하지 않았습니다.")
        return 0
    print("  위반 없음. 동작이 진술과 일치하고, 가정과 기한이 지켜졌습니다.")
    for i in res["unseen"]:
        print(f"  참고  {i}: 이 로그에는 이 문장을 시험하는 사건이 없어 증거를 기록하지 않습니다")
    if res["unseen"]:
        print(f"\n결과: 통과. 'monitored' 증거를 {', '.join(res['seen'])} 에만 기록했습니다.")
    else:
        print("\n결과: 통과. 'monitored' 증거를 장부에 기록했습니다.")
    return 0


# ───────────────────────── 명령: audit ─────────────────────────

def run_audit(args):
    vocab, feat, world = load(args.feature, args.world)
    shash = hashes(feat, vocab, world)
    entry = ledger_load(args.feature).get(feat.name, {})
    stale = bool(entry) and entry.get("spec_hash") != shash
    items = {} if stale else entry.get("items", {})
    void = None   # tested 증거는 구현의 해시에도 묶인다. 구현이 바뀌었으면 무효다.
    if any("tested" in got for got in items.values()):
        impl = entry.get("tested_impl")
        if not impl:
            void = "어느 구현을 테스트했는지 장부에 기록이 없습니다"
        else:
            p = os.path.join(os.path.dirname(ledger_path(args.feature)), impl["path"])
            if not os.path.exists(p):
                void = f"구현 {impl['path']} 을(를) 찾을 수 없습니다"
            elif file_hash(p) != impl["hash"]:
                void = (f"구현 {impl['path']} 이(가) 테스트한 뒤에 바뀌었습니다 "
                        f"(기록 {impl['hash']}, 현재 {file_hash(p)})")
    if void:
        items = {sid: {k: d for k, d in got.items() if k != "tested"} for sid, got in items.items()}
    rows = [("lifecycle", feat.lifecycle_requires)]
    rows += [(a["id"], a["requires"]) for a in feat.assumptions]
    rows += [(i["id"], i["requires"]) for i in feat.invariants]
    rows += [(w["id"], w["requires"]) for w in feat.within]
    sm = source_map(feat)
    table = []
    for sid, req in rows:
        got = dict(items.get(sid, {}))
        if "assumed" in req:
            got["assumed"] = "assumed"
        table.append({"id": sid, "line": sm["statements"].get(sid, sm["sections"].get(sid)),
                      "requires": sorted(req), "ok": all(k in got for k in req), "evidence": got})
    unmet = sum(not r["ok"] for r in table)
    approved = feat.approval.startswith("approved")
    return {"command": "audit", "exit": 1 if (unmet or not approved) else 0, "feature": feat.name,
            "spec_hash": shash, "approval": feat.approval, "approved": approved, "stale": stale,
            "void": void, "rows": table, "unmet": unmet,
            "trust": {"assumptions": [a["id"] for a in feat.assumptions],
                      "opaque": [a["id"] for a in feat.assumptions if a["opaque"]],
                      "delegated": [d["id"] for d in feat.delegated],
                      "outside": [d["id"] for d in feat.outside],
                      "handed": [[r["id"], r["handler"]] for r in feat.rows if r["kind"] == "handled"],
                      "external": [[i["id"], i["given"]] for i in feat.invariants if i["given"]]}}


def print_audit(res):
    print(f"감사 보고: {res['feature']}   진술 해시 {res['spec_hash']}   {res['approval']}")
    if res["stale"]:
        print("  주의  장부의 증거는 다른 판의 진술에 대한 것이어서 모두 무효로 처리했습니다.")
    if res["void"]:
        print(f"  주의  tested 증거를 무효로 처리했습니다: {res['void']}.")
    print(f"\n  {'문장':<8}{'요구':<18}{'상태':<4}달성한 증거")
    for r in res["rows"]:
        shown = "; ".join(r["evidence"][k] for k in sorted(r["evidence"])) or "없음"
        print(f"  {r['id']:<10}{', '.join(r['requires']) or '-':<20}{'충족' if r['ok'] else '미달'}  [{shown}]")
    t = res["trust"]
    print("\n신뢰 목록")
    print(f"  가정 {len(t['assumptions'])}개: {', '.join(t['assumptions'])}"
          + (f"   (그중 기계가 확인할 수 없는 것: {', '.join(t['opaque'])})" if t["opaque"] else ""))
    print(f"  위임 {len(t['delegated'])}개: {', '.join(t['delegated'])}")
    print(f"  관할 밖 {len(t['outside'])}개: {', '.join(t['outside'])}")
    print(f"  다른 기능에 넘긴 칸 {len(t['handed'])}개: "
          + ", ".join(f"#{i} → {h}" for i, h in t["handed"]))
    print(f"  이 기능 밖의 문장에 기댄 것 {len(t['external'])}개 (확인하지 않음): "
          + ", ".join(f"{i} given {g}" for i, g in t["external"]))
    if not res["approved"]:
        print("\n  주의  승인되지 않은 진술입니다.")
    if res["exit"]:
        print(f"\n결과: 실패. 요구 증거 미달 {res['unmet']}건.")
        return 1
    print("\n결과: 통과. 모든 문장이 요구한 증거를 갖췄습니다.")
    return 0


COMMANDS = {}   # 이름 → (계산, 출력). 아래에서 채운다.


def arg_parser():
    ap = argparse.ArgumentParser(description="Goethe 프로토타입 검사기")
    ap.add_argument("--json", action="store_true", help="결과를 사람이 읽는 글 대신 JSON 으로 출력합니다")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("check", "questions", "audit"):
        p = sub.add_parser(name)
        p.add_argument("feature")
        p.add_argument("--world")
    p = sub.add_parser("test")
    p.add_argument("feature")
    p.add_argument("--impl", required=True)
    p.add_argument("--world")
    p.add_argument("--walks", type=int, default=2000)
    p.add_argument("--length", type=int, default=30)
    p.add_argument("--seed", type=int, default=0)
    p = sub.add_parser("diff")
    p.add_argument("old")
    p.add_argument("new")
    p.add_argument("--world")
    p = sub.add_parser("monitor")
    p.add_argument("feature")
    p.add_argument("log")
    p.add_argument("--world")
    for name in ("check", "test", "questions", "diff"):
        sub.choices[name].add_argument(
            "--max-states", type=int, default=MAX_STATES,
            help="탐색할 상태의 상한. 여기에 걸리면 통과가 아니라 실패로 처리합니다")
    return ap


PROGRESS = None


def render(res):
    """결과 dict → CLI 가 stdout 에 찍는 것과 같은 글. 어떤 결과에도 죽지 않는다."""
    import contextlib
    import io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        if res.get("error", {}).get("kind") in ("internal", "usage"):
            pass                       # CLI 는 여기서 stdout 에 아무것도 찍지 않는다
        elif set(res) <= {"command", "exit", "error"}:
            print_error(res)           # load 단계에서 난 해석 오류: 한 줄
        else:
            COMMANDS[res["command"]][1](res)
    return buf.getvalue()


def run(argv, progress=None):
    """명령을 실행하고 결과를 dict 로 돌려준다. 아무것도 출력하지 않는다. 웹 UI 가 부르는 입구."""
    global PROGRESS
    PROGRESS = progress
    try:
        args = arg_parser().parse_args(argv)
    except SystemExit as e:        # argparse 의 인자 오류
        return {"command": None, "exit": 2,
                "error": {"kind": "usage", "message": "명령의 인자가 맞지 않습니다", "line": None, "path": None}}
    try:
        return COMMANDS[args.cmd][0](args)
    except GoetheError as e:
        return failed({"command": args.cmd}, e)
    except RecursionError:
        return {"command": args.cmd, "exit": 3,
                "error": {"kind": "internal", "message": "정의가 자기 자신을 부르고 있어 계산이 끝나지 않습니다",
                          "line": None, "path": None}}
    except Exception as e:         # 검사기가 아직 메시지를 달지 못한 자리
        import traceback
        fr = [f for f in traceback.extract_tb(e.__traceback__) if f.filename == __file__]
        where = f"{fr[-1].name}:{fr[-1].lineno}" if fr else "?"
        return {"command": args.cmd, "exit": 3,
                "error": {"kind": "internal", "message": f"검사기가 이 입력을 읽다가 멈췄습니다 ({type(e).__name__})",
                          "where": where, "line": None, "path": None}}


def main(argv=None):
    args = arg_parser().parse_args(argv)
    if args.json:
        res = run(sys.argv[1:] if argv is None else argv)
        print(json.dumps(res, ensure_ascii=False, indent=1))
        return res["exit"]
    try:
        return COMMANDS[args.cmd][1](COMMANDS[args.cmd][0](args))
    except GoetheError as e:
        print(f"오류: {e}")
        return 2


COMMANDS.update(check=(run_check, print_check), test=(run_test, print_test),
                questions=(run_questions, print_questions), diff=(run_diff, print_diff),
                monitor=(run_monitor, print_monitor), audit=(run_audit, print_audit))


if __name__ == "__main__":
    sys.exit(main())
