# -*- coding: utf-8 -*-
"""의미 diff(명령 diff).

두 진술의 동작의 차이, 보증의 변화, 두 진술의 자체 검사, 이전 예시와의 충돌을 보인다.
진술마다 자기 폴더의 어휘와 범위(주지 않으면 small.world, --world 를 주면 양쪽에 그것)를 읽는다(발견 13).

- 자체 검사: 두 진술을 각자의 어휘와 범위로 check 처럼 검사한다(닫힘, 유한 범위 탐색, 예시). 문제의 자리(location)가
  어느 쪽 파일인지 알려 준다. 어느 한쪽이라도 통과하지 못하면 "동치"라고 하지 않는다. 예전에는 새 진술만, 이전 진술의
  어휘와 범위로 검사해서 새 쪽 어휘와 범위의 변경을 보지 못했다(S/sound/s7, B1).
- 보증의 변화: 문장과 그 딸린 절(lifecycle 의 resting 포함)에 더해, 어휘 파일과 범위 파일의 내용이 바뀌었으면 '변경'으로
  보인다. 어휘와 범위의 변경을 강화와 약화로 나누는 규칙은 아직 없어서 보수적으로 '변경'(동치 아님)으로 둔다.
- 부른 함수와 결정표: 두 진술이 함께 부르는 단위의 파일의 내용이 바뀌었으면 견준 범위에서 동작이 같아도 '변경'으로 보인다(2단계의 바).
- 동작의 차이: 이전 범위에서 견준다. 새 진술은 새 어휘로 그 범위를 읽어 돌린다. 범위 자체의 변경은 위의 '변경'이다.

- 조건 행과 짝인 impossible(결정 263, 2단계의 마): 도달하지 않는다고 주장한 곳(짝인 조건들의 밖)이 줄면 '약화', 늘면 '강화',
  짝의 조건이나 근거가 바뀌면 '변경'이다.
- 글의 변경: 동작의 비교가 보지 않는 글(칸의 끝, handled by 의 대상, impossible since 의 근거, 행의 when, does, emits 에
  적은 since 의 근거, observes 의 목록, 생애 주기의 대상, 예시, 기능의 이름과 uses)도 견주어 '변경'으로 보인다. 예시의 삭제와 impossible 이 빠진 칸은 '약화',
  예시의 추가는 '추가', 새로 impossible 이 된 칸은 '강화'다. approved: 줄을 unapproved 로 되돌린 것은 '참고'이고
  판정에 세지 않는다(PR #45 의 구멍 2).
- within 의 기한(결정 88): 초로 견준다. 늘어난 기한은 '약화'(deadline-extended), 줄어든 기한은 '변경'이고, 초가 같아
  단위만 바뀐 것은 같은 문장으로 본다. 이전 진술에 한해 결정 88 전의 글('within <n> seconds', 표준형이 아니어도)을 읽는다.
- 이전 범위의 탐색: 범위가 바뀌었는데 새 어휘로 이전 범위를 읽지 못하면 새 진술을 이전 범위에서 탐색할 수 없으므로
  자체 검사의 오류로 둔다(PR #45 의 구멍 3).

자체 검사의 실패, 예시와의 충돌, 보증의 약화가 있으면 종료 코드 1이다. 판정 줄의 "동치"는 종료 코드 0일 때뿐이다.
"""
import copy
import difflib
import os

from .closure import closure
from .errors import GoetheError
from .explore import conflict, exploration_problems, explore, run_example
from .fmt import describe, fmt_ev, fmt_trace
from .formatter import WRITE, canon
from .function import attach, is_unit, refusing_calls
from .ir import args_of, step_of, trace_json, walk
from .ledger import is_approval_line
from .lint import check_example_orders, check_world_stocks, load
from .model import Model, safe_step, sent_places
from .numeric import check_new_form
from .questions import distinguish
from .registry import diag, part
from .result import add, failed, finish, new, place, warn
from .syntax import DEADLINE, check_count_events, check_state_filters, check_where, in_file, parse_expr, parse_world, read_lines, rel
from .table import REST, event_values, item_args, item_fault, parse_trace_item
from .unused import broken_reads


def norm(s):
    return " ".join(s.split()) if s else None


CHECKED = ("assumes", "observes", "always", "within")       # 검사기가 확인하는 문장의 절(observes 는 타이머)
SECTION_NAMES = {"assumes": "assumes", "observes": "observes(타이머)", "always": "always", "within": "within",
                 "delegated": "delegated", "outside": "outside"}


def stmt_index(feat, subject=None):
    """견주는 단위의 열쇠 → (본문, 요구 증거, 딸린 절, 문장 번호, 절). diff 가 보증의 변화를 비교하는 단위.

    열쇠는 문장 번호다. 같은 번호가 이미 있으면(번호가 겹치면 check 는 주의만 낸다) 뒤의 것은 '<번호> (<절> <n>번째)'
    꼴의 열쇠를 받아 앞의 것을 덮지 않는다. 예시는 다른 문장보다 뒤에 넣으므로, 예시의 번호가 불변식의 번호와 겹쳐도
    불변식의 변경이 가려지지 않는다(PR #45 의 구멍 2를 고칠 때 독립 검토가 찾은 회귀). subject 는 어휘에 묶인
    생애 주기의 대상('Order.state')이다. 머리줄에 대상을 적지 않아도 같은 대상이면 같다."""
    def names(xs):
        return ", ".join(sorted(xs)) or None

    idx, seen = {}, {}

    def put(sid, section, entry, extra=()):
        # 예시는 사람이 답한 것이어서 다른 문장과 짝짓지 않는다. 열쇠의 앞에 '\x7f'를 붙여 이름표를 나눈다
        # (보이는 이름은 그대로 sid 이고, '\x7f'는 영문자보다 뒤이므로 정렬하면 문장 뒤에 온다)
        base = ("\x7f" + sid) if section == "examples" else sid
        key = base
        if key in idx:
            seen[base] = seen.get(base, 1) + 1
            key = f"{base} ({section} {seen[base]}번째)"
        idx[key] = entry + (sid, section) + tuple(extra)

    # resting 은 lifecycle 의 딸린 절로 견준다(발견 13). 적은 차례는 뜻이 없으므로 정렬해 둔다
    if subject is None and feat.subject:
        subject = ".".join(feat.subject)
    # reactions 표에는 머무는 상태가 없다(feat.resting 의 table.REST 는 내부의 자리다. 평가 반복 18바퀴의 오류 7, C-66)
    resting = None if getattr(feat, "table", "lifecycle") == "reactions" else names(feat.resting)
    put("lifecycle", None, ("lifecycle", feat.lifecycle_requires, {"resting": resting, "subject": subject}))
    # 동작의 비교가 보지 않는 글도 견준다(PR #45 의 구멍 2). 기능의 머리, observes 의 목록, 예시다.
    # received 는 동작의 비교가 이전 진술의 것만 넣고, emitted 는 닫힘 검사만 본다. 그래서 목록이 바뀌면 동작이 같아도 '변경'으로
    # 보인다. state 의 필드는 test 가 꼭 견주는 보증이라 빠지면 '약화', 더해지면 '강화'다(state_change). approved: 줄은
    # approval_change 가 본다
    put("feature", None, ("feature", set(), {"name": feat.name, "uses": feat.uses}))
    put("observes", "observes", ("observes", set(), {"received": names(feat.received), "emitted": names(feat.emitted),
                                                     "state": names(feat.observed_state)}))
    for a in feat.assumptions:
        put(a["id"], "assumes", (norm(a["text"]), a["requires"], {"if broken": norm(a["broken"])}))
    for t in feat.timers:
        put(t["id"], "observes", (norm(t["text"]), set(), {"if broken": norm(t["broken"])}))
    for i in feat.invariants:
        put(i["id"], "always", (norm(i["text"]), i["requires"], {"given": norm(i["given"])}))
    # within 은 기한을 초로 견준다(결정 88의 4, 6). 여섯째 값은 (기한의 초, 기한을 뺀 글, 기한의 글)이다
    for w in feat.within:
        text = norm(w["text"])
        m = DEADLINE.match(text)
        put(w["id"], "within", (text, w["requires"], {}), [(w["seconds"], text[m.end():], m.group(0).strip())])
    for d in feat.delegated:
        put(d["id"], "delegated", (norm(d["text"]), set(), {}))
    for d in feat.outside:
        put(d["id"], "outside", (norm(d["text"]), set(), {}))
    # 예시는 사람이 답한 것이다. 지우면 '약화'(statement-removed), 더하면 '추가', 사건열이나 expect 를 바꾸면 '변경'이다
    for x in feat.examples:
        put(x["id"], "examples", ("trace: " + ", ".join(fmt_ev(e) for e in x["trace"]), set(),
                                  {"expect": norm(x["expect_text"])}), [trace_key(x["trace"])])
    return idx


