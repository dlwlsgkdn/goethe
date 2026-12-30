# -*- coding: utf-8 -*-
"""C-93 의 시험: 평가 반복 31바퀴의 오류 1. 도구가 읽는 기록(로그, 어댑터의 답, 승인 기록, 증거 장부)에서 같은 이름을 한 사전에 두 번 적으면
읽을 때의 오류인 것(결정 460). 예전에는 마지막 것만 읽고 앞의 것을 말없이 버렸다.

  cd goethe-lang
  python3 -m unittest tests.test_c93_review_loop_31
"""
import contextlib
import io
import json
import os
import re
import shutil
import sys
import unittest

from tests.test_c42_review_fixes import Copy, codes, errors, read      # 이 줄이 prototype/ 을 찾는 길에 넣는다
from goethe_lang import adapter, cli
from goethe_lang import errors as reading

HERE = os.path.dirname(os.path.abspath(__file__))
FIXTURE = os.path.join(HERE, "fixtures", "c93")
DOCS = os.path.join(HERE, "..", "docs")
BILL = os.path.join(HERE, "fixtures", "c54", "tools")
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import adapter_kit  # noqa: E402
import migrate_stage1 as tool  # noqa: E402

DESK = ("desk.goethe", "small.world", "answer.goethe", "late.jsonl")
KEPT = read(os.path.join(FIXTURE, "late.jsonl")).replace("7200", "600").split("\n")[:4]     # 기한을 지킨 바른 로그
QUICK = ("--walks", "3", "--length", "4")


class OnceTest(unittest.TestCase):
    """세 곳이 함께 쓰는 읽기 한 자리(errors.once)."""

    def load(self, text):
        return json.loads(text, object_pairs_hook=reading.once)

    def test_the_same_name_at_any_depth(self):
        for text, name in (('{"a": 1, "a": 2}', "a"), ('{"a": 1, "a": 1}', "a"), ('{"a": {"b": 1, "b": 2}}', "b"),
                           ('[{"a": 1}, [{"b": 1, "c": 2, "b": 3}]]', "b"), ('{"\\u0074": 1, "t": 2}', "t"),
                           ('{"": 1, "": 2}', ""), ('{"a": {"x": 1, "x": 1}, "a": 1}', "x")):
            with self.subTest(text=text):
                with self.assertRaises(reading.Twice) as caught:
                    self.load(text)
                self.assertEqual(caught.exception.name, name)

    def test_other_texts_are_read_as_before(self):
        for text in ('{}', '{"a": 1, "A": 1}', '{"a": {"a": {"a": 1}}}', '[{"a": 1}, {"a": 1}]', '{"\\u00e9": 1, "e\\u0301": 2}', '3'):
            with self.subTest(text=text):
                self.assertEqual(self.load(text), json.loads(text))

    def test_a_reader_that_does_not_name_it_still_refuses_it(self):
        self.assertTrue(issubclass(reading.Twice, ValueError))


