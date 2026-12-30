# -*- coding: utf-8 -*-
"""C-90 의 시험: 평가 반복 28바퀴의 글의 오류 둘. 언어 안내서 3장 7절(범위에 일부만 없는 품목)과 13장 4절과 8절(받는 입력의 약화)이 검사기가
하는 것과 맞는 것.

  cd goethe-lang
  python3 -m unittest tests.test_c90_review_loop_28
"""
import os
import re
import unittest

from tests.test_c42_review_fixes import Copy, errors, read      # 이 줄이 prototype/ 을 찾는 길에 넣는다
from goethe_lang.registry import ENTRIES

LANGUAGE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "language")
CH12, CH15 = (os.path.join(LANGUAGE, "examples", ch) for ch in ("ch12", "ch15"))


class PartlyMissingItemTest(unittest.TestCase):
    """오류 1: 12장의 창고에서 꾸러미 b1 의 줄만 범위에 없는 선반(oil)을 찾는다. log_ok 에는 b2 와 b3 의 사건만 있다."""

    FEATURE, LOG = "share_basket.goethe", "log_ok.jsonl"
    MISSING = "범위 pantry_small 의 Basket b1 이(가) 범위에 없는 Shelf oil 을(를) 가리킵니다"

    def setUp(self):
        self.c = Copy(self, (self.FEATURE, "pantry.goethe", "small.world", self.LOG, "basket_service.py"), CH12)
        self.c.edit("small.world", "rice x 2, beans x 1", "rice x 2, oil x 1")
        self.b1 = read(self.c.path(self.LOG)).replace('"b2"', '"b1"')

    def told(self, command, *more):
        """(종료 코드, 범위의 b1 의 줄을 가리키는 오류가 있는가)."""
        res = self.c.run(command, self.FEATURE, *more)
        at = [(d["code"], os.path.basename(d["location"]["file"]), d["location"]["line"]) for d in errors(res) if d["message"].startswith(self.MISSING)]
        self.assertIn(at, ([], [("unknown-stock", "small.world", 5)]))
        return res["exit"], bool(at)

    def test_who_reads_the_line(self):
        for argv, want in ((("check",), (2, True)), (("questions",), (2, True)), (("test", "--impl", "basket_service.py"), (2, True)),
                           (("diff", self.c.path(self.FEATURE)), (2, True)), (("audit",), (1, False)), (("expand",), (0, False)), (("fmt",), (0, False))):
            with self.subTest(command=argv[0]):
                self.assertEqual(self.told(*argv), want)

    def test_monitor_stops_where_the_log_needs_it(self):
        self.assertEqual(self.told("monitor", self.c.path(self.LOG)), (0, False))
        self.c.write("b1.jsonl", self.b1)
        self.assertEqual(self.told("monitor", self.c.path("b1.jsonl")), (2, True))

    def test_audit_voids_a_log_that_came_to_need_it(self):
        def audited():
            res = self.c.run("audit", self.FEATURE)
            row = next(r for r in res["rows"] if r["statement"] == "A1")
            return row["status"], [d["message"] for d in res["voids"]], [d["code"] for d in errors(res) if d["code"] == "unknown-stock"]
        self.told("monitor", self.c.path(self.LOG))
        self.assertEqual(audited(), ("met", [], []))
        self.c.write(self.LOG, self.b1)
        status, (said,), others = audited()
        self.assertEqual((status, others), ("unmet", []))
        self.assertIn(f"로그 {self.LOG} 을(를) 끝까지 다시 대조하지 못했습니다.", said)        # C-96(결정 466): 까닭도 적는다
        self.assertIn("멈춘 까닭: 범위 pantry_small 의 Basket b1 이(가) 범위에 없는 Shelf oil 을(를) 가리킵니다", said)


