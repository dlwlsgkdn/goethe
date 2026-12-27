# -*- coding: utf-8 -*-
"""C-67: 갈래를 통째로 보는 시험 둘. 평가 반복 16~18바퀴에 diff 와 Traceback 의 오류가 거듭 나와, 사례를 하나씩 더하는 대신 기계로
만든 입력으로 훑는다. 둘 다 검사기의 코드를 고르지 않고 겉으로 드러나는 답만 본다.

- 한 곳만 바꾼 짝(PairTest): 저장소의 진술에서 한 곳만 바꾼 것과 원본을 diff 로 견준다. 멈추지 않고, 달라진 것을 달라졌다고 한다.
- 깨진 입력(BrokenInputTest): 명령마다 읽는 파일마다 깨진 것을 준다. 멈추지 않고, 종료 코드 0, 1, 2 안에서 끝난다.

괄호를 수백 겹 겹친 식은 C-70 이 읽을 때의 오류로 바꿨고(결정 384), tests/test_c70_open_questions.py 가 훑는다. 괄호 없이 수백 번
이은 식은 넣지 않는다. 그 멈춤(internal-error, 종료 코드 3)은 남아 있다(tests/test_c21_contract.py 의 test_internal_error_is_wrapped)."""
import json
import os
import re
import shutil
import sys
import tempfile
import unittest
from collections import Counter, deque

from tests import conformance

sys.path.insert(0, conformance.PROTOTYPE)
import goethe  # noqa: E402
from goethe_lang.lint import load  # noqa: E402
from goethe_lang.model import Model  # noqa: E402
from goethe_lang.questions import both_inputs, safe_step  # noqa: E402

EXAMPLES = os.path.join(conformance.GOETHE_LANG, "docs", "proposals", "goethe-2-examples")
FIXTURES = os.path.join(conformance.GOETHE_LANG, "tests", "fixtures")


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


class Folder:
    """파일을 놓고 그 안에서 명령을 부르는 임시 폴더. 끝나면 원래 자리로 돌아온다."""

    def __init__(self, test):
        self.dir = tempfile.mkdtemp(prefix="goethe-c67-")
        test.addCleanup(shutil.rmtree, self.dir, True)
        test.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.dir)

    def take(self, folder, *names, to="."):
        os.makedirs(to, exist_ok=True)
        for n in names or [n for n in os.listdir(folder) if os.path.isfile(os.path.join(folder, n))]:
            shutil.copy(os.path.join(folder, n), to)
        return self


# ───────────────────────── 한 곳만 바꾼 짝 ─────────────────────────

SWAPS = [("at most", "at least"), ("at least", "more than"), ("drop, emit", "emit"), ("equals", "is not"), ("is not", "equals"),
         (" and ", " or "), (" or ", " and "), ("in total", "each"), ("exhaustive", "assumed"), ("checked", "tested")]
ROW = re.compile(r"\s+\|\s*\d")


