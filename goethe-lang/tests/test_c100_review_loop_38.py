# -*- coding: utf-8 -*-
"""C-100 의 시험: 평가 반복 38바퀴의 발견.

38-2: 탐색이 한 번도 견주지 않은 불변식이 실제 횟수로 깨지면, check 는 "탐색에서는 성립했지만"이라고 하지 않고 견주지 않았다고 한다.
고정 자료는 fixtures/c100/porch 다. 여닫이 하나를 두드리고(Rap) 들어 올린다(Lift). 탐색은 두드린 횟수를 3에서 멈춰 센다.
38-1 의 답(결정 474): opaque 가정의 if broken 의 경보는, 진술이 따로 요구한 것보다 더 나와도 monitor 가 위반으로 적지 않고 견주지 않은 출력으로 센다.
고정 자료는 fixtures/c100/belfry 다. GuardBell 은 opaque 가정 하나, KeepBell 은 같은 경보를 고정된 꼴의 가정, opaque 가정 둘, 표의 행이 함께 적은 것이다.

  cd goethe-lang
  python3 -m unittest tests.test_c100_review_loop_38
"""
import json
import os
import shutil
import unittest

from tests.test_c42_review_fixes import codes, read
from tests.test_c94_review_loop_32 import folder
from tests.test_c97_review_loop_35 import BROKEN, MISSING, STOP, TOLD, UNEXPECTED, WRONG, log
from goethe_lang import cli

HERE = os.path.dirname(os.path.abspath(__file__))
FOUR = "whenever (count of Rap(hatch)) at least 4: "
HELD, NEVER = "탐색에서는 성립했지만", "탐색에서는 견주지 않았고"
NONE = "이 범위에서는 whenever 의 조건이 참인 때가 없었습니다"


class UncomparedInvariantTest(unittest.TestCase):
    def notes(self, *invariants):
        """불변식마다 (실제 횟수로 깨진다는 주의의 꼴과 말과 시나리오의 길이, 견주지 않았다는 주의가 있는가, checked 를 남겼는가)."""
        c = folder(self, "porch", "c100")
        text = read(c.path("hear_raps.goethe"))
        head, rest = text.split("always\n", 1)
        body = "".join(f"  I{n}  for every hatch in hatchs: {inv}\n      requires checked\n" for n, inv in enumerate(invariants, 1))
        c.write("hear_raps.goethe", head + "always\n" + body + "\nwithin" + rest.split("\nwithin", 1)[1])
        res = c.run("check", "hear_raps.goethe", "--world", "porch.world")
        self.assertEqual(res["exit"], 0, res)
        out = {f"I{n}": [None, False, f"I{n}" in res["evidence"]["statements"]] for n in range(1, len(invariants) + 1)}
        for d in res["diagnostics"]:
            if d["code"] == "saturated" and d["params"].get("form", "").startswith("invariant"):
                said = [w for w in (HELD, NEVER) if w in d["message"]]
                out[d["params"]["id"]][0] = (d["params"]["form"], *said, len(d["trace"]))
            elif d["code"] == "statement-uncompared":
                self.assertIn(NONE, d["message"])
                out[d["location"]["statement"]][1] = True
        return [tuple(out[k]) for k in sorted(out)]

    def test_an_invariant_that_the_exploration_never_compared(self):
        self.assertEqual(self.notes(FOUR + "hatch.open equals 1"), [(("invariant-uncompared", NEVER, 4), True, False)])

    def test_the_others_are_told_as_before(self):
        """견준 불변식은 전처럼 성립했다고 하고, 실제 횟수로도 깨지지 않는 것은 이 주의가 없다."""
        self.assertEqual(self.notes("(count of Rap(hatch)) less than 5", FOUR + "hatch.open at most 1",
                                    "whenever (count of Rap(hatch)) at least 3: (count of Rap(hatch)) less than 5", "hatch.open at most 1"),
                         [(("invariant", HELD, 5), False, True), (None, True, False), (("invariant", HELD, 5), False, True), (None, False, True)])

    def test_each_invariant_by_itself(self):
        """한 기능에 둘이 함께 있어도 저마다의 말이다."""
        self.assertEqual(self.notes("(count of Rap(hatch)) less than 5", FOUR + "hatch.open equals 1"),
                         [(("invariant", HELD, 5), False, True), (("invariant-uncompared", NEVER, 4), True, False)])

    def test_the_guide_quotes_the_words(self):
        said = read(os.path.join(HERE, "..", "docs", "guide-human.md"))
        self.assertIn(HELD, said)
        self.assertIn('"성립했지만" 대신 "견주지 않았고"', said)


