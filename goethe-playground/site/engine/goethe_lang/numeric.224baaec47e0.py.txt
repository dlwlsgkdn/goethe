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
from math import ceil, floor, gcd

from .core import LINE
from .errors import GoetheError
from .ir import aside, walk
from .registry import diag, part
from .table import free_names

LIT, ANY, NEEDAS = "<lit>", "<any>", "<as>"
# count of 의 단위(2단계의 라, 평가 반복 5바퀴의 설계 변경 5-3 의 (가)). 더하고 빼고 견줄 때만 리터럴처럼 상대의 단위를
# 받고(Units.same), 그 밖의 자리에서는 단위 없는 수다(Units.u 가 None 으로 바꿈)
CNT = "<count>"
# 받는 사건이 싣는 값의 이름(새 꼴의 행, C-37 라). 환경에는 (VALUE_OF, 타입)으로 적는다
VALUE_OF = "<value>"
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


def effect_names_env(vocab, feat, evn, inst):
    """사건 evn 의 효과가 보는 인스턴스의 이름들. 표가 내보내지 않는 사건이면, 어휘가 모르는 이름은 범위와 상관없이 어느 개체인지 모르는
    이름이다(결정 422). 그 이름이 범위에 있는지는 보지 않고, 수나 조건이나 모음의 자리에 적은 것만 막는다."""
    if not getattr(feat, "new_table", False) or any(s["event"] == evn for r in feat.rows for s in r.get("sends", [])):
        return inst
    return {n: (VALUE_OF, UNKNOWN) for n in free_names(vocab.events[evn]["effect"]["amount"]) if n not in vocab.enums and n not in ("yes", "no")}


def effect_env(vocab, d, inst, by_name=False):
    """사건의 효과의 환경. 6칸 행은 첫 인자가 대상이고(core.expand_emit), 나머지 인자(per line 의 줄 따위)는 알 수 없다.
    새 꼴의 표(by_name)는 인자를 이름이 가리키는 엔티티로 묶고 사건의 값을 그 타입으로 둔다(결정 113)."""
    env = dict(inst, **{p: None for p in d["params"]})
    env[vocab.subject_var] = vocab.subject
    if by_name:
        env.update({p: vocab.names.lookups.get(p) for p in d["params"]})
        env.update({x["name"]: (VALUE_OF, x["type"]) for x in d.get("values", [])})
    elif d["params"]:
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
            env = effect_env(vocab, d, effect_names_env(vocab, feat, evn, inst), getattr(feat, "new_table", False))
            out.append(((eff, "amount"), env, dict(vat, line=getattr(eff["text"], "no", None)), f"사건 {evn} 의 효과"))
    subj = dict(inst, **{vocab.subject_var: vocab.subject})
    table = getattr(feat, "table", "lifecycle")
    for r in feat.rows:
        rat = dict(fat, section=table, row=r["id"], line=r.get("line"))
        who = f"{table} #{r['id']}"
        if r.get("form") == 2 and r["kind"] == "transition":
            out += row_places(vocab, r, rat, who)
        elif r["guard"] is not None:
            out.append(((r, "guard"), subj, rat, who))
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


def value_env(vocab, r):
    """새 꼴의 행의 환경(결정 113): 표의 대상 변수와, on 칸의 사건 모두가 싣는 값. 값은 (VALUE_OF, 타입)으로 적는다.
    인스턴스의 이름은 행에서 묶이지 않으므로(table.check_rows 의 row-name) 넣지 않는다."""
    from .table import row_values
    env = {vocab.subject_var: vocab.subject}
    env.update({n: (VALUE_OF, t) for n, t in row_values(vocab, r)[0].items()})
    return env


def row_places(vocab, r, at, who):
    """새 꼴의 행 하나의 식이 적힌 곳: when, does 의 양, 내보내는 사건의 인자. for every 의 변수는 그 갱신이나 내보냄 안에서만
    묶인다."""
    env = value_env(vocab, r)
    out = []
    if r["guard"] is not None:
        out.append(((r, "guard"), env, at, who))
    for u in r["does"]:
        out.append(((u, "amount"), loop_env(vocab, u["foreach"], env), at, who))
    for s in r["sends"]:
        inner = loop_env(vocab, s["foreach"], env)
        out += [((a, "expr"), inner, at, who) for a in s["args"]]
    return out


def loop_env(vocab, foreach, env):
    if not foreach:
        return env
    return dict(env, **{foreach[0]: Units(vocab, None).coll_entity(foreach[1], env)})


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
        if key == "expect":
            expect_names(vocab, env, holder[key], at, holder["id"])
        zero_divisors(holder[key], at, who)
        if key in ("guard", "expect") or (key == "expr" and "statement" in at):
            Units(vocab, at).cond(holder[key], env)      # 조건 자리(표의 when, 문장, 예시의 expect)
        else:
            Units(vocab, at).check(holder[key], env)
        since_places(holder, key, at, who)
    # since 를 읽는 자리(결정 397): 행의 식을 담은 것(id)마다 맨 바깥의 자리(unread_sinces 의 hold)
    stores = {}
    for r in feat.rows:
        if r.get("form") == 2 and r["kind"] == "transition":
            for u in r["does"]:
                field = (vocab.subject, u["field"])
                stores[id(u)] = "word" if field in vocab.bool_fields or field in vocab.enum_fields else "store"
            for s in r["sends"]:
                stores.update({id(a): "word" for a in s["args"]})
                stores.update({id(a): "store" for a in s.get("values", []) if value_kind(a["type"], vocab) is None})

    def since_places(holder, key, at, who):
        from .function import spelled
        hold = stores.get(id(holder), "condition")
        if at["role"] == "vocabulary":
            if key == "amount":     # 효과의 since 는 어휘를 읽을 때의 effect-target 이다
                return
            hold = "store" if value_kind((holder.get("result") or "").split(",")[0].strip(), vocab) is None else "word"
        for n, form in unread_sinces(holder[key], vocab, hold):
            raise GoetheError("since-unread", at, where=who, text=spelled(n[1]), refs=", ".join(n[2]),
                              **({"form": form} if form else {}))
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
            env0 = param_kinds(d, vocab)
            if fits(ty, interval(d["expr"], env0, vocab), grid(d["expr"], env0, vocab),
                    value_set(d["expr"], env0, vocab)) is None:
                d["basis"] = "type"
    for r in feat.rows:
        if r.get("form") == 2 and r["kind"] == "transition":
            at = {"file": rel(feat.path), "role": "feature", "section": feat.table, "row": r["id"],
                  "line": r.get("line")}
            attempt(row_stores, vocab, r, at)
    # 6칸 행이 'X per line' 으로 내보내면 탐색이 목록의 원소를 이름 line 으로 묶는다(core.LINE, expand_emit). 그 사건의
    # 효과의 양에도 쓸 수 있으므로 그 이름은 받는다(고치기 전처럼 탐색이 셀 때 본다. 결정 202의 1)
    per_line = set() if getattr(feat, "new_table", False) else {
        name for r in feat.rows if r.get("form") != 2 for name, per in r.get("emits", []) if per}
    for evn, d in vocab.events.items():
        eff = d["effect"]
        kind = (eff.get("kind") or eff.get("unmarked")) if eff else None
        if kind:
            ty = vocab.types.get(vocab.field_types.get((kind, eff["field"])))
            want = ty.unit if ty else None
            env = effect_env(vocab, d, effect_names_env(vocab, feat, evn, instance_env(vocab, feat)), getattr(feat, "new_table", False))
            at = {"file": rel(vocab.path), "role": "vocabulary", "line": getattr(eff["text"], "no", None)}
            names_env = dict(env, **{LINE: None}) if evn in per_line else env
            attempt(effect_names, vocab, d, eff["amount"], names_env, at)
            attempt(Units(vocab, at).store, eff["amount"], env, want, f"{kind}.{eff['field']}")
    return errors


def effect_names(vocab, d, amount, env, at):
    """새 꼴의 어휘의 효과의 양에 쓴 이름을 읽을 때 푼다(결정 202. PR #173의 남은 질문 2의 권고를 C-44가 실음).
    그 사건의 인자와 값, 범위의 인스턴스, 표의 대상 변수, 열거 값, yes, no 와 식 안에서 묶은 변수(어느 6칸 행이 그 사건을
    per line 으로 내보내면 line 도. check_new_form)가 아니면 unknown-name 이다. 매개변수
    없는 정의의 이름은 읽을 때 호출로 바뀌어 여기에 오지 않는다(결정 158). 예전에는 탐색이 그 효과를 셀 때에야 '알 수
    없는 이름'이었고, 그 사건을 내보내는 행이 탐색에서 쓰이지 않으면 말없이 지나갔다. 옛 꼴은 이 함수를 부르지 않는다. 새 꼴의 표가 내보내지
    않는 사건의 이름은 env 가 모두 받는다(effect_names_env)."""
    allowed = (set(env) | set(d["params"]) | {x["name"] for x in d.get("values", [])} | vocab.enums
               | {"yes", "no"})
    for n in free_names(amount):
        if n not in allowed:
            raise GoetheError("unknown-name", at, name=n)


