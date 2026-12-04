# -*- coding: utf-8 -*-
"""간단한 기능 14개를 지금 검사기로 돌린 실험(2026-12-04)을 다시 돌린다.

    cd goethe-lang/research/2026-12-04-simple-features
    python3 run.py                 예제 모두
    python3 run.py 01-addition     이름을 준 예제만

예제 폴더(NN-이름)마다 runs 파일이 있다. 줄마다 '<하위 폴더> <goethe.py 의 인자>' 이고 '#' 줄은 설명이다.
하위 폴더마다 새 임시 폴더를 만들어 goethe-lang/prototype 의 goethe.py 와 goethe_lang/ 을 복사하고, 그 하위 폴더의
파일을 옆에 놓은 뒤, 그 하위 폴더의 줄을 적힌 차례로 같은 임시 폴더에서 돌린다(audit 이 앞 명령의 장부를 읽는다).
저장소의 파일에는 쓰지 않는다. 결과는 예제 폴더의 runs.txt(명령, 종료 코드, 걸린 시간, 출력 원문)와
이 폴더의 results.tsv(한 줄에 실행 하나), lines.tsv(파일마다 줄 수)에 쓴다.

실험 자료이고 공식 예시가 아니다. 이 자료를 돌리는 시험이나 CI 는 없다.
"""
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PROTO = os.path.normpath(os.path.join(HERE, "..", "..", "prototype"))
PY = sys.executable


def examples(names):
    all_ = sorted(d for d in os.listdir(HERE) if os.path.isdir(os.path.join(HERE, d)) and d[:2].isdigit())
    return [d for d in all_ if not names or d in names]


def read_runs(ex):
    out = []
    with open(os.path.join(HERE, ex, "runs"), encoding="utf-8") as fh:
        for ln in fh:
            ln = ln.strip()
            if ln and not ln.startswith("#"):
                sub, _, args = ln.partition(" ")
                out.append((sub, args.strip()))
    return out


def fresh(ex, sub):
    d = tempfile.mkdtemp(prefix="c34-")
    shutil.copy(os.path.join(PROTO, "goethe.py"), d)
    shutil.copytree(os.path.join(PROTO, "goethe_lang"), os.path.join(d, "goethe_lang"),
                    ignore=shutil.ignore_patterns("__pycache__"))
    src = os.path.join(HERE, ex, sub)
    for n in sorted(os.listdir(src)):
        shutil.copy(os.path.join(src, n), d)
    return d


def line_count(path):
    with open(path, encoding="utf-8") as fh:
        return sum(1 for _ in fh)


def main(argv):
    exs = examples(argv[1:])
    rows, lines = [], []
    for ex in exs:
        log = []
        dirs = {}
        for sub, args in read_runs(ex):
            if sub not in dirs:
                dirs[sub] = fresh(ex, sub)
            t0 = time.time()
            try:
                p = subprocess.run([PY, "-B", "goethe.py"] + shlex.split(args), cwd=dirs[sub],
                                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=1800)
                code, out = p.returncode, p.stdout.decode("utf-8", "replace")
            except subprocess.TimeoutExpired as e:
                code, out = "timeout", (e.stdout or b"").decode("utf-8", "replace")
            sec = time.time() - t0
            log.append("$ cd %s && python3 goethe.py %s\n종료 코드: %s\n걸린 시간: %.1f초\n%s\n" % (sub, args, code, sec, out.rstrip()))
            rows.append("\t".join([ex, sub, args, str(code), "%.1f" % sec]))
            print("%s\t%s\t%s\t%s\t%.1f" % (ex, sub, args, code, sec), flush=True)
        for d in dirs.values():
            shutil.rmtree(d, ignore_errors=True)
        with open(os.path.join(HERE, ex, "runs.txt"), "w", encoding="utf-8") as fh:
            fh.write("\n".join(log))
        for sub in sorted(os.listdir(os.path.join(HERE, ex))):
            sd = os.path.join(HERE, ex, sub)
            if os.path.isdir(sd):
                for n in sorted(os.listdir(sd)):
                    lines.append("\t".join([ex, sub, n, str(line_count(os.path.join(sd, n)))]))
    if not argv[1:]:
        with open(os.path.join(HERE, "results.tsv"), "w", encoding="utf-8") as fh:
            fh.write("예제\t폴더\t인자\t종료 코드\t초\n" + "\n".join(rows) + "\n")
        with open(os.path.join(HERE, "lines.tsv"), "w", encoding="utf-8") as fh:
            fh.write("예제\t폴더\t파일\t줄 수\n" + "\n".join(lines) + "\n")


if __name__ == "__main__":
    main(sys.argv)
