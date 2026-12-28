# -*- coding: utf-8 -*-
"""기능과 범위가 쓰지 않는 어휘의 줄(결정 367, C-67). check 가 참고로만 알린다(unused_notes). 다만 쓰이지 않는 정의가 어휘에 없는 것을
읽으면 읽을 때의 오류다(결정 386, C-70). 탐색이 읽지 못할 이름과 필드와 정의를 읽는 식도 여기서 함께 본다(broken_reads, 결정 392, 403,
409).

어휘는 여러 기능이 함께 쓰므로 한 기능이 쓰지 않는 줄이 있는 것은 잘못이 아니다. 다만 그 줄은 지워도 이 기능과 범위의 check 의 답이
그대로라, 무엇을 정한 것으로 읽히는데 아무것도 정하지 않는다(원칙 1). 보는 줄은 type, entity, define, event 와, 쓰는 엔티티의 필드다.
쓰지 않는 엔티티는 이름 하나로 적고 그 필드는 따로 적지 않는다.

쓰는 것은 기능과 범위에서 시작해 따라간다. 갈리지 않으면 쓴다고 본다(필드는 주인을 가리지 않고 이름으로 보고, 범위가 값을 적은 필드도
쓴 것이다). 그래서 알리는 줄은 모두 지워도 되는 줄이고, 지워도 되는 줄을 모두 알린다는 뜻은 아니다.
"""
import re

from .errors import GoetheError
from .numeric import (Units, callee, effect_env, instance_env, instance_error, param_kinds, path_error, places,
                      value_env)
from .registry import diag, part
from .syntax import emitted_used, read_lines, rel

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


def nodes(x):
    """사전, 목록, 튜플 안에 든 모든 튜플(식의 노드를 포함한다)."""
    if isinstance(x, dict):
        x = list(x.values())
    if isinstance(x, tuple) and x:
        yield x
    if isinstance(x, (list, tuple, set, frozenset)):
        for y in x:
            yield from nodes(y)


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
        """식이나 식을 담은 것 x 가 읽는 이름들."""
        for n in nodes(x):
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
        self.read(vars(feat))
        for r in feat.rows:
            self.fields.update(u["field"] for u in r.get("does", []))
        for d in (getattr(v, "functions", None) or {}).values():        # 같은 폴더에서 부른 함수와 결정표
            f = d["function"]
            self.names(" ".join([str(f.result)] + [str(t) for t in f.ptypes.values()]))
            self.read(vars(f))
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