def expect_names(vocab, names, e, at, xid):
    """새 꼴의 예시의 expect 가 읽지 못하는 이름을 읽을 때 알린다(결정 213. 6-1의 (가)). names 는 places 가 주는 expect 의
    환경({범위의 인스턴스: 엔티티}, 대상의 인스턴스가 먼저)이다. 범위의 인스턴스 이름, 열거 값, yes, no 와 식 안에서 묶은
    변수가 아닌 이름(unknown)과, 표의 대상이 아닌 인스턴스에 바로 붙인 .필드(field)가 example-expect 의 오류다. 예전에는
    탐색이 그 예시를 견줄 때 평가가 멈춰 그 예시의 충돌(example-conflict)이었다.

    표의 대상의 인스턴스에 그 엔티티에 없는 필드를 붙인 것(c1.zzz, no-field)과 열거 값에 붙인 .필드(Active.value,
    enum-field)도 같은 오류다(1단계의 사, PR #180 남은 질문 29, 결정 223). 예전에는 평가되면 그 예시의 충돌이고, 평가되지
    않는 자리면 말없이 지나갔다. 탐색이 인스턴스의 이름으로 읽는 id(model.field)는 필드로 본다.

    예·아니오 값 yes, no 에 붙인 .필드(yes.value, yesno-field)와 for some 으로 묶은 변수에 그 모음이 담는 엔티티에 없는
    필드를 붙인 것(for some counter in counters: counter.zzz …, bound-field)도 같은 오류다(1단계의 사, PR #180 남은 질문
    65, 결정 232). for every 와 sum of 로 묶은 변수도 for some 과 같게 본다(남은 질문 75, 결정 237). 엔티티의 복수형
    (counters)의 개체에 붙인 id 는 탐색이 인스턴스의 이름으로 읽어 받지만, 목록(o1.lines, lines of orders)의 항목에 붙인
    id 는 항목에 이름이 없어 오류다(item-id. 남은 질문 76, 결정 238. 예전에는 평가되면 탐색의 unknown-field 가 그 예시의
    충돌이었다). 항목 엔티티에 id 라는 필드가 있으면 그 필드다. 범위의 인스턴스 이름은 yes, no 일 수 없으므로
    (world-field 의 enum-name) 묶이지 않은 yes, no 는 늘 그 값이다. 묶은 변수는 탐색처럼 변수가 먼저다(bound_fields).
    예시마다 처음 것 하나만 알린다."""
    allowed = set(names) | vocab.enums | {"yes", "no"}
    for n in free_names(e):
        if n not in allowed:
            raise GoetheError("example-expect", at, id=xid, name=n, reason=part("example-expect", "unknown", name=n))
    subj = vocab.entities[vocab.subject]
    for n, fld in free_fields(e):
        kind = names.get(n)
        if n in allowed and kind is not None and kind != vocab.subject:
            raise GoetheError("example-expect", at, id=xid, name=f"{n}.{fld}",
                              reason=part("example-expect", "field", name=n, subject=vocab.subject, entity=kind,
                                          lookup=kind.lower()))
        if kind == vocab.subject and subj.spec(fld) is None and fld != "id":
            raise GoetheError("example-expect", at, id=xid, name=f"{n}.{fld}",
                              reason=part("example-expect", "no-field", subject=vocab.subject, field=fld,
                                          fields=", ".join(nm for nm, _ in subj.fields)))
        if kind is None and n in vocab.enums:
            raise GoetheError("example-expect", at, id=xid, name=f"{n}.{fld}",
                              reason=part("example-expect", "enum-field", value=n))
        if kind is None and n in ("yes", "no"):
            raise GoetheError("example-expect", at, id=xid, name=f"{n}.{fld}",
                              reason=part("example-expect", "yesno-field", value=n))
    for var, fld, kind, binder, is_list in bound_fields(e, vocab, names):
        ent = vocab.entities[kind]
        if ent.spec(fld) is not None or (fld == "id" and not is_list):
            continue
        fields = ", ".join(nm for nm, _ in ent.fields)
        if fld == "id":     # 목록의 항목에는 이름이 없다(결정 238)
            raise GoetheError("example-expect", at, id=xid, name=f"{var}.{fld}",
                              reason=part("example-expect", "item-id", var=var, binder=binder, entity=kind,
                                          fields=fields))
        raise GoetheError("example-expect", at, id=xid, name=f"{var}.{fld}",
                          reason=part("example-expect", "bound-field", var=var, binder=binder, entity=kind,
                                      field=fld, fields=fields))
    for inner, fld, ref, hops in chained_fields(e, vocab, names):
        path = show(inner)
        # 인스턴스나 묶은 변수의 참조 필드를 한 겹 거치는 경로(b1.room.taken)는 읽는다(PR #205 의 남은 질문 5, 사용자가
        # 2026-12-22 에 정함. 결정 262 의 읽는 자리에 expect 를 더함). 두 겹은 지금처럼 오류이고 둘째 겹을 알린다
        if hops == 1 and ref is not None:
            ent = vocab.entities[ref]
            if ent.spec(fld) is not None or fld == "id":
                continue
            raise GoetheError("example-expect", at, id=xid, name=f"{path}.{fld}",
                              reason=part("example-expect", "ref-field", path=path, entity=ref, field=fld,
                                          fields=", ".join(nm for nm, _ in ent.fields)))
        if ref is not None:
            raise GoetheError("example-expect", at, id=xid, name=f"{path}.{fld}",
                              reason=part("example-expect", "ref-path", path=path, field=fld, entity=ref,
                                          lookup=ref.lower()))
        raise GoetheError("example-expect", at, id=xid, name=f"{path}.{fld}",
                          reason=part("example-expect", "value-path", path=path))


def chained_fields(e, vocab, names):
    """식 e 에서 경로 <이름>.<필드> 뒤에 다시 붙인 .필드들 [(안쪽 경로, 필드, 안쪽 필드가 가리키는 엔티티, 겹수)] (나온 차례.
    안쪽이 바깥보다 먼저). 탐색은 필드의 값(수, 열거 값, 목록)에서 필드를 찾지 못하므로(model.field) c1.value.zzz 는
    평가되면 늘 unknown-field 다. 엔티티는 안쪽 필드가 다른 엔티티를 가리킬 때 그 엔티티이고 아니면 None 이다. 겹수는 안쪽
    경로가 이름에서 거친 필드의 수다(m1.drawer.total 은 1, b1.room.wing.open 은 2. C-59). 묶은 변수는 bound_fields 처럼
    모음의 엔티티로 푼다."""
    units = Units(vocab, None)
    out = []

    def hops(x):
        """필드의 사슬 x 가 이름에서 거친 필드의 수. 이름에서 시작하지 않으면 None."""
        n = 0
        while x[:1] == ("field",):
            x, n = x[1], n + 1
        return n if x[:1] == ("var",) else None

    def go(x, env):
        if isinstance(x, list):
            for y in x:
                go(y, env)
            return
        if not isinstance(x, tuple) or not x:
            return
        tag = x[0]
        if tag == "field":
            go(x[1], env)
            if x[1][:1] == ("field",) and hops(x[1]) is not None:
                out.append((x[1], x[2], units.entity(x[1], env), hops(x[1])))
        elif tag in ("forall", "forsome"):
            go(x[2], env)
            go(x[3], dict(env, **{x[1]: units.coll_entity(x[2], env)}))
        elif tag == "sum":
            go(x[3], env)
            inner = dict(env, **{x[2]: units.coll_entity(x[3], env)})
            go(x[1], inner)
            go(x[4], inner)
        else:
            for y in x[1:]:
                go(y, env)
    go(e, dict(names))
    return out


def bound_fields(e, vocab, names):
    """식 e 에서 for some, for every, sum of 로 묶은 변수에 바로 붙인 .필드들 [(변수, 필드, 모음의 엔티티, 묶은 말, 목록인가)]
    (나온 차례. 1단계의 사, PR #180 남은 질문 65·75·76, 결정 232·237·238). 묶은 말은 겉말 'for some', 'for every',
    'sum of' 이다. 모음의 엔티티는 탐색이 그 모음을 도는 것과 같게 Units.coll_entity 로 정한다: 엔티티의 복수형(counters)은
    그 엔티티, 목록 필드(o1.lines, order.lines)와 '<목록 필드> of <모음>' 은 항목 엔티티다. 목록인가는 뒤의 둘(목록의
    항목)이면 참이다. names 는 expect 의 환경({범위의 인스턴스: 엔티티})이고, 안쪽의 모음은 바깥에서 묶은 변수의
    엔티티로도 푼다. 엔티티를 정하지 못하는 모음의 변수는 보지 않는다. 안쪽에서 같은 이름을 다시 묶으면 어느 말로
    묶었든 안쪽이 가린다."""
    units = Units(vocab, None)
    out = []

    def bind(env, by, var, coll, binder):
        """var 를 묶은 안쪽의 (환경, 묶은 변수들). 환경은 coll_entity 가 읽는 {이름: 엔티티}다."""
        return (dict(env, **{var: units.coll_entity(coll, env)}),
                dict(by, **{var: (binder, coll[0] in ("pathcoll", "listof"))}))

    def go(x, env, by):
        if isinstance(x, list):
            for y in x:
                go(y, env, by)
            return
        if not isinstance(x, tuple) or not x:
            return
        tag = x[0]
        if tag == "field" and isinstance(x[1], tuple) and x[1][:1] == ("var",) and x[1][1] in by:
            kind = env.get(x[1][1])
            if kind in vocab.entities:
                use = (x[1][1], x[2], kind) + by[x[1][1]]
                if use not in out:
                    out.append(use)
            return
        if tag in ("forall", "forsome"):
            go(x[2], env, by)
            go(x[3], *bind(env, by, x[1], x[2], "for some" if tag == "forsome" else "for every"))
        elif tag == "sum":
            go(x[3], env, by)
            inner = bind(env, by, x[2], x[3], "sum of")
            go(x[1], *inner)
            go(x[4], *inner)
        elif tag in ("call", "count", "lookup", "listof"):
            go(x[2], env, by)
        elif tag == "pathcoll":
            go(x[1], env, by)
        elif tag in ("var", "ents"):
            return
        else:
            for y in x[1:]:
                go(y, env, by)
    go(e, dict(names), {})
    return out


