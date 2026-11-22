# -*- coding: utf-8 -*-
import os, sys, io, re, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True  # 저장소로 옮기며 더함: research/ 안에 __pycache__ 를 남기지 않는다
sys.path.insert(0, HERE)
import runner
import tempfile
# 저장소로 옮기며 고침: 원래는 os.path.join(os.path.dirname(HERE), "tmp") (스크래치패드의 pg/factcheck/tmp)
ROOT = tempfile.mkdtemp(prefix="goethe-runner-")
demo = io.open(os.path.join(runner.BASE, "demo_output.txt"), encoding="utf-8").read()
blocks = re.split(r"\n═+\n.*\n\$ python3 goethe\.py (.*)\n═+\n", demo)
# blocks: ['', cmd1, out1, cmd2, out2...]
steps = [(blocks[i].split(), blocks[i+1]) for i in range(1, len(blocks), 2)]
def expect(out):
    m = re.search(r"\(종료 코드 (\d+)\)\n?$", out)
    return out[:m.start()], int(m.group(1))
files = runner.example_files()
def go(extra):
    argvs = []
    for argv, _ in steps:
        a = list(argv)
        if extra and a[0] in ("check", "test", "questions", "diff"):
            a += ["--max-states", "20000"]
        argvs.append(a)
    res = runner.run(files, argvs, ROOT)
    ok = 0
    for (argv, out), r in zip(steps, res):
        text, code = expect(out)
        same = (r["stdout"] == text and r["exit"] == code)
        ok += same
        if not same: print("  DIFF", argv, r["exit"], code, r["crash"])
    return ok, len(steps), sum(r["ms"] for r in res)
print("paths/modules before", len(sys.path), len(sys.modules))
print("no cap, 1st:", go(False))
print("no cap, 2nd:", go(False))
print("cap 20000  :", go(True))
print("paths/modules after ", len(sys.path), len(sys.modules))
# ledger within one job: audit only / check,audit / check,test,audit / check,test,monitor,audit
def unmet(argvs):
    res = runner.run(files, argvs, ROOT)
    last = res[-1]["stdout"]
    m = re.search(r"요구 증거 미달 (\d+)건", last)
    return (int(m.group(1)) if m else 0), res[-1]["exit"], [r["exit"] for r in res]
A = ["audit", "place_order.goethe"]; C = ["check", "place_order.goethe", "--max-states", "20000"]
T = ["test", "place_order.goethe", "--impl", "order_service.py", "--max-states", "20000"]; M = ["monitor", "place_order.goethe", "log_ok.jsonl"]
for seq in ([A], [C, A], [C, T, A], [C, T, M, A]):
    print("audit unmet after", [s[0] for s in seq], "->", unmet(seq))
# is the ledger really gone between jobs?
print("leftover dirs:", os.listdir(ROOT))
# error line: stdout or stderr?
bad = dict(files); bad["place_order.goethe"] = files["place_order.goethe"].replace("lifecycle Order.state", "lifecyle Order.state")
r = runner.run(bad, [["check", "place_order.goethe"]], ROOT)[0]
print("parse error ->", r["exit"], repr(r["stdout"]), repr(r["stderr"]), r["crash"])
empty = dict(files); empty["place_order.goethe"] = ""
r = runner.run(empty, [["check", "place_order.goethe"]], ROOT)[0]
print("empty ->", r["exit"], repr(r["stdout"]), repr(r["stderr"][:80]), r["crash"])
r = runner.run(files, [["check"]], ROOT)[0]
print("usage ->", r["exit"], repr(r["stdout"]), repr(r["stderr"][:200]), r["crash"])
r = runner.run(files, [["check", "place_order.goethe", "--world", "nope.world"]], ROOT)[0]
print("missing world ->", r["exit"], repr(r["stdout"][:200]), r["crash"])
