# -*- coding: utf-8 -*-
"""C-78 의 시험. 평가 반복 21바퀴의 오류 일곱과, 소유자가 정한 규칙 셋이다(결정 425~428).

  cd goethe-lang
  python3 -m unittest tests.test_c78_review_loop_21

규칙은 셋이다. 어휘의 정의의 예·아니오 답을 값으로 담는다(425). 효과가 있는 사건은 행의 emits 에서만 내보낸다(426). test 에서 구현이 꼭
돌려줘야 하는 필드는 state 줄의 필드만이다(427). 출력째로 지키는 것은 적합성 사례 c78-* 이다.
"""
import os
import re
import subprocess
import sys
import unittest

from tests.test_c42_review_fixes import Copy, read
from tests.test_c61_review_fixes import messages
from tests.test_c63_review_fixes import FIX, ROOT, shell
from tests.test_c77_owner_rules import said, told

C78 = os.path.join(FIX, "c78")
DOCS = os.path.join(ROOT, "docs")
KIT = os.path.join(ROOT, "tools", "adapter_kit.py")


def folder(test, name, home=C78):
    """fixtures/c78(이나 home)의 폴더 하나의 사본. 어댑터의 실행 권한도 옮긴다."""
    src = os.path.join(home, name)
    c = Copy(test, sorted(n for n in os.listdir(src) if os.path.isfile(os.path.join(src, n)) and not n.startswith(".")), src)
    for n in os.listdir(c.dir):
        os.chmod(c.path(n), os.stat(os.path.join(src, n)).st_mode)
    return c


class Sample(unittest.TestCase):
    """견본 하나를 고쳐 돌린다."""

    HOME, FOLDER, WORLD = C78, None, None

    def setUp(self):
        self.c = folder(self, self.FOLDER, self.HOME)

    def source(self, fn):
        """고치기 전의 견본의 자리."""
        return os.path.join(self.HOME, self.FOLDER, fn)

    def run_on(self, name, *edits, argv=("check",), files=()):
        """name 의 글을 edits 대로 고치고 명령을 돌린 결과. files 는 함께 고칠 파일 [(이름, 옛 글, 새 글)]."""
        for fn, changes in [(name, edits), *((fn, [(old, new)]) for fn, old, new in files)]:
            text = read(self.source(fn))
            for old, new in changes:
                self.assertIn(old, text)
                text = text.replace(old, new)
            self.c.write(fn, text)
        return self.c.run(argv[0], name, *argv[1:], "--world", self.WORLD)

    def one(self, res, code, word):
        """오류가 하나이고 그 글에 word 가 있다. 그 글을 돌려준다."""
        exit_code, got = told(res)
        self.assertEqual((exit_code, len(got)), (code, 1), got)
        self.assertIn(word, got[0][1])
        return got[0][1]


