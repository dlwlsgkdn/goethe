# -*- coding: utf-8 -*-
"""C-105 의 시험: 평가 반복 44~49바퀴의 발견.

44-1(결정 481): monitor 가 기한의 조건을 볼 때, 내보낸 사건의 count of 는 그 기한이 끝나는 시각까지 로그에 정말 나온 것만 센다. 예전에는 받은 사건의
줄에서 그 걸음의 출력을 모두 세어, 응답을 기다리는 기한이 아무리 늦은 응답에도 지켜졌다.
45-1: 빠졌다고 알린 경보가 뒤늦게 나오면 값이나 다른 엔티티를 실어도 그 경보다. 예전에는 대상만 싣는 경보에서만 그런 줄 알아, 기한의 횟수에 끝내 넣지
않고 받지 않는 사건 뒤에서는 견주지 않은 출력으로 셌다(결정 481의 2, 467의 5). 고정 자료는 fixtures/c105/alarm 이다.
45-2: 경보가 싣는 값은 진술이 정하지 않는다는 말을 사람이 읽는 안내서에도 적는다.
48-1(결정 483): diff 는 내보내는 사건의 인자와 함수·결정표의 입력을 자리가 아니라 이름으로 견준다. 예전에는 선언의 차례만 바꿔도 동작의 차이라
했고, 그 너머의 진짜 차이를 보지 않았다.
49-1, 49-2(결정 484): diff 가 이전 예시를 새 진술에서 다시 돌릴 때 부름의 인자를 이름으로 넘기고, 입력의 차례만 바뀐 예시를 바뀌었다고 하지 않는다.
예전에는 자리로 넘겨 거짓 충돌이 나오거나 진짜 충돌이 가려졌다. 고정 자료는 fixtures/c105/car 와 pick 이다.
결정 484의 2(PR #270 의 남은 질문의 답): 새 진술이 다시 돌리지 못하는 이전 예시는 까닭과 함께 충돌이다. 예전에는 새 진술이 받지 않는 사건 따위를
지나치고 충돌이 없다고 했다. 고정 자료는 fixtures/c105/gate 이다.
결정 485: 행이 대상 엔티티의 인스턴스를 적어 내보낸 사건은 그 인자가 선언의 몇째이든 그 인스턴스의 사건이다. 예전에는 첫째일 때만 그랬다.
47-2: 어휘나 부른 단위의 선언만 바꾸면 diff 는 표의 글이 달라졌다고 하지 않는다. 바뀐 파일은 보증의 변화가 말한다.
46-1: 내보내는 사건의 대상은 선언의 몇째 인자이든 인스턴스 자리에 한 번만 둔다. 예전에는 첫 인자일 때만 그래서, event Ring(room, lamp) 를
Ring(a, r1, a) 로 내고 안내서대로 쓴 구현을 떨어뜨렸다. 고정 자료는 fixtures/c105/ring 이다.

44-1 의 고정 자료는 fixtures/c105/lamp 이다. 등을 켜면(Go) 켜졌다고 내보내고(Out), 켠 뒤 5초 안에 그것이 나가야 한다(L1). 부름(Call)은 켠 뒤에 많아야
한 번이고, 깨지면 경보(Siren)가 나간다.

  cd goethe-lang
  python3 -m unittest tests.test_c105_review_loop_44
"""
import json
import os
import re
import unittest

from tests.test_c42_review_fixes import Copy, errors, read
from tests.test_c94_review_loop_32 import folder

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(HERE, "..", "docs")
FEATURE, WORLD = "light_lamp.goethe", "small.world"
GONE, EXTRA, BROKEN, LATE = "missing-output", "unexpected-output", "assumption-broken", "deadline-missed"
L1 = "Go(lamp): (count of Out(lamp)) at least 1"
ONE, NONE, TWO = (L1, L1), (L1, "Go(lamp): (count of Out(lamp)) equals 0"), (L1, "Go(lamp): (count of Out(lamp)) at least 2")
EVERY = (L1, "Go(lamp): for every other in lamps: (count of Out(other)) at least 1")
ALERT, ANCHOR = (L1, "Call(lamp): (count of Siren(lamp)) at least 1"), (L1, "Out(lamp): (count of Out(lamp)) at least 2")
STATE, GOT = (L1, "Go(lamp): lamp.state equals Bright"), (L1, "Go(lamp): (count of Hush(lamp)) at least 1")
HAND = ("| 2 | Bright      | Hush | any  | Dim    | nothing | nothing |", "| 2 | Bright      | Hush | handled by Night |")

# (경우, L1 의 기점과 조건(과 표의 고침), 로그, 고치기 전의 종료 코드, 종료 코드, 발견. 기한은 (등, 시작, 끝, 그때까지 나오지 않은 출력)).
# 고치기 전의 것은 d6bd05ef 의 검사기로 본 것이고, 시험은 뒤의 둘을 본다
CASES = (
    ("제때 나온 응답", [ONE], "0 in Go, 3 out Out, 20 in Hush", 0, 0, []),
    ("기한과 같은 시각의 응답", [ONE], "0 in Go, 5 out Out, 20 in Hush", 0, 0, []),
    ("늦은 응답", [ONE], "0 in Go, 6 out Out, 20 in Hush", 0, 1, [("a", 0, 5, "Out(a)")]),
    ("빠진 응답", [ONE], "0 in Go, 20 in Hush", 1, 1, [GONE, ("a", 0, 5, "Out(a)")]),
    ("빠졌다고 알린 뒤 기한 안에 나옴", [ONE], "0 in Go, 2 in Call, 4 out Out, 20 in Hush", 1, 1, [GONE, EXTRA]),
    ("빠졌다고 알린 뒤 기한 뒤에 나옴", [ONE], "0 in Go, 2 in Call, 6 out Out, 20 in Hush", 1, 1, [GONE, EXTRA, ("a", 0, 5, "Out(a)")]),
    ("로그가 기한 뒤에 끝나고 응답이 안 나옴", [ONE], "0 in Go a, 9 in Go b, 9 out Out b", 1, 1, [GONE, ("a", 0, 5, "Out(a)")]),
    ("로그의 마지막 줄이 기한과 같고 응답이 안 나옴", [ONE], "0 in Go, 5 in Call", 1, 1, [GONE, ("a", 0, 5, "Out(a)")]),
    ("로그가 기한 앞에 끝나고 응답이 안 나옴", [ONE], "0 in Go, 4 in Call", 1, 1, [GONE]),
    ("equals 0, 제때", [NONE], "0 in Go, 3 out Out, 20 in Hush", 1, 1, [("a", 0, 5, None)]),
    ("equals 0, 늦음", [NONE], "0 in Go, 6 out Out, 20 in Hush", 1, 0, []),
    ("두 번, 제때", [TWO], "0 in Go, 0 out Out, 1 in Go, 5 out Out, 20 in Hush", 0, 0, []),
    ("두 번, 둘째가 늦음", [TWO], "0 in Go, 0 out Out, 1 in Go, 7 out Out, 20 in Hush", 0, 1, [("a", 0, 5, "Out(a)"), ("a", 1, 6, "Out(a)")]),
    ("두 등을 모두 봄, 제때", [EVERY], "0 in Go b, 1 out Out b, 2 in Go a, 2 out Out a, 20 in Hush", 0, 0, []),
    ("두 등을 모두 봄, 다른 등이 늦음", [EVERY], "0 in Go a, 0 out Out a, 4 in Go b, 6 out Out b, 20 in Hush", 0, 1, [("a", 0, 5, "Out(b)")]),
    ("기다리는 것은 다른 등의 것", [NONE], "0 in Go a, 0 out Out a, 4 in Go b, 6 out Out b, 20 in Hush", 1, 1, [("a", 0, 5, None), ("b", 4, 9, None)]),
    ("깨진 가정의 경보, 제때", [ALERT], "0 in Call, 3 out Siren, 20 in Hush", 1, 1, [BROKEN]),
    ("깨진 가정의 경보, 늦음", [ALERT], "0 in Call, 8 out Siren, 20 in Hush", 1, 1, [BROKEN, ("a", 0, 5, "Siren(a)")]),
    ("넘긴 칸 뒤의 견주지 않은 출력", [TWO, HAND], "0 in Go, 0 out Out, 1 in Hush, 2 out Out, 20 in Hush", 1, 1, [("a", 0, 5, None)]),
    ("넘긴 칸 뒤에 나온 빠졌던 응답, 기한 안", [ONE, HAND], "0 in Go, 1 in Hush, 2 out Out, 20 in Hush", 1, 1, [GONE]),
    ("넘긴 칸 뒤에 나온 빠졌던 응답, 기한 뒤", [ONE, HAND], "0 in Go, 1 in Hush, 8 out Out, 20 in Hush", 1, 1, [GONE, ("a", 0, 5, "Out(a)")]),
    ("출력에서 시작하는 기한, 둘째가 늦음", [ANCHOR], "0 in Go, 2 out Out, 3 in Go, 8 out Out, 20 in Hush", 0, 1, [("a", 2, 7, "Out(a)")]),
    ("상태로 적은 조건은 늦은 출력을 보지 못함", [STATE], "0 in Go, 9 out Out, 20 in Hush", 0, 0, []),
    ("받은 사건의 횟수", [GOT], "0 in Go, 0 out Out, 5 in Hush, 20 in Hush", 0, 0, []),
)


def log(text):
    """'<초> in|out <사건> [등], …' 을 2판의 로그로 쓴다. 등을 적지 않으면 a 다."""
    rows = [(item + " a").split()[:4] for item in text.split(", ")]
    return "".join(json.dumps({"v": 2, "seq": i, "t": int(t), "dir": way, "event": event, "args": {"lamp": lamp}}) + "\n"
                   for i, (t, way, event, lamp) in enumerate(rows))


def told(res):
    return sorted(((d["params"]["order"], d["params"]["start"], d["params"]["due"], d["params"].get("unsent")) if d["code"] == LATE else d["code"]
                   for d in res["diagnostics"] if d["code"] in (GONE, EXTRA, BROKEN, LATE)), key=str)


