# -*- coding: utf-8 -*-
"""진술의 실행 의미: 식의 평가(ev)와, 상태 하나에 사건 하나를 넣은 결과(Model.step).

상태는 (생애 주기 대상의 인스턴스마다의 상태, 사건의 효과가 바꾸는 필드의 값, 추적하는 사건의 횟수)의 튜플이다.
주문 접수라면 (주문마다의 상태, 재고마다의 예약 수, 사건의 횟수)다.
탐색, 구현 대조, 변이, diff, 감시가 모두 이 모델 위에서 돈다.
걸음은 표면의 행이 아니라 그것을 펼친 핵심 꼴(core.expand 의 전이와 끝)을 읽는다(C-37 가, 결정 115).
"""
import copy
from collections import namedtuple
from fractions import Fraction

from itertools import product
from operator import itemgetter

from .core import EACH, expand, impossible_pair
from .errors import GoetheError, WDViolation
from .ir import ITEM, NV, NumType, walk
from .numeric import ROUND, based, is_member, members_text, show
from .reading import Reader, absent_error, sort_of
from .registry import part
from .syntax import closed_field, declared_whole, rel


# ───────────────────────── 식의 평가 ─────────────────────────

def ev(e, env, v):
    k = e[0]
    if k == "num":
        return e[1]
    if k == "var":
        n = e[1]
        if n in env:
            return env[n]
        if n in v.m.oidx:
            return v.m.ref(n)
        if n in v.m.enums or n in v.m.inames:
            return n
        if n in ("yes", "no") and v.m.vocab.grammar == 2:    # 새 꼴의 예·아니오 값의 이름(C-42, 결정 161)
            return n
        raise GoetheError("unknown-name", name=n)
    if k == "field":
        base = ev(e[1], env, v)
        try:
            return v.m.field(v.st, base, e[2])
        except GoetheError as err:
            if e[1][0] == "field" and isinstance(base, str):    # booking.room.taken: 다른 엔티티를 가리키는 필드의 값은 이름
                kind = v.m.through(ev(e[1][1], env, v), e[1][2])
                if kind is not None:
                    try:
                        return v.m.field(v.st, v.m.find(kind, base, e[1], env, v, e[1]), e[2])
                    except GoetheError as inner:
                        raise v.m.misread(inner, e, env) from None
            raise v.m.misread(err, e, env) from None
    if k == "bin":
        a, b = ev(e[2], env, v), ev(e[3], env, v)
        try:
            if e[1] == "+":
                return a + b
            if a - b < 0 and v.m.vocab.grammar == 1:   # 새 꼴의 중간값에는 한계가 없다(결정 110)
                raise WDViolation("subtraction", a=a, b=b)
            return a - b
        except TypeError:
            raise mismatch(e[1], a, b) from None
    if k in NEW_NODES:
        return ev_new(e, env, v)
    if k == "cmp":
        a, b = ev(e[2], env, v), ev(e[3], env, v)
        op = e[1]
        if based(e[2])[0] == "call" and isinstance(a, bool) and b in ("yes", "no"):
            a = "yes" if a else "no"    # 결과 타입이 yes or no 인 부름의 equals yes, equals no(결정 260의 1). 근거를 붙인 부름도 같다(C-78)
        if op == "equals":
            return same(a, b)
        if op == "is not":        # 새 꼴의 비교(C-37 나)
            return not same(a, b)
        try:
            return {"at least": a >= b, "at most": a <= b, "more than": a > b, "less than": a < b}[op]
        except TypeError:
            raise mismatch(op, a, b) from None
    if k == "oneof":
        return ev(e[1], env, v) in e[2]
    if k == "not":
        return not ev(e[1], env, v)
    if k == "and":
        return ev(e[1], env, v) and ev(e[2], env, v)
    if k == "or":       # either A or B(2단계의 라). and 처럼 앞쪽이 참이면 뒤쪽을 평가하지 않는다
        return ev(e[1], env, v) or ev(e[2], env, v)
    # C-05(design.md §6, 결정 62). whenever 는 and 처럼 앞쪽이 거짓이면 뒤쪽을 평가하지 않는다.
    if k == "implies":
        return not ev(e[1], env, v) or bool(ev(e[2], env, v))
    if k == "iff":
        return bool(ev(e[1], env, v)) == bool(ev(e[2], env, v))
    if k == "between":
        x, lo, hi = ev(e[1], env, v), ev(e[2], env, v), ev(e[3], env, v)
        try:
            return (lo <= x if e[4] else lo < x) and (x <= hi if e[5] else x < hi)
        except TypeError:
            raise mismatch("between", x, lo, hi) from None
    if k in ("forall", "forsome"):
        got = of_each(v.m.coll(v.st, e[2], env, v), lambda x: ev(e[3], {**env, e[1]: x}, v))
        return all(got) if k == "forall" else any(got)
    if k == "count":
        x = ev(e[2], env, v)
        return v.m.count(v.st, e[1], x[1] if isinstance(x, tuple) else x)
    if k == "sum":
        def term(x):
            env2 = {**env, e[2]: x}
            return ev(e[1], env2, v) if e[4] is None or ev(e[4], env2, v) else 0
        total = 0
        for x in of_each(v.m.coll(v.st, e[3], env, v), term):
            try:
                total += x
            except TypeError:
                raise mismatch("sum of", total, x) from None
        return total
    if k == "lookup":
        key = ev(e[2], env, v)
        try:
            return v.m.find(e[1], key, e[2], env, v)
        except GoetheError as err:
            raise v.m.misread(err, e, env) from None
    if k == "call":
        d = v.m.vocab.defines.get(e[1])
        if d is None:
            # 같은 폴더의 함수(C-54 가). 상태를 읽지 않으므로 입력만 넘긴다. 어휘의 정의 안(calling 이 빈 것이 아님)과
            # 사건의 효과 안(in_effect)에서는 찾지 않는다. 어휘의 글은 함수를 부르지 못한다(function.define_calls)
            vocab_text = v.m.calling or getattr(v.m, "in_effect", False)
            fn = None if vocab_text else (getattr(v.m.vocab, "functions", None) or {}).get(e[1])
            if fn is not None:
                args = [yes_no(ev(a, env, v)) for a in e[2]]
                out = fn["function"].call(args)
                if getattr(v.m, "citing", None):
                    v.m.cite(fn["function"], args, out)
                return out
            raise GoetheError("unknown-define", name=e[1])
        args = [ev(a, env, v) for a in e[2]]
        # 참조 필드의 값(다른 엔티티의 인스턴스 이름)을 엔티티를 받는 매개변수에 바로 넘기면 그 인스턴스로 읽는다
        # (cheap(room: booking.room). PR #205 의 남은 질문 6, 사용자가 2026-12-22 에 정함. 결정 262 와 같은 뜻으로, 읽는
        # 자리에서 '<엔티티> of <경로>' 와 같다). 예전에는 읽을 때 받고 평가에서 정의의 본문이 알 수 없는 필드로 멈췄다.
        # 결정 262 처럼 어휘의 정의의 본문(calling)과 갱신의 대상(in_target)에서는 지금처럼 둔다
        if v.m.vocab.grammar == 2 and not v.m.calling and not getattr(v.m, "in_target", False):
            pts = d.get("ptypes") or {}
            try:
                args = [v.m.find(pts[p], x, a, env, v, a) if a[0] == "field" and isinstance(x, str) and pts.get(p) in v.m.vocab.entities
                        else x for p, a, x in zip(d["params"], e[2], args)]
            except GoetheError as err:
                raise v.m.misread(err, e, env) from None
        # 같은 인자로 부르는 중인 정의를 다시 부르면 값이 정해지지 않는다(C-42, 평가 반복 2바퀴의 오류 5). 새 꼴은 읽을 때
        # define-cycle 로 막는다(C-37 다). 옛 꼴은 읽을 때 막지 않고(쓰지 않는 정의의 판정을 바꾸지 않게) 부를 때 알린다.
        # 예전에는 RecursionError 로 멈췄다
        key, calling = (e[1], tuple(args)), v.m.calling
        if key in calling:
            path = [n for n, _ in calling[calling.index(key):]] + [e[1]]
            raise v.m.place(GoetheError("define-cycle", name=e[1], path=" → ".join(path)), v.m.define_at(d))
        calling.append(key)
        lost = None
        try:
            out = ev(d["expr"], dict(zip(d["params"], args)), v)
        except GoetheError as err:
            lost = err
        finally:
            calling.pop()
        if lost is not None:    # 정의의 본문에서 난 오류는 어휘의 그 정의에 자리를 둔다(발견 13). 이름을 넘긴 탓이면 넘긴 곳이다(결정 411)
            raise v.m.misnamed(lost, e, env) or v.m.place(lost, v.m.define_at(d))
        check_stored(d, e[1], out)
        return out
    raise GoetheError("bad-node", node=k)


