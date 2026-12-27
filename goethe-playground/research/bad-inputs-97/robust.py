#!/usr/bin/env python3
"""잘못된 입력에 대한 견고성 실험. 경우마다 격리된 폴더를 만들어 goethe.py 를 서브프로세스로 돌린다.

쓰는 법 (저장소로 옮기며 바꿈):
  python3 robust.py <출력폴더> [--no-run] [사례 id ...]
  <출력폴더>/<사례 id>/ 에 사례를 만들고, --no-run 이 없으면 그 안에서 goethe.py 를 돌려
  <출력폴더>/<사례 id>/_out.txt 와 <출력폴더>/robust_results.json 을 쓴다. <출력폴더>는 먼저 지운다.
  goethe.py 와 예시 파일은 환경 변수 GOETHE_DIR, 없으면 저장소의 goethe-lang/prototype 에서 읽는다.
원래는 SRC = 이 폴더의 부모(스크래치패드의 goethe-lang/prototype 사본), WORK = 이 폴더의 cases/ 였고
결과 JSON 도 이 폴더에 썼다.
1단계의 사(C-37 사)에서 원고가 새 꼴(grammar: 2)이 되어, 옛 꼴의 글을 찾던 열두 사례(T01, T07, E01, E02, E03,
E06, E12, W02, V06, V08, V11, C05)의 찾는 글과 바꾸는 글을 같은 뜻의 새 꼴로 고쳤다. robust_results.json 은 옛 꼴의 기록이다.
2단계의 바(C-54 바)에서 원고의 맨 부름에 equals yes 와 equals no 가 붙고 policy 절이 빠져, 여덟 사례(S05, T07, E01, E02, E03,
E12, W02, C05)의 글을 같은 방식으로 고쳤다. S05 는 없던 policy 절을 더한다.
C-65 에서 원고의 위임 D1 이 빠져(결정 341), 그 줄을 찾던 W09 가 남은 위임 D2 의 줄을 찾게 했다."""
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(os.environ.get("GOETHE_DIR")
                      or os.path.join(HERE, "..", "..", "..", "goethe-lang", "prototype"))
WORK = None  # main() 이 인자로 정한다
FILES = ["goethe.py", "commerce.goethe", "small.world", "place_order.goethe",
         "place_order_v2.goethe", "order_service.py", "order_service_buggy.py",
         "log_ok.jsonl", "log_late.jsonl"]

CASES = []


def case(cid, desc, args):
    def deco(fn):
        CASES.append((cid, desc, args, fn))
        return fn
    return deco


def rd(d, name):
    with open(os.path.join(d, name), encoding="utf-8") as fh:
        return fh.read()


def wr(d, name, text, mode="w", **kw):
    with open(os.path.join(d, name), mode, encoding=None if "b" in mode else "utf-8", **kw) as fh:
        fh.write(text)


def sub(d, name, old, new, count=1):
    t = rd(d, name)
    assert old in t, (name, old)
    wr(d, name, t.replace(old, new, count))


CHECK = ["check", "place_order.goethe"]

# ── 기능 파일: 머리 ──

@case("F01", "빈 기능 파일 (0바이트)", CHECK)
def _(d): wr(d, "place_order.goethe", "")

@case("F02", "첫 줄(feature ... uses ...) 누락", CHECK)
def _(d):
    t = rd(d, "place_order.goethe").split("\n", 1)[1]
    wr(d, "place_order.goethe", t)

@case("F03", "첫 줄에 uses 가 없음 (feature PlaceOrder)", CHECK)
def _(d): sub(d, "place_order.goethe", "feature PlaceOrder                                   uses Commerce", "feature PlaceOrder")

@case("F04", "첫 줄 앞에 주석 한 줄이 있음", CHECK)
def _(d): wr(d, "place_order.goethe", "-- 주문 접수 기능\n" + rd(d, "place_order.goethe"))

@case("F05", "첫 줄 앞에 빈 줄이 있음", CHECK)
def _(d): wr(d, "place_order.goethe", "\n" + rd(d, "place_order.goethe"))