def free_fields(e):
    """식 e 에서 묶이지 않은 이름에 바로 붙인 .필드들 [(이름, 필드)] (나온 차례). 묶는 꼴은 table.free_names 와 같다."""
    out = []

    def go(x, b):
        if isinstance(x, list):
            for y in x:
                go(y, b)
            return
        if not isinstance(x, tuple) or not x:
            return
        tag = x[0]
        if tag == "field" and isinstance(x[1], tuple) and x[1][:1] == ("var",) and x[1][1] not in b:
            if (x[1][1], x[2]) not in out:
                out.append((x[1][1], x[2]))
            return
        if tag in ("forall", "forsome"):
            go(x[2], b)
            go(x[3], b | {x[1]})
        elif tag == "sum":
            go(x[3], b)
            go(x[1], b | {x[2]})
            go(x[4], b | {x[2]})
        elif tag in ("call", "count", "lookup", "listof"):
            go(x[2], b)
        elif tag == "pathcoll":
            go(x[1], b)
        elif tag in ("var", "ents"):
            return
        else:
            for y in x[1:]:
                go(y, b)
    go(e, frozenset())
    return out


def update_store(vocab, units, u, env):
    """does 의 갱신 하나의 새 값이 그 필드에 담을 수 있는 종류와 단위인가. 아니면 오류를 낸다."""
    key = (vocab.subject, u["field"])
    if key in vocab.bool_fields or key in vocab.enum_fields:    # becomes 가 담는 열거 값, 예·아니오 값(결정 177)
        units.store_word(u["amount"], loop_env(vocab, u["foreach"], env), key)
        return
    ty = vocab.types.get(vocab.field_types.get(key))
    units.store(u["amount"], loop_env(vocab, u["foreach"], env), ty.unit if ty else None, f"{vocab.subject}.{u['field']}")


def unfit(vocab, r, u):
    """갱신 u 의 새 값이 (changes) 를 붙여도 담을 수 없는 값인가(C-112). check_new_form 이 부름을 푼 뒤에 본다."""
    try:
        update_store(vocab, Units(vocab, None), u, value_env(vocab, r))
    except GoetheError:
        return True
    return False


def row_stores(vocab, r, at):
    """새 꼴의 행이 담는 자리: does 의 새 값은 그 필드의 단위이고, 내보내는 사건의 값은 그 타입의 단위나 종류다.
    엔티티 인자는 그 엔티티의 개체를 가리켜야 한다."""
    env = value_env(vocab, r)
    units = Units(vocab, at)
    for u in r["does"]:
        update_store(vocab, units, u, env)
    for s in r["sends"]:
        inner = loop_env(vocab, s["foreach"], env)
        for p, a in s.get("entities", []):
            want = vocab.names.lookups.get(p)
            if not units.points(a, inner, want):
                raise GoetheError("expr-kind", at, reason=part("expr-kind", "argument", name=s["event"], param=p,
                                                               entity=want, text=show(a)))
            if want == vocab.subject and units.is_item(a, inner):
                # 대상의 자리에 온 목록의 항목(C-106, 결정 492). 예전에는 말없이 받아, 맞는 운영 기록이 있을 수 없는 진술이 통과했다.
                # 대상이 아닌 엔티티의 자리에는 지금처럼 항목을 싣는다
                raise GoetheError("row-emit", at, place=f"{at['section']} #{r['id']}", event=s["event"],
                                  reason=part("row-emit", "item", name=p, subject=want, text=show(a),
                                              var=(s["foreach"] or ("x",))[0], all=want.lower() + "s"))
        for a in s.get("values", []):
            ty, what = a["type"], f"{s['event']} 의 값 {a['name']}"
            kind = value_kind(ty, vocab)
            if kind is None:
                t = vocab.types.get(ty)
                units.store(a["expr"], inner, t.unit if t else None, what)
                continue
            got = units.u(a["expr"], inner)
            if kind[0] == YESNO:
                got = units.yes_value(a["expr"], inner, got)
            # 열거 값은 그 타입의 값이다(결정 173, 174, 200): 맨 이름은 그 값 가운데 하나이고, 경로·값·호출은 그 값의 모임이
            # 모두 그 타입의 값 안에 있다(결정 200의 2. 결정 178의 규칙)
            if (got != ANY and got not in kind) or (got == ENUM and not units.enum_fits(a["expr"], inner,
                                                                                       vocab.enum_types.get(ty))):
                units.taken(a["expr"], inner, vocab.enum_types.get(ty), f"사건 {s['event']} 의 값 {a['name']}")
                raise GoetheError("expr-kind", at, reason=part("expr-kind", "value", text=show(a["expr"]),
                                                               event=s["event"], name=a["name"], type=ty,
                                                               hint=split_hint(got, kind)))


def split_hint(got, kind):
    """예·아니오 값의 자리(kind 는 value_kind 의 것)에 조건이나 예·아니오를 내는 부름을 주었으면 두 행으로 나누라는 글, 아니면 빈 글."""
    return part("expr-kind", "condition-value") if got == BOOL and kind[0] == YESNO else ""


def value_kind(ty, vocab):
    """수가 아닌 값의 타입이 받는 식의 갈래(예·아니오 값이나 열거 값). 수 타입이면 None."""
    if ty == "yes or no" or ty in vocab.bool_types:
        return (YESNO, YESLIT)
    if ty in vocab.enum_types:
        return (ENUM,)
    return None


def callee(vocab, name):
    """호출이 부르는 것: 어휘의 정의, 없으면 같은 폴더의 함수(C-54 가). 함수는 정의와 같은 꼴의 사전(params, ptypes,
    result, line)이고 "function" 에 함수(function.Function)가 있다. 둘 다 없으면 None."""
    d = vocab.defines.get(name)
    if d is None:
        d = (getattr(vocab, "functions", None) or {}).get(name)
    return d


def yesno_call(vocab, e):
    """식 e 가 (맨 바깥의 since 를 지나) 결과 타입이 yes or no 인 부름 하나인가(이름 붙은 예·아니오 타입 포함). 어휘의 정의,
    함수, 결정표의 부름이 모두 그렇다. 필드처럼 equals yes, equals no 로만 조건이 된다(결정 260. 2단계의 바)."""
    e = based(e)
    if e[0] != "call":
        return False
    res = (callee(vocab, e[1]) or {}).get("result") or ""
    return " ".join(res.split()) == "yes or no" or res.split(",")[0].strip() in vocab.bool_types


def bare_reason(e):
    """그대로 조건으로 쓴 예·아니오 값 e(맨 경로나 맨 부름)의 글. 맨 바깥의 since 는 빼고 적는다."""
    e = based(e)
    return part("expr-kind", "yesno-bare", text=show(e), rule=260 if e[0] == "call" else 161)


def resolve_calls(e, vocab, at):
    """새 꼴의 호출 ("call", 이름, [인자…], [인자 이름…]) 의 인자를 정의의 매개변수 차례로 다시 놓은 식(결정 116).
    함수(C-54 가)도 같다. 어휘에 없는 정의는 그대로 둔다(평가할 때 unknown-define 이다)."""
    if isinstance(e, list):
        return [resolve_calls(x, vocab, at) for x in e]
    if not isinstance(e, tuple):
        return e
    e = (e[0],) + tuple(resolve_calls(x, vocab, at) for x in e[1:])
    if e[0] != "call" or len(e) < 4 or callee(vocab, e[1]) is None:
        return e
    params, given = callee(vocab, e[1])["params"], dict()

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
    return outermost(e)[0] == "since"


def unread_sinces(e, vocab, hold):
    """식 e 의 since 가운데 검사기가 근거로 읽지 않는 자리의 것들 [(노드, 글의 꼴)](결정 397, C-72). 예전에는 말없이 받아, 통과가 그
    근거를 보았다는 말로 읽혔다. hold 는 e 의 맨 바깥의 자리다: store 는 수를 담는 자리(does 의 새 값, 내보내는 값, 정의의 결과.
    함수와 결정표의 결과는 function.sinces 가 봄), word 는 수가 아닌 값을 담는 자리(does 의 새 값도. 결정 420), condition 은 조건과 문장, None 은 담는 식의
    안쪽이다. 뒤의 셋은 글의 꼴이기도 하다. 읽는 자리는 다음이 전부다.
      1. 수를 담는 자리의 맨 바깥(as 를 지나): row_basis, 정의의 basis. 함수나 결정표의 수 입력에 준 인자의 맨 바깥도 같다
         (arguments_without_basis)
      2. 거절할 수 있거나 requires 가 있는 함수나 결정표의 부름 바로 뒤(function.covered)
      3. 수 입력을 받는 함수나 결정표의 부름을 감싼 곳: 그 인자들의 근거다(arguments_without_basis)
      4. 리터럴이 아닌 수로 나누는 나눗셈과 나머지를 감싼 곳(divisors_without_basis)
      5. <단위>.<명제> 를 인용하고 그 단위의 부름을 감싼 곳(model.Model.cite). does 와 emits 밖의 것도 탐색이 참인지 본다(결정 407).
         그래서 그 밖에서도 같게 읽는다(결정 413. 예전에는 두 칸에서만 읽어, 수 입력이 없는 단위의 명제를 불변식에서 들면 오류였다)"""
    inner = "condition" if hold == "condition" else None

    def go(x, hold=inner):
        return unread_sinces(x, vocab, hold)
    if isinstance(e, list):
        return [n for x in e for n in go(x)]
    if not isinstance(e, tuple) or not e:
        return []
    if e[0] == "as":
        return go(e[1], hold)
    if e[0] == "since":
        return ([] if hold == "store" or since_read(e, vocab) else [(e, hold)]) + go(e[1])
    fn = (callee(vocab, e[1]) or {}).get("function") if e[0] == "call" else None
    if fn is not None:
        return [n for p, a in zip(fn.params, e[2])
                for n in go(a, "store" if value_kind(fn.ptypes[p], vocab) is None else "word")]
    if e[0] == "call":      # 어휘의 정의가 받는 것은 엔티티뿐이다(결정 103). 없는 이름의 인자는 무엇인지 모른다. 이름부터 고친다(unknown-define)
        return [n for a in e[2] for n in go(a, "word")] if e[1] in vocab.defines else []
    return [n for x in e[1:] for n in go(x)]