def written(e, vocab):
    """행에 적힌 식 e 를 견줄 꼴: 표준형(formatter.canon)에서 부름의 인자를 이름의 차례로 둔 것. 표준형은 인자를 선언한 차례로 두므로, 그대로
    견주면 행의 글이 같아도 어휘나 부른 단위에서 인자의 차례를 바꾼 것이 행의 변경으로 보인다(평가 반복 47바퀴의 47-2, C-105)."""
    def by_name(x):
        if isinstance(x, list):
            return [by_name(y) for y in x]
        if not isinstance(x, tuple):
            return x
        x = tuple(by_name(y) for y in x)
        if x[:1] == ("call",) and len(x) >= 4:
            names = sorted(x[3])
            given = dict(zip(x[3], x[2]))
            return x[:2] + ([given[n] for n in names], names) + x[4:]
        return x
    return by_name(canon(e, vocab))


def ending(rs, vocab):
    """한 칸의 행들의 끝: (견주는 열쇠, 보이는 글, 대표 행). transition 행만 있으면 ('transition',) 이고,
    transition 이 아닌 행은 하나일 때만 본다(여럿이거나 섞이면 None. 자체 검사가 겹침으로 보인다).
    impossible 의 근거는 적은 차례에 뜻이 없다.
    조건 행들과 짝인 impossible 행 하나(결정 263)는 섞인 칸 가운데 이것만 본다(2단계의 마, PR #202 의 넘길 것 6). 그
    impossible 의 뜻은 짝인 조건들이 모두 성립하지 않는 곳에 도달하지 않는다는 것이므로 열쇠에 근거와 조건들이 함께 든다.
    조건은 표준형(written)으로 견준다. 괄호를 지우거나 표준형으로 바꿔 쓴 것(fmt)은 변경이 아니다.
    예전에는 이 칸을 통째로 건너뛰어, 주장을 넓히거나 좁힌 두 진술이 동치였다."""
    if all(r["kind"] == "transition" for r in rs):
        return ("transition",), "transition → " + ", ".join(sorted({r["next"] for r in rs})), rs[0]
    if len(rs) != 1:
        moves, rest = [r for r in rs if r["kind"] == "transition"], [r for r in rs if r["kind"] != "transition"]
        if len(rest) != 1 or rest[0]["kind"] != "impossible" or any(r["guard"] is None for r in moves):
            return None
        r, conds = rest[0], sorted(norm(r["guard_text"]) for r in moves)
        same = sorted(WRITE(written(r["guard"], vocab)) for r in moves)
        return (("impossible-pair", tuple(sorted(r["since"])), tuple(same)),
                f"조건 {', '.join(repr(c) for c in conds)} 밖에서 impossible since {', '.join(r['since'])}", r)
    r = rs[0]
    if r["kind"] == "impossible":
        return ("impossible", tuple(sorted(r["since"]))), "impossible since " + ", ".join(r["since"]), r
    if r["kind"] == "handled":
        return ("handled", r["handler"]), f"handled by {r['handler']}", r
    return ("ignored",), "ignored", r


def claimed(key):
    """끝의 열쇠 key 가 도달하지 않는다고 주장하는 넓이: 칸 전체 2, 조건들의 밖만(결정 263 의 짝) 1, 주장 없음 0."""
    return {"impossible": 2, "impossible-pair": 1}.get(key[0], 0)


def silent(ko, kn):
    """두 끝의 열쇠가 다른데 ending_changes 가 적지 않는가: transition 과 ignored·handled by 사이다. 동작의 비교가 본다."""
    return "transition" in (ko[0], kn[0]) and not claimed(ko) and not claimed(kn)


def cell_endings(feat, vocab):
    """칸(상태, 사건) → (행 번호, 열쇠, 글, 행)."""
    rows = {}
    for r in feat.rows:
        for st in r["in"]:
            for ev in r["on"]:
                rows.setdefault((st, ev), []).append(r)
    out = {}
    for cell, rs in rows.items():
        e = ending(rs, vocab)
        if e is not None:
            out[cell] = (e[2]["id"], e[0], e[1], e[2])
    return out


def cells_text(cells):
    """[(상태, 사건)…] → 'Paid 에서 Cancel, Submit; Draft 에서 …'. 상태는 표에 처음 나온 차례다. reactions 표의 칸은 받는 사건
    하나다(상태 자리 REST 는 적지 않는다. C-66)."""
    by = {}
    for st, ev in cells:
        by.setdefault(st, []).append(ev)
    return "; ".join(", ".join(evs) if st == REST else f"{st} 에서 {', '.join(evs)}" for st, evs in by.items())


