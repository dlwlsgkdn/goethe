# -*- coding: utf-8 -*-
"""goethe 2 1단계의 바: 이전 도구(C-37 바).

  cd goethe-lang
  python3 -m unittest tests.test_c37_migrate

제안 문서 docs/proposals/goethe-2-core-grammar.md 17.2의 할 일 10을 본다. 도구 tools/migrate_stage1.py 는 옛 꼴의 어휘,
기능, 범위, 로그를 1단계의 꼴(grammar: 2)로 옮기고, 옮기지 못하는 곳은 지어내지 않고 사람에게 넘긴다. 사람이 정할 새 값
(수 타입의 위 한계, bound 줄, 처음 값)은 파일에 넣지 않고 초안과 함께 보고에 따로 드러낸다(결정 128). 승인 기록과 기능의
approved: 줄은 고치지 않는다(결정 127, 141). 도구는 원본을 고치지 않고 --out 의 폴더에만 쓴다.

시험 자료는 tests/fixtures/c37-migrate/ 의 옛 꼴 한 벌(shop.goethe, take.goethe, small.world, log_ok.jsonl,
log_lines.jsonl)이고, 도구가 내야 할 꼴은 그 아래 expected/ 에 있다. 이 단위는 저장소의 파일에 도구를 돌려 고치지 않는다
(그것은 사의 몫). 저장소의 옛 꼴 파일에는 고치지 않는 미리 보기(--out 없음)로만 돌려 멈추지 않는지 본다.
"""
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
GOETHE_LANG = os.path.dirname(HERE)
TOOL = os.path.join(GOETHE_LANG, "tools", "migrate_stage1.py")
FIX = os.path.join(HERE, "fixtures", "c37-migrate")
EXPECTED = os.path.join(FIX, "expected")
OLD_FILES = ["shop.goethe", "take.goethe", "small.world", "log_ok.jsonl", "log_lines.jsonl"]

sys.path.insert(0, os.path.join(GOETHE_LANG, "tools"))
sys.path.insert(0, os.path.join(GOETHE_LANG, "prototype"))
import migrate_stage1 as tool  # noqa: E402
from goethe_lang import syntax  # noqa: E402
from goethe_lang.errors import GoetheError  # noqa: E402


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def snapshot(d):
    """폴더 안의 모든 파일 → 바이트(원본을 고치지 않았는지 견줄 때)."""
    out = {}
    for root, _, names in os.walk(d):
        for n in names:
            p = os.path.join(root, n)
            with open(p, "rb") as fh:
                out[os.path.relpath(p, d)] = fh.read()
    return out


def run_tool(*argv, cwd=None):
    """도구를 따로 띄워 돌린다(종료 코드, 표준 출력과 표준 오류)."""
    env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run([sys.executable, TOOL] + list(argv), cwd=cwd, capture_output=True, text=True,
                       encoding="utf-8", env=env)
    return p.returncode, p.stdout + p.stderr


def run_json(*argv):
    """도구를 이 프로세스에서 돌려 JSON 보고를 받는다(종료 코드, 보고)."""
    buf = io.StringIO()
    with redirect_stdout(buf), redirect_stderr(io.StringIO()):
        code = tool.main(list(argv) + ["--json"])
    return code, json.loads(buf.getvalue())


