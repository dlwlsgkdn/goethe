# -*- coding: utf-8 -*-
"""고친 힌트 목록(최종 설계 6.2절)이 자리의 전 조합과 원문 견본을 가르는지 본다. 패치한 시제품(work/goethe.py)으로.

쓰는 법 (저장소로 옮기며 바꿈): python3 ex7new.py <합친 시제품 폴더>
  <합친 시제품 폴더>: goethe.py 가 보존 브랜치 prototype/goethe-run-json 의 것이고 예시 파일이 함께 있는 폴더.
  원래는 W = ../work (스크래치패드의 pg/final/work) 였고, 작업 폴더를 이 폴더 안에 만들었다."""
import os, sys, io, re, shutil, collections, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
if len(sys.argv) != 2:
    sys.exit("쓰는 법: python3 ex7new.py <합친 시제품 폴더>")
W = os.path.abspath(sys.argv[1])
sys.path.insert(0, W)
import goethe
def rd(n): return io.open(os.path.join(W, n), encoding="utf-8").read()
missing = rd("place_order_missing_row.goethe"); ref = rd("place_order.goethe")
def insert_row(row, base=missing):
    out = []
    for l in base.split("\n"):
        out.append(l)
        if re.search(r"^  \| 10 ", l): out.append(row)
    return "\n".join(out)
def job(text):
    d = tempfile.mkdtemp(prefix="goethe-ex7-")  # 원래는 dir=HERE
    for k, v in {"commerce.goethe": rd("commerce.goethe"), "small.world": rd("small.world"), "ex7.goethe": text, "reference.goethe": ref}.items():
        io.open(os.path.join(d, k), "w", encoding="utf-8").write(v)
    cwd = os.getcwd(); os.chdir(d)
    try:
        chk = goethe.run(["check", "ex7.goethe", "--max-states", "20000"]); same = None
        if chk.get("exit") == 0: same = goethe.run(["diff", "reference.goethe", "ex7.goethe", "--max-states", "20000"])
        # 원문의 구조: 조판기가 하듯 goethe.load 로 읽는다 (해석 실패면 None)
        try:
            _, feat, _ = goethe.load("ex7.goethe"); row = [r for r in feat.rows if r["id"] == "11"]; row = row[0] if row else None
        except Exception: row = None
    finally:
        os.chdir(cwd); shutil.rmtree(d, True)
    return chk, same, row
def some(lst, pat): return any(all(x.get(k) == v for k, v in pat.items()) for x in (lst or []))
def get(res, path):
    cur = res
    for p in path.split("."):
        if not isinstance(cur, dict) or p not in cur: return None
        cur = cur[p]
    return cur
ex = lambda c: get(c, "exploration.problems"); cl = lambda c: get(c, "closure.problems")
HINTS = [
 ("cell-count",  lambda c, r: get(c, "error.code") == "cell-count"),
 ("(검사기 문장만)", lambda c, r: get(c, "error.kind") in ("syntax", "eval")),
 ("overlap",     lambda c, r: some(cl(c), {"code": "overlap"})),
 ("impossible",  lambda c, r: some(ex(c), {"code": "impossible-reached", "ref": ["row", "11"]})),
 ("next-typo",   lambda c, r: some(ex(c), {"code": "empty-cell-reached"}) and not some(cl(c), {"code": "empty-cell"})),
 ("handled",     lambda c, r: r and r["kind"] == "handled"),
 ("ignored",     lambda c, r: r and r["kind"] == "ignored" and some(ex(c), {"code": "invariant-broken", "ref": ["statement", "I5"]})),
 ("next-wrong",  lambda c, r: r and r["kind"] == "transition" and r["next"] != "Cancelled"),
 ("emits-wrong", lambda c, r: r and r["kind"] == "transition" and some(ex(c), {"code": "invariant-broken", "ref": ["statement", "I5"]})),
]
def first(c, r):
    for n, f in HINTS:
        if f(c, r): return n
rows = []
for nxt in ["Draft", "AwaitingPayment", "Paid", "Cancelled"]:
    for em in ["nothing", "RefundRequested", "OrderRejected", "Alert", "StockReleased per line"]:
        rows.append(("T next=%s emits=%s" % (nxt, em), insert_row("  | 11 | Cancelled | PaymentApproved | always | %s | %s |" % (nxt, em))))
rows.append(("ignored", insert_row("  | 11 | Cancelled | PaymentApproved | ignored |")))
for s in ["A1", "A2", "T1", "I3", "I4", "I5"]:
    rows.append(("impossible since %s" % s, insert_row("  | 11 | Cancelled | PaymentApproved | impossible since %s |" % s)))
rows.append(("handled by RefundOrder", insert_row("  | 11 | Cancelled | PaymentApproved | handled by RefundOrder |")))
rows.append(("RAW cols5", insert_row("  | 11 | Cancelled | PaymentApproved | always | Cancelled |")))
rows.append(("RAW next typo", insert_row("  | 11 | Cancelled | PaymentApproved | always | Canceled | RefundRequested |")))
rows.append(("RAW ending typo", insert_row("  | 11 | Cancelled | PaymentApproved | ignore |")))
rows.append(("RAW when typo", insert_row("  | 11 | Cancelled | PaymentApproved | alway | Cancelled | RefundRequested |")))
rows.append(("RAW overlap12", ref.replace("PaymentDeclined, PaymentTimeout  |", "PaymentDeclined, PaymentTimeout, PaymentApproved |")))
tab = collections.Counter()
for name, text in rows:
    c, s, r = job(text)
    ok = c.get("exit") == 0 and s is not None and s.get("changed") is False
    h = "PASS" if ok else (first(c, r) or "NO-HINT")
    codes = sorted({p["code"] for p in (ex(c) or [])} | {p["code"] for p in (cl(c) or [])})
    tab[h] += 1
    print("%-48s exit %s  %-16s %s %s" % (name, c.get("exit"), h, codes, (get(c, "error.code") or "")))
print(dict(tab))