class SentTest(unittest.TestCase):
    def run_log(self, text, *fixes):
        c = folder(self, "lamp", "c105").write("x.jsonl", log(text))
        for old, new in fixes:
            was = read(c.path(FEATURE))
            self.assertEqual(was.count(old), 1)
            c.write(FEATURE, was.replace(old, new))
        return c, c.run("monitor", FEATURE, c.path("x.jsonl"), "--world", WORLD)

    def test_a_deadline_counts_only_what_was_sent_by_then(self):
        for name, fixes, text, _, code, found in CASES:
            with self.subTest(name):
                res = self.run_log(text, *fixes)[1]
                self.assertEqual((res["exit"], told(res)), (code, sorted(found, key=str)))

    def test_the_table_and_the_assumptions_count_as_before(self):
        """when 칸과 가정이 읽는 횟수는 받은 사건의 줄에서 센 그대로다. 나오지 않은 출력도 든다."""
        row = (HAND[0], "| 2 | Bright      | Hush | (count of Out(lamp)) at least 1 | Dim    | nothing | nothing |\n"
                        "  | 5 | Bright      | Hush | (count of Out(lamp)) at most 0  | Bright | nothing | nothing |")
        res = self.run_log("0 in Go, 2 in Hush, 20 in Hush", (L1, "Go(lamp): lamp.state equals Dim"), row)[1]
        self.assertEqual(told(res), [GONE])
        res = self.run_log("0 in Go, 2 in Call, 4 in Hush", ("only after Go", "only after Out"))[1]
        self.assertEqual(told(res), [GONE])

    def test_the_words_name_what_had_not_come(self):
        said = [d["message"] for d in self.run_log(CASES[2][2])[1]["diagnostics"] if d["code"] == LATE]
        self.assertEqual(said, ["기한 L1 위반: a 의 Go(t=0s)에서 5초 뒤인 t=5s, 곧 기한이 끝나는 때에 조건이 성립하지 않습니다 (그때의 상태 Bright). "
                                "그때까지 나오지 않아 횟수에 넣지 않은 출력: Out(a)"])

    def test_a_value_that_the_late_output_leaves_undefined(self):
        """조건의 값이 정해지지 않은 까닭과 나오지 않은 출력을 함께 말한다."""
        why = ("always\n  none", "always\n  I1  for every lamp in lamps: (count of Out(lamp)) at least 0\n      requires checked")
        part = (L1, "Go(lamp): (6 divided by (count of Out(lamp)) rounded down to 1 since I1) at least 1")
        self.assertEqual(self.run_log(CASES[0][2], part, why)[1]["exit"], 0)
        res = self.run_log(CASES[2][2], part, why)[1]
        self.assertEqual((res["exit"], told(res)), (1, [("a", 0, 5, "Out(a)")]))
        said = next(d["message"] for d in res["diagnostics"] if d["code"] == LATE)
        self.assertIn("조건의 값이 정해지지 않습니다: 6 을(를) 0 으로 나눕니다", said)
        self.assertTrue(said.endswith(". 그때까지 나오지 않아 횟수에 넣지 않은 출력: Out(a)"), said)

    def test_the_audit_follows(self):
        """늦은 응답의 로그는 L1 의 증거가 되지 못한다. 예전의 monitor 가 그 로그로 남긴 증거도 감사가 다시 대조해 무효로 한다."""
        for text, code in (("0 in Go, 5 out Out, 6 in Call, 9 in Hush", 0), ("0 in Go, 3600 out Out, 3650 in Call, 3700 in Hush", 1)):
            c, res = self.run_log(text)
            self.assertEqual(c.run("check", FEATURE, "--world", WORLD)["exit"], 0)
            self.assertEqual((res["exit"], c.run("audit", FEATURE, "--world", WORLD)["exit"]), (code, code))


class ValuedAlarmTest(unittest.TestCase):
    """45-1. A1, A2, A3 의 경보는 저마다 값(Alarm(lamp, level)), 다른 엔티티(Buzz(lamp, room)), 대상보다 앞에 온 다른 엔티티(Bell(room, lamp))를 싣는다.
    L1 은 경보가 나와야, L2 는 나오지 않아야 지켜진다. 20초에 가정을 깨고, 경보는 22초에야 나온다."""

    HEAD, TAIL = "0 in Go, 0 out Out, 1 in Fix, 20 in Fix", "23 in Go, 23 out Out, 60 in Go b, 60 out Out b"

    def told(self, text, *fixes):
        rows = []
        for i, item in enumerate(text.split(", ")):
            t, way, event, *more = item.split()
            lamp = more.pop(0) if more and "=" not in more[0] else "a"
            args = dict(x.split("=") for x in more)
            rows.append({"v": 2, "seq": i, "t": int(t), "dir": way, "event": event, "args": {"lamp": lamp, **{k: int(x) if x.isdigit() else x for k, x in args.items()}}})
        c = folder(self, "alarm", "c105").write("x.jsonl", "".join(json.dumps(r) + "\n" for r in rows))
        for old, new in fixes:
            c.write("mend_lamp.goethe", read(c.path("mend_lamp.goethe")).replace(old, new))
        res = c.run("monitor", "mend_lamp.goethe", c.path("x.jsonl"), "--world", "hall.world")
        say = {GONE: "missing", EXTRA: "event", BROKEN: "id", LATE: "id"}
        return res["exit"], [(d["code"], d["params"][say[d["code"]]]) for d in res["diagnostics"] if d["code"] in say], res.get("skipped", [])

    def test_a_late_alarm_counts_from_its_line(self):
        """값을 실은 경보도 제 줄부터 센다. L1 은 30초에 지키고 L2 는 33초에 어긴다. 글은 전처럼 실은 것을 다 적는다."""
        for kind, rest, shown_ in (("Fix", "Alarm a level=2", "Alarm(a, level: 2)"), ("Call", "Buzz a room=r2", "Buzz(a, r2)")):
            for head, tail in ((self.HEAD, "21 in Go b, 21 out Out b, 22 out"), (self.HEAD, "21 in Other, 22 out")):     # 받은 사건 뒤, 받지 않는 사건 뒤
                with self.subTest(rest=rest, tail=tail):
                    name = rest.split()[0]
                    fixes = (("count of Fix(lamp)", f"count of {kind}(lamp)"), ("of Fix(lamp)", f"of {kind}(lamp)"), ("count of Alarm(lamp)", f"count of {name}(lamp)"))
                    got = self.told(f"{head.replace('in Fix', 'in ' + kind)}, {tail} {rest}, {self.TAIL}", *fixes)
                    self.assertEqual(got, (1, [(BROKEN, {"Fix": "A1", "Call": "A2"}[kind]), (GONE, f"{name}(a)"), (EXTRA, shown_), (LATE, "L2")], []))

    def test_an_alarm_that_never_came_is_still_not_counted(self):
        for more in ("", ", 22 out Alarm b level=2"):       # 나오지 않음, 다른 등의 경보
            got = self.told(f"{self.HEAD}, 21 in Go b, 21 out Out b{more}, {self.TAIL}")
            self.assertEqual([x for x in got[1] if x[0] == LATE], [(LATE, "L1")])

    def test_one_late_alarm_pays_for_one(self):
        """빠진 경보가 하나면 뒤늦은 경보도 하나만 그것이다. 둘째는 받지 않는 사건 뒤에서 견주지 않는다."""
        got = self.told(f"{self.HEAD}, 21 in Other, 22 out Alarm a level=2, 22 out Alarm a level=3, {self.TAIL}")
        self.assertEqual([x for x in got[1] if x[0] == EXTRA], [(EXTRA, "Alarm(a, level: 2)")])
        self.assertEqual([(s["kind"], s["outputs"]) for s in got[2]], [("unreceived", 1)])

    def test_the_subject_need_not_come_first(self):
        """대상이 첫 인자가 아닌 경보는 견주는 자리에서는 2판으로 읽지 못하지만, 받지 않는 사건 뒤에서는 읽고 어느 인스턴스의 것인지 안다."""
        for lamp, found, aside in (("a", [(EXTRA, "Bell(a, r1)")], []), ("b", [], [("unreceived", 1)])):
            got = self.told(f"{self.HEAD.replace('in Fix', 'in Knock')}, 21 in Other, 22 out Bell {lamp} room=r1, {self.TAIL}")
            self.assertEqual(([x for x in got[1] if x[0] == EXTRA], [(s["kind"], s["outputs"]) for s in got[2]]), (found, aside))

    def test_a_value_may_come_before_the_subject(self):
        """47-3. 견주는 경계는 첫 인자가 아니라 첫 엔티티 인자다. 값만 앞에 온 경보는 로그로 견주고, 구현도 선언한 것을 모두 돌려준다."""
        impl = read(os.path.join(HERE, "fixtures", "c105", "ring", "ring_service.py")).replace('("Alarm", lamp_id)', '("Alarm", lamp_id, MORE{"level": 3})')
        for args, more, seen, code in (("lamp, room, level: Level", 'lamp["room"], ', 1, 0), ("level: Level, lamp, room", 'lamp["room"], ', 1, 0),
                                       ("room, lamp, level: Level", 'lamp["room"], ', 2, 1)):
            with self.subTest(args):
                c = folder(self, "ring", "c105").edit("lamps.goethe", "event Alarm(room, lamp)", f"event Alarm({args})").write("impl.py", impl.replace("MORE", more))
                rows = [("in", "Fix", {"lamp": "a"}), ("out", "Alarm", {"lamp": "a", "room": "r1", "level": 3})]
                c.write("x.jsonl", "".join(json.dumps({"v": 2, "seq": i, "t": i, "dir": way, "event": event, "args": given}) + "\n" for i, (way, event, given) in enumerate(rows)))
                self.assertEqual(c.run("monitor", "ring_lamp.goethe", c.path("x.jsonl"), "--world", "hall.world")["exit"], seen)
                res = c.run("test", "ring_lamp.goethe", "--impl", "impl.py", "--walks", "20", "--length", "10", "--world", "hall.world")
                self.assertEqual(res["exit"], code, errors(res)[:1])

    def test_the_value_is_read_as_before(self):
        """제때 나온 경보의 값은 그 타입의 값이어야 한다. 뒤늦게 나온 것은 전처럼 진술에 없는 출력일 뿐이다."""
        self.assertEqual(self.told(f"{self.HEAD}, 20 out Alarm a level=9, {self.TAIL}")[0], 2)
        self.assertIn((EXTRA, "Alarm(a, level: 9)"), self.told(f"{self.HEAD}, 21 in Go b, 21 out Out b, 22 out Alarm a level=9, {self.TAIL}")[1])

    def test_the_audit_names_the_right_statement(self):
        """지킨 로그의 증거가 있어도, 뒤늦은 경보의 로그가 어긴 L2 는 미달이고 지킨 L1 은 충족이다. 예전에는 거꾸로였다."""
        c = folder(self, "alarm", "c105")
        for log_, code in (("kept.jsonl", 0), ("late.jsonl", 1)):
            self.assertEqual(c.run("monitor", "mend_lamp.goethe", c.path(log_), "--world", "hall.world")["exit"], code)
        self.assertEqual(c.run("check", "mend_lamp.goethe", "--world", "hall.world")["exit"], 0)
        res = c.run("audit", "mend_lamp.goethe", "--world", "hall.world")
        self.assertEqual((res["exit"], {r["statement"]: r["ok"] for r in res["rows"] if r["statement"] in ("L1", "L2")}), (1, {"L1": True, "L2": False}))



