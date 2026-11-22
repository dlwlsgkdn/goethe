# -*- coding: utf-8 -*-
"""IR: 구문(syntax, expr)이 만들고 나머지 모듈이 읽는 자료형과, 식 트리를 순회하는 walk.

어휘(Vocab), 기능(Feature), 범위(World)는 속성만 가진 객체다.
기능의 문장과 행은 사전이고, 식은 꼬리표를 앞에 단 튜플이다.

식 트리 (expr.Parser 가 만들고 model.ev 가 평가한다)
  ("num", 수)  ("var", 이름)  ("field", 식, 필드)  ("bin", "+" 또는 "-", 식, 식)
  ("cmp", 비교어, 식, 식)  ("oneof", 식, [이름…])  ("not", 식)  ("and", 식, 식)
  ("forall" 또는 "forsome", 변수, 모음, 식)  ("count", 사건, 식)  ("sum", 식, 변수, 모음, 조건 또는 None)
  ("stockof", 경로)  ("call", 정의 이름, [식…])
모음
  ("orders", 상태 목록 또는 None)  ("stocks",)  ("linesof", 모음)  ("pathcoll", 경로)
"""


SECTIONS = ["assumes", "observes", "lifecycle", "always", "within",
            "policy", "delegated", "outside", "examples"]
REQUIRED_SECTIONS = SECTIONS[:8]


# 어휘 파일 하나. states 는 생애 주기의 상태(Order.state 의 값)이고, enums 는 어휘에 나온 모든 one of 값이다.
# defines 는 {이름: {params, expr, since, text, has_sub}}, events 는 {이름: {"effect": (경로, +1 또는 -1, 양) 또는 None}}.
class Vocab:
    def __init__(self):
        self.name, self.enums, self.states = None, set(), []
        self.defines, self.events, self.path = {}, {}, None


# 기능 파일 하나. syntax.parse_feature 가 속성을 채운다.
#   머리: path, name, uses, approval, present(나온 절의 이름들)
#   assumes: assumptions    observes: received, emitted, observed_state, timers
#   lifecycle: resting, rows, lifecycle_requires. 행은 사전이다(id, in, on, kind, guard, guard_text, next, emits, since, handler)
#   always: invariants    within: within    policy: policy_none
#   delegated, outside, examples: 같은 이름의 속성
class Feature:
    pass


# 범위 파일 하나. stocks 는 {재고: on_hand}, orders 는 {주문: [(재고, 수량), …]}. path 는 syntax.load 가 붙인다.
class World:
    def __init__(self):
        self.name, self.stocks, self.orders = None, {}, {}


def walk(e):
    """식의 모든 노드를 순회한다."""
    if isinstance(e, tuple):
        yield e
        for x in e[1:]:
            yield from walk(x)
    elif isinstance(e, list):
        for x in e:
            yield from walk(x)