def ending_changes(old, new, at, vocabs):
    """칸의 끝의 변경. 두 쪽 모두 ignored, impossible since, handled by 로 끝나는 칸과, 한쪽이 impossible since 인 칸을
    글로 견준다(PR #45 의 구멍 2). transition 이 낀 나머지 칸은 동작의 비교가 본다. impossible 이 빠지면 검사기가 확인하던 '도달하지 않음'의
    주장이 없어지므로 '약화', 새로 생기면 '강화', 그 밖(handled by 의 대상, impossible 의 근거, ignored 와 handled by
    사이)은 '변경'이다. 같은 두 행 사이의 같은 변경은 한 줄로 묶는다. 조건 행과 짝인 impossible(2단계의 마)은 칸의 한쪽만
    주장하므로, 칸 전체의 주장에서 짝으로 바뀌면 '약화', 짝에서 칸 전체로 바뀌면 '강화'다. 짝의 조건이나 근거가 바뀌면 어느
    쪽으로 넓어졌는지 글로는 모르므로 '변경'이다."""
    eo, en = cell_endings(old, vocabs[0]), cell_endings(new, vocabs[1])
    table = getattr(new, "table", "lifecycle")       # 행의 이름은 표의 갈래를 따른다(평가 반복 18바퀴의 오류 7, C-66)
    groups = {}
    for r in new.rows:            # 새 표의 차례로 늘어놓는다
        for st in r["in"]:
            for ev in r["on"]:
                cell = (st, ev)
                if cell not in eo or cell not in en:
                    continue
                (ro, ko, to, _), (rn, kn, tn, rown) = eo[cell], en[cell]
                if ko == kn:
                    continue
                # transition 과 ignored·handled by 사이는 동작의 비교가 보인다(도달하면 동작이 다르다. 아무 일도 하지 않는
                # 전이와 ignored 는 같은 동작이라 적을 것이 없다, C-63). transition 과
                # impossible 사이는 그 칸에 도달하지 않으면 동작이 같으므로 여기서 본다(독립 검토가 찾은 것)
                if silent(ko, kn):
                    continue
                was, now = claimed(ko), claimed(kn)
                code = ("impossible-removed" if was > now else "impossible-added" if was < now else "ending-changed")
                k = (code, ro, to, rn, tn, was and now)
                if k not in groups:
                    groups[k] = ([], rown)
                if cell not in groups[k][0]:
                    groups[k][0].append(cell)
    out = []
    for (code, ro, to, rn, tn, both), (cells, rown) in groups.items():
        where = dict(at, section=table, row=rn, line=rown.get("line"))
        kw = dict(id=f"{table} #{rn}", cells=cells_text(cells), before=to if ro == rn else f"#{ro} {to}", after=tn)
        if both and code != "ending-changed":  # 양쪽 다 주장이 있고 넓이만 다르다(칸 전체와 짝)
            kw["form"] = "part"
        if code == "impossible-removed":       # 진단의 코드는 글자 그대로 쓴다(tests/test_diagnostics.py)
            out.append(diag("impossible-removed", where, **kw))
        elif code == "impossible-added":
            out.append(diag("impossible-added", where, **kw))
        else:
            out.append(diag("ending-changed", where, **kw))
    return out


NO_BASIS = ((), "(없음)")


def row_bases(r):
    """행의 when 칸(when)과, does 와 emits 가 담는 자리(battery.level, Charged.level)마다 거기 적은 since 의 (견주는 열쇠, 보이는
    글). since 가 없으면 빈 열쇠다(NO_BASIS). 근거는 적은 차례에 뜻이 없다(impossible 의 근거와 같다)."""
    found = {}
    for name, e in [("when", r["guard"])] * (r["guard"] is not None) + [(f"{u['var']}.{u['field']}", u["amount"]) for u in r.get("does", ())] + \
            [(f"{s['event']}.{a['name']}", a["expr"]) for s in r.get("sends", ()) for a in s.get("args", ())]:
        found.setdefault(name, []).extend(n[2] for n in walk(e) if n[0] == "since")
    return {name: (tuple(sorted(tuple(sorted(set(x))) for x in refs)), "; ".join(", ".join(x) for x in refs))
            if refs else NO_BASIS for name, refs in found.items()}


def without_since(e):
    """식 e 에서 since 의 근거를 뺀 것."""
    if isinstance(e, list):
        return [without_since(x) for x in e]
    if not isinstance(e, tuple):
        return e
    return without_since(e[1]) if e[0] == "since" else tuple(without_since(x) for x in e)


def since_changes(old, new, at, vocabs):
    """행의 when 칸과, does 와 emits 의 값에 적은 since 의 근거의 변경(평가 반복 16바퀴의 오류 6, C-61. when 칸은 214-4 의 답에
    따라 C-63 부터). 근거는 값을 바꾸지 않아 동작의 비교에 드러나지 않으므로, impossible since 의 근거처럼 글로 견주어 '변경'으로 보인다. 두 쪽 모두 transition 행이 있는
    칸(상태, 사건)만 본다. 칸 안에서 조건이 근거를 빼고 같은(표준형) 행끼리 자리마다 견주고, 짝이 없는 행(조건을 고치거나 행을 나누고 합친
    것)은 그 행들이 자리마다 드는 근거의 모임을 견준다. 그래서 같은 근거를 든 채 행을 나누기만 한 것은 변경이 아니다. 짝이
    없는 행이 한쪽에만 있으면(행을 더하거나 뺀 것) 근거가 바뀐 것이 아니라 견주지 않는다. 그것은 동작의 차이와 끝의 변경으로 나온다."""
    table = getattr(new, "table", "lifecycle")

    def cells(feat, vocab):
        out = {}
        for r in feat.rows:
            if r["kind"] == "transition":
                cond = None if r["guard"] is None else WRITE(written(without_since(r["guard"]), vocab))
                for st in r["in"]:
                    for ev in r["on"]:
                        out.setdefault((st, ev), {}).setdefault(cond, []).append(r)
        return out

    co, cn = cells(old, vocabs[0]), cells(new, vocabs[1])
    out, told = [], set()

    def compare(before, after):
        """이전 행들과 새 행들의 근거를 자리마다 견준다. 행들이 하나씩이면 그 행의 근거, 아니면 근거의 모임이다."""
        bo, bn = [row_bases(r) for r in before], [row_bases(r) for r in after]
        for name in sorted({n for b in bo + bn for n in b}):
            was, now = ({b[name] for b in bs if name in b} or {NO_BASIS} for bs in (bo, bn))     # 그 자리가 없는 행은 세지 않는다
            if {k for k, _ in was} == {k for k, _ in now}:
                continue
            ids = ", ".join(f"#{r['id']}" for r in after)
            texts = [" / ".join(sorted(t for _, t in side)) for side in (was, now)]
            if [r["id"] for r in before] != [r["id"] for r in after]:
                texts[0] = ", ".join(f"#{r['id']}" for r in before) + " " + texts[0]
            if (ids, name, *texts) not in told:
                told.add((ids, name, *texts))
                out.append(diag("clause-changed", dict(at, section=table, row=after[0]["id"], line=after[0].get("line")),
                                id=f"{table} {ids}", clause=f"{name} 의 since", before=texts[0], after=texts[1]))

    for cell, rows in cn.items():
        was = co.get(cell)
        if was is None:
            continue
        rest = [], []
        for cond in [*rows, *(c for c in was if c not in rows)]:
            pair = was.get(cond, []), rows.get(cond, [])
            if all(len(rs) == 1 for rs in pair):
                compare(*pair)
            else:
                rest[0].extend(pair[0])
                rest[1].extend(pair[1])
        if all(rest):
            compare(*rest)
    return out


def row_text(r, st, vocab):
    """상태 st 의 칸에서 행이 하는 일의 글: 조건, 다음 상태, does 와 emits. 식은 표준형이고 since 의 근거는 뺀다(근거의 변경은
    since_changes 가 적는다). 아무 일도 하지 않는 무조건 전이는 ignored 와 같은 글이다(동작이 늘 같다. C-63).
    행에 적힌 것만 본다. 내보내는 사건의 엔티티 인자와 값(entities, values)과 값의 타입(type)은 어휘의 선언에서 붙은 것이라 뺀다(47-2.
    예전에는 어휘에서 그 타입이나 인자의 차례만 바꿔도 표의 글이 달라졌다고 했다). 어휘의 변경은 vocabulary-changed 가 말한다."""
    def text(x):
        if isinstance(x, tuple) and x and isinstance(x[0], str):
            return repr(written(without_since(x), vocab))
        if isinstance(x, (list, tuple)):
            return tuple(text(y) for y in x)
        if not isinstance(x, dict):
            return repr(x)
        out = {k: text(x[k]) for k in sorted(x) if k not in ("text", "line", "entities", "values", "type")}
        if isinstance(x.get("args"), list):     # 내보내는 사건에 적은 인자. 이름으로 적으므로 차례에는 뜻이 없다(결정 116, 483)
            out["args"] = tuple(sorted(out["args"], key=repr))
        return tuple(out.items())

    if r["kind"] != "transition":
        return (r["kind"], r["handler"] or "")
    does, sends = (tuple(sorted((text(x) for x in r.get(k, ())), key=repr)) for k in ("does", "sends"))
    if r["guard"] is None and r["next"] == st and not does and not sends:
        return ("ignored", "")
    return ("transition", "" if r["guard"] is None else text(r["guard"]), r["next"], does, sends)


