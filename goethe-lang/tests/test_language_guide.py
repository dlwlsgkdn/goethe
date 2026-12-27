# -*- coding: utf-8 -*-
"""언어 안내서의 예 검사(tests/language_guide.py) 자체의 시험. 원고를 일부러 틀리게 고치면 검사가 실패하는지 본다.

원고 전체를 지금의 검사기로 돌리는 일은 scripts/check.sh 의 'lang-guide'(python3 -m tests.language_guide)가 한다.
여기서는 1장(상자가 가장 적은 장 가운데 하나)을 글로 읽어 고쳐 본다. 함수와 결정표 파일을 check 하는 항목(check, new, units)은
15장의 예시 폴더로 본다.
"""
import os
import unittest

from tests import language_guide as lg

CHAPTER = "01-getting-started.md"


def chapter_text():
    return lg.read(os.path.join(lg.GUIDE, CHAPTER))


def run(text):
    manifest = lg.load_manifest()
    return lg.check_chapter(CHAPTER, manifest["chapters"][CHAPTER], manifest, text=text)


class ClaimTest(unittest.TestCase):
    def test_forms(self):
        self.assertEqual(lg.parse_claim("검사: 통과합니다(종료 코드 0)."), (0, []))
        self.assertEqual(lg.parse_claim("검사: 실패합니다(종료 코드 1). `a` `b c`"), (1, ["a", "b c"]))
        self.assertEqual(lg.parse_claim("검사: 읽지 못합니다(종료 코드 2). `x`"), (2, ["x"]))
        self.assertIsNone(lg.parse_claim("검사: 통과(종료 코드 0)."))
        self.assertIsNone(lg.parse_claim("검사: 통과합니다(종료 코드 1)."))

    def test_compare(self):
        out = "  오류  빈칸: 상태 Ready\n결과: 실패.\n"
        self.assertIsNone(lg.compare_claim("검사: 실패합니다(종료 코드 1). `빈칸: 상태 Ready`", 1, out))
        self.assertIn("종료 코드", lg.compare_claim("검사: 통과합니다(종료 코드 0).", 1, out))
        self.assertIn("인용", lg.compare_claim("검사: 실패합니다(종료 코드 1). `빈 칸`", 1, out))

    def test_lines_in_order(self):
        self.assertIsNone(lg.first_unmatched(["a", "c"], ["a", "b", "c  "]))
        self.assertEqual(lg.first_unmatched(["c", "a"], ["a", "b", "c"]), 1)

    def test_boxes_and_claims(self):
        bs = lg.boxes("글\n\n```\nx\n```\n\n검사: 통과합니다(종료 코드 0).\n\n```\ny\n```\n\n다음 글\n")
        self.assertEqual([b.text for b in bs], ["x", "y"])
        self.assertEqual(bs[0].claim, (7, "검사: 통과합니다(종료 코드 0)."))
        self.assertIsNone(bs[1].claim)


class ChapterTest(unittest.TestCase):
    def test_the_chapter_passes(self):
        self.assertEqual(run(chapter_text()), [])

    def test_wrong_quote_fails(self):
        text = chapter_text().replace("`어휘 Pantri 을(를) 찾지 못했습니다`", "`어휘 Pantri 을(를) 못 찾았습니다`")
        self.assertTrue(any("인용" in p for p in run(text)))

    def test_wrong_exit_code_fails(self):
        old = "검사: 읽지 못합니다(종료 코드 2). `세계 파일을 해석하지 못했습니다: basket b1`"
        text = chapter_text().replace(old, "검사: 실패합니다(종료 코드 1). `세계 파일을 해석하지 못했습니다: basket b1`")
        self.assertNotEqual(text, chapter_text())
        self.assertTrue(any("종료 코드 1 라고 하지만" in p for p in run(text)))

    def test_box_differing_from_example_file_fails(self):
        text = chapter_text().replace("  | 2 | Ready | Submit | ignored |\n  requires checked\n\nalways",
                                      "  | 2 | Ready | Submit | ignored  |\n  requires checked\n\nalways", 1)
        self.assertNotEqual(text, chapter_text())
        self.assertTrue(any("예시 파일 ch01/share_basket.goethe" in p for p in run(text)))

    def test_session_output_must_match(self):
        text = chapter_text().replace("       ⇒ 무시  (lifecycle #2)", "       ⇒ 무시 (lifecycle #2)")
        self.assertTrue(any("출력에서 찾지 못한 줄" in p for p in run(text)))

    def test_extra_box_breaks_the_pairing(self):
        text = chapter_text().replace("## 7. 이 장의 요약", "```\nworld x\n```\n\n## 7. 이 장의 요약")
        self.assertTrue(any("상자가 14개인데" in p for p in run(text)))