def of_each(items, value):
    """모음의 원소마다의 값의 목록. 답이 먼저 정해져도 원소를 모두 계산하고, 값이 정해지지 않는 원소가 하나라도 있으면 그 오류가 난다(결정 419, C-77).
    예전의 for some 과 for every 는 답이 정해지는 원소에서 멈춰, 범위에 적은 줄의 차례가 판정을 갈랐다. 읽지 못하는 원소(종료 코드 2)는 값이
    정해지지 않는 원소(1)보다 먼저 알린다. 그것도 차례가 가르지 않는다."""
    got, lost = [], []
    for x in items:
        try:
            got.append(value(x))
        except (WDViolation, GoetheError) as err:
            lost.append(err)
    if lost:
        raise next((err for err in lost if not isinstance(err, WDViolation)), lost[0])
    return got


def same(a, b):
    """equals 의 같음. 인스턴스는 (엔티티, 이름)의 짝(표의 대상의 인스턴스 이름, 묶은 변수, '<엔티티> of')이거나 이름의
    글(대상이 아닌 인스턴스 이름, 다른 엔티티의 필드, id)이다. 한쪽만 짝이면 이름끼리 견준다. 모든 인스턴스에서 id 는
    그 이름이다(guide-ai.md 5절). 예전에는 짝과 글을 그대로 견주어 c1.id equals c1 이 늘 거짓이었다."""
    if isinstance(a, tuple) and len(a) == 2 and isinstance(b, str):
        return a[1] == b
    if isinstance(b, tuple) and len(b) == 2 and isinstance(a, str):
        return b[1] == a
    return a == b


def mismatch(op, *values):
    """값의 셈에서 난 TypeError 를 오류 한 줄로 바꾼다(C-42, 평가 반복 2바퀴의 오류 2). 옛 꼴의 식은 종류를 미리 보지
    않아(새 꼴은 numeric.Units 가 미리 봄) 수와 글, 수와 목록의 항목을 견주면 탐색 중에 TypeError 가 났다.
    옛 꼴의 식에 타입 규칙을 새로 두지 않고, 셈하지 못한 그 자리만 알린다."""
    return GoetheError("value-kind", op=op, values=", ".join(show_value(x) for x in values))


def show_value(x):
    """진단에 싣는 값의 글. 수는 그대로, 개체는 '<엔티티> <이름>', 목록의 항목은 '<주인> 의 <필드> 의 n번째 항목'."""
    if isinstance(x, bool):
        return "yes" if x else "no"
    if isinstance(x, tuple) and x and x[0] == ITEM:
        if isinstance(x[3], tuple):     # 로그가 실은 항목(monitor.Apart)
            return "로그의 항목 " + ", ".join(map(str, x[3]))
        return f"{show_value(x[1])} 의 {x[2]} 의 {x[3] + 1}번째 항목"
    if isinstance(x, tuple) and len(x) == 2:
        return f"{x[0]} {x[1]}"
    return str(x)


# 새 꼴(grammar: 2)의 산술(C-37 나). 나눗셈은 정확한 분수로 셈한 뒤 방향대로 단위의 배수로 맞춘다(10절).
#   down 은 바닥, up 은 천장, toward zero 는 0 쪽, half up 은 반이면 0에서 먼 쪽(−2.5 → −3, 2.5 → 3. Java BigDecimal 과
#   Python decimal 의 HALF_UP), half even 은 반이면 짝수 쪽이다(결정 148의 1).
#   나머지는 나누는 수의 부호와 상관없이 0 이상이다(Lean 의 Int 나머지 Int.emod 와 같다).
#   방향마다의 맞춤(ROUND)은 numeric 에 있다. 구간 산술(numeric.interval)도 같은 방향으로 끝점을 맞춘다(평가 반복 4바퀴의 오류 2).
NEW_NODES = {"times", "div", "rem", "larger", "smaller", "as", "since"}


def ev_new(e, env, v):
    k = e[0]
    if k == "since":       # 단위와 근거는 값을 바꾸지 않는다
        citing, grounds = getattr(v.m, "citing", None), getattr(v.m, "grounds", None)
        if citing is not None:      # 인용을 적어 두는 식: 그 안에서 부른 단위를 적어 둔다(Model.cite)
            citing.append(e[2])
        try:
            got = ev(e[1], env, v)
        finally:
            if citing is not None:
                citing.pop()
        if grounds is not None:     # 감사의 탐색: 근거를 단 이 값을 셈했다(결정 462)
            grounds.add(id(e))
        return got
    if k == "as":
        return ev(e[1], env, v)
    a, b = ev(e[1], env, v), ev(e[2], env, v)
    if k == "times":
        return a * b
    if k == "larger":
        return max(a, b)
    if k == "smaller":
        return min(a, b)
    if b == 0:
        raise WDViolation("zero", a=a)
    if k == "rem":
        return a % abs(b)
    n = e[4]
    return ROUND[e[3]](Fraction(a, b) / n) * n


def check_stored(d, name, value):
    """새 꼴의 정의의 결과는 담는 자리라 결과 타입의 한계 안이어야 한다(결정 109). 옛 꼴의 정의는 bounds 가 없다."""
    ty = d.get("bounds")
    if ty is not None and not ty.lo <= value <= ty.hi:
        raise WDViolation("limit", what=f"정의 {name}", value=value, type=ty.name, lo=ty.lo, hi=ty.hi)
    stored_member(ty, f"정의 {name}", value)


def yes_no(value):
    """예·아니오를 내는 부름(결정 401, 406, 414)의 값은 참과 거짓이라, 필드와 사건과 함수의 입력에 담는 yes 와 no 로 맞춘 값. 그 밖의 값은
    그대로다."""
    return ("yes" if value else "no") if isinstance(value, bool) else value


def stored_member(ty, what, value):
    """새 꼴의 담는 자리의 값은 한계 안일 뿐 아니라 그 타입의 값(step 의 눈금, one of)이다(결정 173)."""
    if ty is not None and isinstance(value, int) and not is_member(ty, value):
        raise WDViolation("member", what=what, value=value, type=ty.name, allowed=members_text(ty))


# ───────────────────────── 모델 ─────────────────────────

def cites_call(e):
    """식 e 의 since 가 자기가 감싼 식이 부르는 단위의 명제를 근거로 드는가(Half(n: box.n) since Half.I1)."""
    return any(n[0] == "since" and {ref.partition(".")[0] for ref in n[2] if "." in ref} & {x[1] for x in walk(n[1]) if x[0] == "call"}
               for n in walk(e))


def raised_caps(constraints):
    """가정과 타이머들 constraints 가 CAP 보다 큰 수로 제약하는 사건마다의 상한 {사건: 적힌 수 가운데 가장 큰 것}. 문장이
    'at most <n> in total' 을 판정하려면 그 사건들을 n 까지 세면 된다. only after 뒤의 사건은 한 번 일어났는지만 보므로 뺀다.
    MOST 를 넘는 수는 닫힘 검사의 오류다(assumption-over-cap). 탐색은 그 사건도 MOST 까지만 센다. 식의 count of 가 읽는 값은
    이 상한과 무관하게 CAP 에서 멈춘다(Model.count)."""
    out = {}
    for c in constraints:
        if c["max"] > Model.CAP:
            for e in c["events"]:
                out[e] = max(out.get(e, 0), min(c["max"], Model.MOST))
    return out


Res = namedtuple("Res", "st em row kind info")


def valued(feat):
    """표가 받는 사건의 값을 읽거나 내보내는 사건에 값을 싣는 기능(라의 values-not-yet 이 거절하던 기능). 이런 기능만 새
    꼴(기록 형식 2판의 로그, 값을 주고받는 구현 접점)으로 대조하고, 그 밖의 기능은 예전 꼴 그대로라 판정이 바뀌지 않는다
    (C-37 마)."""
    reads = any(names for names in (getattr(feat, "reads", {}) or {}).values())
    sends = any(s.get("values") for r in getattr(feat, "rows", []) for s in r.get("sends", []))
    return reads or sends


def item_entities(vocab):
    """목록 필드의 항목 엔티티들(per line 사건의 항목). 범위에서 이름이 없어(A x 3) 기록 형식 2판의 args 에는 항목의
    필드를 이름으로 가진 사전으로 싣는다(1단계의 사)."""
    out = set()
    for ent in (getattr(vocab, "entities", None) or {}).values():
        lst = ent.list_field()
        if lst:
            out.add(ent.spec(lst)[1])
    return out


def sent_places(vocab, evn):
    """내보낸 사건 evn 의 인스턴스 자리 뒤에 오는 엔티티 인자들의 이름. 선언의 차례이고, 구현이 돌려주는 차례다. 목록의 항목은 필드마다 한 자리라
    line.item 처럼 적는다(shown_arg). 대상은 늘 인스턴스 자리에 있으므로(결정 482, 485) 넣지 않는다. 그 엔티티가 목록의 항목이기도 해도 같다."""
    items, out = item_entities(vocab), []
    for p in (vocab.events.get(evn) or {}).get("params", ()):
        ent = vocab.names.lookups.get(p)
        if ent == vocab.subject:
            continue
        if ent in items:
            out += [f"{p}.{f}" for f, _ in vocab.entities[ent].fields]
        else:
            out.append(p)
    return out


def in_type(vocab, ty, x):
    """값 x 가 타입 ty 의 값인가(수는 정수이고 한계·step·one of 안, 열거·예아니오는 그 이름, 이름 타입은 글)."""
    t = vocab.types.get(ty)
    if isinstance(t, NumType):
        return isinstance(x, int) and not isinstance(x, bool) and is_member(t, x)
    dom = declared_whole(ty, vocab)
    return isinstance(x, str) and (dom is None or x in dom)