def rewritten_rows(old, new, vocabs):
    """글이 바뀐 행의 번호들. (새 표의 행들, 새 표에 같은 글이 없는 이전 표의 행들)이고 표의 차례다. ending_changes 가 적는 칸은 뺀다.
    동작의 비교가 드러내지 않은 글의 변경을 알리는 데 쓴다(결정 383). 한 칸의 행을 고쳐 적었으면 새 표의 행만 적는다."""
    def cells(feat, vocab):
        out = {}
        for r in feat.rows:
            for cell in ((st, ev) for st in r["in"] for ev in r["on"]):
                out.setdefault(cell, []).append((r["id"], row_text(r, cell[0], vocab)))
        return out

    def order(feat, ids):
        return [r["id"] for r in feat.rows if r["id"] in ids]

    was, now = cells(old, vocabs[0]), cells(new, vocabs[1])
    eo, en = cell_endings(old, vocabs[0]), cell_endings(new, vocabs[1])
    lost, gone = set(), set()
    for cell in {**was, **now}:
        if cell in eo and cell in en and eo[cell][1] != en[cell][1] and not silent(eo[cell][1], en[cell][1]):
            continue
        a, b = was.get(cell, ()), now.get(cell, ())
        added = {i for i, t in b if t not in [x for _, x in a]}
        lost |= added
        if not added:
            gone |= {i for i, t in a if t not in [x for _, x in b]}
    return order(new, lost), order(old, gone)


def approval_change(old, new, at):
    """approved: 줄의 변경. 진술을 고치면 approved: 줄을 unapproved 로 되돌리므로(guide-ai.md 1절), unapproved 로 바뀐
    것은 '참고'(approval-reset)로만 보이고 판정에 세지 않는다. 승인하는 쪽으로 바뀐 것은 '변경'이다."""
    before, after = norm(old.approval), norm(new.approval)
    if before == after:
        return []
    if after.split(":")[0].strip() == "unapproved":
        return [diag("approval-reset", at, before=before, after=after)]
    return [diag("clause-changed", at, id="feature", clause="approved", before=before, after=after)]


def guarantee_changes(old, new, at, subjects, vocabs):
    """보증의 변화를 진단의 목록으로. 문장 번호의 차례로 늘어놓는다. subjects 는 두 진술의 어휘에 묶인 생애 주기 대상이고
    vocabs 는 그 어휘다."""
    out = []
    io, inw = stmt_index(old, subjects[0]), stmt_index(new, subjects[1])
    for key in sorted(set(io) | set(inw)):
        e = inw.get(key) or io[key]
        sid, section = e[3], e[4]
        # 보이는 이름. 표의 절은 새 진술의 표의 이름이다(reactions 표를 lifecycle 이라 적지 않는다. C-66)
        name = getattr(new, "table", "lifecycle") if sid == "lifecycle" else key.lstrip("\x7f")
        where = dict(at, statement=None if sid in ("lifecycle", "feature", "observes") else sid)
        if section in ("examples", "observes"):     # 예전부터 있던 문장의 진단은 자리의 꼴을 그대로 둔다
            where["section"] = section
        if key in io and key in inw and io[key][4] != inw[key][4]:
            # 같은 번호의 문장이 다른 절로 옮겨 갔다(독립 검토가 찾은 것). 검사하는 절에서 위임·관할 밖으로 옮기면
            # 검사기가 더는 확인하지 않으므로 '약화'(금지되는 수리 move-out), 거꾸로는 '강화', 그 밖은 '변경'이다
            a, b = io[key][4], inw[key][4]
            kw = dict(id=name, before=SECTION_NAMES.get(a, a), after=SECTION_NAMES.get(b, b))
            if a in CHECKED and b not in CHECKED:
                out.append(diag("statement-moved-out", where, **kw))
            elif b in CHECKED and a not in CHECKED:
                out.append(diag("statement-moved-in", where, **kw))
            else:
                out.append(diag("statement-moved", where, **kw))
        if key not in inw:
            out.append(diag("statement-removed", where, id=name, text=io[key][0]))
        elif key not in io:
            out.append(diag("statement-added", where, id=name, text=inw[key][0]))
        else:
            lost, gained = io[key][1] - inw[key][1], inw[key][1] - io[key][1]
            if lost:
                out.append(diag("requires-lowered", where, id=name, kinds=", ".join(sorted(lost))))
            if gained:
                out.append(diag("requires-raised", where, id=name, kinds=", ".join(sorted(gained))))
            at_text = 5 if section == "examples" else 0      # 사건열은 글이 아니라 값으로 견준다(trace_key)
            if io[key][at_text] != inw[key][at_text]:
                out += text_change(io[key], inw[key], where, name)
            for clause in sorted(set(io[key][2]) | set(inw[key][2])):
                before, after = io[key][2].get(clause), inw[key][2].get(clause)
                if (sid, clause) == ("observes", "state") and subjects[0] == subjects[1]:
                    out += state_change(old, new, where, name)
                elif before != after:
                    out.append(diag("clause-changed", where, id=name, clause=clause,
                                    before=before or "(없음)", after=after or "(없음)"))
    return out + approval_change(old, new, at) + ending_changes(old, new, at, vocabs) + since_changes(old, new, at, vocabs)


def state_change(old, new, where, name):
    """observes 의 state 줄의 변경의 진단. 그 줄의 필드는 test 가 꼭 견주는 보증이므로(결정 427, 429) 빠지면 약화, 더해지면 강화다(결정
    433). none 은 필드가 아니다. 표의 대상이 바뀐 진술은 줄 전체가 다른 표의 것이라 부른 쪽이 변경으로 둔다."""
    was, now = ({x for x in f.observed_state if "." in x} for f in (old, new))
    out = []
    if was - now:
        out.append(diag("state-field-removed", where, id=name, fields=", ".join(sorted(was - now))))
    if now - was:
        out.append(diag("state-field-added", where, id=name, fields=", ".join(sorted(now - was))))
    return out


def text_change(before, after, where, name):
    """같은 번호의 문장의 글이 바뀌었을 때의 진단. within 의 기한은 초로 견준다(결정 88의 4, 6). 초가 같고 나머지
    글도 같으면 단위만 바꾼 것이어서 아무것도 내지 않는다. 늘어난 기한은 약화(deadline-extended)이고, 줄어든
    기한과 기한 밖의 글의 변경은 지금처럼 statement-changed 다."""
    if (before[4], after[4]) != ("within", "within"):
        return [diag("statement-changed", where, id=name)]
    (s0, rest0, text0), (s1, rest1, text1) = before[5], after[5]
    out = []
    if rest0 != rest1 or s1 < s0:
        out.append(diag("statement-changed", where, id=name))
    if s1 > s0:
        out.append(diag("deadline-extended", where, id=name, before=text0, after=text1,
                        before_seconds=s0, after_seconds=s1))
    return out


