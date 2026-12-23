# -*- coding: utf-8 -*-
"""식을 한 꼴로 쓰는 포매터(명령 fmt. 2단계의 마. 제안 문서 10절 "같은 식은 한 가지로만 적힙니다", 발견 23의 나머지).

세 층이다.
  canon(e)          뜻을 바꾸지 않고 표준형으로 바꾼 식. 규칙은 아래의 여섯이고 앞뒤의 뜻이 같다(tests/test_c54_format.py)
  Writer.prop(e)    식 하나를 표면의 글로. 괄호는 문법이 요구하는 것과 'as' 앞의 연산을 두른 것만 쓴다
  format_unit, format_feature  파일의 글에서 식이 적힌 곳만 새 글로 바꾼다. 주석, 빈 줄, 줄의 차례는 그대로다

표준형의 규칙(guide-ai.md 5절의 or·either 줄. 소유자가 2026-12-22 에 정함, PR #205 의 남은 질문 8 의 (라)).
  1  not (not (A))                         →  A
  2  not ((not (A)) and (not (B)))         →  either (A) or (B)      셋 이상도 같고 either 는 오른쪽으로 겹친다
  3  either (either (A) or (B)) or (C)     →  either (A) or (either (B) or (C))
  4  (A) and ((B) and (C))                 →  (A) and (B) and (C)
  5  either (x equals V) or (x equals W)   →  x is one of V, W       V 와 W 가 열거 값의 이름이거나 정수일 때. is one of 도 잇는다.
                                              x 가 횟수를 읽으면 잇지 않는다. lint 의 포화 주의는 equals 만 본다
  6  부름의 인자                           →  선언한 차례
and 와 either 는 앞에서 정해지면 뒤를 평가하지 않는다(model.ev). 2, 3, 4 는 항의 차례를 바꾸지 않으므로 평가하는 항과 그 차례가
같다. 5 는 같은 x 를 한 번만 평가한다. 6 은 인자 가운데 값이 정해지지 않는 것이 있으면 어느 차례이든 부름의 값이 정해지지 않는다.
짝인 두 조건(G 와 not (G))은 표준형으로 바꾼 뒤에도 구문으로 짝이게 쓴다(pair, pairs). audit 은 짝을 구문으로 안다
(closure.other_pair).

표준형은 앞의 식과 뜻이 같다. 검사기가 구문으로만 아는 것(since guard 가 좁히는 입력 따위)은 줄인 꼴에서 더 많이 알 수 있어, 근거를
확인하지 못해 실패하던 단위가 바꾼 뒤에 통과할 수는 있다.

받는 파일은 함수, 결정표, 기능이다. 기능에서는 when 칸과 always, within 의 조건만 쓴다. examples 와 approved: 줄은 사람의 것이라
어느 파일에서도 바꾸지 않는다. 어휘와 범위 파일은 받지 않는다. 명령은 새 글을 표준 출력에 찍을 뿐 파일을 고치지 않는다."""
import re
import unicodedata

from .errors import GoetheError
from .function import is_unit
from .ir import walk
from .numeric import callee
from .result import failed, finish, new
from .syntax import WITHIN, numbered, parse_expr, utf8_file

QUANT = {"forall": "every", "forsome": "some"}


# ───────────────────────── 표준형 ─────────────────────────

def chain(e, tag):
    """tag(and 나 or)로 이은 식의 항들(적힌 차례)."""
    return chain(e[1], tag) + chain(e[2], tag) if e[0] == tag else [e]


def either(items):
    out = items[-1]
    for x in reversed(items[:-1]):
        out = ("or", x, out)
    return out


def conj(items):
    out = items[0]
    for x in items[1:]:
        out = ("and", out, x)
    return out


def choices(e, enums):
    """'x equals V' 나 'x is one of V, W' 이면 (x, [값…]), 아니면 None. 값은 열거 값의 이름이나 정수다."""
    if any(n[0] == "count" for n in walk(e)):
        return None
    if e[0] == "oneof":
        return e[1], list(e[2])
    if e[0] == "cmp" and e[1] == "equals":
        if e[3][0] == "num" and e[2][0] != "num":
            return e[2], [e[3][1]]
        if e[3][0] == "var" and e[3][1] in enums and not (e[2][0] == "var" and e[2][1] in enums):
            return e[2], [e[3][1]]
    return None


