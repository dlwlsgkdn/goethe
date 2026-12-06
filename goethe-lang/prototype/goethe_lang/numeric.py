# -*- coding: utf-8 -*-
"""새 꼴(grammar: 2)의 수: 호출 인자의 이름, 단위, 범위(구간), 담는 자리의 근거(C-37 나).

제안 문서 docs/proposals/goethe-2-core-grammar.md 10절의 "식의 타입과 단위"와 "생략할 수 없는 것"을 본다.
옛 꼴의 파일은 이 모듈을 거치지 않는다(결정 140).

  check_new_form   읽을 때(syntax.load): 호출의 인자를 매개변수 차례로 놓고(결정 116), 단위의 규칙(결정 110, 131, 132,
                   146)과 리터럴 0 으로 나눔(결정 111)을 본다. 정의마다 결과 타입의 한계(bounds)와 근거의 갈래(basis)를
                   적는다. 근거의 갈래는 "type"(선언된 전체에서 한계 안이라 근거가 필요 없음, 결정 133), "since"(식에
                   since 근거가 있음. 정말 성립하는지는 탐색이 본다, 결정 111), None(근거가 없음. 닫힘 검사의 no-basis)이다.
  basis_problems   닫힘 검사(closure): 담는 자리의 근거(no-basis), 0 일 수 있는 수로 나누는 식의 근거, 근거의 번호
                   (since-unknown, sub-unknown-basis), since guard 의 자리(since-guard).

단위는 글자(KRW), 단위 없는 수(None), 리터럴(LIT, 상대의 단위를 받는다), 수가 아닌 값이나 알 수 없음(ANY)이다.
범위는 (아래, 위)의 정수 짝이거나 알 수 없으면 None 이다. 중간값에는 한계가 없으므로(결정 110) 범위는 담는 자리에서만 견준다.
"""
import os
from fractions import Fraction
from math import ceil, floor

from .errors import GoetheError
from .ir import walk
from .registry import diag, part

LIT, ANY, NEEDAS = "<lit>", "<any>", "<as>"
# 조건(yes or no 의 필드와 정의), 열거의 값(열거 필드, 열거 결과의 정의, 열거 값의 이름),
# 그 밖의 수가 아닌 값(개체, 참조·목록·이름 타입의 필드). 견주기는 같은 갈래끼리만 한다(4절의 표)
BOOL, ENUM, VALUE = "<bool>", "<enum>", "<value>"
# 예·아니오 값(yes or no 타입의 필드)과 그 값의 이름 yes, no(C-42, 결정 161). 예·아니오 값은 조건이 아니고,
# '<경로> equals yes' 와 '<경로> equals no' 로만 조건이 된다
YESNO, YESLIT = "<yesno>", "<yes/no>"
NOT_NUMBER = (BOOL, ENUM, VALUE, YESNO, YESLIT)


def rel(path):
    """진단에 싣는 파일 이름(syntax.rel 과 같다). 이 모듈은 syntax 보다 앞이라 그것을 부르지 않는다."""
    try:
        return os.path.relpath(path)
    except ValueError:      # 다른 드라이브(Windows)
        return path
OPS = {"bin": None, "times": "times", "div": "divided by", "rem": "remainder of", "larger": "larger of",
       "smaller": "smaller of", "cmp": None, "between": "between"}


# ───────────────────────── 식이 적힌 곳 ─────────────────────────

def param_kinds(d, vocab):
    """정의의 매개변수마다 그 엔티티 {매개변수: 엔티티 또는 None}. 읽을 때 적어 둔 ptypes 이고(C-37 다), 없으면 지금처럼
    이름이 엔티티의 소문자 이름일 때 그 엔티티다."""
    if "ptypes" in d:
        return dict(d["ptypes"])
    return {p: vocab.names.lookups.get(p) for p in d["params"]}