def content(path, skip_approval=False):
    """파일의 뜻이 있는 줄들: 주석과 빈 줄을 빼고, 줄 머리의 들여쓰기는 그대로 두고 그 뒤의 빈칸을 하나로 줄인
    (원본의 줄 번호, 글). 들여쓰기는 어휘에서 줄이 새 블록인지 앞 블록에 이어지는지를 가르므로 뜻이 있다."""
    return [(ln.no, ln[:len(ln) - len(ln.lstrip())] + " ".join(ln.split())) for ln in read_lines(path)
            if ln.strip() and not (skip_approval and is_approval_line(ln))]


def file_change(role, before, after, skip_approval=False):
    """어휘나 범위 파일(부른 단위의 파일은 called_changes)의 내용이 바뀌었으면 (자리, 문안의 값), 아니면 None. 자리는 새 쪽 파일의
    처음 바뀐 줄이다."""
    if os.path.abspath(before) == os.path.abspath(after):
        return None
    a, b = content(before, skip_approval), content(after, skip_approval)
    if [t for _, t in a] == [t for _, t in b]:
        return None
    sm = difflib.SequenceMatcher(None, [t for _, t in a], [t for _, t in b], autojunk=False)
    ops = [op for op in sm.get_opcodes() if op[0] != "equal"]
    n = sum(max(i2 - i1, j2 - j1) for _, i1, i2, j1, j2 in ops)
    j = ops[0][3]
    line = b[j][0] if j < len(b) else (b[-1][0] if b else None)
    return {"file": rel(after), "role": role, "line": line}, {"before": rel(before), "after": rel(after), "n": n}


def sent_orders(vocabs, feats):
    """두 진술이 모두 내보내는 사건 가운데 어휘의 선언에서 엔티티 인자의 차례가 바뀐 것. 동작의 비교는 인자를 이름으로 견주지만 구현이 돌려주는
    차례는 바뀐다(결정 483). 대상은 늘 사건의 이름 바로 뒤이고 값은 이름으로 돌려주므로 그 둘의 자리는 보지 않는다."""
    if [v.grammar for v in vocabs] != [2, 2]:
        return []
    out = []
    for evn in (e for e in dict.fromkeys(feats[1].emitted) if e in feats[0].emitted and all(e in v.events for v in vocabs)):
        was, now = (sent_places(v, evn) for v in vocabs)
        if [x for x in was if x in now] != [x for x in now if x in was]:
            out.append(diag("sent-order-changed", {"file": rel(vocabs[1].path), "role": "vocabulary", "line": vocabs[1].events[evn].get("line")},
                            event=evn, before=", ".join(was), after=", ".join(now)))
    return out


def called_changes(before, after):
    """두 진술이 함께 부르는 단위(그 단위가 부르는 것까지. {이름: 함수나 결정표}) 가운데 파일의 내용이 바뀐 것. 진술의 값과 since 의
    근거가 그 파일에 기대므로 견준 곳에서 결과가 같아도 적는다. 승인 줄은 그 단위의 승인이라 뺀다(승인 해시와 같은 잣대.
    ledger.approval_hash)."""
    out = []
    for name, u in after.items():
        c = file_change(u.KIND, before[name].path, u.path, skip_approval=True) if name in before else None
        if c:
            out.append(diag("called-changed", c[0], noun=u.NOUN, name=u.name, **c[1]))
    return out


def trace_key(tr):
    """사건열 tr 을 견줄 꼴. 받은 사건의 값은 이름으로 적으므로 적은 차례에는 뜻이 없다(결정 484)."""
    return tuple((e[0], e[1], tuple(sorted(args_of(e), key=lambda p: p[0]))) for e in tr)


def example_key(x):
    return x["id"], trace_key(x["trace"]), x["expect_text"]


def reread_trace(vocab, feat, world, ex):
    """이전 예시 ex 의 사건열을 새 진술에 적힌 것으로 읽은 것과 None, 또는 None 과 읽지 못하는 까닭(결정 484). 값은 적은 글에서 새 선언의 타입으로
    읽는다. 예시를 읽을 때의 오류(example-trace, unknown-order)와 같은 것을 보고, 글만 갈래마다 다르다."""
    def lost(piece, **kw):
        return None, part("example-conflict", piece, **kw)
    trace = []
    for evn, o, *args in map(parse_trace_item, ex["trace_text"]):
        if evn not in feat.received:
            return lost("unreceived", event=evn)
        if o not in world.orders:
            return lost("instance", order=o, subject=vocab.subject, world=world.name or rel(world.path))
        item = step_of(evn, o, *args)
        given = dict(item_args(vocab, item, None))
        kind, names = item_fault(vocab, feat, evn, given) or (None, ())
        if kind:
            more = {"type": event_values(vocab, evn)[names[0]], "value": given[names[0]]} if kind == "value" else {}
            return lost(kind, event=evn, names=", ".join(names), **more)
        trace.append(step_of(evn, o, tuple(given.items())))
    return trace, None


def reread_expect(vocab, feat, world, ex):
    """이전 예시 ex 의 expect 를 새 진술에 적힌 것으로 읽은 식과 None, 또는 None 과 읽지 못하는 까닭(결정 484). 새 진술의 예시를 읽을 때와 같은 검사를
    그 예시 하나만 둔 사본에 댄다. 부름의 인자는 이름으로 새 선언의 차례에 놓인다(평가 반복 49바퀴의 49-1). 새 진술이 부르지 않는, 같은 폴더의
    단위를 부르면 읽어 vocab.functions 에 더한다."""
    at = {"file": rel(feat.path), "role": "feature", "section": "examples", "statement": ex["id"]}
    try:
        x = dict(ex, expect=parse_expr(ex["expect_text"], vocab.enums, at=at, names=vocab.names, grammar=feat.grammar))
        check_where(x["expect"], at, f"examples {ex['id']}")
        own, only = copy.copy(vocab), copy.copy(feat)
        only.rows, only.invariants, only.within, only.examples = [], [], [], [x]
        # 정의와 효과는 읽는 동안 고쳐 적히므로(check_new_form) 사본을 준다
        own.defines = {n: dict(d) for n, d in vocab.defines.items()}
        own.events = {n: dict(d, effect=dict(d["effect"]) if d.get("effect") else None) for n, d in vocab.events.items()}
        found = attach(feat.path, own, only)
        for check in (lambda: check_count_events(own, only) + check_state_filters(own, only), lambda: refusing_calls(own, only, world),
                      lambda: check_new_form(own, only, world), lambda: broken_reads(own, only, world)):
            found = found or [e for e in check() if e.diagnostics[0].at.get("section") == "examples"]
    except GoetheError as e:
        found = [e]
    if found:
        return None, found[0].diagnostics[0].message.removeprefix(f"{ex['id']}: ")
    vocab.functions = {**own.functions, **(getattr(vocab, "functions", None) or {})}
    return x["expect"], None


