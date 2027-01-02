# -*- coding: utf-8 -*-
"""표의 새 꼴(grammar: 2): 생애 주기 표의 7칸 행과 상태 없는 feature 의 reactions 표(C-37 라).

제안 문서 docs/proposals/goethe-2-core-grammar.md 8절의 "생애 주기 표", "이름은 정해진 규칙으로만 묶입니다", "갱신은 세
낱말입니다", "한 행의 식은 모두 이전 값을 읽습니다", "상태 없는 feature: reactions 표"를 읽는다. 표지가 없는 파일과
grammar: 2 파일의 6칸 행은 지금 그대로다(결정 140). 6칸 행과 7칸 행을 한 표에 섞지 않는다.

  parse_row       읽을 때(syntax.parse_feature): 7칸 행(# in on when next does emits)과 reactions 표의 5칸 행
                  (# on when does emits)을 행 하나로 읽는다. when 의 any 는 조건 없음이다(결정 168).
  check_rows      어휘를 묶은 뒤(syntax.load): 이름의 묶음(결정 113), 갱신의 대상과 겹침(결정 114, 135),
                  내보내는 사건의 인자, 예시의 trace 가 싣는 값.
  reads           받는 사건마다 행이 읽는 값의 이름. 탐색은 이 값만 열거한 값마다 가른다(model.Model.inputs).

행 하나의 새 열쇠: form(2), does([갱신]), sends([내보냄]), reads(그 행이 읽는 받은 사건의 값의 이름),
  binds(그 행이 묶는 받은 값의 이름, 곧 on 칸의 사건 모두가 같은 이름과 같은 타입으로 싣는 값. check_rows 가 채운다).
  갱신   {"var", "field", "op"("=", "+", "-"), "amount", "foreach"((변수, 모음) 또는 None), "text"}
  내보냄 {"event", "args"([{"name", "expr"}]), "foreach", "text"}. check_rows 가 "entities"(엔티티 인자마다
         (이름, 식))와 "values"(선언 차례의 [{"name", "expr", "type"}])를 더한다.
"""
import re

from .errors import GoetheError, glued, whole
from .expr import Parser2, kind_of
from .ir import step_of
from .registry import part

REST = "(상태 없음)"    # reactions 표의 대상이 머무는 자리. 상태 필드가 없으므로 펼친 꼴의 칸을 이 하나로 둔다
UPDATE_WORDS = ((("becomes",), "="), (("increases", "by"), "+"), (("decreases", "by"), "-"))
VALUE_ITEM = re.compile(r"^\s*(\w+)\s*:\s*(-?\w+)\s*$")


def form_error(where, table, rid, why, **kw):
    return GoetheError("row-form", where, place=f"{table} #{rid}", reason=part("row-form", why, **kw))


def parse_row(cells, f, enums, names, where, table):
    """표의 행 하나(머리 행이 아닌 것). 칸 수가 새 꼴이 아니면 None 을 돌려주고, 부른 쪽이 지금처럼 읽는다."""
    from .syntax import parse_expr, check_place, check_where     # syntax 가 이 모듈을 부르므로 늦게 가져온다
    rid = cells[0]
    if table == "reactions":
        if len(cells) == 3:
            row = base_row(rid, [REST], cells[1], where)
            ending(row, cells[2], where, table)
            return row
        if len(cells) != 5:
            raise form_error(where, table, rid, "cells", n=len(cells))
        when, nxt, does, emits = cells[2], REST, cells[3], cells[4]
        row = base_row(rid, [REST], cells[1], where)
    else:
        if len(cells) != 7:
            return None
        row = base_row(rid, [x.strip() for x in cells[1].split(",")], cells[2], where)
        when, nxt, does, emits = cells[3], cells[4], cells[5], cells[6]
    row["kind"], row["next"], row["guard_text"] = "transition", nxt, when
    if when == "always":
        raise form_error(where, table, rid, "always")
    if when != "any":       # 이름의 묶음은 어휘를 묶은 뒤 check_rows 가 본다
        row["guard"] = parse_expr(when, enums, at=where, names=names, grammar=2)
        # 새 꼴의 표(lifecycle 과 reactions)의 when 칸은 between A and B inclusive 를 받는다(15-1 의 답 (가), 사용자가
        # 2026-12-22 에 정함). whenever 와 exactly when 은 지금처럼 받지 않는다. 예전에는 between 도 construct-place 였다
        check_place(row["guard"], "table-when", where, allow=("between",), table=table, rid=rid)
        # 칸 안의 sum of … where 의 조건은 따로 조건의 자리라 between 을 지금처럼 받지 않는다(결정 300 은 when 칸만
        # 열었다. C-59 의 독립 검토 parse-2)
        check_where(row["guard"], where, f"{table} #{rid}")
    ups = [] if does == "nothing" else [update(x.strip(), enums, names, where, table, rid) for x in does.split(";")]
    row["does"] = [u for u in ups if "path" not in u]
    row["far"] = [u for u in ups if "path" in u]        # 표의 대상이 아닌 개체의 필드. check_rows 가 언제나 오류로 알린다
    row["sends"] = [] if emits == "nothing" else [send(x, enums, names, where, table, rid) for x in split_items(emits)]
    return row


