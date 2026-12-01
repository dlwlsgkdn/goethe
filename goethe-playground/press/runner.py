# 검사기의 격리 실행 층. 빌드(네이티브 CPython)와 브라우저(Pyodide)가 같은 이 파일을 쓴다.
#
# 검사기를 같은 인터프리터의 입구로 부른다(설계 4절, 2단계 방식. goethe-lang C-21 의 G1, G4, G7).
# goethe.run(argv, progress=…) 가 돌려준 결과를 그대로 싣고, 교정지의 글은 goethe.render(결과) 로 얻는다.
# 1단계에서는 sys.argv 를 바꿔 끼우고 redirect_stdout 안에서 명령줄의 입구 main 을 불렀다(PG-03 에서 바꿈).
# 작업 하나 = 폴더 하나다. open_job 이 새 폴더에 그 작업의 파일만 쓰고(하위 폴더 하나까지. 작업실이 직전 쇄를
# 싣는 자리다. PG-08a), 명령은 그 폴더를
# 함께 쓰며(장부도 그 안에 생긴다), close_job 이 폴더를 지운다. 명령이 끝날 때마다 cwd 와
# sys.path 를 되돌리고 새로 생긴 sys.modules 항목을 지운다.
#
# 검사 논리는 없다(설계 8.3). 결과를 해석하지 않고 그대로 넘긴다. mutant_count 만 검사기의 내부 함수
# load 와 mutants 를 부른다. questions 의 예상 시간을 내는 데 변이 수가 필요하기 때문이다(설계 4절 "questions의 문").
#
# 0단계의 site/lab/runner.py.txt 에서 왔다. 그 파일은 실험 페이지의 기록으로 그대로 두고,
# 작업실과 빌드는 이 파일을 쓴다. 빌드가 site/engine/press/runner.py.txt 로 복사한다.
import contextlib
import importlib
import io
import json
import os
import shutil
import sys
import tempfile
import time

sys.dont_write_bytecode = True
_count = 0


def prepare(engine_dir):
    """엔진 폴더를 sys.path 에 넣고 goethe 를 한 번 import 한다. 걸린 ms 를 돌려준다."""
    t = time.perf_counter()
    if engine_dir not in sys.path:
        sys.path.insert(0, engine_dir)
    import goethe  # noqa: F401
    return round((time.perf_counter() - t) * 1000, 1)


def _check_part(part, name):
    if not part or os.path.basename(part) != part or part.startswith(".") or "\\" in part or "\0" in part:
        raise ValueError("파일 이름이 올바르지 않습니다: " + repr(name))


def _check_name(name):
    """작업 안의 파일 이름. 이름 하나이거나, 하위 폴더 하나 아래의 이름 하나('<폴더>/<이름>')다.

    하위 폴더는 작업실의 쇄와 교정 내역이 직전 판의 세 파일(어휘, 범위, 기능)을 따로 싣는 자리다(설계 7.4절, PG-08a).
    diff 는 진술마다 제 폴더의 어휘와 small.world 를 읽으므로(goethe-lang C-20 발견 13) 검사기를 고치지 않고 두 판을
    제 어휘와 범위로 견줄 수 있다. 폴더는 한 단계까지만 받는다. 점으로 시작하는 이름(증거 장부 따위)은 어디서도 받지 않는다.
    """
    if not isinstance(name, str) or not name:
        raise ValueError("파일 이름이 올바르지 않습니다: " + repr(name))
    parts = name.split("/")
    if len(parts) > 2:
        raise ValueError("파일 이름이 올바르지 않습니다: " + repr(name))
    for part in parts:
        _check_part(part, name)


def _check_names(names):
    """이름마다 _check_name 을 하고, 하위 폴더의 이름이 같은 작업의 파일 이름과 겹치지 않는지 본다."""
    for name in names:
        _check_name(name)
    dirs = {n.split("/")[0] for n in names if "/" in n}
    clash = sorted(dirs & {n for n in names if "/" not in n})
    if clash:
        raise ValueError("하위 폴더의 이름이 파일 이름과 겹칩니다: " + repr(clash[0]))


def open_job(files_json, root="/run"):
    """새 폴더 root/<n>/ 을 만들고 {이름: 글} 을 쓴다. 폴더 경로를 돌려준다.

    이름은 '<이름>' 이거나 '<폴더>/<이름>' 이다(_check_name). 하위 폴더는 여기서 만든다.
    """
    global _count
    files = json.loads(files_json)
    _check_names(list(files))
    _count += 1
    d = os.path.join(root, str(_count))
    while os.path.exists(d):
        _count += 1
        d = os.path.join(root, str(_count))
    os.makedirs(d)
    for name, text in files.items():
        if "/" in name:
            os.makedirs(os.path.join(d, name.split("/")[0]), exist_ok=True)
        with open(os.path.join(d, *name.split("/")), "w", encoding="utf-8", newline="") as fh:
            fh.write(text)
    importlib.invalidate_caches()
    return d


