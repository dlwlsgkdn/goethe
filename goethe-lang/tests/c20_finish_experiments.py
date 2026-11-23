# -*- coding: utf-8 -*-
"""평가 보고서 v0.1.0 의 실험 가운데 기록 스크립트가 없던 것(발견 5, 8, 13)을 다시 만들어 돌린다(C-20 마무리).

    cd goethe-lang
    python3 -m tests.c20_finish_experiments [prototype 폴더]

발견 2, 4 는 tests/c20_evidence_experiments.py, 발견 1, 6, 7, 12 와 13 의 "약화" 종료 코드는
tests/c20_compare_experiments.py 가 돌린다. 이 스크립트는 그 둘에 없는 것을 돌린다.

- 발견 5, 8, 13 의 카운터 포화: 모델 단위(PR #21)가 변경 조각에 표로만 적은 실험(S/sound/s5, S/robust/kr 의 서술)
- 발견 13 의 입력 견고성: C-03(0.1.11)이 다시 만든 보고서의 다섯 항목(S/robust 의 서술)
- 보고서의 다른 실험 가운데 단위들의 기록에 없던 것(발견 4 의 e1, e2, S/scale, 시연의 둘째 로그, 발견 5 의
  impl_paid_cancel, log_handled, 발견 13 의 불건전한 "동치" s7·B1). 마무리 PR 의 독립 검토가 짚었다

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

# 오류의 파일·줄 번호: 사람용 출력의 오류 줄에 '<파일>:<줄>:' 이 붙는지 본다(--json 의 location 과 같은 값).
# 기능·어휘·범위 파일의 해석 오류와 식의 평가 오류(발견 13 의 수리 PR, fix-f13-errors-diff)
d = fresh()
shutil.copy(os.path.join(FIX, "parse_error.goethe"), d)
check("13-line  (식 해석 실패의 오류 줄)", d, "parse_error.goethe", pat=r"^오류",
      case="c01-parse-error, c03-json-parse-error")
d = fresh()
shutil.copy(os.path.join(FIX, "c03_a_vocab_errors.goethe"), d)
check("13-line  (어휘 파일의 해석 오류)", d, "place_order.goethe", pat=r"^오류",
      case="c20-f13-line-vocab, c03-json-vocabulary-errors")
d = fresh()
shutil.copy(os.path.join(FIX, "c03_world_syntax.world"), d)
code, out = run(d, "check", "place_order.goethe", "--world", "c03_world_syntax.world")
print(f"13-line  (범위 파일의 해석 오류): check 종료 코드 {code}  [사례 c20-f13-line-world, c03-json-world-syntax]")
for ln in out.splitlines():
    if ln.startswith("오류"):
        print("    " + ln)
shutil.rmtree(d)
d = fresh()
shutil.copy(os.path.join(FIX, "c03_unknown_name.goethe"), d)
check("13-line  (식의 평가 오류: 알 수 없는 이름)", d, "c03_unknown_name.goethe", pat=r"^오류",
      case="c20-f13-line-eval, c03-json-unknown-name")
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
check("13-hangul (식 안의 한글 식별자)", d, f, pat=r"^오류|^\s*오류", case="c20-f13-line-forms, c03-json-form-errors")

# ── 보고서의 다른 실험(단위들의 기록에 없던 것). 마무리의 독립 검토가 다시 돌리라고 짚은 것 ──


def cmd(name, d, *args, pat=r"^결과|판정", case=""):
    code, out = run(d, *args)
    print(f"{name}: {args[0]} 종료 코드 {code}  {pick(out, pat)}" + (f"  [사례 {case}]" if case else ""))
    return out


def evidence(d, impl="order_service.py", *extra):
    run(d, "check", "place_order.goethe")
    run(d, "test", "place_order.goethe", "--impl", impl, *extra)
    run(d, "monitor", "place_order.goethe", "log_ok.jsonl")


# 4-e1: 빈 로그는 monitored 를 주지 않는다(0.1.1 에서 닫힘. 단위 시험 test_empty_log_is_not_evidence)
d = fresh()
open(os.path.join(d, "empty.jsonl"), "w").close()
cmd("4-e1     (빈 로그의 monitor)", d, "monitor", "place_order.goethe", "empty.jsonl", pat=r"증거|결과")
shutil.rmtree(d)

# 4-e2: test 뒤에 구현을 바꾸면 tested 가 무효(0.1.1 에서 닫힘. 단위 시험 test_changed_implementation_voids_tested)
d = fresh()
evidence(d)
with open(os.path.join(d, "order_service.py"), "a", encoding="utf-8") as fh:
    fh.write("\n# 바꿈\n")
out = cmd("4-e2     (test 뒤에 구현을 바꿈)", d, "audit", "place_order.goethe")
print("    " + pick(out, r"tested 증거를 무효"))
shutil.rmtree(d)

# 4-scale: 상한에 걸린 탐색은 실패(0.1.1 에서 닫힘. 사례 c03-json-truncated)
d = fresh()
with open(os.path.join(d, "big.world"), "w", encoding="utf-8") as fh:
    fh.write("world small\n  stock A: on_hand 9\n  stock B: on_hand 9\n"
             + "".join(f"  order o{i}: A x 1, B x 1\n" for i in range(1, 7)))
cmd("4-scale  (주문 6개의 범위)", d, "check", "place_order.goethe", "--world", "big.world", pat=r"상한|^결과")
shutil.rmtree(d)

# 4-late: 시연의 둘째 로그. 위반을 관측한 monitor 뒤에도 감사가 첫 로그의 monitored 로 통과하는지(실패가 증거를 취소하는지)
# 0.2.0 전 수리에서 닫힘: 위반을 본 monitor 도 실행을 기록하고, 감사가 기록된 로그를 모두 다시 대조한다
d = fresh()
evidence(d)
cmd("4-late   (log_late.jsonl 의 monitor)", d, "monitor", "place_order.goethe", "log_late.jsonl")
out = cmd("4-late   (그 뒤의 감사)", d, "audit", "place_order.goethe",
          case="c01-demo-9-audit, c03-json-demo-9-audit, c20-evidence-monitor-violated, c20-evidence-json-monitor-violated")
print("    " + pick(out, r"^  위반 "))
print("    " + pick(out, r"^  L1 "))
shutil.rmtree(d)

# 4-weak: 장부의 test 인자(--walks 0 --length 0)로 사건 40개 뒤 환불을 잃는 구현의 증거를 만든 뒤의 감사
# 0.2.0 전 수리에서 닫힘: 무작위 실행을 하지 않은 test 의 기록은 tested 로 치지 않는다
d = fresh()
run(d, "check", "place_order.goethe")
run(d, "test", "place_order.goethe", "--impl", "c20_impl_late_loss.py", "--walks", "0", "--length", "0")
run(d, "monitor", "place_order.goethe", "log_ok.jsonl")
out = cmd("4-weak   (무작위 실행 없이 만든 tested, 늦은 버그의 구현)", d, "audit", "place_order.goethe",
          case="c20-evidence-tested-no-walks, c20-evidence-json-tested-no-walks")
print("    " + pick(out, r"무작위 실행을 하지 않았습니다"))
print("    " + pick(out, r"^  lifecycle "))
shutil.rmtree(d)

# 5-self: 이 기능 안에서 판정할 수 있는 참조. 마무리 PR #33 때는 통과했고, 발견 5의 남은 부분을 닫는 PR 이 오류로 바꿨다
for label, fn, case in (
        ("handled by PlaceOrder(자기 자신에게 넘김)", rep("handled by RefundOrder", "handled by PlaceOrder"),
         "c20-handled-self"),
        ("handled by refund order(기능 이름의 꼴이 아님)", rep("handled by RefundOrder", "handled by refund order"),
         "c20-handled-form"),
        ("I1 의 given PlaceOrder.I1(자기 자신)", rep("given Inventory.I2", "given PlaceOrder.I1"),
         "c20-given-circular")):
    d = fresh()
    check(f"5-self   ({label})", d, variant(d, fn), pat=r"^\s*오류", case=case)

# 5-paid-cancel: 넘긴 칸(Paid, Cancel)에서 재고를 풀고 Paid 에 머무는 구현(S/gaming/impls/impl_paid_cancel. 넘긴 칸 너머는 P-02)
d = fresh()
with open(os.path.join(d, "order_service.py"), encoding="utf-8") as fh:
    s = fh.read()
s2 = s.replace('            raise NotImplementedError("결제 완료 뒤의 취소는 RefundOrder 기능이 다룬다")',
               '            return [("StockReleased", oid, sku, qty) for sku, qty in o["lines"]]')
assert s2 != s
with open(os.path.join(d, "paid_cancel.py"), "w", encoding="utf-8") as fh:
    fh.write(s2)
cmd("5-paid-cancel (넘긴 칸에서 재고를 풀고 Paid 에 머묾)", d, "test", "place_order.goethe", "--impl", "paid_cancel.py",
    pat=r"^(결과|오류)")
shutil.rmtree(d)

# 5-handled-log: 다른 기능이 결제 완료 주문을 취소하고 환불한 로그(S/exer/log_handled. 넘긴 칸 너머의 감시는 P-02)
d = fresh()
with open(os.path.join(d, "handled.jsonl"), "w", encoding="utf-8") as fh:
    for t, dr, ev, extra in ((0, "in", "Submit", {}), (0, "out", "StockReserved", {"sku": "A", "qty": 2}),
                             (0, "out", "StockReserved", {"sku": "B", "qty": 1}), (0, "out", "PaymentRequested", {}),
                             (3, "in", "PaymentApproved", {}), (3, "out", "OrderConfirmed", {}),
                             (9, "in", "Cancel", {}), (9, "out", "StockReleased", {"sku": "A", "qty": 2}),
                             (9, "out", "StockReleased", {"sku": "B", "qty": 1}), (9, "out", "RefundRequested", {})):
        fh.write('{"t": %d, "dir": "%s", "event": "%s", "order": "o1"%s}\n'
                 % (t, dr, ev, "".join(f', "{k}": {v!r}'.replace("'", '"') for k, v in extra.items())))
out = cmd("5-handled-log (다른 기능이 취소하고 환불한 로그)", d, "monitor", "place_order.goethe", "handled.jsonl", pat=r"^결과")
print(f"    발견 {sum(1 for ln in out.splitlines() if ln.strip().startswith('발견'))}건")
shutil.rmtree(d)

# 13-equiv: 불건전한 "동치"(S/sound/s7, S/defects/runs/B1). diff 가 새 쪽의 어휘·범위와 resting 을 보는지
d = fresh()
os.mkdir(os.path.join(d, "new"))
for n in ("place_order.goethe", "commerce.goethe", "small.world"):
    shutil.copy(os.path.join(d, n), os.path.join(d, "new", n))
p = os.path.join(d, "new", "commerce.goethe")
with open(p, encoding="utf-8") as fh:
    s = fh.read()
with open(p, "w", encoding="utf-8") as fh:
    fh.write(s.replace("available(stock of line.sku) at least line.quantity", "available(stock of line.sku) at least 0"))
code, out = run(d, "check", "new/place_order.goethe")
print(f"13-equiv-vocab (새 쪽 어휘의 all_lines_fit 을 늘 참으로): 새 쪽 check 종료 코드 {code}")
out = cmd("13-equiv-vocab", d, "diff", "place_order.goethe", "new/place_order.goethe",
          case="c20-f13-diff-vocab, c20-f13-json-diff-vocab")
print("    " + pick(out, r"^\s*변경"))
shutil.rmtree(d)
d = fresh()
os.mkdir(os.path.join(d, "new"))
for n in ("place_order.goethe", "commerce.goethe"):
    shutil.copy(os.path.join(d, n), os.path.join(d, "new", n))
with open(os.path.join(d, "new", "small.world"), "w", encoding="utf-8") as fh:
    fh.write("world small\n  stock A: on_hand 3\n  stock B: on_hand 1\n  order o1: A x 2, B x 1\n")
out = cmd("13-equiv-world (새 쪽 범위를 주문 하나로)", d, "diff", "place_order.goethe", "new/place_order.goethe",
          case="c20-f13-diff-world, c20-f13-json-diff-world")
print("    " + pick(out, r"^\s*변경"))
shutil.rmtree(d)
d = fresh()
f = variant(d, rep("resting: Draft, Paid, Cancelled", "resting: Draft, Cancelled"))
code, out = run(d, "check", f)
print(f"13-equiv-resting (resting 에서 Paid 를 뺌): check 종료 코드 {code}")
out = cmd("13-equiv-resting", d, "diff", f, "place_order.goethe", case="c20-f13-diff-resting, c20-f13-json-diff-resting")
print("    " + pick(out, r"^\s*변경"))
shutil.rmtree(d)
