# -*- coding: utf-8 -*-
"""틀의 원형과 막힌 범위의 예를 격리 실행 층(../runner/runner.py)으로 돌린다 (설계 문서 재실행 3, 13, 7.1~7.3절).

저장소로 옮길 때 새로 쓴 스크립트다. 작업 당시에는 같은 일을 셸과 한 줄짜리 파이썬으로 했고 스크립트가 남지 않았다.
틀의 파일은 작업 당시의 것이다.

쓰는 법: python3 run_frames.py
goethe.py 는 runner.py 와 같이 GOETHE_DIR, 없으면 저장소의 goethe-lang/prototype 에서 읽는다 (고치지 않은 원본).
"""
import io, os, re, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "runner"))
import runner  # noqa: E402

FRAMES = [  # (폴더, 기능 파일, 명령들)
    ("h1-approval", "approve_doc.goethe", ["check", "questions", "audit"]),
    ("h3-todo", "todo_list.goethe", ["check", "questions", "audit"]),
    ("h3b-todo-count-saturation", "todo_list.goethe", ["check"]),
    ("h4-seats", "book_seats.goethe", ["check", "questions", "audit"]),
    ("blocked/h2-resubmit", "approve_doc.goethe", ["check"]),
    ("blocked/i1-total-field", "place_order.goethe", ["check"]),
    ("blocked/f5-other-entity", "place_order.goethe", ["check"]),
]
PICK = re.compile(r"도달 가능한 상태 \d+개|사람이 답해야 하는 질문 \d+개|^오류: .*|^  오류  .*|^결과: .*")

for folder, feat, cmds in FRAMES:
    d = os.path.join(HERE, folder)
    files = {n: io.open(os.path.join(d, n), encoding="utf-8").read()
             for n in sorted(os.listdir(d)) if not n.startswith(".")}
    res = runner.run(files, [[c, feat] for c in cmds])
    print("== %s (%s)" % (folder, feat))
    for r in res:
        picked = [m.group(0).strip() for ln in r["stdout"].split("\n") for m in [PICK.search(ln)] if m]
        print("  %-9s 종료 %s  %4dms  %s%s" % (r["argv"][0], r["exit"], r["ms"], " / ".join(picked)[:220],
                                          ("  충돌 %s" % r["crash"]) if r["crash"] else ""))
