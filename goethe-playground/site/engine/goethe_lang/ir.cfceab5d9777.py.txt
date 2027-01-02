# -*- coding: utf-8 -*-
"""IR: 구문(syntax, expr)이 만들고 나머지 모듈이 읽는 자료형과, 식 트리를 순회하는 walk.

어휘(Vocab), 기능(Feature), 범위(World)는 속성만 가진 객체다.
기능의 문장과 행은 사전이고, 식은 꼬리표를 앞에 단 튜플이다.

식 트리 (expr.Parser 가 만들고 model.ev 가 평가한다)
  ("num", 수)  ("var", 이름)  ("field", 식, 필드)  ("bin", "+" 또는 "-", 식, 식)
  ("cmp", 비교어, 식, 식)  ("oneof", 식, [이름…])  ("not", 식)  ("and", 식, 식)
  ("forall" 또는 "forsome", 변수, 모음, 식)  ("count", 사건, 식)  ("sum", 식, 변수, 모음, 조건 또는 None)
  ("lookup", 엔티티, 경로)  ("call", 정의 이름, [식…])
  ("implies", 식, 식)  ("iff", 식, 식)  ("between", 식, 아래 끝, 위 끝, 아래 끝 포함, 위 끝 포함)
  implies 는 'whenever A: B', iff 는 'A exactly when B', between 은 'x between A and B inclusive' 다(C-05).
  원문의 between 은 늘 양 끝을 포함한다. 끝을 뺀 between 은 questions 의 변이(endpoint)만 만든다.
  lookup 은 '<엔티티> of <경로>'(예: stock of line.sku)다. 경로의 값을 이름으로 가진 그 엔티티의 인스턴스.
  새 꼴(grammar: 2, C-37 나)의 노드는 expr 의 Parser2 머리말에 있다(times, div, rem, larger, smaller, as, since).
모음
  ("ents", 엔티티, 상태 목록 또는 None)  ("listof", 목록 필드, 모음)  ("pathcoll", 경로)
  ents 는 엔티티 이름의 복수형(orders, stocks, documents), listof 는 '<목록 필드> of <모음>'(lines of orders)이다.

값
  엔티티의 인스턴스는 (엔티티, 이름) 튜플이다. 예: ("Order", "o1"), ("Stock", "A").
  목록 필드의 항목은 (ITEM, 주인 인스턴스, 목록 필드, 순번) 튜플이다.
  수는 int, 상태와 이름은 str 이다.
"""

from collections import namedtuple

ITEM = "@item"     # 목록 항목 튜플의 꼬리표. 엔티티 이름과 겹치지 않는다.

# 엔티티와 그 필드는 어휘가 선언한 것만 있다. 예전에는 어휘가 선언하지 않은 Stock 과 OrderLine(PRELUDE)과
# 대상 엔티티의 'lines : list of OrderLine' 을 검사기가 두었는데, 2026-11-24의 소유자 결정으로 없앴다
# (평가 보고서 2026-11-24-proposal-vocabulary-grammar 의 발견 2, 실험 x2).
NUMERIC = {"Count"}   # 어휘에 type 선언이 없어도 수로 읽는 타입(새 꼴에서 그 이름의 엔티티나 열거·예·아니오 타입을 선언하면 그것이다, C-81, C-83)

# 새 꼴(grammar: 2) 어휘의 수 타입 하나(C-37 나). unit 은 단위(없으면 None), lo 와 hi 는 아래와 위 한계,
# step 은 1 이상의 정수, values 는 'one of' 의 값들(없으면 None), line 은 선언 줄이다.
NumType = namedtuple("NumType", "name unit lo hi step values line")

class Ev(tuple):
    """시나리오의 한 걸음: (사건, 인스턴스)로 풀리고 받은 사건의 값을 args((이름, 값)의 튜플)에 싣는다(C-37 라).

    값을 싣지 않는 걸음은 지금처럼 (사건, 인스턴스) 튜플이다. 값이 있는 걸음도 'for e, o in 시나리오' 로 풀리고,
    같은지와 해시와 repr 은 값까지 본다."""

    def __new__(cls, event, inst, args=()):
        self = tuple.__new__(cls, (event, inst))
        self.args = tuple(args)
        return self

    def __eq__(self, other):
        return tuple.__eq__(self, other) and self.args == getattr(other, "args", ())

    def __ne__(self, other):
        return not self == other

    def __hash__(self):
        return hash((tuple(self), self.args))

    def __repr__(self):
        return f"Ev({self[0]!r}, {self[1]!r}, {self.args!r})"

    def __reduce__(self):
        return Ev, (self[0], self[1], self.args)