def outermost(e):
    """식 e 에서 맨 바깥의 as 를 벗긴 것."""
    while e[0] == "as":
        e = e[1]
    return e


def based(e):
    """식 e 에서 맨 바깥의 since 를 벗긴 것(근거를 댄 값)."""
    while e[0] == "since":
        e = e[1]
    return e


def core(e):
    """식 e 에서 맨 바깥의 as 와 since 를 모두 벗긴 것(담는 값 그 자체)."""
    while e[0] in ("as", "since"):
        e = e[1]
    return e


def basis_call(e, vocab):
    """식 e 가 (as 를 지나) 부르는 쪽이 근거를 보여야 하는 부름, 곧 거절할 수 있거나 requires 가 있는 함수나 결정표의 부름인가
    (function.covered 와 같은 두 가지)."""
    e = outermost(e)
    fn = (callee(vocab, e[1]) or {}).get("function") if e[0] == "call" else None
    return fn is not None and (fn.requires is not None or bool(fn.refuses))


def since_read(n, vocab):
    """since 노드 n 이 감싼 식 때문에 검사기가 읽는 근거인가(unread_sinces 의 2~5)."""
    if basis_call(n[1], vocab):
        return True
    for x in walk(n[1]):
        if x[0] in ("div", "rem") and x[2][0] != "num":
            return True
        fn = (callee(vocab, x[1]) or {}).get("function") if x[0] == "call" else None
        if fn is not None and (any(vocab.types.get(fn.ptypes[p]) is not None for p in fn.params)
                               or any(ref.partition(".")[0] == x[1] and "." in ref for ref in n[2])):
            return True
    return False


def zero_divisors(e, at, who):
    for n in walk(e):
        if n[0] in ("div", "rem") and n[2] == ("num", 0):
            raise GoetheError("zero-divisor", at, where=who, op=OPS[n[0]])


def show_unit(u):
    return part("unit-mismatch", "none") if u in (None, LIT, CNT) else u


class Unknown(str):
    """범위만 아는 이름의 종류(effect_names_env, 결정 422). 이름을 담는 필드(VALUE)와 똑같이 견주고, 수나 조건이나 모음의 자리에 적으면 종류가
    아니라 모르는 이름이라고 알린다. 어느 범위에서도 읽지 못하므로 이름부터 고칠 일이다."""


UNKNOWN = Unknown(VALUE)


