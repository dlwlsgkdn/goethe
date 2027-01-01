# -*- coding: utf-8 -*-
"""C-94 의 시험: 평가 반복 32바퀴의 오류 둘.

1. monitor 가 handled by 로 넘긴 칸 뒤의 출력을 '진술에 없는 출력'이라고 하지 않고 견주지 않은 것으로 세는 것(결정 461). 경보는 전처럼 견준다.
2. audit 이 탐색이 한 번도 셈하지 않은 근거를 '탐색으로 확인'이라고 적지 않는 것(결정 462).

  cd goethe-lang
  python3 -m unittest tests.test_c94_review_loop_32
"""
import json
import os
import shutil
import unittest

from tests.test_c42_review_fixes import Copy, codes, read      # 이 줄이 prototype/ 을 찾는 길에 넣는다
from goethe_lang import cli

HERE = os.path.dirname(os.path.abspath(__file__))
FIXTURES = os.path.join(HERE, "fixtures")
PROTOTYPE = os.path.join(HERE, "..", "prototype")
UNEXPECTED, MISSING, BROKEN = "unexpected-output", "missing-output", "assumption-broken"
GO = "in:MainsBack out:SwitchBack "         # Running 에서 Cooling 으로 간다. 그다음의 MainsLost 와 Storm 은 넘긴 칸(5행)에 닿는다


def folder(test, name, src="c94"):
    """고정 자료의 폴더를 베낀다. 거기서 손으로 명령을 돌리면 남는 장부(git 이 무시함)는 빼고 베낀다. 남아 있으면 감사를 보는 시험이 그것을 읽는다."""
    c = Copy(test)
    shutil.copytree(os.path.join(FIXTURES, src, name), c.dir, dirs_exist_ok=True, ignore=shutil.ignore_patterns(".goethe-evidence.json"))
    return c


def log(text, key="outage", one="o1"):
    """'in:사건 out:사건@인스턴스 …' 를 1초 간격의 2판의 로그로 쓴다."""
    lines = []
    for i, item in enumerate(text.split()):
        way, _, name = item.partition(":")
        event, _, other = name.partition("@")
        lines.append(json.dumps({"v": 2, "seq": i, "t": i + 1, "dir": way, "event": event, "args": {key: other or one}}))
    return "\n".join(lines) + "\n"


