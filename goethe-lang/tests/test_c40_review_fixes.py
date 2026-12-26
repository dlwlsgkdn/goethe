# -*- coding: utf-8 -*-
"""평가 반복 1바퀴의 반영(C-40). 프로젝트 세션이 main 5b4a7fb(goethe-lang 0.2.31)에서 한 평가의 발견 아홉.

  cd goethe-lang
  python3 -m unittest tests.test_c40_review_fixes

검사기의 다섯(발견 1~4, 10)은 그 입력이 Traceback 이나 엉뚱한 안내가 아니라 오류 한 줄(발견 1은 통과)이 되는지 본다.
발견 2~4를 고치며 변이로 훑어 찾은 같은 꼴의 죽음(이름이 없는 vocabulary 줄, 'since:', event 로 시작하는 다른 머리)도
함께 본다. 문서의 넷(발견 5~8)은 그 글이 고치기 전의 어긋남으로 돌아가면 실패한다. 출력째로 지키는 것은 적합성 사례
c40-* 이다. 발견의 글은 docs/reviews/2026-12-06-review-loop-1.md 에 있다.
"""
import os
import re
import shutil
import sys
import tempfile
import unittest

from tests import conformance

sys.path.insert(0, conformance.PROTOTYPE)

from goethe_lang import cli  # noqa: E402

DOCS = os.path.join(conformance.GOETHE_LANG, "docs")
FIX37 = os.path.join(conformance.GOETHE_LANG, "tests", "fixtures", "c37")


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


class Copy:
    """예시 파일의 사본을 임시 폴더에 두고 한 군데를 바꿔 check 를 돌린다. 원본은 건드리지 않는다."""

    def __init__(self, test, names, src=conformance.PROTOTYPE):
        self.dir = tempfile.mkdtemp(prefix="goethe-c40-")
        test.addCleanup(shutil.rmtree, self.dir, True)
        for fn in names:
            shutil.copy(os.path.join(src, fn), self.dir)

    def edit(self, name, old, new):
        path = os.path.join(self.dir, name)
        text = read(path)
        assert text.count(old) == 1, (name, old)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text.replace(old, new))
        return self

    def check(self, feature):
        """check 의 결과(result 의 꼴). 검사기가 메시지를 달지 못한 예외는 internal-error 로 들어온다."""
        return cli.run(["check", os.path.join(self.dir, feature)])


ORDER = ("place_order.goethe", "commerce.goethe", "small.world")


def codes(res):
    return [d["code"] for d in res["diagnostics"] if d["severity"] == "error"]


