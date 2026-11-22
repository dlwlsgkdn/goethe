# goethe.py 를 수정 없이 __main__ 으로 실행하고 출력, 종료 코드, 소요 시간을 돌려준다.
# 네이티브 CPython 과 Pyodide 양쪽에서 같은 코드를 쓴다.
import contextlib, io, json, os, runpy, sys, time

def run_cli(workdir, argv):
    os.chdir(workdir)
    old_argv, old_path = sys.argv, list(sys.path)
    sys.argv = ["goethe.py"] + list(argv)
    buf = io.StringIO()
    code = 0
    t = time.perf_counter()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        try:
            runpy.run_path("goethe.py", run_name="__main__")
        except SystemExit as e:
            code = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
    dt = time.perf_counter() - t
    sys.argv, sys.path[:] = old_argv, old_path
    for k in [k for k in sys.modules if k.startswith("goethe_impl_")]:
        del sys.modules[k]
    return json.dumps({"code": code, "out": buf.getvalue(), "sec": round(dt, 4)}, ensure_ascii=False)