def in_field(vocab, ent, field, x):
    """값 x 가 엔티티 ent 의 필드의 타입의 값인가. 타입이 값을 정하지 않는 필드(이름, 다른 엔티티)는 참이다."""
    ty, closed = vocab.field_types.get((ent, field)), closed_field(vocab, ent, field)
    return in_type(vocab, ty, x) if ty is not None else closed is None or x in closed[1]


def placed(vocab, world, evn, got):
    """내보낸 사건 evn 의 인스턴스 자리 뒤의 엔티티 값들 got 에 자리의 이름(sent_places)을 붙인 [(이름, 값), …]. 맞게 나눌 수 없으면 None 이다.
    목록의 항목이기도 한 엔티티의 인자는 인스턴스의 이름 하나이거나 항목의 필드마다 하나다(shown_arg. 결정 488). 필드의 값은 그 타입의 값이어야 한다(결정 491)."""
    items = item_entities(vocab)
    params = [(p, vocab.names.lookups.get(p)) for p in (vocab.events.get(evn) or {}).get("params", ())]
    params = [(p, e) for p, e in params if e != vocab.subject]
    for forms in product(*[(True, False) if e in items else (False,) for _, e in params]):
        out, k = [], 0
        for (p, e), item in zip(params, forms):
            fields = [(f"{p}.{f}", f, sp[0]) for f, sp in vocab.entities[e].fields] if item else [(p, None, None)]
            part_ = got[k:k + len(fields)]
            k += len(fields)
            if len(part_) < len(fields):
                break
            if item and not all((isinstance(x, int) and not isinstance(x, bool) if kind == "num" else isinstance(x, str)) and in_field(vocab, e, f, x)
                                for (_, f, kind), x in zip(fields, part_)):
                break
            if not item and not (isinstance(part_[0], str) and part_[0] in world.ents.get(e, {})):
                break
            out += [(nm, x) for (nm, *_), x in zip(fields, part_)]
        else:
            if k == len(got):
                return out
    return None


class View:
    def __init__(self, model, st):
        self.m, self.st = model, st


def unwritten(vocab, world):
    """진술과 범위에 적지 않아도 정해지는 것 둘(결정 337, C-64). expand 와 audit 가 한 번씩 적는다. 판정에는 쓰지 않는다.
    {"changes": [(changes) 필드. 행의 does 에도 내보낸 사건의 효과에도 적지 않으면 그대로다(Model._step)],
     "zero": [{"field", "instances"}. 범위에 적지 않아 0 에서 시작하는 필드와 그런 개체(Model.initial)]}. (changes) 필드가 없으면 None.
    수 필드 가운데 적지 않아도 되는 것은 바뀌는 필드뿐이다(그 밖의 수 필드를 빼면 syntax.check_world 가 오류로 알린다). 생애 주기의 상태 필드는
    next 칸이 바꾸므로 (changes) 라고 적었어도 넣지 않는다."""
    changes = [f"{e.name}.{f}" for e in vocab.entities.values() for f, _ in e.fields
               if (e.name, f) in vocab.changes and (e.name, f) != (vocab.subject, vocab.state_field)]
    if not changes:
        return None
    zero = []
    for k, f in vocab.dynamic:
        ents = world.ents.get(k, {})
        bare = [i for i, rec in ents.items() if f not in rec["fields"]]
        if bare:
            zero.append({"field": f"{k}.{f}", "instances": bare, "every": len(bare) == len(ents)})
    return {"changes": changes, "zero": zero}


def unwritten_lines(got):
    """unwritten 의 두 줄(expand 와 audit 의 사람용 출력). 어느 개체는 적고 어느 개체는 적지 않은 필드는 적지 않은 개체를 댄다."""
    zero = ", ".join(z["field"] if z["every"] else f"{z['field']}({', '.join(z['instances'])})" for z in got["zero"])
    return ["행의 does 에도 내보낸 사건의 효과에도 적지 않은 (changes) 필드는 그대로입니다",
            f"범위에 적지 않아 0 에서 시작하는 필드: {zero or '없음'}"]