class ReadingCrashTest(unittest.TestCase):
    """발견 1~4와 그 이웃. 고치기 전에는 발견 1이 vocabulary-not-found, 나머지가 internal-error 였다."""

    def order(self):
        return Copy(self, ORDER)

    def test_feature_name_ending_with_uses(self):
        """발견 1: 첫 줄의 uses 를 낱말 안에서 찾지 않는다. 이름이 uses 그 자체여도 어휘는 이름 뒤의 uses 다."""
        for name in ("Bonuses", "uses"):
            with self.subTest(name=name):
                c = self.order().edit("place_order.goethe", "feature PlaceOrder ", f"feature {name} ")
                res = c.check("place_order.goethe")
                self.assertEqual(res["exit"], 0, res["diagnostics"])

    def test_opaque_emit_without_an_event(self):
        """발견 2: opaque 가정의 if broken 에서 emit 뒤에 사건 이름이 없으면 broken-action 이다."""
        for broken in ("emit", "emit AssumptionAlert, emit", "emitAssumptionAlert"):
            with self.subTest(broken=broken):
                c = self.order().edit("place_order.goethe", "      if broken: emit AssumptionAlert\n      requires assumed",
                                      f"      if broken: {broken}\n      requires assumed")
                res = c.check("place_order.goethe")
                self.assertEqual(codes(res), ["broken-action"])
                self.assertEqual(res["diagnostics"][0]["location"]["statement"], "A2")

    def test_opaque_if_broken_reads_only_drop_and_emit(self):
        """발견 2의 고침은 emit 의 이름만 보았고 opaque 가정의 다른 낱말은 말없이 버렸다. C-64 부터 그 글도 같은 오류다(결정 336)."""
        c = self.order().edit("place_order.goethe", "      if broken: emit AssumptionAlert\n      requires assumed",
                              "      if broken: emit AssumptionAlert, page the operator\n      requires assumed")
        res = c.check("place_order.goethe")
        self.assertEqual((res["exit"], codes(res)), (2, ["broken-action"]))
        self.assertEqual(res["diagnostics"][0]["params"]["text"], "page the operator")

    def test_since_without_a_basis(self):
        """발견 3과 그 이웃: 근거를 적지 않은 since(since:, 붙여 쓴 since 도)는 오류 한 줄이다. 1단계의 사부터 예시는 새 꼴이고
        새 꼴의 since 는 식의 꼬리라(부록의 expr), 같은 줄에 붙여도 다음 줄에 따로 적어도 정의의 식을 읽는 expr-syntax 다.
        옛 꼴의 since 줄을 따로 읽던 define-form 은 옛 꼴이 grammar-form 이 되어 닿지 않는다."""
        base = "  is (stock.on_hand - stock.reserved) since PlaceOrder.I1 "
        for since in ("since", "since:", "sinceX"):
            for gap in (" ", "\n  "):
                with self.subTest(since=since, gap=gap):
                    c = self.order().edit("commerce.goethe", base,
                                          "  is (stock.on_hand - stock.reserved)" + gap + since + " ")
                    res = c.check("place_order.goethe")
                    self.assertEqual(codes(res), ["expr-syntax"])
                    self.assertEqual(res["diagnostics"][0]["location"]["line"], 35)

    def test_malformed_event_head(self):
        """발견 4와 그 이웃: 꼴이 틀린 event 머리는 오류 한 줄이다. 1단계의 사부터 예시는 새 꼴이고, 새 꼴의 어휘는 머리를
        첫 낱말로 가른다. 그래서 event 낱말로 시작하지만 꼴이 틀린 머리는 event-form, 첫 낱말이 event 가 아닌 머리
        (eventually, 붙여 쓴 event, event:)는 vocab-head 다(옛 꼴에서는 모두 event-form 이었다)."""
        for head, code in (("eventually RefundTimeout(refund)", "vocab-head"),
                           ("eventRefundTimeout(refund)", "vocab-head"),
                           ("event (refund)", "event-form"),
                           ("event:", "vocab-head")):
            with self.subTest(head=head):
                c = self.order().edit("commerce.goethe", "event RefundTimeout(refund)", head)
                res = c.check("place_order.goethe")
                self.assertEqual(codes(res), [code])
                self.assertEqual(res["diagnostics"][0]["location"]["line"], 78)

    def test_vocabulary_head_without_a_name(self):
        """발견 4의 이웃(변이로 찾음): 어휘 안의 이름 없는 vocabulary 줄은 vocabulary-form 이다. 붙여 쓴 vocabularyX 는
        새 꼴에서 머리 낱말이 아니라 vocab-head 다(1단계의 사부터 예시가 새 꼴. 옛 꼴에서는 vocabulary-form)."""
        for head, code in (("vocabulary", "vocabulary-form"), ("vocabularyX", "vocab-head")):
            with self.subTest(head=head):
                c = self.order().edit("commerce.goethe", "event RefundTimeout(refund)",
                                      f"event RefundTimeout(refund)\n{head}")
                res = c.check("place_order.goethe")
                self.assertEqual(codes(res), [code])

    def test_old_shapes_still_read_as_before(self):
        """고침은 죽던 자리만 막는다. 예시 파일들은 그대로 통과한다."""
        for feature, world in (("place_order.goethe", None), ("lend_book.goethe", "library.world")):
            with self.subTest(feature=feature):
                argv = ["check", os.path.join(conformance.PROTOTYPE, feature)]
                if world:
                    argv += ["--world", os.path.join(conformance.PROTOTYPE, world)]
                ledger = os.path.join(conformance.PROTOTYPE, ".goethe-evidence.json")
                before = read(ledger) if os.path.exists(ledger) else None
                try:
                    res = cli.run(argv)
                finally:   # check 는 예시 폴더의 장부에 쓴다. 시험이 저장소의 장부를 바꾸지 않게 되돌린다
                    if before is None:
                        if os.path.exists(ledger):
                            os.remove(ledger)
                    else:
                        with open(ledger, "w", encoding="utf-8") as fh:
                            fh.write(before)
                self.assertEqual(res["exit"], 0, res["diagnostics"])