class BasedConditionTest(Sample):
    """오류 1: 조건에서 since 로 감싼 예·아니오 단위의 부름을 equals yes 로 견준다."""

    FOLDER, WORLD = "jar", "jars.world"
    CALL = "(Big(n: jar.n - 1) since I1)"

    def test_the_four_places(self):
        """when, always, within, expect 네 자리가 use.goethe 에 있다. 근거 없는 꼴과 답이 같다."""
        self.assertEqual(said(self.run_on("use.goethe")), (0, []))
        self.assertEqual(said(self.run_on("use.goethe", ("whenever jar.state equals Shut: (", "whenever jar.state equals Open: ("))),
                         (1, ["invariant-broken"]))
        self.assertEqual(said(self.run_on("use.goethe", ("Told(jar): " + self.CALL + " equals yes", "Told(jar): " + self.CALL + " equals no")))[0], 1)
        self.assertEqual(said(self.run_on("use.goethe", ("(Big(n: j1.n - 1) since I1) equals yes", "(Big(n: j1.n - 1) since I1) equals no"))),
                         (1, ["example-conflict"]))

    def test_the_other_bases(self):
        for new in ("(Big(n: jar.n) since Big.I1)", "Big(n: (jar.n - 1) since I1)", "(Big(n: (jar.n - 1) since I1) since Big.I1)"):
            with self.subTest(new=new):
                self.assertEqual(said(self.run_on("use.goethe", (self.CALL, new)))[0], 0)

    def test_still_not_a_condition_by_itself(self):
        """부름은 그대로 조건이 되지 않는다(결정 260). 근거를 붙여도 같다."""
        for call in ("Big(n: jar.n)", "(Big(n: jar.n) since Big.I1)", "Big(n: jar.n) since Big.I1"):
            with self.subTest(call=call):
                self.one(self.run_on("use.goethe", (f"whenever jar.state equals Shut: {self.CALL} equals yes", f"whenever jar.state equals Shut: ({call})")),
                         2, "그대로 조건이 되지 않습니다")

    def test_only_yes_and_no(self):
        res = self.run_on("use.goethe", (f"Told(jar): {self.CALL} equals yes", f"Told(jar): {self.CALL} equals High"))
        self.assertEqual(res["exit"], 2, messages(res))
        res = self.run_on("use.goethe", (f"Told(jar): {self.CALL} equals yes", f"Told(jar): {self.CALL} at least 1"))
        self.assertEqual(res["exit"], 2, messages(res))

    def test_a_missing_basis(self):
        """근거를 지우면 넘긴 수의 근거가 없다는 오류가 그대로 난다."""
        text = " ".join(messages(self.run_on("use.goethe", ("(Big(n: jar.n - 1) since I1) equals yes", "Big(n: jar.n - 1) equals yes"))))
        self.assertIn("한계 0~4 를 넘을 수 있는데 since 근거가 없습니다", text)


class ArgumentPlaceTest(Sample):
    """오류 4: since 를 적지 못하는 자리에서 준 인자가 한계를 넘을 수 있으면, 그 자리에서 할 수 있는 일을 적는다."""

    FOLDER, WORLD = "jar", "jars.world"
    CUE = "Grade(n: larger of (n - 1) and 0)"

    def test_the_condition(self):
        res = self.run_on("twice.goethe")
        for text in messages(res):
            self.assertIn(f"함수의 when 갈래의 조건 에는 since 를 적지 못하므로, '{self.CUE}' 처럼", text)
        self.assertEqual(said(res), (1, ["no-basis"] * 2))
        self.assertEqual(said(self.run_on("twice.goethe", ("Grade(n: n - 1)", self.CUE))), (0, []))

    def test_the_head(self):
        self.one(self.run_on("pair.goethe"), 1, f"결정표의 머리 행의 식 에는 since 를 적지 못하므로, '{self.CUE}' 처럼")
        self.assertEqual(said(self.run_on("pair.goethe", ("Grade(n: n - 1)", self.CUE))), (0, []))

    def test_requires_always_and_expect(self):
        fine = ("Grade(n: n - 1)", self.CUE)
        for place, old, new in (("requires", "requires\n  none", "requires\n  either (Grade(n: n - 1) equals High) or (n at least 0)"),
                                ("always 의 명제", "result at most 1", "either (Grade(n: n - 1) equals High) or (result at most 1)"),
                                ("examples 의 expect", "result at most 1\n      requires checked\n",
                                 "result at most 1\n      requires checked\n\nexamples\n  E1  call: Twice(n: 4)\n      expect: Grade(n: result + 4) equals High\n")):
            with self.subTest(place=place):
                text = " ".join(messages(self.run_on("twice.goethe", fine, (old, new))))
                self.assertIn(f"함수의 {place} 에는 since 를 적지 못하므로", text)
                self.assertNotIn("since 근거가 없습니다", text)

    def test_the_value_still_takes_since(self):
        """값의 자리의 글은 그대로다. 그 자리에는 since 를 적는다."""
        self.c.write("next.goethe", "function Next(n: N) : Level  uses Jars  grammar: 2\nunapproved\n\nrequires\n  none\n\n"
                                    "gives\n  Grade(n: n - 1)\n\nalways\n  none\n")
        text = self.one(self.c.run("check", "next.goethe", "--world", self.WORLD), 1, "since 근거가 없습니다")
        self.assertNotIn("적지 못하므로", text)


