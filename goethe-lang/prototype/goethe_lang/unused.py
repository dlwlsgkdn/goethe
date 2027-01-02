# -*- coding: utf-8 -*-
"""기능과 범위가 쓰지 않는 어휘의 줄(결정 367, C-67). check 가 참고로만 알린다(unused_notes). 다만 쓰이지 않는 정의가 어휘에 없는 것을
읽으면 읽을 때의 오류다(결정 386, C-70). 탐색이 계산하면 읽지 못할 식도 여기서 함께 본다(broken_reads, 결정 392, 403, 409, 412, 416).

어휘는 여러 기능이 함께 쓰므로 한 기능이 쓰지 않는 줄이 있는 것은 잘못이 아니다. 다만 그 줄은 지워도 이 기능과 범위의 check 의 답이
그대로라, 무엇을 정한 것으로 읽히는데 아무것도 정하지 않는다(원칙 1). 보는 줄은 type, entity, define, event 와, 쓰는 엔티티의 필드다.
쓰지 않는 엔티티는 이름 하나로 적고 그 필드는 따로 적지 않는다.

쓰는 것은 기능과 범위에서 시작해 따라간다. 갈리지 않으면 쓴다고 본다(필드는 주인을 가리지 않고 이름으로 보고, 범위가 값을 적은 필드도
쓴 것이다). 그래서 알리는 줄은 모두 지워도 되는 줄이고, 지워도 되는 줄을 모두 알린다는 뜻은 아니다.
"""
import os
import re

from .core import EACH, expand
from .errors import GoetheError
from .ir import walk
from .numeric import Units, param_kinds, places
from .reading import FAIL, Reader
from .registry import diag, part
from .syntax import emitted_used, feature_exprs, read_lines, rel

WORDS = ("type", "entity", "define", "event")


def declarations(path):
    """어휘 파일의 선언 [(갈래, 이름, 줄, 글)]. 필드의 갈래는 field 이고 이름은 (엔티티, 필드)다. 글은 머리나 필드의 줄이다."""
    out, entity = [], None
    for ln in read_lines(path):
        words = ln.split()
        if not words:
            continue
        if not ln[0].isspace():
            m = re.match(r"(\w+)\s+(\w+)", ln)
            entity = m.group(2) if m and m.group(1) == "entity" else None
            if m and m.group(1) in WORDS:
                out.append((m.group(1), m.group(2), ln.no, ln))
        elif entity is not None and ":" in ln:
            out.append(("field", (entity, ln.partition(":")[0].strip()), ln.no, ln))
    return out


def unit_exprs(f):
    """함수나 결정표 f 에 적힌 식들. 결정표는 머리 행의 식과 펼친 행의 조건도 든다."""
    return [f.requires] + [h["expr"] for h in getattr(f, "heads", ())] + [b[k] for b in f.branches for k in ("cond", "value")] + \
        [s["expr"] for s, _, _ in f.claims()]


