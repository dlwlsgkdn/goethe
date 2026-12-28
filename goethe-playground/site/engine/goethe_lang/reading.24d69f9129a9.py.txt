# -*- coding: utf-8 -*-
"""탐색이 계산하면 읽지 못해 멈출(종료 코드 2) 식을, 계산하지 않고 찾는다(결정 392, 403, 409, 412, 416, 422).

식을 탐색(model.ev)과 같은 차례로 걸으며 값 대신 값의 꼴을 셈한다. 정의는 넘긴 값의 꼴마다 본문을 걷는다. 그래서 읽는지는 꼴의 목록이
아니라 규칙 하나로 정해진다: 어떤 값에서든 멈출 식이면 알리고, 값에 따라 멈추거나 멈추지 않는 식(이름 타입의 필드로 찾는 조회 따위)은
알리지 않는다. 필드의 값은 범위가 적은 것이고(이름과 참조의 필드는 탐색이 바꾸지 않는다), 조건의 앞쪽이 거짓이라 탐색이 넘기는 뒤쪽도 걷는다.

값의 꼴은 다음이다. 모르면 None 이고, 모르는 것은 알리지 않는다.
  ("entity", 엔티티)          개체. 표의 대상과 그 인스턴스, 모음을 도는 변수, '<엔티티> of …' 가 찾은 것
  ("item", 엔티티, 주인)       주인인 엔티티의 목록의 항목. 이름이 없다
  ("ref", 엔티티, 지났는가, 적힌 것들)  다른 엔티티를 가리키는 필드의 값. 개체가 아니라 그 이름이다. 셋째는 다른 필드를 지나 읽었는가다(두 겹)
  ("name", 엔티티들, 이름)     그 밖의 이름: 대상이 아닌 인스턴스, .id. 이름을 모르면 None 이다
  ("word", 값들)              열거 값과 yes, no
  ("text", 적힌 것들)          그 밖의 글: 이름 타입의 필드. 이름의 글자와 이은 글은 값을 모른다(None)
  ("list", 엔티티, 주인), ("num",), ("truth",)
적힌 것은 범위가 필드에 적은 값 하나하나의 (개체의 엔티티, 개체의 이름, 값)이다. 못 찾은 조회가 범위의 줄을 가리키는 데 쓴다.
"""
from collections import namedtuple
from itertools import product

from .errors import GoetheError
from .ir import ITEM
from .numeric import YESNO, param_kinds, rel, show, value_kind
from .registry import part

NUM, TRUTH, TEXT, FAIL = ("num",), ("truth",), ("text", None), ("fail",)     # FAIL 은 안쪽을 읽지 못한 식. 그 바깥은 보지 않는다
WRITTEN = {"ref", "name", "word", "text"}       # 탐색의 값이 글(str)인 꼴

# 읽지 못한 것 하나. kind 는 field(엔티티 owner 에 없는 필드), value(엔티티가 아닌 값 owner 에 붙인 필드), define(없는 정의), param(이름을
# 넘겨받은 매개변수 owner 에 붙인 필드. 부른 쪽이 argument 로 바꾼다), 그 밖은 other 다
Lost = namedtuple("Lost", "kind name owner error")


def spelled(e):
    """글에 적는 식. function 은 model 을, model 은 이 모듈을 부르므로 여기서 부른다."""
    from . import function
    return function.spelled(e)


def path_error(name, path, ref):
    """다른 엔티티 ref 를 가리키는 경로 path 에 바로 붙인 .name."""
    return GoetheError("unknown-field", name=name, form="path", path=show(path), entity=ref, lookup=ref.lower())


def instance_error(name, iid, subject, kind):
    """표의 대상 subject 가 아닌 엔티티 kind 의 인스턴스 iid 에 바로 붙인 .name."""
    return GoetheError("unknown-field", name=name, form="instance", instance=iid, subject=subject, entity=kind,
                       lookup=kind.lower())


