# -*- coding: utf-8 -*-
"""IR: 구문(syntax, expr)이 만들고 나머지 모듈이 읽는 자료형과, 식 트리를 순회하는 walk.

어휘(Vocab), 기능(Feature), 범위(World)는 속성만 가진 객체다.
기능의 문장과 행은 사전이고, 식은 꼬리표를 앞에 단 튜플이다.

식 트리 (expr.Parser 가 만들고 model.ev 가 평가한다)
  ("num", 수)  ("var", 이름)  ("field", 식, 필드)  ("bin", "+" 또는 "-", 식, 식)
  ("cmp", 비교어, 식, 식)  ("oneof", 식, [이름…])  ("not", 식)  ("and", 식, 식)
  ("forall" 또는 "forsome", 변수, 모음, 식)  ("count", 사건, 식)  ("sum", 식, 변수, 모음, 조건 또는 None)
  ("lookup", 엔티티, 경로)  ("call", 정의 이름, [식…])
  lookup 은 '<엔티티> of <경로>'(예: stock of line.sku)다. 경로의 값을 이름으로 가진 그 엔티티의 인스턴스.
모음
  ("ents", 엔티티, 상태 목록 또는 None)  ("listof", 목록 필드, 모음)  ("pathcoll", 경로)
  ents 는 엔티티 이름의 복수형(orders, stocks, documents), listof 는 '<목록 필드> of <모음>'(lines of orders)이다.

값
  엔티티의 인스턴스는 (엔티티, 이름) 튜플이다. 예: ("Order", "o1"), ("Stock", "A").
  목록 필드의 항목은 (ITEM, 주인 인스턴스, 목록 필드, 순번) 튜플이다.
  수는 int, 상태와 이름은 str 이다.
"""


ITEM = "@item"     # 목록 항목 튜플의 꼬리표. 엔티티 이름과 겹치지 않는다.

# 어휘가 선언하지 않았을 때 검사기가 두는 엔티티. 예전 검사기가 고정해 두었던 주문 접수의 꼴이다.
# 생애 주기 대상에 목록 필드가 없으면 'lines : list of OrderLine' 도 둔다(syntax.bind_subject).
PRELUDE = (("Stock", (("sku", "Sku"), ("on_hand", "Count"), ("reserved", "Count"))),
           ("OrderLine", (("sku", "Sku"), ("quantity", "Count"))))
NUMERIC = {"Count"}   # 어휘에 type 선언이 없어도 수로 읽는 타입

SECTIONS = ["assumes", "observes", "lifecycle", "always", "within",
            "policy", "delegated", "outside", "examples"]
REQUIRED_SECTIONS = SECTIONS[:8]


# 엔티티 하나. fields 는 선언 순서의 [(필드, 종류)] 이고, 종류는 다음 가운데 하나다.
#   ("enum", [값…])  ("list", 항목 엔티티)  ("num",)  ("ref", 엔티티)  ("name",)
# ref 는 다른 엔티티를 그 이름으로 가리키는 필드, name 은 수도 엔티티도 아닌 이름 타입(Sku 등)이다.
# implicit 는 어휘가 선언하지 않아 검사기가 둔 것(PRELUDE)이다.
class Entity:
    def __init__(self, name, implicit=False):
        self.name, self.fields, self.implicit = name, [], implicit
        self.implicit_fields = set()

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
        self.lists = {"lines"} | {nm for ent in entities.values() for nm, sp in ent.fields if sp[0] == "list"}


# 어휘 파일 하나. enums 는 어휘에 나온 모든 one of 값이고, entities 는 {이름: Entity}(선언 순서)다.
# subject, state_field, states 는 생애 주기의 대상 엔티티와 그 상태 필드, 상태 목록이다(syntax.bind_subject 가 정한다).
# defines 는 {이름: {params, expr, since, text, has_sub}},
# events 는 {이름: {"params": [변수…], "effect": None 또는 {target, field, sign, amount, kind, text}}}.
# dynamic 은 사건의 효과가 바꾸는 [(엔티티, 필드)] 이다.
class Vocab:
    def __init__(self):
        self.name, self.enums, self.states = None, set(), []
        self.defines, self.events, self.path = {}, {}, None
        self.entities, self.numeric, self.names = {}, set(NUMERIC), Names({})
        self.subject, self.state_field, self.subject_var, self.dynamic = None, None, None, []


# 기능 파일 하나. syntax.parse_feature 가 속성을 채운다.
#   머리: path, name, uses, approval, present(나온 절의 이름들), subject(lifecycle 머리줄의 (엔티티, 필드) 또는 None)
#   assumes: assumptions    observes: received, emitted, observed_state, timers
#   lifecycle: resting, rows, lifecycle_requires. 행은 사전이다(id, in, on, kind, guard, guard_text, next, emits, since, handler)
#   always: invariants    within: within    policy: policy_none
#   delegated, outside, examples: 같은 이름의 속성
class Feature:
    pass


# 범위 파일 하나. ents 는 {엔티티: {이름: {"fields": {필드: 값}, "items": [(값, 값)…], "line": 줄}}} 이다.
# fields 와 items 는 범위 파일에 적힌 그대로이고, 적지 않은 필드의 값은 model 이 정한다.
# orders 는 {생애 주기 대상의 이름: 목록 항목}, stocks 는 {재고: on_hand} 이다(예전 꼴. 구현의 접점과 check 의 머리줄이 쓴다).
# path 는 syntax.load 가 붙인다.
class World:
    def __init__(self):
        self.name, self.stocks, self.orders, self.ents = None, {}, {}, {}


def walk(e):
    """식의 모든 노드를 순회한다."""
    if isinstance(e, tuple):
        yield e
        for x in e[1:]:
            yield from walk(x)
    elif isinstance(e, list):
        for x in e:
            yield from walk(x)
