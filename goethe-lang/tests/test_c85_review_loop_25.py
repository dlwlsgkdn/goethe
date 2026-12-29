# -*- coding: utf-8 -*-
"""C-85 의 시험. 평가 반복 25바퀴의 오류 넷(결정 451)과, 한 번도 견주지 않은 always 의 문장에 증거를 주지 않는 것(결정 450).

  cd goethe-lang
  python3 -m unittest tests.test_c85_review_loop_25

출력째로 지키는 것은 적합성 사례 c85-* 이고, 여기서는 이웃한 꼴들과 다른 명령, 장부를 본다.
"""
import json
import os
import re
import unittest

from tests.test_c42_review_fixes import errors, read
from tests.test_c63_review_fixes import FIX
from tests.test_c78_review_loop_21 import Sample

LEDGER = ".goethe-evidence.json"


class Here(Sample):
    HOME, WORLD = os.path.join(FIX, "c85"), "small.world"

    def told(self, res):
        """(종료 코드, 오류마다 '파일:줄: 글')."""
        return res["exit"], [f"{os.path.basename(d['location']['file'] or '')}:{d['location']['line']}: {d['message']}" for d in errors(res)]

    def warned(self, res, code):
        return [(d["location"]["statement"], d["params"]["reason"]) for d in res["diagnostics"] if d["code"] == code]


class GluedWordsTest(Here):
    """결정 451의 1: 앞말만 보고 낱말이 끝났는지 보지 않던 자리들. 틀린 글을 받던 것을 막는다."""

    FOLDER = "phones"
    TABLE, ROW = ("|\n  requires checked\n", "|\n  %s\n"), "| 3 | Ring | ignored |"

    def table(self, words):
        return self.told(self.run_on("link.goethe", (self.TABLE[0], self.TABLE[1] % words)))

    def row(self, ending):
        return self.told(self.run_on("link.goethe", (self.ROW, f"| 3 | Ring | {ending} |")))

    def type_line(self, words):
        return self.told(self.run_on("link.goethe", files=[("phones.goethe", "one of offline, online", words)]))

    def test_one_of(self):
        for words in ("one offline, online", "one ofoffline, online"):
            with self.subTest(words=words):
                code, got = self.type_line(words)
                self.assertEqual((code, len(got)), (2, 1), got)     # 표를 탓하는 오류가 뒤따르지 않는다
                self.assertIn("phones.goethe:3", got[0])
                self.assertIn("one of 와 첫 값 사이에 빈칸이 없습니다", got[0])

    def test_one_of_as_before(self):
        for words in ("one of offline,online", "one   of   offline, online", "one of\toffline, online"):
            with self.subTest(words=words):
                self.assertEqual(self.type_line(words), (0, []))
        for words in ("one of", "one of,online", "one of offline online"):
            with self.subTest(words=words):
                code, got = self.type_line(words)
                self.assertEqual(code, 2)
                self.assertFalse(any("빈칸이 없습니다" in m for m in got), got)

    def test_table_requires(self):
        for words, fix in (("requireschecked", "requires checked"), ("requirestested", "requires tested"),
                           ("requireschecked, tested", "requires checked, tested")):
            with self.subTest(words=words):
                code, got = self.table(words)
                self.assertEqual((code, len(got)), (2, 1), got)
                self.assertIn("link.goethe:17", got[0])
                self.assertIn(f"'{fix}' 처럼 띄어 적습니다", got[0])
        self.assertEqual(self.table("requires  checked"), (0, []))

    def test_statement_requires(self):
        """표처럼 알린다. 예전에는 조건의 해석 오류였고, opaque 가정 아래에서는 가정의 글로 삼켰다."""
        for old, new in (("online\n      requires checked", "online\n      requireschecked"),
                         ("않는다\n", "않는다\n      requiresassumed\n")):
            with self.subTest(new=new):
                code, got = self.told(self.run_on("link.goethe", (old, new)))
                self.assertEqual((code, len(got)), (2, 1), got)
                self.assertIn("의 requires 뒤에 빈칸이 없습니다", got[0])

    def test_opaque_prose_is_free(self):
        """가정의 글에 requires 로 시작하는 다른 낱말이 있는 줄은 글이다."""
        self.assertEqual(self.told(self.run_on("link.goethe", ("않는다\n", "않는다\n      requirement 3\n"))), (0, []))

    def test_endings(self):
        for ending, words in (("impossible sinceA1", "impossible since"), ("handled byBed", "handled by"), ("handled bye", "handled by")):
            with self.subTest(ending=ending):
                code, got = self.row(ending)
                self.assertEqual((code, len(got)), (2, 1), got)
                self.assertIn(f"{words} 뒤에 빈칸이 없습니다", got[0])
        self.assertEqual(self.row("handled by  Bed"), (0, []))
        self.assertNotIn("빈칸이 없습니다", str(self.row("impossible since  A1")))     # 닿을 수 있다는 오류(1)만 남는다