class Item(str):
    """목록의 항목을 도는 변수의 엔티티의 이름. 개체와 달리 항목에는 이름(.id)이 없다(결정 238)."""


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
        # 맨 경로(machine.lit)와, 예·아니오를 내는 맨 부름(rich(machine: machine))은 조건이 아니다(결정 161, 260의 2)
        if got == YESNO or yesno_call(self.v, e):
            raise GoetheError("expr-kind", self.at, reason=bare_reason(e))
        if got not in (ANY, BOOL):
            raise self.misplaced(got, e, "condition")

    def misplaced(self, got, e, place):
        """종류가 got 인 식 e 가 자리(place)에 맞지 않는다는 오류."""
        if got is UNKNOWN and e[0] == "var":
            return GoetheError("unknown-name", self.at, name=e[1])
        return GoetheError("expr-kind", self.at, reason=part("expr-kind", place, text=show(e)))

    def num(self, x, e):
        """산술의 항과 담는 자리: 조건이나 수가 아닌 값이면 오류다."""
        if x in NOT_NUMBER:
            raise self.misplaced(x, e, "number")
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
        if CNT in (a, b):       # count of 는 더하고 빼고 견줄 때 리터럴처럼 상대의 단위를 받는다(5-3 의 (가))
            return b if a == CNT else a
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
        if sp is None and e[2] == "id" and not isinstance(owner, Item):
            return VALUE        # 개체의 .id 는 이름을 담는 필드와 같다(결정 423, C-77). 목록의 항목에는 이름이 없다
        if sp is not None and sp[0] in ("enum", "ref", "list", "name"):
            return VALUE
        if sp is None or sp[0] != "num":
            return ANY
        ty = self.v.types.get(self.v.field_types.get((owner, e[2])))
        return ty.unit if ty else None

    def value_unit(self, ty):
        if ty is UNKNOWN:
            return UNKNOWN
        kind = value_kind(ty, self.v)
        if kind is not None:
            return kind[0]
        t = self.v.types.get(ty)
        if t is not None:
            return t.unit
        return None if ty in self.v.numeric else ANY

    def enum_values(self, e, env):
        """열거 값인 식이 가질 수 있는 값의 목록(결정 174): 필드의 one of 나 열거 타입, 받는 사건의 값의 타입, 정의의
        결과 타입. 맨 열거 이름은 그 이름 하나다. 알 수 없으면 None."""
        while e[0] == "since":
            e = e[1]
        if e[0] == "var":
            got = env.get(e[1])
            if isinstance(got, tuple):
                return self.v.enum_types.get(got[1])
            return [e[1]] if e[1] not in env and e[1] in self.v.enums else None
        if e[0] == "field":
            owner = self.entity(e[1], env)
            sp = self.v.entities[owner].spec(e[2]) if owner else None
            if sp is not None and sp[0] == "enum":
                return sp[1]
            return self.v.enum_types.get(self.v.field_words.get((owner, e[2]))) if sp is not None else None
        if e[0] == "call":
            res = " ".join(((callee(self.v, e[1]) or {}).get("result") or "").split())
            if res.startswith("one of"):
                return [x.strip() for x in res[len("one of"):].split(",") if x.strip()]
            return self.v.enum_types.get(res.split(",")[0].strip())
        return None

    def field_values(self, key):
        """열거 필드의 값의 목록: 괄호 안의 one of 이거나 이름 붙은 열거 타입의 값."""
        sp = self.v.entities[key[0]].spec(key[1])
        if sp is not None and sp[0] == "enum":
            return sp[1]
        return self.v.enum_types.get(self.v.field_words.get(key))

    def enum_fits(self, e, env, vals):
        """열거 값의 식 e 가 값의 모임 vals 인 열거의 값인가(결정 174, 177, 200). 맨 이름은 그 안에 들어야 하고, 타입을
        아는 식은 그 값의 모임이 모두 vals 안에 있어야 한다(결정 178의 규칙을 열거에 댐. 예전에는 모임이 같아야 했다).
        어느 쪽이든 모르면 맞다고 본다."""
        got = self.enum_values(e, env)
        if got is None or vals is None:
            return True
        name = self.bare_enum(e, env)
        return name in vals if name else set(got) <= set(vals)

    def store_word(self, e, env, key):
        """does 의 becomes 가 열거 필드나 예·아니오 필드에 담는 새 값(결정 177): 그 필드의 타입의 값이다. 예·아니오
        필드에는 yes, no, 예·아니오 값과 부름의 예·아니오 답을 담고 조건은 담지 않는다(결정 161, 421, 425. yes_value). 열거 필드에는
        같은 열거의 값을 담는다."""
        got = self.u(e, env)
        if key in self.v.bool_fields:
            got = self.yes_value(e, env, got)
            word = self.v.field_words.get(key)
            ok, ty = got in (ANY, YESNO, YESLIT), word if word in self.v.bool_types else "yes or no"
        else:
            vals = self.field_values(key)
            word = self.v.field_words.get(key)
            ok = got in (ANY, ENUM) and (got == ANY or self.enum_fits(e, env, vals))
            ty = word if word in self.v.enum_types else "one of " + ", ".join(vals or [])
        if not ok:
            self.taken(e, env, [] if key in self.v.bool_fields else vals, f"{key[0]}.{key[1]}")
            kind = (YESNO,) if key in self.v.bool_fields else (ENUM,)
            raise GoetheError("expr-kind", self.at, reason=part("expr-kind", "update", text=show(e),
                                                                field=f"{key[0]}.{key[1]}", type=ty,
                                                                hint=split_hint(got, kind)))

    def same_enum(self, a, b, env):
        """열거끼리의 equals, is not(결정 174, 200). 맨 이름은 다른 쪽 열거의 값이어야 하고, 타입을 아는 양쪽은 값이 하나라도
        겹쳐야 한다(겹치지 않으면 equals 는 늘 거짓이다. 예전에는 값의 모임이 같아야 했다). 한쪽이라도 값을 모르거나 양쪽이
        맨 이름이면 받는다(맨 이름에는 타입 하나가 없다. 결정 167의 2)."""
        av, bv = self.enum_values(a, env), self.enum_values(b, env)
        if av is None or bv is None:
            return
        abare, bbare = self.bare_enum(a, env), self.bare_enum(b, env)
        if abare and bbare:
            return
        if abare or bbare:
            name, other, vals = (abare, b, bv) if abare else (bbare, a, av)
            if name not in vals:
                raise GoetheError("expr-kind", self.at, reason=part(
                    "expr-kind", "enum-value", value=name, text=show(other), values=", ".join(vals)))
            return
        if not set(av) & set(bv):
            raise GoetheError("expr-kind", self.at, reason=part(
                "expr-kind", "enum-types", a=show(a), av=", ".join(av), b=show(b), bv=", ".join(bv)))

    def taken(self, e, env, vals, what):
        """열거 값의 자리(what. 그 값은 vals)에 적은 맨 이름이 그 값 가운데 하나인데, 같은 이름의 개체(표의 대상, 매개변수, 묶은 변수)로 먼저
        읽혔으면 그렇게 알린다(결정 451의 4, C-85). 아니면 부른 쪽의 오류를 낸다."""
        e = based(e)
        if e[0] == "var" and isinstance(env.get(e[1]), str) and e[1] in (vals or ()):
            raise GoetheError("expr-kind", self.at, reason=part("expr-kind", "taken", text=e[1], what=what, entity=env[e[1]]))

    def yes_value(self, e, env, got):
        """예·아니오 값을 담는 자리(행의 예·아니오 필드, 사건의 예·아니오 값, 함수와 결정표의 예·아니오 입력)에 적은 식 e 의 갈래. got 은 u 가
        낸 갈래다. 부름이 값의 전부이면 그 예·아니오 답은 조건이 아니라 담는 값이다. 함수와 결정표(결정 421, C-77)와 어휘의 정의(결정 425,
        C-78)가 같다. 비교와 술어는 조건이다."""
        if self.yes_word(e, env):   # 같은 이름의 열거 값보다 먼저 예·아니오 값이다(평가 반복 3바퀴의 오류 2의 이웃)
            return YESLIT
        return YESNO if got == BOOL and core(e)[0] == "call" else got

    def yes_word(self, e, env):
        """예·아니오 값의 자리(예·아니오 값과 견주는 equals 의 오른쪽, 예·아니오 필드의 becomes, 예·아니오 타입의 내보내는
        값)에 온 맨 이름 yes, no 인가. 그 자리에서는 다른 선언이 같은 이름을 열거 값으로 써도(type Answer is one of yes, no)
        예·아니오 값으로 읽는다(평가 반복 3바퀴의 오류 2). 예전에는 열거 값으로 먼저 읽어 바르게 쓴 machine.lit equals yes 가
        expr-kind 오류였다. 묶인 변수는 지금처럼 변수다(탐색 model.ev 가 변수를 먼저 읽음). 근거를 붙인 값(yes since …)은
        u 와 bare_enum 처럼 그 값으로 본다(다른 선언이 있든 없든 판정이 같게)."""
        e = based(e)
        return e[0] == "var" and e[1] in ("yes", "no") and e[1] not in env

    def bare_enum(self, e, env):
        """맨 열거 이름이면 그 이름, 아니면 None."""
        e = based(e)
        return e[1] if e[0] == "var" and e[1] not in env and e[1] in self.v.enums else None

    def entity(self, e, env):
        if e[0] == "var":
            got = env.get(e[1])
            return None if isinstance(got, tuple) else got
        if e[0] == "call":      # 결과 타입이 엔티티인 정의의 호출
            res = ((callee(self.v, e[1]) or {}).get("result") or "").split(",")[0].strip()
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

    def is_item(self, e, env, seen=()):
        """식 e 의 값이 목록의 항목인가. 항목을 도는 변수와, 받은 인자를 그대로 내는 정의에 그 변수를 준 부름이다. 그 밖의 경로와 조회는
        이름이 있는 개체를 낸다."""
        if e[0] == "var":
            return isinstance(env.get(e[1]), Item)
        d = self.v.defines.get(e[1]) if e[0] == "call" else None
        if d is None or e[1] in seen:
            return False
        given = zip(e[3] if len(e) > 3 else d["params"], e[2])      # 인자의 차례를 아직 놓지 않은 부름은 이름으로 짝짓는다
        return self.is_item(d["expr"], {p: Item() for p, a in given if self.is_item(a, env, seen)}, seen + (e[1],))

    def coll_entity(self, c, env):
        if c[0] == "ents":
            return c[1]
        if c[0] == "pathcoll" and c[1][0] == "field":      # for every l in machine.lines
            owner = self.entity(c[1][1], env)
            sp = self.v.entities[owner].spec(c[1][2]) if owner else None
            return Item(sp[1]) if sp and sp[0] == "list" else None
        if c[0] == "listof":
            owner = self.coll_entity(c[2], env)
            sp = self.v.entities[owner].spec(c[1]) if owner else None
            return Item(sp[1]) if sp and sp[0] == "list" else None
        return None

    def collection(self, c, env):
        """sum of, for every, for some 이 도는 모음의 엔티티(coll_entity). in 뒤의 경로가 모음이 아닌 줄 아는 때(목록이 아닌
        필드, 받은 값, 열거 값과 yes, no, 개체 하나를 가리키는 이름)는 읽을 때 expr-kind 오류다(평가 반복 3바퀴의 멈춤 가.
        예전에는 탐색이 TypeError 로 멈췄다). 모르는 것(주인을 모르는 필드, 모르는 이름)은 지금처럼 넘긴다."""
        if c[0] == "listof":      # '<목록 필드> of <모음>': 모음의 엔티티에서 그 이름이 목록이 아닌 필드면 모음이 아니다
            owner = self.collection(c[2], env)
            sp = self.v.entities[owner].spec(c[1]) if owner else None
            if sp is not None and sp[0] != "list":
                raise GoetheError("expr-kind", self.at, reason=part("expr-kind", "collection", text=f"{owner}.{c[1]}"))
        elif c[0] == "pathcoll":
            p = c[1]
            if p[0] == "field":
                owner = self.entity(p[1], env)
                sp = self.v.entities[owner].spec(p[2]) if owner else None
                bad = sp[0] != "list" if sp is not None else self.u(p, env) != ANY
            else:
                bad = self.u(p, env) != ANY
            if bad:
                raise self.misplaced(self.u(p, env), p, "collection")
        return self.coll_entity(c, env)

    def points(self, a, env, want):
        """a 가 엔티티 want 의 개체를 가리킬 수 있는가. want 가 없으면 갈래만 걷는다."""
        got = self.u(a, env)
        if not want:
            return True
        ent = self.entity(a, env)
        inner = based(a)      # 근거를 붙인 인자도 그 값으로 본다
        # 주인을 아는 필드와 결과 타입을 적은 호출은 개체를 가리키는지 안다
        known = ((inner[0] == "field" and self.entity(inner[1], env) is not None)
                 or (inner[0] == "call" and bool((callee(self.v, inner[1]) or {}).get("result"))))
        return not (got not in (ANY, VALUE) or ent not in (None, want) or (known and ent is None))

    def argument(self, name, param, ty, a, env, noun="함수"):
        """함수나 결정표 name 의 입력 param(타입 ty)에 준 인자 a(C-54 가, 나). 수 타입은 담는 자리처럼 단위를 보고(결정 131),
        예·아니오 타입은 예·아니오 값(yes_value)을, 열거 타입은 그 열거의 값을 받는다(store_word 와 같은 규칙)."""
        kind = value_kind(ty, self.v)
        if kind is None:
            t = self.v.types.get(ty)
            self.store(a, env, t.unit if t else None, f"{noun} {name} 의 입력 {param}")
            return
        got = self.u(a, env)
        if kind[0] == YESNO:
            ok = self.yes_value(a, env, got) in (ANY, YESNO, YESLIT)
        else:
            ok = got in (ANY, ENUM) and (got == ANY or self.enum_fits(a, env, self.v.enum_types.get(ty)))
        if not ok:
            self.taken(a, env, self.v.enum_types.get(ty), f"{noun} {name} 의 입력 {param}")
            raise GoetheError("expr-kind", self.at, reason=part("expr-kind", "fn-argument", text=show(a), name=name,
                                                                param=param, type=ty, noun=noun,
                                                                hint=split_hint(got, kind)))

    def u(self, e, env, in_as=False):
        """식 e 의 단위(또는 수가 아닌 값의 갈래). count of 는 더하고 빼고 견주는 자리(counted) 밖에서는 단위 없는 수다."""
        got = self.counted(e, env, in_as)
        return None if got == CNT else got

    def cn(self, e, env):
        """더하고 빼고 견주는 수 자리의 항의 단위. count of 와 그것을 리터럴, count of 와 더하고 뺀 것은 CNT 다."""
        return self.num(self.counted(e, env), e)

    def counted(self, e, env, in_as=False):
        k = e[0]
        if k == "num":
            return LIT
        if k == "var":     # 범위의 개체에 묶인 변수는 개체, 묶이지 않은 열거 값의 이름은 열거의 값이다
            got = env.get(e[1])
            if isinstance(got, tuple):      # 받는 사건이 싣는 값(새 꼴의 행)
                return self.value_unit(got[1])
            if got:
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
            d = callee(self.v, e[1])
            if d is not None and d.get("function") is not None:     # 함수의 인자는 그 입력 타입의 값이다(C-54 가)
                for p_, a in zip(d["params"], e[2]):
                    self.argument(e[1], p_, d["function"].ptypes[p_], a, env, d["function"].NOUN)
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
            return self.same(self.cn(e[2], env), self.cn(e[3], env), "+" if e[1] == "+" else "-")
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
            return self.counted(e[1], env, in_as)
        if k == "sum":
            env2 = dict(env, **{e[2]: self.collection(e[3], env)})
            if e[4] is not None:
                self.cond(e[4], env2)
            return self.n(e[1], env2)
        if k == "count":       # count of 사건(인자): 인자는 사건이 가리키는 개체다(부록)
            # 횟수는 사건마다 대상의 인스턴스로 센다(model.count_index). 인자를 적지 않고 선언한 사건과 어휘에 선언하지 않은 사건도
            # 같다(C-107, 결정 497. 예전에는 그 둘에서 다른 엔티티를 적으면 읽을 때 지나갔고, 견주면 untracked-count 였다)
            if self.u(e[2], env) not in (ANY, VALUE) or not self.points(e[2], env, self.v.subject):
                raise GoetheError("expr-kind", self.at, reason=part("expr-kind", "count", text=show(e[2])))
            if self.is_item(e[2], env):
                # 목록의 항목(C-106, 결정 495). 예전에는 범위에 항목이 있으면 탐색이 '횟수를 추적하지 않는 사건' 이라는 틀린 까닭으로 멈추고,
                # 없으면 말없이 통과했다
                raise GoetheError("expr-kind", self.at, reason=part(
                    "expr-kind", "count-item", text=show(e[2]), event=e[1], subject=self.v.subject,
                    var=e[2][1] if e[2][0] == "var" else "x", all=self.v.subject.lower() + "s"))
            return CNT
        if k == "cmp":
            a, b = self.counted(e[2], env), self.counted(e[3], env)
            # 결과 타입이 yes or no 인 부름(어휘의 정의, 함수, 결정표)은 필드처럼 equals yes, equals no 로 견준다(결정 260의 1).
            # 가장 좁게 왼쪽이 부름 그 자체이거나 그 부름을 바로 감싼 since 일 때만이다(평가 반복 21바퀴의 오류 1, C-78. 예전에는 감싼 것을
            # 조건으로 보아, 근거를 부름 뒤에 적은 예·아니오 답을 견주지 못했다). 괄호로 묶은 조건은 아니다
            called = a == BOOL and based(e[2])[0] == "call"
            if (a == YESNO or called) and self.yes_word(e[3], env):
                b = YESLIT      # 예·아니오 값의 오른쪽의 yes, no 는 같은 이름의 열거 값보다 먼저 값이다(평가 반복 3바퀴의 오류 2)
            if YESNO in (a, b) or YESLIT in (a, b):
                # 예·아니오 값의 조건은 '<경로> equals yes', '<경로> equals no' 와 '<부름> equals yes', '<부름> equals no'
                # 뿐이다(결정 161, 260의 1). is not yes, is not no 는 받지 않고(결정 164), 쪽을 바꾼 꼴과 예·아니오 값끼리의
                # 견주기도 오류다(결정 260의 3). 부름을 yes, no 와 견주는 꼴(경로가 없음)은 부름의 꼴을 알린다
                if not (e[1] == "equals" and (a in (YESNO, ANY) or called) and b == YESLIT):
                    calls = BOOL in (a, b) and YESNO not in (a, b) and "call" in (e[2][0], e[3][0])
                    raise GoetheError("expr-kind", self.at, reason=part("expr-kind", "yesno-call" if calls else "yesno",
                                                                        text=f"{show(e[2])} {e[1]} {show(e[3])}"))
                return BOOL
            if e[1] in ("equals", "is not") and ({a, b} & set(NOT_NUMBER)):
                # 열거, 참조, 조건의 값은 같은지만 견준다(4절의 표). 다른 종류끼리는 견주지 못한다(암묵적인 변환이 없음)
                if ANY not in (a, b) and a != b:
                    for x, y in ((e[2], e[3]), (e[3], e[2])):
                        self.taken(x, env, self.enum_values(y, env), show(y))
                    raise GoetheError("expr-kind", self.at, reason=part("expr-kind", "compare", a=show(e[2]),
                                                                        b=show(e[3])))
                if a == b == ENUM:
                    self.same_enum(e[2], e[3], env)
                if a == b == VALUE:     # 서로 다른 엔티티를 가리키는 참조끼리는 견주지 않는다(PR #172의 남은 질문 (1)4의 권고)
                    ea, eb = self.entity(e[2], env), self.entity(e[3], env)
                    if ea and eb and ea != eb:
                        raise GoetheError("expr-kind", self.at, reason=part("expr-kind", "entities", a=show(e[2]), ea=ea,
                                                                            b=show(e[3]), eb=eb))
                return BOOL
            self.same(self.num(a, e[2]), self.num(b, e[3]), e[1])
            return BOOL
        if k == "between":
            x = self.cn(e[1], env)
            self.same(x, self.cn(e[2], env), "between")
            self.same(x, self.cn(e[3], env), "between")
            return BOOL
        if k in ("forall", "forsome"):
            self.cond(e[3], dict(env, **{e[1]: self.collection(e[2], env)}))
            return BOOL
        if k in ("and", "or", "implies", "iff"):     # or 는 either A or B(2단계의 라)
            self.cond(e[1], env)
            self.cond(e[2], env)
            return BOOL
        if k == "not":
            self.cond(e[1], env)
            return BOOL
        if k == "oneof":
            left = self.u(e[1], env)
            if e[2] and isinstance(e[2][0], int):
                # 수 리터럴의 목록은 수와 견준다(결정 175). 리터럴은 왼쪽의 단위를 받는다(결정 131)
                if left in NOT_NUMBER:
                    raise GoetheError("expr-kind", self.at, reason=part("expr-kind", "oneof-number", text=show(e[1])))
                return BOOL
            if left not in (ANY, ENUM):
                raise GoetheError("expr-kind", self.at, reason=part("expr-kind", "oneof", text=show(e[1])))
            # 맨 이름에는 타입 하나가 없어 목록의 이름도 맨 이름끼리 견주는 것과 같다(결정 174 의 2, equals 와 같이 받음)
            vals = self.enum_values(e[1], env) if left == ENUM and not self.bare_enum(e[1], env) else None
            for x in e[2] if vals is not None else []:
                if x not in vals:   # 목록의 이름은 왼쪽 열거의 값이다(결정 174)
                    raise GoetheError("expr-kind", self.at, reason=part(
                        "expr-kind", "enum-value", value=x, text=show(e[1]), values=", ".join(vals)))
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