@case("F06", "없는 어휘 (uses Nope)", CHECK)
def _(d): sub(d, "place_order.goethe", "uses Commerce", "uses Nope")

@case("F07", "존재하지 않는 기능 파일 경로", ["check", "nope.goethe"])
def _(d): pass

@case("F08", "UTF-8 BOM 으로 시작하는 기능 파일", CHECK)
def _(d): wr(d, "place_order.goethe", "﻿" + rd(d, "place_order.goethe"))

@case("F09", "CRLF 줄바꿈", CHECK)
def _(d): wr(d, "place_order.goethe", rd(d, "place_order.goethe").replace("\n", "\r\n").encode("utf-8"), mode="wb")

# ── 기능 파일: 절 ──

@case("S01", "절 이름 오타 (assumes → asumes)", CHECK)
def _(d): sub(d, "place_order.goethe", "\nassumes\n", "\nasumes\n")

@case("S02", "절 이름 뒤에 콜론 (always:)", CHECK)
def _(d): sub(d, "place_order.goethe", "\nalways\n", "\nalways:\n")

@case("S03", "필수 절 누락 (outside 절 삭제)", CHECK)
def _(d): sub(d, "place_order.goethe", "outside\n  O1  latency, throughput, cost, availability: SLO catalog and load tests\n\n", "")

@case("S04", "절 밖에 있는 들여쓴 줄 (첫 절 앞)", CHECK)
def _(d): sub(d, "place_order.goethe", "\nassumes\n", "\n  A0  떠 있는 줄\nassumes\n")

@case("S05", "policy 절에 none 이 아닌 내용", CHECK)
def _(d): sub(d, "place_order.goethe", "\ndelegated\n", "\npolicy\n  P1  free shipping over 50000\n\ndelegated\n")

@case("S06", "절 머리를 들여씀 (  always)", CHECK)
def _(d): sub(d, "place_order.goethe", "\nalways\n", "\n  always\n")

# ── lifecycle 표 ──

@case("T01", "표의 칸 수 오류 (7칸 행에서 emits 칸 삭제 → 6칸)", CHECK)
def _(d): sub(d, "place_order.goethe", "| Cancelled       | nothing | nothing                                                                      |", "| Cancelled       | nothing |")

@case("T02", "표의 칸 수 오류 (2칸뿐인 행)", CHECK)
def _(d): sub(d, "place_order.goethe", "  | 7  | AwaitingPayment | Submit                                           | ignored |", "  | 7  | AwaitingPayment |")

@case("T03", "표 행 끝의 | 누락 (4칸 행)", CHECK)
def _(d): sub(d, "place_order.goethe", "| Submit                                           | ignored |", "| Submit                                           | ignored")

@case("T04", "표 행이 | 로 시작하지 않음", CHECK)
def _(d): sub(d, "place_order.goethe", "  | 3  | Draft           | Cancel ", "  3  | Draft           | Cancel ")

@case("T05", "4칸 행의 결과 칸에 모르는 말 (skipped)", CHECK)
def _(d): sub(d, "place_order.goethe", "| Submit                                           | ignored |", "| Submit                                           | skipped |")

@case("T06", "행 번호 중복 (#3 이 둘)", CHECK)
def _(d): sub(d, "place_order.goethe", "  | 5  | AwaitingPayment | PaymentApproved ", "  | 3  | AwaitingPayment | PaymentApproved ")

@case("T07", "next 칸에 어휘에 없는 상태 (Shipped)", CHECK)
def _(d): sub(d, "place_order.goethe", "| any                                         | Paid            | nothing | OrderConfirmed() ", "| any                                         | Shipped         | nothing | OrderConfirmed() ")

@case("T08", "in 칸에 어휘에 없는 상태 (Drafft)", CHECK)
def _(d): sub(d, "place_order.goethe", "  | 3  | Draft           | Cancel ", "  | 3  | Drafft          | Cancel ")

@case("T09", "lifecycle 머리에 resting 누락", CHECK)
def _(d): sub(d, "place_order.goethe", "lifecycle Order.state                     resting: Draft, Paid, Cancelled", "lifecycle Order.state")