def merged(items, enums):
    """either 의 이웃한 항 가운데 같은 식 하나를 값과 견준 것들을 is one of 하나로."""
    out = []
    for x in items:
        a, b = choices(out[-1], enums) if out else None, choices(x, enums)
        if a and b and a[0] == b[0] and isinstance(a[1][0], int) == isinstance(b[1][0], int):
            out[-1] = ("oneof", a[0], a[1] + [v for v in b[1] if v not in a[1]])
        else:
            out.append(x)
    return out


def ordered(e, vocab):
    """식 e 의 부름의 인자를 모두 선언한 차례로 둔 식(규칙 6)."""
    if isinstance(e, list):
        return [ordered(x, vocab) for x in e]
    if not isinstance(e, tuple) or not e or not isinstance(e[0], str):
        return e
    if e[0] == "call" and len(e) >= 4:
        d = callee(vocab, e[1])
        args = dict(zip(e[3], [ordered(a, vocab) for a in e[2]]))
        order = [p for p in d["params"] if p in args] if d else []
        order = order if len(order) == len(e[3]) else list(e[3])
        return ("call", e[1], [args[p] for p in order], order) + tuple(e[4:])
    return (e[0],) + tuple(ordered(x, vocab) for x in e[1:])


def canon(e, vocab):
    """식 e 의 표준형."""
    return shorter(ordered(e, vocab), vocab)


def shorter(e, vocab):
    """인자의 차례를 맞춘 식 e 를 규칙 1~5 로 줄인 식."""
    if isinstance(e, list):
        return [shorter(x, vocab) for x in e]
    if not isinstance(e, tuple) or not e or not isinstance(e[0], str):
        return e
    e = (e[0],) + tuple(shorter(x, vocab) for x in e[1:])
    if e[0] == "not":
        if e[1][0] == "not":
            return e[1][1]
        items = chain(e[1], "and")
        if len(items) > 1 and all(x[0] == "not" for x in items):
            return either(merged(chain(either([x[1] for x in items]), "or"), vocab.enums))
    if e[0] == "or":
        return either(merged(chain(e, "or"), vocab.enums))
    if e[0] == "and":
        return conj(chain(e, "and"))
    return e


def pair(a, b, vocab):
    """조건 둘의 표준형. 한쪽이 다른 쪽의 not 이면 바꾼 뒤에도 그렇게 둔다."""
    if a is None or b is None:
        return tuple(None if x is None else canon(x, vocab) for x in (a, b))
    a, b = ordered(a, vocab), ordered(b, vocab)
    if a == ("not", b):
        y = canon(a, vocab)
        if y[0] == "not":
            return y, y[1]
        n = canon(("not", y), vocab)        # y 의 부정이 표준형에서 either 로 바뀌면 그 either 를 G 로 삼는다
        return (y, n) if n == ("not", y) else (("not", n), n)
    if b == ("not", a):
        return pair(b, a, vocab)[::-1]
    return canon(a, vocab), canon(b, vocab)


def pairs(conds, vocab):
    """이름마다의 조건 {이름: (식, 짝이 될 수 있는 이름들)} 의 표준형. 행 하나가 상태 여럿을 덮으면 짝이 여럿일 수 있다. 맨 바깥의
    not 을 뗀 식이 같고 not 의 수의 홀짝이 다른 조건이 같은 칸에 있으면, 그 둘을 pair 로 쓴 꼴의 이쪽과 저쪽으로 적는다."""
    def bare(e):
        e, n = ordered(e, vocab), 0
        while e[0] == "not":
            e, n = e[1], n + 1
        return e, n % 2
    out = {}
    for name, (e, mates) in conds.items():
        base, odd = bare(e)
        if any(bare(conds[m][0]) == (base, 1 - odd) for m in mates):
            out[name] = pair(base, ("not", base), vocab)[odd]
        else:
            out[name] = canon(e, vocab)
    return out


