# expected.json 의 9개 명령을 runner.run_cli 로 한 프로세스 안에서 돌려 출력이 같은지와 시간을 본다.
# 저장소로 옮기며 고침: 원래는 이 폴더의 부모(goethe-lang/prototype 사본)에서 바로 돌렸다.
# 이제는 GOETHE_DIR(없으면 저장소의 goethe-lang/prototype)의 파일을 임시 폴더에 복사해 그 안에서 돌린다.
# 결과는 인자로 준 경로, 없으면 이 폴더의 native_inproc.json 에 쓴다 (exp.html 이 읽는 파일이다).
import json, os, shutil, sys, tempfile
sys.dont_write_bytecode = True
here = os.path.dirname(os.path.abspath(__file__))
src = os.path.abspath(os.environ.get("GOETHE_DIR") or os.path.join(here, "..", "..", "..", "goethe-lang", "prototype"))
out_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "native_inproc.json")
work = tempfile.mkdtemp(prefix="goethe-work-")
for f in os.listdir(src):
    if os.path.isfile(os.path.join(src, f)) and not f.startswith("."):
        shutil.copy(os.path.join(src, f), work)
sys.path.insert(0, here)
from runner import run_cli
exp = json.load(open(os.path.join(here, "expected.json"), encoding="utf-8"))
rows = []
for r in exp["results"]:
    got = json.loads(run_cli(work, r["cmd"].split()))
    rows.append({"cmd": r["cmd"], "sec": got["sec"], "same": got["out"] == r["out"] and got["code"] == r["code"]})
    print(f"{got['sec']:7.3f}s same={rows[-1]['same']} {r['cmd']}")
os.chdir(here)
shutil.rmtree(work, True)
json.dump(rows, open(out_path, "w"), ensure_ascii=False)
