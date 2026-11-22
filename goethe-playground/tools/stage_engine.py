"""검사기 원본과 예시를 site/ 로 옮기고, 데모 명령의 네이티브 기대 출력을 찍는다.

0단계의 도구다. 1단계에서 press/build.py 가 이 일을 흡수한다. 표준 라이브러리만 쓰고
Python 3.9 이상에서 돈다. 만드는 것은 넷이고, 모두 결정적이다(두 번 돌려 같은 바이트).

  site/engine/goethe.<sha256 앞 12자리>.py.txt   goethe-lang/prototype/goethe.py 와 바이트까지 같은 사본 (설계 8.3)
  site/engine/examples.json                      prototype 폴더의 예시 파일들 (*.goethe, *.world, *.jsonl, 구현 *.py)
  site/engine/manifest.json                      위 두 파일의 이름과 해시, press/versions.json 의 Pyodide 판
  site/lab/expected.json                         run_demo.sh 의 명령을 같은 순서로 네이티브 CLI 에서 돌린 출력과 종료 코드

쓰기:  python3 goethe-playground/tools/stage_engine.py
대조:  python3 goethe-playground/tools/stage_engine.py --check
       site/ 의 산출물이 지금의 원본에서 만든 것과 같은지만 본다. 다르거나 빠졌거나 낡은 사본이 남아 있으면 1.

검사 논리는 한 줄도 없다(설계 8.3). 기대 출력은 goethe.py 를 별도 프로세스의 CLI 로 돌려 얻고,
명령의 목록은 run_demo.sh 의 step 줄에서 읽는다. 원본 폴더에는 아무것도 쓰지 않는다(장부와
바이트코드는 임시 폴더에 생긴다).
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PLAYGROUND = os.path.dirname(HERE)
REPO = os.path.dirname(PLAYGROUND)
PROTOTYPE = os.path.join(REPO, "goethe-lang", "prototype")
VERSIONS = os.path.join(PLAYGROUND, "press", "versions.json")
SITE = os.path.join(PLAYGROUND, "site")
ENGINE_DIR = os.path.join(SITE, "engine")

ENGINE_NAME = re.compile(r"^goethe\.[0-9a-f]{12}\.py\.txt$")
STEP_LINE = re.compile(r'^step\s+"([^"]*)"\s+"([^"]*)"\s*$')
NOT_EXAMPLES = {"goethe.py"}


def rel(path):
    return os.path.relpath(path, REPO).replace(os.sep, "/")


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def read_bytes(path):
    with open(path, "rb") as fh:
        return fh.read()


def dump_json(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")


def example_names():
    names = []
    for fn in sorted(os.listdir(PROTOTYPE)):
        if not os.path.isfile(os.path.join(PROTOTYPE, fn)) or fn in NOT_EXAMPLES:
            continue
        if fn.endswith((".goethe", ".world", ".jsonl")):
            names.append(fn)
        elif fn.endswith(".py") and not fn.startswith("test_"):
            names.append(fn)
    return names


def demo_steps():
    """run_demo.sh 의 step "제목" "인자" 줄을 순서대로 읽는다. 인자는 셸처럼 공백에서 나눈다."""
    path = os.path.join(PROTOTYPE, "run_demo.sh")
    steps = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            m = STEP_LINE.match(line)
            if m:
                steps.append({"title": m.group(1).strip(), "argv": m.group(2).split()})
    if not steps:
        sys.exit(f"{rel(path)} 에서 step 줄을 찾지 못했습니다.")
    return steps


def run_native(engine, examples, steps):
    """임시 폴더에 엔진과 예시를 두고, 명령을 차례로 별도 프로세스의 CLI 로 돌린다.

    명령들은 한 폴더를 함께 쓴다. audit 이 앞선 명령이 쌓은 장부를 읽기 때문이다(run_demo.sh 와 같다).
    """
    results = []
    with tempfile.TemporaryDirectory(prefix="stage_engine-") as work:
        with open(os.path.join(work, "goethe.py"), "wb") as fh:
            fh.write(engine)
        for name, text in examples.items():
            with open(os.path.join(work, name), "wb") as fh:
                fh.write(text.encode("utf-8"))
        for step in steps:
            missing = [a for a in step["argv"] if "." in a and not a.startswith("-") and a not in examples]
            if missing:
                sys.exit(f"명령 {' '.join(step['argv'])} 이(가) 예시에 없는 파일을 씁니다: {', '.join(missing)}")
            p = subprocess.run(
                [sys.executable, "-B", "-X", "utf8", "goethe.py"] + step["argv"],
                cwd=work, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=300)
            results.append({
                "title": step["title"],
                "argv": step["argv"],
                "exit": p.returncode,
                "stdout": p.stdout.decode("utf-8"),
                "stderr": p.stderr.decode("utf-8"),
            })
    return results


def check_against_demo_output(results):
    """기대 출력이 커밋된 demo_output.txt 의 토막과 순서대로 같은지 본다.

    둘이 어긋나면 이 기계의 Python 이 다른 출력을 내거나 demo_output.txt 가 낡은 것이므로 멈춘다.
    """
    path = os.path.join(PROTOTYPE, "demo_output.txt")
    with open(path, encoding="utf-8") as fh:
        demo = fh.read()
    pos = 0
    for r in results:
        piece = r["stdout"] + f"(종료 코드 {r['exit']})\n"
        at = demo.find(piece, pos)
        if at < 0 or r["stderr"]:
            sys.exit(f"명령 {' '.join(r['argv'])} 의 네이티브 출력이 {rel(path)} 의 해당 토막과 다릅니다. "
                     f"먼저 goethe-lang/prototype 에서 sh run_demo.sh | diff - demo_output.txt 를 확인해 주십시오.")
        pos = at + len(piece)


def build():
    """만들 파일들을 {절대 경로: 바이트} 로 돌려준다. 디스크에는 쓰지 않는다."""
    engine = read_bytes(os.path.join(PROTOTYPE, "goethe.py"))
    engine_sha = sha256(engine)
    engine_file = f"goethe.{engine_sha[:12]}.py.txt"

    names = example_names()
    examples = {n: read_bytes(os.path.join(PROTOTYPE, n)).decode("utf-8") for n in names}
    examples_json = dump_json({
        "_about": "goethe-lang/prototype 의 예시 파일을 글자 그대로 담는다. tools/stage_engine.py 가 만든다. 손으로 고치지 않는다.",
        "source": rel(PROTOTYPE),
        "files": examples,
    })

    with open(VERSIONS, encoding="utf-8") as fh:
        versions = json.load(fh)
    py = versions["pyodide"]
    pyodide = {
        "version": py["version"],
        "python": py["python"],
        "indexURL": py["indexURL"].replace("{version}", py["version"]),
    }

    manifest = dump_json({
        "_about": "엔진 파일의 이름과 해시, Pyodide 의 판. tools/stage_engine.py 가 만든다. 손으로 고치지 않는다.",
        "engine": {"file": engine_file, "sha256": engine_sha, "bytes": len(engine), "source": rel(os.path.join(PROTOTYPE, "goethe.py"))},
        "examples": {"file": "examples.json", "sha256": sha256(examples_json), "files": names},
        "pyodide": pyodide,
        "versionsSource": rel(VERSIONS),
    })

    steps = demo_steps()
    results = run_native(engine, examples, steps)
    check_against_demo_output(results)
    expected = dump_json({
        "_about": "run_demo.sh 의 명령을 같은 순서로, 한 폴더에서 네이티브 CLI 로 돌린 출력과 종료 코드. tools/stage_engine.py 가 만든다.",
        "engineSha256": engine_sha,
        "examplesSha256": sha256(examples_json),
        "demoSource": rel(os.path.join(PROTOTYPE, "run_demo.sh")),
        "steps": results,
    })

    return {
        os.path.join(ENGINE_DIR, engine_file): engine,
        os.path.join(ENGINE_DIR, "examples.json"): examples_json,
        os.path.join(ENGINE_DIR, "manifest.json"): manifest,
        os.path.join(SITE, "lab", "expected.json"): expected,
    }, engine_file


def stale_engines(current):
    if not os.path.isdir(ENGINE_DIR):
        return []
    return [os.path.join(ENGINE_DIR, fn) for fn in sorted(os.listdir(ENGINE_DIR))
            if ENGINE_NAME.match(fn) and fn != current]


def main():
    ap = argparse.ArgumentParser(description="검사기 원본과 예시를 site/ 로 옮기고 기대 출력을 찍습니다.")
    ap.add_argument("--check", action="store_true",
                    help="쓰지 않고 site/ 가 지금의 원본과 같은지만 봅니다. 다르면 1로 끝납니다.")
    args = ap.parse_args()

    outputs, engine_file = build()
    stale = stale_engines(engine_file)

    if args.check:
        problems = []
        for path, data in outputs.items():
            if not os.path.exists(path):
                problems.append(f"없음  {rel(path)}")
            elif read_bytes(path) != data:
                problems.append(f"다름  {rel(path)}")
        problems += [f"낡음  {rel(p)}" for p in stale]
        if problems:
            print("site/ 가 지금의 원본과 다릅니다. python3 goethe-playground/tools/stage_engine.py 를 돌려 주십시오.")
            for line in problems:
                print("  " + line)
            return 1
        print(f"site/ 가 지금의 원본과 같습니다 (엔진 {engine_file}, 파일 {len(outputs)}개).")
        return 0

    for path, data in outputs.items():
        if os.path.exists(path) and read_bytes(path) == data:
            print(f"그대로  {rel(path)}")
            continue
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as fh:
            fh.write(data)
        print(f"씀      {rel(path)}")
    for p in stale:
        os.remove(p)
        print(f"지움    {rel(p)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