PRESS, DING, ALARM, KICK, RESET, WAVE, SIREN = ("in Press bell=a", "out Ding bell=a", "out Alarm bell=a", "in Kick bell=a", "in Reset bell=a", "in Wave bell=a", "out Siren bell=a")
RUNG, TWICE = [PRESS, DING], [PRESS, DING, RESET, RESET]        # TWICE 의 끝의 Reset 은 A1 을 깨므로 Alarm 하나를 요구한다
OPAQUE = "\n      if broken: emit Alarm\n      requires assumed"
# 기능의 이름 → (파일, 고칠 것들)
BELLS = {
    "guard": ("guard_bell.goethe", ()), "unlisted": ("guard_bell.goethe", ((" Ding, Alarm", " Ding"),)),
    "silent": ("guard_bell.goethe", ((OPAQUE, "\n      requires assumed"), (" Ding, Alarm", " Ding"))),
    "keep": ("keep_bell.goethe", ()),
    "fixed": ("keep_bell.goethe", ((OPAQUE, "\n      requires assumed"), ("\n      if broken: emit Alarm, emit Siren", ""), (", Siren", ""))),
    "after": ("keep_bell.goethe", (("  A2  opaque", "  A4  Kick: only after Alarm, at most 9 in total\n      if broken: drop\n      requires monitored\n  A2  opaque"),)),
}
# (경우, 기능, 로그, 고치기 전의 종료 코드, 종료 코드, 발견, 견주지 않은 경보의 수와 가정). 고치기 전의 것은 fa5e72fe 의 검사기로 본 것이고, 시험은 뒤의 셋을 본다
A, B = ["A1"], ["A2", "A3"]
ROWS = (
    ("경보가 늦게", "guard", RUNG + ["+5 " + ALARM], 1, 0, [], (1, A)), ("emitted 에 빠뜨린 경보", "unlisted", RUNG + [ALARM], 1, 0, [], (1, A)),
    ("첫 받은 사건 앞", "guard", [ALARM] + RUNG, 1, 0, [], (1, A)), ("받는 사건과 제 출력 사이", "guard", [PRESS, ALARM, DING], 1, 0, [], (1, A)),
    ("ignored 칸 뒤에 둘", "guard", RUNG + [PRESS, ALARM, ALARM], 1, 0, [], (2, A)), ("다른 인스턴스의 경보", "guard", RUNG + ["out Alarm bell=b"], 1, 0, [], (1, A)),
    ("경보는 나왔으나 요구한 출력이 빠짐", "guard", [PRESS, ALARM], 1, 1, [MISSING], (1, A)), ("다른 emitted 사건이 더 나옴", "guard", RUNG + [DING], 1, 1, [UNEXPECTED], None),
    ("경보가 없음", "guard", RUNG, 0, 0, [], None), ("선언과 다른 꼴", "guard", RUNG + ["out Alarm who=a"], 2, 2, [STOP], None),
    ("if broken 이 없는 opaque", "silent", RUNG + [ALARM], 0, 0, [], None),
    ("고정된 꼴의 가정이 요구한 것이 나옴", "keep", TWICE + [ALARM], 1, 1, [BROKEN], None), ("그것이 빠짐", "keep", TWICE, 1, 1, [BROKEN, MISSING], None),
    ("하나 더 나옴", "keep", TWICE + [ALARM, ALARM], 1, 1, [BROKEN], (1, B)), ("늦게 나옴", "keep", TWICE + [PRESS, DING, ALARM], 1, 1, [BROKEN, MISSING], (1, B)),
    ("행이 요구한 것이 나옴", "keep", [KICK, ALARM], 0, 0, [], None), ("행이 요구한 것이 빠짐", "keep", [KICK], 1, 1, [MISSING], None),
    ("행이 요구한 것보다 하나 더", "keep", [KICK, ALARM, ALARM], 1, 0, [], (1, B)), ("행이 요구한 것이 다른 인스턴스에 나옴", "keep", [KICK, "out Alarm bell=b"], 1, 1, [MISSING], (1, B)),
    ("opaque 의 if broken 이 없으면 더 나온 것", "fixed", [KICK, ALARM, ALARM], 1, 1, [UNEXPECTED], None), ("그때 늦게 나온 것", "fixed", TWICE + [PRESS, DING, ALARM], 1, 1, [BROKEN] + WRONG, None),
    ("넘긴 칸 뒤", "keep", RUNG + [KICK, ALARM], 0, 0, [], (1, B)), ("받지 않는 사건 뒤", "keep", RUNG + [WAVE, ALARM], 0, 0, [], (1, B)),
    ("받지 않는 사건 뒤에 늦게", "keep", [KICK, WAVE, ALARM], 1, 1, [MISSING], (1, B)),
    ("only after 가 가리키는 경보", "after", [ALARM, KICK, ALARM], 1, 0, [], (1, B)), ("그 경보가 없음", "after", [KICK], 1, 1, [BROKEN], None),
    ("어휘에 없는 이름", "keep", RUNG + [SIREN], 1, 0, [], (1, ["A3"])), ("그 이름의 다른 꼴", "keep", RUNG + ["out Siren who=me"], 1, 0, [], (1, ["A3"])),
)


