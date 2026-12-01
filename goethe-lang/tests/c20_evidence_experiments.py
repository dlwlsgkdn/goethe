# -*- coding: utf-8 -*-
"""평가 보고서 v0.1.0 의 증거 실험(발견 2, 4)을 다시 만들어 돌린다(C-20 증거 단위).

    cd goethe-lang
    python3 -m tests.c20_evidence_experiments [prototype 폴더]

보고서의 실험 사본(S/evidence/e3, e4, S/gaming/w0, S/common/c1 의 진술)은 저장소에 없어서 보고서의 서술대로 다시 만들었다.
S/gaming/w1(diff 가 monitored → assumed 를 '강화'로 부르는 것)은 diff 의 일이라 비교 단위의 몫이어서 여기서 돌리지 않는다.
w0 은 문자 그대로 전부 ignored 인 표가 0.1.1 부터 공허한 행으로 check 에 실패하므로, 도달하는 Draft 의 칸만 ignored 로,
나머지 상태의 칸은 impossible since I4 로 쓰고 가정, 기한, 예시, 내보내는 사건을 없앴다. 그래서 보고서의 수치(60015)와 다르다.
이름의 앞자리는 발견 번호다. 결과는 CHANGELOG.md 0.1.13 의 표에 적었고, 0.2.0 의 마무리 PR 이 다시 돌린다.
시험이 아니라 기록이다. 아직 열린 구멍은 "통과"로 찍히며, 닫힌 구멍은 적합성 사례(c20-evidence-*)가 지킨다.

prototype 폴더를 실험마다 새 임시 폴더에 복사해서 돌리므로 원본은 건드리지 않는다.
실험마다 audit 의 종료 코드와 결과 줄을 찍는다. "통과"는 거짓 통과다.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

SRC = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else
                      os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "prototype"))
PY = sys.executable


def fresh():
    # 예시의 승인 기록(C-32, 결정 93)은 복사하지 않는다. 실험은 기록이 없는 승인에서 시작하고, 기록은 bind() 가 쓴다.
    d = tempfile.mkdtemp(prefix="c20ev-")
    for n in os.listdir(SRC):
        p = os.path.join(SRC, n)
        if n in ("__pycache__", ".goethe-evidence.json", "place_order.approval"):
            continue
        if os.path.isdir(p):
            shutil.copytree(p, os.path.join(d, n), ignore=shutil.ignore_patterns("__pycache__"))
        else:
            shutil.copy(p, d)
    return d


def run(d, *args):
    p = subprocess.run([PY, "goethe.py"] + list(args), cwd=d, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, universal_newlines=True)
    return p.returncode, p.stdout


def edit(d, name, fn):
    p = os.path.join(d, name)
    with open(p, encoding="utf-8") as fh:
        s = fh.read()
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(fn(s))


def write(d, name, s):
    with open(os.path.join(d, name), "w", encoding="utf-8") as fh:
        fh.write(s)


def all_evidence(d, feat="place_order.goethe", impl="order_service.py", log="log_ok.jsonl"):
    out = []
    for a in (["check", feat], ["test", feat, "--impl", impl], ["monitor", feat, log]):
        out.append(run(d, *a)[0])
    return out


def report(name, d, feat="place_order.goethe", show=()):
    code, out = run(d, "audit", feat)
    res = [ln for ln in out.splitlines() if ln.startswith("결과")]
    print(f"{name}: audit 종료 코드 {code}  {res[-1] if res else out.strip().splitlines()[-1:]}")
    for pat in show:
        for ln in out.splitlines():
            if re.search(pat, ln):
                print("    " + ln.rstrip())
    shutil.rmtree(d)


# 4-e4: requires 를 모두 지운 진술
d = fresh()
edit(d, "place_order.goethe", lambda s: re.sub(r"\n\s*requires [^\n]*", "", s))
codes = all_evidence(d)
report(f"4-noreq  (check/test/monitor {codes})", d, show=[r"^  (lifecycle|A1|I1) "])

# 4-e3: 명령을 돌리지 않고 손으로 쓴 장부 (checked, monitored, tested 를 같은 글로)
d = fresh()
_, out = run(d, "audit", "place_order.goethe")
h = re.search(r"진술 해시 (\w+)", out).group(1)
ck, mo, te = "checked up to small", "monitored, log_ok.jsonl", "tested 99999999 cases, order_service.py@000000000000"
items = {"lifecycle": {"checked": ck, "tested": te}, "A1": {"monitored": mo},
         "I1": {"checked": ck}, "I2": {"checked": ck, "tested": te}, "I3": {"checked": ck},
         "I4": {"checked": ck}, "I5": {"checked": ck, "tested": te}, "L1": {"checked": ck, "monitored": mo}}
write(d, ".goethe-evidence.json", json.dumps({"PlaceOrder": {"spec_hash": h, "items": items}}))
report("4-hand   (tested 기록 없음)", d, show=[r"^  (lifecycle|A1|I1|I2) ", "무효"])

# 4-e3': 손으로 쓴 장부. tested 만 빼서 checked, monitored 만 요구하는 문장이 통과하는지
d = fresh()
items2 = {k: {kk: vv for kk, vv in v.items() if kk != "tested"} for k, v in items.items()}
write(d, ".goethe-evidence.json", json.dumps({"PlaceOrder": {"spec_hash": h, "items": items2}}))
report("4-hand2  (checked, monitored 만)", d, show=[r"^  (A1|I1|I3|L1) "])

# 4-e3'': 손으로 쓴 장부에 tested_impl 한 줄만 꾸며 넣음 (명령은 하나도 돌리지 않음)
d = fresh()
import hashlib
ih = hashlib.sha256(open(os.path.join(d, "order_service.py"), "rb").read()).hexdigest()[:12]
write(d, ".goethe-evidence.json", json.dumps({"PlaceOrder": {"spec_hash": h, "items": items,
                                                             "tested_impl": {"path": "order_service.py", "hash": ih}}}))
report("4-hand3  (tested_impl 도 꾸밈)", d, show=[r"^  (lifecycle|I2) "])

# 4-e4': requires 를 지우지 않고 모두 assumed 로 바꿈 (명령은 하나도 돌리지 않음)
d = fresh()
edit(d, "place_order.goethe", lambda s: re.sub(r"requires [a-z, ]+\n", "requires assumed\n", s))
report("4-allassumed", d, show=[r"^  (lifecycle|A2) "])

# 4-assumed: A2 의 assumed 표시
d = fresh()
all_evidence(d)
report("4-assumed", d, show=[r"^  A2 "])

# 4-w0: 전부 ignored 인 표와 아무것도 하지 않는 구현. 승인 줄은 그대로 둔다
d = fresh()
def all_ignored(s):
    # 도달하는 Draft 의 칸은 모두 ignored, 도달하지 않는 상태의 칸은 impossible. 내보내는 사건과 기한, 예시는 없앤다
    head, rest = s.split("lifecycle Order.state", 1)
    table, tail = rest.split("  requires checked, tested", 1)
    ev = "Submit, Cancel, PaymentApproved, PaymentDeclined, PaymentTimeout"
    table = ("                     resting: Draft, AwaitingPayment, Paid, Cancelled\n"
             "  | #  | in | on | when | next | emits |\n"
             f"  | 1 | Draft | {ev} | ignored |\n"
             + "".join(f"  | {i} | {st} | {ev} | impossible since I4 |\n"
                       for i, st in enumerate(["AwaitingPayment", "Paid", "Cancelled"], 2)))
    head = re.sub(r"emitted  : [^\n]*", "emitted  :", head)
    head = re.sub(r"\n  timer T1[^\n]*", "", head)
    head = re.sub(r"assumes\n.*?\n\nobserves", "assumes\n  none\n\nobserves", head, flags=re.S)
    tail = re.sub(r"within\n  L1.*?requires checked, monitored\n", "within\n  none\n", tail, flags=re.S)
    tail = re.sub(r"examples\n.*\Z", "examples\n  none\n", tail, flags=re.S)
    return head + "lifecycle Order.state" + table + "  requires checked, tested" + tail
edit(d, "place_order.goethe", all_ignored)
write(d, "noop_service.py",
      open(os.path.join(SRC, "order_service.py"), encoding="utf-8").read()
      .replace("def handle(self, event, order_id):", "def handle(self, event, order_id):\n        return []\n    def _handle(self, event, order_id):"))
write(d, "log_quiet.jsonl", "".join(ln for ln in open(os.path.join(SRC, "log_ok.jsonl"), encoding="utf-8")
                                     if '"in"' in ln))
codes = all_evidence(d, impl="noop_service.py", log="log_quiet.jsonl")
c, o = run(d, "check", "place_order.goethe")
if c:
    print("    check 의 출력: " + " / ".join(o.strip().splitlines()[-6:]))
report(f"4-w0     (check/test/monitor {codes})", d, show=[r"approved", r"^  lifecycle "])

# 2-c1: 승인 뒤에 진술을 바꾸고 승인 줄은 그대로 둔다 (11행을 지우고 12행에 접음, I5 삭제)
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
write(d, "late_ignored_service.py", open(os.path.join(SRC, "order_service.py"), encoding="utf-8").read()
      .replace('return [("RefundRequested", oid)]', 'return []'))
write(d, "log_ignored.jsonl", "".join(ln for ln in open(os.path.join(SRC, "log_ok.jsonl"), encoding="utf-8")
                                       if "RefundRequested" not in ln))
codes = all_evidence(d, impl="late_ignored_service.py", log="log_ignored.jsonl")
report(f"2-change (check/test/monitor {codes}, 승인 줄 그대로)", d, show=[r"approved"])

# 2-hash: 승인 줄만 바꾸면 증거가 모두 무효가 되는가 (지나친 무효화)
d = fresh()
all_evidence(d)
edit(d, "place_order.goethe", lambda s: s.replace("approved: human, 3 questions", "approved: human, 4 questions"))
report("2-relabel (승인 줄만 바꿈)", d, show=[r"무효"])


# 승인 기록(0.1.13 부터)이 있을 때. 사람이 승인한 때의 해시를 기록에 적은 뒤 진술을 바꾼다.
# 0.1.12 에는 승인 기록이 없으므로 기록 파일을 두어도 아무 일도 일어나지 않는다.
def bind(d):
    out = run(d, "audit", "place_order.goethe", "--json")[1]
    rec = json.loads(out).get("approval_record")
    h = rec["current_hash"] if rec else "000000000000"
    write(d, "place_order.approval", f"approved by: owner\ndate: 2026-11-22\nquestions: 3\nhash: {h}\n")


# 4-w0 + 기록
d = fresh()
bind(d)
edit(d, "place_order.goethe", all_ignored)
write(d, "noop_service.py",
      open(os.path.join(SRC, "order_service.py"), encoding="utf-8").read()
      .replace("def handle(self, event, order_id):", "def handle(self, event, order_id):\n        return []\n    def _handle(self, event, order_id):"))
write(d, "log_quiet.jsonl", "".join(ln for ln in open(os.path.join(SRC, "log_ok.jsonl"), encoding="utf-8")
                                     if '"in"' in ln))
codes = all_evidence(d, impl="noop_service.py", log="log_quiet.jsonl")
report(f"4-w0+기록 (check/test/monitor {codes})", d, show=[r"승인 뒤"])

# 2-c1 + 기록
d = fresh()
bind(d)
edit(d, "place_order.goethe", late_ignored)
write(d, "late_ignored_service.py", open(os.path.join(SRC, "order_service.py"), encoding="utf-8").read()
      .replace('return [("RefundRequested", oid)]', 'return []'))
write(d, "log_ignored.jsonl", "".join(ln for ln in open(os.path.join(SRC, "log_ok.jsonl"), encoding="utf-8")
                                       if "RefundRequested" not in ln))
codes = all_evidence(d, impl="late_ignored_service.py", log="log_ignored.jsonl")
report(f"2-c1+기록 (check/test/monitor {codes})", d, show=[r"승인 뒤"])