def base_row(rid, states, on, where):
    return {"id": rid, "in": states, "on": [x.strip() for x in on.split(",")], "guard": None, "guard_text": "any",
            "next": None, "emits": [], "since": [], "handler": None, "line": where.get("line"), "form": 2,
            "does": [], "far": [], "sends": [], "reads": []}


def check_glued(out, where, table, rid):
    """새 꼴의 끝의 앞말 뒤에 이름이 빈칸 없이 붙은 글(impossible sinceA1, handled byKiosk)은 받지 않는다(결정 451의 1, C-85)."""
    for words in ("impossible since", "handled by"):
        if glued(out, words):
            raise GoetheError("unknown-ending", where, table=table, rid=rid, text=out, form="glued", words=words,
                              rest=out[len(words):].lstrip(".-"))


def ending(row, out, where, table):
    """처리하지 않는 끝(ignored, impossible since, handled by). 생애 주기 표의 4칸 행과 같다."""
    check_glued(out, where, table, row["id"])
    if out == "ignored":
        row["kind"] = "ignored"
    elif out.startswith("impossible since"):
        row["kind"] = "impossible"
        row["since"] = [x.strip() for x in out[len("impossible since"):].split(",")]
    elif out.startswith("handled by"):
        row["kind"] = "handled"
        row["handler"] = out[len("handled by"):].strip()
    else:
        raise GoetheError("unknown-ending", where, table=table, rid=row["id"], text=out)


# 'for every <변수> in <모음>' 의 콜론이 아직 나오지 않은 항목과, 그 쉼표 뒤에 오는 상태 하나. 부름(Poured(…))이나 다음 for every 면 다음 항목이다
LOOP_HEAD = re.compile(r"\s*for\s+every\b[^:]*\Z")
NEXT_STATE = re.compile(r"\s*(?!for\s+every\b)\w+\b(?!\s*\()")


def split_items(text):
    """괄호 밖의 쉼표로 가른 항목들. for every 의 모음에서 상태를 잇는 쉼표('in Wait, Done:')는 가르지 않는다(C-112). 예전에는 그것도 갈라서, does 칸과
    문장이 읽는 모음을 emits 칸만 읽지 못했다. 콜론을 빠뜨린 글도 상태까지 한 항목으로 두어, 콜론이 필요한 자리를 오류가 바로 가리킨다."""
    items, depth, cur = [], 0, ""
    for i, ch in enumerate(text):
        depth += (ch == "(") - (ch == ")")
        if ch == "," and depth == 0 and not (LOOP_HEAD.match(cur) and NEXT_STATE.match(text, i + 1)):
            items.append(cur.strip())
            cur = ""
        else:
            cur += ch
    return items + [cur.strip()]


def loop(p):
    """'for every <변수> in <모음>:' 이 있으면 (변수, 모음). 변수는 그 뒤의 식 하나에서만 쓴다(결정 113)."""
    if not p.take("for", "every"):
        return None
    var = p.name()
    p.need_word("in")
    coll = p.coll(loop=True)
    p.need(":")
    p.bound = p.bound | {var}
    return var, coll


def word_field(vocab, ent, field):
    """does 의 becomes 가 바꿀 수 있는 수가 아닌 필드: 열거 필드와 예·아니오 필드(결정 177)."""
    return (ent, field) in vocab.enum_fields or (ent, field) in vocab.bool_fields