class AsideTest(Sample):
    """오류 7: 근거로 든 번호가 파일에 있지만 위임, 관할 밖, 예시의 문장일 때."""

    FOLDER, WORLD = "jar", "jars.world"
    KINDS = {"D1": "위임(delegated)", "O1": "관할 밖(outside)", "E1": "예시(examples)"}

    def swapped(self, row, ending, given):
        return self.run_on("cited.goethe", ("since D1) equals", f"since {row}) equals"), ("impossible since O1", f"impossible since {ending}"),
                           ("Cited.E1", f"Cited.{given}"))

    def test_each_kind_in_each_place(self):
        for ids in (("D1", "O1", "E1"), ("O1", "E1", "D1"), ("E1", "D1", "O1")):
            with self.subTest(ids=ids):
                res = self.swapped(*ids)
                self.assertEqual(res["exit"], 1)
                text = " ".join(messages(res))
                for ref in ids:
                    self.assertRegex(text, rf"{ref} 은\(는\) {re.escape(self.KINDS[ref])}의 문장이라 근거가 되지 못합니다")
                self.assertNotIn("이(가) 이 기능에 없습니다", text)

    def test_the_basis_of_a_define(self):
        """어휘의 정의의 since 에 든 번호도 같다."""
        c = folder(self, "forms")
        c.write("fill.goethe", read(c.path("fill.goethe")).replace("delegated\n  none", "delegated\n  D1  닫는 손"))
        for ref, want in (("Fill.D1", "Fill.D1 은(는) 위임(delegated)의 문장이라 근거가 되지 못합니다"), ("Fill.D7", "정의 left: 근거 Fill.D7 이(가) 없습니다")):
            with self.subTest(ref=ref):
                c.write("many.goethe", read(os.path.join(C78, "forms", "many.goethe")).replace("Fill.I2", ref))
                self.assertIn(want, " ".join(messages(c.run("check", "fill.goethe", "--world", "many.world"))))

    def test_a_missing_number_reads_as_before(self):
        text = " ".join(messages(self.swapped("D9", "O9", "E9")))
        for want in ("근거 D9 이(가) 이 기능에 없습니다", "근거 O9 이(가) 이 기능에 없습니다", "문장 E9 이(가) 이 기능 Cited 에 없습니다"):
            self.assertIn(want, text)
        self.assertNotIn("근거가 되지 못합니다", text)


class DefineStoredTest(Sample):
    """규칙 0(결정 425): 어휘의 정의의 예·아니오 답을, 부름이 값의 전부일 때 담는다."""

    FOLDER, WORLD = "keep", "keep.world"

    def test_the_stored_value(self):
        self.assertEqual(said(self.run_on("stored.goethe")), (0, []))
        self.assertEqual(said(self.run_on("stored.goethe", ("jar.n at least 3", "jar.n at least 2"))), (0, []))     # n 은 4 와 1
        self.assertEqual(said(self.run_on("stored.goethe", ("jar.n at least 3", "jar.n less than 3"))), (1, ["invariant-broken"]))

    def test_a_condition_is_still_not_a_value(self):
        for old, new in (("becomes big(jar: jar)", "becomes jar.n at least 3"), ("becomes big(jar: jar)", "becomes (jar.n at least 3)"),
                         ("Told(ok: big(jar: jar)) ", "Told(ok: (jar.n at least 3)) "), ("becomes big(jar: jar)", "becomes not (big(jar: jar))"),
                         ("becomes big(jar: jar)", "becomes (big(jar: jar) equals yes)"), ("Flip(ok: big(jar: jar))", "Flip(ok: (jar.n at least 3))")):
            with self.subTest(new=new):
                res = self.run_on("stored.goethe", (old, new))
                self.assertEqual(res["exit"], 2, messages(res))

    def test_the_reason_names_the_calls(self):
        """까닭의 글은 정의도 담는다고 적는다."""
        text = " ".join(messages(self.run_on("stored.goethe", ("Told(ok: big(jar: jar)) ", "Told(ok: (jar.n at least 3)) "))))
        self.assertIn("정의와 함수와 결정표를 부른 예·아니오 답은 그대로 담습니다", text)

    def test_other_kinds_do_not_fit(self):
        """정의가 수를 내면 예·아니오의 자리에 담지 못한다."""
        res = self.run_on("stored.goethe", files=[("keep.goethe", "define big(jar) : yes or no\n  is jar.n at least 3", "define big(jar) : N\n  is jar.n")])
        self.assertEqual(res["exit"], 2, messages(res))