def step_of(event, inst, args=()):
    """값이 있으면 Ev, 없으면 지금의 (사건, 인스턴스) 튜플."""
    return Ev(event, inst, args) if args else (event, inst)


def args_of(x):
    """시나리오의 한 걸음이 싣는 받은 사건의 값((이름, 값)의 튜플). 없으면 빈 튜플."""
    return getattr(x, "args", ())


def held_back(e, env, true, items, depth=0):
    """always 나 within 의 문장 e 를 환경 env 에서 견주었으면 None, 아니면 막은 곳 (깊이, 갈래)(결정 450, 452). 문장은 바깥의 for every 와 whenever 의
    조건을 지나 그 뒤의 조건을 계산했을 때 견준 것이다. 그 안쪽의 and, or 가 일부만 계산되었어도 견준 것으로 센다. 갈래는 every(볼 것이 없음)와
    whenever(조건이 거짓)이고, true(식, 환경)와 items(모음, 환경)는 부른 쪽의 평가다."""
    if e[0] == "forall":
        got = [held_back(e[3], {**env, e[1]: x}, true, items, depth + 1) for x in items(e[2], env)]
        return None if None in got else max(got, default=(depth, "every"))
    if e[0] == "implies":
        return held_back(e[2], env, true, items, depth + 1) if true(e[1], env) else (depth, "whenever")
    return None


def trace_json(tr):
    """--json 에 싣는 시나리오: 걸음마다 [사건, 인스턴스] 이고, 값이 있으면 셋째에 {이름: 값} 을 싣는다."""
    return [list(x) + ([dict(args_of(x))] if args_of(x) else []) for x in tr]


class NV(namedtuple("NV", "name value")):
    """내보낸 사건이 이름으로 싣는 값(C-37 라). 출력에서는 '이름: 값' 이다."""

    def __repr__(self):
        return f"{self.name}: {self.value}"

    __str__ = __repr__


EVIDENCE = ("proved", "checked", "tested", "monitored", "assumed")     # requires 에 적는 증거의 종류

SECTIONS = ["assumes", "observes", "lifecycle", "always", "within",
            "policy", "delegated", "outside", "examples"]
REQUIRED_SECTIONS = SECTIONS[:8]


# 엔티티 하나. fields 는 선언 순서의 [(필드, 종류)] 이고, 종류는 다음 가운데 하나다.
#   ("enum", [값…])  ("list", 항목 엔티티)  ("num",)  ("ref", 엔티티)  ("name",)
# ref 는 다른 엔티티를 그 이름으로 가리키는 필드, name 은 수도 엔티티도 아닌 이름 타입(Sku 등)이다.
class Entity:
    def __init__(self, name, fields=()):
        self.name, self.fields = name, list(fields)
        self.line = None        # 어휘에 선언한 줄

    def spec(self, field):
        for nm, sp in self.fields:
            if nm == field:
                return sp
        return None

    def list_field(self):
        lists = [nm for nm, sp in self.fields if sp[0] == "list"]
        return lists[0] if len(lists) == 1 else None


# 식의 파서가 아는 이름들. 엔티티의 소문자 이름(stock of 의 stock), 복수형(stocks), 목록 필드(lines of 의 lines).
class Names:
    def __init__(self, entities):
        self.lookups = {e.lower(): e for e in entities}
        self.plurals = {e.lower() + "s": e for e in entities}
        self.lists = {nm for ent in entities.values() for nm, sp in ent.fields if sp[0] == "list"}