@case("T10", "행 번호가 숫자가 아님 (#8 → #8a, handled 행)", CHECK)
def _(d): sub(d, "place_order.goethe", "  | 8  | Paid            | Cancel ", "  | 8a | Paid            | Cancel ")

# ── 식 ──

@case("E01", "조건식의 닫히지 않은 괄호", CHECK)
def _(d): sub(d, "place_order.goethe", "| all_lines_fit(order: order) equals yes      |", "| all_lines_fit(order: order equals yes       |")

@case("E02", "조건식에 모르는 단어 나열 (stock enough)", CHECK)
def _(d): sub(d, "place_order.goethe", "| all_lines_fit(order: order) equals yes      |", "| stock enough                                |")

@case("E03", "어휘에 없는 정의 호출 (fits_all(order))", CHECK)
def _(d):
    sub(d, "place_order.goethe", "| all_lines_fit(order: order) equals yes      |", "| fits_all(order: order) equals yes           |")

@case("E04", "불변식에 모르는 필드 (stock.reservd)", CHECK)
def _(d): sub(d, "place_order.goethe", "I1  for every stock in stocks: stock.reserved at most", "I1  for every stock in stocks: stock.reservd at most")

@case("E05", "불변식의 타입 불일치 (문자열 at most 수)", CHECK)
def _(d): sub(d, "place_order.goethe", "I1  for every stock in stocks: stock.reserved at most", "I1  for every stock in stocks: stock.sku at most")

@case("E06", "count of 의 인자가 주문이 아님 (count of PaymentRequested(3))", CHECK)
def _(d): sub(d, "place_order.goethe", "I3  for every order in orders: (count of PaymentRequested(order)) at most 1", "I3  for every order in orders: (count of PaymentRequested(3)) at most 1")

@case("E07", "불변식에 모르는 이름 (ordr.state)", CHECK)
def _(d): sub(d, "place_order.goethe", "L1  within 35 seconds of PaymentRequested(order): order.state", "L1  within 35 seconds of PaymentRequested(order): ordr.state")

@case("E08", "within 문장 형식 오류 (seconds 누락)", CHECK)
def _(d): sub(d, "place_order.goethe", "within 35 seconds of", "within 35 of")

@case("E09", "가정 형식 오류 (only after 누락)", CHECK)
def _(d): sub(d, "place_order.goethe", "A1  PaymentApproved, PaymentDeclined: only after PaymentRequested, at most 1 in total", "A1  PaymentApproved, PaymentDeclined: at most 1 in total")

@case("E10", "timer 줄 형식 오류 (콜론 누락)", CHECK)
def _(d): sub(d, "place_order.goethe", "timer T1 : PaymentTimeout:", "timer T1 PaymentTimeout")

@case("E11", "식에 쓰이지 않는 기호 (>=)", CHECK)
def _(d): sub(d, "place_order.goethe", "stock.reserved at most stock.on_hand", "stock.reserved <= stock.on_hand")

@case("E12", "조건 칸이 수 하나 (bool 이 아닌 식: 3)", CHECK)
def _(d):
    sub(d, "place_order.goethe", "| all_lines_fit(order: order) equals yes      |", "| 3                                           |")

# ── 문장 번호 ──

@case("N01", "문장 번호 중복 (I2 를 I1 로)", CHECK)
def _(d): sub(d, "place_order.goethe", "  I2  for every stock in stocks: stock.reserved equals", "  I1  for every stock in stocks: stock.reserved equals")

@case("N02", "문장 번호가 소문자 (I2 → i2)", CHECK)
def _(d): sub(d, "place_order.goethe", "  I2  for every stock", "  i2  for every stock")

@case("N03", "절의 첫 문장에 번호 없음", CHECK)
def _(d): sub(d, "place_order.goethe", "  I1  for every stock in stocks: stock.reserved at most", "  for every stock in stocks: stock.reserved at most")

@case("N04", "딸린 절 오타 (requires → require)", CHECK)
def _(d): sub(d, "place_order.goethe", "      given Inventory.I2\n      requires checked", "      given Inventory.I2\n      require checked")