class BrokenEffectTest(Sample):
    """규칙 21-1(결정 426): 효과가 있는 사건은 표의 행의 emits 에서만 내보낸다."""

    FOLDER, WORLD = "locker", "small.world"
    A1 = "  A1  Open: only after Give, at most 3 in total\n      if broken: drop, emit {}\n      requires monitored\n"
    OPAQUE = "  A1  opaque: 사물함은 늘 잠긴다\n      if broken: emit {}\n      requires monitored\n"
    WHY = "효과(effect)가 있는 사건은 표의 행의 emits 에서만 내보냅니다"

    def raising(self, form, event):
        """if broken 이 event 를 내보내는 기능. form 은 가정, opaque 가정, 타이머 가운데 하나."""
        base, name = ("alarm.goethe", "Alarm") if event == "Alarm" else ("guard.goethe", "Warned")
        old = self.A1.format(name)
        if form == "timer":
            more = (("    : Locker.state\n", f"    : Locker.state\n  timer T1 : Open: only after Give, at most 3 in total; if broken: drop, emit {name}\n"),)
            return self.run_on(base, (old, "  none\n"), *more)
        return self.run_on(base, (old, (self.A1 if form == "only after" else self.OPAQUE).format(name)))

    def test_every_if_broken(self):
        for form in ("only after", "opaque", "timer"):
            with self.subTest(form=form):
                self.one(self.raising(form, "Alarm"), 2, self.WHY)
                res = self.raising(form, "Warned")
                self.assertNotIn(self.WHY, " ".join(messages(res)))
                if form != "timer":
                    self.assertEqual(said(res), (0, []))

    def test_a_row_may_emit_it(self):
        """행의 emits 에서는 지금처럼 내보내고 효과가 적용된다. state 줄에 그 필드도 적는다."""
        res = self.run_on("guard.goethe", ("emitted  : Used, Warned", "emitted  : Used, Warned, Alarm"),
                          ("state    : Locker.state", "state    : Locker.state, Desk.alarms"),
                          ("Shut   | Open | any  | Opened | nothing | Used() |\n", "Shut | Open | calm(desk: desk of locker.desk) equals yes | Opened | nothing | Used(), Alarm() |\n"
                           "  | 4 | Shut | Open | impossible since I1 |\n"),
                          ("always\n  none", "always\n  I1  for every desk in desks: desk.alarms at most 1\n      requires checked"),
                          files=[("lockers.goethe", "event Give(locker)", "define calm(desk) : yes or no\n  is desk.alarms less than 9\n\nevent Give(locker)")])
        self.assertEqual(said(res), (0, []), messages(res))
        self.assertIn("alarms 0 → 1", shell(self.c, "check", "guard.goethe", "--world", self.WORLD)[1])