class HandedOutputTest(unittest.TestCase):
    """오류 1(결정 461). 가정 A1 은 Cooled 에(drop), A2 는 Storm 에(drop 없이 emit Alarm) 걸려 있다."""

    def told(self, text, feature="run_outage.goethe", where="outage", **subject):
        c = folder(self, where).write("x.jsonl", log(text, **subject))
        res = c.run("monitor", feature, c.path("x.jsonl"))
        return res["exit"], codes(res), res.get("skipped"), res

    def test_outputs_after_a_handed_step_are_not_compared(self):
        for text, outputs in (("in:MainsLost", 0), ("in:MainsLost out:SwitchOver", 1), ("in:MainsLost out:SwitchOver out:SwitchOver out:StopEngine", 3),
                              ("in:MainsLost out:SwitchOver@o2", 1), ("in:MainsLost out:Alarm", 1)):
            with self.subTest(text=text):
                got = self.told(GO + text)
                self.assertEqual(got[:3], (0, [], [{"kind": "handled", "steps": 1, "outputs": outputs}]))
        for text in ("in:MainsLost out:Restart", "in:MainsLost out:Cooled"):      # emitted 에 없는 것은 C-99 부터 따로 센다(결정 473)
            with self.subTest(text=text):
                self.assertEqual(self.told(GO + text)[:3], (0, [], [{"kind": "handled", "steps": 1, "outputs": 0}, {"kind": "unemitted", "outputs": 1}]))

    def test_the_alert_of_a_handed_step_is_still_compared(self):
        """Storm 두 번: 둘 다 넘긴 칸에 닿고, 둘째가 at most 1 을 깨 Alarm 을 내야 한다."""
        for text, more, outputs in (("out:Alarm", [], 0), ("", [MISSING], 0), ("out:SwitchOver out:Alarm", [], 1), ("out:Alarm out:SwitchOver", [], 1),
                                    ("out:SwitchOver", [MISSING], 1), ("out:Alarm out:Alarm", [], 1), ("out:Alarm@o2", [MISSING], 1)):
            with self.subTest(text=text):
                got = self.told(GO + "in:Storm in:Storm " + text)
                self.assertEqual(got[:3], (1, [BROKEN] + more, [{"kind": "handled", "steps": 2, "outputs": outputs, "alerts_compared": 1}]))

    def test_other_outputs_are_judged_as_before(self):
        one = [{"kind": "handled", "steps": 1, "outputs": 0}]
        for text, found, skipped in (
                (GO + "out:SwitchOver", [UNEXPECTED], None),                                            # 넘기지 않은 칸 뒤
                ("out:SwitchOver " + GO, [UNEXPECTED], None),                                           # 첫 받은 사건 앞
                (GO + "in:MainsLost in:MainsBack out:SwitchOver", [UNEXPECTED], one),                   # 넘긴 칸 다음의 무시하는 칸 뒤
                (GO + "in:MainsLost in:MainsLost@o2 out:SwitchOver@o2 out:SwitchOver", [UNEXPECTED], one),  # 다른 인스턴스의 걸음 뒤
                (GO + "in:MainsLost in:Cooled", [MISSING], one),
                ("in:MainsBack in:MainsLost out:SwitchBack", [MISSING], [dict(one[0], outputs=1)])):    # 앞 걸음의 늦은 출력
            with self.subTest(text=text):
                got = self.told(text)
                self.assertEqual(got[:3], (1, found, skipped))
        # 이 기능이 받지 않는 사건 뒤의 출력은 C-96 부터 견주지 않고 따로 센다(결정 467. 예전에는 1, UNEXPECTED 였다)
        got = self.told(GO + "in:MainsLost in:StopEngine out:SwitchOver")
        self.assertEqual(got[:3], (0, [], one + [{"kind": "unreceived", "steps": 1, "outputs": 1}]))

    def test_the_form_of_an_uncompared_line_is_still_read(self):
        """견주지 않는 출력도 로그의 줄이라, 읽지 못하는 줄은 넘긴 칸 뒤에서도 전처럼 오류(종료 코드 2)다."""
        for old, new in (('"args": {"outage": "o1"}', '"args": {"outage": 3}'), ('"seq": 3', '"seq": 1'), ('"dir": "out"', '"dir": "up"'),
                         ('"args": {"outage": "o1"}', '"args": {}')):
            with self.subTest(new=new):
                lines = log(GO + "in:MainsLost out:SwitchOver").split("\n")
                self.assertIn(old, lines[3])
                lines[3] = lines[3].replace(old, new)
                c = folder(self, "outage").write("x.jsonl", "\n".join(lines))
                res = c.run("monitor", "run_outage.goethe", c.path("x.jsonl"))
                self.assertEqual((res["exit"], codes(res)), (2, ["log-syntax"]))

    def test_a_step_dropped_by_a_broken_assumption_is_not_handed(self):
        got = self.told("in:Press out:Light in:Mute out:Light in:Mute out:Light", "hand_all.goethe", "horn", key="horn", one="h1")
        # Light 는 이 기능의 emitted 에 없어 자리와 상관없이 다른 기능의 것이다(C-99, 결정 473. 예전에는 마지막 것이 UNEXPECTED 였다)
        self.assertEqual(got[:3], (1, [BROKEN], [{"kind": "handled", "steps": 2, "outputs": 0}, {"kind": "unemitted", "outputs": 3}]))

    def test_the_words(self):
        other = "  견주지 않음: 이 기능의 emitted 에 없는 사건은 다른 기능의 출력으로 봅니다(견주지 않은 출력 {}개)\n"
        line = "  견주지 않음: handled by 칸에 닿은 걸음은 이 진술이 구현의 동작을 정하지 않습니다(걸음 {}개, 견주지 않은 출력 {}개)\n"
        only = "다만 그 걸음이 깬 가정이나 타이머의 if broken 의 경보는 내야 하므로, 그 경보만 견주었습니다(1개)"
        for text, feature, where, key, said, unsaid in (
                (GO + "in:MainsLost out:SwitchOver in:Cooled out:StopEngine", "run_outage.goethe", "outage", {},
                 [line.format(1, 1), "위반 없음. 견준 걸음의 동작이 진술과 일치하고, 이 로그가 시험한 가정과"], ["다만 그 걸음이"]),
                (GO + "in:Cooled out:StopEngine", "run_outage.goethe", "outage", {}, ["위반 없음. 동작이 진술과 일치하고, "], ["견주지 않음"]),
                ("in:Press in:Mute out:Light", "hand_all.goethe", "horn", {"key": "horn", "one": "h1"},
                 [line.format(2, 0), other.format(1), "위반 없음. 동작을 견준 걸음은 없고, 가정과 기한이 지켜졌습니다."], ["일치하고"]),
                (GO + "in:Storm in:Storm out:SwitchOver", "run_outage.goethe", "outage", {},
                 [line.format(2, 1), only, "진술이 요구한 출력이 없습니다: Alarm(o1)"], ["진술에 없는 출력"])):
            with self.subTest(text=text):
                shown = cli.render(self.told(text, feature, where, **key)[3])
                for s in said:
                    self.assertIn(s, shown)
                for s in unsaid:
                    self.assertNotIn(s, shown)

    def test_the_reactions_table(self):
        for text, found, own, others in (("in:Press out:Hoot in:Mute out:Light", [], 0, 1), ("in:Mute out:Light in:Press", [MISSING], 0, 1),
                                         ("in:Mute out:Hoot in:Press out:Hoot", [], 1, 0), ("in:Mute in:Press out:Hoot out:Hoot", [UNEXPECTED], 0, 0),
                                         ("in:Mute out:Light in:Press out:Light", [MISSING], 0, 2)):     # C-99 전에는 둘째 Light 가 UNEXPECTED 였다(결정 473)
            with self.subTest(text=text):
                got = self.told(text, "sound_horn.goethe", "horn", key="horn", one="h1")
                self.assertEqual(got[:3], (int(bool(found)), found, [{"kind": "handled", "steps": 1, "outputs": own}] + [{"kind": "unemitted", "outputs": others}] * bool(others)))

    def test_the_output_is_counted_only_for_only_after(self):
        """견주지 않은 출력은 count of 에 세지 않는다. only after 에는 C-95 부터 센다(결정 463. 예전에는 BROKEN, UNEXPECTED 였다)."""
        text = GO + "in:MainsLost out:SwitchOver in:Cooled out:StopEngine"
        self.assertEqual(self.told(text, "after_over.goethe")[1], [])
        self.assertEqual(self.told(text, "count_over.goethe")[1], [])
        self.assertEqual(self.told(text.replace(" out:StopEngine", ""), "count_over.goethe")[1], [MISSING])

    def test_a_refund_after_a_paid_cancel(self):
        """저장소의 place_order: 결제된 주문의 Cancel 은 RefundOrder 에 넘긴다."""
        c = Copy(self, ("commerce.goethe", "place_order.goethe", "small.world"))
        lines = read(os.path.join(PROTOTYPE, "log_ok.jsonl")).splitlines()
        for way, event in (("in", "Cancel"), ("out", "RefundRequested")):
            lines.append(json.dumps({"v": 2, "seq": len(lines), "t": 60, "dir": way, "event": event, "args": {"order": "o1"}}))
        c.write("x.jsonl", "\n".join(lines) + "\n")
        res = c.run("monitor", "place_order.goethe", c.path("x.jsonl"))
        self.assertEqual((res["exit"], codes(res), res["skipped"]), (0, [], [{"kind": "handled", "steps": 1, "outputs": 1}]))
        self.assertEqual(res["evidence"]["statements"], ["A1", "L1"])