@case("N05", "impossible since 의 근거 번호가 없음 (A9)", CHECK)
def _(d): sub(d, "place_order.goethe", "impossible since A1 |", "impossible since A9 |")

# ── 예시 ──

@case("X01", "예시의 trace 콜론 누락 (trace Submit(o1))", CHECK)
def _(d): sub(d, "place_order.goethe", "E1  trace: Submit(o1)", "E1  trace Submit(o1)")

@case("X02", "예시의 trace 에 괄호 없음 (trace: Submit o1)", CHECK)
def _(d): sub(d, "place_order.goethe", "E1  trace: Submit(o1)", "E1  trace: Submit o1")

@case("X03", "예시의 trace 에 세계에 없는 주문 (Submit(o9))", CHECK)
def _(d): sub(d, "place_order.goethe", "E1  trace: Submit(o1)", "E1  trace: Submit(o9)")

@case("X04", "예시의 trace 에 없는 사건 (Sumbit(o1))", CHECK)
def _(d): sub(d, "place_order.goethe", "E1  trace: Submit(o1)", "E1  trace: Sumbit(o1)")

@case("X05", "예시에 expect 누락", CHECK)
def _(d): sub(d, "place_order.goethe", "E1  trace: Submit(o1)\n      expect: o1.state equals AwaitingPayment\n", "E1  trace: Submit(o1)\n")

@case("X06", "예시의 expect 에 세계에 없는 주문 (o9.state)", CHECK)
def _(d): sub(d, "place_order.goethe", "expect: o1.state equals AwaitingPayment", "expect: o9.state equals AwaitingPayment")

# ── 공백, 문자 ──

@case("W01", "들여쓰기를 전부 탭으로", CHECK)
def _(d):
    t = rd(d, "place_order.goethe")
    wr(d, "place_order.goethe", re.sub(r"(?m)^ +", "\t", t))

@case("W02", "칸 사이, 낱말 사이 공백을 탭으로 (lifecycle #3 행과 I3)", CHECK)
def _(d):
    sub(d, "place_order.goethe", "  | 3  | Draft           | Cancel                                           | any                                         | Cancelled       | nothing | nothing                                                                      |",
        "\t|\t3\t|\tDraft\t|\tCancel\t|\tany\t|\tCancelled\t|\tnothing\t|\tnothing\t|")
    sub(d, "place_order.goethe", "I3  for every order in orders: (count of PaymentRequested(order)) at most 1", "I3\tfor\tevery\torder\tin\torders:\t(count\tof\tPaymentRequested(order))\tat\tmost\t1")

@case("W03", "한글 상태 이름 (Draft → 초안, 어휘와 기능 모두)", CHECK)
def _(d):
    for fn in ("commerce.goethe", "place_order.goethe"):
        wr(d, fn, rd(d, fn).replace("Draft", "초안"))

@case("W04", "한글 사건 이름 (Submit → 제출), 예시 포함", CHECK)
def _(d): wr(d, "place_order.goethe", rd(d, "place_order.goethe").replace("Submit", "제출"))

@case("W05", "한글 문장 번호 (I3 → 불3)", CHECK)
def _(d): sub(d, "place_order.goethe", "  I3  for every order", "  불3  for every order")

@case("W06", "한글 주문/재고 이름 (세계 파일의 o1 → 주문1, 예시는 그대로)", CHECK)
def _(d): wr(d, "small.world", rd(d, "small.world").replace("o1", "주문1"))

@case("W07", "한글 기능 이름 (feature 주문접수)", CHECK)
def _(d): sub(d, "place_order.goethe", "feature PlaceOrder", "feature 주문접수 ")

@case("W08", "전각 공백으로 들여쓰기 (U+3000)", CHECK)
def _(d): sub(d, "place_order.goethe", "  I3  for every order", "　　I3  for every order")

@case("W09", "문장 안에 -- 가 들어감 (주석으로 잘림)", CHECK)
def _(d): sub(d, "place_order.goethe", "D2  storage layout and retries", "D2  storage layout--and retries")

# ── 어휘 파일 ──

@case("V01", "빈 어휘 파일", CHECK)
def _(d): wr(d, "commerce.goethe", "")