def instance_env(vocab, feat, world=None):
    """예시 밖의 자리에서 범위의 인스턴스 이름이 가리키는 엔티티. 탐색은 이름을 변수, 대상의 인스턴스, 열거 값,
    다른 인스턴스의 차례로 푼다(model.ev). 그래서 대상의 인스턴스가 먼저이고, 열거 값과 같은 이름이나 여러
    엔티티에 걸친 이름은 알 수 없음(None)으로 둔다."""
    src = world.ents.items() if world is not None else getattr(feat, "instance_lists", {}).items()
    kinds = {}
    for k, recs in src:
        for i in recs:
            kinds.setdefault(i, set()).add(k)
    out = {}
    for i, ks in kinds.items():
        if vocab.subject in ks and i not in vocab.enums:
            out[i] = vocab.subject
        else:
            out[i] = next(iter(ks)) if len(ks) == 1 and i not in vocab.enums else None
    return out


def effect_env(vocab, d, inst):
    """사건의 효과의 환경. 첫 인자는 대상이고(core.expand_emit), 나머지 인자(per line 의 줄 따위)는 알 수 없다."""
    env = dict(inst, **{p: None for p in d["params"]})
    env[vocab.subject_var] = vocab.subject
    if d["params"]:
        env[d["params"][0]] = vocab.subject
    return env


def places(vocab, feat, world=None):
    """새 꼴의 식마다 (식을 꺼내고 넣는 열쇠, 환경, 자리, 이름). 환경은 {변수: 엔티티}다."""
    vat = {"file": rel(vocab.path), "role": "vocabulary"}
    fat = {"file": rel(feat.path), "role": "feature"}
    lookups = vocab.names.lookups
    out = []
    # examples 의 expect 는 범위의 인스턴스 이름을 쓴다. 닫힘 검사는 범위를 받지 않으므로 읽을 때 적어 둔 것을 쓴다
    names = getattr(feat, "instance_kinds", {})
    if world is not None:
        names = {i: k for k, recs in world.ents.items() for i in recs}
    inst = instance_env(vocab, feat, world)
    # 예시도 탐색처럼 대상의 인스턴스가 먼저다. 나머지는 지금처럼 범위의 이름을 그대로 쓴다
    names = dict(names, **{i: k for i, k in inst.items() if k == vocab.subject})
    for nm, d in vocab.defines.items():
        env = dict(inst, **param_kinds(d, vocab))
        out.append(((d, "expr"), env, dict(vat, line=d.get("line")), f"정의 {nm}"))
    for evn, d in vocab.events.items():
        eff = d["effect"]
        if eff:
            env = effect_env(vocab, d, inst)
            out.append(((eff, "amount"), env, dict(vat, line=getattr(eff["text"], "no", None)), f"사건 {evn} 의 효과"))
    subj = dict(inst, **{vocab.subject_var: vocab.subject})
    for r in feat.rows:
        if r["guard"] is not None:
            out.append(((r, "guard"), subj, dict(fat, section="lifecycle", row=r["id"], line=r.get("line")),
                        f"lifecycle #{r['id']}"))
    for i in feat.invariants:
        out.append(((i, "expr"), dict(inst), dict(fat, section="always", statement=i["id"], line=i.get("line")),
                    f"always {i['id']}"))
    for w in feat.within:
        out.append(((w, "expr"), dict(inst, **{w["var"]: vocab.subject}), dict(fat, section="within", statement=w["id"],
                                                               line=w.get("line")), f"within {w['id']}"))
    for x in feat.examples:
        out.append(((x, "expect"), dict(names), dict(fat, section="examples", statement=x["id"],
                                                     line=x.get("expect_line") or x.get("line")),
                    f"examples {x['id']}"))
    return out


# ───────────────────────── 읽을 때 ─────────────────────────