class SubjectPlaceTest(unittest.TestCase):
    """46-1. 어휘의 선언에서 대상이 몇째 인자이든 도구의 답과 글이 같다."""

    FEATURE, WORLD, FEW = "ring_lamp.goethe", "hall.world", ("--walks", "20", "--length", "10")
    FIRST = (("(room, lamp)", "(lamp, room)"), ("(hall, lamp, room, ", "(lamp, hall, room, "))

    def copy(self, first=False):
        c = folder(self, "ring", "c105")
        was = read(c.path("lamps.goethe"))
        for old, new in self.FIRST if first else ():
            self.assertIn(old, was)
            was = was.replace(old, new)
        return c.write("lamps.goethe", was)

    def said(self, c, *argv):
        """명령의 결과에서 해시와 사본의 자리를 뺀 것. 어휘의 글이 달라 해시는 다르다. 사본의 자리는 지금 폴더에서 본 상대 경로로도 나오므로
        폴더의 이름까지 이어진 글을 통째로 가린다(저장소와 임시 폴더가 같은 폴더 아래이면 c.dir 이 그 글에 들어 있지 않다)."""
        res = c.run(argv[0], self.FEATURE, *argv[1:], "--world", self.WORLD)
        text = re.sub(r"[0-9a-f]{12,64}", "#", json.dumps(res, ensure_ascii=False, sort_keys=True, default=str))
        return res["exit"], re.sub(r"""[^\s"'(]*""" + re.escape(os.path.basename(c.dir)), "", text)

    def test_every_command_says_the_same_in_either_order(self):
        for argv, code in ((("check",), 0), (("questions",), 0), (("diff", "other.goethe"), 0), (("test", "--impl", "ring_service.py", *self.FEW), 0),
                           (("test", "--impl", "twice_service.py", *self.FEW), 1)):
            got = []
            for first in (False, True):
                c = self.copy(first)
                c.write("other.goethe", read(c.path(self.FEATURE)).replace("level: 2", "level: 3"))
                got.append(self.said(c, *(c.path(x) if x == "other.goethe" else x for x in argv)))
            with self.subTest(argv[:3]):
                self.assertEqual(got[0][0], code)
                self.assertEqual(got[0], got[1])

    def test_the_subject_is_said_once(self):
        res = self.copy().run("check", self.FEATURE, "--world", self.WORLD)
        self.assertIn("emits Each(a, r1), Each(a, r2), Ring(a, r1), Tell(a, h, r1, level: 2)", json.dumps(res, ensure_ascii=False))

    def test_a_late_output_is_told_in_the_same_form(self):
        """견주는 자리에서는 2판으로 읽지 못하는 것이 그대로다. 받지 않는 사건 뒤에서는 읽고, 빠진 출력과 같은 글로 말한다."""
        def line(i, t, way, event, **args):
            return json.dumps({"v": 2, "seq": i, "t": t, "dir": way, "event": event, "args": args}) + "\n"
        c = self.copy()
        for gap, code in (((), 2), (("Other",), 1)):
            rows = [(0, "in", "Go", {"lamp": "a"}), *((1, "in", x, {"lamp": "a"}) for x in gap), (2, "out", "Ring", {"room": "r1", "lamp": "a"})]
            c.write("x.jsonl", "".join(line(i, t, way, event, **args) for i, (t, way, event, args) in enumerate(rows)))
            res = c.run("monitor", self.FEATURE, c.path("x.jsonl"), "--world", self.WORLD)
            self.assertEqual(res["exit"], code)
            if code == 1:
                told_ = {d["code"]: d["params"] for d in res["diagnostics"] if d["code"] in (GONE, EXTRA)}
                self.assertEqual((told_[GONE]["missing"], told_[EXTRA]["event"]),
                                 ("Each(a, r1), Each(a, r2), Ring(a, r1), Tell(a, h, r1, level: 2)", "Ring(a, r1)"))


def two_versions(test, c, main, world, edits, base=()):
    """사본 c 를 base 로 고친 것과, 거기서 {파일: 고침들} 로 더 바꾼 것의 diff 의 결과."""
    for name, old, new in base:
        c.edit(name, old, new)
    os.mkdir(c.path("new"))
    for name in os.listdir(c.dir):
        if name.endswith((".goethe", ".world")):
            text = read(c.path(name))
            for old, new in edits.get(name, ()):
                test.assertEqual(text.count(old), 1, old)
                text = text.replace(old, new)
            c.write("new/" + name, text)
    return c.run("diff", main, c.path("new/" + main), "--world", world)


class RowWordsTest(unittest.TestCase):
    """47-2. 기능 파일이 그대로면 어휘나 부른 단위의 선언을 바꿔도 표의 글이 달라졌다고 하지 않는다. 바뀐 파일은 보증의 변화가 말한다."""

    BIG = ("type Level is", "type Big is integer, between 1 and 9 inclusive\n\ntype Level is")
    NEAR = ("event Go(lamp)", "define near(lamp, room) : yes or no\n  is lamp.room equals room\n\nevent Go(lamp)")
    ROW = ("| any  | Bright |", "| near(lamp: lamp, room: lamp.room) equals yes | Bright |")
    REST = ("  | 1 | Dim ", "  | 9 | Dim | Go | impossible since I1 |\n  | 1 | Dim ")

    def diff(self, c, main, world, edits, base=()):
        """{파일: 고침들} 로 바꾼 사본과의 diff. 표의 글의 참고, 동작의 차이, 그 밖에 바뀌었다고 한 것의 코드, 종료 코드."""
        res = two_versions(self, c, main, world, edits, base)
        rows = [d["params"]["rows"] for d in res["diagnostics"] if d["code"] == "rules-changed"]
        self.assertEqual(bool(rows), bool(res["rules_only"]))
        return rows, len(res["behaviour"]), [d["code"] for d in res["guarantees"]], res["exit"]

    def test_the_lifecycle_table(self):
        big = (self.BIG, ("room, level: Level)", "room, level: Big)"))
        turned, near = (("event Ring(room, lamp)", "event Ring(lamp, room)"),), (("near(lamp, room)", "near(room, lamp)"),)
        row, pair = (("lamps.goethe", *self.NEAR), ("ring_lamp.goethe", *self.ROW)), ("ring_lamp.goethe", *self.REST)
        for what, edits, base in (("값의 타입", big, ()), ("대상의 자리", turned, ()), ("둘 다", big + turned, ()), ("정의의 인자의 차례", near, row),
                                  ("impossible 과 짝인 조건", near, row + (pair,))):
            with self.subTest(what):
                got = self.diff(folder(self, "ring", "c105"), "ring_lamp.goethe", "hall.world", {"lamps.goethe": edits}, base)
                self.assertEqual(got, ([], 0, ["vocabulary-changed"], 0))

    def test_the_reactions_table(self):
        base = (("stamp.goethe", "type Marks", "type Big is integer, between 0 and 4 inclusive\n\ntype Marks"), ("stamp.goethe", "Rode(pass)", "Rode(pass, left: Marks)"),
                ("stamp_card.goethe", "| Rode() |", "| Rode(left: pass.marks) |"))
        for new in ("Rode(pass, left: Big)", "Rode(left: Marks, pass)"):
            with self.subTest(new):
                got = self.diff(folder(self, "stamp", "c64"), "stamp_card.goethe", "stamp.world", {"stamp.goethe": (("Rode(pass, left: Marks)", new),)}, base)
                self.assertEqual(got, ([], 0, ["vocabulary-changed"], 0))

    def test_the_called_function(self):
        ch15 = os.path.join(DOCS, "language", "examples", "ch15")
        c = Copy(self, [n for n in os.listdir(ch15) if n.endswith((".goethe", ".world"))], ch15)
        turned = {"left.goethe": (("Left(people: People, asked: Count)", "Left(asked: Count, people: People)"),)}
        self.assertEqual(self.diff(c, "share_basket.goethe", "small.world", turned), ([], 0, ["called-changed"], 0))

    def test_what_the_row_says_is_still_told(self):
        """행이 적은 식은 그대로 견준다. 부름의 인자를 적은 차례는 예전부터 보지 않는다(결정 389의 1)."""
        near = "near(lamp: lamp, room: lamp.room) equals yes"
        for old, new, want in (("level: 2", "level: 1 + 1", ["행 #1"]), (f"| {near} |", f"| ({near}) and (lamp.state equals Dim) |", ["행 #1"]),
                               (near, "near(room: lamp.room, lamp: lamp) equals yes", [])):
            with self.subTest(new):
                got = self.diff(folder(self, "ring", "c105"), "ring_lamp.goethe", "hall.world", {"ring_lamp.goethe": ((old, new),)},
                                (("lamps.goethe", *self.NEAR), ("ring_lamp.goethe", *self.ROW)))
                self.assertEqual(got, (want, 0, [], 0))