def missing(vocab, e, env, bound, world, place="feature"):
    """식 e 가 읽지 못하는 것의 목록(적힌 차례, 겹침 없이). 어휘에 없는 것: 필드 ("field", 엔티티, 필드), 엔티티가 아닌 값에 붙인 필드
    ("value", 그 값, 필드), 정의 ("define", 이름), 이름 ("name", 이름), 모음의 자리의 이름 ("collection", 이름). 어휘에는 있지만 정의에
    넘겨야만 읽는 다른 인스턴스의 필드(결정 403): 대상이 아닌 인스턴스에 붙인 것 ("instance", 인스턴스, 엔티티, 필드), 다른 엔티티를
    가리키는 경로에 붙인 것 ("path", 경로, 엔티티, 필드). 개체와 그 이름을 바꿔 쓴 것(결정 409): 이름을 그대로 넘겨받은 정의가 읽는
    필드 ("argument", 필드), 이미 개체인 변수를 열쇠로 쓴 조회 ("lookup", 찾는 엔티티, 그 개체).

    env 는 {변수: 엔티티}(numeric.places)이고, 그 가운데 bound 만 묶인 이름이다(나머지는 범위의 인스턴스). place 는 식이 적힌 곳이다.
    feature 와 effect(효과의 양)에서는 가리키는 경로를 한 겹 읽고(결정 262), define(정의의 본문)과 target(효과의 대상)에서는 읽지 못한다.
    같은 폴더의 함수와 결정표는 feature 에서만 부른다(C-54 가). 이름과 필드를 푸는 차례는 탐색(model.ev)과 같다. 주인이 무엇인지
    모르는 필드는 보지 않는다. 안쪽을 읽지 못하면 그것만 알린다."""
    units, out = Units(vocab, None), []
    kinds = {}
    for k, recs in world.ents.items():
        for i in recs:
            kinds.setdefault(i, []).append(k)

    def field(x, env, bound):
        """필드의 식 x(<주인>.<필드>)를 읽지 못하는 까닭. 읽으면 None, 모르면 None 이다. 주인은 이미 읽었다."""
        base, name = x[1], x[2]

        def lost(kind):     # 엔티티 kind 에 없는 필드면 그것부터 알린다. 넘겨 읽으라는 글은 있는 필드에만 맞는다
            return ("field", kind, name) if name != "id" and vocab.entities[kind].spec(name) is None else None
        if base[0] == "var" and base[1] not in bound:
            n = base[1]
            if vocab.subject not in kinds.get(n, ()):
                return lost(kinds[n][0]) or ("instance", n, kinds[n][0], name) if n in kinds else ("value", n, name)
        if base[0] == "field":
            above = units.entity(base[1], env)
            spec = vocab.entities[above].spec(base[2]) if above else None
            if spec is not None and spec[0] == "ref" and (place in ("define", "target") or base[1][0] == "field"):
                return lost(spec[1]) or ("path", base, spec[1], name)
            if spec is not None and spec[0] not in ("ref", "list"):     # 수나 열거 값에 붙인 필드(box.n.total)
                return ("value", f"{above}.{base[2]}", name)
        if base[0] == "var" and isinstance(env.get(base[1]), tuple):    # 받은 값에 붙인 필드
            return ("value", base[1], name)
        owner = units.entity(base, env)
        return lost(owner) if owner else None

    def visit(x, env, bound):
        """식 x 를 안쪽부터 본다. 다 읽으면 True."""
        if isinstance(x, list):
            return all([visit(y, env, bound) for y in x])
        if not isinstance(x, tuple) or not x:
            return True
        tag, got = x[0], None
        if tag in ("forall", "forsome", "sum"):
            var, over, inner = (x[1], x[2], x[3:]) if tag != "sum" else (x[2], x[3], (x[1], x[4]))
            fine = visit(over, env, bound)
            env = dict(env, **{var: units.coll_entity(over, env)})
            return visit(list(inner), env, bound | {var}) and fine
        if tag == "var":
            n = x[1]
            if n not in bound and n not in kinds and n not in vocab.enums and n not in ("yes", "no"):
                got = ("name", n)
        elif tag == "pathcoll" and x[1][0] == "var":
            if not visit(x[1], env, bound):
                out[-1] = ("collection", x[1][1])
                return False
        elif not all([visit(y, env, bound) for y in x[1:]]):
            return False
        elif tag == "field":
            got = field(x, env, bound)
        elif tag == "listof":
            owner = units.coll_entity(x[2], env)
            if owner and vocab.entities[owner].spec(x[1]) is None:
                got = ("field", owner, x[1])
        elif tag == "call" and x[1] in vocab.defines:
            d = vocab.defines[x[1]]
            lost = named_read(vocab, x[1], [p for p, a in zip(d["params"], x[2]) if a[0] == "var" and a[1] not in bound
                                            and a[1] in kinds and vocab.subject not in kinds[a[1]]])
            got = lost and ("argument", lost)
        elif tag == "call" and not (place == "feature" and callee(vocab, x[1])):
            got = ("define", x[1])
        elif tag == "lookup" and x[2][0] == "var" and x[2][1] in bound and isinstance(env.get(x[2][1]), str):
            # 탐색의 글은 처음 셈한 개체를 보인다. 여기서는 범위의 첫 개체이고, 없으면(목록의 항목) 그 변수의 이름이다
            of = env[x[2][1]]
            got = ("lookup", x[1], next(((of, i) for i in world.ents.get(of, {})), x[2][1]))
        if got is not None:
            out.append(got)
        return got is None
    visit(e, env, frozenset(bound))
    return list(dict.fromkeys(out))


def named_read(vocab, name, params, seen=()):
    """정의 name 의 매개변수 params 에 개체가 아니라 인스턴스의 이름을 넘기면 본문이 처음 읽지 못하는 필드. 그 정의가 다시 그대로 넘긴
    정의의 본문도 본다. 필드를 읽지 않으면(이름끼리 견주기만 함) 탐색도 멈추지 않으므로 None 이다."""
    if not params or (name, *params) in seen:
        return None
    seen = (*seen, (name, *params))

    def first(x, named):
        if isinstance(x, list):
            return next((got for y in x for got in [first(y, named)] if got), None)
        if not isinstance(x, tuple) or not x:
            return None
        if x[0] in ("forall", "forsome", "sum"):    # 도는 변수의 이름이 매개변수와 같으면 그 안에서는 개체다
            var, over, inner = (x[1], x[2], x[3:]) if x[0] != "sum" else (x[2], x[3], (x[1], x[4]))
            return first(over, named) or first(list(inner), [p for p in named if p != var])
        if x[0] == "field" and x[1][0] == "var" and x[1][1] in named:
            return x[2]
        got = first(list(x[1:]), named)
        if got is None and x[0] == "call" and x[1] in vocab.defines:
            inner = vocab.defines[x[1]]["params"]
            got = named_read(vocab, x[1], [p for p, a in zip(inner, x[2]) if a[0] == "var" and a[1] in named], seen)
        return got
    return first(vocab.defines[name]["expr"], params)