# 어휘 파일 하나. enums 는 어휘에 나온 모든 one of 값이고, entities 는 {이름: Entity}(선언 순서)다.
# subject, state_field, states 는 생애 주기의 대상 엔티티와 그 상태 필드, 상태 목록이다(syntax.bind_subject 가 정한다).
# defines 는 {이름: {params, expr, since, text, has_sub, line, result, head}}. result 는 결과 타입의 글(없으면 None)이다.
# events 는 {이름: {"params": [변수…], "effect": None 또는 {target, field, sign, amount, kind, text}}}.
# dynamic 은 사건의 효과가 바꾸는 [(엔티티, 필드)] 이다.
# grammar 는 꼴(1 은 옛 꼴, 2 는 머리줄에 grammar: 2 를 단 새 꼴)이다. 새 꼴만 types({이름: NumType})와
# field_types({(엔티티, 필드): 타입 이름})를 채운다. 옛 꼴의 수 타입은 지금처럼 numeric 에 이름만 있다.
class Vocab:
    def __init__(self):
        self.name, self.enums, self.states = None, set(), []
        self.defines, self.events, self.path = {}, {}, None
        self.entities, self.numeric, self.names = {}, set(NUMERIC), Names({})
        self.subject, self.state_field, self.subject_var, self.dynamic = None, None, None, []
        self.grammar, self.types, self.field_types, self.bool_fields = 1, {}, {}, set()
        # 새 꼴의 이름 붙은 조건·열거 타입(type Flag is yes or no, type Phase is one of …)과 열거인 필드(C-37 나)
        self.bool_types, self.enum_types, self.enum_fields = set(), {}, set()
        # 새 꼴의 (changes) 필드 {(엔티티, 필드)}(C-37 다). 지금 쓰는 곳은 범위의 bound 다
        self.changes = set()
        # 새 꼴에서 선언이 틀렸거나 아직 읽지 않는 타입의 이름과 필드의 타입 낱말 {(엔티티, 필드): 낱말}. 뒤따르는 오류를 내지 않는 데 쓴다
        self.broken_types, self.field_words = set(), {}
        # 어휘에 event 줄이 있는 사건의 이름. 줄의 읽기 오류로 events 에 등록되지 못한 것도 든다(그 선언의 오류만 내는 데 쓴다)
        self.event_heads = set()


# 기능 파일 하나. syntax.parse_feature 가 속성을 채운다.
#   머리: path, name, uses, grammar(어휘와 같은 뜻), approval, present(나온 절의 이름들), subject(lifecycle 머리줄의 (엔티티, 필드) 또는 None)
#   no_path(새 꼴의 lifecycle 머리줄에 경로가 없거나 reactions 머리줄을 읽지 못해 대상을 모름. syntax.load 가 대상에 기대는 검사를 건너뛴다)
#   assumes: assumptions    observes: received, emitted, observed_state, timers
#   lifecycle: resting, rows, lifecycle_requires. 행은 사전이다(id, in, on, kind, guard, guard_text, next, emits, since, handler)
#   always: invariants    within: within    policy: policy_none(옛 꼴만. 새 꼴에는 이 절이 없다)
#   delegated, outside, examples: 같은 이름의 속성
class Feature:
    pass


def sentence_texts(feat):
    """문장의 글 {번호: 글}. impossible 행이 근거로 들 수 있는 문장(가정, 타이머, 불변식, 기한)이다(expand 와 audit 이 씀)."""
    out = {s["id"]: s["text"] for s in feat.assumptions + feat.invariants + feat.within}
    out.update({t["id"]: t["text"] for t in feat.timers if t.get("text")})
    return out


ASIDE = {"delegated": "위임(delegated)", "outside": "관할 밖(outside)", "examples": "예시(examples)"}   # 근거가 되지 못하는 문장의 절


def aside(feat, sid):
    """근거로 든 번호 sid 가 이 기능의 위임, 관할 밖, 예시의 문장이면 그 절을 말하는 글의 꼴과 인자, 아니면 빈 사전이다(평가 반복 21바퀴의
    오류 7, C-78. 예전에는 파일에 있는 문장을 없다고 했다)."""
    return next(({"form": "aside", "kind": kind} for sec, kind in ASIDE.items() if any(s["id"] == sid for s in getattr(feat, sec))), {})


# 범위 파일 하나. ents 는 {엔티티: {이름: {"fields": {필드: 값}, "items": [(값, 값)…], "line": 줄}}} 이다.
# fields 와 items 는 범위 파일에 적힌 그대로이고, 적지 않은 필드의 값은 model 이 정한다.
# orders 는 {생애 주기 대상의 이름: 목록 항목}, stocks 는 {재고: on_hand} 이다(예전 꼴. 구현의 접점과 check 의 머리줄이 쓴다).
# path 는 syntax.load 가 붙인다.
# values 는 새 꼴의 들어올 값 {타입: [값…]}, bounds 는 bound 줄 {(엔티티, 필드): 위 한계}다(C-37 다, 12절).
# value_lines 와 bound_lines 는 그 줄(번호는 .no)이다. 두 번 적은 줄을 가리고, 범위의 끝과 처음 값의 오류를 bound 줄에 단다.
class World:
    def __init__(self):
        self.name, self.stocks, self.orders, self.ents = None, {}, {}, {}
        self.values, self.bounds, self.bound_lines, self.value_lines = {}, {}, {}, {}


def walk(e):
    """식의 모든 노드를 순회한다."""
    if isinstance(e, tuple):
        yield e
        for x in e[1:]:
            yield from walk(x)
    elif isinstance(e, list):
        for x in e:
            yield from walk(x)