def update_problem(vocab, ent, u, twice):
    """표의 대상 ent 의 필드에 대한 갱신 u 가 틀린 까닭(row-update 의 조각의 열쇠) 또는 None. twice 는 그 행이 앞에서 그 필드를 이미 바꿨는가.

    (changes) 를 붙이라는 글(changes)은 맨 나중에 본다. 필드의 종류와 갱신의 꼴이 맞아서 그것만 붙이면 되는 때에만 한다(C-111, 평가 반복 57바퀴.
    예전에는 먼저 보아서, 붙여도 바꿀 수 없는 필드나 없는 필드에도 붙이라고 했다). 새 값의 종류는 그다음에 numeric.row_stores 가 본다."""
    from .numeric import core, has_since
    from .syntax import UNBOUNDED
    field = u["field"]
    sp = ent.spec(field)
    if sp is None and field != "id":        # 선언하지 않은 id 는 인스턴스의 이름이다(결정 241). 이름 필드처럼 number 로 말한다
        return "unknown" if ent.fields else "no-fields"
    # 선언 없이 쓴 integer 따위는 어휘의 오류가 말한다. 수가 아니라고 하지 않는다
    num = sp is not None and sp[0] == "num" or vocab.field_words.get((ent.name, field)) in UNBOUNDED
    if not num and not word_field(vocab, ent.name, field):
        return "number"
    if not num and u["op"] != "=":          # 열거 필드와 예·아니오 필드는 becomes 만(결정 177)
        return "becomes"
    if not num and has_since(u["amount"]) and core(u["amount"])[0] != "call":
        # since 는 담는 수의 근거다(결정 109, 169, 182). 부름을 감싼 since 는 emits 에서처럼 numeric.unread_sinces 가 본다(결정
        # 420, C-77. 예전에는 거절할 수 있거나 requires 가 있는 단위의 부름만 받았다. 결정 395, 401)
        return "word-since"
    if twice:
        return "twice"
    return None if (ent.name, field) in vocab.changes else "changes"


def is_subject(path, var, subj):
    """경로가 표의 대상 자신인가: 대상의 변수이거나, 그 변수나 그 id 로 찾은 같은 엔티티의 개체(tank of tank)다."""
    if path[0] == "lookup" and path[1] == subj:
        return path[2] == ("field", ("var", var), "id") or is_subject(path[2], var, subj)
    return path == ("var", var)


def check_far(vocab, u, env, item):
    """표의 대상이 아닌 개체의 필드를 바꾸는 갱신의 까닭(row-update 의 조각의 열쇠). 모르는 경로면 None 이다(평가 반복 59바퀴의 59-1, C-112).

    다른 엔티티의 수 필드는 사건의 효과로 바꾼다. 대상과 같은 엔티티의 다른 인스턴스와 목록의 항목은 효과로도 바꾸지 못하므로(syntax.bind_subject 의
    effect-target) 효과를 권하지 않는다. 예전에는 경로면 꼴이 아니라고만 했고, 아니면 어느 것이든 효과에 적으라고 했다. item 은 대상의 목록의 항목의
    엔티티다."""
    from .numeric import Units, loop_env
    path = u["path"] if "path" in u else ("var", u["var"])
    env = loop_env(vocab, u["foreach"], env)
    kind = Units(vocab, None).entity(path, env)
    if kind is None and path[0] == "var":       # shelf.n 처럼 묶이지 않은 이름이라도 엔티티의 이름이면 그 엔티티다
        kind = vocab.names.lookups.get(path[1])
    if kind is None:
        return None if "path" in u else "target"
    if kind == vocab.subject:
        return None if is_subject(path, vocab.subject_var, kind) else "another"
    return "item" if kind == item else "target"


def update(item, enums, names, where, table, rid):
    from .syntax import bare_calls
    p = Parser2(item, enums, names)
    try:
        foreach = loop(p)
        if p.peek(1) == ("word", "of") and p.peek()[1] in names.lookups:     # 어휘의 효과처럼 적은 '<엔티티> of <경로> <필드>'
            p.i += 2
            target = ("field", ("lookup", names.lookups[p.t[p.i - 2][1]], p.path()), p.name())
        elif p.peek()[0] == "word" and p.peek(1) == ("sym", "."):
            target = p.path()
        else:
            raise form_error(where, table, rid, "does", text=item)
        op = next((o for ws, o in UPDATE_WORDS if p.take(*ws)), None)
        if op is None:
            raise form_error(where, table, rid, "does", text=item)
        if op == "=" and foreach is not None:      # for every 가 같은 필드에 여러 번 닿으면 becomes 는 오류(결정 114)
            raise form_error(where, table, rid, "every-becomes", text=item)
        # becomes 의 새 값은 필드에 따라 수, 열거 값, 예·아니오 값이다(결정 177). 그 갈래는 numeric.row_stores 가 본다.
        # 조건은 어느 필드에도 담지 않으므로(결정 161) 필드를 모르는 읽을 때 막는다. 다른 오류와 함께 알린다
        amount = p.prop()
        if kind_of(amount) == "bool":
            p.kind_error("number" if op != "=" else "becomes")
        p.done()
    except GoetheError as err:
        if err.diagnostics[0].code == "row-form":
            raise
        raise err.locate(**where)
    if target[1][0] != "var":      # 대상의 필드 하나(<대상>.<필드>)만 갱신한다. 어느 개체인지는 어휘를 묶은 뒤에 안다(check_far)
        return {"path": target[1], "foreach": foreach, "text": item}
    return {"var": target[1][1], "field": target[2], "op": op, "foreach": foreach, "text": item,
            "amount": bare_calls(amount, names, (foreach[0],) if foreach else ())}


