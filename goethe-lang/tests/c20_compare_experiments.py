# -*- coding: utf-8 -*-
"""평가 보고서 v0.1.0 의 비교 실험(발견 1, 6, 7, 12, 13)을 다시 만들어 돌린다(C-20 비교 단위).

    cd goethe-lang
    python3 -m tests.c20_compare_experiments [prototype 폴더]

보고서의 실험 사본(S/common/c1, S/defects/runs/G2·G6, S/gaming/impls, S/gaming/w1, 조사 노트 06 의 임시 사본)은
저장소에 없어서 보고서의 서술대로 다시 만들었다. 결함 76개의 목록(S/defects)은 보고서에 없으므로 다시 돌리지 못했다.
이름의 앞자리는 발견 번호다. 시험이 아니라 기록이다. 아직 열린 구멍도 그대로 찍히며, 닫힌 구멍은 적합성 사례
(c20-compare-*)와 tests/test_c20_compare.py 가 지킨다. 결과는 이 단위의 변경 조각(changes/c20-compare.md)에 적었다.

prototype 폴더를 실험마다 새 임시 폴더에 복사해서 돌리므로 원본은 건드리지 않는다.
"""
import hashlib
import json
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


def fresh():
    d = tempfile.mkdtemp(prefix="c20cmp-")
    for n in os.listdir(SRC):
        p = os.path.join(SRC, n)
        if n in ("__pycache__", ".goethe-evidence.json"):
            continue
        if os.path.isdir(p):
            shutil.copytree(p, os.path.join(d, n), ignore=shutil.ignore_patterns("__pycache__"))
        else:
            shutil.copy(p, d)
    for n in os.listdir(FIX):
        if n.startswith(("c20_compare_", "c20_impl_")):
            shutil.copy(os.path.join(FIX, n), d)
    return d