class AcceptedInputsTest(unittest.TestCase):
    """오류 2: 받는 입력이 줄면 약화, requires 를 넓혀 늘면 강화다. 이전 범위가 연 입력에서만 본다."""

    VOCAB = ("vocabulary Park                          owner: human  grammar: 2\n\ntype Hour is integer, between 0 and 9 inclusive\n"
             "type Short is integer, between 0 and 4 inclusive\ntype Most is integer, between 0 and 7 inclusive\n\nentity Car\n  hours : Hour\n")
    WORLD = "world small\n  values Hour: 0, 1, 5\n  values Short: 0, 4\n  values Most: 0, 5\n"
    FEE = "function Fee(hours: {}) : Hour          uses Park  grammar: 2\nunapproved\n\nrequires\n  {}\ngives\n  when hours at least 0: 1\nalways\n  none\n"

    def compared(self, c, old, new):
        res = c.run("diff", old, c.path(new))
        return res["exit"], [(d["label"], d["code"]) for d in res["guarantees"]], bool(res["rules_only"])

    def fees(self, old, new):
        c = Copy(self)
        for folder, head in (("old", old), ("new", new)):
            os.makedirs(c.path(folder))
            for name, text in (("park.goethe", self.VOCAB), ("small.world", self.WORLD), ("fee.goethe", self.FEE.format(*head))):
                c.write(os.path.join(folder, name), text)
        return self.compared(c, os.path.join("old", "fee.goethe"), os.path.join("new", "fee.goethe"))

    def test_a_function(self):
        every, some = ("Hour", "none"), ("Hour", "hours at least 1")
        self.assertEqual(self.fees(every, some), (1, [("약화", "inputs-removed")], True))
        self.assertEqual(self.fees(some, every), (0, [("강화", "inputs-added")], True))
        self.assertEqual(self.fees(every, ("Short", "none")), (1, [("변경", "signature-changed"), ("약화", "inputs-removed")], False))

    def test_inputs_the_world_does_not_open(self):
        """줄어든 입력(8, 9)을 이전 범위가 열지 않았으면 약화로 나오지 않는다."""
        self.assertEqual(self.fees(("Hour", "none"), ("Hour", "hours at most 7")), (0, [], True))
        self.assertEqual(self.fees(("Hour", "none"), ("Most", "none")), (0, [("변경", "signature-changed")], False))

    def test_a_decision(self):
        """결정표에는 requires 절이 없다. 입력의 타입을 좁히면 약화다."""
        c = Copy(self)
        for folder in ("old", "new"):
            os.makedirs(c.path(folder))
            for name in ("pantry.goethe", "place.goethe", "small.world"):
                c.write(os.path.join(folder, name), read(os.path.join(CH15, name)))
            c.append(os.path.join(folder, "pantry.goethe"), "\ntype Soon is integer, between 0 and 7 inclusive\n")
            c.append(os.path.join(folder, "small.world"), "  values Soon: 0, 1, 7\n")
        name = os.path.join("new", "place.goethe")
        c.edit(name, "days: Days", "days: Soon").edit(name, "between 1 and 7 inclusive", "at least 1")
        c.write(name, "".join(ln for ln in read(c.path(name)).splitlines(True) if "more than 7" not in ln))
        self.assertEqual(self.compared(c, os.path.join("old", "place.goethe"), name),
                         (1, [("변경", "signature-changed"), ("약화", "inputs-removed")], True))


class TableTest(unittest.TestCase):
    """13장 8절의 표가 diff 의 약화와 강화를 빠짐없이 적는다. 진단이 새로 생기면 여기와 표에 함께 적는다."""

    WORDS = {
        "약화": {"statement-removed": "문장의 삭제", "requires-lowered": "요구한 증거를 낮춤", "state-field-removed": "`state` 줄에서 필드를 뺌",
               "impossible-removed": "`impossible`로 끝나던 칸을 다른 끝으로", "statement-moved-out": "문장을 `delegated`나 `outside`로 옮김",
               "deadline-extended": "기한을 늘림", "inputs-removed": "받는 입력을 줄임"},
        "강화": {"requires-raised": "요구한 증거를 높임", "state-field-added": "`state` 줄에 필드를 더함", "impossible-added": "칸이 새로 `impossible`이 됨",
               "statement-moved-in": "`outside`에서 검사하는 절로 옮김", "inputs-added": "받는 입력을 늘림"}}

    def test_every_code_is_in_the_table(self):
        text = read(os.path.join(LANGUAGE, "13-changes.md"))
        for label, words in self.WORDS.items():
            with self.subTest(label=label):
                self.assertEqual({code for code, e in ENTRIES.items() if e.label == label}, set(words))
                row = re.search(rf"^\| {label} \| (.*) \|$", text, re.M).group(1)
                self.assertEqual([w for w in words.values() if w not in row], [])


if __name__ == "__main__":
    unittest.main()