def send(item, enums, names, where, table, rid):
    from .syntax import bare_calls
    if re.search(r"\bper\s+line\s*$", item):
        raise form_error(where, table, rid, "per", text=item)
    p = Parser2(item, enums, names)
    try:
        foreach = loop(p)
        if not (p.peek()[0] == "word" and p.peek(1) == ("sym", "(")):
            raise form_error(where, table, rid, "emit", text=item)
        node = p.call()
        p.done()
    except GoetheError as err:
        if err.diagnostics[0].code == "row-form":
            raise
        raise err.locate(**where)
    shadow = (foreach[0],) if foreach else ()
    return {"event": node[1], "foreach": foreach, "text": item,
            "args": [{"name": n, "expr": bare_calls(a, names, shadow)} for n, a in zip(node[3], node[2])]}


# ───────────────────────── 어휘를 묶은 뒤 ─────────────────────────

def free_names(e, bound=frozenset()):
    """식 e 에서 묶이지 않고 쓰인 이름들(나온 차례). 호출의 이름, 필드의 이름, 조회의 엔티티는 이름이 아니다."""
    out = []

    def go(x, b):
        if isinstance(x, list):
            for y in x:
                go(y, b)
            return
        if not isinstance(x, tuple) or not x:
            return
        tag = x[0]
        if tag == "var":
            if x[1] not in b and x[1] not in out:
                out.append(x[1])
        elif tag == "field":
            go(x[1], b)
        elif tag in ("forall", "forsome"):
            go(x[2], b)
            go(x[3], b | {x[1]})
        elif tag == "sum":
            go(x[3], b)
            go(x[1], b | {x[2]})
            go(x[4], b | {x[2]})
        elif tag == "call":
            go(x[2], b)
        elif tag == "count":
            go(x[2], b)
        elif tag == "lookup":
            go(x[2], b)
        elif tag == "pathcoll":
            go(x[1], b)
        elif tag == "listof":
            go(x[2], b)
        elif tag == "ents":
            return
        else:
            for y in x[1:]:
                go(y, b)
    go(e, frozenset(bound))
    return out


def event_values(vocab, evn):
    d = vocab.events.get(evn) or {}
    return {v["name"]: v["type"] for v in d.get("values", [])}


def row_values(vocab, r):
    """행의 on 칸의 사건 모두가 같은 이름과 같은 타입으로 싣는 값 {이름: 타입}과, 일부만 싣는 값 {이름: [싣지 않는 사건]}.
    이름이 yes, no, 열거 값과 겹친 값(clash 표지, 결정 212의 오류)은 행이 받은 값으로 묶지 않는다."""
    per = [{v["name"]: v["type"] for v in (vocab.events.get(e) or {}).get("values", []) if not v.get("clash")}
           for e in r["on"]]
    common = dict(per[0]) if per else {}
    for vals in per[1:]:
        common = {n: t for n, t in common.items() if vals.get(n) == t}
    some = {}
    for vals in per:
        for n in vals:
            if n not in common:
                some[n] = [e for e, v in zip(r["on"], per) if n not in v or v[n] != vals[n]]
    return common, some


def row_exprs(r):
    """행의 식마다 (식, 그 식에서 묶인 반복 변수들)."""
    out = []
    if r["guard"] is not None:
        out.append((r["guard"], ()))
    for u in r["does"]:
        if u["foreach"]:
            out.append((u["foreach"][1], ()))
        out.append((u["amount"], (u["foreach"][0],) if u["foreach"] else ()))
    for s in r["sends"]:
        if s["foreach"]:
            out.append((s["foreach"][1], ()))
        for a in s["args"]:
            out.append((a["expr"], (s["foreach"][0],) if s["foreach"] else ()))
    return out


