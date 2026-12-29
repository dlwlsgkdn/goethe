"""goethe-playground 의 빌드. 원본과 틀에서 site/ 를 찍는다 (설계 8.2절).

1단계의 빌드에 3단계의 책 찍기(장마다 site/chNN.html)가 붙었다. 도판의 인쇄 상태(조판된 표, 판정 줄,
교정지)는 press/typeset.py 가 짓고, 그 재료는 빌드가 검사기를 격리 실행 층(runner.py)으로 돌려 얻는다.
표준 라이브러리만 쓰고 Python 3.14 로 돈다(확인하는 판은 그것 하나다. goethe-lang 의 결정 373). 0단계의 tools/stage_engine.py 가 하던 일을 넘겨받았다. 만드는 것은 모두 결정적이다(두 번
돌려 같은 바이트). 빌드 시각이나 기계의 경로는 어디에도 찍지 않는다.

  site/engine/goethe.<sha256 앞 12자리>.py.txt  goethe-lang/prototype/goethe.py 와 바이트까지 같은 사본 (설계 8.3)
  site/engine/goethe_lang/<모듈>.<sha256 앞 12자리>.py.txt
                                                 goethe.py 가 부르는 검사기 패키지 goethe_lang/ 의 모듈마다 같은 사본
  site/engine/press/<모듈>.py.txt                press/ 의 runner.py, slots.py, typeset.py, grade.py 의 사본. 빌드와 브라우저의 워커가
                                                 같은 격리 실행 층, 자리 적용, 조판기, 채점기를 쓴다 (설계 4절 "싣는 법". PG-05c)
  site/engine/plates.json                        살아 있는 도판의 정의: 진술의 파일, 지울 수 있는 행의 자리, 인쇄 상태의 교정지 글.
                                                 연습의 도판은 한 작업에서 돌릴 명령들(runs)과 채점(grading)도 싣는다 (PG-07b)
  site/engine/proofs.json                        연습의 빌드의 증명: 견본마다의 종료 코드와 판정, 문항의 판정표 (설계 6.3절 3. PG-07b)
  site/engine/examples.json                      prototype 폴더의 예시 파일들 (실험 페이지가 쓴다)
  site/engine/frames.json                        틀 다섯: 카드, 견본 세 파일, 견본의 네이티브 출력, 카드의 메시지
  site/engine/brief.json                         청탁서에 싣는 goethe-lang/docs/guide-ai.md 전문
  site/engine/selftest.json                      자체 검사가 견줄 CLI 출력 (CRLF 와 BOM 이 든 원고), 살아 있는 도판의 견본마다
                                                 네이티브에서 찍은 교정지와 도판의 HTML (PG-05c)
  site/engine/manifest.json                      위 파일들의 이름과 해시, press/versions.json 의 Pyodide 판
  site/lab/expected.json                         run_demo.sh 의 명령을 네이티브 CLI 에서 돌린 출력 (0단계 실험 페이지)
  site/workshop.html                             static/workshop.html 에 틀의 탭과 첫 틀의 이름, 범위 표시의 첫 글을 찍은 것
  site/selftest.html                             static/ 의 지면 (그대로 복사)
  site/ch05.html                                 원고 goethe-lang/docs/guide-human.md 의 5장. press/markdown.py 가 읽고
                                                 manuscript/imposition.json 이 도판을 붙인다 (3단계, PG-05a). 도판은
                                                 인쇄 상태다: 상태별로 묶은 표, 행 아래의 결과, 판정 줄, 교정지 (PG-05b).
                                                 static/book.js 가 행 지우기 자리를 붙여 살아 있는 도판으로 만든다 (PG-05c)
  site/index.html, ch01.html … ch12.html, answers.html, appendix-a.html, appendix-b.html, colophon.html
                                                 책의 쪽(4단계, PG-06a). 원고 전체를 press/markdown.py 의 book 으로 읽고
                                                 manuscript/imposition.json 이 쪽을 짠다: 차례(원고의 쪽 머리와 앞붙이),
                                                 장 열둘, 연습 1의 답, 부록 가(예시 전문), 부록 나(데모 9단계의 교정지), 판권.
                                                 부록 가의 기능 파일은 기능 파일 전체의 조판(press/typeset.py 의 feature_html)을
                                                 먼저 싣고 원문을 접어 둔다 (PG-06c)
  site/cheatsheet.html                           코어 문법 치트북. 원고 goethe-lang/docs/cheatsheet.md 를 press/markdown.py 의
                                                 document 로 읽어 책과 같은 판면의 한 쪽으로 찍는다. 살아 있는 도판은 없다.
                                                 manuscript/cheatsheet.json 이 원고의 상자마다 넣을 자리를 적는다 (PG-13)
  site/guide-ai.html                             AI용 작성법. AI 작업 지침 goethe-lang/docs/guide-ai.md 를 고치지 않고
                                                 document 의 넓힌 구문으로 읽어 치트북과 같은 판면의 한 쪽으로 찍는다.
                                                 표지 주석은 찍지 않는다 (PG-14)
  site/vocabulary.html                           도메인별 어휘 정리. 예시 어휘 전부(prototype 의 어휘와 틀의 견본이 쓰는 어휘)의
                                                 엔티티와 필드, 사건, 낱말의 정의를 press/lexicon.py 가 검사기의 parse_vocab
                                                 으로 읽어 뽑고, 같은 판면의 한 쪽으로 찍는다. 정의는 원문 그대로다 (PG-15)
  site/language/index.html, <원고 파일>.html     Goethe 언어 안내서. 원고 goethe-lang/docs/language/ 의 파일마다 한 쪽을 고치지
                                                 않고 넓힌 구문으로 찍는다. 첫 쪽(index.html)은 원고의 README.md 이고 그 차례 표가
                                                 쪽의 차례다. 표의 장 이름이 그 쪽으로 가는 고리가 된다 (PG-16b)
  site/static/*.js, *.css                        static/ 의 스크립트와 양식 (그대로 복사. 책의 양식 book.css 포함)
  site/fonts/                                    static/fonts/ 의 글꼴과 고지 (그대로 복사). 고정폭 Goethe Mono 둘과 OFL.txt,
                                                 본문 IBM Plex Sans KR 의 굵기 셋(300, 400, 500)의 조각과 OFL-Plex.txt, 영수증과
                                                 포인트의 픽셀 글꼴 Galmuri11 과 OFL-Galmuri.txt. 싣는 파일과 해시는 세 글꼴
                                                 기록(goethe-mono.json, plex-sans-kr.json, galmuri.json)이 정한다 (PG-05d, PG-20)

쓰기:  python3 goethe-playground/press/build.py
대조:  python3 goethe-playground/press/build.py --check
       쓰지 않고 site/ 가 지금의 원본에서 찍은 것과 같은지만 본다. 다르거나 빠졌거나, 빌드가 맡는
       폴더(site/engine, site/static, site/fonts, site/language)에 빌드가 찍지 않은 파일이 남아 있으면 1 로 끝난다.
보고:  python3 goethe-playground/press/build.py --report
       찍지 않고 원고 인용 대조 보고(citation_report)를 코드 블록마다 보인다. 찍을 때와 --check 에서는 한 줄로 보인다.
       다른 곳이 있어도 멈추지 않는다(설계 8.4절 press 의 "보고").

빌드 안에서 확인하는 것(설계 8.4 press). 하나라도 어긋나면 멈춘다.
  - 기대 출력이 커밋된 demo_output.txt 의 토막과 같다.
  - 틀의 견본마다 check 가 작업실의 상태 상한에서 종료 0 이다.
  - 격리 실행 층(runner.py)으로 돌린 견본의 출력이 별도 프로세스의 CLI 출력과 같다.
  - 카드의 "쓸 수 없는 것"은 실제로 통과하지 못한다. 카드의 고침(edits)이 견본에 정확히 한 번씩 들어맞는다.
  - 원고 전체가 변환기가 아는 구문만 쓴다. 조판 지시서가 붙일 자리로 적은 블록이 원고에 정확히 하나 있다.
  - 원고의 코드 블록마다 조판 지시서의 항목이 정확히 하나 있고 항목마다 코드 블록이 정확히 하나 있다(4단계 조건 1).
    조판 지시서가 원고의 장과 뒷붙이를 차례대로 하나씩 적는다. 부록 나의 교정지는 demo_output.txt 의 토막과 같다(조건 2).
  - 도판의 진술을 check 가 종료 0 이나 1 로 읽는다. 격리 실행 층으로 찍은 교정지가 별도 프로세스의 CLI 출력과
    같다. 조판된 표의 칸이 원문의 칸과 낱말까지 같다(설계 3.2절 조판 원칙 1).
  - 살아 있는 도판(PG-05c): 자리의 줄이 파서가 읽은 그 행의 줄이다. 워커가 쓰는 함수(slots.plate_job)로 자리 없이
    다시 지은 도판이 인쇄 상태와 바이트까지 같다. 견본마다 채점기의 조건이 참이고, 견본이 짝으로 적은 예시 파일이
    있으면 그 파일을 CLI 로 돌린 출력과 교정지가 같다(11행을 지운 판은 place_order_missing_row.goethe).
  - 글꼴(PG-05d, PG-20): 싣는 글꼴 파일이 기록의 해시와 크기와 같다. book.css 와 workshop.css 의 글꼴 구간이 기록에서
    지은 글과 같다. 판에 찍히는 글자(장의 쪽, 살아 있는 도판의 견본, book.js 의 글)가 모두 커밋된 글꼴에 있다. 본문 글자는
    굵기 셋(300, 400, 500)마다 그 글자를 unicode-range 에 담은 IBM Plex Sans KR 조각의 cmap 에, 고정폭 글자는 Goethe Mono 의
    글자 목록에, 픽셀 자리의 글자는 Galmuri11 의 cmap 에 있어야 한다(설계 8.2절, 결정 258, 270).
  - 기능 파일 전체의 조판(PG-06c): 조판된 문장과 줄(data-line 을 단 것)의 낱말이 원문의 그 줄에서 주석을 지운 낱말과 같다.
    부록 가의 기능 파일은 원문에서 글이 남는 줄이 모두 조판에 있고(lifecycle 의 표는 행의 칸을, 머리줄은 표의 캡션을 견준다),
    이름 풀이의 정의는 press/lexicon.py 가 파서가 읽은 대로 뽑은 원문이다(설계 3.2절 조판 원칙 1).
  - AI용 작성법(PG-14): guide-ai.md 가 변환기가 아는 구문(넓힌 구문)만 쓴다. 생성 구간의 표지가 짝이 맞는다.
  - 언어 안내서(PG-16b): goethe-lang/docs/language/ 의 원고가 모두 넓힌 구문만 쓴다. README.md 의 차례 표의 파일이 폴더의
    원고와 하나씩 맞고, 원고마다 쪽 머리가 그 행의 장 이름으로 시작한다.
  - 도메인별 어휘 정리(PG-15): 예시 어휘마다 검사기의 파서가 읽는다. 원문에서 찾은 필드의 줄과 정의의 머리줄이 파서가 읽은
    것과 같다(press/lexicon.py).
  - 코어 문법 치트북(PG-13): 원고의 상자마다 바로 뒤에 '검사:' 줄이 있고 조판 지시서에 넣을 자리가 하나씩 있다.
    상자를 주문 접수 예시에 넣어 돌린 check 의 종료 코드가 그 줄의 판정과 같고, 인용한 오류로 끝나는 오류 줄이 출력에 있다.
  - 연습(PG-07b. lessons/exNN-이름/lesson.json): 시작 상태는 불합격, 모범 답안은 합격, 틀린 답의 견본마다 그 힌트, 자리와 문항의
    전 조합마다 expect 대로다. 원고의 셸 명령이 만든 파일이 자리를 적용한 파일과 바이트까지 같다. 힌트와 풀이가 따옴표로 인용한
    글이 그 출력에 있다. 연습의 제목과 원고에서 온 물음이 원고 11절과 같다. 조판자 주를 붙일 문단에 원고의 그 글이 있다.
  - 견본이 없는 "새 어휘" 틀(설계 10절 "새 어휘 틀")은 작업실이 대는 뼈대와 함께 돌린다. 읽히는 어휘와 범위에서
    뼈대의 진단만 남는다. 카드의 "잡는 것"은 종료 2 이고, "잡지 못하는 것"은 종료 1 에 뼈대의 진단만 남는다.

검사 논리는 한 줄도 없다(설계 8.3). 카드에 싣는 메시지는 검사기를 실제로 돌려 얻는다.
"""
import argparse
import contextlib
import difflib
import hashlib
import html
import html.parser
import io
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PLAYGROUND = os.path.dirname(HERE)
REPO = os.path.dirname(PLAYGROUND)
PROTOTYPE = os.path.join(REPO, "goethe-lang", "prototype")
GUIDE_AI = os.path.join(REPO, "goethe-lang", "docs", "guide-ai.md")
VERSIONS = os.path.join(HERE, "versions.json")
RUNNER = os.path.join(HERE, "runner.py")
# 워커가 싣는 press 의 모듈(설계 4절 "싣는 법"). 빌드와 브라우저가 같은 파일을 쓴다. runner 가 맨 앞이다(작업실이 쓴다)
PRESS_MODULES = ["runner.py", "slots.py", "typeset.py", "grade.py"]
FRAMES = os.path.join(PLAYGROUND, "frames")
STATIC = os.path.join(PLAYGROUND, "static")
SITE = os.path.join(PLAYGROUND, "site")
ENGINE_DIR = os.path.join(SITE, "engine")

FRAME_ORDER = ["order", "machine", "seats", "booking", "newvocab"]
ROLES = ("vocab", "world", "feature")
PAGES = ["workshop.html", "selftest.html"]
ASSETS = ["workshop.css", "workshop.js", "worker.js", "selftest.js", "book.css", "book.js", "reading.js", "icon.svg"]

STEP_LINE = re.compile(r'^step\s+"([^"]*)"\s+"([^"]*)"\s*$')
PICK = re.compile(r"^(오류: |  오류  |  충돌  )")
NOT_EXAMPLES = {"goethe.py"}
PACKAGE = "goethe_lang"   # goethe.py 가 부르는 검사기의 본체. 엔진은 goethe.py 와 이 패키지 한 벌이다(설계 8.3)

sys.path.insert(0, HERE)
import grade  # noqa: E402
import lexicon  # noqa: E402
import markdown  # noqa: E402
import runner  # noqa: E402
import slots  # noqa: E402
import typeset  # noqa: E402


class BuildError(Exception):
    pass


def rel(path):
    return os.path.relpath(path, REPO).replace(os.sep, "/")


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def read_bytes(path):
    with open(path, "rb") as fh:
        return fh.read()


def read_text(path):
    return read_bytes(path).decode("utf-8")


def read_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def dump_json(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")


# ───────────────────────── 네이티브 CLI ─────────────────────────


def engine_tree():
    """엔진 한 벌을 {상대 경로: 바이트} 로 읽는다. goethe.py 와 goethe_lang/ 의 .py 파일들이다."""
    tree = {"goethe.py": read_bytes(os.path.join(PROTOTYPE, "goethe.py"))}
    pkg = os.path.join(PROTOTYPE, PACKAGE)
    for fn in sorted(os.listdir(pkg)):
        if fn.endswith(".py") and os.path.isfile(os.path.join(pkg, fn)):
            tree[f"{PACKAGE}/{fn}"] = read_bytes(os.path.join(pkg, fn))
    return tree


def cli_run(engine, files, argvs):
    """임시 폴더에 엔진 한 벌(engine_tree)과 파일을 두고 명령을 차례로 별도 프로세스의 CLI 로 돌린다.

    명령들은 한 폴더를 함께 쓴다(장부도 그 안에 생긴다). 작업실의 "작업 하나 = 폴더 하나"와 같다.
    """
    results = []
    with tempfile.TemporaryDirectory(prefix="goethe-build-") as work:
        for rel_path, data in engine.items():
            path = os.path.join(work, *rel_path.split("/"))
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "wb") as fh:
                fh.write(data)
        for name, text in files.items():
            with open(os.path.join(work, name), "wb") as fh:
                fh.write(text.encode("utf-8"))
        for argv in argvs:
            p = subprocess.run(
                [sys.executable, "-B", "-X", "utf8", "goethe.py"] + list(argv),
                cwd=work, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=600)
            results.append({"argv": list(argv), "exit": p.returncode,
                            "stdout": p.stdout.decode("utf-8"), "stderr": p.stderr.decode("utf-8")})
    return results


# ───────────────────────── 0단계 실험 페이지의 기대 출력 ─────────────────────────


def example_names():
    """goethe-lang/prototype 에서 빌드와 브라우저의 작업 폴더에 싣는 예시 파일의 이름. 진술 옆의 승인 기록(<진술>.approval)도
    싣는다. audit 이 그 파일을 읽으므로, 빠지면 빌드의 임시 폴더(cli_run, figure_runs)와 브라우저의 작업 폴더(engine/examples.json.
    실험 페이지와 자체 검사)에서 돈 audit 이 run_demo.sh 의 audit 과 달라져 demo_expected 가 멈춘다(PG-19)."""
    names = []
    for fn in sorted(os.listdir(PROTOTYPE)):
        if not os.path.isfile(os.path.join(PROTOTYPE, fn)) or fn in NOT_EXAMPLES:
            continue
        if fn.endswith((".goethe", ".world", ".jsonl", ".approval")):
            names.append(fn)
        elif fn.endswith(".py") and not fn.startswith("test_"):
            names.append(fn)
    return names


def demo_steps():
    """run_demo.sh 의 step "제목" "인자" 줄을 순서대로 읽는다. 인자는 셸처럼 공백에서 나눈다."""
    path = os.path.join(PROTOTYPE, "run_demo.sh")
    steps = []
    for line in read_text(path).splitlines():
        m = STEP_LINE.match(line)
        if m:
            steps.append({"title": m.group(1).strip(), "argv": m.group(2).split()})
    if not steps:
        raise BuildError(f"{rel(path)} 에서 step 줄을 찾지 못했습니다.")
    return steps


def demo_expected(engine, examples):
    steps = demo_steps()
    for step in steps:
        missing = [a for a in step["argv"] if "." in a and not a.startswith("-") and a not in examples]
        if missing:
            raise BuildError(f"명령 {' '.join(step['argv'])} 이(가) 예시에 없는 파일을 씁니다: {', '.join(missing)}")
    runs = cli_run(engine, examples, [s["argv"] for s in steps])
    demo = read_text(os.path.join(PROTOTYPE, "demo_output.txt"))
    pos = 0
    for r in runs:
        piece = r["stdout"] + f"(종료 코드 {r['exit']})\n"
        at = demo.find(piece, pos)
        if at < 0 or r["stderr"]:
            raise BuildError(f"명령 {' '.join(r['argv'])} 의 네이티브 출력이 goethe-lang/prototype/demo_output.txt 의 "
                             "해당 토막과 다릅니다. 먼저 sh run_demo.sh | diff - demo_output.txt 를 확인해 주십시오.")
        pos = at + len(piece)
    return [dict(r, title=s["title"]) for s, r in zip(steps, runs)]


# ───────────────────────── 틀 ─────────────────────────


def apply_edits(files, names, edits, where):
    """카드의 고침을 견본에 적용한다. 고침마다 옛 글이 정확히 한 번 나와야 한다."""
    out = dict(files)
    for e in edits:
        if e["file"] not in ROLES:
            raise BuildError(f"{where}: 모르는 파일 역할입니다: {e['file']}")
        name = names[e["file"]]
        n = out[name].count(e["old"])
        if n != 1:
            raise BuildError(f"{where}: 고침의 옛 글이 {name} 에 {n}번 나옵니다 (정확히 한 번이어야 합니다): {e['old'][:60]!r}")
        out[name] = out[name].replace(e["old"], e["new"])
    return out


# 자체 검사(static/selftest.js)의 "질문 뽑기의 감시" 항목이 쓰는 입력과 정한 시간. 주문 접수 견본에 주문을 하나
# 더해(주문 4개) 질문 뽑기 전체가 정한 시간보다 오래 돌게 하고, 진행 알림 사이는 정한 시간보다 짧게 둔다.
# selftest.json 의 questionWatch 로 실린다.
#
# 정한 시간은 고정한 ms 가 아니라 같은 판에서 같은 입력으로 돌린 check 의 시간(run.ms)에 비례한다. 진행 알림
# 사이의 가장 긴 간격은 상태 공간 전체를 처음 탐색하는 변이(2026-11-23 에는 변이 4번, P-06 뒤로는 아래의 변이 2번)에서 나고, 그 탐색은 check 가 하는
# 탐색과 같은 크기다. 그래서 간격, 질문 뽑기 전체, check 는 판의 빠르기에 함께 비례한다. 고정한 3500ms 는
# 네이티브의 간격(약 1.6초)에서 잡은 값이어서 CI 의 브라우저(check 가 네이티브의 3배 가까이)에서 변이 4번의 간격이
# 그것을 넘어 끊겼다. 끊긴 때 남은 보이는 시간 4400ms 는 간격이 아니라 작업 시작부터 센 시간이다.
# 2026-11-23 에 잰 비: 가장 긴 간격은 check 의 1.3~1.8배, 질문 뽑기 전체는 11~12배(네이티브와 Pyodide 314.0.8).
# 배수 4 는 두 비의 기하 가운데여서 양쪽에 2배 넘는 여유가 남는다. press/test_press.py 의 QuestionWatchTest 가
# 이 여유를 잰다. 변이 연산자나 견본이 바뀌어 비가 달라지면 그 시험이 먼저 실패한다.
# P-06 에서 예시 어휘를 넓히자(goethe-lang 의 결정 54) 그 시험이 실패했다. 기능이 쓰지 않는 정의 line_within_limit 의
# 변이(변이 2번)가 원본과 구별되지 않아 상태 공간을 끝까지 탐색하므로, 가장 긴 간격이 그 변이로 옮겼다. 그때 잰
# 비(가장 긴 간격은 check 의 5.5~5.7배, 질문 뽑기 전체는 19~20배, 네이티브에서 네 번)로 배수를 10 으로 올렸다.
# 2026-11-25 에 그 시험이 다시 때때로 실패해 다시 쟀다. check 는 같은 작업 폴더에서 다섯 번 잰 중앙값이다(그때
# 시험이 재던 방식). 네이티브는 판마다 20번이다: 혼자 6번, scripts/check.sh --full 처럼 넷을 함께(4코어) 8번,
# ci.yml 의 러너처럼 둘을 함께(2코어) 6번. 그 19~20배는 3.13 의 비에 가깝고 3.9·3.14 에서는 질문 뽑기가 더 짧다.
# 브라우저는 혼자 8번이다. 잰 비의 표는 아래의 QUESTION_WATCH_MEASURED 다. 양쪽에 1.5배가 남는 배수는 네이티브
# 3.9 에서 6.98~9.36, 3.13 에서 8.38~10.72, 3.14 에서 7.25~10.18, 브라우저에서 6.06~8.05 다.
# 배수 10 에서는 3.9 의 질문 뽑기가 정한 시간의 1.5배(check 의 15배) 언저리여서 시험이 때때로 실패했다. 한 번만 잰 check 가 부하 아래에서 부풀면(다섯 번 가운데
# 가장 긴 것이 가장 짧은 것의 1.59배까지) 질문 뽑기 / check 가 11.4 까지 내려가 더 자주 실패했다.
# 이 시험은 그때 scripts/check.sh --full 의 판 행렬(3.9·3.14)에서도, ci.yml 과 bundle.yml 이 판마다 --python 으로 돌리던
# 3.9·3.13·3.14 에서도 돌았다(2026-12-27 부터는 3.14 하나로만 돈다. goethe-lang 의 결정 373). 세 판 모두에 1.5배가 남는 배수 8.38~9.36 의 기하 가운데(약 8.86) 가까이로 배수를 8.75 로
# 내렸다. 여유는 아래쪽이 3.13 에서 1.56배, 3.9·3.14 에서 1.81배 이상이고, 위쪽이 3.9 에서 1.60배, 3.13·3.14 에서
# 1.74배 이상이다. 브라우저에서는 아래쪽 2.16배 이상, 위쪽 1.38배 이상이다(배수 10 에서는 위쪽 1.21~1.53배).
# 브라우저와 세 네이티브 판 모두에 1.5배를 남기는 배수는 없다.
# 2026-11-29(PG-17)에 시험을 둘로 나눴다. 하나는 이 표와 배수만으로 여유를 셈하고(시간을 재지 않는다), 다른 하나는
# 자기를 돌린 판에서 비를 다시 재되 벽시계가 아니라 그 스레드의 CPU 시간(time.thread_time)으로 잰다. 벽시계로 잰 비는
# 부하 아래에서 가장 긴 간격 하나가 부풀어 시험이 실패했다(PR #118, #120, #121). 그때 잰 CPU 시간의 비는 네이티브
# 3.9 에서 혼자, 4코어에 여섯을 함께, 들쭉날쭉한 부하(3~5개의 바쁜 프로세스를 2~8초씩 켰다 껐다) 아래에서 13번
# 3.84~4.40 / 14.31~16.05 로 위 표의 3.9 행 안에 들었고, 같은 실행의 벽시계 비는 3.84~4.95 / 14.43~18.13 이었다.
# 시간 대신 결정적인 셈은 쓰지 않았다. 3.13 에서 함수 호출 수의 비는 2.78 / 11.30, 상태 전이(Model.step) 수의 비는
# 4.59 / 22.01 로 시간의 비(5.39 / 18.38)와 맞지 않았다. 호출 하나, 전이 하나에 드는 일이 check 와 변이의 탐색에서 다르다.
# 2026-12-11(C-37 사, PR #180)에 틀 order 의 견본(주문 접수)을 새 꼴로 옮기자(불변식 I6~I10 따위가 더해졌다) 비가 옮겨,
# 재는 쪽 시험이 세 판 모두에서 자주 위쪽 여유로 실패했다(3.14 에서 혼자 가장 긴 간격 / check 3.11, 질문 뽑기 / check
# 12.69, 위쪽 1.45배). 다시 쟀다. 네이티브는 그 시험의 몸을 그대로 도는 스크립트로(재는 구간의 코드가 같다), 그 스레드의
# CPU 시간과 check 다섯 번(앞 셋, 뒤 둘)의 중앙값으로 판마다 18번 쟀다: 혼자 6번, 4코어에 넷을 함께 8번, 둘을 함께
# 4번(3.9.25, 3.13.18, 3.14.6). 브라우저(Pyodide 314.0.8, chromium 헤드리스)는 혼자 8번이고 check 는 [찍기] 처음 한
# 번의 run.ms, 간격은 쪽이 진행 알림을 받은 시각으로 쟀다. 변이는 41개이고 가장 긴 간격은 여전히 변이 2번에서 난다.
# 두 비가 함께 내려갔다(check 가 무거워진 만큼 질문 뽑기가 늘지 않았다). 2026-11-25 의 표는 가장 긴 간격 / check 가
# 3.9 3.63~4.65, 3.13 4.07~5.59, 3.14 4.02~4.83, 브라우저 3.05~4.04, 질문 뽑기 / check 가 14.05~16.78, 16.09~19.01,
# 15.28~17.17, 12.08~15.27 이었고, 새 값은 아래 표다. 양쪽에 1.5배가 남는 배수는 네이티브 3.9 에서 4.76~7.85,
# 3.13 에서 4.67~8.28, 3.14 에서 5.10~7.67, 브라우저에서 4.29~6.48 이다. 세 네이티브 판 모두에 1.5배가 남는
# 5.10~7.67 의 기하 가운데(약 6.26) 가까이로 배수를 6.25 로 내렸다. 여유는 아래쪽이 3.14 에서 1.83배, 3.9·3.13 에서
# 1.97배 이상이고, 위쪽이 3.14 에서 1.84배, 3.9·3.13 에서 1.88배 이상이다. 브라우저에서는 아래쪽 2.18배, 위쪽
# 1.55배다. 이번 표로는 브라우저와 세 네이티브 판 모두에 1.5배가 남는다(위의 "그런 배수는 없다"는 2026-11-25 의
# 표에서 맞던 말이다). 시험의 문턱(FLOOR 1.5, BROWSER_FLOOR 1.0)과 재는 법은 그대로 두었다.
# 아래 끝을 낸 것은 부푼 check 다. 넷을 함께 돌리면 CPU 시간으로 재도 check 가 부풀어(3.14 에서 혼자 3560~3931ms,
# 넷 함께 4328·4359ms) 질문 뽑기 / check 의 아래 끝 11.52 가 났다. 브라우저의 첫 [찍기]도 뒤의 찍기보다 1.2배까지
# 부풀어 아래 끝 9.73 을 냈다(뒤의 두 찍기의 평균으로 셈하면 2.51~2.92 / 11.30~12.30).
# 배수 6.25 와 아래 표는 소유자가 2026-12-12 에 확정했다(goethe-lang 결정 218).
QUESTION_WATCH = {
    "frame": "order", "sample": "place-order",
    "edits": [{"file": "world", "old": "  order o3: checkout k3, A x 2\n", "new": "  order o3: checkout k3, A x 2\n  order o4: checkout k3, A x 1\n"}],
    "idlePerCheck": 6.25,
}

# 위 주석의 표: 판마다 [가장 작은 값, 가장 큰 값]. 2026-12-11(C-37 사)에 다시 쟀다(소유자가 2026-12-12 에 확정, 결정 218.
# 2026-11-25 의 옛 값은 위 주석의 마지막 문단에 있다). 브라우저의 check 는 자체 검사처럼 [찍기] 한 번의 run.ms 다.
# selftest.json 에는 싣지 않는다. press/test_press.py 의 QuestionWatchTest 가 배수가 네이티브
# 판마다 양쪽에 1.5배, 브라우저에서 양쪽에 1배 넘는 여유를 남기는지 이 표로 본다. 변이 연산자나 견본이 바뀌어 비가
# 달라지면 같은 시험의 잰 쪽이 먼저 실패한다. 그러면 다시 재어 이 표와 배수를 함께 고친다. 잰 쪽은 이제 3.14 에서만
# 돈다(goethe-lang 의 결정 373). 3.9 와 3.13 의 행은 배수를 고른 근거라 그대로 둔다.
QUESTION_WATCH_MEASURED = {
    #  판                          가장 긴 간격 / check       질문 뽑기 / check
    "native 3.9":               {"longestPerCheck": [2.41, 3.17], "totalPerCheck": [11.78, 13.95]},
    "native 3.13":              {"longestPerCheck": [2.55, 3.11], "totalPerCheck": [12.43, 14.31]},
    "native 3.14":              {"longestPerCheck": [2.54, 3.40], "totalPerCheck": [11.51, 13.92]},
    "browser Pyodide 314.0.8":  {"longestPerCheck": [2.28, 2.86], "totalPerCheck": [9.72, 12.26]},
}


def question_watch_idle_ms(check_ms):
    """감시 항목의 정한 시간(ms). check_ms 는 같은 판에서 같은 입력으로 돌린 check 의 시간이다.
    static/selftest.js 가 같은 셈(idlePerCheck × check 의 run.ms, 반올림)을 한다."""
    return round(QUESTION_WATCH["idlePerCheck"] * check_ms)


def argv_for(cmd, names, max_states):
    return [cmd, names["feature"], "--world", names["world"], "--max-states", str(max_states)]


def outcome_of(r):
    lines = [ln for ln in r["stdout"].splitlines() if PICK.match(ln)][:3]
    if not lines:
        lines = [ln for ln in r["stdout"].splitlines() if ln.startswith("결과: ")][:1]
    return {"exit": r["exit"], "lines": lines, "crash": r["crash"]}


def load_sample(sample, where):
    d = os.path.join(REPO, sample["dir"])
    names = {role: sample[role] for role in ROLES}
    files = {}
    for role in ROLES:
        path = os.path.join(d, names[role])
        if not os.path.isfile(path):
            raise BuildError(f"{where}: 견본 파일이 없습니다: {rel(path)}")
        files[names[role]] = read_text(path)
    return names, files


def run_case(sample_files, names, edits, max_states, where):
    files = apply_edits(sample_files, names, edits, where)
    runs, _ = runner.run_job(files, [argv_for("check", names, max_states)])
    return outcome_of(runs[0])


# ───────────────────────── 견본이 없는 틀: 새 어휘 ─────────────────────────
#
# 이 틀(kind 가 vocabulary)에는 check 를 통과하는 견본이 없다. 사람은 어휘와 범위 두 칸만 쓰고, 기능 칸에는
# 작업실이 대는 읽기 전용 뼈대가 놓인다(설계 10절 "새 어휘 틀"). 검사기는 기능 파일 하나에서 시작하므로 뼈대와
# 함께 돌려 어휘와 범위를 끝까지 읽게 한다. 빌드는 카드의 입력을 같은 뼈대로 실제로 돌려 결과를 채우고,
# 검사기가 바뀌어 카드가 틀리게 되면 멈춘다. 검사 논리는 없다: 검사기가 결과에 실은 종료 코드, 자리의
# role 과 줄, 종류 코드만 견준다.

VOCABULARY_KINDS = ("catches", "misses", "limits")
ROLE_IN_RESULT = {"vocab": "vocabulary", "world": "world"}   # 결과의 자리에 적히는 role 이름


def vocab_name(text):
    """어휘 글의 첫 줄에서 이름을 읽는다. 읽지 못하면 None 이다.

    검사기가 어휘를 찾는 규칙(goethe_lang/syntax.py 의 find_vocab: 첫 줄을 공백에서 나눈 첫 두 낱말이
    vocabulary 와 그 이름) 하나만 옮긴 것이다. 작업실의 파일 들이기가 이미 첫 낱말을 이렇게 본다.
    static/workshop.js 의 vocabName 이 같은 규칙을 쓰고, 자체 검사가 두 쪽이 같은 뼈대를 내는지 견준다.
    """
    first = re.split(r"\r\n|\r|\n", text, maxsplit=1)[0].split()
    return first[1] if len(first) >= 2 and first[0] == "vocabulary" else None


def skeleton_text(skeleton, vocab_text):
    """뼈대의 uses 자리에 어휘 칸 첫 줄의 이름을 넣는다. 이름을 읽지 못하면 뼈대에 적힌 기본 이름을 쓴다."""
    return skeleton["text"].replace(skeleton["placeholder"], vocab_name(vocab_text) or skeleton["fallback"])


def stopped_at_skeleton(code, others, own):
    """어휘에 one of 필드가 없어 검사기가 뼈대의 없는 표에서 멈춘 결과인가(종료 2 에 뼈대의 진단뿐. goethe-lang C-81)."""
    return code == 2 and not others and bool(own)


def vocabulary_outcome(run, codes):
    """뼈대와 함께 돌린 check 의 결과를 카드에 실을 꼴로 줄인다.

    뼈대의 진단(자리가 기능 파일이고 종류 코드가 codes 에 드는 오류)과 그 밖의 오류를 가른다. lines 에는
    뼈대의 것이 아닌 오류 줄만 싣는다.
    """
    res = run.get("result") or {}
    errors = [d for d in res.get("diagnostics") or [] if d.get("severity") == "error"]

    def is_skeleton(d):
        return (d.get("location") or {}).get("role") == "feature" and d.get("code") in codes

    own = [d for d in errors if is_skeleton(d)]
    said = [d.get("message") for d in own if d.get("message")]
    others = [{"code": d.get("code"), "role": (d.get("location") or {}).get("role"), "line": (d.get("location") or {}).get("line")}
              for d in errors if not is_skeleton(d)]
    if stopped_at_skeleton(run["exit"], others, own):     # 멈춘 까닭이 뼈대의 진단뿐이면 그 글이 카드에 실을 글이다
        said = []
    lines = [ln for ln in run["stdout"].splitlines() if PICK.match(ln) and not any(m in ln for m in said)][:3]
    return {"exit": run["exit"], "lines": lines, "crash": run["crash"],
            "skeleton": sorted({d["code"] for d in own}), "others": others}


def run_vocabulary_case(skeleton, names, vocab, world, max_states):
    """어휘와 범위의 글을 뼈대와 함께 격리 실행 층으로 돌린다. (세 파일의 글, 결과) 를 돌려준다."""
    texts = {"vocab": vocab, "world": world, "feature": skeleton_text(skeleton, vocab)}
    runs, _ = runner.run_job({names[r]: texts[r] for r in ROLES}, [argv_for("check", names, max_states)])
    return texts, vocabulary_outcome(runs[0], skeleton["codes"])


def check_vocabulary_item(kind, item, texts, outcome, where):
    """카드의 항목이 제 자리(잡는 것, 잡지 못하는 것, 알려진 한계)에 맞는 결과를 내는지 본다. 아니면 멈춘다."""
    o = outcome
    if o["crash"]:
        raise BuildError(f"{where}: 검사기가 이 입력을 읽다가 멈춥니다 ({o['crash']['exception']}).")
    in_manuscript = all(x["role"] in ROLE_IN_RESULT.values() for x in o["others"])
    stops = stopped_at_skeleton(o["exit"], o["others"], o["skeleton"])
    if kind == "catches" and item.get("stops") == "skeleton" and not stops:
        raise BuildError(f"{where}: 종료 코드 2 로 뼈대의 없는 표에서 멈춰야 합니다 (종료 {o['exit']}, 그 밖의 오류 {len(o['others'])}개). "
                         "카드가 틀렸습니다.")
    if kind == "catches" and item.get("stops") != "skeleton" and not (o["exit"] == 2 and o["others"] and in_manuscript):
        raise BuildError(f"{where}: 종료 코드 2 로 어휘나 범위의 오류가 나와야 합니다 (종료 {o['exit']}). 검사기가 이 입력을 "
                         "더는 그렇게 잡지 않습니다. 카드가 틀렸습니다.")
    if kind == "misses" and not (o["exit"] == 1 and not o["others"] and o["skeleton"]):
        raise BuildError(f"{where}: 종료 코드 1 에 뼈대의 진단만 남아야 합니다 (종료 {o['exit']}, 그 밖의 오류 {len(o['others'])}개). "
                         "검사기가 이 입력을 이제 잡습니다. 카드가 틀렸습니다.")
    if kind == "limits" and not (o["exit"] == 1 and o["others"] and in_manuscript):
        raise BuildError(f"{where}: 종료 코드 1 에 어휘나 범위의 오류가 남아야 합니다 (종료 {o['exit']}, 그 밖의 오류 {len(o['others'])}개). "
                         "카드가 틀렸습니다.")
    mark = item.get("mark")
    if mark:
        if mark["file"] not in ROLE_IN_RESULT:
            raise BuildError(f"{where}: 표시(mark)의 파일은 vocab 이나 world 여야 합니다: {mark['file']}")
        lines = texts[mark["file"]].split("\n")
        if lines.count(mark["text"]) != 1:
            raise BuildError(f"{where}: 표시한 줄이 입력에 정확히 한 번 나오지 않습니다: {mark['text'][:60]!r}")
        want = (ROLE_IN_RESULT[mark["file"]], lines.index(mark["text"]) + 1)
        got = (o["others"][0]["role"], o["others"][0]["line"]) if o["others"] else None
        if got != want:
            raise BuildError(f"{where}: 검사기가 짚는 자리가 표시한 줄이 아닙니다 (표시 {want}, 검사기 {got}).")


def build_vocabulary_frame(engine, card, card_path, max_states):
    where = rel(card_path)
    sk = card["skeleton"]
    sk["text"] = read_text(os.path.join(os.path.dirname(card_path), sk.pop("file")))
    if sk["text"].count(sk["placeholder"]) != 1:
        raise BuildError(f"{where}: 뼈대에 {sk['placeholder']} 자리가 정확히 한 번 있어야 합니다.")
    start, base = card.pop("start"), card.pop("base")
    sk["fallback"] = vocab_name(start["vocab"]["text"])
    if sk["fallback"] is None:
        raise BuildError(f"{where}: 빈 자리의 어휘 첫 줄에서 이름을 읽지 못했습니다.")
    names = {"vocab": start["vocab"]["name"], "world": start["world"]["name"], "feature": sk["name"]}

    # 빈 자리: 머리줄 한 줄씩인 어휘와 범위, 그리고 뼈대. 격리 실행 층의 출력이 CLI 와 같은지 본다.
    texts = {"vocab": start["vocab"]["text"], "world": start["world"]["text"],
             "feature": skeleton_text(sk, start["vocab"]["text"])}
    files = {names[r]: texts[r] for r in ROLES}
    argvs = [argv_for("check", names, max_states)]
    cli = cli_run(engine, files, argvs)
    inproc, _ = runner.run_job(files, argvs)
    a, b = cli[0], inproc[0]
    if (a["exit"], a["stdout"], a["stderr"]) != (b["exit"], b["stdout"], b["stderr"]) or b["crash"]:
        raise BuildError(f"{where} 의 빈 자리: 격리 실행 층의 출력이 CLI 와 다릅니다 ({' '.join(a['argv'])}).")
    card["samples"] = [{"id": start["id"], "title": start["title"], "source": rel(os.path.dirname(card_path)),
                        "names": names, "files": files, "mutants": None, "expected": {"check": a}}]

    # 뼈대 확인: 읽히는 어휘와 범위에서는 뼈대의 진단이 모두, 그리고 그것만 남는다.
    _, probe = run_vocabulary_case(sk, names, base["vocab"], base["world"], max_states)
    if probe["crash"] or probe["exit"] != 1 or probe["others"] or probe["skeleton"] != sorted(sk["codes"]):
        raise BuildError(f"{where}: 뼈대가 예상과 다르게 돕니다. 읽히는 어휘와 범위에서 종료 코드 1 에 뼈대의 진단 "
                         f"{', '.join(sorted(sk['codes']))} 만 남아야 하는데, 종료 {probe['exit']}, 뼈대의 진단 "
                         f"{', '.join(probe['skeleton']) or '없음'}, 그 밖의 오류 {len(probe['others'])}개입니다.")
    sk["probe"] = probe

    for kind in VOCABULARY_KINDS:
        for item in card.get(kind, []):
            w = f"{where} 의 {kind} {item['id']}"
            edits = item.pop("edits")
            if any(e["file"] not in ROLE_IN_RESULT for e in edits):
                raise BuildError(f"{w}: 이 틀의 고침은 vocab 이나 world 에만 가할 수 있습니다.")
            edited = apply_edits(base, {"vocab": "vocab", "world": "world"}, edits, w)
            item["files"], item["outcome"] = run_vocabulary_case(sk, names, edited["vocab"], edited["world"], max_states)
            check_vocabulary_item(kind, item, item["files"], item["outcome"], w)
    return card


def build_frames(engine, common):
    max_states = common["maxStates"]
    runner.prepare(PROTOTYPE)
    frames = []
    samples_by_key = {}
    for fid in FRAME_ORDER:
        card_path = os.path.join(FRAMES, fid, "card.json")
        card = read_json(card_path)
        if card.get("id") != fid:
            raise BuildError(f"{rel(card_path)}: id 가 폴더 이름과 다릅니다")
        card.pop("_about", None)
        if card.get("kind") == "vocabulary":
            frames.append(build_vocabulary_frame(engine, card, card_path, max_states))
            continue
        samples = []
        for sample in card["samples"]:
            where = f"{rel(card_path)} 의 견본 {sample['id']}"
            names, files = load_sample(sample, where)
            argvs = [argv_for("check", names, max_states), argv_for("questions", names, max_states)]
            cli = cli_run(engine, files, argvs)
            if cli[0]["exit"] != 0:
                raise BuildError(f"{where}: check 가 상태 상한 {max_states} 에서 통과하지 못합니다 (종료 {cli[0]['exit']}).")
            inproc, _ = runner.run_job(files, argvs)
            count = runner.run_job(files, argvs[:1], feature_for_count=names["feature"], world=names["world"])[1]
            for a, b in zip(cli, inproc):
                if (a["exit"], a["stdout"], a["stderr"]) != (b["exit"], b["stdout"], b["stderr"]) or b["crash"]:
                    raise BuildError(f"{where}: 격리 실행 층의 출력이 CLI 와 다릅니다 ({' '.join(a['argv'])}).")
            if count is None:
                raise BuildError(f"{where}: 변이 수를 셀 수 없습니다.")
            samples.append({
                "id": sample["id"], "title": sample["title"], "source": sample["dir"], "names": names,
                "files": files, "mutants": count,
                "expected": {"check": cli[0], "questions": cli[1]},
            })
            samples_by_key[(fid, sample["id"])] = (names, files)
        card["samples"] = samples
        for item in card.get("cannot", []):
            where = f"{rel(card_path)} 의 쓸 수 없는 것 {item['id']}"
            names, files = samples_by_key[(fid, item["sample"])]
            item["outcome"] = run_case(files, names, item["edits"], max_states, where)
            if item["outcome"]["exit"] == 0:
                raise BuildError(f"{where}: 이 입력이 check 를 통과합니다. 카드가 틀렸습니다.")
        for item in card.get("pitfalls", []):
            case = item.get("case")
            if case:
                where = f"{rel(card_path)} 의 함정 {item['id']}"
                names, files = samples_by_key[(fid, case["sample"])]
                item["outcome"] = run_case(files, names, case["edits"], max_states, where)
        frames.append(card)
    for item in common.get("pitfalls", []):
        case = item.get("case")
        if case:
            where = f"frames/common.json 의 함정 {item['id']}"
            names, files = samples_by_key[(case["frame"], case["sample"])]
            item["outcome"] = run_case(files, names, case["edits"], max_states, where)
    return frames


# ───────────────────────── 자체 검사의 대조 자료 ─────────────────────────


def fidelity_cases(engine, frames, max_states):
    """들인 파일의 바이트가 CLI 와 같은 결과를 내는지 자체 검사가 견줄 자료.

    작업실은 줄 끝을 LF 로 바꾸고 BOM 은 남긴다. 같은 바이트의 파일을 CLI 로 돌린 출력을 찍어 둔다.
    """
    order = frames[0]
    sample = order["samples"][0]
    names = sample["names"]
    base = {names[r]: sample["files"][names[r]] for r in ROLES}
    cases = [
        ("crlf-vocab", "어휘의 줄 끝이 CRLF", {names["vocab"]: base[names["vocab"]].replace("\n", "\r\n")}),
        ("bom-world", "범위의 맨 앞에 BOM", {names["world"]: "\ufeff" + base[names["world"]]}),
        ("bom-vocab", "어휘의 맨 앞에 BOM", {names["vocab"]: "\ufeff" + base[names["vocab"]]}),
    ]
    out = []
    for cid, title, change in cases:
        files = dict(base, **change)
        argv = argv_for("check", names, max_states)
        r = cli_run(engine, files, [argv])[0]
        out.append({"id": cid, "title": title, "frame": order["id"], "sample": sample["id"],
                    "files": {r_: {"name": names[r_], "text": files[names[r_]]} for r_ in ROLES},
                    "expected": r})
    return out


def question_watch(frames):
    """자체 검사의 질문 뽑기 감시 항목이 쓰는 입력과 배수. 고침이 견본에 정확히 한 번 들어맞는지 여기서 본다."""
    w = QUESTION_WATCH
    frame = next((f for f in frames if f["id"] == w["frame"]), None)
    sample = frame and next((s for s in frame["samples"] if s["id"] == w["sample"]), None)
    if sample is None:
        raise BuildError(f"질문 뽑기의 감시: 견본이 없습니다: {w['frame']} / {w['sample']}")
    apply_edits(sample["files"], sample["names"], w["edits"], "질문 뽑기의 감시")
    return dict(w)


# ───────────────────────── 책: 장 (3단계) ─────────────────────────
#
# 원고(guide-human.md)의 장을 site/chNN.html 로 찍는다. 원고를 읽는 것은 markdown.py 이고, 조판 지시서
# manuscript/imposition.json 이 어느 블록 뒤에 어느 도판을 붙일지 정한다(설계 8.2절). 3단계의 첫 단위
# (PG-05a)는 5장 하나를 찍고, 도판에는 진술의 원문만 싣는다. 원문의 범위(절의 줄)는 검사기의 파서가 읽은
# 절 머리의 줄 번호에서 얻는다. playground 는 원문을 따로 읽지 않는다(설계 3.3절, 8.3절).

IMPOSITION = os.path.join(PLAYGROUND, "manuscript", "imposition.json")
ANCHORS = ("paragraph_starts_with", "fence_starts_with", "list_starts_with")   # 붙일 자리를 찾는 꼴. 블록의 원고 글이 이것으로 시작한다
ANCHOR_KIND = {"paragraph_starts_with": "paragraph", "fence_starts_with": "fence", "list_starts_with": "list"}   # 목록은 첫 항목의 글


def need_keys(obj, allowed, required, where):
    if not isinstance(obj, dict):
        raise BuildError(f"{where}: 사전이어야 합니다.")
    extra = sorted(set(obj) - set(allowed))
    if extra:
        raise BuildError(f"{where}: 모르는 열쇠입니다: {', '.join(extra)}")
    missing = [k for k in required if k not in obj]
    if missing:
        raise BuildError(f"{where}: 열쇠가 빠졌습니다: {', '.join(missing)}")


def part_lines(show, where):
    """도판이 보일 진술의 원문 한 토막. (파일의 저장소 경로, 첫 줄 번호, 줄 목록, 진술, 함께 읽는 파일) 을 돌려준다.

    함께 읽는 파일은 검사기가 그 진술과 함께 읽은 어휘와 범위의 경로다. 도판의 check 를 돌릴 때 같은 폴더에 둔다.

    절의 범위는 검사기의 파서가 읽은 절 머리의 줄(feat.section_lines)로 정한다. 그 절의 머리줄부터 다음 절의
    머리줄 앞까지이고, 끝의 빈 줄은 뺀다.
    """
    need_keys(show, ("dir", "file", "part"), ("dir", "file", "part"), where)
    path = os.path.join(REPO, *show["dir"].split("/"), show["file"])
    if not os.path.isfile(path):
        raise BuildError(f"{where}: 진술 파일이 없습니다: {show['dir']}/{show['file']}")
    runner.prepare(PROTOTYPE)
    import goethe
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            vocab, feat, world = goethe.load(path)
    except Exception as e:  # noqa: BLE001
        raise BuildError(f"{where}: 검사기가 {show['file']} 을(를) 읽지 못합니다 ({type(e).__name__}).")
    heads = getattr(feat, "section_lines", None)
    if not heads or show["part"] not in heads:
        raise BuildError(f"{where}: 검사기가 {show['file']} 에서 절 {show['part']} 을(를) 읽지 않았습니다.")
    start = heads[show["part"]]
    lines = read_text(path).split("\n")
    end = min([ln for ln in heads.values() if ln > start] + [len(lines) + 1]) - 1
    body = lines[start - 1:end]
    while body and body[-1].strip() == "":
        body.pop()
    return rel(path), start, body, feat, [vocab.path, world.path]


def run_plate(path, others, where):
    """도판의 진술을 check 로 돌린다. (argv, 결과, 교정지의 글) 을 돌려준다.

    작업실과 같은 격리 실행 층(runner.py)으로 돌리고, 같은 파일을 별도 프로세스의 CLI 로도 돌려 교정지의 글이
    글자까지 같은지 본다(결정 16). 인쇄 상태는 해석되는 진술이어야 하므로 종료 2, 3 이면 멈춘다."""
    files = {}
    for p in [path] + others:
        if os.path.dirname(os.path.abspath(p)) != os.path.dirname(os.path.abspath(path)):
            raise BuildError(f"{where}: 검사기가 다른 폴더의 파일을 함께 읽습니다: {rel(p)}")
        files[os.path.basename(p)] = read_text(p)
    argv = ["check", os.path.basename(path)]
    runs, _count = runner.run_job(files, [argv])
    got = runs[0]
    cli = cli_run(engine_tree(), files, [argv])[0]
    if got["exit"] not in (0, 1) or got["crash"]:
        raise BuildError(f"{where}: check 가 도판의 진술을 읽지 못합니다 (종료 코드 {got['exit']}).")
    if (got["stdout"], got["exit"]) != (cli["stdout"], cli["exit"]) or cli["stderr"]:
        raise BuildError(f"{where}: 격리 실행 층으로 찍은 교정지가 CLI 의 출력과 다릅니다.")
    return argv, got["result"], got["stdout"]


def source_cells(line):
    """원문의 lifecycle 행 한 줄의 칸. 주석(-- 뒤)을 지우고, 파이프 사이의 글을 양끝 공백을 지우고 공백을 하나로
    줄여 늘어놓는다. 파서가 주석을 지우는 규칙(-- 의 첫 자리부터 줄 끝까지)과 같다."""
    at = line.find("--")
    if at >= 0:
        line = line[:at]
    return [" ".join(c.split()) for c in line.rstrip().split("|")[1:-1]]


TABLE_ROW = re.compile(r'<tr id="[^"]*-r[^"]*" data-row="([^"]*)"[^>]*>(.*?)</tr>')
TABLE_CELL = re.compile(r"<t[hd][^>]*>(.*?)</t[hd]>")
MARGIN_LABEL = re.compile(r'<a class="mn"[^>]*>.*?</a>')


def printed_rows(table):
    """조판기가 찍은 표의 HTML 에서 행마다의 칸. {행 번호: [번호, in, 칸…]} 이다.

    in 은 그 행이 든 묶음 머리(<tbody data-in>)에서, 칸은 <th scope="row"> 와 <td> 의 글에서 읽는다. <br> 은
    쉼표 뒤의 줄바꿈이므로 공백 하나로 읽는다. 행의 마지막 칸 끝의 방주 라벨(a.mn)은 빼고 읽는다."""
    out = {}
    table = MARGIN_LABEL.sub("", table)   # 방주의 라벨(a.mn)은 칸의 낱말이 아니다
    for body in re.findall(r'<tbody data-in="([^"]*)">(.*?)</tbody>', table):
        state, inner = html.unescape(body[0]), body[1]
        for rid, cells in TABLE_ROW.findall(inner):
            texts = [html.unescape(re.sub(r"<[^>]+>", "", c.replace("<br>", " "))) for c in TABLE_CELL.findall(cells)]
            out[html.unescape(rid)] = texts[:1] + [state] + texts[1:]
    return out


def check_words(feat, lines, start, where, table=None):
    """조판된 표의 칸이 원문의 칸과 낱말까지 같은지 본다(설계 3.2절 조판 원칙 1). 다르면 멈춘다.

    table(조판기가 찍은 표의 HTML)을 주면 실제로 찍힌 칸을 견준다. 행이 빠졌거나 칸의 차례가 바뀌어도 잡는다.
    주지 않으면 조판기가 칸을 짓는 중간값(row_cells)을 견준다.

    reactions 표에는 in 칸과 next 칸이 없다. 검사기는 그 두 자리를 채워 읽으므로(goethe_lang/table.py 의 REST) 빼고
    견준다. 이 표는 조판하지 않고 코드 토막으로 싣는다(typeset.lifecycle_table). 그래서 table 을 주면 멈춘다."""
    reactions = getattr(feat, "table", None) == "reactions"
    if reactions and table is not None:
        raise BuildError(f"{where}: reactions 표는 조판하지 않습니다. 코드 토막으로 싣습니다.")
    printed = printed_rows(table) if table is not None else None
    if printed is not None and sorted(printed) != sorted(str(r["id"]) for r in feat.rows):
        raise BuildError(f"{where}: 조판된 표의 행이 진술의 행과 다릅니다: {sorted(printed)}")
    for r in feat.rows:
        src = source_cells(lines[r["line"] - start])
        if printed is not None:
            got = printed[str(r["id"])]
        else:
            cells = typeset.row_cells(r)
            got = [str(r["id"]), ", ".join(r["in"])] + typeset.cell_words(cells)
            if reactions:       # [번호, in, on, 끝] 이거나 [번호, in, on, when, next, does, emits]
                got = [g for k, g in enumerate(got) if k != 1 and (k != 4 or "end" in cells)]
        if src != got:
            raise BuildError(f"{where}: 조판된 {r['id']}행의 칸이 원문과 다릅니다: {got} / 원문 {src}")


class _LineText(html.parser.HTMLParser):
    """조판된 조각에서 data-line 을 단 요소마다의 글. 표(table)와 그 행(tr)의 data-line 은 보지 않는다(표의 칸은 check_words 가
    본다). 이름 풀이(data-vline)와 격자는 원문의 줄이 아니므로 들지 않는다."""
    VOID = {"br", "col", "img", "hr", "input", "meta", "link", "wbr", "source"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.texts, self.order, self.in_table, self.caption = [], {}, [], 0, None

    def handle_starttag(self, tag, attrs):
        if tag in self.VOID:
            return
        a = dict(attrs)
        if tag == "table":
            self.in_table += 1
        if tag == "caption" and self.in_table == 1 and self.caption is None:
            self.caption = ""
            self.stack.append((tag, "caption"))
            return
        n = int(a["data-line"]) if "data-line" in a and tag != "tr" and not self.in_table else None
        if n is not None:
            if n not in self.texts:
                self.texts[n] = ""
                self.order.append(n)
            else:
                self.texts[n] += " "   # 같은 줄의 다음 조각(내어 건 번호 뒤의 글)은 낱말이 따로다
        self.stack.append((tag, n))

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if tag == "table":
            self.in_table -= 1
        while self.stack:
            t, _n = self.stack.pop()
            if t == tag:
                break

    def handle_data(self, data):
        for _t, n in reversed(self.stack):
            if n == "caption":
                self.caption += data
                return
            if n is not None:
                self.texts[n] += data
                return


def words(s):
    return s.split()


def check_lines(fragment, lines, where, want=None):
    """조판된 조각(문장, 표 밖의 줄, 머리줄, requires 의 증거 표시)의 글이 원문의 줄과 낱말까지 같은지 본다(설계 3.2절 조판 원칙 1).

    조판기는 원문의 줄마다 data-line 을 단다. 줄마다 그 요소들의 글을 이어 붙인 낱말이, 그 원문 줄에서 주석을 지운 낱말과
    같아야 한다. 내어 건 문장 번호(span.sn)는 그 줄의 첫 낱말이다. want(줄 번호의 모음)를 주면 그 줄이 모두 조판에 있어야
    한다. 다르면 멈춘다. 돌려주는 것은 조판된 표의 캡션 글(없으면 None)이다."""
    p = _LineText()
    p.feed(fragment)
    p.close()
    for n in p.order:
        if not 1 <= n <= len(lines):
            raise BuildError(f"{where}: 조판된 글이 원문에 없는 {n}번째 줄을 가리킵니다.")
        src = words(typeset.strip_comment(lines[n - 1]))
        if words(p.texts[n]) != src:
            raise BuildError(f"{where}: 조판된 {n}번째 줄의 낱말이 원문과 다릅니다: {words(p.texts[n])} / 원문 {src}")
    if want is not None:
        lost = sorted(set(want) - set(p.order))
        if lost:
            raise BuildError(f"{where}: 원문의 줄이 조판에서 빠졌습니다: {', '.join(map(str, lost))}행")
    return p.caption


def comma_words(s):
    """캡션의 대조용 낱말. 캡션은 파서가 읽은 resting 목록을 ', ' 로 이어 짓으므로 쉼표 둘레의 띄어쓰기만 가리지 않는다."""
    return words(re.sub(r"\s*,\s*", ", ", s))


def check_feature_words(feat, lines, fragment, where):
    """기능 파일 전체의 조판(typeset.feature_html)이 원문의 낱말을 빠짐없이, 바꾸지 않고 싣는지 본다.

    lifecycle 의 머리줄은 표의 캡션과, 표의 행은 check_words 가 원문의 칸과 견준다. 표의 머리줄(| # | in | …)은 in 칸을 묶음
    머리로 올린 표의 머리행이 대신한다. 그 밖의 줄 가운데 주석을 지우고 글이 남는 줄은 모두 조판에 있어야 한다."""
    heads = getattr(feat, "section_lines", None) or {}
    skip = set()
    if "lifecycle" in heads:
        h, e = typeset.section_bounds(feat, lines, "lifecycle")
        skip = {h} | {n for n in range(h + 1, e + 1) if typeset.strip_comment(lines[n - 1]).strip().startswith("|")}
        req = typeset.lifecycle_requires_line(feat, lines)
        if feat.lifecycle_requires and req is None:
            raise BuildError(f"{where}: lifecycle 의 requires 줄을 찾지 못했습니다.")
        tables = re.findall(r'<table class="lc[ "].*?</table>', fragment, re.S)
        if len(tables) != 1:
            raise BuildError(f"{where}: 조판된 lifecycle 표가 하나가 아닙니다({len(tables)}개).")
        check_words(feat, lines[h - 1:e], h, where, tables[0])
    want = {n for n in range(1, len(lines) + 1) if typeset.strip_comment(lines[n - 1]).strip()} - skip
    cap = check_lines(fragment, lines, where, want)
    if "lifecycle" in heads and comma_words(cap or "") != comma_words(typeset.strip_comment(lines[heads["lifecycle"] - 1])):
        raise BuildError(f"{where}: 조판된 표의 캡션이 lifecycle 의 머리줄과 다릅니다: {cap!r}")


def glossary_of(vocab, where):
    """이름 풀이의 재료(typeset 의 glossary): 어휘의 정의마다 원문의 줄(press/lexicon.py 가 파서가 읽은 대로 뽑음)과 그 정의가
    부르는 이름(파서가 읽은 식에서). 어휘를 읽지 못하면 멈춘다."""
    try:
        lex = lexicon.extract(vocab.path)
    except lexicon.LexiconError as e:
        raise BuildError(f"{where}: 이름 풀이의 어휘 {rel(vocab.path)} 을(를) 읽지 못합니다: {e.what}")
    defs = {}
    for d in lex["defines"]:
        defs[d["name"]] = {"line": d["line"], "lines": d["lines"], "calls": typeset.calls_in(vocab.defines[d["name"]]["expr"])}
    return {"vocab": lex["name"], "defines": defs}


def feature_context(path, where, world=None):
    """진술 파일 하나의 조판 재료: (진술, 어휘가 정한 상태의 차례, 이름 풀이).

    조판에는 어휘와 진술만 쓰지만 검사기의 load 는 범위도 읽는다. world 를 주지 않으면 검사기의 기본(같은 폴더의 small.world)을
    먼저 보고, 읽지 못하면 같은 폴더의 다른 범위 파일을 차례로 본다(lend_book.goethe 는 library.world 와 함께 읽힌다)."""
    runner.prepare(PROTOTYPE)
    import goethe
    d = os.path.dirname(os.path.abspath(path))
    tries = [world] if world else [None] + sorted(os.path.join(d, n) for n in os.listdir(d)
                                                   if n.endswith(".world") and n != "small.world")
    err = None
    for w in tries:
        try:
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                vocab, feat, _world = goethe.load(path, w)
            return feat, list(getattr(vocab, "states", None) or []), glossary_of(vocab, where)
        except Exception as e:  # noqa: BLE001
            err = e
    raise BuildError(f"{where}: 검사기가 {os.path.basename(path)} 을(를) 읽지 못합니다 ({type(err).__name__}).")


# ───────────────────────── 살아 있는 도판 (3단계 PG-05c, 5단계 PG-07a) ─────────────────────────
#
# 도판마다 고칠 수 있는 자리와, 자체 검사가 브라우저의 워커로 다시 돌려 견줄 견본이다(설계 3.5절, 8.4절 selftest 의 (나)).
# 3단계는 도판 5-1 의 11행과 7행 지우기다(10절 3단계의 산출물. 7행은 연습 2의 행이다: guide-human.md 의 "사본에서 7행을 지우고").
# 견본의 expect 는 채점기(press/grade.py)의 조건이다. 빌드가 네이티브에서 참인지 보고, 자체 검사가 워커의 채점이 같은지 본다.
# same_as 를 적은 견본은 그 예시 파일을 CLI 로 돌린 출력과 교정지가 글자까지 같아야 한다(3단계 조건 3의 글). unread 를 적은
# 견본은 해석 오류(종료 2)여야 하고, 그때 표 대신 해석 오류의 자리가 지어져야 한다.
#
# 자리는 네 종류와 원문 입력이다(press/slots.py 의 머리 주석. 5단계 PG-07a). 여기에는 사람이 읽는 꼴로 적고, 빌드가 원문의
# 줄과 그 글을 찾아 slots.py 의 정의로 바꾼다(slot_specs).
#   {"kind": "row", "row": "11"}                                          id 는 row11. 진술의 그 행(파서가 읽은 줄)
#   {"id", "kind": "word", "file", "find", "old", "choices"}             find 는 그 파일에서 한 줄에만 있는 글, old 는 그 안에 한 번
#   {"id", "kind": "number", "file", "find", "old", "min", "max"}         같다. old 는 숫자열
#   {"id", "kind": "compose", "after_row", "label", "template", "fields", "raw"}   진술의 after_row 행 뒤에 한 줄을 짓는다
#   {"id", "kind": "text", "file", "find", "count", "multiline"}          find 가 있는 줄부터 count 줄을 독자가 쓴다
#
# 이 정의는 조판 지시서(manuscript/imposition.json)가 아니라 여기에 둔다. 조판 지시서는 PG-05a 의 파일이어서다. 연습의 자리는
# 5단계의 lesson.json(PG-07b)에 둔다. 그 단위가 이 꼴을 그대로 쓸지는 그 단위가 정한다.

def empty_cell(state, event):
    return {"run": 0, "path": "result.diagnostics", "some": {"code": "empty-cell", "params": {"state": state, "event": event}}}


def has_code(code_, path="result.diagnostics"):
    return {"run": 0, "path": path, "some": {"code": code_}}


LIVE = {
    "5-1": {
        "file": "place_order.goethe",   # 자리는 이 진술의 행이다. 조판 지시서가 다른 진술을 보이면 살아 있는 도판이 아니다
        "slots": [{"kind": "row", "row": "11"}, {"kind": "row", "row": "7"}],
        "samples": [
            {"id": "printed", "title": "자리를 고르지 않은 판", "slots": {},
             "expect": {"all": [{"run": 0, "path": "exit", "eq": 0}, {"run": 0, "path": "result.summary.result", "eq": "pass"}]}},
            {"id": "row11", "title": "11행을 지운 판", "slots": {"row11": {"deleted": True}},
             "same_as": "place_order_missing_row.goethe",
             "expect": {"all": [{"run": 0, "path": "exit", "eq": 1}, empty_cell("Cancelled", "PaymentApproved"),
                                {"run": 0, "path": "result.diagnostics", "some": {"code": "example-conflict"}},
                                {"run": 0, "path": "result.summary.errors", "eq": 4}]}},
            {"id": "row7", "title": "7행을 지운 판", "slots": {"row7": {"deleted": True}},
             "expect": {"all": [{"run": 0, "path": "exit", "eq": 1}, empty_cell("AwaitingPayment", "Submit"),
                                {"not": empty_cell("Cancelled", "PaymentApproved")}]}},
            {"id": "row11-row7", "title": "11행과 7행을 지운 판", "slots": {"row11": {"deleted": True}, "row7": {"deleted": True}},
             "expect": {"all": [{"run": 0, "path": "exit", "eq": 1}, empty_cell("Cancelled", "PaymentApproved"),
                                empty_cell("AwaitingPayment", "Submit")]}},
        ],
    },
}

# 자리의 견본(5단계 PG-07a): 네 종류와 원문 입력을 한 도판에 모은다. 책에 싣지 않는다(PG-06b 의 방주 견본과 같다). 빌드가
# 짓고 증명해 site/engine/selftest.json 의 specimens 에 싣고, 자체 검사(static/selftest.js, tools/selftest_browser.py)가 5장의
# 쪽에 넣어 브라우저에서 누르고 쳐 본다. 자리는 원고의 연습을 본떴다: 7행 지우기(연습 2), commerce.goethe 의 at least →
# more than(연습 3), small.world 의 재고 B 의 on_hand(연습 4), 11행 짓기(설계 6.2절의 연습 12), 범위 한 줄과 예시 E2 두 줄의
# 원문(연습 7, 8). 연습 자체가 아니다(연습의 자리와 증명은 PG-07b 이후의 lesson.json 이다).
# 지을 행의 서식은 칸을 맞추지 않은 짧은 꼴이다(자리 줄이 판면에 들게. 검사기는 칸의 빈칸을 보지 않는다). 새 꼴(grammar: 2)의
# 7칸 행이고, 고르는 칸은 when, next, emits 셋 그대로다. does 칸은 nothing 으로 둔다(C-37 사)
ROW11 = "  | 11 | Cancelled | PaymentApproved | {when} | {next} | nothing | {emits} |"
SLOT_SPECIMEN = {
    "id": "s-1",
    "file": "place_order.goethe",
    "after": "fig-5-1",   # 자체 검사가 5장의 이 도판 뒤에 넣는다
    "slots": [
        {"kind": "row", "row": "11"},
        {"kind": "row", "row": "7"},
        {"id": "word-bound", "kind": "word", "file": "commerce.goethe", "find": "available(stock: stock) at least line.quantity", "old": "at least",
         "choices": ["at least", "more than"]},
        {"id": "number-stock", "kind": "number", "file": "small.world", "find": "stock B: on_hand 1", "old": "1", "min": 0, "max": 3},
        {"id": "compose-row11", "kind": "compose", "after_row": "10", "label": "11행 짓기", "template": ROW11,
         "fields": [{"name": "when", "choices": ["any"]},
                    {"name": "next", "choices": ["Draft", "AwaitingPayment", "Paid", "Cancelled"]},
                    {"name": "emits", "choices": ["nothing", "RefundRequested()"]}], "raw": True},
        {"id": "text-world", "kind": "text", "file": "small.world", "find": "  stock A: on_hand 3", "count": 1, "multiline": False},
        {"id": "text-e2", "kind": "text", "file": "place_order.goethe", "find": "  E2  trace:", "count": 2, "multiline": True},
    ],
    "samples": [
        {"id": "printed", "title": "자리를 고르지 않은 판", "slots": {},
         "expect": {"all": [{"run": 0, "path": "exit", "eq": 0}, {"run": 0, "path": "result.summary.result", "eq": "pass"}]}},
        {"id": "row7", "title": "7행을 지운 판", "slots": {"row7": {"deleted": True}},
         "expect": {"all": [{"run": 0, "path": "exit", "eq": 1}, empty_cell("AwaitingPayment", "Submit")]}},
        {"id": "word", "title": "at least 를 more than 으로 바꾼 판", "slots": {"word-bound": {"choice": "more than"}},
         "expect": {"all": [{"run": 0, "path": "exit", "eq": 1}, has_code("example-conflict")]}},
        {"id": "number-2", "title": "재고 B 를 2개로 늘린 판", "slots": {"number-stock": {"value": 2}},
         "expect": {"all": [{"run": 0, "path": "exit", "eq": 0}, {"run": 0, "path": "result.summary.result", "eq": "pass"}]}},
        {"id": "number-0", "title": "재고 B 를 0개로 줄인 판", "slots": {"number-stock": {"value": 0}},
         "expect": {"all": [{"run": 0, "path": "exit", "eq": 1}, has_code("example-conflict")]}},
        {"id": "compose-twice", "title": "11행을 그대로 두고 11행을 하나 더 지은 판",
         "slots": {"compose-row11": {"fields": {"when": "any", "next": "Cancelled", "emits": "RefundRequested()"}}},
         # 겹친 행 번호는 goethe-lang 1단계의 사(PR #180 남은 질문 35, 결정 225)부터 읽을 때의 오류다(예전에는 주의, 종료 코드 1)
         "unread": True, "expect": {"all": [{"run": 0, "path": "exit", "eq": 2}, has_code("duplicate-row-id", "result.errors")]}},
        {"id": "compose", "title": "11행을 지우고 서식으로 다시 지은 판",
         "slots": {"row11": {"deleted": True}, "compose-row11": {"fields": {"when": "any", "next": "Cancelled", "emits": "RefundRequested()"}}},
         "expect": {"all": [{"run": 0, "path": "exit", "eq": 0}, {"run": 0, "path": "result.summary.result", "eq": "pass"}]}},
        {"id": "compose-raw", "title": "11행을 지우고 끝말을 틀리게 쓴 원문 한 줄로 지은 판",
         "slots": {"row11": {"deleted": True}, "compose-row11": {"raw": "  | 11 | Cancelled | PaymentApproved | ignore |"}},
         "unread": True, "expect": {"all": [{"run": 0, "path": "exit", "eq": 2}, has_code("unknown-ending", "result.errors")]}},
        {"id": "text-world", "title": "범위 한 줄을 반쯤 쓴 판", "slots": {"text-world": {"text": "  stock A: on_hand 3, max_per_line"}},
         "unread": True, "expect": {"all": [{"run": 0, "path": "exit", "eq": 2}, has_code("world-syntax", "result.errors")]}},
        {"id": "text-e2", "title": "예시 E2 의 기대를 바꿔 쓴 판",
         "slots": {"text-e2": {"text": "  E2  trace: Submit(o1), PaymentTimeout(o1), PaymentApproved(o1)\n"
                                         "      expect: (count of RefundRequested(o1)) equals 2"}},
         "expect": {"all": [{"run": 0, "path": "exit", "eq": 1}, has_code("example-conflict")]}},
    ],
}


def plate_max_states():
    """살아 있는 도판의 check 에 붙이는 상태 상한. 작업실과 같은 값이다(설계 4절 "취소와 상한")."""
    return read_json(os.path.join(FRAMES, "common.json"))["maxStates"]


def slot_line(text, find, name, where):
    """find 가 든 줄이 그 파일에 꼭 하나다. (줄 번호, 그 줄의 글)."""
    hits = [(k, t) for k, t in enumerate(text.split("\n"), 1) if find in t]
    if len(hits) != 1:
        raise BuildError(f"{where}: {name} 에 {find!r} 이(가) 든 줄이 {len(hits)}개입니다 (하나여야 합니다).")
    return hits[0]


SLOT_KEYS = {
    "row": ("kind", "row"),
    "word": ("id", "kind", "file", "find", "old", "choices"),
    "number": ("id", "kind", "file", "find", "old", "min", "max"),
    "compose": ("id", "kind", "after_row", "label", "template", "fields", "raw"),
    "text": ("id", "kind", "file", "find", "count", "multiline"),
}


def slot_specs(live, feat, files, name, where):
    """도판의 자리 정의(press/slots.py 의 꼴). live 는 LIVE 의 원소(없으면 자리 없음), files 는 진술과 함께 읽는 파일의 원문이다.

    행의 줄은 파서가 읽은 행(feat.rows 의 line)이고, 다른 자리의 줄은 find 가 든 줄이다. 그 줄의 원문을 함께 적는다.
    다 지은 정의를 slots.check_specs 로 본다(겹침, 후보, 자리의 글)."""
    if live is None or live["file"] != name:
        return []
    by_id = {str(r["id"]): r for r in feat.rows}
    lines = files[name].split("\n")

    def row_line(rid):
        r = by_id.get(rid)
        if r is None or r.get("line") is None:
            raise BuildError(f"{where}: 지울 수 있는 행 {rid} 이(가) 진술에 없습니다.")
        return r["line"]

    out = []
    for d in live["slots"]:
        kind = d.get("kind")
        if kind not in SLOT_KEYS or set(d) != set(SLOT_KEYS[kind]):
            raise BuildError(f"{where}: 자리의 꼴이 틀립니다(종류마다 {SLOT_KEYS}): {d!r}")
        if kind == "row":
            ln = row_line(d["row"])
            out.append({"id": f"row{d['row']}", "kind": "row", "file": name, "row": d["row"], "line": ln, "text": lines[ln - 1]})
            continue
        if kind == "compose":
            ln = row_line(d["after_row"])
            out.append({"id": d["id"], "kind": "compose", "file": name, "after": ln, "text": lines[ln - 1], "label": d["label"],
                        "template": d["template"], "fields": d["fields"], "raw": d["raw"]})
            continue
        if d["file"] not in files:
            raise BuildError(f"{where}: 자리 {d['id']} 의 파일 {d['file']} 이(가) 도판과 함께 읽히지 않습니다.")
        ln, text = slot_line(files[d["file"]], d["find"], d["file"], where)
        if kind == "text":
            ls = files[d["file"]].split("\n")[ln - 1:ln - 1 + d["count"]]
            out.append({"id": d["id"], "kind": "text", "file": d["file"], "line": ln, "lines": ls, "multiline": d["multiline"]})
            continue
        if d["find"].count(d["old"]) != 1:
            raise BuildError(f"{where}: 자리 {d['id']} 의 old {d['old']!r} 이(가) find 에 한 번 있어야 합니다.")
        spec = {"id": d["id"], "kind": kind, "file": d["file"], "line": ln, "text": text,
                "at": text.index(d["find"]) + d["find"].index(d["old"]), "old": d["old"]}
        spec.update({"choices": d["choices"]} if kind == "word" else {"min": d["min"], "max": d["max"]})
        out.append(spec)
    try:
        slots.check_specs(out)
    except slots.SlotError as e:
        raise BuildError(f"{where}: {e}")
    return out


def slot_marks(specs):
    """figure 의 data-slots 에 다는 자리. 행 지우기는 {id, row} 이고(3단계의 꼴 그대로. 종류를 적지 않은 자리는 행 지우기다),
    다른 자리는 정의 그대로다(static/book.js 가 자리 줄을 그리는 데 쓴다)."""
    return [{"id": s["id"], "row": s["row"]} if s["kind"] == "row" else s for s in specs]


def live_plate(plate, parts, samples, where):
    """살아 있는 도판의 확인과 견본(PG-05c). 견본마다 {id, title, slots, expect, expected} 의 목록을 돌려준다.

    워커가 쓰는 함수(slots.plate_job)를 네이티브에서 돌린다. 자리 없이 다시 지은 도판이 인쇄 상태(parts)와 바이트까지
    같아야 하고, 견본마다 채점기의 조건이 참이어야 하며, same_as 의 예시 파일을 CLI 로 돌린 출력과 교정지가 같아야 한다.
    unread 를 적은 견본은 표가 없고 해석 오류의 자리가 있어야 한다."""
    out = []
    parts = dict(parts, perror="")
    with tempfile.TemporaryDirectory(prefix="goethe-plate-") as root:
        again = slots.plate_job(plate, {}, root)
        if again["runs"][0]["stdout"] != plate["printed"] or again["html"] != parts:
            diff = [k for k in parts if again["html"].get(k) != parts[k]]
            raise BuildError(f"{where}: 워커가 쓰는 함수로 다시 지은 도판이 인쇄 상태와 다릅니다 ({', '.join(diff) or '교정지의 글'}).")
        for sm in samples:
            sw = f"{where} 의 견본 {sm['id']}"
            try:
                j = slots.plate_job(plate, sm["slots"], root, sm["expect"])
            except (slots.SlotError, grade.GradeError) as e:
                raise BuildError(f"{sw}: {e}")
            run = j["runs"][0]
            if sm.get("unread"):
                if run["crash"] or run["exit"] != 2 or j["html"]["table"] is not None or not j["html"]["perror"]:
                    raise BuildError(f"{sw}: 해석 오류의 견본인데 check 가 진술을 읽었거나 해석 오류의 자리가 없습니다 (종료 코드 {run['exit']}).")
            elif run["crash"] or run["exit"] not in (0, 1) or j["html"]["table"] is None:
                raise BuildError(f"{sw}: check 가 자리를 적용한 진술을 읽지 못합니다 (종료 코드 {run['exit']}).")
            if j["grade"] is not True:
                raise BuildError(f"{sw}: 채점기의 조건이 참이 아닙니다: {json.dumps(sm['expect'], ensure_ascii=False)}")
            if sm.get("same_as"):
                files = {n: t for n, t in plate["files"].items() if n != plate["feature"]}
                files[sm["same_as"]] = read_text(os.path.join(PROTOTYPE, sm["same_as"]))
                cli = cli_run(engine_tree(), files, [["check", sm["same_as"]] + plate["argv"][2:]])[0]
                # 주의의 줄은 진술의 파일 이름을 적는다. 두 글은 이름만 다른 파일이므로 이름을 맞춰 견준다
                said = cli["stdout"].replace(sm["same_as"], plate["feature"])
                if (said, cli["exit"]) != (run["stdout"], run["exit"]) or cli["stderr"]:
                    raise BuildError(f"{sw}: 자리를 적용한 교정지가 {sm['same_as']} 의 CLI 출력과 다릅니다.")
            out.append(dict(sm, expected={"exit": run["exit"], "stdout": run["stdout"], "html": j["html"],
                                          "struck": j["struck"], "grade": j["grade"]}))
    return out


FIGURE_KEYS = ("id", "after", "show", "run")
COMMANDS = ("check", "test", "questions", "diff", "monitor", "audit")


def figure_parts(part, where):
    """조판 지시서의 show.part: 'lifecycle' 하나, 표 밖의 절 하나나 그 목록, 또는 없음(None). 절의 튜플을 돌려준다."""
    if part is None:
        return ()
    secs = [part] if isinstance(part, str) else part
    if not isinstance(secs, list) or not secs or any(not isinstance(x, str) for x in secs):
        raise BuildError(f"{where}: part 는 절 이름 하나나 그 목록입니다: {part!r}")
    if secs == ["lifecycle"]:
        return ("lifecycle",)
    bad = [x for x in secs if x not in typeset.STATEMENT_SECTIONS]
    if bad or len(set(secs)) != len(secs):
        raise BuildError(f"{where}: 조판기는 lifecycle 절 하나나 표 밖의 절({', '.join(typeset.STATEMENT_SECTIONS)})을 "
                         f"조판합니다: {part!r}")
    return tuple(secs)


def check_part_order(feat, parts, where):
    """여러 절을 보이는 도판은 원문에서 이어진 절들을 원문의 차례로 적는다. 사이에 보이지 않는 절이 끼면 캡션의 줄 범위가
    보이지 않는 절까지 덮으므로 멈춘다."""
    heads = sorted((ln, sec) for sec, ln in (getattr(feat, "section_lines", None) or {}).items())
    names = [sec for _ln, sec in heads]
    if any(p not in names for p in parts):
        return   # 진술에 없는 절은 part_lines 가 멈춘다
    k = names.index(parts[0])
    if tuple(names[k:k + len(parts)]) != tuple(parts):
        raise BuildError(f"{where}: 여러 절은 원문에서 이어진 차례로 적습니다(원문의 절: {', '.join(names)}): {list(parts)}")


_FIGURE_RUNS = {}


def figure_runs(files, argvs, where):
    """도판의 명령들을 한 폴더에서 차례로 돌린다(장부를 함께 쓴다). 격리 실행 층(runner.py)의 결과와 별도 프로세스의 CLI 의
    출력이 명령마다 글자까지 같아야 한다(결정 16). 명령마다 종료 코드가 0 이나 1 이어야 한다. 같은 파일과 명령이면 한 번만 돈다."""
    key = sha256(dump_json({"files": {k: sha256(v.encode("utf-8")) for k, v in sorted(files.items())}, "argvs": argvs,
                            "tree": {k: sha256(v) for k, v in engine_tree().items()}}))
    if key not in _FIGURE_RUNS:
        runs, _count = runner.run_job(files, argvs)
        clis = cli_run(engine_tree(), files, argvs)
        for got, cli in zip(runs, clis):
            cmd = " ".join(got["argv"])
            if got["exit"] not in (0, 1) or got["crash"]:
                raise BuildError(f"{where}: {cmd} 가 도판의 진술을 읽지 못합니다 (종료 코드 {got['exit']}).")
            if (got["stdout"], got["exit"]) != (cli["stdout"], cli["exit"]) or cli["stderr"]:
                raise BuildError(f"{where}: 격리 실행 층으로 찍은 {cmd} 의 교정지가 CLI 의 출력과 다릅니다.")
        _FIGURE_RUNS[key] = runs
    return _FIGURE_RUNS[key]


def figure_commands(fig, where):
    """도판의 명령들(argv 의 목록). run 을 적지 않으면 check <show.file> 하나다. 마지막 명령의 결과가 도판의 결과다."""
    run = fig.get("run")
    if run is None:
        return [["check", fig["show"]["file"]]]
    if not isinstance(run, list) or not run or any(not isinstance(c, str) or not c.strip() for c in run):
        raise BuildError(f"{where}: run 은 명령 글의 비지 않은 목록입니다(예: \"test place_order.goethe --impl order_service.py\").")
    argvs = [c.split() for c in run]
    for a in argvs:
        if a[0] not in COMMANDS:
            raise BuildError(f"{where}: 모르는 명령입니다: {a[0]} (명령: {', '.join(COMMANDS)})")
    return argvs


def assemble_figure(fid, caption, feat, lines, start, end, parts, argvs, runs, where, show_file, live_attrs="", blocks=True,
                    glossary=None, states=None, legend=None, prior=False):
    """도판 하나의 인쇄 상태를 짓는다. (HTML, 인쇄 상태의 조각 {table, verdict, outside, proof}) 을 돌려준다.

    차례는 설계 3.1절의 와이어프레임이다: 캡션, 조판자 주, 조판된 표나 문장, 원문 보기, 명령마다의 결과(용례 목록, 예시, 판별
    질문, 의미 diff, 감사 표와 신뢰 목록), 판정 줄, 이 도판 밖, 교정지. 결과는 마지막 명령의 것이다.

    살아 있는 도판은 blocks 를 끈다. 독자가 자리를 고치면 워커가 표와 판정 줄과 이 도판 밖과 교정지만 다시 짓기 때문이다
    (press/slots.py 의 plate_parts). 그 밖의 결과를 실으면 고친 뒤에도 인쇄 상태의 글이 남는다.

    glossary(이름 풀이)와 states(격자의 상태)는 살아 있지 않은 도판에만 준다(PG-06c). 워커가 다시 짓는 표에는 이름 풀이가
    없고, 격자는 워커가 다시 짓지 않으므로 고친 뒤에 인쇄 상태의 격자가 남기 때문이다. states 를 주면 lifecycle 도판의 표
    뒤에 접어 둔 격자를 둔다.

    prior 가 참이면(명령이 둘인 연습의 도판. PG-18) 앞서 돈 명령마다의 교정지(typeset.prior_sheets)를 도판의 교정지 뒤에 싣고
    인쇄 상태의 조각에 prior 로 더한다. 그 명령의 출력에만 나오는 검사기의 문구(check 의 "충돌", "공허함", "통과")가 독자에게
    보이게 하려는 것이다."""
    result, text = runs[-1]["result"], runs[-1]["stdout"]
    body = lines[start - 1:end] if parts else []
    out = [caption]
    comments = sum(1 for t in body if "--" in t)
    if comments:
        out.append(f'<p class="tnote"><span class="lab">조판자 주</span> 주석 {comments}줄은 원문 보기에 있습니다.</p>')
    table = None
    if parts == ("lifecycle",):
        table = typeset.lifecycle_table(feat, result, text, fid, glossary)
        check_words(feat, body, start, where, table)
        spans = "".join(f'<span class="l" data-line="{start + k}">{html_escape(t)}\n</span>' for k, t in enumerate(body))
        out += [f'<div class="scroll lcwrap">{table}</div>',
                typeset.grid_html(feat, states, fid, result) if states is not None else "",
                f'<details class="srcview"><summary>원문</summary><div class="scroll">'
                f'<pre class="src" id="{fid}-src" lang="en" translate="no">{spans}</pre></div></details>']
    elif parts:
        audit = result if result.get("command") == "audit" else None
        stmts = typeset.statements_html(feat, lines, result, text, fid, parts, audit, glossary=glossary)
        check_lines(stmts, lines, where)
        # 문장은 조판 화면이 기본이고 원문은 전환이다(설계 3.3절). 주석과 원문의 줄은 원문 보기에 있다
        spans = "".join(f'<span class="l" data-line="{start + k}">{html_escape(t)}\n</span>' for k, t in enumerate(body))
        out += [stmts, f'<details class="srcview"><summary>원문</summary><div class="scroll">'
                       f'<pre class="src" id="{fid}-src" lang="en" translate="no">{spans}</pre></div></details>']
    if blocks:
        out.append(typeset.result_blocks(result, text, fid, linked=parts == ("lifecycle",)))
    printed = {"table": table, "verdict": typeset.verdict_line(result, text, fid),
               "outside": typeset.outside_line(result, text, fid, parts) if parts else "",
               "proof": typeset.proof_sheet(text, fid)}
    if prior:
        printed["prior"] = typeset.prior_sheets([(r["argv"], r["stdout"]) for r in runs[:-1]], fid, None, legend)
    out += [printed["verdict"], printed["outside"],
            f'<div class="proof">{proof_head(argvs, legend)}{printed["proof"]}{printed.get("prior", "")}</div>']
    html_ = (f'<figure class="plate" id="{fid}" data-src="{html_escape(show_file)}'
             + (f':{start}-{end}' if parts else "") + f'"{live_attrs}>' + "".join(p for p in out if p) + "</figure>")
    return html_, printed


def proof_head(argvs, legend=None):
    """교정지의 머리: 마지막 명령(python3 goethe.py …), 앞서 돈 명령들, 범례 링크."""
    before = (" · 앞서 " + ", ".join(f'<code lang="en" translate="no">{html_escape(" ".join(a))}</code>' for a in argvs[:-1])
              if len(argvs) > 1 else "")
    return (f'<p class="ph">교정지 · <code lang="en" translate="no">{html_escape("python3 goethe.py " + " ".join(argvs[-1]))}</code>'
            f'{before}{legend_link(legend)}</p>')


def figure_html(fig, where, live=None, legend=None, live_def=None, caption=None):
    """도판 하나의 인쇄 상태. (HTML, 진술 파일의 저장소 경로, 그 파일의 sha256) 을 돌려준다.

    show 는 진술 파일과 보일 절(part)이다. part 가 lifecycle 이면 조판된 표(typeset.lifecycle_table)와 행 아래의 결과, 행의
    방주 라벨, 원문 보기다. 표 밖의 절이면 그 절의 문장(원문의 줄)과 문장 아래의 결과, 문장의 방주 라벨이다. 없으면 진술을
    싣지 않고 명령의 결과만 싣는다(판별 질문, 의미 diff). run 은 도판의 명령들이고(없으면 check 하나) 마지막 명령의 결과를
    싣는다(설계 3.4절 표의 자리: 6장 test 와 audit, 7장 questions, 8장 diff). 스크립트 없이 읽힌다. 원문 보기는 <details>
    라서 스크립트가 없어도 열린다. 교정지 pre 의 textContent 는 검사기의 출력과 같다.

    살아 있는 도판(LIVE 에 든 도판)이면 figure 에 data-plate 와 data-slots(고칠 수 있는 자리. slot_marks)를 단다. 단추와 자리
    줄은 static/book.js 가 붙이므로 스크립트가 꺼진 화면에는 아무것도 더해지지 않는다(설계 3.2절 "살아 있는 자리"). live 에
    목록을 주면 도판의 정의와 견본을 확인해 {plate, samples} 를 더한다(build 가 plates.json 과 selftest.json 에 싣는다).
    live_def 와 caption 은 책에 싣지 않는 자리의 견본(slot_specimen)이 LIVE 대신의 정의와 캡션을 주려고 받는다."""
    show = fig["show"]
    need_keys(show, ("dir", "file", "part"), ("dir", "file"), where)
    parts = figure_parts(show.get("part"), where)
    argvs = figure_commands(fig, where)
    fid = f"fig-{fig['id']}"
    name = html_escape(show["file"])
    path = os.path.join(REPO, *show["dir"].split("/"), show["file"])
    if not os.path.isfile(path):
        raise BuildError(f"{where}: 진술 파일이 없습니다: {show['dir']}/{show['file']}")
    src = rel(path)
    if parts:
        src, start, body, feat, others = part_lines(dict(show, part=parts[0]), where)
        check_part_order(feat, parts, where)
        lines = read_text(path).split("\n")
        end = start + len(body) - 1
        if len(parts) > 1:   # 여러 절이면 첫 절의 머리부터 마지막 절의 끝까지다
            last = part_lines(dict(show, part=parts[-1]), where)
            end = last[1] + len(last[2]) - 1
    else:
        feat, others, lines, start, end = None, [], [], 0, 0
    if fig.get("run") is None:
        if parts != ("lifecycle",):
            raise BuildError(f"{where}: 명령(run)을 적지 않은 도판은 lifecycle 절을 check 로 조판합니다: {show.get('part')!r}")
        argv, result, text = run_plate(path, others, where)
        runs = [{"argv": argv, "result": result, "stdout": text}]
    else:
        if show["dir"] != "goethe-lang/prototype":
            raise BuildError(f"{where}: 명령(run)이 있는 도판은 goethe-lang/prototype 의 예시로 돕니다: {show['dir']}")
        names = example_names()
        for a in argvs:
            missing = [x for x in a[1:] if "." in x and not x.startswith("-") and x not in names]
            if missing:
                raise BuildError(f"{where}: 명령 {' '.join(a)} 이(가) 예시에 없는 파일을 씁니다: {', '.join(missing)}")
            if show["file"] not in a:
                raise BuildError(f"{where}: 명령 {' '.join(a)} 이(가) 도판의 진술 {show['file']} 을(를) 읽지 않습니다.")
        files = {n: read_text(os.path.join(PROTOTYPE, n)) for n in names}
        runs = figure_runs(files, argvs, where)
    if parts:
        cap = (f'<figcaption>도판 {html_escape(fig["id"])} · <code lang="en" translate="no">{name}</code> {start}–{end}행'
               + (f' · <code lang="en" translate="no">{html_escape(" ".join(argvs[-1]))}</code>' if fig.get("run") is not None else "")
               + "</figcaption>")
    else:
        cap = (f'<figcaption>도판 {html_escape(fig["id"])} · <code lang="en" translate="no">'
               f'{html_escape(" ".join(argvs[-1]))}</code></figcaption>')
    if caption is not None:
        cap = caption
    live_def = LIVE.get(fig["id"]) if live_def is None else live_def
    specs = []
    if parts == ("lifecycle",) and live_def is not None:
        sources = {os.path.basename(p): read_text(p) for p in [path] + others}
        specs = slot_specs(live_def, feat, sources, show["file"], where)
    if specs and fig.get("run") is not None:
        raise BuildError(f"{where}: 살아 있는 도판은 check 하나로 돕니다(run 을 적지 않습니다).")
    live_attrs = ""
    if specs:
        marks = slot_marks(specs)
        live_attrs = (f' data-plate="{html_escape(fig["id"])}"'
                      f' data-slots="{html_escape(json.dumps(marks, ensure_ascii=False, separators=(",", ":")))}"')
    glossary = states = None
    if parts and not specs:
        _f, states, glossary = feature_context(path, where)
    html_, printed = assemble_figure(fid, cap, feat, lines, start, end, parts, argvs, runs, where, src, live_attrs,
                                     blocks=not specs, glossary=glossary, states=states, legend=legend)
    if specs and live is not None:
        files = {os.path.basename(p): read_text(p) for p in [path] + others}
        argv, text = argvs[-1], runs[-1]["stdout"]
        plate = {"id": fig["id"], "fig": fid, "part": "lifecycle", "feature": show["file"],
                 "argv": argv + ["--max-states", str(plate_max_states())], "files": files, "slots": specs, "printed": text}
        live.append({"plate": plate, "samples": live_plate(plate, printed, live_def["samples"], where)})
    return html_, src, sha256(read_bytes(path))


# 6장의 감사 열(설계 3.4절 표의 8. 10절 5단계 조건 3, PG-07c. cur 3절 레슨 11): 장부를 비운 데서 증거를 한 명령씩 쌓으며 감사를
# 다시 돌리고, 그 감사들을 열로 놓는다. 조판 지시서의 장마다 columns 가 적는다: {"id": "<장>-<번호>", "after": 붙일 자리,
# "show": {dir, file}, "steps": 증거를 쌓는 명령들(check, test, monitor), "audit": 감사 명령, "expect": 열마다 미달 건수}.
# 열 k 는 한 폴더(빈 장부)에서 steps 의 앞 k 개와 audit 을 차례로 돌린 것이다(figure_runs: 격리 실행 층과 별도 프로세스의 CLI 가
# 명령마다 글자까지 같아야 한다). 쌓는 명령은 모두 종료 0(증거를 기록함)이어야 하고, 열마다의 미달 건수가 expect 와 다르면
# 빌드가 멈춘다(조건 3의 13 → 5 → 2 → 0).
#
# 브라우저의 워커는 이 열을 돌리지 못한다. test --impl 은 구현을 별도 프로세스로 돌리고, audit 도 장부의 test 를 별도 프로세스로
# 다시 돌려 확인하는데(goethe_lang/evidence.py 의 _test_apart) Pyodide 에는 프로세스가 없다(PG-07b 에서 워커의 test --impl 이
# 종료 2 로 끝났다). 그래서 연습 6 과 같은 꼴로(PR #113 의 남은 질문 2, 프로젝트 세션이 권고안대로 정함) 빌드가 열마다의 결과
# (판정 줄, 교정지 머리, 교정지)를 plates.json 의 그 도판(column: true)의 stages 에 싣고, 책(static/book.js)은 워커에 묻지 않고
# 고른 열의 결과를 놓는다. 열 k(k ≥ 1)의 교정지는 열 k-1 의 교정지와 견줘 달라진 줄에 세로줄을 긋는다(설계 3.4절 4의 "직전 판").
# 인쇄 상태는 모든 열이 보이고 마지막 열의 판정 줄과 교정지(세로줄 없음)다.

COLUMN_KEYS = ("id", "after", "show", "steps", "audit", "expect")
COLUMN_STEPS = ("check", "test", "monitor")   # 장부에 증거를 쌓는 명령(guide-human.md 6장)
COLUMN_EMPTY = "빈 장부"                        # 첫 열(장부를 비운 데서의 감사)의 머리


def column_html(col, where, live=None, legend=None):
    """감사 열의 도판 하나. (HTML, 진술 파일의 저장소 경로, sha256) 을 돌려준다. live 에 목록을 주면 {plate, samples} 를 더한다
    (plate 는 plates.json 에 싣는 열의 정의, samples 는 열마다의 견본으로 selftest.json 에 실린다)."""
    need_keys(col, COLUMN_KEYS, COLUMN_KEYS, where)
    show = col["show"]
    need_keys(show, ("dir", "file"), ("dir", "file"), where)
    if show["dir"] != "goethe-lang/prototype":
        raise BuildError(f"{where}: 감사 열은 goethe-lang/prototype 의 예시로 돕니다: {show['dir']}")
    path = os.path.join(PROTOTYPE, show["file"])
    if not os.path.isfile(path):
        raise BuildError(f"{where}: 진술 파일이 없습니다: {show['dir']}/{show['file']}")
    names = example_names()
    if not isinstance(col["steps"], list) or not col["steps"] or any(not isinstance(c, str) or not c.strip() for c in col["steps"]):
        raise BuildError(f"{where}: steps 는 명령 글의 비지 않은 목록입니다.")
    steps = [c.split() for c in col["steps"]]
    audit = str(col["audit"]).split()
    for a in steps + [audit]:
        missing = [x for x in a[1:] if "." in x and not x.startswith("-") and x not in names]
        if missing:
            raise BuildError(f"{where}: 명령 {' '.join(a)} 이(가) 예시에 없는 파일을 씁니다: {', '.join(missing)}")
        if show["file"] not in a:
            raise BuildError(f"{where}: 명령 {' '.join(a)} 이(가) 도판의 진술 {show['file']} 을(를) 읽지 않습니다.")
    bad = [a[0] for a in steps if a[0] not in COLUMN_STEPS]
    if bad or audit[:1] != ["audit"]:
        raise BuildError(f"{where}: steps 는 증거를 쌓는 명령({', '.join(COLUMN_STEPS)})이고 audit 은 audit 명령입니다.")
    expect = col["expect"]
    if not isinstance(expect, list) or len(expect) != len(steps) + 1 or any(type(n) is not int for n in expect):
        raise BuildError(f"{where}: expect 는 열마다(빈 장부와 명령마다) 미달 건수입니다({len(steps) + 1}개).")
    files = {n: read_text(os.path.join(PROTOTYPE, n)) for n in names}
    fid = f"fig-{col['id']}"
    stages = []
    for k in range(len(steps) + 1):
        argvs = steps[:k] + [audit]
        runs = figure_runs(files, argvs, f"{where}의 열 {k + 1}")
        for r in runs[:-1]:
            if r["exit"] != 0:
                raise BuildError(f"{where}: {' '.join(r['argv'])} 가 증거를 기록하지 않았습니다 (종료 코드 {r['exit']}).")
        stages.append({"argvs": argvs, "runs": runs, "result": runs[-1]["result"], "text": runs[-1]["stdout"]})
    got = [s["result"].get("unmet") for s in stages]
    if got != expect:
        raise BuildError(f"{where}: 열마다의 미달 건수가 {got} 입니다 (조판 지시서의 expect: {expect}).")
    heads = [html_escape(COLUMN_EMPTY)] + [f'<code lang="en" translate="no">{html_escape(a[0])}</code>' for a in steps]
    table = typeset.audit_column_html(fid, heads, [s["result"] for s in stages], stages[-1]["text"])
    states = []
    for k, s in enumerate(stages):
        base = stages[k - 1]["text"] if k else None
        states.append({"stage": k, "argvs": s["argvs"], "exits": [r["exit"] for r in s["runs"]], "unmet": s["result"]["unmet"],
                       "stdout": s["text"],
                       "html": {"verdict": typeset.verdict_line(s["result"], s["text"], fid), "head": proof_head(s["argvs"], legend),
                                "proof": typeset.proof_sheet(s["text"], fid, base)}})
    last = stages[-1]
    cap = (f'<figcaption>도판 {html_escape(col["id"])} · <code lang="en" translate="no">{html_escape(show["file"])}</code>'
           f' · <code lang="en" translate="no">{html_escape(" ".join(audit))}</code></figcaption>')
    html_ = (f'<figure class="plate column" id="{fid}" data-column="{html_escape(col["id"])}" data-src="{html_escape(rel(path))}">'
             + cap + table + typeset.verdict_line(last["result"], last["text"], fid)
             + f'<div class="proof">{proof_head(last["argvs"], legend)}{typeset.proof_sheet(last["text"], fid)}</div></figure>')
    if live is not None:
        plate = {"id": col["id"], "fig": fid, "column": True, "feature": show["file"], "heads": [COLUMN_EMPTY] + [a[0] for a in steps],
                 "stages": [{"stage": st["stage"], "unmet": st["unmet"], "exits": st["exits"], "html": st["html"]} for st in states]}
        samples = [{"id": f"열 {st['stage'] + 1}", "title": f"열 {st['stage'] + 1}", "stage": st["stage"],
                    "expected": {"exits": st["exits"], "stdout": st["stdout"], "unmet": st["unmet"], "html": st["html"]}}
                   for st in states]
        live.append({"plate": plate, "samples": samples})
    return html_, rel(path), sha256(read_bytes(path))


# 7장의 문답 도판(설계 3.4절 표의 6, 6.5절. 10절 5단계 조건 4, PG-07d): 검사기의 questions 가 내는 질문 하나에 무게가 같은 답 단추
# 셋을 붙인 문항 둘이다. 조판 지시서의 장마다 qa 가 적는다: {"id": "<장>-<번호>", "after": 붙일 자리, "data": 문항의 데이터
# (manuscript/qa.json)}. 데이터의 글(lead, say, after)은 소유자가 승인한 새 글이다. 문항마다 pick(차례 n, 대상 target, 시나리오
# trace)이 고른 질문이 검사기의 결과에 그대로 있어야 하고, 답 단추의 이름과 물음(legend)은 교정지의 그 질문의 끝줄(어느 쪽이
# 의도입니까?   [현재 진술]   [변이]   [둘 다 아님])에서 읽어 데이터의 answers 와 같아야 한다. 둘째 문항의 변형 진술은 원본에 낱말
# 자리 하나를 건 것이고(edit. press/slots.py 의 apply, 자리를 원문에 적용하는 한 곳), 고친 판도 check 를 통과해야 한다.
#
# 답의 예시(example)는 그 두 줄을 examples 절의 끝 줄 뒤에 놓은 사본(같은 slots.apply 의 원문 입력 자리)이다. 빌드가 그 사본에서
# check(종료 expect.check)와, 통과하면 questions 를 다시 돌린다(figure_runs: 격리 실행 층과 별도 프로세스의 CLI 가 글자까지
# 같아야 한다). 통과한 판은 이미 답한 변이와 남은 질문의 수가 expect 와 같아야 하고 고른 질문이 이미 답한 변이로 옮겨 가야 하며,
# 실패하는 판은 그 예시가 충돌(expect.conflict)이어야 한다. 어긋나면 빌드가 멈춘다. 변형 진술의 문항에는 예시를 두지 않는다.
#
# 답한 뒤에 보일 것(글, 예시의 두 줄, 다시 돌린 결과의 판정 줄과 교정지)은 빌드가 모두 찍어 문항마다 <template> 에 둔다(힌트와 같은
# 꼴: 찍힌 쪽에 감춘 글과 죽은 단추가 없다). static/book.js 가 fieldset 과 legend 로 묶은 실제 <button> 셋을 붙이고, 누른 답의 것만
# 보인다. 워커와 엔진은 쓰지 않는다. 정답 표시는 없다. 답마다 첫 문장 "의뢰서 n번과 견주어 보십시오." 가 의뢰서의 문장
# (brief.html#brief-n, PG-06e)으로 가는 고리다.

QA_ENTRY_KEYS = ("id", "after", "data")
QA_KEYS = ("_about", "id", "show", "answers", "items")
QA_ITEM_KEYS = ("id", "lead", "edit", "pick", "answers")
QA_ANSWER_KEYS = ("brief", "say", "example", "expect", "after")
QA_BRIEF = "의뢰서 {n}번과 견주어 보십시오."
QA_EXAMPLE_ID = re.compile(r"^  (E\d+)  trace: ")


def qa_edit(files, name, edit, where):
    """둘째 문항의 변형 진술: 행 row 의 줄(find 가 든 줄)에서 old 를 new 로 바꾼 원문. 낱말 자리 하나로 slots.apply 에 건다."""
    need_keys(edit, ("row", "find", "old", "new"), ("row", "find", "old", "new"), f"{where} 의 edit")
    feat = lesson_feature(files, name, where)
    row = next((r for r in feat.rows if str(r["id"]) == str(edit["row"])), None)
    ln, text = slot_line(files[name], edit["find"], name, where)
    if row is None or row.get("line") != ln:
        raise BuildError(f"{where}: edit 의 find 가 든 줄({ln}행)이 lifecycle 의 행 {edit['row']} 이 아닙니다.")
    if edit["find"].count(edit["old"]) != 1 or edit["old"] == edit["new"]:
        raise BuildError(f"{where}: edit 의 old {edit['old']!r} 이(가) find 에 한 번 있고 new 와 달라야 합니다.")
    spec = {"id": "edit", "kind": "word", "file": name, "line": ln, "text": text,
            "at": text.index(edit["find"]) + edit["find"].index(edit["old"]), "old": edit["old"], "choices": [edit["old"], edit["new"]]}
    try:
        slots.check_specs([spec])
        return slots.apply(files, [spec], {"edit": {"choice": edit["new"]}}), ln
    except slots.SlotError as e:
        raise BuildError(f"{where}: {e}")


def qa_example(files, name, example, where):
    """예시 두 줄을 examples 절의 끝 줄 뒤에 놓은 원문과 새 예시의 id. 원문 입력 자리 하나로 slots.apply 에 건다."""
    if (not isinstance(example, list) or len(example) != 2 or not all(isinstance(t, str) and slots.one_line(t) and t.strip() for t in example)
            or not QA_EXAMPLE_ID.match(example[0]) or not example[1].startswith("      expect: ")):
        raise BuildError(f"{where}: example 은 예시 두 줄(\"  E<n>  trace: …\", \"      expect: …\")입니다.")
    eid = QA_EXAMPLE_ID.match(example[0]).group(1)
    feat = lesson_feature(files, name, where)
    if any(e["id"] == eid for e in feat.examples):
        raise BuildError(f"{where}: 예시 {eid} 이(가) 진술에 이미 있습니다.")
    heads = feat.section_lines
    if "examples" not in heads or max(heads.values()) != heads["examples"]:
        raise BuildError(f"{where}: examples 절이 진술의 마지막 절이어야 예시를 그 끝에 놓습니다.")
    lines = files[name].split("\n")
    ln = len(lines)
    while ln > heads["examples"] and not lines[ln - 1].strip():
        ln -= 1
    spec = {"id": "examples", "kind": "text", "file": name, "line": ln, "lines": [lines[ln - 1]], "multiline": True}
    try:
        slots.check_specs([spec])
        return slots.apply(files, [spec], {"examples": {"text": "\n".join([lines[ln - 1]] + example)}}), eid
    except slots.SlotError as e:
        raise BuildError(f"{where}: {e}")


def qa_ask(q, text, where):
    """교정지에서 고른 질문의 끝줄(물음과 답 단추)을 읽는다. (물음, [답의 이름])."""
    lines = typeset.proof_lines(text)
    k = typeset.find_line(lines, lambda ln: ln.startswith(f"  질문 {q['n']} / "))
    # 물음(…?)과 그 뒤의 [답] 둘 이상인 줄이다. 시나리오 줄도 [개체 내용]으로 끝나므로 물음표로 가른다
    ask = typeset.find_line(lines, lambda ln: ln.split("[")[0].strip().endswith("?") and len(re.findall(r"\[[^\]]+\]", ln)) >= 2,
                            (k or 0) + 1) if k is not None else None
    nxt = typeset.find_line(lines, lambda ln: ln.startswith("  질문 "), (k or 0) + 1) if k is not None else None
    if ask is None or (nxt is not None and ask > nxt):
        raise BuildError(f"{where}: 교정지에서 질문 {q['n']} 의 답 단추 줄을 찾지 못했습니다.")
    return lines[ask].split("[")[0].strip(), re.findall(r"\[([^\]]+)\]", lines[ask])


def qa_html(entry, where, briefs, dialogues=None, legend=None):
    """문답 도판 하나. (HTML, 출처 [(이름, 경로, 범위, sha256)]) 을 돌려준다. briefs 는 {의뢰서 문장의 id: 쪽 파일} 이다(새 글의 목록).
    dialogues 에 목록을 주면 문항마다의 견본(인쇄 상태의 판정 줄과 교정지, 답마다 보일 HTML)을 더한다(selftest.json 의 dialogues)."""
    need_keys(entry, QA_ENTRY_KEYS, QA_ENTRY_KEYS, where)
    path = os.path.join(REPO, *str(entry["data"]).split("/"))
    if not os.path.isfile(path):
        raise BuildError(f"{where}: 문항의 데이터가 없습니다: {entry['data']}")
    dw = rel(path)
    data = read_json(path)
    need_keys(data, QA_KEYS, ("id", "show", "answers", "items"), dw)
    if data["id"] != entry["id"]:
        raise BuildError(f"{dw}: 도판 번호 {data['id']!r} 이(가) 조판 지시서의 {entry['id']!r} 와 다릅니다.")
    show = data["show"]
    need_keys(show, ("dir", "file"), ("dir", "file"), f"{dw} 의 show")
    if show["dir"] != "goethe-lang/prototype":
        raise BuildError(f"{dw}: 문답 도판은 goethe-lang/prototype 의 예시로 돕니다: {show['dir']}")
    name = show["file"]
    names = example_names()
    if name not in names:
        raise BuildError(f"{dw}: 진술 파일이 예시에 없습니다: {name}")
    files = {n: read_text(os.path.join(PROTOTYPE, n)) for n in names}
    runner.prepare(PROTOTYPE)   # 이 도판만 따로 찍을 때도(시험) 격리 실행 층이 검사기를 읽게
    answers = data["answers"]
    if not isinstance(answers, list) or len(answers) != 3 or len(set(answers)) != 3:
        raise BuildError(f"{dw}: answers 는 답의 이름 셋입니다.")
    if not isinstance(data["items"], list) or not data["items"]:
        raise BuildError(f"{dw}: items 는 문항의 비지 않은 목록입니다.")
    fid = f"fig-{entry['id']}"
    out, samples, seen = [], [], set()
    for idx, it in enumerate(data["items"], 1):
        iw = f"{dw} 의 문항 {it.get('id') if isinstance(it, dict) else idx}"
        need_keys(it, QA_ITEM_KEYS, ("id", "pick", "answers"), iw)
        if it["id"] in seen:
            raise BuildError(f"{iw}: 문항의 id 가 겹칩니다.")
        seen.add(it["id"])
        ifid = fid if idx == 1 else f"{fid}-i{idx}"
        src, argvs = files, [["questions", name]]
        if "edit" in it:
            src, _ln = qa_edit(files, name, it["edit"], iw)
            argvs = [["check", name], ["questions", name]]
        runs = figure_runs(src, argvs, iw)
        if "edit" in it and runs[0]["exit"] != 0:
            raise BuildError(f"{iw}: 변형 진술이 check 를 통과하지 않습니다 (종료 코드 {runs[0]['exit']}).")
        res, text = runs[-1]["result"], runs[-1]["stdout"]
        if runs[-1]["exit"] != 0:
            raise BuildError(f"{iw}: questions 가 종료 {runs[-1]['exit']} 로 끝났습니다.")
        opened = res.get("open") or []
        pick = it["pick"]
        need_keys(pick, ("n", "target", "trace"), ("n", "target", "trace"), f"{iw} 의 pick")
        q = next((x for x in opened if x.get("n") == pick["n"]), None)
        if q is None or q.get("target") != pick["target"] or typeset.trace_text(q.get("trace") or []) != pick["trace"]:
            raise BuildError(f"{iw}: 검사기의 질문 {pick['n']} 이(가) pick 과 다릅니다"
                             f" ({q and q.get('target')!r}, {q and typeset.trace_text(q.get('trace') or [])!r}).")
        ask, got = qa_ask(q, text, iw)
        if got != answers:
            raise BuildError(f"{iw}: 교정지의 답 단추 {got} 이(가) answers {answers} 와 다릅니다.")
        if set(it["answers"]) != set(answers):
            raise BuildError(f"{iw}: 답마다(answers 의 이름 셋) 글이 있어야 합니다: {sorted(it['answers'])}")
        panes, shown = [], {}
        for j, an in enumerate(answers):
            a = it["answers"][an]
            aw = f"{iw} 의 [{an}]"
            need_keys(a, QA_ANSWER_KEYS, ("brief", "say"), aw)
            bid = f"brief-{a['brief']}"
            if type(a["brief"]) is not int or bid not in briefs:
                raise BuildError(f"{aw}: 의뢰서에 문장 {a['brief']!r} 이(가) 없습니다.")
            first = QA_BRIEF.format(n=a["brief"])
            if not isinstance(a["say"], str) or not a["say"].startswith(first):
                raise BuildError(f"{aw}: 답 뒤의 글은 {first!r} 로 시작합니다.")
            afid = f"{ifid}-a{j + 1}"
            body = [f'<p class="say"><a class="brief" href="{html_escape(briefs[bid])}#{bid}">{html_escape(first)}</a>'
                    f'{inline_html(a["say"][len(first):])}</p>']
            if ("example" in a) != ("expect" in a) or ("after" in a and "example" not in a):
                raise BuildError(f"{aw}: example 과 expect 는 함께 적고, after 는 예시가 있는 답에만 적습니다.")
            if "example" in a:
                if "edit" in it:
                    raise BuildError(f"{aw}: 변형 진술의 문항에는 예시를 두지 않습니다.")
                exp = a["expect"]
                need_keys(exp, ("check", "answered", "open", "conflict"), ("check",), f"{aw} 의 expect")
                efiles, eid = qa_example(src, name, a["example"], aw)
                ok = exp["check"] == 0
                need_keys(exp, ("check", "answered", "open", "conflict"), ("check",) + (("answered", "open") if ok else ("conflict",)), f"{aw} 의 expect")
                if not ok and "after" in a:
                    raise BuildError(f"{aw}: after 는 check 를 통과하는 예시(질문을 다시 뽑는 답)에만 적습니다.")
                eargv = [["check", name], ["questions", name]] if ok else [["check", name]]
                er = figure_runs(efiles, eargv, aw)
                if er[0]["exit"] != exp["check"]:
                    raise BuildError(f"{aw}: 예시를 놓은 판의 check 가 종료 {er[0]['exit']} 입니다 (expect: {exp['check']}).")
                eres, etext = er[-1]["result"], er[-1]["stdout"]
                body.append('<pre class="ex" lang="en" translate="no">' + html_escape("\n".join(a["example"])) + "</pre>")
                # 답의 자리는 알림 영역이 아니다. 알리는 것은 판정 줄(role="status")뿐이다(설계 3.8절)
                verdict = typeset.verdict_line(eres, etext, afid)
                if ok:
                    done = eres.get("answered") or []
                    if (len(done), len(eres.get("open") or [])) != (exp["answered"], exp["open"]):
                        raise BuildError(f"{aw}: 다시 뽑은 질문이 이미 답한 변이 {len(done)}개, 질문 {len(eres.get('open') or [])}개입니다"
                                         f" (expect: {exp['answered']}개, {exp['open']}개).")
                    if not any(x.get("target") == q["target"] and x.get("change") == q.get("change") and eid in (x.get("examples") or [])
                               for x in done):
                        raise BuildError(f"{aw}: 답한 질문이 예시 {eid} 로 이미 답한 변이에 옮겨 가지 않았습니다.")
                    two = typeset.answered_html(eres, etext, afid)
                    for want in (f"이미 답한 변이 {exp['answered']}개", f"사람이 답해야 하는 질문 {exp['open']}개"):
                        if not any(ln.startswith(want) and html_escape(ln) in two for ln in typeset.proof_lines(etext)):
                            raise BuildError(f"{aw}: 다시 뽑은 결과에 교정지의 줄 {want!r} 이(가) 실리지 않았습니다.")
                    body += [verdict, two]
                    if "after" in a:
                        body.append(f'<p class="say">{inline_html(a["after"])}</p>')
                    base = text
                else:
                    hit = [x["id"] for x in eres.get("examples") or [] if (x.get("diagnostic") or {}).get("label") == "충돌"]
                    if hit != [exp["conflict"]] or exp["conflict"] != eid:
                        raise BuildError(f"{aw}: 예시를 놓은 판의 충돌이 {hit} 입니다 (expect: {exp['conflict']}, 놓은 예시 {eid}).")
                    body += [verdict, typeset.examples_html(eres, etext, afid)]
                    base = None
                body.append(f'<div class="proof">{proof_head(eargv, legend)}{typeset.proof_sheet(etext, afid, base)}</div>')
            pane = f'<div class="ans" id="{afid}" data-answer="{html_escape(an)}">' + "".join(body) + "</div>"
            panes.append(pane)
            shown[an] = pane
        box = f'<div class="qa-ans" id="{ifid}-ans"><template>{"".join(panes)}</template></div>'
        qid = f"{ifid}-q{q['n']}"
        if idx == 1:
            qs = typeset.questions_html(res, text, ifid)
        else:
            qs = '<div class="qs">' + typeset.question_section(q, len(opened), typeset.proof_lines(text), ifid)[1] + "</div>"
        cut = qs.find(f'<section class="q" id="{qid}"')
        cut = qs.find("</section>", cut) + len("</section>") if cut >= 0 else -1
        if cut < len("</section>"):
            raise BuildError(f"{iw}: 질문 {q['n']} 의 지문을 찾지 못했습니다.")
        qs = qs[:cut] + box + qs[cut:]
        if "lead" in it and (not isinstance(it["lead"], str) or not it["lead"].strip()):
            raise BuildError(f"{iw}: lead 는 비지 않은 글입니다.")
        lead = f'<p class="lead">{inline_html(it["lead"])}</p>' if "lead" in it else ""
        verdict = typeset.verdict_line(res, text, ifid)
        head = proof_head(argvs, legend)
        attrs = (f' data-item="{html_escape(it["id"])}" data-q="{qid}" data-legend="{html_escape(ask)}"'
                 f' data-answers="{html_escape(json.dumps(answers, ensure_ascii=False, separators=(",", ":")))}"')
        out.append(f'<div class="qa-item" id="{ifid}-item"{attrs}>{lead}{qs}{verdict}'
                   f'<div class="proof">{head}{typeset.proof_sheet(text, ifid)}</div></div>')
        samples.append({"item": it["id"], "fig": ifid, "q": qid, "legend": ask, "answers": answers,
                        "printed": {"verdict": verdict, "head": head, "stdout": text}, "panes": shown})
    cap = (f'<figcaption>도판 {html_escape(entry["id"])} · <code lang="en" translate="no">'
           f'{html_escape("questions " + name)}</code></figcaption>')
    spath = os.path.join(PROTOTYPE, name)
    html_ = (f'<figure class="plate qa" id="{fid}" data-qa="{html_escape(entry["id"])}" data-src="{html_escape(rel(spath))}">'
             + cap + "".join(out) + "</figure>")
    if dialogues is not None:
        dialogues.append({"plate": entry["id"], "fig": fid, "items": samples})
    return html_, [(f"도판 {entry['id']}의 진술", rel(spath), "", sha256(read_bytes(spath))),
                   (f"도판 {entry['id']}의 문항", dw, "", sha256(read_bytes(path)))]


# 방주의 견본(4단계 조건 3): 2행의 조건을 틀리게 고쳐 한 행에 결과 넷이 몰리는 경우. 책에 싣지 않는다. 시험(test_press)이
# 결과의 자리를 스냅숏으로 보고, 브라우저 selftest(tools/selftest_browser.py)가 5장의 쪽에 넣어 방주 상자가 겹치지 않는지 잰다.
MARGIN_SPECIMEN = {
    "file": "place_order.goethe",
    "row": "2",
    "guard": ("all_lines_fit(order: order) equals no",
              "((count of RefundRequested(order)) at least 4) and ((count of PaymentRequested(order)) at least 5) and "
              "((count of RefundRequested(order)) at most 9)"),
}


def margin_specimen():
    """방주의 견본 도판의 HTML. 2행의 조건(when 칸)을 틀린 식으로 바꾼 place_order.goethe 를 check 로 돌려 조판한다.

    도판의 id 는 fig-m-1 이다. 살아 있는 도판이 아니다(data-plate 없음)."""
    return margin_specimen_parts()[0]


def margin_specimen_parts():
    """방주의 견본: (도판의 HTML, check 의 결과, 교정지의 글)."""
    sp = MARGIN_SPECIMEN
    where = "방주의 견본"
    runner.prepare(PROTOTYPE)
    import goethe
    text = read_text(os.path.join(PROTOTYPE, sp["file"]))
    lines = text.split("\n")
    with tempfile.TemporaryDirectory(prefix="goethe-specimen-") as d:
        for n in ("commerce.goethe", "small.world"):
            shutil.copy(os.path.join(PROTOTYPE, n), os.path.join(d, n))
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            _v, feat0, _w = goethe.load(os.path.join(PROTOTYPE, sp["file"]))
        row = next(r for r in feat0.rows if str(r["id"]) == sp["row"])
        old, new = sp["guard"]
        k = row["line"] - 1
        if lines[k].count(old + " ") != 1:
            raise BuildError(f"{where}: {sp['file']} 의 {sp['row']}행에 조건 {old!r} 이(가) 없습니다.")
        lines[k] = lines[k].replace(old + " ", new + " ")
        changed = "\n".join(lines)
        files = {"commerce.goethe": read_text(os.path.join(PROTOTYPE, "commerce.goethe")),
                 "small.world": read_text(os.path.join(PROTOTYPE, "small.world")), sp["file"]: changed}
        runs = figure_runs(files, [["check", sp["file"]]], where)
        with open(os.path.join(d, sp["file"]), "w", encoding="utf-8") as fh:
            fh.write(changed)
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            _v, feat, _w = goethe.load(os.path.join(d, sp["file"]))
    start = feat.section_lines["lifecycle"]
    heads = sorted(v for v in feat.section_lines.values() if v > start)
    end = (heads[0] if heads else len(lines) + 1) - 1
    while end > start and not lines[end - 1].strip():
        end -= 1
    cap = (f'<figcaption>방주의 견본 · <code lang="en" translate="no">{html_escape(sp["file"])}</code>의 {sp["row"]}행 조건을 '
           f'틀리게 고친 판</figcaption>')
    html_, _printed = assemble_figure("fig-m-1", cap, feat, lines, start, end, ("lifecycle",), [["check", sp["file"]]], runs,
                                      where, "margin-specimen")
    return html_, runs[-1]["result"], runs[-1]["stdout"]


def slot_specimen():
    """자리의 견본(SLOT_SPECIMEN): {plate, html, after, samples}. 도판의 id 는 fig-s-1 이고 책에 싣지 않는다.

    책의 살아 있는 도판과 같은 길(figure_html, live_plate)로 짓고 증명한다. 자체 검사가 html 을 5장의 after 도판 뒤에 넣고
    static/book.js 의 시험 입구(book.adopt)로 살려, 네 종류와 원문 입력을 브라우저에서 누르고 쳐 본다."""
    sp = SLOT_SPECIMEN
    fig = {"id": sp["id"], "show": {"dir": "goethe-lang/prototype", "file": sp["file"], "part": "lifecycle"}}
    cap = (f'<figcaption>자리의 견본 · <code lang="en" translate="no">{html_escape(sp["file"])}</code>의 lifecycle 과 '
           f'함께 읽는 파일의 자리</figcaption>')
    got = []
    html_, _src, _sha = figure_html(fig, "자리의 견본", got, live_def=sp, caption=cap)
    (g,) = got
    return {"plate": g["plate"], "html": html_, "after": sp["after"], "samples": g["samples"]}


def html_escape(s):
    return html.escape(s, quote=True)


def find_anchor(blocks, anchor, where):
    """붙일 자리의 블록 번호. 정확히 하나여야 한다."""
    need_keys(anchor, ANCHORS, (), where)
    if len(anchor) != 1:
        raise BuildError(f"{where}: 붙일 자리는 {', '.join(ANCHORS)} 가운데 하나만 적습니다.")
    (key, prefix), = anchor.items()
    if not isinstance(prefix, str) or not prefix:
        raise BuildError(f"{where}: {key} 의 값이 비었습니다.")
    hits = [k for k, b in enumerate(blocks) if b["kind"] == ANCHOR_KIND[key]
            and (b["items"][0]["text"] if b["kind"] == "list" else b["text"]).startswith(prefix)]
    if len(hits) != 1:
        raise BuildError(f"{where}: {key} {prefix!r} 에 맞는 블록이 원고에 {len(hits)}개입니다 (하나여야 합니다). "
                         "원고가 바뀌었으면 조판 지시서를 고쳐 주십시오.")
    return hits[0]


# ───────────────────────── 책 전체 (4단계, PG-06a) ─────────────────────────
#
# 원고 goethe-lang/docs/guide-human.md 전체를 press/markdown.py 의 book 으로 읽어 책의 쪽을 찍는다(설계 8.1절의 쪽 이름).
#   index.html            차례. 원고의 쪽 머리와 앞붙이(첫 장 앞의 문단), 책의 쪽 목록, 가제본의 다른 쪽
#   ch01.html … ch12.html  원고의 장. 조판 지시서가 도판을 붙인다(3단계의 5장과 같다)
#   answers.html          원고의 뒷붙이(연습 1의 답)
#   appendix-a.html       부록 가. 예시 전문: 조판 지시서가 적은 예시 파일을 글자 그대로
#   appendix-b.html       부록 나. 데모 9단계: run_demo.sh 의 명령을 네이티브 CLI 로 돌린 교정지
#   colophon.html         판권: 원고, 조판 지시서, 검사기, 조판기의 해시, Pyodide 의 판, 글꼴의 고지
# 쪽마다 면주와 앞뒤 쪽의 고리, 끝의 판(찍은 원본과 해시)이 있다. 쪽마다 book.js 를 싣는다: 면주의 읽기 설정은 모든 쪽에서,
# 살아 있는 도판의 자리는 그 도판이 있는 쪽(5장)에서만 붙는다(PG-06d). 스크립트가 없어도 책 전체가 읽힌다(4단계 조건 6).
# 원고의 코드 블록은 모두 조판 지시서에 그 블록이 인용하는 것(cites)과 함께 적혀 있어야 한다(4단계 조건 1). 인용을 실제
# 출력과 견주는 원고 인용 대조 보고(citation_report)는 빌드를 멈추지 않고 보고만 한다(설계 8.4절 press 의 "보고").

BOOK_TOP = ("_about", "book", "manuscript", "contents", "front", "chapters", "back", "appendices", "colophon", "notes")
BOOK_REQUIRED = ("book", "manuscript", "contents", "chapters", "back", "appendices", "colophon")   # front 는 없어도 된다
CITES = ("session", "excerpt", "commands", "output")   # output: 명령 없이 발췌한 출력(연습 8 의 질문 블록. PG-07e). run 의 출력에 있어야 한다
SOURCE_SUFFIX = (".goethe", ".world")   # 부록 가에 싣고 excerpt 로 견줄 수 있는 원문. 주석('--' 뒤)을 읽는 규칙이 같다
DEMO = os.path.join(PROTOTYPE, "run_demo.sh")


def manuscript_book(text, source):
    """원고 전체를 변환기의 book 으로 읽는다. 모르는 구문이면 BuildError 다."""
    try:
        return markdown.book(text)
    except markdown.MarkdownError as e:
        raise BuildError(f"{source}:{e.line}: {e.what}"
                         + (f" ({e.text[:60]!r})" if e.text else "") + ". 변환기(press/markdown.py)가 모르는 구문입니다.")


def code_tag(s):
    return f'<code lang="en" translate="no">{html_escape(s)}</code>'


def nested_fences(blocks, where):
    """목록 항목에 딸린 코드 블록이 있으면 멈춘다. 조판 지시서는 장의 맨 위 블록만 찾으므로, 딸린 코드 블록은 조건 1 과 인용
    대조를 빠져나간다(지금의 원고에는 없다)."""
    for b in blocks:
        if b["kind"] == "list":
            for it in b["items"]:
                for x in it["blocks"]:
                    if x["kind"] == "fence":
                        raise BuildError(f"{where}: 목록 항목에 딸린 코드 블록({x['line']}행)은 조판 지시서가 다루지 않습니다. "
                                         "코드 블록을 목록 밖에 두어 주십시오.")
                nested_fences(it["blocks"], where)


def fence_cites(blocks, fences, where):
    """장(또는 뒷붙이)의 코드 블록마다 조판 지시서의 항목. {블록 번호: 항목} 이다.

    원고의 코드 블록은 모두 정확히 한 항목에 맞아야 하고, 항목은 정확히 한 코드 블록에 맞아야 한다(4단계 조건 1)."""
    if not isinstance(fences, list):
        raise BuildError(f"{where}: fences 는 목록이어야 합니다.")
    nested_fences(blocks, where)
    out = {}
    for k, f in enumerate(fences):
        fw = f"{where}의 코드 블록 {k + 1}"
        need_keys(f, ("fence_starts_with", "cites", "of", "run"), ("fence_starts_with", "cites"), fw)
        if f["cites"] not in CITES:
            raise BuildError(f"{fw}: cites 는 {', '.join(CITES)} 가운데 하나입니다: {f['cites']}")
        if (f["cites"] == "excerpt") != ("of" in f):
            raise BuildError(f"{fw}: of(인용한 파일)는 excerpt 에만, excerpt 에는 꼭 적습니다.")
        if (f["cites"] == "output") != ("run" in f) or ("run" in f and (not isinstance(f["run"], str) or not f["run"].strip())):
            raise BuildError(f"{fw}: run(출력을 낸 명령)은 output 에만, output 에는 꼭 적습니다.")
        if "of" in f and not os.path.isfile(os.path.join(REPO, *str(f["of"]).split("/"))):
            raise BuildError(f"{fw}: 인용한 파일이 없습니다: {f['of']}")
        at = find_anchor(blocks, {"fence_starts_with": f["fence_starts_with"]}, fw)
        if at in out:
            raise BuildError(f"{fw}: 다른 항목과 같은 코드 블록에 맞습니다.")
        out[at] = f
    missing = [b["line"] for k, b in enumerate(blocks) if b["kind"] == "fence" and k not in out]
    if missing:
        raise BuildError(f"{where}: 원고의 코드 블록이 조판 지시서에 없습니다({', '.join(map(str, missing))}행). "
                         "fences 에 그 블록의 첫머리(fence_starts_with)와 인용하는 것(cites)을 적어 주십시오.")
    return out


# 읽기 설정(static/reading.js)이 고른 값을 첫 그림 전에 html 에 단다. reading.js 는 모듈이라 쪽을 읽은 뒤에 돌므로, 이것이 없으면
# 기기의 설정과 다른 지면을 고른 독자에게 쪽마다 기기의 지면이 잠깐 그려진다. 값과 저장 열쇠는 reading.js 의 READING 과 같다
# (test_press 의 PageStyleTest 가 견준다). 저장소가 막혀 있거나 값이 낯설면 아무것도 달지 않는다(그러면 기본값이다).
READING_BOOT = ('<script>try{var v=JSON.parse(localStorage.getItem("goethe-book:reading")||"{}")||{},'
                'r=document.documentElement;if(v.theme==="light"||v.theme==="dark")r.dataset.theme=v.theme;'
                'if(v.justify==="on")r.dataset.justify="on";if(v.spacing==="on")r.dataset.spacing="on"}catch(e){}</script>')


def book_page(book, head, article_id, data_src, body_html, colophon, comment, pager, article_class="wrap prose"):
    """책의 쪽 하나. 면주(책 이름 · 쪽 이름 / 차례 · 작업실 · 판), 본문, 앞뒤 쪽의 고리, 끝의 판이다(설계 3.1절, 3.2절).

    쪽마다 book.js 를 싣는다. 면주의 읽기 설정(차례 · 작업실 · 읽기 설정 · 판)은 그 스크립트가 들이는 reading.js 가 붙이므로 스크립트가
    꺼진 화면에는 없다(PG-06d). colophon 이 None 이면 끝의 판을 두지 않는다(판권 쪽)."""
    js = '\n<script type="module" src="static/book.js"></script>'
    foot = f'\n<footer class="colophon" id="colophon">\n{colophon}\n</footer>' if colophon is not None else ""
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<meta name="color-scheme" content="light dark">
<title>{html_escape(head)} · {html_escape(book)} · Goethe 가제본</title>
<!--
{comment}
-->
{READING_BOOT}
<link rel="icon" href="static/icon.svg" type="image/svg+xml">
<link rel="preload" href="fonts/GoetheMono-Regular.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="static/book.css">{js}
</head>
<body>
<header class="runhead">
  <div class="wrap full">
    <p class="l"><span class="book">{html_escape(book)} · </span><a class="ch" href="#{article_id}">{html_escape(head)}</a></p>
    <div class="r"><a href="./">차례</a> · <span class="ws"><a href="workshop.html">작업실</a> · </span><a href="#colophon">판</a></div>
  </div>
</header>
<main>
<article class="{article_class}" id="{article_id}" data-src="{html_escape(data_src)}">
{body_html}
{pager}{foot}
</article>
</main>
</body>
</html>
"""


# 원고 11장의 연습 머리: 문단의 굵은 첫 글이다("**연습 3. 경계 바꾸기.** …")
EXERCISE_HEAD = re.compile(r"\*\*연습 (\d+)\. ")


def exercise_id(chapter, number):
    return f"ex-{chapter}-{number}"


def exercise_head(html_, chapter, number):
    """연습의 첫 문단에 id 와 머리의 구실을 단다. 글은 원고 그대로이고, 꼴은 book.css 의 .ex 다. 화면 낭독기는 머리로 읽는다."""
    head = "<p><strong>"
    if not html_.startswith(head):
        raise BuildError(f"연습 {number}의 첫 문단이 굵은 글로 시작하지 않습니다: {html_[:60]!r}")
    return f'<p class="ex" id="{exercise_id(chapter, number)}"><strong role="heading" aria-level="2">' + html_[len(head):]


def exercise_nav(items):
    """연습이 있는 장의 머리 뒤에 두는 연습의 차례. 글은 책의 차례의 연습 목록과 같다."""
    rows = "".join(f'<li data-exercise="{n}"><a href="#{html_escape(i)}">연습 {n}. {html_escape(t)}</a></li>' for n, t, _f, i in items)
    return f'<nav class="toc ex-toc" id="toc" aria-label="이 쪽의 차례"><ol>{rows}</ol></nav>'


def pager_html(order, k):
    """앞 쪽과 다음 쪽의 고리(설계 3.1절 와이어프레임의 "← 4장 · 6장 →"). order 는 [(파일, 이름)] 이다."""
    links = []
    if k > 0:
        f, name = order[k - 1]
        links.append(f'<a class="prev" rel="prev" href="{html_escape(f)}"><span class="dir">앞 쪽</span> {html_escape(name)}</a>')
    if k + 1 < len(order):
        f, name = order[k + 1]
        links.append(f'<a class="next" rel="next" href="{html_escape(f)}"><span class="dir">다음 쪽</span> {html_escape(name)}</a>')
    return f'<nav class="pager" aria-label="앞뒤 쪽">{"".join(links)}</nav>'


def check_imposition(imp, where, parsed):
    """조판 지시서의 꼴이 원고와 맞는지 본다. 장과 뒷붙이는 원고의 차례 그대로 하나씩 적혀 있어야 한다."""
    need_keys(imp, BOOK_TOP, BOOK_REQUIRED, where)
    if imp["manuscript"] != rel(os.path.join(REPO, "goethe-lang", "docs", "guide-human.md")):
        raise BuildError(f"{where}: 원고는 goethe-lang/docs/guide-human.md 하나입니다: {imp['manuscript']}")
    nums = [c.get("chapter") if isinstance(c, dict) and type(c.get("chapter")) is int else None for c in imp["chapters"]]
    want = [c["number"] for c in parsed["chapters"]]
    if nums != want:
        raise BuildError(f"{where}: chapters 는 원고의 장을 차례대로 하나씩 적습니다(원고의 장 {want[0]}~{want[-1]}). 지금: {nums}")
    titles = [b.get("title") if isinstance(b, dict) else None for b in imp["back"]]
    if titles != [b["title"] for b in parsed["back"]]:
        raise BuildError(f"{where}: back 은 원고의 뒷붙이를 차례대로 적습니다: {[b['title'] for b in parsed['back']]}")
    files = []
    front = imp.get("front", [])
    if not isinstance(front, list):
        raise BuildError(f"{where}: front 는 목록이어야 합니다.")
    for k, w in enumerate(front):
        need_keys(w, WRITING_KEYS, ("file", "source"), f"{where} 의 front {k + 1}")
        files.append(w["file"])
    for c in imp["chapters"]:
        need_keys(c, ("chapter", "file", "before", "figures", "columns", "qa", "sheets", "lessons", "fences", "bridge"), ("chapter", "file"),
                  f"{where} 의 {c['chapter']}장")
        if type(c["chapter"]) is not int or c["file"] != f"ch{c['chapter']:02d}.html":
            raise BuildError(f"{where} 의 {c['chapter']}장: 파일 이름은 ch{{두 자리 장 번호}}.html 입니다: {c['file']}")
        before = c.get("before", [])
        if not isinstance(before, list):
            raise BuildError(f"{where} 의 {c['chapter']}장: before 는 목록이어야 합니다.")
        for k, w in enumerate(before):
            need_keys(w, WRITING_KEYS, ("file", "source"), f"{where} 의 {c['chapter']}장 앞의 새 글 {k + 1}")
            if "plates" in w:
                raise BuildError(f"{where} 의 {c['chapter']}장 앞의 새 글 {k + 1}: 서장 도판(plates)은 앞붙이(front)의 새 글에만 붙입니다.")
            files.append(w["file"])
        files.append(c["file"])
    for b in imp["back"]:
        need_keys(b, ("title", "file", "fences"), ("title", "file"), f"{where} 의 뒷붙이 {b['title']}")
        files.append(b["file"])
    need_keys(imp["contents"], ("file", "imprint", "stamp", "lede", "start", "others_title", "others_groups", "others"),
              ("file", "imprint", "stamp", "lede", "start", "others_title", "others_groups", "others"), f"{where} 의 contents")
    if imp["contents"]["file"] != "index.html":
        raise BuildError(f"{where} 의 contents: 차례는 index.html 입니다.")
    files.append(imp["contents"]["file"])
    for a in imp["appendices"]:
        need_keys(a, ("file", "label", "title", "sources", "demo"), ("file", "label", "title"), f"{where} 의 부록")
        if ("sources" in a) == ("demo" in a):
            raise BuildError(f"{where} 의 {a['label']}: sources(예시 전문)나 demo(데모) 가운데 하나를 적습니다.")
        files.append(a["file"])
    need_keys(imp["colophon"], ("file", "title"), ("file", "title"), f"{where} 의 colophon")
    files.append(imp["colophon"]["file"])
    for f in files:
        if not isinstance(f, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]*\.html", f) or f in PAGES or f in (
                "cheatsheet.html", GUIDE_PAGE, VOCAB_PAGE):
            raise BuildError(f"{where}: 쪽의 파일 이름이 맞지 않습니다: {f}")
    if len(set(files)) != len(files):
        raise BuildError(f"{where}: 같은 파일을 두 번 찍습니다.")


# ───────────────────────── 새 글과 도판 3-1 (4단계, PG-06e) ─────────────────────────
#
# 원고를 건드리지 않고 조판 지시서로 붙이는 새 글 둘(설계 6.5절. 문장은 사용자가 승인한다: 10절 4단계 조건 7).
#   이 책을 읽는 법   manuscript/reading.md. 앞붙이 한 쪽(front). 차례 다음, 1장 앞이다
#   의뢰서           manuscript/brief.md. 5장 앞의 별지(5장의 before). 4장과 5장 사이의 한 쪽이다
# 새 글은 변환기의 문서 한 벌(markdown.document 의 넓힌 구문)로 읽고, 첫 줄의 '# ' 가 쪽 이름이다. 문단과 목록만 받는다. lists 는
# 글의 목록마다(차례대로) 붙일 id 와, 항목마다 붙일 id 의 머리(items)다. 교정지 머리의 범례 링크(설계 3.4절 4)는 id 가 legend 인
# 목록을 가리키고, 의뢰서의 문장 번호(5단계의 문답 도판과 연습이 가리킨다)는 항목의 id 로 잡는다.
#
# 도판 3-1 은 3장의 "`place_order.goethe`를 열어 놓고 따라 읽습니다"(guide-human.md:32)에 붙이는 기능 전문의 별지다(설계 6.5절).
# 장의 sheets 가 적는다. 기능 파일 전체의 조판(typeset.feature_html. PG-06c)을 결과 없이 싣고, 절마다 원고의 표(asks 의 두 머리를 가진
# 표 하나)에서 그 절의 "읽으면서 물을 것"을 절 표제 바로 아래에 싣는다(lifecycle 은 표의 머리줄 아래). 원문은 그 아래 <details> 다.

WRITING_KEYS = ("file", "source", "lists", "plates")
WRITING_DIR = "goethe-playground/manuscript/"
SHEET_KEYS = ("id", "after", "show", "asks")
LEGEND_ID = "legend"
HTML_ID = re.compile(r"[a-z][a-z0-9-]*")


def writing_page(entry, where, plates=None):
    """새 글 한 쪽. (쪽 이름, 본문 HTML, 저장소 경로, 파일의 sha256, 글의 id 들) 을 돌려준다. 모르는 구문이나 문단과 목록 밖의
    블록이면 멈춘다. 낱말은 바꾸지 않는다(변환기가 HTML 의 꼴만 바꾼다). plates 를 주면 plates(블록 목록)이 돌려주는
    {블록 번호: [HTML]} 을 그 블록 뒤에 놓는다(서장 도판. PG-07f)."""
    src = entry["source"]
    tail = src[len(WRITING_DIR):] if isinstance(src, str) and src.startswith(WRITING_DIR) else ""
    path = os.path.join(REPO, *src.split("/")) if tail else ""
    if not tail or "/" in tail or not tail.endswith(".md") or not os.path.isfile(path):
        raise BuildError(f"{where}: 새 글은 {WRITING_DIR} 의 .md 파일 하나입니다: {src!r}")
    text = read_text(path)
    try:
        blocks = markdown.document(text, extended=True)
    except markdown.MarkdownError as e:
        raise BuildError(f"{src}:{e.line}: {e.what}" + (f" ({e.text[:60]!r})" if e.text else "")
                         + ". 변환기(press/markdown.py)가 모르는 구문입니다.")
    if not blocks or blocks[0]["kind"] != "title":
        raise BuildError(f"{src}:1: 새 글의 첫 줄은 '# <쪽 이름>' 입니다.")
    for b in blocks[1:]:
        if b["kind"] not in ("paragraph", "list") or any(it["blocks"] for it in b.get("items", [])):
            raise BuildError(f"{src}:{b['line']}: 새 글은 문단과 한 줄짜리 항목의 목록만 씁니다({b['kind']}).")
    lists = entry.get("lists", [])
    found = [b for b in blocks if b["kind"] == "list"]
    if not isinstance(lists, list) or len(lists) != len(found):
        raise BuildError(f"{where}: lists 는 글의 목록마다 하나씩 적습니다(글의 목록 {len(found)}개).")
    ids, parts, k = [], [], 0
    after = plates(blocks) if plates is not None else {}
    for at, b in enumerate(blocks):
        h = markdown.render(b)
        if b["kind"] == "list":
            spec = lists[k]
            k += 1
            lw = f"{where} 의 lists {k}"
            need_keys(spec, ("id", "items"), ("id",), lw)
            if not isinstance(spec["id"], str) or not HTML_ID.fullmatch(spec["id"]):
                raise BuildError(f"{lw}: id 는 소문자로 시작하는 영문 소문자, 숫자, '-' 입니다: {spec['id']!r}")
            tag = "ol" if b["ordered"] else "ul"
            h = h.replace(f"<{tag}>", f'<{tag} id="{spec["id"]}">', 1)
            ids.append(spec["id"])
            if "items" in spec:
                pre = spec["items"]
                if not isinstance(pre, str) or not HTML_ID.fullmatch(pre + "1"):
                    raise BuildError(f"{lw}: items 는 항목의 id 앞에 붙일 머리입니다(예: \"brief-\"): {pre!r}")
                pieces = h.split("<li>")
                h = pieces[0] + "".join(f'<li id="{pre}{n}">' + x for n, x in enumerate(pieces[1:], 1))
                ids += [f"{pre}{n}" for n in range(1, len(pieces))]
        parts.append(h)
        parts.extend(after.get(at, []))
    if len(set(ids)) != len(ids):
        raise BuildError(f"{where}: 글의 id 가 겹칩니다.")
    return markdown._text(blocks[0]["html"]), "\n".join(parts), src, sha256(read_bytes(path)), ids


def source_block(text, pid):
    """원문을 글자 그대로 싣는 블록(줄 번호는 CSS 가 data-line 에서 그린다). (HTML, 줄 수) 를 돌려준다. 끝 줄바꿈이 없는 파일은
    마지막 줄에 줄바꿈을 붙이지 않는다(pre 의 textContent 가 파일과 글자까지 같다)."""
    lines = text.split("\n")
    ends = bool(lines) and lines[-1] == ""
    if ends:
        lines.pop()
    spans = "".join(f'<span class="l" data-line="{k + 1}">{html_escape(t)}{"" if k == len(lines) - 1 and not ends else chr(10)}</span>'
                    for k, t in enumerate(lines))
    return f'<div class="scroll"><pre class="src" id="{pid}" lang="en" translate="no">{spans}</pre></div>', len(lines)


def sheet_asks(blocks, asks, where):
    """원고의 장에서 asks 의 두 머리(절의 이름 칸, 물을 것의 칸)를 가진 표 하나를 찾아 {절 이름: 물을 것의 HTML} 과 물을 것의
    칸 머리(HTML)를 돌려준다. 표가 없거나 둘 이상이면, 절 이름이 겹치면 멈춘다."""
    need_keys(asks, ("section", "ask"), ("section", "ask"), where)
    hits = []
    for b in blocks:
        if b["kind"] == "table":
            heads = [markdown._text(h) for h in b["head"]]
            if asks["section"] in heads and asks["ask"] in heads:
                hits.append((b, heads))
    if len(hits) != 1:
        raise BuildError(f"{where}: 머리 {asks['section']!r} 와 {asks['ask']!r} 를 가진 표가 원고의 장에 {len(hits)}개입니다 (하나여야 합니다).")
    b, heads = hits[0]
    si, ai = heads.index(asks["section"]), heads.index(asks["ask"])
    out = {}
    for r in b["rows"]:
        sec = markdown._text(r[si]).strip()
        if sec in out:
            raise BuildError(f"{where}: 원고의 표에 절 {sec} 이(가) 두 번 있습니다.")
        out[sec] = r[ai]
    return out, b["head"][ai]


def with_asks(fragment, feat, tid, asks, head, where):
    """기능 파일 전체의 조판(fragment)에 절마다 물을 것을 넣는다. 절 표제(p.sh) 바로 아래, lifecycle 은 표의 머리줄 아래의 행이다.
    진술의 절과 원고의 표의 절이 하나씩 맞아야 한다(하나라도 남거나 모자라면 멈춘다)."""
    secs = list(getattr(feat, "section_lines", None) or {})
    extra = [s for s in asks if s not in secs]
    missing = [s for s in secs if s not in asks]
    if extra or missing:
        raise BuildError(f"{where}: 원고의 표의 절과 진술의 절이 다릅니다"
                         + (f" (표에만 있음: {', '.join(extra)})" if extra else "") + (f" (진술에만 있음: {', '.join(missing)})" if missing else "") + ".")
    for sec in secs:
        ask = f'<p class="ask"><span class="lab">{head}</span> {asks[sec]}</p>'
        if sec == "lifecycle":
            i = fragment.find('<table class="lc')
            j = fragment.find("</thead>", i) if i >= 0 else -1
            if j < 0 or fragment.count('<table class="lc') != 1:
                raise BuildError(f"{where}: 조판에서 lifecycle 의 표를 하나 찾지 못했습니다.")
            span = fragment[i:j].count('<th scope="col"') - 1   # # 칸 뒤의 칸 수(새 꼴의 7칸 표는 does 칸까지 5)
            j += len("</thead>")
            fragment = fragment[:j] + f'<tbody class="ask"><tr><td></td><td colspan="{span}" lang="ko">{ask}</td></tr></tbody>' + fragment[j:]
            continue
        mark = f'<p class="sh" id="{tid}-h-{sec}"'
        i = fragment.find(mark)
        if i < 0 or fragment.count(mark) != 1:
            raise BuildError(f"{where}: 조판에서 절 {sec} 의 표제를 하나 찾지 못했습니다.")
        j = fragment.find("</p>", i) + len("</p>")
        fragment = fragment[:j] + ask + fragment[j:]
    return fragment


def sheet_html(fig, blocks, where):
    """도판 3-1 꼴의 별지: 기능 전문의 조판(결과 없이), 절마다의 물을 것, 원문 보기. (HTML, 진술 파일의 저장소 경로, sha256) 을 돌려준다.
    검사기를 돌리지 않으므로 판정 줄과 교정지가 없다(설계 6.5절은 기능 전문과 물을 것만 싣는다)."""
    need_keys(fig, SHEET_KEYS, ("id", "after", "show"), where)
    show = fig["show"]
    need_keys(show, ("dir", "file"), ("dir", "file"), where)
    path = os.path.join(REPO, *str(show["dir"]).split("/"), str(show["file"]))
    if not os.path.isfile(path):
        raise BuildError(f"{where}: 진술 파일이 없습니다: {show['dir']}/{show['file']}")
    text = read_text(path)
    if not is_feature_file(path, text):
        raise BuildError(f"{where}: 별지에는 기능 파일을 싣습니다: {show['file']}")
    fid = f"fig-{fig['id']}"
    tid = f"{fid}-t"
    feat, states, glossary = feature_context(path, where)
    lines = text.split("\n")
    typeset_html = typeset.feature_html(feat, lines, tid, glossary=glossary, states=states)
    check_feature_words(feat, lines, typeset_html, where)
    if "asks" in fig:
        asks, head = sheet_asks(blocks, fig["asks"], where)
        typeset_html = with_asks(typeset_html, feat, tid, asks, head, where)
    source, n = source_block(text, f"{fid}-src")
    cap = (f'<figcaption>도판 {html_escape(fig["id"])} · <code lang="en" translate="no">{html_escape(show["file"])}</code> '
           f'1–{n}행</figcaption>')
    return (f'<figure class="plate sheet" id="{fid}" data-src="{html_escape(rel(path))}:1-{n}">{cap}{typeset_html}'
            f'<details class="srcview"><summary>원문</summary>{source}</details></figure>', rel(path), sha256(read_bytes(path)))


def legend_link(legend):
    """교정지 머리의 범례 링크(설계 3.4절 4). check 의 네 단계 [n/4] 와 장부를 원고가 설명하지 않기 때문이다. 없으면 빈 글."""
    return f' · <a class="legend" href="{html_escape(legend)}">범례</a>' if legend else ""


# ───────────────────────── 서장 도판 "한 바퀴"와 12장 끝의 다리 (5단계, PG-07f) ─────────────────────────
#
# 서장 도판(설계 6.5절): 앞붙이의 새 글 manuscript/frontmatter.md(쪽 이름 '서장')의 단계 문단마다 그 뒤에 인쇄 상태의 도판 하나를
# 붙인다. 글은 소유자가 2026-11-29 에 승인한 새 글 (라)이고(decisions.md 의 결정 77의 2) 글자 그대로 싣는다. 도판은 front 의 그 글의
# plates 가 적는다: {"id": "0-<번호>", "after": 붙일 문단, "file": 진술 파일(goethe-lang/prototype 의 예시), "example": 예시를 넣은 판
# (qa.json 의 문항과 답. 그 답의 예시 두 줄을 examples 절 끝에 놓은 사본으로 돌린다), "pieces": 도판의 조각들}. 조각은 넷이다.
#   {"brief": n}                       의뢰서의 n번 문장(brief.md 의 목록 항목 그대로. 의뢰서 쪽의 그 문장으로 잇는다)
#   {"table": 상태, "results": 참거짓}   생애 주기 표에서 in 칸이 그 상태인 묶음 하나. results 가 참이면 check 의 결과(방주, 빈칸)도 싣는다
#   {"proof": 명령, "lines": [...]}     그 명령(check 나 questions)의 교정지에서 고른 줄만 글자 그대로. 줄마다 앞 공백을 뺀 글의 머리
#                                       하나, 또는 [처음, 끝] 의 범위다. 머리마다 교정지에서 정확히 한 줄이어야 하고 차례대로다
#   {"example": true}                  예시를 넣은 판의 예시 두 줄
# 도판은 모두 인쇄 상태이고 살아 있지 않다(결정 77의 2). 명령은 도판마다 한 폴더에서 차례로 돌리고(figure_runs: 격리 실행 층과
# 별도 프로세스의 CLI 가 글자까지 같다), 견본(명령마다의 교정지와 도판의 HTML)을 selftest.json 의 round 에 싣는다. 자체 검사가 같은
# 원고를 브라우저의 워커로 다시 돌려 고른 줄이 같은지 본다(설계 8.4절 selftest 의 (가)).
#
# 12장 끝의 다리(설계 6.5절): manuscript/workshop.md 의 한 문단(승인된 새 글 (라)의 다리)을 장의 bridge 가 적은 자리(원고의 목록 뒤)에
# 붙이고, 글의 link.text(첫 자리 하나)를 link.href 로 잇는다. 글에 마크다운의 표지가 없으므로 변환기로 읽지 않고 글자 그대로 싣는다.

ROUND_KEYS = ("id", "after", "file", "example", "pieces")
ROUND_ID = re.compile(r"0-[1-9]\d*")
ROUND_PROOFS = ("check", "questions")
ROUND_DIR = "goethe-lang/prototype"
BRIDGE_KEYS = ("source", "after", "link")


def round_example(spec, where):
    """도판의 example: 문답 도판의 데이터(qa.json)에서 문항과 답 하나의 예시 두 줄. (두 줄, 예시의 id, 그 답의 expect, 데이터의 출처)."""
    need_keys(spec, ("data", "item", "answer"), ("data", "item", "answer"), where)
    path = os.path.join(REPO, *str(spec["data"]).split("/"))
    if not os.path.isfile(path):
        raise BuildError(f"{where}: example 의 data 가 없습니다: {spec['data']}")
    data = read_json(path)
    it = next((x for x in data.get("items", []) if isinstance(x, dict) and x.get("id") == spec["item"]), None)
    a = ((it or {}).get("answers") or {}).get(spec["answer"])
    if not isinstance(a, dict) or "example" not in a or (a.get("expect") or {}).get("check") != 0:
        raise BuildError(f"{where}: {spec['data']} 의 문항 {spec['item']!r} 의 [{spec['answer']}] 에 check 를 통과하는 예시가 없습니다.")
    m = QA_EXAMPLE_ID.match(a["example"][0] if a["example"] else "")
    if not m:
        raise BuildError(f"{where}: 예시의 첫 줄이 \"  E<n>  trace: …\" 꼴이 아닙니다.")
    return a["example"], m.group(1), a["expect"], ("도판의 예시", rel(path), "", sha256(read_bytes(path)))


def excerpt_lines(lines, picks, where):
    """교정지의 줄 lines 에서 picks 가 고른 줄의 번호(0부터, 차례대로)."""
    if not isinstance(picks, list) or not picks:
        raise BuildError(f"{where}: lines 는 고를 줄의 비지 않은 목록입니다.")
    out, pos = [], 0
    for p in picks:
        rng = [p] if isinstance(p, str) else p
        if not isinstance(rng, list) or len(rng) not in (1, 2) or not all(isinstance(x, str) and x.strip() for x in rng):
            raise BuildError(f"{where}: 고를 줄은 줄 머리의 글 하나나 [처음, 끝] 입니다: {p!r}")
        hits = [k for k, ln in enumerate(lines) if ln.strip().startswith(rng[0])]
        if len(hits) != 1:
            raise BuildError(f"{where}: 교정지에서 {rng[0]!r} 로 시작하는 줄이 {len(hits)}개입니다 (하나여야 합니다).")
        a = b = hits[0]
        if len(rng) == 2:
            ends = [k for k in range(a, len(lines)) if lines[k].strip().startswith(rng[1])]
            if not ends:
                raise BuildError(f"{where}: 교정지에서 {rng[0]!r} 뒤에 {rng[1]!r} 로 시작하는 줄이 없습니다.")
            b = ends[0]
        if a < pos:
            raise BuildError(f"{where}: 고를 줄은 교정지의 차례대로 적습니다: {rng[0]!r}")
        out += list(range(a, b + 1))
        pos = b + 1
    return out


_ONE_LINE = re.compile(r'<pre class="out" id="x-proof"><span class="pl" id="x-p1"([^>]*)>(.*)</span></pre>', re.S)


def proof_excerpt(text, ks, fid, argv, legend=None):
    """교정지에서 고른 줄(ks)만 싣는 교정지. 줄마다의 꼴(라벨 낱말의 별색, 내어쓰기)은 교정지(typeset.proof_sheet)와 같고, 줄의 id 는
    전문의 줄 번호다(<fid>-p<n>, data-line). 건너뛴 줄 뒤의 줄은 class gap 이다(양식이 틈을 둔다). pre 의 textContent 는 고른 줄을
    줄바꿈으로 이은 것이다."""
    lines = typeset.proof_lines(text)
    spans, prev = [], None
    for j, k in enumerate(ks):
        m = _ONE_LINE.fullmatch(typeset.proof_sheet(lines[k] + ("\n" if j < len(ks) - 1 else ""), "x"))
        if m is None:
            raise BuildError(f"{fid}: 교정지의 줄 {k + 1} 을(를) 조판하지 못했습니다.")
        cls = "pl gap" if prev is not None and k != prev + 1 else "pl"
        spans.append(f'<span class="{cls}" id="{fid}-p{k + 1}" data-line="{k + 1}"{m.group(1)}>{m.group(2)}</span>')
        prev = k
    head = (f'<p class="ph">교정지 · <code lang="en" translate="no">{html_escape("python3 goethe.py " + " ".join(argv))}</code>'
            f' · 발췌{legend_link(legend)}</p>')
    return f'<div class="proof excerpt">{head}<pre class="out" id="{fid}-proof">' + "".join(spans) + "</pre></div>"


def table_group(feat, lines, result, text, fid, state, where):
    """생애 주기 표에서 in 칸이 state 인 묶음 하나만 남긴 조판(머리줄과 그 묶음). (HTML, 그 묶음의 행) 을 돌려준다. 찍힌 칸이 원문의
    칸과 낱말까지 같아야 한다(check_words 와 같은 잣대를 그 묶음에)."""
    table = typeset.lifecycle_table(feat, result, text, fid)
    if '<tbody class="sec">' in table:
        raise BuildError(f"{where}: 생애 주기 표의 머리에 걸린 결과가 있어 묶음 하나만 잘라 실으면 그 결과가 빠집니다.")
    rows = [r for r in feat.rows if ", ".join(r["in"]) == state]
    groups_ = re.findall(r'<tbody data-in="([^"]*)">.*?</tbody>', table, re.S)
    if not rows or groups_.count(html_escape(state)) != 1:
        raise BuildError(f"{where}: 생애 주기 표에 in 칸이 {state!r} 인 묶음이 하나 있어야 합니다.")
    body = re.search(rf'<tbody data-in="{re.escape(html_escape(state))}">.*?</tbody>', table, re.S).group(0)
    cut = table[:table.index("</thead>") + len("</thead>")] + body + "</table>"
    printed = printed_rows(cut)
    if sorted(printed) != sorted(str(r["id"]) for r in rows):
        raise BuildError(f"{where}: 조판된 묶음의 행이 진술의 행과 다릅니다: {sorted(printed)}")
    for r in rows:
        src = source_cells(lines[r["line"] - 1])
        if printed[str(r["id"])] != src:
            raise BuildError(f"{where}: 조판된 {r['id']}행의 칸이 원문과 다릅니다: {printed[str(r['id'])]} / 원문 {src}")
    return cut, rows


def brief_items(path, where):
    """의뢰서(brief.md)의 번호 붙은 목록에서 {번호: 항목의 HTML}."""
    blocks = markdown.document(read_text(path), extended=True)
    lists = [b for b in blocks if b["kind"] == "list" and b["ordered"]]
    if len(lists) != 1:
        raise BuildError(f"{where}: 의뢰서에 번호 붙은 목록이 하나 있어야 합니다.")
    return {n: it["html"] for n, it in enumerate(lists[0]["items"], 1)}


def round_plate(plate, where, briefs, briefs_html, legend, samples):
    """서장 도판 하나의 인쇄 상태(HTML)와 출처들. samples 에 견본 {plate, fig, feature, runs, picks, html} 을 더한다."""
    need_keys(plate, ROUND_KEYS, ("id", "after", "pieces"), where)
    if not isinstance(plate["id"], str) or not ROUND_ID.fullmatch(plate["id"]):
        raise BuildError(f"{where}: 서장 도판의 번호는 '0-<번호>' 꼴입니다: {plate['id']!r}")
    pieces = plate["pieces"]
    if not isinstance(pieces, list) or not pieces:
        raise BuildError(f"{where}: pieces 는 도판 조각의 비지 않은 목록입니다.")
    fid = f"fig-{plate['id']}"
    name = plate.get("file")
    names = example_names()
    needs_file = any(isinstance(p, dict) and ({"table", "proof", "example"} & set(p)) for p in pieces)
    if (needs_file or name is not None) and name not in names:
        raise BuildError(f"{where}: 진술을 싣는 도판은 file 에 {ROUND_DIR} 의 예시를 적습니다: {name!r}")
    if name:
        runner.prepare(PROTOTYPE)   # 이 도판만 따로 찍을 때도(시험) 격리 실행 층과 파서가 검사기를 읽게(qa_html 과 같다)
    files = {n: read_text(os.path.join(PROTOTYPE, n)) for n in names} if name else {}
    sources, example, eid = [], None, None
    if name:
        sources.append((f"도판 {plate['id']}의 진술", rel(os.path.join(PROTOTYPE, name)), "", sha256(read_bytes(os.path.join(PROTOTYPE, name)))))
    if "example" in plate:
        example, eid, _expect, src = round_example(plate["example"], f"{where} 의 example")
        files, _eid = qa_example(files, name, example, f"{where} 의 example")
        sources.append(src)
    # 명령: check 가 먼저다(장부를 함께 쓴다). 도판에 필요한 것만 돌린다
    want = []
    for p in pieces:
        if isinstance(p, dict) and "proof" in p:
            if p["proof"] not in ROUND_PROOFS:
                raise BuildError(f"{where}: proof 는 {', '.join(ROUND_PROOFS)} 가운데 하나입니다: {p['proof']!r}")
            want.append(p["proof"])
        if isinstance(p, dict) and p.get("results"):
            want.append("check")
    argvs = [[c, name] for c in ROUND_PROOFS if c in want]
    runs = {a[0]: r for a, r in zip(argvs, figure_runs(files, argvs, where))} if argvs else {}
    caps, body, picks = [f"도판 {html_escape(plate['id'])}"], [], {}
    if example is not None and any(isinstance(p, dict) and ({"table", "proof"} & set(p)) for p in pieces):
        caps.append(f"예시 {html_escape(eid)}를 넣은 판")
    feat = lesson_feature(files, name, where) if any(isinstance(p, dict) and "table" in p for p in pieces) else None
    lines = files[name].split("\n") if name else []
    for k, p in enumerate(pieces, 1):
        pw = f"{where} 의 조각 {k}"
        if not isinstance(p, dict) or len(set(p) & {"brief", "table", "proof", "example"}) != 1:
            raise BuildError(f"{pw}: 조각은 brief, table, proof, example 가운데 하나입니다.")
        if "brief" in p:
            need_keys(p, ("brief",), ("brief",), pw)
            n, bid = p["brief"], f"brief-{p['brief']}"
            if type(n) is not int or bid not in briefs or n not in briefs_html:
                raise BuildError(f"{pw}: 의뢰서에 문장 {n!r} 이(가) 없습니다.")
            caps.append(f'<a class="brief" href="{html_escape(briefs[bid])}#{bid}">의뢰서 {n}번</a>')
            body.append(f'<ol class="brief-q" start="{n}"><li>{briefs_html[n]}</li></ol>')
        elif "table" in p:
            need_keys(p, ("table", "results"), ("table",), pw)
            if "check" in runs and p.get("results"):
                result, text = runs["check"]["result"], runs["check"]["stdout"]
            else:
                result, text = {}, ""
            table, rows = table_group(feat, lines, result, text, f"{fid}-t{k}", str(p["table"]), pw)
            if f'href="#{fid}-t{k}-p' in table:
                # 방주와 행 아래의 결과는 교정지의 줄로 잇는데, 서장 도판에는 교정지의 전문이 없다(발췌뿐이다). 고리가 갈 곳이 없으므로 멈춘다
                raise BuildError(f"{pw}: 이 묶음에 검사기의 결과(방주, 행 아래의 결과)가 걸려 그 고리가 갈 교정지의 줄이 도판에 없습니다. "
                                 "결과가 없는 묶음을 고르거나 results 를 끄십시오.")
            a, b = min(r["line"] for r in rows), max(r["line"] for r in rows)
            caps.append(f'<code lang="en" translate="no">{html_escape(name)}</code> ' + (f"{a}행" if a == b else f"{a}–{b}행"))
            spans = "".join(f'<span class="l" data-line="{n}">{html_escape(lines[n - 1])}\n</span>' for n in range(a, b + 1))
            body += [f'<div class="scroll lcwrap">{table}</div>',
                     f'<details class="srcview"><summary>원문</summary><div class="scroll">'
                     f'<pre class="src" id="{fid}-t{k}-src" lang="en" translate="no">{spans}</pre></div></details>']
        elif "proof" in p:
            need_keys(p, ("proof", "lines"), ("proof", "lines"), pw)
            r = runs[p["proof"]]
            ks = excerpt_lines(typeset.proof_lines(r["stdout"]), p["lines"], pw)
            pf = f"{fid}-{p['proof'][0]}"
            caps.append(f'<code lang="en" translate="no">{html_escape(p["proof"] + " " + name)}</code>')
            body.append(proof_excerpt(r["stdout"], ks, pf, [p["proof"], name], legend))
            picks[p["proof"]] = {"fig": pf, "lines": [x + 1 for x in ks]}
        else:
            need_keys(p, ("example",), ("example",), pw)
            if p["example"] is not True or example is None:
                raise BuildError(f"{pw}: example 조각은 도판의 example 이 있을 때 true 로 적습니다.")
            caps.append(f"예시 {html_escape(eid)}")
            body.append('<pre class="ex" lang="en" translate="no">' + html_escape("\n".join(example)) + "</pre>")
    src_attr = f' data-src="{html_escape(ROUND_DIR + "/" + name)}"' if name else ""
    html_ = (f'<figure class="plate round" id="{fid}"{src_attr}><figcaption>{" · ".join(caps)}</figcaption>'
             + "".join(body) + "</figure>")
    if runs:
        samples.append({"plate": plate["id"], "fig": fid, "feature": files[name],
                        "runs": {c: {"argv": r["argv"], "exit": r["exit"], "stdout": r["stdout"]} for c, r in runs.items()},
                        "picks": picks, "html": html_})
    else:
        samples.append({"plate": plate["id"], "fig": fid, "html": html_})
    return html_, sources


def round_plates(entry, where, briefs, briefs_html, legend, samples, sources):
    """front 의 새 글의 plates 를 그 글의 블록 뒤에 붙일 {블록 번호: [HTML]} 을 짓는 함수(writing_page 의 plates)."""
    plates = entry.get("plates")
    if not isinstance(plates, list) or not plates:
        raise BuildError(f"{where}: plates 는 서장 도판의 비지 않은 목록입니다.")
    ids = [p.get("id") if isinstance(p, dict) else None for p in plates]
    if len(set(ids)) != len(ids) or ids != [f"0-{n}" for n in range(1, len(ids) + 1)]:
        raise BuildError(f"{where}: 서장 도판의 번호는 0-1 부터 차례대로 겹치지 않게 적습니다: {ids}")

    def place(blocks):
        after = {}
        for p in plates:
            pw = f"{where} 의 도판 {p.get('id')}"
            k = find_anchor(blocks, p["after"], pw) if isinstance(p, dict) and "after" in p else None
            if k is None:
                raise BuildError(f"{pw}: after 가 없습니다.")
            h, srcs = round_plate(p, pw, briefs, briefs_html, legend, samples)
            after.setdefault(k, []).append(h)
            sources.extend(x for x in srcs if x not in sources)
        return after
    return place


def bridge_html(bridge, where):
    """12장 끝의 다리 한 문단(HTML)과 그 글의 출처. 글은 한 줄이고 link.text 가 한 번 이상 있어야 하며, 그 첫 자리에 고리를 단다
    (승인된 다리에는 "작업실"이 두 번 있고, 고리는 "작업실로 가십시오"의 것이다)."""
    need_keys(bridge, BRIDGE_KEYS, BRIDGE_KEYS, where)
    src = bridge["source"]
    tail = src[len(WRITING_DIR):] if isinstance(src, str) and src.startswith(WRITING_DIR) else ""
    path = os.path.join(REPO, *src.split("/")) if tail else ""
    if not tail or "/" in tail or not tail.endswith(".md") or not os.path.isfile(path):
        raise BuildError(f"{where}: 다리의 글은 {WRITING_DIR} 의 .md 파일 하나입니다: {src!r}")
    text = read_text(path)
    if not text.endswith("\n") or "\n" in text[:-1] or text[:-1] != text[:-1].strip() or not text.strip():
        raise BuildError(f"{src}: 다리의 글은 비지 않은 한 줄(끝에 줄바꿈 하나)입니다.")
    line = text[:-1]
    link = bridge["link"]
    need_keys(link, ("text", "href"), ("text", "href"), f"{where} 의 link")
    if not isinstance(link["text"], str) or not link["text"] or line.count(link["text"]) < 1:
        raise BuildError(f"{where}: 다리의 글에 고리의 글 {link.get('text')!r} 이(가) 없습니다.")
    at = line.index(link["text"])
    inner = (html_escape(line[:at]) + f'<a href="{html_escape(link["href"])}">{html_escape(link["text"])}</a>'
             + html_escape(line[at + len(link["text"]):]))
    return f'<p class="bridge" id="bridge">{inner}</p>', ("다리의 글", src, "", sha256(read_bytes(path)))


_DEMO_RUNS = {}


def demo_runs():
    """run_demo.sh 의 아홉 단계를 네이티브 CLI 로 돌린 출력(demo_expected). 엔진과 예시가 같으면 한 프로세스에서 한 번만 돈다."""
    tree = engine_tree()
    names = example_names()
    examples = {n: read_text(os.path.join(PROTOTYPE, n)) for n in names}
    key = sha256(dump_json({"tree": {k: sha256(v) for k, v in tree.items()}, "examples": examples,
                            "demo": read_text(DEMO), "out": read_text(os.path.join(PROTOTYPE, "demo_output.txt"))}))
    if key not in _DEMO_RUNS:
        _DEMO_RUNS[key] = demo_expected(tree, examples)
    return _DEMO_RUNS[key]


def is_feature_file(path, text):
    """부록 가에서 조판할 기능 파일인가. 검사기가 파일을 가리는 규칙(.goethe 이고 첫 줄이 feature 로 시작)과 같다."""
    return path.endswith(".goethe") and text.split("\n", 1)[0].split()[:1] == ["feature"]


def appendix_sources(paths, where):
    """부록 가: 예시 파일을 글자 그대로 싣는다. (본문 HTML, 판의 출처들) 을 돌려준다. 줄 번호는 CSS 가 그린다.

    기능 파일은 기능 파일 전체의 조판(typeset.feature_html. 4단계 PG-06c)을 먼저 싣고 원문을 접어 둔다. 조판은 결과 없이
    진술만이다(예시 전문이므로). 어휘와 범위는 조판하지 않는다(설계 3.3절 "어휘와 범위")."""
    if not isinstance(paths, list) or not paths:
        raise BuildError(f"{where}: sources 는 비지 않은 목록입니다.")
    parts, sources, seen = [], [], set()
    for p in paths:
        if not isinstance(p, str):
            raise BuildError(f"{where}: sources 의 항목은 경로 글입니다: {p!r}")
        path = os.path.join(REPO, *p.split("/"))
        if not p.startswith("goethe-lang/prototype/") or not p.endswith(SOURCE_SUFFIX) or not os.path.isfile(path):
            raise BuildError(f"{where}: 예시 전문은 goethe-lang/prototype/ 의 .goethe 와 .world 파일입니다: {p}")
        name = os.path.basename(path)
        aid = "a-" + re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
        if aid in seen:
            raise BuildError(f"{where}: 같은 파일이거나 쪽 안의 자리 이름({aid})이 겹치는 파일을 두 번 싣습니다: {p}")
        seen.add(aid)
        text = read_text(path)
        source, nlines = source_block(text, f"{aid}-src")
        if is_feature_file(path, text):
            # 기능 파일은 조판 화면이 기본이고 원문은 전환이다(설계 3.3절). 원문은 스크립트 없이도 열리는 <details> 다
            feat, states, glossary = feature_context(path, f"{where}: {p}")
            typeset_html = typeset.feature_html(feat, text.split("\n"), f"{aid}-t", glossary=glossary, states=states)
            check_feature_words(feat, text.split("\n"), typeset_html, f"{where}: {p}")
            parts.append(f'<section class="listing feature" id="{aid}" aria-labelledby="{aid}-h">'
                         f'<h2 id="{aid}-h">{code_tag(name)}</h2>'
                         f'<p class="src">{code_tag(p)} · {nlines}행 · 조판 (원문은 아래에 그대로)</p>'
                         f'{typeset_html}'
                         f'<details class="srcview"><summary>원문</summary>{source}</details></section>')
        else:
            parts.append(f'<section class="listing" id="{aid}" aria-labelledby="{aid}-h">'
                         f'<h2 id="{aid}-h">{code_tag(name)}</h2>'
                         f'<p class="src">{code_tag(p)} · {nlines}행 · 원문 그대로</p>{source}</section>')
        sources.append((name, p, "", sha256(read_bytes(path))))
    nav = "".join(f'<li><a href="#{"a-" + re.sub(r"[^a-z0-9]+", "-", os.path.basename(p).lower()).strip("-")}">'
                  f'{code_tag(os.path.basename(p))}</a></li>' for p in paths)
    return f'<nav class="toc" aria-label="이 쪽의 차례"><ol>{nav}</ol></nav>\n' + "\n".join(parts), sources


def appendix_demo(demo, where, legend=None):
    """부록 나: run_demo.sh 의 아홉 단계. 단계마다 제목, 결과의 자리, 판정 줄, 교정지다. 교정지의 textContent 는
    demo_output.txt 의 그 단계의 출력과 같다(4단계 조건 2. demo_expected 가 토막을 찾아 견주었다). (본문 HTML, 판의 출처들) 을
    돌려준다.

    결과의 자리는 같은 아홉 명령을 격리 실행 층(runner.py)으로 한 폴더에서 다시 돌린 구조화된 결과에서 짓는다(설계 3.4절의
    여덟 종류. 진술을 싣지 않으므로 행과 문장의 자리는 그 이름이 대신 선다). 다시 돌린 출력은 데모의 출력과 글자까지 같아야
    한다."""
    if demo != rel(DEMO):
        raise BuildError(f"{where}: 데모는 {rel(DEMO)} 하나입니다: {demo}")
    runs = demo_runs()
    names = example_names()
    files = {n: read_text(os.path.join(PROTOTYPE, n)) for n in names}
    structured = figure_runs(files, [r["argv"] for r in runs], where)
    parts = []
    for k, (r, sr) in enumerate(zip(runs, structured), 1):
        if (sr["stdout"], sr["exit"]) != (r["stdout"], r["exit"]):
            raise BuildError(f"{where}: {k}단계의 격리 실행 층 출력이 데모의 출력과 다릅니다.")
        fid = f"b-{k}"
        cmd = "python3 goethe.py " + " ".join(r["argv"])
        result, text = sr["result"], sr["stdout"]
        places = ""
        if result.get("command") in ("check", "test", "monitor"):
            places = typeset.places_html(result, text, fid, skip_sections=("examples",) if result.get("command") == "check" else ())
        parts.append(f'<section class="step" id="{fid}" aria-labelledby="{fid}-h"><h2 id="{fid}-h">{html_escape(r["title"])}</h2>'
                     f'<div class="results">{places}{typeset.result_blocks(result, text, fid)}</div>'
                     f'{typeset.verdict_line(result, text, fid)}'
                     f'<div class="proof"><p class="ph">교정지 · {code_tag(cmd)} · 종료 코드 {r["exit"]}{legend_link(legend)}</p>'
                     f'{typeset.proof_sheet(r["stdout"], fid)}</div></section>')
    out = os.path.join(PROTOTYPE, "demo_output.txt")
    sources = [("데모의 명령", rel(DEMO), "", sha256(read_bytes(DEMO))),
               ("데모의 기대 출력", rel(out), "", sha256(read_bytes(out)))]
    return "\n".join(parts), sources


def ofl_notice(path):
    """OFL 고지 파일의 머리(저작권 줄들). 라이선스 본문("This Font Software is licensed") 앞까지다. 줄 끝은 LF 로 읽는다
    (IBM Plex Sans KR 의 고지는 CRLF 다. 파일은 받은 그대로 두고 판권에 CR 을 찍지 않는다)."""
    head = []
    for line in read_text(path).replace("\r\n", "\n").split("\n"):
        if line.lower().startswith("this font software is licensed"):   # Galmuri 의 고지는 소문자로 적는다
            break
        head.append(line)
    while head and head[-1] == "":
        head.pop()
    return "\n".join(head)


def colophon_body(imp, source, source_sha, title):
    """판권(설계 8.2절: 빌드 시각이 아니라 goethe.py 와 원고의 해시, versions.json 의 판 번호, 글꼴의 OFL 고지)."""
    tree = engine_tree()
    pkg = {k: v for k, v in tree.items() if k.startswith(PACKAGE + "/")}
    pkg_sha = sha256(dump_json({k: sha256(v) for k, v in sorted(pkg.items())}))
    press_sha = {n: sha256(read_bytes(os.path.join(HERE, n)))[:12] for n in PRESS_MODULES}
    py = read_json(VERSIONS)["pyodide"]
    sans, pixel, mono = read_json(SANS_RECORD), read_json(PIXEL_RECORD), read_json(MONO_RECORD)
    counts = [len(f["slices"]) for f in sans["faces"]]   # 본문 글꼴의 굵기마다의 조각 수(결정 270)
    each = f"굵기마다 {counts[0]}개" if len(set(counts)) == 1 else "굵기마다 " + "·".join(map(str, counts)) + "개"

    def row(what, body):
        return f'<tr><th scope="row">{html_escape(what)}</th><td>{body}</td></tr>'

    rows = [
        row("책", f"{html_escape(imp['book'])} (가제본)"),
        row("원고", f"{code_tag(source)} · sha256 {code_tag(source_sha[:12])}"),
        row("조판 지시서", f"{code_tag(rel(IMPOSITION))} · sha256 {code_tag(sha256(read_bytes(IMPOSITION))[:12])}"),
        row("검사기", f"{code_tag(rel(os.path.join(PROTOTYPE, 'goethe.py')))} · sha256 {code_tag(sha256(tree['goethe.py'])[:12])}"),
        row("검사기 패키지", f"{code_tag(rel(os.path.join(PROTOTYPE, PACKAGE)) + '/')} · 모듈 {len(pkg)}개 · 모듈마다의 해시를 모은 "
                       f"sha256 {code_tag(pkg_sha[:12])} (모듈마다의 해시는 {code_tag('engine/manifest.json')})"),
        row("엔진에 싣는 조판기", " · ".join(f"{code_tag(n)} {code_tag(s)}" for n, s in press_sha.items())),
        row("Pyodide", f"{html_escape(py['version'])} (Python {html_escape(py['python'])}). 판 번호는 {code_tag(rel(VERSIONS))} 한 곳에 적습니다"),
        row("본문 글꼴", f"{html_escape(sans['family'])} · {html_escape(sans['ofl']['holder'])} · "
                     f"{html_escape(sans['source']['package'])} {html_escape(sans['source']['version'])}에서 "
                     f"굵기 {'·'.join(str(f['weight']) for f in sans['faces'])}의 조각 {sum(len(f['slices']) for f in sans['faces'])}개"
                     f"({each}), 모두 {sans['bytes']:,}바이트를 받은 그대로 · SIL Open Font License 1.1 · 예약 글꼴 이름 "
                     + ", ".join(html_escape(f'"{n}"') for n in sans["ofl"]["reserved_font_names"])),
        row("고정폭 글꼴", f"{html_escape(mono['family'])} · {html_escape(mono['source']['name'])} "
                      f"{html_escape(mono['source']['version'])}에서 뽑아 이름을 바꾼 것 · SIL Open Font License 1.1"),
        row("픽셀 글꼴", f"{html_escape(pixel['family'])} · {html_escape(pixel['source']['package'])} "
                      f"{html_escape(pixel['source']['version'])}의 {code_tag(pixel['file'])}를 받은 그대로 · SIL Open Font License 1.1"),
    ]
    notices = []
    for fam, rec in ((sans["family"], sans), (mono["family"], mono), (pixel["family"], pixel)):
        f = rec["ofl"]["file"]
        notices.append(f'<h3>{html_escape(fam)}</h3><pre class="notice" lang="en" translate="no">'
                       f'{html_escape(ofl_notice(os.path.join(FONTS_DIR, f)))}\n</pre>'
                       f'<p>라이선스 전문: <a href="fonts/{html_escape(f)}">{code_tag("fonts/" + f)}</a></p>')
    # 판권면은 doc-colophon 이다(설계 3.8절. PG-06d). 표는 <caption> 을 단다
    return (f'<section role="doc-colophon" aria-labelledby="colophon-h">\n<h1 id="colophon-h">{html_escape(title)}</h1>\n'
            f'<div class="scroll"><table class="tb imprint"><caption>찍은 원본과 판</caption><tbody>{"".join(rows)}</tbody></table></div>\n'
            f'<h2>글꼴의 고지</h2>\n' + "\n".join(notices)
            + "\n<p>빌드 시각은 찍지 않습니다. 같은 원본에서는 같은 쪽이 찍힙니다.</p>\n</section>")


def build_chapters(guide_text=None, imposition=None, live=None, proofs=None, dialogues=None, rounds=None):
    """책의 쪽마다 site/ 의 바이트를 만든다. {파일 이름: 바이트} 를 돌려준다(이름은 위 머리 주석의 쪽들).

    guide_text 와 imposition 은 시험이 바꿔 넣으려고 받는다. 주지 않으면 원본을 읽는다. live 에 목록을 주면 살아 있는
    도판마다 {chapter, plate, samples} 를 더한다(figure_html. 견본을 돌리므로 build 만 준다). proofs 에 목록을 주면 연습마다
    빌드의 증명(lesson_html)을 더한다(site/engine/proofs.json). dialogues 에 목록을 주면 문답 도판마다 {chapter, plate, items}
    (qa_html 의 견본)를 더한다(site/engine/selftest.json 의 dialogues). rounds 에 목록을 주면 서장 도판마다의 견본(round_plate)을
    더한다(selftest.json 의 round).
    """
    where = rel(IMPOSITION)
    imp = read_json(IMPOSITION) if imposition is None else imposition
    if not isinstance(imp, dict) or "manuscript" not in imp:
        need_keys(imp, BOOK_TOP, BOOK_REQUIRED, where)
    src_path = os.path.join(REPO, *str(imp["manuscript"]).split("/"))
    if imp["manuscript"] != rel(os.path.join(REPO, "goethe-lang", "docs", "guide-human.md")):
        raise BuildError(f"{where}: 원고는 goethe-lang/docs/guide-human.md 하나입니다: {imp['manuscript']}")
    text = read_text(src_path) if guide_text is None else guide_text
    source, source_sha = imp["manuscript"], sha256(text.encode("utf-8"))
    parsed = manuscript_book(text, source)
    check_imposition(imp, where, parsed)
    book = imp["book"]
    for b in parsed["front"]:
        if b["kind"] == "fence":
            raise BuildError(f"{source}:{b['line']}: 앞붙이의 코드 블록은 조판 지시서에 자리가 없습니다.")
    nested_fences(parsed["front"], f"{source} 의 앞붙이")

    # 새 글(PG-06e): 앞붙이(front)와 장 앞의 쪽(before). 범례 링크는 id 가 legend 인 목록을 가진 새 글을 가리킨다
    writings = {}
    for k, w in enumerate(imp.get("front", [])):
        writings[w["file"]] = (w, f"{where} 의 front {k + 1}")
    for c in imp["chapters"]:
        for k, w in enumerate(c.get("before", [])):
            writings[w["file"]] = (w, f"{where} 의 {c['chapter']}장 앞의 새 글 {k + 1}")
    # 서장 도판(plates. PG-07f)이 있는 글은 범례와 의뢰서의 문장을 안 뒤에 다시 찍는다(도판이 둘을 가리킨다)
    written = {f: writing_page(w, ww) for f, (w, ww) in writings.items()}
    legends = [f"{f}#{LEGEND_ID}" for f, x in written.items() if LEGEND_ID in x[4]]
    if len(legends) > 1:
        raise BuildError(f"{where}: 범례(id {LEGEND_ID} 의 목록)를 가진 새 글이 둘 이상입니다: {', '.join(legends)}")
    legend = legends[0] if legends else None
    # 의뢰서의 문장(id 가 brief- 로 시작하는 목록의 항목. PG-06e)과 그 쪽. 문답 도판의 답이 가리킨다
    briefs = {i: f for f, x in written.items() for i in x[4] if i.startswith("brief-")}
    writing_sources = {}
    for f, (w, ww) in writings.items():
        if "plates" not in w:
            continue
        files_ = {briefs[i] for i in briefs}
        if len(files_) != 1:
            raise BuildError(f"{ww}: 서장 도판이 가리킬 의뢰서(id 가 brief- 로 시작하는 항목의 목록)를 가진 새 글이 하나여야 합니다.")
        bw, _bww = writings[files_.pop()]
        bhtml = brief_items(os.path.join(REPO, *bw["source"].split("/")), ww)
        got, srcs = ([] if rounds is None else rounds), []
        clean = {k: v for k, v in w.items() if k != "plates"}
        written[f] = writing_page(clean, ww, round_plates(w, ww, briefs, bhtml, legend, got, srcs))
        writing_sources[f] = srcs
    notes = typesetter_notes(imp, parsed, where)
    exercises = next((p["blocks"] for p in parsed["chapters"] if p["number"] == 11), [])
    exercise_list = []   # (번호, 제목, 쪽, 연습 머리의 id). 차례의 연습 목록(진행 표시. PG-07f)

    # 쪽의 차례: 차례, 앞붙이의 새 글, 장(장 앞의 새 글과 함께), 뒷붙이, 부록, 판권. 앞뒤 쪽의 고리가 이 차례를 따른다
    order = [("index.html", "차례")]
    order += [(w["file"], written[w["file"]][0]) for w in imp.get("front", [])]
    # 쪽 이름(면주, 차례, 앞뒤 쪽의 고리, <title>)은 제목을 찍은 HTML 의 글이다(인라인 코드의 백틱이나 강조의 '**' 를 빼고)
    for c, p in zip(imp["chapters"], parsed["chapters"]):
        order += [(w["file"], written[w["file"]][0]) for w in c.get("before", [])]
        order.append((c["file"], f"{p['number']}장 {markdown._text(p['blocks'][0]['html'])}"))
    order += [(b["file"], markdown._text(p["blocks"][0]["html"])) for b, p in zip(imp["back"], parsed["back"])]
    order += [(a["file"], f"{a['label']} {a['title']}") for a in imp["appendices"]]
    order.append((imp["colophon"]["file"], imp["colophon"]["title"]))
    at = {f: k for k, (f, _n) in enumerate(order)}
    out = {}

    def prose(blocks, after=None, chapter=None):
        parts, tables = [], 0
        for k, b in enumerate(blocks):
            h = markdown.render(b)
            ex = EXERCISE_HEAD.match(b["text"]) if b["kind"] == "paragraph" else None
            if ex and chapter is not None:
                h = exercise_head(h, chapter, ex.group(1))
            if b["kind"] == "table":
                # 표는 실제 <table> 에 <caption> 을 단다(설계 3.8절. PG-06d). 원고의 표에는 이름이 없으므로 장마다 차례로
                # "표 <장>-<번호>" 를 매긴다(도판 번호와 같은 꼴). 머리줄은 변환기가 <th scope="col">, 첫 칸은 <th scope="row"> 로 찍는다
                tables += 1
                cap = f"표 {chapter}-{tables}" if chapter is not None else f"표 {tables}"
                h = h.replace('<table class="tb">', f'<table class="tb"><caption>{cap}</caption>', 1)
            if h:
                parts.append(h)
            parts.extend((after or {}).get(k, []))
        return "\n".join(parts)

    # 장
    for c, p in zip(imp["chapters"], parsed["chapters"]):
        cw = f"{where} 의 {c['chapter']}장"
        blocks, first, last = p["blocks"], p["first"], p["last"]
        fence_cites(blocks, c.get("fences", []), cw)
        after, sources = {}, [("원고", source, f" {first}–{last}행", source_sha)]
        for fig in c.get("figures", []):
            fw = f"{cw}의 도판 {fig.get('id')}"
            need_keys(fig, FIGURE_KEYS, ("id", "after", "show"), fw)
            if not re.fullmatch(rf"{c['chapter']}-\d+", str(fig["id"])):
                raise BuildError(f"{fw}: 도판 번호는 '<장>-<번호>' 꼴입니다.")
            k = find_anchor(blocks, fig["after"], fw)
            got = [] if live is not None else None
            fig_html, fig_src, fig_sha = figure_html(fig, fw, got, legend=legend)
            for g in got or []:
                live.append(dict(g, chapter=c["file"]))
            after.setdefault(k, []).append(fig_html)
            sources.append((f"도판 {fig['id']}의 진술", fig_src, "", fig_sha))
        for co in c.get("columns", []):
            cow = f"{cw}의 도판 {co.get('id') if isinstance(co, dict) else co!r}"
            need_keys(co, COLUMN_KEYS, COLUMN_KEYS, cow)
            if not re.fullmatch(rf"{c['chapter']}-\d+", str(co["id"])):
                raise BuildError(f"{cow}: 도판 번호는 '<장>-<번호>' 꼴입니다.")
            k = find_anchor(blocks, co["after"], cow)
            got = [] if live is not None else None
            co_html, co_src, co_sha = column_html(co, cow, got, legend=legend)
            for g in got or []:
                live.append(dict(g, chapter=c["file"]))
            after.setdefault(k, []).append(co_html)
            sources.append((f"도판 {co['id']}의 진술", co_src, "", co_sha))
        for qa in c.get("qa", []):
            qw = f"{cw}의 도판 {qa.get('id') if isinstance(qa, dict) else qa!r}"
            need_keys(qa, QA_ENTRY_KEYS, QA_ENTRY_KEYS, qw)
            if not re.fullmatch(rf"{c['chapter']}-\d+", str(qa["id"])):
                raise BuildError(f"{qw}: 도판 번호는 '<장>-<번호>' 꼴입니다.")
            k = find_anchor(blocks, qa["after"], qw)
            got = [] if dialogues is not None else None
            qa_html_, qa_srcs = qa_html(qa, qw, briefs, got, legend=legend)
            for g in got or []:
                dialogues.append(dict(g, chapter=c["file"]))
            after.setdefault(k, []).append(qa_html_)
            sources += qa_srcs
        for sh in c.get("sheets", []):
            sw = f"{cw}의 별지 {sh.get('id') if isinstance(sh, dict) else sh!r}"
            need_keys(sh, SHEET_KEYS, ("id", "after", "show"), sw)
            if not re.fullmatch(rf"{c['chapter']}-\d+", str(sh["id"])):
                raise BuildError(f"{sw}: 도판 번호는 '<장>-<번호>' 꼴입니다.")
            k = find_anchor(blocks, sh["after"], sw)
            sh_html, sh_src, sh_sha = sheet_html(sh, blocks, sw)
            after.setdefault(k, []).append(sh_html)
            sources.append((f"도판 {sh['id']}의 진술", sh_src, "", sh_sha))
        for le in c.get("lessons", []):
            lw = f"{cw}의 도판 {le.get('id') if isinstance(le, dict) else le!r}"
            need_keys(le, LESSON_ENTRY_KEYS, ("id", "lesson", "after"), lw)
            if not re.fullmatch(rf"{c['chapter']}-\d+", str(le["id"])):
                raise BuildError(f"{lw}: 도판 번호는 '<장>-<번호>' 꼴입니다.")
            k = find_anchor(blocks, le["after"], lw)
            if le.get("below_list"):
                if k + 1 >= len(blocks) or blocks[k + 1]["kind"] != "list":
                    raise BuildError(f"{lw}: below_list 인데 붙일 문단 다음이 목록이 아닙니다.")
                k += 1
            got = [] if live is not None else None
            le_html, le_srcs = lesson_html(le, exercises, lw, got, proofs, legend)
            if p["number"] == 11:
                # 연습의 글이 있는 장(11장)의 도판만 연습이다. 진행 표시(차례의 ✓. 설계 6.3절 끝)는 이 도판에서만 남는다. 앞 장의
                # 도판(4-1)은 같은 레슨을 미리 만져 보게 할 뿐 완료 표시를 주지 않는다(설계 6.4절. PG-07f)
                number = read_lesson(le["lesson"])["number"]
                # 속성은 여는 태그의 끝에 붙인다(앞의 class, id 의 차례는 그대로다)
                tag = le_html.index("<figure ")
                end = le_html.index(">", tag)
                le_html = le_html[:end] + f' data-exercise="{number}"' + le_html[end:]
                exercise_list.append((number, read_lesson(le["lesson"])["title"], c["file"], exercise_id(p["number"], number)))
            for g in got or []:
                live.append(dict(g, chapter=c["file"]))
            after.setdefault(k, []).append(le_html)
            sources += le_srcs
        for k, note in notes.get(c["file"], []):
            after.setdefault(k, []).append(note)
        if "bridge" in c:
            bw = f"{cw}의 다리"
            need_keys(c["bridge"], BRIDGE_KEYS, BRIDGE_KEYS, bw)
            k = find_anchor(blocks, c["bridge"]["after"], bw)
            br_html, br_src = bridge_html(c["bridge"], bw)
            after.setdefault(k, []).append(br_html)
            sources.append(br_src)
        ids = [f["id"] for f in c.get("figures", []) + c.get("columns", []) + c.get("qa", []) + c.get("sheets", []) + c.get("lessons", [])]
        if len(set(ids)) != len(ids):
            raise BuildError(f"{cw}: 도판 번호가 겹칩니다.")
        mine = sorted(x for x in exercise_list if x[2] == c["file"])
        if mine:
            after.setdefault(0, []).insert(0, exercise_nav(mine))
        body = prose(blocks, after, c["chapter"])
        comment = (f"  press/build.py 가 {source} 의 {first}–{last}행({c['chapter']}장)과 manuscript/imposition.json 에서 찍었다.\n"
                   "  손으로 고치지 않는다. 고칠 것은 원고, 조판 지시서, press/markdown.py, press/typeset.py, static/book.css 다.")
        if "data-plate=" in body:
            comment += "\n  도판의 자리와 네 상태(인쇄, 받는 중, 검사 중, 교정)는 static/book.js 가 붙인다. 스크립트가 없으면 인쇄 상태로 끝난다."
        page = book_page(book, order[at[c["file"]]][1], f"ch{c['chapter']:02d}", f"{source}:{first}-{last}",
                         body, colophon_lines(sources), comment, pager_html(order, at[c["file"]]))
        out[c["file"]] = page.encode("utf-8")

    # 뒷붙이
    for b, p in zip(imp["back"], parsed["back"]):
        bw = f"{where} 의 뒷붙이 {b['title']}"
        fence_cites(p["blocks"], b.get("fences", []), bw)
        comment = (f"  press/build.py 가 {source} 의 {p['first']}–{p['last']}행(뒷붙이)에서 찍었다.\n"
                   "  손으로 고치지 않는다. 고칠 것은 원고, 조판 지시서, press/markdown.py, static/book.css 다.")
        page = book_page(book, order[at[b["file"]]][1], b["file"][:-5], f"{source}:{p['first']}-{p['last']}", prose(p["blocks"]),
                         colophon_lines([("원고", source, f" {p['first']}–{p['last']}행", source_sha)]), comment,
                         pager_html(order, at[b["file"]]))
        out[b["file"]] = page.encode("utf-8")

    # 부록
    for a in imp["appendices"]:
        aw = f"{where} 의 {a['label']}"
        head = f"{a['label']} {a['title']}"
        if "sources" in a:
            body, sources = appendix_sources(a["sources"], aw)
            what = "예시 파일을 글자 그대로 실었다"
        else:
            body, sources = appendix_demo(a["demo"], aw, legend)
            what = "데모의 아홉 명령을 네이티브 CLI 로 돌려 교정지로 실었다. 교정지는 demo_output.txt 의 그 토막과 같다"
        body = f'<h1><span class="no chap">{html_escape(a["label"])}</span> {html_escape(a["title"])}</h1>\n' + body
        comment = (f"  press/build.py 가 manuscript/imposition.json 의 {a['label']}({what}).\n"
                   "  손으로 고치지 않는다. 고칠 것은 조판 지시서, press/build.py, static/book.css 다.")
        page = book_page(book, head, a["file"][:-5], ",".join(s[1] for s in sources), body, colophon_lines(sources),
                         comment, pager_html(order, at[a["file"]]), article_class="wrap prose appendix")
        out[a["file"]] = page.encode("utf-8")

    # 새 글
    for f, (title, body, src, sha, _ids) in written.items():
        kind = "앞붙이" if any(w["file"] == f for w in imp.get("front", [])) else "장 앞의 별지"
        comment = (f"  press/build.py 가 {src}({kind}의 새 글. 설계 6.5절)과 manuscript/imposition.json 에서 찍었다.\n"
                   "  손으로 고치지 않는다. 고칠 것은 그 글(문장은 사용자가 승인한다), 조판 지시서, press/markdown.py, static/book.css 다.")
        page = book_page(book, title, f[:-5], src, body, colophon_lines([("글", src, "", sha)] + writing_sources.get(f, [])), comment,
                         pager_html(order, at[f]), article_class="wrap prose writing")
        out[f] = page.encode("utf-8")

    # 차례
    ct = imp["contents"]
    items = []
    for f, name in order[1:]:
        sub = ""
        here = sorted(x for x in exercise_list if x[2] == f)
        if here:
            # 연습마다 그 머리(지시문)로 가는 고리. 잠금은 없다(어느 연습이든 여기서 바로 연다). 마친 연습의 ✓는 static/book.js 가 붙인다
            sub = '<ol class="exercises">' + "".join(
                f'<li data-exercise="{n}"><a href="{html_escape(pf)}#{html_escape(fg)}">연습 {n}. {html_escape(t)}</a></li>'
                for n, t, pf, fg in here) + "</ol>"
        items.append(f'<li><a href="{html_escape(f)}">{html_escape(name)}</a>{sub}</li>')
    others = {}
    for k, o in enumerate(ct["others"]):
        need_keys(o, ("href", "title", "about"), ("href", "title", "about"), f"{where} 의 contents 의 others {k + 1}")
        others[o["href"]] = (f'<li><a href="{html_escape(o["href"])}">{html_escape(o["title"])}</a>'
                             f'<span>{markdown.inline(o["about"], 0, strong=True)}</span></li>')
    grouped = [h for g in ct["others_groups"] for h in g["hrefs"]]
    if sorted(grouped) != sorted(others):
        raise BuildError(f"{where} 의 contents: others_groups 의 쪽과 others 의 쪽이 다릅니다.")
    st = ct["start"]
    need_keys(st, ("title", "about", "items"), ("title", "about", "items"), f"{where} 의 contents 의 start")
    doors = "".join(f'<li><a href="{html_escape(o["href"])}">{html_escape(o["title"])}</a><span>{html_escape(o["about"])}</span></li>'
                    for o in st["items"])
    start = (f'<aside class="start" aria-labelledby="start-h"><h2 id="start-h">{html_escape(st["title"])}</h2>'
             f'<p>{html_escape(st["about"])}</p><ul>{doors}</ul></aside>\n')
    title = parsed["title"]
    body = (f'<p class="imprint">{html_escape(ct["imprint"])}</p>\n<h1>{title["html"]}</h1>\n'
            f'<p class="stamp">{html_escape(ct["stamp"])}</p>\n'
            + prose(parsed["front"], {k: [n] for k, n in notes.get("index.html", [])})
            + "\n" + start
            + f'<nav class="toc book-toc" role="doc-toc" aria-label="차례"><ol>{"".join(items)}</ol></nav>\n'
            f'<p class="lede">{markdown.inline(ct["lede"], 0, strong=True)}</p>\n'
            f'<h2>{html_escape(ct["others_title"])}</h2>\n'
            + "\n".join(f'<h3>{html_escape(g["title"])}</h3>\n<ol class="others">{"".join(others[h] for h in g["hrefs"])}</ol>'
                        for g in ct["others_groups"]))
    front_last = (parsed["chapters"][0]["first"] - 1) if parsed["chapters"] else 1
    while front_last > 1 and text.split("\n")[front_last - 1] == "":
        front_last -= 1
    comment = (f"  press/build.py 가 {source} 의 1–{front_last}행(쪽 머리와 앞붙이)과 manuscript/imposition.json 의 contents 에서 찍었다.\n"
               "  손으로 고치지 않는다. 고칠 것은 원고, 조판 지시서, press/markdown.py, static/book.css 다.")
    page = book_page(book, "차례", "contents", f"{source}:1-{front_last}", body,
                     colophon_lines([("원고", source, f" 1–{front_last}행", source_sha)]), comment,
                     pager_html(order, 0), article_class="wrap prose contents")
    out["index.html"] = page.encode("utf-8")

    # 판권
    cf = imp["colophon"]
    comment = ("  press/build.py 가 찍은 판권이다. 빌드 시각은 찍지 않는다(설계 8.2절).\n"
               "  손으로 고치지 않는다. 고칠 것은 조판 지시서, press/build.py, static/book.css 다.")
    page = book_page(book, cf["title"], "colophon", rel(IMPOSITION), colophon_body(imp, source, source_sha, cf["title"]),
                     None, comment, pager_html(order, at[cf["file"]]), article_class="wrap prose imprint-page")
    out[cf["file"]] = page.encode("utf-8")
    return {f: out[f] for f, _n in order}


# ───────────────────────── 연습 (5단계, PG-07b) ─────────────────────────
#
# 연습 하나가 lessons/exNN-이름/lesson.json 하나다(설계 6.1절). 빌드는 이것을 읽어 다음을 한다.
#   시작 파일  files 의 파일마다 goethe-lang/prototype 의 원본(from)에 치환(replace: [[옛 글, 새 글], …], 옛 글은 원본에 한 번)을
#              적용해 짓는다. 사본을 두지 않는다
#   자리       slots 는 살아 있는 도판의 자리와 같은 꼴이다(행, 낱말, 수). 낱말과 수는 below 를 적으면 그 글이 든 줄 아래에서
#              find 가 든 첫 줄을 찾는다(같은 글의 줄이 여럿일 때. 연습 6 의 I1 의 requires 줄)
#   명령       runs 는 한 작업(폴더 하나)에서 차례로 돌린다. 격리 실행 층의 출력이 별도 프로세스의 CLI 출력과 같아야 한다
#   채점       pass 와 hints(위에서부터 처음 맞는 것 하나. press/grade.py 의 verdict)
#   문항       quiz(정답 대조. form 이 choose 면 문항마다 보기 하나, mark 면 항목마다 두 값 가운데 하나)
#   빌드의 증명(설계 6.3절 3)
#     시작 상태(자리를 고르지 않은 판, 답하지 않은 문항)는 불합격이다
#     reference(모범 답안)는 합격이고, reference_says 의 줄이 그 출력에 글자 그대로 있다
#     wrong 의 견본마다 fires 의 힌트가 보인다
#     자리와 문항의 전 조합(유한하다)마다 expect 의 첫 맞는 규칙대로다(합격이거나 그 힌트)
#     shell 의 원고 셸 명령을 임시 폴더에서 돌린 파일이 그 자리를 적용한 파일과 바이트까지 같다(설계 6.1절)
#     힌트와 풀이가 따옴표로 인용한 글은 그 힌트가 보이는 모든 조합의 출력에 글자 그대로 있다(설계 6.1절)
#     {{CAP}} 같은 상수는 검사기에서 읽어 채운다. 모르는 상수는 멈춘다
#     연습의 제목과 원고에서 온 물음(ask_from_manuscript)은 원고 11절의 글과 같다
#   book_states 가 참인 연습(연습 6)은 브라우저의 워커가 명령을 다 돌리지 못한다(test --impl 은 구현을 별도 프로세스로 돌리는데
#   Pyodide 에는 프로세스가 없다). 그래서 빌드가 자리의 전 조합을 워커와 같은 함수(slots.plate_job)로 네이티브에서 돌려 그 결과
#   (도판의 조각, 지운 행, 판정)를 도판의 정의(plates.json 의 states)에 싣고, 책은 워커에 묻지 않고 그 조합의 결과를 놓는다.
#   어긋나면 빌드가 멈춘다. 증명한 견본과 문항의 판정표는 site/engine/proofs.json 에 싣는다. 자체 검사(static/selftest.js)가
#   자리가 있는 연습의 견본을 워커로 다시 돌려 견주고(설계 8.4절 selftest 의 (나)), 책(static/book.js)은 문항의 판정을
#   판정표에서 읽는다(문항만 있는 연습은 검사기를 돌리지 않으므로 엔진을 받지 않는다).
#
# 조판 지시서의 장마다 lessons 가 연습의 도판을 붙인다: {"id": "<장>-<번호>", "lesson": 폴더 이름, "after": 붙일 자리,
# "below_list": 참이면 그 문단 다음의 목록 뒤, "hints": 거짓이면 힌트를 싣지 않는다(4장의 도판 4-1 은 연습 3 의 자리를 미리 만져
# 보게 할 뿐이다. 설계 6.4절)}.

LESSONS = os.path.join(PLAYGROUND, "lessons")
LESSON_KEYS = ("_about", "id", "number", "title", "files", "show", "runs", "slots", "quiz", "pass", "hints", "reference",
               "reference_says", "wrong", "expect", "shell", "book_states", "evidence")
LESSON_REQUIRED = ("id", "number", "title", "files", "show", "runs", "slots", "pass", "hints", "reference", "wrong", "expect")
LESSON_SLOT_KEYS = {
    "row": (("kind", "row"), ()),
    "word": (("id", "kind", "file", "find", "old", "choices"), ("below",)),
    "number": (("id", "kind", "file", "find", "old", "min", "max"), ("below",)),
    # 원문 입력(5단계 PG-07e. 연습 7~9). find 가 든 줄부터 count 줄을 독자가 고쳐 쓰거나(연습 7 의 범위 열 줄, 연습 9 의 A1 두 줄),
    # after 가 든 줄이 파일의 끝 줄이면 그 뒤에 독자가 줄을 더한다(연습 8 의 E3 두 줄). 둘 가운데 하나만 적는다
    "text": (("id", "kind", "file", "multiline"), ("find", "count", "after")),
}
TEXT_LABELS = ("start", "reference")   # expect 의 규칙이 원문 입력 자리를 가리키는 이름: 시작 상태의 글, 모범 답안의 글
LESSON_ENTRY_KEYS = ("id", "lesson", "after", "below_list", "hints")
QUOTE = re.compile(r'"([^"\n]+)"')
CONSTANT = re.compile(r"\{\{([A-Z_]+)\}\}")


def lesson_constants():
    """{{이름}} 으로 적는 상수. 검사기에서 읽는다(설계 6.1절). 손으로 적지 않는다."""
    runner.prepare(PROTOTYPE)
    from goethe_lang.model import Model
    return {"CAP": str(Model.CAP)}


def fill_constants(text, where):
    consts = lesson_constants()

    def sub(m):
        if m.group(1) not in consts:
            raise BuildError(f"{where}: 모르는 상수입니다: {{{{{m.group(1)}}}}} (상수: {', '.join(sorted(consts))})")
        return consts[m.group(1)]
    return CONSTANT.sub(sub, text)


def read_lesson(name):
    """lessons/<name>/lesson.json 을 읽어 꼴을 본다. 상수를 채운 사본을 돌려준다."""
    path = os.path.join(LESSONS, name, "lesson.json")
    where = rel(path)
    if not os.path.isfile(path):
        raise BuildError(f"{where}: 연습의 레슨 데이터가 없습니다.")
    les = read_json(path)
    need_keys(les, LESSON_KEYS, LESSON_REQUIRED, where)
    if les["id"] != name or not re.fullmatch(r"ex\d\d-[a-z0-9-]+", name) or les["number"] != int(name[2:4]):
        raise BuildError(f"{where}: id 는 폴더 이름(exNN-이름)이고 number 는 NN 입니다: {les['id']}, {les['number']}")
    for h in les["hints"]:
        need_keys(h, ("id", "when", "say"), ("id", "when", "say"), f"{where} 의 힌트")
        if h["say"] is not None:
            h["say"] = fill_constants(h["say"], f"{where} 의 힌트 {h['id']}")
    try:
        grade.check_grading(lesson_grading(les))
    except grade.GradeError as e:
        raise BuildError(f"{where}: {e}")
    quiz = les.get("quiz")
    if quiz is not None:
        need_keys(quiz, ("form", "ask", "values", "items"), ("form", "items"), f"{where} 의 quiz")
        if quiz["form"] not in ("choose", "mark"):
            raise BuildError(f"{where}: quiz 의 form 은 choose 나 mark 입니다: {quiz['form']}")
        if quiz["form"] == "mark" and (not isinstance(quiz.get("values"), list) or len(quiz["values"]) != 2 or not quiz.get("ask")):
            raise BuildError(f"{where}: mark 꼴의 문항은 물음(ask) 하나와 두 값(values)을 적습니다.")
        ids = []
        for it in quiz["items"]:
            keys = (("id", "ask", "ask_from_manuscript", "options", "answer", "explain") if quiz["form"] == "choose"
                    else ("id", "text", "answer", "explain"))
            need_keys(it, keys, tuple(k for k in keys if k != "ask_from_manuscript"), f"{where} 의 문항")
            opts = item_options(quiz, it)
            if it["answer"] not in opts:
                raise BuildError(f"{where}: 문항 {it['id']} 의 답 {it['answer']} 이(가) 보기에 없습니다.")
            for k in ("ask", "text", "explain"):
                if k in it:
                    it[k] = fill_constants(it[k], f"{where} 의 문항 {it['id']}")
            for o in it.get("options", []):
                need_keys(o, ("key", "text"), ("key", "text"), f"{where} 의 문항 {it['id']} 의 보기")
                o["text"] = fill_constants(o["text"], f"{where} 의 문항 {it['id']}")
            ids.append(it["id"])
        if len(set(ids)) != len(ids):
            raise BuildError(f"{where}: 문항의 id 가 겹칩니다.")
        if quiz.get("ask"):
            quiz["ask"] = fill_constants(quiz["ask"], f"{where} 의 quiz")
    for s in les["slots"]:
        keys, optional = LESSON_SLOT_KEYS.get(s.get("kind"), (None, None))
        if keys is None or not set(keys) <= set(s) or set(s) - set(keys) - set(optional):
            raise BuildError(f"{where}: 자리의 꼴이 틀립니다: {s!r}")
        if s["kind"] == "text" and sorted(set(s) & set(optional)) not in (["count", "find"], ["after"]):
            raise BuildError(f"{where}: 원문 입력 {s.get('id')} 에는 find 와 count, 또는 after 하나만 적습니다: {s!r}")
    return les


def item_options(quiz, it):
    return [o["key"] for o in it["options"]] if quiz["form"] == "choose" else list(quiz["values"])


def lesson_grading(les):
    return {"pass": les["pass"], "hints": [{"id": h["id"], "when": h["when"]} for h in les["hints"]]}


def lesson_files(les, where):
    """시작 파일: 원본에 치환을 적용한 글. {이름: 글}."""
    out = {}
    for name, spec in les["files"].items():
        need_keys(spec, ("from", "replace"), ("from",), f"{where} 의 파일 {name}")
        if not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.-]*", name) or spec["from"] not in example_names():
            raise BuildError(f"{where}: 파일 {name} 의 원본 {spec['from']} 이(가) goethe-lang/prototype 의 예시가 아닙니다.")
        text = read_text(os.path.join(PROTOTYPE, spec["from"]))
        for old, new in spec.get("replace", []):
            if text.count(old) != 1:
                raise BuildError(f"{where}: 파일 {name} 의 치환 {old!r} 이(가) 원본에 {text.count(old)}번 있습니다 (한 번이어야 합니다).")
            text = text.replace(old, new)
        out[name] = text
    return out


def lesson_feature(files, name, where):
    """작업 폴더에 시작 파일을 쓰고 검사기의 파서로 진술을 읽는다(워커와 같은 slots.load_feature)."""
    runner.prepare(PROTOTYPE)
    with tempfile.TemporaryDirectory(prefix="goethe-lesson-") as d:
        for n, t in files.items():
            with open(os.path.join(d, n), "w", encoding="utf-8", newline="") as f:
                f.write(t)
        feat = slots.load_feature(d, name)
    if feat is None:
        raise BuildError(f"{where}: 검사기가 {name} 을(를) 읽지 못합니다.")
    return feat


def lesson_slot_specs(les, files, feat, where):
    """lesson.json 의 자리를 press/slots.py 의 정의로 바꾼다. 행은 파서가 읽은 행의 줄이고, 낱말과 수는 find 가 든 줄이다."""
    show = les["show"]["file"]
    by_id = {str(r["id"]): r for r in feat.rows}
    out = []
    for d in les["slots"]:
        if d["kind"] == "row":
            r = by_id.get(d["row"])
            if r is None or r.get("line") is None:
                raise BuildError(f"{where}: 지울 수 있는 행 {d['row']} 이(가) 진술에 없습니다.")
            out.append({"id": f"row{d['row']}", "kind": "row", "file": show, "row": d["row"], "line": r["line"],
                        "text": files[show].split("\n")[r["line"] - 1]})
            continue
        if d["file"] not in files:
            raise BuildError(f"{where}: 자리 {d['id']} 의 파일 {d['file']} 이(가) 연습의 파일에 없습니다.")
        lines = files[d["file"]].split("\n")
        if d["kind"] == "text":
            out.append(lesson_text_spec(d, lines, where))
            continue
        if "below" in d:
            tops = [k for k, t in enumerate(lines) if d["below"] in t]
            if len(tops) != 1:
                raise BuildError(f"{where}: 자리 {d['id']} 의 below {d['below']!r} 이(가) 든 줄이 {len(tops)}개입니다 (하나여야 합니다).")
            hits = [k for k in range(tops[0] + 1, len(lines)) if d["find"] in lines[k]][:1]
        else:
            hits = [k for k, t in enumerate(lines) if d["find"] in t]
        if len(hits) != 1:
            raise BuildError(f"{where}: 자리 {d['id']} 의 {d['find']!r} 이(가) 든 줄이 {len(hits)}개입니다 (하나여야 합니다).")
        k = hits[0]
        text = lines[k]
        if d["find"].count(d["old"]) != 1:
            raise BuildError(f"{where}: 자리 {d['id']} 의 old {d['old']!r} 이(가) find 에 한 번 있어야 합니다.")
        spec = {"id": d["id"], "kind": d["kind"], "file": d["file"], "line": k + 1, "text": text,
                "at": text.index(d["find"]) + d["find"].index(d["old"]), "old": d["old"]}
        spec.update({"choices": d["choices"]} if d["kind"] == "word" else {"min": d["min"], "max": d["max"]})
        out.append(spec)
    try:
        slots.check_specs(out)
    except slots.SlotError as e:
        raise BuildError(f"{where}: {e}")
    return out


def lesson_text_spec(d, lines, where):
    """원문 입력의 자리 정의(press/slots.py 의 text). find 는 그 글이 든 줄(꼭 하나)부터 count 줄을 고쳐 쓰는 자리이고, after 는
    그 글이 든 줄(꼭 하나)이 파일의 끝 줄일 때 그 뒤에 줄을 더하는 자리다. 더하는 자리는 원문의 끝 줄바꿈 뒤의 빈 줄(split 의 마지막
    빈 글)을 고쳐 쓰는 자리로 둔다. press/slots.py 의 원문 입력은 있는 줄을 바꾸는 꼴뿐이어서, 그 꼴을 고치지 않고 줄을 더하는
    길이다. 시작 상태의 글은 빈 글이고(고치지 않은 것), 독자가 쓴 글이 그 빈 줄을 바꾼다(파일 끝의 줄바꿈은 독자의 글이 정한다)."""
    if sorted(k for k in ("find", "count", "after") if k in d) not in (["count", "find"], ["after"]):
        raise BuildError(f"{where}: 원문 입력 {d['id']} 에는 find 와 count, 또는 after 하나만 적습니다: {d!r}")
    key = "find" if "find" in d else "after"
    hits = [k for k, t in enumerate(lines) if d[key] in t]
    if len(hits) != 1:
        raise BuildError(f"{where}: 자리 {d['id']} 의 {key} {d[key]!r} 이(가) 든 줄이 {len(hits)}개입니다 (하나여야 합니다).")
    k = hits[0]
    if key == "find":
        n = d["count"]
        if not isinstance(n, int) or isinstance(n, bool) or n < 1 or k + n > len(lines) or (not d["multiline"] and n != 1):
            raise BuildError(f"{where}: 자리 {d['id']} 의 count 가 올바르지 않습니다: {n!r}")
        return {"id": d["id"], "kind": "text", "file": d["file"], "line": k + 1, "lines": lines[k:k + n], "multiline": d["multiline"]}
    if k != len(lines) - 2 or lines[-1] != "":
        raise BuildError(f"{where}: 자리 {d['id']} 의 after 는 끝 줄바꿈으로 끝나는 파일의 끝 줄이어야 합니다(줄을 더하는 자리).")
    return {"id": d["id"], "kind": "text", "file": d["file"], "line": k + 2, "lines": [""], "multiline": d["multiline"]}


def text_start(spec):
    return {"text": "\n".join(spec["lines"])}


def resolve_value(spec, value, where):
    """lesson.json 의 자리 값을 press/slots.py 의 값으로 옮긴다. 원문 입력에는 {"edit": [[옛 글, 새 글], …]} 을 적을 수 있다: 시작
    상태의 글에서 옛 글(꼭 한 번 있어야 한다)을 새 글로 차례로 바꾼 {"text": …} 이다(설계 6.1절의 치환과 같은 꼴)."""
    if spec["kind"] != "text" or not isinstance(value, dict) or "edit" not in value:
        return value
    if set(value) != {"edit"} or not isinstance(value["edit"], list):
        raise BuildError(f"{where}: 원문 입력 {spec['id']} 의 값은 {{\"text\": 글}} 이나 {{\"edit\": [[옛 글, 새 글], …]}} 입니다: {value!r}")
    text = text_start(spec)["text"]
    for pair in value["edit"]:
        if not (isinstance(pair, list) and len(pair) == 2 and all(isinstance(x, str) for x in pair)):
            raise BuildError(f"{where}: 원문 입력 {spec['id']} 의 edit 는 [옛 글, 새 글] 의 목록입니다: {pair!r}")
        old, new = pair
        if text.count(old) != 1:
            raise BuildError(f"{where}: 원문 입력 {spec['id']} 의 edit {old!r} 이(가) 시작 상태의 글에 {text.count(old)}번 있습니다 (한 번이어야 합니다).")
        text = text.replace(old, new)
    return {"text": text}


def resolve_slots(specs, chosen, where):
    by_id = {s["id"]: s for s in specs}
    return {k: resolve_value(by_id[k], v, where) if k in by_id else v for k, v in (chosen or {}).items()}


def resolve_lesson(les, specs, where):
    """reference, wrong, evidence 의 자리 값을 press/slots.py 의 값으로 옮긴 사본."""
    out = dict(les)
    out["reference"] = dict(les["reference"], slots=resolve_slots(specs, les["reference"].get("slots", {}), where))
    out["wrong"] = [dict(w, slots=resolve_slots(specs, w.get("slots", {}), where)) for w in les["wrong"]]
    return out


def text_labels(specs, les):
    """원문 입력 자리마다 expect 가 가리키는 이름의 값: {자리 id: {"start": 시작 상태의 글, "reference": 모범 답안의 글}}."""
    ref = les["reference"].get("slots", {})
    return {s["id"]: {"start": text_start(s), "reference": ref.get(s["id"], text_start(s))} for s in specs if s["kind"] == "text"}


def slot_values(spec, labels=None):
    """자리 하나가 받는 값 전부(유한하다). 첫 값이 원문 그대로다. 원문 입력은 끝이 없으므로 전 조합에는 시작 상태의 글과 모범
    답안의 글만 넣는다(labels. 나머지 글은 견본이 증명한다)."""
    if spec["kind"] == "row":
        return [{"deleted": False}, {"deleted": True}]
    if spec["kind"] == "word":
        return [{"choice": spec["old"]}] + [{"choice": c} for c in spec["choices"] if c != spec["old"]]
    if spec["kind"] == "text":
        lab = (labels or {}).get(spec["id"], {})
        start = text_start(spec)
        ref = lab.get("reference", start)
        return [start] + ([ref] if ref != start else [])
    return [{"value": int(spec["old"])}] + [{"value": v} for v in range(spec["min"], spec["max"] + 1) if v != int(spec["old"])]


def all_states(specs, quiz, labels=None):
    """자리와 문항의 전 조합. [{"slots": {id: 값}, "quiz": {문항: 답}}]."""
    import itertools
    axes = [(("slots", s["id"]), slot_values(s, labels)) for s in specs]
    if quiz is not None:
        axes += [(("quiz", it["id"]), item_options(quiz, it)) for it in quiz["items"]]
    out = []
    for combo in itertools.product(*[vals for _k, vals in axes]):
        st = {"slots": {}, "quiz": {}}
        for (kind, key), v in zip([k for k, _v in axes], combo):
            st[kind][key] = v
        out.append(st)
    return out


def rule_matches(match, state, labels=None):
    need_keys(match, ("slots", "quiz"), (), "expect 의 match")
    for kind in ("slots", "quiz"):
        for key, want in match.get(kind, {}).items():
            got = state[kind].get(key)
            if kind == "slots" and key in (labels or {}):
                # 원문 입력: "start"(시작 상태의 글)나 "reference"(모범 답안의 글), 또는 그 목록
                names = want if isinstance(want, list) else [want]
                if any(n not in TEXT_LABELS for n in names):
                    raise BuildError(f"expect 의 원문 입력 {key} 은(는) {', '.join(TEXT_LABELS)} 로 가리킵니다: {want!r}")
                if got not in [labels[key][n] for n in names]:
                    return False
            elif kind == "slots":
                for f, v in want.items():
                    if (got or {}).get(f) not in (v if isinstance(v, list) else [v]):
                        return False
            elif got not in (want if isinstance(want, list) else [want]):
                return False
    return True


def quiz_key(quiz, answers):
    """판정표의 열쇠: 문항의 차례대로 답을 '|' 로 잇는다. 답하지 않은 문항이 있으면 None 이다."""
    if quiz is None or any(it["id"] not in answers for it in quiz["items"]):
        return None
    return "|".join(answers[it["id"]] for it in quiz["items"])


def manuscript_lesson(blocks, les, where):
    """원고 11절의 그 연습: 제목 문단과, 원고에서 온 물음이 그 연습의 목록에 글자 그대로 있는지 본다."""
    head = f"**연습 {les['number']}. {les['title']}.**"
    k = [i for i, b in enumerate(blocks) if b["kind"] == "paragraph" and b["text"].startswith(head)]
    if len(k) != 1:
        raise BuildError(f"{where}: 원고에 {head!r} 로 시작하는 문단이 {len(k)}개입니다 (하나여야 합니다).")
    quiz = les.get("quiz")
    asks = [it for it in (quiz or {}).get("items", []) if it.get("ask_from_manuscript")]
    if asks:
        nxt = blocks[k[0] + 1] if k[0] + 1 < len(blocks) else None
        texts = [i["text"] for i in nxt["items"]] if nxt and nxt["kind"] == "list" and nxt.get("ordered") else []
        if len(texts) != len(asks):
            raise BuildError(f"{where}: 원고의 연습 {les['number']} 뒤의 번호 목록이 물음 {len(asks)}개와 맞지 않습니다.")
        for n, (it, t) in enumerate(zip(asks, texts), 1):
            if it["ask"] != t:
                raise BuildError(f"{where}: 문항 {it['id']} 의 물음이 원고의 연습 {les['number']} 의 {n}번 물음과 다릅니다: {it['ask']!r}")
    return k[0]


_LESSON_RUNS = {}


_LESSON_CLI = {}


def lesson_cli(files, argvs):
    """연습의 명령들을 별도 프로세스의 CLI 로 돌린 출력. 같은 파일과 명령과 검사기면 한 프로세스에서 한 번만 돈다."""
    tree = engine_tree()
    key = sha256(dump_json({"files": {k: sha256(v.encode("utf-8")) for k, v in sorted(files.items())}, "argvs": argvs,
                            "tree": {k: sha256(v) for k, v in tree.items()}}))
    if key not in _LESSON_CLI:
        _LESSON_CLI[key] = cli_run(tree, files, argvs)
    return _LESSON_CLI[key]


def lesson_state_run(plate, state, root, quiz=None):
    """조합 하나를 워커와 같은 함수(slots.plate_job)로 네이티브에서 돈다. 같은 도판과 조합(과 문항의 답)이면 한 번만 돈다.

    열쇠에서 printed·printed_prior(자리 없는 판의 교정지 글)와 states(조합의 결과)는 뺀다. 모두 같은 도판에서 이 함수가 낸
    것이어서 도판을 가르지 않는다. printed 는 고친 판의 교정지에 달라진 줄을 표시하는 데만 쓰이고, 자리 없는 판을 처음 돌린 뒤에
    채워진다. quiz 는 워커의 요청에 싣는 문항의 답이다(PG-18)."""
    key = sha256(dump_json({"plate": {k: v for k, v in plate.items() if k not in ("printed", "printed_prior", "states")},
                            "state": state}))
    if key not in _LESSON_RUNS:
        _LESSON_RUNS[key] = slots.plate_job(plate, state, root)
    j = _LESSON_RUNS[key]
    if not quiz or plate.get("grading") is None:
        return j
    # 문항의 답만 다른 조합은 명령을 다시 돌리지 않고 같은 결과를 그 답으로 다시 채점한다(워커의 slots._REUSE 와 같은 셈).
    # 자리와 문항이 함께 있는 연습의 채점은 진술의 구조({source: …})를 쓰지 않는다(proof_of 가 막는다)
    return dict(j, lesson=grade.verdict(plate["grading"], j["runs"], None, quiz))


def proof_of(les, plate, specs, static_runs, where):
    """빌드의 증명(설계 6.3절 3). 증명한 견본과 판정표 {samples, table, states, shown, pool} 를 돌려준다.

    plate 가 있으면(자리가 있는 연습) 조합마다 slots.plate_job 을 돌린다. 없으면 static_runs(자리 없이 한 번 돈 명령들)에 문항의
    답만 바꿔 채점한다. 자리와 문항이 함께 있는 연습(연습 7, 9. PG-07e)은 워커가 돌린 명령의 결과에 문항의 답을 더해 같은 채점을
    다시 평가한다(명령은 자리마다 한 번 돈다. 워커의 요청에 문항의 답을 싣는 것은 PG-18 이고, 같은 채점이다). 원문 입력이 있는 연습은 독자가 읽지 못하는 글을 쓸 수 있으므로 종료 코드 2 를
    받는다(그 판정도 힌트로 증명한다). pool 은 증명에서 돈 모든 출력이다(문항의 풀이가 인용한 문구를 견준다)."""
    grading = lesson_grading(les)
    quiz = les.get("quiz")
    labels = text_labels(specs, les)
    unread_ok = any(s["kind"] == "text" for s in specs)
    shown = {}   # 힌트 id → 그 힌트가 보인 조합들의 출력(따옴표 인용을 견준다)
    pool = ["\n".join(r["stdout"] for r in static_runs)]

    def judge(state):
        if plate is not None:
            with tempfile.TemporaryDirectory(prefix="goethe-lesson-") as root:
                try:
                    j = lesson_state_run(plate, state["slots"], root)
                except slots.SlotError as e:
                    raise BuildError(f"{where}: {e}")
            runs, v = j["runs"], j["lesson"]
            if any(r["crash"] or r["exit"] not in ((0, 1, 2) if unread_ok else (0, 1)) for r in runs):
                raise BuildError(f"{where}: 조합 {dump_json(state).decode()} 에서 명령이 진술을 읽지 못합니다.")
            if quiz is not None:
                try:
                    v = grade.verdict(grading, runs, None, state["quiz"])
                except grade.GradeError as e:
                    raise BuildError(f"{where}: 자리와 문항이 함께 있는 연습의 채점은 진술의 구조({{source: …}})를 쓰지 않습니다: {e}")
        else:
            runs = static_runs
            try:
                v = grade.verdict(grading, runs, None, state["quiz"])
            except grade.GradeError as e:
                raise BuildError(f"{where}: {e}")
        got = "pass" if v["pass"] else v["hint"]
        out = "\n".join(r["stdout"] for r in runs)
        if got not in (None, "pass"):
            shown.setdefault(got, []).append(out)
        pool.append(out)
        return got, runs

    states = all_states(specs, quiz, labels)
    table = {}
    for st in states:
        got, _runs = judge(st)
        rule = next((r for r in les["expect"] if rule_matches(r["match"], st, labels)), None)
        if rule is None:
            raise BuildError(f"{where}: 조합 {dump_json(st).decode()} 에 맞는 expect 의 규칙이 없습니다(전 조합을 덮어야 합니다).")
        if rule["is"] != got:
            raise BuildError(f"{where}: 조합 {dump_json(st).decode()} 의 판정이 {got} 입니다 (expect 는 {rule['is']}).")
        k = quiz_key(quiz, st["quiz"])
        if k is not None and plate is None:
            table[k] = got
    if plate is not None and quiz is not None:
        # 자리가 있는 연습의 문항(도판 아래의 문항 도판)은 문항만으로 판정하지 않는다. 합격은 자리의 결과와 문항의 답을 함께 보아야
        # 하는데, 쪽의 문항 도판(static/book.js 의 Quiz)은 도판의 자리를 보지 않기 때문이다. 그래서 판정표의 값을 모두 null 로 둔다.
        # 그 도판의 [답 내기]는 이 표를 받지 않고 풀이만 편다(진행 표시도 남기지 않는다). 힌트와 합격은 위의 도판이 보인다(PG-24)
        table = {quiz_key(quiz, st["quiz"]): None for st in all_states([], quiz)}
    samples = []

    def sample(name, state, want, says=()):
        full = {"slots": state.get("slots", {}), "quiz": state.get("quiz", {})}
        # 견본의 문항의 답은 그 연습의 문항과 보기여야 한다(틀리게 적은 답이 '답하지 않음'과 같은 판정으로 조용히 지나가지 않게)
        opts = {it["id"]: item_options(quiz, it) for it in quiz["items"]} if quiz is not None else {}
        if not isinstance(full["quiz"], dict) or any(k not in opts or v not in opts[k] for k, v in full["quiz"].items()):
            raise BuildError(f"{where}: 견본 {name} 의 문항의 답이 그 연습의 문항과 보기에 없습니다: {full['quiz']!r}")
        got, runs = judge(full)
        if want == "fail":
            if got == "pass":
                raise BuildError(f"{where}: 시작 상태가 합격입니다(불합격이어야 합니다).")
        elif got != want:
            raise BuildError(f"{where}: 견본 {name} 의 판정이 {got} 입니다 ({want} 이어야 합니다).")
        text = "\n".join(r["stdout"] for r in runs)
        for line in says:
            if line not in text:
                raise BuildError(f"{where}: 모범 답안의 출력에 {line!r} 이(가) 없습니다.")
        samples.append({"name": name, "slots": full["slots"], "quiz": full["quiz"], "exits": [r["exit"] for r in runs],
                        "stdout": runs[-1]["stdout"] if runs else "", "is": got})

    sample("시작 상태", {}, "fail")
    sample("모범 답안", les["reference"], "pass", les.get("reference_says", []))
    for w in les["wrong"]:
        need_keys(w, ("name", "slots", "quiz", "fires", "browser"), ("name", "fires"), f"{where} 의 wrong")
        if w.get("browser", "cut") != "cut":
            raise BuildError(f"{where}: wrong 의 browser 는 \"cut\" 하나입니다: {w['browser']!r}")
        sample(w["name"], w, w["fires"])
    names = [s["name"] for s in samples]
    if len(set(names)) != len(names):
        raise BuildError(f"{where}: 견본의 이름이 겹칩니다.")
    # 따옴표 인용: 힌트가 보인 모든 조합의 출력에 글자 그대로 있어야 한다
    for h in les["hints"]:
        for quote in QUOTE.findall(h["say"] or ""):
            outs = shown.get(h["id"])
            if not outs:
                raise BuildError(f"{where}: 힌트 {h['id']} 가 인용한 {quote!r} 을(를) 견줄 출력이 없습니다(그 힌트가 보이는 조합이 없습니다).")
            for o in outs:
                if quote not in o:
                    raise BuildError(f"{where}: 힌트 {h['id']} 가 인용한 {quote!r} 이(가) 그 힌트가 보이는 출력에 없습니다.")
    return {"samples": samples, "table": table, "states": len(states), "shown": sorted(shown), "pool": pool}


def check_explains(les, pool, where):
    """문항의 풀이가 따옴표로 인용한 검사기의 문구는 증명에서 돈 출력(시작 상태, 전 조합, 견본)이나 evidence 의 출력 가운데 하나에
    글자 그대로 있어야 한다. 문항만 있는 연습에서는 증명에서 돈 출력이 곧 자리 없이 돈 명령의 출력이다."""
    for it in (les.get("quiz") or {}).get("items", []):
        for quote in QUOTE.findall(it["explain"]):
            if not any(quote in o for o in pool):
                raise BuildError(f"{where}: 문항 {it['id']} 의 풀이가 인용한 {quote!r} 이(가) 연습의 명령 출력에 없습니다.")


EVIDENCE_KEYS = ("name", "replace", "says")


def lesson_evidence(les, files, where):
    """풀이가 말하는 검사기의 출력 가운데 자리로 닿지 않는 것(연습 9 의 문항 2 의 보기 ②: 10행의 끝을 ignored 로 바꾼 사본)의 증거.
    시작 파일에 replace([파일, 옛 글, 새 글]. 옛 글은 꼭 한 번)를 걸어 연습의 명령을 돌리고, says 의 줄이 그 출력에 글자 그대로
    있는지 본다. 돌린 출력의 목록을 돌려준다(문항의 풀이가 인용한 문구를 견준다)."""
    outs = []
    for n, ev in enumerate(les.get("evidence", []), 1):
        ew = f"{where} 의 evidence {n}"
        need_keys(ev, EVIDENCE_KEYS, EVIDENCE_KEYS, ew)
        says = ev["says"]
        if not isinstance(says, list) or not says or not all(isinstance(x, str) and x.strip() for x in says):
            raise BuildError(f"{ew}: says 는 비지 않은 글의 비지 않은 목록입니다: {says!r}")
        if not isinstance(ev["replace"], list) or not ev["replace"]:
            raise BuildError(f"{ew}: replace 는 [파일, 옛 글, 새 글] 의 비지 않은 목록입니다.")
        fs = dict(files)
        for item in ev["replace"]:
            if not (isinstance(item, list) and len(item) == 3 and all(isinstance(x, str) for x in item) and item[0] in fs and item[1]):
                raise BuildError(f"{ew}: replace 는 [파일, 옛 글, 새 글] 의 목록입니다: {item!r}")
            name, old, new = item
            if fs[name].count(old) != 1:
                raise BuildError(f"{ew}: {name} 에 {old!r} 이(가) {fs[name].count(old)}번 있습니다 (한 번이어야 합니다).")
            fs[name] = fs[name].replace(old, new)
        out = "\n".join(r["stdout"] for r in lesson_cli(fs, les["runs"]))
        for line in ev["says"]:
            if line not in out:
                raise BuildError(f"{ew}: {ev['name']} 의 출력에 {line!r} 이(가) 없습니다.")
        outs.append(out)
    return outs


def state_key(specs, chosen):
    """book_states 의 열쇠: 자리의 차례대로 고른 값(없으면 원문 그대로의 값)을 JSON 으로 적어 '|' 로 잇는다(static/book.js 와 같다)."""
    return "|".join(json.dumps(chosen.get(s["id"], slot_values(s)[0]), ensure_ascii=False, separators=(",", ":")) for s in specs)


def check_shell(les, files, specs, where):
    """원고의 셸 명령(설계 6.1절)을 시작 파일을 둔 임시 폴더에서 돌리고, 만든 파일이 그 자리를 적용한 파일과 바이트까지 같은지 본다."""
    for sh in les.get("shell", []):
        need_keys(sh, ("cmd", "makes", "is", "slots", "from_original"), ("cmd", "makes", "is", "slots"), f"{where} 의 shell")
        want = slots.apply(files, specs, resolve_slots(specs, sh["slots"], where))[sh["is"]]
        # from_original: 원고의 명령이 원본(치환 전)에 걸리는 연습(연습 7 의 sed 는 small.world 에서 ex7.world 를, 연습 9 의 sed 는
        # place_order.goethe 에서 ex9.goethe 를 짓는다). 그때 임시 폴더에는 연습의 파일마다 치환 전의 원본을 둔다
        put = ({n: read_text(os.path.join(PROTOTYPE, les["files"][n]["from"])) for n in files} if sh.get("from_original") else files)
        with tempfile.TemporaryDirectory(prefix="goethe-shell-") as d:
            for n, t in put.items():
                with open(os.path.join(d, n), "w", encoding="utf-8", newline="") as f:
                    f.write(t)
            p = subprocess.run(["sh", "-c", sh["cmd"]], cwd=d, capture_output=True, timeout=60)
            if p.returncode != 0:
                raise BuildError(f"{where}: 원고의 셸 명령이 실패합니다 ({p.returncode}): {sh['cmd']}")
            got = read_bytes(os.path.join(d, sh["makes"]))
        if got != want.encode("utf-8"):
            raise BuildError(f"{where}: 원고의 셸 명령 {sh['cmd']!r} 이(가) 만든 {sh['makes']} 이(가) 자리를 적용한 {sh['is']} 와 다릅니다.")


def inline_html(text):
    # 연습의 글(힌트, 문항, 풀이)은 원고와 같은 규칙으로 읽는다: 링크가 될 수 없는 대괄호 한 쌍은 글자 그대로다(힌트 8-2 의 [현재 진술])
    return markdown.inline(text, 0, brackets=True)


def lesson_html(entry, exercises, where, live=None, proofs=None, legend=None):
    """조판 지시서의 lessons 항목 하나. (HTML, 출처 [(이름, 경로, 범위, sha256)]) 을 돌려준다. exercises 는 원고 11절의 블록이다
    (연습의 제목과 원고에서 온 물음을 견준다)."""
    need_keys(entry, LESSON_ENTRY_KEYS, ("id", "lesson", "after"), where)
    les = read_lesson(entry["lesson"])
    lw = f"{where}의 연습 {les['number']}({rel(os.path.join(LESSONS, les['id'], 'lesson.json'))})"
    with_hints = entry.get("hints", True)
    fid = f"fig-{entry['id']}"
    files = lesson_files(les, lw)
    show = les["show"]
    argvs = les["runs"]
    for a in argvs:
        if not a or a[0] not in COMMANDS:
            raise BuildError(f"{lw}: 모르는 명령입니다: {a!r}")
    srcs = [("연습의 레슨 데이터", rel(os.path.join(LESSONS, les["id"], "lesson.json")), "",
             sha256(read_bytes(os.path.join(LESSONS, les["id"], "lesson.json"))))]
    if les["slots"]:
        html_, plate, specs, printed_runs = lesson_plate(les, files, fid, entry["id"], lw, legend,
                                                         lesson_grading(les) if with_hints else None)
        les = resolve_lesson(les, specs, lw)
    else:
        plate, specs = None, []
        printed_runs = figure_runs(files, argvs, lw) if argvs else []
    check_shell(les, files, specs, lw)
    manuscript_lesson(exercises, les, lw)
    grading = lesson_grading(les)
    proof = None
    if with_hints:
        proof = proof_of(les, plate, specs, printed_runs, lw)
        check_explains(les, proof["pool"] + lesson_evidence(les, files, lw), lw)
        start = next(s for s in proof["samples"] if s["name"] == "시작 상태")["is"]
        hints = hints_html(les, fid, start)
    else:
        hints = ""
    if plate is not None:
        if with_hints:
            html_ = _after_verdict(html_, hints)
        if les.get("quiz") is not None:
            html_ += plate_quiz(les, fid)
        if live is not None:
            with tempfile.TemporaryDirectory(prefix="goethe-plate-") as root:
                again = lesson_state_run(plate, {}, root)
            if again["runs"][-1]["stdout"] != plate["printed"]:
                raise BuildError(f"{lw}: 워커가 쓰는 함수로 다시 지은 도판이 인쇄 상태와 다릅니다.")
            # browser: "cut" 인 견본(연습 9 의 "기점 사건을 Submit 으로 바꿈")은 네이티브에서 명령 둘이 약 22초 걸려, 작업 전체에 30초를
            # 걸던 때(PG-07e)에는 책이 브라우저에서 끊었다(2026-11-29 에 잼). PG-18 뒤로 책의 감시 장치는 명령 하나와 질문 뽑기의 변이
            # 하나마다 30초를 건다(static/book.js 의 JOB_LIMIT_MS, 설계 4절). 빌드의 증명에는 그대로 두고, 워커 경로로 다시 돌려 견주는
            # 견본에서는 빼서 cut 에 따로 싣는다. 자체 검사(static/selftest.js 의 writingChecks)가 쪽에서 실제로 찍어 판정이 빌드와 같은지
            # 보고, 그래도 끊기면 "기준 넘음"으로 적는다. 자체 검사는 문항에 정답을 낸 뒤에 찍으므로 기대는 그 답으로 채점한 판정이다
            key_ = {it["id"]: it["answer"] for it in les["quiz"]["items"]} if les.get("quiz") is not None else {}
            cut_names = {w["name"] for w in les["wrong"] if w.get("browser") == "cut"}
            cut_keys = {dump_json(s_["slots"]) for s_ in (proof or {}).get("samples", []) if s_["name"] in cut_names}
            cut = []
            for s_ in (proof or {}).get("samples", []):
                if s_["name"] in cut_names:
                    with tempfile.TemporaryDirectory(prefix="goethe-plate-") as root:
                        v_ = lesson_state_run(plate, s_["slots"], root, key_)["lesson"]
                    cut.append({"id": s_["name"], "slots": s_["slots"], "quiz": key_, "is": "pass" if v_["pass"] else v_["hint"]})
            if proof is not None and les.get("quiz") is not None:
                # 자리와 문항이 함께 있는 연습: 워커의 요청에 문항의 답을 싣는다(PG-18). 견본마다(자리와 답이 같으면 하나) 견준다.
                # 문항에 답하기 전의 모범 답안(그 판정은 "이제 문항이 남았습니다"의 힌트)도 하나 더한다. 자체 검사가 원문 칸에 모범
                # 답안을 쓰고 문항에 답하기 전에 보이는 판정이다
                ref_ = next(s_ for s_ in proof["samples"] if s_["name"] == "모범 답안")
                # (자리와 답이 같은 견본이 있으면 그 이름 대신 이 이름으로 싣는다)
                pool_ = [dict(ref_, name="모범 답안, 문항에 답하기 전", quiz={})] + list(proof["samples"])
                picks, seen = [], set()
                for s_ in pool_:
                    if dump_json(s_["slots"]) in cut_keys:   # 자리가 끊길 수 있는 견본과 같으면 cut 에서 본다
                        continue
                    k_ = dump_json([s_["slots"], s_["quiz"]])
                    if k_ in seen:
                        continue
                    seen.add(k_)
                    with tempfile.TemporaryDirectory(prefix="goethe-plate-") as root:
                        v_ = lesson_state_run(plate, s_["slots"], root, s_["quiz"])["lesson"]
                    got_ = "pass" if v_["pass"] else v_["hint"]
                    if s_["name"] != "모범 답안, 문항에 답하기 전" and got_ != s_["is"]:
                        raise BuildError(f"{lw}: 견본 {s_['name']} 을(를) 워커의 요청(문항의 답을 실음)으로 채점한 판정 {got_} 이 증명({s_['is']})과 다릅니다.")
                    picks.append((s_["name"], s_["slots"], grade.first_is(grading, got_), s_["quiz"]))
            elif proof is not None:
                picks = [(s["name"], s["slots"], grade.first_is(grading, s["is"]), {}) for s in proof["samples"]
                         if dump_json(s["slots"]) not in cut_keys]
            else:   # 힌트를 싣지 않는 도판(4-1): 시작 상태와 모범 답안의 자리만 견준다. 채점은 마지막 명령이 돈 것이다
                ran = {"run": len(argvs) - 1, "path": "exit", "in": [0, 1]}
                picks = [("시작 상태", {}, ran, {}), ("모범 답안", les["reference"].get("slots", {}), ran, {})]
            samples = []
            for name, chosen, expect, answers in picks:
                with tempfile.TemporaryDirectory(prefix="goethe-plate-") as root:
                    j = lesson_state_run(plate, chosen, root, answers)   # 증명에서 이미 돈 조합이다(같은 도판, 같은 자리)
                if grade.evaluate(expect, j["runs"], None, answers or None) is not True:
                    raise BuildError(f"{lw}: 견본 {name} 의 채점이 빌드의 증명과 다릅니다.")
                samples.append({"id": name, "title": name, "slots": chosen, "expect": expect, **({"quiz": answers} if answers else {}),
                                "expected": {"exit": j["runs"][-1]["exit"], "exits": [r["exit"] for r in j["runs"]],
                                             "stdout": j["runs"][-1]["stdout"], "html": j["html"], "struck": j["struck"],
                                             "grade": True, "lesson": j.get("lesson")}})
            if les.get("book_states"):
                plate["states"] = {}
                for st in all_states(specs, None):
                    with tempfile.TemporaryDirectory(prefix="goethe-plate-") as root:
                        j = lesson_state_run(plate, st["slots"], root)
                    plate["states"][state_key(specs, st["slots"])] = {
                        "html": j["html"], "struck": j["struck"], "lesson": j.get("lesson"),
                        "runs": [{"exit": r["exit"]} for r in j["runs"]], "ms": 0}
            live.append(dict({"plate": plate, "samples": samples}, **({"cut": cut} if cut else {})))
    else:
        html_ = quiz_figure(les, files, fid, entry["id"], printed_runs, hints, lw, legend)
    if proofs is not None and with_hints:
        entry_ = {"lesson": les["id"], "number": les["number"], "figure": fid, "plate": plate["id"] if plate else None,
                  "states": proof["states"], "hints": proof["shown"], "samples": proof["samples"], "table": proof["table"]}
        if "quiz" in les:
            # 문항마다의 정답(lesson.json 의 answer). 독해 기록(PG-07f. 설계 7.6절)이 독자가 문항마다 맞게 골랐는지 적는 데 쓴다
            entry_["key"] = {it["id"]: it["answer"] for it in les["quiz"]["items"]}
        proofs.append(entry_)
    return html_, srcs


def plate_quiz(les, fid):
    """자리가 있는 연습의 정답 대조 문항(연습 7, 9. PG-07e). 도판 바로 아래에 문항만 있는 도판(figure.plate.lesson[data-quiz])으로
    놓는다. static/book.js 의 Quiz 가 보기마다 고르는 칸과 [답 내기]를 붙이고, [답 내기]는 접어 둔 풀이를 편다. 판정표의 값이 모두
    null 이어서(proof_of) 힌트와 합격은 이 도판이 아니라 위의 살아 있는 도판이 보인다. 캡션은 두지 않는다(위 도판의 문항이다)."""
    quiz = les["quiz"]
    if quiz["form"] != "choose":
        raise BuildError(f"{les['id']}: 자리가 있는 연습의 문항은 choose 꼴만 받습니다: {quiz['form']}")
    items = [dict(it, ask=inline_html(it["ask"]), explain=inline_html(it["explain"]),
                  options=[dict(o, text=inline_html(o["text"])) for o in it["options"]]) for it in quiz["items"]]
    form = typeset.quiz_html(dict(quiz, ask=None, items=items), f"{fid}-q", les["id"])
    return (f'<figure class="plate lesson" id="{fid}-q" data-quiz="{html_escape(les["id"])}"'
            f' data-src="lessons/{html_escape(les["id"])}">' + form + "</figure>")


def _after_verdict(html_, piece):
    """도판의 판정 줄 바로 뒤에 조각을 넣는다(판정 줄은 하나다)."""
    i = html_.find('<p class="verdict"')
    j = html_.find("</p>", i)
    if i < 0 or html_.count('<p class="verdict"') != 1:
        raise BuildError("도판에서 판정 줄을 하나 찾지 못했습니다.")
    return html_[:j + 4] + piece + html_[j + 4:]


def lesson_plate(les, files, fid, plate_id, where, legend=None, grading=None):
    """자리가 있는 연습의 살아 있는 도판(lifecycle 의 표). (HTML, 도판의 정의, 자리, 명령의 결과) 을 돌려준다.

    인쇄 상태의 명령은 워커와 같은 함수(slots.plate_job)로 한 번 돌리고(그 결과를 증명이 다시 쓴다), 같은 명령을 별도 프로세스의
    CLI 로도 돌려 글자까지 같은지 본다(결정 16). grading 을 주면 도판의 정의에 싣는다(워커가 판정을 돌려준다)."""
    show = les["show"]
    need_keys(show, ("file", "part"), ("file", "part"), f"{where} 의 show")
    if show["part"] != "lifecycle" or show["file"] not in files:
        raise BuildError(f"{where}: 자리가 있는 연습은 연습의 진술 파일의 lifecycle 을 보입니다: {show!r}")
    argvs = les["runs"]
    if not argvs or show["file"] not in argvs[-1]:
        raise BuildError(f"{where}: 마지막 명령이 보이는 진술 {show['file']} 을(를) 읽어야 합니다.")
    feat = lesson_feature(files, show["file"], where)
    specs = lesson_slot_specs(les, files, feat, where)
    plate = {"id": plate_id, "fig": fid, "part": "lifecycle", "feature": show["file"], "argv": argvs[-1], "runs": argvs,
             "files": files, "slots": specs}
    if len(argvs) == 1:
        del plate["runs"]
    elif len(argvs) == 2:
        plate["prior"] = True   # 명령이 둘인 연습(7, 8, 9)은 앞서 돈 명령의 교정지도 싣는다(PG-18. slots.plate_job)
        if legend:
            plate["legend"] = legend   # 그 교정지 머리의 범례 고리(워커가 같은 머리를 짓는다)
    if grading is not None:
        plate["grading"] = grading
    with tempfile.TemporaryDirectory(prefix="goethe-plate-") as root:
        again = lesson_state_run(plate, {}, root)
    runs = again["runs"]
    clis = lesson_cli(files, argvs)
    for got, cli in zip(runs, clis):
        cmd = " ".join(got["argv"])
        if got["exit"] not in (0, 1) or got["crash"]:
            raise BuildError(f"{where}: {cmd} 가 연습의 진술을 읽지 못합니다 (종료 코드 {got['exit']}).")
        if (got["stdout"], got["exit"]) != (cli["stdout"], cli["exit"]) or cli["stderr"]:
            raise BuildError(f"{where}: 격리 실행 층으로 찍은 {cmd} 의 교정지가 CLI 의 출력과 다릅니다.")
    plate["printed"] = runs[-1]["stdout"]
    if plate.get("prior"):
        plate["printed_prior"] = [r["stdout"] for r in runs[:-1]]
    lines = files[show["file"]].split("\n")
    heads = feat.section_lines
    start = heads["lifecycle"]
    end = min([ln for ln in heads.values() if ln > start] + [len(lines) + 1]) - 1
    while end > start and not lines[end - 1].strip():
        end -= 1
    cap = (f'<figcaption>도판 {html_escape(plate_id)} · 연습 {les["number"]} · <code lang="en" translate="no">{html_escape(show["file"])}</code> '
           f'{start}–{end}행 · <code lang="en" translate="no">{html_escape(" ".join(argvs[-1]))}</code></figcaption>')
    marks = slot_marks(specs)
    live_attrs = (f' data-plate="{html_escape(plate_id)}" data-lesson="{html_escape(les["id"])}"'
                  + (' data-states="1"' if les.get("book_states") else "")
                  + f' data-slots="{html_escape(json.dumps(marks, ensure_ascii=False, separators=(",", ":")))}"')
    html_, printed = assemble_figure(fid, cap, feat, lines, start, end, ("lifecycle",), argvs, runs, where,
                                     f"lessons/{les['id']}:{show['file']}", live_attrs, blocks=False, legend=legend,
                                     prior=bool(plate.get("prior")))
    if again["html"] != dict(printed, perror=""):
        diff = [k for k in again["html"] if again["html"].get(k) != dict(printed, perror="").get(k)]
        raise BuildError(f"{where}: 워커가 쓰는 함수로 다시 지은 도판이 인쇄 상태와 다릅니다 ({', '.join(diff)}).")
    return html_, plate, specs, runs


def hint_question(les, hint):
    """힌트의 조건이 고르는 꼴(choose)의 문항 하나만 보면 그 문항의 차례(1 부터), 아니면 None 이다. 문항이 둘 이상인 연습에서만
    번호가 뜻이 있다. 두 값으로 가르는 꼴(mark. 연습 5)은 번호가 곧 답이라 붙이지 않는다(결정 346)."""
    quiz = les.get("quiz")
    if quiz is None or quiz["form"] != "choose" or len(quiz["items"]) < 2:
        return None

    def leaves(cond):
        for op in ("all", "any"):
            if op in cond:
                return [x for c in cond[op] for x in leaves(c)]
        return leaves(cond["not"]) if "not" in cond else [cond.get("quiz")]

    seen = set(leaves(hint["when"]))
    ids = [it["id"] for it in quiz["items"]]
    return ids.index(seen.pop()) + 1 if len(seen) == 1 and seen <= set(ids) else None


def hints_html(les, fid, shown):
    """힌트의 자리. 힌트마다 한 문단이고 shown(인쇄 상태의 판정: 힌트 id, "pass", None)의 것만 보인다. 책(static/book.js)은
    워커나 판정표가 준 판정의 문단을 보이고 나머지를 감출 뿐이다. say 가 null 인 힌트는 문단이 없다(검사기의 글만 보인다)."""
    items = [(h["id"], hint_question(les, h), inline_html(h["say"])) for h in les["hints"] if h["say"] is not None]
    return typeset.hints_html(items, fid, shown)


def quiz_figure(les, files, fid, fig_id, runs, hints, where, legend=None):
    """문항만 있는 연습의 도판(연습 1, 5). 원문과 조판의 두 얼굴(연습 1), 정답 대조 문항, 힌트, 답을 낸 뒤의 결과(연습 5)."""
    show = les["show"]
    quiz = les.get("quiz")
    if quiz is None:
        raise BuildError(f"{where}: 자리가 없는 연습은 정답 대조 문항(quiz)을 둡니다.")
    items = []
    for it in quiz["items"]:
        it2 = dict(it)
        if "ask" in it2:
            it2["ask"] = inline_html(it2["ask"])
        if "text" in it2:
            it2["text"] = inline_html(it2["text"])
        it2["explain"] = inline_html(it2["explain"])
        it2["options"] = [dict(o, text=inline_html(o["text"])) for o in it.get("options", [])]
        items.append(it2)
    form = typeset.quiz_html(dict(quiz, ask=inline_html(quiz["ask"]) if quiz.get("ask") else None, items=items), fid, les["id"])
    parts = []
    face = show.get("face")
    if face == "source":
        need_keys(show, ("face", "file", "also"), ("face", "file"), f"{where} 의 show")
        text = files[show["file"]]
        feat = lesson_feature(files, show["file"], where)
        lines = text.split("\n")
        _f, states, glossary = feature_context(os.path.join(PROTOTYPE, les["files"][show["file"]]["from"]), where)
        typeset_html = typeset.feature_html(feat, lines, f"{fid}-t", glossary=glossary, states=states)
        check_feature_words(feat, lines, typeset_html, where)
        src, n = source_block(text, f"{fid}-src")
        also = []
        for name in show.get("also", []):
            b, m = source_block(files[name], f"{fid}-src-{re.sub(r'[^a-z0-9]+', '-', name.lower())}")
            also.append(f'<p class="fn"><code lang="en" translate="no">{html_escape(name)}</code> 1–{m}행</p>{b}')
        parts.append(typeset.faces_html(fid, f'<p class="fn"><code lang="en" translate="no">{html_escape(show["file"])}</code> 1–{n}행</p>'
                                        + src + "".join(also), typeset_html))
        cap = (f'<figcaption>도판 {html_escape(fig_id)} · 연습 {les["number"]} · <code lang="en" translate="no">{html_escape(show["file"])}</code> '
               f'1–{n}행</figcaption>')
    elif face == "versions":
        need_keys(show, ("face", "after", "sources", "labels"), ("face", "after", "sources", "labels"), f"{where} 의 show")
        parts.append(versions_leaf(les, files, fid, show, where))
        cap = (f'<figcaption>도판 {html_escape(fig_id)} · 연습 {les["number"]} · <code lang="en" translate="no">'
               f'{html_escape(" ".join(les["runs"][-1]))}</code></figcaption>')
    elif face == "result":
        need_keys(show, ("face", "after", "sources"), ("face", "after"), f"{where} 의 show")
        srcs = []
        for name in show.get("sources", []):
            b, m = source_block(files[name], f"{fid}-src-{re.sub(r'[^a-z0-9]+', '-', name.lower())}")
            srcs.append(f'<details class="srcview"><summary><code lang="en" translate="no">{html_escape(name)}</code> 1–{m}행</summary>{b}</details>')
        parts += srcs
        cap = (f'<figcaption>도판 {html_escape(fig_id)} · 연습 {les["number"]} · <code lang="en" translate="no">'
               f'{html_escape(" ".join(les["runs"][-1]))}</code></figcaption>')
    else:
        raise BuildError(f"{where}: 문항만 있는 연습의 show.face 는 source, result, versions 가운데 하나입니다: {face!r}")
    after = ""
    if face in ("result", "versions"):
        r = runs[-1]
        after = ('<div class="after" data-after="answer">' + typeset.result_blocks(r["result"], r["stdout"], fid)
                 + typeset.verdict_line(r["result"], r["stdout"], fid)
                 + f'<div class="proof"><p class="ph">교정지 · <code lang="en" translate="no">'
                 f'{html_escape("python3 goethe.py " + " ".join(les["runs"][-1]))}</code>{legend_link(legend)}</p>'
                 f'{typeset.proof_sheet(r["stdout"], fid)}</div></div>')
    cls = "plate lesson sheet" if face == "versions" else "plate lesson"
    return (f'<figure class="{cls}" id="{fid}" data-quiz="{html_escape(les["id"])}"'
            f' data-src="lessons/{html_escape(les["id"])}">' + cap + "".join(parts) + form + hints + after + "</figure>")


# 살아 있는 별지와 전환 도판(설계 3.1절 (나), 3.3절, 3.7절. 10절 5단계 PG-07c). 파일 전체를 다루는 연습은 본문 단을 깨고 창 폭까지
# 넓힌 별지(figure.plate.sheet. 4단계의 도판 3-1 과 같은 단 구성)에 싣는다. 4단계의 별지는 결과 없는 인쇄 상태이고, 살아 있는 별지는
# 그 위에 연습의 조작(문항, 힌트, 답을 낸 뒤의 결과)과 전환을 얹는다. 어느 연습이 별지를 쓰는지는 설계가 정하지 않았다(권고는 연습
# 5, 7, 8, 9). 이 단위는 연습 5 의 전환 도판을 싣는다: show 가 {"face": "versions", "sources": [원본, 바뀐 판], "labels": [두 이름]} 이면
# 두 기능 파일을 같은 자리에서 바꿔 보는 별지(div.leaf)다(설계 3.7절: 조판된 표 둘은 어느 단에도 들지 않으므로 나란히 두지 않는다).
# 판마다 기능 파일 전체의 조판(typeset.feature_html)과 원문 보기의 두 얼굴을 두고(설계 3.3절. 원문이 먼저인 것은 연습 1 뿐이라 조판이
# 먼저다), 판마다 다른 판과 견줘 달라진 줄의 번호를 data-chg 에 적는다. static/book.js 가 [원본 | v2]와 [조판 | 원문] 전환을 붙이고
# (스크롤 위치를 유지한다), 답을 낸 뒤에야 그 줄에 세로줄을 긋는다. 스크립트가 없으면 첫 판의 조판이 보이고 원문과 다른 판은 접혀
# 있다.

def version_changes(a, b):
    """두 글의 줄을 견줘 판마다 달라진 줄의 번호(1부터) 목록 둘을 돌려준다(지워지거나 바뀐 줄, 더해지거나 바뀐 줄)."""
    # 끝 줄바꿈 하나는 줄로 치지 않는다(원문 보기 source_block 과 같다)
    la, lb = (t[:-1] if t.endswith("\n") else t for t in (a, b))
    la, lb = la.split("\n"), lb.split("\n")
    ca, cb = set(), set()
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, la, lb, autojunk=False).get_opcodes():
        if tag != "equal":
            ca.update(range(i1 + 1, i2 + 1))
            cb.update(range(j1 + 1, j2 + 1))
    return sorted(ca), sorted(cb)


def versions_leaf(les, files, fid, show, where):
    """전환 도판의 별지(div.leaf): 판마다 이름, 파일, 두 얼굴(조판이 먼저, 원문은 접어 둠). 첫 판만 펼쳐 둔다."""
    names, labels = show["sources"], show["labels"]
    if (not isinstance(names, list) or len(names) != 2 or not isinstance(labels, list) or len(labels) != 2
            or any(not isinstance(x, str) or not x for x in names + labels) or len(set(names)) != 2):
        raise BuildError(f"{where}: 전환 도판의 sources 와 labels 는 기능 파일 둘과 그 이름 둘입니다.")
    if any(n not in files for n in names):
        raise BuildError(f"{where}: 전환 도판의 파일이 연습의 files 에 없습니다: {names}")
    chg = version_changes(files[names[0]], files[names[1]])
    if not chg[0] and not chg[1]:
        raise BuildError(f"{where}: 전환 도판의 두 판이 같습니다.")
    out = [f'<div class="leaf" id="{fid}-leaf" data-version="0">']
    for k, (name, label) in enumerate(zip(names, labels)):
        text = files[name]
        if not is_feature_file(name, text):
            raise BuildError(f"{where}: 전환 도판에는 기능 파일을 싣습니다: {name}")
        feat = lesson_feature(files, name, where)
        lines = text.split("\n")
        _f, states, glossary = feature_context(os.path.join(PROTOTYPE, les["files"][name]["from"]), where)
        ts = typeset.feature_html(feat, lines, f"{fid}-v{k}-t", glossary=glossary, states=states)
        check_feature_words(feat, lines, ts, where)
        src, n = source_block(text, f"{fid}-v{k}-src")
        head = (f'<span class="vl">{html_escape(label)}</span> · <code lang="en" translate="no">{html_escape(name)}</code> 1–{n}행')
        faces = (f'<div class="faces" id="{fid}-v{k}-faces" data-face="typeset"><div class="face ts-face">{ts}</div>'
                 f'<details class="face src-face"><summary>원문</summary>{src}</details></div>')
        attrs = (f'class="ver" data-ver="{k}" data-file="{html_escape(name)}" data-label="{html_escape(label)}"'
                 f' data-chg="{" ".join(str(x) for x in chg[k])}"')
        if k == 0:
            out.append(f'<div {attrs}><p class="vh">{head}</p>{faces}</div>')
        else:
            out.append(f'<details {attrs}><summary class="vh">{head}</summary>{faces}</details>')
    out.append("</div>")
    return "".join(out)


# 조판자 주(설계 6.5절 끝. 5단계 PG-07b, 결정 72의 6): 원고의 CLI 전용 문장에 붙이는 새 글이다. 조판 지시서의 notes 가 적는다:
# {"id": "주-1", "text": 글(소유자가 승인한 글), "at": [{"page": 쪽 파일, "after": 붙일 자리, "sentence": 그 문단에 있어야 하는 원고의 글}]}.
# 한 글을 여러 자리에 붙일 수 있다(주-1 은 두 자리). 차례(index.html)는 원고의 쪽 머리와 앞붙이의 문단이 자리다. noscript 는 스크립트가
# 꺼진 브라우저에서만 끝에 이어 보일 글이다(PG-23).
NOTE_REQUIRED = ("id", "text", "at")
NOTE_KEYS = NOTE_REQUIRED + ("noscript",)
NOTE_AT_KEYS = ("page", "after", "sentence")


def typesetter_notes(imp, parsed, where):
    """{쪽 파일: [(블록 번호, 조판자 주의 HTML)]}. 자리마다 문단이 정확히 하나이고 그 문단에 sentence 가 있어야 한다."""
    out = {}
    pages = {"index.html": parsed["front"]}
    for c, p in zip(imp["chapters"], parsed["chapters"]):
        pages[c["file"]] = p["blocks"]
    seen = set()
    for n, note in enumerate(imp.get("notes", []), 1):
        nw = f"{where} 의 notes {n}"
        need_keys(note, NOTE_KEYS, NOTE_REQUIRED, nw)
        if any(not isinstance(note[k], str) or not note[k].strip() for k in ("text", "noscript") if k in note) or not note["at"] or note["id"] in seen:
            raise BuildError(f"{nw}: 조판자 주는 id(겹치지 않게), 글, 자리 하나 이상을 적습니다.")
        seen.add(note["id"])
        off = f'<noscript> {markdown.inline(note["noscript"], 0)}</noscript>' if "noscript" in note else ""
        for m, at in enumerate(note["at"], 1):
            aw = f"{nw} 의 자리 {m}"
            need_keys(at, NOTE_AT_KEYS, NOTE_AT_KEYS, aw)
            if at["page"] not in pages:
                raise BuildError(f"{aw}: 조판자 주를 붙일 쪽은 차례(index.html)나 장의 쪽입니다: {at['page']}")
            blocks = pages[at["page"]]
            k = find_anchor(blocks, at["after"], aw)
            if blocks[k]["kind"] == "list":
                raise BuildError(f"{aw}: 조판자 주는 문단 뒤에 붙입니다(list_starts_with 는 다리의 자리에만 씁니다).")
            if at["sentence"] not in blocks[k]["text"]:
                raise BuildError(f"{aw}: 붙일 문단에 원고의 글 {at['sentence']!r} 이(가) 없습니다. 원고가 바뀌었으면 조판 지시서를 고쳐 주십시오.")
            nid = f"note-{n}-{m}"
            out.setdefault(at["page"], []).append(
                (k, f'<p class="tnote" id="{nid}" data-note="{html_escape(note["id"])}"><span class="lab">조판자 주</span> '
                    f'{markdown.inline(note["text"], 0)}{off}</p>'))
    return out


# ───────────────────────── 원고 인용 대조 보고 (4단계, PG-06a) ─────────────────────────
#
# 원고의 코드 블록이 인용하는 것을 실제와 견준다(설계 8.4절 press 의 "원고의 인용이 실제 출력과 다른 곳은 어디인가(보고)",
# 10절 4단계 조건 4, 5.3절 L5). 조판 지시서의 cites 가 블록마다 무엇을 견줄지 정한다.
#   session   '$ ' 줄의 명령을 차례로 prototype 의 사본 폴더에서 돌리고, 그 아래 줄들이 그 명령의 실제 출력에 같은 차례로
#             나오는지 본다. 줄 사이는 건너뛸 수 있고(발췌) 줄 끝의 공백은 보지 않는다. 줄의 일부만 옮긴 것은 다르다.
#             goethe-lang 의 문서 출력 검사(tests/doc_outputs.py)와 같은 규칙이고, 표지(goethe-output)가 없는 블록도 본다.
#   excerpt   블록의 줄이 of 의 파일에 이어진 토막으로 있는지 본다. 파일의 주석('--' 뒤)과 주석뿐인 줄, 줄 안의 빈칸 차이,
#             토막 전체에 같은 들여쓰기는 보지 않는다.
#   commands  줄마다 명령을 차례로 돌려 종료 코드가 0 이나 1 인지 본다(검사기의 실패는 1 이다. 2 이상은 읽지 못함이나 셸의 오류).
# 다른 곳이 있어도 빌드는 멈추지 않는다. 보고는 build.py 가 찍을 때와 --check 에서 한 줄로, --report 에서 블록마다 보인다.

CITE_TIMEOUT = 600


def _cite_shell(work, cmd, py_dir):
    env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1",
               PATH=py_dir + os.pathsep + os.environ.get("PATH", ""))
    try:
        p = subprocess.run(["sh", "-c", cmd], cwd=work, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, timeout=CITE_TIMEOUT)
    except subprocess.TimeoutExpired:
        # 보고는 빌드를 멈추지 않는다. 끝나지 않는 명령은 그 블록의 다른 곳으로 보고한다
        return None, [f"(명령이 {CITE_TIMEOUT}초 안에 끝나지 않았습니다)"]
    except OSError as e:
        return None, [f"(명령을 돌리지 못했습니다: {type(e).__name__})"]
    return p.returncode, p.stdout.decode("utf-8", "replace").splitlines()


def _unmatched(expected, actual):
    """expected 의 줄들이 actual 에 같은 차례로 나오는지 본다. 찾지 못한 줄의 번호들(expected 안에서)."""
    pos, miss, actual = 0, [], [a.rstrip() for a in actual]
    for k, want in enumerate(expected):
        want = want.rstrip()
        j = pos
        while j < len(actual) and actual[j] != want:
            j += 1
        if j == len(actual):
            miss.append(k)
        else:
            pos = j + 1
    return miss


def _squeeze(line):
    """줄 머리의 들여쓰기는 두고 줄 안의 빈칸 차이를 지운다(표의 칸을 맞춘 공백 따위). goethe-lang 의 diff 가 어휘와 범위를
    견주는 규칙("줄 안의 빈칸 차이는 빼고 보지만, 줄 머리의 들여쓰기는 봅니다")과 같다."""
    body = line.lstrip(" ")
    return line[:len(line) - len(body)] + " ".join(body.split())


def _source_lines(path):
    """excerpt 가 견줄 파일의 줄. .goethe 와 .world 는 주석('--' 뒤)을 지우고 주석뿐인 줄은 뺀다. 줄 안의 빈칸 차이는 지운다."""
    out = []
    for ln in read_text(path).split("\n"):
        if path.endswith(SOURCE_SUFFIX) and "--" in ln:
            ln = ln[:ln.index("--")]
            if not ln.strip():
                continue
        out.append(_squeeze(ln))
    return out


def _excerpt_found(block, file_lines):
    """블록의 줄이 file_lines 에 이어진 토막으로 있는가. 토막 전체에 같은 들여쓰기(공백)는 보지 않는다."""
    want = [_squeeze(w) for w in block.split("\n")]
    for s in range(len(file_lines) - len(want) + 1):
        first = file_lines[s]
        if not first.endswith(want[0]) or first[:len(first) - len(want[0])].strip(" "):
            continue
        pad = first[:len(first) - len(want[0])]
        if all(file_lines[s + k] == (pad + w if w else "") for k, w in enumerate(want)):
            return True
    return False


def citation_report(guide_text=None, imposition=None, prototype=None):
    """원고 인용 대조 보고. 블록마다 {line, chapter, cites, ok, problems} 의 목록을 돌려준다(원고의 차례).

    problems 는 [(원고의 줄 번호, 글, 까닭)] 이다. prototype 은 명령을 돌릴 폴더(기본은 goethe-lang/prototype)이고, 원고를
    교정하기 전의 커밋을 볼 때 그 커밋의 사본을 준다(설계 10절 4단계 조건 4). 빌드를 멈추지 않는다."""
    where = rel(IMPOSITION)
    imp = read_json(IMPOSITION) if imposition is None else imposition
    text = read_text(os.path.join(REPO, *imp["manuscript"].split("/"))) if guide_text is None else guide_text
    proto = PROTOTYPE if prototype is None else prototype
    parsed = manuscript_book(text, imp["manuscript"])
    check_imposition(imp, where, parsed)
    parts = [(f"{c['chapter']}장", c, p["blocks"]) for c, p in zip(imp["chapters"], parsed["chapters"])]
    parts += [(b["title"], b, p["blocks"]) for b, p in zip(imp["back"], parsed["back"])]
    report = []
    with tempfile.TemporaryDirectory(prefix="goethe-cite-") as root:
        py_dir = os.path.join(root, "bin")
        os.makedirs(py_dir)
        shim = os.path.join(py_dir, "python3")
        with open(shim, "w", encoding="utf-8") as fh:
            fh.write(f'#!/bin/sh\nexec {shlex.quote(sys.executable)} -B "$@"\n')
        os.chmod(shim, 0o755)
        for name, entry, blocks in parts:
            cites = fence_cites(blocks, entry.get("fences", []), f"{where} 의 {name}")
            for k in sorted(cites):
                b, f = blocks[k], cites[k]
                lines = b["text"].split("\n")
                problems = []
                if f["cites"] == "excerpt":
                    path = os.path.join(REPO, *f["of"].split("/"))
                    if f["of"].startswith("goethe-lang/prototype/") and prototype is not None:
                        path = os.path.join(proto, f["of"][len("goethe-lang/prototype/"):])
                    if not _excerpt_found(b["text"], _source_lines(path)):
                        problems.append((b["line"] + 1, lines[0], f"{f['of']} 에 이 토막이 이어진 줄로 없습니다"))
                else:
                    work = os.path.join(root, f"w{b['line']}")
                    shutil.copytree(proto, work, ignore=shutil.ignore_patterns("__pycache__", ".goethe-evidence.json"))
                    if f["cites"] == "output":
                        # 원고가 명령('$ ' 줄) 없이 출력만 발췌한 블록. 블록의 줄이 run 의 실제 출력에 같은 차례로 있어야 한다(session 과
                        # 같은 규칙. 줄 사이는 건너뛸 수 있고 줄 끝의 공백은 보지 않는다). 원고에 goethe-output 표지를 달면 goethe-lang 의
                        # 문서 출력 검사가 '$ ' 줄을 찾으므로, 명령은 조판 지시서가 적는다
                        code, actual = _cite_shell(work, f["run"], py_dir)
                        if code is None:
                            problems.append((b["line"] + 1, lines[0], actual[0][1:-1]))
                        elif code not in (0, 1):
                            problems.append((b["line"] + 1, lines[0], f"'{f['run']}' 이(가) 종료 코드 {code} 로 끝납니다"))
                        else:
                            for m in _unmatched(lines, actual):
                                problems.append((b["line"] + 1 + m, lines[m].rstrip(),
                                                 f"'{f['run']}' 의 실제 출력에 이 줄이 앞 줄들 다음 차례로 없습니다"))
                    elif f["cites"] == "session":
                        groups = []
                        for j, ln in enumerate(lines):
                            if ln.startswith("$ "):
                                groups.append((ln[2:].strip(), []))
                            elif groups:
                                groups[-1][1].append((b["line"] + 1 + j, ln))
                            elif ln.strip():
                                problems.append((b["line"] + 1 + j, ln, "앞에 실행할 명령('$ ' 줄)이 없는 출력 줄입니다"))
                        if not groups:
                            problems.append((b["line"] + 1, lines[0], "실행할 명령('$ ' 줄)이 없습니다"))
                        for cmd, want in groups:
                            code, actual = _cite_shell(work, cmd, py_dir)
                            if code is None:
                                problems.append((want[0][0] if want else b["line"] + 1, f"$ {cmd}", actual[0][1:-1]))
                                continue
                            for m in _unmatched([w for _n, w in want], actual):
                                problems.append((want[m][0], want[m][1].rstrip(),
                                                 f"'$ {cmd}' 의 실제 출력에 이 줄이 앞 줄들 다음 차례로 없습니다"))
                    else:
                        for j, ln in enumerate(lines):
                            if not ln.strip():
                                continue
                            code, _actual = _cite_shell(work, ln, py_dir)
                            if code not in (0, 1):
                                why = f"종료 코드 {code} 로 끝납니다" if code is not None else _actual[0][1:-1]
                                problems.append((b["line"] + 1 + j, ln, why))
                report.append({"line": b["line"], "chapter": name, "cites": f["cites"], "of": f.get("of", f.get("run")),
                               "ok": not problems, "problems": problems})
    return sorted(report, key=lambda r: r["line"])


CITE_NAMES = {"session": "명령과 출력", "excerpt": "파일의 토막", "commands": "따라 칠 명령", "output": "발췌한 출력"}


def report_summary(report, source):
    bad = [r for r in report if not r["ok"]]
    count = {k: sum(1 for r in report if r["cites"] == k) for k in CITES}
    head = (f"원고 인용 대조: {source} 의 코드 블록 {len(report)}개("
            + ", ".join(f"{CITE_NAMES[k]} {count[k]}" for k in CITES) + f")를 견주었습니다. 다른 곳 {len(bad)}곳")
    return head + ("." if not bad else ": " + ", ".join(f"{r['line']}행({r['chapter']})" for r in bad) + ".")


def report_lines(report, source):
    out = []
    for r in report:
        what = CITE_NAMES[r["cites"]] + (f" ({r['of']})" if r.get("of") else "")
        out.append(f"{'같음' if r['ok'] else '다름'}  {source}:{r['line']}  {r['chapter']}  {what}")
        for no, ln, why in r["problems"]:
            out.append(f"      {source}:{no}: {why}: {ln!r}")
    out.append(report_summary(report, source))
    return out


# ───────────────────────── 문서 한 벌: 코어 문법 치트북 (PG-13) ─────────────────────────
#
# 원고 goethe-lang/docs/cheatsheet.md 를 한 쪽(site/cheatsheet.html)으로 찍는다. 책과 같은 판면(book.css)이고 살아 있는
# 도판은 없다(book.js 를 싣지 않는다). 원고의 상자(코드 블록)마다 바로 뒤에 '검사:' 줄이 있고, 조판 지시서
# manuscript/cheatsheet.json 이 그 상자를 주문 접수 예시(또는 항목이 따로 적은 예시)의 어느 자리에 넣는지 적는다. 빌드는 상자를 그 자리에 넣고
# check 를 격리 실행 층으로 돌려, 종료 코드와 '검사:' 줄이 인용한 오류가 원고의 말과 같은지 본다. 다르면 멈춘다.
# 검사 논리는 없다: 종료 코드와 출력의 줄을 견줄 뿐이다.

SHEET = os.path.join(PLAYGROUND, "manuscript", "cheatsheet.json")
# 상자 뒤의 '검사:' 줄. 판정 셋은 종료 코드와 짝이다. 실패와 읽지 못함에는 검사기가 찍은 오류 줄의 끝 글을 인용한다
CLAIM = re.compile(r"^검사: (통과합니다\(종료 코드 0\)\.|실패합니다\(종료 코드 1\)\.|읽지 못합니다\(종료 코드 2\)\.)"
                   r"(?: `([^`]+)`)?$")
CLAIM_EXIT = {"통과": 0, "실패": 1, "읽지": 2}
SHEET_OPS = ("append", "replace", "before", "whole")


def claim_of(block):
    """'검사:' 문단이면 (종료 코드, 인용한 오류 또는 None), 아니면 None. 꼴이 틀린 '검사:' 문단은 BuildError 다."""
    if block["kind"] != "paragraph" or not block["text"].startswith("검사:"):
        return None
    m = CLAIM.match(block["text"])
    if not m:
        raise BuildError(f"{block['line']}행: '검사:' 줄의 꼴은 '검사: 통과합니다(종료 코드 0).', "
                         "'검사: 실패합니다(종료 코드 1). `<오류>`', '검사: 읽지 못합니다(종료 코드 2). `<오류>`' 가운데 하나입니다.")
    code = CLAIM_EXIT[m.group(1).split("합니다")[0].split()[0]]
    if (code == 0) != (m.group(2) is None):
        raise BuildError(f"{block['line']}행: 통과에는 오류를 인용하지 않고, 실패와 읽지 못함에는 오류 하나를 인용합니다.")
    return code, m.group(2)


def sheet_files(base, example, box, where):
    """상자 하나를 넣은 세 파일 {이름: 글}. 넣는 자리의 글은 그 파일에 정확히 한 번 나와야 한다."""
    names = {role: base[role] for role in ROLES}
    d = os.path.join(REPO, *base["dir"].split("/"))
    files = {names[r]: read_text(os.path.join(d, names[r])) for r in ROLES}
    if example["into"] not in ROLES:
        raise BuildError(f"{where}: into 는 {', '.join(ROLES)} 가운데 하나입니다: {example['into']}")
    ops = [k for k in SHEET_OPS if k in example]
    if len(ops) != 1:
        raise BuildError(f"{where}: 넣는 법은 {', '.join(SHEET_OPS)} 가운데 하나만 적습니다.")
    op, name = ops[0], names[example["into"]]
    text = files[name]
    if op in ("append", "whole"):
        if example[op] is not True:
            raise BuildError(f"{where}: {op} 의 값은 true 입니다.")
        files[name] = (text.rstrip("\n") + "\n\n" if op == "append" else "") + box + "\n"
        return names, files
    old = example[op]
    n = text.count(old) if isinstance(old, str) and old else 0
    if n != 1:
        raise BuildError(f"{where}: {op} 의 글이 {name} 에 {n}번 나옵니다 (정확히 한 번이어야 합니다): {str(old)[:60]!r}")
    files[name] = text.replace(old, box if op == "replace" else box + "\n" + old)
    return names, files


def check_claim(names, files, code, quote, where):
    """check 를 돌려 원고의 '검사:' 줄과 견준다. 돌린 결과의 (종료 코드, 출력) 을 돌려준다."""
    runs, _ = runner.run_job(files, [["check", names["feature"], "--world", names["world"]]])
    got = runs[0]
    if got["crash"] or got["exit"] != code:
        raise BuildError(f"{where}: 원고는 종료 코드 {code} 라고 하지만 check 는 종료 코드 {got['exit']} 입니다. "
                         f"검사기의 출력: {got['stdout'].strip().splitlines()[-1:] or ['(빈 글)']}")
    if quote is not None and not any(PICK.match(ln) and ln.rstrip().endswith(quote) for ln in got["stdout"].splitlines()):
        raise BuildError(f"{where}: 원고가 인용한 오류 {quote!r} 로 끝나는 오류 줄이 check 의 출력에 없습니다. "
                         f"오류 줄: {[ln.strip() for ln in got['stdout'].splitlines() if PICK.match(ln)][:3]}")
    return got["exit"], got["stdout"]


def name_tables(body):
    """문서 쪽의 표에 이름을 단다(설계 3.8절 "표는 이름을 단다"). 원고의 표에는 이름이 없으므로 바로 앞 제목을 가리킨다."""
    heading = []

    def put(m):
        if m.group(1):
            heading[:] = [m.group(1)]
            return m.group(0)
        return m.group(0)[:-1] + f' aria-labelledby="{heading[0]}">' if heading else m.group(0)
    return re.sub(r'<h[1-6]\b[^>]*\bid="([^"]+)"[^>]*>|<table class="tb[^"]*">(?!<caption)', put, body)


def document_page(title, comment, article_class, article_id, source_rel, first, last, body_html, colophon, data_src=None,
                  root="", book=None, contents=("./", "차례"), pager=""):
    """문서 한 벌의 쪽(치트북, AI용 작성법, 어휘 정리, 언어 안내서). 책과 같은 판면(book.css)이고 book.js 를 싣지 않는다.
    스크립트는 면주의 읽기 설정(static/reading.js) 하나다(PG-22).

    comment 는 머리의 주석 줄들이다. data_src 를 주지 않으면 원고 한 벌의 자리(<원고>:<첫 줄>-<끝 줄>)를 적는다.
    root 는 site/ 아래 폴더의 쪽이 양식과 글꼴을 찾는 머리("../")다. book 을 주면 면주와 제목에 문서의 이름을 쪽 이름 앞에
    적는다(책의 면주와 같은 꼴). contents 는 면주의 첫 고리(가리키는 곳, 이름)이고, pager 는 판 앞에 두는 앞뒤 쪽의 고리다."""
    data_src = f"{source_rel}:{first}-{last}" if data_src is None else data_src
    body_html = name_tables(body_html)
    head = f"{html_escape(title)} · {html_escape(book)}" if book else html_escape(title)
    run = (f'<span class="book">{html_escape(book)} · </span>' if book else "") + f'<a class="ch" href="#{article_id}">{html_escape(title)}</a>'
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<meta name="color-scheme" content="light dark">
<title>{head} · Goethe 가제본</title>
<!--
{comment}
-->
{READING_BOOT}
<link rel="icon" href="{root}static/icon.svg" type="image/svg+xml">
<link rel="preload" href="{root}fonts/GoetheMono-Regular.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{root}static/book.css">
<script type="module" src="{root}static/reading.js"></script>
</head>
<body>
<header class="runhead">
  <div class="wrap full">
    <p class="l">{run}</p>
    <div class="r" data-reading="theme justify"><a href="{contents[0]}">{contents[1]}</a> · <span class="ws"><a href="{root}workshop.html">작업실</a> · </span><a href="#colophon">판</a></div>
  </div>
</header>
<main>
<article class="{article_class}" id="{article_id}" data-src="{html_escape(data_src)}">
{body_html}
{pager}<footer class="colophon" id="colophon">
{colophon}
</footer>
</article>
</main>
</body>
</html>
"""


def sheet_page(title, source_rel, first, last, body_html, colophon):
    comment = (f"  press/build.py 가 {source_rel} 의 {first}–{last}행과 manuscript/cheatsheet.json 에서 찍었다.\n"
               "  손으로 고치지 않는다. 고칠 것은 원고, 조판 지시서, press/markdown.py, static/book.css 다.\n"
               "  상자마다 빌드가 check 를 돌려 원고의 '검사:' 줄과 견주었다. 살아 있는 도판은 없다.")
    return document_page(title, comment, "wrap prose sheet", "sheet", source_rel, first, last, body_html, colophon)


def section_nav(blocks):
    """쪽 머리 바로 뒤에 둘 절의 차례. 절 머리에서 짓는다."""
    nav = "".join(f'<li><a href="#s{b["number"]}">{b["number"]}. {b["html"]}</a></li>'
                  for b in blocks if b["kind"] == "section")
    return f'<nav class="toc" aria-label="이 쪽의 차례"><ol>{nav}</ol></nav>'


def colophon_lines(sources):
    """판: 찍은 원본과 그 파일의 해시. 빌드 시각은 찍지 않는다(설계 8.2절)."""
    return "\n".join(
        f'<p>{html_escape(what)} · <code lang="en" translate="no">{html_escape(src)}</code>{html_escape(at)} '
        f'(파일의 sha256 <code lang="en" translate="no">{sha[:12]}</code>)</p>' for what, src, at, sha in sources)


def build_sheets(sheet_text=None, recipe=None, record=None):
    """조판 지시서 manuscript/cheatsheet.json 의 쪽 하나를 찍는다. {파일 이름: 바이트} 를 돌려준다.

    sheet_text 와 recipe 는 시험이 바꿔 넣으려고 받는다. record 에 목록을 주면 상자마다
    {line, into, exit, claim} 을 더한다(시험이 쓴다).
    """
    where = rel(SHEET)
    rec = read_json(SHEET) if recipe is None else recipe
    need_keys(rec, ("_about", "manuscript", "file", "base", "examples"), ("manuscript", "file", "base", "examples"), where)
    if rec["manuscript"] != "goethe-lang/docs/cheatsheet.md" or rec["file"] != "cheatsheet.html":
        raise BuildError(f"{where}: 원고는 goethe-lang/docs/cheatsheet.md, 쪽은 cheatsheet.html 입니다.")
    base = rec["base"]
    need_keys(base, ("dir",) + ROLES, ("dir",) + ROLES, f"{where} 의 base")
    src_path = os.path.join(REPO, *rec["manuscript"].split("/"))
    text = read_text(src_path) if sheet_text is None else sheet_text
    try:
        blocks = markdown.document(text)
    except markdown.MarkdownError as e:
        raise BuildError(f"{rec['manuscript']}:{e.line}: {e.what}"
                         + (f" ({e.text[:60]!r})" if e.text else "") + ". 변환기(press/markdown.py)가 모르는 구문입니다.")
    runner.prepare(PROTOTYPE)
    examples = list(rec["examples"])
    for k, ex in enumerate(examples):
        need_keys(ex, ("fence_starts_with", "base", "into") + SHEET_OPS, ("fence_starts_with", "into"), f"{where} 의 상자 {k + 1}")
        if "base" in ex:
            need_keys(ex["base"], ("dir",) + ROLES, ("dir",) + ROLES, f"{where} 의 상자 {k + 1} 의 base")
    bases = [base]       # 상자를 넣은 예시들. 판에 차례대로 적는다
    used = [0] * len(examples)
    verdicts = set()
    for k, b in enumerate(blocks):
        try:
            claim = claim_of(b)
        except BuildError as e:
            raise BuildError(f"{rec['manuscript']}:{e}")
        if claim is not None:
            if k == 0 or blocks[k - 1]["kind"] != "fence":
                raise BuildError(f"{rec['manuscript']}:{b['line']}: '검사:' 줄은 상자 바로 뒤에만 둡니다.")
            verdicts.add(k)
            continue
        if b["kind"] != "fence":
            continue
        bw = f"{rec['manuscript']}:{b['line']} 의 상자"
        nxt = blocks[k + 1] if k + 1 < len(blocks) else None
        claim = claim_of(nxt) if nxt is not None else None
        if claim is None:
            raise BuildError(f"{bw}: 바로 뒤에 '검사:' 줄이 없습니다. 원고의 상자는 모두 검사기에 돌려 본 예입니다.")
        hits = [j for j, ex in enumerate(examples) if b["text"].startswith(ex["fence_starts_with"])]
        if len(hits) != 1:
            raise BuildError(f"{bw}: 조판 지시서에서 이 상자에 맞는 항목이 {len(hits)}개입니다 (하나여야 합니다). "
                             "fence_starts_with 는 상자의 첫머리입니다.")
        j = hits[0]
        used[j] += 1
        own = examples[j].get("base", base)
        if own not in bases:
            bases.append(own)
        names, files = sheet_files(own, examples[j], b["text"], f"{where} 의 상자 {j + 1}")
        got, _out = check_claim(names, files, claim[0], claim[1], bw)
        if record is not None:
            record.append({"line": b["line"], "into": examples[j]["into"], "exit": got, "claim": claim[1]})
    for j, n in enumerate(used):
        if n != 1:
            raise BuildError(f"{where} 의 상자 {j + 1}({examples[j]['fence_starts_with'][:40]!r}): 원고에서 맞는 상자가 "
                             f"{n}개입니다 (하나여야 합니다).")
    # 쪽 머리 바로 뒤에 절의 차례를 둔다. 절 머리에서 짓는다
    parts = []
    for k, b in enumerate(blocks):
        parts.append(f'<p class="verdict">{b["html"]}</p>' if k in verdicts else markdown.render(b, labels=True))
        if k == 0:
            parts.append(section_nav(blocks))
    body = "\n".join(parts)
    lines = text.split("\n")
    last = len(lines) - (1 if lines and lines[-1] == "" else 0)
    sources = [("원고", rec["manuscript"], f" 1–{last}행", sha256(text.encode("utf-8")))]
    sources += [("상자를 넣은 진술", at["dir"] + "/" + at["feature"], "",
                 sha256(read_bytes(os.path.join(REPO, *at["dir"].split("/"), at["feature"])))) for at in bases]
    colophon = colophon_lines(sources)
    colophon += (f'\n<p>상자 {len(examples)}개를 빌드가 check 로 돌려 원고의 \'검사:\' 줄과 견주었습니다. '
                 f'넣은 자리는 <code lang="en" translate="no">goethe-playground/manuscript/cheatsheet.json</code>에 있습니다.</p>')
    page = sheet_page(blocks[0]["title"], rec["manuscript"], 1, last, body, colophon)
    return {rec["file"]: page.encode("utf-8")}


# ───────────────────────── 문서 한 벌: AI용 작성법 (PG-14) ─────────────────────────
#
# AI 작업 지침 goethe-lang/docs/guide-ai.md 를 고치지 않고 그대로 한 쪽(site/guide-ai.html)으로 찍는다. 치트북과 같은
# 판면(.sheet)이고 살아 있는 도판도 조판 지시서도 없다. 변환기는 넓힌 구문(목록, 번호 목록, 딸린 블록, 강조, 언어 표시,
# 표지 주석)으로 읽고, 모르는 구문에서 멈춘다. 표지 주석(문서 출력 검사와 생성 구간의 표지)은 낱말이 아니므로 찍지 않고,
# 판에 그 줄 수를 적는다. 청탁서(engine/brief.json)가 싣는 전문과 같은 파일이다(설계 7.5절).

GUIDE_PAGE = "guide-ai.html"


def build_guides(guide_text=None):
    """AI용 작성법의 쪽 하나를 찍는다. {파일 이름: 바이트} 를 돌려준다. guide_text 는 시험이 바꿔 넣으려고 받는다."""
    source = rel(GUIDE_AI)
    text = read_text(GUIDE_AI) if guide_text is None else guide_text
    try:
        blocks = markdown.document(text, extended=True)
    except markdown.MarkdownError as e:
        raise BuildError(f"{source}:{e.line}: {e.what}"
                         + (f" ({e.text[:60]!r})" if e.text else "") + ". 변환기(press/markdown.py)가 모르는 구문입니다.")
    parts = []
    for k, b in enumerate(blocks):
        if b["kind"] != "marker":
            parts.append(markdown.render(b, labels=True))
        if k == 0:
            parts.append(section_nav(blocks))
    lines = text.split("\n")
    last = len(lines) - (1 if lines and lines[-1] == "" else 0)
    markers = sum(1 for b in blocks if b["kind"] == "marker")
    colophon = colophon_lines([("원고", source, f" 1–{last}행", sha256(text.encode("utf-8")))])
    colophon += (f'\n<p>원고를 고치지 않고 그대로 찍었습니다. 원고의 표지 주석 {markers}줄은 문서를 검사하는 도구의 표지라서 '
                 '지면에 찍지 않았습니다.</p>')
    comment = (f"  press/build.py 가 {source} 의 1–{last}행에서 찍었다. 원고는 고치지 않는다.\n"
               "  손으로 고치지 않는다. 고칠 것은 press/markdown.py, press/build.py, static/book.css 다.\n"
               "  원고의 표지 주석(문서 출력 검사와 생성 구간의 표지)은 찍지 않았다. 살아 있는 도판은 없다.")
    page = document_page(blocks[0]["title"], comment, "wrap prose sheet guide", "guide", source, 1, last,
                         "\n".join(parts), colophon)
    return {GUIDE_PAGE: page.encode("utf-8")}


# ───────────────────────── 문서 한 벌: 도메인별 어휘 정리 (PG-15) ─────────────────────────
#
# 예시 어휘 전부의 엔티티와 필드, 사건, 낱말의 정의를 어휘 파일에서 뽑아 한 쪽(site/vocabulary.html)으로 찍는다. 손으로 쓴
# 설명은 싣지 않는다. 어휘는 검사기의 파서(goethe_lang/syntax.py 의 parse_vocab)로 읽고(결정 66의 바. 검사기는 고치지 않는다),
# 낱말의 정의는 파서가 읽은 식을 다시 찍지 않고 원문 그대로 보인다. 뽑는 일은 press/lexicon.py 가 한다.
# 예시 어휘는 goethe-lang/prototype 의 어휘(첫 줄이 vocabulary 인 .goethe)와 틀의 견본이 쓰는 어휘다. 새 어휘 틀은 견본이
# 없고, 그 카드의 base(카드의 표를 채우는 데 쓰는 어휘)는 예시 어휘가 아니므로 넣지 않는다.

VOCAB_PAGE = "vocabulary.html"
VOCAB_TITLE = "도메인별 어휘 정리"


def example_vocabularies():
    """예시 어휘 파일의 경로들. prototype 의 어휘를 파일 이름 차례로, 이어서 틀의 견본이 쓰는 어휘를 틀과 견본의 차례로 둔다."""
    out = []
    for fn in sorted(os.listdir(PROTOTYPE)):
        path = os.path.join(PROTOTYPE, fn)
        if fn.endswith(".goethe") and os.path.isfile(path) and vocab_name(read_text(path)):
            out.append(path)
    for fid in FRAME_ORDER:
        for sample in read_json(os.path.join(FRAMES, fid, "card.json")).get("samples", []):
            path = os.path.join(REPO, *sample["dir"].split("/"), sample["vocab"])
            if path not in out:
                out.append(path)
    return out


def code_html(s):
    lang = ' lang="en"' if s.isascii() else ""
    return f'<code{lang} translate="no">{html_escape(s)}</code>'


def lexicon_section(number, source, lex):
    """어휘 하나의 절. 머리와 표의 머리 말고는 모두 어휘 파일에서 온 글이다."""
    parts = [f'<h2 id="s{number}"><span class="no">{number}.</span> <span lang="en">{html_escape(lex["name"])}</span></h2>',
             f'<p class="src">{code_html(source)}</p>']
    if lex["entities"]:
        rows = []
        for ent in lex["entities"]:
            fields = ent["fields"]
            if not fields:
                rows.append(f'<tbody><tr><th scope="row">{code_html(ent["name"])}</th>'
                            '<td class="empty" data-label="필드"></td><td class="empty" data-label="타입"></td></tr></tbody>')
                continue
            cells = [f'<td data-label="필드">{code_html(f["name"])}</td>'
                     + (f'<td data-label="타입">{code_html(f["type"])}</td>' if f["type"]
                        else '<td class="empty" data-label="타입"></td>') for f in fields]
            head = f'<th scope="rowgroup" rowspan="{len(fields)}">{code_html(ent["name"])}</th>'
            rows.append("<tbody>" + "".join(f"<tr>{head if k == 0 else ''}{c}</tr>" for k, c in enumerate(cells)) + "</tbody>")
        parts.append(f'<h3 id="s{number}-entities">엔티티와 필드</h3>')
        parts.append(f'<div class="scroll"><table class="tb ents" aria-labelledby="s{number} s{number}-entities"><thead><tr><th scope="col">엔티티</th><th scope="col">필드</th>'
                     '<th scope="col">타입</th></tr></thead>' + "".join(rows) + "</table></div>")
    if lex["events"]:
        rows = []
        for ev in lex["events"]:
            params = ", ".join(code_html(p) for p in ev["params"])
            pcell = f'<td data-label="인자">{params}</td>' if params else '<td class="empty" data-label="인자"></td>'
            ecell = (f'<td data-label="효과">{code_html(ev["effect"])}</td>' if ev["effect"]
                     else '<td class="empty" data-label="효과"></td>')
            rows.append(f'<tr><th scope="row">{code_html(ev["name"])}</th>{pcell}{ecell}</tr>')
        parts.append(f'<h3 id="s{number}-events">사건</h3>')
        parts.append(f'<div class="scroll"><table class="tb" aria-labelledby="s{number} s{number}-events"><thead><tr><th scope="col">사건</th><th scope="col">인자</th>'
                     '<th scope="col">효과</th></tr></thead><tbody>' + "".join(rows) + "</tbody></table></div>")
    if lex["defines"]:
        parts.append("<h3>낱말의 정의</h3>")
        for d in lex["defines"]:
            body = html_escape("\n".join(d["lines"]))
            lang = ' lang="en"' if body.isascii() else ""
            parts.append(f'<div class="scroll"><pre class="code"{lang} translate="no" data-line="{d["line"]}">'
                         f'<code>{body}\n</code></pre></div>')
    return parts


def build_vocabularies(paths=None):
    """도메인별 어휘 정리의 쪽 하나를 찍는다. {파일 이름: 바이트} 를 돌려준다. paths 는 시험이 바꿔 넣으려고 받는다."""
    paths = example_vocabularies() if paths is None else paths
    runner.prepare(PROTOTYPE)
    lexes = []
    for path in paths:
        source = rel(path)
        try:
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                lexes.append((source, lexicon.extract(path)))
        except lexicon.LexiconError as e:
            raise BuildError(f"{source}:{e.line or ''}{':' if e.line else ''} {e.what}. 어휘 정리의 쪽을 찍지 못합니다.")
    nav = "".join(f'<li><a href="#s{k}">{k}. <span lang="en">{html_escape(lex["name"])}</span></a></li>'
                  for k, (_s, lex) in enumerate(lexes, 1))
    parts = [f"<h1>{html_escape(VOCAB_TITLE)}</h1>",
             f"<p>예시 어휘 {len(lexes)}개(<code lang=\"en\" translate=\"no\">goethe-lang/prototype</code>의 어휘와 작업실 틀의 견본이 "
             "쓰는 어휘)의 엔티티와 필드, 사건, 낱말의 정의를 어휘 파일에서 뽑아 찍었습니다. 빌드가 검사기의 파서로 어휘를 읽고, "
             "낱말의 정의는 원문 그대로 보입니다. 손으로 쓴 설명은 없습니다. 주석(<code lang=\"en\" translate=\"no\">--</code> 뒤)은 "
             "검사기가 읽지 않으므로 싣지 않았습니다.</p>",
             f'<nav class="toc" aria-label="이 쪽의 차례"><ol>{nav}</ol></nav>']
    for k, (source, lex) in enumerate(lexes, 1):
        parts.extend(lexicon_section(k, source, lex))
    sources = []
    for path, (source, _lex) in zip(paths, lexes):
        data = read_bytes(path)
        lines = data.decode("utf-8").split("\n")
        last = len(lines) - (1 if lines and lines[-1] == "" else 0)
        sources.append(("어휘", source, f" 1–{last}행", sha256(data)))
    colophon = colophon_lines(sources)
    colophon += ('\n<p>어휘는 검사기의 파서(<code lang="en" translate="no">goethe-lang/prototype/goethe_lang/syntax.py</code>의 '
                 '<code lang="en" translate="no">parse_vocab</code>)로 읽었습니다. 무엇이 엔티티, 필드, 사건, 정의인지는 파서가 정하고, '
                 '빌드는 파서가 읽은 줄의 글을 가져옵니다.</p>')
    comment = ("  press/build.py 가 예시 어휘 파일들에서 찍었다(press/lexicon.py 가 검사기의 parse_vocab 으로 읽음). 어휘는 고치지 않는다.\n"
               "  손으로 고치지 않는다. 고칠 것은 press/lexicon.py, press/build.py, static/book.css 다.\n"
               "  손으로 쓴 설명은 싣지 않는다. 살아 있는 도판은 없다.")
    data_src = " ".join(s for s, _l in lexes)
    page = document_page(VOCAB_TITLE, comment, "wrap prose sheet vocab", "vocab", None, None, None,
                         "\n".join(parts), colophon, data_src=data_src)
    return {VOCAB_PAGE: page.encode("utf-8")}


# ───────────────────────── 문서 여러 벌: Goethe 언어 안내서 (PG-16b) ─────────────────────────
#
# 원고 goethe-lang/docs/language/ 의 파일을 고치지 않고 파일마다 한 쪽으로 site/language/ 에 찍는다(PG-16a 가 쓴 원고와 시험).
# 쪽의 이름은 원고 파일의 이름에서 .md 를 .html 로 바꾼 것이고, 폴더의 첫 쪽(index.html)은 원고의 README.md 다. 치트북과 AI용
# 작성법과 같은 판면(.sheet, .guide)이고 살아 있는 도판도 조판 지시서도 없다. 변환기는 넓힌 구문으로 읽고 모르는 구문에서 멈춘다.
#
# 차례는 손으로 적지 않는다. README.md 의 차례 표(머리에 '파일' 칸이 있는 표 하나)가 쪽의 차례이고, 빌드는 그 표의 첫 칸(장의
# 이름)을 그 쪽으로 가는 고리로 찍는다. 표의 파일과 폴더의 원고가 하나씩 맞지 않거나, 원고의 쪽 머리가 그 행의 장 이름으로
# 시작하지 않으면 멈춘다. 상자 바로 뒤의 '검사:' 문단은 치트북처럼 판정 줄의 꼴(p.verdict)로 찍는다(낱말은 그대로다).
# 상자의 예를 검사기로 돌려 '검사:' 줄과 견주는 일은 goethe-lang 의 시험(goethe-lang/tests/language_guide.py)이 한다.

LANGUAGE = os.path.join(REPO, "goethe-lang", "docs", "language")
LANGUAGE_DIR = "language"            # site/language/
LANGUAGE_INDEX = "README.md"         # 폴더의 첫 쪽(index.html)이 되는 원고
LANGUAGE_FILE = re.compile(r"[0-9a-z][0-9a-z-]*\.md")
LANGUAGE_FILE_HEAD = "파일"          # 차례 표에서 원고 파일을 적은 칸의 머리
LANGUAGE_CONTENTS = "안내서 차례"    # 장의 쪽이 안내서의 첫 쪽을 부르는 이름. 책의 쪽에서는 "차례"가 책의 차례다(PG-23)


def language_blocks(source, text):
    try:
        return markdown.document(text, extended=True)
    except markdown.MarkdownError as e:
        raise BuildError(f"{source}:{e.line}: {e.what}"
                         + (f" ({e.text[:60]!r})" if e.text else "") + ". 변환기(press/markdown.py)가 모르는 구문입니다.")


def language_contents(index_src, blocks, titles):
    """README.md 의 차례 표에서 쪽의 차례를 읽는다. [(원고 파일, 장 이름)] 과 그 표의 블록 번호를 돌려준다.

    titles 는 {원고 파일: 쪽 머리의 글} 이다(README.md 밖의 원고 전부). 표의 행이 원고 파일과 하나씩 맞아야 한다."""
    tables = [k for k, b in enumerate(blocks) if b["kind"] == "table" and LANGUAGE_FILE_HEAD in b["labels"]]
    if len(tables) != 1:
        raise BuildError(f"{index_src}: 머리에 '{LANGUAGE_FILE_HEAD}' 칸이 있는 차례 표가 {len(tables)}개입니다 (하나여야 합니다).")
    t = blocks[tables[0]]
    col = t["labels"].index(LANGUAGE_FILE_HEAD)
    if col == 0:
        raise BuildError(f"{index_src}:{t['line']}: 차례 표의 첫 칸은 장의 이름이고 '{LANGUAGE_FILE_HEAD}' 칸은 그 뒤입니다.")
    order = []
    for k, row in enumerate(t["rows"]):
        no = t["line"] + 2 + k
        name = markdown._text(row[col])
        if row[col] != f'<code lang="en" translate="no">{html_escape(name)}</code>' or not LANGUAGE_FILE.fullmatch(name):
            raise BuildError(f"{index_src}:{no}: '{LANGUAGE_FILE_HEAD}' 칸은 원고 파일의 이름 하나를 인라인 코드로 적습니다: {name!r}")
        if name not in titles:
            raise BuildError(f"{index_src}:{no}: 차례 표의 {name} 이 {rel(LANGUAGE)} 에 없습니다.")
        label = markdown._text(row[0])
        title = titles[name]
        if not label or not (title == label or title.startswith(label + ". ")):
            raise BuildError(f"{index_src}:{no}: {name} 의 쪽 머리 {title!r} 가 차례 표의 장 이름 {label!r} 로 시작하지 않습니다.")
        order.append((name, label))
    names = [n for n, _l in order]
    if len(set(names)) != len(names):
        raise BuildError(f"{index_src}: 차례 표에 같은 파일이 두 번 있습니다.")
    missing = sorted(set(titles) - set(names))
    if missing:
        raise BuildError(f"{index_src}: 차례 표에 없는 원고가 있습니다: {', '.join(missing)}")
    return order, tables[0]


def language_html(name):
    return "index.html" if name == LANGUAGE_INDEX else name[:-3] + ".html"


def language_body(blocks, links=None):
    """쪽의 본문. 쪽 머리 바로 뒤에 절의 차례를 둔다. links 는 (차례 표의 블록 번호, [쪽 파일]) 이고 그 표의 첫 칸을 고리로 찍는다."""
    parts = []
    for k, b in enumerate(blocks):
        if b["kind"] == "paragraph" and b["text"].startswith("검사:") and k and blocks[k - 1]["kind"] == "fence":
            parts.append(f'<p class="verdict">{b["html"]}</p>')
        elif links is not None and k == links[0]:
            rows = [[f'<a href="{html_escape(f)}">{r[0]}</a>'] + r[1:] for r, f in zip(b["rows"], links[1])]
            parts.append(markdown.render(dict(b, rows=rows), labels=True))
        else:
            parts.append(markdown.render(b, labels=True))
        if k == 0:
            parts.append(section_nav(blocks))
    return "\n".join(parts)


def build_language(texts=None):
    """언어 안내서의 쪽들을 찍는다. {"language/<쪽>.html": 바이트} 를 돌려준다.

    texts 는 시험이 바꿔 넣으려고 받는다({원고 파일 이름: 글}. 주면 폴더를 읽지 않고 그 글들을 원고로 쓴다)."""
    if texts is None:
        texts = {fn: read_text(os.path.join(LANGUAGE, fn)) for fn in sorted(os.listdir(LANGUAGE))
                 if fn.endswith(".md") and os.path.isfile(os.path.join(LANGUAGE, fn))}
    if LANGUAGE_INDEX not in texts:
        raise BuildError(f"{rel(LANGUAGE)}: 안내서의 첫 쪽이 될 {LANGUAGE_INDEX} 가 없습니다.")
    for fn in texts:
        if not LANGUAGE_FILE.fullmatch(fn) and fn != LANGUAGE_INDEX:
            raise BuildError(f"{rel(LANGUAGE)}/{fn}: 원고 파일의 이름은 영문 소문자, 숫자, '-' 와 .md 입니다.")
    src = {fn: f"{rel(LANGUAGE)}/{fn}" for fn in texts}
    blocks = {fn: language_blocks(src[fn], t) for fn, t in texts.items()}
    titles = {fn: b[0]["title"] for fn, b in blocks.items() if fn != LANGUAGE_INDEX}
    contents, table = language_contents(src[LANGUAGE_INDEX], blocks[LANGUAGE_INDEX], titles)
    book = blocks[LANGUAGE_INDEX][0]["title"]
    order = [("index.html", LANGUAGE_CONTENTS)] + [(language_html(fn), markdown._text(blocks[fn][0]["html"])) for fn, _l in contents]
    pages = [LANGUAGE_INDEX] + [fn for fn, _l in contents]
    out = {}
    for k, fn in enumerate(pages):
        text, b = texts[fn], blocks[fn]
        lines = text.split("\n")
        last = len(lines) - (1 if lines and lines[-1] == "" else 0)
        if fn == LANGUAGE_INDEX:
            body = language_body(b, (table, [language_html(f) for f, _l in contents]))
            title, up = book, ("../", "차례")   # 안내서의 첫 쪽에서는 책의 차례다
        else:
            body = language_body(b)
            title, up = markdown._text(b[0]["html"]), ("./", LANGUAGE_CONTENTS)
        colophon = colophon_lines([("원고", src[fn], f" 1–{last}행", sha256(text.encode("utf-8")))])
        comment = (f"  press/build.py 가 {src[fn]} 의 1–{last}행에서 찍었다. 원고는 고치지 않는다.\n"
                   "  손으로 고치지 않는다. 고칠 것은 press/markdown.py, press/build.py, static/book.css 다.\n"
                   f"  차례는 {src[LANGUAGE_INDEX]} 의 차례 표에서 짓는다. 살아 있는 도판은 없다.")
        page = document_page(title, comment, "wrap prose sheet guide language", "language", src[fn], 1, last, body, colophon,
                             root="../", book=None if fn == LANGUAGE_INDEX else book, contents=up,
                             pager=pager_html(order, k) + "\n")
        out[f"{LANGUAGE_DIR}/{language_html(fn)}"] = page.encode("utf-8")
    return out


# ───────────────────────── 글꼴: 본문 글꼴의 조각, 픽셀 글꼴, 글자 포함 검사 (3단계 PG-05d, PG-20) ─────────────────────────

FONTS_DIR = os.path.join(STATIC, "fonts")
MONO_RECORD = os.path.join(FONTS_DIR, "goethe-mono.json")
SANS_RECORD = os.path.join(FONTS_DIR, "plex-sans-kr.json")   # 본문 글꼴 IBM Plex Sans KR 의 굵기 셋(결정 270)
PIXEL_RECORD = os.path.join(FONTS_DIR, "galmuri.json")
# 양식 안에서 tools/fetch_fonts.py 가 쓰는 구간. 빌드는 두 양식(책 book.css, 작업실 workshop.css)의 이 구간이 두 기록
# (plex-sans-kr.json, galmuri.json)에서 지은 글과 같은지 본다
FONT_CSS_BEGIN = ("/* ── 본문 글꼴과 픽셀 글꼴: tools/fetch_fonts.py 가 static/fonts/plex-sans-kr.json 과 galmuri.json 에서 쓴다. "
                  "손으로 고치지 않는다 ── */")
FONT_CSS_END = "/* ── 본문 글꼴과 픽셀 글꼴 끝 ── */"
FONT_CSS_FILES = ("book.css", "workshop.css")
# 빌드가 판의 글자를 대조하는 글꼴의 세 갈래(book.css): 본문(IBM Plex Sans KR), 고정폭(Goethe Mono), 픽셀(Galmuri11).
# 이 태그 안의 글은 고정폭으로 찍힌다
MONO_TAGS = ("code", "pre")
# 찍힌 쪽에서 픽셀 글꼴로 찍히는 자리: 결과의 영수증(결정 258)과 기계의 이름표(결정 270). (태그, 갈래 이름) 이고
# 태그가 None 이면 어느 태그든 그 갈래 이름이면 된다. 판정 줄(p.verdict), 교정지의 머리 줄(.ph), 도판 밖의 줄을 가리키는
# 줄(p.away), 검사기의 상태 낱말(.lab), 가제본 표시(p.stamp), 장 번호(span.chap. 장과 부록의 h1 머리).
# book.css 의 픽셀 규칙과 한 벌이다(pixel_selectors 가 그 선택자를 짓고, 시험이 book.css 에 그대로 있는지 본다)
PIXEL_PLACES = (("p", "verdict"), (None, "ph"), ("p", "away"), (None, "lab"), ("p", "stamp"), ("span", "chap"))
# 이 안의 상태 낱말(.lab)은 픽셀이 아니라 둘레의 글꼴을 따른다(font-family: inherit). 교정지의 줄(pre. 고정폭 그대로),
# 힌트(.hint)와 이름 풀이(.gh)와 읽으면서 물을 것(.ask)과 조판자 주(.tnote)의 머리 낱말(책의 글이지 결과가 아니다)
PIXEL_KEEP = (("pre", None), (None, "hint"), (None, "gh"), (None, "ask"), (None, "tnote"))
# 스크립트가 붙이는 픽셀 자리(결정 270, 271): 읽기 설정의 이름표(legend. static/reading.js)와 독해 기록의 수(LCD), 상태 표시창(결정
# 271: 도판의 알림, 교정지의 띠, 면주의 적재 표시. static/book.js). 찍힌 쪽에는 없으므로 FontText 가 아니라 두 스크립트의 글(book_chars 가
# 본문과 픽셀 두 갈래로 센다)이 그 글자를 대조한다. book.css 의 "스크립트가 붙이는 픽셀 자리" 규칙의 선택자다(시험이 본다). 주 동작의
# 단추([찍기], [답 내기])는 결정 270 부터 산세리프다
PIXEL_KEYS = ("details.reading legend", ".contents .readlog .count",
              "figure.plate .engnote", ".proof .band", ".runhead .loadnote")
# 커밋된 글꼴에 없어 기기의 글꼴로 찍힌다는 것을 알고 둔 글자. {(갈래, 글자): 까닭}. 여기에 없는 글자가 글꼴에 없으면 멈춘다
KNOWN_FALLBACK = {
    ("본문", "\u25b8"): "book.js 가 방주에 붙이는 안내의 표지(▸). IBM Plex Sans KR 에도 Goethe Mono 에도 없다(Galmuri11 에는 있지만 "
                        "방주의 안내는 결과 자리가 아니다). 한 글자의 기호라 기기의 기호 글꼴로 찍혀도 줄과 열이 흔들리지 않는다"
                        "(PG-05d 에서 확인. 글을 바꿀지는 넘김)",
    ("고정폭", "⏎"): "언어 안내서 부록 가(goethe-lang/docs/language/appendix-a-grammar.md)의 문법 요약이 줄바꿈을 적는 표시(⏎). "
                          "Goethe Mono 에도 IBM Plex Sans KR 에도 없다. 원고의 낱말은 바꾸지 않으므로 기기의 기호 글꼴로 찍힌다. 그 폭이 반각 "
                          "한 칸과 다르면, 상자에서 이 표시 뒤의 글이 표시의 수가 다른 줄과 열이 어긋날 수 있다(PG-16b. 고정폭에 "
                          "더할지는 넘김)",
    ("고정폭", "\u2013"): "판권이 고정폭(pre.notice)으로 옮겨 싣는 Galmuri11 의 OFL 고지(static/fonts/OFL-Galmuri.txt)의 저작권 줄 "
                          "\"2019–2025\" 의 엔 대시(–). Goethe Mono 에 없다. 라이선스의 글은 고치지 않으므로 기기의 글꼴로 "
                          "찍힌다. 고지는 열을 맞추는 글이 아니라 줄이 흔들려도 읽기에 지장이 없다(PG-20. 고정폭에 더할지는 넘김)",
    ("고정폭", "\u00a9"): "판권이 고정폭(pre.notice)으로 옮겨 싣는 IBM Plex Sans KR 의 OFL 고지(static/fonts/OFL-Plex.txt)의 저작권 "
                          "줄 \"Copyright © 2017 IBM Corp.\" 의 저작권 표시(©). Goethe Mono 에 없다. 라이선스의 글은 고치지 않으므로 "
                          "기기의 글꼴로 찍힌다. 고지는 열을 맞추는 글이 아니라 줄이 흔들려도 읽기에 지장이 없다(결정 270. 고정폭에 "
                          "더할지는 넘김)",
}


def pixel_selectors():
    """(픽셀 자리의 선택자, 둘레를 따르는 상태 낱말의 선택자). book.css 의 픽셀 규칙이 이 두 선택자를 그대로 쓴다.
    스크립트가 붙이는 픽셀 자리의 선택자는 ", ".join(PIXEL_KEYS) 다."""
    def one(tag, cls):
        return (tag or "") + ("." + cls if cls else "")
    places = ", ".join(one(t, c) for t, c in PIXEL_PLACES)
    keep = ", ".join(one(t, c) + " .lab" for t, c in PIXEL_KEEP)
    return places, keep


def parse_ranges(ranges):
    """["0020-007E 00A7", ...] 꼴(글꼴 기록의 글자 목록)이나 "U+20-7e,U+a7" 꼴(CSS 의 unicode-range)을 코드 포인트 집합으로."""
    out = set()
    parts = ranges.split(",") if isinstance(ranges, str) else " ".join(ranges).split()
    for part in parts:
        part = part.strip()
        if part[:2] in ("U+", "u+"):
            part = part[2:]
        a, _, b = part.partition("-")
        out.update(range(int(a, 16), int(b or a, 16) + 1))
    return out


def format_ranges(points, per_line=16):
    """코드 포인트 집합을 글꼴 기록의 꼴(["0020-007E 00A7", ...], 한 줄에 마디 per_line 개)로."""
    runs, start, prev = [], None, None
    for c in sorted(points):
        if start is None:
            start = prev = c
        elif c == prev + 1:
            prev = c
        else:
            runs.append((start, prev))
            start = prev = c
    if start is not None:
        runs.append((start, prev))
    words = [f"{a:04X}" if a == b else f"{a:04X}-{b:04X}" for a, b in runs]
    return [" ".join(words[i:i + per_line]) for i in range(0, len(words), per_line)]


def font_css(sans, pixel):
    """두 글꼴 기록에서 양식(book.css, workshop.css)의 글꼴 구간(표지 두 줄 포함)을 짓는다. tools/fetch_fonts.py 가 쓰고
    빌드가 대조한다. 두 양식에 같은 글이 들어간다(둘 다 site/static/ 에 있어 글꼴의 길이 같다).

    본문 글꼴은 정적 굵기 셋(300, 400, 500. 결정 270)이고 굵기마다 조각의 @font-face 를 적는다. 굵기 안의 조각의 차례는
    기록(= 만든 이의 그 굵기의 조각 CSS)의 차례다. 같은 굵기에서 unicode-range 가 겹치는 글자는 브라우저가 뒤에 적힌
    @font-face 부터 본다(CSS Fonts 4, 4.5절). 픽셀 글꼴은 unicode-range 없이 한 파일이고, 픽셀 자리가 그려지는 쪽에서만 받는다.
    """
    faces = sans["faces"]
    lines = [FONT_CSS_BEGIN,
             f"/* {sans['family']} {sans['source']['package']}@{sans['source']['version']}의 굵기 "
             f"{'·'.join(str(f['weight']) for f in faces)}, 조각 {sum(len(f['slices']) for f in faces)}개, {sans['bytes']:,}바이트. "
             "원고와 찍은 쪽과 작업실에 나오는 글자를 담은 조각만 굵기마다 두었다(결정 270). */"]
    for face in faces:
        lines.append(f"/* 굵기 {face['weight']}({face['style']}): 조각 {len(face['slices'])}개, {face['bytes']:,}바이트 */")
        for s in face["slices"]:
            lines += ["@font-face {",
                      f'  font-family: "{sans["family"]}";',
                      f'  src: url("../fonts/{s["file"]}") format("woff2");',
                      f"  font-weight: {face['weight']}; font-style: normal; font-display: {sans['display']};",
                      f"  unicode-range: {s['unicodeRange']};",
                      "}"]
    lines += [f"/* {pixel['family']} {pixel['source']['package']}@{pixel['source']['version']}의 {pixel['file']} 한 파일, "
              f"{pixel['bytes']:,}바이트. 결과의 영수증과 기계의 이름표에 12px 의 배수로 쓴다(결정 258, 270). */",
              "@font-face {",
              f'  font-family: "{pixel["family"]}";',
              f'  src: url("../fonts/{pixel["file"]}") format("woff2");',
              f"  font-weight: {pixel['weight']}; font-style: normal; font-display: {pixel['display']};",
              "}",
              FONT_CSS_END]
    return "\n".join(lines) + "\n"


def css_block(css, where):
    """양식의 글꼴 구간(표지 두 줄 포함)을 돌려준다. 표지가 없거나 둘 이상이면 멈춘다."""
    a, b = css.count(FONT_CSS_BEGIN), css.count(FONT_CSS_END)
    if a != 1 or b != 1 or css.index(FONT_CSS_BEGIN) > css.index(FONT_CSS_END):
        raise BuildError(f"{where}: 글꼴 구간의 표지가 한 쌍이어야 합니다(시작 {a}개, 끝 {b}개). tools/fetch_fonts.py 가 쓰는 구간입니다.")
    i = css.index(FONT_CSS_BEGIN)
    j = css.index(FONT_CSS_END) + len(FONT_CSS_END)
    if css[j:j + 1] == "\n":
        j += 1
    return css[i:j]


def font_files(css=None):
    """site/fonts/ 에 싣는 글꼴 파일을 [(이름, 바이트)] 로 돌려준다. 기록의 해시와 크기가 맞지 않으면 멈춘다.

    고정폭(Goethe Mono)은 tools/subset_fonts.py, 본문(IBM Plex Sans KR)의 굵기마다의 조각과 픽셀(Galmuri11)은 tools/fetch_fonts.py 가
    static/fonts/ 에 두었다. 두 양식(FONT_CSS_FILES)의 글꼴 구간이 그 기록에서 지은 글과 같은지도 본다. css 는
    {양식 파일 이름: 글} 이다. 준 양식은 그 글로, 주지 않은 양식은 static/ 의 파일로 본다.
    """
    out = []
    mono, sans, pixel = read_json(MONO_RECORD), read_json(SANS_RECORD), read_json(PIXEL_RECORD)
    entries = [(f["file"], f["sha256"], f["bytes"]) for f in mono["faces"].values()]
    entries.append((mono["ofl"]["file"], mono["ofl"]["sha256"], None))
    entries += [(s["file"], s["sha256"], s["bytes"]) for face in sans["faces"] for s in face["slices"]]
    entries.append((sans["ofl"]["file"], sans["ofl"]["sha256"], None))
    entries.append((pixel["file"], pixel["sha256"], pixel["bytes"]))
    entries.append((pixel["ofl"]["file"], pixel["ofl"]["sha256"], None))
    for name, digest, size in sorted(entries):
        path = os.path.join(FONTS_DIR, name)
        if not os.path.exists(path):
            raise BuildError(f"{rel(path)} 가 없습니다. 글꼴 기록이 적은 파일입니다(tools/README.md, tools/fetch_fonts.py).")
        data = read_bytes(path)
        if sha256(data) != digest or (size is not None and len(data) != size):
            raise BuildError(f"{rel(path)} 가 글꼴 기록의 해시나 크기와 다릅니다. 받은 그대로 두어야 합니다.")
        out.append((name, data))
    block = font_css(sans, pixel)
    for name in FONT_CSS_FILES:
        path = os.path.join(STATIC, name)
        text = css[name] if css and name in css else read_text(path)
        if css_block(text, rel(path)) != block:
            raise BuildError(f"{rel(path)} 의 글꼴 구간이 {rel(SANS_RECORD)} 와 {rel(PIXEL_RECORD)} 에서 지은 글과 다릅니다. "
                             "python3 goethe-playground/tools/fetch_fonts.py 로 다시 써 주십시오(손으로 고치지 않습니다).")
    return out


class FontText(html.parser.HTMLParser):
    """찍힌 HTML 의 글자를 본문(IBM Plex Sans KR), 고정폭(Goethe Mono), 픽셀(Galmuri11)로 나눠 모은다. static/book.css 의 갈래를 따른다.

    고정폭: code, pre, table.lc. 본문: 그 밖의 모두와 table.lc 의 tr.res 와 tr.gloss 안의 칸, .ftype 의 p.ask(그 안의
    .trace 와 code, pre 는 고정폭).
    pre.src 의 줄 번호(::before 의 attr(data-line))도 고정폭이다. 픽셀: 픽셀 자리(PIXEL_PLACES)와 그 안(그 안의 code 는
    고정폭). 다만 PIXEL_KEEP 안의 상태 낱말(.lab)은 둘레의 갈래를 따른다. 주석, script, style, title(탭의 이름. 기기의
    글꼴로 그려진다)의 글은 쪽에 찍히지 않으므로 빼고, 속성의 글(title, aria-label 따위)도 판에 그려지지 않으므로 뺀다.
    """
    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []   # (태그, 갈래, tr.res 안인가, 갈래 이름들)
        self.serif, self.mono, self.pixel = set(), set(), set()
        self.hidden = 0

    def inside(self, tag, cls):
        return any((tag is None or t == tag) and (cls is None or cls in c) for t, _k, _r, c in self.stack)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = set((a.get("class") or "").split())
        if tag in ("tr", "td", "th", "tbody", "thead", "tfoot"):
            self.implied_close(tag)
        kind, res = (self.stack[-1][1], self.stack[-1][2]) if self.stack else ("본문", False)
        if tag in MONO_TAGS or (tag == "table" and "lc" in cls) or ("trace" in cls and res):
            kind = "고정폭"
        if tag == "tr":
            res = "res" in cls
        if tag in ("td", "th") and (res or self.inside("tr", "gloss")):
            kind = "본문"   # tr.gloss > td:last-child (앞 칸은 늘 비어 있다)
        if tag == "p" and "ask" in cls and self.inside(None, "ftype"):
            kind = "본문"   # .ftype p.ask
        for t, c in PIXEL_PLACES:
            if (t is None or t == tag) and c in cls:
                if c == "lab" and any(self.inside(kt, kc) for kt, kc in PIXEL_KEEP):
                    continue
                kind = "픽셀"
        if tag in ("script", "style", "title"):
            self.hidden += 1
        if "data-line" in a and kind == "고정폭":
            self.mono.update(a["data-line"])
        if tag not in self.VOID:
            self.stack.append((tag, kind, res, cls))

    # 표의 칸과 행은 닫는 태그 없이도 다음 칸이나 행이 닫는다(HTML 의 암시적 닫기). 조판기는 늘 닫지만, 닫지 않은
    # 칸의 갈래가 뒤 행으로 새지 않게 브라우저처럼 닫는다
    CLOSED_BY = {"td": ("td", "th"), "th": ("td", "th"), "tr": ("td", "th", "tr"),
                 "tbody": ("td", "th", "tr", "tbody", "thead", "tfoot"), "thead": ("td", "th", "tr", "tbody", "thead", "tfoot"),
                 "tfoot": ("td", "th", "tr", "tbody", "thead", "tfoot")}

    def implied_close(self, tag):
        while self.stack and self.stack[-1][0] in self.CLOSED_BY[tag]:
            self.stack.pop()

    def handle_startendtag(self, tag, attrs):
        if tag not in self.VOID:
            self.handle_starttag(tag, attrs)
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        for k in range(len(self.stack) - 1, -1, -1):
            if self.stack[k][0] == tag:
                del self.stack[k:]
                break
        if tag in ("script", "style", "title") and self.hidden:
            self.hidden -= 1

    def handle_data(self, data):
        if self.hidden:
            return
        kind = self.stack[-1][1] if self.stack else "본문"
        {"본문": self.serif, "고정폭": self.mono, "픽셀": self.pixel}[kind].update(ch for ch in data if ord(ch) >= 0x20)


def font_text(fragment):
    """찍힌 HTML(쪽 하나나 조각)의 (본문 글자, 고정폭 글자, 픽셀 글자) 집합."""
    p = FontText()
    p.feed(fragment)
    p.close()
    return p.serif, p.mono, p.pixel


JS_REGEX_BEFORE = set("(,=:[!&|?{};+-*%<>~^")   # 이 글자 뒤의 / 는 나눗셈이 아니라 정규식 글자의 시작이다
JS_REGEX_WORDS = {"return", "typeof", "case", "do", "else", "in", "of", "new", "delete", "void", "throw", "yield", "await"}
JS_ESCAPES = {"n": "\n", "t": "\t", "r": "\r", "b": "\b", "f": "\f", "v": "\v", "0": "\0"}


class ScriptError(Exception):
    pass


def js_strings(js):
    """스크립트의 문자열 글(따옴표 셋)을 차례로 돌려준다. 이스케이프(\\n, \\xHH, \\uHHHH, \\u{H…})는 그 글자로 푼다.

    주석과 정규식 글자는 건너뛰고, 템플릿의 ${…} 안은 다시 코드로 읽는다(그 안의 문자열과 템플릿도 따로 돌려준다).
    끝까지 닫히지 않은 문자열, 정규식, 템플릿, 주석이 있으면 ScriptError 다. 읽지 못한 스크립트의 글자를 놓친 채
    지나가지 않으려는 것이다. 정규식과 나눗셈은 앞의 글자나 낱말로 가른다(JS_REGEX_BEFORE, JS_REGEX_WORDS).
    """
    out, i, n = [], 0, len(js)
    stack = []          # 템플릿의 ${ 마다 [열린 중괄호 수, 그 템플릿의 글 조각]
    prev = ""           # 코드에서 마지막으로 본 공백 아닌 글자(정규식을 가르는 데 쓴다)
    word = ""           # 코드에서 마지막으로 본 낱말

    def escape(k):
        """js[k] 가 백슬래시다. (풀린 글, 다음 자리)."""
        c = js[k + 1] if k + 1 < n else ""
        if c == "x":
            return chr(int(js[k + 2:k + 4], 16)), k + 4
        if c == "u":
            if js[k + 2:k + 3] == "{":
                e = js.index("}", k + 3)
                return chr(int(js[k + 3:e], 16)), e + 1
            return chr(int(js[k + 2:k + 6], 16)), k + 6
        if c == "\n":
            return "", k + 2
        return JS_ESCAPES.get(c, c), k + 2

    def template(k, buf):
        """js[k] 는 템플릿 안의 글자다. 닫는 ` 나 ${ 까지 읽는다. (다음 자리, 끝난 까닭)."""
        while k < n:
            c = js[k]
            if c == "\\":
                t, k = escape(k)
                buf.append(t)
            elif c == "`":
                return k + 1, "end"
            elif js.startswith("${", k):
                return k + 2, "expr"
            else:
                buf.append(c)
                k += 1
        raise ScriptError("닫히지 않은 템플릿")

    def run_template(k):
        buf = []
        k, why = template(k, buf)
        if why == "end":
            out.append("".join(buf))
        else:
            stack.append([0, buf])
        return k

    try:
        while i < n:
            c = js[i]
            if js.startswith("//", i):
                j = js.find("\n", i)
                i = n if j < 0 else j
            elif js.startswith("/*", i):
                j = js.find("*/", i + 2)
                if j < 0:
                    raise ScriptError("닫히지 않은 주석")
                i = j + 2
            elif c == "/" and (prev in JS_REGEX_BEFORE or prev == "" or word in JS_REGEX_WORDS):
                j, cls = i + 1, False
                while True:
                    if j >= n or js[j] == "\n":
                        raise ScriptError("닫히지 않은 정규식")
                    if js[j] == "\\":
                        j += 2
                        continue
                    if js[j] == "[":
                        cls = True
                    elif js[j] == "]":
                        cls = False
                    elif js[j] == "/" and not cls:
                        break
                    j += 1
                i = j + 1
                while i < n and (js[i].isalnum() or js[i] == "_"):
                    i += 1
                prev, word = ")", ""
            elif c in "\"'":
                j, buf = i + 1, []
                while True:
                    if j >= n or js[j] == "\n":
                        raise ScriptError("닫히지 않은 문자열")
                    if js[j] == c:
                        break
                    if js[j] == "\\":
                        t, j = escape(j)
                        buf.append(t)
                    else:
                        buf.append(js[j])
                        j += 1
                out.append("".join(buf))
                i, prev, word = j + 1, ")", ""
            elif c == "`":
                i = run_template(i + 1)
                prev, word = ")", ""
            elif c == "{" and stack:
                stack[-1][0] += 1
                i, prev, word = i + 1, c, ""
            elif c == "}" and stack and stack[-1][0] == 0:
                depth, buf = stack.pop()
                k, why = template(i + 1, buf)
                if why == "end":
                    out.append("".join(buf))
                else:
                    stack.append([0, buf])
                i, prev, word = k, ")", ""
            else:
                if c == "}" and stack:
                    stack[-1][0] -= 1
                if c.isalnum() or c in "_$":
                    word = word + c if (prev and (prev.isalnum() or prev in "_$")) else c
                    prev = c
                elif not c.isspace():
                    prev, word = c, ""
                i += 1
    except (ValueError, IndexError) as e:
        raise ScriptError(f"이스케이프를 풀지 못했습니다: {e}")
    if stack:
        raise ScriptError("닫히지 않은 템플릿의 ${")
    return out


def script_text(js):
    """스크립트(book.js)가 쪽에 붙이는 글의 글자. 문자열 글자 가운데 ASCII 밖의 것을 모은다(방주의 안내, 띠, 단추).

    어느 갈래에 붙는지는 스크립트를 읽어야 알 수 있으므로, 빌드는 이 글자를 본문으로 보고 대조한다(조판기가 짓는
    교정지와 표는 견본의 HTML 로 따로 본다). ASCII 는 본문의 라틴 조각과 고정폭이 모두 담는다. 스크립트를 끝까지
    읽지 못하면(ScriptError) 놓친 글자가 있을 수 있으므로 BuildError 로 멈춘다(book_fonts).
    """
    # 문자열이 innerHTML 로 들어갈 수도 있으므로 HTML 의 글자 참조(&#x25B8; 따위)도 푼다
    return {ch for text in js_strings(js) for ch in html.unescape(text) if ord(ch) > 0x7E}


def sans_coverage(record):
    """{코드 포인트: 그 글자를 찍는 조각의 파일을 굵기의 차례로 늘어놓은 튜플}. 굵기마다 브라우저처럼 뒤에 적힌 조각부터,
    unicode-range 에 들고 cmap 에 있는 첫 조각을 찾는다. 굵기 모두(300, 400, 500. 결정 270)가 찍을 수 있는 글자만 담는다
    (한 굵기에만 없는 글자도 그 굵기의 자리에서는 기기의 다른 글꼴로 떨어지므로)."""
    per = []
    for face in record["faces"]:
        got = {}
        for s in reversed(face["slices"]):
            for c in parse_ranges(s["unicodeRange"]) & parse_ranges(s["cmap"]):
                got.setdefault(c, s["file"])
        per.append(got)
    return {c: tuple(g[c] for g in per) for c in per[0] if all(c in g for g in per[1:])}


def coverages():
    """갈래마다 커밋된 글꼴이 담은 코드 포인트. {"본문": ..., "고정폭": ..., "픽셀": ...}."""
    return {"본문": set(sans_coverage(read_json(SANS_RECORD))),
            "고정폭": parse_ranges(read_json(MONO_RECORD)["charset"]["ranges"]),
            "픽셀": parse_ranges(read_json(PIXEL_RECORD)["cmap"])}


def book_chars(pages, fragments, scripts):
    """판에 찍히는 글자를 {(갈래, 글자): [어디]} 로 모은다. 갈래는 "본문", "고정폭", "픽셀" 이다.

    pages 는 {쪽 이름: HTML}, fragments 는 {어디: HTML 조각}(살아 있는 도판의 견본마다 조판기가 지은 표와 교정지),
    scripts 는 {어디: 스크립트의 글} 이다. 스크립트의 글은 방주의 안내처럼 본문 자리에도, 살아 있는 도판의 판정 줄처럼
    픽셀 자리에도 붙으므로 두 갈래 모두에 넣는다.
    """
    where = {}
    for name, text in list(pages.items()) + list(fragments.items()):
        for kind, chars in zip(("본문", "고정폭", "픽셀"), font_text(text)):
            for ch in chars:
                where.setdefault((kind, ch), []).append(name)
    for name, js in scripts.items():
        for ch in script_text(js):
            for kind in ("본문", "픽셀"):
                where.setdefault((kind, ch), []).append(name)
    return where


def check_glyphs(pages, fragments, scripts):
    """판에 찍히는 모든 글자가 커밋된 글꼴에 있는지 본다(설계 8.2절, 8.4절 press "책의 모든 글자가 글꼴에 있는가").

    본문 글자는 IBM Plex Sans KR 의 굵기마다 그 글자를 unicode-range 에 담은 조각의 cmap 에, 고정폭 글자는 Goethe Mono 의
    글자 목록에, 픽셀 글자는 Galmuri11 의 cmap 에 있어야 한다. 없으면 그 글자는 기기의 다른 글꼴로 떨어지므로 멈춘다.
    공백과 줄바꿈(U+0020 미만)은 보지 않는다. 알고 둔 예외는 KNOWN_FALLBACK 에 까닭과 함께 적는다. 돌려주는 것은
    갈래마다 대조한 글자 수다.
    """
    cover = coverages()
    missing = []
    counts = {"본문": 0, "고정폭": 0, "픽셀": 0}
    for (kind, ch), at in sorted(book_chars(pages, fragments, scripts).items()):
        counts[kind] += 1
        if ord(ch) not in cover[kind] and (kind, ch) not in KNOWN_FALLBACK:
            missing.append(f"{kind} {ch!r}(U+{ord(ch):04X}) · {', '.join(sorted(set(at))[:3])}")
    if missing:
        raise BuildError("판에 찍히는 글자가 커밋된 글꼴에 없습니다(기기의 다른 글꼴로 떨어집니다). "
                         "본문 글자면 python3 goethe-playground/tools/fetch_fonts.py 를 다시 돌려 조각을 더하고, "
                         "고정폭 글자면 tools/subset_fonts.py 의 EXTRA 에 더해 주십시오. 픽셀 글자면 픽셀 자리의 글을 "
                         "보십시오(Galmuri11 은 통째로 싣습니다): " + "; ".join(missing[:20])
                         + (f" 외 {len(missing) - 20}자" if len(missing) > 20 else ""))
    return counts


def glyph_inputs(chapters, live, book_js=None):
    """check_glyphs 에 줄 (쪽, 조각, 스크립트). chapters 는 build_chapters 의 {파일 이름: 바이트}, live 는 그 live 목록이다.

    빌드와 tools/fetch_fonts.py 가 같은 입력을 쓴다(도구는 커밋된 site/ 가 아니라 지금의 원본에서 찍은 글로 조각을 고른다).
    """
    pages = {name: data.decode("utf-8") for name, data in chapters.items()}
    # 읽지 못한 판(해석 오류의 견본. 연습 7~9 의 원문 입력)에는 표가 없다(None)
    fragments = {f"{g['chapter']} 의 도판 {g['plate']['id']} 견본 {s['id']}": "\n".join(v for v in s["expected"]["html"].values() if v)
                 for g in live for s in g["samples"]}
    js = read_text(os.path.join(STATIC, "book.js")) if book_js is None else book_js
    return pages, fragments, {"static/book.js": js, "static/reading.js": read_text(os.path.join(STATIC, "reading.js"))}


def workshop_glyph_inputs():
    """작업실에 찍히는 글을 (쪽, 조각, 스크립트) 꼴로 돌려준다(PG-20). 쪽은 static/workshop.html, 스크립트는
    static/workshop.js 의 문자열, 조각은 틀의 카드(frames/<틀>/card.json)와 frames/common.json 의 글(고칠 자리의 원문
    edits 는 빼고)이다. 이름은 goethe-playground/ 아래의 경로다.

    쪽의 속성 가운데 placeholder 의 글은 빈 입력 칸에 본문 글꼴로 그려지므로 같은 이름의 조각으로 더한다(FontText 는
    속성을 빼므로).

    작업실의 양식(workshop.css)은 갈래를 나누는 규칙이 책과 다르다(원고 칸과 교정지의 줄은 고정폭, 판정 줄과 교정지의 머리,
    틀과 견본의 이름표, [찍기]의 단축키, 면주의 범위는 픽셀이다. 결정 258, 270). 그래서 빌드는
    이 글을 check_glyphs 로 대조하지 않는다. tools/fetch_fonts.py 가 갈래를 가리지 않고 조각을 고르는 근거에 넣고,
    시험(test_workshop_glyphs_are_all_in_the_committed_fonts)이 본문 글꼴과 픽셀 글꼴에 있는지 본다.
    """
    def strings(o):
        if isinstance(o, str):
            yield o
        elif isinstance(o, list):
            for v in o:
                yield from strings(v)
        elif isinstance(o, dict):
            for k, v in o.items():
                if k not in ("_about", "edits"):
                    yield from strings(v)

    def name(path):
        return os.path.relpath(path, PLAYGROUND).replace(os.sep, "/")

    page = os.path.join(STATIC, "workshop.html")
    cards = [os.path.join(FRAMES, "common.json")] + [os.path.join(FRAMES, fid, "card.json") for fid in FRAME_ORDER]
    fragments = {name(p): "\n".join(f"<p>{html_escape(t)}</p>" for t in strings(read_json(p))) for p in cards}
    text = read_text(page)
    fragments[name(page)] = "\n".join(f"<p>{t}</p>" for t in re.findall(r'\splaceholder="([^"]*)"', text))
    scripts = [os.path.join(STATIC, n) for n in ("workshop.js", "reading.js")]
    return {name(page): text}, fragments, {name(js): read_text(js) for js in scripts}


def book_fonts(chapters, live, book_js=None):
    """site/fonts/ 에 싣는 글꼴 파일([(이름, 바이트)]). 싣기 전에 판에 찍히는 글자가 모두 그 글꼴에 있는지 본다(PG-05d).

    알고 둔 예외(KNOWN_FALLBACK) 가운데 더는 판에 찍히지 않거나 이제 글꼴에 든 것이 있으면 그 예외를 지우라고 멈춘다.
    """
    pages, fragments, scripts = glyph_inputs(chapters, live, book_js)
    try:
        check_glyphs(pages, fragments, scripts)
        printed = book_chars(pages, fragments, scripts)
    except ScriptError as e:
        raise BuildError(f"static/book.js 를 끝까지 읽지 못해 쪽에 붙는 글자를 다 모으지 못했습니다({e}). "
                         "글자 포함 검사의 스크립트 읽기(press/build.py 의 js_strings)를 고쳐 주십시오.")
    cover = coverages()
    for kind, ch in KNOWN_FALLBACK:
        if (kind, ch) not in printed or ord(ch) in cover[kind]:
            raise BuildError(f"KNOWN_FALLBACK 의 {kind} {ch!r}(U+{ord(ch):04X})는 더는 예외가 아닙니다"
                             f"({'판에 찍히지 않습니다' if (kind, ch) not in printed else '이제 글꼴에 있습니다'}). press/build.py 에서 지워 주십시오.")
    return font_files()


def workshop_page(frames, max_states):
    """작업실의 지면. static/workshop.html 에 틀의 탭과 첫 틀의 이름, 범위 표시의 첫 글을 찍는다. 스크립트(renderFrameList,
    updateScope)가 자료를 받은 뒤 같은 글을 다시 그리므로, 느린 망에서 탭이 뒤늦게 끼어들며 아래의 칸을 밀지 않는다."""
    page = read_text(os.path.join(STATIC, "workshop.html"))
    tabs = "".join(f'<label><input type="radio" name="frame" value="{typeset.esc(f["id"])}"{" checked" if k == 0 else ""} disabled> {typeset.esc(f["title"])}</label>'
                   for k, f in enumerate(frames))
    for old, new in (('<div id="frame-list" class="radios"></div>', f'<div id="frame-list" class="radios">{tabs}</div>'),
                     ('<span id="frame-name">…</span>', f'<span id="frame-name">{typeset.esc(frames[0]["title"])}</span>'),
                     ('<fieldset id="sample-box">', '<fieldset id="sample-box" hidden>'),
                     ('id="scope">checked up to —</p>', f'id="scope">checked up to — · 상한 {max_states}</p>')):
        if page.count(old) != 1:
            raise BuildError(f"static/workshop.html 에 찍을 자리가 없거나 여럿입니다: {old}")
        page = page.replace(old, new)
    return page.encode("utf-8")


# ───────────────────────── 전체 ─────────────────────────


def build():
    """만들 파일들을 {절대 경로: 바이트} 로 돌려준다. 디스크에는 쓰지 않는다."""
    tree = engine_tree()
    engine = tree["goethe.py"]
    engine_sha = sha256(engine)
    engine_file = f"goethe.{engine_sha[:12]}.py.txt"
    package = []   # goethe_lang/ 의 모듈마다 해시 이름의 사본 (설계 8.3)
    for rel_path, data in tree.items():
        if rel_path.startswith(PACKAGE + "/"):
            name = rel_path[len(PACKAGE) + 1:]
            package.append({"name": name, "file": f"{PACKAGE}/{name[:-3]}.{sha256(data)[:12]}.py.txt",
                            "sha256": sha256(data), "bytes": len(data)})
    runner_bytes = read_bytes(RUNNER)
    press = [{"name": n, "file": f"press/{n}.txt", "sha256": sha256(read_bytes(os.path.join(HERE, n)))} for n in PRESS_MODULES]

    names = example_names()
    examples = {n: read_text(os.path.join(PROTOTYPE, n)) for n in names}
    examples_json = dump_json({
        "_about": "goethe-lang/prototype 의 예시 파일을 글자 그대로 담는다. press/build.py 가 만든다. 손으로 고치지 않는다.",
        "source": rel(PROTOTYPE),
        "files": examples,
    })

    versions = read_json(VERSIONS)
    py = versions["pyodide"]
    pyodide = {"version": py["version"], "python": py["python"],
               "indexURL": py["indexURL"].replace("{version}", py["version"])}

    common = read_json(os.path.join(FRAMES, "common.json"))
    common.pop("_about", None)
    frames = build_frames(tree, common)
    frames_json = dump_json(dict(common, **{
        "_about": "작업실의 틀 다섯. frames/ 의 카드와 견본에 견본의 네이티브 출력과 카드의 메시지를 채운 것이다. 견본이 없는 틀(kind 가 vocabulary)은 빈 자리의 원고와 뼈대를 싣는다. press/build.py 가 만든다. 손으로 고치지 않는다.",
        "frames": frames,
        "engineSha256": engine_sha,
    }))

    live, proofs, dialogues, rounds = [], [], [], []
    chapters = build_chapters(live=live, proofs=proofs, dialogues=dialogues, rounds=rounds)
    sheets = build_sheets()
    sheets.update(build_guides())
    sheets.update(build_vocabularies())
    sheets.update(build_language())
    plates_json = dump_json({
        "_about": "책의 살아 있는 도판(static/book.js)이 워커에 보내는 도판의 정의. 진술과 함께 읽는 파일, 지울 수 있는 행의 자리(줄과 그 줄의 원문), 인쇄 상태의 교정지 글이다. 감사 열(column 이 참인 것. 6장)은 워커에 보내지 않는다: 빌드가 열마다 네이티브로 돌린 결과(stages 의 판정 줄, 교정지 머리, 교정지)를 책이 그대로 놓는다. press/build.py 가 만든다. 손으로 고치지 않는다.",
        "plates": [g["plate"] for g in live],
    })

    proofs_json = dump_json({
        "_about": "연습의 빌드의 증명(설계 6.3절 3. 10절 5단계 PG-07b). 연습마다 증명한 견본(시작 상태, 모범 답안, 틀린 답의 견본)의 명령별 종료 코드와 마지막 명령의 교정지 글과 판정(is: 합격이면 pass, 아니면 보일 힌트의 id, 없으면 null), 덮은 조합의 수(states), 보인 적이 있는 힌트(hints), 문항만 있는 연습의 판정표(table: 문항의 차례대로 답을 '|' 로 이은 열쇠 → 판정)다. 책(static/book.js)은 문항의 판정을 table 에서 읽고, 자체 검사(static/selftest.js)는 자리가 있는 연습의 견본을 워커로 다시 돌려 견준다. press/build.py 가 만든다. 손으로 고치지 않는다.",
        "lessons": proofs,
    })

    selftest_json = dump_json({
        "_about": "자체 검사(static/selftest.js)가 견줄 네이티브 CLI 출력. 들인 파일의 줄 끝과 BOM 이 CLI 와 같은 결과를 내는지 본다. 책의 살아 있는 도판(plates)은 견본마다 워커와 같은 함수(press/slots.py 의 plate_job)를 네이티브에서 돌린 교정지와 도판의 HTML 이다. specimens 는 책에 싣지 않는 자리의 견본(네 종류와 원문 입력)이고, 자체 검사가 5장에 넣어 같은 길로 견준다. dialogues 는 문답 도판(7장)의 문항마다 인쇄 상태의 판정 줄과 교정지, 답마다 보일 HTML 이다(빌드가 찍어 쪽의 template 에 둔 것과 같다). round 는 서장 도판(앞붙이의 한 바퀴)마다 도판의 HTML 과, 명령을 돌린 도판이면 그 진술의 원문(feature), 명령마다의 교정지, 도판에 고른 줄(picks)이다. 자체 검사가 같은 원문을 워커로 다시 돌려 견준다. press/build.py 가 만든다.",
        "cases": fidelity_cases(tree, frames, common["maxStates"]),
        "questionWatch": question_watch(frames),
        "plates": [dict({"plate": g["plate"]["id"], "chapter": g["chapter"], "samples": g["samples"]},
                        **({"column": True} if g["plate"].get("column") else {}), **({"cut": g["cut"]} if g.get("cut") else {}))
                   for g in live],
        "specimens": [dict(slot_specimen(), chapter="ch05.html")],
        "dialogues": dialogues,
        "round": [dict(g, page=next(w["file"] for w in read_json(IMPOSITION).get("front", []) if "plates" in w)) for g in rounds],
    })

    guide = read_text(GUIDE_AI)
    brief_json = dump_json({
        "_about": "청탁서에 싣는 AI 작업 지침의 전문이다(설계 7.5절). press/build.py 가 만든다. 손으로 고치지 않는다.",
        "guide": {"source": rel(GUIDE_AI), "sha256": sha256(guide.encode("utf-8")), "text": guide},
    })

    manifest = dump_json({
        "_about": "엔진과 작업실 자료의 이름과 해시, Pyodide 의 판. press/build.py 가 만든다. 손으로 고치지 않는다.",
        "engine": {"file": engine_file, "sha256": engine_sha, "bytes": len(engine), "source": rel(os.path.join(PROTOTYPE, "goethe.py")),
                   "package": {"dir": PACKAGE, "source": rel(os.path.join(PROTOTYPE, PACKAGE)), "files": package}},
        "runner": {"file": "press/runner.py.txt", "sha256": sha256(runner_bytes), "source": rel(RUNNER)},
        "press": {"dir": "press", "source": rel(HERE), "files": press},
        "plates": {"file": "plates.json", "sha256": sha256(plates_json)},
        "proofs": {"file": "proofs.json", "sha256": sha256(proofs_json)},
        "examples": {"file": "examples.json", "sha256": sha256(examples_json), "files": names},
        "frames": {"file": "frames.json", "sha256": sha256(frames_json)},
        "brief": {"file": "brief.json", "sha256": sha256(brief_json)},
        "pyodide": pyodide,
        "versionsSource": rel(VERSIONS),
    })

    expected = dump_json({
        "_about": "run_demo.sh 의 명령을 같은 순서로, 한 폴더에서 네이티브 CLI 로 돌린 출력과 종료 코드. press/build.py 가 만든다.",
        "engineSha256": engine_sha,
        "examplesSha256": sha256(examples_json),
        "demoSource": rel(os.path.join(PROTOTYPE, "run_demo.sh")),
        "steps": demo_runs(),   # 부록 나(build_chapters)와 같은 실행이다. 한 번만 돈다
    })

    out = {
        os.path.join(ENGINE_DIR, engine_file): engine,
        **{os.path.join(ENGINE_DIR, *f["file"].split("/")): tree[f"{PACKAGE}/{f['name']}"] for f in package},
        **{os.path.join(ENGINE_DIR, *f["file"].split("/")): read_bytes(os.path.join(HERE, f["name"])) for f in press},
        os.path.join(ENGINE_DIR, "plates.json"): plates_json,
        os.path.join(ENGINE_DIR, "proofs.json"): proofs_json,
        os.path.join(ENGINE_DIR, "examples.json"): examples_json,
        os.path.join(ENGINE_DIR, "frames.json"): frames_json,
        os.path.join(ENGINE_DIR, "brief.json"): brief_json,
        os.path.join(ENGINE_DIR, "selftest.json"): selftest_json,
        os.path.join(ENGINE_DIR, "manifest.json"): manifest,
        os.path.join(SITE, "lab", "expected.json"): expected,
    }
    for page in PAGES:
        out[os.path.join(SITE, page)] = read_bytes(os.path.join(STATIC, page))
    out[os.path.join(SITE, "workshop.html")] = workshop_page(frames, common["maxStates"])
    for name, data in list(chapters.items()) + list(sheets.items()):
        out[os.path.join(SITE, *name.split("/"))] = data
    for asset in ASSETS:
        out[os.path.join(SITE, "static", asset)] = read_bytes(os.path.join(STATIC, asset))
    for name, data in book_fonts(dict(chapters, **sheets), live):
        out[os.path.join(SITE, "fonts", name)] = data
    return out, engine_file


# 빌드가 통째로 맡는 폴더. 이 안에서 빌드가 찍지 않은 파일은 낡은 것이다(옛 해시의 엔진, 지운 스크립트 따위).
OWNED_DIRS = [ENGINE_DIR, os.path.join(SITE, "static"), os.path.join(SITE, "fonts"), os.path.join(SITE, "language")]


def stale_files(outputs):
    """(남은 파일, 대소문자만 다른 파일) 을 돌려준다.

    macOS 처럼 대소문자를 가리지 않는 파일 시스템에서는 이름의 대소문자만 다른 옛 파일이 새 산출물과
    같은 파일이다. 그런 파일을 남은 파일로 보고 지우면 방금 쓴 산출물이 지워진다. 그래서 따로 센다.
    .DS_Store 는 macOS 의 Finder 가 만드는 것이라 세지 않는다(.gitignore 에 있다).
    """
    keep = set(outputs)
    keep_lower = {k.lower() for k in outputs}
    stale, case = [], []
    for root_dir in OWNED_DIRS:
        for dirpath, _dirnames, filenames in os.walk(root_dir):
            for fn in filenames:
                path = os.path.join(dirpath, fn)
                if path in keep or fn == ".DS_Store":
                    continue
                (case if path.lower() in keep_lower else stale).append(path)
    return sorted(stale), sorted(case)


def fix_case(path):
    """path 의 site/ 아래 마디(폴더와 파일) 가운데 대소문자만 다른 옛 이름이 있으면 path 의 이름으로 바꾼다."""
    parts = os.path.relpath(path, SITE).split(os.sep)
    cur = SITE
    for part in parts:
        target = os.path.join(cur, part)
        if os.path.isdir(cur):
            for other in os.listdir(cur):
                if other != part and other.lower() == part.lower():
                    tmp = os.path.join(cur, other + ".rename-tmp")
                    os.rename(os.path.join(cur, other), tmp)
                    os.rename(tmp, target)
                    break
        cur = target


def main(argv=None):
    ap = argparse.ArgumentParser(description="goethe-playground 의 site/ 를 찍습니다.")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true",
                    help="쓰지 않고 site/ 가 지금의 원본과 같은지만 봅니다. 다르면 1로 끝납니다.")
    mode.add_argument("--report", action="store_true",
                    help="찍지 않고 원고 인용 대조 보고만 코드 블록마다 보입니다. 다른 곳이 있어도 0으로 끝납니다.")
    args = ap.parse_args(argv)

    try:
        if args.report:
            for line in report_lines(citation_report(), read_json(IMPOSITION)["manuscript"]):
                print(line)
            return 0
        outputs, engine_file = build()
        # 원고 인용 대조 보고(설계 8.4절 press 의 "보고"). 다른 곳이 있어도 빌드를 멈추지 않는다
        summary = report_summary(citation_report(), read_json(IMPOSITION)["manuscript"])
    except BuildError as e:
        print(f"빌드가 멈췄습니다: {e}")
        return 2
    stale, case = stale_files(outputs)

    if args.check:
        problems = []
        for path, data in sorted(outputs.items()):
            if not os.path.exists(path):
                problems.append(f"없음  {rel(path)}")
            elif read_bytes(path) != data:
                problems.append(f"다름  {rel(path)}")
        problems += [f"남음  {rel(p)} (빌드가 찍지 않은 파일)" for p in stale]
        problems += [f"이름  {rel(p)} (대소문자가 산출물과 다름)" for p in case]
        if problems:
            print("site/ 가 지금의 원본과 다릅니다. python3 goethe-playground/press/build.py 를 돌려 주십시오.")
            for line in problems:
                print("  " + line)
            return 1
        print(f"site/ 가 지금의 원본과 같습니다 (엔진 {engine_file}, 파일 {len(outputs)}개).")
        print(summary)
        return 0

    for path, data in sorted(outputs.items()):
        fix_case(path)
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
    print(summary)
    return 0


if __name__ == "__main__":
    sys.exit(main())
