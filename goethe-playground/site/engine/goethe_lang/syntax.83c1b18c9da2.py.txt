# -*- coding: utf-8 -*-
"""파일의 구문: 어휘·범위·기능 파일을 읽어 IR(ir.Vocab, ir.World, ir.Feature)로 바꾼다.

load 가 기능 파일 하나에서 시작해 같은 폴더의 어휘와 범위(주지 않으면 small.world)를 함께 읽는다.
엔티티, 그 필드, 모음의 이름은 어휘에서 읽고, 생애 주기의 대상은 기능 파일의 lifecycle 머리줄에서 읽는다.
"""
import contextlib
import io
import os
import re

from .errors import GoetheError, glued, whole
from .expr import Parser, Parser2
from .ir import EVIDENCE, NUMERIC, SECTIONS, Entity, Feature, Names, NumType, Vocab, World, step_of, walk
from .numeric import Units, bare_reason, check_new_form, param_kinds, show, unfit, yesno_call
from .registry import part


class Line(str):
    """원본의 줄 번호(no, 1부터)를 달고 다니는 문자열. strip() 따위는 보통의 str 을 돌려주므로 다시 싼다."""
    no = None


def numbered(text, no):
    s = Line(text)
    s.no = no
    return s


def utf8_file(path, role=None):
    """파일을 UTF-8 로 연 글 흐름(open(path, encoding="utf-8") 과 같게 읽음). 파일에 UTF-8 로 읽을 수 없는 바이트가
    있으면 읽기 전에 그 줄에 file-encoding 오류 한 줄이다(C-42, 평가 반복 2바퀴의 오류 4). 예전에는 어휘를 찾을 때
    그 파일을 건너뛰어 '어휘를 찾지 못했습니다'라는 틀린 안내가 나거나, 읽는 도중에 UnicodeDecodeError 로 멈췄다.
    열거나 읽지 못하는 파일(읽을 권한이 없음 따위)은 file-unreadable 한 줄이다(C-48, 평가 반복 7바퀴의 오류 5. 예전에는 Traceback).
    보통 파일이 아니면 열지 않는다(파이프는 열면 기다리고, 장치는 끝없이 읽힌다. C-99)."""
    if os.path.exists(path) and not os.path.isfile(path):
        raise unreadable(path, role, form="not-file", reason=part("file-unreadable", "folder" if os.path.isdir(path) else "special"))
    try:
        with open(path, "rb") as fh:
            data = fh.read()
    except OSError:
        raise unreadable(path, role) from None
    try:
        data.decode("utf-8")
    except UnicodeDecodeError as e:
        at = {"file": rel(path), "line": data[:e.start].count(b"\n") + 1}
        if role is not None:
            at["role"] = role
        more = {"form": "log"} if role == "log" else {}    # 로그는 글이 다르다(C-49)
        raise GoetheError("file-encoding", at, bytes=" ".join(f"{b:02x}" for b in data[e.start:e.end]), **more) from None
    return io.TextIOWrapper(io.BytesIO(data), encoding="utf-8")


def unreadable(path, role=None, **more):
    """열거나 읽지 못한 파일 path 의 file-unreadable 오류(C-48). 자리의 구실(role)을 모르면 in_file 이 나중에 채운다. more 는 글의 꼴(form)과 까닭이다."""
    at = {"file": rel(path)}
    if role is not None:
        at["role"] = role
    return GoetheError("file-unreadable", at, path=rel(path), **more)


def read_lines(path):
    """주석(-- 뒤)과 줄 끝 공백을 지운 줄들. 줄마다 원본의 줄 번호(.no)가 붙는다."""
    out = []
    with utf8_file(path) as fh:
        for no, raw in enumerate(fh, 1):
            ln = raw.rstrip("\n")
            i = ln.find("--")
            if i >= 0:
                ln = ln[:i]
            out.append(numbered(ln.rstrip(), no))
    return out


class Collect:
    """해석 오류를 모은다. 'with errs.item():' 안에서 난 오류는 모아 두고 다음 항목으로 넘어간다.

    오류 하나에서 멈추지 않고 파일의 모든 오류를 한 번에 보고하려는 것이다(AI 의 수리 반복에 맞다).
    """

    def __init__(self):
        self.errors = []

    @contextlib.contextmanager
    def item(self):
        try:
            yield
        except GoetheError as e:
            self.errors.append(e)

    def check(self):
        if self.errors:
            raise GoetheError.collect(self.errors)


def at_line(s, **at):
    """줄 s 의 자리. 줄 번호를 모르면 None 으로 둔다."""
    return dict(at, line=getattr(s, "no", None))


# 범위 파일의 줄을 가르는 낱말(12절). 뒤의 단계의 낱말(texts, records, lists, slots, time, scale)도 미리 막는다
WORLD_WORDS = ("world", "values", "bound", "texts", "records", "lists", "slots", "time", "scale")


def parse_world(path, vocab, unit=False):
    """범위 파일을 읽는다. 줄마다 '<엔티티> <이름>: <항목>, <항목>' 이다. unit 은 함수나 결정표가 읽는가다(check_world).

    항목은 '<필드> <값>'(정적 필드) 이거나 '<이름> x <수>'(그 엔티티의 목록 필드의 항목)다.
    항목이 없으면 콜론 뒤를 비우거나 '-' 로 적는다.
    """
    w, errs, headed = World(), Collect(), False
    kinds = {e.lower(): e for e in vocab.entities}
    for ln in read_lines(path):
        with errs.item():
            s = numbered(ln.strip(), ln.no)
            if not s:
                continue
            bad = GoetheError("world-syntax", at_line(s), text=s)
            # 머리는 첫 낱말로 가른다. 예전에는 앞 글자로 갈라 'worldmap m1: …' 같은 인스턴스 줄도 머리로 읽었다(1단계의 사)
            if s.split()[0] == "world":
                parts, headed = s.split(), True
                if len(parts) < 2:
                    raise bad
                if vocab.grammar == 2 and w.name is not None:     # 둘째 머리(1단계의 사, 3-1)
                    raise GoetheError("world-field", at_line(s), text=s,
                                      reason=part("world-field", "twice-world", name=w.name))
                w.name = parts[1]
                if vocab.grammar == 2 and len(parts) > 2:       # 첫 줄에 덧붙은 글(결정 361의 5, C-66)
                    raise GoetheError("world-syntax", at_line(s), text=s, form="trailing", name=w.name,
                                      rest=" ".join(parts[2:]))
                continue
            # 새 꼴의 어휘를 쓰는 범위만 들어올 값(values)과 bound 줄을 읽는다(12절, C-37 다). 범위 파일에는 꼴의 표지가 없다
            word = s.split()[0]
            if vocab.grammar == 2 and word in ("values", "bound"):
                (world_values if word == "values" else world_bound)(w, s, vocab)
                continue
            m = re.match(r"(\w+) (\w+):\s*(.*)$", s)
            nc = None if m or ":" in s else re.match(r"(\w+) (\w+)(?:\s+(.*))?$", s)
            if nc and nc.group(1) in kinds:     # 콜론이 빠진 인스턴스 줄은 고칠 꼴을 알린다(C-49, 평가 반복 8바퀴의 오류 11)
                fix = f"{nc.group(1)} {nc.group(2)}:" + (f" {nc.group(3)}" if nc.group(3) else "")
                raise GoetheError("world-syntax", at_line(s), text=s, form="colon", fix=fix)
            if not m or m.group(1) not in kinds:
                raise bad
            if m.group(2) in (getattr(vocab.names, "bare", None) or ()):   # 괄호 없이 부르는 정의와 겹침(결정 158, 159)
                raise GoetheError("world-field", at_line(s), text=s, reason=part("world-field", "define", name=m.group(2)))
            # 식의 맨 이름은 인스턴스를 먼저 가리킨다(model.ev). 새 꼴은 열거 값이나 yes, no 와 같은 이름의 인스턴스를 받지
            # 않는다. 받으면 becomes 가 담는 값과 equals 가 견주는 값이 그 타입의 값이 아니게 된다(결정 177)
            if vocab.grammar == 2 and (m.group(2) in vocab.enums or m.group(2) in ("yes", "no")):
                raise GoetheError("world-field", at_line(s), text=s, reason=part("world-field", "enum-name", name=m.group(2)))
            if vocab.grammar == 2 and m.group(2) in w.ents.get(kinds[m.group(1)], {}):   # 겹친 인스턴스(1단계의 사, 3-1)
                raise GoetheError("world-field", at_line(s), text=s,
                                  reason=part("world-field", "twice-instance", entity=kinds[m.group(1)], name=m.group(2)))
            rec = {"fields": {}, "items": [], "line": s}
            rest = m.group(3).strip()
            if rest != "-":
                for item in [x.strip() for x in rest.split(",")] if rest else []:
                    ml, mf = re.match(r"(\w+) x (\d+)$", item), re.match(r"(\w+) (\w+)$", item)
                    # 새 꼴의 어휘를 쓰는 범위는 숫자에 붙여 쓴 '-' 를 음수로 읽는다(결정 149)
                    mn = re.match(r"(\w+) (-\d+)$", item) if vocab.grammar == 2 else None
                    named = (mf or mn) and (mf or mn).group(1)
                    if vocab.grammar == 2 and named and named in rec["fields"]:   # 겹친 필드(1단계의 사, 3-1)
                        raise GoetheError("world-field", at_line(s), text=s,
                                          reason=part("world-field", "twice-field", field=named))
                    if ml:
                        rec["items"].append((ml.group(1), whole(ml.group(2), at_line(s))))
                    elif mf or mn:
                        v = (mf or mn).group(2)
                        # 수로 바꾸는 것은 수 필드의 값뿐이다. 이름, 참조, 열거, 예·아니오 필드의 값은 적은 글이다. 예전에는 숫자뿐인 값을 모두
                        # 수로 바꿔 shelf 07 이 7 이 되었다(평가 반복 30바퀴의 오류 1, 결정 458, C-92). 없는 필드의 오류는 check_world 가 낸다
                        sp = vocab.entities[kinds[m.group(1)]].spec(named)
                        number = (mn or v.isdecimal()) and (sp is None or sp[0] == "num")      # 위 첨자(²)는 수가 아니다(C-42)
                        rec["fields"][named] = whole(v, at_line(s)) if number else v
                    else:       # 목록 필드가 있는 엔티티면 목록의 항목을 받는 꼴을 알린다(C-63, 평가 반복 17바퀴의 오류 9)
                        lst = item_list(vocab, vocab.entities[kinds[m.group(1)]])
                        raise GoetheError("world-syntax", at_line(s), text=s,
                                          **({"form": "item", "item": item, "field": lst} if lst else {}))
            w.ents.setdefault(kinds[m.group(1)], {})[m.group(2)] = rec
    if vocab.grammar == 2 and not headed:       # 머리가 없는 범위(결정 361의 9, C-66). 예전에는 'checked up to None' 으로 적었다
        errs.errors.insert(0, GoetheError("world-head", {"line": 1}))
    errs.check()
    check_world(w, vocab, unit)
    if w.bounds:
        check_bounds(w, vocab)
    w.orders = {i: r["items"] for i, r in w.ents.get(vocab.subject, {}).items()}
    w.stocks = {i: r["fields"].get("on_hand", 0) for i, r in w.ents.get("Stock", {}).items()}
    w.order_lines = {i: r["line"].no for i, r in w.ents.get(vocab.subject, {}).items()}   # lint 가 쓴다
    return w


def item_list(vocab, ent):
    """범위 파일에서 '<이름> x <수>' 로 항목을 적는 목록 필드. 목록 필드가 하나이고 그 항목이 이름 필드 하나와 수 필드 하나일 때다."""
    lst = ent.list_field()
    kinds = sorted(sp[0] for _, sp in vocab.entities[ent.spec(lst)[1]].fields) if lst else None
    return lst if kinds in (["name", "num"], ["num", "ref"]) else None


def check_world(w, vocab, unit=False):
    """범위 파일의 값이 어휘의 필드와 맞는지 본다. 적지 않아도 되는 필드는 model.Model.field 가 값을 정한다.

    unit: 함수나 결정표가 읽는 범위다. 어느 열거 필드가 상태 필드인지는 기능의 표의 머리줄이 정하므로 함수와 결정표는 알지
    못하고, 인스턴스의 필드를 읽지도 않는다. 그래서 열거 필드는 적었든 적지 않았든 받고, 적은 값은 그 타입의 값인지 본다. 예전에는
    어휘의 첫 one of 필드를 상태로 여겨 기능과 함께 쓰는 범위를 읽지 못했다(평가 반복 19바퀴의 오류 2, C-72)"""
    dynamic, errs = set(vocab.dynamic), Collect()

    def yesno(ename, f):
        """새 꼴의 yes or no 필드. 값은 yes 나 no 이고 적지 않으면 오류다(C-42, 결정 161, 165. 예전에는 아무 이름이나
        받고, 적지 않으면 인스턴스의 이름이 값이었다. 식이 yes, no 를 읽게 된 뒤에 그대로 두면 equals yes 와 equals no 가
        둘 다 거짓이 된다)"""
        return vocab.grammar == 2 and (ename, f) in vocab.bool_fields
    for ename, recs in w.ents.items():
        ent = vocab.entities[ename]
        lst = ent.list_field()
        for iid, rec in recs.items():
            with errs.item():
                def bad(why, **kw):
                    return GoetheError("world-field", at_line(rec["line"]), text=rec["line"],
                                       reason=part("world-field", why, **kw))
                for f, val in list(rec["fields"].items()):
                    sp = ent.spec(f)
                    if not unit and ename == vocab.subject and f == vocab.state_field:
                        raise bad("state", entity=ename, field=f)
                    if sp is not None and sp[0] == "list":      # 목록의 이름을 적은 항목(C-63. 예전에는 '없는 필드')
                        if item_list(vocab, ent) is None:       # 이 목록의 항목은 '<이름> x <수>' 로 적지 못한다
                            raise bad("item-shape", entity=sp[1]) if lst else bad("no-list", entity=ename)
                        raise bad("list", field=f)
                    if sp is None:
                        raise bad("unknown", entity=ename, field=f)
                    if sp[0] == "num" and not isinstance(val, int):
                        raise bad("number", field=f)
                    over = out_of_type(vocab, ename, f, val)
                    if over:
                        raise bad("limit", field=f, value=val, **over)
                    off = off_type(vocab, ename, f, val)
                    if off:
                        raise bad("member", field=f, value=val, **off)
                    if sp[0] == "enum" and val not in sp[1]:
                        raise bad("value", field=f, value=val)
                    named = named_enum(vocab, ename, f)
                    if named is not None and val not in named:     # 이름 붙은 열거 타입의 값(결정 173, 177)
                        raise bad("value", field=f, value=val)
                    if yesno(ename, f) and val not in ("yes", "no"):
                        raise bad("yesno", field=f, value=val)
                    if sp[0] == "ref" and val not in w.ents.get(sp[1], {}):
                        raise bad("ref", field=f, entity=sp[1], value=val)
                if rec["items"]:
                    if lst is None:
                        raise bad("no-list", entity=ename)
                    elem = vocab.entities[ent.spec(lst)[1]]
                    kinds = [sp[0] for _, sp in elem.fields]
                    if item_list(vocab, ent) is None:
                        raise bad("item-shape", entity=elem.name)
                    # 항목을 어휘의 필드 순서로 둔다. 이름은 이름 필드로, 수는 수 필드로 간다.
                    rec["items"] = [tuple(b if k == "num" else a for k in kinds) for a, b in rec["items"]]
                    for item in rec["items"]:
                        for (f, sp), val in zip(elem.fields, item):
                            # 항목의 수도 인스턴스 줄의 값이다. 새 꼴은 한계와 그 타입의 값을 본다(결정 173. 옛 꼴은 그대로)
                            if sp[0] != "num" or vocab.grammar != 2:
                                closed = closed_field(vocab, elem.name, f)
                                if closed and val not in closed[1]:     # 항목의 이름도 그 타입의 값이다(결정 494. 예전에는 보지 않았다)
                                    raise bad("yesno" if yesno(elem.name, f) else "value", field=f, value=val)
                                continue
                            over = out_of_type(vocab, elem.name, f, val)
                            if over:
                                raise bad("limit", field=f, value=val, **over)
                            off = off_type(vocab, elem.name, f, val)
                            if off:
                                raise bad("member", field=f, value=val, **off)
                for f, sp in ent.fields:
                    # 새 꼴의 이름 붙은 열거 필드는 바뀌든 아니든 적어야 한다(결정 181, 결정 165 와 같은 방침. 적지 않으면 값이
                    # 인스턴스의 이름이 되어 그 타입의 값이 아니다). 생애 주기의 상태 필드는 아래에서 뺀다(결정 176)
                    named = named_enum(vocab, ename, f) is not None
                    if f in rec["fields"] or (sp[0] in ("list", "name") and not yesno(ename, f) and not named):
                        continue
                    if (sp[0] == "enum" or named) if unit else (ename == vocab.subject and f == vocab.state_field):
                        continue
                    if sp[0] == "num" and (ename, f) in dynamic:
                        # 글은 검사기가 둔 값이라고 말한다(평가 반복 9바퀴의 오류 6, C-50. 예전에는 limit, member 그대로)
                        over = out_of_type(vocab, ename, f, 0)
                        if over:   # 적지 않은 값 0 도 새 꼴에서는 필드 타입의 한계 안이어야 한다(C-37 나)
                            raise bad("limit-unwritten", field=f, **over)
                        off = off_type(vocab, ename, f, 0)
                        if off:     # 그 타입의 값이어야 한다(결정 173)
                            raise bad("member-unwritten", field=f, **off)
                        continue   # 효과가 바꾸는 수 필드는 적지 않으면 0
                    raise bad("missing", field=f)
    errs.check()


VALUES_ALL = 1000    # values <타입>: all 로 열 수 있는 값의 수(12절)


def type_members(ty, vocab):
    """values 의 타입 ty 가 허락하는 값을 가르는 함수와 그 글 (속하는가, 모든 값 또는 값의 수, 허락하는 값의 글).
    수 타입은 아래·위 한계, one of, step 의 눈금이고, 열거 타입은 그 값들이다. 한계가 step 의 배수가 아니거나 one of 의
    값이 step 의 눈금이나 다른 한계 밖인 수 타입은 선언의 오류라 여기에 오지 않는다(결정 155, 157)."""
    if ty in vocab.enum_types:
        vals = vocab.enum_types[ty]
        return (lambda x: x in vals), list(vals), ", ".join(vals)
    from .numeric import is_member, members_text
    t = vocab.types[ty]
    if t.values:
        return (lambda x: is_member(t, x)), sorted(t.values), members_text(t)
    n = (t.hi - t.lo) // t.step + 1
    return ((lambda x: is_member(t, x)),
            list(range(t.lo, t.hi + 1, t.step)) if n <= VALUES_ALL else n, members_text(t))


def world_values(w, s, vocab):
    """범위의 'values <타입>: <값>, <값>' 이나 'values <타입>: all'(12절, C-37 다). 값은 그 타입의 값이어야 한다.
    음수는 숫자에 붙여 쓴 '-' 로 적는다(결정 149)."""
    def bad(why, **kw):
        return GoetheError("world-values", at_line(s), text=s, reason=part("world-values", why, **kw))
    m = re.match(r"^values\s+(\w+)\s*:\s*(.*)$", s)
    if not m:
        raise bad("form")
    ty, rest = m.group(1), m.group(2).strip()
    if ty not in vocab.types and ty not in vocab.enum_types and ty not in vocab.broken_types:
        known = ty in vocab.bool_types or ty in vocab.entities or ty in vocab.numeric
        raise bad("kind" if known else "unknown", type=ty)
    if ty in w.value_lines:     # 앞의 줄이 오류였어도 두 번째 줄은 두 번째 줄이다
        raise bad("line-twice", type=ty)
    w.value_lines[ty] = s
    if ty in vocab.broken_types:    # 선언이 틀린 타입은 그 선언의 오류만 낸다
        return
    belongs, every, shown = type_members(ty, vocab)
    if rest == "all":
        if not isinstance(every, list):
            raise bad("too-many", type=ty, n=every)
        w.values[ty] = every
        return
    items = [x.strip() for x in rest.split(",")] if rest else []
    if not items or "" in items:
        raise bad("empty" if not rest else "form")
    vals = []
    for x in items:
        if ty in vocab.types:
            if re.match(r"^-?\d+\.\d+$", x):
                raise bad("fraction", value=x)
            val = whole(x, at_line(s)) if re.match(r"^-?\d+$", x) else None
        else:
            val = x
        if val is None or not belongs(val):
            raise bad("member", value=x, type=ty, allowed=shown)
        if val in vals:
            raise bad("twice", value=x)
        vals.append(val)
    w.values[ty] = vals


def world_bound(w, s, vocab):
    """범위의 'bound <엔티티>.<필드>: up to <수>'(결정 109). (changes) 인 수 필드의 위 한계를 범위에서 줄인다."""
    def bad(why, **kw):
        return GoetheError("world-bound", at_line(s), text=s, reason=part("world-bound", why, **kw))
    m = re.match(r"^bound\s+(\w+)\.(\w+)\s*:\s*up to\s+(-?\d+)$", s)
    if not m:
        raise bad("form")
    ename, field, n = m.group(1), m.group(2), whole(m.group(3), at_line(s))
    ent = vocab.entities.get(ename)
    if ent is None or ent.spec(field) is None:
        raise bad("unknown", entity=ename, field=field)
    ty = vocab.types.get(vocab.field_types.get((ename, field)))
    if ty is None and vocab.field_words.get((ename, field)) in vocab.broken_types:
        return      # 선언이 틀린 타입은 그 선언의 오류만 낸다
    if ty is None:
        raise bad("kind", entity=ename, field=field)
    if (ename, field) not in vocab.changes:
        raise bad("changes", entity=ename, field=field)
    if (ename, field) in w.bound_lines:     # 앞의 줄이 오류였어도 두 번째 줄은 두 번째 줄이다
        raise bad("twice", entity=ename, field=field)
    w.bound_lines[(ename, field)] = s
    if not ty.lo <= n <= ty.hi:     # 음수도 숫자에 붙여 적고 타입의 한계로 본다(결정 149)
        raise bad("outside", n=n, type=ty.name, lo=ty.lo, hi=ty.hi)
    w.bounds[(ename, field)] = n


def check_bounds(w, vocab):
    """처음 값(적지 않은 수 필드는 0)이 bound 안인지 본다. 처음부터 범위의 끝 너머인 개체는 탐색할 수 없다."""
    for (ename, field), n in w.bounds.items():
        for iid, rec in w.ents.get(ename, {}).items():
            val = rec["fields"].get(field, 0)
            if isinstance(val, int) and val > n:     # 자리와 글은 bound 줄이다. 이유가 그 개체를 가리킨다
                line = w.bound_lines[(ename, field)]
                raise GoetheError("world-bound", at_line(line), text=line,
                                  reason=part("world-bound", "initial", entity=ename, id=iid, value=val, n=n))


def out_of_type(vocab, ename, field, val):
    """새 꼴의 수 필드의 값 val 이 그 타입의 한계 밖이면 {type, lo, hi}, 안이거나 한계가 없으면 None(C-37 나)."""
    ty = vocab.types.get(vocab.field_types.get((ename, field)))
    if ty is None or ty.lo <= val <= ty.hi:
        return None
    return {"type": ty.name, "lo": ty.lo, "hi": ty.hi}


def named_enum(vocab, ename, field):
    """새 꼴에서 이름 붙은 열거 타입(type Lamp is one of …)인 필드의 값의 목록. 그 밖에는 None."""
    if vocab.grammar != 2:
        return None
    return vocab.enum_types.get(vocab.field_words.get((ename, field)))