def check_rows(vocab, feat):
    """새 꼴의 행의 이름, 갱신, 내보냄을 보고 오류의 목록(GoetheError)을 돌려준다. 행에 reads, binds 와 내보냄의
    entities, values 를 채우고, feat.reads({사건: [값의 이름]})를 정한다."""
    from .numeric import Units
    from .syntax import blank_lines, rel
    errors = []
    fat = {"file": rel(feat.path), "role": "feature"}
    table = feat.table
    known = "observes" in feat.present and "received" not in blank_lines(feat)
    var, subj = vocab.subject_var, vocab.subject
    ent = vocab.entities.get(subj)
    lst = ent.list_field() if ent else None
    elem = ent.spec(lst)[1] if lst else None       # 대상의 목록의 항목의 엔티티(syntax.bind_subject 의 elem)
    feat.reads, feat.unmarked = {}, []      # unmarked 는 (changes) 를 붙이라는 오류마다 (오류, 행, 갱신)이다. 담는 값은 syntax.load 가 본다
    seen_ids = set()
    # lifecycle 머리줄의 resting: 에 적은 모르는 상태는 읽을 때의 오류다(결정 246, 평가 반복 8바퀴의 설계 변경 8-4 (가)).
    # 예전에는 말없이 받았다. reactions 표의 쉬는 상태는 REST 하나다. 쉼표 사이나 끝의 빈 항목(항목마다)과 빈 목록
    # (resting: 뒤가 빔)도 읽을 때의 오류다(9-2의 답 (가), 결정 251, C-51. in 칸의 empty, blank 와 같은 글). 예전에는 빈
    # 항목을 말없이 버렸고(Locked,, Locked 는 listed-twice 주의만), 빈 목록은 머무는 상태가 없는 표로 받았다
    if table != "reactions":
        head = dict(fat, section="lifecycle", line=feat.section_lines.get("lifecycle"))
        for s in feat.resting:
            if s not in vocab.states:
                form = "resting" if s else "resting-blank" if feat.resting == [""] else "resting-empty"
                errors.append(GoetheError("unknown-state", head, state=s, field=f"{subj}.{vocab.state_field}",
                                          states=", ".join(vocab.states), form=form))
    for r in feat.rows:
        where = dict(fat, section=table, row=r["id"], line=r.get("line"))
        # 겹친 행 번호는 읽을 때의 오류다(1단계의 사, PR #180 남은 질문 35, 결정 225. 예전에는 lint 의 주의). 행 번호는 진단과
        # 근거가 가리키는 자리다. lint 가 보던 대로 표의 모든 행(끝 행 포함)을 보고, 겹친 둘째 행부터 행마다 알린다
        if r["id"] in seen_ids:
            errors.append(GoetheError("duplicate-row-id", where, table=table, rid=r["id"]))
        seen_ids.add(r["id"])
        # in 칸의 모르는 상태도 next 칸처럼 읽을 때의 오류다(1단계의 사, PR #180 남은 질문 31, 결정 224. 예전에는 닫힘 검사의
        # 오류). 끝 행(ignored, impossible since, handled by)의 in 칸도 본다. reactions 표의 in 은 REST 하나다
        if table != "reactions":
            for s in r["in"]:
                if s not in vocab.states:
                    # 쉼표 사이나 끝의 빈 항목(C-49, 평가 반복 8바퀴의 오류 11)과 쉼표 없이 빈 칸(평가 반복 9바퀴의 오류 5,
                    # C-50). 예전에는 둘 다 'in 칸의  은(는)'(빈 이름)이었다
                    more = {} if s else {"form": "empty" if len(r["in"]) > 1 else "blank"}
                    errors.append(GoetheError("unknown-state", where, rid=r["id"], state=s,
                                              field=f"{subj}.{vocab.state_field}", states=", ".join(vocab.states),
                                              **more))
        if r.get("form") != 2 or r["kind"] != "transition":
            continue
        # next 칸의 모르는 상태(오타, 미뤄 둔 same)는 읽을 때의 오류다(결정 214. 6-2의 (가)). 예전에는 lint 의 주의였다.
        # reactions 표의 next 는 REST 하나다
        if table != "reactions" and r["next"] not in vocab.states:
            errors.append(GoetheError("next-unknown-state", where, rid=r["id"], state=r["next"],
                                      field=f"{subj}.{vocab.state_field}", states=", ".join(vocab.states)))
        common, some = row_values(vocab, r)
        allowed = {var, "yes", "no"} | set(common) | vocab.enums
        told, reads = set(), []
        # on 칸의 observes 에 없는 사건(오타 따위). 그 행의 이름이 묶이지 않는 까닭이 그것일 수 있으므로 이름의 오류보다 먼저
        # 말한다(평가 반복 10바퀴의 오류 7의 b, C-52). 예전에는 이름의 오류만 내어 고칠 곳(on 칸)을 가렸다. 이름의 오류가 없는
        # 행은 예전처럼 닫힘 검사가 같은 글로 알린다
        # 줄째로 빈 received 는 그 줄의 오류만 알린다(syntax.check_observes_blank, 결정 439)
        strays = [e for e in r["on"] if e and e not in feat.received] if known else []
        for e, loopvars in row_exprs(r):
            for n in free_names(e, set(loopvars)):
                if n in common and n not in reads:
                    reads.append(n)
                if n in allowed or n in told:
                    continue
                told.add(n)
                for e2 in strays:
                    errors.append(GoetheError("unknown-received", where, rid=r["id"], event=e2, table=table))
                strays = []
                missing = [x for x in some.get(n, []) if x]
                if n in some and not missing:
                    # 그 이름을 싣지 않는 것이 on 칸의 빈 항목(쉼표 앞이나 뒤)뿐이다(평가 반복 9바퀴의 오류 5, C-50). 예전 글은
                    # 빈 이름을 찍었다. 쉼표 없이 빈 칸이나 어느 사건도 싣지 않는 이름(오타)은 아래의 예전 글이다(독립 검토)
                    errors.append(GoetheError("row-name", where, place=f"{table} #{r['id']}", name=n,
                                              reason=part("row-name", "empty-on", name=n)))
                elif n in some:
                    errors.append(GoetheError("row-name", where, place=f"{table} #{r['id']}", name=n,
                                              reason=part("row-name", "common", name=n, events=", ".join(missing))))
                else:
                    errors.append(GoetheError("row-name", where, place=f"{table} #{r['id']}", name=n,
                                              reason=part("row-name", "unbound", name=n, var=var,
                                                          values=", ".join(common) or "없음")))
        r["reads"] = [n for n in reads]
        r["binds"] = list(common)     # 행이 묶는 받은 값. 변이가 on 칸을 줄여도 그대로다(model._step)
        # for every 는 모음을 돈다. 수 따위를 돌면 탐색이 멈추므로 읽을 때 알린다(독립 검토 4). 이름의 오류가 난 모음은 넘긴다
        for item in r["does"] + r["sends"]:
            fe = item["foreach"]
            if fe and (fe[0] == var or fe[0] in common):     # 대상이나 받은 값을 가리면 갱신의 대상과 양이 갈린다(독립 검토)
                errors.append(GoetheError("row-name", where, place=f"{table} #{r['id']}", name=fe[0],
                                          reason=part("row-name", "shadow", name=fe[0])))
                continue
            if (fe and all(n in allowed for n in free_names(fe[1], set()))
                    and Units(vocab, None).coll_entity(fe[1], {var: subj}) is None):
                errors.append(GoetheError("row-form", where, place=f"{table} #{r['id']}",
                                          reason=part("row-form", "collection", text=item["text"])))
        for evn in r["on"]:
            got = feat.reads.setdefault(evn, [])
            got += [n for n in reads if n not in got]
        seen = {}
        for u in r["does"]:
            def bad(why, **kw):
                errors.append(GoetheError("row-update", where, place=f"{table} #{r['id']}", text=u["text"],
                                          reason=part("row-update", why, **kw)))
            if u["var"] != var:
                bad(check_far(vocab, u, {var: subj}, elem), var=var, field=u["field"], entity=subj)
            elif u["field"] == vocab.state_field:
                bad("state", field=u["field"])
            else:
                why = update_problem(vocab, ent, u, u["field"] in seen)
                if why is not None:
                    bad(why, entity=subj, field=u["field"], **({"fields": ", ".join(nm for nm, _ in ent.fields)} if why == "unknown" else {}))
                if why == "changes":
                    feat.unmarked.append((errors[-1], r, u))
            seen.setdefault(u["field"], u)
        for u in r["far"]:
            why = check_far(vocab, u, {var: subj}, elem)
            errors.append(form_error(where, table, r["id"], "does", text=u["text"]) if why is None else
                          GoetheError("row-update", where, place=f"{table} #{r['id']}", text=u["text"],
                                      reason=part("row-update", why, var=var, entity=subj)))
        for s in r["sends"]:
            errors += check_send(vocab, s, where, table, r["id"])
            eff = (vocab.events.get(s["event"]) or {}).get("effect")
            if eff and eff.get("kind") == subj and eff["field"] in seen:     # 결정 135의 3
                u = seen[eff["field"]]
                errors.append(GoetheError("row-update", where, place=f"{table} #{r['id']}", text=u["text"],
                                          reason=part("row-update", "effect", field=eff["field"], event=s["event"])))
    for x in feat.examples:
        errors += check_example(vocab, feat, x, fat)
    return errors


