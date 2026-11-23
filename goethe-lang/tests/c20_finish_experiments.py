# -*- coding: utf-8 -*-
"""평가 보고서 v0.1.0 의 실험 가운데 기록 스크립트가 없던 것(발견 5, 8, 13)을 다시 만들어 돌린다(C-20 마무리).

    cd goethe-lang
    python3 -m tests.c20_finish_experiments [prototype 폴더]

발견 2, 4 는 tests/c20_evidence_experiments.py, 발견 1, 6, 7, 12 와 13 의 "약화" 종료 코드는
tests/c20_compare_experiments.py 가 돌린다. 이 스크립트는 그 둘에 없는 것을 돌린다.

- 발견 5, 8, 13 의 카운터 포화: 모델 단위(PR #21)가 변경 조각에 표로만 적은 실험(S/sound/s5, S/robust/kr 의 서술)
- 발견 13 의 입력 견고성: C-03(0.1.11)이 다시 만든 보고서의 다섯 항목(S/robust 의 서술)

보고서의 실험 사본(S/)은 저장소에 없어서 보고서의 서술대로 place_order.goethe 에서 다시 만들었다.
이름의 앞자리는 발견 번호다. 시험이 아니라 기록이다. 아직 열린 구멍도 그대로 찍히며, 닫힌 구멍은 적합성 사례가 지킨다
(줄 끝의 [사례 ...]). prototype 폴더를 실험마다 새 임시 폴더에 복사해서 돌리므로 원본은 건드리지 않는다.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

SRC = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else
                      os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "prototype"))
FIX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures")
PY = sys.executable


def fresh(sub=None):
    d = tempfile.mkdtemp(prefix="c20fin-")
    for n in os.listdir(SRC):
        p = os.path.join(SRC, n)
        if n in ("__pycache__", ".goethe-evidence.json"):
            continue
        if os.path.isdir(p):
            shutil.copytree(p, os.path.join(d, n), ignore=shutil.ignore_patterns("__pycache__"))
        else:
            shutil.copy(p, d)
    src = os.path.join(FIX, sub) if sub else FIX
    for n in os.listdir(src):
        p = os.path.join(src, n)
        if os.path.isfile(p) and (sub or n.startswith("c20_")):
            shutil.copy(p, d)
    return d


def run(d, *args):
    p = subprocess.run([PY, "goethe.py"] + list(args), cwd=d, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, universal_newlines=True)
    return p.returncode, p.stdout


def variant(d, fn, name="v.goethe"):
    with open(os.path.join(d, "place_order.goethe"), encoding="utf-8") as fh:
        s = fh.read()
    t = fn(s)
    assert t != s, name
    with open(os.path.join(d, name), "w", encoding="utf-8") as fh:
        fh.write(t)
    return name


def pick(out, pat):
    hits = [ln.strip() for ln in out.splitlines() if re.search(pat, ln)]
    return hits[0] if hits else "-"


def check(name, d, feat, pat=r"^\s*(오류|주의)|^오류", case=""):
    code, out = run(d, "check", feat)
    res = pick(out, r"^결과")
    print(f"{name}: check 종료 코드 {code}  {res if res != '-' else ''}".rstrip() + (f"  [사례 {case}]" if case else ""))
    for ln in out.splitlines():
        if re.search(pat, ln):
            print("    " + ln.strip())
    shutil.rmtree(d)


def rep(old, new):
    return lambda s: s.replace(old, new)


# ── 발견 5: 기능 사이의 참조(S/sound/s5) ──

d = fresh()
f = variant(d, lambda s: s.replace("handled by RefundOrder", "handled by NoSuchFeature")
            .replace("given Inventory.I2", "given Nonexistent.I99"))
check("5-s5     (handled by NoSuchFeature, given Nonexistent.I99)", d, f)
check("5-noname (이름 없는 handled by)", fresh(), "c20_handled_no_target.goethe", case="c20-handled-no-target")
check("5-form   (given Inventory)", fresh(), "c20_given_form.goethe", case="c20-given-form")
check("5-self   (given PlaceOrder.I9)", fresh(), "c20_given_self.goethe", case="c20-given-self")

# ── 발견 8: 기한(S/robust/kr, S/evidence/e4) ──

d = fresh()
f = variant(d, rep("L1  within 35 seconds of PaymentRequested(order): order.state is one of Paid, Cancelled",
                   "L1  within 1 seconds of OrderRejected(order): order.state is one of Draft"))
check("8-report (within 1 seconds of OrderRejected(order): ... Draft)", d, f, pat=r"^\s*(오류|위반)")
check("8-event  (기점 사건의 오타 PaymentRequsted)", fresh(), "c20_within_event.goethe", case="c20-within-unknown-event")
check("8-state  (is one of 의 없는 상태 Refunded)", fresh(), "c20_within_state.goethe", case="c20-within-unknown-state")
check("8-vacuous (기점이 일어나지 않는 Alert)", fresh(), "c20_within_vacuous.goethe", case="c20-within-vacuous")
d = fresh()
f = variant(d, rep("within 35 seconds", "within 3500 seconds"))
check("8-3500   (35초를 3500초로)", d, f)

# ── 발견 13: 카운터 포화 ──

check("13-sat   (회의실 예약, RequestDeclined 가 3을 넘음)", fresh("booking"), "reserve_room.goethe",
      pat=r"포화", case="c06-booking-check, c20-json-saturated")

# ── 발견 13: 입력 견고성(C-03, 0.1.11 의 다섯 항목) ──

# 오류의 파일·줄 번호: 사람용 출력의 오류 줄에 줄 번호가 있는지 본다(--json 의 location 은 c03-json-parse-error 가 지킴)
d = fresh()
shutil.copy(os.path.join(FIX, "parse_error.goethe"), d)
check("13-line  (식 해석 실패의 오류 줄)", d, "parse_error.goethe", pat=r"^오류", case="c03-json-parse-error")
d = fresh()
f = variant(d, rep("  requires checked, tested\n\nalways", "  requires checked tested\n\nalways"))
check("13-comma (쉼표 빠진 requires checked tested)", d, f, case="c03-json-lint")
d = fresh()
f = variant(d, rep("D1  order of StockReserved events", "D1  order of StockReserved--events"))
check("13-dash  (문장 안의 -- 로 잘림, 97종의 W09)", d, f, case="c03-json-lint")
d = fresh()
f = variant(d, rep("E1  trace: Submit(o1)", "E1  trace: Sumbit(o1)"))
check("13-ex    (예시의 오타 난 사건, 97종의 X04)", d, f, case="c03-json-lint")
d = fresh()
f = variant(d, rep("I3  for every order in orders: count of PaymentRequested(order) at most 1",
                   "I3  for every 주문 in orders: count of PaymentRequested(주문) at most 1"))
check("13-hangul (식 안의 한글 식별자)", d, f, pat=r"^오류|^\s*오류")