def unanswered(model, trace):
    """사건열 trace 에서 진술이 답을 정하지 않은 걸음 {걸음 번호: 까닭}. 가정이 막지 않는 걸음 가운데 탐색이 닿으면 오류로 보는 것(맞는 행이 없거나 둘
    이상, impossible, 값이 정해지지 않음)이다. 예시를 돌릴 때는 상태를 바꾸지 않고 지나가므로, 범위의 values 밖의 값을 적은 예시는 탐색도 이
    걸음을 알리지 못한다. ignored, handled by, 깨진 가정의 if broken 은 진술이 정한 답이다."""
    model, out = model.uncapped(), {}
    st = model.initial()
    for k, item in enumerate(trace, 1):
        r = safe_step(model, st, item[0], item[1], args_of(item))
        kind = {"guard-error": "overlap" if r.info else "no-row", "wd": "undefined"}.get(r.kind, r.kind)
        if kind in ("no-row", "overlap", "impossible", "undefined") and model.allowed(st, item[0], item[1]):
            more = {"overlap": lambda: {"rows": ", ".join(f"#{x}" for x in r.info)}, "impossible": lambda: {"row": r.row},
                    "undefined": lambda: {"detail": r.info}}.get(kind, dict)()
            out[k] = part("example-conflict", kind, k=k, step=fmt_ev(item), **more)
        st = r.st
    return out


def replays(old, before, vocab, feat, world):
    """이전 진술 old 의 예시마다 새 진술(어휘 vocab, 기능 feat)에서 범위 world 로 다시 돌린 충돌 [(예시, expect 의 값이 정해지지 않은 까닭들, 다시
    돌리지 못한 까닭)](결정 484). before 는 이전 진술의 모형이다.

    이전 예시를 새 진술에 적은 그대로 읽어 돌린다. 읽지 못하거나, 이전 진술이 답한 걸음에 새 진술의 답이 없으면 확인하지 못한 것이고, 확인하지 못한 것을
    통과로 말하지 않는다. 예전에는 새 진술이 받지 않는 사건을 아무 일도 없는 걸음으로 지나치고 충돌이 없다고 했다."""
    vocab, ready, out = copy.copy(vocab), [], []
    for ex in old.examples:
        trace, lost = reread_trace(vocab, feat, world, ex)
        expect, lost = reread_expect(vocab, feat, world, ex) if lost is None else (None, lost)
        ready.append((ex, lost, dict(ex, trace=trace, expect=expect)))
    model = Model(vocab, feat, world, extra_tracked={n[1] for _, lost, y in ready if not lost for n in walk(y["expect"]) if n[0] == "count"})
    for ex, lost, y in ready:
        open_, why = {} if lost else unanswered(model, y["trace"]), []
        if open_:       # 이전 진술도 답하지 않은 걸음은 새로 잃은 답이 아니다
            known = unanswered(before, ex["trace"])
            lost = next((said for k, said in open_.items() if k not in known), None)
        if lost or not run_example(model, y, why=why):
            out.append((ex, why, lost))
    return out


def self_check(vocab, feat, world, max_states, skip=()):
    """check 와 같은 검사(닫힘, 유한 범위 탐색, 예시)의 문제들. 장부에는 쓰지 않는다.
    skip 은 견주지 않을 예시의 (번호, 사건열, expect) 다. 번호만으로 고르면 번호가 겹친 다른 예시까지 건너뛴다."""
    check_world_stocks(world, vocab, feat)
    check_example_orders(feat, world)
    probs = list(closure(feat, vocab, world=world))
    model = Model(vocab, feat, world)
    probs += exploration_problems(model, explore(model, max_states))
    fpath = rel(feat.path)
    for ex in feat.examples:
        # 그 진술의 예시를 그 진술의 모형에서 돌리므로 check 처럼 예시의 자리를 넘긴다(모음이 아닌 것을 도는 식은 오류 한 줄).
        # 거짓인 명제를 인용한 것(결정 407)은 건너뛰지 않는다. 견준 이전 예시의 충돌은 expect 의 참거짓만 알린다
        cited, why, compared = [], [], example_key(ex) in skip
        try:
            ok = run_example(model, ex, where={"file": fpath, "role": "feature"}, cited=cited, why=why)
        except GoetheError:
            if compared:
                continue
            raise
        probs += cited
        if not ok and not compared:
            probs.append(conflict(ex, {"file": fpath, "role": "feature", "line": ex.get("line")}, why))
    return probs


def joined(vocab, other):
    """동작을 견줄 때 쓰는 어휘 vocab 의 사본. 바뀌는 필드(vocab.dynamic)는 그 진술이 바꾸는 것만이 아니라 두 진술 가운데 하나라도
    바꾸는 것이다. 한쪽 진술만 바꾸는 필드는 다른 쪽에서 범위에 적힌 값 그대로다(평가 반복 17바퀴의 오류 2, C-63. 예전에는 새
    진술만 바꾸는 필드에서 KeyError 로 멈추거나 같은 걸음을 차이로 적었다). 이 어휘에 없는 필드는 넣지 않는다."""
    out = copy.copy(vocab)
    out.dynamic = list(vocab.dynamic)
    for kind, field in other.dynamic:
        ent = vocab.entities.get(kind)
        if (kind, field) not in out.dynamic and ent is not None and ent.spec(field) is not None:
            out.dynamic.append((kind, field))
    return out


def other_instances(world, world_cmp, subjects):
    """이전 범위를 새 쪽의 어휘로 읽은 world_cmp 에서 표의 대상의 인스턴스가 달라졌으면 그 까닭의 글, 아니면 None. 대상이 바뀌면
    같은 사건열을 견줄 수 없다. subjects 는 두 쪽의 대상 엔티티다. 엔티티가 다르면 이름이 같은 인스턴스도 다른 개체이므로
    엔티티와 함께 적는다(C-66)."""
    same = subjects[0] == subjects[1]
    if same and sorted(world_cmp.orders) == sorted(world.orders):
        return None
    before, after = ([o if same else f"{e} {o}" for o in sorted(w.orders)] for e, w in zip(subjects, (world, world_cmp)))
    return part("behaviour-uncompared", "instances", before=", ".join(before) or "없음", after=", ".join(after) or "없음")


def table_of(vocab):
    """표의 대상과 상태 필드(어휘에 묶인 것). reactions 표는 상태 필드가 없다."""
    return vocab.subject, vocab.state_field


def subject_texts(old, new):
    """두 어휘에 묶인 표의 대상의 글(이전, 새것). lifecycle 표는 'Order.state', 상태 필드가 없는 reactions 표는 'Cup' 이고, 표의
    갈래가 다르면 표의 이름을 앞에 적는다('reactions Cup' → 'lifecycle Cup.state'). 예전에는 reactions 표의 대상이 'Cup.None' 이었다
    (평가 반복 18바퀴의 오류 7, C-66)."""
    sides = table_of(old), table_of(new)
    mixed = len({field is None for subject, field in sides if subject}) > 1

    def text(subject, field):
        if not subject:
            return None
        return ("" if not mixed else "lifecycle " if field else "reactions ") + (f"{subject}.{field}" if field else subject)
    return tuple(text(*x) for x in sides)