class UnseenTest(Sample):
    """규칙 21-2(결정 427): test 에서 꼭 돌려줘야 하는 필드는 state 줄의 필드만이다. Python 클래스와 어댑터가 같은 뜻이다."""

    FOLDER, WORLD = "locker", "small.world"
    STATE = ("state    : Locker.state", "state    : Locker.state, Desk.alarms")
    KINDS = (("", (0, ["Desk.alarms"]), (1, None)), ("both", (0, None), (0, None)), ("wrong", (1, None), (1, None)),
             ("hidden", (0, ["Desk.alarms"]), (1, None)), ("none", (1, None), (1, None)))
    PY = '''import service


class Service(service.Service):
    def handle(self, event, locker):
        out = super().handle(event, locker)
        if "{0}" in ("wrong", "hidden"):
            self.alarms = {{d: n + len(out) for d, n in self.alarms.items()}}
        return out

    def observe(self):
        return {{**({{}} if "{0}" == "none" else super().observe()), **({{"Desk.alarms": self.alarms}} if "{0}" in ("both", "wrong") else {{}})}}
'''

    def compared(self, impl, *edits):
        res = self.run_on("watch.goethe", *edits, argv=("test", "--walks", "20", "--impl", impl))
        return res["exit"], res.get("unseen")

    def test_a_class(self):
        for kind, narrow, wide in self.KINDS:
            with self.subTest(kind=kind):
                self.c.write("made.py", self.PY.format(kind))
                self.assertEqual(self.compared("made.py"), narrow)
                self.assertEqual(self.compared("made.py", self.STATE), wide)    # 지키고 싶으면 state 줄에 더 적는다

    def test_an_adapter(self):
        for kind, narrow, wide in self.KINDS:
            for edits, want in (((), narrow), ((self.STATE,), wide)):
                with self.subTest(kind=kind, edits=edits):
                    self.run_on("watch.goethe", *edits)
                    code, out, err = shell(self.c, "test", "watch.goethe", "--impl", "locker_adapter", "--world", self.WORLD, "--walks", "20",
                                           env={"C78_KIND": kind})
                    self.assertEqual((code, ["Desk.alarms"] if "견주지 않음: Desk.alarms" in out else None), want, out + err)

    def test_the_line_decides(self):
        """상태도 바꾸지 않는 기능은 state : none 이라 상태도 돌려주지 않아도 된다. 바꾸지 않는 필드도 줄에 적으면 돌려줘야 한다."""
        self.c.write("made.py", "class Service:\n    def __init__(self, world):\n        pass\n\n    def handle(self, event, locker):\n"
                                "        return [('Used', locker)] if event == 'Open' else []\n\n    def observe(self):\n        return {}\n")
        rows = ("Opened | nothing | Used() |\n  | 3 | Opened | Give, Open | any  | Opened | nothing | Used() |",
                "Shut | nothing | Used() |\n  | 3 | Opened | Give, Open | impossible since I1 |")
        still = (rows, ("always\n  none", "always\n  I1  for every locker in lockers: locker.state equals Shut\n      requires checked"))
        self.assertEqual(self.compared("made.py", *still, ("state    : Locker.state", "state    : none")), (0, ["Desk.alarms", "Locker.state"]))
        self.assertEqual(self.compared("made.py", *still, ("state    : Locker.state", "state    : Desk.alarms")), (1, None))

    def test_the_line(self):
        code, out, _ = shell(self.c, "test", "watch.goethe", "--impl", "service.py", "--world", self.WORLD, "--walks", "5")
        self.assertEqual(code, 0)
        self.assertIn("견주지 않음: Desk.alarms 은(는) 이 기능의 state 줄에 없고 구현의 observe() 가 돌려주지 않았습니다", out)

    def test_the_adapter_kit(self):
        """적합성 키트도 state 줄에 없는 필드를 요구하지 않는다."""
        for kind, want in (("", True), ("both", True), ("none", False)):
            with self.subTest(kind=kind):
                got = self.kit(kind)
                self.assertEqual("[2/6] 통과" in got, want, got)
        self.run_on("watch.goethe", self.STATE)
        self.assertIn("Desk.alarms 이(가) 없거나 사전이 아닙니다", self.kit(""))

    def kit(self, kind):
        p = subprocess.run([sys.executable, KIT, "watch.goethe", "locker_adapter", "--world", self.WORLD], cwd=self.c.dir,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=dict(os.environ, C78_KIND=kind))
        return p.stdout.decode("utf-8", "replace")