class ArgumentOrderTest(unittest.TestCase):
    """48-1(결정 483). 인자와 입력의 차례만 바꾼 것은 동작의 차이가 아니고, 함께 바꾼 진짜 차이를 가리지 않는다."""

    LAMPS, LAMP, HALL = "lamps.goethe", "ring_lamp.goethe", "hall.world"
    TWO = "event Ring(lamp, level: Level, loud: yes or no)"
    VALUES = ((LAMPS, "event Go(lamp)", "event Go(lamp, got: Level)"), (LAMPS, "event Ring(room, lamp)", TWO), (LAMP, "Ring(room: lamp.room)", "Ring(level: got, loud: yes)"),
              (HALL, "world hall\n", "world hall\n  values Level: 1, 2\n"))
    TELL, TOLD = "event Tell(hall, lamp, room, level: Level)", "event Tell(room, hall, lamp, level: Level)"
    IDLE = "| 2 | Bright      | Go  | ignored |"

    def lamp(self, edits, base=()):
        """(동작의 차이마다 (시나리오, 이전, 이후), 보증의 변화의 코드, 종료 코드)."""
        res = two_versions(self, folder(self, "ring", "c105"), self.LAMP, self.HALL, edits, base)
        return [(x["trace"], x["before"], x["after"]) for x in res["behaviour"]], [d["code"] for d in res["guarantees"]], res["exit"]

    def again(self, sends):
        return (self.IDLE, f"| 2 | Bright      | Go  | any | Bright | nothing | {sends} |")

    def test_the_order_of_the_values(self):
        turned = ((self.TWO, "event Ring(lamp, loud: yes or no, level: Level)"),)
        self.assertEqual(self.lamp({self.LAMPS: turned}, self.VALUES), ([], ["vocabulary-changed"], 0))
        self.assertEqual(self.lamp({self.LAMP: (("level: got, loud: yes", "loud: yes, level: got"),)}, self.VALUES), ([], [], 0))
        row = self.again("Tell(hall: lamp.hall, room: lamp.room, level: 1)")
        alone, both = (self.lamp({self.LAMP: (row,), **more}, self.VALUES) for more in ({}, {self.LAMPS: turned}))
        self.assertEqual((len(alone[0]), len(alone[0][0][0])), (1, 2))      # 둘째 Go 에서 갈린다
        self.assertEqual((both[0], both[2]), (alone[0], 0))

    def test_the_order_of_the_entities(self):
        got = self.lamp({self.LAMPS: ((self.TELL, self.TOLD),)})
        self.assertEqual(got, ([], ["vocabulary-changed", "sent-order-changed"], 0))
        row = self.again("Ring(room: lamp.room)")
        alone, both = (self.lamp({self.LAMP: (row, ("at most 1\n      requires checked", "at most 3\n      requires checked")), **more})
                       for more in ({}, {self.LAMPS: ((self.TELL, self.TOLD),)}))
        self.assertEqual(len(alone[0][0][0]), 2)
        self.assertEqual(both[0], alone[0])

    def test_the_note_on_what_the_class_returns(self):
        for old, new, want in ((self.TELL, self.TOLD, ("Tell", "hall, room", "room, hall")), (self.TELL, "event Tell(level: Level, hall, room, lamp)", None),
                               ("event Alarm(room, lamp)", "event Alarm(lamp, room)", None)):
            with self.subTest(new):
                res = two_versions(self, folder(self, "ring", "c105"), self.LAMP, self.HALL, {self.LAMPS: ((old, new),)})
                notes = [(d["params"]["event"], d["params"]["before"], d["params"]["after"], d["label"]) for d in res["diagnostics"] if d["code"] == "sent-order-changed"]
                self.assertEqual(notes, [want + ("참고",)] if want else [])

    def test_the_fields_of_a_line(self):
        """목록의 항목은 필드마다 한 자리라, 그 엔티티의 필드의 차례가 구현이 돌려주는 차례다."""
        ch15 = os.path.join(DOCS, "language", "examples", "ch15")
        c = Copy(self, [n for n in os.listdir(ch15) if n.endswith((".goethe", ".world"))], ch15)
        res = two_versions(self, c, "share_basket.goethe", "small.world",
                           {"pantry.goethe": (("  item     : Item\n  quantity : Count", "  quantity : Count\n  item     : Item"),)})
        self.assertEqual((res["behaviour"], res["exit"]), ([], 0))
        self.assertEqual([(d["params"]["event"], d["params"]["after"]) for d in res["guarantees"] if d["code"] == "sent-order-changed"],
                         [(e, "line.quantity, line.item") for e in ("ItemHeld", "ItemFreed", "ItemGiven")])

    def test_other_changes_of_the_arguments_are_still_told(self):
        two = self.TWO
        swapped = ((self.LAMPS, "event Ring(room, lamp)", "event Ring(lamp, low: Level, high: Level)"), (self.LAMP, "Ring(room: lamp.room)", "Ring(low: 1, high: 2)"))
        far = ("type Level is", "type Far is integer, between 0 and 9 inclusive\n\ntype Level is")
        for what, edits, base, want in (
                ("엔티티를 더함", {self.LAMPS: (("event Ring(room, lamp)", "event Ring(room, hall, lamp)"),), self.LAMP: (("Ring(room: lamp.room)", "Ring(room: lamp.room, hall: lamp.hall)"),)}, (), 1),
                ("엔티티를 뺌", {self.LAMPS: ((self.TELL, "event Tell(lamp, room, level: Level)"),), self.LAMP: (("Tell(hall: lamp.hall, room", "Tell(room"),)}, (), 1),
                ("값을 더함", {self.LAMPS: ((two, two[:-1] + ", more: Level)"),), self.LAMP: (("loud: yes)", "loud: yes, more: 1)"),)}, self.VALUES, 1),
                ("값을 뺌", {self.LAMPS: ((two, "event Ring(lamp, level: Level)"),), self.LAMP: ((", loud: yes)", ")"),)}, self.VALUES, 1),
                ("값의 이름을 바꿈", {self.LAMPS: ((two, two.replace("level:", "bright:")),), self.LAMP: (("Ring(level: got", "Ring(bright: got"),)}, self.VALUES, 1),
                ("값 둘의 이름을 맞바꿈", {self.LAMPS: (("low: Level, high: Level", "high: Level, low: Level"),), self.LAMP: (("low: 1, high: 2", "low: 2, high: 1"),)}, swapped, 1),
                ("다른 값을 내는 타입", {self.LAMPS: ((two, two.replace("level: Level", "level: yes or no")),), self.LAMP: (("level: got", "level: no"),)}, self.VALUES, 1),
                # 타입만 바뀌고 내는 값이 같으면 예전처럼 동작의 차이는 없고 어휘가 바뀌었다고만 한다
                ("같은 값을 내는 타입", {self.LAMPS: ((two, two.replace("level: Level", "level: Far")), far)}, self.VALUES, 0)):
            with self.subTest(what):
                hits, codes, code = self.lamp(edits, base)
                self.assertEqual((len(hits), [len(x[0]) for x in hits], codes, code), (want, [1] * want, ["vocabulary-changed"], 0))

    def test_the_reactions_table(self):
        base = (("stamp.goethe", "Rode(pass)", "Rode(pass, left: Marks, full: yes or no)"), ("stamp_card.goethe", "| Rode() |", "| Rode(left: pass.marks, full: no) |"))
        turned = {"stamp.goethe": (("left: Marks, full: yes or no", "full: yes or no, left: Marks"),)}
        res = two_versions(self, folder(self, "stamp", "c64"), "stamp_card.goethe", "stamp.world", turned, base)
        self.assertEqual((res["behaviour"], res["exit"]), ([], 0))
        res = two_versions(self, folder(self, "stamp", "c64"), "stamp_card.goethe", "stamp.world", {**turned, "stamp_card.goethe": (("| Free() |", "| nothing |"),)}, base)
        self.assertEqual([len(x["trace"]) for x in res["behaviour"]], [5])

    def unit(self, main, *edits):
        """ch15 의 함수나 결정표를 고친 것과의 diff. (결과의 차이마다 (입력의 글, 그런 입력의 수), 견준 입력의 수, 식이 달라졌다는 참고가 있는가)."""
        ch15 = os.path.join(DOCS, "language", "examples", "ch15")
        c = Copy(self, [n for n in os.listdir(ch15) if n.endswith((".goethe", ".world"))], ch15)
        res = two_versions(self, c, main, "small.world", {main: edits})
        return res["behaviour"] and [(x["input_text"], x["inputs"]) for x in res["behaviour"]], res["compared"], bool(res.get("rules_only"))

    def test_the_order_of_the_inputs(self):
        kinds, days = "Place(kind: Kind, days: Days)", "Place(days: Days, kind: Kind)"
        near = ("| between 1 and 7 inclusive | Front           |", "| between 1 and 7 inclusive | Back            |")
        self.assertEqual(self.unit("place.goethe", (kinds, days)), ([], 10, False))
        self.assertEqual(self.unit("left.goethe", ("Left(people: People, asked: Count)", "Left(asked: Count, people: People)")), ([], 90, False))
        alone = self.unit("place.goethe", near)
        self.assertEqual(alone, ([("(kind Dry, days 1)", 2)], 10, False))
        self.assertEqual(self.unit("place.goethe", near, (kinds, days)), alone)
        self.assertEqual(self.unit("place.goethe", (kinds, "Place(kind: Kind, days: Days, more: Days)")), (None, None, False))

    def test_the_order_of_rows_branches_and_columns(self):
        """행과 갈래와 열의 차례에는 뜻이 없으므로 식이 달라졌다고 하지 않는다. 칸의 글을 고치면 지금처럼 말한다."""
        ch15 = os.path.join(DOCS, "language", "examples", "ch15")
        place, left = (read(os.path.join(ch15, n)) for n in ("place.goethe", "left.goethe"))
        columns = re.sub(r"(?m)^(  \| [#\d] )(\|[^|]*)(\|[^|]*)(\|.*)$", r"\1\3\2\4", place)
        rows = re.sub(r"(?m)(^  \| 1 .*\n)(^  \| 2 .*\n)", r"\2\1", place)
        branches = re.sub(r"(?m)(^  when asked at most .*\n)(^  when asked more .*\n)", r"\2\1", left)
        for main, old, new, want in (("place.goethe", place, columns, False), ("place.goethe", place, rows, False), ("left.goethe", left, branches, False),
                                     ("place.goethe", place, columns.replace("more than 7", "at least 8"), True)):
            with self.subTest(main, want=want):
                self.assertNotEqual(old, new)
                self.assertEqual(self.unit(main, (old, new)), ([], 10 if main == "place.goethe" else 90, want))