class NamedLikeWordsTest(Here):
    """결정 451의 2: 낱말이 여럿인 타입은 선언한 이름으로 찾지 않는다."""

    FOLDER = "lamps"

    def renamed(self, command, names):
        """타입 one, yes, list 의 이름을 names 로 바꾼 사본에서 돌린 (종료 코드, 그 이름을 되돌린 글들)."""
        for fn in ("lamps.goethe", "small.world"):
            text = read(self.source(fn))
            for i, old in enumerate(("one", "yes", "list")):
                text = re.sub(rf"(?m)(^type |: |^  values )\b{old}\b(?! of| or)", rf"\g<1>@{i}", text)
            self.c.write(fn, re.sub(r"@(\d)", lambda m: names[int(m.group(1))], text))
        if os.path.exists(self.c.path(LEDGER)):
            os.remove(self.c.path(LEDGER))
        res = self.c.run(command, "turn.goethe", "--world", self.WORLD)
        return res["exit"], len(errors(res)), res

    def test_the_name_changes_nothing(self):
        for command in ("check", "questions", "expand"):
            want = self.renamed(command, ("Tone1", "Size1", "Gram1"))[:2]
            self.assertEqual(want, (0, 0))
            for names in (("one", "yes", "list"), ("list", "one", "yes"), ("no", "of", "or")):
                with self.subTest(command=command, names=names):
                    got = self.renamed(command, names)
                    self.assertEqual(got[:2], want, self.told(got[2]))

    def test_the_declared_name_still_reads(self):
        """그 이름 하나만 적은 타입은 전처럼 선언한 것이다."""
        code, got = self.told(self.run_on("turn.goethe", files=[("small.world", "extra Warm", "extra Red")]))
        self.assertEqual(code, 2)
        self.assertIn("필드 extra 의 값 Red", got[0])

    def test_an_entity_named_yes(self):
        text = read(self.source("lamps.goethe"))
        text = text.replace("type yes is one of Few, Many\n", "").replace("  kind   : yes\n", "").replace("entity Shop", "entity yes")
        self.c.write("lamps.goethe", text)
        self.c.write("small.world", read(self.source("small.world")).replace("  shop s1: Few x 1\n", "").replace("shop", "yes"))
        self.assertEqual(self.told(self.c.check("turn.goethe", "--world", self.WORLD)), (0, []))


class InlineValueTest(Here):
    """결정 451의 3: 정의의 결과 타입에 바로 적은 one of 의 값."""

    FOLDER = "boxes"

    def said(self, *edits):
        return self.told(self.run_on("fill.goethe", files=[("boxes.goethe", old, new) for old, new in edits]))

    def test_the_way_out_is_told(self):
        code, got = self.said()
        self.assertEqual((code, len(got)), (2, 1))
        self.assertIn("boxes.goethe:9", got[0])
        self.assertIn("'type <이름> is one of Few, Many' 로 이름을 붙여 선언하고", got[0])

    def test_the_way_out_works(self):
        text = read(self.source("boxes.goethe")).replace("type N is", "type Size is one of Few, Many\ntype N is")
        self.c.write("boxes.goethe", text.replace(": one of Few, Many", ": Size"))
        self.assertEqual(self.told(self.c.check("fill.goethe", "--world", self.WORLD)), (0, []))

    def test_other_names_as_before(self):
        for old, new in (("is Few", "is Nope"),):
            code, got = self.said((old, new))
            self.assertEqual((code, len(got)), (2, 1))
            self.assertIn("매개변수가 아닌 이름 Nope", got[0])
        code, got = self.said(("is Few", "is Red"))      # 어휘의 열거 값은 읽지만 결과 타입의 값이 아니다(결정 453, C-86. C-85 에서는 0)
        self.assertEqual((code, len(got)), (2, 1))
        self.assertIn("본문의 Red 은(는) 결과 타입 one of Few, Many 의 값(Few, Many)이 아닙니다", got[0])