class LogTest(unittest.TestCase):
    """monitor 가 읽는 로그의 줄."""

    def told(self, lines):
        c = Copy(self, DESK, FIXTURE).write("log.jsonl", "\n".join(lines) + "\n")
        res = c.run("monitor", "answer.goethe", c.path("log.jsonl"))
        led = c.path(".goethe-evidence.json")
        return res, "monitored" in (read(led) if os.path.exists(led) else "")

    def refused(self, first, name, rest=tuple(KEPT[1:])):
        """첫 줄이 겹친 이름 name 의 log-syntax 다."""
        res, kept = self.told([first, *rest])
        self.assertEqual((res["exit"], codes(res), kept), (2, ["log-syntax"], False))
        d = errors(res)[0]
        self.assertEqual(d["location"]["line"], 1)
        self.assertIn(f"이름 {name!r} 을(를) 두 번 적었습니다", d["message"])
        self.assertEqual(len(d["message"].splitlines()), 1)

    def test_a_late_answer_is_not_hidden(self):
        """평가가 낸 꼴: 7200초의 답이 60초로 읽혀 어긴 기한이 지킨 것이 되었다."""
        lines = read(os.path.join(FIXTURE, "late.jsonl")).split("\n")[:4]
        self.assertEqual(self.told(lines)[0]["exit"], 1)
        res, kept = self.told([ln.replace('"t": 7200', '"t": 7200, "t": 60') for ln in lines])
        self.assertEqual((res["exit"], codes(res), kept), (2, ["log-syntax"], False))
        self.assertEqual(errors(res)[0]["location"]["line"], 2)

    def test_every_place_of_the_line(self):
        for old, new, name in (('"t": 0', '"t": 0, "t": 0', "t"), ('"t": 0', '"\\u0074": 5, "t": 0', "t"),
                               ('"event": ', '"event": "Answer", "event": ', "event"), ('"args": ', '"args": {"ticket": "k2"}, "args": ', "args"),
                               ('{"ticket": ', '{"ticket": "k2", "ticket": ', "ticket"), ('{"ticket": "k1"}', '{"ticket": "k1", "ticket": "k1"}', "ticket")):
            with self.subTest(new=new):
                self.refused(KEPT[0].replace(old, new), name)

    def test_it_is_told_before_the_other_errors_of_the_line(self):
        for old, new, name in (('"t": 0', '"t": 9, "t": 0, "x": 1', "t"), ('"t": 0', '"dir": "out"', "dir"), ('"v": 2', '"t": 9', "t")):
            with self.subTest(new=new):
                self.refused(KEPT[0].replace(old, new), name)

    def test_the_name_stays_on_one_line(self):
        for written, name in (("a\\nb", "a\nb"), ("a\\u2028b", "a\u2028b"), ("\\ud800", "\ud800")):
            with self.subTest(name=written):
                self.refused(KEPT[0].replace('"t": 0', f'"t": 0, "{written}": 1, "{written}": 1'), name)

    def test_the_other_reading_errors_are_as_before(self):
        for new, said in (('"t": ' + "1" * 4301, "4300자리까지"), ('"t": ' + "[" * 200000, "너무 깊이"), ('"t": ', "JSON 이 아닙니다"),
                          ('"t": 0, "x": 1', "없는 키 x"), ('"T": 0', "t 이(가) 없습니다")):
            with self.subTest(said=said):
                res, _ = self.told([KEPT[0].replace('"t": 0', new), *KEPT[1:]])
                self.assertEqual((res["exit"], codes(res)), (2, ["log-syntax"]))
                self.assertIn(said, errors(res)[0]["message"])

    def test_a_plain_log_is_read_as_before(self):
        res, kept = self.told(KEPT)
        self.assertEqual((res["exit"], kept), (0, True))


class ReplyTest(unittest.TestCase):
    """어댑터의 답. 겹친 이름은 프로토콜을 어긴 것이다."""

    def adapter(self, say):
        c = Copy(self, DESK, FIXTURE)
        shutil.copy(os.path.join(FIXTURE, "desk_adapter"), c.path("desk_" + say))
        return c

    def test_every_place_of_the_reply(self):
        for say, op, name in (("top", "observe", "state"), ("same", "observe", "op"), ("state", "observe", "k1"), ("escaped", "observe", "state"),
                              ("records", "handle", "event"), ("args", "handle", "ticket"), ("extra", "observe", "state"), ("newline", "observe", "a\nb")):
            with self.subTest(say=say):
                c = self.adapter(say)
                res = c.run("test", "answer.goethe", "--impl", c.path("desk_" + say), *QUICK)
                self.assertEqual(res["exit"], 1)
                text = cli.render(res)
                self.assertIn(f"어댑터가 프로토콜 jsonl 2 를 어겼습니다: {op} 의 답에 이름 {name!r} 을(를) 두 번 적었습니다", text)
                self.assertFalse(os.path.exists(c.path(".goethe-evidence.json")))

    def test_the_first_reset(self):
        c = self.adapter("reset")
        res = c.run("test", "answer.goethe", "--impl", c.path("desk_reset"), *QUICK)
        self.assertEqual((res["exit"], codes(res)), (2, ["impl-load"]))
        self.assertIn("reset 의 답에 이름 'op' 을(를) 두 번", errors(res)[0]["message"])

    def test_a_plain_reply_is_read_as_before(self):
        c = self.adapter("adapter")
        self.assertEqual(c.run("test", "answer.goethe", "--impl", c.path("desk_adapter"), *QUICK)["exit"], 0)

    def test_the_other_broken_replies_are_as_before(self):
        for raw in (b'{"v": 2, "op": "observe", "state": NaN}\n', b'{"v": 2, "op": "observe", "state": "\\ud800"}\n', b'[1]\n', b'{"v": 2\n',
                    b'{"v": 2, "op": "observe", "state": ' + b"1" * 4301 + b"}\n", b"[" * 200000 + b"\n"):
            with self.subTest(raw=raw[:50]):
                with self.assertRaises(adapter.Broken) as caught:
                    adapter.parse_reply(raw, "observe")
                self.assertIn("JSON 객체 한 줄이 아닙니다", caught.exception.args[0])

    def test_the_kit_finds_it_without_a_check_of_its_own(self):
        """적합성 키트는 같은 읽기(parse_reply)를 쓰므로 겹친 이름을 저절로 잡는다."""
        for say, code, item in (("adapter", 0, None), ("state", 1, "observe 의 꼴"), ("records", 1, "seq 의 이음"), ("args", 1, "seq 의 이음"), ("reset", 1, "띄우기와 reset")):
            with self.subTest(say=say):
                c, out = self.adapter(say), io.StringIO()
                with contextlib.redirect_stdout(out):
                    got = adapter_kit.main([c.path("answer.goethe"), c.path("desk_" + say)])
                self.assertEqual(got, code, out.getvalue())
                if item:
                    self.assertRegex(out.getvalue(), rf"실패 +{item}: .*두 번 적었습니다")