def edits(text):
    """진술의 글에서 한 곳만 바꾼 것들 [(바꾼 곳, 표의 행인가, 새 글)]. 표의 행은 지우거나 칸 하나를 같은 칸의 다른 행의 것으로 바꾸고,
    그 밖의 줄은 지우거나 수 하나를 1 키우거나 낱말 하나를 바꾼다. if broken 의 경보는 observes 의 다른 사건으로 바꾼다."""
    lines, out = text.split("\n"), []
    rows = [i for i, ln in enumerate(lines) if ROW.match(ln)]
    emitted = re.search(r"^\s+emitted\s*:(.*)$", text, re.M)
    emitted = [w.strip() for w in emitted.group(1).split("--")[0].split(",")] if emitted else []

    def put(i, new, what):
        got = "\n".join(lines[:i] + ([] if new is None else [new]) + lines[i + 1:])
        if got != text:
            out.append((f"{i + 1}행 {what}", i in rows, got))

    for i, ln in enumerate(lines):
        if i == 0 or not ln.strip() or ln.strip().startswith("--"):
            continue
        if i in rows:
            put(i, None, "지움")
            cells = ln.split("|")
            for c in range(2, len(cells) - 1):
                others = [x[c] for x in (lines[j].split("|") for j in rows) if len(x) == len(cells) and x[c].strip() != cells[c].strip()]
                if others:
                    put(i, "|".join(cells[:c] + [others[0]] + cells[c + 1:]), f"{c}칸을 {others[0].strip()!r} 로")
        elif ln[0].isspace() and "|" not in ln:
            put(i, None, "지움")
            for ev in emitted:
                m = re.search(r"if broken:.*\bemit (\w+)", ln)
                if m and m.group(1) != ev:
                    put(i, ln[:m.start(1)] + ev + ln[m.end(1):], f"경보를 {ev} 로")
                    break
        start = ln.index("|", ln.index("|") + 1) if i in rows else 0
        for m in re.finditer(r"(?<![\w.])\d+(?!\w)", ln):
            if m.start() >= start:
                put(i, ln[:m.start()] + str(int(m.group()) + 1) + ln[m.end():], f"수 {m.group()} 을 하나 크게")
        for a, b in SWAPS:
            if a in ln:
                put(i, ln.replace(a, b, 1), f"{a!r} 를 {b!r} 로")
    return out


def outside(model, st):
    """바깥에서 보이는 상태. 인스턴스마다의 상태와, 바뀌는 필드의 값."""
    seen = {("state", o): model.ostate(st, o) for o in model.order_ids}
    seen.update(zip(model.dyn, st[1]))
    return seen


def first_split(m1, m2, limit=300, depth=6):
    """두 모델을 함께 걸어 바깥에서 보이는 것이 처음 갈리는 사건열, 없으면 None. diff 의 견줌(questions.distinguish)을 쓰지 않고
    걸음마다 끝의 갈래, 내보낸 사건, 보이는 상태를 그대로 견준다. ignored 와 아무 일도 하지 않는 전이는 같다(C-63)."""
    begin1, begin2 = outside(m1, m1.initial()), outside(m2, m2.initial())
    start = (m1.initial(), m2.initial())
    seen, queue = {start}, deque([(start, [])])
    while queue:
        (a, b), trace = queue.popleft()
        for o in m1.order_ids:
            for evn in m1.f.received:
                for x in both_inputs(m1, m2, evn):
                    r1, r2 = safe_step(m1, a, evn, o, m1.own(evn, x)), safe_step(m2, b, evn, o, m2.own(evn, x))
                    k1, k2 = ["transition" if r.kind == "ignored" else r.kind for r in (r1, r2)]
                    here = trace + [f"{evn}({o})"]
                    if k1 != k2 or Counter(r1.em) != Counter(r2.em):
                        return here
                    if k1 == "handled":     # 넘긴 뒤는 다른 기능의 일이다
                        continue
                    s1, s2 = outside(m1, r1.st), outside(m2, r2.st)
                    if any(s1.get(k, begin2.get(k)) != s2.get(k, begin1.get(k)) for k in {**s1, **s2}):
                        return here
                    pair = (r1.st, r2.st)
                    if pair not in seen and len(seen) < limit and len(here) < depth and not (m1.beyond(r1.st) or m2.beyond(r2.st)):
                        seen.add(pair)
                        queue.append((pair, here))
    return None