def check_new_form(vocab, feat, world):
    """읽을 때의 오류의 목록(GoetheError). 호출을 풀어 식을 바꿔 넣고, 정의의 bounds 와 basis 를 적는다."""
    errors, seen = [], set()
    feat.instance_kinds = {i: k for k, recs in world.ents.items() for i in recs}
    feat.instance_lists = {k: list(recs) for k, recs in world.ents.items()}

    def attempt(fn, *a):
        try:
            fn(*a)
        except GoetheError as e:
            key = (str(e), tuple(sorted(e.diagnostics[0].at.items())))
            if key not in seen:      # 담는 자리의 단위는 식 안의 단위를 다시 걷는다. 같은 오류를 두 번 내지 않는다
                seen.add(key)
                errors.append(e)

    def one(holder, key, env, at, who):
        holder[key] = resolve_calls(holder[key], vocab, at)
        zero_divisors(holder[key], at, who)
        if key in ("guard", "expect") or (key == "expr" and "statement" in at):
            Units(vocab, at).cond(holder[key], env)      # 조건 자리(표의 when, 문장, 예시의 expect)
        else:
            Units(vocab, at).check(holder[key], env)
    for (holder, key), env, at, who in places(vocab, feat, world):
        attempt(one, holder, key, env, at, who)
    for nm, d in vocab.defines.items():
        ty = vocab.types.get((d.get("result") or "").split(",")[0].strip())
        d["bounds"] = ty
        d["basis"] = None
        if ty is None:
            continue
        at = {"file": rel(vocab.path), "role": "vocabulary", "line": d.get("line")}
        inst = instance_env(vocab, feat)     # places 와 같다
        attempt(Units(vocab, at).store, d["expr"], dict(inst, **param_kinds(d, vocab)),
                ty.unit,
                f"정의 {nm} 의 결과 {ty.name}")
        if has_since(d["expr"]):
            d["basis"] = "since"
        else:
            r = interval(d["expr"], param_kinds(d, vocab), vocab)
            if r is not None and ty.lo <= r[0] and r[1] <= ty.hi:
                d["basis"] = "type"
    for evn, d in vocab.events.items():
        eff = d["effect"]
        if eff and eff.get("kind"):
            ty = vocab.types.get(vocab.field_types.get((eff["kind"], eff["field"])))
            want = ty.unit if ty else None
            env = effect_env(vocab, d, instance_env(vocab, feat))
            at = {"file": rel(vocab.path), "role": "vocabulary", "line": getattr(eff["text"], "no", None)}
            attempt(Units(vocab, at).store, eff["amount"], env, want, f"{eff['kind']}.{eff['field']}")
    return errors


def resolve_calls(e, vocab, at):
    """새 꼴의 호출 ("call", 이름, [인자…], [인자 이름…]) 의 인자를 정의의 매개변수 차례로 다시 놓은 식(결정 116).
    어휘에 없는 정의는 그대로 둔다(평가할 때 unknown-define 이다)."""
    if isinstance(e, list):
        return [resolve_calls(x, vocab, at) for x in e]
    if not isinstance(e, tuple):
        return e
    e = (e[0],) + tuple(resolve_calls(x, vocab, at) for x in e[1:])
    if e[0] != "call" or len(e) < 4 or e[1] not in vocab.defines:
        return e
    params, given = vocab.defines[e[1]]["params"], dict()

    def bad(why, arg):
        return GoetheError("call-args", at, name=e[1],
                           reason=part("call-args", why, arg=arg, name=e[1], params=", ".join(params) or "없음"))
    for nm, a in zip(e[3], e[2]):
        if nm not in params:
            raise bad("unknown", nm)
        if nm in given:
            raise bad("twice", nm)
        given[nm] = a
    for p_ in params:
        if p_ not in given:
            raise bad("missing", p_)
    return ("call", e[1], [given[p_] for p_ in params], list(params))


def has_since(e):
    """식의 맨 바깥(as 를 지나)에 since 가 있는가. since 는 식 전체(담는 값)의 근거다(부록의 expr)."""
    while e[0] == "as":
        e = e[1]
    return e[0] == "since"


def zero_divisors(e, at, who):
    for n in walk(e):
        if n[0] in ("div", "rem") and n[2] == ("num", 0):
            raise GoetheError("zero-divisor", at, where=who, op=OPS[n[0]])


def show_unit(u):
    return part("unit-mismatch", "none") if u in (None, LIT) else u