# 나눗셈의 반올림 방향마다 몫(분수)을 정수로 맞추는 함수(제안 문서 10절, 결정 148의 1). 탐색(model.ev_new)과 구간
# 산술(interval)이 같이 쓴다. 다섯 모두 몫에 대해 줄지 않으므로, 몫의 범위의 양 끝에 같은 방향을 대면 결과의 범위다.
ROUND = {"down": floor, "up": ceil, "toward zero": lambda q: int(q),
         "half up": lambda q: floor(q + Fraction(1, 2)) if q >= 0 else -floor(-q + Fraction(1, 2)),
         "half even": round}


def interval(e, env, vocab):
    """식의 값이 선언된 전체에서 가질 수 있는 범위(결정 133). 알 수 없으면 None."""
    k = e[0]
    if k == "num":
        return (e[1], e[1])
    if k == "var" and isinstance(env.get(e[1]), tuple):     # 받는 사건의 값은 그 타입의 선언된 전체다
        if len(env[e[1]]) > 2:      # since guard 의 조건으로 좁힌 함수와 결정표의 입력(196-9 의 답, function.narrowed)
            return env[e[1]][2]
        ty = vocab.types.get(env[e[1]][1])
        return (ty.lo, ty.hi) if ty else None
    if k == "field":
        return field_bounds(e, env, vocab)
    if k == "call":
        d = callee(vocab, e[1])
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
        ends = divisor_ends(e[2], b, env, vocab)
        if ends is None:
            return None
        if k == "rem":
            return (0, max(map(abs, ends)) - 1)
        n = e[4]
        qs = [Fraction(x, y) for x in a for y in ends]
        # 끝점마다 그 식의 반올림 방향을 그대로 댄다(평가 반복 4바퀴의 오류 2). 예전에는 방향을 보지 않고 아래 끝은 내림,
        # 위 끝은 올림으로 세어, down 인 0~5400 나누기 500 을 0~11 로 넓게 보고 근거가 없다고 했다(엄격한 쪽으로만 틀림)
        rnd = ROUND[e[3]]
        return (rnd(min(qs) / n) * n, rnd(max(qs) / n) * n)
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


def signed_values(e, rng, env, vocab):
    """0 을 품은 구간 rng 의 식 e 가 가질 수 있는 값의 모임을 셀 수 있고(value_set. one of 수 타입의 값 따위) 거기에 0 이 없으면
    그 값들(구간 안의 것만), 아니면 None. 구간은 -1 과 1 사이의 0 을 뺄 수 없어, 값에 0 이 없는 one of 타입으로 나누어도 0 일 수
    있다고 했다(평가 반복 16바퀴의 오류 3, C-61). 구간이 0 을 품지 않으면 구간만으로 정해지므로 보지 않는다."""
    if rng is None or not rng[0] <= 0 <= rng[1]:
        return None
    vals = [x for x in value_set(e, env, vocab) or () if rng[0] <= x <= rng[1]]
    return vals if vals and 0 not in vals else None


def may_be_zero(e, rng, env, vocab):
    """구간이 rng 인 나누는 수 e 가 선언된 전체에서 0 이 될 수 있는가. 구간을 모르면(None) 될 수 있다고 본다."""
    return rng is None or (rng[0] <= 0 <= rng[1] and signed_values(e, rng, env, vocab) is None)


def divisor_ends(e, rng, env, vocab):
    """구간이 rng 인 나누는 수 e 에서 0 을 뺀 값들의 끝. 0 을 사이에 두면 None 이고, 값의 모임을 세어 0 이 없는 것을 알면
    음수 쪽과 양수 쪽의 두 구간의 끝이다. 나누는 식은 부호가 같은 구간 안에서 한쪽으로만 변하므로 끝만 보면 된다."""
    vals = signed_values(e, rng, env, vocab)
    if vals is None:
        return nonzero(rng)
    return tuple(x for side in ([x for x in vals if x < 0], [x for x in vals if x > 0]) if side
                 for x in (min(side), max(side)))


def type_grid(ty):
    """타입의 선언된 전체의 값이 모두 그 배수인 수(결정 173). step 의 눈금은 0 에서 세고(결정 155) one of 의 값은 그
    눈금 위라(결정 157) one of 는 값들의 최대공약수, 그 밖은 step 이다. 0 은 '늘 0', 타입이 없으면 1(모름)."""
    if ty is None:
        return 1
    if ty.values:
        g = 0
        for x in ty.values:
            g = gcd(g, x)
        return g
    return ty.step


def members_text(ty):
    """수 타입이 허락하는 값의 글: 'one of 100, 500, 1000' 이나 '0~5000, step 100'(범위의 values 줄과 같은 글)."""
    if ty.values:
        return "one of " + ", ".join(map(str, ty.values))
    return f"{ty.lo}~{ty.hi}" + (f", step {ty.step}" if ty.step > 1 else "")