class WrittenFormsTest(Sample):
    """오류 5: 부록 가의 규칙에 없던 꼴을 검사기는 받는다. 견본 하나에 모아 둔다. reactions 표는 안내서 5장의 상자가 지킨다."""

    FOLDER, WORLD = "forms", "many.world"

    def test_the_checker_takes_them(self):
        self.assertEqual(said(self.run_on("fill.goethe")), (0, []))

    def test_the_guide_writes_them(self):
        grammar, words, table = (read(os.path.join(DOCS, "language", n)) for n in
                                 ("appendix-a-grammar.md", "appendix-b-words.md", "05-lifecycle.md"))
        for text in ('"reactions" 이름', '"larger of"', '"smaller of"', '"remainder of"', '"increases by"', "반응 행"):
            self.assertIn(text, grammar)
        for word in ("reactions", "larger of", "smaller of", "remainder of"):
            self.assertRegex(words, rf"(?m)^\| .*`{word}")
        for text in ("reactions Machine", "for every", "since guard"):
            self.assertIn(text, table)


class SinceTextsTest(unittest.TestCase):
    """오류 3: since 를 읽는 자리의 글들이 같은 말을 한다."""

    def test_the_dividing_place(self):
        """나눗셈의 자리는 '0일 수 있는 수'가 아니라 리터럴이 아닌 수다. 1~4 인 필드로 나눌 때의 since 도 읽는다."""
        for path in (("docs", "language", "07-invariants.md"), ("docs", "cheatsheet.md"), ("docs", "guide-ai.md"),
                     ("prototype", "goethe_lang", "registry.py")):
            with self.subTest(path=path[-1]):
                text = read(os.path.join(ROOT, *path))
                self.assertRegex(text, r"리터럴(\(`2`처럼 바로 적은 수\))?이 아닌 수로 나누는")
                self.assertNotRegex(text, r"0일 수 있는 수로 나누는 나눗셈과 나머지를 감싼")

    def test_the_condition_text(self):
        """조건에는 거절할 수 있거나 requires 가 있는 단위를 부르지 못하므로, 조건의 글은 수를 받는 부름만 말한다."""
        c = folder(self, "jar")
        text = read(c.path("use.goethe")).replace("(Big(n: jar.n - 1) since I1) equals yes       |", "(jar.n since I1) at least 4                  |", 1)
        c.write("use.goethe", text)
        got = [m for m in messages(c.run("check", "use.goethe", "--world", "jars.world")) if "검사기가 보지 않습니다" in m]
        self.assertTrue(got)
        for m in got:
            self.assertIn("리터럴이 아닌 수로 나누는 나눗셈과, 수를 받는 함수·결정표의 부름에 붙입니다", m)
            self.assertNotIn("거절할 수 있거나", m)

    def test_since_on_a_divisor_that_is_never_zero(self):
        c = folder(self, "jar")
        c.write("jars.goethe", read(c.path("jars.goethe")).replace("between 0 and 4", "between 1 and 4"))
        text = read(c.path("use.goethe"))
        a, b = text.index("  I2  "), text.index("within\n")
        text = text[:a] + "  I2  for every jar in jars: ((4 divided by jar.n rounded down to 1) since I1) at least 1\n      requires checked\n\n" + text[b:]
        text = re.sub(r"\(Big\(n: (j\w+)\.n - 1\) since I1\) equals yes", r"\1.n at least 4", text)
        c.write("use.goethe", text)
        self.assertEqual(said(c.run("check", "use.goethe", "--world", "jars.world")), (0, []))


if __name__ == "__main__":
    unittest.main()
