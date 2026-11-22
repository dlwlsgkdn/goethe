# -*- coding: utf-8 -*-
"""파일의 구문: 어휘·범위·기능 파일을 읽어 IR(ir.Vocab, ir.World, ir.Feature)로 바꾼다.

load 가 기능 파일 하나에서 시작해 같은 폴더의 어휘와 범위(주지 않으면 small.world)를 함께 읽는다.
"""
import contextlib
import os
import re

from .errors import GoetheError
from .expr import Parser
from .ir import Feature, SECTIONS, Vocab, World, walk
from .registry import part


class Line(str):
    """원본의 줄 번호(no, 1부터)를 달고 다니는 문자열. strip() 따위는 보통의 str 을 돌려주므로 다시 싼다."""
    no = None


def numbered(text, no):
    s = Line(text)
    s.no = no
    return s


def read_lines(path):
    """주석(-- 뒤)과 줄 끝 공백을 지운 줄들. 줄마다 원본의 줄 번호(.no)가 붙는다."""
    out = []
    with open(path, encoding="utf-8") as fh:
        for no, raw in enumerate(fh, 1):
            ln = raw.rstrip("\n")
            i = ln.find("--")
            if i >= 0:
                ln = ln[:i]
            out.append(numbered(ln.rstrip(), no))
    return out


class Collect:
    """해석 오류를 모은다. 'with errs.item():' 안에서 난 오류는 모아 두고 다음 항목으로 넘어간다.

    오류 하나에서 멈추지 않고 파일의 모든 오류를 한 번에 보고하려는 것이다(AI 의 수리 반복에 맞다).
    """

    def __init__(self):
        self.errors = []

    @contextlib.contextmanager
    def item(self):
        try:
            yield
        except GoetheError as e:
            self.errors.append(e)

    def check(self):
        if self.errors:
            raise GoetheError.collect(self.errors)


def at_line(s, **at):
    """줄 s 의 자리. 줄 번호를 모르면 None 으로 둔다."""
    return dict(at, line=getattr(s, "no", None))


def parse_world(path):
    w, errs = World(), Collect()
    order_lines = {}
    for ln in read_lines(path):
        with errs.item():
            s = numbered(ln.strip(), ln.no)
            if not s:
                continue
            bad = GoetheError("world-syntax", at_line(s), text=s)
            if s.startswith("world"):
                parts = s.split()
                if len(parts) != 2:
                    raise bad
                w.name = parts[1]
            elif s.startswith("stock"):
                m = re.match(r"stock (\w+): on_hand (\d+)$", s)
                if not m:
                    raise bad
                w.stocks[m.group(1)] = int(m.group(2))
            elif s.startswith("order"):
                m = re.match(r"order (\w+):\s*(.*)$", s)
                if not m:
                    raise bad
                items = []
                for item in [x.strip() for x in m.group(2).split(",") if x.strip()]:
                    mi = re.match(r"(\w+) x (\d+)$", item)
                    if not mi:   # 'A x two', 쉼표가 빠진 'A x 1 B x 2' 따위를 조용히 버리지 않는다(발견 13)
                        raise bad
                    items.append((mi.group(1), int(mi.group(2))))
                w.orders[m.group(1)] = items
                order_lines[m.group(1)] = s
            else:
                raise bad
    for o, items in w.orders.items() if not errs.errors else ():   # 줄을 못 읽었으면 재고 대조는 건너뛴다
        for sku, _ in items:
            with errs.item():
                if sku not in w.stocks:
                    raise GoetheError("unknown-stock", at_line(order_lines[o]), world=w.name, order=o, sku=sku)
    errs.check()
    return w