class Model:
    CAP = 3  # 사건 횟수는 여기서 포화시킨다. 탐색을 유한하게 유지하기 위한 프로토타입의 제한.
    MOST = 100  # 가정과 타이머의 at most 에 적어 탐색이 끝까지 셀 수 있는 가장 큰 수(결정 334, C-63)

    def __init__(self, vocab, feat, world, extra_tracked=(), memo=None):
        """memo 를 주면 조건, 불변식, 기한의 참거짓을 그 사전에 모아 같은 memo 를 받은 모델끼리 나눠 쓴다.
        questions 가 변이마다 거의 같은 상태를 다시 탐색하므로 준다(C-20 비교). 열쇠에 어휘, 추적하는 사건,
        식의 글이 들어가므로 뜻이 같은 식만 나눈다."""
        self.vocab, self.f, self.world, self.enums = vocab, feat, world, vocab.enums
        self.memo, self._ekeys, self._elem, self._cidx = memo, {}, {}, {}
        # memo 를 받지 않은 모델이 자기 식의 참거짓을 모으는 곳(C-62). None 이면 모으지 않는다
        self.own_memo, self._reads = {}, {}
        # 상태 밖에서 센 받은 사건: {(사건, 인스턴스): 횟수}. 모니터가 handled by 칸으로 간 받은 사건을 여기에 센다. 그 칸은
        # 상태를 그대로 두지만(결정 188의 3) 가정의 판정은 그 사건도 받은 것으로 센다(평가 반복 10바퀴의 오류 2, C-52).
        # 둘 다 비었으면 예전과 같다. 식의 count of 는 상태의 횟수만 읽으므로 이것을 보지 않는다
        self.handed = {}
        # 모니터가 그 칸이나 받지 않는 사건(결정 467) 뒤의 견주지 않은 출력을 센 것. 가정과 타이머의 only after 뒤의 사건이 일어났는지만 본다(결정 463, C-95). at most 는
        # 받은 사건을 세므로 보지 않는다. 같은 이름의 사건을 받기도 하는 기능이 있어 handed 와 따로 둔다
        self.handed_sent = {}
        self.calling = []       # 부르는 중인 (정의, 인자)들. 자기를 다시 부르는 정의를 알린다(ev 의 call)
        self.in_effect = False  # 어휘의 사건의 효과를 셈하는 중. 그 안에서는 함수를 찾지 않는다(ev 의 call, C-54 가)
        self.in_target = False  # 효과의 대상(갱신의 대상)을 찾는 중. 경로를 잇지 않는다(through, 결정 262 의 2)
        self.subject, self.state_field, self.subj_var = vocab.subject, vocab.state_field, vocab.subject_var
        self.order_ids = list(world.orders)          # 생애 주기 대상의 인스턴스 (주문 접수라면 주문)
        self.oidx = {o: i for i, o in enumerate(self.order_ids)}
        self.inames = {i for recs in world.ents.values() for i in recs}   # 범위의 모든 인스턴스 이름
        subj = vocab.entities[self.subject]
        self.list_field = subj.list_field()
        self.item_fields = self.elem_fields(self.subject, self.list_field) if self.list_field else []
        self.core = expand(feat, vocab)     # 판정은 이 펼친 꼴 위에서 한다. 만든 뒤에는 feat.rows 를 읽지 않는다
        self.per_line = {e.event for t in self.core.transitions for e in t.emits if e.foreach is not None}
        # 사건의 효과가 바꾸는 필드의 칸. 주문 접수라면 재고마다의 reserved 다.
        self.dyn = [(k, i, f) for k, f in vocab.dynamic for i in world.ents.get(k, {})]
        self.didx = {d: j for j, d in enumerate(self.dyn)}
        # 범위의 bound 줄이 줄인 위 한계 {칸: 한계}(결정 109). 넘는 갱신은 탐색이 범위의 끝으로 끊는다(결정 138, C-37 다)
        bounds = getattr(world, "bounds", {})
        self.bounds = {j: bounds[(k, f)] for j, (k, i, f) in enumerate(self.dyn) if (k, f) in bounds}
        self.constraints = [a["constraint"] for a in feat.assumptions if a["constraint"]] + feat.timers
        tracked = set(extra_tracked)
        for c in self.constraints:
            tracked.update(c["events"])
            tracked.add(c["after"])
        exprs = [i["expr"] for i in feat.invariants] + [w["expr"] for w in feat.within]
        exprs += [e["expect"] for e in feat.examples] + table_exprs(self.core)
        for e in exprs:
            tracked.update(n[1] for n in walk(e) if n[0] == "count")
        tracked.update(w["event"] for w in feat.within)
        self.tracked = sorted(tracked)
        self.memo_key = (id(vocab), id(world), tuple(self.tracked))
        self.step_key = self.memo_key + (repr(self.constraints),)
        self._cellkeys = {}
        self.cidx = {(e, o): i for i, (e, o) in
                     enumerate((e, o) for e in self.tracked for o in self.order_ids)}
        # 가정과 타이머가 'at most <n> in total' 로 제약하는 사건은 n 까지 센다(17-2 의 답 (가), 결정 334, C-63). 예전에는 그
        # 사건도 CAP 에서 멈춰, n 이 4 이상이면 탐색이 그 문장을 지켜진 것으로 보고 다 쓴 뒤의 걸음도 넣곤 했다. n 까지 센
        # 수는 그 문장의 판정(constraint_ok)만 쓴다. 식이 읽는 횟수는 모두 CAP 에서 멈춘다(count). 한쪽만 n 까지 읽으면 늘 같은
        # 두 횟수를 견준 참인 문장이 깨진다(C-63 의 독립 검토)
        self.raised = raised_caps(self.constraints)
        # at most 는 이 기능이 받은 사건만 센다(결정 463의 2, 489). 이 기능이 내보내기도 하는 사건은 횟수에 내보낸 것도 들어 있으므로, 받은 것만 세는 칸을 그 뒤에 더
        # 둔다. 예전에는 그 횟수를 그대로 읽어, 스스로 내보낸 것 때문에 가정이 깨졌다고 했다(평가 반복 51바퀴의 51-2). 그런 사건이 없으면 상태는 전과 같다.
        # 그 사건의 n 까지의 셈은 이 칸이 맡고, 식과 only after 가 읽는 횟수는 여느 사건처럼 CAP 에서 멈춘다
        sent = {e.event for t in self.core.transitions for e in t.emits} | {a for c in self.constraints for a in c["broken_emits"]}
        both = sorted({e for c in self.constraints for e in c["events"]} & sent)
        self.ridx = {(e, o): i for i, (e, o) in enumerate(((e, o) for e in both for o in self.order_ids), len(self.cidx))}
        self.step_key += (tuple(both),)     # 변이마다 내보내는 사건이 달라 칸의 뜻이 다를 수 있다
        self.caps = [max(self.CAP, 0 if (e, o) in self.ridx else self.raised.get(e, 0)) for e, o in self.cidx]    # 칸(cidx)마다의 상한
        self.caps += [max(self.CAP, self.raised.get(e, 0)) for e, _ in self.ridx]
        # n 까지 세거나(raised) 받은 것만 따로 세어(both) 문장의 판정에만 쓰고 식은 읽지 않는 사건. CAP 을 넘어도 멈춘 수를 읽는 확인이 없으니 포화로 알리지
        # 않는다. only after 는 한 번 있었는지만 본다
        self.unread = (set(self.raised) | set(both)) - {n[1] for e in exprs for n in walk(e) if n[0] == "count"}
        # 사건마다 그 사건을 제약하는 가정과 타이머 모두(적힌 순서). 예전에는 마지막 하나만 남겨
        # 앞의 것이 말없이 빠졌다(PR #45 의 '검사기에서 찾은 것' 4번). 모두 함께 적용한다.
        self.constraints_for = {}
        for c in self.constraints:
            for e in c["events"]:
                if c not in self.constraints_for.setdefault(e, []):
                    self.constraints_for[e].append(c)
        self.last_saturated = []   # 마지막 step 에서 상한 CAP 에 이른 뒤에도 일어난 사건들(포화). 탐색이 보고한다
        self.last_cited = []       # 마지막 step 의 행이 다른 단위의 명제를 근거로 든 부름들(cite)
        # 인용을 적어 두는 식(행의 when, does, emits 와 cites 가 보는 문장)을 셈하는 동안 그 값을 감싼 since 의 근거들. 그 밖에는 None
        self.citing = self.citing_row = None
        # 셈한 since 노드의 id 들. 감사(evidence.reliance)만 집합을 둔다. 탐색이 한 번도 셈하지 않은 근거를 "확인"이라 적지 않기 위해서다(결정 462)
        self.grounds = None
        # 인용한 부름이 든 when 칸들과 불변식·기한들. 거의 모든 진술에서 비어 있어 탐색이 느려지지 않는다(결정 407)
        self.citing_guards = {id(t.cond.guard) for t in self.core.transitions
                              if t.kind == "transition" and t.cond.guard is not None and cites_call(t.cond.guard)}
        self.citing_statements = [(k, x) for k, xs in (("always", feat.invariants), ("within", feat.within)) for x in xs
                                  if cites_call(x["expr"])]
        self.where = expr_places(feat)
        # 받는 사건마다 표가 읽는 값의 이름(C-37 라, table.check_rows). 탐색은 이 값만 열린 값마다 가른다
        self.reads = dict(getattr(feat, "reads", {}) or {})
        self.valued = valued(feat)
        self.by_id = {t.id: t for t in self.core.transitions}

    def inputs(self, evn, extra=()):
        """받는 사건 evn 이 싣는 값 가운데 표가 읽는 값(과 extra 의 이름)의 조합마다 ((이름, 값), …). 값은 범위의
        values 줄이 열거나(결정 108) 선언된 전체다(결정 150). 읽는 값이 없으면 [()] 하나이고 걸음은 지금과 같다."""
        names = set(self.reads.get(evn, ())) | set(extra)
        if not names:
            return [()]
        decl = {d["name"]: d["type"] for d in self.vocab.events.get(evn, {}).get("values", [])}
        names = [n for n in decl if n in names]       # 선언의 차례
        doms = [[(n, x) for x in self.domain(decl[n])] for n in names]
        return [tuple(c) for c in product(*doms)]

    def domain(self, ty):
        """받는 사건의 값의 타입 ty 가 여는 값들: 범위의 values 줄(결정 108)이나 선언된 전체(결정 150). 없으면 빈 목록."""
        dom = getattr(self.world, "values", {}).get(ty)
        if dom is None:
            dom = declared_whole(ty, self.vocab) or []
        return list(dom)

    def declared(self, evn):
        """사건 evn 이 싣는 값의 선언들([{"name", "type", …}], 선언의 차례). 새 꼴의 어휘에 선언된 사건만 값을 싣는다."""
        if self.vocab.grammar != 2:
            return []
        return list((self.vocab.events.get(evn) or {}).get("values", []))

    def elem_fields(self, kind, list_field):
        """목록 필드의 항목 엔티티의 필드 이름들(선언 순서)."""
        key = (kind, list_field)
        got = self._elem.get(key)
        if got is None:
            got = self._elem[key] = [nm for nm, _ in
                                     self.vocab.entities[self.vocab.entities[kind].spec(list_field)[1]].fields]
        return got

    def ref(self, o):
        """생애 주기 대상의 인스턴스 o 를 가리키는 값."""
        return (self.subject, o)

    def beyond(self, st):
        """상태 st 의 수 필드가 범위의 bound 를 넘는가(범위의 끝, 결정 138). bound 가 없으면 늘 False 다."""
        return bool(self.bounds) and any(st[1][j] > n for j, n in self.bounds.items())

    def initial(self):
        return (tuple(self.vocab.states[0] for _ in self.order_ids),
                tuple(self.world.ents[k][i]["fields"].get(f, 0) for k, i, f in self.dyn),
                tuple(0 for _ in self.caps))

    def ostate(self, st, o):
        return st[0][self.oidx[o]]

    def count_index(self, evn, o):
        i = self.cidx.get((evn, o))
        if i is None:
            raise GoetheError("untracked-count", event=evn)
        return i

    def count(self, st, evn, o):
        """식의 count of 가 읽는 횟수. 가정이나 타이머를 판정하려고 더 센 사건(raised)도 CAP 까지만 읽는다."""
        return min(self.CAP, st[2][self.count_index(evn, o)])

    def uncapped(self):
        """횟수를 상한(CAP) 없이 세는 사본. 예시의 걸음(explore.run_example)과 포화된 위반의 다시 걷기(saturated_reads)가
        쓴다. 원래 모델과 그 memo 는 건드리지 않는다(memo 의 열쇠에는 상한이 없어 나눠 쓰면 걸음이 섞인다)."""
        real = copy.copy(self)
        real.CAP, real.memo, real.last_saturated = float("inf"), None, []
        real.caps = [real.CAP] * len(self.caps)
        real.own_memo = None    # 횟수가 끝없이 늘어 같은 열쇠가 드물다. 긴 로그를 걷는 monitor 가 결과를 쌓지 않는다
        real.handed, real.handed_sent = dict(self.handed), dict(self.handed_sent)   # 상태 밖의 셈은 사본마다 따로 둔다(오류 2, C-52)
        return real

    def observe(self, st):
        """관찰 가능한 상태: ({인스턴스: 상태}, {"<엔티티>.<필드>": {인스턴스: 값}})."""
        dyn = {f"{k}.{f}": {} for k, f in self.vocab.dynamic}
        for (k, i, f), val in zip(self.dyn, st[1]):
            dyn[f"{k}.{f}"][i] = val
        return ({o: self.ostate(st, o) for o in self.order_ids}, dyn)

    def lookup(self, kind, name):
        """'<엔티티> of <이름>': 그 이름의 인스턴스."""
        if name not in self.world.ents.get(kind, {}):
            raise GoetheError("unknown-instance", kind=kind, name=name)
        return (kind, name)

    def find(self, kind, name, path, env, v, said=None):
        """식 path 의 값 name 으로 찾은 '<kind> of <path>'. said 는 '<kind> of' 없이 참조 필드로 찾은 식이다. 범위의 필드에 적힌 이름이 범위에 없으면 범위의 그 줄을 가리키는 오류다(결정 416)."""
        if path[0] == "field" and isinstance(name, str) and name not in self.world.ents.get(kind, {}):
            own = ev(path[1], env, v)
            if isinstance(own, str) and path[1][0] == "field":      # 한 겹을 지나 읽은 필드(box.shelf.sku)
                own = (self.through(ev(path[1][1], env, v), path[1][2]), own)
            if isinstance(own, tuple) and own[0] == ITEM and isinstance(own[3], tuple):     # 로그가 실은 항목은 범위에 적힌 줄이 없다
                return self.lookup(kind, name)
            at = own[1] if isinstance(own, tuple) and own[0] == ITEM else own       # 항목은 그 항목이 적힌 개체의 줄이다
            holder = self.vocab.entities[at[0]].spec(own[2])[1] if at is not own else own[0] if isinstance(own, tuple) else None
            sp = self.vocab.entities[holder].spec(path[2]) if holder in self.vocab.entities else None
            if sp is not None and (sp[0] == "name" or sp[:2] == ("ref", kind)):
                raise absent_error(self.world, self.subject, (*at, name), kind, said or ("lookup", kind, path))
        return self.lookup(kind, name)

    def field(self, st, val, name):
        if isinstance(val, tuple) and val[0] == ITEM:
            owner = val[1]
            fields = self.elem_fields(owner[0], val[2])
            if name in fields:      # 순번의 자리에 필드 값들이 바로 있으면 로그가 실은 항목이다(monitor.Apart, 결정 465)
                got = val[3] if isinstance(val[3], tuple) else self.world.ents[owner[0]][owner[1]]["items"][val[3]]
                return got[fields.index(name)]
        elif isinstance(val, tuple):
            kind, iid = val
            if kind == self.subject and name == self.state_field:
                return self.ostate(st, iid)
            j = self.didx.get((kind, iid, name))
            if j is not None:
                return st[1][j]
            rec = self.world.ents[kind][iid]
            sp = self.vocab.entities[kind].spec(name)
            if sp is not None and sp[0] == "list":
                return [(ITEM, val, name, i) for i in range(len(rec["items"]))]
            if name in rec["fields"]:
                return rec["fields"][name]
            if (sp is not None and sp[0] == "name") or (sp is None and name == "id"):
                return iid   # 이름 타입의 필드(Stock 의 sku)를 범위 파일에 적지 않으면 인스턴스의 이름이다
        raise GoetheError("unknown-field", name=name)

    def ref_kind(self, owner, name):
        """owner(개체의 짝이나 목록의 항목)의 필드 name 이 다른 엔티티를 가리키면 그 엔티티, 아니면 None."""
        if isinstance(owner, tuple) and owner[0] == ITEM:
            kind = self.vocab.entities[owner[1][0]].spec(owner[2])[1]
        elif isinstance(owner, tuple):
            kind = owner[0]
        else:
            return None
        sp = self.vocab.entities[kind].spec(name) if kind in self.vocab.entities else None
        return sp[1] if sp is not None and sp[0] == "ref" else None

    def through(self, owner, name):
        """<경로>.<필드> 의 경로(<주인>.<참조 필드 name>)를 한 겹 이어 읽으면 그 값이 가리키는 엔티티, 잇지 않으면 None(결정 262). 2단계의
        라부터 읽는 자리에서 한 겹을 읽는다(booking.room.taken). 가장 좁게 두었다(결정 262 의 2): 주인 자신이 다른 엔티티의 이름인 두
        겹(booking.room.wing.open), 갱신의 대상(효과의 대상, in_target), 어휘의 정의의 본문(calling 이 빈 것이 아님. 정의는 인자로 받은
        개체의 필드만 읽음, 결정 103)은 지금처럼 unknown-field(꼴 path)다. examples 의 expect 는 읽을 때 example-expect 로
        막는다(numeric.expect_names). 가리키는 인스턴스가 범위에 없으면(목록의 항목의 참조는 범위를 읽을 때 보지 않음) unknown-instance 다."""
        return None if self.in_target or self.calling or self.vocab.grammar != 2 else self.ref_kind(owner, name)

    def reread(self, e, env):
        """식 e 를 읽을 때의 검사로 읽어 본 것(reading.Reader.read). 탐색이 멈춘 식의 글을 그 검사와 같게 짓는 데만 쓴다."""
        place = "define" if self.calling else "target" if self.in_target else "effect" if self.in_effect else "feature"
        return Reader(self.vocab, self.world).read(e, {n: sort_of(x, self.vocab, self.world) for n, x in env.items()}, place)

    def misread(self, err, e, env):
        """식 e 를 읽지 못해 난 err 대신 낼 오류. 읽을 때의 검사가 같은 식에 내는 것이다(글을 짓는 곳이 하나다. 결정 411). 그 검사가 읽는
        식이면(값에 따라 멈춘 것) err 그대로다."""
        got = self.reread(e, env)
        return got[0].error if got else err

    def misnamed(self, err, e, env):
        """정의를 부른 e 의 본문에서 난 err 가, 개체를 받는 매개변수에 이름을 넘긴 탓이면 그 오류(자리는 넘긴 곳), 아니면 None."""
        if err.diagnostics[0].at.get("file") is not None:       # 더 안쪽의 정의의 잘못으로 이미 정해졌다
            return None
        return next((x.error for x in self.reread(e, env) if x.kind in ("argument", "param")), None)

    def coll(self, st, c, env, v):
        if c[0] == "ents":
            if c[2] is not None and c[1] != self.subject:
                raise GoetheError("bad-collection", entity=c[1])
            if c[1] == self.subject:
                return [self.ref(o) for o in self.order_ids if c[2] is None or self.ostate(st, o) in c[2]]
            return [(c[1], i) for i in self.world.ents.get(c[1], {})]
        if c[0] == "listof":
            return [ln for x in self.coll(st, c[2], env, v) for ln in self.items_of(self.field(st, x, c[1]), c[1], x)]
        try:
            got = ev(c[1], env, v)
        except GoetheError as err:
            # 모음의 자리에 쓴 모르는 이름에는 모음 이름의 규칙을 붙인다(C-48, 평가 반복 7바퀴의 오류 6). 판정은 그대로다
            if c[1][0] == "var" and err.code == "unknown-name" and err.diagnostics[0].params.get("name") == c[1][1]:
                raise GoetheError("unknown-name", name=c[1][1], form="collection") from None
            raise
        return self.items_of(got, c[1])

    def items_of(self, got, what, owner=None):
        """sum of, for every, for some 이 도는 값 got(평가 반복 3바퀴의 멈춤 가). 예전에 TypeError 로 멈추던 값(수,
        예·아니오 따위 돌 수 없는 값)만 not-collection 오류 한 줄이고, 그 밖(목록, 글자를 도는 글, 개체의 짝)은 예전처럼
        그대로 돈다. 판정을 바꾸지 않으려 꼴을 가리지 않는다(결정 140. diff 는 옛 꼴의 예시를 새 꼴의 모형에서도 돌린다).
        새 꼴은 모음이 아닌 줄 아는 것을 읽을 때 막는다(numeric.Units.collection). what 은 돈 식(owner 가 있으면 그 개체의
        목록 필드 이름)이고, 오류의 글은 오류일 때만 짓는다(탐색이 자주 지나는 길이라 맞는 값에는 글을 짓지 않는다)."""
        if isinstance(got, (list, tuple)):
            return got
        try:
            iter(got)
        except TypeError:
            text = show(what) if owner is None else "%s.%s" % (show_value(owner), what)
            raise GoetheError("not-collection", text=text, value=show_value(got)) from None
        return got

    def place(self, err, at):
        """평가 중에 난 오류 err 에 자리 at 을 붙인다. 안쪽(어휘의 정의)에서 이미 파일을 붙였으면 그대로 둔다."""
        if at and all(d.at.get("file") is None for d in err.diagnostics):
            err.locate(**at)
        return err

    def truth(self, expr, var, o, st, args=()):
        """식 expr 의 참거짓. var 가 있으면 그 이름에 인스턴스 o 를 둔다. args 는 받은 사건이 싣는 값((이름, 값), …)이다.
        WDViolation 은 그대로 낸다. 식을 평가하다 난 오류(알 수 없는 이름 따위)에는 그 식이 적힌 자리를 붙인다(발견 13)."""
        try:
            return self._truth(expr, var, o, st, args)
        except GoetheError as err:
            raise self.place(err, self.where.get(id(expr)))

    def _truth(self, expr, var, o, st, args=()):
        env = dict(args)
        if var:
            env[var] = self.ref(o)
        memo = self.own_memo if self.memo is None else self.memo
        if memo is None or self.citing is not None:     # 인용을 적어 두려면 모아 둔 참거짓을 꺼내지 않고 셈한다(guarded)
            return bool(ev(expr, env, View(self, st)))
        got = self._ekeys.get(id(expr))
        if got is None:     # 식을 함께 들고 있어 그 id 가 다른 식에 다시 쓰이지 않는다
            got = self._ekeys[id(expr)] = (repr(expr), self.reader(expr), expr)
        key = (self.memo_key, got[0], var, o, got[1](st), args)
        r = memo.get(key)
        if r is None:
            try:
                r = bool(ev(expr, env, View(self, st)))
            except WDViolation as w:
                r = w
            memo[key] = r
        if isinstance(r, WDViolation):
            raise r.with_traceback(None)
        return r

    def reader(self, expr):
        """상태에서 식 expr 의 값을 정하는 부분만 뽑는 함수(C-62). 그 부분이 같은 두 상태에서 식의 값은 같으므로, 모은 참거짓의
        열쇠에 상태 전체 대신 쓴다. 상태를 읽지 않는 식(범위에 적힌 목록만 보는 불변식 따위)은 한 번만 셈한다."""
        reads = state_reads(expr, self.vocab, self.state_field)
        if reads is None:       # 모르는 노드가 든 식: 상태 전체
            return lambda st: st
        state, fields, events = reads
        picks = []
        for k, idx, size in ((0, range(len(self.order_ids)) if state else (), len(self.order_ids)),
                             (1, [j for j, d in enumerate(self.dyn) if d[2] in fields], len(self.dyn)),
                             (2, [i for (e, _), i in self.cidx.items() if e in events], len(self.caps))):
            if len(idx):        # 다 읽으면 그 칸을 그대로 쓴다. 자리가 하나면 itemgetter 는 튜플 없이 그 값을 준다
                picks.append((k, None if len(idx) == size else itemgetter(*idx)))
        if not picks:
            return lambda st: None
        if len(picks) == 1:
            k, pick = picks[0]
            return itemgetter(k) if pick is None else (lambda st: pick(st[k]))
        return lambda st: tuple([st[k] if pick is None else pick(st[k]) for k, pick in picks])

    def define_at(self, d):
        """어휘의 정의 d 의 자리."""
        return {"file": rel(self.vocab.path) if self.vocab.path else None, "role": "vocabulary", "line": d.get("line")}

    def defined(self, name, d, ent, st, v):
        """정의 name 을 ent 에 대해 평가해 본다(뺄셈이 음수가 되면 WDViolation). memo 가 있으면 나눠 쓴다.
        평가 오류(알 수 없는 필드 따위)에는 그 정의의 자리를 붙인다(발견 13)."""
        try:
            return self._defined(name, d, ent, st, v)
        except GoetheError as err:
            raise self.place(err, self.define_at(d))

    def _defined(self, name, d, ent, st, v):
        if self.vocab.grammar == 2 and len(d["params"]) > 1:   # 새 꼴의 매개변수 여럿: ent 는 개체의 짝(explore.define_args)
            env = dict(zip(d["params"], ent))
        else:
            env = {d["params"][0]: ent} if d["params"] else {}
        memo = self.own_memo if self.memo is None else self.memo
        if memo is None:
            check_stored(d, name, ev(d["expr"], env, v))
            return
        read = self._reads.get(name)
        if read is None:
            read = self._reads[name] = self.reader(d["expr"])
        key = ("wd", self.memo_key, name, ent, read(st))
        r = memo.get(key, False)
        if r is False:
            try:
                check_stored(d, name, ev(d["expr"], env, v))
                r = None
            except WDViolation as w:
                r = w
            memo[key] = r
        if r is not None:
            raise r.with_traceback(None)

    def entities_for(self, param, kind=None):
        """매개변수 param 에 올 수 있는 범위의 개체들. kind 는 정의가 적은 매개변수의 엔티티다(C-37 다의 ptypes).
        주지 않으면 지금처럼 대상의 변수이거나 이름이 엔티티의 소문자 이름일 때 그 엔티티다."""
        if kind is not None:
            return [(kind, i) for i in self.world.ents.get(kind, {})]
        if param == self.subj_var:
            return [self.ref(o) for o in self.order_ids]
        kind = self.vocab.names.lookups.get(param)
        return [(kind, i) for i in self.world.ents.get(kind, {})] if kind else []

    def constraint_ok(self, st, c, o):
        key = (c["id"], o)
        idx = self._cidx.get(key)
        if idx is None:   # 가정이 세는 사건들의 칸. 처음 한 번만 찾는다(추적하지 않는 사건이면 count 가 오류를 낸다). at most 는 받은 것만 센 칸이 있으면 그것을 본다
            idx = self._cidx[key] = (self.count_index(c["after"], o),
                                     [self.ridx[e, o] if (e, o) in self.ridx else self.count_index(e, o) for e in c["events"]])
        counts = st[2]
        if self.handed or self.handed_sent:     # 모니터가 상태 밖에서 센 handled by 칸의 받은 사건과 견주지 않은 출력을 더한다(오류 2, C-52. 결정 463, 467)
            h = self.handed
            return (counts[idx[0]] + h.get((c["after"], o), 0) + self.handed_sent.get((c["after"], o), 0) >= 1
                    and sum(counts[i] for i in idx[1]) + sum(h.get((e, o), 0) for e in c["events"]) < c["max"])
        return counts[idx[0]] >= 1 and sum(counts[i] for i in idx[1]) < c["max"]

    def broken(self, st, evn, o):
        """st 에서 사건 evn(인스턴스 o)이 깨는 가정과 타이머들(적힌 순서). 비었으면 가정 아래에서 일어날 수 있는 사건이다."""
        return [c for c in self.constraints_for.get(evn, ()) if not self.constraint_ok(st, c, o)]

    def allowed(self, st, evn, o):
        return not self.broken(st, evn, o)

    def step(self, st, evn, o, constraints=True, args=()):
        """st 에 사건 evn(인스턴스 o)을 넣은 결과. constraints 가 거짓이면 가정과 타이머를 보지 않는다.
        args 는 받은 사건이 싣는 값 가운데 표가 읽는 것((이름, 값), …, inputs 의 한 조합)이다.

        memo 가 있으면 결과를 (어휘, 가정과 타이머, 그 칸의 행들, 상태, 사건) 의 열쇠로 나눠 쓴다(C-20 비교).
        잘 정의되지 않은 걸음(WDViolation)과 검사기 오류는 모으지 않고 그대로 낸다."""
        if self.memo is None:
            return self._step(st, evn, o, constraints, args)
        cell = (st[0][self.oidx[o]], evn)
        ck = self._cellkeys.get(cell)
        if ck is None:
            ck = self._cellkeys[cell] = repr([step_key(x) for x in self.core.cells.get(cell, [])])
        key = ("step", self.step_key, ck, st, evn, o, constraints, args)
        hit = self.memo.get(key)
        if hit is not None:
            self.last_saturated, self.last_cited = list(hit[1]), list(hit[2])
            return hit[0]
        r = self._step(st, evn, o, constraints, args)
        self.memo[key] = (r, tuple(self.last_saturated), tuple(self.last_cited))
        return r

    def _step(self, st, evn, o, constraints=True, args=()):
        os_, rs, cs = list(st[0]), list(st[1]), list(st[2])
        self.last_saturated, self.last_cited = [], []

        def bump(e, who=None):
            i = self.cidx.get((e, o if who is None else who))
            if i is not None:
                if cs[i] >= self.CAP:
                    self.last_saturated.append(e)
                cs[i] = min(self.caps[i], cs[i] + 1)

        def took():     # 이 기능이 받은 사건. 내보내기도 하는 사건이면 받은 것만 세는 칸에도 센다
            bump(evn)
            i = self.ridx.get((evn, o))
            if i is not None:
                cs[i] = min(self.caps[i], cs[i] + 1)

        bad = self.broken(st, evn, o) if constraints else []
        if bad:
            # 깨진 문장마다의 동작을 모은다. 내보낼 사건은 문장들이 그 사건을 내보내는 횟수 가운데 가장 큰 만큼이다
            # (둘 다 emit Alert 이면 Alert 하나). 적힌 순서와 무관하고, 문장 하나만 깨지면 예전과 같다. 한 사건에 걸린
            # 문장들의 drop 은 모두 같다(다르면 읽을 때 broken-conflict 오류다. if broken 이 없는 문장은 닫힘 검사가 짚는다)
            most = {}
            for c in bad:
                for a in c["broken_emits"]:
                    most[a] = max(most.get(a, 0), c["broken_emits"].count(a))
            em = [(a, o) for a in most for _ in range(most[a])]
            info = ", ".join(c["id"] for c in bad)
            r = Res(st, [], None, "broken", info)
            if not any(c.get("drop", True) for c in bad):
                # drop 이 없으면 깨진 사건도 표대로 처리하고, if broken 의 사건을 함께 내보낸다(C-20 비교, 발견 12). 표를 먼저
                # 걷고 경보는 나중에 센다. 행의 식이 읽는 횟수는 다른 값처럼 사건이 오기 전의 값이다(17-1 의 답 (가), 결정 333,
                # C-63). 예전에는 경보를 먼저 세어, 그 걸음의 when 칸이 count of 로 읽는 횟수에 그 걸음의 경보가 들어갔다
                r = self.step(st, evn, o, constraints=False, args=args)
            cs[:] = r.st[2]
            for a, _ in em:
                bump(a)
            r = r._replace(st=(r.st[0], r.st[1], tuple(cs)))
            if r.kind == "broken":
                return r._replace(em=em)
            if r.kind in ("transition", "ignored"):
                return Res(r.st, em + r.em, r.row, r.kind, info)
            # 표가 전이가 아닌 칸(impossible 행, handled by 행, 행이 없는 칸 따위)에 닿아도 if broken 의 사건은 내보낸다.
            # 예전에는 그 사건을 잊어 모니터가 진술이 요구한 경보를 '진술에 없는 출력'으로 짚었다(평가 반복 10바퀴의 오류 3,
            # C-52). 칸의 갈래와 상태는 그대로다. impossible 행이면 info 에 깨진 가정을 둔다(걸음의 글, fmt.describe)
            return Res(r.st, em + r.em, r.row, r.kind, info if r.kind == "impossible" else r.info)
        cur = os_[self.oidx[o]]
        entries = self.core.cells.get((cur, evn), [])
        if not entries:
            return Res(st, [], None, "no-row", (cur, evn))
        special = [x for x in entries if x.kind != "transition"]
        rest = impossible_pair(entries)     # 조건 행과 짝인 impossible 행(결정 263): 조건이 하나도 성립하지 않을 때 닿는다
        if special and rest is None:
            x = special[0]
            if x.kind == "ignored":     # 갱신 묶음과 내보냄 목록이 비고 상태가 그대로인 전이
                took()
                return Res((st[0], st[1], tuple(cs)), [], x.id, "ignored", None)
            return Res(st, [], x.id, x.kind, x.handler)
        me = self.ref(o)
        def mine(t):    # 새 꼴의 행은 on 칸의 사건 모두가 같은 이름과 같은 타입으로 싣는 값만 묶는다(결정 113, t.binds).
            # 일부 사건만 싣는 이름은 그 행에서 맨 이름(열거 값 따위)이다. binds 는 표를 읽을 때 정하므로 questions 의
            # 변이가 행의 칸 하나를 떼어 on 칸이 줄어도 남은 칸의 묶음은 그대로다. 6칸 행은 받은 값을 읽지 않는다
            if t.form != 2:
                return args
            return tuple(x for x in args if x[0] in t.binds)
        hit = [t for t in entries if t.kind == "transition" and (t.cond.guard is None or self.guarded(t, o, st, mine(t)))]
        if not hit and rest is not None:
            return Res(st, [], rest.id, rest.kind, rest.handler)
        if len(hit) != 1:
            return Res(st, [], None, "guard-error", [t.id for t in hit])
        t = hit[0]
        v, env = View(self, st), dict(mine(t), **{self.subj_var: me})
        took()
        os_[self.oidx[o]] = t.next
        if t.form == 2:
            self.citing, self.citing_row = [], t
            try:
                return self.step_new(t, st, os_, rs, cs, o, env, v, bump)
            finally:
                self.citing = None
        # 내보냄 목록을 차례대로 펼치고, 내보낸 사건마다 그 사건이 낳은 갱신(어휘의 효과)을 같은 환경에서 셈한다.
        # 갱신 묶음의 값은 모두 이전 상태(v)로 셈하고 같은 칸에 닿는 양은 더한다. 지금 문법의 '0 아래로 내려가지
        # 않음'은 지금처럼 더하는 차례마다 본다(결정 140: 단계 안에서는 옛 문법의 판정을 바꾸지 않는다)
        em, limits = [], {}
        for j, e in enumerate(t.emits):
            if e.foreach is not None and e.foreach[1] is None:
                raise GoetheError("per-line-list", {"file": rel(self.f.path) if self.f.path else None, "role": "feature",
                                                    "section": "lifecycle", "row": t.id, "line": t.line},
                                 rid=t.id, entity=self.subject)
            lines = self.field(st, me, e.foreach[1]) if e.foreach is not None else [None]
            effects = [u for u in t.updates if u.via == j]
            for ln in lines:
                env2 = dict(env)
                for p, src in e.args:
                    env2[p] = ln if src is EACH else ev(src, env2, v)
                em.append((e.event, o) + tuple(ev(x, env2, v) for _, x in e.values))
                bump(e.event)
                for u in effects:
                    i, target, amount = self.effect(u, env2, v)
                    rs[i] += amount
                    ty = self.vocab.types.get(self.vocab.field_types.get((u.entity, u.field)))
                    if ty is not None:   # 새 꼴: 갱신 묶음의 새 값을 본다. 더하는 중간값에는 한계가 없다(결정 109, 110, 135)
                        limits.setdefault(i, (f"{u.entity}({target}).{u.field}", ty))
                    elif rs[i] < 0:
                        raise WDViolation("field", kind=u.entity, id=target, field=u.field)
        self.settle(rs, limits)
        return Res((tuple(os_), tuple(rs), tuple(cs)), em, t.id, "transition", None)

    def guarded(self, t, o, st, args):
        """행 t 의 when 이 성립하는가. 그 식이 다른 단위의 명제를 인용한 부름을 담으면 does 와 emits 처럼 그 부름을 last_cited 에
        적는다(결정 407, C-74)."""
        if id(t.cond.guard) not in self.citing_guards:
            return self.truth(t.cond.guard, self.subj_var, o, st, args)
        self.citing, self.citing_row = [], t
        try:
            return self.truth(t.cond.guard, self.subj_var, o, st, args)
        finally:
            self.citing = None

    def cites(self, expr, var, o, st):
        """표 밖의 식(불변식, 기한, 예시의 expect)을 상태 st 에서 셈할 때 다른 단위의 명제를 근거로 든 부름들 [(근거, 단위, 인자,
        결과)](결정 407, C-74). 셈하다 멈추면 그때까지의 것이다. 그 멈춤과 식의 참거짓은 truth 가 본다."""
        kept, self.last_cited, self.citing, self.citing_row = self.last_cited, [], [], None
        try:
            ev(expr, {var: self.ref(o)} if var else {}, View(self, st))
        except (WDViolation, GoetheError):
            pass
        finally:
            got, self.last_cited, self.citing = self.last_cited, kept, None
        return [x[1:] for x in got]

    def cite(self, g, args, out):
        """인용을 적어 두는 식(citing)의 since 안에서 부른 함수나 결정표 g 가 인자 args 에 out 을 냈다. 그 since 가 g 의 명제를 근거로
        들었으면(since Discount.I1) 근거마다 last_cited 에 더한다. 그 명제가 참인지는 탐색이 본다(explore, fn_cited.claimed.
        결정 313 의 2, C-60)."""
        for refs in self.citing:
            for ref in refs:
                if ref.partition(".")[0] == g.name and ref != g.name:
                    self.last_cited.append((self.citing_row, ref, g, tuple(args), out))

    def step_new(self, t, st, os_, rs, cs, o, env, v, bump):
        """새 꼴의 행(C-37 라)의 걸음. 한 행의 식은 모두 이전 상태(v)를 읽는다(8절). does 의 becomes 는 새 값을 두고,
        increases by 와 decreases by 는 이전 값에 더하고 빼며, for every 는 모음의 원소마다의 양을 더한다(결정 114).
        내보낸 사건마다 그 사건의 효과를 같은 환경에서 셈한다. 바뀐 칸과 내보낸 사건의 값은 담는 자리라 타입의
        한계 안이어야 한다(결정 109). 내보낸 사건은 (사건, 인스턴스, 엔티티 인자…, 이름 붙은 값…)이다."""
        me = env[self.subj_var]
        set_to, limits = {}, {}

        def where():    # 오류의 자리. 걸음마다 지나는 길이라 오류일 때만 짓는다(C-62)
            return {"file": rel(self.f.path) if self.f.path else None, "role": "feature",
                    "section": getattr(self.f, "table", "lifecycle"), "row": t.id, "line": t.line}

        def touch(entity, target, field, i):
            ty = self.vocab.types.get(self.vocab.field_types.get((entity, field)))
            if ty is not None:
                limits.setdefault(i, (f"{entity}({target}).{field}", ty))

        def each(foreach, env0):
            if foreach is None:
                return [env0]
            return [dict(env0, **{foreach[0]: x}) for x in self.coll(st, foreach[1], env0, v)]
        try:
            for u in (u for u in t.updates if u.via is None):
                i = self.didx[(self.subject, me[1], u.field)]
                if u.op == "=":
                    set_to[i] = yes_no(ev(u.amount, env, v))
                else:
                    sign = 1 if u.op == "+" else -1
                    rs[i] += sum(sign * ev(u.amount, e2, v) for e2 in each(u.foreach, env))
                touch(self.subject, me[1], u.field, i)
        except GoetheError as err:
            raise self.place(err, where())
        rs = [set_to.get(i, x) for i, x in enumerate(rs)]
        em = []
        for j, e in enumerate(t.emits):
            effects = [u for u in t.updates if u.via == j]
            try:
                envs = each(e.foreach, env)
            except GoetheError as err:
                raise self.place(err, where())
            for e2 in envs:
                try:
                    ents = [(p, ev(src, e2, v)) for p, src in e.args]
                    vals = [NV(n, yes_no(ev(x, e2, v))) for n, x in e.values]
                except GoetheError as err:
                    raise self.place(err, where())
                # 표의 대상 엔티티를 가리키는 인자의 인스턴스가 사건의 대상이다. 선언의 몇째 인자이든 같다(결정 485. 예전에는 첫 인자일 때만
                # 그랬고, 아니면 행의 대상의 사건으로 세었다). 인스턴스 자리와 사건의 셈을 그 인스턴스에 둔다(for every x in machines:
                # Vended(machine: x)). 그런 인자가 없는 사건은 행의 대상에 둔다(셈은 대상의 인스턴스마다만 있다). 인자에 참조 필드를
                # 적었으면 값은 그 인스턴스의 이름이다(결정 262). 엔티티 인자는 엔티티마다 많아야 하나다
                to, shown = me, []
                for p, x in ents:
                    if self.vocab.names.lookups.get(p) == self.subject:
                        to = x if isinstance(x, tuple) else (self.subject, x)
                    else:       # 대상은 인스턴스 자리에 한 번만 둔다(결정 482)
                        shown += self.shown_arg(x)
                em.append((e.event, to[1]) + tuple(shown) + tuple(vals))
                for nv in vals:
                    ty = self.value_type(e.event, nv.name)
                    if ty is not None and isinstance(nv.value, int) and not ty.lo <= nv.value <= ty.hi:
                        raise WDViolation("limit", what=f"{e.event} 의 {nv.name}", value=nv.value, type=ty.name,
                                          lo=ty.lo, hi=ty.hi)
                    stored_member(ty, f"{e.event} 의 {nv.name}", nv.value)
                bump(e.event, to[1])
                # 효과는 어휘의 것이라 그 사건의 인자와 값만 본다. 행의 이름(받은 사건의 값, for every 의 변수)은 들이지 않는다
                eenv = {self.subj_var: to}
                eenv.update(ents)
                eenv.update((nv.name, nv.value) for nv in vals)
                for u in effects:
                    i, target, amount = self.effect(u, eenv, v)
                    rs[i] += amount
                    touch(u.entity, target, u.field, i)
        self.settle(rs, limits)
        return Res((tuple(os_), tuple(rs), tuple(cs)), em, t.id, "transition", None)

    def effect(self, u, env, v):
        """어휘의 효과 u 를 사건의 인자와 값 env 로 셈한 (바꾸는 칸, 대상의 이름, 더하는 양). 줄이는 양은 음수다. 수가 아닌 양은 곱한 그대로
        내어 더하는 쪽이 지금처럼 멈춘다."""
        try:
            self.in_effect = self.in_target = True
            target = ev(u.target, env, v)
            self.in_target = False
            if not isinstance(target, tuple):   # 다른 엔티티를 가리키는 필드의 값은 이름이다
                target = self.lookup(u.entity, target)
            if target[0] == ITEM:       # 읽을 때 막은 것과 같은 까닭. monitor 가 견주지 않는 줄의 대상인 인자를 항목으로 읽은 때에만 닿는다(결정 490)
                raise GoetheError("effect-target", text=u.text, reason=part("effect-target", "item"))
            amount = ev(u.amount, env, v)
        except GoetheError as err:      # 어휘의 그 효과 줄에 자리를 둔다(발견 13)
            raise self.place(err, dict(self.define_at({}), line=getattr(u.text, "no", None)))
        finally:
            self.in_effect = self.in_target = False
        return self.didx[(u.entity, target[1], u.field)], target[1], (1 if u.op == "+" else -1) * amount

    def settle(self, rs, limits):
        """갱신 묶음을 다 더한 새 값 rs 를 본다. limits 는 바뀐 칸마다 {칸: (글, 타입)}이다. 더하는 중간값에는 한계가 없다(결정 109, 110, 135)."""
        for i, (what, ty) in limits.items():
            if not ty.lo <= rs[i] <= ty.hi:
                raise WDViolation("limit", what=what, value=rs[i], type=ty.name, lo=ty.lo, hi=ty.hi)
            stored_member(ty, what, rs[i])

    def shown_arg(self, x):
        """내보낸 사건에 싣는 엔티티 인자의 값들. 개체는 그 이름이고, 목록의 항목은 지금(per line)처럼 항목의 필드 값들이다."""
        if isinstance(x, tuple) and x and x[0] == ITEM:
            owner = x[1]
            return list(self.world.ents[owner[0]][owner[1]]["items"][x[3]])
        if isinstance(x, tuple) and len(x) == 2:
            return [x[1]]
        return [x]

    def own(self, evn, args):
        """args 가운데 이 모델의 표가 사건 evn 에서 읽는 값만."""
        names = self.reads.get(evn, ())
        return tuple(a for a in args if a[0] in names)

    def value_type(self, evn, name):
        d = self.vocab.events.get(evn) or {}
        ty = next((x["type"] for x in d.get("values", []) if x["name"] == name), None)
        return self.vocab.types.get(ty) if ty else None