def is_member(ty, x):
    """정수 x 가 수 타입 ty 의 선언된 전체(한계, step 의 눈금, one of)에 드는가."""
    if ty.values:
        return x in ty.values
    return ty.lo <= x <= ty.hi and x % ty.step == 0


def grid(e, env, vocab):
    """식의 값이 선언된 전체에서 늘 그 배수인 수(결정 173. 0 은 늘 0, 1 은 모름). interval 과 같은 자리를 걷는다.
    필드, 받은 값, 정의의 결과는 그 타입의 눈금 위다. 담는 자리마다 소속을 보므로 성립한다(model 의 member)."""
    k = e[0]
    if k == "num":
        return abs(e[1])
    if k == "var" and isinstance(env.get(e[1]), tuple):
        return type_grid(vocab.types.get(env[e[1]][1]))
    if k == "field":
        owner = Units(vocab, None).entity(e[1], env)
        return type_grid(vocab.types.get(vocab.field_types.get((owner, e[2])))) if owner else 1
    if k == "call":
        d = callee(vocab, e[1])
        return type_grid(vocab.types.get((d.get("result") or "").split(",")[0].strip())) if d else 1
    if k in ("as", "since"):
        return grid(e[1], env, vocab)
    if k == "rem":      # 0 <= a < |b| 이면 나머지는 a 그대로다
        ra, rb = interval(e[1], env, vocab), interval(e[2], env, vocab)
        rb = divisor_ends(e[2], rb, env, vocab) if rb is not None else None
        if ra is not None and rb is not None and ra[0] >= 0 and ra[1] < min(map(abs, rb)):
            return grid(e[1], env, vocab)
    if k in ("bin", "larger", "smaller", "rem"):
        a = grid(e[2] if k == "bin" else e[1], env, vocab)
        b = grid(e[3] if k == "bin" else e[2], env, vocab)
        return gcd(a, b)
    if k == "times":
        return grid(e[1], env, vocab) * grid(e[2], env, vocab)
    if k == "div":      # 반올림 단위의 배수다
        return e[4] if isinstance(e[4], int) else 1
    return 1


# one of 타입에 담는 식의 값의 모임을 셀 때의 상한(결정 178). 넘으면 모른다고 본다. 타입의 값의 모임 자신에도 쓴다
VALUE_SET_MAX = 256


def type_values(ty):
    """one of 수 타입의 값의 모임. 그 밖(한계와 step 의 타입, 타입 없음)과 값이 VALUE_SET_MAX 개를 넘는 타입은 None."""
    if ty is None or not ty.values or len(ty.values) > VALUE_SET_MAX:
        return None
    return frozenset(ty.values)


def value_set(e, env, vocab):
    """식이 선언된 전체에서 가질 수 있는 값의 모임(결정 178). 리터럴과, one of 타입의 필드·받은 값·정의의 결과, 그것들의
    as, since, 더하기·빼기, times, larger of, smaller of 만 센다(가장 좁은 꼴). 그 밖이거나 값이 VALUE_SET_MAX 개를
    넘으면 None. 필드와 정의의 결과는 담는 자리마다 소속을 보므로(결정 173) 그 타입의 값이다."""
    k = e[0]
    if k == "num":
        return frozenset([e[1]])
    if k == "var" and isinstance(env.get(e[1]), tuple):
        return type_values(vocab.types.get(env[e[1]][1]))
    if k == "field":
        owner = Units(vocab, None).entity(e[1], env)
        return type_values(vocab.types.get(vocab.field_types.get((owner, e[2])))) if owner else None
    if k == "call":
        d = callee(vocab, e[1])
        return type_values(vocab.types.get((d.get("result") or "").split(",")[0].strip())) if d else None
    if k in ("as", "since"):
        return value_set(e[1], env, vocab)
    if k in ("bin", "times", "larger", "smaller"):
        a = value_set(e[2] if k == "bin" else e[1], env, vocab)
        b = value_set(e[3] if k == "bin" else e[2], env, vocab) if a is not None else None
        if a is None or b is None:
            return None
        fn = {"times": lambda x, y: x * y, "larger": max, "smaller": min}.get(k)
        if k == "bin":
            fn = (lambda x, y: x + y) if e[1] == "+" else (lambda x, y: x - y)
        out = frozenset(fn(x, y) for x in a for y in b)
        return out if len(out) <= VALUE_SET_MAX else None
    return None


def new_values(ty, op, vals):
    """갱신의 새 값의 모임(결정 178). becomes 는 양의 모임 그대로, 더하고 빼는 갱신은 이전 값(one of 타입의 값)과 함께
    센다. 모르면 None."""
    if vals is None:
        return None
    if op == "=":
        return vals
    old = type_values(ty)
    if old is None:
        return None
    out = frozenset(x + y if op == "+" else x - y for x in old for y in vals)
    return out if len(out) <= VALUE_SET_MAX else None


def multiple(g):
    """no-basis 의 글에 붙이는 눈금: ', 150 의 배수'. 0 이나 1 이면 빈 글이다."""
    return f", {g} 의 배수" if g > 1 else ""


def fits(ty, rng, g, vals=None):
    """담는 값이 타입 ty 의 선언된 전체 안인가(결정 109, 173): 구간이 한계 안이고 값이 늘 step 의 배수다. one of 타입은
    식이 가질 수 있는 값의 모임(vals, value_set)을 셀 수 있고 모두 그 타입의 값일 때(결정 178), 구간이 그 값 하나일
    때, one of 가 0 에서 센 눈금의 한 토막(100, 200, 300)이라 step 처럼 볼 수 있을 때 맞는다.
    돌려주는 것: None(맞음), "limit", "member"."""
    if ty is None:
        return None
    if rng is None or not (ty.lo <= rng[0] and rng[1] <= ty.hi):
        return "limit"
    if ty.values:
        if vals is not None and vals <= set(ty.values):
            return None
        if rng[0] == rng[1] and rng[0] in ty.values:
            return None
        s = type_grid(ty)
        if s and len(ty.values) == (ty.hi - ty.lo) // s + 1:
            return None if g % s == 0 else "member"
        return "member"
    return None if g % ty.step == 0 else "member"


# ───────────────────────── 닫힘 검사 ─────────────────────────

CONDS = ("cmp", "oneof", "between", "and", "or", "not", "implies", "iff", "forall", "forsome")


def show(e):
    """진단에 적을 식의 글. 부름은 'IsBig(…)' 로, 조건은 '조건식' 으로 줄이고 나머지는 원문의 꼴이다(function.spelled. 예전에는 경로와 수가
    아니면 '식' 이었다. 평가 반복 20바퀴의 오류 9, C-76)."""
    if e[0] == "num":
        return str(e[1])
    if e[0] == "var":
        return e[1]
    if e[0] == "field" and e[1][0] != "lookup":
        return f"{show(e[1])}.{e[2]}"
    if e[0] == "call":
        return f"{e[1]}(…)"
    if e[0] in CONDS:
        return "조건식"
    from .function import spelled
    return spelled(e)


def basis_problems(feat, vocab, ids, core=None):
    """새 꼴의 근거의 문제(진단의 사전 목록). ids 는 이 기능의 문장 번호들이다. core 는 펼친 꼴(core.expand)이다."""
    from .fn_cited import unit_ref
    from .function import folder_index
    out, folder = [], []
    functions = getattr(vocab, "functions", None) or {}

    def names():    # 같은 폴더의 함수와 결정표의 이름들. 인용한 이름을 부르지 않았을 때만 폴더를 읽는다
        if not folder:      # 같은 이름의 기능도 있으면 그 기능의 문장일 수 있어 뺀다(다른 기능의 문장은 보지 않음)
            units, feats = folder_index(feat.path) if feat.path else ({}, set())
            folder.append(set(units) - set(feats))
        return folder[0]
    rows = [r for r in feat.rows if r.get("form") == 2 and r["kind"] == "transition"]
    # 식이 적힌 곳(holder)마다 그 행. 번호가 같은 행이 여럿이어도 행마다 따로 본다(번호는 lint 가 주의로만 알림. 독립 검토)
    owner = {}
    for r in rows:
        for x in [r] + r["does"] + [a for s in r["sends"] for a in s["args"]]:
            owner[id(x)] = r
    for (holder, key), env, at, who in places(vocab, feat):
        in_vocab = at["role"] == "vocabulary"
        e = holder[key]
        row = owner.get(id(holder)) if at["role"] == "feature" else None
        for n in (n for n in walk(e) if n[0] == "since"):
            for ref in n[2]:
                if ref == "guard":
                    # since guard 는 새 꼴의 행에서 when 이 있는 행의 does 와 emits 에만 쓴다(결정 169). 효과에는 since 를
                    # 적지 않는다(읽을 때의 effect-target)
                    if row is None or holder is row:
                        out.append(diag("since-guard", at, where=who, reason=part("since-guard", "place")))
                    elif row["guard"] is None:
                        out.append(diag("since-guard", at, where=who, reason=part("since-guard", "any", place=who)))
                    continue
                fname, dot, sid = ref.rpartition(".")
                if dot and fname != feat.name:
                    # 그 since 가 감싼 식이 바로 부르는 단위의 명제를 받는다(결정 313 의 2, C-60). 어느 자리에서도 같다(결정 413, C-75).
                    # 참인지는 탐색이 본다(결정 407). 다른 기능의 문장은 아직 보지 않는다(given 과 같다)
                    got = unit_ref(n[1], ref, functions, names)
                    if got is not None:
                        out.append(diag("since-unknown", at, where=who, ref=ref, **got))
                    continue
                if sid not in ids:
                    more = aside(feat, sid)
                    if in_vocab and key == "expr":
                        out.append(diag("sub-unknown-basis", at, name=who.split()[-1], since=ref, **more))
                    else:
                        out.append(diag("since-unknown", at, where=who, ref=ref, **more))
        for div in divisors_without_basis(e, env, vocab):
            if in_vocab and key == "amount":
                # 사건의 효과에는 since 를 적지 못한다(effect-since, 결정 169). 근거를 적으라는 글 대신 함수와 결정표의 그런
                # 자리처럼 0 이 되지 않게 적는 길을 알린다(PR #203 의 넘길 것 4, C-59. 판정은 그대로)
                from .function import divisor_place
                reason = divisor_place("사건", div, "효과", piece="divisor-effect")
            else:
                from .function import divisor_reason
                reason = divisor_reason(div)
            out.append(diag("no-basis", at, where=who, reason=reason))
    for r in rows:
        out += row_basis(vocab, feat, r)
    for nm, d in vocab.defines.items():
        ty = d.get("bounds")
        if ty is None or d.get("basis") is not None:
            continue
        env0 = param_kinds(d, vocab)
        r = interval(d["expr"], env0, vocab)
        shown = f"{r[0]}~{r[1]}" if r else part("no-basis", "unknown-range")
        at = {"file": rel(vocab.path), "role": "vocabulary", "line": d.get("line")}
        g = grid(d["expr"], env0, vocab)
        if fits(ty, r, g, value_set(d["expr"], env0, vocab)) == "member":
            out.append(diag("no-basis", at, where=f"정의 {nm}",
                            reason=part("no-basis", "define-member", type=ty.name, allowed=members_text(ty), range=shown,
                                        grid=multiple(g))))
            continue
        out.append(diag("no-basis", at, where=f"정의 {nm}",
                        reason=part("no-basis", "define", type=ty.name, lo=ty.lo, hi=ty.hi, range=shown)))
    return out