class Units:
    """식의 단위(결정 110, 131, 132, 146). 맞지 않으면 unit-mismatch 오류를 낸다."""

    def __init__(self, vocab, at):
        self.v, self.at = vocab, at

    def bad(self, why, **kw):
        return GoetheError("unit-mismatch", self.at, reason=part("unit-mismatch", why, **kw))

    def check(self, e, env):
        self.u(e, env)

    def cond(self, e, env):
        """조건 자리. 수(필드, 산술, 수를 내는 정의)나 수가 아닌 값(열거 필드)을 쓰면 오류다(부록의 cond).
        파서가 꼴로 가르지 못한 경로와 호출을 본다."""
        got = self.u(e, env)
        if got == YESNO:        # 맨 경로(machine.lit)는 조건이 아니다(결정 161)
            raise GoetheError("expr-kind", self.at, reason=part("expr-kind", "yesno-bare", text=show(e)))
        if got not in (ANY, BOOL):
            raise GoetheError("expr-kind", self.at, reason=part("expr-kind", "condition", text=show(e)))

    def num(self, x, e):
        """산술의 항과 담는 자리: 조건이나 수가 아닌 값이면 오류다."""
        if x in NOT_NUMBER:
            raise GoetheError("expr-kind", self.at, reason=part("expr-kind", "number", text=show(e)))
        return x

    def store(self, e, env, want, what):
        """담는 자리(정의의 결과, 효과가 바꾸는 필드). 리터럴은 담는 자리의 단위를 받는다(결정 131)."""
        got = self.num(self.u(e, env), e)
        if got in (LIT, ANY) or got == want:
            return
        raise self.bad("store", what=what, want=show_unit(want), got=show_unit(got))

    def same(self, a, b, op):
        if ANY in (a, b):
            return ANY
        if a == LIT:
            return b
        if b == LIT or a == b:
            return a
        raise self.bad("add", op=op, a=show_unit(a), b=show_unit(b))

    def field_unit(self, e, env):
        owner = self.entity(e[1], env)
        if owner is None:
            return ANY
        sp = self.v.entities[owner].spec(e[2])
        if (owner, e[2]) in self.v.bool_fields:
            return YESNO
        if (owner, e[2]) in self.v.enum_fields:
            return ENUM
        if sp is not None and sp[0] in ("enum", "ref", "list", "name"):
            return VALUE
        if sp is None or sp[0] != "num":
            return ANY
        ty = self.v.types.get(self.v.field_types.get((owner, e[2])))
        return ty.unit if ty else None

    def entity(self, e, env):
        if e[0] == "var":
            return env.get(e[1])
        if e[0] == "call":      # 결과 타입이 엔티티인 정의의 호출
            res = (self.v.defines.get(e[1], {}).get("result") or "").split(",")[0].strip()
            return res if res in self.v.entities else None
        if e[0] == "lookup":    # <엔티티> of <경로>
            return e[1]
        if e[0] == "since":
            return self.entity(e[1], env)
        if e[0] == "field":
            owner = self.entity(e[1], env)
            sp = self.v.entities[owner].spec(e[2]) if owner else None
            return sp[1] if sp and sp[0] == "ref" else None
        return None

    def coll_entity(self, c, env):
        if c[0] == "ents":
            return c[1]
        if c[0] == "pathcoll" and c[1][0] == "field":      # for every l in machine.lines
            owner = self.entity(c[1][1], env)
            sp = self.v.entities[owner].spec(c[1][2]) if owner else None
            return sp[1] if sp and sp[0] == "list" else None
        if c[0] == "listof":
            owner = self.coll_entity(c[2], env)
            sp = self.v.entities[owner].spec(c[1]) if owner else None
            return sp[1] if sp and sp[0] == "list" else None
        return None

    def points(self, a, env, want):
        """a 가 엔티티 want 의 개체를 가리킬 수 있는가. want 가 없으면 갈래만 걷는다."""
        got = self.u(a, env)
        if not want:
            return True
        ent = self.entity(a, env)
        inner = a
        while inner[0] == "since":      # 근거를 붙인 인자도 그 값으로 본다
            inner = inner[1]
        # 주인을 아는 필드와 결과 타입을 적은 호출은 개체를 가리키는지 안다
        known = ((inner[0] == "field" and self.entity(inner[1], env) is not None)
                 or (inner[0] == "call" and bool(self.v.defines.get(inner[1], {}).get("result"))))
        return not (got not in (ANY, VALUE) or ent not in (None, want) or (known and ent is None))

    def u(self, e, env, in_as=False):
        k = e[0]
        if k == "num":
            return LIT
        if k == "var":     # 범위의 개체에 묶인 변수는 개체, 묶이지 않은 열거 값의 이름은 열거의 값이다
            if env.get(e[1]):
                return VALUE
            if e[1] not in env and e[1] in self.v.enums:
                return ENUM
            return YESLIT if e[1] not in env and e[1] in ("yes", "no") else ANY
        if k == "field":
            return self.field_unit(e, env)
        if k == "lookup":      # <엔티티> of <경로> 는 개체다. 열쇠는 조건이 될 수 없다
            if self.u(e[2], env) not in (ANY, ENUM, VALUE):     # 수와 조건은 개체의 이름이 아니다
                raise GoetheError("expr-kind", self.at, reason=part("expr-kind", "key", text=show(e[2])))
            return VALUE
        if k == "call":
            d = self.v.defines.get(e[1])
            for i, a in enumerate(e[2]):
                p = d["params"][i] if d is not None and i < len(d["params"]) else None
                want = param_kinds(d, self.v).get(p) if p else None
                if not self.points(a, env, want):
                    # 엔티티 매개변수에는 그 엔티티를 가리키는 값을 준다(수, 조건, 열거, 다른 엔티티는 오류)
                    raise GoetheError("expr-kind", self.at, reason=part("expr-kind", "argument", name=e[1], param=p,
                                                                        entity=want, text=show(a)))
            if d is None or not d.get("result"):
                return ANY
            res = d["result"].split(",")[0].strip()
            if " ".join(d["result"].split()) == "yes or no" or res in self.v.bool_types:
                return BOOL
            if " ".join(d["result"].split()).startswith("one of") or res in self.v.enum_types:
                return ENUM
            ty = self.v.types.get(d["result"].split(",")[0].strip())
            if ty is not None:
                return ty.unit
            return None if d["result"].split(",")[0].strip() in self.v.numeric else VALUE
        if k == "bin":
            return self.same(self.n(e[2], env), self.n(e[3], env), "+" if e[1] == "+" else "-")
        if k in ("larger", "smaller"):
            return self.same(self.n(e[1], env), self.n(e[2], env), OPS[k])
        if k == "times":
            return self.product(self.n(e[1], env), self.n(e[2], env), "times", in_as)
        if k == "div":
            a, b = self.n(e[1], env), self.n(e[2], env)
            if a not in (None, LIT, ANY) and a == b:
                return None      # 같은 단위끼리 나누면 단위 없는 수다
            return self.product(a, b, "divided by", in_as)
        if k == "rem":
            a, b = self.n(e[1], env), self.n(e[2], env)
            if ANY in (a, b) or b in (None, LIT):
                return a
            if a == LIT:
                return b
            if a != b:
                raise self.bad("add", op="remainder of", a=show_unit(a), b=show_unit(b))
            return a
        if k == "as":
            self.num(self.u(e[1], env, in_as=True), e[1])
            return e[2]
        if k == "since":
            return self.u(e[1], env, in_as)
        if k == "sum":
            env2 = dict(env, **{e[2]: self.coll_entity(e[3], env)})
            if e[4] is not None:
                self.cond(e[4], env2)
            return self.n(e[1], env2)
        if k == "count":       # count of 사건(인자): 인자는 사건이 가리키는 개체다(부록)
            ev = self.v.events.get(e[1])     # 횟수는 사건마다 대상의 인스턴스로 센다(model.count_index)
            want = self.v.subject if ev and ev.get("params") else None
            if self.u(e[2], env) not in (ANY, VALUE) or not self.points(e[2], env, want):
                raise GoetheError("expr-kind", self.at, reason=part("expr-kind", "count", text=show(e[2])))
            return None
        if k == "cmp":
            a, b = self.u(e[2], env), self.u(e[3], env)
            if YESNO in (a, b) or YESLIT in (a, b):
                # 예·아니오 값의 조건은 '<경로> equals yes', '<경로> equals no' 뿐이다(결정 161). is not yes, is not no 는
                # 받지 않고(결정 164), 그 밖의 견주기는 소유자가 정하지 않아 가장 좁게 오류로 둔다
                if not (e[1] == "equals" and a in (YESNO, ANY) and b == YESLIT):
                    raise GoetheError("expr-kind", self.at, reason=part("expr-kind", "yesno",
                                                                        text=f"{show(e[2])} {e[1]} {show(e[3])}"))
                return BOOL
            if e[1] in ("equals", "is not") and ({a, b} & set(NOT_NUMBER)):
                # 열거, 참조, 조건의 값은 같은지만 견준다(4절의 표). 다른 종류끼리는 견주지 못한다(암묵적인 변환이 없음)
                if ANY not in (a, b) and a != b:
                    raise GoetheError("expr-kind", self.at, reason=part("expr-kind", "compare", a=show(e[2]),
                                                                        b=show(e[3])))
                return BOOL
            self.same(self.num(a, e[2]), self.num(b, e[3]), e[1])
            return BOOL
        if k == "between":
            x = self.n(e[1], env)
            self.same(x, self.n(e[2], env), "between")
            self.same(x, self.n(e[3], env), "between")
            return BOOL
        if k in ("forall", "forsome"):
            self.cond(e[3], dict(env, **{e[1]: self.coll_entity(e[2], env)}))
            return BOOL
        if k in ("and", "implies", "iff"):
            self.cond(e[1], env)
            self.cond(e[2], env)
            return BOOL
        if k == "not":
            self.cond(e[1], env)
            return BOOL
        if k == "oneof":
            if self.u(e[1], env) not in (ANY, ENUM):
                raise GoetheError("expr-kind", self.at, reason=part("expr-kind", "oneof", text=show(e[1])))
            return BOOL
        return ANY

    def n(self, e, env):
        """수 자리의 항의 단위."""
        return self.num(self.u(e, env), e)

    def product(self, a, b, op, in_as):
        """곱하기와 나누기: 한쪽에 단위가 없으면 다른 쪽의 단위를 이어받는다. 둘 다 단위면 as 가 있어야 한다."""
        if ANY in (a, b):
            return ANY
        if a in (None, LIT):
            return a if b == LIT else b
        if b in (None, LIT):
            return a
        if in_as:
            return NEEDAS
        raise self.bad("times", op=op, a=show_unit(a), b=show_unit(b))