class Used:
    """기능과 범위에서 시작해 따라간 어휘의 선언들. seen 은 {(갈래, 이름)}, fields 는 식이 읽는 필드의 이름, values 는 식에 나온 맨 이름."""

    def __init__(self, vocab, feat, world, told=()):
        self.v, self.decls = vocab, declarations(vocab.path)
        self.known = {(k, nm): text for k, nm, _, text in self.decls}
        self.seen, self.fields, self.values = set(), set(), set()
        self.start(feat, world)
        for no in told:     # 다른 진단이 이미 가리킨 줄. 지우면 그 진단이 없어지므로 쓰는 줄로 본다(닫힘 검사는 부르지 않는 정의의 근거도 본다)
            above = [(k, nm) for k, nm, at, _ in self.decls if at <= no]
            if above:
                self.need(*above[-1])
        while self.close() or self.spelled() or self.moved(world):
            pass

    def need(self, kind, name):
        """선언 하나를 쓴다. 처음이면 그 줄이 적은 이름과 본문을 따라간다."""
        if (kind, name) in self.seen or (kind, name) not in self.known:
            return False
        self.seen.add((kind, name))
        if kind == "field":
            self.need("entity", name[0])
            self.names(self.known[kind, name].partition(":")[2])
        elif kind in ("define", "event"):
            self.names(re.sub(r"^\w+\s+\w+", "", self.known[kind, name]))
            d = self.v.defines.get(name) if kind == "define" else self.v.events.get(name)
            if kind == "define":
                self.read((d or {}).get("expr"))
            elif (d or {}).get("effect"):
                eff = d["effect"]
                self.read([eff["target"], eff["amount"]])
                self.need("field", (eff.get("kind"), eff["field"]))
        return True

    def names(self, text):
        """줄의 글에 나온 타입과 엔티티(소문자로 적은 매개변수도)."""
        for w in re.findall(r"\w+", text):
            self.need("type", w)
            self.need("entity", w)
            if w in self.v.names.lookups:
                self.need("entity", self.v.names.lookups[w])

    def read(self, x):
        """식 x(나 식의 목록)가 읽는 이름들. 식이 아닌 짝((for every 의 이름, 모음), (엔티티, 필드), 예시의 값들)은 넘기지 않는다. 그 첫 칸은
        사람이 지은 이름이라 식의 표지와 같을 수 있다. 예전에는 기능과 함수가 든 튜플을 모두 식으로 읽어, oneof 라는 이름에서 멈추고
        예시에 적은 사건 count 나 listof 의 인스턴스와 이름이 같은 사건이나 필드를 쓴다고 보았다(평가 반복 56바퀴의 56-1, C-110)."""
        for n in walk(x):
            tag = n[0]
            if tag in ("lookup", "ents") and len(n) == 3:
                self.need("entity", n[1])
                if tag == "ents":
                    self.values.update(n[2] or ())
            elif tag == "listof":
                self.fields.add(n[1])
            elif tag == "field" and len(n) == 3:
                self.fields.add(n[2])
            elif tag == "call" and len(n) >= 3:
                self.need("define", n[1])
            elif tag == "count":
                self.need("event", n[1])
            elif tag == "var" and len(n) == 2:
                self.values.add(n[1])
            elif tag == "oneof":
                self.values.update(y for y in n[2] if isinstance(y, str))

    def start(self, feat, world):
        v = self.v
        self.need("entity", v.subject)
        if v.state_field:
            self.need("field", (v.subject, v.state_field))
        cons = [a["constraint"] for a in feat.assumptions if a.get("constraint")] + feat.timers
        events = list(feat.received) + list(feat.emitted) + [e for c in cons for e in c["events"] + [c["after"]] + c["broken_emits"]]
        events += sorted(emitted_used(feat))       # 행과 opaque 가정이 내보내는 것. emitted 에 빠뜨렸으면 닫힘 검사의 오류다
        events += [e for r in feat.rows for e in r["on"]]       # 행이 받는 것. received 에 빠뜨렸으면 닫힘 검사의 오류다
        for e in events:
            self.need("event", e)
        for nm in feat.observed_state:
            self.need("field", tuple(nm.partition(".")[::2]))
        self.read([e for e, _, _ in feature_exprs(v, feat)])
        for r in feat.rows:
            self.fields.update(u["field"] for u in r.get("does", []))
        for d in (getattr(v, "functions", None) or {}).values():        # 같은 폴더에서 부른 함수와 결정표
            f = d["function"]
            self.names(" ".join([str(f.result)] + [str(t) for t in f.ptypes.values()]))
            self.read(unit_exprs(f))
        for ty in world.value_lines:
            self.need("type", ty)
        for at in world.bound_lines:
            self.need("field", at)
        for kind, recs in world.ents.items():
            self.need("entity", kind)
            for rec in recs.values():
                for nm in rec["fields"]:
                    self.need("field", (kind, nm))
                if rec["items"]:        # '<이름> x <수>' 의 항목은 목록 필드의 엔티티의 필드를 모두 적은 것이다
                    lst = v.entities[kind].list_field()
                    self.need("field", (kind, lst))
                    elem = v.entities[kind].spec(lst)[1]
                    for nm, _ in v.entities[elem].fields:
                        self.need("field", (elem, nm))

    def close(self):
        """식이 읽는 이름의 필드를, 쓰는 엔티티마다 쓴다."""
        return any([self.need("field", (e, nm)) for k, e in list(self.seen) if k == "entity" for nm in self.fields])

    def spelled(self):
        """식에 나온 열거 값을 적은 줄. 쓰는 줄 가운데 그 값을 적은 것이 없으면 그 값을 적은 줄을 모두 쓴다."""
        said = {(k, nm): set(re.findall(r"[\w.-]+", text.partition("one of")[2])) for (k, nm), text in self.known.items()
                if "one of" in text}
        have = set().union(*(vals for key, vals in said.items() if key in self.seen))
        lost = (self.values & self.v.enums) - have
        return any([self.need(*key) for key, vals in said.items() if vals & lost])

    def moved(self, world):
        """범위에 적지 않은 수 필드가 0 에서 시작하는 것은 어느 사건의 effect: 가 그 필드를 바꾸기 때문이다(syntax.check_world). 쓰는
        사건 가운데 그 필드를 바꾸는 것이 없으면 바꾸는 사건을 쓴다. 지우면 범위가 오류가 된다."""
        by = {}
        for nm, d in self.v.events.items():
            if d.get("effect"):
                by.setdefault((d["effect"].get("kind"), d["effect"]["field"]), []).append(nm)
        return any([self.need("event", nm) for (kind, f), names in by.items()
                    if any(f not in rec["fields"] for rec in world.ents.get(kind, {}).values())
                    and not any(("event", nm) in self.seen for nm in names) for nm in names])