def argument_error(name, arg, kind, noun, callee):
    """개체를 받는 정의나 사건(noun callee)에 엔티티 kind 의 이름인 값 arg 를 넘겨 .name 을 읽지 못한 것(결정 411)."""
    return GoetheError("unknown-field", name=name, form="argument-call" if arg[0] == "call" else "argument", text=spelled(arg),
                       entity=kind, lookup=kind.lower(), noun=noun, callee=callee)


def lookup_error(kind, key, got):
    """'<kind> of <key>' 의 key 가 꼴 got 이라 kind 의 이름이 아닌 것(결정 411, 412)."""
    entity = None if got[0] in ("word", "text") else got[1][0] if got[0] == "name" else got[1]
    more = {"form": "word"} if entity is None else \
        {"form": "entity" if entity == kind and got[0] in ("entity", "item") else "other", "entity": entity}
    return GoetheError("unknown-instance", kind=kind, name=spelled(key), lookup=kind.lower(), **more)


def absent_error(world, subject, held, kind, key):
    """범위의 필드에 적힌 것 held 가 범위에 없는 kind 의 이름이라 '<kind> of <key>' 가 찾지 못한 것. 고칠 곳은 범위의 그 줄이다(결정 416).
    목록의 항목을 견주는 lint.check_world_stocks 와 같은 코드이고, 어느 식이 찾는지를 덧붙인다."""
    owner, iid, value = held
    who, what = ("주문", "재고") if subject == "Order" == owner and kind == "Stock" else (owner, kind)
    at = {"file": rel(world.path), "role": "world", "line": getattr(world.ents[owner][iid].get("line"), "no", None)}
    return GoetheError("unknown-stock", at, form="looked", world=world.name, subject=who, order=iid, entity=what, sku=value, text=spelled(key))


def kind_error(piece, e):
    return GoetheError("expr-kind", reason=part("expr-kind", piece, text=spelled(e)))