# ───────────────────────── 범위 ─────────────────────────

def field_bounds(e, env, vocab):
    owner = Units(vocab, None).entity(e[1], env)
    ty = vocab.types.get(vocab.field_types.get((owner, e[2]))) if owner else None
    return (ty.lo, ty.hi) if ty else None


def interval(e, env, vocab):
    """식의 값이 선언된 전체에서 가질 수 있는 범위(결정 133). 알 수 없으면 None."""
    k = e[0]
    if k == "num":
        return (e[1], e[1])
    if k == "field":
        return field_bounds(e, env, vocab)
    if k == "call":
        d = vocab.defines.get(e[1])
        ty = vocab.types.get((d.get("result") or "").split(",")[0].strip()) if d else None
        return (ty.lo, ty.hi) if ty else None     # 정의의 결과는 담는 자리라 그 한계 안이다
    if k in ("as", "since"):
        return interval(e[1], env, vocab)
    if k in ("bin", "times", "div", "rem", "larger", "smaller"):
        a = interval(e[2] if k == "bin" else e[1], env, vocab)
        b = interval(e[3] if k == "bin" else e[2], env, vocab)
        if a is None or b is None:
            return None
        if k == "bin":
            return (a[0] + b[0], a[1] + b[1]) if e[1] == "+" else (a[0] - b[1], a[1] - b[0])
        if k == "times":
            xs = [x * y for x in a for y in b]
            return (min(xs), max(xs))
        if k == "larger":
            return (max(a[0], b[0]), max(a[1], b[1]))
        if k == "smaller":
            return (min(a[0], b[0]), min(a[1], b[1]))
        b = nonzero(b)
        if b is None:
            return None
        if k == "rem":
            return (0, max(abs(b[0]), abs(b[1])) - 1)
        n = e[4]
        qs = [Fraction(x, y) for x in a for y in b]
        return (floor(min(qs) / n) * n, ceil(max(qs) / n) * n)
    return None