def check_broken_emits(vocab, feat):
    """새 꼴의 가정과 타이머의 if broken 의 emit <사건>(1단계의 사, PR #180 남은 질문 38, 결정 226). 행의 emits 처럼
    어휘의 사건 선언과 견준다: 어휘에 선언된 사건이 엔티티 인자를 받는데 그 가운데 표의 대상을 가리키는 것이 없으면 읽을
    때의 오류다(행의 emits 라면 결정 113 의 entity). if broken 의 emit 에는 인자를 적을 수 없고 탐색은 그 사건을 대상의
    인스턴스로 낸다(model.Model._step, 예전에는 Alert(refund) 를 Alert(o1) 로 냄). 어휘에 선언하지 않은 사건(결정 190)은
    지금처럼 받는다. 엔티티 인자를 하나도 받지 않는 사건(인자가 없는 event Alert(), 값만 싣는 event Alert(level: Number))도
    같은 까닭으로 오류다(1단계의 사, PR #180 남은 질문 68, 결정 233. 조각 broken-none. 행의 emits 칸의 같은 사건은
    check_send 의 none 이다. 남은 질문 79, 결정 239). 다만 선언이 인자를 거절한
    사건(parse_vocab 의 broken 표시. 엔티티를 값 꼴로 적은 c: Counter 따위)에는 덧붙이지 않고 그 선언을 고친 뒤에 본다
    (check_received 와 같음). 결정 233 이 남긴 것은 그대로 받는다: 대상과 다른 엔티티를 함께 받는 사건(대상만 정한 출력,
    test_c37_switch.Logs), 대상을 가리키되 값을 싣는 사건(행의 emits 라면 missing), 탐색이 내보내지 않는 opaque 가정의
    if broken. 문장마다 같은 사건은 한 번만 알린다.
    효과(effect)가 있는 사건은 표의 행의 emits 에서만 내보낸다(결정 426, C-78). if broken 은 상태를 바꾸지 않으므로, 적힌 효과가 말없이 빠지는
    글이 된다. opaque 가정의 if broken 도 이것만은 같게 본다(조각 broken-effect)."""
    from .syntax import rel
    out = []
    opaque = getattr(feat, "opaque_places", [])
    for c, at in list(getattr(feat, "broken_places", ())) + opaque:
        told = set()
        for evn in c["broken_emits"]:
            d = vocab.events.get(evn)
            if d is None or evn in told or (not d["params"] and d.get("broken")):
                continue
            told.add(evn)
            where = dict(at, file=rel(feat.path), role="feature")
            if d["effect"]:
                out.append(GoetheError("row-emit", where, place=f"{c['id']} if broken", event=evn,
                                       reason=part("row-emit", "broken-effect")))
                continue
            if (c, at) in opaque:
                continue
            if not d["params"]:
                out.append(GoetheError("row-emit", where, place=f"{c['id']} if broken", event=evn,
                                       reason=part("row-emit", "broken-none")))
                continue
            ents = [vocab.names.lookups.get(p) or p for p in d["params"]]
            if vocab.subject in ents:
                continue
            out.append(GoetheError("row-emit", where, place=f"{c['id']} if broken", event=evn,
                                   reason=part("row-emit", "broken-entity", names=", ".join(d["params"]),
                                               entities=", ".join(ents), subject=vocab.subject)))
    return out


