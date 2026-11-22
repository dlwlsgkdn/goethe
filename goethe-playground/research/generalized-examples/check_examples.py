# -*- coding: utf-8 -*-
"""일반화 단계 A의 견본(회의실 예약, entity Document 문서 승인, entity Ticket, total 속성)을 check 한다 (설계 문서 재실행 10, G8).

저장소로 옮길 때 새로 쓴 스크립트다. 작업 당시에는 같은 명령을 셸에서 돌렸고 스크립트가 남지 않았다.
견본 파일은 작업 당시의 것이다.

쓰는 법: python3 -B check_examples.py <goethe.py 경로>
  합친 시제품(보존 브랜치 prototype/goethe-run-json 의 goethe.py)으로 돌리면 통과하고,
  고치지 않은 원본(goethe-lang/prototype/goethe.py)으로 돌리면 해석 오류나 Traceback 으로 멈춘다.
폴더마다 임시 폴더에 복사해 그 안에서 돌린다 (check 가 장부를 쓰기 때문이다).
"""
import os, re, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) != 2:
    sys.exit("쓰는 법: python3 -B check_examples.py <goethe.py 경로>")
G = os.path.abspath(sys.argv[1])
JOBS = [  # (폴더, 명령)
    ("booking", ["check", "reserve_room.goethe"]),
    ("booking", ["check", "rr_missing.goethe"]),
    ("booking", ["diff", "reserve_room.goethe", "reserve_room_v2.goethe"]),
    ("approval", ["check", "approve_doc.goethe"]),
    ("ticket", ["check", "place_order.goethe"]),
    ("total", ["check", "place_order.goethe"]),
]
PICK = re.compile(r"도달 가능한 상태 \d+개|^오류: .*|^  오류  .*|^결과: .*|^판정: .*|Error: .*")
print("goethe.py:", G)
for folder, argv in JOBS:
    work = tempfile.mkdtemp(prefix="goethe-gen-")
    try:
        for f in os.listdir(os.path.join(HERE, folder)):
            shutil.copy(os.path.join(HERE, folder, f), work)
        p = subprocess.run([sys.executable, "-B", G] + argv, cwd=work, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           encoding="utf-8", errors="replace")
        picked = [m.group(0).strip() for ln in p.stdout.split("\n") for m in [PICK.search(ln)] if m]
        print("  %-9s %-45s 종료 %d  %s" % (folder, " ".join(argv), p.returncode, " / ".join(picked)[:200]))
    finally:
        shutil.rmtree(work, True)