def read_places(vocab, feat, reader):
    """기능의 식마다 (식, 묶인 이름의 꼴, 수를 담는가, 자리). numeric.places 의 자리(어휘의 것은 빼고)와, 거기 없는 for every 의 모음이다."""
    me = ("entity", vocab.subject)
    envs, loops, numbers, colls = {}, {}, set(), []     # 식을 담은 것(id)마다 묶인 이름, 그것을 도는 for every, 수를 담는 does
    for r in feat.rows:
        env = {vocab.subject_var: me}
        env.update({x["name"]: reader.typed(x["type"]) for e in r["on"] for x in (vocab.events.get(e) or {}).get("values", [])})
        envs[id(r)] = env
        if r.get("form") != 2 or r["kind"] != "transition":
            continue
        numbers |= {id(u) for u in r["does"] if (vocab.subject, u["field"]) not in vocab.bool_fields | vocab.enum_fields}
        for x, held in [(u, [u]) for u in r["does"]] + [(s, s["args"]) for s in r["sends"]]:
            envs.update({id(h): env for h in held})
            if x["foreach"]:
                loops.update({id(h): x["foreach"] for h in held})
                colls.append((x["foreach"][1], env, False, {"file": rel(feat.path), "role": "feature", "section": getattr(
                    feat, "table", "lifecycle"), "row": r["id"], "line": r.get("line")}))
    out = []
    for (holder, key), _, at, _ in places(vocab, feat):
        if at["role"] == "vocabulary":
            continue
        env = {holder["var"]: me} if at["section"] == "within" else envs.get(id(holder), {})
        if id(holder) in loops:
            var, over = loops[id(holder)]
            one = reader.each(over, env, "feature", [])
            env = dict(env, **{var: None if one == FAIL else one})
        out.append((holder[key], env, id(holder) in numbers, at))
    return out + colls