def closed_field(vocab, ename, field):
    """새 꼴의 필드의 타입이 값을 이름으로 정해 둔 것(열거, 예·아니오. 필드에 바로 적은 것도)이면 (타입의 글, 값의 목록), 아니면 None(C-106, 결정 494).
    vocab.field_types 에는 수 타입만 있어, 그것만 보면 이런 필드가 타입이 없는 것으로 지나간다."""
    if vocab.grammar != 2:
        return None
    word, sp = vocab.field_words.get((ename, field)), vocab.entities[ename].spec(field)
    if (ename, field) in vocab.bool_fields:
        return word or "yes or no", ["yes", "no"]
    vals = sp[1] if sp[0] == "enum" else vocab.enum_types.get(word)
    return None if vals is None else (word or "one of " + ", ".join(vals), list(vals))


def off_type(vocab, ename, field, val):
    """새 꼴의 수 필드의 값 val 이 한계 안이지만 그 타입의 값(step 의 눈금, one of)이 아니면 {type, allowed}(결정 173)."""
    from .numeric import is_member, members_text
    ty = vocab.types.get(vocab.field_types.get((ename, field)))
    if ty is None or not isinstance(val, int) or is_member(ty, val):
        return None
    return {"type": ty.name, "allowed": members_text(ty)}


def grammar_mark(line):
    """머리줄의 꼴의 표지: 없으면 None, 있으면 grammar: 뒤의 글(C-37 나). 주석(-- 뒤)은 read_lines 처럼 보지 않는다."""
    m = re.search(r"\bgrammar:[ \t]*(\S*)", line.split("--")[0])
    return m.group(1) if m else None


_OLD_FORM_OK = False     # 옛 꼴을 읽어도 되는지. reading_old_form 안에서만 참이다


@contextlib.contextmanager
def reading_old_form():
    """옛 꼴(표지 없음)의 기능과 어휘를 읽는 길(결정 140). 1단계의 사부터 명령은 옛 꼴을 오류로 멈추고(check_forms),
    이전 도구(tools/migrate_stage1.py)만 옮기기 전의 판정과 견줄 때 이 안에서 옛 꼴을 읽는다."""
    global _OLD_FORM_OK
    before, _OLD_FORM_OK = _OLD_FORM_OK, True
    try:
        yield
    finally:
        _OLD_FORM_OK = before


def old_form_ok():
    return _OLD_FORM_OK


def grammar_of(mark, at):
    """표지의 글 → 꼴(1 또는 2). 받지 않는 표지는 오류다."""
    if mark is None:
        return 1
    if mark != "2":
        raise GoetheError("grammar-form", at, value=mark, reason=part("grammar-form", "value", value=mark or "(빈칸)"))
    return 2


def parse_vocab(path, errs=None):
    """어휘 하나. errs(Collect)를 주면 해석 오류를 거기에 모으고, 주지 않으면 모두 모아 끝에 낸다."""
    own = errs is None
    errs = Collect() if own else errs
    v = Vocab()
    v.path = path
    blocks, cur = [], None
    for ln in read_lines(path):
        if not ln.strip():
            continue
        if not ln[0].isspace():
            cur = [numbered(ln.strip(), ln.no)]
            blocks.append(cur)
        elif cur is not None:
            cur.append(numbered(ln.strip(), ln.no))
        else:
            # 첫 선언보다 앞에 온 들여 쓴 줄은 어느 선언의 내용도 아니다. 찾는 쪽(find_vocab)은 앞의 빈칸을 보지 않으므로 이 줄은 늘 vocabulary 줄이고,
            # 버리면 이름도 꼴도 없는 어휘가 된다(평가 반복 58바퀴의 58-1, C-111. 예전에는 말없이 버렸다). 나머지를 읽으면 엉뚱한 줄을 탓하게 되므로
            # 여기서 멈춰 이 줄의 오류만 낸다
            raise GoetheError("vocabulary-form", at_line(ln, file=rel(path), role="vocabulary"), text=ln.strip(), form="indented")
    raw_defs, raw_events, raw_fields, declared, seen, blurred = [], [], [], set(), set(), False
    for b in blocks:
        with errs.item():
            head = b[0]
            kind = head_kind(head, v.grammar)
            named = re.match(r"\w+\s+(\w+)", head)
            if kind == "event" and named:   # 읽기 오류로 등록되지 못한 event 줄의 이름도 둔다(check_received)
                v.event_heads.add(named.group(1))
            if v.grammar == 2 and named and kind != "vocabulary":    # 새 꼴은 같은 선언을 두 번 받지 않는다(뒤의 것이 앞의 것을 말없이 덮지 않게)
                if (kind, named.group(1)) in seen:
                    raise GoetheError("vocab-head", at_line(head), text=head,
                                      reason=part("vocab-head", "twice", word=kind, name=named.group(1)))
                seen.add((kind, named.group(1)))
                # 종류가 다른 선언(type 과 entity, define 과 event 따위)도 이름이 같으면 어느 쪽인지 말없이 고르게 된다(C-42, 결정 162)
                other = next((k for k, n in seen if n == named.group(1) and k != kind), None)
                if other is not None:
                    raise GoetheError("vocab-head", at_line(head), text=head,
                                      reason=part("vocab-head", "twice-other", word=kind, name=named.group(1), other=other))
            if kind == "vocabulary":
                if len(head.split()) < 2:   # 이름이 없는 vocabulary 줄(C-40, 발견 4의 이웃. 예전에는 IndexError)
                    raise GoetheError("vocabulary-form", at_line(head), text=head)
                if v.grammar == 2 and v.name is not None:
                    # 둘째 vocabulary 줄(결정 371의 2, C-67). 예전에는 뒤의 이름이 앞의 것을 말없이 덮었다
                    raise GoetheError("vocabulary-form", at_line(head), text=head, form="twice")
                v.name = head.split()[1]
                # 머리의 owner 를 읽는다. 어휘의 초안은 AI 가 내더라도 사람이 문장마다 확정한다(결정 76). 적지 않은 어휘는 예전처럼 읽는다
                # 머리줄의 owner: 마다 본다. 값이 비었거나 human 이 아닌 것이 하나라도 있으면 오류다
                if grammar_mark(head) == "2":   # owner 의 오류가 먼저 나도 블록은 표지대로 새 꼴로 읽는다
                    v.grammar = 2
                for who in re.findall(r"\bowner:[ \t]*(\S*)", head):
                    if re.match(r"(?:owner|grammar):", who):    # 'owner:  grammar: 2' 와 'owner:  grammar:2' 는 값이 빈
                        who = ""        # 것이다. 머리줄의 다음 키를 값으로 적던 것을 고쳤다(평가 반복 8바퀴의 오류 11, C-49)
                    if who != "human":
                        raise GoetheError("vocabulary-owner", at_line(head), name=v.name, owner=who or "(빈칸)")
                v.grammar = grammar_of(grammar_mark(head), at_line(head))
                no_lines(b, kind, v, errs)
                if v.grammar == 2:      # 첫 줄에 덧붙은 글(결정 361의 5, C-66). owner 와 grammar 의 차례는 가리지 않는다
                    rest = head_rest(re.sub(r"\bowner:[ \t]*human(?!\S)", " ", head, count=1), r"vocabulary\s+\w+")
                    if rest:
                        errs.errors.append(GoetheError("vocabulary-form", at_line(head), text=head, form="trailing",
                                                       rest=rest))
            elif kind == "type":
                no_lines(b, kind, v, errs)
                m = re.match(r"type\s+(\w+)\s+is\s+(integer|decimal)\b(.*)$", head)
                if m:
                    v.numeric.add(m.group(1))
                    declared.add(m.group(1))   # 선언이 한계 검사에 걸려도 선언한 이름이다(builtin 오류를 덧붙이지 않음)
                    if v.grammar == 2:   # 새 꼴만 한계를 읽고 검사한다. 옛 꼴은 지금처럼 이름만 읽는다(결정 140)
                        v.broken_types.add(m.group(1))     # 한계를 읽고 나면 뺀다
                        if m.group(2) == "decimal":      # decimal 은 없앴다(결정 146, 1단계의 사가 오류로 올림)
                            raise GoetheError("type-limit", at_line(head), name=m.group(1),
                                              reason=part("type-limit", "decimal"))
                        v.types[m.group(1)] = parse_num_type(m.group(1), m.group(3), head)
                        v.broken_types.discard(m.group(1))
                elif v.grammar == 2:    # 새 꼴의 조건·열거 타입은 식의 종류를 가르는 데만 쓴다(부록의 typedecl). 옛 꼴은 지금처럼 버린다
                    if named:   # 바탕을 읽지 못한 선언도 선언한 이름이다(builtin 오류를 덧붙이지 않음)
                        declared.add(named.group(1))
                    m = re.match(r"type\s+(\w+)\s+is\s+(.*\S)\s*$", head.split("--")[0])
                    base = " ".join(m.group(2).split()) if m else ""     # 낱말 사이의 빈칸 수는 가리지 않는다
                    if glued(base, "one of"):
                        # one of 뒤의 빈칸을 빠뜨린 줄(one ofoffline)과 of 를 빠뜨린 줄(one offline). 예전에는 앞의 여섯 글자를 떼고
                        # 받았다(결정 451의 1, C-85). 두 읽기의 값을 모두 등록해 두어, 그 값을 쓰는 곳에 오류를 덧붙이지 않는다
                        v.numeric.discard(m.group(1))
                        vals = list(dict.fromkeys(x.strip(" .") for text in (base[len("one of"):], base[len("one "):])
                                                  for x in text.split(",") if x.strip(" .")))
                        v.enum_types[m.group(1)] = vals
                        v.enums.update(vals)
                        raise GoetheError("vocab-head", at_line(head), text=head,
                                          reason=part("vocab-head", "one-of-glued", name=m.group(1),
                                                      value=base.split(",")[0].strip()))
                    if base == "yes or no" or base.startswith("one of"):
                        # 선언한 타입이 기본 수 타입의 이름(Count)보다 먼저다. 엔티티와 같다(결정 438의 6, 평가 반복 24바퀴의
                        # 오류 2, C-83)
                        v.numeric.discard(m.group(1))
                    if base == "yes or no":
                        v.bool_types.add(m.group(1))
                    elif base.startswith("one of"):
                        raw = [x.strip() for x in base[len("one of"):].split(",")]
                        vals = [x for x in raw if x]
                        v.enum_types[m.group(1)] = list(dict.fromkeys(vals))   # 값은 한 번씩 등록한다(범위의 values 오류가 받는 값을 한 번씩 적음)
                        v.enums.update(vals)
                        if len(vals) < len(raw):    # 빈 항목(결정 361의 7, C-66). 예전에는 말없이 버렸다. 타입은 등록해 둔다
                            errs.errors.append(GoetheError("vocab-head", at_line(head), text=head,
                                                           reason=part("vocab-head", "one-of-blank")))
                        for x in dict.fromkeys(vals):      # 쉼표를 빠뜨린 값(결정 371의 4, C-67). 필드의 one of 와 같은 규칙이다(field_line_ok)
                            if not re.match(r"^[\w.-]+$", x):
                                errs.errors.append(GoetheError("vocab-head", at_line(head), text=head,
                                                               reason=part("vocab-head", "one-of-word", value=x)))
                        one_of_once(vals, head)
                        no_taken_values(vals, head)
                    else:   # 새 꼴은 읽지 않는 type 줄을 버리지 않는다. 글과 모음은 부록에 있으나 4단계다
                        if named:   # 그 이름을 쓰는 곳은 이 선언의 오류만 낸다(뒤따르는 오류를 내지 않음)
                            v.broken_types.add(named.group(1))
                        later = re.match(r"(text|list of|set of)\b", base)
                        raise GoetheError("vocab-head", at_line(head), text=head,
                                          reason=part("vocab-head", "type-later", base=later.group(1)) if later
                                          else part("vocab-head", "type-form"))
                else:   # 옛 꼴은 읽지 않는 type 줄을 지금처럼 버리되, 아직 받지 않는 글과 모음은 오류다(C-42, 결정 162)
                    later = re.match(r"type\s+\w+\s+is\s+(text|list of|set of)\b", head)
                    if later:
                        raise GoetheError("vocab-head", at_line(head), text=head,
                                          reason=part("vocab-head", "type-later", base=later.group(1)))
            elif kind == "entity":
                if len(head.split()) < 2:
                    for f in b[1:]:     # 이름이 없어도 열거값은 거둔다. 뒤의 식이 덩달아 실패하지 않게
                        ty = f.partition(":")[2].strip()
                        if ty.startswith("one of"):
                            v.enums.update(x.strip() for x in ty[len("one of"):].split(","))
                    raise GoetheError("entity-form", at_line(head), text=head, reason=part("entity-form", "name"))
                ent = Entity(head.split()[1])
                # 범위와 식과 사건의 인자는 엔티티를 소문자 이름으로 가리킨다(ir.Names, parse_world). 소문자로 쓰면 같은 두 엔티티는 오류다
                # (결정 501, C-112. 예전에는 말없이 뒤의 것을 골라, 선언의 차례를 바꾸면 판정이 바뀌었다)
                # 글자까지 같은 이름은 twice 가 본다. vocabulary 줄의 앞(옛 꼴로 읽는 블록)에 적은 것은 전처럼 뒤의 것이 덮는다
                before = v.grammar == 2 and next((e for e in v.entities.values()
                                                  if e.name != ent.name and e.name.lower() == ent.name.lower()), None)
                if before:
                    blurred = True
                    errs.errors.append(GoetheError("vocab-head", at_line(head), text=head, reason=part(
                        "vocab-head", "twice-case", name=ent.name, before=before.name, line=before.line, lookup=ent.name.lower())))
                ent.line = head.no
                v.entities[ent.name] = ent
                if v.grammar == 2:      # 선언한 엔티티가 기본 타입의 이름(Count)보다 먼저다(평가 반복 23바퀴의 오류 7, C-81)
                    declared.add(ent.name)
                    v.numeric.discard(ent.name)
                # 범위 파일의 줄 낱말과 같은 소문자 이름의 엔티티는 인스턴스 줄이 그 줄로 읽힌다(PR #169의 남은 질문 (5)의
                # 10, 권고 (가). world 는 범위의 머리다). 1단계의 사
                if v.grammar == 2 and ent.name.lower() in WORLD_WORDS:
                    errs.errors.append(GoetheError("entity-form", at_line(head), text=head,
                                                   reason=part("entity-form", "world-word", name=ent.name,
                                                               word=ent.name.lower())))
                if v.grammar == 2 and len(head.split()) > 2:    # 엔티티는 등록하고 머리의 오류만 모은다
                    later = re.search(r"\b(created|removed) by\b", head)
                    errs.errors.append(GoetheError("vocab-head", at_line(head), text=head,
                                                   reason=part("vocab-head", "entity-later" if later else "entity-form")))
                elif re.search(r"\b(created|removed) by\b", head):   # 옛 꼴도 아직 받지 않는 꼴은 오류다(C-42, 결정 162)
                    errs.errors.append(GoetheError("vocab-head", at_line(head), text=head,
                                                   reason=part("vocab-head", "entity-later")))
                for f in b[1:]:
                    nm, _, ty = f.partition(":")
                    raw_fields.append((ent, nm.strip(), ty.strip(), f))
            elif kind == "define":
                if v.grammar == 2:
                    # 새 꼴: 매개변수에 타입을 적을 수 있고(부록의 param), 매개변수가 없으면 괄호를 빼도 된다(부록의 define)
                    m = re.match(r"define\s+(\w+)\s*(?:\(([^()]*)\))?\s*(?::\s*(.*\S))?\s*$", head)
                else:
                    m = re.match(r"define\s+(\w+)\(([\w, ]*)\)\s*(?::\s*(.*\S))?", head)
                if not m or (v.grammar == 2 and not m.group(3)):   # 새 꼴의 정의는 결과 타입을 늘 적는다(부록의 define)
                    raise GoetheError("define-form", at_line(head), text=head, reason=part("define-form", "line"))
                result = m.group(3)
                if v.grammar == 2 and "," in result and not re.match(r"one\s+of\b", result):
                    # 1단계의 사(PR #180 남은 질문 4, 결정 221): 결과 타입의 one of 밖의 쉼표 뒤(': Won, between 9 and 1
                    # inclusive')를 예전에는 말없이 버렸다. 정의는 쉼표 앞의 타입으로 읽어 등록해 두고(부르는 곳의 '어휘에
                    # 없는 정의'와 쉼표 뒤까지 읽은 define-result 를 덧붙이지 않음) 이 오류만 모은다
                    errs.errors.append(GoetheError("define-form", at_line(head), text=head,
                                                   reason=part("define-form", "result")))
                    result = result.split(",")[0].strip()
                if v.grammar == 2 and not re.match(r"one\s+of\b", result):   # one of 의 값 목록은 위의 쉼표처럼 그대로
                    # 결과 타입 뒤에 덧붙은 글(': Won junk')을 예전에는 말없이 받았다. 타입의 이름을 못 찾아 한계도 보지
                    # 않았다. 결정 221 의 쉼표처럼 앞의 타입으로 등록해 두고 이 오류만 모은다(결정 246, 8-4 (가))
                    whole = " ".join(result.split())
                    # 여러 낱말의 타입(yes or no, list of X) 바로 뒤에 붙은 문장 부호도 덧붙은 글이다. 첫 낱말만 남기지 않는다
                    kept = re.match(r"(?:yes or no|(?:list of|set of|integer) \w+|\w+)\b", whole)
                    if kept and kept.group(0) != whole:
                        errs.errors.append(GoetheError("define-form", at_line(head), text=head,
                                                       reason=part("define-form", "trailing", type=kept.group(0),
                                                                   rest=whole[kept.end():].strip())))
                        result = kept.group(0)
                body, since, in_body = [], None, False
                for l in b[1:]:
                    if v.grammar == 2:   # 새 꼴의 since 는 식의 꼬리다(부록의 expr). is 뒤의 줄을 모두 본문으로 잇는다
                        if l.startswith("is ") and not in_body:
                            body.append(l[3:])
                            in_body = True
                        elif in_body:
                            body.append(l)
                        else:   # is 앞의 줄을 말없이 버리지 않는다
                            errs.errors.append(GoetheError("vocab-line", at_line(l), text=l, reason=part("vocab-line", "define")))
                    elif l.startswith("since"):
                        words = l.split(None, 1)
                        if len(words) < 2:     # 근거를 적지 않은 since 줄(C-40, 발견 3. 예전에는 IndexError)
                            raise GoetheError("define-form", at_line(l), text=l, reason=part("define-form", "line"))
                        since, in_body = words[1].strip(), False
                    elif l.startswith("is "):
                        body.append(l[3:])
                        in_body = True
                    elif in_body:
                        body.append(l)
                if v.grammar == 2:
                    params = split_params(m.group(2) or "", head)
                else:
                    params = [(p.strip(), None) for p in m.group(2).split(",") if p.strip()]
                raw_defs.append((m.group(1), params, " ".join(body), since, head, result))
            elif kind == "event":
                if v.grammar == 2:
                    # 새 꼴의 사건은 괄호를 늘 적고, 괄호 안에 엔티티의 이름과 이름 붙은 값을 적는다(5절, 부록의 event)
                    m = re.match(r"event\s+(\w+)\s*\(([^()]*)\)\s*$", head)
                    if m is None:
                        raise GoetheError("event-form", at_line(head), text=head)
                    if not EVENT_NAME.match(m.group(1)):    # 예전에는 event 123(basket) 을 받았다(결정 457, C-91)
                        raise GoetheError("event-form", at_line(head), text=head, event=m.group(1), form="name")
                else:
                    m = re.match(r"event\s+(\w+)\s*(?:\(([\w, ]*)\))?", head)
                # event 로 시작하지만 꼴이 틀린 머리(C-40, 발견 4. 예전에는 AttributeError). 머리만 있는 event 줄도
                # 같다(C-42, 평가 반복 2바퀴의 오류 1). goethe-playground 의 test_press 는 본보기를 다른 멈춤으로 바꿨다
                if m is None:
                    raise GoetheError("event-form", at_line(head), text=head)
                eff = None
                for l in b[1:]:
                    if l.startswith("effect:"):
                        text = numbered(l[len("effect:"):].strip(), l.no)
                        if v.grammar == 2 and not text:     # 예전에는 효과가 없는 사건으로 읽었다(평가 반복 23바퀴의 오류 1, C-81)
                            errs.errors.append(GoetheError("effect-syntax", at_line(l), text=l, form="blank"))
                        elif eff is None:
                            eff = text
                        else:   # 예전에는 둘째 줄이 첫째를 말없이 덮었다. 사건은 버리지 않고 오류만 모은다
                            errs.errors.append(GoetheError("effect-twice", at_line(l), event=m.group(1), text=text))
                    elif v.grammar == 2:    # 새 꼴은 effect: 가 아닌 줄(efect: 따위)을 말없이 버리지 않는다
                        errs.errors.append(GoetheError("vocab-line", at_line(l), text=l, reason=part("vocab-line", "event")))
                if v.grammar == 2:
                    params = split_params(m.group(2), head)
                else:
                    params = [(p.strip(), None) for p in (m.group(2) or "").split(",") if p.strip()]
                raw_events.append((m.group(1), params, eff, head))
    if blurred:     # 소문자 이름이 어느 엔티티인지 모르는 채로 나머지를 읽으면 엉뚱한 줄을 탓하므로, 여기까지의 선언의 오류만 낸다
        raise GoetheError.collect(errs.errors).locate(file=rel(path), role="vocabulary")
    for ent, nm, ty, f in raw_fields:
        marked = False
        if v.grammar == 2 and nm and any(nm == n for n, _ in ent.fields):
            # 새 꼴은 같은 필드를 두 번 받지 않는다. 예전에는 뒤의 타입이 한계를 말없이 덮었다(C-42, 결정 162). 앞의 것을 둔다
            errs.errors.append(GoetheError("vocab-line", at_line(f), text=f,
                                           reason=part("vocab-line", "twice", entity=ent.name, field=nm)))
            continue
        if v.grammar == 2:      # 새 꼴은 타입 글의 빈칸 수를 가리지 않는다(one  of …). 옛 꼴은 지금처럼 읽는다
            toks = ty.split()
            marked = toks[-1:] == ["(changes)"]     # 부록: Name ":" Type [ "(changes)" ]. 표지는 타입의 끝에 둔다
            ty = " ".join(toks[:-1] if marked else toks)
            if not field_line_ok(nm, ty, f, declared):    # 필드는 등록하고(뒤따르는 오류를 막음) 줄의 오류만 모은다
                errs.errors.append(GoetheError("vocab-line", at_line(f), text=f, reason=part("vocab-line", "field")))
                if ":" not in f:
                    continue
            elif ty.startswith("one of "):     # 한 one of 안의 겹친 값(결정 167)
                with errs.item():
                    one_of_once([x.strip() for x in ty[len("one of "):].split(",")], f, field=True)
                    no_taken_values([x.strip() for x in ty[len("one of "):].split(",")], f, field=True)
        elif not ty:    # 옛 꼴의 타입이 빈 필드(C-42, 오류 2). 예전에는 글 필드로 읽어 탐색이 TypeError 로 멈췄다
            errs.errors.append(GoetheError("entity-form", at_line(f), text=f,
                                           reason=part("entity-form", "field", entity=ent.name, field=nm)))
        ent.fields.append((nm, field_kind(ty, v)))
        word = type_word(ty, v)
        base = " ".join(ty.split(",")[0].replace("(changes)", " ").split())   # 부록: Name ":" Type [ "(changes)" ]
        if base == "yes or no" or word in v.bool_types:
            v.bool_fields.add((ent.name, nm))      # 조건인 필드(새 꼴의 조건과 수의 자리, numeric.Units)
        elif base.startswith("one of") or word in v.enum_types:
            v.enum_fields.add((ent.name, nm))      # 열거인 필드(is one of 의 왼쪽, numeric.Units)
        if marked:      # 쓰는 곳은 범위의 bound 다
            v.changes.add((ent.name, nm))
        if v.grammar == 2 and word:
            v.field_words[(ent.name, nm)] = word
        if word in v.types:
            v.field_types[(ent.name, nm)] = word
        elif v.grammar == 2 and word in UNBOUNDED and word not in declared:
            with errs.item():
                builtin_type(word, f)
    first_enum = [(e, nm, sp[1]) for e in v.entities.values() for nm, sp in e.fields if sp[0] == "enum"]
    # lifecycle 머리줄이 대상을 적지 않았을 때의 대상(옛 꼴의 머리줄과, lifecycle 절이 없는 기능). bind_subject 가 머리줄로
    # 다시 정한다. 새 꼴의 경로 없는 머리줄은 오류이고 load 는 그때 이 대상으로 검사하지 않는다(f.no_path)
    if first_enum:
        v.subject, v.state_field, v.states = first_enum[0][0].name, first_enum[0][1], first_enum[0][2]
    v.names = Names(v.entities)
    clashed = set()         # 이름이 겹쳐 막은 정의. 그 정의를 지나는 고리는 이름을 바꾼 뒤에 알린다(define_cycle)
    if v.grammar == 2:      # 매개변수 없는 정의는 괄호 없는 이름으로도 부른다(결정 158). 그 이름이 다른 뜻과 겹치면 막는다
        v.names.bare = {nm for nm, raw, *_ in raw_defs if not raw}
        v.names.defined, v.names.path = {nm for nm, *_ in raw_defs}, path       # 오류의 글이 부를 수 있는 이름을 가린다(Parser2.declared, C-113)
        value_names = {}   # 사건의 값의 이름 → 사건(표와 효과가 그 값을 읽는 꼴은 라의 몫)
        for evn, params, _, _ in raw_events:
            for p, ty in params:
                if ty is not None:
                    value_names.setdefault(p, evn)
        for nm, raw, text, since, head, result in raw_defs:
            with errs.item():
                try:
                    bare_name_clash(nm, raw, v, head, value_names)
                except GoetheError:
                    clashed.add(nm)
                    raise
    # 결과 타입에 바로 적은 one of 의 값 → (정의, 그 글). 어휘의 열거 값으로 거두지 않으므로 식에서 읽지 못한다(define_reads 의 글)
    inline = {x.strip(): (d[0], " ".join(d[5].split())) for d in raw_defs if re.match(r"one\s+of\s", d[5] or "")
              for x in re.sub(r"^one\s+of\s", "", d[5]).split(",")}
    for nm, raw, text, since, head, result in raw_defs:
        with errs.item():
            params = [p for p, _ in raw]
            # 옛 꼴은 같은 이름을 두 번 적어도 예전처럼 읽는다(결정 140)
            ptypes = define_params(nm, raw, v, head) if v.grammar == 2 else {p: v.names.lookups.get(p) for p in params}
            e = parse_expr(text, v.enums, head, names=v.names, grammar=v.grammar, cond=False, bound=params)
            check_place(e, "define", at_line(head), name=nm)
            if v.grammar == 2:      # 정의는 인자로 받은 개체의 필드만 읽는다(결정 103, C-37 다)
                define_reads(nm, e, set(params), v, head, {d[0] for d in raw_defs}, inline)
            # 옛 꼴의 뺄셈의 근거(sub-no-since). 새 꼴의 근거는 담는 자리마다 numeric 이 본다(결정 109, 133)
            has_sub = v.grammar == 1 and any(n[0] == "bin" and n[1] == "-" for n in walk(e))
            # ptypes: 매개변수마다 그 엔티티(모르면 None). 옛 꼴과 타입을 적지 않은 매개변수는 지금처럼 이름이
            # 엔티티의 소문자 이름일 때 그 엔티티다. 새 꼴에서 타입을 적으면 그 타입이다(C-37 다)
            v.defines[nm] = {"params": params, "ptypes": ptypes, "expr": e, "since": since, "text": text,
                             "has_sub": has_sub, "line": head.no, "result": result, "head": head}
    if v.grammar == 2:      # 자기 자신을 다시 부르는 정의는 값이 정해지지 않는다(괄호 없는 부름으로 쉽게 생김, 결정 158)
        for nm, d in v.defines.items():
            if nm not in clashed:
                with errs.item():
                    define_cycle(nm, v.defines, d["head"], clashed)
    for nm, d in v.defines.items():
        with errs.item():
            ty = (d["result"] or "").split(",")[0].strip()
            if v.grammar == 2 and ty in UNBOUNDED and ty not in declared:
                builtin_type(ty, d["head"])
            result = " ".join((d["result"] or "").split())
            if v.grammar == 2 and result.startswith("one of"):    # 결정 167. 값을 가르는 것은 열거 타입의 줄과 같다
                items = [x.strip() for x in result[len("one of"):].split(",")]
                vals = [x for x in items if x]
                if len(vals) < len(items):      # 빈 항목(결정 393, C-72. 예전에는 말없이 버렸다). type 줄의 one of 와 같은 규칙이다
                    errs.errors.append(GoetheError("vocab-head", at_line(d["head"]), text=d["head"],
                                                   reason=part("vocab-head", "one-of-blank")))
                for x in dict.fromkeys(vals):      # 쉼표를 빠뜨린 값(결정 387의 7, C-70). type 줄의 one of 와 같은 규칙이다
                    if not re.match(r"^[\w.-]+$", x):
                        errs.errors.append(GoetheError("vocab-head", at_line(d["head"]), text=d["head"],
                                                       reason=part("vocab-head", "one-of-word", value=x)))
                one_of_once(vals, d["head"])
                no_taken_values(vals, d["head"])
            check_define_result(nm, d, v)
    for nm, raw, eff, head in raw_events:
        with errs.item():
            # params 는 사건이 가리키는 엔티티의 이름들(지금처럼), values 는 새 꼴의 이름 붙은 값들이다(5절, C-37 다)
            d = {"params": [p for p, ty in raw if ty is None], "values": [], "effect": None, "line": head.no}
            v.events[nm] = d
            if v.grammar == 2 and (nm in v.enums or nm in ("yes", "no")):
                # 사건의 이름이 그 어휘의 열거 값(상태의 이름 포함)과 같으면 출력("Locked → Locked, emits Locked(t1)")과
                # 글에서 어느 쪽인지 갈리지 않는다. 사건은 등록해 두고(뒤따르는 오류를 막음) 이 오류만 모은다(1단계의 사,
                # 7-1의 (가), 결정 215. 결정 159, 212 와 같은 방침). 옛 꼴은 그대로다(결정 140). 예·아니오 값 yes, no 도
                # 같다(1단계의 사, PR #180 남은 질문 51, 결정 228. 결정 212 와 같은 까닭). 엔티티의 소문자 이름과 필드 이름은
                # 보지 않는다(결정 215의 4)
                what = (part("vocab-head", "clash-enum", value=nm) if nm in v.enums
                        else part("vocab-head", "clash-yesno", value=nm))
                errs.errors.append(GoetheError("vocab-head", at_line(head), text=head,
                                               reason=part("vocab-head", "event-name", name=nm, what=what)))
            if v.grammar == 2:
                try:
                    d["values"] = event_values(nm, raw, v, head, errs)
                except GoetheError:
                    # 인자를 거절한 선언(엔티티를 값 꼴로 적은 c: Counter, 엔티티가 아닌 이름, 두 번 적은 인자 따위)은 그
                    # 선언의 오류만 낸다. 받는 사건의 엔티티 인자(check_received, 결정 222)는 선언을 고친 뒤에 본다
                    d["broken"] = True
                    raise
            if eff:
                m = re.match(r"^(.*\S)\s+(\w+)\s+(increases|decreases)\s+by\s+(.+)$", eff)
                if v.grammar == 2:      # 새 꼴의 대상은 부록의 target: '<개체>.<필드>' 나 '<엔티티> of <경로> <필드>'(#172)
                    m = effect_target(eff)
                if not m:
                    raise GoetheError("effect-syntax", at_line(eff), text=eff)
                try:
                    p = Parser(m.group(1), v.enums, v.names)
                    target = p.term()
                    p.done()
                    if v.grammar == 2:
                        p = Parser2(m.group(4), v.enums, v.names)
                        amount = bare_calls(p.expr(), v.names)
                    else:
                        p = Parser(m.group(4), v.enums, v.names)
                        amount = p.arith()
                    p.done()
                except GoetheError as err:
                    raise err.locate(**at_line(eff))
                for e in (target, amount):
                    check_place(e, "effect", at_line(eff), event=nm)
                # 모르는 상태로 고른 모음(C-112). 기능이 내보내지 않는 사건의 효과는 check_state_filters 가 보지 않으므로 여기서 알린다
                for ename, st in state_filters(amount):
                    if v.grammar == 2 and st not in v.enums:
                        raise GoetheError("unknown-state", at_line(eff), form="collection-effect", event=nm, state=st, entity=ename)
                if v.grammar == 2 and any(n[0] == "since" for n in walk(amount)):
                    # 효과의 근거는 어휘에 적지 않는다. 내보내는 행의 when 이 근거다(결정 169, C-37 라)
                    raise GoetheError("effect-target", at_line(eff), text=eff, reason=part("effect-target", "since"))
                d["effect"] = {"target": target, "field": m.group(2),
                               "sign": 1 if m.group(3) == "increases" else -1,
                               "amount": amount, "kind": None, "text": eff}
    if own:
        errs.check()
    return v