def parse_vocab(path, errs=None):
    """어휘 하나. errs(Collect)를 주면 해석 오류를 거기에 모으고, 주지 않으면 모두 모아 끝에 낸다."""
    own = errs is None
    errs = Collect() if own else errs
    v = Vocab()
    v.path = path
    blocks, cur = [], None
    for ln in read_lines(path):
        if not ln.strip():
            continue
        if not ln[0].isspace():
            cur = [numbered(ln.strip(), ln.no)]
            blocks.append(cur)
        elif cur is not None:
            cur.append(numbered(ln.strip(), ln.no))
    raw_defs, raw_events = [], []
    for b in blocks:
        with errs.item():
            head = b[0]
            if head.startswith("vocabulary"):
                v.name = head.split()[1]
            elif head.startswith("entity"):
                if len(head.split()) < 2:
                    raise GoetheError("entity-form", at_line(head), text=head)
                ent = head.split()[1]
                for f in b[1:]:
                    nm, _, ty = f.partition(":")
                    ty = ty.strip()
                    if ty.startswith("one of"):
                        vals = [x.strip() for x in ty[len("one of"):].split(",")]
                        v.enums.update(vals)
                        if ent == "Order" and nm.strip() == "state":
                            v.states = vals
            elif head.startswith("define"):
                m = re.match(r"define\s+(\w+)\(([\w, ]*)\)", head)
                if not m:
                    raise GoetheError("define-form", at_line(head), text=head)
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
                raw_defs.append((m.group(1), params, " ".join(body), since, head))
            elif head.startswith("event"):
                m = re.match(r"event\s+(\w+)", head)
                eff = None
                for l in b[1:]:
                    if l.startswith("effect:"):
                        eff = numbered(l[len("effect:"):].strip(), l.no)
                raw_events.append((m.group(1), eff))
    for nm, params, text, since, head in raw_defs:
        with errs.item():
            e = parse_expr(text, v.enums, head)
            has_sub = any(n[0] == "bin" and n[1] == "-" for n in walk(e))
            v.defines[nm] = {"params": params, "expr": e, "since": since, "text": text, "has_sub": has_sub,
                             "line": head.no}
    for nm, eff in raw_events:
        with errs.item():
            d = {"effect": None}
            if eff:
                m = re.match(r"stock of ([\w.]+) reserved (increases|decreases) by (.+)$", eff)
                if not m:
                    raise GoetheError("effect-syntax", at_line(eff), text=eff)
                try:
                    d["effect"] = (Parser(m.group(1), v.enums).path(),
                                   1 if m.group(2) == "increases" else -1,
                                   Parser(m.group(3), v.enums).arith())
                except GoetheError as err:
                    raise err.locate(**at_line(eff))
            v.events[nm] = d
    if own:
        errs.check()
    return v


def parse_stmts(lines, section=None, errs=None):
    """번호 붙은 문장들. 문장마다 시작 줄(line)과 부속 절의 줄(clause_lines)이 붙는다."""
    stmts, cur, orphan = [], None, False
    for s in lines:
        m = re.match(r"^([A-Z]\d+)\s+(.*)$", s)
        if m:
            cur = {"id": m.group(1), "text": m.group(2).strip(), "clauses": {},
                   "line": getattr(s, "no", None), "clause_lines": {}}
            stmts.append(cur)
            continue
        if s == "none":
            continue
        if cur is None:
            err = GoetheError("no-statement-id", at_line(s, section=section), text=s)
            if errs is None:
                raise err
            if not orphan:          # 번호 없는 줄이 이어지면 첫 줄만 보고한다
                errs.errors.append(err)
            orphan = True
            continue
        mc = re.match(r"^(if broken|requires|given|expect|since)\b\s*:?\s*(.*)$", s)
        if mc:
            cur["clauses"][mc.group(1)] = mc.group(2).strip()
            cur["clause_lines"][mc.group(1)] = getattr(s, "no", None)
        else:
            cur["text"] += " " + s
    return stmts


def stmt_at(s, section, clause=None):
    """문장 s 의 자리. clause 를 주면 그 부속 절의 줄을 쓴다."""
    line = s["clause_lines"].get(clause) if clause else None
    return {"section": section, "statement": s["id"], "line": line or s["line"]}


def parse_expr(text, enums, line=None, at=None):
    """조건식 하나. 해석하지 못하면 그 식이 적힌 자리(at, 없으면 줄 line)를 붙여 오류를 낸다."""
    p = Parser(text, enums)
    try:
        e = p.bool()
        p.done()
    except GoetheError as err:
        raise err.locate(**(at or at_line(line)))
    return e


def req_set(clause):
    return {x.strip() for x in clause.split(",") if x.strip()} if clause else set()


def parse_constraint(cid, text, broken, at=None):
    m = re.match(r"^([\w, ]+?):\s*only after (\w+), at most (\d+) in total$", text)
    if not m:
        raise GoetheError("assumption-form", at, id=cid, text=text)
    emits = []
    if broken:
        emits = [x.split()[1] for x in broken.split(",") if x.strip().startswith("emit")]
    return {"id": cid, "text": text, "events": [x.strip() for x in m.group(1).split(",")],
            "after": m.group(2), "max": int(m.group(3)), "broken": broken, "broken_emits": emits}


