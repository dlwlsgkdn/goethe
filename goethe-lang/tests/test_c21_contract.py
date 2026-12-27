# -*- coding: utf-8 -*-
"""C-21: goethe-playground 가 같은 인터프리터 안에서 부르는 접점(설계 5.1절 G1, G4, G6, G7).

  cd goethe-lang
  python3 -m unittest tests.test_c21_contract

- goethe.run(argv, progress=None) 는 결과를 돌려주고 아무것도 찍지 않으며, 어떤 예외도 밖으로 새지 않는다.
- goethe.render(결과) 는 CLI 가 표준 출력에 찍는 것과 같은 글이다. 적합성 사례 전부와 잘못된 입력 97종으로 본다.
  CLI 가 Traceback 으로 죽는 입력에서는 빈 글과 종료 코드 3이다(설계 10절 2단계의 조건 3).
- goethe.main(argv=None) 은 둘을 잇는다. 사람용 출력과 종료 코드는 예전 CLI 와 같다.
- questions 는 변이 하나를 끝낼 때마다 progress 를 부른다(조건 7).
- 조판기가 읽는 파서의 속성(G6)이 그대로 있다.

잘못된 입력 97종은 goethe-playground/research/bad-inputs-97/robust.py 의 사례를 그 자리에서 읽는다(복사하지 않는다).
사례마다 prototype/ 을 적합성 묶음과 같은 방식으로 임시 폴더에 복사하고 robust.py 의 고침을 가한다.
"""
import contextlib
import importlib.util
import io
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor

from tests import conformance

REPO = os.path.dirname(conformance.GOETHE_LANG)
BAD_INPUTS = os.path.join(REPO, "goethe-playground", "research", "bad-inputs-97", "robust.py")
FIXTURES = os.path.join(conformance.HERE, "..", "fixtures")
WORKERS = max(2, min(8, os.cpu_count() or 2))

sys.path.insert(0, conformance.PROTOTYPE)
import goethe  # noqa: E402

# 임시 폴더의 사본에서 run() 과 render() 를 돌리는 스크립트. 인자는 argv 목록의 JSON 이고, 마지막 argv 의 결과를 찍는다.
# 앞의 argv 들은 장부를 쌓는 setup 이다. 사본의 goethe.py 를 쓰므로 사례끼리 모듈과 장부를 나누지 않는다.
INPROC = r'''
import contextlib, io, json, sys
sys.dont_write_bytecode = True
sys.path.insert(0, ".")
out = {"leak": None}
try:
    import goethe
    stray = io.StringIO()
    with contextlib.redirect_stdout(stray), contextlib.redirect_stderr(stray):
        for argv in json.loads(sys.argv[1]):
            res = goethe.run(argv)
            text = goethe.render(res)
    out.update(res=json.loads(json.dumps(res)), text=text, stray=stray.getvalue())
except BaseException as e:
    out = {"leak": "%s: %s" % (type(e).__name__, e)}
# 로그의 이름은 짝 없는 대리 문자일 수 있어(C-63 의 사례) ASCII 로 싣는다
sys.stdout.write(json.dumps(out))
'''


# 잘못된 입력 97종의 명령 하나의 시간 제한(초). O09(주문 6개의 큰 범위의 check)가 Python 3.9 의 --full 안에서 적합성 묶음의
# 제한 300초에 닿아(main 299.8초) 이 시험만 넉넉히 둔다(199-0 의 답 (가), 사용자가 2026-12-20 에 정함, 결정 282). 사례가 보는
# 것은 그대로다
BAD_INPUT_TIMEOUT = 1200


def inproc(cwd, argvs, timeout=None):
    env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run([sys.executable, "-c", INPROC, json.dumps(argvs)], cwd=cwd, env=env,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout or conformance.TIMEOUT)
    try:
        return json.loads(p.stdout.decode("utf-8"))
    except ValueError:
        return {"leak": "프로세스가 결과 없이 끝남 (종료 %s): %s" % (p.returncode, p.stderr.decode("utf-8")[-300:])}


def line_of(argv):
    return " ".join(shlex.quote(a) for a in argv)