class ApprovalTest(unittest.TestCase):
    """승인 기록. C-60 의 합성한 기록(지금의 해시와 맞음)의 사본에서 본다."""

    def told(self, *change):
        """기록의 줄들을 고친 사본의 audit. change 는 줄의 목록을 받아 새 목록을 돌려주는 함수다."""
        c = Copy(self, ("pool.goethe", "pool.world", "bill.goethe", "cut.goethe"), BILL)
        lines = [ln for ln in read(os.path.join(HERE, "fixtures", "c60", "bill.approval")).split("\n") if ln]
        for fn in change:
            lines = fn(lines)
        c.write("bill.approval", "\n".join(lines) + "\n")
        res = c.run("audit", "bill.goethe", "--world", "pool.world")
        return res, [d for d in res["diagnostics"] if d["code"].startswith("approval-")]

    def test_a_stale_hash_is_not_hidden(self):
        """평가가 낸 꼴: 낡은 hash 줄 뒤에 맞는 hash 줄을 더함."""
        stale = "hash: 000000000000"
        self.assertEqual([d["code"] for d in self.told(lambda ls: ls[:-1] + [stale])[1]], ["approval-stale"])
        res, got = self.told(lambda ls: ls[:-1] + [stale, ls[-1]])
        self.assertEqual((res["exit"], [d["code"] for d in got]), (2, ["approval-syntax"]))
        self.assertEqual(got[0]["location"]["line"], 6)
        self.assertIn("6번째 줄에 hash 을(를) 다시 적었습니다", got[0]["message"])

    def test_every_name_and_the_same_value(self):
        for at, key in ((1, "approved by"), (2, "date"), (3, "questions"), (4, "hash")):
            with self.subTest(key=key):
                res, got = self.told(lambda ls: ls + [ls[at]])
                self.assertEqual((res["exit"], [d["code"] for d in got]), (2, ["approval-syntax"]))
                self.assertIn(f"6번째 줄에 {key} 을(를) 다시 적었습니다", got[0]["message"])

    def test_it_is_told_before_a_missing_name(self):
        _, got = self.told(lambda ls: [ls[0], ls[1], ls[1]] + ls[3:])
        self.assertIn("3번째 줄에 approved by 을(를) 다시", got[0]["message"])

    def test_a_plain_record_is_read_as_before(self):
        self.assertEqual(self.told()[1], [])