@case("V02", "어휘 파일 첫 줄 앞에 주석", CHECK)
def _(d): wr(d, "commerce.goethe", "-- 상거래 어휘\n" + rd(d, "commerce.goethe"))

@case("V03", "define 머리에 괄호 없음 (define available : Count)", CHECK)
def _(d): sub(d, "commerce.goethe", "define available(stock) : Count", "define available : Count")

@case("V04", "event 의 effect 형식 오류", CHECK)
def _(d): sub(d, "commerce.goethe", "effect: stock of line.sku reserved increases by line.quantity", "effect: reserve line.quantity of line.sku")

@case("V05", "Order.state 의 one of 누락 (상태 목록 없음)", CHECK)
def _(d): sub(d, "commerce.goethe", "state    : one of Draft, AwaitingPayment, Paid, Cancelled", "state    : Draft, AwaitingPayment, Paid, Cancelled")

@case("V06", "define 본문의 식 오류 (at least 뒤가 빔)", CHECK)
def _(d): sub(d, "commerce.goethe", "available(stock: stock) at least line.quantity", "available(stock: stock) at least")

@case("V07", "entity 에 이름 없음", CHECK)
def _(d): sub(d, "commerce.goethe", "entity Stock\n", "entity\n")

@case("V08", "뺄셈이 있는 define 에 매개변수 없음", CHECK)
def _(d): sub(d, "commerce.goethe", "define available(stock) : Count\n  is (stock.on_hand - stock.reserved) since PlaceOrder.I1", "define available() : Count\n  is 3 - 1")

@case("V09", "같은 폴더에 깨진 다른 .goethe 파일 (빈 파일 zzz.goethe, aaa.goethe)", CHECK)
def _(d):
    wr(d, "aaa.goethe", "")
    wr(d, "zzz.goethe", "\x00\x01 garbage")

@case("V10", "같은 폴더에 UTF-8 이 아닌 .goethe 파일 (aaa.goethe, CP949)", CHECK)
def _(d): wr(d, "aaa.goethe", "어휘 상거래\n".encode("cp949"), mode="wb")

@case("V11", "define 재귀 (자기 자신을 부름)", CHECK)
def _(d): sub(d, "commerce.goethe", "  is (stock.on_hand - stock.reserved) since PlaceOrder.I1", "  is (available(stock: stock) - stock.reserved) since PlaceOrder.I1")

# ── 세계 파일 ──

@case("O01", "world 줄 형식 오류 (on_hand → onhand)", CHECK)
def _(d): sub(d, "small.world", "stock A: on_hand 3", "stock A: onhand 3")

@case("O02", "world 에 모르는 줄", CHECK)
def _(d): wr(d, "small.world", rd(d, "small.world") + "  customer c1: vip\n")

@case("O03", "world 에 이름 없음", CHECK)
def _(d): sub(d, "small.world", "world small", "world")

@case("O04", "빈 world 파일", CHECK)
def _(d): wr(d, "small.world", "")

@case("O05", "world 파일 없음 (small.world 삭제)", CHECK)
def _(d): os.remove(os.path.join(d, "small.world"))

@case("O06", "주문이 없는 재고를 가리킴 (order o2: Z x 1)", CHECK)
def _(d): sub(d, "small.world", "order o2: checkout k2, A x 1", "order o2: checkout k2, Z x 1")

@case("O07", "order 줄의 수량 형식 오류 (A x two)", CHECK)
def _(d): sub(d, "small.world", "order o2: checkout k2, A x 1", "order o2: checkout k2, A x two")

@case("O08", "주문이 하나도 없는 world 로 test", ["test", "place_order.goethe", "--impl", "order_service.py"])
def _(d): wr(d, "small.world", "world tiny\n  stock A: on_hand 3, max_per_line 2\n  stock B: on_hand 1, max_per_line 1\n")

@case("O09", "큰 world (주문 6개) 기본 상한", CHECK)
def _(d): wr(d, "small.world", "world big\n  stock A: on_hand 9, max_per_line 2\n  stock B: on_hand 9, max_per_line 1\n"
                          "  cart c1: state Frozen\n  checkout k1: state Open, cart c1\n"
                          + "".join(f"  order o{i}: checkout k1, A x 1, B x 1\n" for i in range(1, 7)))