class _EffectParts:
    """새 꼴의 효과를 옛 꼴의 정규식과 같은 자리(대상 식, 필드, 증감, 양)로 가른 것."""
    def __init__(self, target, field, word, amount):
        self._g = (None, target, field, word, amount)

    def group(self, i):
        return self._g[i]


def effect_target(eff):
    """새 꼴의 효과 '<대상> increases by <양>' 의 대상을 부록의 target(Path | Name "of" Path Name)으로 읽는다(PR #172의 남은
    질문 (2)11의 권고). '<개체>.<필드>' 는 마지막 점 뒤가 필드이고, '<엔티티> of <경로> <필드>' 는 마지막 낱말이 필드다.
    옛 꼴처럼 빈칸으로 가른 '<개체> <필드>' 는 새 꼴의 대상이 아니므로 오류다(effect-target 의 form)."""
    m = re.match(r"^(.*\S)\s+(increases|decreases)\s+by\s+(.+)$", eff)
    if not m:
        return None
    target = " ".join(m.group(1).split())
    lookup = re.match(r"^(\w+\s+of\s+\S+)\s+(\w+)$", target)
    path = re.match(r"^(\w+(?:\.\w+)*)\.(\w+)$", target)
    if lookup:
        return _EffectParts(lookup.group(1), lookup.group(2), m.group(2), m.group(3))
    if path:
        return _EffectParts(path.group(1), path.group(2), m.group(2), m.group(3))
    raise GoetheError("effect-target", at_line(eff), text=eff, reason=part("effect-target", "form"))


# ───────────────────────── 어휘의 새 꼴 (C-37 다) ─────────────────────────

HEADS = ("vocabulary", "type", "entity", "define", "event")


def head_kind(head, grammar):
    """어휘의 블록 머리가 무엇의 머리인가. 옛 꼴은 지금처럼 접두로 가르고 모르는 머리는 None(버림)이다(결정 140).
    새 꼴은 첫 낱말로 가른다. 머리 낱말이 아닌 낱말(eventually, defineX 따위)과 아직 받지 않는 record 는 오류다
    (PR #168 이 다로 넘긴 것). 블록은 차례로 읽으므로, 새 꼴의 표지는 vocabulary 줄 뒤의 블록부터 적용된다."""
    if grammar != 2:
        if head.split()[:1] == ["record"]:   # 옛 꼴도 아직 받지 않는 record 를 말없이 버리지 않는다(C-42, 결정 162)
            raise GoetheError("vocab-head", at_line(head), text=head, reason=part("vocab-head", "record"))
        return next((h for h in HEADS if head.startswith(h)), None)
    word = head.split()[0]      # 빈칸까지가 머리 낱말이다(entity-x, type: 따위는 머리가 아님)
    if word in HEADS:
        return word
    raise GoetheError("vocab-head", at_line(head), text=head,
                      reason=part("vocab-head", "record" if word == "record" else "unknown", word=word))


def one_of_once(vals, line, field=False):
    """새 꼴에서 한 one of 안의 값은 한 번씩 적는다(C-42, 결정 167). 서로 다른 one of 가 같은 값을 쓰는 것은 받는다.
    오류는 그 one of 가 있는 줄의 것이다: 열거 타입과 정의의 머리는 vocab-head, 필드(field)는 vocab-line 이다."""
    for k, x in enumerate(vals):
        if x in vals[:k] and field:
            raise GoetheError("vocab-line", at_line(line), text=line, reason=part("vocab-line", "one-of-twice", value=x))
        if x in vals[:k]:
            raise GoetheError("vocab-head", at_line(line), text=line, reason=part("vocab-head", "one-of-twice", value=x))


def no_taken_values(vals, line, field=False):
    """새 꼴에서 열거 값의 이름으로 yes, no, any 를 쓰지 않는다. 새 꼴의 식은 yes 와 no 를 예·아니오의 값으로 읽어(결정 161의 1)
    같은 이름의 열거 값과 자리마다 다르게 읽히므로, 인스턴스 이름과 매개변수 없는 정의의 이름(결정 186)과 같은 까닭으로 선언에서
    막는다(결정 196, 평가 반복 3바퀴의 남은 질문 D-31). any 는 결정표의 칸에서 그 식을 보지 않는다는 말이라, 그 이름의 값을 적은
    행이 말없이 모든 값을 덮어 빈틈이 통과했다(결정 500, 평가 반복 56바퀴의 56-3). 자리와 코드는 one_of_once 와 같다(열거
    타입과 정의의 머리는 vocab-head, 필드는 vocab-line). 옛 꼴은 그대로다(결정 140)."""
    for x in vals:
        if x not in ("yes", "no", "any"):
            continue
        piece = "enum-any" if x == "any" else "enum-yesno"
        if field:
            raise GoetheError("vocab-line", at_line(line), text=line, reason=part("vocab-line", piece, value=x))
        raise GoetheError("vocab-head", at_line(line), text=line, reason=part("vocab-head", piece, value=x))


def no_lines(b, kind, v, errs):
    """새 꼴의 vocabulary 와 type 블록은 머리 한 줄이다. 그 아래의 줄을 말없이 버리지 않는다."""
    if v.grammar == 2:
        for l in b[1:]:
            errs.errors.append(GoetheError("vocab-line", at_line(l), text=l, reason=part("vocab-line", "none", head=kind)))


def field_line_ok(nm, ty, f, declared=()):
    """새 꼴의 필드 줄이 부록의 꼴(Name ":" Type)인가. 타입은 이름, yes or no, one of …, list of <이름> 이고, 한계 없는 수의
    낱말(integer, Count 따위)은 뒤의 builtin 오류가 맡는다. 어휘가 선언한 이름(declared. Count 를 선언한 어휘)이면 그 오류가
    나지 않으므로, 뒤에 덧붙은 글(Count at most 1)을 여느 타입처럼 여기서 막는다(결정 361의 6, C-66. 예전에는 말없이 버렸다)."""
    if ":" not in f or not re.match(r"^\w+$", nm):
        return False
    words = ty.split()
    if re.match(r"^\w+$", ty) or ty == "yes or no" or re.match(r"^list of \w+$", ty):
        return True
    if words and words[0] in UNBOUNDED and words[0] not in declared:
        return True
    if ty.startswith("one of "):
        return all(re.match(r"^[\w.-]+$", x.strip()) for x in ty[len("one of "):].split(","))
    return False


def split_params(text, head):
    """새 꼴의 괄호 안 'p, q: T, …' → [(이름, 타입 글 또는 None)]. 타입은 쉼표 앞까지이고 낱말 사이의 빈칸은 하나로 본다.
    이름이 낱말이 아닌 인자는 그 머리의 해석 오류다."""
    out = []
    for piece in [x.strip() for x in text.split(",")] if text.strip() else []:
        name, colon, ty = piece.partition(":")
        name = name.strip()
        if not re.match(r"^[A-Za-z_]\w*$", name) or (colon and not ty.strip()):
            if head.startswith("event"):
                raise GoetheError("event-form", at_line(head), text=head)
            raise GoetheError("define-form", at_line(head), text=head, reason=part("define-form", "line"))
        out.append((name, " ".join(ty.split()) if colon else None))
    return out


def value_type_problem(ty, v):
    """사건의 값의 타입 글 ty 의 문제(event-value 의 이유 조각의 열쇠) 또는 None. 받는 것은 선언한 수·조건·열거 타입의
    이름과 yes or no 다. 괄호 안에서는 쉼표가 인자를 가르므로 one of 와 한계는 이름을 붙여 선언해 쓴다."""
    if ty in v.types or ty in v.bool_types or ty in v.enum_types or ty == "yes or no":
        return None
    if ty in v.entities:
        return "entity"
    first = type_word(ty, v)
    if ty.startswith("one of") or first in v.types or first in v.bool_types or first in v.enum_types:
        return "inline"     # 선언한 타입의 이름 뒤에 한계 따위를 덧붙인 글도 괄호 안에 적는 한계다
    if first in UNBOUNDED or first in v.numeric:
        # integer KRW 처럼 한계를 적지 않은 수는 한계가 없고, 한계를 적었으면 괄호 안에 적는 한계다
        return "inline" if re.search(r"\b(between|at least|at most|step|one of)\b", ty) else "builtin"
    if first == "text" or ty.startswith(("list of", "set of")):
        return "not-yet"
    return "unknown"


def event_values(event, raw, v, head, errs=None):
    """새 꼴의 사건의 이름 붙은 값 [{name, type, line}](5절). 엔티티 인자는 이름만 적는다.

    errs(Collect)를 주면 값의 이름이 yes, no, 열거 값과 겹치는 오류(clash, 결정 212)는 거기에 모으고 그 값은 "clash" 표지를
    달아 목록에 둔다. 선언된 값이므로 그 사건을 내보내는 행에 '인자가 아니다'를 덧붙이지 않는다. 표지 단 값은 행이 받은 값으로
    묶지 않는다(table.row_values. 행은 그 이름을 예전처럼 열거 값이나 yes, no 로 읽는다). 주지 않으면 그 오류에서 멈춘다."""
    seen, out = set(), []
    for name, ty in raw:
        clash = False
        if name in seen:
            raise GoetheError("event-value", at_line(head), event=event, name=name, reason=part("event-value", "twice"))
        seen.add(name)
        if ty is None:
            if v.names.lookups.get(name) is None:   # 이름만 적은 인자는 사건이 가리키는 엔티티다(5절)
                raise GoetheError("event-value", at_line(head), event=event, name=name,
                                  reason=part("event-value", "not-entity", name=name))
            continue
        # 받은 값의 이름은 행에서 그 값을 가리킨다. yes, no, 열거 값과 같으면 식에서 어느 쪽인지 갈리지 않는다(1단계의 사,
        # 5-2. 결정 159, 186, 196과 같은 방침)
        if name in ("yes", "no") or name in v.enums:
            err = GoetheError("event-value", at_line(head), event=event, name=name,
                              reason=part("event-value", "clash", what=part("vocab-head", "clash-yesno", value=name)
                                          if name in ("yes", "no") else part("vocab-head", "clash-enum", value=name)))
            if errs is None:
                raise err
            errs.errors.append(err)
            clash = True
        if ty in v.broken_types:    # 선언이 틀린 타입은 그 선언의 오류만 낸다
            continue
        why = value_type_problem(ty, v)
        if why:
            raise GoetheError("event-value", at_line(head), event=event, name=name, type=ty,
                              reason=part("event-value", why, type=ty))
        out.append(dict({"name": name, "type": ty, "line": head.no}, **({"clash": True} if clash else {})))
    return out


def define_params(name, raw, v, head):
    """정의의 매개변수마다 그 엔티티 {매개변수: 엔티티 또는 None}. 타입을 적지 않으면 지금처럼 이름이 엔티티의 소문자
    이름일 때 그 엔티티다. 새 꼴에서 타입을 적으면 그 타입이고, 엔티티가 아닌 타입은 아직 받지 않는다(결정 103)."""
    out = {}
    for p, ty in raw:
        if p in out:
            raise GoetheError("define-param", at_line(head), name=name, param=p, reason=part("define-param", "twice"))
        if ty is None:
            out[p] = v.names.lookups.get(p)
            if out[p] is None:      # 타입 없는 매개변수가 값 매개변수로 몰래 쓰이지 않게(결정 103)
                raise GoetheError("define-param", at_line(head), name=name, param=p,
                                  reason=part("define-param", "untyped", param=p))
        elif ty in v.entities:
            out[p] = ty
        elif ty in v.broken_types:      # 선언이 틀리거나 아직 읽지 않는 타입은 그 선언의 오류만 낸다
            out[p] = None
        else:
            why = "unknown" if value_type_problem(ty, v) in ("unknown", "entity") else "value"
            raise GoetheError("define-param", at_line(head), name=name, param=p, type=ty,
                              reason=part("define-param", why, type=ty))
    return out


def define_reads(name, e, bound, v, head, defs=(), inline=()):
    """새 꼴의 정의가 인자로 받은 개체의 필드만 읽는지(결정 103). count of 와 now, 모든 개체의 모음, 매개변수가 아닌 이름
    (범위의 인스턴스 이름 따위)은 오류다. 매개변수의 경로에서 찾아가는 조회(stock of line.sku)는 지금처럼 받는다(15절)."""
    def bad(why, **kw):
        return GoetheError("define-reads", at_line(head), name=name, reason=part("define-reads", why, **kw))

    def visit(x, names):
        if isinstance(x, list):
            for y in x:
                visit(y, names)
            return
        if not isinstance(x, tuple):
            return
        tag = x[0]
        if tag == "count":
            raise bad("count")
        if tag == "var":
            if x[1] == "now" and x[1] not in names:
                raise bad("now")
            # 매개변수 없는 정의의 괄호 없는 이름은 읽을 때 호출로 바뀌어 여기에 오지 않는다(결정 158). 매개변수가 있는 정의의
            # 괄호 없는 이름은 기능에서처럼 모르는 이름이다. 같은 이름의 열거 값은 기능의 식에서처럼 열거 값이다(결정 159의 3,
            # 평가 반복 24바퀴의 오류 1, C-83)
            if x[1] in defs and x[1] not in names and x[1] not in v.enums:
                raise GoetheError("unknown-name", at_line(head), name=x[1])
            # yes, no 를 어떻게 읽는지는 결정 103 의 일이 아니라 지금처럼 둔다(검토의 발견)
            if x[1] not in names and x[1] not in v.enums and x[1] in inline:
                # 예전에는 어휘에 적힌 값인데 매개변수가 아닌 이름이라고만 했다(결정 451의 3, C-85)
                owner, result = inline[x[1]]
                raise GoetheError("define-reads", at_line(head), name=name, form="inline-value", text=x[1], owner=owner,
                                  result=result)
            if x[1] not in names and x[1] not in v.enums and x[1] not in ("yes", "no"):
                raise bad("name", text=x[1])
            return
        if tag == "ents":
            raise bad("collection", entity=x[1])
        if tag in ("forall", "forsome"):
            visit(x[2], names)
            visit(x[3], names | {x[1]})
            return
        if tag == "sum":
            visit(x[3], names)
            visit([x[1], x[4]], names | {x[2]})
            return
        for y in x[1:]:
            visit(y, names)
    visit(e, set(bound))


