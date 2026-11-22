# -*- coding: utf-8 -*-
import os, sys, io, re
HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True  # 저장소로 옮기며 더함: research/ 안에 __pycache__ 를 남기지 않는다
sys.path.insert(0, HERE)
import runner
import tempfile
# 저장소로 옮기며 고침: 원래는 os.path.join(os.path.dirname(HERE), "tmp") (스크래치패드의 pg/factcheck/tmp)
ROOT = tempfile.mkdtemp(prefix="goethe-runner-")
F = runner.example_files()
def show(title, files, argvs, pat):
    print("###", title)
    for r in runner.run(files, argvs, ROOT):
        print("  $", " ".join(r["argv"]), "-> exit", r["exit"], r["crash"] or "", r["ms"], "ms")
        for ln in r["stdout"].split("\n"):
            if re.search(pat, ln): print("     ", ln[:230])
# scene 2 / 연습 3
f = dict(F); assert f["commerce.goethe"].count("at least line.quantity") == 1
f["commerce.goethe"] = f["commerce.goethe"].replace("at least line.quantity", "more than line.quantity")
show("ex3 at least -> more than", f, [["check", "place_order.goethe", "--max-states", "20000"]], r"상태|오류|통과|충돌|결과|시나리오:")
# scene 3 / E3
f = dict(F)
f["place_order.goethe"] = f["place_order.goethe"].rstrip("\n") + "\n  E3  trace: Submit(o1), Submit(o3)\n      expect: o3.state equals Draft and count of OrderRejected(o3) equals 1\n"
show("scene3 E3", f, [["check", "place_order.goethe"], ["questions", "place_order.goethe"]], r"E3|이미 답한|사람이 답해야|결과|질문 \d|배제한")
# [변이] answer for Q1: what example would record the mutant? (o3 emits nothing)
# 연습 4
f = dict(F); f["ex4.world"] = f["small.world"].replace("stock B: on_hand 1", "stock B: on_hand 2")
show("ex4", f, [["questions", "place_order.goethe", "--world", "ex4.world", "--max-states", "20000"]], r"이미 답한|사람이 답해야|질문 \d|시나리오|배제한")
# 연습 2
f = dict(F); f["ex2.goethe"] = "\n".join(l for l in f["place_order.goethe"].split("\n") if not l.startswith("  | 7 "))
show("ex2", f, [["check", "ex2.goethe"]], r"오류|시나리오:|결과|충돌")
# 재실행 5
miss = "\n".join(l for l in F["place_order.goethe"].split("\n") if not l.startswith("  | 11 "))
print("row11 removed == missing_row:", miss == F["place_order_missing_row.goethe"])
# 연습 6
f = dict(F); assert f["place_order.goethe"].count("      given Inventory.I2\n      requires checked\n") == 1
f["place_order.goethe"] = f["place_order.goethe"].replace("      given Inventory.I2\n      requires checked\n", "      given Inventory.I2\n      requires proved\n")
show("ex6 [check, audit]", f, [["check", "place_order.goethe"], ["audit", "place_order.goethe"]], r"미달|주의|결과")
show("ex6 [check,test,monitor,audit]", f, [["check", "place_order.goethe"], ["test", "place_order.goethe", "--impl", "order_service.py"], ["monitor", "place_order.goethe", "log_ok.jsonl"], ["audit", "place_order.goethe"]], r"미달|주의|결과")
# CLI-like flow from the guide: demo evidence present for original, then copy ex6.goethe in same folder
g = dict(F); g["ex6.goethe"] = f["place_order.goethe"]
show("ex6 guide flow (same folder as original evidence)", g, [["check", "place_order.goethe"], ["test", "place_order.goethe", "--impl", "order_service.py"], ["monitor", "place_order.goethe", "log_ok.jsonl"], ["check", "ex6.goethe"], ["audit", "ex6.goethe"], ["audit", "place_order.goethe"]], r"미달|주의|결과")
# I5 deleted diff
f = dict(F)
i5 = "  I5  for every order in orders in Cancelled:\n      count of RefundRequested(order) equals count of PaymentApproved(order)\n      requires checked, tested\n"
assert f["place_order.goethe"].count(i5) == 1
f["noi5.goethe"] = f["place_order.goethe"].replace(i5, "")
show("diff I5 deleted", f, [["diff", "place_order.goethe", "noi5.goethe", "--max-states", "20000"]], r".")
