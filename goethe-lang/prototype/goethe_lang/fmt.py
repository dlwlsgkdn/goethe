# -*- coding: utf-8 -*-
"""사건, 시나리오, 한 걸음의 결과(model.Res)를 사람이 읽는 글로 바꾼다.

여러 명령의 출력이 같은 꼴을 쓰도록 한곳에 둔다.
"""
import json

from .ir import NV
from .model import placed
from .registry import part


class Thing(str):
    """구현(Python 클래스)이 돌려준, JSON 으로 옮기지 못하는 객체(결정 499). 글은 함수의 결과처럼 '<repr> (수나 글이 아닌 객체)' 라 진술의 어떤 이름과도 같지
    않다."""

    def __new__(cls, shown):
        return super().__new__(cls, part("test-mismatch", "object", text=shown))

    def __repr__(self):     # 상태의 사전을 적은 글에서 따옴표가 글로 돌려준 것처럼 보이지 않게
        return str(self)


def fmt_ev(e):
    """시나리오의 한 걸음. 받은 사건의 값이 있으면 'Insert(m1, coin: 500)' 이다(C-37 라)."""
    args = getattr(e, "args", ())
    if not args and len(e) > 2 and isinstance(e[2], dict):     # --json 의 꼴(ir.trace_json)
        args = tuple(e[2].items())
    return f"{e[0]}({', '.join([str(e[1])] + [f'{n}: {v}' for n, v in args])})"


def json_text(x):
    """로그나 구현이 준 값 x 를 글에 적을 JSON. 너무 깊이 겹쳐 글로 옮기지 못하면 줄임표다(C-63. 예전에는 RecursionError)."""
    if isinstance(x, Thing):
        return str(x)
    try:
        return json.dumps(x, ensure_ascii=False)
    except (RecursionError, ValueError, TypeError):
        return "…"


def fmt_em(t):
    return f"{t[0]}({', '.join(str(x) for x in t[1:])})"


def fmt_ems(em):
    return ", ".join(sorted(fmt_em(x) for x in em)) or "nothing"


def fmt_trace(tr):
    return " → ".join(fmt_ev(e) for e in tr) if tr else "(시작 상태)"


KEEPS = ("transition", "ignored", "impossible")     # 깨진 가정이 있어도 표대로 처리한 걸음의 끝


def broken_names(m, info):
    """걸음이 깬 문장들의 글: 가정은 '가정 A1', 타이머는 '타이머 T1' 이다(결정 434, 436). info 는 번호를 쉼표로 이은 것(model._step)이다."""
    timers = {t["id"] for t in m.f.timers}
    ids = info.split(", ")
    kinds = (("가정", [i for i in ids if i not in timers]), ("타이머", [i for i in ids if i in timers]))
    return ", ".join(f"{word} {', '.join(xs)}" for word, xs in kinds if xs)


def alert_owner(m, broken):
    """if broken 의 경보가 누구의 것인지의 글: '가정의', '타이머의', 둘이 함께면 broken_names 의 꼴을 따라 '가정 A1, 타이머 T1 의' 다
    (결정 441). broken 은 깨진 문장들(Model.broken)이고, 경보가 없는 문장은 빼고 센다."""
    ids = [c["id"] for c in broken if c["broken_emits"]]
    timers = {t["id"] for t in m.f.timers}
    if len({i in timers for i in ids}) == 2:
        return f"{broken_names(m, ', '.join(ids))} 의"
    return "타이머의" if ids and ids[0] in timers else "가정의"


def fmt_named(m, em):
    """fmt_ems 의 꼴에 엔티티 인자의 이름을 붙인 글: Did(c1, line: {size: Large, need: 2}, shelf: s, k: 1). 대상은 전처럼 이름 없이 맨 앞이고, 이름을
    붙일 수 없는 사건(if broken 의 경보처럼 대상만 낸 것)은 전처럼 적는다."""
    def one(x):
        ents = tuple(y for y in x[2:] if not isinstance(y, NV))
        names = placed(m.vocab, m.world, x[0], ents)
        if not names:
            return fmt_em(x)
        args = {}
        for name, v in names:       # 목록의 항목의 자리는 line.size 처럼 적혀 있다(model.sent_places)
            p, dot, field = name.partition(".")
            args.setdefault(p, []).append(f"{field}: {v}" if dot else f"{v}")
        items = {n.partition(".")[0] for n, _ in names if "." in n}
        return fmt_em(x[:2] + tuple(f"{p}: " + ("{" + ", ".join(vs) + "}" if p in items else vs[0]) for p, vs in args.items())
                      + tuple(y for y in x[2:] if isinstance(y, NV)))
    return ", ".join(sorted(map(one, em))) or "nothing"