NUM = r"-?\d+(?:\.\d+)?"


UNBOUNDED = NUMERIC | {"integer", "decimal"}    # 새 꼴에서 선언 없이 필드나 결과에 쓸 수 없는 수의 낱말


def builtin_type(name, line):
    """새 꼴에서 선언 없이 쓴 기본 수 타입(Count)은 한계가 없어 담는 자리의 한계와 근거를 볼 수 없다(결정 109, 146)."""
    raise GoetheError("type-limit", at_line(line), name=name, reason=part("type-limit", "builtin", name=name))


def parse_num_type(name, rest, head):
    """새 꼴의 수 타입 'type <이름> is integer [<단위>] {, <한계>}' 의 단위와 한계(C-37 나, 결정 109, 143, 145, 146).

    한계는 at least, at most, between … and … inclusive, step, one of 이다(부록의 limit). 한계 없는 정수는 선언할 수 없으므로
    아래와 위 한계가 함께 있어야 한다(4절). step 과 한계는 정수이고 step 은 1 이상이다. step 의 눈금은 0 에서 세므로 적은
    한계는 step 의 배수다(결정 155). one of 의 값은 step 의 눈금 위에 있고 적은 다른 한계 안이다(결정 157). one of 를 적은
    타입의 값은 one of 의 값이므로 그 한계(lo, hi)는 적는 차례와 상관없이 one of 의 가장 작은 값과 가장 큰 값이다. 같은
    한계(아래 한계, 위 한계, step, one of)를 두 번 적으면 막는다(결정 160). decimal 은 부르는 쪽(parse_vocab)이 오류로 멈춘다(결정 146)."""
    def bad(why, **kw):
        return GoetheError("type-limit", at_line(head), name=name, reason=part("type-limit", why, **kw))

    def number(text, what):
        if "." in text:
            raise bad("fraction", what=what, value=text)
        return whole(text, at_line(head))

    unit, _, tail = rest.strip().partition(",")
    unit = unit.strip() or None
    if unit is not None and not re.match(r"^[A-Za-z_]\w*$", unit):
        raise bad("form", text=unit)
    items = [x.strip() for x in tail.split(",")] if tail.strip() else []
    values = None
    limits = {}     # 적은 한계(at least, at most, between)
    step, i = 1, 0
    seen = set()

    def once(*whats):   # 같은 한계는 한 번만 적는다
        for w in whats:
            if w in seen:
                raise bad("twice", what=part("type-limit", w))
            seen.add(w)

    while i < len(items):
        x = items[i]
        i += 1
        m = re.match(rf"^(at least|at most|step)\s+({NUM})$", x)
        mb = re.match(rf"^between\s+({NUM})\s+and\s+({NUM})\s+inclusive$", x)
        mo = re.match(rf"^one of\s+({NUM})$", x)
        if m and m.group(1) == "step":
            once("step-word")
            step = number(m.group(2), "step")
            if step < 1:
                raise bad("step", step=step)
        elif m:
            which = "lower" if m.group(1) == "at least" else "upper"
            once(which)
            limits[which] = number(m.group(2), part("type-limit", which))
        elif mb:
            once("lower", "upper")
            limits.update(lower=number(mb.group(1), part("type-limit", "lower")),
                          upper=number(mb.group(2), part("type-limit", "upper")))
        elif mo:
            once("one-of")
            values = [number(mo.group(1), part("type-limit", "member"))]
            while i < len(items) and re.match(rf"^{NUM}$", items[i]):   # one of 의 값은 쉼표로 이어진다
                values.append(number(items[i], part("type-limit", "member")))
                i += 1
        else:
            raise bad("form", text=x)
    if not values and len(limits) < 2:
        raise bad("unbounded")
    for k, x in enumerate(values or ()):    # 한 one of 안의 겹친 값(결정 167)
        if x in values[:k]:
            raise bad("one-of-twice", value=x)
    if len(limits) == 2 and limits["lower"] > limits["upper"]:
        raise bad("order", lo=limits["lower"], hi=limits["upper"])
    for x in values or ():      # one of 의 값은 step 의 눈금 위에 있고 적은 다른 한계 안이다(결정 157)
        if x % step:
            raise bad("grid", what=part("type-limit", "member"), value=x, step=step)
        if x < limits.get("lower", x) or x > limits.get("upper", x):
            which = "lower" if x < limits.get("lower", x) else "upper"
            raise bad("outside", value=x, what=part("type-limit", which), limit=limits[which])
    for which in ("lower", "upper"):    # step 의 눈금은 0 에서 센다. 적은 한계도 step 의 배수다(결정 155)
        if which in limits and limits[which] % step:
            raise bad("grid", what=part("type-limit", which), value=limits[which], step=step)
    lo, hi = (min(values), max(values)) if values else (limits["lower"], limits["upper"])
    return NumType(name, unit, lo, hi, step, tuple(values) if values else None, head.no)


def type_word(ty, v):
    """타입 글이 가리키는 이름(첫 낱말). 새 꼴의 낱말이 여럿인 타입(yes or no, one of …, list of …)은 이름이 아니라 "" 다. 예전에는
    그 첫 낱말과 같은 이름으로 선언한 타입이나 엔티티(type one is …, entity yes)로 읽었다(결정 451의 2, C-85)."""
    words = ty.split(",")[0].split()    # "Count, at least 0" 의 제약은 타입이 아니다
    if v.grammar == 2 and (words == ["yes", "or", "no"] or words[:2] in (["one", "of"], ["list", "of"], ["set", "of"])):
        return ""
    return words[0] if words else ""


def field_kind(ty, v):
    """어휘의 필드 타입 글을 ir.Entity 의 종류로 바꾼다."""
    if ty.startswith("one of"):
        vals = [x.strip() for x in ty[len("one of"):].split(",")]
        v.enums.update(vals)
        return ("enum", vals)
    if ty.startswith("list of"):
        return ("list", ty[len("list of"):].split(",")[0].strip())
    head = type_word(ty, v)
    if head in v.numeric:
        return ("num",)
    if head in v.entities:
        return ("ref", head)
    return ("name",)


def result_kind(result, v):
    """정의의 결과 타입 글의 종류: number, condition, value. 필드의 타입을 읽는 field_kind 와 같은 규칙이다."""
    if " ".join(result.split()) == "yes or no" or result.strip() in v.bool_types:   # 빈칸 수는 가리지 않는다
        return "condition"
    if result.startswith(("one of", "list of")):   # field_kind 가 열거값을 거두지 않게 먼저 가른다
        return "value"
    return "number" if field_kind(result, v) == ("num",) else "value"


def expr_kind(e, env, v, seen=()):
    """식 e 의 종류: number, condition, value, 또는 알 수 없으면 None. env 는 {변수: 엔티티 또는 None} 이다.

    정의의 결과 타입과 본문을 견주는 데만 쓴다(check_define_result). 확실히 아는 것만 답한다."""
    k = e[0]
    if k in ("num", "bin", "count", "sum", "times", "div", "rem", "larger", "smaller"):
        return "number"
    if k in ("as", "since"):     # 새 꼴의 꼬리는 식의 종류를 바꾸지 않는다(C-37 나)
        return expr_kind(e[1], env, v, seen)
    if k in ("cmp", "oneof", "not", "and", "or", "forall", "forsome", "implies", "iff", "between"):
        return "condition"
    if k == "lookup":
        return "value"
    if k == "call":
        d = v.defines.get(e[1])
        if d is None or e[1] in seen:
            return None
        if d.get("result"):
            return result_kind(d["result"], v)
        return expr_kind(d["expr"], param_kinds(d, v), v, seen + (e[1],))
    if k == "var":
        return "value" if env.get(e[1]) or e[1] in v.enums else None
    if k == "field":
        owner = expr_entity(e[1], env, v)
        sp = v.entities[owner].spec(e[2]) if owner else None
        if sp is None:      # 개체의 .id 는 이름을 담는 필드와 같다(결정 423, C-77)
            return "value" if v.grammar == 2 and owner and e[2] == "id" else None
        if v.grammar == 2 and (owner, e[2]) in v.bool_fields:   # 새 꼴의 yes or no 필드는 예·아니오 값이다(결정 161)
            return "yesno"
        return "number" if sp[0] == "num" else "value"
    return None


def expr_entity(e, env, v):
    """경로 식 e 가 가리키는 엔티티의 이름. 알 수 없으면 None."""
    if e[0] == "var":
        return env.get(e[1])
    if e[0] == "field":
        owner = expr_entity(e[1], env, v)
        sp = v.entities[owner].spec(e[2]) if owner else None
        return sp[1] if sp and sp[0] == "ref" else None
    return None


def check_define_result(name, d, v):
    """정의의 결과 타입(': Count', ': yes or no')을 읽어 본문의 종류와 견준다. 예전에는 읽지 않고 버렸다.

    매개변수는 이름이 엔티티의 소문자 이름이면(stock, order) 그 엔티티로 읽는다(model.Model.entities_for 와 같다).
    결과 타입을 적지 않았거나 본문의 종류를 알 수 없으면 판정하지 않는다."""
    if not d.get("result"):
        return
    want = result_kind(d["result"], v)
    body = d["expr"]
    while body[0] == "since":       # 근거를 붙인 값(no since I1)도 그 값으로 본다(numeric.Units.yes_word 와 같다)
        body = body[1]
    if v.grammar == 2 and want == "condition" and body[0] == "var" and body[1] in ("yes", "no") and body[1] not in d["params"]:
        # 새 꼴의 조건의 정의의 본문에 쓴 맨 yes, no 는 조건이 아니다. 부록의 cond 에 맨 값이 없어 다른 조건의 자리(표의
        # when, 문장, and·not·whenever 의 항)와 같은 오류로 막는다(평가 반복 4바퀴의 오류 1). 예전에는 견주지 않고 받아,
        # 탐색이 no 도 참으로 평가했다
        raise GoetheError("expr-kind", at_line(d["head"]), reason=part("expr-kind", "condition", text=show(body)))
    if v.grammar == 2 and want == "condition" and yesno_call(v, body):
        # 예·아니오를 내는 부름 하나를 그대로 본문으로 적은 것도 맨 부름이다(결정 260의 2). 아래의 맨 경로와 같은 오류다
        raise GoetheError("expr-kind", at_line(d["head"]), reason=bare_reason(body))
    got = expr_kind(d["expr"], param_kinds(d, v), v, (name,))
    if got == "yesno":      # 예·아니오 값을 그대로 돌려주는 조건의 정의는 맨 경로의 조건이다(결정 161, numeric.Units.cond)
        if want == "condition":
            raise GoetheError("expr-kind", at_line(d["head"]), reason=bare_reason(d["expr"]))
        got = "condition"   # 수나 이름의 결과에는 예·아니오 값을 담지 않는다(C-42 전과 같은 define-result)
    if got is not None and got != want:
        raise GoetheError("define-result", at_line(d["head"]), name=name, result=d["result"],
                          expect=part("define-result", want), got=part("define-result", got))
    if v.grammar == 2 and want == "value" and got in ("value", None):    # 새 꼴은 수가 아닌 값을 열거와 개체로 더 가른다(numeric.Units 와 같다)
        env = param_kinds(d, v)
        a, b = value_sort(d["result"], v), body_sort(d["expr"], env, v)
        if None not in (a, b) and a != b:
            raise GoetheError("define-result", at_line(d["head"]), name=name, result=d["result"],
                              expect=sort_part(a), got=sort_part(b))
        if a == b == "enum":
            define_values(name, d, v, env)


def define_values(name, d, v, env):
    """결과가 열거인 정의의 본문이 내는 값은 모두 그 결과 타입의 값이다(결정 453, C-86). 견주는 법은 becomes 와 사건에 싣는 값의 것(numeric.Units.enum_fits)이다.
    예전에는 열거인지까지만 보아, 다른 열거의 값을 내는 정의를 받았다. 쉼표를 빠뜨린 결과 타입은 그 오류가 따로 알리므로 여기서 견주지 않는다."""
    u = Units(v, at_line(d["head"]))
    want, got = result_values(d["result"], v), u.enum_values(d["expr"], env)
    if u.enum_fits(d["expr"], env, want) or any(not re.match(r"^[\w.-]+$", x) for x in [*want, *got]):
        return
    raise GoetheError("define-result", at_line(d["head"]), form="enum-value" if u.bare_enum(d["expr"], env) else "enum-values", name=name,
                      result=d["result"], text=show(d["expr"]), values=", ".join(want), got=", ".join(got))


def result_values(result, v):
    """열거인 결과 타입의 값들. 선언이 틀려 값을 모르는 타입이면 None 이다."""
    whole = " ".join(result.split())
    if whole.startswith("one of"):
        got = [x.strip() for x in whole[len("one of"):].split(",")]
        return got if all(got) else None
    return v.enum_types.get(whole.split(",")[0].strip())


def value_sort(result, v):
    """새 꼴의 결과 타입이 가리키는 수가 아닌 값의 갈래: "enum", 엔티티 이름, "list of <항목>", 이름의 타입이면 "other", 또는 알 수 없으면 None."""
    whole = " ".join(result.split())      # 낱말 사이의 빈칸 수는 가리지 않는다
    base = whole.split(",")[0].strip()
    if whole.startswith("one of") or base in v.enum_types:
        return "enum"
    if base in v.entities:
        return base
    if whole.startswith("list of "):
        return "list of " + whole[len("list of "):].split(",")[0].strip()
    return "other" if whole.startswith("list of") or field_kind(base, v) == ("name",) else None


def body_sort(e, env, v):
    """정의의 본문이 내는 수가 아닌 값의 갈래(value_sort 와 같은 말). 경로, 변수, 호출만 답한다."""
    while e[0] == "since":
        e = e[1]
    if e[0] == "lookup":     # <엔티티> of <경로>
        return e[1]
    if e[0] == "var":
        if env.get(e[1]):
            return env[e[1]]
        if e[1] in ("yes", "no") and e[1] not in env and e[1] not in v.enums:      # 예·아니오 값(결정 453. 예전에는 모른다고 보아 받았다)
            return "yesno"
        return "enum" if e[1] not in env and e[1] in v.enums else None
    if e[0] == "field":
        owner = expr_entity(e[1], env, v)
        sp = v.entities[owner].spec(e[2]) if owner else None
        if sp is None:
            return "other" if owner and e[2] == "id" else None
        if sp[0] == "enum" or (owner, e[2]) in v.enum_fields:
            return "enum"
        if sp[0] == "ref":
            return sp[1]
        if sp[0] == "list":
            return f"list of {sp[1]}"
        return "other" if sp[0] == "name" and (owner, e[2]) not in v.bool_fields else None
    if e[0] == "call" and v.defines.get(e[1], {}).get("result"):
        return value_sort(v.defines[e[1]]["result"], v)
    return None


def sort_part(s):
    if s in ("enum", "other", "yesno"):
        return part("define-result", s)
    if s.startswith("list of "):
        return part("define-result", "list", entity=s[len("list of "):])
    return part("define-result", "entity", entity=s)


def bind_subject(vocab, feat, later=None):
    """lifecycle 머리줄의 대상을 어휘에 묶고, 사건의 효과가 바꾸는 필드를 정한다.

    later(목록)를 주면 효과의 대상 엔티티를 정한 뒤의 검사(새 꼴의 effect-target 의 changes, own)의 오류는 멈추지 않고
    거기에 모은다. 대상은 이미 정해졌으므로 부르는 쪽(load)이 범위와 행의 오류와 함께 낸다. 다른 오류가 있으면 지금처럼
    모두 함께 낸다(그때 later 는 비어 있다)."""
    if getattr(feat, "table", "lifecycle") == "reactions" and feat.subject is not None:
        # 상태 없는 feature(결정 102, C-37 라): 엔티티에 상태 필드가 없어도 된다. 펼친 꼴의 칸은 머무는 자리 하나다
        from .table import REST
        ename = feat.subject[0]
        if ename not in vocab.entities:
            raise GoetheError("unknown-subject", {"file": rel(feat.path), "role": "feature", "section": "reactions",
                                                  "line": feat.section_lines.get("reactions")}, table="reactions", subject=ename)
        vocab.subject, vocab.state_field, vocab.states = ename, None, [REST]
        feat.resting = [REST]
    elif feat.subject is not None:
        ename, field = feat.subject
        ent = vocab.entities.get(ename)
        sp = ent.spec(field) if ent else None
        states = sp[1] if sp is not None and sp[0] == "enum" else None
        if states is None and vocab.grammar == 2 and sp is not None:
            # 새 꼴은 이름 붙은 열거 타입(4절)의 필드도 생애 주기 필드로 받는다(결정 176). 상태의 차례는 type 줄의 차례다
            named = vocab.enum_types.get(vocab.field_words.get((ename, field)))
            states = list(named) if named is not None else None
        if states is None:
            # 어휘에 있으나 one of 가 아닌 필드는 없다고 하지 않는다(평가 반복 23바퀴의 오류 4, C-81)
            raise GoetheError("unknown-subject", {"file": rel(feat.path), "role": "feature", "section": "lifecycle",
                                                  "line": feat.section_lines.get("lifecycle")},
                              table="lifecycle", subject=f"{ename}.{field}", **({"form": "not-one-of"} if sp is not None else {}))
        vocab.subject, vocab.state_field, vocab.states = ename, field, states
    if vocab.subject is None:
        # 표가 없는 기능이고 어휘에 one of 필드도 없다. 빠진 것은 표이므로 닫힘 검사와 같은 글로 알린다(평가 반복 23바퀴의 오류 4,
        # C-81. 예전에는 어휘에 one of 필드가 없다고 해, 사람이 확정한 어휘를 고치라는 말이 되었다)
        raise GoetheError("missing-section", {"file": rel(feat.path), "role": "feature", "section": "lifecycle"},
                          section="lifecycle", form="table")
    vocab.subject_var = vocab.subject.lower()
    subj = vocab.entities[vocab.subject]
    vat = {"file": rel(vocab.path), "role": "vocabulary"}
    for nm, sp in [f for e in vocab.entities.values() for f in e.fields]:
        if sp[0] == "list" and sp[1] not in vocab.entities:
            raise GoetheError("unknown-list-entity", vat, field=nm, entity=sp[1])
    lst = subj.list_field()
    elem = vocab.entities[subj.spec(lst)[1]].name if lst else None
    vocab.dynamic, vocab.unmarked = [], []      # unmarked 는 효과의 필드에 (changes) 를 붙이라는 오류마다 (오류, 자리)다
    errs, held = Collect(), []
    for evn, d in vocab.events.items():
        eff = d["effect"]
        if not eff:
            continue
        with errs.item():
            if getattr(feat, "new_table", False):
                # 새 꼴의 표는 내보내는 사건의 엔티티 인자를 이름으로 묶는다(결정 113). 효과의 인자도 이름이 가리키는
                # 엔티티다(독립 검토. 예전에는 차례로 묶어 'Noted(stock)' 의 stock 이 대상이 되었다)
                binds = {vocab.subject_var: vocab.subject}
                binds.update({p: vocab.names.lookups.get(p) for p in d["params"]})
            else:   # 6칸 행의 걸음(core.expand_emit)은 차례로 묶는다: 첫 인자는 대상, 줄마다면 둘째 인자와 line 은 그 줄
                binds = {vocab.subject_var: vocab.subject, "line": elem}
                if d["params"]:
                    binds[d["params"][0]] = vocab.subject
                if len(d["params"]) > 1:
                    binds[d["params"][1]] = elem
            kind = target_kind(eff["target"], binds, vocab)
            sp = vocab.entities[kind].spec(eff["field"]) if kind else None
            at = dict(vat, line=getattr(eff["text"], "no", None))
            if kind is None or sp is None or sp[0] != "num":
                raise GoetheError("effect-target", at, text=eff["text"], reason=part("effect-target", "not-numeric"))
            if kind == elem:
                raise GoetheError("effect-target", at, text=eff["text"], reason=part("effect-target", "item"))
            if vocab.grammar == 2:      # PR #172의 남은 질문 (3)5, (5)5의 권고(1단계의 사)
                why = None      # (changes) 를 붙이라는 글은 붙이면 풀리는 효과에만 한다(C-111. 예전에는 먼저 보았다)
                if kind == vocab.subject and evn in getattr(feat, "emitted", ()):
                    from .table import is_subject       # 대상 자신이면 does 로 바꾸고, 다른 인스턴스는 아직 바꾸지 못한다(59-1)
                    own = is_subject(eff["target"], vocab.subject_var, kind)
                    why = part("effect-target", "own" if own else "another", entity=kind, event=evn)
                elif (kind, eff["field"]) not in vocab.changes:
                    why = part("effect-target", "changes", entity=kind, field=eff["field"])
                    eff["unmarked"] = kind      # 담는 양이 맞는지는 check_new_form 이 본다(C-112)
                if why is not None:
                    err = GoetheError("effect-target", at, text=eff["text"], reason=why)
                    if "unmarked" in eff:
                        vocab.unmarked.append((err, at))
                    if later is None:
                        raise err
                    errs.errors.append(err)
                    held.append(err)
                    # 그 효과의 오류만 낸다. 효과를 묶지 않으므로(kind) 행의 갱신과 같은 필드를 바꾸는지(row-update 의
                    # effect)는 덧붙이지 않고, 범위는 그 필드를 바뀌는 필드로 읽는다(적지 않으면 0. 예전과 같음)
                    if (kind, eff["field"]) not in vocab.dynamic:
                        vocab.dynamic.append((kind, eff["field"]))
                    continue
            eff["kind"] = kind
            if (kind, eff["field"]) not in vocab.dynamic:
                vocab.dynamic.append((kind, eff["field"]))
    # 새 꼴의 행의 does 가 바꾸는 대상의 수 필드(C-37 라)와 becomes 가 바꾸는 열거·예·아니오 필드(결정 177). 대상과
    # (changes) 가 맞지 않는 갱신은 check_rows 가 알린다
    for r in getattr(feat, "rows", []):
        for u in r.get("does", []):
            sp = subj.spec(u["field"])
            key = (vocab.subject, u["field"])
            word = (key in vocab.enum_fields or key in vocab.bool_fields) and u["field"] != vocab.state_field
            if (sp is not None and (sp[0] == "num" or word) and key in vocab.changes and key not in vocab.dynamic
                    and not (word and u["op"] != "=")):
                vocab.dynamic.append(key)
    if held and len(held) == len(errs.errors):      # 대상을 정한 뒤의 오류뿐이면 부르는 쪽이 범위와 행의 오류와 함께 낸다
        later.extend(held)
        return
    errs.check()


def target_kind(e, binds, vocab):
    """효과의 대상 식이 가리키는 엔티티의 이름. 알 수 없으면 None."""
    if e[0] == "lookup":
        return e[1]
    if e[0] == "var":
        return binds.get(e[1])
    if e[0] == "field":
        owner = target_kind(e[1], binds, vocab)
        sp = vocab.entities[owner].spec(e[2]) if owner else None
        return sp[1] if sp and sp[0] == "ref" else None
    return None