# ───────────────────────── 식을 글로 ─────────────────────────

class Writer:
    """식 트리를 새 꼴의 표면으로 쓴다(expr.Parser2 의 거꾸로). 읽은 그대로의 식과 이름을 푼 식(syntax.resolve_calls) 모두 쓴다."""

    def prop(self, e):
        k = e[0]
        if k in QUANT:
            return f"for {QUANT[k]} {e[1]} in {self.coll(e[2])}: {self.prop(e[3])}"
        if k == "implies":
            return f"whenever {self.pitem(e[1])}: {self.pitem(e[2])}"
        if k == "or":
            return f"either {self.atom(e[1])} or {self.atom(e[2])}"
        if k == "iff":
            return f"{self.unit(e[1])} exactly when {self.pitem(e[2])}"
        if k == "and":
            return " and ".join([self.prop(e[1]) if e[1][0] == "and" else self.atom(e[1]), self.atom(e[2])])
        return self.unit(e)

    def pitem(self, e):
        return self.prop(e) if e[0] in QUANT else self.unit(e)

    def atom(self, e):
        """and 의 짝, not 과 either 의 항: 괄호로 묶은 조건, not, 부름."""
        return self.unit(e) if e[0] in ("not", "call") else f"({self.prop(e)})"

    def unit(self, e):
        k = e[0]
        if k in QUANT or k in ("implies", "or", "iff", "and"):
            return f"({self.prop(e)})"
        if k == "not":
            return f"not {self.atom(e[1])}"
        if k == "cmp":
            return f"{self.term(e[2])} {e[1]} {self.term(e[3])}"
        if k == "oneof":
            return f"{self.term(e[1])} is one of {', '.join(map(str, e[2]))}"
        if k == "between":
            return f"{self.term(e[1])} between {self.term(e[2])} and {self.term(e[3])} inclusive"
        if k == "since":
            # 근거는 셈 하나에 붙는다. 비교와 조건은 괄호로 묶어야 그 전체의 근거다
            x = f"({self.prop(e[1])})" if e[1][0] in ("cmp", "oneof", "between", "not") else self.unit(e[1])
            return f"{x} since {', '.join(e[2])}"
        if k == "as":
            return f"{self.term(e[1])} as {e[2]}"
        if k == "bin":
            left = self.unit(e[2]) if e[2][0] == "bin" else self.term(e[2])
            return f"{left} {e[1]} {self.term(e[3])}"
        if k == "times":
            return f"{self.term(e[1])} times {self.term(e[2])}"
        if k == "div":
            return f"{self.term(e[1])} divided by {self.term(e[2])} rounded {e[3]} to {e[4]}"
        if k == "rem":
            return f"remainder of {self.term(e[1])} by {self.term(e[2])}"
        if k in ("larger", "smaller"):
            return f"{k} of {self.term(e[1])} and {self.term(e[2])}"
        if k == "sum":
            where = f" where {self.prop(e[4])}" if e[4] is not None else ""
            return f"sum of {self.term(e[1])} for {e[2]} in {self.coll(e[3])}{where}"
        if k == "count":
            return f"count of {e[1]}({self.term(e[2])})"
        return self.term(e)

    def term(self, e):
        k = e[0]
        if k == "num":
            return str(e[1])
        if k == "var":
            return e[1]
        if k == "field":
            base = self.term(e[1])
            return f"({base}).{e[2]}" if e[1][0] == "lookup" else f"{base}.{e[2]}"
        if k == "lookup":
            return f"{e[1].lower()} of {self.term(e[2])}"
        if k == "call":
            if not e[2]:
                return e[1]
            if len(e) < 4:      # 지금 문법(6칸 행)의 부름은 인자를 차례로 적는다
                return f"{e[1]}({', '.join(map(self.arg, e[2]))})"
            return f"{e[1]}({', '.join(f'{n}: {self.arg(a)}' for n, a in zip(e[3], e[2]))})"
        return f"({self.prop(e)})"

    def arg(self, e):
        """부름의 인자. 괄호 밖에 쉼표가 있는 글(since 의 근거들, is one of 의 값들)은 그 쉼표가 다음 인자의 쉼표와 헷갈리지
        않게 괄호로 묶는다."""
        text, depth, comma = self.prop(e), 0, False
        for c in text:
            depth += {"(": 1, ")": -1}.get(c, 0)
            comma = comma or c == "," and depth == 0
        return f"({text})" if e[0] == "since" or comma else text

    def coll(self, c):
        k = c[0]
        if k == "listof":
            return f"{c[1]} of {self.coll(c[2])}"
        if k == "ents":
            return c[1].lower() + "s" + (f" in {', '.join(c[2])}" if c[2] else "")
        return self.term(c[1])      # pathcoll