class OldExampleTest(unittest.TestCase):
    """49-1, 49-2(결정 484). 이전 예시를 새 진술에서 다시 돌릴 때 부름의 인자를 이름으로 넘긴다."""

    LOTS, FEE, PARK, LOT = "lots.goethe", "fee.goethe", "park.goethe", "lot.world"
    HEAD = ("Fee(hours: Num, free: Num)", "Fee(free: Num, hours: Num)")
    TURNED = (("when hours at most free: 0", "when free at most hours: 0"), ("when hours more than free: hours - free", "when free more than hours: free - hours"))
    ROOM, OTHER = ("room(car, lot)", "room(lot, car)"), ("is car.lot equals lot", "is car.lot is not lot")
    ASKED = "Fee(hours: 3, free: c1.free) equals 2"

    def car(self, edits, base=()):
        """(종료 코드, 충돌마다 (번호, 까닭), 자체 검사의 코드, 새 진술의 check 의 종료 코드)."""
        c = folder(self, "car", "c105")
        res = two_versions(self, c, self.PARK, self.LOT, edits, base)
        self.assertEqual(res["behaviour"], [])
        return (res["exit"], [(d["params"]["id"], d["params"].get("detail")) for d in res["conflicts"]], [d["code"] for d in res["self_check"]],
                c.run("check", c.path("new/" + self.PARK), "--world", c.path("new/" + self.LOT))["exit"])

    def test_the_call_in_an_old_example_goes_by_name(self):
        fee = lambda *edits: {self.FEE: edits}      # noqa: E731
        vocab = ((self.PARK, self.ASKED, "room(car: c1, lot: l1) equals yes"),)
        nested = ((self.PARK, self.ASKED, "Fee(hours: Fee(hours: 3, free: 0), free: c1.free) equals 2"),)
        every = ((self.PARK, self.ASKED, "for every car in cars: room(car: car, lot: l1) equals yes"),)
        for what, edits, base, want in (
                ("차례만", fee(self.HEAD), (), (0, [], [], 0)),
                ("셈만", fee(*self.TURNED), (), (1, [("E1", None)], [], 1)),
                ("차례와 셈", fee(self.HEAD, *self.TURNED), (), (1, [("E1", None)], [], 1)),      # 예전에는 충돌이 없고 0 이었다
                ("겹친 부름, 차례만", fee(self.HEAD), nested, (0, [], [], 0)),
                ("겹친 부름, 차례와 셈", fee(self.HEAD, *self.TURNED), nested, (1, [("E1", None)], [], 1)),
                ("정의, 차례만", {self.LOTS: (self.ROOM,)}, vocab, (0, [], [], 0)),
                ("정의, 차례와 셈", {self.LOTS: (self.ROOM, self.OTHER)}, vocab, (1, [("E1", None)], ["example-conflict"], 1)),
                ("for every 안의 정의, 차례만", {self.LOTS: (self.ROOM,)}, every, (0, [], [], 0)),
                ("for every 안의 정의, 차례와 셈", {self.LOTS: (self.ROOM, self.OTHER)}, every, (1, [("E1", None)], ["example-conflict"], 1))):
            with self.subTest(what):
                self.assertEqual(self.car(edits, base), want)

    def test_a_call_that_cannot_be_moved_is_a_conflict(self):
        """새 선언에 없는 이름이나 모자란 인자가 있으면 자리로 짐작하지 않고 까닭을 적는다."""
        for what, fee, park, why in (
                ("이름을 바꿈", (("Fee(hours: Num", "Fee(time: Num"), ("when hours at most", "when time at most"), ("when hours more than free: hours", "when time more than free: time")),
                 ("Fee(hours:", "Fee(time:"), "hours 은(는) Fee 의 매개변수가 아닙니다"),
                ("더함", (("free: Num)", "free: Num, over: Num)"),), ("c1.free)", "c1.free, over: 0)"), "매개변수 over 의 인자가 없습니다"),
                ("뺌", ((", free: Num)", ")"), ("at most free", "at most 1"), ("more than free: hours - free", "more than 1: hours - 1")), (", free: c1.free)", ")"),
                 "free 은(는) Fee 의 매개변수가 아닙니다")):
            with self.subTest(what):
                code, conflicts, found, check = self.car({self.FEE: fee, self.PARK: (park,)})
                self.assertEqual((code, [i for i, _ in conflicts], found, check), (1, ["E1"], [], 0))
                self.assertIn(why, conflicts[0][1])

    STEP, GIVEN = "Enter(c1, hours: 3)", "Enter(c1, hours: 3, extra: 1)"
    TWO = ((LOTS, "Enter(car, hours: Num)", "Enter(car, hours: Num, extra: Num)"), (PARK, STEP, GIVEN), (PARK, "Paid(fee: 0)", "Paid(fee: hours)"),
           (PARK, ASKED, "c1.state equals In"))

    def test_the_values_of_a_trace_go_by_name(self):
        for what, edits, want in (
                ("선언의 차례", {self.LOTS: (("hours: Num, extra: Num", "extra: Num, hours: Num"),)}, (0, [], [], 0)),
                ("예시에 적은 차례", {self.PARK: ((self.GIVEN, "Enter(c1, extra: 1, hours: 3)"),)}, (0, [], [], 0))):
            with self.subTest(what):
                self.assertEqual(self.car(edits, self.TWO), want)
        res = two_versions(self, folder(self, "car", "c105"), self.PARK, self.LOT, {self.PARK: ((self.GIVEN, "Enter(c1, extra: 1, hours: 3)"),)}, self.TWO)
        self.assertEqual((res["guarantees"], res["changed"]), ([], False))
        # 새 표가 읽는 값이 이전 예시에 없으면 전처럼 충돌이고, 이제 그 까닭을 적는다
        res = two_versions(self, folder(self, "car", "c105"), self.PARK, self.LOT,
                           {self.LOTS: (("hours: Num, extra", "time: Num, extra"),), self.PARK: ((self.GIVEN, "Enter(c1, time: 3, extra: 1)"), ("fee: hours", "fee: time"))}, self.TWO)
        self.assertEqual([d["params"].get("detail") for d in res["conflicts"]], ["새 표가 읽는 Enter 의 값 time 을(를) 이 사건열이 싣지 않습니다"])

    def unit(self, *edits, twin=(), base=()):
        """함수 Pick 의 diff 의 (종료 코드, 충돌, 자체 검사의 예시, 예시의 변화)."""
        c = folder(self, "pick", "c105")
        res = two_versions(self, c, "pick.goethe", "small.world", {"pick.goethe": edits, "twin.goethe": twin}, base)
        return (res["exit"], [d["params"]["id"] for d in res["conflicts"]], [d["params"]["id"] for d in res["self_check"] if d["code"] == "example-conflict"],
                [(d["code"], d["params"]["id"]) for d in res["guarantees"] if d["location"]["section"] == "examples"])

    def test_the_examples_of_a_unit(self):
        turned, answer = ("Pick(a: Num, h: Hue)", "Pick(h: Hue, a: Num)"), ("when h equals Red: a", "when h equals Red: 0")
        for what, edits, want in (
                ("차례만", (turned,), (0, [], [], [])),
                ("차례와 예시에 적은 차례", (turned, ("Pick(a: 1, h: Red)", "Pick(h: Red, a: 1)")), (0, [], [], [])),
                ("차례와 답", (turned, answer), (1, ["E1"], [], [])),      # 예전에는 자체 검사에도 한 번 더 나왔다
                ("답만", (answer,), (1, ["E1"], [], [])),
                ("차례와 예시의 값", (turned, ("Pick(a: 1, h: Red)", "Pick(a: 3, h: Red)"), ("result equals 1", "result equals 3")), (0, [], [], [("statement-changed", "E1"), ("clause-changed", "E1")])),
                ("이름을 바꿈", (("a: Num", "b: Num"), ("Red: a", "Red: b"), ("Pick(a: 1", "Pick(b: 1"), ("Pick(a: 3", "Pick(b: 3")), (1, ["E1", "E2"], [], [("statement-changed", "E1"), ("statement-changed", "E2")])),
                ("입력을 더함", (("h: Hue)", "h: Hue, b: Num)"), ("h: Red)", "h: Red, b: 0)"), ("h: Blue)", "h: Blue, b: 0)")), (1, ["E1", "E2"], [], [("statement-changed", "E1"), ("statement-changed", "E2")]))):
            with self.subTest(what):
                self.assertEqual(self.unit(*edits), want)

    def test_an_example_that_only_the_new_check_breaks_is_told(self):
        """이전 예시의 expect 는 이전 쪽의 단위로 읽는다. 그 단위의 셈이 바뀌어 새 check 에서만 어긋나는 예시는 자체 검사에 나온다(예전에는 어디에도 없었다)."""
        turned, body = ("x: Num, y: Num", "y: Num, x: Num"), ("gives\n  x", "gives\n  y")
        for what, twin, want in (("차례만", (turned,), (0, [], [], [])), ("셈만", (body,), (1, [], ["E2"], [])), ("차례와 셈", (turned, body), (1, [], ["E2"], []))):
            with self.subTest(what):
                self.assertEqual(self.unit(twin=twin), want)

    def test_every_other_place_of_a_call(self):
        """차례만 바꾼 것은 아무것도 내지 않고, 차례와 셈을 함께 바꾼 것은 셈만 바꾼 것과 같은 것을 낸다."""
        plain = (self.PARK, self.ASKED, "c1.state equals In")
        more = "      requires checked\n\nwithin"
        said = lambda words: (self.PARK, more, f"      requires checked\n  I2  {words}\n{more}")      # noqa: E731
        fee, room = (self.FEE, self.HEAD, self.TURNED), (self.LOTS, self.ROOM, (self.OTHER,))
        for what, (name, order, body), base, found in (
                ("불변식", fee, said("for every car in cars: Fee(hours: 3, free: car.free) equals 2"), ["invariant-broken"]),
                ("정의를 부르는 불변식", room, said("for every car in cars: room(car: car, lot: car.lot) equals yes"), ["invariant-broken"]),
                ("기한의 조건", fee, (self.PARK, "within\n  none", "within\n  L1  within 2 hours of Paid(car): Fee(hours: 3, free: car.free) equals 2\n      requires checked, monitored"), ["within"]),
                ("내보내는 값", fee, (self.PARK, "Paid(fee: 0)", "Paid(fee: Fee(hours: hours, free: car.free))"), [])):
            def run(*edits):
                res = two_versions(self, folder(self, "car", "c105"), self.PARK, self.LOT, {name: edits}, (plain, base))
                return [(x["trace"], x["before"], x["after"]) for x in res["behaviour"]], [d["code"] for d in res["self_check"]], res["exit"]
            with self.subTest(what):
                self.assertEqual(run(order), ([], [], 0))
                alone = run(*body)
                self.assertEqual((alone[1], bool(alone[0])), (found, not found))
                self.assertEqual(run(order, *body), alone)