class Reader:
    """어휘와 범위에서 식을 읽어 본다. bodies 는 {(정의, 넘긴 꼴들): (결과의 꼴, 읽지 못한 것들)}이다. used 는 이 기능이 쓰는 식인가다. 쓰지
    않는 정의와 사건의 식은 다른 기능이 다른 범위에서 계산하므로, 찾는 이름이 이 범위에 없거나 다른 엔티티의 것인 조회는 알리지 않는다(결정 416, 422)."""

    def __init__(self, vocab, world, used=True):
        self.v, self.world, self.ents, self.bodies, self.kinds, self.used = vocab, world, world.ents, {}, {}, used
        for k, recs in world.ents.items():
            for i in recs:
                self.kinds.setdefault(i, []).append(k)

    def read(self, e, env, place="feature", number=False):
        """식 e 에서 읽지 못한 것의 목록(적힌 차례). env 는 묶인 이름의 꼴이다. place 는 식이 적힌 곳이다: feature 와 effect(효과의 양)는
        가리키는 경로를 한 겹 읽고(결정 262), define(정의의 본문)과 target(효과의 대상)은 읽지 못한다. 같은 폴더의 함수와 결정표는
        feature 에서만 부른다(C-54 가). number 는 수를 담는 자리인가다."""
        out = []
        got = (self.each if e[0] in ("ents", "listof", "pathcoll") else self.sort)(e, env, place, out)
        if number and got and got[0] in WRITTEN:
            self.lose(out, kind_error("number", e))
        return out

    @staticmethod
    def lose(out, error, kind="other", name=None, owner=None):
        out.append(Lost(kind, name, owner, error))
        return FAIL

    def sort(self, e, env, place, out):
        """식 e 의 값의 꼴. 읽지 못하면 out 에 더하고 FAIL 이다."""
        tag = e[0]
        if tag == "num":
            return NUM
        if tag == "var":
            return self.var(e[1], env, out)
        if tag in ("forall", "forsome", "sum"):
            var, over, inner = (e[2], e[3], (e[1], e[4])) if tag == "sum" else (e[1], e[2], (e[3],))
            one = self.each(over, env, place, out)
            env = dict(env, **{var: None if one == FAIL else one})
            got = [self.sort(x, env, place, out) for x in inner if x is not None]
            if one == FAIL or FAIL in got:
                return FAIL
            if tag == "sum" and got[0] and got[0][0] in WRITTEN:
                return self.lose(out, kind_error("number", e[1]))
            return NUM if tag == "sum" else TRUTH
        if tag == "call":
            return self.call(e, env, place, out)
        subs = [x for x in e[1:] if isinstance(x, tuple) and x]
        got = [self.sort(x, env, place, out) for x in subs]
        if FAIL in got:
            return FAIL
        if tag == "field":
            return self.field(e, got[0], env, place, out)
        if tag == "lookup":
            return self.lookup(e, got[0], out)
        if tag in ("as", "since"):
            return got[0]
        return self.reckon(tag, e, subs, got, out)

    def var(self, n, env, out):
        """이름을 푸는 차례는 탐색과 같다: 묶인 이름, 대상의 인스턴스, 다른 인스턴스와 열거 값, yes 와 no."""
        if n in env:
            return env[n]
        if not self.used:       # 인스턴스의 이름인지, 어느 엔티티의 것인지는 범위가 가른다(결정 422)
            return ("word", (n,)) if n in self.v.enums or n in ("yes", "no") else ("name", (), n)
        kinds = self.kinds.get(n)
        if kinds:
            return ("entity", self.v.subject) if self.v.subject in kinds else ("name", tuple(kinds), n)
        if n in self.v.enums or n in ("yes", "no"):
            return ("word", (n,))
        return self.lose(out, GoetheError("unknown-name", name=n))

    def mine(self, s, name, out):
        """쓰지 않는 선언에 바로 적은 이름의 꼴 s 에서 필드 name 을 읽는 것(결정 422). 바로 적은 이름으로 필드를 읽는 것은 대상의 인스턴스뿐이므로
        그 꼴이고, 대상에 그 필드가 없으면 어느 범위에서도 읽지 못하는 모르는 이름이다."""
        if not s or s[0] != "name" or s[1]:
            return s
        if name != "id" and self.v.entities[self.v.subject].spec(name) is None:
            return self.lose(out, GoetheError("unknown-name", name=s[2]))
        return ("entity", self.v.subject)

    def each(self, c, env, place, out):
        """모음 c 를 도는 변수의 꼴."""
        if c[0] == "ents":
            if c[2] is not None and c[1] != self.v.subject:
                return self.lose(out, GoetheError("bad-collection", entity=c[1]))
            return ("entity", c[1])
        if c[0] == "listof":
            one = self.mine(self.each(c[2], env, place, out), c[1], out)
            if one and one[0] in WRITTEN:
                return self.lose(out, GoetheError("unknown-field", name=c[1]), name=c[1])
            got = self.member(one, c[1], out) if one and one[0] in ("entity", "item") else one
        elif c[1][0] == "var" and self.var(c[1][1], env, []) == FAIL:
            return self.lose(out, GoetheError("unknown-name", name=c[1][1], form="collection"))
        else:
            got = self.sort(c[1], env, place, out)
        if got == FAIL or got is None:
            return got
        return ("item", *got[1:]) if got[0] == "list" else TEXT if got[0] in WRITTEN else None    # 이름을 돌면 그 글자다

    def member(self, own, name, out):
        """개체나 항목 own 의 필드 name 의 꼴."""
        kind = own[1]
        sp = self.v.entities[kind].spec(name)
        if sp is None:
            if name == "id" and own[0] == "entity":
                return ("name", (kind,), None)
            return self.lose(out, GoetheError("unknown-field", name=name), "field", name, kind)
        if (kind, name) in self.v.bool_fields:
            return ("word", ("yes", "no"))
        if sp[0] == "enum" or (kind, name) in self.v.enum_fields:
            words = sp[1] if sp[0] == "enum" else self.v.enum_types.get(self.v.field_words.get((kind, name)))
            return ("word", tuple(words)) if words else None
        if sp[0] == "ref":
            return ("ref", sp[1], False, self.held(own, name))
        return ("text", self.held(own, name)) if sp[0] == "name" else ("list", sp[1], kind) if sp[0] == "list" else NUM

    def held(self, own, name):
        """범위가 개체나 항목 own 의 필드 name 에 적은 것들. 적지 않은 이름 타입의 필드는 인스턴스의 이름이다(model.Model.field)."""
        kind, ents = own[1], self.v.entities
        if own[0] == "entity":
            return frozenset((kind, i, rec["fields"].get(name, i)) for i, rec in self.ents.get(kind, {}).items())
        at = [f for f, _ in ents[kind].fields].index(name)
        return frozenset((own[2], i, row[at]) for i, rec in self.ents.get(own[2], {}).items() for row in rec["items"])

    def field(self, e, own, env, place, out):
        """<주인>.<필드>. own 은 주인의 꼴이다."""
        base, name, own = e[1], e[2], self.mine(own, e[2], out)
        if own == FAIL or own is None or own[0] in ("entity", "item"):
            return self.member(own, name, out) if own and own != FAIL else own

        def known(kind):    # 그 엔티티에 있는 필드인가. 없으면 그것부터 알린다. 넘겨 읽으라는 글은 있는 필드에만 맞는다(결정 404)
            return name == "id" or self.v.entities[kind].spec(name) is not None
        if own[0] == "ref":
            if base[0] == "field" and not own[2] and place in ("feature", "effect") and self.v.grammar == 2:
                one = self.lookup(("lookup", own[1], base), own, out, base)
                got = one if one == FAIL else self.member(one, name, out)
                return (*got[:2], True, got[3]) if got and got[0] == "ref" else got
            if base[0] == "field":
                return self.lose(out, path_error(name, base, own[1])) if known(own[1]) else \
                    self.lose(out, GoetheError("unknown-field", name=name), "field", name, own[1])
        plain = GoetheError("unknown-field", name=name)
        if base[0] == "var" and base[1] in env and own[0] in ("ref", "name"):     # 이름을 넘겨받은 매개변수
            return self.lose(out, plain, "param", name, base[1])
        if own[0] == "name" and base[0] == "var":
            kind = own[1][0]
            return self.lose(out, instance_error(name, base[1], self.v.subject, kind)) if known(kind) else \
                self.lose(out, plain, "field", name, kind)
        owner = base[1]
        if base[0] == "field":      # 수나 열거 값에 붙인 필드(box.n.total)
            above = self.sort(base[1], env, place, [])
            owner = f"{above[1] if above else show(base[1])}.{base[2]}"
        return self.lose(out, plain, "value", name, owner)

    def lookup(self, e, key, out, said=None):
        """'<엔티티> of <열쇠>'. 열쇠가 될 수 있는 이름 가운데 그 엔티티의 이름이 하나도 없으면 읽지 못한다. 하나라도 있으면(값에 달림) 읽는다고
        본다. 이름 타입의 필드와 그 엔티티를 가리키는 필드의 값은 범위가 정하므로, 못 찾은 것은 범위의 줄마다 알린다. said 는 '<엔티티> of'
        없이 참조 필드로 찾은 식(box.shelf.used 의 box.shelf)이다."""
        kind, got = e[1], ("entity", e[1])
        if key is None or key[0] in ("num", "truth") or key[0] in ("text", "ref") and not key[-1]:
            return got      # 수와 조건은 읽을 때의 expr-kind 다(numeric.Units). 값이 하나도 없으면 탐색이 닿지 않는다
        if key[0] == "list":
            return self.lose(out, kind_error("key", e[2]))
        written = key[0] == "text" or key[0] == "ref" and key[1] == kind
        if not self.used and key[0] in ("text", "ref", "name"):     # 이름이면 어느 엔티티의 이름이든 범위가 가른다(결정 416, 422)
            return got
        if key[0] == "name":
            names = {key[2]} if key[2] else {i for k in key[1] for i in self.ents.get(k, {})}
        elif key[0] in ("text", "ref"):
            names = {value for _, _, value in key[-1]}
        else:
            names = key[1] if key[0] == "word" else ()     # 개체는 이름이 아니다
        if set(names) & set(self.ents.get(kind, {})):
            return got
        for held in sorted(key[-1], key=str) if written else ():
            self.lose(out, absent_error(self.world, self.v.subject, held, kind, said or e))
        return FAIL if written else self.lose(out, lookup_error(kind, e[2], key))

    def call(self, e, env, place, out):
        got = [self.sort(a, env, place, out) for a in e[2]]
        d = self.v.defines.get(e[1])
        if d is None:
            fn = (getattr(self.v, "functions", None) or {}).get(e[1]) if place == "feature" else None
            if fn is None and FAIL not in got:
                return self.lose(out, GoetheError("unknown-define", name=e[1]), "define", e[1])
            if FAIL in got:
                return FAIL
            f = fn["function"]
            bad = [a for p, a, s in zip(f.params, e[2], got) if s and s[0] in WRITTEN and value_kind(f.ptypes[p], self.v) is None]
            for a in bad:
                self.lose(out, kind_error("number", a))
            return FAIL if bad else self.typed(f.result)
        if FAIL in got:
            return FAIL
        kinds = param_kinds(d, self.v)
        # 쓰지 않는 선언에 바로 적은 이름은 받는 쪽의 엔티티의 것이다. 대상의 인스턴스만 개체로 넘어간다(결정 422)
        got = [s if not s or s[0] != "name" or s[1] or kinds.get(p) not in self.v.entities else
               ("entity", kinds[p]) if kinds[p] == self.v.subject else ("name", (kinds[p],), s[2]) for p, s in zip(d["params"], got)]
        if place in ("feature", "effect") and self.v.grammar == 2:      # 참조 필드를 바로 넘기면 그 개체로 읽는다(model.ev 의 call)
            got = [self.lookup(("lookup", kinds[p], a), s, out, a) if a[0] == "field" and s and s[0] in WRITTEN
                   and kinds.get(p) in self.v.entities else s for p, a, s in zip(d["params"], e[2], got)]
            if FAIL in got:
                return FAIL
        result, lost = self.body(e[1], tuple(got))
        self.named(lost, dict(zip(d["params"], zip(e[2], got))), "정의", e[1], env, out)
        return FAIL if lost else result

    def named(self, lost, given, noun, callee, env, out):
        """부른 정의나 내보낸 사건이 개체 대신 이름을 넘겨받아 읽지 못한 것(lost 의 param)을, 넘긴 값의 잘못으로 out 에 더한다. given 은
        {매개변수: (넘긴 식, 그 꼴)}이다. 매개변수마다 처음 읽은 필드 하나다. 넘겨받은 이름을 그대로 다시 넘겼으면 더 바깥의 잘못이다."""
        told = set()
        for x in lost:
            if x.kind != "param" or x.owner in told or x.owner not in given:
                continue
            told.add(x.owner)
            a, s = given[x.owner]
            if a[0] == "var" and a[1] in env:
                self.lose(out, x.error, "param", x.name, a[1])
            else:
                self.lose(out, argument_error(x.name, a, s[1] if s[0] == "ref" else s[1][0], noun, callee), "argument", x.name)

    def body(self, name, given):
        """정의 name 에 꼴 given 을 넘긴 본문. 읽지 못한 것 가운데 param 이 아닌 것은 그 정의의 줄의 잘못이다."""
        key = (name, given)
        if key not in self.bodies:
            self.bodies[key] = (None, [])       # 자기를 부르는 정의는 앞에서 define-cycle 로 알렸다
            d, out = self.v.defines[name], []
            got = self.sort(d["expr"], dict(zip(d["params"], given)), "define", out)
            if got and got[0] in WRITTEN and self.typed(d.get("result") or "") == NUM:
                got = self.lose(out, kind_error("number", d["expr"]))
            self.bodies[key] = (got, out)
        return self.bodies[key]

    def passed(self, kinds, lost):
        """이 기능이 부르지 않는 정의나 내보내지 않는 사건의 엔티티 매개변수마다의 꼴. kinds 는 매개변수마다의 엔티티(없으면 None)다. 무엇을 넘길지는
        다른 기능이 정한다: 개체를 넘길 수도, 이름을 넘길 수도 있다(정의가 room of room 으로 찾음). 넘겨받은 이름에서 필드를 읽지 않는
        꼴 가운데 읽지 못하는 것이 가장 적은 것이고, 같으면 개체다. 그래야 맞는 글까지 틀렸다고 하지 않고, 틀린 글이 말없이 지나가지도
        않는다. lost(읽는 것, 꼴들)는 그 꼴로 읽지 못하는 것들이다. 해 본 것이 bodies 에 남지 않게 따로 읽는다."""
        ways = list(product(*[(("entity", k), ("name", (k,), None)) if k else (None,) for k in kinds]))

        def bad(given):
            got = lost(Reader(self.v, self.world, self.used), given)
            return any(x.kind == "param" for x in got), len(got)
        return min(ways, key=bad)

    def typed(self, ty):
        """타입 ty 의 값의 꼴(함수의 결과, 받은 사건의 값)."""
        ty = " ".join(ty.split()).split(",")[0].strip()
        kind = value_kind(ty, self.v)
        if kind is not None:
            return ("word", ("yes", "no") if kind[0] == YESNO else tuple(self.v.enum_types[ty]))
        return NUM if ty in self.v.types or ty in self.v.numeric else None

    def reckon(self, tag, e, subs, got, out):
        """산술과 비교와 그 밖. 수와 글을 섞어 탐색이 셈하지 못하는 것만 알린다(값의 종류는 numeric.Units 가 먼저 보고
        알린다. 여기에 닿는 것은 그쪽이 종류를 모르는 것뿐이다). 글끼리 견주거나 잇는 것은 탐색이 셈한다."""
        if None in got:
            return None
        text = [s[0] in WRITTEN for s in got]
        if not any(text) or tag in ("oneof", "count") or tag == "cmp" and e[1] in ("equals", "is not"):
            return NUM if tag in ("bin", "times", "div", "rem", "larger", "smaller", "count") else TRUTH
        mixed = any(s == NUM for s in got)
        if tag in ("div", "rem") or tag == "bin" and e[1] == "-" or tag == "times" and all(text) or tag != "times" and mixed:
            return self.lose(out, kind_error("number", subs[text.index(True)]))
        return TEXT if tag in ("bin", "times", "larger", "smaller") else TRUTH


def sort_of(x, vocab, world):
    """탐색의 값 x 의 꼴(Reader 의 env 에 넣음)."""
    if isinstance(x, bool):
        return TRUTH
    if isinstance(x, int):
        return NUM
    if isinstance(x, tuple) and x[0] == ITEM:
        return ("item", vocab.entities[x[1][0]].spec(x[2])[1], x[1][0])
    if isinstance(x, tuple):
        return ("entity", x[0])
    kinds = tuple(k for k, recs in world.ents.items() if x in recs) if isinstance(x, str) else ()
    return ("name", kinds, x) if kinds else ("word", (x,)) if isinstance(x, str) else None