def parse_feature(path, enums, errs=None):
    """기능 하나. errs 는 parse_vocab 과 같다."""
    own = errs is None
    errs = Collect() if own else errs
    f = Feature()
    f.path, f.name, f.uses, f.approval = path, None, None, "unapproved"
    f.present, headers, sec = [], {}, None
    f.section_lines = {}   # 절 이름 → 절 머리의 줄 번호
    buf = {s: [] for s in SECTIONS}
    skipping = False
    for ln in read_lines(path):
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
                f.section_lines[w] = ln.no
            else:
                sec = None   # 알 수 없는 절의 내용은 다시 '절 밖' 오류로 세지 않고 건너뛴다
                errs.errors.append(GoetheError("unknown-section", at_line(ln), text=ln.strip()))
                skipping = True
                continue
            skipping = False
        else:
            if sec is None:
                if not skipping:
                    errs.errors.append(GoetheError("outside-section", at_line(ln), text=ln.strip()))
                    skipping = True
                continue
            buf[sec].append(numbered(ln.strip(), ln.no))

    # assumes
    f.assumptions = []
    for s in parse_stmts(buf["assumes"], "assumes", errs):
        with errs.item():
            opaque = s["text"].startswith("opaque:")
            broken = s["clauses"].get("if broken")
            f.assumptions.append({
                "id": s["id"], "text": s["text"], "opaque": opaque, "broken": broken,
                "constraint": None if opaque else parse_constraint(s["id"], s["text"], broken,
                                                                   stmt_at(s, "assumes")),
                "requires": req_set(s["clauses"].get("requires")), "line": s["line"]})

    # observes
    f.received, f.emitted, f.observed_state, f.timers = [], [], [], []
    for l in buf["observes"]:
        with errs.item():
            if l.startswith("timer"):
                m = re.match(r"timer\s+(\w+)\s*:\s*(.*)$", l)
                if not m:
                    raise GoetheError("timer-form", at_line(l, section="observes"), text=l)
                body, _, br = m.group(2).partition("; if broken:")
                t = parse_constraint(m.group(1), body.strip(), br.strip() or None,
                                     at_line(l, section="observes", statement=m.group(1)))
                t["line"] = l.no
                f.timers.append(t)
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
    f.rows, f.lifecycle_requires = [], set()
    stray = False
    for l in buf["lifecycle"]:
        with errs.item():
            if l.startswith("requires"):
                f.lifecycle_requires = req_set(l[len("requires"):])
                continue
            if not l.startswith("|"):
                if stray:           # 표가 아닌 줄이 이어지면 첫 줄만 보고한다(절 머리를 들여 쓴 경우 따위)
                    continue
                stray = True
                raise GoetheError("lifecycle-line", at_line(l, section="lifecycle"), text=l)
            stray = False
            cells = [c.strip() for c in l.strip().strip("|").split("|")]
            if cells[0] == "#":
                continue
            where = at_line(l, section="lifecycle", row=cells[0])
            if len(cells) not in (4, 6):
                raise GoetheError("cell-count", where, rid=cells[0], n=len(cells))
            row = {"id": cells[0], "in": [x.strip() for x in cells[1].split(",")],
                   "on": [x.strip() for x in cells[2].split(",")],
                   "guard": None, "guard_text": "always", "next": None, "emits": [],
                   "since": [], "handler": None, "line": l.no}
            if len(cells) == 6:
                row["kind"] = "transition"
                row["guard_text"] = cells[3]
                if cells[3] != "always":
                    row["guard"] = parse_expr(cells[3], enums, at=where)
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
                    raise GoetheError("unknown-ending", where, rid=cells[0], text=out)
            else:
                raise GoetheError("cell-count", where, rid=cells[0], n=len(cells))
            f.rows.append(row)

    # always
    f.invariants = []
    for s in parse_stmts(buf["always"], "always", errs):
        with errs.item():
            e = parse_expr(s["text"], enums, at=stmt_at(s, "always"))
            f.invariants.append({"id": s["id"], "text": s["text"], "expr": e,
                                 "given": s["clauses"].get("given"),
                                 "requires": req_set(s["clauses"].get("requires")), "line": s["line"]})

    # within
    f.within = []
    for s in parse_stmts(buf["within"], "within", errs):
        with errs.item():
            m = re.match(r"within (\d+) seconds of (\w+)\((\w+)\):\s*(.*)$", s["text"])
            if not m:
                raise GoetheError("within-form", stmt_at(s, "within"), id=s["id"])
            e = parse_expr(m.group(4), enums, at=stmt_at(s, "within"))
            f.within.append({"id": s["id"], "text": s["text"], "seconds": int(m.group(1)),
                             "event": m.group(2), "var": m.group(3), "expr": e,
                             "requires": req_set(s["clauses"].get("requires")), "line": s["line"]})

    f.policy_none = all(l == "none" for l in buf["policy"])
    if not f.policy_none:
        errs.errors.append(GoetheError("policy-unsupported",
                                       {"section": "policy", "line": f.section_lines.get("policy")}))
    f.delegated = parse_stmts(buf["delegated"], "delegated", errs)
    f.outside = parse_stmts(buf["outside"], "outside", errs)

    # examples
    f.examples = []
    for s in parse_stmts(buf["examples"], "examples", errs):
        with errs.item():
            if not s["text"].startswith("trace:") or "expect" not in s["clauses"]:
                raise GoetheError("example-form", stmt_at(s, "examples"), id=s["id"])
            e = parse_expr(s["clauses"]["expect"], enums, at=stmt_at(s, "examples", "expect"))
            f.examples.append({"id": s["id"], "trace": re.findall(r"(\w+)\((\w+)\)", s["text"]),
                               "expect": e, "expect_text": s["clauses"]["expect"], "line": s["line"]})
    if own:
        errs.check()
    return f