WRITE = Writer().prop


# ───────────────────────── 파일에 다시 쓰기 ─────────────────────────

class Source:
    """원본의 줄들. 식이 적힌 줄의 글만 바꾸고 주석과 나머지 줄은 그대로 둔다."""

    def __init__(self, path):
        with utf8_file(path) as fh:
            self.raw = fh.read().split("\n")
        self.changes = []

    def split(self, no):
        """줄 no 의 (들여쓰기, 글, 주석과 그 앞의 빈칸)."""
        ln = self.raw[no - 1]
        i = ln.find("--")
        body = (ln if i < 0 else ln[:i]).rstrip()
        text = body.lstrip()
        return body[:len(body) - len(text)], text, ln[len(body):]

    def replace(self, nos, old, text):
        """줄들 nos 에 걸쳐 적힌 글 old 를 text 한 줄로 바꾼다(첫 줄의 old 앞의 글, 곧 번호와 when 따위는 그대로다). 이어진
        줄은 지우고 그 줄에 붙은 주석은 바꾼 줄의 앞에 주석만의 줄로 남긴다."""
        pad, first, note = self.split(nos[0])
        head = first[:len(first) - len(old[0])] if first.endswith(old[0]) else ""
        moved = [pad + self.split(n)[2].strip() for n in nos[1:] if self.split(n)[2].strip()]
        self.changes.append({"line": nos[0], "before": " ".join(old), "after": text})
        self.raw[nos[0] - 1] = "\n".join(moved + [pad + head + text + note])
        for n in nos[1:]:
            self.raw[n - 1] = None

    def text(self):
        return "\n".join(x for x in self.raw if x is not None)


def width(s):
    """글이 화면에서 차지하는 칸(한글 따위는 두 칸)."""
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in s)


def spans(lines):
    """parse_stmts 가 읽는 문장마다 (줄 번호들, 줄마다의 글). 첫 줄의 글은 번호를 뗀 것이고 부속 절 앞까지다. 부속 절 뒤에서 글이
    이어지는 문장은 싣지 않는다(건드리지 않는다)."""
    out, cur, key = {}, None, None
    for s in lines:
        m = re.match(r"^([A-Z]\d+)\s+(.*)$", s)
        if m:
            cur, key = ([s.no], [m.group(2).strip()]), (m.group(1), s.no)
            out[key] = cur
        elif re.match(r"^(if broken|requires|given|expect|since)\b", s):
            cur = None
        elif s == "none":
            continue
        elif cur is not None:
            cur[0].append(s.no)
            cur[1].append(str(s))
        else:
            out.pop(key, None)
    return out


def again(e, text, read):
    """쓴 글 text 를 다시 읽으면 e 인가. 포매터가 뜻을 바꾸지 않는다는 마지막 확인이다. 아니면 그 식은 건드리지 않는다."""
    try:
        return read(text) == e
    except GoetheError:
        return False