# 식의 노드 가운데 상태를 읽는 것(ev, Model.field, Model.coll)과, 상태를 읽지 않는 줄 아는 것. 새 노드는 여기에 넣기 전까지
# 상태 전체를 읽는 것으로 본다(state_reads).
STATE_NODES = {"field", "listof", "ents", "count"}
PLAIN_NODES = {"num", "var", "bin", "cmp", "oneof", "not", "and", "or", "implies", "iff", "between", "forall", "forsome",
               "sum", "lookup", "call", "pathcoll"} | NEW_NODES


def state_reads(expr, vocab, state_field):
    """식 expr 이 상태에서 읽을 수 있는 것: (대상의 상태를 읽는가, {필드 이름}, {횟수를 세는 사건}). 모르는 노드가 있으면 None.
    글만 보고 넉넉하게 잡는다(C-62). 필드는 이름으로만 가리므로 이름이 같은 다른 엔티티의 필드도 든다. 부른 정의는 그 본문도
    본다. 함수와 결정표(vocab.functions)는 상태를 읽지 않고 인자만 받으므로 부름의 인자만 본다."""
    state, fields, events, seen, todo = False, set(), set(), set(), [expr]
    while todo:
        for n in walk(todo.pop()):
            k = n[0] if n else None
            if k not in STATE_NODES and k not in PLAIN_NODES:
                return None
            if k == "field":
                fields.add(n[2])
            elif k == "listof":
                fields.add(n[1])
            elif k == "ents":
                state = state or n[2] is not None
            elif k == "count":
                events.add(n[1])
            elif k == "call" and n[1] in vocab.defines and n[1] not in seen:
                seen.add(n[1])
                todo.append(vocab.defines[n[1]]["expr"])
    return state or state_field in fields, fields, events