class UnitTest(unittest.TestCase):
    """함수와 결정표의 파일을 따로 check 하는 항목. 기능의 check 는 부른 함수의 명제를 다시 보지 않는다."""

    WRONG = "  I1  result at most people"          # 식구가 하나면 몫이 둘이라 거짓이다
    NEW = ("function Same(people: People) : Count       uses Pantry  grammar: 2\nunapproved\n\nrequires\n  none\n\n"
           "gives\n  people\n\nalways\n  none")

    def chapter(self, box, snippet, claim):
        manifest = {"folders": {"ch15": {"feature": "place.goethe"}}}
        return lg.check_chapter("x.md", [{"starts": box[:9], "snippet": dict(base="ch15", **snippet)}], manifest,
                                text="```\n%s\n```\n\n검사: %s\n" % (box, claim))

    def test_check_names_the_file(self):
        put = {"file": "allowance.goethe", "replace": "  I1  result at most (people + 1)"}
        fails = "실패합니다(종료 코드 1). `함수 Allowance`"
        self.assertEqual(self.chapter(self.WRONG, dict(put, check="allowance.goethe"), fails), [])
        self.assertEqual(self.chapter(self.WRONG, put, "통과합니다(종료 코드 0)."), [])     # 적지 않으면 폴더의 feature 다

    def test_new_puts_a_file_that_was_not_there(self):
        new = {"file": "same.goethe", "whole": True, "new": True, "check": "same.goethe"}
        self.assertEqual(self.chapter(self.NEW, new, "통과합니다(종료 코드 0). `함수 Same`"), [])
        work = lg.Work("ch15")
        try:
            for snippet, piece in (
                    ({"file": "same.goethe", "whole": True}, "폴더 ch15 에 없습니다"),
                    ({"file": "place.goethe", "whole": True, "new": True}, "폴더 ch15 에 이미 있습니다"),
                    ({"file": "place.goethe", "append": True, "new": True}, "new 는 whole 과 함께만 적습니다")):
                with self.subTest(piece=piece):
                    self.assertIn(piece, lg.place(work, dict(base="ch15", **snippet), "x"))
        finally:
            work.close()

    def test_units_must_pass(self):
        folder = {"feature": "place.goethe", "exit": 0, "units": ["allowance.goethe", "left.goethe"]}
        self.assertEqual(lg.check_folders({"folders": {"ch15": folder}}), [])
        folder["units"] = ["allowance.goethe", "pantry.goethe"]     # 어휘 파일은 check 가 읽지 못한다
        got = lg.check_folders({"folders": {"ch15": folder}})
        self.assertEqual(len(got), 1, got)
        self.assertTrue(got[0].startswith("folders: ch15/pantry.goethe 의 check 종료 코드가 2 입니다 (적은 것은 0). "), got[0])

    def test_every_unit_in_the_example_folders_is_listed(self):
        """예시 폴더의 함수와 결정표 파일은 모두 units 에 든다. 빠지면 기능의 check 만으로는 그 명제를 보지 않는다."""
        for base, folder in lg.load_manifest()["folders"].items():
            path = os.path.join(lg.EXAMPLES, base)
            units = [n for n in sorted(os.listdir(path)) if n.endswith(".goethe")
                     and lg.read(os.path.join(path, n)).split()[0] in ("function", "decision")]
            with self.subTest(folder=base):
                self.assertEqual(units, folder.get("units", []))


class MarkdownTest(unittest.TestCase):
    def test_unknown_syntax_is_reported(self):
        md = lg.markdown_module()
        if md is None:
            self.skipTest("goethe-playground/press/markdown.py 가 없습니다")
        with self.assertRaises(md.MarkdownError):
            md.document(chapter_text().replace("이 장에서는", "[이 장]에서는", 1), extended=True)


class ListsTest(unittest.TestCase):
    def test_appendices_carry_the_checker_lists(self):
        self.assertEqual(lg.check_lists(), [])

    def test_proposed_syntax_is_caught(self):
        for text in ("  | 9 | Ready | Submit | always | same | nothing |",
                     "  | 8 | Paid | Cancel | handled by RefundOrder as RefundCancelRequested |",
                     "entity Stock (singular: stock, plural: stocks)", "  sku : Sku, each Sku: exactly 1 Stock, fixed",
                     "  reserved : Count, starts at 0, changed by StockReserved", "type Sku is name",
                     "event Submit(order : Order)", "constraint V1  for every stock in stocks: x"):
            self.assertTrue(any(p.search(text) for p in lg.PROPOSED), text)
        # 제안 2(within 의 단위)는 결정 88로 채택되어 목록에서 뺐다. 제안 5(either A or B)는 결정 97로 채택되어 2단계가 들였다.
        # 제안 3과 4는 그대로다(결정 89)
        for text in ("  L1  within 2 days of PickupNotice(basket): x", "  L1  within 172800 seconds of PickupNotice(basket): x",
                     "  | 8 | Paid | Cancel | handled by WalkIn |", "  I1  either (a equals 0) or (b equals 0)",
                     "type Kind is one of Dry, Cold"):      # 이름 붙은 열거 타입은 2단계가 들였다(15장)
            self.assertFalse(any(p.search(text) for p in lg.PROPOSED), text)

    def test_chapters_carry_no_unrejected_proposal(self):
        self.assertEqual(lg.check_proposals(lg.chapters()), [])


class CoverageTest(unittest.TestCase):
    def test_every_chapter_and_example_file_is_listed(self):
        self.assertEqual(lg.check_coverage(lg.load_manifest()), [])


if __name__ == "__main__":
    unittest.main()