def new_range(field_range, op, amount):
    """갱신의 새 값의 범위. becomes 는 양 그대로, increases by 와 decreases by 는 이전 값에 더하고 뺀다."""
    if amount is None or (op != "=" and field_range is None):
        return None
    if op == "=":
        return amount
    if op == "+":
        return (field_range[0] + amount[0], field_range[1] + amount[1])
    return (field_range[0] - amount[1], field_range[1] - amount[0])


def row_basis(vocab, feat, r, verdict=None):
    """새 꼴의 행이 담는 값의 근거(결정 169). since 가 있으면 탐색이 보고, 없으면 담는 자리의 타입으로 확인되어야 한다
    (구간 산술, 결정 133). does 의 새 값과 내보낸 사건의 수 값을 보고, 조건 없는 행(any)이 내보내는 사건의 효과도
    타입으로 확인되어야 한다(효과의 근거는 내보내는 행의 when 이다)."""
    table = feat.table
    at = {"file": rel(feat.path), "role": "feature", "section": table, "row": r["id"], "line": r.get("line")}
    who = f"{table} #{r['id']}"
    env = value_env(vocab, r)
    out = []
    verdict = {} if verdict is None else verdict    # 담는 자리(id)마다 타입으로 확인되었는가. audit 의 since 줄이 쓴다

    def check(what, ty, rng, obj, g=1, vals=None):
        bad = fits(ty, rng, g, vals)
        verdict[id(obj)] = bad is None and ty is not None
        if bad is None:
            return
        shown = f"{rng[0]}~{rng[1]}" if rng else part("no-basis", "unknown-range")
        if bad == "member":
            out.append(diag("no-basis", at, where=who, reason=part("no-basis", "row-member", what=what, type=ty.name,
                                                                   allowed=members_text(ty), range=shown,
                                                                   grid=multiple(g))))
            return
        out.append(diag("no-basis", at, where=who, reason=part("no-basis", "row", what=what, type=ty.name, lo=ty.lo,
                                                               hi=ty.hi, range=shown)))
    for u in r["does"]:
        if has_since(u["amount"]):
            continue
        ty = vocab.types.get(vocab.field_types.get((vocab.subject, u["field"])))
        amount = None if u["foreach"] else interval(u["amount"], env, vocab)    # 원소마다 더하면 그 수를 모른다
        g = grid(u["amount"], loop_env(vocab, u["foreach"], env), vocab)
        if u["op"] != "=":      # 더하고 빼는 갱신은 이전 값(그 타입의 눈금 위)과 양의 눈금을 함께 본다
            g = gcd(g, type_grid(ty))
        vals = None if u["foreach"] else new_values(ty, u["op"], value_set(u["amount"], env, vocab))
        check(f"does 의 {vocab.subject}.{u['field']}", ty, new_range((ty.lo, ty.hi) if ty else None, u["op"], amount),
              u, g, vals)
    for s in r["sends"]:
        inner = loop_env(vocab, s["foreach"], env)
        for a in s.get("values", []):
            if has_since(a["expr"]) or value_kind(a["type"], vocab) is not None:
                continue
            check(f"내보내는 사건 {s['event']} 의 값 {a['name']}", vocab.types.get(a["type"]),
                  interval(a["expr"], inner, vocab), a, grid(a["expr"], inner, vocab), value_set(a["expr"], inner, vocab))
        d = vocab.events.get(s["event"]) or {}
        eff = d.get("effect")
        if r["guard"] is not None or not eff or not eff.get("kind"):
            continue
        ty = vocab.types.get(vocab.field_types.get((eff["kind"], eff["field"])))
        # 효과의 환경: 그 사건의 엔티티 인자와 값(그 타입의 선언된 전체. 내보낸 값은 따로 타입 안인지 본다)
        eenv = {p: vocab.names.lookups.get(p) for p in d["params"]}
        eenv.update({x["name"]: (VALUE_OF, x["type"]) for x in d.get("values", [])})
        rng = new_range((ty.lo, ty.hi) if ty else None, "+" if eff["sign"] > 0 else "-",
                        interval(eff["amount"], eenv, vocab))
        g = gcd(type_grid(ty), grid(eff["amount"], eenv, vocab))
        vals = new_values(ty, "+" if eff["sign"] > 0 else "-", value_set(eff["amount"], eenv, vocab))
        bad = fits(ty, rng, g, vals)
        verdict[("effect", s["event"])] = verdict.get(("effect", s["event"]), True) and bad is None
        if bad is None:
            continue
        shown = f"{rng[0]}~{rng[1]}" if rng else part("no-basis", "unknown-range")
        if bad == "member":
            out.append(diag("no-basis", at, where=who, reason=part(
                "no-basis", "effect-any-member", event=s["event"], text=str(eff["text"]), rid=r["id"], type=ty.name,
                allowed=members_text(ty), range=shown, grid=multiple(g))))
            continue
        out.append(diag("no-basis", at, where=who, reason=part("no-basis", "effect-any", event=s["event"],
                                                               text=str(eff["text"]), rid=r["id"], type=ty.name,
                                                               lo=ty.lo, hi=ty.hi, range=shown)))
    return out


def arguments_without_basis(e, env, vocab, grounded=False):
    """함수(C-54 가)를 부르며 준 인자 가운데 since 근거 안에 있지 않고, 입력의 수 타입에 담긴다고 타입으로 확인되지 않는
    것들(결정 133 의 담는 자리, 8절의 판정의 호출의 인자). [(함수 이름, 입력, 타입, 구간, 눈금, 까닭, 함수나 결정표, 인자의 식)…]
    인자도 담는 자리라 그 식의 맨 바깥에 바로 적은 since(Half(n: (box.n - 1) since guard))도 근거다(평가 반복 19바퀴의 오류 3,
    C-72. 예전에는 부름 뒤에 적은 것만 보고 근거가 없다고 답했다). 근거가 맞는지는 어느 쪽이든 탐색이 닿은 값마다 본다"""
    if isinstance(e, list):
        return [x for a in e for x in arguments_without_basis(a, env, vocab, grounded)]
    if not isinstance(e, tuple) or not e:
        return []
    out = []
    if e[0] == "since":
        grounded = True
    if e[0] == "call" and not grounded:
        d = callee(vocab, e[1])
        fn = d.get("function") if d else None
        for p_, a in zip(fn.params if fn is not None else [], e[2]):
            ty = vocab.types.get(fn.ptypes[p_])
            if ty is None or has_since(a):      # 열거와 예·아니오의 입력은 읽을 때(Units.argument) 그 타입의 값인지 보았다
                continue
            r, g = interval(a, env, vocab), grid(a, env, vocab)
            why = fits(ty, r, g, value_set(a, env, vocab))
            if why:
                out.append((e[1], p_, ty, r, g, why, fn.NOUN, a))
    if e[0] in ("forall", "forsome"):
        env = dict(env, **{e[1]: Units(vocab, None).coll_entity(e[2], env)})
    if e[0] == "sum":
        env = dict(env, **{e[2]: Units(vocab, None).coll_entity(e[3], env)})
    for x in e[1:]:
        out += arguments_without_basis(x, env, vocab, grounded)
    return out


def divisors_without_basis(e, env, vocab, grounded=False):
    """0 일 수 있는 수로 나누는데 since 근거 안에 있지 않은 나누는 수들(결정 111). 0 이 아닌 리터럴과, 값에 0 이 없는 one of
    타입의 수(may_be_zero)는 근거가 필요 없다."""
    if isinstance(e, list):
        return [d for x in e for d in divisors_without_basis(x, env, vocab, grounded)]
    if not isinstance(e, tuple):
        return []
    out = []
    if e[0] == "since":
        grounded = True
    if e[0] in ("div", "rem") and not grounded and e[2][0] != "num":
        if may_be_zero(e[2], interval(e[2], env, vocab), env, vocab):
            out.append(e[2])
    if e[0] in ("forall", "forsome"):
        env = dict(env, **{e[1]: Units(vocab, None).coll_entity(e[2], env)})
    if e[0] == "sum":
        env = dict(env, **{e[2]: Units(vocab, None).coll_entity(e[3], env)})
    for x in e[1:]:
        out += divisors_without_basis(x, env, vocab, grounded)
    return out