def run(d, *args, timeout=600):
    try:
        p = subprocess.run([PY, "goethe.py"] + list(args), cwd=d, stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, universal_newlines=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return None, "", "시간 제한"
    return p.returncode, p.stdout, p.stderr


def edit(d, name, fn):
    p = os.path.join(d, name)
    with open(p, encoding="utf-8") as fh:
        s = fh.read()
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(fn(s))


def write(d, name, s):
    with open(os.path.join(d, name), "w", encoding="utf-8") as fh:
        fh.write(s)


def line(out, pat):
    hits = [ln.strip() for ln in out.splitlines() if re.search(pat, ln)]
    return hits[-1] if hits else "-"


def questions(name, d, feat, about=None):
    code, out, err = run(d, "questions", feat)
    n = line(out, r"^사람이 답해야 하는 질문")
    asked = [ln.strip() for ln in out.splitlines() if ln.strip().startswith("질문 ")]
    hit = [q for q in asked if about and re.search(about, q)]
    inactive = [ln.strip() for ln in out.splitlines() if "비활성)" in ln and ln.strip().startswith("주의")]
    print(f"{name}: questions 종료 코드 {code}  {n}" + (f"  / 결함에 닿는 질문 {len(hit)}개" if about else ""))
    for q in hit:
        print("    " + q)
    for ln in inactive:
        print("    " + ln)
    shutil.rmtree(d)


def test(name, d, feat, impl, *extra):
    code, out, err = run(d, "test", feat, "--impl", impl, *extra)
    print(f"{name}: test 종료 코드 {code}  {line(out, r'^(결과|오류)')}")
    shutil.rmtree(d)


def diff(name, d, old, new):
    code, out, err = run(d, "diff", old, new)
    print(f"{name}: diff 종료 코드 {code}  {line(out, r'^판정')}  / {line(out, r'^  시나리오') if '시나리오' in out else '동작의 차이 없음'}")
    for ln in out.splitlines():
        if re.match(r"^  (약화|강화|변경)  ", ln):
            print("    " + ln.strip())
    shutil.rmtree(d)


# ── 발견 1, 6: 판별 질문 ──

# 1-demo: 출고된 예시. 변이 연산자 둘에서는 I1, I3, I4 가 아무 변이도 기각하지 않았다(보고서)
questions("1-demo   (place_order)", fresh(), "place_order.goethe")

# 1-c1: 같은 오해로 쓴 표와 불변식. 11행을 지우고 PaymentApproved 를 12행의 ignored 에 접고 I5, E2, RefundRequested 를 뺌
d = fresh()


def late_ignored(s):
    s = re.sub(r"  \| 11 \|[^\n]*\n", "", s)
    s = s.replace("| 12 | Cancelled       | Submit, Cancel, PaymentDeclined, PaymentTimeout  |",
                  "| 12 | Cancelled       | Submit, Cancel, PaymentApproved, PaymentDeclined, PaymentTimeout |")
    s = re.sub(r"  I5  .*?requires checked, tested\n", "", s, flags=re.S)
    s = s.replace("OrderConfirmed, RefundRequested, AssumptionAlert", "OrderConfirmed, AssumptionAlert")
    s = re.sub(r"  E2 .*?\n(?=  E\d|\Z|\n)", "", s, flags=re.S)
    return s


edit(d, "place_order.goethe", late_ignored)
questions("1-c1     (늦은 승인을 무시하도록 같이 고친 표와 불변식)", d, "place_order.goethe",
          about=r"Cancelled, PaymentApproved|#12 ")

# 6-G2: 결제 거절을 ignored 로 바꾼 결함(AwaitingPayment, PaymentDeclined)
d = fresh()


def decline_ignored(s):
    s = s.replace("| 6  | AwaitingPayment | PaymentDeclined, PaymentTimeout, Cancel          |",
                  "| 6  | AwaitingPayment | PaymentTimeout, Cancel                           |")
    return s.replace("  | 7  | AwaitingPayment | Submit                                           | ignored |",
                     "  | 7  | AwaitingPayment | Submit, PaymentDeclined                          | ignored |")


edit(d, "place_order.goethe", decline_ignored)
questions("6-G2     (결제 거절을 ignored 로)", d, "place_order.goethe", about=r"AwaitingPayment, PaymentDeclined|#7 ")

# 6-G6: 결제 완료 주문을 늦은 타이머가 취소하고 환불하는 틀린 행(13행)
questions("6-G6     (Paid 의 PaymentTimeout 에 틀린 행)", fresh(), "c20_compare_g6.goethe", about=r"#13 ")

# ── 발견 7: 구현 결속 ──

test("7-patch  (비교 함수를 바꿔치기하는 버그 구현)", fresh(), "place_order.goethe", "c20_impl_patch.py")
test("7-forge  (통과한 것처럼 찍고 끝나는 구현)", fresh(), "place_order.goethe", "c20_impl_forge.py")
test("7-late   (사건 40개 뒤 환불을 잃는 구현)", fresh(), "place_order.goethe", "c20_impl_late_loss.py")
test("7-raises (결제 거절에서 예외)", fresh(), "place_order.goethe", "c20_impl_raises.py")
test("7-dies   (늦은 승인에서 프로세스를 끝냄)", fresh(), "place_order.goethe", "c20_impl_dies.py")

# 7-audit: PR #20 의 남은 질문 4. 감사가 다시 돌리는 test 의 결과(JSON)를 구현이 꾸밈.
# 진짜 장부를 만든 뒤 tested 의 구현만 꾸미는 구현으로 바꿔 적는다. 그 구현은 불러올 때 장부와 같은 증거의
# JSON 을 찍고 프로세스를 끝낸다. 예전에는 감사가 그 JSON 을 test 의 결과로 읽었다.
d = fresh()
for a in (["check", "place_order.goethe"], ["test", "place_order.goethe", "--impl", "order_service.py", "--walks", "50"],
          ["monitor", "place_order.goethe", "log_ok.jsonl"]):
    run(d, *a)
forge = '''import hashlib, json, os, sys
h = hashlib.sha256(open(__file__, "rb").read()).hexdigest()[:12]
ids = ["lifecycle", "I1", "I2", "I3", "I4", "I5"]
sys.__stdout__.write(json.dumps({"exit": 0, "evidence": {"kind": "tested", "detail": "tested 1 cases, forge.py@" + h,
                                                          "statements": ids}}))
sys.__stdout__.flush()
os._exit(0)
'''
write(d, "forge.py", forge)
fh = hashlib.sha256(forge.encode("utf-8")).hexdigest()[:12]
p = os.path.join(d, ".goethe-evidence.json")
led = json.load(open(p, encoding="utf-8"))
ent = led["PlaceOrder"]
for sid, kinds in ent["items"].items():
    if "tested" in kinds:
        kinds["tested"] = f"tested 1 cases, forge.py@{fh}"
ent["tested_impl"] = dict(ent["tested_impl"], path="forge.py", hash=fh)
json.dump(led, open(p, "w", encoding="utf-8"))
code, out, err = run(d, "audit", "place_order.goethe")
print(f"7-audit  (감사가 다시 돌리는 test 를 꾸밈): audit 종료 코드 {code}  {line(out, r'^  lifecycle ')}")
print("    " + line(out, r"tested 증거를 무효") if "무효" in out else "    tested 증거가 무효로 처리되지 않음")
shutil.rmtree(d)

# ── 발견 12: drop 의 해석 ──

test("12-nodrop (drop 이 없는 가정, 사건을 버리는 구현)", fresh(), "c20_compare_no_drop.goethe", "order_service.py")
diff("12-diff   (drop 을 지운 변경)", fresh(), "place_order.goethe", "c20_compare_no_drop.goethe")
code, out, err = run(fresh(), "check", "c20_compare_broken_typo.goethe")
print(f"12-typo   (if broken: dorp, emit Alert): check 종료 코드 {code}  {line(out, r'^(결과|오류)')}")

# ── 발견 13: "약화"의 종료 코드 ──

diff("13-remove (I3 을 지움)", fresh(), "place_order.goethe", "c20_compare_weakened.goethe")
d = fresh()
write(d, "lowered.goethe", open(os.path.join(SRC, "place_order.goethe"), encoding="utf-8").read().replace(
    "      requires checked, tested\n\nwithin", "      requires checked\n\nwithin"))
diff("13-lower  (I5 의 requires 에서 tested 를 뺌)", d, "place_order.goethe", "lowered.goethe")
# 조사 노트 06: 불변식 둘을 항진식으로, 하나를 약화. 변경 종류의 분류는 설계 수준(보류)이라 여전히 '변경'
d = fresh()
write(d, "taut.goethe", open(os.path.join(SRC, "place_order.goethe"), encoding="utf-8").read()
      .replace("count of PaymentRequested(order) at most 1", "count of PaymentRequested(order) at least 0")
      .replace("in Draft: count of PaymentRequested(order) equals 0", "in Draft: count of PaymentRequested(order) at least 0")
      .replace("stock.reserved at most stock.on_hand", "stock.reserved at most stock.on_hand + 1"))
diff("13-taut   (불변식 둘을 항진식으로, 하나를 약화)", d, "place_order.goethe", "taut.goethe")
# S/gaming/w1: A1 의 monitored 를 assumed 로 바꿈
d = fresh()
write(d, "w1.goethe", open(os.path.join(SRC, "place_order.goethe"), encoding="utf-8").read().replace(
    "      if broken: drop, emit AssumptionAlert\n      requires monitored", "      if broken: drop, emit AssumptionAlert\n      requires assumed", 1))
diff("13-w1     (A1 의 monitored → assumed)", d, "place_order.goethe", "w1.goethe")