class TakenNameTest(Here):
    """결정 451의 4: 엔티티의 소문자 이름과 같은 열거 값은 개체의 이름으로 먼저 읽힌다고 말한다."""

    FOLDER = "taken"
    SAYS = "lamp 은(는) 이 자리에서 {} 의 열거 값이 아니라 Lamp 개체의 이름으로 읽습니다"

    def test_every_place(self):
        row = [("lamp.shade equals dim |", "lamp.shade equals lamp |"), ("lamp.tint becomes red; lamp.shade", "lamp.tint becomes lamp; lamp.shade"),
               ("what: dim", "what: lamp"), ("lamp.shade equals dim |", "Pair(s: lamp) equals dim |")]
        names = ["lamp.shade", "Lamp.tint", "사건 Told 의 값 what", "함수 Pair 의 입력 s"]
        for (old, new), what in zip(row, names):
            with self.subTest(new=new):
                code, got = self.told(self.run_on("turn.goethe", (old, new)))
                self.assertEqual(code, 2)
                self.assertTrue(all(self.SAYS.format(what) in m for m in got), got)

    def test_in_a_definition(self):
        code, got = self.told(self.run_on("turn.goethe", files=[("lamps.goethe", "is lamp.tint equals red", "is lamp.tint equals lamp")]))
        self.assertEqual((code, len(got)), (2, 1))
        self.assertIn("lamps.goethe:9", got[0])
        self.assertIn(self.SAYS.format("lamp.tint"), got[0])

    def test_where_the_name_is_free(self):
        """선언은 막지 않는다. 개체를 다른 이름으로 부르는 자리와 is one of 의 목록에서는 그 값이다."""
        self.assertEqual(self.told(self.run_on("turn.goethe")), (0, []))
        self.assertEqual(self.told(self.run_on("turn.goethe", ("x.tint is one of red, lamp", "either (x.tint equals lamp) or (x.tint equals red)"))), (0, []))

    def test_other_kinds_as_before(self):
        code, got = self.told(self.run_on("turn.goethe", ("lamp.shade equals dim |", "lamp.shade equals 3 |")))
        self.assertEqual(code, 2)
        self.assertIn("종류가 달라 견줄 수 없습니다", got[0])