def frameless(res):
    """internal-error 의 결과에서 예외가 난 함수의 이름과 예외의 글을 … 로 바꾼 것. 둘 다 스택의 깊이에 따라 다르다
    (Python 3.9 의 RecursionError 는 글 끝에 ' while calling a Python object' 가 붙기도 한다. C-48 의 독립 검토)."""
    params = res["errors"][0]["params"]
    f, detail = params["function"], json.dumps(params["detail"], ensure_ascii=False)
    text = json.dumps(res, ensure_ascii=False)
    text = text.replace(f", {f})", ", …)").replace(f'"function": "{f}"', '"function": "…"')
    return json.loads(text.replace(f'"detail": {detail}', '"detail": "…"'))


def bad_input_cases():
    spec = importlib.util.spec_from_file_location("robust", BAD_INPUTS)
    rb = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rb)
    return rb.CASES


@contextlib.contextmanager
def demo_folder():
    """prototype/ 의 사본에서 cwd 를 잠깐 바꾼다. 이 프로세스의 goethe 로 그 폴더의 파일을 읽는다."""
    d = tempfile.mkdtemp(prefix="goethe-c21-")
    saved = os.getcwd()
    try:
        conformance.copy_prototype(d)
        os.chdir(d)
        yield d
    finally:
        os.chdir(saved)
        shutil.rmtree(d, True)


def copy_fixture(d, name):
    shutil.copy(os.path.join(FIXTURES, name), os.path.join(d, name))


class RenderIsTheCliTest(unittest.TestCase):
    def test_conformance_cases(self):
        """적합성 사례마다 render(run(argv)) 가 기대 출력과 같고 종료 코드도 같다. --json 사례는 결과가 같다."""
        def one(case_dir):
            cmd = conformance.command_lines(os.path.join(case_dir, "cmd"))[0]
            setup = conformance.command_lines(os.path.join(case_dir, "setup"))
            work = tempfile.mkdtemp(prefix="goethe-c21-case-")
            try:
                conformance.copy_prototype(work)
                conformance.place_inputs(case_dir, conformance.GOETHE_LANG, work)
                return case_dir, cmd, inproc(work, [shlex.split(s) for s in setup] + [shlex.split(cmd)])
            finally:
                shutil.rmtree(work, True)

        with ThreadPoolExecutor(WORKERS) as ex:
            done = list(ex.map(one, conformance.find_cases(conformance.HERE)))
        self.assertGreater(len(done), 90)
        for case_dir, cmd, o in done:
            with self.subTest(case=os.path.basename(case_dir)):
                self.assertIsNone(o["leak"])
                self.assertEqual(o["stray"], "", "run() 과 render() 는 아무것도 찍지 않는다")
                out, code = conformance.read_expected(case_dir)
                self.assertEqual(o["res"]["exit"], code)
                if "--json" in shlex.split(cmd):
                    self.assertEqual(o["res"], json.loads(out))
                else:
                    self.assertEqual(o["text"], out)

    def test_bad_inputs_97(self):
        """잘못된 입력 97종: run() 밖으로 새는 예외가 없고, 글과 종료 코드가 CLI 와 같다(조건 3)."""
        def one(c):
            cid, desc, args, fn = c
            work = tempfile.mkdtemp(prefix="goethe-c21-bad-")
            try:
                conformance.copy_prototype(work)
                fn(work)
                twin = work + "-run"
                shutil.copytree(work, twin)     # 장부를 쓰는 명령이 있어 두 실행이 같은 폴더를 보게 사본에서 돌린다
                try:
                    code, out, err = conformance.run_goethe(work, line_of(args), timeout=BAD_INPUT_TIMEOUT)
                    return cid, desc, code, out, err, inproc(twin, [args], timeout=BAD_INPUT_TIMEOUT)
                finally:
                    shutil.rmtree(twin, True)
            finally:
                shutil.rmtree(work, True)

        cases = bad_input_cases()
        self.assertEqual(len(cases), 97)
        with ThreadPoolExecutor(WORKERS) as ex:
            done = list(ex.map(one, cases))
        crashed = []
        for cid, desc, code, out, err, o in done:
            with self.subTest(case=cid, desc=desc):
                self.assertIsNone(o["leak"])
                self.assertEqual(o["stray"], "")
                res = o["res"]
                if "Traceback" in err:
                    crashed.append(cid)
                    self.assertEqual((o["text"], res["exit"]), ("", 3))
                    self.assertEqual([(d["code"], d["kind"]) for d in res["errors"]], [("internal-error", "internal")])
                else:
                    self.assertEqual((o["text"], res["exit"]), (out, code))
        # G5: 기능 파일의 첫 줄은 더 이상 Traceback 이 아니다(PR #16 의 남은 질문 1).
        self.assertEqual([c for c in crashed if c.startswith("F")], [])


