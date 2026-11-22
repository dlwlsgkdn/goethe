# -*- coding: utf-8 -*-
"""파일의 구문: 어휘·범위·기능 파일을 읽어 IR(ir.Vocab, ir.World, ir.Feature)로 바꾼다.

load 가 기능 파일 하나에서 시작해 같은 폴더의 어휘와 범위(주지 않으면 small.world)를 함께 읽는다.
"""
import os
import re

from .errors import GoetheError
from .expr import Parser
from .ir import SECTIONS, Feature, Vocab, World, walk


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


def parse_world(path):
    w = World()
    for ln in read_lines(path):
        s = ln.strip()
        if not s:
            continue
        if s.startswith("world"):
            w.name = s.split()[1]
        elif s.startswith("stock"):
            m = re.match(r"stock (\w+): on_hand (\d+)$", s)
            w.stocks[m.group(1)] = int(m.group(2))
        elif s.startswith("order"):
            m = re.match(r"order (\w+): (.*)$", s)
            w.orders[m.group(1)] = [(a, int(b)) for a, b in re.findall(r"(\w+) x (\d+)", m.group(2))]
        else:
            raise GoetheError(f"세계 파일을 해석하지 못했습니다: {s}")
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
                raise GoetheError(f"효과를 해석하지 못했습니다: {eff}")
            d["effect"] = (Parser(m.group(1), v.enums).path(),
                           1 if m.group(2) == "increases" else -1,
                           Parser(m.group(3), v.enums).arith())
        v.events[nm] = d
    return v


def parse_stmts(lines):
    stmts, cur = [], None
    for s in lines:
        m = re.match(r"^([A-Z]\d+)\s+(.*)$", s)
        if m:
            cur = {"id": m.group(1), "text": m.group(2).strip(), "clauses": {}}
            stmts.append(cur)
            continue
        if s == "none":
            continue
        if cur is None:
            raise GoetheError(f"문장 번호 없이 시작한 줄: {s}")
        mc = re.match(r"^(if broken|requires|given|expect|since)\b\s*:?\s*(.*)$", s)
        if mc:
            cur["clauses"][mc.group(1)] = mc.group(2).strip()
        else:
            cur["text"] += " " + s
    return stmts


def req_set(clause):
    return {x.strip() for x in clause.split(",") if x.strip()} if clause else set()


def parse_constraint(cid, text, broken):
    m = re.match(r"^([\w, ]+?):\s*only after (\w+), at most (\d+) in total$", text)
    if not m:
        raise GoetheError(f"{cid}: 가정의 형식을 해석하지 못했습니다: {text!r}")
    emits = []
    if broken:
        emits = [x.split()[1] for x in broken.split(",") if x.strip().startswith("emit")]
    return {"id": cid, "text": text, "events": [x.strip() for x in m.group(1).split(",")],
            "after": m.group(2), "max": int(m.group(3)), "broken": broken, "broken_emits": emits}


