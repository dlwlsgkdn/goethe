# -*- coding: utf-8 -*-
# 잘못된 입력 97종을 원본 CLI, 합친 시제품의 CLI, 합친 시제품의 run()+render() 셋으로 돌려 견준다 (재실행 11).
# 쓰는 법 (저장소로 옮기며 바꿈):
#   python3 -B all.py <합친 시제품 폴더> <출력폴더>
#   <합친 시제품 폴더>: goethe.py 가 보존 브랜치 prototype/goethe-run-json 의 것인 폴더 (README 참고).
#   <출력폴더>/cases/<사례 id>/ 에 사례를 만들고 <출력폴더>/rows.json 을 쓴다. <출력폴더>/cases 는 먼저 지운다.
#   원본 goethe.py 는 환경 변수 GOETHE_ORIG, 없으면 저장소의 goethe-lang/prototype/goethe.py 다.
# 원래는 robust.py 를 ../../api-surface/_exp/ 에서, 합친 시제품을 ../work 에서, 원본을 절대 경로에서 읽었고
# 사례와 rows.json 을 이 폴더(cases/, rows.json)에 썼다.
import json, os, shutil, subprocess, sys, importlib.util, collections
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("robust", os.path.join(HERE, "robust.py"))
rb = importlib.util.module_from_spec(spec); spec.loader.exec_module(rb)
if len(sys.argv) != 3:
    sys.exit("쓰는 법: python3 -B all.py <합친 시제품 폴더> <출력폴더>")
G = os.path.abspath(sys.argv[1])
ORIG = os.path.abspath(os.environ.get("GOETHE_ORIG")
                       or os.path.join(HERE, "..", "..", "..", "goethe-lang", "prototype", "goethe.py"))
OUT = os.path.abspath(sys.argv[2])
WORK = os.path.join(OUT, "cases")
shutil.rmtree(WORK, True); os.makedirs(WORK)
c = collections.Counter(); rows = []
def clean(d):
    p = os.path.join(d, ".goethe-evidence.json")
    if os.path.exists(p): os.remove(p)
for cid, desc, args, fn in rb.CASES:
    d = os.path.join(WORK, cid); os.makedirs(d)
    for f in rb.FILES:
        if f != "goethe.py": shutil.copy(os.path.join(rb.SRC, f), d)
    fn(d)
    kw = dict(cwd=d, stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="utf-8", errors="replace", timeout=240)
    orig = subprocess.run([sys.executable, "-B", ORIG, *args], **kw); clean(d)
    cli = subprocess.run([sys.executable, "-B", os.path.join(G, "goethe.py"), *args], **kw); clean(d)
    p = subprocess.run([sys.executable, "-B", os.path.join(HERE, "one.py"), G, d, *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="utf-8", errors="replace", timeout=240); clean(d)
    try: o = json.loads(p.stdout)
    except Exception: o = {"leak": "HARD rc=%s %r" % (p.returncode, p.stderr[-200:])}
    tb = "Traceback" in cli.stderr
    o.update(id=cid, desc=desc, cli_rc=cli.returncode, cli_out=cli.stdout, cli_tb=tb, orig_rc=orig.returncode, orig_out=orig.stdout, orig_tb="Traceback" in orig.stderr)
    rows.append(o)
    if o.get("leak"): c["leak"] += 1; print("LEAK", cid, desc, o["leak"]); continue
    if o["stray"]: c["stray"] += 1
    err = o.get("error") or {}
    if tb:
        c["cli traceback"] += 1
        ok = (o["text"] == "" and o["exit"] == 3)
        c["  -> render '' & exit 3" if ok else "  -> MISMATCH(tb)"] += 1
        if not ok: print("TBMIS", cid, desc, o["exit"], repr(o["text"][:80]))
    else:
        ok = (o["text"] == cli.stdout and o["exit"] == cli.returncode)
        c["render == CLI stdout & exit" if ok else "MISMATCH"] += 1
        if not ok: print("MIS", cid, desc, o["exit"], cli.returncode, repr(o["text"][:100]), repr(cli.stdout[:100]), repr(cli.stderr[-100:]))
    if o["exit"] == 2:
        c["exit2 code=%s kind=%s path=%s line=%s" % (err.get("code"), err.get("kind"), err.get("path"), "y" if err.get("line") else "n")] += 1
    if (orig.stdout, orig.returncode, o["orig_tb"]) != (cli.stdout, cli.returncode, tb):
        c["differs from original CLI"] += 1
        print("DIFF-ORIG", cid, desc, "| orig rc", orig.returncode, "tb" if o["orig_tb"] else "", repr(orig.stdout[-70:]), "| now rc", cli.returncode, "tb" if tb else "", repr(cli.stdout[-70:]))
json.dump(rows, open(os.path.join(OUT, "rows.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k, v in sorted(c.items()): print("%4d  %s" % (v, k))
print("total", len(rows))