class RunTest(unittest.TestCase):
    def run_quietly(self, argv, progress=None):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            res = goethe.run(argv, progress=progress)
        self.assertEqual(buf.getvalue(), "")
        json.dumps(res)
        return res

    def test_usage_errors_are_results(self):
        """인자 오류는 SystemExit 가 아니라 종료 2의 결과다. CLI 처럼 표준 출력에는 아무것도 없다."""
        for argv in ([], ["check"], ["frobnicate", "x"], ["test", "place_order.goethe"], ["check", "a", "--walks", "x"]):
            with self.subTest(argv=argv):
                res = self.run_quietly(argv)
                self.assertEqual(res["exit"], 2)
                self.assertEqual([(d["code"], d["kind"]) for d in res["errors"]], [("bad-arguments", "usage")])
                self.assertEqual(goethe.render(res), "")

    def test_help_is_the_cli_help(self):
        with demo_folder() as d:
            for argv in (["--help"], ["check", "--help"]):
                with self.subTest(argv=argv):
                    res = self.run_quietly(argv)
                    code, out, _ = conformance.run_goethe(d, line_of(argv))
                    self.assertEqual((goethe.render(res), res["exit"]), (out, code))

    def test_internal_error_is_wrapped(self):
        """검사기가 메시지를 달지 못한 예외는 종료 3과 kind internal 의 진단이다(G4). CLI 의 사람용 출력은 그대로다.

        본보기는 더하기를 1000번 이은 식을 다루다가 RecursionError 로 멈추는 것이다(이은 항마다 식의 나무가 한 겹 깊어진다).
        그 앞의 본보기(괄호를 3000겹 겹친 식)는 C-70 이 괄호의 겹에 상한을 두어 expr-syntax 가 되었다(결정 384). 더 예전 본보기는 승인 기록(place_order.approval)이 폴더일 때 audit 이 IsADirectoryError 로 멈추는 것(C-47 이 남긴 멈춤)
        이었는데, 평가 반복 7바퀴의 오류 2를 고친 C-48 부터 approval-syntax 다. 그 전의 본보기(옛 꼴의 매개변수 없는 정의의
        뺄셈이 탐색에서 IndexError)는 C-37 사가 옛 꼴을 오류로 올리며 사라졌다. 예외의 글이 판에 따라 다를 수 있어 적합성
        사례(c21-json-internal-error)로는 두지 못하므로, 그 사례가 보던 JSON 의 꼴을 여기서 본다. 이 멈춤을 고치는 작업은
        본보기를 다시 바꾼다.
        """
        with demo_folder() as d:
            path = os.path.join(d, "place_order.goethe")
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
            count = "(count of PaymentRequested(order)) at most 1"
            self.assertEqual(text.count(count), 1)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text.replace(count, "((count of PaymentRequested(order))" + " + 0" * 1000 + ") at most 1"))
            argv = ["check", "place_order.goethe"]
            res = self.run_quietly(argv)
            self.assertEqual(res["exit"], 3)
            self.assertEqual(res["summary"], {"result": "error", "errors": 1, "warnings": 0, "notes": 0})
            (e,) = res["errors"]
            self.assertEqual((e["code"], e["severity"], e["kind"]), ("internal-error", "error", "internal"))
            self.assertEqual(e["params"]["exception"], "RecursionError")
            self.assertEqual(e["message"], "검사기가 이 입력을 처리하다가 멈췄습니다 (RecursionError, "
                                           f"{e['params']['function']})")
            self.assertIn("maximum recursion depth exceeded", e["params"]["detail"])
            self.assertEqual((e["who"], e["trace"], e["ask_human"]), (None, None, "conditional"))
            self.assertEqual(set(e["location"].values()), {None})
            self.assertEqual([f["id"] for f in e["repairs"]["forbidden"]], ["weaken-invariant", "edit-human-files"])
            self.assertEqual(goethe.render(res), "")
            code, out, _ = conformance.run_goethe(d, line_of(argv + ["--json"]))
            # 멈춘 함수와 예외의 글은 스택의 깊이에 따라 다르다(이 프로세스는 unittest 의 틀 위에서 돈다). 그 둘만 빼고 같다
            self.assertEqual((code, frameless(json.loads(out))), (3, frameless(res)))
            code, out, err = conformance.run_goethe(d, line_of(argv))
            self.assertEqual((code, out), (1, ""))
            self.assertIn("Traceback", err)

    def test_an_approval_folder_is_no_longer_internal(self):
        """예전 본보기(폴더인 승인 기록)는 C-48(평가 반복 7바퀴의 오류 2)부터 approval-syntax 한 줄, 종료 코드 2 다."""
        with demo_folder() as d:
            os.remove(os.path.join(d, "place_order.approval"))
            os.mkdir(os.path.join(d, "place_order.approval"))
            res = self.run_quietly(["audit", "place_order.goethe"])
            self.assertEqual((res["exit"], [x["code"] for x in res["errors"]]), (2, ["approval-syntax"]))

    def test_exceptions_from_anywhere_do_not_leak(self):
        """구현 파일이 sys.exit 를 부르거나 진행 콜백이 예외를 던져도 run() 밖으로 새지 않는다."""
        with demo_folder() as d:
            with open(os.path.join(d, "exits.py"), "w", encoding="utf-8") as fh:
                fh.write("import sys\nsys.exit(7)\n")
            res = self.run_quietly(["test", "place_order.goethe", "--impl", "exits.py"])
            # C-20 비교(발견 7): 구현은 별도 프로세스에서 불러온다. 불러오다 끝나면 불러오지 못한 구현이다
            self.assertEqual((res["exit"], res["errors"][0]["code"]), (2, "impl-load"))

            def boom(p):
                raise RuntimeError("stop")
            res = self.run_quietly(["questions", "place_order.goethe"], progress=boom)
            self.assertEqual((res["exit"], res["errors"][0]["params"]["exception"]), (3, "RuntimeError"))

    def test_main_joins_run_and_render(self):
        """main(argv) 는 CLI 와 같은 글을 찍고 종료 코드를 돌려준다. argv 가 없으면 sys.argv 를 읽는다."""
        with demo_folder():
            for name, argv in (("c01-demo-1-check", ["check", "place_order.goethe"]),
                               ("c01-demo-2-check-missing-row", ["check", "place_order_missing_row.goethe"]),
                               ("c01-parse-error", None)):
                case = os.path.join(conformance.HERE, name)
                if argv is None:
                    copy_fixture(".", "parse_error.goethe")
                    argv = shlex.split(conformance.command_lines(os.path.join(case, "cmd"))[0])
                out, code = conformance.read_expected(case)
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    self.assertEqual(goethe.main(argv), code)
                self.assertEqual(buf.getvalue(), out)
            saved = sys.argv
            sys.argv = ["goethe.py", "check", "place_order.goethe"]
            try:
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    self.assertEqual(goethe.main(), 0)
            finally:
                sys.argv = saved
            self.assertIn("결과: 통과", buf.getvalue())

    def test_feature_header(self):
        """기능 파일의 첫 줄(빈 파일, 첫 줄 없음, uses 없음)은 Traceback 이 아니라 오류 한 줄이다(G5)."""
        texts = {"empty": "", "no-uses": "feature PlaceOrder\n", "comment-first": "-- 주석\nfeature PlaceOrder uses Commerce\n"}
        with demo_folder() as d:
            for name, text in texts.items():
                with self.subTest(name=name):
                    with open(os.path.join(d, "f.goethe"), "w", encoding="utf-8") as fh:
                        fh.write(text)
                    code, out, err = conformance.run_goethe(d, "check f.goethe")
                    self.assertEqual(code, 2)
                    self.assertNotIn("Traceback", err)
                    self.assertTrue(out.startswith("오류: f.goethe:1: 기능 파일의 첫 줄"), out)
                    res = self.run_quietly(["check", "f.goethe"])
                    self.assertEqual(res["errors"][0]["code"], "feature-header")
                    self.assertEqual(res["errors"][0]["location"]["line"], 1)