# ── test: 구현 파일 ──

TEST = ["test", "place_order.goethe", "--impl", "impl.py", "--walks", "20"]

@case("I01", "구현에 Service 클래스 없음", TEST)
def _(d): wr(d, "impl.py", "class Svc:\n    pass\n")

@case("I02", "구현에 파이썬 문법 오류", TEST)
def _(d): wr(d, "impl.py", "class Service:\n    def handle(self, e, o)\n        return []\n")

@case("I03", "구현의 handle 이 예외를 던짐", TEST)
def _(d): wr(d, "impl.py", "class Service:\n    def __init__(self, w): pass\n    def handle(self, e, o): raise ValueError('boom')\n    def observe(self): return {}\n")

@case("I04", "구현의 handle 이 None 을 돌려줌", TEST)
def _(d): wr(d, "impl.py", "class Service:\n    def __init__(self, w): pass\n    def handle(self, e, o): return None\n    def observe(self): return {'order_state': {}, 'reserved': {}}\n")

@case("I05", "구현의 observe 에 키 누락", TEST)
def _(d): wr(d, "impl.py", "from order_service import Service as S\nclass Service(S):\n    def observe(self): return {}\n")

@case("I06", "구현 파일 없음", ["test", "place_order.goethe", "--impl", "nope.py"])
def _(d): pass

@case("I07", "구현이 최상위에서 print 함 (출력 오염)", ["test", "place_order.goethe", "--impl", "impl.py", "--walks", "20"])
def _(d): wr(d, "impl.py", "print('IMPL LOADED')\nfrom order_service import Service\n")

@case("I08", "구현의 확장자가 .py 가 아님 (impl.txt)", ["test", "place_order.goethe", "--impl", "impl.txt", "--walks", "20"])
def _(d): shutil.copy(os.path.join(d, "order_service.py"), os.path.join(d, "impl.txt"))

# ── monitor: 로그 ──

MON = ["monitor", "place_order.goethe", "log.jsonl"]

@case("M01", "로그에 JSON 이 아닌 줄", MON)
def _(d): wr(d, "log.jsonl", rd(d, "log_ok.jsonl") + "not json\n")

@case("M02", "로그 레코드에 t 누락", MON)
def _(d): wr(d, "log.jsonl", '{"dir": "in", "event": "Submit", "order": "o1"}\n')

@case("M03", "로그에 세계에 없는 주문", MON)
def _(d): wr(d, "log.jsonl", '{"t": 0, "dir": "in", "event": "Submit", "order": "o9"}\n')

@case("M04", "로그에 모르는 사건", MON)
def _(d): wr(d, "log.jsonl", '{"t": 0, "dir": "in", "event": "Sumbit", "order": "o1"}\n')

@case("M05", "로그 파일 없음", MON)
def _(d): pass

@case("M06", "로그의 dir 값이 모르는 말 (inbound)", MON)
def _(d): wr(d, "log.jsonl", '{"t": 0, "dir": "inbound", "event": "Submit", "order": "o1"}\n')

@case("M07", "로그의 t 가 문자열", MON)
def _(d): wr(d, "log.jsonl", '{"t": "0", "dir": "in", "event": "Submit", "order": "o1"}\n{"t": "40", "dir": "in", "event": "PaymentTimeout", "order": "o1"}\n')

# ── 명령줄 ──

@case("C01", "모르는 명령", ["chek", "place_order.goethe"])
def _(d): pass

@case("C02", "--max-states 에 수가 아닌 값", ["check", "place_order.goethe", "--max-states", "many"])
def _(d): pass

@case("C03", "장부 파일이 깨진 JSON", ["audit", "place_order.goethe"])
def _(d): wr(d, ".goethe-evidence.json", "{not json")

@case("C04", "diff 의 두 기능이 다른 어휘를 씀 (new 가 uses Nope)", ["diff", "place_order.goethe", "v.goethe"])
def _(d): wr(d, "v.goethe", rd(d, "place_order.goethe").replace("uses Commerce", "uses Nope"))