class OpaqueAlarmTest(unittest.TestCase):
    """38-1 의 답(결정 474)."""

    def start(self, name):
        self.feature, edits = BELLS[name]
        self.c = folder(self, "belfry", "c100")
        for old, new in edits:
            self.c.edit(self.feature, old, new)

    def run_log(self, items, *more):
        return self.c.write("x.jsonl", log(items)).run("monitor", self.feature, self.c.path("x.jsonl"), "--world", "small.world", *more)

    def on(self, command, *more):
        return self.c.run(command, self.feature, "--world", "small.world", *more)

    def test_the_table(self):
        for title, name, items, _, exit, found, extra in ROWS:
            with self.subTest(title):
                self.start(name)
                res = self.run_log(items)
                self.assertEqual((res["exit"], sorted(x for x in codes(res) if x in TOLD + (STOP,))), (exit, sorted(found)), res["errors"])
                self.assertEqual([(x["outputs"], x["statements"]) for x in res.get("skipped", ()) if x["kind"] == "opaque"], [extra] if extra else [])

    def test_the_other_lines_do_not_count_it(self):
        """넘긴 칸과 받지 않는 사건의 줄에는 세지 않는다. 받지 않는 사건 뒤에 그것만 나왔으면 그 줄이 없다."""
        self.start("keep")
        self.assertEqual(self.run_log(RUNG + [KICK, ALARM, DING, WAVE, SIREN])["skipped"],
                         [{"kind": "handled", "steps": 1, "outputs": 1}, {"kind": "opaque", "outputs": 2, "statements": B}])

    def test_the_words(self):
        line = "  견주지 않음: opaque 가정({})이 깨졌는지는 기계가 알 수 없으므로, 그 if broken 의 경보는 진술이 따로 요구한 만큼만 견줍니다(견주지 않은 출력 {}개)\n"
        self.start("keep")
        self.assertIn(line.format("A2, A3", 2), cli.render(self.run_log(RUNG + [RESET, ALARM, SIREN])))
        self.assertNotIn("opaque 가정(", cli.render(self.run_log([KICK, ALARM])))

    def test_the_name_outside_the_vocabulary_is_in_the_statement(self):
        """어휘에 없어도 진술이 적은 이름이라, 진술에도 어휘에도 없다는 주의(log-unknown-event)를 내지 않는다."""
        self.start("keep")
        self.assertNotIn("log-unknown-event", codes(self.run_log(RUNG + [SIREN])))

    def test_a_demanded_alarm_that_cannot_be_read_still_stops(self):
        """첫 엔티티 인자가 대상이 아닌 출력을 행이 요구한 걸음이다. 견주지 못하므로 빠졌다고 하지 않고 전처럼 멈춘다. 요구하지 않은 걸음에서는 센다."""
        self.start("guard")
        self.c.edit("belfry.goethe", "entity Bell\n", "entity Rope\n  worn : yes or no\n\nentity Bell\n  rope : Rope\n")
        self.c.edit("belfry.goethe", "event Alarm(bell)", "event Alarm(rope, bell)")
        self.c.write("small.world", "world small\n  rope r: worn no\n  bell a: rope r\n  bell b: rope r\n")
        out = "out Alarm rope=r bell=a"
        self.assertEqual([self.run_log(items)["exit"] for items in (RUNG + [out], [out] + RUNG)], [0, 0])
        self.c.edit(self.feature, "| Ding() |", "| Ding(), Alarm(rope: bell.rope) |")
        self.assertEqual(self.on("check")["exit"], 0)
        res = self.run_log(RUNG + [out])
        self.assertEqual((res["exit"], res["errors"][0]["params"]["why"], res["errors"][0]["location"]["line"]), (2, "out-params", 3))
        self.assertEqual(self.run_log([out] + RUNG)["skipped"], [{"kind": "opaque", "outputs": 1, "statements": A}])

    def test_the_audit_judges_the_log_again(self):
        """고치기 전에 위반으로 남은 로그도 다시 대조하면 위반이 아니다. 요구한 출력이 빠진 로그는 전처럼 무효다."""
        self.start("keep")
        self.assertEqual(self.on("check")["exit"], 0)
        good = [PRESS, DING, RESET, ALARM]
        self.assertEqual(self.run_log(good)["evidence"]["statements"], ["A1"])
        self.assertEqual(self.on("audit")["voids"], [])
        for items, void in ((good + [SIREN], False), (good[:1] + good[2:], True)):
            with self.subTest(items=items):
                self.c.write("x.jsonl", log(items))
                self.assertEqual("monitored-violated" in codes(self.on("audit")), void)

    def test_the_other_commands_are_as_before(self):
        """test 는 이 경보를 전처럼 진술에 없는 출력으로 보아 실패한다. opaque 가정의 증거는 전처럼 assumed 다."""
        self.start("guard")
        res = self.on("test", "--impl", "bell_impl.py", "--walks", "20")
        self.assertEqual((res["exit"], res["mismatch"] is not None), (1, True))
        self.c.edit("bell_impl.py", "ALARM = True", "ALARM = False")
        self.assertEqual(self.on("test", "--impl", "bell_impl.py", "--walks", "20")["exit"], 0)
        self.assertEqual(self.on("check")["exit"], 0)
        self.assertEqual([(r["statement"], r["status"]) for r in self.on("audit")["rows"]], [("lifecycle", "met"), ("A1", "trusted")])

    def test_the_example_of_the_language_guide(self):
        c = folder(self, "ch12", os.path.join("..", "..", "docs", "language", "examples"))
        with open(c.path("log_ok.jsonl"), encoding="utf-8") as fh:
            lines = [json.loads(x) for x in fh]
        lines.append(dict(lines[-1], seq=lines[-1]["seq"] + 1, event="Alarm", args={"basket": "b2"}, dir="out"))
        c.write("log_ok.jsonl", "".join(json.dumps(x) + "\n" for x in lines))
        res = c.run("monitor", "share_basket.goethe", c.path("log_ok.jsonl"))
        self.assertEqual((res["exit"], res["skipped"]), (0, [{"kind": "opaque", "outputs": 1, "statements": ["A2"]}]))


if __name__ == "__main__":
    unittest.main()