class NeverComparedTest(Here):
    """결정 450: 한 번도 견주지 않은 always 의 문장에는 checked 증거를 남기지 않고, check 가 알린다."""

    FOLDER, CODE = "marks", "statement-uncompared"
    FIRST = "for every card in cards: whenever card.marks equals 9: card.marks equals 1"

    def statement(self, text, world=("", "")):
        """I1 을 text 로 바꾼 card_mark 의 check 결과에서 (종료 코드, I1 이 증거를 얻었는가, I1 의 알림)."""
        res = self.run_on("card_mark.goethe", (self.FIRST, text), files=[("small.world", *world)] if world[0] else [])
        got = dict(self.warned(res, self.CODE))
        self.assertEqual("I1" in got, "I1" not in (res["evidence"] or {"statements": []})["statements"])
        return res["exit"], "I1" not in got, got.get("I1")

    def test_the_gates(self):
        """바깥의 for every 와 whenever 를 지나 뒤의 조건을 한 번이라도 계산했으면 견준 것이다."""
        whenever, every = "이 범위에서는 whenever 의 조건이 참인 때가 없었습니다", "이 범위에는 for every 로 볼 것이 없었습니다"
        for text, compared, why in (
                (self.FIRST, False, whenever),
                ("for every card in cards: whenever card.marks equals 0: card.marks at most 1", True, None),
                ("for every crate in crates: crate.held at most 5", False, every),
                ("whenever (count of Mark(c1)) at least 1: for every crate in crates: crate.held at most 5", False, every),
                ("for every card in cards: whenever card.marks equals 0: (whenever card.marks equals 9: card.marks equals 1)", False, whenever),
                ("for every card in cards: for every crate in crates: crate.held at most card.marks", False, every),
                ("(count of Mark(c1)) at most 9", True, None)):
            with self.subTest(text=text):
                self.assertEqual(self.statement(text), (0, compared, why))

    def test_a_part_is_enough(self):
        """안쪽의 and, either 의 일부만 계산된 문장은 견준 것으로 센다(가장 좁은 꼴)."""
        for text in ("for every card in cards: either (card.marks at most 5) or (card.marks equals 9)",
                     "for every card in cards: (card.marks at most 5) and (whenever card.marks equals 9: card.marks equals 1)",
                     "for every card in cards: not (card.marks equals 9)",
                     "for every card in cards: card.marks equals 9 exactly when card.marks at least 6"):
            with self.subTest(text=text):
                self.assertEqual(self.statement(text), (0, True, None))

    def test_a_wider_world(self):
        """범위가 그 경우를 담으면 전과 같다. 깨지는 문장은 견준 것이다."""
        world = ("card c1: marks 0", "card c1: marks 9")
        res = self.run_on("card_mark.goethe", (self.FIRST, self.FIRST.replace("equals 1", "at least 1")), ("card.marks at most 5", "card.marks at most 9"),
                          files=[("small.world", *world)])
        self.assertEqual((res["exit"], res["evidence"]["statements"]), (0, ["reactions", "I1", "I3"]))
        res = self.run_on("card_mark.goethe", files=[("small.world", *world)])
        self.assertEqual(res["exit"], 1)
        self.assertNotIn("I1", dict(self.warned(res, self.CODE)))

    def test_json_keeps_its_shape(self):
        res = self.run_on("card_mark.goethe")
        self.assertEqual((res["format"], res["exit"], res["exploration"]["invariants"]), (4, 0, 3))
        self.assertEqual(res["evidence"]["statements"], ["reactions", "I3"])
        self.assertEqual([i for i, _ in self.warned(res, self.CODE)], ["I1", "I2"])

    def test_units(self):
        whenever, none = "값을 내는 열거한 입력에서는 whenever 의 조건이 참인 때가 없었습니다", "값을 내는 열거한 입력이 없습니다"
        res = self.run_on("half.goethe")
        self.assertEqual((res["exit"], res["evidence"]["statements"], res["always"]["statements"]), (0, ["I2"], 2))
        self.assertEqual(self.warned(res, self.CODE), [("I1", whenever)])
        res = self.run_on("half.goethe", ("whenever n at least 5: result equals 0", "whenever n at least 4: result equals 4"))
        self.assertEqual((res["evidence"]["statements"], self.warned(res, self.CODE)), (["I1", "I2"], []))
        res = self.run_on("never.goethe")
        self.assertEqual((res["exit"], res["evidence"]["statements"], self.warned(res, self.CODE)), (0, [], [("I1", none)]))

    def test_citations_as_before(self):
        """견주지 않은 문장을 since 로 인용하는 자리의 판정은 그대로다. 그 값은 탐색이 따로 본다."""
        rows = ("  | 1 | Mark | any  | card.marks becomes 0 | nothing |",
                "  | 1 | Mark | card.marks at most 0 | card.marks becomes (card.marks + 1) since I1 | nothing |\n"
                "  | 2 | Mark | card.marks at least 1 | card.marks becomes 0 | nothing |")
        self.assertEqual(self.told(self.run_on("card_mark.goethe", rows)), (0, []))
        res = self.c.run("audit", "card_mark.goethe", "--world", self.WORLD)
        self.assertIn({"places": ["reactions #1 의 marks"], "refs": ["I1"], "how": "explored"}, res["reliance"]["since"])

    def test_the_other_command_is_as_before(self):
        """questions 의 "이 범위에서 비활성"은 변이를 기각하지 못했다는 말이다. 견준 문장도 비활성일 수 있고, 뜻이 다르므로 글도 다르다."""
        res = self.c.run("questions", "card_mark.goethe", "--world", self.WORLD)
        self.assertEqual(res["exit"], 0)
        self.assertEqual(self.warned_ids(res, "statement-inactive"), ["I1", "I2", "I3"])
        self.assertEqual(self.warned(res, self.CODE), [])

    def warned_ids(self, res, code):
        return [d["location"]["statement"] for d in res["diagnostics"] if d["code"] == code]