def misread(vocab, kind, *names):
    """missing 의 하나의 오류. 탐색이 계산할 때(model.ev)와 코드도 글도 같다."""
    if kind in ("name", "collection"):
        return GoetheError("unknown-name", name=names[0], **({} if kind == "name" else {"form": kind}))
    if kind == "define":
        return GoetheError("unknown-define", name=names[0])
    if kind == "path":
        return path_error(names[2], names[0], names[1])
    if kind == "instance":
        return instance_error(names[2], names[0], vocab.subject, names[1])
    if kind == "lookup":
        return GoetheError("unknown-instance", kind=names[0], name=names[1])
    return GoetheError("unknown-field", name=names[-1])


def read_places(vocab, feat, world):
    """식마다 (식, 환경, 묶인 이름들, 갈래, 자리). numeric.places 의 자리(정의의 본문은 빼고)와, 거기 없는 for every 의 모음과 효과의
    대상이다. 갈래는 missing 의 place 다. 행의 환경에는 인스턴스가 없어(numeric.value_env) 모두 묶인 이름이다."""
    out, inst = [], instance_env(vocab, feat, world)
    for (holder, key), env, at, who in places(vocab, feat, world):
        if at["role"] == "feature":
            bound = {"always": (), "examples": (), "within": (holder.get("var"),)}.get(at["section"], env)
            out.append((holder[key], env, bound, "feature", at))
    for d in vocab.events.values():
        eff = d["effect"]
        if eff:
            env = effect_env(vocab, d, inst, getattr(feat, "new_table", False))
            bound = {vocab.subject_var, *d["params"], *(x["name"] for x in d.get("values", []))}
            at = {"file": rel(vocab.path), "role": "vocabulary", "line": getattr(eff["text"], "no", None)}
            out += [(eff["target"], env, bound, "target", at), (eff["amount"], env, bound, "effect", at)]
    table = getattr(feat, "table", "lifecycle")
    for r in feat.rows:
        loops = [x["foreach"][1] for x in r.get("does", []) + r.get("sends", []) if x.get("foreach")]
        if loops and r.get("form") == 2 and r["kind"] == "transition":
            env = value_env(vocab, r)
            out += [(c, env, env, "feature", {"file": rel(feat.path), "role": "feature", "section": table, "row": r["id"],
                                              "line": r.get("line")}) for c in loops]
    return out


LOST = ("field", "value", "define")       # 어휘에 없는 필드와 정의(결정 386)


def broken_reads(vocab, feat, world):
    """탐색이 읽지 못할 식의 오류들. load 가 모아 낸다. 기능의 식과 사건의 효과와 정의의 본문은 탐색이 계산하든 아니든 탐색이 계산할 때와
    같은 코드와 글의 오류다: 어휘에 없는 필드와 정의(결정 392, C-72), 모르는 맨 이름과 정의에 넘겨야만 읽는 다른 인스턴스의 필드(결정
    403, C-73), 정의의 인자로 그대로 넘긴 인스턴스의 이름과 이미 개체인 변수를 다시 찾는 조회(결정 409, C-74). 예전에는 탐색이 계산할
    때만 났고, 앞의 조건이 늘 거짓인 whenever 의 뒤처럼 한 번도 계산하지 않은 식은 통과했다. 쓰이지 않는 정의가 어휘에 없는 것을 읽으면
    정의마다 unused-define 하나다(결정 386, C-70)."""
    out, told = [], set()

    def add(got, at):
        for kind, *names in got:
            # 한 줄의 같은 이름은 한 번만 알린다(행의 여러 칸)
            key = (at["file"], at["line"], *(("field", names[-1]) if kind in ("field", "value", "argument") else (kind, *names)))
            if key not in told:
                told.add(key)
                out.append(misread(vocab, kind, *names).locate(**at))
    found = {nm: missing(vocab, d["expr"], kinds, kinds, world, "define") for nm, d in vocab.defines.items()
             for kinds in [param_kinds(d, vocab)]}
    seen = Used(vocab, feat, world).seen if any(found.values()) else ()
    for nm, got in found.items():
        at = {"file": rel(vocab.path), "role": "vocabulary", "line": vocab.defines[nm]["line"]}
        lost = [x for x in got if x[0] in LOST]
        if lost and ("define", nm) not in seen:
            what = [part("unused-define", x[0], name=x[-1], **({} if x[0] == "define" else {"entity": x[1]})) for x in lost]
            out.append(GoetheError("unused-define", at, name=nm, what=", ".join(what)))
        else:
            add(got, at)
    for e, env, bound, place, at in read_places(vocab, feat, world):
        add(missing(vocab, e, env, bound, world, place), at)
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