class ProgressTest(unittest.TestCase):
    def test_questions_reports_each_mutant(self):
        """questions 가 변이 하나를 끝낼 때마다 진행을 알린다. 데모의 변이 7개에 7번(조건 7). 결과는 그대로다."""
        with demo_folder():
            seen = []
            res = goethe.run(["questions", "place_order.goethe"], progress=seen.append)
        # 진행 알림이 없을 때의 결과는 적합성 사례 c03-json-demo-5-questions 가 고정한다. questions 를 두 번 돌리지 않으려고
        # 그 기대 출력과 견준다(C-20 비교에서 변이가 34개로 늘어 시험이 느려졌다)
        out, _ = conformance.read_expected(os.path.join(conformance.HERE, "c03-json-demo-5-questions"))
        self.assertEqual(res, json.loads(out))
        # C-20 비교(발견 6): 연산자를 넓히기 전에는 7. P-06 의 어휘로 34 에서 35. C-37 사의 새 꼴(I6~I10, 정의 line_reserved,
        # 효과의 양, 6행의 조건)로 35 에서 41
        self.assertEqual(res["mutants"], 41)
        self.assertEqual([(p["command"], p["done"], p["total"]) for p in seen],
                         [("questions", n, 41) for n in range(1, 42)])
        for p in seen:
            self.assertTrue(p["target"] and p["change"])
            json.dumps(p)

    def test_other_commands_do_not_call_progress(self):
        with demo_folder():
            seen = []
            goethe.run(["check", "place_order.goethe"], progress=seen.append)
        self.assertEqual(seen, [])