def parse_feature(path, enums):
    f = Feature()
    f.path, f.name, f.uses, f.approval = path, None, None, "unapproved"
    f.present, headers, sec = [], {}, None
    buf = {s: [] for s in SECTIONS}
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
            else:
                raise GoetheError(f"알 수 없는 절: {ln.strip()}")
        else:
            if sec is None:
                raise GoetheError(f"절 밖에 있는 줄: {ln.strip()}")
            buf[sec].append(ln.strip())

    # assumes
    f.assumptions = []
    for s in parse_stmts(buf["assumes"]):
        opaque = s["text"].startswith("opaque:")
        broken = s["clauses"].get("if broken")
        f.assumptions.append({
            "id": s["id"], "text": s["text"], "opaque": opaque, "broken": broken,
            "constraint": None if opaque else parse_constraint(s["id"], s["text"], broken),
            "requires": req_set(s["clauses"].get("requires"))})

    # observes
    f.received, f.emitted, f.observed_state, f.timers = [], [], [], []
    for l in buf["observes"]:
        if l.startswith("timer"):
            m = re.match(r"timer\s+(\w+)\s*:\s*(.*)$", l)
            body, _, br = m.group(2).partition("; if broken:")
            f.timers.append(parse_constraint(m.group(1), body.strip(), br.strip() or None))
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
    for l in buf["lifecycle"]:
        if l.startswith("requires"):
            f.lifecycle_requires = req_set(l[len("requires"):])
            continue
        if not l.startswith("|"):
            raise GoetheError(f"lifecycle 안의 알 수 없는 줄: {l}")
        cells = [c.strip() for c in l.strip().strip("|").split("|")]
        if cells[0] == "#":
            continue
        row = {"id": cells[0], "in": [x.strip() for x in cells[1].split(",")],
               "on": [x.strip() for x in cells[2].split(",")],
               "guard": None, "guard_text": "always", "next": None, "emits": [],
               "since": [], "handler": None}
        if len(cells) == 6:
            row["kind"] = "transition"
            row["guard_text"] = cells[3]
            if cells[3] != "always":
                p = Parser(cells[3], enums)
                row["guard"] = p.bool()
                p.done()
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
                raise GoetheError(f"lifecycle #{cells[0]}: 알 수 없는 결과 {out!r}")
        else:
            raise GoetheError(f"lifecycle #{cells[0]}: 칸 수가 맞지 않습니다 ({len(cells)})")
        f.rows.append(row)

    # always
    f.invariants = []
    for s in parse_stmts(buf["always"]):
        p = Parser(s["text"], enums)
        e = p.bool()
        p.done()
        f.invariants.append({"id": s["id"], "text": s["text"], "expr": e,
                             "given": s["clauses"].get("given"),
                             "requires": req_set(s["clauses"].get("requires"))})

    # within
    f.within = []
    for s in parse_stmts(buf["within"]):
        m = re.match(r"within (\d+) seconds of (\w+)\((\w+)\):\s*(.*)$", s["text"])
        if not m:
            raise GoetheError(f"{s['id']}: within 문장을 해석하지 못했습니다")
        p = Parser(m.group(4), enums)
        e = p.bool()
        p.done()
        f.within.append({"id": s["id"], "text": s["text"], "seconds": int(m.group(1)),
                         "event": m.group(2), "var": m.group(3), "expr": e,
                         "requires": req_set(s["clauses"].get("requires"))})

    f.policy_none = all(l == "none" for l in buf["policy"])
    if not f.policy_none:
        raise GoetheError("policy 결정표는 아직 지원하지 않습니다. 지금은 none 이라고만 적을 수 있습니다.")
    f.delegated = parse_stmts(buf["delegated"])
    f.outside = parse_stmts(buf["outside"])

    # examples
    f.examples = []
    for s in parse_stmts(buf["examples"]):
        if not s["text"].startswith("trace:") or "expect" not in s["clauses"]:
            raise GoetheError(f"{s['id']}: 예시에는 trace 와 expect 가 필요합니다")
        p = Parser(s["clauses"]["expect"], enums)
        e = p.bool()
        p.done()
        f.examples.append({"id": s["id"], "trace": re.findall(r"(\w+)\((\w+)\)", s["text"]),
                           "expect": e, "expect_text": s["clauses"]["expect"]})
    return f


def find_vocab(feature_path, name):
    d = os.path.dirname(os.path.abspath(feature_path))
    for fn in sorted(os.listdir(d)):
        if fn.endswith(".goethe"):
            with open(os.path.join(d, fn), encoding="utf-8") as fh:
                first = fh.readline().split()
            if first[:2] == ["vocabulary", name]:
                return os.path.join(d, fn)
    raise GoetheError(f"어휘 {name} 을(를) 찾지 못했습니다")


def load(feature_path, world_path=None):
    with open(feature_path, encoding="utf-8") as fh:
        m = re.search(r"uses\s+(\w+)", fh.readline())
    vocab = parse_vocab(find_vocab(feature_path, m.group(1)))
    feat = parse_feature(feature_path, vocab.enums)
    if world_path is None:
        world_path = os.path.join(os.path.dirname(os.path.abspath(feature_path)), "small.world")
    world = parse_world(world_path)
    world.path = world_path
    return vocab, feat, world