@case("C05", "questions: 변이가 없는 진술 (emits 전부 nothing, define 에 부등호 없음)은 아님 — 깨진 조건식으로 questions", ["questions", "place_order.goethe"])
def _(d): sub(d, "place_order.goethe", "| all_lines_fit(order: order) equals yes      |", "| fits_all(order: order) equals yes           |")


def classify(rc, out):
    if "Traceback (most recent call last)" in out:
        last = out.strip().splitlines()[-1]
        frames = re.findall(r'File ".*?goethe\.py", line (\d+), in (\w+)', out)
        where = f"goethe.py:{frames[-1][0]} ({frames[-1][1]})" if frames else "?"
        return "TRACEBACK", f"{last}  @ {where}"
    if rc == 2 and "오류:" in out:
        msg = [l for l in out.splitlines() if l.startswith("오류:")][-1]
        partial = out.strip().splitlines()[0] != msg
        return "GoetheError" + ("(부분 출력 뒤)" if partial else ""), msg
    if rc == 2 and "usage:" in out:
        return "argparse", out.strip().splitlines()[-1]
    lines = [l for l in out.strip().splitlines() if l.strip()]
    key = [l.strip() for l in lines if "오류 " in l or "충돌" in l or "발견" in l or "주의" in l][:3]
    return ("정상 종료(실패 보고)" if rc == 1 else "정상 종료(통과)" if rc == 0 else f"rc={rc}"), \
        " / ".join(key + [lines[-1].strip()] if lines else ["(출력 없음)"])


def main():
    global WORK
    argv = sys.argv[1:]
    if not argv or argv[0].startswith("-"):
        sys.exit("쓰는 법: python3 robust.py <출력폴더> [--no-run] [사례 id ...]")
    WORK = os.path.abspath(argv[0])
    no_run = "--no-run" in argv[1:]
    only = set(a for a in argv[1:] if a != "--no-run")
    if os.path.abspath(WORK) in (os.path.abspath(HERE), os.path.abspath(SRC)):
        sys.exit("출력폴더는 먼저 지워지므로 이 폴더나 원본 폴더를 줄 수 없습니다")
    known = {c[0] for c in CASES} | {"robust_results.json"}
    if os.path.isdir(WORK) and not set(os.listdir(WORK)) <= known:
        sys.exit("출력폴더에 이 스크립트가 만들지 않은 것이 있어 지우지 않습니다: %s" % WORK)
    shutil.rmtree(WORK, True)
    os.makedirs(WORK)
    results = []
    for cid, desc, args, fn in CASES:
        if only and cid not in only:
            continue
        d = os.path.join(WORK, cid)
        os.makedirs(d)
        for f in FILES:
            shutil.copy(os.path.join(SRC, f), d)
        fn(d)
        if no_run:
            continue
        try:
            p = subprocess.run([sys.executable, "goethe.py", *args], cwd=d, stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, encoding="utf-8", errors="replace", timeout=120)
            rc, out = p.returncode, p.stdout
        except subprocess.TimeoutExpired as e:
            rc, out = "TIMEOUT", (e.stdout or b"").decode("utf-8", "replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
        kind, detail = classify(rc, out) if rc != "TIMEOUT" else ("TIMEOUT(120s)", "")
        with open(os.path.join(d, "_out.txt"), "w", encoding="utf-8") as fh:
            fh.write(out)
        results.append({"id": cid, "desc": desc, "cmd": " ".join(args), "rc": rc, "kind": kind, "detail": detail})
        print(f"{cid} | rc={rc} | {kind} | {desc}\n      {detail}")
    if no_run:
        print("사례 %d개를 만들었습니다: %s" % (len(os.listdir(WORK)), WORK))
        return
    with open(os.path.join(WORK, "robust_results.json"), "w", encoding="utf-8") as fh:
        json.dump(results, fh, ensure_ascii=False, indent=1)
    c = {}
    for r in results:
        c[r["kind"]] = c.get(r["kind"], 0) + 1
    print("\n요약:", c, "총", len(results))


if __name__ == "__main__":
    main()