class LedgerTest(unittest.TestCase):
    """증거 장부. 겹친 이름이 있으면 읽지 않고, 고치지도 않는다."""

    def setUp(self):
        self.c = Copy(self, DESK, FIXTURE)
        self.assertEqual(self.c.check("answer.goethe")["exit"], 0)
        self.good = read(self.c.path(".goethe-evidence.json"))

    def told(self, text, *argv):
        self.c.write(".goethe-evidence.json", text)
        res = self.c.run(*(argv or ("audit", "answer.goethe")))
        return res, read(self.c.path(".goethe-evidence.json")) == text

    def test_every_place_of_the_ledger(self):
        for old, new, name in (('"spec_hash": ', '"spec_hash": "000000000000", "spec_hash": ', "spec_hash"),
                               ('"spec_hash": ', '"spec\\u005fhash": "000000000000", "spec_hash": ', "spec_hash"),
                               ('"L1": {', '"L1": {"monitored": "monitored, x.jsonl"}, "L1": {', "L1"),
                               ('"checked": ', '"checked": "checked up to desk_small", "checked": ', "checked"),
                               ('{', '{"AnswerTicket": {"items": {}}, ', "AnswerTicket"),
                               ('{', '{"Other": {"items": {"I1": {"a": 1, "a": 1}}}, ', "a")):
            with self.subTest(new=new):
                res, same = self.told(self.good.replace(old, new, 1))
                self.assertEqual((res["exit"], codes(res), same), (2, ["ledger-syntax"], True))
                self.assertIn(f"한 사전에 이름 {name!r} 을(를) 두 번 적었습니다. 장부는 고치지 않았습니다", errors(res)[0]["message"])

    def test_the_commands_that_write_leave_it_alone(self):
        """예전에는 앞의 것이 지워진 채로 다시 쓰였다."""
        text = self.good.replace('"L1": {', '"L1": {"monitored": "monitored, x.jsonl"}, "L1": {', 1)
        log = self.c.write("kept.jsonl", "\n".join(KEPT) + "\n").path("kept.jsonl")
        shutil.copy(os.path.join(FIXTURE, "desk_adapter"), self.c.dir)
        for argv in (("check", "answer.goethe"), ("monitor", "answer.goethe", log),
                     ("test", "answer.goethe", "--impl", self.c.path("desk_adapter"), *QUICK)):
            with self.subTest(command=argv[0]):
                res, same = self.told(text, *argv)
                self.assertEqual((res["exit"], codes(res), same), (2, ["ledger-syntax"], True))

    def test_the_old_evidence_of_such_a_log_is_void(self):
        """예전의 검사기가 겹친 줄의 로그로 남긴 monitored 는 감사가 다시 대조하다 무효로 본다."""
        self.c.write("twice.jsonl", read(os.path.join(FIXTURE, "twice.jsonl")))
        led = json.loads(self.good)
        led["AnswerTicket"]["items"]["L1"]["monitored"] = "monitored, twice.jsonl"
        led["AnswerTicket"]["monitored_logs"] = {"twice.jsonl": {"path": "twice.jsonl"}}
        res, _ = self.told(json.dumps(led, ensure_ascii=False, indent=2))
        self.assertIn("monitored-stopped", [d["code"] for d in res["diagnostics"]])     # C-96(결정 466): 멈춘 까닭을 적는 진단. 예전에는 monitored-void

    def test_a_plain_ledger_is_read_as_before(self):
        res, same = self.told(self.good)
        self.assertEqual((res["exit"], "ledger-syntax" in codes(res), same), (1, False, True))


class MigrateTest(unittest.TestCase):
    """옛 꼴의 로그를 옮기는 도구. 겹친 이름의 줄은 옮기지 않고 까닭을 적어 넘긴다."""

    def test_the_line_is_handed_over(self):
        src = os.path.join(HERE, "fixtures", "c37-migrate")
        fe = tool.Feat(os.path.join(src, "take.goethe"), os.path.join(src, "shop.goethe"))
        line = '{"t": 0, "dir": "in", "event": "Cancel", "order": "o1"}'
        for text, why in ((line, None), (line.replace('"t": 0', '"t": 9, "t": 0'), "이름 't' 을(를) 두 번 적음"),
                          (line.replace('"order"', '"order": "o2", "\\u006frder"'), "이름 'order' 을(를) 두 번 적음")):
            with self.subTest(text=text):
                c = Copy(self).write("log.jsonl", text + "\n")
                got, bad, _, _ = tool.migrate_log(c.path("log.jsonl"), [fe], {}, tool.Report(src))
                if why is None:
                    self.assertFalse(any("두 번" in w for _, w in bad))
                else:
                    self.assertIsNone(got)
                    self.assertEqual([no for no, _ in bad], [1])
                    self.assertIn(why, bad[0][1])


class WrittenTest(unittest.TestCase):
    """안내서의 글이 규칙을 적는다."""

    def test_the_guides_say_it(self):
        for path, said in (("language/12-evidence.md", r"한 줄에 같은 이름을 두 번 적지 않습니다"), ("language/13-changes.md", r"같은 이름을 두 번 적지 않습니다"),
                           ("adapter-protocol.md", r"같은 이름을 두 번 적지 않는다")):
            with self.subTest(path=path):
                self.assertTrue(re.search(said, read(os.path.join(DOCS, *path.split("/")))))


if __name__ == "__main__":
    unittest.main()