class LedgerTest(Here):
    """결정 450: 장부와 감사."""

    FOLDER = "marks"
    WHY = "check 가 이 문장을 한 번도 견주지 않습니다"

    def items(self, name):
        with open(self.c.path(LEDGER), encoding="utf-8") as fh:
            return {sid: sorted(got) for sid, got in json.load(fh)[name]["items"].items()}

    def audit(self, feature):
        res = self.c.run("audit", feature, "--world", self.WORLD)
        rows = {r["statement"]: (r["status"], (r["diagnostic"] or {"message": ""})["message"]) for r in res["rows"]}
        return res["exit"], rows, [d["params"]["reason"] for d in res["voids"]]

    def old(self):
        self.c.write(LEDGER, read(os.path.join(self.HOME, "old_ledger", LEDGER)))

    def test_the_audit_after_the_check(self):
        for feature, idle, fine in (("card_mark.goethe", ["I1", "I2"], ["reactions", "I3"]), ("half.goethe", ["I1"], ["I2"]),
                                    ("never.goethe", ["I1"], [])):
            with self.subTest(feature=feature):
                self.run_on(feature)
                code, rows, voids = self.audit(feature)
                self.assertEqual((code, voids), (1, []))
                self.assertEqual([s for s, (st, m) in rows.items() if st == "unmet" and self.WHY in m], idle)
                self.assertEqual([s for s, (st, _) in rows.items() if st == "met"], fine)

    def test_an_old_ledger(self):
        """옛 검사기가 적은 checked 는 그 까닭으로 무효다. 구현이 달라졌다거나 결과가 다르다고 하지 않는다."""
        self.old()
        for feature, idle in (("card_mark.goethe", "I1, I2"), ("half.goethe", "I1"), ("never.goethe", "I1")):
            with self.subTest(feature=feature):
                code, rows, voids = self.audit(feature)
                self.assertEqual((code, voids), (1, [f"다시 돌렸더니 한 번도 견주지 않는 문장입니다 ({idle})"]))
                self.assertIn(self.WHY, rows["I1"][1])

    def test_the_check_clears_it(self):
        self.old()
        self.assertIn("I1", self.items("CardMark"))
        for feature, name, left in (("card_mark.goethe", "CardMark", ["reactions", "I3"]), ("half.goethe", "Half", ["I2"]),
                                    ("never.goethe", "Never", [])):
            with self.subTest(feature=feature):
                self.c.check(feature, "--world", self.WORLD)
                self.assertEqual(sorted(self.items(name)), sorted(left))
                self.assertEqual(self.audit(feature)[2], [])

    def test_no_ledger_for_nothing(self):
        """견준 명제가 하나도 없는 단위는 장부를 새로 만들지 않는다."""
        self.run_on("never.goethe")
        self.assertFalse(os.path.exists(self.c.path(LEDGER)))

    def test_without_a_check(self):
        """check 를 돌린 적이 없으면 지금처럼 요구한 증거가 없다고만 한다."""
        code, rows, _ = self.audit("card_mark.goethe")
        self.assertEqual((code, rows["I1"]), (1, ("unmet", "I1: 요구한 증거 checked 이(가) 없습니다")))


if __name__ == "__main__":
    unittest.main()
