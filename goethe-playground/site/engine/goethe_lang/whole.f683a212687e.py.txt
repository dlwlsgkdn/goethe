# -*- coding: utf-8 -*-
"""갈래의 겹침과 빈틈을 선언된 전체에서 보는 보고(2단계의 마. 평가 반복 15바퀴가 마의 자료로 적은 것).

탐색과 [1/3] 은 도달한 값과 범위가 연 값에서만 정확히 한 갈래인지 본다. 조건이 모두 입력이나 필드 하나를 리터럴과 견준 비교이면
(결정 283 의 좁힌 구간과 같은 단순한 비교) 조건의 참거짓은 리터럴에서만 바뀌므로, 리터럴과 그 양옆의 값과 타입의 양 끝만 넣어 보면
선언된 전체를 모두 본 것과 같다. 판정은 바꾸지 않는다. audit 의 겹침·빈틈 묶음에만 적는다."""
from itertools import product

LIMIT = 20_000      # 넣어 볼 값의 짝의 상한. 넘으면 보지 않는다


def literals(e, out):
    """조건 e 가 견주는 식마다 그 리터럴들을 out({식의 글: (식, {리터럴…})})에 모은다. 단순한 비교가 아닌 것이 있으면 False."""
    if e[0] in ("and", "or"):
        return literals(e[1], out) and literals(e[2], out)
    if e[0] == "not":
        return literals(e[1], out)
    if e[0] == "cmp":
        x, ks = e[2], [e[3]]
    elif e[0] == "between":
        x, ks = e[1], [e[2], e[3]]
    elif e[0] == "oneof":
        x, ks = e[1], [("num" if isinstance(k, int) else "var", k) for k in e[2]]
    else:
        return False
    if x[0] not in ("var", "field") or any(k[0] not in ("num", "var") for k in ks):
        return False
    out.setdefault(repr(x), (x, set()))[1].update(k[1] for k in ks)
    return True


def holds(e, env):
    """단순한 비교만으로 된 조건 e 의 참거짓. env 는 {식의 글: 값}."""
    if e[0] == "and":
        return holds(e[1], env) and holds(e[2], env)
    if e[0] == "or":
        return holds(e[1], env) or holds(e[2], env)
    if e[0] == "not":
        return not holds(e[1], env)
    if e[0] == "oneof":
        return env[repr(e[1])] in e[2]
    if e[0] == "between":
        a, lo, hi = env[repr(e[1])], e[2][1], e[3][1]
        return (lo <= a if e[4] else lo < a) and (a <= hi if e[5] else a < hi)
    a, b = env[repr(e[2])], e[3][1]
    return {"equals": lambda: a == b, "is not": lambda: a != b, "at least": lambda: a >= b, "at most": lambda: a <= b,
            "more than": lambda: a > b, "less than": lambda: a < b}[e[1]]()


def points(ty, ks, vocab):
    """타입 ty(이름이나, 이름 없는 열거의 값의 목록)의 선언된 전체에서 리터럴들 ks 가 가르는 구간마다 적어도 하나씩 든 값들.
    리터럴이 타입에 맞지 않으면 None."""
    from .function import declared
    if isinstance(ty, list):
        whole = ty
    elif ty in vocab.types or ty == "yes or no" or ty in vocab.bool_types or ty in vocab.enum_types:
        whole = declared(ty, vocab)
    else:
        return None
    if not isinstance(whole, range):    # 값을 모두 넣어 본다. 이름은 그 타입의 값이어야 리터럴이다
        return list(whole) if all(isinstance(k, int) if isinstance(whole[0], int) else k in whole for k in ks) else None
    if not all(isinstance(k, int) for k in ks):
        return None
    first, last, step = whole[0], whole[-1], whole.step     # 넓은 타입의 len 은 OverflowError 라 양 끝으로 셈한다
    out = {first, last}
    for k in ks:
        at = first + (k - first) // step * step
        out.update(x for x in (at - step, at, at + step, at + 2 * step) if first <= x <= last)
    return sorted(out)


def look(conds, types, vocab, given=None, only=None, paired=lambda env: False):
    """조건들 conds 를 선언된 전체에서 본 것: {"gap": 맞는 갈래가 없는 값의 짝이나 None, "overlap": (값의 짝, 갈래의 자리들)이나
    None}. types 는 식 → 타입 이름(모르면 None), given 은 늘 성립하는 조건(requires)이다. only 를 (식의 글, 값들) 로 주면 그 식에는
    그 값들만 넣는다(리터럴이 맞는지는 타입 전체로 본다). paired(env) 가 참인 빈틈은 다른 행이 맡은 것이라 빈틈으로 적지 않고
    "paired" 를 참으로 둔다. 단순한 비교가 아니면 None. 값의 짝은 [(식, 값)] 이다."""
    seen = {}
    if not all(literals(c, seen) for c in conds + ([given] if given is not None else [])):
        return None
    keys, values, n = list(seen), [], 1
    for k in keys:
        x, ks = seen[k]
        if any(isinstance(w, str) and types(("var", w)) is not None for w in ks):
            return None         # 다른 입력이나 받은 값과 견준 비교는 리터럴과의 비교가 아니다
        got = points(types(x), ks, vocab)
        if got is None:
            return None
        if only and k == only[0]:
            got = [v for v in got if v in only[1]]
        values.append(got)
        n *= len(got)
    if n > LIMIT:
        return None
    out = {"gap": None, "overlap": None}
    for vs in product(*values):
        env = dict(zip(keys, vs))
        if given is not None and not holds(given, env):
            continue
        hit = [i for i, c in enumerate(conds) if holds(c, env)]
        at = [(seen[k][0], v) for k, v in env.items()]
        if not hit and paired(env):
            out["paired"] = True
        elif not hit:
            out["gap"] = out["gap"] or at
        elif len(hit) > 1:
            out["overlap"] = out["overlap"] or (at, hit)
    return out