def step_key(x):
    """칸의 항목 x 가 걸음에 주는 것. 변이끼리 걸음을 나눠 쓰는 열쇠(Model.step)에 든다. 어휘의 효과는 열쇠의
    어휘(id)가 가른다. 새 꼴의 행은 does 의 갱신과 내보내는 사건의 인자, 묶는 받은 값의 이름(binds)도 든다(C-37 라)."""
    if x.kind in ("transition", "ignored") and x.form == 2:
        return (x.id, x.kind, x.cond.guard, x.next, tuple(e[:4] for e in x.emits),
                tuple(u[:5] + (u.foreach,) for u in x.updates if u.via is None), x.binds)
    if x.kind in ("transition", "ignored"):
        return (x.id, x.kind, x.cond.guard, x.next, tuple((e.event, e.foreach is not None) for e in x.emits), None)
    return (x.id, x.kind, x.cond.guard, None, (), x.handler)


def table_exprs(core):
    """펼친 꼴의 전이가 걸음에서 평가하는 식들: when 칸의 조건, does 칸과 어휘의 효과가 갱신하는 대상과 양과 모음, emits 칸의
    내보냄이 싣는 인자와 값과 모음. 이 식이 읽는 횟수도 센다. 예전에는 불변식, 기한, 예시, 가정과 타이머가 세는 사건만
    세어, 표만 읽는 횟수는 untracked-count 로 멈췄다."""
    out = []
    for t in core.transitions:
        out.append(t.cond.guard)
        for u in t.updates:
            out += [u.target, u.amount, u.foreach[1] if u.foreach else None]
        for e in t.emits:
            out += [x for _, x in e.args] + [x for _, x in e.values]
            out.append(e.foreach[1] if e.foreach is not None and e.named else None)
    return [x for x in out if x is not None]


def expr_places(feat):
    """기능 파일의 식(불변식, 기한, 예시의 expect, 행의 조건)마다 그 자리. 평가 중의 오류에 붙인다(Model.truth)."""
    fat = {"file": rel(feat.path) if feat.path else None, "role": "feature"}
    out = {}
    for i in feat.invariants:
        out[id(i["expr"])] = dict(fat, section="always", statement=i["id"], line=i.get("line"))
    for w in feat.within:
        out[id(w["expr"])] = dict(fat, section="within", statement=w["id"], line=w.get("line"))
    for x in feat.examples:
        out[id(x["expect"])] = dict(fat, section="examples", statement=x["id"], line=x.get("line"))
    for r in feat.rows:
        if r["guard"] is not None:
            out[id(r["guard"])] = dict(fat, section=getattr(feat, "table", "lifecycle"), row=r["id"], line=r.get("line"))
    return out


def safe_step(m, st, evn, o, args=()):
    try:
        return m.step(st, evn, o, args=args)
    except WDViolation as w:
        return Res(st, [], None, "wd", str(w))