def describe_pair(one, two):
    """diff 의 한 차이의 두 줄. one 과 two 는 describe 의 인자 (모델, 앞 상태, 걸음, 인스턴스)다. 두 글이 같으면 내보낸 사건의 인자에 이름을 붙여
    무엇이 갈렸는지 보인다. diff 는 인자를 이름으로 견주므로(결정 483) 이름만 바뀌면 값의 글은 같다(평가 반복 54바퀴의 54-2)."""
    texts = describe(*one), describe(*two)
    return texts if texts[0] != texts[1] else (describe(*one, named=True), describe(*two, named=True))


def describe(m, pre, r, o, also=(), alert=True, named=False):
    """걸음 하나의 글. also 는 이 걸음이 바꾸지 않았어도 함께 보일 대상의 필드다(questions 의 does 변이, 결정 172). alert 가
    거짓이면 넘긴 칸의 경보를 적지 않는다(test 는 그 뒤에 경보를 따로 적는다. impl.compare_all 의 fail). named 이면 내보낸 사건의 인자에
    이름을 붙인다(describe_pair)."""
    def sent(em):
        return fmt_named(m, em) if named else fmt_ems(em)
    if r.kind == "broken":
        return f"{broken_names(m, r.info)} 위반으로 처리: 사건을 버리고 emits {sent(r.em)}"
    # 가정이 깨졌지만 drop 이 없어 표대로 처리한 걸음은 info 에 그 가정이 있다(C-20 비교, 발견 12). info 가 다른 것을 담는 걸음(행이
    # 없는 칸, 넘긴 칸 따위)은 이 글을 쓰지 않는다
    kept = f", {broken_names(m, r.info)} 위반이지만 사건을 버리지 않음" if r.info and r.kind in KEEPS else ""
    table = getattr(m.f, "table", "lifecycle")
    if r.kind == "ignored":
        return f"무시{(' (emits ' + sent(r.em) + ')') if r.em else ''}  ({table} #{r.row}{kept})"
    t = getattr(m, "by_id", {}).get(r.row) if r.kind == "transition" else None
    if t is not None and t.form == 2:
        # 새 꼴의 행(C-37 라): does 가 바꾼 필드마다 이전 값 → 새 값. 내보낸 사건의 어휘 효과가 대상 자신의 필드를 바꾸면
        # 그 필드도 적는다(독립 검토. 8절의 "바뀐 필드마다"). reactions 표에는 상태가 없다
        me = m.ref(o)
        parts = [] if table == "reactions" else [f"{m.ostate(pre, o)} → {m.ostate(r.st, o)}"]
        fields = [u.field for u in t.updates if u.via is None] + list(also)
        fields += [u.field for u in t.updates if u.via is not None and u.entity == m.subject
                   and m.field(pre, me, u.field) != m.field(r.st, me, u.field)]
        parts += [f"{f} {m.field(pre, me, f)} → {m.field(r.st, me, f)}" for f in dict.fromkeys(fields)]
        # 내보낸 사건의 어휘 효과가 다른 개체의 필드를 바꾸면 그것도 적는다. 예전에는 적지 않아, 효과의 양만 다른 두 진술의
        # diff 가 같은 글의 이전·이후 두 줄을 보였다(평가 반복 3바퀴의 오류 8, 1단계의 사)
        parts += [f"{i}.{f} {a} → {b}" for (k, i, f), a, b in zip(getattr(m, "dyn", ()), pre[1], r.st[1])
                  if a != b and (k, i) != (m.subject, o)]
        parts.append(f"emits {sent(r.em)}")
        return f"{o}: {', '.join(parts)}  ({table} #{r.row}{kept})"
    if r.kind == "transition":
        return (f"{o}: {m.ostate(pre, o)} → {m.ostate(r.st, o)}, emits {sent(r.em)}"
                f"  ({table} #{r.row}{kept})")
    # drop 없는 가정이 깨진 사건이 전이가 아닌 칸에 닿으면 상태는 그대로이고 if broken 의 경보만 낸다(model._step). 두 진술이 경보만
    # 다를 때 같은 두 줄이 되지 않게 적는다(평가 반복 18바퀴의 오류 7, C-66)
    alerts = f", emits {sent(r.em)}" if r.em and alert else ""
    if r.kind == "handled":
        return f"{r.info} 기능이 처리{alerts}  ({table} #{r.row})"
    if r.kind == "impossible" and r.em:     # drop 없는 가정이 깨진 사건이 닿았다: 상태는 그대로이고 경보만 낸다(C-63)
        return f"{o}: 상태와 필드는 그대로, emits {sent(r.em)}  ({table} #{r.row}, 일어날 수 없다고 진술한 칸{kept})"
    if r.kind == "impossible":
        return f"일어날 수 없다고 진술한 칸  ({table} #{r.row})"
    if r.kind == "wd":
        return f"값이 정해지지 않음: {r.info}{alerts}"     # "정의"는 어휘의 define 에만 쓴다(평가 반복 2바퀴의 오류 9)
    # 표가 정하지 않는 걸음. diff 는 check 를 통과하지 못한 진술도 돌리므로 여기에 온다. 예전에는 내부의 이름 no-row 와
    # guard-error 를 그대로 적었다(평가 반복 18바퀴의 오류 7, C-66). reactions 표에는 상태가 없다
    state, event = r.info if r.kind == "no-row" else (m.ostate(pre, o), None)
    where = "" if table == "reactions" else f"상태 {state} 에서 "
    if r.kind == "no-row":
        return f"{o}: {where}사건 {event} 에 맞는 행이 없음{alerts}"
    if r.kind == "guard-error":
        rows = f" ({table} " + ", ".join(f"#{i}" for i in r.info) + ")" if r.info else ""
        return f"{o}: {where}조건이 정확히 하나만 성립해야 하는데 {len(r.info)}개가 성립{rows}{alerts}"
    raise ValueError(r.kind)