class LostExampleTest(unittest.TestCase):
    """결정 484의 2(PR #270 의 남은 질문의 답). 이전 예시를 새 진술에 적은 그대로 읽어 돌린다. 읽지 못하거나 이전 진술이 답한 걸음에 새 진술의 답이 없으면,
    지나치고 충돌이 없다고 하지 않고 까닭과 함께 충돌로 적는다. 새 쪽의 E1 은 새 진술에 맞게 고쳐 적은 것이라, 이 충돌이 없으면 대개 종료 코드가 0 이다."""

    V, F, W = "gates.goethe", "pass.goethe", "small.world"
    TRACE, EXPECT = "Enter(c1, hours: 3, tag: Red), Leave(c2)", "c1.state equals In"
    PASS = "| 1 | Out  | Enter | any  | In   | nothing | Paid(fee: hours) |"
    SKIP = "  | 4 | Out  | Leave | ignored |\n"
    LEAVE = "  | 3 | In   | Leave | any  | Gone | nothing | Bell() |\n"
    GONE = "  | 5 | Gone | Enter | ignored |\n  | 6 | Gone | Leave | ignored |\n"
    NO_GONE = ((F, GONE, ""), (F, "resting: Out, In, Gone", "resting: Out, In"), (V, "one of Out, In, Gone", "one of Out, In"), (F, "Paid, Bell", "Paid"))
    UNRECEIVED = ((F, "received : Enter, Leave", "received : Enter"), (F, LEAVE, ""), (F, SKIP, "")) + NO_GONE
    OPEN = ((W, "values Num: 0, 1, 3", "values Num: 0, 1, 5"),)       # 예시의 값 3 은 타입의 값이지만 범위가 열지 않는다
    SINCE = "  A1  Leave: only after Enter, at most 9 in total\n      if broken: emit Bell, drop\n      requires monitored"

    def lost(self, new, base=(), trace=TRACE, expect=EXPECT, other="c1.free equals 1"):
        """(diff 의 종료 코드, 충돌마다의 까닭, 그 예시를 그대로 둔 새 진술의 check 의 종료 코드)."""
        c = folder(self, "gate", "c105")
        for name, old, text in (*base, (self.F, self.TRACE, trace), (self.F, self.EXPECT, expect)):
            c.edit(name, old, text)
        for side, more in (("new", ((self.F, f"trace: {trace}\n      expect: {expect}", f"trace:\n      expect: {other}"),)), ("kept", ())):
            os.mkdir(c.path(side))
            for name in (self.V, self.F, self.W, "fee.goethe"):
                text = read(c.path(name))
                for where, old, put in (*new, *more):
                    if where == name:
                        self.assertEqual(text.count(old), 1, old)
                        text = text.replace(old, put)
                c.write(f"{side}/{name}", text)
        self.assertEqual(c.run("check", self.F)["exit"], 0)
        res = c.run("diff", self.F, c.path("new/" + self.F))
        self.assertEqual(res["errors"], [])
        for d in res["conflicts"]:     # --json 은 form 으로 돌려 보고 어긋난 것과 확인하지 못한 것을 가른다
            self.assertEqual(d["params"].get("form"), "unconfirmed" if "detail" in d["params"] else None)
        self.found = [d["code"] for d in res["self_check"]]
        self.message = [d["message"] for d in res["conflicts"]]
        return res["exit"], [d["params"].get("detail") for d in res["conflicts"]], c.run("check", c.path("kept/" + self.F))["exit"]

    def same(self, rows):
        """(경우, 새 쪽의 고침, 더 넘길 것, 종료 코드, 까닭의 글이나 None, 그대로 둔 예시의 check 의 종료 코드)."""
        for what, new, more, code, why, kept in rows:
            with self.subTest(what):
                got = self.lost(new, **more)
                self.assertEqual((got[0], len(got[1]), got[2]), (code, int(why is not None), kept))
                if why:
                    self.assertIn(why, got[1][0])

    def test_an_event_that_is_no_longer_received(self):
        """받은 사건에서 빠진 것은 확인하지 못한 것이고, ignored 행은 받고 아무 일도 하지 않는다는 답이라 다시 돌린다."""
        gone = "새 진술은 사건 Leave 을(를) 받지 않습니다"
        quiet = ((self.F, self.LEAVE, "  | 3 | In   | Leave | ignored |\n"),) + self.NO_GONE
        left = {"trace": "Enter(c1, hours: 3, tag: Red), Leave(c1)", "expect": "(count of Bell(c1)) equals 1"}
        self.same((("received 에서 뺌", self.UNRECEIVED, {}, 1, gone, 2),
                   ("어휘에서도 없앰", self.UNRECEIVED + ((self.V, "event Leave(car)\n", ""),), {}, 1, gone, 2),
                   ("ignored 로 바꿈, 답이 같음", quiet, {}, 0, None, 0)))
        self.assertEqual(self.lost(quiet, **left), (1, [None], 1))      # 돌려 보니 답이 다름. 까닭이 없는 충돌이다
        self.assertEqual(self.lost(self.UNRECEIVED, **left)[:2], (1, [gone + "(observes 의 received 에 없음. 받고 아무 일도 하지 않는 ignored 행과 다름)"]))
        self.assertIn("사람이 답한 이 예시를 새 진술에서는 확인하지 못합니다: 새 진술은 사건 Leave", self.message[0])
        self.assertIn("일부러 바꾼 것이어도 사람에게 다시 물어야 합니다", self.message[0])

    def test_a_trace_that_the_new_statement_cannot_read(self):
        room = ((self.V, "  room  : Num (changes)\n", ""), (self.W, "car c1: free 1, room 0,", "car c1: free 1,"))
        few = (self.V, "type Num is integer, between 0 and 9", "type Num is integer, between 0 and 2")
        self.same((("값의 이름을 바꿈, 표가 읽지 않음", ((self.V, "tag: Tag)", "mark: Tag)"),), {}, 1, "사건 Enter 에는 값 tag 이(가) 없습니다", 2),
                   ("값을 뺌", ((self.V, ", tag: Tag)", ")"),), {}, 1, "사건 Enter 에는 값 tag 이(가) 없습니다", 2),
                   ("값의 이름을 바꿈, 표가 읽음", ((self.V, "hours: Num, tag", "time: Num, tag"), (self.F, "fee: hours", "fee: time")), {}, 1, "새 표가 읽는 Enter 의 값 time", 2),
                   ("수 타입에 없는 값", (few,), {"base": ((self.W, "0, 1, 3", "0, 1"),)}, 1, "hours 은(는) 타입 Num 이고, 3 은(는) 그 타입의 값이 아닙니다", 2),
                   ("열거 타입에 없는 값", ((self.V, "one of Red, Blue", "one of Green, Blue"),), {}, 1, "tag 은(는) 타입 Tag 이고, Red 은(는) 그 타입의 값이 아닙니다", 2),
                   ("범위의 values 에만 없는 값", ((self.W, "0, 1, 3", "0, 1"),), {}, 0, None, 0),
                   ("범위에 없는 인스턴스, 이전 범위에서 확인함", ((self.W, "  car c2: free 1, room 0, gate g1\n", ""),), {}, 0, None, 2),
                   ("범위에 없는 인스턴스, 이전 범위를 읽지 못함", room + ((self.W, "  car c2: free 1, room 0, gate g1\n", ""),), {}, 1, "표의 대상 Car 의 인스턴스 c2 이(가) 없습니다", 2)))

    def test_a_step_that_the_new_statement_does_not_answer(self):
        """범위가 열지 않은 값의 걸음은 탐색도 보지 않으므로, 그 예시를 그대로 둔 새 진술의 check 도 통과한다."""
        one = {"base": self.OPEN, "trace": "Enter(c1, hours: 3, tag: Red)", "expect": "c2.state equals Out"}
        low = self.PASS.replace("any ", "hours at most 1")
        small = (self.F, self.PASS, low + "\n  | 7 | Out  | Enter | hours at least 5 | In   | nothing | Paid(fee: hours) |")
        self.same((("맞는 행이 없음", (small,), one, 1, "새 표에 1번째 걸음 Enter(c1, hours: 3, tag: Red) 에 맞는 행이 없습니다", 0),
                   ("맞는 행이 둘", ((self.F, self.PASS, small[2].replace("most 1", "most 3").replace("least 5", "least 3")),), one, 1, "맞는 행이 둘 이상입니다(#1, #7)", 0),
                   ("impossible 이라고 한 것", ((self.F, self.PASS, low.replace("most 1", "least 5") + "\n  | 7 | Out  | Enter | impossible since I1 |"),),
                    dict(one, base=((self.W, "values Num: 0, 1, 3", "values Num: 5, 6"),)), 1, "새 표의 #7 이(가) 1번째 걸음 Enter(c1, hours: 3, tag: Red) 은(는) 일어나지 않는다고 합니다", 0),
                   ("넘김", ((self.F, self.SKIP, "  | 4 | Out  | Leave | handled by Night |\n"),), {}, 0, None, 0),
                   ("깨진 가정의 if broken", ((self.F, self.SKIP, "  | 4 | Out  | Leave | impossible since A1 |\n"), (self.F, "assumes\n  none", "assumes\n" + self.SINCE)), {}, 0, None, 0)))
        got = self.lost(((self.F, "fee: hours", "fee: hours + 7"),), **dict(one, base=((self.W, "values Num: 0, 1, 3", "values Num: 0, 1"),)))
        self.assertEqual((got[0], [x[:x.index(":", 40)] for x in got[1]]), (1, ["1번째 걸음 Enter(c1, hours: 3, tag: Red) 의 값이 새 진술에서 정해지지 않습니다"]))
        # 이전 진술도 답하지 않은 걸음은 새로 잃은 답이 아니다
        self.assertEqual(self.lost((), **dict(one, base=self.OPEN + (small,))), (0, [], 0))

    def test_an_expect_that_the_new_statement_cannot_read(self):
        bell = ((self.F, "Bell() |", "nothing |"), (self.F, "Paid, Bell", "Paid"))
        either = {"expect": "either (c1.state equals In) or (c1.room equals 3)"}
        self.same((("어휘에서 없앤 사건의 횟수", bell + ((self.V, "event Bell(car)\n", ""),), {"expect": "(count of Bell(c1)) equals 0"}, 1, "어휘 Gates 에도 observes 에도 없는 사건입니다", 2),
                   ("내보내지 않게 된 사건의 횟수", bell, {"expect": "(count of Bell(c1)) equals 0"}, 0, None, 0),
                   ("없앤 상태", ((self.F, self.LEAVE, "  | 3 | In   | Leave | ignored |\n"),) + self.NO_GONE, {"expect": "c1.state is not Gone"}, 1, "expect 의 Gone 을(를) 읽지 못했습니다", 2),
                   ("셈하지 않는 자리의 없앤 필드", ((self.V, "  room  : Num (changes)\n", ""), (self.W, "car c1: free 1, room 0,", "car c1: free 1,"), (self.W, "car c2: free 1, room 0,", "car c2: free 1,")),
                    either, 1, "Car 에는 필드 room 이(가) 없습니다", 2)))

    def test_a_unit_that_only_the_old_example_calls(self):
        """새 진술이 부르지 않는 함수도 새 폴더에 있으면 읽어 돌린다. 예전에는 '어휘에 없는 정의' 라며 충돌로 적었다."""
        fee = {"expect": "Fee(hours: 3, free: c1.free) equals 2"}
        self.same((("그대로", (), fee, 0, None, 0),
                   ("없앰", (("fee.goethe", "function Fee(", "function Cost("),), fee, 1, "어휘에 없는 정의: Fee", 2)))
        self.assertEqual(self.lost((("fee.goethe", "hours - free", "hours"),), **fee), (1, [None], 1))

    def test_a_unit_tells_which_value_has_no_place(self):
        new = (("E1  call: Pick(a: 1, h: Red)\n      expect: result equals 1", "E1  call: Pick(a: 0, h: Blue)\n      expect: result equals 0"), ("equals Red: a", "equals Green: a"))
        res = two_versions(self, folder(self, "pick", "c105"), "pick.goethe", "small.world", {"pick.goethe": new, "hues.goethe": (("Red, Blue", "Green, Blue"),)})
        self.assertEqual([(d["params"]["id"], d["params"]["actual"]) for d in res["conflicts"]], [("E1", "입력이 달라 부르지 못함(h 의 값 Red 은(는) 새 타입 Hue 의 값이 아님)")])

    def test_a_decision_row_that_no_longer_matches(self):
        """결정표는 전부터 충돌이었다. 범위가 열지 않은 입력이라 새 표의 행에 틈이 있어도 예시가 말해 준다."""
        rows = "\ntable\n  | # | a | h | result |\n  | 1 | at most 1 | any | 0 |\n  | 2 | {high} | Red | 1 |\n  | 3 | {high} | Blue | 0 |\n\nalways\n  I1  result at most 1\n      requires checked\n\nexamples\n  E1  call: Cut(a: {at}, h: Red)\n      expect: result equals 1\n"
        head = "decision Cut(a: Num, h: Hue) : Num  uses Hues  grammar: 2\nunapproved\n"
        c = folder(self, "pick", "c105")
        os.mkdir(c.path("new"))
        for side, text in (("", dict(high="at least 2", at=2)), ("new/", dict(high="at least 3", at=3))):
            c.write(side + "cut.goethe", head + rows.format(**text)).write(side + "hues.goethe", read(c.path("hues.goethe"))).write(side + "small.world", read(c.path("small.world")))
            self.assertEqual(c.run("check", c.path(side + "cut.goethe"))["exit"], 0)
        res = c.run("diff", "cut.goethe", c.path("new/cut.goethe"))
        self.assertEqual((res["exit"], [d["params"]["id"] for d in res["conflicts"]]), (1, ["E1"]))
        self.assertIn("맞는 행이 0개입니다", res["conflicts"][0]["params"]["actual"])