def parse_stmts(lines, section=None, errs=None, new=True):
    """번호 붙은 문장들. 문장마다 시작 줄(line)과 부속 절의 줄(clause_lines)이 붙는다. 같은 부속 절을 두 번 적으면 clauses 에는
    뒤의 것만 남으므로, 적은 부속 절을 모두 적힌 차례로 written 에 (이름, 줄, 글)로 둔다(check_clauses, C-64). 이어 쓴 줄은 예전처럼
    문장의 글에 붙이고 loose 에도 둔다(check_opaque_next, C-67. C-70 부터 부속 절의 앞에 이어 쓴 줄도).
    새 꼴(new)에서 requires 와 증거의 이름을 붙여 쓴 줄(requireschecked)은 그 줄의 오류로 알리고 requires 줄로 읽어 둔다(결정 451의 1).
    새 꼴에서 if 와 broken 사이가 빈칸 하나가 아닌 줄(둘, 탭)도 if broken 줄로 읽어 두고, 가정이면 그 줄의 오류로 알린다(평가 반복 54바퀴의
    54-1, 결정 496. 예전에는 문장의 글에 붙어 opaque 가정과 delegated, outside 에서 말없이 설명이 되었다). 다른 절에서는 check_clauses 가
    clause-unread 로 알린다."""
    stmts, cur, orphan = [], None, False
    for s in lines:
        m = re.match(r"^([A-Z]\d+)\s+(.*)$", s)
        if m:
            cur = {"id": m.group(1), "text": m.group(2).strip(), "clauses": {},
                   "line": getattr(s, "no", None), "clause_lines": {}, "written": [], "loose": []}
            stmts.append(cur)
            continue
        if s == "none":
            continue
        if cur is None:
            err = GoetheError("no-statement-id", at_line(s, section=section), text=s)
            if errs is None:
                raise err
            if not orphan:          # 번호 없는 줄이 이어지면 첫 줄만 보고한다
                errs.errors.append(err)
            orphan = True
            continue
        rest = s[len("requires"):]
        if new and errs is not None and glued(s, "requires") and {x.strip(" .-") for x in rest.split(",")} <= {*EVIDENCE, ""}:
            # 예전에는 문장의 글에 붙어 식의 오류가 되었고, opaque 가정에서는 말없이 가정의 글이 되었다
            errs.errors.append(GoetheError("requires-blank", at_line(s, section=section, statement=cur["id"]), id=cur["id"],
                                           form="glued", text=s, rest=rest.lstrip(".-")))
            cur["clauses"]["requires"], cur["clause_lines"]["requires"] = rest, getattr(s, "no", None)
            continue
        if new and errs is not None and re.match(r"^if\s+broken\b", s) and not s.startswith("if broken"):
            if section == "assumes":
                errs.errors.append(GoetheError("assumption-form", at_line(s, section=section, statement=cur["id"]), id=cur["id"],
                                               text=str(s), form="broken-blank", broken=one_blank(s)))
            s = numbered(one_blank(s), getattr(s, "no", None))
        mc = re.match(r"^(if broken|requires|given|expect|since)\b\s*:?\s*(.*)$", s)
        if mc:
            cur["clauses"][mc.group(1)] = mc.group(2).strip()
            cur["clause_lines"][mc.group(1)] = getattr(s, "no", None)
            cur["written"].append((mc.group(1), getattr(s, "no", None), mc.group(2).strip()))
        else:
            cur["text"] += " " + s
            cur["loose"].append(s)
    return stmts


def one_blank(text):
    """'if' 와 'broken' 사이를 빈칸 하나로 고친 글. 메시지가 그대로 옮겨 적을 수 있는 꼴을 말하게 한다."""
    return re.sub(r"^if\s+broken\b", "if broken", text)


def stmt_at(s, section, clause=None):
    """문장 s 의 자리. clause 를 주면 그 부속 절의 줄을 쓴다."""
    line = s["clause_lines"].get(clause) if clause else None
    return {"section": section, "statement": s["id"], "line": line or s["line"]}


def parse_expr(text, enums, line=None, at=None, names=None, grammar=1, cond=True, bound=()):
    """조건식 하나. 해석하지 못하면 그 식이 적힌 자리(at, 없으면 줄 line)를 붙여 오류를 낸다.
    grammar 2 는 새 꼴의 식이다(expr.Parser2, C-37 나). 새 꼴에서 cond=False 는 조건과 수를 가리지 않는
    자리(정의의 본문. 결과 타입과의 대조는 check_define_result 가 함)다. bound 는 정의의 매개변수와 within 문장의 변수다
    (결정 158의 차례)."""
    try:
        # 한글 이름의 오류는 Parser 를 만들 때 난다. 그것에도 자리를 붙인다(발견 13)
        p = Parser2(text, enums, names) if grammar == 2 else Parser(text, enums, names)
        if grammar == 2:
            p.bound = frozenset(bound)
        e = (p.cond() if cond else p.prop()) if grammar == 2 else p.bool()
        p.done()
    except GoetheError as err:
        raise err.locate(**(at or at_line(line)))
    return bare_calls(e, names, bound) if grammar == 2 else e


def bare_calls(e, names, bound=()):
    """새 꼴에서 괄호 없이 적은 매개변수 없는 정의의 이름(cap)을 그 정의를 부르는 식 ("call", cap, [], [])으로 바꾼다
    (결정 158. cap() 과 같음). 정의의 매개변수와 within 문장의 변수(bound), for every, for some, sum of 가 묶은 변수가
    정의보다 먼저다. 정의의 결과는 수, 조건, 열거 값이라 경로의 머리(cap.credit), 모음(for x in cap), 조회(stock of cap),
    사건의 인자(count of Insert(cap))가 되지 못하므로 그 자리의 이름은 바꾸지 않는다(지금처럼 알 수 없는 이름). 정의의
    이름이 열거 값, yes, no, 엔티티의 소문자 이름, 사건의 값의 이름, now, 범위의 인스턴스 이름과 겹치는 것은 따로
    막는다(bare_name_clash, parse_world)."""
    bare = getattr(names, "bare", None)
    if not bare:
        return e

    def go(x, shadow):
        if isinstance(x, list):
            return [go(y, shadow) for y in x]
        if not isinstance(x, tuple) or not x:
            return x
        tag = x[0]
        if tag == "var":
            return ("call", x[1], [], []) if x[1] in bare and x[1] not in shadow else x
        if tag in ("field", "pathcoll", "lookup", "count", "ents", "listof"):
            return x
        if tag in ("forall", "forsome"):    # (꼬리표, 변수, 모음, 몸)
            return (tag, x[1], go(x[2], shadow), go(x[3], shadow | {x[1]})) + x[4:]
        if tag == "sum":                     # ("sum", 식, 변수, 모음, where)
            return (tag, go(x[1], shadow | {x[2]}), x[2], go(x[3], shadow), go(x[4], shadow | {x[2]})) + x[5:]
        return (tag,) + tuple(go(y, shadow) for y in x[1:])
    return go(e, frozenset(bound))


def define_cycle(name, defines, head, clashed=frozenset()):
    """정의 name 이 다른 정의를 돌아(또는 곧바로) 자기 자신을 다시 부르면 값이 정해지지 않으므로 define-cycle 이다. 가장 짧은
    고리를 적는다. 이름이 겹쳐 막은 정의(clashed)로 가는 부름은 따라가지 않으므로 그 정의를 지나는 고리는 알리지 않는다.
    괄호 없이 적은 겹친 이름(열거 값 Cash 따위)은 사람이 정의를 부르려고 적은 것이 아닐 수 있고, 그 정의는 겹침의 오류로
    이름을 바꾸어야 한다. 이름을 바꾼 뒤에도 고리가 있으면 그때 알린다."""
    def calls(nm):
        return [n[1] for n in walk(defines[nm]["expr"]) if n[0] == "call" and n[1] in defines and n[1] not in clashed]
    queue, seen = [[name]], {name}
    while queue:
        path = queue.pop(0)
        for c in calls(path[-1]):
            if c == name:
                raise GoetheError("define-cycle", at_line(head), name=name, path=" → ".join(path + [c]))
            if c not in seen:
                seen.add(c)
                queue.append(path + [c])


def bare_name_clash(name, raw, v, head, value_names):
    """괄호 없이 부를 수 있는 정의(매개변수 없는 정의)의 이름은 괄호 없는 이름의 다른 뜻(열거 값, yes, no, 엔티티의
    소문자 이름, 사건의 값의 이름, now)과 겹치지 않아야 한다(결정 158).
    겹치면 선언에서 막는다(결정 159. yes 와 no 는 결정 186 의 3. 범위의 인스턴스 이름은 parse_world 가 봄).
    매개변수가 있는 정의는 괄호로만 부르므로 보지 않는다."""
    if raw:
        return
    what = (part("vocab-head", "clash-enum", value=name) if name in v.enums
            else part("vocab-head", "clash-entity", entity=v.names.lookups[name]) if name in v.names.lookups
            else part("vocab-head", "clash-value", event=value_names[name], value=name) if name in value_names
            else part("vocab-head", "clash-now") if name == "now"
            else part("vocab-head", "clash-yesno", value=name) if name in ("yes", "no") else None)
    if what:
        raise GoetheError("vocab-head", at_line(head), text=head,
                          reason=part("vocab-head", "define-name", name=name, what=what))


# design.md §6 의 규칙 2·3 의 세 구문(식 트리의 꼬리표 → 원문의 낱말). 쓸 수 있는 자리는 always 문장,
# within 문장의 조건, examples 의 expect 다(결정 62). 그 밖의 자리(lifecycle 의 when 칸, 어휘의 정의와 사건의 효과)에서
# 읽으면 check_place 가 전용 진단 construct-place 를 낸다(C-05). when 칸은 G 와 not G 의 짝이라 쓰지 않는다.
CONSTRUCTS = {"implies": "whenever", "iff": "exactly when", "between": "between … inclusive"}


def check_place(e, place, at, allow=(), **params):
    """식 e 에 쓸 수 없는 자리(place)의 구문이 있으면 오류를 낸다. place 는 construct-place 의 조각 이름이다.
    allow 는 그 자리가 받는 구문의 꼬리표다(15-1 의 답 (가): 새 꼴의 표의 when 칸과 함수의 when 갈래의 between)."""
    for n in walk(e):
        if n[0] in CONSTRUCTS and n[0] not in allow:
            raise GoetheError("construct-place", at, construct=CONSTRUCTS[n[0]],
                              place=part("construct-place", place, **params))


def check_where(e, at, where):
    """새 꼴에서 sum of … where 의 조건은 조건의 자리다(부록의 cond, 결정 120). 명제를 적는 문장 안에서도 본다."""
    for n in walk(e):
        if n[0] == "sum" and n[4] is not None:
            check_place(n[4], "where", at, where=where)


def req_set(clause):
    return {x.strip() for x in clause.split(",") if x.strip()} if clause else set()


def check_requires(sid, text, at, errs, **form):
    """requires 의 쉼표 앞이나 뒤의 빈 항목(requires assumed,,)과 뒤가 통째로 빈 requires 는 줄마다 한 번 requires-blank 다(결정 371의
    6, C-67. 통째로 빈 줄은 결정 387의 1, C-70). 예전에는 req_set 이 말없이 버렸다."""
    items = [x.strip() for x in text.split(",")]
    if "" in items:
        if len(items) == 1:
            form = {"form": "fn-empty" if form else "empty"}
        errs.errors.append(GoetheError("requires-blank", at, id=sid, **form))
        return False
    return True


# 사건의 이름. 언어 안내서 부록 가의 '이름' 이고, 식(expr.TOK)이 이름으로 읽는 글과 같다(결정 457, C-91)
EVENT_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*\Z")
EVENT_CALL = re.compile(r"([A-Za-z_][A-Za-z0-9_]*)\s*\(")


def event_items(text):
    """쉼표로 이은 사건의 목록의 항목. 괄호 안의 쉼표에서는 나누지 않는다: Alarm(basket, line) 은 괄호를 붙인 이름 하나다."""
    return [x.strip() for x in re.split(r",(?![^()]*\))", text)]


def check_broken_event(cid, item, at):
    """if broken 의 항목 하나(emit <사건>)의 사건은 이름이다. 아니면 broken-action 이다(평가 반복 29바퀴의 오류 1, 결정 457, C-91). 예전에는
    emit 뒤의 빈칸 없는 아무 글(Alarm(), 123, a-b)을 사건의 이름으로 삼아, test 와 monitor 가 낼 수 없는 사건을 요구했고 효과가 있는
    사건(결정 426)도 괄호를 붙이면 통과했다."""
    words = item.split(None, 1)
    if len(words) < 2 or words[0] != "emit" or EVENT_NAME.match(words[1]):
        return
    given = words[1]
    call = EVENT_CALL.match(given)
    if call:
        raise GoetheError("broken-action", at, id=cid, text=item, event=call.group(1), form="call")
    if len(given.split()) == 1:     # 낱말이 여럿이면(emit a b) 예전의 글이 맞다
        raise GoetheError("broken-action", at, id=cid, text=given, form="name")


def parse_constraint(cid, text, broken, at=None, timer=False, grammar=1):
    m = re.match(r"^([\w, ]+?):\s*only after (\w+), at most (\d+) in total$", text)
    if not m:
        # 글이 받는 꼴을 알린다(평가 반복 11바퀴의 오류 4, C-55). 타이머는 opaque 를 받지 않으므로 그 꼴의 글이다. if broken 만 타이머처럼 같은 줄에
        # 적은 것이면 다음 줄에 적으라고 한다(C-106, 평가 반복 51바퀴)
        same = None if timer else re.match(r"^[\w, ]+?:\s*only after \w+, at most \d+ in total\s*[;,]?\s*(if\s+broken\s*:.*)$", text)
        raise GoetheError("assumption-form", at, id=cid, text=text,
                          **({"form": "timer"} if timer else {"form": "same-line", "broken": one_blank(same.group(1))} if same else {}))
    emits, drop = [], False
    if broken:
        # 깨졌을 때의 동작은 drop 과 emit <사건> 뿐이다(design.md 5절). drop 이 없으면 사건을 버리지 않고
        # 표대로 처리한다(C-20 비교, 발견 12). drop 에 뜻이 생겼으므로 알 수 없는 낱말(오타)은 받지 않는다.
        for x in event_items(broken) if grammar == 2 else broken.split(","):
            words = x.split()
            if grammar == 2:        # 옛 꼴은 이전 도구만 읽고 예전처럼 둔다
                check_broken_event(cid, x, at)
            if words == ["drop"]:
                drop = True
            elif len(words) == 2 and words[0] == "emit":
                emits.append(words[1])
            else:
                raise GoetheError("broken-action", at, id=cid, text=x.strip(), **({} if x.strip() else {"form": "blank"}))
    return {"id": cid, "text": text, "events": [x.strip() for x in m.group(1).split(",")],
            "after": m.group(2), "max": whole(m.group(3), at), "broken": broken, "broken_emits": emits, "drop": drop}


def event_names(f, key, val, l, errs):
    """observes 의 received 와 emitted 줄에 적은 사건의 이름들. 이름이 아닌 항목(Alarm(), Alarm;, 123, a b)은 observes-line 이다(결정 457,
    C-91). 예전에는 그 글을 사건의 이름으로 받아, emitted 는 선언되어 있지 않다는 주의만 냈고 received 는 'event Alarm()(<대상>)' 으로
    선언하라고 했다. 항목에 든 이름은 목록과 f.guessed 에 두어, 다른 검사가 그 사건이 observes 나 어휘에 없다고 덧붙이지 않게 한다."""
    names = []
    for x in event_items(val):
        if EVENT_NAME.match(x):
            names.append(x)
        elif x:
            call = EVENT_CALL.match(x)
            errs.errors.append(GoetheError("observes-line", at_line(l, section="observes"), text=x, key=key,
                                           **({"form": "call", "event": call.group(1)} if call else {"form": "name"})))
            guess = [call.group(1)] if call else re.findall(r"\w+", x)
            names += guess
            f.guessed.update(guess)
    return names


def check_opaque_broken(cid, broken, at, grammar=1):
    """opaque 가정의 if broken. 닫힘 검사(closure)는 emit 으로 시작하는 항목의 둘째 낱말을 내보내는 사건으로 거두므로,
    그 낱말이 없는 항목은 broken-action 이다(C-40, 발견 2. 예전에는 closure 에서 IndexError).
    새 꼴에서는 emit <사건> 으로도 drop 으로도 읽히지 않는 글(shout loudly, emitter Foo, emit Foo loudly)도 같은 오류다
    (결정 336, C-64. 예전에는 말없이 버렸다). drop 도 새 꼴에서는 오류다. opaque 가정에는 깨진 사건이 없어 버릴 것이 없다(221-3 의
    답, 결정 363, C-66). 쉼표 앞뒤의 빈 항목도 새 꼴에서는 오류다(결정 387의 6, C-70. 그 전에는 결정 363의 2대로 받았다)."""
    for x in event_items(broken) if grammar == 2 else broken.split(","):
        words = x.split()
        if grammar == 2:
            check_broken_event(cid, x, at)
        if grammar == 2 and not words:
            raise GoetheError("broken-action", at, id=cid, text="", form="blank")
        if grammar == 2 and words == ["drop"]:
            raise GoetheError("broken-action", at, id=cid, text="drop", form="opaque-drop")
        if x.strip().startswith("emit") and len(words) < 2 or grammar == 2 and (len(words) != 2 or words[0] != "emit"):
            raise GoetheError("broken-action", at, id=cid, text=x.strip(), **({"form": "opaque"} if grammar == 2 else {}))


def check_opaque_same(s, errs):
    """opaque 가정의 글(이어 쓴 줄도)에 적은 'if broken:'. 부속 절은 줄의 처음에서만 읽으므로, 글에 이어 적은 동작은 설명의 일부가 되어
    말없이 사라졌다(C-106, 결정 493). 콜론이 있을 때만이다. 콜론 없는 'if broken' 은 그대로 설명이다. if 와 broken 사이의 빈칸은 몇
    개이든 탭이든 같다(결정 496)."""
    m = re.search(r"\bif\s+broken\s*:.*$", s["text"])
    if m:
        line = next((l for l in s["loose"] if re.search(r"\bif\s+broken\s*:", l)), None)
        at = at_line(line, section="assumes", statement=s["id"]) if line is not None else stmt_at(s, "assumes")
        errs.errors.append(GoetheError("assumption-form", at, id=s["id"], text=s["text"], form="opaque-same-line",
                                       broken=one_blank(m.group(0))))


def check_opaque_next(s, errs):
    """opaque 가정에 이어 쓴 동작의 줄. 부속 절은 한 줄이라 다른 줄은 문장의 글에 붙어 아무 일도 하지 않는다. drop 은 결정 371의 7(C-67)부터
    (예전에는 그대로 넘어가 결정 363을 비켜 갔다), emit <사건> 만 적은 줄은 결정 387의 5(C-70)부터 오류다. 줄 전체가 동작의 목록으로
    읽힐 때만 본다(결정 382의 2). 문장 바로 다음 줄처럼 if broken 보다 앞에 적은 것도 같다(C-70)."""
    for l in s["loose"]:
        items = [x.split() for x in l.split(",")]
        at = at_line(l, section="assumes", statement=s["id"])
        if ["drop"] in items and all(w in ([], ["drop"]) or w[0] == "emit" for w in items):
            errs.errors.append(GoetheError("broken-action", at, id=s["id"], text="drop", form="opaque-drop"))
        elif any(items) and all(not w or len(w) == 2 and w[0] == "emit" for w in items):
            errs.errors.append(GoetheError("broken-action", at, id=s["id"], text=str(l), form="opaque-next"))


# 문장 번호를 잘못 적은 꼴(결정 502). 글자 하나와 숫자 뒤에서 줄이 끝나거나, 콜론이나 마침표가 오고 그 뒤가 빈칸이나 줄의 끝이거나, 소문자 번호
# 뒤에 빈칸이 둘 이상이다. 'v2.0 of …' 처럼 콜론이나 마침표에 글이 붙은 줄은 번호가 아니다
NUMBERLIKE = re.compile(r"([A-Za-z]\d+)(?:[:.](?:\s|$)|$)|([a-z]\d+) {2}")


def check_numberlike(s, section, errs):
    """설명만 적는 문장(opaque 가정, delegated, outside)에 이어 쓴 줄이 문장 번호처럼 시작하면 no-statement-id(numberlike)다(결정 502,
    C-112. 예전에는 말없이 앞 문장의 글에 붙어, audit 이 적는 가정과 위임에서 그 문장이 사라졌다). 다른 절의 글은 식이라 그런 줄이 붙으면
    읽지 못하므로 여기서 보지 않는다."""
    for l in s["loose"]:
        m = NUMBERLIKE.match(l)
        if m:
            no = m.group(1) or m.group(2)
            errs.errors.append(GoetheError("no-statement-id", at_line(l, section=section, statement=s["id"]), text=str(l),
                                           form="numberlike", id=s["id"], word=no, number=no.upper()))


# 문장의 절마다 검사기가 읽는 부속 절(결정 336, C-64. 나머지 짝은 18-1 과 221-4 의 답, 결정 361, C-66). 여기에 없는 것은
# clause-unread 다. 예전에는 말없이 버렸다
READ_CLAUSES = {"assumes": ("if broken", "requires"), "always": ("given", "requires"), "within": ("requires",),
                "delegated": (), "outside": (), "examples": ("expect",)}


def check_clauses(stmts, section, errs):
    """새 꼴의 문장에 적은 부속 절 가운데 그 절에서는 읽지 않는 것(READ_CLAUSES 밖)은 clause-unread, 읽는 것을 한 문장에 두 번
    적은 둘째부터의 줄은 clause-twice(불변식의 given 은 given-twice)다. 줄마다 하나씩 알린다(결정 336, 361. 예전에는 말없이
    버려, 지워도 어느 명령의 출력도 같았다)."""
    for s in stmts:
        seen = set()
        for name, no, text in s["written"]:
            at = {"section": section, "statement": s["id"], "line": no or s["line"]}
            word = name.replace(" ", "-")
            if name not in READ_CLAUSES[section]:
                errs.errors.append(GoetheError("clause-unread", at, id=s["id"], form=f"{section}-{word}"))
            elif name in seen and name == "given":
                errs.errors.append(GoetheError("given-twice", at, id=s["id"]))
            elif name in seen:
                errs.errors.append(GoetheError("clause-twice", at, id=s["id"], form=word))
            elif name == "requires":
                check_requires(s["id"], text, at, errs)
            seen.add(name)


def check_none(lines, section, errs, place=None):
    """문장이 있는 절에 함께 적은 none 과(결정 371의 1, C-67) 문장이 없는 절에 거듭 적은 둘째부터의 none 은(결정 387의 4, C-70) 줄마다
    section-none 이다. 예전에는 parse_stmts 가 말없이 버렸다. 기능과 함수와 결정표가 함께 쓴다. place 는 함수와 결정표의 파일의
    자리다(기능은 load 가 파일을 채운다)."""
    beside = any(re.match(r"^[A-Z]\d+\s", s) for s in lines)
    for s in [s for s in lines if s == "none"][0 if beside else 1:]:
        errs.errors.append(GoetheError("section-none", dict(place or {}, **at_line(s, section=section)), section=section,
                                       **({} if beside else {"form": "twice"})))


def check_twice(s, at, errs, forms=()):
    """함수와 결정표의 문장 s 에 두 번 적은 부속 절. 둘째부터의 줄마다 clause-twice 다(결정 361의 3, C-66. 예전에는 뒤의 것만 읽어,
    틀린 expect 를 앞에 적어도 통과했다). forms 는 글의 꼴을 바꿀 절이다."""
    seen = set()
    for name, no, _ in s["written"]:
        if name in seen:
            errs.errors.append(GoetheError("clause-twice", dict(at, line=no or s["line"]), id=s["id"],
                                           form=dict(forms).get(name, name)))
        seen.add(name)