def _crash(res):
    """검사기가 메시지를 달지 못한 예외(internal-error)면 예외의 이름, 그것이 난 함수, 예외의 글을 돌려준다."""
    for d in res.get("errors") or []:
        if d.get("code") == "internal-error":
            p = d.get("params") or {}
            return {"exception": p.get("exception"), "function": p.get("function"), "message": p.get("detail")}
    return None


def run(job_dir, argv_json, progress=None):
    """작업 폴더에서 goethe.run(argv) 를 한 번 돌린다. 돌려주는 것은 JSON 글이다.

      argv    명령 이름부터의 인자
      exit    종료 코드. 검사기가 메시지를 달지 못한 예외는 3 이다(CLI 라면 Traceback 과 종료 코드 1)
      stdout  goethe.render(결과): CLI 가 표준 출력에 찍는 것과 같은 글. 교정지에 그대로 싣는다
      stderr  인자 오류일 때 CLI 가 표준 오류에 찍는 usage 의 글. 그 밖에는 빈 글
      result  goethe.run() 의 결과(--json 이 찍는 사전). 오류의 자리와 종류 코드가 여기에 있다
      crash   internal-error 면 {exception, function, message}, 아니면 None
      ms      걸린 시간

    progress 를 주면 questions 가 변이 하나를 끝낼 때마다 그 알림({command, done, total, target, change})을
    JSON 글로 부른다. 워커가 자바스크립트 함수를 넘긴다.
    """
    import goethe
    argv = json.loads(argv_json)
    cb = None
    if progress is not None:
        def cb(p):
            progress(json.dumps(p, ensure_ascii=False))
    saved_cwd, saved_path = os.getcwd(), list(sys.path)
    saved_modules = set(sys.modules)
    t = time.perf_counter()
    try:
        os.chdir(job_dir)
        res = goethe.run(list(argv), progress=cb)
        text = goethe.render(res)
    finally:
        ms = round((time.perf_counter() - t) * 1000, 1)
        os.chdir(saved_cwd)
        sys.path[:] = saved_path
        for name in set(sys.modules) - saved_modules:
            del sys.modules[name]
    return json.dumps({"argv": argv, "exit": res["exit"], "stdout": text, "stderr": res.get("usage", ""),
                       "result": res, "crash": _crash(res), "ms": ms}, ensure_ascii=False)


def mutant_count(job_dir, feature, world=None):
    """questions 가 만들 변이의 수. 원고를 읽지 못하면 None 이다.

    check 가 종료 0 으로 끝난 판에서만 부른다. 검사기의 load 와 mutants 를 그대로 부르고
    아무것도 고치지 않는다.
    """
    import goethe
    saved_cwd = os.getcwd()
    saved_modules = set(sys.modules)
    try:
        os.chdir(job_dir)
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            vocab, feat, _world = goethe.load(feature, world)
            return len(goethe.mutants(vocab, feat))
    except Exception:  # noqa: BLE001
        return None
    finally:
        os.chdir(saved_cwd)
        for name in set(sys.modules) - saved_modules:
            del sys.modules[name]


def close_job(job_dir):
    """작업 폴더를 지운다. 지우기 전에 있던 파일 이름을 JSON 글로 돌려준다.

    하위 폴더 안의 파일은 '<폴더>/<이름>' 으로 적는다(폴더 자체는 적지 않는다).
    """
    names = []
    for name in os.listdir(job_dir):
        path = os.path.join(job_dir, name)
        if os.path.isdir(path):
            names.extend(name + "/" + sub for sub in os.listdir(path))
        else:
            names.append(name)
    names.sort()
    shutil.rmtree(job_dir)
    for key in [k for k in sys.path_importer_cache if k == job_dir or k.startswith(job_dir + os.sep)]:
        del sys.path_importer_cache[key]
    return json.dumps(names, ensure_ascii=False)


def run_job(files, argvs, feature_for_count=None, world=None):
    """네이티브에서 쓰는 묶음: 임시 폴더에 작업 하나를 열고 명령을 차례로 돌린 뒤 닫는다.

    빌드와 테스트가 쓴다. 브라우저의 워커는 명령마다 진행을 알리려고 open_job, run,
    close_job 을 따로 부른다. 돌려주는 것은 (명령별 결과의 목록, 변이 수 또는 None) 이다.
    """
    root = tempfile.mkdtemp(prefix="goethe-run-")
    try:
        d = open_job(json.dumps(files, ensure_ascii=False), root)
        runs = [json.loads(run(d, json.dumps(a, ensure_ascii=False))) for a in argvs]
        count = None
        if feature_for_count is not None and runs and runs[-1]["exit"] == 0:
            count = mutant_count(d, feature_for_count, world)
        close_job(d)
        return runs, count
    finally:
        shutil.rmtree(root, ignore_errors=True)