class EitherTest(unittest.TestCase):
    """발견 10: 새 꼴의 either … or 를 호출로 읽어 인자에 이름을 붙이라고 안내하지 않는다. 2단계의 라부터 괄호로 묶은
    either … or 는 받는다(tests/test_c54_expr). 그 전에는 둘 다 "either … or 는 아직 받지 않는 꼴임"이었다."""

    def run_with(self, stmt):
        c = Copy(self, ("wallet.goethe", "vend.goethe", "small.world"), FIX37)
        c.edit("vend.goethe", "      requires checked\n\nwithin",
               f"      requires checked\n  I9  for every machine in machines: {stmt}\n      requires checked\n\nwithin")
        return c.check("vend.goethe")

    def test_either_is_not_read_as_a_call(self):
        res = self.run_with("either (machine.credit at most 3000) or (machine.credit equals 0)")
        self.assertEqual(codes(res), [], res["diagnostics"])
        for stmt, why in (("either machine.credit at most 3000 or machine.credit equals 0",
                           "either … or 의 두 항은 괄호로 묶은 조건이나 not 이고"),
                          ("machine.credit equals either (machine.credit) or (machine.price)",
                           "either … or 는 조건 자리에서 'either <묶음> or <묶음>' 으로 씀")):
            with self.subTest(stmt=stmt):
                res = self.run_with(stmt)
                self.assertEqual(codes(res), ["expr-syntax"])
                msg = res["diagnostics"][0]["message"]
                self.assertIn(why, msg)
                self.assertNotIn("인자에 이름이 필요함", msg)

    def test_other_calls_keep_their_guidance(self):
        """either 가 아닌 호출의 위치 인자는 지금처럼 positional 안내다. 뒤에 or 가 없는 either 호출은 C-59(PR #205 의
        남은 질문 12, 결정 310)부터 either-form 의 글이다(예전에는 positional 안내). 판정은 그대로 expr-syntax 다."""
        for stmt, why in (("change_due(machine) at most 3000", "인자에 이름이 필요함"),
                          ("either(machine) at most 3000", "either … or 는 조건 자리에서 'either <묶음> or <묶음>' 으로 씀")):
            with self.subTest(stmt=stmt):
                res = self.run_with(stmt)
                self.assertEqual(codes(res), ["expr-syntax"])
                self.assertIn(why, res["diagnostics"][0]["message"])

    def test_either_and_or_as_names_still_read(self):
        """고침은 이미 받지 않던 식의 안내만 바꾼다. either 와 or 를 이름(양화의 변수)으로 쓴 식은 받던 대로 받는다
        (PR 전 독립 검토가 찾은 것. 처음 고침은 뒤에 or 가 있기만 하면 막았다)."""
        res = self.run_with("for every either in machines: (either.credit at most 3000) and "
                            "(machine.credit at most 3000)")
        self.assertEqual(codes(res), [], res["diagnostics"])
        res = self.run_with("for every either in machines: for every or in machines: "
                            "(either.credit at most 3000) and (or.credit at most 3000)")
        self.assertEqual(codes(res), [], res["diagnostics"])


def section(text, start, end):
    i = text.index(start)
    j = text.index(end, i + len(start))
    return text[i:j]


def code_blocks(text):
    return re.findall(r"^```\n(.*?)^```", text, re.S | re.M)


class GuideHumanTest(unittest.TestCase):
    """발견 5: guide-human.md §4 의 머리 문장이 아래 표와 맞는다."""

    def test_lead_sentence_says_one_meaning_and_no_word_has_two(self):
        part = section(read(os.path.join(DOCS, "guide-human.md")), "## 4. ", "\n## 5. ")
        lead = part.split("\n\n")[1]
        rows = re.findall(r"^\| `([^`]+)` \(([^)]+)\) \|", part, re.M)
        seen = {}
        for word, place in rows:
            seen.setdefault(word, set()).add(place)
        twice = sorted(w for w, places in seen.items() if len(places) > 1)
        # 자리마다 뜻이 달라 표가 따로 적던 단어는 `always` 하나였고, when 칸의 `always` 가 `any` 가 되면서 없어졌다(PG-21).
        # 다시 생기면 머리 문장도 다시 본다. 머리 문장은 표에 없는 `requires`(증거와 함수의 절)를 예로 든다
        self.assertEqual(twice, [])
        self.assertIn("뜻이 하나입니다(쓰인 자리가 같으면)", lead)
        self.assertIn("예를 들어 `requires`는", lead)