class Formatter:
    def __init__(self, path, vocab):
        self.src, self.vocab = Source(path), vocab
        self.lines = {}
        sec = None
        for no in range(1, len(self.src.raw) + 1):
            pad, text, _ = self.src.split(no)
            if text and not pad:
                sec = text.split()[0]
            elif text and sec is not None:
                self.lines.setdefault(sec, []).append(numbered(text, no))

    def read(self, bound, cond=True):
        v = self.vocab
        return lambda text: parse_expr(text, v.enums, names=v.names, grammar=2, cond=cond, bound=bound)

    def put(self, nos, old, e, read, before=""):
        """줄들 nos 의 글 old 가 식 e(표준형)의 글과 다르면 바꾼다. before 는 식 앞에 두는 글(within 의 기한 따위)이다."""
        text = WRITE(e)
        if " ".join(old) != before + text and again(e, text, read):
            self.src.replace(nos, old, before + text)

    def statements(self, section, bound, fits=lambda e: True):
        """절의 번호 붙은 문장들의 식. bound 는 (글) → (식 앞의 글, 묶인 이름들) 이고, fits 는 표준형을 써도 되는가이다."""
        for nos, old in spans(self.lines.get(section, [])).values():
            text = " ".join(old)
            before, names = bound(text)
            read = self.read(names)
            e = canon(read(text[len(before):]), self.vocab)
            if fits(e):
                self.put(nos, old, e, read, before)


def format_unit(path, f):
    """함수나 결정표 파일의 새 글과 바꾼 곳들."""
    m = Formatter(path, f.vocab)
    names = tuple(f.params)
    if f.KIND == "function":
        read = m.read(names)
        req = m.lines.get("requires", [])
        if req and " ".join(req) != "none":
            m.put([s.no for s in req], [str(s) for s in req], canon(read(" ".join(req)), f.vocab), read)
        format_gives(m, names)
    else:
        format_table(m, f)
    m.statements("always", lambda text: ("", names + ("result",)))
    return m.src


def format_gives(m, names):
    from .expr import Parser2
    from .syntax import bare_calls
    gives, v = m.lines.get("gives", []), m.vocab
    if gives[0].split()[0] != "when":
        read = m.read(names, cond=False)
        return m.put([s.no for s in gives], [str(s) for s in gives], canon(read(" ".join(gives)), v), read)
    rows = []
    for s in gives:
        p = Parser2(s[len("when"):].strip(), v.enums, v.names)
        p.bound = frozenset(names)
        cond = bare_calls(p.cond(), v.names, names)
        p.need(":")
        refused = p.name() if p.take("refused") else None
        rows.append((s, cond, refused, None if refused else canon(bare_calls(p.prop(), v.names, names), v)))
    conds = [r[1] for r in rows]
    conds = pair(*conds, v) if len(conds) == 2 else [canon(c, v) for c in conds]
    for (s, _, refused, value), cond in zip(rows, conds):
        ctext, vtext = WRITE(cond), f"refused {refused}" if refused else WRITE(value)
        text = f"when {ctext}: {vtext}"
        if str(s) != text and again(cond, ctext, m.read(names)) and \
                (refused or again(value, vtext, m.read(names, cond=False))):
            m.src.replace([s.no], [str(s)], text)


def cell_text(c, h):
    """결정표의 칸 하나(read_cell 이 읽은 조건)의 글. 값과 같다는 칸은 값만 적는다."""
    if c is None:
        return "any"
    if h["cond"]:
        return "yes" if c == h["expr"] else "no"
    w = Writer()
    if c[0] == "oneof":
        return f"is one of {', '.join(map(str, c[2]))}"
    if c[0] == "between":
        return f"between {w.term(c[2])} and {w.term(c[3])} inclusive"
    if c[1] == "equals" and (c[3][0] == "num" or c[3][0] == "var" and c[3][1][:1].isupper() or
                             c[3] in (("var", "yes"), ("var", "no"))):
        return w.term(c[3])
    return f"{c[1]} {w.term(c[3])}"