def nonzero(b):
    """나누는 수의 범위에서 0 을 뺀 것. 0 을 사이에 두면 None. 0 이 될 수 있는지는 basis_problems 가 따로 본다."""
    lo, hi = b
    if lo == 0:
        lo = 1
    if hi == 0:
        hi = -1
    if lo > hi or lo < 0 < hi:
        return None
    return (lo, hi)


# ───────────────────────── 닫힘 검사 ─────────────────────────

def show(e):
    """나누는 수 따위를 진단에 적을 글. 경로와 수만 원문의 꼴로 쓰고 나머지는 '식' 이다."""
    if e[0] == "num":
        return str(e[1])
    if e[0] == "var":
        return e[1]
    if e[0] == "field":
        return f"{show(e[1])}.{e[2]}"
    if e[0] == "call":
        return f"{e[1]}(…)"
    if e[0] in ("cmp", "oneof", "between", "and", "not", "implies", "iff", "forall", "forsome"):
        return "조건식"
    return "식"


def basis_problems(feat, vocab, ids, core=None):
    """새 꼴의 근거의 문제(진단의 사전 목록). ids 는 이 기능의 문장 번호들이다. core 는 펼친 꼴(core.expand)이다."""
    out = []
    for (holder, key), env, at, who in places(vocab, feat):
        in_vocab = at["role"] == "vocabulary"
        is_effect = key == "amount"
        e = holder[key]
        for refs in since_refs(e):
            for ref in refs:
                if ref == "guard":
                    if not is_effect:
                        out.append(diag("since-guard", at, where=who, reason=part("since-guard", "place")))
                    else:
                        out += guard_rows(holder, at, who, vocab, core)
                    continue
                fname, dot, sid = ref.rpartition(".")
                if dot and fname != feat.name:
                    continue     # 다른 기능의 문장은 아직 보지 않는다(given 과 같다)
                if sid not in ids:
                    if in_vocab and key == "expr":
                        out.append(diag("sub-unknown-basis", at, name=who.split()[-1], since=ref))
                    else:
                        out.append(diag("since-unknown", at, where=who, ref=ref))
        for div in divisors_without_basis(e, env, vocab):
            out.append(diag("no-basis", at, where=who, reason=part("no-basis", "divisor", text=show(div))))
    for nm, d in vocab.defines.items():
        ty = d.get("bounds")
        if ty is None or d.get("basis") is not None:
            continue
        r = interval(d["expr"], param_kinds(d, vocab), vocab)
        shown = f"{r[0]}~{r[1]}" if r else part("no-basis", "unknown-range")
        at = {"file": rel(vocab.path), "role": "vocabulary", "line": d.get("line")}
        out.append(diag("no-basis", at, where=f"정의 {nm}",
                        reason=part("no-basis", "define", type=ty.name, lo=ty.lo, hi=ty.hi, range=shown)))
    return out