class NamedInstanceTest(unittest.TestCase):
    """결정 485(소유자의 답). 행이 대상 엔티티의 인스턴스를 적은 사건은 그 인자가 선언의 몇째이든 그 인스턴스의 사건이다."""

    PLACES = ("event Each(lamp, hall, room)", "event Each(hall, lamp, room)", "event Each(hall, room, lamp)")
    LAMPS, LAMP, HALL = "lamps.goethe", "ring_lamp.goethe", "hall.world"
    EACH = (LAMP, "for every r in rooms: Each(room: r)", "for every x in lamps: Each(hall: x.hall, room: x.room, lamp: x)")
    COUNT = (LAMP, "(count of Ring(lamp)) at most 1", "(count of Each(lamp)) at most 2")
    ONCE = (LAMP, "(count of Each(lamp)) at most 2", "(count of Each(lamp)) at most 1")
    ASK = (LAMP, "outside\n  none\n", "outside\n  none\n\nexamples\n  E1  trace: Go(a)\n      expect: (count of Each(b)) equals 1\n")

    def copy(self, place, *edits):
        c = folder(self, "ring", "c105")
        for name, old, new in ((self.LAMPS, "event Each(room, lamp)", place), self.EACH, self.COUNT, self.ASK, *edits):
            c.edit(name, old, new)
        return c

    def alike(self, argv, *edits, impl=None):
        """세 자리의 선언에서 명령의 결과가 해시와 사본의 자리를 빼고 같은지 보고, 그 결과를 돌려준다."""
        got = []
        for place in self.PLACES:
            c = self.copy(place, *edits)
            if impl:
                c.write("own.py", impl)
            res = c.run(argv[0], self.LAMP, *argv[1:], "--world", self.HALL)
            text = re.sub(r"[0-9a-f]{12,64}", "#", json.dumps(res, ensure_ascii=False, sort_keys=True, default=str))
            got.append(re.sub(r"""[^\s"'(]*""" + re.escape(os.path.basename(c.dir)), "", text))
        self.assertEqual(got[1:], got[:1] * 2, argv)
        return res

    def test_it_is_counted_for_the_instance_it_names(self):
        for argv in (("check",), ("questions",), ("audit",)):      # expand 는 인자를 선언의 차례로 적는 글이라 견주지 않는다
            self.alike(argv)
        res = self.alike(("check",))
        self.assertEqual((res["exit"], [x["ok"] for x in res["examples"]]), (0, [True]))
        self.assertIn("emits Each(a, h, r1), Each(b, h, r2), Ring(a, r1)", json.dumps(res, ensure_ascii=False))
        res = self.alike(("check",), self.ONCE)
        self.assertEqual([d["params"].get("trace_text") or d["trace"] for d in res["errors"] or res["diagnostics"] if d["code"] == "invariant-broken"],
                         [[["Go", "a"], ["Go", "b"]]])

    def test_the_rest_follows_the_same_instance(self):
        after = (self.LAMP, "Fix: only after Go,", "Fix: only after Each,")
        res = self.alike(("check",), after, (self.LAMP, "| 3 | Dim, Bright | Fix | ignored |", "| 3 | Dim | Fix | any | Dim | nothing | nothing |\n  | 4 | Bright | Fix | ignored |"))
        self.assertEqual(res["exit"], 0)        # 켜지지 않은 등 b 에도 Each(b) 뒤에 Fix 가 온다. 3행이 공허하지 않다
        res = self.alike(("check",), (self.LAMP, "within\n  none", "within\n  L1  within 2 hours of Each(lamp): lamp.state equals Bright\n      requires checked, monitored"))
        self.assertEqual([(d["params"]["event"], d["params"]["order"]) for d in res["diagnostics"] if d["code"] == "within"], [("Each", "b")])

    def test_an_instance_given_by_a_reference_field(self):
        """참조 필드의 값은 그 인스턴스의 이름이다(결정 262). 예전에는 첫째 인자여도 행의 대상의 사건으로 세고 대상을 다른 인자처럼 덧붙였다."""
        twins = ((self.LAMPS, "  hall  : Hall\n", "  hall  : Hall\n  twin  : Lamp\n"), (self.HALL, "lamp a: hall h", "lamp a: twin b, hall h"), (self.HALL, "lamp b: hall h", "lamp b: twin a, hall h"))
        for given in ("lamp.twin", "lamp of lamp.twin"):
            with self.subTest(given):
                res = self.alike(("check",), *twins, (self.LAMP, self.EACH[2], f"Each(hall: lamp.hall, room: lamp.room, lamp: {given})"))
                self.assertEqual([x["ok"] for x in res["examples"]], [True])
                self.assertIn("emits Each(b, h, r1), Ring(a, r1)", json.dumps(res, ensure_ascii=False))

    def test_the_class_puts_it_right_after_the_name(self):
        own = read(os.path.join(HERE, "fixtures", "c105", "ring", "ring_service.py")).replace(
            '("Each", lamp_id, room) for room in self.rooms', '("Each", i, x["hall"], x["room"]) for i, x in self.lamps.items()')
        few = ("test", "--impl", "own.py", "--walks", "20", "--length", "10")
        self.assertEqual(self.alike(few, impl=own)["exit"], 0)
        self.assertEqual(self.alike(few, impl=own.replace('("Each", i,', '("Each", lamp_id,'))["exit"], 1)

    def test_diff_over_the_places(self):
        """대상의 자리를 옮긴 것은 차이도 참고도 아니고, 대상이 아닌 둘의 차례는 대상이 어디에 있든 참고 한 줄이다."""
        row = ("| 2 | Bright      | Go  | ignored |", "| 2 | Bright      | Go  | any | Bright | nothing | Ring(room: lamp.room) |")
        for old in self.PLACES:
            for new, codes in (*((p, ["vocabulary-changed"]) for p in self.PLACES if p != old), ("event Each(room, lamp, hall)", ["vocabulary-changed", "sent-order-changed"])):
                with self.subTest(old=old, new=new):
                    res = two_versions(self, self.copy(old), self.LAMP, self.HALL, {self.LAMPS: ((old, new),)})
                    self.assertEqual((res["behaviour"], [d["code"] for d in res["guarantees"]], res["exit"]), ([], codes, 0))
                    res = two_versions(self, self.copy(old), self.LAMP, self.HALL, {self.LAMPS: ((old, new),), self.LAMP: (row,)})
                    self.assertEqual([(x["trace"], x["after"]) for x in res["behaviour"]], [([["Go", "a"], ["Go", "a"]], "a: Bright → Bright, emits Ring(a, r1)  (lifecycle #2)")])

    def test_a_log_after_an_event_the_feature_does_not_receive(self):
        """받지 않는 사건 뒤의 출력은 대상이 첫째 인자가 아니어도 읽는다(결정 468). 빠졌다고 알린 것이 적은 등의 것과 이어진다."""
        rows = [("in", "Go", {"lamp": "a"}), ("in", "Other", {"lamp": "a"}), ("out", "Each", {"hall": "h", "room": "r2", "lamp": "b"})]
        text = "".join(json.dumps({"v": 2, "seq": i, "t": i, "dir": way, "event": event, "args": args}) + "\n" for i, (way, event, args) in enumerate(rows))
        for place in self.PLACES:
            c = self.copy(place)
            c.write("x.jsonl", text)
            res = c.run("monitor", self.LAMP, c.path("x.jsonl"), "--world", self.HALL)
            with self.subTest(place):
                self.assertEqual((res["exit"], [d["params"]["event"] for d in res["diagnostics"] if d["code"] == EXTRA]), (1, ["Each(b, h, r2)"]))