def format_table(m, f):
    """결정표의 표를 칸의 너비를 맞추어 다시 쓴다."""
    from .decision import read_cell, split
    v, names = f.vocab, tuple(f.params)
    table = m.lines["table"]
    read, value = m.read(names), m.read(names, cond=False)

    def kept(e, text, how):     # 표준형의 글. 다시 읽어 같지 않으면 적힌 글 그대로다
        new = WRITE(e)
        return new if again(e, new, how) else text
    plain = [canon(h["expr"], v) for h in f.heads]
    # 표준형이 같아지는 머리는 바꾸지 않는다. 살피는 식의 수는 서로 다른 머리를 센다(결정 118)
    heads = [kept(e if plain.count(e) == 1 else h["expr"], h["text"], read) for e, h in zip(plain, f.heads)]
    rows = [["#"] + heads + ["result"]]
    for ln, b in zip(table[1:], f.branches):
        cells = split(f, ln)
        row = [cells[0]]
        for h, text in zip(f.heads, cells[1:-1]):
            c = read_cell(f, h, text, cells[0], {})
            new = cell_text(c if h["cond"] else ordered(c, v), h)
            row.append(new if ordered(read_cell(f, h, new, cells[0], {}), v) == ordered(c, v) else text)
        row.append(f"refused {b['refused']}" if b["refused"] else kept(canon(value(cells[-1]), v), cells[-1], value))
        rows.append(row)
    wide = [max(width(r[i]) for r in rows) for i in range(len(rows[0]))]
    for ln, row in zip(table, rows):
        text = "| " + " | ".join(x + " " * (n - width(x)) for x, n in zip(row, wide)) + " |"
        if str(ln) != text:
            m.src.replace([ln.no], [str(ln)], text)


def format_feature(path, feat, vocab):
    """기능 파일의 새 글과 바꾼 곳들: when 칸과 always, within 의 조건."""
    m = Formatter(path, vocab)
    read = m.read(())
    rows = [r for r in feat.rows if r.get("form") == 2 and r["guard"] is not None]
    at = 3 if feat.table == "lifecycle" else 2      # when 칸의 자리(syntax.HEAD_ROWS)
    done = pairs({r["id"]: (read(r["guard_text"]), [x["id"] for x in rows if x is not r and set(x["in"]) & set(r["in"]) and
                                                    set(x["on"]) & set(r["on"])]) for r in rows}, vocab)
    for r in rows:
        text = WRITE(done[r["id"]])
        if text == r["guard_text"] or not again(done[r["id"]], text, read):
            continue
        _, line, _ = m.src.split(r["line"])
        cells = line.split("|")
        k = at + len(line) - len(line.lstrip("|"))      # 줄머리의 | 는 몇 개이든 하나로 읽는다(syntax)
        old = cells[k]
        cells[k] = " " + text + " " * max(1, width(old) - 1 - width(text))
        m.src.replace([r["line"]], [line], "|".join(cells))
    m.statements("always", lambda text: ("", ()))

    def within(text):
        g = WITHIN.match(text)
        return text[:g.start(5)], (g.group(4),)

    def known(e):
        """closure 는 within 의 '<…>.<상태 필드> is one of …' 의 이름이 이 표의 상태이기를 요구한다. 다른 개체의 같은 이름의 필드를
        그 꼴로 바꾸면 통과하던 문장이 오류가 된다."""
        return all(set(n[2]) <= set(vocab.states) for n in walk(e)
                   if n[0] == "oneof" and n[1][0] == "field" and n[1][2] == vocab.state_field)
    m.statements("within", within, known)
    return m.src


def run_fmt(args):
    res = new("fmt")
    try:
        if is_unit(args.feature):
            from .function import load as load_unit, read_unit
            f, _ = load_unit(args.feature, args.world)
            res[f.KIND] = f.name
            src = format_unit(args.feature, read_unit(args.feature, f.vocab))
        else:
            from .lint import load
            vocab, feat, _, _ = load(args.feature, args.world)      # lint 의 주의는 찍는 글에 섞이므로 싣지 않는다
            res["feature"] = feat.name
            src = format_feature(args.feature, feat, vocab)
    except GoetheError as e:
        return failed(res, e)
    res["text"], res["changes"] = src.text(), src.changes
    return finish(res, 0)


def print_fmt(res):
    """새 글만 찍는다. 바꾼 곳의 목록은 --json 에 있다."""
    if "text" in res:
        print(res["text"], end="")