def check_send(vocab, s, where, table, rid):
    """행의 emits 칸(lifecycle 과 reactions 의 행, for every 로 내보내는 것)의 사건 하나를 어휘의 선언과 견주고 내보냄의
    entities, values 를 채운다. 오류(row-emit)는 사건마다 처음 것 하나다. 어휘에 선언된 사건이 엔티티 인자를 하나도
    받지 않으면(인자가 없는 event Incremented(), 값만 싣는 event Beep(level: Number)) 인자 이름을 본 뒤에 오류 none 이다
    (1단계의 사, PR #180 남은 질문 79, 결정 239. if broken 의 결정 233 과 맞춤). 예전에는 받아 탐색이 표의 대상의
    인스턴스를 붙여 Incremented(c1) 을 냈다. 선언이 인자를 거절한 사건(parse_vocab 의 broken 표시)에는 덧붙이지 않고 그
    선언을 고친 뒤에 본다(check_broken_emits 와 같음). 어휘에 선언하지 않은 사건(결정 190)은 지금처럼 받는다."""
    d = vocab.events.get(s["event"])
    out = []

    def bad(why, **kw):
        out.append(GoetheError("row-emit", where, place=f"{table} #{rid}", event=s["event"],
                               reason=part("row-emit", why, **kw)))
    s["entities"], s["values"] = [], []
    if d is None:       # 어휘에 없는 사건은 지금처럼 받는다(observes 와 닫힘 검사가 본다). 값은 실을 수 없다
        if s["args"]:
            bad("undeclared")
        return out
    params, values = d["params"], d["values"]
    names = [v["name"] for v in values]
    given = {}
    for a in s["args"]:
        if a["name"] in given:
            bad("twice", name=a["name"])
            return out
        if a["name"] not in params and a["name"] not in names:
            bad("unknown", name=a["name"], allowed=", ".join(params + names) or "없음")
            return out
        if (a["name"] in params and vocab.names.lookups.get(a["name"]) == vocab.subject
                and a["expr"] == ("var", vocab.subject_var)):
            # 행의 대상은 적지 않는다(결정 113). 다시 적은 것을 예전에는 말없이 받았다(결정 396, C-72). for every 로 도는 같은
            # 엔티티의 다른 개체(Told(box: other))는 대상이 아니라 그대로 받는다
            bad("subject", name=a["name"], subject=vocab.subject)
            return out
        given[a["name"]] = a
    if not params:      # 엔티티 인자가 없는 사건(결정 239)
        if not d.get("broken"):
            bad("none")
        return out
    for p in params:
        if p in given:
            s["entities"].append((p, given[p]["expr"]))
        elif vocab.names.lookups.get(p) == vocab.subject:
            s["entities"].append((p, ("var", vocab.subject_var)))       # 적지 않으면 행의 대상(결정 113)
        else:
            bad("entity", name=p, entity=vocab.names.lookups.get(p) or p, subject=vocab.subject)
            return out
    for v in values:
        if v["name"] not in given:
            bad("missing", name=v["name"])
            return out
        a = given[v["name"]]
        a["type"] = v["type"]
        s["values"].append(a)
    return out