def head_rest(line, pattern):
    """머리줄 line 에서 pattern(앞의 바른 꼴)과 'grammar: 2' 하나를 뺀 나머지 글(결정 361의 5, C-66)."""
    text = re.sub(r"\bgrammar:[ \t]*2(?!\S)", " ", line, count=1)
    return " ".join(re.sub(pattern, " ", text, count=1).split())


def check_header(w, ln, errs):
    """새 꼴의 절의 머리 줄 ln 에서 절 이름 w 뒤의 글은 section-text 다(결정 336, C-64. 예전에는 말없이 버렸다). lifecycle 의
    대상과 resting: 은 그대로 받고 그 사이의 글만 본다. 대상이나 resting: 이 없는 머리줄과 reactions 의 머리줄은 row-form(뒤에 같은
    절의 머리 줄이 또 있으면 check_covered), 없앤 policy 절은 policy-unsupported 가 알리므로 보지 않는다. 알렸으면 참이다."""
    rest = ln.strip()[len(w):].strip()
    if w in ("reactions", "policy") or not rest:
        return
    if w == "lifecycle":
        m = re.match(r"\w+\.\w+(.*?)resting:", rest)
        rest = m.group(1).strip() if m else ""
        if not rest:
            return
    errs.errors.append(GoetheError("section-text", dict(at_line(ln), section=w), section=w, text=rest,
                                   **({"form": "lifecycle"} if w == "lifecycle" else {})))
    return True


def approval_fault(text):
    """승인 줄의 글이 받는 꼴이면 None, 아니면 어긋난 까닭: approved 뒤에 콜론이 없음(colon. 결정 371의 3, C-67), approved: 뒤에 글이
    없음(blank), unapproved 뒤에 글이 있음(extra. 둘은 결정 387의 2, 3, C-70). 함수와 결정표도 쓴다."""
    text = text.strip()
    if text.startswith("unapproved"):
        return None if text == "unapproved" else "extra"
    return "colon" if not re.match(r"approved\s*:", text) else None if text.partition(":")[2].strip() else "blank"


def check_approval(ln, before, errs):
    """기능의 승인 줄 ln. 앞에 승인 줄(before)이 있으면 approval-line(twice), 꼴이 어긋나면 approval-line 이다(결정 371의 2, 3, C-67. 결정
    387의 2, 3, C-70). 예전에는 뒤의 줄만 남기고, 콜론 없는 approved human 도 승인으로 읽었다."""
    why = approval_fault(ln)
    if before is not None:
        errs.errors.append(GoetheError("approval-line", at_line(ln), text=ln.strip(), before=before, form="twice"))
    elif why:
        errs.errors.append(GoetheError("approval-line", at_line(ln), text=ln.strip(), **({} if why == "colon" else {"form": why})))


def check_covered(w, header, line, errs):
    """같은 절의 머리 줄이 뒤에 또 나와 버려지는 lifecycle 이나 reactions 의 머리 줄 header(줄 line). row-form 은 남는 머리 줄만 보므로,
    꼴이 틀린 앞의 머리 줄은 여기서 section-text 로 알린다(C-64 의 독립 검토). 바른 꼴의 머리 줄은 예전처럼 말없이 버린다."""
    rest = header[len(w):].strip()
    form = {"lifecycle": r"\w+\.\w+.*?resting:", "reactions": r"\w+$"}.get(w)
    if form and rest and not re.match(form, rest):
        errs.errors.append(GoetheError("section-text", {"section": w, "line": line}, section=w, text=rest, form="covered"))


def check_broken_together(placed, errs):
    """한 사건을 제약하는 가정과 타이머는 모두 함께 적용한다(model.Model.broken). 함께 깨지면 깨진 문장마다의
    동작을 모으는데, drop 이 있는 문장과 없는 문장이 섞이면 사건을 버릴지 표대로 처리할지 정할 수 없다.
    그런 짝마다(짝 하나에 오류 하나) 파일에서 뒤에 적힌 문장의 자리(가정은 if broken 줄, 타이머는 그 줄)에 오류를 둔다.
    if broken 이 없거나 비어 있는 문장은 닫힘 검사(no-if-broken)가 짚으므로 넘어간다."""
    seen, told = {}, set()
    for c, at in sorted(placed, key=lambda p: p[1].get("line") or 0):   # 절의 차례와 무관하게 파일의 줄 차례로
        if not c["broken"]:
            continue
        for e in c["events"]:
            for prev in seen.setdefault(e, []):
                if prev["drop"] == c["drop"] or (prev["id"], c["id"]) in told:
                    continue
                told.add((prev["id"], c["id"]))
                drop, keep = (prev, c) if prev["drop"] else (c, prev)
                errs.errors.append(GoetheError("broken-conflict", at, id=c["id"], other=prev["id"], event=e,
                                               drop_id=drop["id"], keep_id=keep["id"]))
            seen[e].append(c)


# 새 꼴의 기능의 두 표의 머리 행(14-2 의 답 (가), 결정 102, 168). 행의 칸은 이 차례로 읽는다
HEAD_ROWS = {"lifecycle": ["#", "in", "on", "when", "next", "does", "emits"],
             "reactions": ["#", "on", "when", "does", "emits"]}


def table_row(cells):
    """머리 행의 글: 칸을 표의 꼴로 적는다(빈 칸도 보이게. C-58 의 독립 검토)."""
    return "| " + " | ".join(cells) + " |"


# within 의 기한(결정 88). 단위는 다섯으로 닫고, 큰 것부터 적는다. 표준형은 기한의 초를 나머지 없이 나누는
# 가장 큰 단위로 쓴 꼴이고, 단위 낱말은 수가 1이어도 복수다. 표준형이 아니면 읽을 때의 오류(within-unit)다.
UNITS = (("weeks", 604800), ("days", 86400), ("hours", 3600), ("minutes", 60), ("seconds", 1))
UNIT_SECONDS = dict(UNITS)
UNIT_KO = {"weeks": "주", "days": "일", "hours": "시간", "minutes": "분", "seconds": "초"}   # 사람용 메시지(monitor)
WITHIN = re.compile(r"within (\d+) (\w+) of (\w+)\((\w+)\):\s*(.*)$")
DEADLINE = re.compile(r"within (\d+) (\w+) ")


def canonical_deadline(seconds):
    """기한의 초 → 표준형 (수, 단위). 0초는 0 seconds 로 둔다(어느 단위로도 나누어떨어지지만 뜻이 없으므로)."""
    if seconds == 0:
        return 0, "seconds"
    for unit, size in UNITS:
        if seconds % size == 0:
            return seconds // size, unit


def deadline(amount_text, unit, sid, where, legacy=False):
    """within 의 '<수> <단위>' → (초, 수, 단위). 단수와 표준형이 아닌 꼴은 within-unit, 단위가 아닌 낱말은 within-form
    오류다.
    legacy 는 diff 의 옛 쪽이다. 결정 88 전의 글(표준형이 아닌 'within <n> seconds')을 그대로 읽는다(결정 88의 6)."""
    if unit not in UNIT_SECONDS:
        if unit + "s" in UNIT_SECONDS:
            raise GoetheError("within-unit", where, id=sid, unit=unit,
                              detail=part("within-unit", "singular", unit=unit, plural=unit + "s"))
        raise GoetheError("within-form", where, id=sid, form="unit", unit=unit, units=", ".join(u for u, _ in reversed(UNITS)))
    seconds = whole(amount_text, where) * UNIT_SECONDS[unit]
    amount, canon = canonical_deadline(seconds)
    if f"{amount_text} {unit}" != f"{amount} {canon}" and not (legacy and unit == "seconds"):
        written, canonical = f"within {amount_text} {unit}", f"within {amount} {canon}"
        raise GoetheError("within-unit", where, id=sid, unit=unit, written=written, canonical=canonical,
                          seconds=seconds,
                          detail=part("within-unit", "not-canonical", written=written, canonical=canonical))
    return seconds, whole(amount_text), unit


def parse_feature(path, enums, errs=None, names=None, legacy_within=False):
    """기능 하나. errs 는 parse_vocab 과 같고, names 는 어휘의 이름표(ir.Names)다.
    legacy_within 은 diff 의 옛 쪽에서만 참이다(deadline 의 legacy)."""
    own = errs is None
    errs = Collect() if own else errs
    f = Feature()
    f.path, f.name, f.uses, f.approval, f.grammar = path, None, None, "unapproved", 1
    f.present, headers, sec = [], {}, None
    f.section_lines = {}   # 절 이름 → 절 머리의 줄 번호
    f.policy_lines = []    # policy 절의 머리의 줄 번호들. 없앤 절이라 두 번 적었으면 저마다 알린다
    buf = {s: [] for s in SECTIONS + ["reactions"]}
    skipping = False
    approved = None        # 앞에서 읽은 승인 줄(check_approval)
    indented = False       # 들여 쓴 승인 줄. outside-section 이 이미 알렸으므로 줄이 없다고 덧붙이지 않는다
    spilled = set()        # 내용을 머리 줄에 적었거나 들여 쓰지 않은 절. 그 줄을 이미 알렸으므로 section-empty 를 덧붙이지 않는다
    for ln in read_lines(path):
        if not ln.strip():
            continue
        if not ln[0].isspace():
            w = ln.split()[0]
            if w == "feature":
                if f.name is not None and f.grammar == 2:
                    # 둘째 feature 줄(결정 371의 2, C-67). 예전에는 뒤의 이름과 표지가 앞의 것을 말없이 덮었다
                    errs.errors.append(GoetheError("feature-header", at_line(ln), text=ln.strip(), form="twice"))
                    continue
                m = re.match(r"feature\s+(\w+)\s+uses\s+(\w+)", ln)
                if m is None:   # 첫 줄은 load 가 먼저 본다. 여기는 뒤에 다시 나온 feature 줄이다
                    errs.errors.append(GoetheError("feature-header", at_line(ln), text=ln.strip()))
                    continue
                f.name, f.uses = m.group(1), m.group(2)
                with errs.item():
                    f.grammar = grammar_of(grammar_mark(ln), at_line(ln))
                    rest = head_rest(ln, r"feature\s+\w+\s+uses\s+\w+") if f.grammar == 2 else ""
                    if rest:        # 첫 줄에 덧붙은 글(결정 361의 5, C-66). 예전에는 말없이 버렸다
                        raise GoetheError("feature-header", at_line(ln), text=ln.strip(), form="trailing",
                                          rest=rest)
            elif w.rstrip(":") in ("approved", "unapproved"):
                if f.grammar == 2:      # 옛 꼴은 이전 도구만 읽고 예전처럼 뒤의 줄만 남긴다
                    check_approval(ln, approved, errs)
                approved = f.approval = ln.strip()
            elif w in SECTIONS or (w == "reactions" and f.grammar == 2):   # reactions 표는 새 꼴에만 있다(C-37 라)
                sec = w
                f.present.append(w)
                if f.grammar == 2:      # 같은 절을 두 번 적었어도 머리 줄마다 본다
                    if check_header(w, ln, errs):
                        spilled.add(w)
                    if w in headers and w != "policy":      # 둘째 머리 줄(결정 361의 3, C-66). policy 는 줄마다 따로 알린다
                        errs.errors.append(GoetheError("section-twice", at_line(ln, section=w), section=w))
                    if w in headers:
                        check_covered(w, headers[w], f.section_lines[w], errs)
                headers[w] = ln.strip()
                f.section_lines[w] = ln.no
                if w == "policy":
                    f.policy_lines.append(ln.no)
            else:
                spilled.add(sec)
                sec = None   # 알 수 없는 절의 내용은 다시 '절 밖' 오류로 세지 않고 건너뛴다
                errs.errors.append(GoetheError("unknown-section", at_line(ln), text=ln.strip()))
                skipping = True
                continue
            skipping = False
        else:
            if sec is None:
                if not skipping:
                    errs.errors.append(GoetheError("outside-section", at_line(ln), text=ln.strip()))
                    skipping = True
                    indented = indented or re.match(r"(un)?approved\b", ln.strip()) is not None
                continue
            buf[sec].append(numbered(ln.strip(), ln.no))
    if f.grammar == 2 and approved is None and not indented:
        # 승인 줄이 없는 기능(결정 385, C-70). 예전에는 말없이 unapproved 로 읽어, 그 줄은 지워도 어느 명령의 답도 같았다
        errs.errors.append(GoetheError("approval-line", {"line": 1}, name=f.name, form="missing"))

    def stmts_of(sec):
        got = parse_stmts(buf[sec], sec, errs, f.grammar == 2)
        if f.grammar == 2:      # 옛 꼴은 이전 도구만 읽고 예전처럼 말없이 버린다
            if f.present.count(sec) < 2:        # 두 번 적은 절은 section-twice 하나로 알린다(한쪽에만 none 이 있을 수 있다)
                check_none(buf[sec], sec, errs)
            check_clauses(got, sec, errs)
            for s in got if sec in ("delegated", "outside") else ():
                check_numberlike(s, sec, errs)
        return got

    # assumes
    f.assumptions = []
    placed = []   # (가정이나 타이머, 그 if broken 의 자리). 한 사건에 걸린 것끼리 견준다(check_broken_together)
    f.opaque_places = []    # opaque 가정의 (번호와 내보내는 사건, 그 if broken 의 자리). 효과가 있는 사건인지만 본다(check_broken_emits)
    for s in stmts_of("assumes"):
        with errs.item():
            opaque = s["text"].startswith("opaque:")
            broken = s["clauses"].get("if broken")
            # 새 꼴은 if broken 을 두 번 적었어도 줄마다 본다. 앞의 것은 버려지므로 여기서 보지 않으면 말없이 통과한다(C-64)
            for text in ([x for name, _, x in s["written"] if name == "if broken"] if f.grammar == 2 else [broken]):
                if opaque and text:
                    check_opaque_broken(s["id"], text, stmt_at(s, "assumes"), f.grammar)
                    f.opaque_places.append(({"id": s["id"], "broken_emits": [x.split()[1] for x in text.split(",")]},
                                            stmt_at(s, "assumes", "if broken")))
            if opaque and f.grammar == 2:
                check_opaque_same(s, errs)
                check_opaque_next(s, errs)
                check_numberlike(s, "assumes", errs)
            if opaque and f.grammar == 2 and not s["text"][len("opaque:"):].strip():
                # 글이 없는 opaque: 는 무엇을 믿는지 적지 않은 가정이다(결정 361의 8, C-66). 예전에는 말없이 받았다
                raise GoetheError("assumption-form", stmt_at(s, "assumes"), id=s["id"], text=s["text"], form="opaque-empty")
            f.assumptions.append({
                "id": s["id"], "text": s["text"], "opaque": opaque, "broken": broken,
                "constraint": None if opaque else parse_constraint(s["id"], s["text"], broken, stmt_at(s, "assumes"),
                                                                   grammar=f.grammar),
                "requires": req_set(s["clauses"].get("requires")), "line": s["line"]})
            if f.assumptions[-1]["constraint"]:
                placed.append((f.assumptions[-1]["constraint"], stmt_at(s, "assumes", "if broken")))

    # observes
    f.received, f.emitted, f.observed_state, f.timers = [], [], [], []
    listed = {}                 # observes 의 줄의 이름 → 그 목록(둘째 줄을 가른다)
    f.guessed = set()           # observes 의 이름이 아닌 항목에서 짐작한 이름(event_names)
    f.observes_blank = []       # observes 의 received, emitted, state 줄의 (이름, 빈 항목 수, 줄이 빔, 줄 번호)(결정 256, C-52)
    f.observes_unread = "observes" in spilled   # 읽지 못한 글이 있음(check_observed_state)
    for l in buf["observes"]:
        with errs.item():
            if l.startswith("timer"):
                m = re.match(r"timer\s+(\w+)\s*:\s*(.*)$", l)
                if not m:
                    raise GoetheError("timer-form", at_line(l, section="observes"), text=l)
                body, _, br = m.group(2).partition("; if broken:")
                t = parse_constraint(m.group(1), body.strip(), br.strip() or None,
                                     at_line(l, section="observes", statement=m.group(1)), timer=True, grammar=f.grammar)
                t["line"] = l.no
                f.timers.append(t)
                placed.append((t, at_line(l, section="observes", statement=t["id"])))
            else:
                key, _, val = l.partition(":")
                vals = [x.strip() for x in val.split(",") if x.strip()]
                if key.strip() in ("received", "emitted", "state"):
                    # 빈 항목(쉼표 앞이나 뒤)과 빈 state 줄은 읽을 때의 오류다(check_observes_blank, PR #189 의 남은 질문 5의
                    # 답, 결정 256, C-52). 받는 목록에서는 빼 두어 다른 검사가 빈 이름을 보지 않게 한다
                    raw = [x.strip() for x in val.split(",")]
                    f.observes_blank.append((key.strip(), raw.count("") if len(raw) > 1 else 0,
                                             not val.strip(), l.no))
                if f.grammar == 2 and key.strip() in ("received", "emitted"):
                    vals = event_names(f, key.strip(), val, l, errs)
                if f.grammar == 2 and key.strip() in listed:
                    # 같은 이름의 둘째 줄(결정 361의 3, C-66). 예전에는 뒤의 것이 앞의 것을 말없이 덮었다. 두 줄의 이름을 모두 받아
                    # 두어, 다른 검사가 앞 줄의 이름을 모르는 이름이라고 덧붙이지 않는다
                    had = listed[key.strip()]
                    had += [x for x in vals if x not in had]
                    raise GoetheError("observes-twice", at_line(l, section="observes"), name=key.strip())
                if key.strip() in ("received", "emitted", "state"):
                    listed[key.strip()] = vals
                if key.strip() == "received":
                    f.received = vals
                    f.received_line = l.no
                elif key.strip() == "emitted":
                    f.emitted = vals
                    f.emitted_line = l.no
                elif key.strip() == "state":
                    f.observed_state = vals
                    f.observed_state_line = l.no
                elif f.grammar == 2:    # 예전에는 말없이 버렸다(결정 336, C-64). 맨 none 도 받지 않는다
                    f.observes_unread = True
                    raise GoetheError("observes-line", at_line(l, section="observes"), text=l,
                                      **({"form": "none"} if l == "none" else {}))

    check_broken_together(placed, errs)
    f.broken_places = placed    # if broken 의 emit 과 어휘의 사건 선언의 대조(table.check_broken_emits, 결정 226)

    # lifecycle 이나 reactions(새 꼴은 둘 가운데 정확히 하나, 결정 102)
    m_rest = re.search(r"resting:\s*(.*)$", headers.get("lifecycle", ""))
    f.resting = [x.strip() for x in m_rest.group(1).split(",")] if m_rest else []
    m = re.match(r"lifecycle\s+(\w+)\.(\w+)", headers.get("lifecycle", ""))
    f.subject = (m.group(1), m.group(2)) if m else None
    f.no_path = f.subject is None and f.grammar == 2 and "lifecycle" in f.present
    if f.no_path:
        # 새 꼴의 lifecycle 머리줄은 대상의 경로를 적는다(PR #172의 남은 질문 (1)5의 권고, 1단계의 사). 예전에는 어휘의 첫
        # one of 필드를 말없이 골랐다. 경로가 없으면 대상을 모르므로 load 는 대상에 기대는 검사(범위, 행, 효과의 대상)를
        # 건너뛰고 이 오류만 낸다(f.no_path. reactions 머리줄이 대상을 정하면 아래에서 거짓으로, 읽지 못하면 참으로 둔다)
        errs.errors.append(GoetheError("row-form", {"section": "lifecycle", "line": f.section_lines.get("lifecycle")},
                                       place="lifecycle",
                                       reason=part("row-form", "path", text=" ".join(headers["lifecycle"].split()))))
    elif f.grammar == 2 and "lifecycle" in f.present and m_rest is None:
        # 새 꼴의 lifecycle 머리줄은 대상 뒤에 'resting: <상태>, …' 를 적는다(제안 문서 부록의 문법 "resting:" states).
        # 콜론 없는 resting(9-2의 답 (가), 결정 251, C-51)과 resting 이 아예 없는 머리줄(소유자가 답하지 않은 경우. 문법과
        # 저장소의 모든 진술이 쓰는 꼴만 받는 가장 좁은 꼴, C-51 의 PR 의 남은 질문)은 읽을 때의 오류다. 예전에는 둘 다 머무는
        # 상태가 없는 표로 받았다(닫힘 검사의 no-exit 따위)
        text = " ".join(headers["lifecycle"].split())
        # 대상의 경로 뒤의 글에서만 찾는다. 상태 필드의 이름이 resting 인 머리줄(lifecycle Counter.resting)은 resting 이 없는
        # 머리줄이다(C-51 의 독립 검토)
        why = "resting-colon" if re.search(r"\bresting\b", headers["lifecycle"][m.end():]) else "resting-missing"
        errs.errors.append(GoetheError("row-form", {"section": "lifecycle", "line": f.section_lines.get("lifecycle")},
                                       place="lifecycle", reason=part("row-form", why, text=text)))
    f.table = "lifecycle"
    f.rows, f.lifecycle_requires = [], set()
    if "reactions" in f.present:
        f.table = "reactions"
        rat = {"section": "reactions", "line": f.section_lines.get("reactions")}
        if "lifecycle" in f.present:
            errs.errors.append(GoetheError("row-form", rat, place="reactions", reason=part("row-form", "both")))
        m = re.match(r"reactions\s+(\w+)\s*$", headers["reactions"])
        if m is None:
            errs.errors.append(GoetheError("row-form", rat, place="reactions",
                                           reason=part("row-form", "header", text=headers["reactions"])))
            f.no_path = True
        else:
            f.subject = (m.group(1), None)
            f.no_path = False
        f.section_lines.setdefault("lifecycle", f.section_lines.get("reactions"))
    stray = wrote = False
    head = first = None     # 머리 행과 첫 행(203-1 의 답 (가))
    for l in buf[f.table]:
        with errs.item():
            if l.startswith("requires"):
                f.lifecycle_requires = req_set(l[len("requires"):])
                if f.grammar == 2 and wrote:        # 표의 둘째 requires 줄(결정 361의 3, C-66)
                    raise GoetheError("clause-twice", at_line(l, section=f.table), id=f.table, form="requires")
                if f.grammar == 2 and glued(l, "requires"):    # 예전에는 requires checked 로 읽었다(결정 451의 1, C-85)
                    raise GoetheError("requires-blank", at_line(l, section=f.table), id=f.table, form="glued", text=l,
                                      rest=l[len("requires"):].lstrip(".-"))
                if f.grammar == 2:
                    check_requires(f.table, re.sub(r"^\s*:", "", l[len("requires"):]), at_line(l, section=f.table), errs)
                wrote = True
                continue
            if not l.startswith("|"):
                if stray:           # 표가 아닌 줄이 이어지면 첫 줄만 보고한다(절 머리를 들여 쓴 경우 따위)
                    continue
                stray = True
                raise GoetheError("lifecycle-line", at_line(l, section=f.table), table=f.table, text=l)
            stray = False
            line = l.strip()
            cells = [c.strip() for c in line.strip("|").split("|")]
            if cells[0] == "#":
                head = head or l
            else:
                first = first or (cells[0], l)
            # 새 꼴의 표의 줄(머리 행도)은 결정표처럼 막대 하나로 열고 하나로 닫는다(22-1 의 답, 사용자가 2026-12-29 에 정함. 결정 432).
            # 예전에는 끝 막대가 없거나 막대가 여럿이어도 받았다
            if f.grammar == 2 and (len(line) < 2 or line[-1] != "|" or "||" in (line[:2], line[-2:])):
                raise GoetheError("row-form", at_line(l, section=f.table), place=f.table, reason=part("row-form", "row-bar", text=line))
            if cells[0] == "#":
                # 새 꼴의 표는 머리 행을 행보다 먼저 적는다(203-1 의 답 (가), 사용자가 2026-12-22 에 정함. 결정 293 의
                # 이웃). 예전에는 행 뒤의 머리 행도 받았다
                if f.grammar == 2 and first is not None:
                    raise GoetheError("row-form", at_line(l, section=f.table), place=f.table,
                                      reason=part("row-form", "head-after", text=table_row(cells), rid=first[0]))
                # 새 꼴의 표는 칸을 차례로 읽으므로 머리 행의 열의 이름과 차례를 본다(14-2 의 답 (가), 사용자가 2026-12-21 에
                # 정함). 예전에는 머리 행을 읽지 않아, 열의 이름이나 차례가 틀린 머리 행도 받았다
                if f.grammar == 2 and cells != HEAD_ROWS[f.table]:
                    raise GoetheError("row-form", at_line(l, section=f.table), place=f.table,
                                      reason=part("row-form", "head-row", text=table_row(cells),
                                                  want=table_row(HEAD_ROWS[f.table])))
                continue
            if f.grammar == 2 and not cells[0]:     # 예전에는 받고, 예시가 지나간 행도 닿지 않는다고 했다(평가 반복 22바퀴의 오류 2, C-79)
                raise GoetheError("row-form", at_line(l, section=f.table), place=f.table, reason=part("row-form", "row-id", text=table_row(cells)))
            where = at_line(l, section=f.table, row=cells[0])
            if f.grammar == 2:      # 번호는 결정표처럼 1 이상의 정수다(결정 432). 예전에는 '?', '0', '1a' 와 글도 받았다
                if not re.fullmatch("[1-9][0-9]*", cells[0]):
                    raise GoetheError("row-form", where, place=f.table, reason=part("row-form", "row-number", text=cells[0]))
                whole(cells[0], where)
            if f.grammar == 2:      # 7칸 행과 reactions 표의 행(C-37 라). 4칸 행(끝)은 아래에서 지금처럼 읽는다
                from .table import parse_row, form_error
                row = parse_row(cells, f, enums, names, where, f.table)
                if row is not None:
                    f.rows.append(row)
                    continue
                if len(cells) == 6:     # 6칸 행은 옛 꼴의 행이다(결정 168의 3, 1단계의 사가 오류로 올림)
                    raise form_error(where, f.table, cells[0], "six")
            if len(cells) not in (4, 6):
                raise GoetheError("cell-count", where, rid=cells[0], n=len(cells))
            row = {"id": cells[0], "in": [x.strip() for x in cells[1].split(",")],
                   "on": [x.strip() for x in cells[2].split(",")],
                   "guard": None, "guard_text": "always", "next": None, "emits": [],
                   "since": [], "handler": None, "line": l.no}
            if len(cells) == 6:
                row["kind"] = "transition"
                row["guard_text"] = cells[3]
                if cells[3] != "always":
                    row["guard"] = parse_expr(cells[3], enums, at=where, names=names, grammar=f.grammar)
                    check_place(row["guard"], "lifecycle-when", where, rid=cells[0])
                row["next"] = cells[4]
                if cells[5] != "nothing":
                    for item in cells[5].split(","):
                        item = item.strip()
                        per = item.endswith(" per line")
                        row["emits"].append((item[:-len(" per line")].strip() if per else item, per))
            elif len(cells) == 4:
                out = cells[3]
                if f.grammar == 2:
                    from .table import check_glued
                    check_glued(out, where, f.table, cells[0])
                if out == "ignored":
                    row["kind"] = "ignored"
                elif out.startswith("impossible since"):
                    row["kind"] = "impossible"
                    row["since"] = [x.strip() for x in out[len("impossible since"):].split(",")]
                elif out.startswith("handled by"):
                    row["kind"] = "handled"
                    row["handler"] = out[len("handled by"):].strip()
                else:
                    raise GoetheError("unknown-ending", where, table=f.table, rid=cells[0], text=out)
            else:
                raise GoetheError("cell-count", where, rid=cells[0], n=len(cells))
            f.rows.append(row)
    if f.grammar == 2 and head is None and first is not None:
        # 머리 행이 없는 표(203-1 의 답 (가), 사용자가 2026-12-22 에 정함. 결정 293 의 이웃). 예전에는 머리 행 없이 받았다
        errs.errors.append(GoetheError("row-form", at_line(first[1], section=f.table), place=f.table,
                                       reason=part("row-form", "head-missing", rid=first[0],
                                                   want=table_row(HEAD_ROWS[f.table]))))
    # 새 꼴의 기능의 표는 행의 칸 수와 무관하게 새 꼴의 표다. 예전에는 일곱 칸(reactions 는 다섯 칸)의 행이 하나는 있어야 새 꼴로 보아,
    # 모든 행이 ignored, impossible since, handled by 로 끝나는 표에서 어휘의 바른 effect 가 오류였다(평가 반복 18바퀴의 오류 3, C-66)
    f.new_table = f.grammar == 2 or f.table == "reactions" or any(r.get("form") == 2 for r in f.rows)

    # always
    f.invariants = []
    for s in stmts_of("always"):
        with errs.item():
            e = parse_expr(s["text"], enums, at=stmt_at(s, "always"), names=names, grammar=f.grammar)
            if f.grammar == 2:
                check_where(e, stmt_at(s, "always"), f"always {s['id']}")
            f.invariants.append({"id": s["id"], "text": s["text"], "expr": e,
                                 "given": s["clauses"].get("given"),
                                 "requires": req_set(s["clauses"].get("requires")), "line": s["line"]})

    # within
    f.within = []
    for s in stmts_of("within"):
        with errs.item():
            m = WITHIN.match(s["text"])
            if not m:
                raise GoetheError("within-form", stmt_at(s, "within"), id=s["id"])
            seconds, amount, unit = deadline(m.group(1), m.group(2), s["id"], stmt_at(s, "within"), legacy_within)
            e = parse_expr(m.group(5), enums, at=stmt_at(s, "within"), names=names, grammar=f.grammar,
                           bound=(m.group(4),))
            if f.grammar == 2:
                check_where(e, stmt_at(s, "within"), f"within {s['id']}")
            f.within.append({"id": s["id"], "text": s["text"], "seconds": seconds, "amount": amount, "unit": unit,
                             "event": m.group(3), "var": m.group(4), "expr": e,
                             "requires": req_set(s["clauses"].get("requires")), "line": s["line"]})

    # 새 꼴의 policy 절은 없앴다(3절, 15절의 "policy 줄 삭제"). none 만 적은 절도 읽을 때의 오류다(2단계의 바, 결정 273). 옛
    # 꼴은 이전 도구만 읽고 예전처럼 none 을 받는다
    f.policy_none = all(l == "none" for l in buf["policy"])
    for no in f.policy_lines if f.grammar == 2 else [] if f.policy_none else f.policy_lines[-1:]:
        errs.errors.append(GoetheError("policy-unsupported", {"section": "policy", "line": no}))
    f.delegated = stmts_of("delegated")
    f.outside = stmts_of("outside")
    if f.grammar == 2:
        for sec in READ_CLAUSES:        # 문장을 적는 여섯 절
            if sec in f.present and not buf[sec] and sec not in spilled:
                # 내용이 없으면 none 을 적는다(결정 361의 4, C-66. 나머지 네 절은 결정 371의 5, C-67). 예전에는 머리만 둔 절을 none 처럼 받아, 적다 만 절과 없다고
                # 적은 절이 갈리지 않았다
                errs.errors.append(GoetheError("section-empty", {"section": sec, "line": f.section_lines[sec]}, section=sec))

    # examples
    f.examples = []
    for s in stmts_of("examples"):
        with errs.item():
            if not s["text"].startswith("trace:") or "expect" not in s["clauses"]:
                raise GoetheError("example-form", stmt_at(s, "examples"), id=s["id"])
            e = parse_expr(s["clauses"]["expect"], enums, at=stmt_at(s, "examples", "expect"), names=names,
                           grammar=f.grammar)
            trace = re.findall(r"(\w+)\((\w+)\)", s["text"])
            items = []
            if f.grammar == 2:
                check_where(e, stmt_at(s, "examples", "expect"), f"examples {s['id']}")
                items = trace_items(s["text"][len("trace:"):])
                trace = []
                for item in items:     # 읽지 못하는 항목을 말없이 버리지 않는다
                    from .table import parse_trace_item
                    got = parse_trace_item(item)
                    # 6칸 행의 기능에서는 읽지 못한 항목도 그 기능이 받는 꼴(값이 없는 꼴)만 알린다(독립 검토)
                    why = (("old-table" if not f.new_table else "form") if got is None
                           else "old-table" if got[2] and not f.new_table else None)
                    if why:     # 값을 싣는 꼴은 7칸 행의 표와 reactions 표에서만 받는다(C-37 라)
                        raise GoetheError("example-trace", stmt_at(s, "examples"), id=s["id"], item=item,
                                          reason=part("example-trace", why))
                    # 받지 않는 사건(1단계의 사, 5-1. 예전에는 lint 의 주의). 줄째로 빈 received 는 check_observes_blank 가 알린다
                    if got[0] not in f.received and "received" not in blank_lines(f):
                        raise GoetheError("example-trace", stmt_at(s, "examples"), id=s["id"], item=item,
                                          reason=part("example-trace", "unreceived", event=got[0]))
                    trace.append(step_of(*got))
            f.examples.append({"id": s["id"], "trace": trace, "trace_text": items,
                               "expect": e, "expect_text": s["clauses"]["expect"], "line": s["line"],
                               "expect_line": s["clause_lines"].get("expect")})
    if f.grammar == 2:
        check_statement_ids(f, errs)
    if own:
        errs.check()
    return f