class ParserPropertiesTest(unittest.TestCase):
    """조판기가 같은 인터프리터에서 goethe.load() 로 읽는 파서의 속성(G6). 이름을 바꾸면 조판기가 깨진다."""

    def test_feature_attributes(self):
        with demo_folder():
            vocab, feat, world = goethe.load("place_order.goethe")
            # C-20 비교(발견 6): 예전에는 7. P-06 의 어휘로 34 에서 35. C-37 사의 새 꼴로 35 에서 41
            self.assertEqual(len(goethe.mutants(vocab, feat)), 41)
        for a in ("name", "uses", "approval", "path", "present", "section_lines", "subject", "received", "emitted",
                  "timers", "resting", "rows", "assumptions", "invariants", "within", "delegated", "outside",
                  "examples"):
            self.assertTrue(hasattr(feat, a), a)
        self.assertEqual((feat.name, feat.uses), ("PlaceOrder", "Commerce"))
        row_keys = {"id", "in", "on", "kind", "guard", "guard_text", "next", "emits", "since", "handler", "line"}
        for r in feat.rows:
            self.assertLessEqual(row_keys, set(r), r)
            self.assertIsInstance(r["line"], int)
        statement_keys = {"assumptions": {"id", "text", "requires", "line"},
                          "invariants": {"id", "text", "requires", "line"},
                          "within": {"id", "text", "requires", "line"},
                          "delegated": {"id", "text", "line"}, "outside": {"id", "text", "line"},
                          "examples": {"id", "line", "trace", "expect_text"}, "timers": {"id", "text", "line"}}
        for attr, keys in statement_keys.items():
            items = getattr(feat, attr)
            self.assertTrue(items, attr)
            for s in items:
                self.assertLessEqual(keys, set(s), (attr, s))
                self.assertIsInstance(s["line"], int)
        self.assertEqual([r["id"] for r in feat.rows][:3], ["1", "2", "3"])
        self.assertEqual(vocab.name, "Commerce")
        self.assertTrue(world.name)


if __name__ == "__main__":
    unittest.main()
