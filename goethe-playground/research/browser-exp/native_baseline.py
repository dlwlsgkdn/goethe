# 네이티브 CPython 으로 9개 데모 명령을 실행해 출력, 종료 코드, 소요 시간을 기록한다.
# 저장소로 옮기며 고침: 원래는 이 폴더의 부모(goethe-lang/prototype 사본)에서 바로 돌렸다.
# 이제는 GOETHE_DIR(없으면 저장소의 goethe-lang/prototype)의 파일을 임시 폴더에 복사해 그 안에서 돌린다
# (test 와 check 가 장부와 __pycache__ 를 남기므로 원본 폴더에서 돌리지 않는다).
# 결과는 인자로 준 경로, 없으면 이 폴더의 expected.json 에 쓴다 (exp.html 이 읽는 파일이다).
import json, os, shutil, subprocess, sys, tempfile, time
here = os.path.dirname(os.path.abspath(__file__))
src = os.path.abspath(os.environ.get("GOETHE_DIR") or os.path.join(here, "..", "..", "..", "goethe-lang", "prototype"))
out_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "expected.json")
work = tempfile.mkdtemp(prefix="goethe-work-")
for f in os.listdir(src):
    if os.path.isfile(os.path.join(src, f)) and not f.startswith("."):
        shutil.copy(os.path.join(src, f), work)
CMDS = [
    "check place_order.goethe",
    "check place_order_missing_row.goethe",
    "test place_order.goethe --impl order_service.py",
    "test place_order.goethe --impl order_service_buggy.py",
    "questions place_order.goethe",
    "diff place_order.goethe place_order_v2.goethe",
    "monitor place_order.goethe log_ok.jsonl",
    "monitor place_order.goethe log_late.jsonl",
    "audit place_order.goethe",
]
res = []
for c in CMDS:
    t = time.perf_counter()
    p = subprocess.run([sys.executable, "goethe.py"] + c.split(), cwd=work, capture_output=True, text=True)
    dt = time.perf_counter() - t
    res.append({"cmd": c, "code": p.returncode, "out": p.stdout + p.stderr, "sec": round(dt, 4)})
    print(f"{dt:7.3f}s code={p.returncode} {c}")
shutil.rmtree(work, True)
json.dump({"python": sys.version, "results": res}, open(out_path, "w", encoding="utf-8"), ensure_ascii=False)