def check_statement_ids(f, errs):
    """새 꼴의 기능에서 같은 문장 번호를 두 문장에 쓰면 오류다(1단계의 사, 3-1). 둘째부터 알린다. 예전에는 lint 의
    주의였고, 문장 번호로 증거와 진단을 묶는 장부와 diff 가 두 문장을 하나로 보았다."""
    seen = set()
    groups = [("assumes", f.assumptions), ("observes", f.timers), ("always", f.invariants),
              ("within", f.within), ("delegated", f.delegated), ("outside", f.outside),
              ("examples", f.examples)]
    for sec, group in groups:
        for s in group:
            if s["id"] in seen:
                errs.errors.append(GoetheError("duplicate-statement-id",
                                               {"section": sec, "statement": s["id"], "line": s.get("line")}, id=s["id"]))
            seen.add(s["id"])


def trace_items(text):
    """trace: 뒤의 글을 괄호 밖의 쉼표로 가른 항목들(새 꼴의 예시). 글이 비었으면 항목이 없다(시작 상태)."""
    items, depth, cur = [], 0, ""
    for ch in text:
        depth += (ch == "(") - (ch == ")")
        if ch == "," and depth == 0:
            items.append(cur.strip())
            cur = ""
        else:
            cur += ch
    return items + [cur.strip()] if text.strip() else []


def find_vocab(feature_path, name, only=False):
    """기능 옆의 .goethe 파일 가운데 첫 줄이 'vocabulary <name>' 인 것. 둘 이상이면 옛 꼴은 지금처럼 이름 차례로 첫
    파일을 고르고(결정 140), only(새 꼴의 기능)면 말없이 고르지 않고 vocabulary-twice 다(C-42, 결정 162)."""
    d = os.path.dirname(os.path.abspath(feature_path))
    found, closed = [], []
    try:
        names = sorted(os.listdir(d))
    except OSError:     # 목록을 읽을 수 없는 폴더(읽을 권한 없이 지날 권한만 있음 따위. C-49, 평가 반복 8바퀴의 오류 9)
        raise GoetheError("file-unreadable", {"line": 1}, form="folder", path=rel(d), name=name) from None
    for fn in names:
        p = os.path.join(d, fn)
        # 폴더, 파이프, 장치는 어휘 파일이 아니므로 열지 않고 건너뛴다(C-48, 평가 반복 7바퀴의 오류 5. 예전에는 Traceback)
        if fn.endswith(".goethe") and os.path.isfile(p):
            # 첫 줄만 보고 고른다. UTF-8 이 아닌 파일도 건너뛰지 않고(C-42, 오류 4) 고른 뒤 읽을 때 file-encoding 이다
            try:
                with open(p, "rb") as fh:
                    first = fh.readline().decode("utf-8", "replace").split()
            except OSError:     # 열지 못한 파일은 어휘인지 모른다. 그 파일을 알리고 고르지 않는다(C-48)
                closed.append(p)
                continue
            if first[:2] == ["vocabulary", name]:
                found.append(fn)
                if not only:
                    break
    # 찾은 어휘가 있어도 열지 못한 파일이 같은 이름의 어휘일 수 있으므로 말없이 고르지 않는다(결정 162. C-48 의 독립 검토)
    if closed:
        raise unreadable(closed[0], "vocabulary")
    if not found:
        raise GoetheError("vocabulary-not-found", {"line": 1}, name=name)
    if len(found) > 1:
        raise GoetheError("vocabulary-twice", {"line": 1}, name=name, n=len(found), files=", ".join(found))
    return os.path.join(d, found[0])


def rel(path):
    """진단에 싣는 파일 이름: 지금 폴더에서 본 상대 경로."""
    try:
        return os.path.relpath(path)
    except ValueError:      # 다른 드라이브(Windows)
        return path


def in_file(role, path, fn, *a):
    """fn 을 부르고, 그 안에서 난 해석 오류에 파일(path)과 그 구실(role)을 붙인다."""
    try:
        return fn(*a)
    except GoetheError as e:
        raise e.locate(file=rel(path), role=role)


def need_file(role, path):
    """명령에 준 파일(기능, 범위, 로그, 구현)은 보통 파일이어야 한다. 그 자리에 있어도 폴더, 파이프, 장치이면 열지 않고 그 까닭을 말한다(결정 471,
    C-98. 예전에는 있는데도 찾지 못했다고 했다). 파일을 돌려 넣은 /dev/stdin 은 보통 파일로 보이므로 읽는다."""
    if os.path.isfile(path):
        return
    more = {}
    if os.path.exists(path):
        more = {"form": "not-file", "reason": part("file-not-found", "folder" if os.path.isdir(path) else "special")}
    raise GoetheError("file-not-found", {"file": rel(path), "role": role},
                      what=part("file-not-found", role), path=rel(path), **more)


def load(feature_path, world_path=None, legacy_within=False):
    need_file("feature", feature_path)
    with utf8_file(feature_path, "feature") as fh:
        first = fh.readline()
    kind = first.split()[:1]
    if kind == ["function"]:   # 함수와 결정표를 받지 않는 명령(monitor)에 준 파일. 다른 명령은 그 전에 갈린다(2단계의 마)
        raise GoetheError("function-form", {"file": rel(feature_path), "role": "function", "line": 1}, form="command",
                          name=rel(feature_path))
    if kind == ["decision"]:
        raise GoetheError("decision-form", {"file": rel(feature_path), "role": "decision", "line": 1}, form="command",
                          name=rel(feature_path))
    # 첫 줄의 'uses <어휘>' 로 어휘를 찾는다. 첫 줄에 그것이 없으면(빈 파일, 앞의 빈 줄이나 주석 따위)
    # 오류 한 줄이다(G5). 예전에는 Traceback 이었다. 받던 첫 줄은 그대로 받는다.
    # 기능 이름이 uses 로 끝나도(Bonuses) 낱말 안의 uses 를 어휘로 읽지 않는다(C-40, 발견 1)
    m = re.match(r"\s*feature\s+\w+\s+uses\s+(\w+)", first) or re.search(r"\buses\s+(\w+)", first)
    if m is None:
        raise GoetheError("feature-header", {"file": rel(feature_path), "role": "feature", "line": 1},
                          text=first.rstrip("\r\n"))
    vocab_path = in_file("feature", feature_path, find_vocab, feature_path, m.group(1), grammar_mark(first) == "2")
    check_forms(feature_path, first, vocab_path)
    # 세 파일의 해석 오류를 모두 모아 한 번에 낸다. 어휘의 오류가 기능 파일을 읽는 데 쓰는 열거값(enums)을
    # 흐리지 않으므로(엔티티 줄은 따로 읽는다) 어휘에 오류가 있어도 기능 파일을 끝까지 읽는다.
    errors = []
    verrs, ferrs = Collect(), Collect()
    vocab = parse_vocab(vocab_path, verrs)
    errors += [e.locate(file=rel(vocab_path), role="vocabulary") for e in verrs.errors]
    feat = parse_feature(feature_path, vocab.enums, ferrs, vocab.names, legacy_within)
    errors += [e.locate(file=rel(feature_path), role="feature") for e in ferrs.errors]
    if world_path is None:
        world_path = os.path.join(os.path.dirname(os.path.abspath(feature_path)), "small.world")
    world, bound = None, False
    later = []      # 효과의 대상을 정한 뒤의 오류(changes, own). 범위와 행의 검사를 막지 않고 그 앞에 함께 낸다
    # lifecycle 머리줄에 경로가 없거나 reactions 머리줄을 읽지 못하면(parse_feature 의 row-form 오류) 대상을 모른다. 어휘의 첫 one of 필드를 말없이
    # 대상으로 삼지 않고, 대상에 기대는 검사(효과의 대상, 범위, 행)를 하지 않는다
    # 표의 머리를 잘못 적어(reaction Box) 모르는 절이 되었고 어휘에 one of 필드도 없으면 그 오류만 낸다. 표가 없다는 글을 덧붙이지
    # 않는다(평가 반복 23바퀴의 오류 4, C-81)
    misnamed = (feat.subject is None and vocab.subject is None
                and any(d.code == "unknown-section" for e in ferrs.errors for d in e.diagnostics))
    if not getattr(feat, "no_path", False) and not misnamed:
        try:
            bind_subject(vocab, feat, later)        # 범위 파일은 생애 주기의 대상과 효과를 알아야 읽을 수 있다
            bound = True
        except GoetheError as e:
            errors.append(e)
    if bound:
        errors += later
        try:
            need_file("world", world_path)
            world = in_file("world", world_path, parse_world, world_path, vocab)
            world.path = world_path
        except GoetheError as e:
            errors.append(e)
        if vocab.grammar == 2:      # 받는 사건의 effect: 와 값의 values(C-37 다). effect: 는 범위와 상관없이 본다
            from .function import attach    # 기능이 부르는 같은 폴더의 함수(C-54 가)
            errors += attach(feature_path, vocab, feat)
            errors += check_received(vocab, feat, world)
            errors += check_emitted_names(vocab, feat)
            errors += check_observes_blank(vocab, feat)     # observes 의 줄의 빈 항목과 빈 state 줄(결정 256, C-52)
            errors += check_observed_state(vocab, feat)     # observes 의 state 줄의 이름(9-2의 답, 결정 251, C-51)
            errors += check_constraint_events(feat)         # 가정과 타이머의 사건과 observes(11-1의 답, 결정 264, C-55)
            errors += check_count_events(vocab, feat)       # 어휘에도 observes 에도 없는 count of 의 사건(같음)
            errors += check_state_filters(vocab, feat)      # 상태로 고른 모음의 상태가 아닌 값(C-63)
            from .table import check_rows, check_broken_emits    # 새 꼴의 표의 이름, 갱신, 내보냄과 예시가 싣는 값(C-37 라)
            errors += check_rows(vocab, feat)
            errors += check_broken_emits(vocab, feat)    # if broken 의 emit(1단계의 사, PR #180 남은 질문 38, 결정 226)
        # 새 꼴의 호출 인자, 단위, 리터럴 0 으로 나눔(C-37 나). 다른 오류가 있으면 보지 않는다. does 와 효과의 필드에 (changes) 를 붙이라는 오류만
        # 있으면 보고, 붙여도 담을 수 없는 값이면 그 오류 대신 값의 오류만 낸다(C-112. 예전에는 붙인 뒤에야 알 수 있었다)
        unmarked, effects = getattr(feat, "unmarked", []), getattr(vocab, "unmarked", [])
        if vocab.grammar == 2 and len(unmarked) + len(effects) == len(errors):
            from .function import refusing_calls    # 거절할 수 있는 함수의 부름(C-54 가, 발견 20 의 가장 좁은 꼴)
            more = refusing_calls(vocab, feat, world)
            if not more:
                more = check_new_form(vocab, feat, world)
                if more:
                    lines = {d.at["line"] for e in more for d in e.diagnostics if d.at["role"] == "vocabulary"}
                    wrong = ({id(e) for e, r, u in unmarked if unfit(vocab, r, u)}
                             | {id(e) for e, at in effects if at["line"] in lines})
                    errors = [e for e in errors if id(e) not in wrong]
            errors += more
        if vocab.grammar == 2 and not errors:
            from .unused import broken_reads    # 식이 읽는, 어휘에 없는 필드와 정의(결정 386, 392)
            errors += broken_reads(vocab, feat, world)
    if errors:
        raise GoetheError.collect(errors)
    return vocab, feat, world


def declared_whole(ty, vocab):
    """받는 사건의 값의 타입 ty 를 values 줄 없이 선언된 전체로 열 때의 값들(결정 150). yes or no(이름 붙은 것과 괄호 안의
    것)와 열거 타입만 그렇게 열고, 수 타입은 None 이다(values 줄이 없으면 오류, 결정 108)."""
    if ty == "yes or no" or ty in vocab.bool_types:
        return ["yes", "no"]
    if ty in vocab.enum_types:
        return list(vocab.enum_types[ty])
    return None


def check_emitted_names(vocab, feat):
    """새 꼴의 observes emitted: 에만 적은 내보내는 사건(어휘에 선언하지 않은 사건, 결정 190)의 이름이 그 어휘의 열거 값(상태의
    이름 포함)과 같으면 읽을 때의 오류다(1단계의 사, PR #180 남은 질문 49, 결정 227). 예·아니오 값 yes, no 와 같은 이름도
    같은 자리, 같은 코드의 오류다(1단계의 사, PR #180 남은 질문 69, 결정 234. 어휘의 사건 이름 yes, no 를 막은 결정 228 과
    맞춤). 무엇과 같은지는 어휘 쪽(결정 215, 228)처럼 vocab-head 의 clash-enum 이나 clash-yesno 로 적는다. 어휘에 선언한
    사건은 parse_vocab 이 본다(결정 215, 228). 두 번 적은 이름은 한 번만 본다(겹침은 lint 의 listed-twice 주의)."""
    out = []
    at = {"file": rel(feat.path), "role": "feature", "section": "observes", "line": getattr(feat, "emitted_line", None)}
    for evn in dict.fromkeys(feat.emitted):
        if evn in vocab.events or evn in getattr(vocab, "event_heads", ()):
            continue
        if evn in vocab.enums:
            what = part("vocab-head", "clash-enum", value=evn)
        elif evn in ("yes", "no"):
            what = part("vocab-head", "clash-yesno", value=evn)
        else:
            continue
        out.append(GoetheError("row-emit", at, place="observes", event=evn,
                               reason=part("row-emit", "enum-name", vocab=vocab.name, what=what)))
    return out


def blank_lines(feat):
    """observes 의 received, emitted, state 가운데 콜론 뒤가 줄째로 빈 줄의 이름. 그 줄의 오류(check_observes_blank)만 알리고, 거기에
    적었어야 할 사건을 쓰는 자리마다 없는 사건이라는 오류를 덧붙이지 않는다(결정 439, C-82)."""
    return {key for key, _, whole, _ in getattr(feat, "observes_blank", ()) if whole}