class PairTest(unittest.TestCase):
    """한 곳만 바꾼 짝마다 diff 가 멈추지 않고, 달라진 것을 '없음'이나 '동치'라 하지 않는다."""

    # 저장소의 진술 가운데 짝 하나의 diff 가 빠른 것들. 기능(생애 주기, reactions), 함수, 결정표가 다 있다
    STATEMENTS = [(EXAMPLES, *x.split("/")) for x in """
        shop/shipping.goethe basket/cart_quantity.goethe bedside/snooze_alarm.goethe bell/mute_doorbell.goethe billing/manage_plan.goethe
        card/authorize_charge.goethe watch/run_stopwatch.goethe depot/pick_batch.goethe dose/take_pill.goethe light/cycle_light.goethe
        lamp/set_brightness.goethe loyalty/redeem_points.goethe market/discount.goethe otp/verify_code.goethe parcel/parcel_fee.goethe
        park/fare.goethe parking/count_spaces.goethe power/charge.goethe retry/retry_job.goethe safe/open_dial.goethe
        school/grade.goethe theater/reserve_seat.goethe umbrella/borrow_umbrella.goethe vending/dispense_can.goethe""".split()]
    STATEMENTS += [(FIXTURES, "c67/handled", "run.goethe")]

    def test_each(self):
        seen = Counter()
        for base, folder, name in self.STATEMENTS:
            src = os.path.join(base, folder)
            world = sorted(n for n in os.listdir(src) if n.endswith(".world"))[0]
            Folder(self).take(src).take(src, to="new")
            new = os.path.join("new", name)
            for what, row, text in edits(read(name)):
                with open(new, "w", encoding="utf-8") as fh:
                    fh.write(text)
                res = goethe.run(["diff", name, new, "--world", world, "--max-states", "1500"])
                with self.subTest(statement=name, edit=what):
                    seen.update(self.look(res, row, world, name, new))
        self.assertGreater(seen["견줌"], 400)
        for kind in ("읽지 못함", "동작이 같음", "표의 글만 다름"):
            self.assertGreater(seen[kind], 0, kind)

    def look(self, res, row, world, old, new):
        """짝 하나의 답을 보고 본 것의 갈래들을 돌려준다."""
        codes = [d["code"] for d in res["diagnostics"]]
        self.assertNotIn("internal-error", codes)
        self.assertIn(res["exit"], (0, 1, 2))
        if res["exit"] == 2:        # 읽지 못한 글이나 끝내지 못한 견줌. 까닭을 말한다
            self.assertTrue(res["errors"])
            return ["읽지 못함"]
        kinds, feature = ["견줌"], "unit" not in res
        if feature and res["behaviour"] == []:
            models = [Model(*load(path, world)[:3]) for path in (old, new)]
            self.assertIsNone(first_split(*models), "동작이 갈리는데 '동작의 차이: 없음' 이라 합니다")
            kinds.append("동작이 같음")
        if not res["changed"]:
            # 표 밖의 글을 바꾼 것은 모두 '달라짐'이다. 표의 식은 글이 아니라 동작으로만 견주므로(결정 332의 2), 범위가 드러내지
            # 않으면 '달라짐'이 아니다. 그때 참고(rules-changed)를 낸다(함수와 결정표는 결정 332의 2, 기능은 결정 383)
            self.assertTrue(row, "표 밖의 글이 바뀌었는데 달라지지 않았다고 합니다")
            self.assertIn("rules-changed", codes)
            kinds.append("표의 글만 다름")
        return kinds


# ───────────────────────── 깨진 입력 ─────────────────────────

LONG = "9" * 5000       # 파이썬이 수로 읽는 자릿수의 상한(4300)을 넘는다
WHOLE = {               # 파일을 통째로 바꾼다. None 은 없는 경로, ... 는 같은 이름의 폴더
    "없는 경로": None, "폴더": ..., "빈 파일": b"", "빈 줄뿐": b"\n  \n\n", "UTF-16": "feature X\n".encode("utf-16"),
    "깊은 겹침": b"[" * 100000, "깊은 겹침(닫힘)": b"[" * 3000 + b"]" * 3000,
    "대리 문자의 이스케이프": b'{"seq": 0, "dir": "in", "event": "\\ud800", "order": "o1", "t": 0}\n',
    "JSON 의 값들": b'null\n3\n"x"\n[]\n{}\n{"event": null}\n{"event": [1], "order": {}, "t": "x"}\n'}