class HandedAuditTest(unittest.TestCase):
    """audit 이 다시 대조하는 로그(결정 461)."""

    def audited(self, name):
        c = folder(self, "outage")
        self.assertEqual(c.check("run_outage.goethe")["exit"], 0)
        ran = c.run("monitor", "run_outage.goethe", c.path(name))["exit"]
        return ran, c.run("audit", "run_outage.goethe"), c

    def test_the_log_gives_its_evidence(self):
        ran, res, _ = self.audited("more.jsonl")
        self.assertEqual((ran, res.get("violations") or []), (0, []))
        self.assertNotIn("monitor-violated", codes(res))
        self.assertIn("A1        monitored           충족  [monitored, more.jsonl]", cli.render(res))

    def test_a_log_kept_as_a_violation_is_judged_again(self):
        """예전 검사기가 이 까닭으로 위반이라고 하고 남긴 기록에는 로그의 이름만 있다. 감사는 위반으로 세지 않고, 증거는 monitor 를 다시 돌려야 생긴다."""
        _, _, c = self.audited("more.jsonl")
        path = c.path(".goethe-evidence.json")
        kept = json.loads(read(path))
        kept["RunOutage"]["items"].pop("A1")
        c.write(".goethe-evidence.json", json.dumps(kept, ensure_ascii=False))
        shown = cli.render(c.run("audit", "run_outage.goethe"))
        self.assertNotIn("위반", shown)
        self.assertIn("A1        monitored           미달  [없음]", shown)

    def test_a_wrong_step_after_it_still_fails(self):
        ran, res, _ = self.audited("next.jsonl")
        self.assertEqual(ran, 1)
        self.assertIn("위반 2건이 관측됩니다", cli.render(res))