def check_observes_blank(vocab, feat):
    """새 꼴의 observes 의 received, emitted, state 줄의 쉼표 앞이나 뒤의 빈 항목(항목마다 한 줄)과 콜론 뒤가 줄째로 빈 줄은 읽을
    때의 오류 observes-empty 다(PR #189 의 남은 질문 5의 답, 결정 256, C-52). 결정 251 이 resting: 에 정한 것과 같은 규칙이고,
    글은 in 칸과 on 칸의 빈 항목, resting: 의 빈 항목의 글과 맞췄다. 예전에는 빈 항목과 빈 줄을 말없이 버렸다. state : none 은
    예전처럼 받는다(check_observed_state). 빈 received 와 emitted 줄은 C-82 부터다(결정 439). 빈 줄의 글은 적을 줄을 그대로 보인다:
    received 는 표의 on 칸의 사건, emitted 는 행과 if broken 이 내보내는 사건이고, 그런 사건이 없으면 줄을 빼라고만 한다."""
    out = []
    for key, empties, whole, line in getattr(feat, "observes_blank", ()):
        at = {"file": rel(feat.path), "role": "feature", "section": "observes", "line": line}
        if key == "state" and whole:
            out.append(GoetheError("observes-empty", at, form="state-blank", state=state_line(vocab, feat)))
            continue
        if whole:
            used = dict.fromkeys(e for r in feat.rows for e in r["on"] if e) if key == "received" else emitted_used(feat)
            out.append(GoetheError("observes-empty", at, form=f"{key}-blank" if used else f"{key}-no-events",
                                   **({"events": ", ".join(used)} if used else {})))
            continue
        for _ in range(empties):
            out.append(GoetheError("observes-empty", at, form=key))
    return out


def emitted_used(feat):
    """어느 행이나 가정과 타이머의 if broken 이 내보내는 사건의 이름(적힌 차례의 사전의 열쇠). 닫힘 검사(closure.closure)가 emitted
    의 none 과 nothing 을 사건 이름으로 볼지 정하는 것과 같은 모음이다(새 꼴의 행은 sends, 옛 꼴의 행은 emits 의 글)."""
    used = [snd["event"] for r in feat.rows for snd in r.get("sends", [])]
    used += [re.match(r"\s*(\w*)", n).group(1) for r in feat.rows for n, _ in r.get("emits", [])]
    for c in [a["constraint"] for a in feat.assumptions if a.get("constraint")] + feat.timers:
        used += c["broken_emits"]
    for a in feat.assumptions:
        used += broken_events(a)
    return dict.fromkeys(used)


def broken_events(a):
    """가정 a 의 if broken 의 글이 내보내는 사건의 이름들(적힌 차례)."""
    return [x.split()[1] for x in (a.get("broken") or "").split(",") if x.strip().startswith("emit") and len(x.split()) > 1]


def opaque_alarms(feat):
    """opaque 가정의 if broken 이 내보내는 사건 → 그것을 적은 opaque 가정들의 번호. 그 가정이 깨졌는지는 기계가 알 수 없으므로 진술이 그 사건을
    언제 요구하는지 정하지 못한다(결정 474, C-100)."""
    out = {}
    for a in feat.assumptions:
        for e in dict.fromkeys(broken_events(a) if a["opaque"] else ()):
            out.setdefault(e, []).append(a["id"])
    return out


def check_constraint_events(feat):
    """새 꼴의 가정과 타이머가 제약하는 사건(콜론 앞)은 observes 의 received 에, only after 뒤의 사건은 received 나 emitted 에
    있어야 한다. 아니면 읽을 때의 오류 assumption-event 다(평가 반복 11바퀴의 설계 변경 11-1의 답 (가), 결정 264, C-55). 콜론
    앞의 빈 항목(쉼표 앞이나 뒤)도 같은 코드다(꼴 empty, 문장마다 한 번). 예전에는 말없이 받아, 모르는 사건을 센 가정은 늘
    지켜지거나(콜론 앞) 그 사건에 걸린 행을 공허하게 했다(only after 뒤). 겹친 이름(Go, Go)은 예전처럼 받고 한 번만 본다.
    opaque 가정은 사건을 적지 않으므로 보지 않는다. 글은 결정 251(state-undeclared)과 256(observes-empty)에 맞췄다.
    observes 절이 없으면 빈 항목만 본다. 모르는 이름은 닫힘 검사가 그 절이 없다고 알리는 것이 먼저다(table.check_rows 의
    모르는 수신 사건과 같은 까닭). emitted 의 none 과 nothing 은 닫힘 검사(emitted-none)처럼 어느 행이나 if broken 도
    내보내지 않으면 사건 이름으로 보지 않는다. received 는 거르지 않는다(받는 사건은 어휘에 선언하므로, 결정 190). 둘 다
    결정 264의 6(독립 검토가 짚음). 줄째로 빈 received 나 emitted 줄이 있으면 그 줄의 오류만 알린다(blank_lines)."""
    seen = "observes" in feat.present
    blank = blank_lines(feat)
    used = emitted_used(feat)
    received = list(dict.fromkeys(feat.received))
    emitted = [e for e in dict.fromkeys(feat.emitted) if e not in ("none", "nothing") or e in used]
    fpath = rel(feat.path)
    stmts = [("assumption", a["constraint"], {"section": "assumes", "statement": a["id"], "line": a.get("line")})
             for a in feat.assumptions if a.get("constraint")]
    stmts += [("timer", t, {"section": "observes", "statement": t["id"], "line": t.get("line")}) for t in feat.timers]
    out = []
    for kind, c, where in stmts:
        at = dict(where, file=fpath, role="feature")
        what = part("assumption-event", kind)
        if "" in c["events"]:
            out.append(GoetheError("assumption-event", at, what=what, id=c["id"], form="empty"))
        if not seen:
            continue
        for e in dict.fromkeys(c["events"]):
            if e and e not in received and "received" not in blank:
                out.append(GoetheError("assumption-event", at, what=what, id=c["id"], event=e,
                                       received=", ".join(received) or "없음"))
        if c["after"] not in received and c["after"] not in emitted and not blank & {"received", "emitted"}:
            out.append(GoetheError("assumption-event", at, what=what, id=c["id"], event=c["after"], form="after",
                                   events=", ".join(list(dict.fromkeys(received + emitted))) or "없음"))
    return out


def check_observed_state(vocab, feat):
    """새 꼴의 observes 의 state 줄에 적은 이름은 어휘의 '<엔티티>.<필드>' 다. 어휘에 없는 엔티티, 그 엔티티에 없는 필드,
    그 꼴이 아닌 이름은 읽을 때의 오류다(평가 반복 9바퀴의 설계 변경 9-2의 답 (가), 결정 251, C-51). 예전에는 말없이
    받았다. 이 줄은 diff 와 test 가 읽는다(test 는 결정 427부터). 글은 in 칸의 모르는 상태(unknown-state)와 맞췄다. 두 번 적은 이름은 한 번만 본다."""
    out = []
    at = {"file": rel(feat.path), "role": "feature", "section": "observes",
          "line": getattr(feat, "observed_state_line", None)}
    if "none" in feat.observed_state and len(feat.observed_state) > 1:
        # none 은 줄 전체가 none 일 때만 받는다(평가 반복 11바퀴의 설계 변경 11-3의 답 (가), 결정 266, C-55). 다른 이름과
        # 섞이거나 none 을 두 번 적은 줄은 줄마다 한 번 오류다. 예전에는 섞인 none 을 말없이 버렸다
        out.append(GoetheError("state-undeclared", at, name="none", vocab=vocab.name, form="none"))
    for name in dict.fromkeys(feat.observed_state):
        if name == "none":      # 바꾸는 필드가 없다는 낱말이다. 정말 없는지는 아래(state-missing)가 본다
            continue
        ename, dot, field = name.partition(".")
        ent = vocab.entities.get(ename)
        if not (dot and re.fullmatch(r"\w+", ename) and re.fullmatch(r"\w+", field)):
            out.append(GoetheError("state-undeclared", at, name=name, vocab=vocab.name, form="path"))
        elif ent is None:
            out.append(GoetheError("state-undeclared", at, name=name, entity=ename, vocab=vocab.name,
                                   entities=", ".join(vocab.entities)))
        elif ent.spec(field) is None:
            out.append(GoetheError("state-undeclared", at, name=name, entity=ename, field=field, vocab=vocab.name,
                                   fields=", ".join(nm for nm, _ in ent.fields), form="field"))
    # 바꾸는 필드를 빠뜨린 줄(결정 398, C-72. 예전에는 말없이 받았다). 줄에 다른 잘못(빈 항목은 check_observes_blank 가 알림)이
    # 있으면 그것만 알린다: 오타 하나에 오류 둘을 내지 않는다. 바꾸지 않는 필드를 더 적은 것은 받는다
    lines = [(empties, whole) for key, empties, whole, _ in getattr(feat, "observes_blank", ()) if key == "state"]
    if "observes" in feat.present and not lines and not getattr(feat, "observes_unread", False):
        # state 줄이 아예 없는 기능(결정 400, C-73. 예전에는 받았다). 글은 적을 줄을 그대로 보인다. observes 절이 통째로 없으면
        # 닫힘 검사의 missing-section 이 알리고(결정 405), 읽지 못한 줄이 있으면(state 의 오타일 수 있음) 그것부터 알린다
        out.append(GoetheError("state-missing", dict(at, line=feat.section_lines["observes"]), form="line",
                               state=state_line(vocab, feat)))
    if not out and not any(empties for empties, _ in lines) and feat.observed_state:
        gone = {k: v for k, v in changed_fields(vocab, feat).items() if k not in feat.observed_state}
        if gone:
            out.append(GoetheError("state-missing", at, names=list(gone), state=state_line(vocab, feat),
                                   fields=", ".join(f"{k}({v})" for k, v in gone.items())))
    return out


def state_line(vocab, feat):
    """observes 의 state 줄에 적을 글: 이미 적은 필드에 이 기능이 바꾸는데 빠진 필드를 이은 것이고, 없으면 none 이다. state 줄의 오류 셋이
    그대로 붙일 줄을 보이는 데 쓴다(C-76. 예전에는 줄이 아예 없을 때만 보였다)."""
    return ", ".join(dict.fromkeys([nm for nm in feat.observed_state if nm != "none"] + list(changed_fields(vocab, feat)))) or "none"


def changed_fields(vocab, feat):
    """이 기능이 바꾸는 필드 {'<엔티티>.<필드>': 바꾸는 곳의 글}(결정 398). 표의 대상의 상태 필드(in 과 다른 next 를 적은 행이
    있을 때), 행의 does 가 바꾸는 필드, 행이 내보내는 사건의 효과가 바꾸는 필드다. if broken 은 효과가 있는 사건을
    내보내지 못하므로(결정 426) 보지 않는다. 틀린 갱신과 효과는 그 자리의 오류가 따로 알린다."""
    table, out = feat.table, {}
    for r in feat.rows:
        if r.get("form") != 2 or r["kind"] != "transition":
            continue
        who = f"{table} #{r['id']}"
        if vocab.state_field and any(s != r["next"] for s in r["in"]):
            out.setdefault(f"{vocab.subject}.{vocab.state_field}", f"{who} 의 next")
        for u in r["does"]:
            if (vocab.subject, u["field"]) in vocab.changes:
                out.setdefault(f"{vocab.subject}.{u['field']}", f"{who} 의 does")
        for s in r["sends"]:
            eff = (vocab.events.get(s["event"]) or {}).get("effect")
            if eff and eff.get("kind"):
                out.setdefault(f"{eff['kind']}.{eff['field']}", f"{who} 가 내보내는 {s['event']} 의 효과")
    return out


def feature_exprs(vocab, feat):
    """기능의 식마다 (식, 자리의 이름, 자리)를 낸다. lint 의 count-unknown-event 가 보는 자리(불변식, 기한, 예시의 expect, 행의
    조건, does 와 emits 칸과 그 for every 의 모음, 내보내는 사건의 어휘 effect:)와 같다. 효과는 대상과 양을 한 목록으로 낸다."""
    fpath = rel(feat.path)
    table = getattr(feat, "table", "lifecycle")
    places = [(i["expr"], i["id"], {"section": "always", "statement": i["id"], "line": i.get("line")})
              for i in feat.invariants]
    places += [(w["expr"], w["id"], {"section": "within", "statement": w["id"], "line": w.get("line")})
               for w in feat.within]
    places += [(e["expect"], e["id"], {"section": "examples", "statement": e["id"], "line": e.get("line")})
               for e in feat.examples]
    for r in feat.rows:
        cells = [r["guard"]] if r["guard"] is not None else []
        cells += [u["amount"] for u in r.get("does", [])] + [u["foreach"][1] for u in r.get("does", []) if u["foreach"]]
        cells += [a["expr"] for s in r.get("sends", []) for a in s["args"]]
        cells += [s["foreach"][1] for s in r.get("sends", []) if s["foreach"]]
        places += [(e, f"{table} #{r['id']}", {"section": table, "row": r["id"], "line": r.get("line")}) for e in cells]
    for e, who, where in places:
        yield e, who, dict(where, file=fpath, role="feature")
    for nm in dict.fromkeys(feat.emitted):
        eff = vocab.events.get(nm, {}).get("effect")
        if eff:
            yield ([eff["target"], eff["amount"]], f"{nm} 의 effect",
                   {"file": rel(vocab.path) if vocab.path else None, "role": "vocabulary",
                    "line": getattr(eff["text"], "no", None)})


def count_places(vocab, feat):
    """기능의 식(feature_exprs)이 읽는 count of 의 자리마다 (사건, 자리의 이름, 자리)를 낸다. 식마다 같은 사건은 처음 한 번만
    낸다."""
    from .ir import walk
    for e, who, where in feature_exprs(vocab, feat):
        for evn in dict.fromkeys(n[1] for n in walk(e) if n[0] == "count"):
            yield evn, who, where


def state_filters(e):
    """식 e 가 상태로 고르는 모음마다 (엔티티, 상태의 이름)을 적힌 차례로 낸다."""
    from .ir import walk
    return [(n[1], st) for n in walk(e) if n[0] == "ents" for st in n[2] or ()]


def check_state_filters(vocab, feat):
    """새 꼴의 식에서 상태로 고른 모음('<복수형> in <상태>')의 in 뒤의 이름은 생애 주기 대상의 상태다. 그 엔티티의 다른 필드의 열거
    값처럼 상태가 아닌 값은 읽을 때의 오류 unknown-state(collection)다(평가 반복 17바퀴의 오류 3, C-63). 파서는 어휘의 열거
    값이면 받으므로(expr.coll), 예전에는 모음이 늘 비어 for every 가 언제나 참이었다. 상태가 없는 대상(reactions 표)을 상태로
    고른 것도 같다. 어휘의 정의에는 모음을 적지 못하므로(define_reads) 기능의 식만 본다. 대상이 아닌 엔티티를 상태로 고른 것은
    예전처럼 평가할 때의 bad-collection 이다.
    어휘에 없는 이름도 같은 글로 알린다(평가 반복 59바퀴의 59-2, C-112). 예전에는 파서가 받지 않아 "':' 가 필요함"이었다. 대상이 아닌
    엔티티에 적었으면 평가되지 않는 자리라도 예전처럼 오류여야 하므로 여기서 bad-collection 을 낸다."""
    out = []
    if vocab.state_field is None:
        known, more = (), {"form": "collection-none", "entity": vocab.subject}
    else:
        known, more = vocab.states, {"form": "collection", "field": f"{vocab.subject}.{vocab.state_field}",
                                     "states": ", ".join(vocab.states)}
    for e, who, where in feature_exprs(vocab, feat):
        for ename, st in dict.fromkeys(state_filters(e)):
            if ename != vocab.subject:
                if st not in vocab.enums:
                    out.append(GoetheError("bad-collection", where, entity=ename))
            elif st not in known:
                out.append(GoetheError("unknown-state", where, where=who, state=st, **more))
    return out


def check_count_events(vocab, feat):
    """새 꼴의 count of 가 어휘에도 observes 에도 없는 사건을 세면 읽을 때의 오류다(평가 반복 9바퀴의 설계 변경 9-2의 답
    (가), 결정 251, C-51). 예전에는 lint 의 count-unknown-event 주의만 냈다(그 횟수는 늘 0). 어휘에 있지만 observes 에
    없는 사건은 예전처럼 그 주의다. observes 의 emitted 에만 적은 내보내는 사건(결정 190, 227)은 이 기능의 사건이라 예전처럼
    받는다(가장 좁은 꼴, C-51 의 PR 의 남은 질문). 줄째로 빈 received 나 emitted 줄이 있으면 그 줄의 오류만 알린다(blank_lines)."""
    if blank_lines(feat) & {"received", "emitted"}:
        return []
    known = set(vocab.events) | set(getattr(vocab, "event_heads", ())) | set(feat.received) | set(feat.emitted)
    out = []
    for evn, who, where in count_places(vocab, feat):
        if evn not in known:
            out.append(GoetheError("count-undeclared", where, where=who, event=evn, vocab=vocab.name))
    return out


# 받는 사건의 값의 이름으로 쓸 수 없는 문법의 낱말(결정 261, 2단계의 바). 받은 값은 행의 when, does, emits 칸의 식에서 이름으로
# 읽으므로, 그 세 칸에서 지금 문법이 낱말로 읽는 것 모두다(부록의 cond, expr, does, emits 와 since guard 의 guard). 다른 자리의
# 낱말(resting, received, drop 따위)과 아직 받지 않는 구문의 낱말(now, contains, with, first 따위)은 막지 않는다. yes 와 no 는
# event_values 의 clash 가 본다(결정 212)
ROW_WORDS = frozenset("""
    for every some in whenever exactly when either or and not
    equals is one of at least most more less than between inclusive
    remainder by larger smaller sum where count times divided rounded toward zero half up even down to as since guard
    any nothing becomes increases decreases
""".split())


def check_received(vocab, feat, world):
    """새 꼴의 받는 사건(C-37 다). effect: 는 내보내는 사건에만 붙고(결정 135), 받는 사건의 값의 수 타입은 범위의 values 가
    열어야 한다(결정 108). yes or no 와 열거 타입은 values 줄이 없으면 선언된 전체로 연다(결정 150, declared_whole).
    받는 사건은 모두 어휘에 선언한다. 선언하지 않은 받는 사건은 오류다(결정 190, 1단계의 사). event 줄이 있지만 그 줄의
    읽기 오류로 등록되지 못했거나 그 줄이 인자를 거절한 사건은 그 선언의 오류만 낸다. received 에 두 번 적은 이름은
    한 번만 본다(겹침은 lint 의 listed-twice 주의).

    받는 사건의 엔티티 인자는 표의 대상을 가리키는 것 하나다. 다른 엔티티를 가리키는 인자가 있거나 엔티티 인자가 없으면
    읽을 때의 오류 event-value 다(1단계의 사, PR #180 남은 질문 21, 결정 222). monitor 가 그런 사건을 기록 형식 2판의
    로그에서 받지 않는 것(log-syntax 의 in-params, 남은 질문 15 의 (가))과 같은 조건이다. 자리는 받는 사건의 effect: 처럼
    어휘의 그 사건의 줄이다.

    받는 사건의 값의 이름이 문법의 낱말(ROW_WORDS)과 같으면 같은 자리의 event-value(word)다(결정 261, 2단계의 바).
    내보내기만 하는 사건의 값의 이름은 식에서 읽지 않고 emits 칸의 ':' 앞에만 오므로 보지 않는다."""
    out = []
    for evn in dict.fromkeys(feat.received):
        d = vocab.events.get(evn)
        if d is None and (evn in getattr(vocab, "event_heads", ()) or evn in feat.guessed):
            continue
        if d is None:
            out.append(GoetheError("received-undeclared",
                                   {"file": rel(feat.path), "role": "feature", "section": "observes",
                                    "line": getattr(feat, "received_line", None)}, event=evn, vocab=vocab.name,
                                   **({"form": "none"} if evn in ("none", "nothing") else {})))
            continue
        # 엔티티의 이름이 아닌 인자(event Refund(Won))는 그 선언의 event-value(not-entity)만 낸다. 선언이 인자를 거절한
        # 사건(broken, parse_vocab)도 그 선언의 오류만 낸다
        others = [p for p in d["params"] if vocab.names.lookups.get(p) not in (None, vocab.subject)]
        if not d.get("broken") and (others or not d["params"]):
            at = {"file": rel(vocab.path), "role": "vocabulary", "line": d.get("line")}
            rule = {"feature": feat.name, "subject": vocab.subject, "var": vocab.subject_var}
            reason = (part("event-value", "received-other",
                           entities=", ".join(vocab.names.lookups[p] for p in others), **rule) if others
                      else part("event-value", "received-none", **rule))
            out.append(GoetheError("event-value", at, event=evn, name=", ".join(others) or vocab.subject_var,
                                   subject=vocab.subject, reason=reason))
        for val in d["values"]:
            if val["name"] in ROW_WORDS:
                at = {"file": rel(vocab.path), "role": "vocabulary", "line": val["line"]}
                out.append(GoetheError("event-value", at, event=evn, name=val["name"],
                                       reason=part("event-value", "word", name=val["name"])))
        eff = d["effect"]
        if eff:
            at = {"file": rel(vocab.path), "role": "vocabulary", "line": getattr(eff["text"], "no", None)}
            out.append(GoetheError("effect-target", at, text=eff["text"],
                                   reason=part("effect-target", "received", event=evn)))
        for val in d["values"] if world is not None else []:    # 범위를 읽지 못했으면 values 는 보지 않는다
            ty = val["type"]
            if ty in world.values or declared_whole(ty, vocab) is not None:
                continue
            name = world.name or os.path.basename(world.path)   # world 줄이 없는 범위는 파일 이름으로 가리킨다
            out.append(GoetheError("values-missing", {"file": rel(world.path), "role": "world"}, event=evn,
                                   name=val["name"], type=ty,
                                   reason=part("values-missing", "missing", type=ty, world=name)))
    return out


def check_forms(feature_path, first, vocab_path):
    """기능과 어휘의 머리줄의 꼴의 표지를 본다(C-37 나). 받지 않는 표지와, 기능과 어휘의 꼴이 다른 것은 읽기 전에 멈춘다.
    표지가 없는 옛 꼴은 1단계의 사부터 오류다(결정 140). 이전 도구만 reading_old_form 안에서 옛 꼴을 읽는다."""
    fat = {"file": rel(feature_path), "role": "feature", "line": 1}
    feature_form = grammar_of(grammar_mark(first), fat)
    with utf8_file(vocab_path, "vocabulary") as fh:
        vhead = fh.readline()
    vat = {"file": rel(vocab_path), "role": "vocabulary", "line": 1}
    vocab_form = grammar_of(grammar_mark(vhead), vat)
    if not _OLD_FORM_OK:        # 옛 꼴은 오류다(결정 140, 1단계의 사). 이전 도구만 reading_old_form 안에서 읽는다
        for form, head, at, role in ((feature_form, first, fat, "feature"), (vocab_form, vhead, vat, "vocabulary")):
            if form == 1:
                name = head.split()[1] if len(head.split()) > 1 else "(이름 없음)"
                raise GoetheError("grammar-form", at, name=name,
                                  reason=part("grammar-form", "retired", what=part("grammar-form", role), name=name))
    if feature_form != vocab_form:
        words = {1: part("grammar-form", "old"), 2: part("grammar-form", "new")}
        fname, vname = first.split()[1], vhead.split()[1]
        raise GoetheError("grammar-form", fat, feature=fname, vocab=vname, feature_form=feature_form,
                          vocab_form=vocab_form,
                          reason=part("grammar-form", "mismatch", feature=fname, vocab=vname,
                                      feature_form=words[feature_form], vocab_form=words[vocab_form]))