def effect_reads(vocab, feat, reader, free):
    """사건의 효과에서 읽지 못한 것들 [(목록, 자리)]. 효과는 내보내는 행이 넘긴 것으로 읽는다(model.Model.step). 이름을 넘긴 행은 이름으로
    찾는 효과(room of room cap)를 읽고, 개체를 넘긴 행은 필드를 읽는다. 이 기능이 내보내지 않는 사건은 읽지 못하는 것이
    가장 적은 쪽으로 읽고(Reader.passed), 그 효과는 이 범위에 어떤 이름이 있는지와 떼어 읽는다(free, 결정 416, 422)."""
    out, me, sent = [], ("entity", vocab.subject), set()

    def read(d, env, by):
        eff = d["effect"]
        return (by.read(eff["target"], env, "target") + by.read(eff["amount"], env, "effect", number=True),
                {"file": rel(vocab.path), "role": "vocabulary", "line": getattr(eff["text"], "no", None)})
    for t in expand(feat, vocab).transitions:
        row = {"file": rel(feat.path), "role": "feature", "section": getattr(feat, "table", "lifecycle"), "row": t.id, "line": t.line}
        for e in t.emits:
            d = vocab.events.get(e.event) or {}
            if not d.get("effect"):
                continue
            sent.add(e.event)
            env = {vocab.subject_var: me}
            env.update({x["name"]: reader.typed(x["type"]) for evn in t.cond.events
                        for x in (vocab.events.get(evn) or {}).get("values", [])})
            if e.foreach and t.form == 2:
                env[e.foreach[0]] = reader.each(e.foreach[1], env, "feature", [])
            elif e.foreach:     # 6칸 행의 per line
                env[e.foreach[0]] = reader.member(me, e.foreach[1], []) and ("item", vocab.entities[vocab.subject].spec(e.foreach[1])[1], vocab.subject)
            given = {p: (src, env[e.foreach[0]] if src is EACH else reader.sort(src, env, "feature", [])) for p, src in e.args + e.values}
            held = {p: None if s == FAIL else s for p, (_, s) in given.items()}
            lost, at = read(d, dict({vocab.subject_var: me} if t.form == 2 else env, **held), reader)
            named = []
            reader.named(lost, given, "사건", e.event, env, named)
            out += [(named, row), ([x for x in lost if x.kind != "param"], at)]
    for evn, d in vocab.events.items():
        if d["effect"] and evn not in sent:
            values = {x["name"]: reader.typed(x["type"]) for x in d.get("values", [])}

            def env(given, d=d, values=values):
                return dict({vocab.subject_var: me}, **dict(zip(d["params"], given)), **values)
            given = free.passed([vocab.names.lookups.get(p) for p in d["params"]], lambda by, x, d=d: read(d, env(x), by)[0])
            out.append(read(d, env(given), free))
    return out


LOST = ("field", "value", "define")       # 어휘에 없는 필드와 정의(결정 386)


def unread(reader, name, given):
    """정의 name 에 꼴 given 을 넘기면 읽지 못하는 것들. 그 정의가 부르는 정의까지 본다. 부르는 정의가 넘겨받아 읽지 못한 것(param)은
    name 이 넘긴 것의 잘못으로 이미 들어 있다(Reader.named)."""
    _, lost = reader.body(name, given)
    return lost + [x for key, (_, more) in reader.bodies.items() if key != (name, given) for x in more if x.kind != "param"]