def item_args(vocab, item, where):
    """예시의 걸음 item 이 싣는 값들((이름, 값), …)을 그 사건의 선언대로 읽은 것. 글로 읽은 수는 수 타입일 때만 수로 바꾼다(결정 458). 선언되지
    않은 이름의 값도 전처럼 수로 읽어, 자릿수의 상한(number-digits)을 먼저 알린다."""
    decl = event_values(vocab, item[0])
    return [(n, whole(v, where) if re.match(r"^-?\d+$", v) and (n not in decl or decl[n] in vocab.types) else v)
            for n, v in getattr(item, "args", ())]


def item_fault(vocab, feat, evn, args):
    """예시의 걸음이 싣는 값들 args({이름: 값})가 사건 evn 의 선언과 이 표가 읽는 것에 맞지 않는 까닭 (갈래, 이름들)이나 None. untold 는 표가 읽는
    값을 싣지 않음, gone 은 선언에 없는 이름, value 는 그 타입의 값이 아님이다. 그 진술의 예시를 읽을 때(check_example)와 diff 가 이전 예시를
    새 진술에서 읽을 때(결정 484)가 함께 쓴다."""
    from .syntax import declared_whole, type_members
    decl = event_values(vocab, evn)
    untold = [n for n in feat.reads.get(evn, []) if n not in args]
    gone = [n for n in args if n not in decl]
    if untold or gone:
        return ("untold", untold) if untold else ("gone", gone)
    for n, val in args.items():
        ty = decl[n]
        members = declared_whole(ty, vocab)
        if members is not None:
            ok = val in members
        elif ty in vocab.types:
            ok = isinstance(val, int) and type_members(ty, vocab)[0](val)
        else:
            ok = True       # 선언이 틀린 타입은 그 선언의 오류만 낸다
        if not ok:
            return "value", [n]
    return None


def check_example(vocab, feat, x, fat):
    """예시의 trace 가 싣는 값(이 단위가 정한 꼴 'Insert(m1, coin: 1000)'). 값은 이름을 붙여 적고, 선언된 값이어야 하고,
    그 사건의 값을 표가 읽으면 그 값을 적어야 한다. 값의 소속은 타입이 정한다(범위의 values 가 아님). 글로 읽은 값은 여기서 수 타입일
    때만 수로 바꾼다. 예전에는 숫자뿐인 값을 모두 수로 바꿔 열거 타입의 값 01 을 적을 수 없었다(결정 458, C-92)."""
    out = []
    where = dict(fat, section="examples", statement=x["id"], line=x.get("line"))
    for k, (item, raw) in enumerate(zip(x["trace"], x.get("trace_text", []))):
        evn = item[0]
        try:
            pairs = item_args(vocab, item, where)
        except GoetheError as e:
            out.append(e)
            break
        twice = [n for i, (n, _) in enumerate(pairs) if n in [m for m, _ in pairs[:i]]]
        if twice:       # 같은 값을 두 번 적으면 앞의 값을 말없이 버리지 않는다(독립 검토)
            out.append(GoetheError("example-trace", where, id=x["id"], item=raw,
                                   reason=part("example-trace", "twice", name=twice[0])))
            break
        if item_fault(vocab, feat, evn, dict(pairs)):
            out.append(GoetheError("example-trace", where, id=x["id"], item=raw,
                                   reason=part("example-trace", "value", event=evn, names=", ".join(feat.reads.get(evn, [])) or "없음")))
            break       # 예시마다 첫 오류 하나만 알린다
        x["trace"][k] = step_of(evn, item[1], tuple(pairs))
    return out


def parse_trace_item(item):
    """예시의 trace 의 항목 하나 → (사건, 인스턴스, ((이름, 값), …)). 읽지 못하면 None. 값은 적은 글이고, 수 타입의 값은 어휘를 아는
    check_example 이 수로 바꾼다(결정 458)."""
    m = re.match(r"^(\w+)\((\w+)((?:\s*,[^,()]+)*)\)$", item.strip())
    if m is None:
        return None
    args = []
    for piece in m.group(3).split(",")[1:]:     # 빈 조각('Insert(m1, )')은 읽지 못한 것이다(독립 검토)
        mv = VALUE_ITEM.match(piece)
        if mv is None:
            return None
        args.append((mv.group(1), mv.group(2)))
    return m.group(1), m.group(2), tuple(args)