def text(at):
    """값의 짝의 글: credit 1500, coin 100."""
    from .formatter import WRITE
    return ", ".join(f"{WRITE(x)} {v}" for x, v in at)


def of_unit(f):
    """함수나 결정표의 갈래. 조건이 없는 gives 는 볼 것이 없어 None."""
    if any(b["cond"] is None for b in f.branches):
        return None
    got = look([b["cond"] for b in f.branches], lambda x: f.ptypes.get(x[1]) if x[0] == "var" else None, f.vocab,
               f.requires)
    if got is None:
        return None
    return {"gap": text(got["gap"]) if got["gap"] else None,
            "overlap": {"input": text(got["overlap"][0]),
                        "branches": [f.branch_name(f.branches[i]) for i in got["overlap"][1]]} if got["overlap"] else None}


def of_cell(vocab, feat, rows, events, states, bare):
    """기능의 표의 한 묶음(같은 칸들에 선 조건 행들 rows). 받은 값의 타입은 그 칸들의 사건의 선언에서 읽고, 대상의 상태는 그 칸들의
    상태 states 만 넣어 본다(다른 상태의 칸은 다른 행이 맡는다). bare 는 짝인 impossible 행이 없는 칸의 상태들(reactions 표는
    [None])이다. impossible 행이 있는 칸에서는 덮지 않는 값을 그 행이 맡으므로(결정 263) 빈틈을 적지 않고, 그런 값이 있으면 ending
    을 참으로 둔다. 조건 행 하나와 그 impossible 행뿐인 칸은 겹칠 것이 없어 볼 것이 없다. 볼 것이 없거나 단순한 비교가 아니면
    None."""
    if not bare and len(rows) == 1:
        return None
    key = repr(("field", ("var", vocab.subject_var), vocab.state_field))
    got = look([r["guard"] for r in rows], cell_types(vocab, events), vocab, only=(key, states) if states else None,
               paired=lambda env: env[key] not in bare if key in env else not bare)
    if got is None:
        return None
    out = {"gap": text(got["gap"]) if got["gap"] else None, "overlap": None}
    if got["overlap"]:
        out["overlap"] = {"input": text(got["overlap"][0]), "rows": [rows[i]["id"] for i in got["overlap"][1]]}
    if got.get("paired"):
        out["ending"] = True
    return out


def cell_types(vocab, events, states=None):
    """기능의 표의 칸(사건들 events)에서 식 하나(대상의 필드나 받은 값)의 타입을 주는 함수. states 를 주면 생애 주기의 상태의 값은
    그것뿐이다(리터럴이 그 밖의 상태일 수 있으므로 points 에는 주지 않는다)."""
    received = {v["name"]: v["type"] for e in events for v in (vocab.events.get(e) or {}).get("values", [])}

    def types(x):
        if x[0] == "field" and x[1] == ("var", vocab.subject_var):
            if states and x[2] == vocab.state_field:
                return states
            key, sp = (vocab.subject, x[2]), vocab.entities[vocab.subject].spec(x[2])
            named = vocab.field_types.get(key) or vocab.field_words.get(key)
            if named in vocab.types or named in vocab.enum_types:
                return named
            return "yes or no" if key in vocab.bool_fields else list(sp[1]) if sp and sp[0] == "enum" else None
        return received.get(x[1]) if x[0] == "var" else None
    return types


def beyond_lines(got, row, seen="연 값과 도달한 값"):
    """선언된 전체에서 본 겹침과 빈틈(of_unit, of_cell 의 결과)의 줄들. 둘 다 없으면 없다는 줄이고(기능의 표에는 2단계의 바가
    더함), 보지 못했으면(None) 빈 목록이다. row 는 '행' 이나 '갈래' 이고 seen 은 판정이 본 값이다(함수와 결정표에는 도달한 값이
    없다. 평가 반복 16바퀴의 오류 11, C-61)."""
    out, only = [], f"판정은 {seen}에서만 봄"
    if got and got.get("gap"):
        out.append(f"선언된 전체에는 맞는 {row}{'이' if row == '행' else '가'} 없는 값이 있음(예 {got['gap']}). {only}")
    if got and got.get("overlap"):
        o = got["overlap"]
        which = ", ".join("#" + r for r in o["rows"]) if "rows" in o else ", ".join(o["branches"])
        out.append(f"선언된 전체에는 {row} 둘 이상에 맞는 값이 있음(예 {o['input']}: {which}). {only}")
    if got and not out:
        out.append("선언된 전체에서도 " + ("둘 이상에 맞는 값이 없음(조건이 모두 리터럴과의 비교임). 맞는 행이 없는 값은 짝인 "
                                    "impossible 행이 맡음" if got.get("ending") else
                                    "저마다 하나에 맞음(조건이 모두 리터럴과의 비교임)"))
    return out