def guard_rows(eff, at, who, vocab, core):
    """효과의 since guard 는 그 사건을 내보내는 행마다의 when 이 근거다(결정 111의 2, 135의 5). when 이 없는 행
    (always)이 그 사건을 내보내면 근거가 없다."""
    if core is None:
        return []
    evn = next((n for n, d in vocab.events.items() if d["effect"] is eff), None)
    return [diag("since-guard", at, where=who, reason=part("since-guard", "always", event=evn, rid=t.id))
            for t in core.transitions if t.cond.guard is None and any(e.event == evn for e in t.emits)]


def since_refs(e):
    return [n[2] for n in walk(e) if n[0] == "since"]


def divisors_without_basis(e, env, vocab, grounded=False):
    """0 일 수 있는 수로 나누는데 since 근거 안에 있지 않은 나누는 수들(결정 111). 0 이 아닌 리터럴은 근거가 필요 없다."""
    if isinstance(e, list):
        return [d for x in e for d in divisors_without_basis(x, env, vocab, grounded)]
    if not isinstance(e, tuple):
        return []
    out = []
    if e[0] == "since":
        grounded = True
    if e[0] in ("div", "rem") and not grounded and e[2][0] != "num":
        r = interval(e[2], env, vocab)
        if r is None or r[0] <= 0 <= r[1]:
            out.append(e[2])
    if e[0] in ("forall", "forsome"):
        env = dict(env, **{e[1]: Units(vocab, None).coll_entity(e[2], env)})
    if e[0] == "sum":
        env = dict(env, **{e[2]: Units(vocab, None).coll_entity(e[3], env)})
    for x in e[1:]:
        out += divisors_without_basis(x, env, vocab, grounded)
    return out
