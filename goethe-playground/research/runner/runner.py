# -*- coding: utf-8 -*-
"""실험: goethe.py 를 고치지 않고 한 프로세스에서 격리 폴더 단위로 부르는 얇은 층.
설계안의 press/runner.py 가 될 것의 시제품. 표준 라이브러리만 쓴다."""
import atexit
import contextlib
import io
import os
import shutil
import sys
import tempfile
import time
import traceback

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
# 저장소로 옮기며 고침: 원래는 os.path.join(os.path.dirname(HERE), "base") (goethe-lang/prototype 의 사본).
# 이제는 환경 변수 GOETHE_DIR 이 가리키는 폴더, 없으면 저장소의 goethe-lang/prototype 에서
# goethe.py 와 예시 파일을 읽는다. 그 폴더에는 쓰지 않는다.
BASE = os.path.abspath(os.environ.get("GOETHE_DIR")
                       or os.path.join(HERE, "..", "..", "..", "goethe-lang", "prototype"))
sys.path.insert(0, BASE)
import goethe  # noqa: E402

GOETHE_FILE = os.path.abspath(goethe.__file__)
_seq = 0
_root = None


def run(files, argvs, root=None):
    """files: {이름: 글}, argvs: [[명령, 인자...], ...]. 한 작업은 폴더 하나를 쓰고 끝나면 지운다."""
    global _seq, _root
    _seq += 1
    if root is None:  # 저장소로 옮기며 고침: 원래는 tempfile.gettempdir() 바로 아래 run<n> (남은 폴더와 부딪칠 수 있었다)
        if _root is None:
            _root = tempfile.mkdtemp(prefix="goethe-runner-")
            atexit.register(shutil.rmtree, _root, True)
        root = _root
    d = os.path.join(root, "run%d" % _seq)
    os.makedirs(d)
    for name, text in files.items():
        mode = "wb" if isinstance(text, bytes) else "w"
        kw = {} if isinstance(text, bytes) else {"encoding": "utf-8"}
        with open(os.path.join(d, name), mode, **kw) as fh:
            fh.write(text)
    saved = (os.getcwd(), list(sys.argv), list(sys.path), set(sys.modules))
    out = []
    try:
        os.chdir(d)
        for argv in argvs:
            buf, err = io.StringIO(), io.StringIO()
            crash, code = None, None
            t0 = time.time()
            sys.argv = ["goethe.py"] + list(argv)
            try:
                with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(err):
                    code = goethe.main()
            except SystemExit as e:           # argparse
                code = e.code
            except BaseException as e:        # 검사기가 잡지 못한 예외
                fn, line = "?", 0
                for fr in traceback.extract_tb(e.__traceback__):
                    if os.path.abspath(fr.filename) == GOETHE_FILE:
                        fn, line = fr.name, fr.lineno
                crash = {"type": type(e).__name__, "where": fn, "line": line,
                         "arg": str(e)[:80]}
            out.append({"argv": argv, "exit": code, "stdout": buf.getvalue(),
                        "stderr": err.getvalue(), "crash": crash,
                        "ms": int((time.time() - t0) * 1000)})
    finally:
        os.chdir(saved[0])
        sys.argv[:] = saved[1]
        sys.path[:] = saved[2]
        for m in set(sys.modules) - saved[3]:
            del sys.modules[m]
        shutil.rmtree(d, True)
    return out


def example_files():
    names = ["commerce.goethe", "small.world", "place_order.goethe", "place_order_missing_row.goethe",
             "place_order_v2.goethe", "order_service.py", "order_service_buggy.py",
             "log_ok.jsonl", "log_late.jsonl"]
    return {n: open(os.path.join(BASE, n), encoding="utf-8").read() for n in names}