class ProposalTest(unittest.TestCase):
    """발견 6~8: 제안 문서 docs/proposals/goethe-2-core-grammar.md 의 예와 단계."""

    @classmethod
    def setUpClass(cls):
        cls.text = read(os.path.join(DOCS, "proposals", "goethe-2-core-grammar.md"))

    def test_audit_example_evidence_is_required_by_the_statements(self):
        """발견 6: 9절의 audit 예가 충족으로 보이는 문장은 8절의 예에서 그 증거를 requires 로 적는다."""
        audit = section(self.text, "### audit는 믿는 것을", "다음 여덟 가지는")
        lines = re.findall(r"^(\w+)\.(I\d+)\s+(.+?)\s{2,}충족$", audit, re.M)
        self.assertEqual([(u, i) for u, i, _ in lines], [("Vend", "I1"), ("Vend", "I2")])
        block = next(b for b in code_blocks(self.text) if b.startswith("feature Vend "))
        always = block.split("\nalways\n", 1)[1].split("\nwithin\n", 1)[0]
        stmts = re.split(r"^  (?=I\d+ )", always, flags=re.M)
        need = {}
        for s in stmts:
            m = re.match(r"(I\d+) ", s)
            if m:
                r = re.search(r"^\s+requires (.+)$", s, re.M)
                need[m.group(1)] = {x.strip() for x in r.group(1).split(",")} if r else set()
        for unit, sid, evidence in lines:
            got = {re.sub(r" up to \w+$", "", x.strip()) for x in evidence.split(",")}
            self.assertLessEqual(got, need[sid], sid)

    def test_stage_two_examples_use_no_records_or_text(self):
        """발견 7: 2단계의 예제와 완료 조건은 레코드와 글을 쓰는 예제(쿠폰 할인, FizzBuzz)를 두지 않는다."""
        records = set(re.findall(r"^record (\w+)", self.text, re.M))
        texts = set(re.findall(r"^type (\w+)\s+is text\b", self.text, re.M))
        label = {"Discount": "쿠폰 할인", "FizzBuzz": "FizzBuzz", "Divide": "나눗셈", "ToFahrenheit": "온도 변환",
                 "Shipping": "Shipping"}
        later = set()
        for b in code_blocks(self.text):
            m = re.match(r"(?:decision|function) (\w+)\(([^)]*)\) : (\w+)", b)
            if not m or m.group(1) not in label:
                continue
            types = {t.strip().split(":")[1].strip() for t in m.group(2).split(",")} | {m.group(3)}
            if types & records or "text of" in b or '"' in b:
                later.add(label[m.group(1)])
        self.assertEqual(later, {"쿠폰 할인", "FizzBuzz"})
        rows = {r[0]: r[2] for r in re.findall(r"^\| ([1-4]) \| (.+?) \| (.+?) \| .+ \|$",
                                                section(self.text, "### 옮기는 차례", "## 16."), re.M)}
        stage3 = section(self.text, "### 17.3 ", "### 17.4 ")
        done3 = stage3.split("- **완료 조건.**", 1)[1]
        passes3 = [s for s in re.split(r"(?<=다\.) ", done3) if "통과합니다" in s]
        stage5 = section(self.text, "### 17.5 ", "### 17.6 ")
        done5 = stage5.split("- **완료 조건.**", 1)[1]
        for name in later:
            self.assertNotIn(name, rows["2"])
            self.assertIn(name, rows["4"])
            for s in passes3:
                self.assertNotIn(name, s)
            self.assertIn(name, done5)

    def test_boundary_report_example_matches_the_world(self):
        """발견 8: 12절의 경계 보고 예가 shop_small 이 열거한 값을 빠졌다고 하면, 다른 범위의 본보기라고 적는다."""
        part = section(self.text, "## 12. 범위 파일", "### 범위가 작아서")
        world = next(b for b in code_blocks(part) if b.startswith("world shop_small"))
        listed = {}
        for name, vals in re.findall(r"^\s+values\s+(\w+): (.+)$", world, re.M):
            listed[name] = {v.strip() for v in vals.split(",")}
        before, report = re.search(r"\n\n([^\n]*)\n\n```\n(경계 .*?)```", part, re.S).groups()
        claims = re.findall(r"^경계\s+(\w+): ([\d, ]+?) 이 범위에 없습니다", report, re.M)
        self.assertTrue(claims)
        listed_anyway = [(n, v) for n, vs in claims for v in vs.split(", ") if v in listed.get(n, set())]
        if listed_anyway:
            self.assertIn("열거하지 않는 범위", before)
            self.assertIn("shop_small", before)


if __name__ == "__main__":
    unittest.main()