# 진술이 구현의 동작을 정하지 않아 견주지 않는 걸음의 갈래(model.Res 의 kind)와 사람용 출력의 글
SKIPPED = {"handled": "handled by 칸", "impossible": "impossible 행", "no-row": "행이 없는 칸",
           "guard-error": "조건이 정확히 하나만 성립하지 않는 칸", "wd": "값이 정해지지 않는 자리"}


def skipped_line(kind, counts, ids=()):
    """갈래 kind 의 칸에 닿아 견주지 않은 걸음의 줄. test 와 monitor(결정 461)가 같은 말을 쓴다. counts 는 저마다 센 수의 글이다.
    unreceived 와 unemitted 는 monitor 만의 것으로, 이 기능이 받지 않는 사건 뒤의 출력(결정 467)과 이 기능의 emitted 에 없는 출력(결정 473)이다.
    opaque 도 monitor 만의 것이고, 진술이 따로 요구한 것보다 더 나온 opaque 가정 ids 의 if broken 의 경보다(결정 474)."""
    if kind == "opaque":
        return (f"  견주지 않음: opaque 가정({', '.join(ids)})이 깨졌는지는 기계가 알 수 없으므로, 그 if broken 의 경보는 "
                f"진술이 따로 요구한 만큼만 견줍니다({counts})")
    if kind == "unemitted":
        return f"  견주지 않음: 이 기능의 emitted 에 없는 사건은 다른 기능의 출력으로 봅니다({counts})"
    if kind == "unreceived":
        return f"  견주지 않음: 이 기능이 받지 않는 사건 뒤의 출력은 이 진술이 정하지 않습니다({counts})"
    return f"  견주지 않음: {SKIPPED[kind]}에 닿은 걸음은 이 진술이 구현의 동작을 정하지 않습니다({counts})"
