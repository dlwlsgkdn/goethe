# -*- coding: utf-8 -*-
"""변이 수에 따른 questions 시간을 잰다 (설계 문서 재실행 9, 0단계 완료 조건 4).

저장소로 옮길 때 새로 쓴 스크립트다. 작업 당시에는 같은 명령을 셸에서 `time` 으로 돌렸고 스크립트가 남지 않았다.
견본 파일(more_emits*.goethe, *.world)은 작업 당시의 것이다.

쓰는 법:
  python3 -B time_questions.py                    # 재실행 9: w4 범위, 상한 2만에서 변이 7, 13, 19개
  python3 -B time_questions.py --world w5.world   # 다른 범위 (w5, w6 은 상한에 걸린다: 재실행 4)
  python3 -B time_questions.py --features cnt.goethe

goethe.py 와 예시 파일은 환경 변수 GOETHE_DIR, 없으면 저장소의 goethe-lang/prototype 에서 읽어
임시 폴더에 복사한 뒤 그 안에서 돌린다 (check 가 장부를 쓰기 때문이다).
"""
import argparse, os, re, shutil, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(os.environ.get("GOETHE_DIR") or os.path.join(HERE, "..", "..", "..", "goethe-lang", "prototype"))

ap = argparse.ArgumentParser()
ap.add_argument("--world", default="w4.world")
ap.add_argument("--max-states", default="20000")
ap.add_argument("--features", nargs="+", default=["place_order.goethe", "more_emits.goethe", "more_emits2.goethe"])
a = ap.parse_args()

work = tempfile.mkdtemp(prefix="goethe-qtime-")
try:
    for d in (SRC, HERE):
        for f in os.listdir(d):
            if f.endswith((".goethe", ".world", ".jsonl")) or f in ("goethe.py", "order_service.py", "order_service_buggy.py"):
                shutil.copy(os.path.join(d, f), work)
    print("goethe.py: %s   범위: %s   상한: %s   Python %s" % (os.path.join(SRC, "goethe.py"), a.world, a.max_states, sys.version.split()[0]))
    for feat in a.features:
        row = [feat]
        for cmd in ("check", "questions"):
            t0 = time.perf_counter()
            p = subprocess.run([sys.executable, "-B", "goethe.py", cmd, feat, "--world", a.world, "--max-states", a.max_states],
                               cwd=work, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8", errors="replace")
            dt = time.perf_counter() - t0
            out = p.stdout
            m = re.search(r"도달 가능한 상태 (\d+)개", out)
            n = re.search(r"변이 (\d+)개를 만들었습니다", out)
            note = ("상태 %s" % m.group(1)) if m else ("변이 %s" % n.group(1)) if n else ""
            if "상한" in out:
                note += " 상한에 걸림"
            row.append("%s 종료 %d %.1f초 %s" % (cmd, p.returncode, dt, note.strip()))
        print("  " + " | ".join(row))
finally:
    shutil.rmtree(work, True)