def broken_reads(vocab, feat, world):
    """탐색이 계산하면 읽지 못할 식의 오류들. load 가 모아 낸다. 기능의 식과 사건의 효과와 정의의 본문은 탐색이 계산하든 아니든 같은 코드와
    글의 오류다(결정 392, 403, 409, 412. 읽는지는 reading.Reader 가 정한다). 예전에는 탐색이 계산할 때만 났고, 앞의 조건이 늘 거짓인
    whenever 의 뒤처럼 한 번도 계산하지 않은 식은 통과했다. 정의의 본문은 부르는 곳이 넘긴 것으로 읽는다. 쓰이지 않는 정의가 어휘에 없는
    것을 읽으면 정의마다 unused-define 하나다(결정 386, C-70). 이 기능이 쓰지 않는 정의와 사건은 이 범위에 어떤 이름이 있는지와 떼어
    읽는다(free, 결정 416, 422). 그 이름은 이 기능의 것이고, 그 선언은 다른 기능이 다른 범위에서 쓴다."""
    out, told, reader, free = [], set(), Reader(vocab, world), Reader(vocab, world, used=False)

    def add(lost, at):
        for x in lost:      # 한 줄의 같은 이름은 한 번만 알린다(행의 여러 칸)
            err, where, params = x.error, x.error.diagnostics[0].at, x.error.diagnostics[0].params
            key = (at["file"], at["line"], "define" if x.kind == "define" else "field", x.name or str(err))
            if where["file"] is not None:       # 범위의 줄을 가리키는 것(reading.absent_error). 여러 식이 찾아도 한 번이고, 첫 식의 줄을 함께 적는다
                key = (where["line"], *(params[k] for k in ("order", "entity", "sku")))
                err = GoetheError("unknown-stock", where, **dict(params, text=f"{params['text']}({os.path.basename(at['file'])}:{at['line']})"))
            if key not in told:
                told.add(key)
                out.append(err.locate(**at))
    found = [(reader.read(e, env, number=number), at) for e, env, number, at in read_places(vocab, feat, reader)]
    found += effect_reads(vocab, feat, reader, free)
    # 기능이 부르지 않는 정의는 개체나 이름 가운데 읽지 못하는 것이 가장 적은 쪽을 넘긴 것으로 본다(Reader.passed). 다른 정의가 부르는 것은 그
    # 정의가 넘긴 것으로 먼저 본다
    inner = {nm: {n[1] for n in walk(d["expr"]) if n[0] == "call"} for nm, d in vocab.defines.items()}
    for roots in (True, False):
        for nm, d in vocab.defines.items():
            if not any(n == nm for n, _ in [*reader.bodies, *free.bodies]) and not (roots and any(nm in x for x in inner.values())):
                kinds = param_kinds(d, vocab)
                free.body(nm, free.passed([kinds.get(p) for p in d["params"]], lambda by, x, nm=nm: unread(by, nm, x)))
    feat.idle_defines = set(vocab.defines) - {n for n, _ in reader.bodies}      # 탐색도 이 정의들은 범위의 이름과 떼어 본다(explore.passed_over)
    bodies = [*reader.bodies.items(), *free.bodies.items()]
    seen = Used(vocab, feat, world).seen if any(lost for _, (_, lost) in bodies) else ()
    for nm, d in vocab.defines.items():
        at = {"file": rel(vocab.path), "role": "vocabulary", "line": d["line"]}
        got = [x for (n, _), (_, lost) in bodies if n == nm for x in lost if x.kind != "param"]
        lost = list(dict.fromkeys((x.kind, x.owner, x.name) for x in got if x.kind in LOST))
        if lost and ("define", nm) not in seen:
            what = [part("unused-define", kind, name=name, **({} if kind == "define" else {"entity": owner})) for kind, owner, name in lost]
            out.append(GoetheError("unused-define", at, name=nm, what=", ".join(what)))
        else:
            add(got, at)
    for lost, at in found:
        add(lost, at)
    return out


def unused_notes(vocab, feat, world, told=()):
    """told 는 앞의 진단들이다. 쓰지 않는 줄이 있으면 참고 하나(vocabulary-unused)."""
    used = Used(vocab, feat, world, [d["location"]["line"] for d in told
                                     if d["location"]["role"] == "vocabulary" and d["location"]["line"]])
    lost = [(k, nm, no) for k, nm, no, _ in used.decls
            if (k, nm) not in used.seen and not (k == "field" and ("entity", nm[0]) not in used.seen)]
    if not lost:
        return []
    at = {"file": rel(vocab.path), "role": "vocabulary"}
    names = [f"{nm[0]}.{nm[1]}" if k == "field" else f"{k} {nm}" for k, nm, _ in lost]
    return [diag("vocabulary-unused", dict(at, line=lost[0][2]), feature=feat.name, world=world.name, vocab=vocab.name,
                 n=len(lost), names=", ".join(names), lines=[no for _, _, no in lost])]