class GroundTest(unittest.TestCase):
    """오류 2(결정 462): 이 단위가 기대는 것의 since, 겹침·빈틈, 타입 한계."""

    def relied(self, where, feature, world, checked=True, extra=()):
        c = folder(self, where)
        for src in extra:
            shutil.copy(os.path.join(FIXTURES, src), c.dir)
        got = c.check(feature, "--world", world) if checked else None
        res = c.run("audit", feature, "--world", world)
        return got and got["exit"], res["reliance"], cli.render(res), res

    def hows(self, rel):
        return {(", ".join(s["places"]), ", ".join(s["refs"])): s["how"] for s in rel["since"]}

    def test_a_row_the_exploration_does_not_reach(self):
        """level 은 bound 3 에서 끊겨 Full 에 닿지 못한다. 4행의 since guard 는 틀린 근거다(아래의 wide)."""
        exit, rel, shown, _ = self.relied("tank", "fill_tank.goethe", "small.world")
        self.assertEqual(exit, 0)
        self.assertEqual(self.hows(rel), {("lifecycle #4 의 level", ""): "type", ("lifecycle #1 의 level", "guard"): "explored",
                                          ("lifecycle #4 의 spare", "guard"): "not-reached", ("lifecycle #4 의 Told.left", "guard"): "not-reached"})
        self.assertEqual([(b["rows"], b.get("by")) for b in rel["branches"]], [(["1", "2"], None), (["4", "5"], "not-reached")])
        self.assertIn("lifecycle #4 의 Told.left: 근거 guard, 확인하지 않음(탐색이 그 행에 닿지 않음)\n", shown)
        self.assertIn("#4·#5: 확인하지 않음(탐색이 그 칸에 닿지 않음)\n", shown)
        self.assertIn("lifecycle #1 의 level: 근거 guard, 탐색으로 확인(도달한 값에서)\n", shown)

    def test_the_ground_it_does_not_reach_is_wrong(self):
        c = folder(self, "tank")
        res = c.check("fill_tank.goethe", "--world", "wide.world")
        self.assertEqual(res["exit"], 1)
        self.assertIn("negative-reached", codes(res))

    def test_a_list_that_is_empty_wherever_the_row_is_reached(self):
        """mixed 에서 1행에 닿는 상자 c1 은 비었고, 줄이 있는 c2 는 2행에만 닿는다."""
        total, left = ("lifecycle #1 의 total", "guard"), ("lifecycle #1 의 Shown.left", "guard")
        one, two = "lifecycle #1 의 when", "lifecycle #2 의 when"
        inner, tight, half = (("정의 inner", "PackCrate.I1"), ("정의 tight", "PackCrate.I2"), ("정의 half", "PackCrate.I2"))
        for world, want in (("empty.world", {total: "not-computed", left: "not-computed", inner: "not-computed", tight: "not-computed", half: "explored",
                                             ("사건 Taken 의 효과", f"{one}, {two}"): "not-occurred"}),
                            ("mixed.world", {total: "not-computed", left: "not-computed", inner: "not-computed", tight: "not-computed", half: "explored",
                                             ("사건 Taken 의 효과", one): "not-computed", ("사건 Taken 의 효과", two): "explored"}),
                            ("full.world", {total: "explored", left: "explored", inner: "explored", tight: "not-computed", half: "explored",
                                            ("사건 Taken 의 효과", f"{one}, {two}"): "explored"})):
            with self.subTest(world=world):
                exit, rel, shown, _ = self.relied("crate", "pack_crate.goethe", world)
                self.assertEqual((exit, self.hows(rel)), (0, want))
                self.assertIn("정의 tight: 근거 PackCrate.I2, 확인하지 않음(탐색이 그 값을 셈한 적이 없음)\n", shown)

    def test_the_limit_of_a_definition_never_computed(self):
        for world, reached, left in (("mixed.world", ["half"], ["정의 inner"]), ("full.world", ["inner", "half"], None)):
            with self.subTest(world=world):
                _, rel, shown, _ = self.relied("crate", "pack_crate.goethe", world)
                self.assertEqual((rel["limits"]["reached"], rel["limits"].get("uncomputed")), (reached, left))
                self.assertEqual("정의 inner: 확인하지 않음(탐색이 그 값을 셈한 적이 없음)" in shown, left is not None)

    def test_the_limit_of_a_field_without_an_instance(self):
        """Shelf 가 없는 범위: 그 필드의 한계도 도달한 값에서 본 것이 아니다."""
        c = folder(self, "crate").write("bare.world", "world bare\ncrate c1: total 0, size 2\ncrate c2: total 3, size 2\n")
        self.assertEqual(c.check("pack_crate.goethe", "--world", "bare.world")["exit"], 0)
        res = c.run("audit", "pack_crate.goethe", "--world", "bare.world")
        limits = res["reliance"]["limits"]
        self.assertEqual((limits["fields"], limits["uncomputed"]), (["Crate.total"], ["정의 inner", "필드 Shelf.taken"]))
        self.assertIn("정의 inner, 필드 Shelf.taken: 확인하지 않음(탐색이 그 값을 셈한 적이 없음)", cli.render(res))

    def test_a_called_unit_whose_branch_no_input_meets(self):
        extra = ("c60/keep_low.goethe", "c54/tools/pool.goethe", "c54/tools/cut.goethe")
        for world, how, said in (("low.world", "not-computed", "근거 guard, Cut.I2, 확인하지 않음(범위가 연 입력 가운데 이 갈래에 맞는 것이 없음)"),
                                 ("wide.world", "explored", "근거 guard, Cut.I2 만으로는 보이지 못해 범위가 연 입력에서 본 것(탐색)에 기댐")):
            with self.subTest(world=world):
                exit, rel, shown, _ = self.relied("unit", "pay_desk.goethe", world, extra=extra)
                called = {c["name"]: c for c in rel["calls"]}["KeepLow"]
                self.assertEqual((exit, [(s["branch"], s["how"]) for s in called["since"]]), (0, [("갈래 2", how)]))
                self.assertIn(said, shown)

    def test_a_branch_of_a_unit_is_an_error_instead(self):
        """함수와 결정표의 감사에는 같은 틀린 글이 없다. 맞는 입력이 없는 갈래는 check 의 오류라 근거를 적지 않는다."""
        c = folder(self, "unit")
        for src in ("c60/keep_low.goethe", "c54/tools/pool.goethe", "c54/tools/cut.goethe"):
            shutil.copy(os.path.join(FIXTURES, src), c.dir)
        self.assertIn("function-vacuous", codes(c.check("keep_low.goethe", "--world", "low.world")))
        self.assertNotIn("탐색으로 확인", cli.render(c.run("audit", "keep_low.goethe", "--world", "low.world")))

    def test_without_checked_evidence_the_words_are_as_before(self):
        _, rel, shown, _ = self.relied("tank", "fill_tank.goethe", "small.world", checked=False)
        self.assertEqual({s["how"] for s in rel["since"]}, {"type", "explored"})
        self.assertIn("lifecycle #4 의 Told.left: 근거 guard, 확인하지 않음\n", shown)
        self.assertNotIn("닿지 않음)", shown)

    def test_the_judgement_does_not_change(self):
        """판정, 종료 코드, 장부의 해시는 그대로다. 글과 how 만 다르다."""
        for where, feature, world in (("tank", "fill_tank.goethe", "small.world"), ("crate", "pack_crate.goethe", "full.world")):
            with self.subTest(feature=feature):
                _, _, shown, res = self.relied(where, feature, world)
                self.assertEqual((res["exit"], codes(res)), (1, ["unapproved"]), shown)


if __name__ == "__main__":
    unittest.main()