class GuideTest(unittest.TestCase):
    def test_the_guides_say_it(self):
        for name, words in (("guide-ai.md", "그 기한이 끝나는 시각까지 진술이 요구한 대로 나온 출력만 센다(결정 481)"),
                            ("language/06-conditions.md", "그 기한이 끝나는 시각까지 진술이 요구한 대로 나온 출력만 셉니다(결정 481, 8장 4절)"),
                            ("language/08-deadlines.md", "그 시각까지 진술이 요구한 대로 나온 것만 셉니다(결정 481)"),
                            ("language/08-deadlines.md", "조건을 상태로만 적으면 늦은 출력은 보지 못합니다"),
                            ("language/appendix-f-laws.md", "`if broken`은 사건의 이름만 적으므로"),
                            ("language/appendix-f-laws.md", "Python 클래스가 돌려주는 꼴은 12장 4절에 있습니다"),
                            ("language/09-assumptions.md", "운영 로그에는 그 타입의 어느 값이 실려도 됩니다(부록 바의 19)"),
                            ("language/12-evidence.md", "값만 앞에 온 것은 견줍니다"),
                            ("cheatsheet.md", "그 인자가 엔티티 인자 가운데 첫째여야 합니다(결정 482)"),
                            ("cheatsheet.md", "그 사건이 싣는 값은 진술이 정하지 않고, 운영 로그와 어댑터의 답에서는 그 타입의 어느 값이어도 됩니다"),
                            ("language/12-evidence.md", "표의 어느 행도 사건의 값을 읽거나 싣지 않는 기능과, 대상이 선언의 첫 엔티티 인자가 아닌 경보에서는"),
                            ("language/12-evidence.md", "대상은 어휘의 선언에서 몇째 인자이든 이렇게 둘째 자리에 한 번만 둡니다"),
                            ("language/02-vocabulary.md", "그 줄의 품목을 이름으로 가진 선반"),
                            ("language/03-world.md", "이름과 `item`이 엇갈리게 적어도 `rice` 줄은 이 선반을 읽습니다"),
                            ("language/14-mistakes.md", "| `… 의 한계 … 밖입니다` |"),
                            ("guide-ai.md", "이름으로 견주므로 적은 차례만 바꾼 것은 차이가 아니다"),
                            ("guide-ai.md", "일부러 바꾼 것이어도 그 예시는 까닭과 함께 충돌이다. `ignored`로 받는 사건은 다시 돌린다(결정 484)"),
                            ("guide-human.md", "일부러 바꾼 것이어도 나오고, 그 답이 틀렸다는 뜻이 아니라 더는 확인되지 않는다는 뜻입니다"),
                            ("guide-ai.md", "그 인자가 선언의 몇째이든 그 인스턴스의 사건이다"),
                            ("guide-ai.md", "둘째 자리는 그 사건의 인스턴스이고, 선언에서 대상이 몇째 인자이든 같다"),
                            ("language/05-lifecycle.md", "다른 꾸러미를 적은 사건은 그 꾸러미의 것입니다"),
                            ("language/appendix-f-laws.md", "다른 인스턴스를 적은 사건은 그 인스턴스의 것입니다"),
                            ("language/12-evidence.md", "행이 다른 꾸러미를 적어 내보낸 사건이면 둘째 자리는 그 꾸러미입니다"),
                            ("language/13-changes.md", "그런 예시는 일부러 바꾼 것이어도 까닭과 함께 충돌로 나옵니다(결정 484)"),
                            ("language/13-changes.md", "적은 차례만 바꾼 것은 동작의 차이가 아닙니다"),
                            ("language/15-functions.md", "머리가 예·아니오 입력이나 예·아니오를 내는 부름이면 `equals yes`, `equals no`로 적어도 됩니다"),
                            ("language/15-functions.md", "결정표의 머리에는 부름만 두고 칸에서 `yes`와 `no`로 갈라도 됩니다")):
            self.assertIn(words, read(os.path.join(DOCS, name)), name)

    def test_the_mistakes_table_has_no_message_of_the_old_form(self):
        """뺄셈 결과가 음수라는 글은 grammar: 1 에서만 나온다(46-4. AI 안내서 8절의 표는 47바퀴)."""
        for name in (os.path.join("language", "14-mistakes.md"), "guide-ai.md"):
            self.assertNotIn("뺄셈 결과가 음수", read(os.path.join(DOCS, name)), name)

    def test_the_cells_under_a_yes_or_no_head(self):
        """15장 9절의 결정표의 칸(48-2). 머리가 조건일 때만 yes, no, any 뿐이다."""
        c = Copy(self, ())
        c.write("v.goethe", "vocabulary V  grammar: 2\n\ntype N is integer, between 0 and 9 inclusive\n\ntype K is one of A, B\n")
        c.write("big.goethe", "function Big(n: N) : yes or no  uses V  grammar: 2\nunapproved\n\nrequires\n  none\n\ngives\n  n at least 5\n\nalways\n  none\n")
        c.write("s.world", "world s\n  values N: 0, 4, 5, 9\n")
        for head, inputs, want in (("soft", "soft: yes or no", 0), ("Big(n: n)", "n: N", 0), ("n at least 5", "n: N", 2), ("soft equals yes", "soft: yes or no", 2),
                                   ("Big(n: n) equals yes", "n: N", 2)):
            for yes, no, code in (("yes", "no", 0), ("equals yes", "equals no", want)):
                with self.subTest(head=head, cell=yes):
                    c.write("p.goethe", f"decision P({inputs}, kind: K) : K  uses V  grammar: 2\nunapproved\n\ntable\n  | # | {head} | kind | result |\n"
                            f"  | 1 | {yes} | any | A |\n  | 2 | {no} | A | A |\n  | 3 | {no} | B | B |\n\nalways\n  none\n")
                    self.assertEqual(c.run("check", "p.goethe", "--world", "s.world")["exit"], code)

    def test_the_shelf_is_found_by_its_name(self):
        """이름과 item 을 엇갈리게 적은 범위에서 rice 의 줄은 이름이 rice 인 선반을 늘린다(46-2)."""
        c = Copy(self, ("share_basket.goethe", "pantry.goethe"), os.path.join(DOCS, "language", "examples", "ch10"))
        c.write("small.world", "world crossed\n  shelf rice: item beans, on_hand 2\n  shelf beans: item rice, on_hand 2\n  basket b1: rice x 1\n")
        for who, n, want in (("rice", 1, False), ("rice", 0, True), ("beans", 1, True)):
            with self.subTest(item=who, n=n):
                c.write("x.goethe", read(c.path("share_basket.goethe")) + "\nexamples\n  E1  trace: Submit(b1)\n"
                        f"      expect: for every shelf in shelfs: whenever shelf.item equals {who}: shelf.set_aside equals {n}\n")
                self.assertEqual("example-conflict" not in [d["code"] for d in c.check("x.goethe")["diagnostics"]], want)


if __name__ == "__main__":
    unittest.main()