def find_vocab(feature_path, name):
    d = os.path.dirname(os.path.abspath(feature_path))
    for fn in sorted(os.listdir(d)):
        if fn.endswith(".goethe"):
            try:
                with open(os.path.join(d, fn), encoding="utf-8") as fh:
                    first = fh.readline().split()
            except UnicodeDecodeError:   # UTF-8 이 아닌 다른 파일은 어휘가 아니다
                continue
            if first[:2] == ["vocabulary", name]:
                return os.path.join(d, fn)
    raise GoetheError("vocabulary-not-found", {"line": 1}, name=name)


def rel(path):
    """진단에 싣는 파일 이름: 지금 폴더에서 본 상대 경로."""
    try:
        return os.path.relpath(path)
    except ValueError:      # 다른 드라이브(Windows)
        return path


def in_file(role, path, fn, *a):
    """fn 을 부르고, 그 안에서 난 해석 오류에 파일(path)과 그 구실(role)을 붙인다."""
    try:
        return fn(*a)
    except GoetheError as e:
        raise e.locate(file=rel(path), role=role)


def need_file(role, path):
    if not os.path.isfile(path):
        raise GoetheError("file-not-found", {"file": rel(path), "role": role},
                          what=part("file-not-found", role), path=rel(path))


def load(feature_path, world_path=None):
    need_file("feature", feature_path)
    with open(feature_path, encoding="utf-8") as fh:
        first = fh.readline()
    m = re.match(r"feature\s+(\w+)\s+uses\s+(\w+)", first)
    if not m:
        raise GoetheError("feature-header", {"file": rel(feature_path), "role": "feature", "line": 1},
                          text=first.rstrip("\r\n"))
    m = re.search(r"uses\s+(\w+)", first)
    vocab_path = in_file("feature", feature_path, find_vocab, feature_path, m.group(1))
    # 세 파일의 해석 오류를 모두 모아 한 번에 낸다. 어휘의 오류가 기능 파일을 읽는 데 쓰는 열거값(enums)을
    # 흐리지 않으므로(엔티티 줄은 따로 읽는다) 어휘에 오류가 있어도 기능 파일을 끝까지 읽는다.
    errors = []
    verrs, ferrs = Collect(), Collect()
    vocab = parse_vocab(vocab_path, verrs)
    errors += [e.locate(file=rel(vocab_path), role="vocabulary") for e in verrs.errors]
    feat = parse_feature(feature_path, vocab.enums, ferrs)
    errors += [e.locate(file=rel(feature_path), role="feature") for e in ferrs.errors]
    if world_path is None:
        world_path = os.path.join(os.path.dirname(os.path.abspath(feature_path)), "small.world")
    world = None
    try:
        need_file("world", world_path)
        world = in_file("world", world_path, parse_world, world_path)
        world.path = world_path
    except GoetheError as e:
        errors.append(e)
    if errors:
        raise GoetheError.collect(errors)
    return vocab, feat, world