class Workdir(unittest.TestCase):
    """시험마다 옛 꼴의 시험 자료를 임시 폴더(src)에 복사하고, 출력 폴더(out)를 따로 둔다."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="goethe-c37-migrate-")
        self.src = os.path.join(self.tmp, "src")
        self.out = os.path.join(self.tmp, "out")
        os.makedirs(self.src)
        for n in OLD_FILES:
            shutil.copy(os.path.join(FIX, n), os.path.join(self.src, n))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def files(self, **texts):
        """src 에 파일을 더하거나 바꾼다(이름 → 내용)."""
        for name, text in texts.items():
            write(os.path.join(self.src, name.replace("__", ".")), text)


class OutputTest(Workdir):
    """옛 꼴 한 벌을 옮긴 출력이 expected/ 와 같다."""

    def test_out_matches_expected(self):
        code, out = run_tool(self.src, "--out", self.out)
        self.assertEqual(code, 1, out)      # 사람이 정할 값과 넘긴 곳이 있으므로 1
        for n in ("shop.goethe", "take.goethe", "small.world", "log_ok.jsonl"):
            self.assertEqual(read(os.path.join(self.out, n)), read(os.path.join(EXPECTED, n)), n)
        # 줄마다 내보낸 사건의 줄이 있는 로그는 옮기지 않는다(PR #174 의 남은 질문 (2)의 1)
        self.assertFalse(os.path.exists(os.path.join(self.out, "log_lines.jsonl")))

    def test_sources_are_not_changed(self):
        before = snapshot(self.src)
        run_tool(self.src, "--out", self.out)
        run_tool(self.src)
        self.assertEqual(snapshot(self.src), before)

    def test_dry_run_writes_nothing(self):
        code, out = run_tool(self.src)
        self.assertEqual(code, 1, out)
        self.assertFalse(os.path.exists(self.out))
        self.assertEqual(sorted(os.listdir(self.src)), sorted(OLD_FILES))
        for title in ("사람이 정할 새 값", "사람에게 넘긴 곳", "기계적으로 더한 받는 사건의 선언"):
            self.assertIn(title, out)

    def test_out_inside_sources_is_refused(self):
        code, out = run_tool(self.src, "--out", self.src)
        self.assertEqual(code, 2, out)
        self.assertEqual(sorted(os.listdir(self.src)), sorted(OLD_FILES))

    def test_old_forms_still_read_and_check(self):
        """도구는 검사기를 고치지 않는다. 옛 꼴은 그대로 읽고, 원본의 판정도 그대로다."""
        vocab, feat, world = syntax.load(os.path.join(self.src, "take.goethe"))
        self.assertEqual((vocab.grammar, feat.grammar), (1, 1))

    def test_expected_reads_as_new_form_once_values_are_filled(self):
        """출력에 사람이 정할 값(위 한계)을 채우면 새 꼴의 검사기가 읽는다."""
        run_tool(self.src, "--out", self.out)
        path = os.path.join(self.out, "shop.goethe")
        text = read(path)
        for line in ("type Money is integer KRW, at least 0, step 1", "type Count is integer, at least 0"):
            self.assertIn(line + "\n", text)    # 도구는 위 한계를 채우지 않는다
        write(path, text.replace("at least 0, step 1\n", "at least 0, step 1, at most 1000\n")
              .replace("type Count is integer, at least 0\n", "type Count is integer, at least 0, at most 10\n"))
        vocab, feat, world = syntax.load(os.path.join(self.out, "take.goethe"))
        self.assertEqual((vocab.grammar, feat.grammar), (2, 2))
        self.assertTrue(feat.new_table)
        self.assertEqual([u["text"] for r in feat.rows if r.get("form") == 2 for u in r["does"]],
                         ["order.total increases by 10 since guard"])
        self.assertIsNone(vocab.events["Charged"]["effect"])     # 대상 자신의 필드를 바꾸는 효과는 행으로 갔다
        self.assertIsNotNone(vocab.events["Reserved"]["effect"])   # 다른 엔티티에 주는 효과는 어휘에 남는다(결정 112)
        self.assertEqual(vocab.changes, {("Order", "total"), ("Stock", "reserved")})


class ReportTest(Workdir):
    """보고의 세 갈래: 사람이 정할 새 값, 사람에게 넘긴 곳, 기계적으로 더한 받는 사건의 선언."""

    def setUp(self):
        super().setUp()
        self.code, self.rep = run_json(self.src)

    def test_human_values_have_drafts_but_are_not_written(self):
        got = {(h["file"], h["line"], h["what"], h["place"]): h["draft"] for h in self.rep["human_values"]}
        self.assertEqual(got[("shop.goethe", 4, "upper", "type Money")], "95")
        self.assertEqual(got[("shop.goethe", 5, "upper", "type Count")], "3")
        self.assertEqual({k[3] for k in got if k[2] == "bound"}, {"Order.total", "Stock.reserved"})
        self.assertEqual({k[0] for k in got if k[2] == "bound"}, {"small.world"})    # bound 줄은 범위에 적음
        self.assertEqual({v for k, v in got.items() if k[2] == "bound"}, {None})     # bound 줄의 초안은 없음
        for h in self.rep["human_values"]:
            self.assertTrue(h["basis"], h)

    def test_added_declarations_are_listed(self):
        got = [(a["file"], a["text"]) for a in self.rep["added_declarations"]]
        self.assertEqual(got, [("shop.goethe", "event Submit(order)"), ("shop.goethe", "event Pay(order)")])
        self.assertTrue(all("Take" in a["basis"] for a in self.rep["added_declarations"]))

    def test_handed_over_log(self):
        """시험 자료에서 넘기는 곳은 줄마다 내보낸 사건의 로그 줄 하나뿐이다."""
        got = [(h["file"], h["line"]) for h in self.rep["handed_over"]]
        self.assertEqual(got, [("log_lines.jsonl", 2)])
        self.assertEqual(self.code, 1)

    def test_file_statuses(self):
        got = {f["file"]: f["status"] for f in self.rep["files"]}
        self.assertEqual(got, {"shop.goethe": "migrated", "take.goethe": "migrated", "small.world": "unchanged",
                               "log_ok.jsonl": "migrated", "log_lines.jsonl": "handed-over"})

    def test_verification_reads_the_result(self):
        got = {v["file"]: v["ok"] for v in self.rep["verification"]}
        self.assertEqual(got, {"take.goethe": True})


class SafetyTest(Workdir):
    """도구가 고치지 않는 것: 승인 기록, approved: 줄, 이미 새 꼴인 파일, 옛 꼴로 읽히지 않는 파일."""

    def test_approval_record_is_not_copied_or_changed(self):
        self.files(take__approval="sha256 x\n")
        text = read(os.path.join(self.src, "take.goethe")).replace("unapproved", "approved: human, 2 questions")
        self.files(take__goethe=text)
        before = snapshot(self.src)
        code, out = run_tool(self.src, "--out", self.out)
        self.assertEqual(snapshot(self.src), before)
        self.assertFalse(os.path.exists(os.path.join(self.out, "take.approval")))
        self.assertIn("approved: human, 2 questions\n", read(os.path.join(self.out, "take.goethe")))
        self.assertIn("take.approval", out)     # 승인 기록은 소유자가 다시 승인한다고 알린다

    def test_new_form_files_are_skipped(self):
        d = os.path.join(GOETHE_LANG, "docs", "proposals", "goethe-2-examples", "counter")
        code, rep = run_json(d)
        self.assertEqual(code, 0)
        self.assertEqual({f["status"] for f in rep["files"] if f["file"].endswith(".goethe")}, {"already-new"})

    def test_unreadable_old_vocabulary_is_skipped(self):
        self.files(shop__goethe=read(os.path.join(FIX, "shop.goethe")) + "\nentity Bad\n  x :\n")
        code, rep = run_json(self.src, "--out", self.out)
        self.assertEqual(code, 1)
        got = {f["file"]: f["status"] for f in rep["files"]}
        self.assertEqual((got["shop.goethe"], got["take.goethe"]), ("unreadable", "unreadable"))
        self.assertFalse(os.path.exists(os.path.join(self.out, "shop.goethe")))
        self.assertFalse(os.path.exists(os.path.join(self.out, "take.goethe")))


class HandOverTest(Workdir):
    """옮길 수 없는 곳은 지어내지 않고 원래 글을 둔 채 넘긴다."""

    def handed(self, rep, file):
        return [h for h in rep["handed_over"] if h["file"] == file]

    def test_event_with_two_subjects_keeps_its_parameter(self):
        """두 기능이 대상이 다른데 같은 사건을 내면 첫 인자의 이름을 정하지 못한다(AssumptionAlert(subject) 따위)."""
        shop = read(os.path.join(FIX, "shop.goethe")) + "\nentity Shelf\n  total : Money\n  state : one of Open\n\nevent Alert(subject)\n"
        take = read(os.path.join(FIX, "take.goethe")).replace("if broken: drop", "if broken: drop, emit Alert")
        refill = ("feature Refill                                uses Shop\nunapproved\n\nassumes\n  none\n\n"
                  "observes\n  received : Restock\n  emitted  : Alert\n  state    : Shelf.state\n\n"
                  "lifecycle Shelf.state                     resting: Open\n"
                  "  | # | in   | on      | when   | next | emits |\n"
                  "  | 1 | Open | Restock | always | Open | Alert |\n"
                  "  requires checked\n\nalways\n  none\n\nwithin\n  none\n\npolicy\n  none\n\n"
                  "delegated\n  none\n\noutside\n  none\n")
        self.files(shop__goethe=shop, take__goethe=take, refill__goethe=refill)
        code, rep = run_json(self.src, "--out", self.out)
        self.assertIn("event Alert(subject)\n", read(os.path.join(self.out, "shop.goethe")))
        whys = " ".join(h["why"] for h in self.handed(rep, "shop.goethe"))
        self.assertIn("Alert", whys)

    def test_per_line_undeclared_event_row_is_kept(self):
        take = read(os.path.join(FIX, "take.goethe")).replace("| Released per line                 |",
                                                              "| Noted per line                    |")
        self.files(take__goethe=take)
        code, rep = run_json(self.src, "--out", self.out)
        out = read(os.path.join(self.out, "take.goethe"))
        self.assertIn("Noted per line", out)
        self.assertTrue(any(h["line"] == 22 and "Noted" in h["why"] for h in self.handed(rep, "take.goethe")))

    def test_decimal_with_fraction_is_handed_over(self):
        shop = read(os.path.join(FIX, "shop.goethe")).replace("type Money is decimal KRW, at least 0, step 1",
                                                              "type Money is decimal USD, at least 0, step 0.01")
        self.files(shop__goethe=shop)
        code, rep = run_json(self.src, "--out", self.out)
        self.assertIn("type Money is decimal USD, at least 0, step 0.01\n", read(os.path.join(self.out, "shop.goethe")))
        self.assertTrue(any(h["line"] == 4 for h in self.handed(rep, "shop.goethe")))

    def test_list_field_constraint_is_handed_over(self):
        shop = read(os.path.join(FIX, "shop.goethe")).replace("  lines : list of Item\n",
                                                              "  lines : list of Item, unique by sku\n")
        self.files(shop__goethe=shop)
        code, rep = run_json(self.src, "--out", self.out)
        self.assertIn("  lines : list of Item, unique by sku\n", read(os.path.join(self.out, "shop.goethe")))
        self.assertTrue(any(h["line"] == 12 for h in self.handed(rep, "shop.goethe")))

    def test_effect_on_received_event_stays(self):
        """받는 사건의 효과는 옛 꼴에서 쓰이지 않았고 새 꼴에서는 오류다(결정 135). 옮기지 않고 넘긴다."""
        shop = read(os.path.join(FIX, "shop.goethe")).replace("event Cancel(order)\n",
                                                              "event Cancel(order)\n  effect: order total increases by 1\n")
        self.files(shop__goethe=shop)
        code, rep = run_json(self.src, "--out", self.out)
        self.assertIn("  effect: order total increases by 1\n", read(os.path.join(self.out, "shop.goethe")))
        self.assertTrue(any("Cancel" in h["why"] for h in self.handed(rep, "shop.goethe")))


class ExprTest(unittest.TestCase):
    """옛 꼴의 식 → 새 꼴의 식. 이름 붙은 인자(결정 116), 괄호(결정 117), 양쪽을 띄운 뺄셈(결정 149)."""

    def setUp(self):
        d = tempfile.mkdtemp(prefix="goethe-c37-migrate-expr-")
        self.addCleanup(shutil.rmtree, d, True)
        p = os.path.join(d, "shop.goethe")
        shutil.copy(os.path.join(FIX, "shop.goethe"), p)
        self.v = syntax.parse_vocab(p)
        self.params = {nm: d["params"] for nm, d in self.v.defines.items()}

    def conv(self, text, mode="cond"):
        return tool.convert_expr(text, self.v, self.params, mode=mode)

    def test_conversions(self):
        cases = [
            ("all_fit(order)", "all_fit(order: order)"),
            ("not all_fit(order)", "not all_fit(order: order)"),
            ("not o1.total at most 3", "not (o1.total at most 3)"),
            ("o1.total-1 at least 2", "(o1.total - 1) at least 2"),
            ("count of Charged(o1) at most 1", "(count of Charged(o1)) at most 1"),
            ("o1.total at most 1 and fits(stock of A.sku, A)",
             "(o1.total at most 1) and fits(stock: stock of A.sku, item: A)"),
            ("all_fit(o1) and all_fit(o2) and o1.total equals 0",
             "all_fit(order: o1) and all_fit(order: o2) and (o1.total equals 0)"),
            ("whenever o1.total at least 1 and all_fit(o1): o1.state equals Paid",
             "whenever ((o1.total at least 1) and all_fit(order: o1)): o1.state equals Paid"),
            ("o1.total between 1 and o2.total+1 inclusive", "o1.total between 1 and (o2.total+1) inclusive"),
            ("(o1.total-1) at least 2", "(o1.total - 1) at least 2"),
            ("o1.state is one of Paid, Cancelled", "o1.state is one of Paid, Cancelled"),
        ]
        for old, new in cases:
            self.assertEqual(self.conv(old), new, old)

    def test_minus_chain_keeps_its_order(self):
        self.assertEqual(self.conv("o1.total - 1 - 2", mode="prop"), "o1.total - 1 - 2")
        self.assertEqual(self.conv("o1.total-1+2", mode="prop"), "o1.total - 1+2")

    def test_unknown_call_is_handed_over(self):
        with self.assertRaises(tool.HandOver):
            self.conv("nosuch(o1)")


class CorpusTest(unittest.TestCase):
    """저장소의 옛 꼴 파일에 미리 보기(--out 없음)로 돌려도 멈추지 않는다. 파일을 고치지 않는다."""

    def test_prototype_preview(self):
        d = os.path.join(GOETHE_LANG, "prototype")
        before = snapshot(d)
        code, rep = run_json(d)
        self.assertEqual(code, 1)
        self.assertEqual(snapshot(d), before)
        added = {a["text"] for a in rep["added_declarations"] if a["file"] == "commerce.goethe"}
        self.assertIn("event Submit(order)", added)
        self.assertTrue(any("AssumptionAlert" in h["why"] for h in rep["handed_over"]))
        self.assertTrue(any(h["place"] == "type Money" and h["what"] == "upper" for h in rep["human_values"]))


if __name__ == "__main__":
    unittest.main()