def torn(data):
    """줄 하나만 깨뜨린 글들 [(갈래, 새 바이트)]. 주석과 빈 줄은 뺀다."""
    lines = data.split(b"\n")
    for i, ln in enumerate(lines):
        if not ln.strip() or ln.strip().startswith((b"--", b"#", b'"')):
            continue
        middle = len(ln) // 2
        found = list(re.finditer(rb"(?<![\w.])\d+(?!\w)", ln))
        for kind, new in (("짝 없는 대리 문자", ln[:middle] + b"\xed\xa0\x80" + ln[middle:]),
                          ("UTF-8 이 아닌 바이트", ln[:middle] + b"\xff" + ln[middle:]), ("NUL", ln[:middle] + b"\0" + ln[middle:]),
                          ("아주 긴 수", found and ln[:found[-1].start()] + LONG.encode() + ln[found[-1].end():]),
                          ("아주 큰 수", found and ln[:found[-1].start()] + b"1" + b"0" * 60 + ln[found[-1].end():])):
            if new:
                yield f"{kind} {i + 1}행", b"\n".join(lines[:i] + [new] + lines[i + 1:])


class BrokenInputTest(unittest.TestCase):
    """명령마다 그 명령이 읽는 파일마다 깨진 것을 준다. 판정이 맞는지는 보지 않는다."""

    ORDER = {"check": ["check", "place_order.goethe"], "expand": ["expand", "place_order.goethe"],
             "questions": ["questions", "place_order.goethe"], "audit": ["audit", "place_order.goethe"],
             "test": ["test", "place_order.goethe", "--impl", "order_service.py", "--walks", "3", "--length", "3"],
             "diff": ["diff", "place_order.goethe", "place_order_v2.goethe"], "monitor": ["monitor", "place_order.goethe", "log_ok.jsonl"]}
    UNIT = {"check": ["check", "price.goethe"], "expand": ["expand", "price.goethe"], "questions": ["questions", "price.goethe"],
            "audit": ["audit", "price.goethe"], "diff": ["diff", "price.goethe", "fare.goethe"]}
    EVERY = tuple(ORDER)
    READS = [(ORDER, "place_order.goethe", EVERY), (ORDER, "commerce.goethe", EVERY), (ORDER, "small.world", EVERY),
             (ORDER, "place_order_v2.goethe", ("diff",)), (ORDER, "log_ok.jsonl", ("monitor",)), (ORDER, "order_service.py", ("test",)),
             (ORDER, "place_order.approval", ("check", "audit")), (ORDER, ".goethe-evidence.json", ("check", "test", "monitor", "audit")),
             (UNIT, "price.goethe", tuple(UNIT)), (UNIT, "fare.goethe", ("diff",)), (UNIT, "park.goethe", tuple(UNIT)),
             (UNIT, "park.world", ("check", "questions", "audit", "diff"))]

    def run_one(self, commands, command, what):
        self.said(commands[command] + (["--world", "park.world"] if commands is self.UNIT else []), what)

    def said(self, argv, what):
        res = goethe.run(argv + (["--max-states", "200"] if argv[0] in ("check", "test", "questions", "diff") else []))
        with self.subTest(command=" ".join(argv), broken=what):
            self.assertNotIn("bad-arguments", [d["code"] for d in res["errors"]])     # 명령이 깨진 파일까지 가야 한다
            self.assertEqual([d["message"] for d in res["errors"] if d["code"] == "internal-error"], [])
            self.assertIn(res["exit"], (0, 1, 2))
            self.assertTrue(res["exit"] != 2 or res["errors"], "까닭 없이 종료 코드 2 입니다")
            goethe.render(res).encode("utf-8")      # 사람용 글과 --json 을 그대로 찍을 수 있다
            json.dumps(res, ensure_ascii=False).encode("utf-8")
        self.runs += 1

    def setUp(self):
        self.runs = 0
        self.here = Folder(self).take(conformance.PROTOTYPE).take(os.path.join(EXAMPLES, "park"))
        goethe.run(["check", "place_order.goethe"])     # 장부를 만든다
        self.ledger = read(".goethe-evidence.json")

    def restore(self, name, data):
        """깨뜨린 파일을 되돌리고 장부도 처음 것으로 둔다."""
        for path, old in ((name, data), (".goethe-evidence.json", self.ledger.encode("utf-8"))):
            if os.path.isdir(path):
                os.rmdir(path)
            with open(path, "wb") as fh:
                fh.write(old)

    def test_a_file_that_is_wholly_wrong(self):
        for commands, name, uses in self.READS:
            with open(name, "rb") as fh:
                data = fh.read()
            for what, new in WHOLE.items():
                for command in uses:
                    os.remove(name)
                    if new is ...:
                        os.mkdir(name)
                    elif new is not None:
                        with open(name, "wb") as fh:
                            fh.write(new)
                    self.run_one(commands, command, f"{name}: {what}")
                    self.restore(name, data)
        self.assertGreater(self.runs, 400)

    def test_one_line_is_torn(self):
        """깨뜨릴 줄마다 그 파일을 읽는 명령 하나를 돌아가며 부른다."""
        for commands, name, uses in self.READS:
            with open(name, "rb") as fh:
                data = fh.read()
            for k, (what, new) in enumerate(torn(data)):
                if k % 3 == 0:
                    with open(name, "wb") as fh:
                        fh.write(new)
                    self.run_one(commands, uses[k // 3 % len(uses)], f"{name}: {what}")
                    self.restore(name, data)
        self.assertGreater(self.runs, 200)

    def test_a_declaration_that_cannot_be_read(self):
        """어휘의 줄 하나를 읽지 못하게 하고 그 어휘를 쓰는 진술을 모두 check 한다. 예시가 있는 결정표를 부르는 기능에서 그 입력의 타입을
        읽지 못하면 멈췄다(C-67 의 검토)."""
        self.here.take(os.path.join(FIXTURES, "c54", "tools"))
        for vocab, world in (("pool.goethe", "pool.world"), ("park.goethe", "park.world")):
            text = read(vocab)
            head = vocab.split(".")[0].capitalize()
            users = [n for n in sorted(os.listdir(".")) if n.endswith(".goethe") and re.match(rf"\w+ .*uses {head}\b", read(n))]
            self.assertGreater(len(users), 1)
            lines = text.split("\n")
            for i, ln in enumerate(lines[1:], 1):
                for new in {re.sub(r"\bis\b.*", "is desk of X", ln), ln.replace(":", "", 1), re.sub(r"^(\s*\w+\s+)\w+", r"\1Zz", ln)} - {ln}:
                    with open(vocab, "w", encoding="utf-8") as fh:
                        fh.write("\n".join(lines[:i] + [new] + lines[i + 1:]))
                    for name in users:
                        self.said(["check", name, "--world", world], f"{vocab}: {new.strip()}")
            with open(vocab, "w", encoding="utf-8") as fh:
                fh.write(text)
        self.assertGreater(self.runs, 100)

    def test_files_that_do_not_belong_together(self):
        """갈래가 다른 두 파일, 다른 기능의 범위와 로그와 구현."""
        self.here.take(conformance.PROTOTYPE, "lend_book.goethe", "library.goethe", "library.world", "lend_service.py")
        kinds = ["place_order.goethe", "lend_book.goethe", "sell.goethe", "price.goethe", "fare.goethe", "commerce.goethe", "small.world",
                 "log_ok.jsonl", "order_service.py"]
        for old in kinds:
            for new in kinds:
                self.said(["diff", old, new, "--world", "small.world"], "서로 맞지 않는 두 파일")
            for argv in (["check", old], ["expand", old], ["questions", old], ["audit", old], ["monitor", old, "log_ok.jsonl"],
                         ["test", old, "--impl", "lend_service.py", "--walks", "2", "--length", "2"]):
                self.said(argv + ["--world", "library.world"], "다른 기능의 범위, 로그, 구현")
        self.assertGreater(self.runs, 100)


if __name__ == "__main__":
    unittest.main()