def run_diff(args):
    if is_unit(args.old) or is_unit(args.new):      # 함수와 결정표(2단계의 마)
        from .fn_diff import run_unit_diff
        return run_unit_diff(args)
    res = new("diff")
    try:
        vocab, old, world, ws = load(args.old, args.world, legacy_within=True)     # 옛 쪽만 옛 글을 읽는다(결정 88의 6)
        warn(res, ws)
        vocab_new, new_, world_new, ws = load(args.new, args.world)
        def wkey(w):
            return w["code"], w["message"], w["location"]["file"], w["location"]["line"]
        seen = {wkey(w) for w in res["warnings"]}   # 같은 어휘와 범위는 두 번 읽힌다. 자리까지 같은 것만 뺀다
        warn(res, [w for w in ws if wkey(w) not in seen])
        check_world_stocks(world, vocab, old)
        check_example_orders(old, world)      # 이전 예시를 새 진술로 돌린다
        # 어휘와 범위의 변경(발견 13). 내용이 같으면 이전 것을 양쪽에 쓴다
        changes = []
        c = file_change("vocabulary", vocab.path, vocab_new.path)
        if c:
            changes.append(diag("vocabulary-changed", c[0], **c[1]))
            changes += sent_orders((vocab, vocab_new), (old, new_))
        c = file_change("world", world.path, world_new.path)
        if c:
            changes.append(diag("world-changed", c[0], **c[1]))
        # 부른 함수와 결정표의 파일도 견준다(PR #208 의 남은 질문 2, 2단계의 바). 견준 범위에서 동작이 같아도 적는다
        called = called_changes(*({n: d["function"] for n, d in (getattr(v, "functions", None) or {}).items()}
                                  for v in (vocab, vocab_new)))
        vocab_own, world_cmp, uncompared, read_old = vocab_new, world, None, True
        # 이전 범위를 새 쪽의 어휘로 읽는 세 경우. 어휘가 바뀌었거나, 표의 대상이나 상태 필드가 다르거나(어휘 파일이 같아도 두
        # 표가 보는 개체와 상태가 다르다. 평가 반복 18바퀴의 오류 2, C-66. 예전에는 이전 어휘로 새 진술을 돌려 KeyError 로 멈추거나
        # 있는 행을 없다고 적었다), 기능이 부르는 함수(C-54 가)가 있다(새 진술은 제 폴더의 함수로 돌린다. 어휘의 vocab.functions)
        if changes and changes[0]["code"] == "vocabulary-changed" or table_of(vocab) != table_of(vocab_new) \
                or getattr(vocab, "functions", None) or getattr(vocab_new, "functions", None):
            try:       # 새 진술은 새 어휘로 이전 범위를 읽어 견준다
                # 이전 진술만 바꾸는 필드는 이전 범위에 적지 않아도 된다(0). 그래서 합친 어휘로 읽는다(joined. C-63)
                world_read = in_file("world", world.path, parse_world, world.path, joined(vocab_new, vocab))
                world_read.path = world.path
                world_cmp = world_read
                if vocab.subject == vocab_new.subject:      # 대상이 다르면 예시의 개체가 없는 것이 까닭이 아니다(C-66 의 독립 검토)
                    check_example_orders(old, world_cmp)
            except GoetheError as e:
                uncompared = e.diagnostics[0].message
                read_old = world_cmp is not world      # 범위는 읽었고 이전 예시의 개체가 없는 경우
            else:
                uncompared = other_instances(world, world_cmp, (vocab.subject, vocab_new.subject))
        else:
            vocab_new = vocab
        # 동작을 견주는 두 어휘. 바뀌는 필드는 두 진술의 것을 합친다(joined)
        cmp_old, cmp_new = joined(vocab, vocab_own), joined(joined(vocab_new, vocab_own), vocab)
    except GoetheError as e:
        return failed(res, e)
    res.update(old=os.path.basename(args.old), new=os.path.basename(args.new))
    new_at = {"file": rel(new_.path), "role": "feature"}
    hits, cuts = [], [0]
    if uncompared is None:
        m_old = Model(cmp_old, old, world)
        m_new = Model(cmp_new, new_, world_cmp, extra_tracked=m_old.tracked)
        m_old = Model(cmp_old, old, world, extra_tracked=m_new.tracked)
        try:
            hits = distinguish(m_old, m_new, collect_all=True, max_states=args.max_states, cuts=cuts)
        except GoetheError as e:
            return failed(res, e)
    res["behaviour"] = []
    for tr, a, b, r1, r2, o in sorted(hits, key=lambda h: len(h[0])):
        d = add(res, diag("behaviour-changed", new_at, trace=tr, trace_text=fmt_trace(tr)))
        res["behaviour"].append({"trace": trace_json(tr), "before": describe(m_old, a, r1, o),
                                 "after": describe(m_new, b, r2, o), "diagnostic": d})
    # 표의 글은 바뀌었는데 견준 범위에서 동작의 차이가 드러나지 않았다. 함수와 결정표처럼 참고로 알린다(결정 383). 판정은 그대로다
    rows = rewritten_rows(old, new_, (vocab, vocab_own)) if uncompared is None and not hits else ()
    rows = ", ".join(part("rules-changed", k, rows=", ".join("#" + i for i in ids)) for k, ids in zip(("now", "gone"), rows) if ids)
    res["rules_only"] = add(res, diag("rules-changed", dict(new_at, section=new_.table), form="table", table=new_.table,
                                      rows=rows, world=world.name)) if rows else None
    res["scope_edges"] = cuts[0]     # 범위의 끝에서 끊은 걸음(1단계의 사)
    if cuts[0]:
        add(res, diag("scope-edge-compare", {"file": rel(world_cmp.path), "role": "world"}, count=cuts[0],
                      what=part("scope-edge-compare", "diff")))
    # 어휘 파일이 같으면 '새 어휘로는' 이라 적지 않는다(표의 대상, 상태 필드, 부른 함수가 다른 것이다. C-66)
    form = {} if changes and changes[0]["code"] == "vocabulary-changed" else {"form": "statement"}
    if uncompared is not None:
        res["behaviour"] = None
        add(res, diag("behaviour-uncompared", new_at, world=rel(world.path), reason=uncompared, **form))
    subjects = subject_texts(vocab, vocab_own)
    res["guarantees"] = [add(res, d) for d in guarantee_changes(old, new_, new_at, subjects,
                                                                       (vocab, vocab_own)) + changes + called]
    # approved: 줄을 unapproved 로 되돌린 것(참고)은 진술을 고칠 때 늘 하는 일이므로 '달라짐'에 세지 않는다
    changed = bool(hits) or any(d["code"] != "approval-reset" for d in res["guarantees"])
    res["self_check"] = None
    # 이전 예시를 새 진술에서 다시 돌린 충돌. 자체 검사보다 먼저 셈하고 뒤에 적는다
    try:    # 이전 범위를 견주지 못했으면 새 진술의 범위에서 돌린다
        if uncompared is None:
            conflicts = replays(old, m_old, cmp_new, new_, world_cmp)
        else:
            conflicts = replays(old, Model(vocab, old, world), vocab_own, new_, world_new)
    except GoetheError as e:
        return failed(res, e)
    # 두 진술을 각자의 어휘와 범위로 검사한다. 같은 문제(같은 어휘 파일의 오류 따위)는 한 번만 둔다.
    # 이전 예시와 같은 새 예시는, 충돌로 적을 것만 여기서 다시 적지 않는다. 충돌은 판정 줄과 종료 코드에 들므로, 건너뛴 예시가 새 진술의
    # check 를 깨면 "동치"가 되지 않는다(PR #45 의 구멍 1). 충돌이 아니었으면 건너뛰지 않으므로 새 check 가 보는 어긋남은 어느 쪽으로든
    # 나온다(결정 484)
    # 어휘가 바뀌면 같은 글의 예시도 새 어휘로 다르게 읽힐 수 있으므로 건너뛰지 않는다(독립 검토가 찾은 것)
    skip = () if uncompared is not None or changes else {example_key(x) for x, _, _ in conflicts}
    try:
        found = self_check(vocab, old, world, args.max_states)
        found += self_check(vocab_own, new_, world_new, args.max_states, skip)
        if any(c["code"] == "world-changed" for c in changes):
            # 범위를 바꾼 새 진술은 이전 범위(동작을 견준 범위)에서도 탐색한다. 범위를 줄여 실패를 감추지 못하게 한다.
            # 예전 diff 가 새 진술을 이전 범위로 검사하던 보증을 그대로 둔다
            if read_old and uncompared is None:
                # 이전 진술만 바꾸는 필드를 이전 범위에 적지 않았으면(적지 않으면 0) 새 진술도 그 값을 읽는다(joined)
                m_cmp = Model(joined(vocab_own, vocab), new_, world_cmp)
                found += exploration_problems(m_cmp, explore(m_cmp, args.max_states))
            elif read_old and not world_cmp.orders:
                # 이전 범위에 새 표의 대상의 인스턴스가 하나도 없다. 돌 걸음이 없어 새 진술의 모든 행이 공허하다고 나오는데, 그것은
                # 새 진술의 문제가 아니라 탐색하지 못한 것이다(평가 반복 18바퀴의 오류 2, C-66)
                found.append(diag("old-world-unexplored", new_at, world=rel(world.path), reason=uncompared,
                                  subject=vocab_own.subject, form="none"))
            elif read_old:
                # 동작을 견주지 못했어도(생애 주기 대상의 인스턴스가 달라짐) 새 어휘로 읽은 이전 범위에서 탐색한다.
                # 이 범위는 diff 의 앞에서 검사하지 않았으므로, 탐색하지 못하면 멈추지 않고 탐색하지 못했다는 오류로 둔다
                # (셋째 검토가 찾은 것. 예전에는 여기서 종료 코드 2로 멈춰 나머지 보고가 없어졌다)
                try:
                    check_world_stocks(world_cmp, vocab_own, new_)
                    m_cmp = Model(joined(vocab_own, vocab), new_, world_cmp)      # 위와 같다(joined)
                    found += exploration_problems(m_cmp, explore(m_cmp, args.max_states))
                except GoetheError as e:
                    found.append(diag("old-world-unexplored", new_at, world=rel(world.path),
                                      reason=e.diagnostics[0].message))
            else:
                # 새 어휘로 이전 범위를 읽지 못하면 이전 범위에서 탐색할 수 없다. 예전에는 새 범위에서만 검사하고 지나가서,
                # 어휘와 범위를 함께 바꿔 실패를 감출 수 있었다(PR #45 의 구멍 3). 감췄는지 알 수 없으므로 실패로 둔다
                found.append(diag("old-world-unexplored", new_at, world=rel(world.path), reason=uncompared, **form))
    except GoetheError as e:
        return failed(res, e)
    probs, keys = [], set()
    for p in found:
        k = (p["code"], p["message"], p["location"]["file"], p["location"]["line"], p["who"])
        if k not in keys:
            keys.add(k)
            probs.append(add(res, p))
    res["self_check"] = probs
    res["conflicts"] = [add(res, conflict(ex, new_at, why, lost)) for ex, why, lost in conflicts]
    res["changed"] = changed
    # "약화"(문장 삭제, 요구 증거를 낮춤)도 실패로 끝낸다. 예전에는 자체 검사와 예시가 통과하면 0 이었다(C-20 비교, 발견 13)
    res["weakened"] = sorted({d["params"]["id"] for d in res["guarantees"] if d["label"] == "약화"})
    return finish(res, 1 if (probs or res["conflicts"] or res["weakened"]) else 0)


def print_diff(res):
    if "unit" in res:       # 함수와 결정표(2단계의 마)
        from .fn_diff import print_unit_diff
        return print_unit_diff(res)
    if "old" not in res:
        return
    print(f"의미 diff: {res['old']} → {res['new']}\n")
    print("동작의 차이")
    if "behaviour" not in res:
        return
    if res["behaviour"] is None:
        for d in res["diagnostics"]:
            if d["code"] == "behaviour-uncompared":
                print(f"  {d['label']}  {d['message']}")
    for x in res["behaviour"] or []:
        print(f"  시나리오: {fmt_trace(x['trace'])}")
        print(f"    이전: {x['before']}")
        print(f"    이후: {x['after']}")
    if res["behaviour"] == []:
        print("  없음. 이 범위에서 두 진술은 같은 동작을 허용합니다.")
    if res["rules_only"]:
        print(f"  {res['rules_only']['label']}  {res['rules_only']['message']}")
    for d in [d for d in res["diagnostics"] if d["code"] == "scope-edge-compare"]:
        print(f"  {d['label']}  {d['message']}")

    print("\n보증의 변화")
    for d in res["guarantees"]:
        print(f"  {d['label']}  {d['message']}")
    if not res["guarantees"]:
        print("  없음")

    hint = "각자의 어휘와 범위로"
    if any(d["code"] == "world-changed" for d in res["guarantees"]) and \
            not any(p["code"] == "old-world-unexplored" for p in res["self_check"] or []):
        hint += ". 범위가 바뀌어 새 진술은 이전 범위에서도 탐색함"
    print(f"\n두 진술의 자체 검사 ({hint})")
    if res["self_check"] is None:
        return
    for p in res["self_check"]:     # 줄머리의 파일:줄이 어느 진술의 문제인지 알려 준다
        if p["who"] is None:
            print(f"  {p['label']}  {place(p)}{p['message']}")
        else:
            print(f"  {p['label']}  {place(p)}[{p['who']}] {p['message']}"
                  + (f"   시나리오: {fmt_trace(p['trace'])}" if p["trace"] else ""))
    if not res["self_check"]:
        print("  통과")

    print("\n사람이 이전에 답한 예시와의 충돌")
    for d in res["conflicts"]:
        print(f"  {d['label']}  {d['message']}")
    if not res["conflicts"]:
        print("  없음")
    if "changed" not in res:    # 예시를 돌리다 멈춘 실행(failed): 판정 줄 없이 오류만 남긴다
        return

    print(f"\n판정: {verdict(res)}" + (" (사람의 재승인이 필요합니다)" if res["changed"] else ""))


def verdict(res):
    """판정 줄의 글. 아래 차례로 보아 처음 맞는 것 하나다. "동치"는 종료 코드가 0이고 달라진 것이 없을 때뿐이다."""
    if res.get("weakened"):
        return f"보증이 약해졌습니다 ({', '.join(res['weakened'])})"
    if res["changed"]:
        return "동작 또는 보증이 달라졌습니다"
    if res["self_check"]:      # 어느 한쪽이라도 check 를 통과하지 못하면 "동치"라고 하지 않는다(발견 13)
        return "check 를 통과하지 못한 진술이 있어 동치를 판정하지 않습니다 (위의 자체 검사)"
    if res["conflicts"]:       # 예전에는 충돌이 있어도 "동치"를 찍고 종료 코드 1로 끝났다(PR #45 의 구멍 1)
        ids = sorted({d["params"]["id"] for d in res["conflicts"]})
        return f"사람이 이전에 답한 예시와 충돌해 동치를 판정하지 않습니다 ({', '.join(ids)})"
    return "동치"
