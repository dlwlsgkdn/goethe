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
from unittest import mock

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
        # 줄마다 내보낸 사건의 줄이 있는 로그는 옮기지 않는다(2판의 꼴은 결정 208. 이 도구는 옮기지 않고 사람이 옮김)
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

    def test_old_forms_read_only_on_the_tools_path(self):
        """옛 꼴은 명령에서 오류다(결정 140, 1단계의 사). 이전 도구가 옮기기 전의 판정과 견줄 때만
        syntax.reading_old_form 안에서 읽고, 그 밖에서는 다시 오류다."""
        path = os.path.join(self.src, "take.goethe")
        with self.assertRaises(GoetheError) as cm:
            syntax.load(path)
        self.assertEqual(cm.exception.code, "grammar-form")
        self.assertIn("옛 꼴은 더는 받지 않습니다", str(cm.exception))
        with syntax.reading_old_form():
            vocab, feat, world = syntax.load(path)
        self.assertEqual((vocab.grammar, feat.grammar), (1, 1))
        with self.assertRaises(GoetheError):
            syntax.load(path)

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
        # 기능은 새 꼴의 검사기로, 옮긴 로그는 새 꼴의 로그 감시로 읽어 본다. 옮기기 전과 판정이 같은 로그는 주의가 없다
        got = {v["file"]: v["ok"] for v in self.rep["verification"]}
        self.assertEqual(got, {"take.goethe": True, "log_ok.jsonl": True})
        self.assertNotIn("log_ok.jsonl", {c["file"] for c in self.rep["meaning_may_change"]})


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


def fix(name):
    return read(os.path.join(FIX, name))


class ReviewHelpers:
    """독립 검토의 시험이 보고를 읽는 손잡이."""

    def handed(self, rep, file):
        return [h for h in rep["handed_over"] if h["file"] == file]

    def human(self, rep, what):
        return [(h["file"], h["line"], h["place"]) for h in rep["human_values"] if h["what"] == what]

    def statuses(self, rep):
        return {f["file"]: f["status"] for f in rep["files"]}


class ReviewFixTest(ReviewHelpers, Workdir):
    """독립 검토(PR 본문의 '독립 검토')가 찾은 곳. 옛 꼴의 검사는 모두 통과하는 입력이다."""

    # ── 식과 진술 ──

    def test_subtraction_is_reported_as_a_caution(self):
        """옛 꼴은 뺄셈의 결과가 음수면 잘 정의되지 않아 실패했고 새 꼴은 담는 자리의 한계만 본다(결정 110)."""
        take = fix("take.goethe").replace("within\n", "  I4  for every order in orders: order.total - 50 at most 100\n"
                                                      "      requires checked\n\nwithin\n", 1)
        self.files(take__goethe=take)
        code, rep = run_json(self.src)
        self.assertEqual(code, 1)
        lines = {c["line"] for c in rep["meaning_may_change"] if c["file"] == "take.goethe"}
        self.assertIn(38, lines)

    def test_where_condition_the_new_form_rejects_is_handed_over(self):
        """sum of … where 의 조건에 between 을 쓰면 새 꼴은 받지 않는다(결정 120). 옮기지 않고 넘긴다."""
        stmt = "  I4  for every order in orders: sum of i.quantity for i in order.lines where i.quantity between 1 and 2 inclusive at most 5\n"
        take = fix("take.goethe").replace("within\n", stmt + "      requires checked\n\nwithin\n", 1)
        self.files(take__goethe=take)
        code, rep = run_json(self.src, "--out", self.out)
        self.assertIn(stmt, read(os.path.join(self.out, "take.goethe")))
        self.assertTrue(any(h["line"] == 38 and "결정 120" in h["why"] for h in self.handed(rep, "take.goethe")))

    def test_since_guard_covers_the_whole_moved_amount(self):
        """does 로 옮긴 효과의 양이 sum of … where 면 since guard 가 where 의 조건이 아니라 양 전체에 붙는다."""
        shop = (fix("shop.goethe").replace("  total : Money\n", "  total : Money\n  qty_total : Count\n")
                .replace("  effect: order total increases by 10",
                         "  effect: order qty_total increases by sum of l.quantity for l in order.lines "
                         "where l.quantity at least 2"))
        take = (fix("take.goethe").replace("o1.total-10 equals 0", "o1.qty_total equals 2")
                .replace("\n  state    : ", "\n  state    : Order.qty_total, "))
        self.files(shop__goethe=shop, take__goethe=take)
        code, rep = run_json(self.src, "--out", self.out)
        row = next(ln for ln in read(os.path.join(self.out, "take.goethe")).split("\n") if ln.startswith("  | 5 "))
        self.assertIn("order.qty_total increases by (sum of l.quantity for l in order.lines where l.quantity at least 2)"
                      " since guard", row)
        self.assertEqual({v["file"]: v["ok"] for v in rep["verification"]}.get("take.goethe"), True)

    # ── 효과와 행 ──

    def test_effect_of_an_event_only_if_broken_emits_stays(self):
        """if broken 이 내보내는 사건의 효과는 옛 꼴에서 쓰이지 않았다. 받을 행이 없으므로 지우지 않고 넘긴다."""
        shop = (fix("shop.goethe").replace("  total : Money\n", "  total : Money\n  alerts : Count\n")
                + "\nevent Alerted(order)\n  effect: order alerts increases by 1\n")
        take = (fix("take.goethe").replace("if broken: drop", "if broken: drop, emit Alerted")
                .replace("Charged, Rejected", "Charged, Rejected, Alerted"))
        self.files(shop__goethe=shop, take__goethe=take)
        code, rep = run_json(self.src, "--out", self.out)
        self.assertIn("event Alerted(order)\n  effect: order alerts increases by 1\n",
                      read(os.path.join(self.out, "shop.goethe")))
        self.assertTrue(any("Alerted" in h["why"] and "if broken" in h["why"] for h in self.handed(rep, "shop.goethe")))

    def test_effect_that_does_not_convert_keeps_its_head_and_rows(self):
        """효과를 옮기지 못하면 사건의 블록을 원래 글로 두고, 그 사건을 내보내는 행도 옛 인자 이름 그대로 둔다."""
        eff = "  effect: stock of it.sku reserved increases by sum of item.quantity for item in o.lines where item.sku equals it.sku\n"
        shop = fix("shop.goethe").replace("  effect: stock of it.sku reserved increases by it.quantity\n", eff)
        self.files(shop__goethe=shop)
        code, rep = run_json(self.src, "--out", self.out)
        out = read(os.path.join(self.out, "shop.goethe"))
        self.assertIn("event Reserved(o, it)\n" + eff, out)
        self.assertTrue(any("Reserved" in h["why"] for h in self.handed(rep, "shop.goethe")))
        row = fix("take.goethe").split("\n")[15]
        self.assertIn(row, read(os.path.join(self.out, "take.goethe")).split("\n"))   # 6칸 행 그대로
        self.assertTrue(any(h["line"] == 16 for h in self.handed(rep, "take.goethe")))

    def test_received_declaration_looks_at_emitters_too(self):
        """받는 사건의 선언은 그 사건을 내보내는 기능의 대상도 본다. 대상이 갈리면 더하지 않고 넘긴다."""
        shop = fix("shop.goethe") + "\nentity Shelf\n  level : Count\n  total : Money\n  state : one of Open, Closed\n"
        take = (fix("take.goethe").replace("received : Submit, Pay, Cancel", "received : Submit, Pay, Cancel, Ping")
                .replace("  requires checked\n\nalways", "  | 11 | Draft, Waiting, Paid, Cancelled | Ping | ignored |\n"
                                                         "  requires checked\n\nalways", 1))
        refill = ("feature Refill                                uses Shop\nunapproved\n\nassumes\n  none\n\n"
                  "observes\n  received : Restock\n  emitted  : Ping\n  state    : Shelf.state\n\n"
                  "lifecycle Shelf.state                     resting: Open, Closed\n"
                  "  | # | in     | on      | when   | next   | emits |\n"
                  "  | 1 | Open   | Restock | always | Closed | Ping  |\n"
                  "  | 2 | Closed | Restock | ignored |\n"
                  "  requires checked\n\nalways\n  none\n\nwithin\n  none\n\npolicy\n  none\n\n"
                  "delegated\n  none\n\noutside\n  none\n")
        self.files(shop__goethe=shop, take__goethe=take, refill__goethe=refill,
                   shelf__world="world shelf\n  shelf s1: level 0, total 0\n")
        code, rep = run_json(self.src, "--out", self.out)
        self.assertNotIn("event Ping(", read(os.path.join(self.out, "shop.goethe")))
        # 넘긴 곳은 받는 기능의 received 줄을 가리킨다(줄 없이 어휘만 적지 않음)
        no = take.split("\n").index(next(l for l in take.split("\n") if "received" in l and "Ping" in l)) + 1
        self.assertIn(no, [h["line"] for h in self.handed(rep, "take.goethe") if "Ping" in h["why"]
                           and "shop.goethe" in h["why"]])

    def test_two_moved_effects_on_one_field_hand_the_row_over(self):
        """새 꼴의 행은 한 필드를 두 번 바꾸지 못한다. 그 행을 넘기고, 그 행이 받을 효과도 어휘에 그대로 둔다."""
        shop = fix("shop.goethe") + "\nevent Fee(order)\n  effect: order total increases by 1\n"
        take = (fix("take.goethe").replace("| Paid  | Charged                           |",
                                           "| Paid  | Charged, Fee                      |")
                .replace("Charged, Rejected", "Charged, Rejected, Fee").replace("o1.total-10", "o1.total-11"))
        self.files(shop__goethe=shop, take__goethe=take)
        code, rep = run_json(self.src, "--out", self.out)
        out_shop, out_take = (read(os.path.join(self.out, n)) for n in ("shop.goethe", "take.goethe"))
        self.assertIn("  effect: order total increases by 10\n", out_shop)
        self.assertIn("  effect: order total increases by 1\n", out_shop)
        self.assertIn("| Charged, Fee ", out_take)
        self.assertTrue(any(h["line"] == 20 for h in self.handed(rep, "take.goethe")))
        self.assertTrue(any("두 번" in h["why"] for h in self.handed(rep, "shop.goethe")))

    def test_same_event_twice_in_a_row_hands_the_row_over(self):
        take = fix("take.goethe").replace("| Paid  | Charged                           |",
                                          "| Paid  | Charged, Charged                  |").replace("o1.total-10", "o1.total-20")
        self.files(take__goethe=take)
        code, rep = run_json(self.src, "--out", self.out)
        self.assertIn("  effect: order total increases by 10\n", read(os.path.join(self.out, "shop.goethe")))
        self.assertTrue(any(h["line"] == 20 for h in self.handed(rep, "take.goethe")))

    def test_row_with_effects_of_both_signs_on_one_field_is_a_caution(self):
        """옛 꼴은 걸음마다 뺄셈의 음수를 오류로 보았고 새 꼴은 행 전체의 결과만 본다(결정 110)."""
        take = fix("take.goethe").replace("| Reserved per line, PayRequested   |",
                                          "| Released per line, Reserved per line, PayRequested |")
        self.files(take__goethe=take)
        code, rep = run_json(self.src)
        self.assertTrue(any(c["file"] == "take.goethe" and c["line"] == 16 for c in rep["meaning_may_change"]))

    def test_line_alias_in_an_effect_is_renamed(self):
        """옛 꼴은 per line 사건의 효과에서 목록의 항목을 line 으로도 불렀다(core.expand_emit)."""
        shop = fix("shop.goethe").replace("  effect: stock of it.sku reserved increases by it.quantity\n",
                                          "  effect: stock of line.sku reserved increases by line.quantity\n")
        self.files(shop__goethe=shop)
        code, rep = run_json(self.src, "--out", self.out)
        out = read(os.path.join(self.out, "shop.goethe"))
        self.assertIn("event Reserved(order, item)\n  effect: stock of item.sku reserved increases by item.quantity\n", out)
        self.assertNotIn("line.", out)

    def test_handed_over_row_keeps_the_effect_it_would_receive(self):
        """대상 자신의 필드를 바꾸는 효과를 받을 행을 넘기면, 그 효과도 어휘에서 지우지 않는다."""
        shop = fix("shop.goethe").replace("event Charged(order)\n", "event Charged(order, stock)\n")
        self.files(shop__goethe=shop)
        code, rep = run_json(self.src, "--out", self.out)
        self.assertIn("event Charged(order, stock)\n  effect: order total increases by 10\n",
                      read(os.path.join(self.out, "shop.goethe")))
        self.assertTrue(any("Charged" in h["why"] for h in self.handed(rep, "shop.goethe")))

    def test_changes_counts_every_feature_when_no_feature_emits_the_event(self):
        """효과가 바꾸는 필드는 그 사건을 내보내는 기능의 묶음으로 정하고, 내보내는 기능이 없으면 이 어휘를 쓰는 기능 모두의
        묶음으로 정한다(옛 꼴의 dynamic 과 같음)."""
        shop = fix("shop.goethe") + "\nevent Refill(order, item)\n  effect: stock of item.sku on_hand increases by item.quantity\n"
        self.files(shop__goethe=shop)
        code, rep = run_json(self.src, "--out", self.out)
        self.assertIn("  on_hand  : Count (changes)\n", read(os.path.join(self.out, "shop.goethe")))

    # ── 범위 ──

    def test_upper_bound_draft_is_on_the_step_grid(self):
        """한계는 step 의 배수다(결정 155). 범위의 값 95 는 step 10 의 값이 아니므로 그 줄을 넘긴다."""
        shop = fix("shop.goethe").replace("type Money is decimal KRW, at least 0, step 1",
                                          "type Money is decimal KRW, at least 0, step 10")
        self.files(shop__goethe=shop)
        code, rep = run_json(self.src)
        drafts = {h["place"]: h["draft"] for h in rep["human_values"] if h["what"] == "upper"}
        self.assertEqual(drafts["type Money"], "100")
        self.assertTrue(any(h["line"] == 5 and "Money" in h["why"] for h in self.handed(rep, "small.world")))
        self.assertEqual(self.statuses(rep)["small.world"], "handed-over")

    def test_world_value_the_new_form_rejects_is_handed_over(self):
        """옛 꼴은 예·아니오 필드에 아무 이름이나 받았다. 새 꼴은 yes, no 만 받는다(결정 161, 165)."""
        shop = fix("shop.goethe").replace("  total : Money\n", "  total : Money\n  rush  : yes or no\n")
        world = fix("small.world").replace("order o1: total 0, A x 2, B x 1", "order o1: total 0, A x 2, B x 1, rush on")
        world = world.replace("order o2: total 95, A x 2", "order o2: total 95, A x 2, rush yes")
        self.files(shop__goethe=shop, small__world=world)
        code, rep = run_json(self.src, "--out", self.out)
        self.assertEqual(self.statuses(rep)["small.world"], "handed-over")
        self.assertEqual([h["line"] for h in self.handed(rep, "small.world")], [4])
        self.assertEqual(read(os.path.join(self.out, "small.world")), world)    # 범위는 고치지 않는다

    def test_required_initial_values_are_listed_and_filled_only_in_the_verification_copy(self):
        shop = fix("shop.goethe").replace("  total : Money\n", "  total : Money\n  rush  : yes or no\n")
        self.files(shop__goethe=shop)
        code, rep = run_json(self.src, "--out", self.out)
        self.assertEqual(sorted(self.human(rep, "initial")),
                         [("small.world", 4, "Order o1: rush"), ("small.world", 5, "Order o2: rush")])
        self.assertEqual({v["file"]: v["ok"] for v in rep["verification"]}.get("take.goethe"), True)
        self.assertEqual(read(os.path.join(self.out, "small.world")), fix("small.world"))

    def test_initial_values_are_listed_when_the_vocabulary_does_not_read_in_the_new_form(self):
        shop = (fix("shop.goethe").replace("  total : Money\n", "  total : Money\n  rush  : yes or no\n")
                + "\ndefine any_waiting(order) : yes or no\n  is for some other in orders in Waiting: not other equals order\n")
        self.files(shop__goethe=shop)
        code, rep = run_json(self.src)
        self.assertTrue(self.handed(rep, "shop.goethe"))
        self.assertIn(("small.world", 4, "Order o1: rush"), self.human(rep, "initial"))

    def test_unwritten_changes_field_outside_the_type_needs_an_initial_value(self):
        """효과가 바꾸는 수 필드는 적지 않으면 0 이다. 0 이 새 타입의 값이 아니면 처음 값을 사람이 정한다."""
        shop = fix("shop.goethe").replace("type Count is integer, at least 0", "type Count is integer, at least 1")
        world = fix("small.world").replace("A x 2, B x 1", "A x 2, B x 1").replace("stock B: on_hand 1", "stock B: on_hand 1")
        self.files(shop__goethe=shop, small__world=world)
        code, rep = run_json(self.src)
        self.assertIn(("small.world", 2, "Stock A: reserved"), self.human(rep, "initial"))
        self.assertIn(("small.world", 3, "Stock B: reserved"), self.human(rep, "initial"))

    # ── 로그 ──

    def test_log_line_missing_declared_arguments_is_handed_over(self):
        """2판의 줄은 선언한 인자를 모두 싣는다. 옛 꼴의 로그에 없는 값은 지어내지 않는다."""
        shop = fix("shop.goethe").replace("event Cancel(order)\n", "event Cancel(order, stock)\n")
        self.files(shop__goethe=shop)
        code, rep = run_json(self.src, "--out", self.out)
        self.assertEqual(self.statuses(rep)["log_ok.jsonl"], "handed-over")
        self.assertTrue(any(h["line"] == 1 and "2개" in h["why"] for h in self.handed(rep, "log_ok.jsonl")))
        self.assertFalse(os.path.exists(os.path.join(self.out, "log_ok.jsonl")))

    def test_old_line_with_a_v_key_is_not_taken_as_new(self):
        """검사기는 t, dir, event 와 인스턴스의 열쇠를 갖춘 줄을 "v" 가 있어도 옛 꼴로 읽는다(monitor.read_record)."""
        self.files(log_ok__jsonl='{"t": 0, "dir": "in", "event": "Cancel", "order": "o1", "v": "web"}\n')
        code, rep = run_json(self.src)
        self.assertEqual(self.statuses(rep)["log_ok.jsonl"], "handed-over")

    def test_log_with_an_event_that_is_not_text_is_handed_over(self):
        self.files(log_ok__jsonl='{"t": 0, "dir": "in", "event": ["Cancel"], "order": "o1"}\n')
        code, rep = run_json(self.src)
        self.assertEqual(code, 1)
        self.assertEqual(self.statuses(rep)["log_ok.jsonl"], "handed-over")

    # ── 명령줄과 쓰기 ──

    def test_out_with_a_link_into_the_sources_is_refused(self):
        os.makedirs(self.out)
        os.symlink(os.path.join(self.src, "shop.goethe"), os.path.join(self.out, "shop.goethe"))
        before = snapshot(self.src)
        code, out = run_tool(self.src, "--out", self.out)
        self.assertEqual(code, 2)
        self.assertEqual(snapshot(self.src), before)

    def test_out_that_is_a_file_is_refused(self):
        write(self.out, "x\n")
        code, out = run_tool(self.src, "--out", self.out)
        self.assertEqual(code, 2)
        self.assertEqual(read(self.out), "x\n")

    def test_file_argument_means_its_own_folder_only(self):
        for n in OLD_FILES:
            shutil.copy(os.path.join(FIX, n), os.path.join(self.src, "sub", n) if os.path.isdir(
                os.path.join(self.src, "sub")) else (os.makedirs(os.path.join(self.src, "sub")) or
                                                     os.path.join(self.src, "sub", n)))
        code, rep = run_json(os.path.join(self.src, "take.goethe"))
        self.assertFalse(any(f["file"].startswith("sub/") for f in rep["files"]))
        self.assertIn("take.goethe", self.statuses(rep))


class SecondReviewTest(ReviewHelpers, Workdir):
    """두 번째 독립 검토(PR 본문의 '독립 검토')가 찾은 곳."""

    def cautions(self, rep, file):
        return [(c["line"], c["why"]) for c in rep["meaning_may_change"] if c["file"] == file]

    # ── 결정 169: 조건 없는 행과 근거 ──

    def test_effect_emitted_by_an_any_row_is_a_caution(self):
        """when 의 always 는 any 가 된다. 조건 없는 행이 내보내는 효과는 since 근거를 쓸 수 없어 타입으로 확인되어야
        한다(결정 169). 옛 꼴은 탐색으로 보았으므로 판정이 바뀔 수 있다. 시험 자료의 행 #7(take.goethe 22줄)이 그렇다."""
        code, rep = run_json(self.src)
        self.assertTrue(any(ln == 22 and "결정 169" in why for ln, why in self.cautions(rep, "take.goethe")))
        self.assertTrue(all(v["ok"] for v in rep["verification"] if v["file"] == "take.goethe"))

    def test_moved_effect_on_an_any_row_is_a_caution(self):
        """대상 자신의 필드를 바꾸는 효과를 조건 없는 행의 does 로 옮기면 since guard 를 잇지 못한다(결정 169)."""
        take = fix("take.goethe").replace("| always             | Cancelled | nothing                           |",
                                          "| always             | Cancelled | Charged                           |")
        self.files(take__goethe=take)
        code, rep = run_json(self.src, "--out", self.out)
        self.assertIn("| any | Cancelled | order.total increases by 10 | Charged() |",
                      " ".join(read(os.path.join(self.out, "take.goethe")).split()))
        self.assertTrue(any(ln == 18 and "since" in why for ln, why in self.cautions(rep, "take.goethe")))

    def test_define_without_a_basis_is_a_caution(self):
        """새 꼴은 정의의 결과가 그 타입의 한계를 넘을 수 있으면 since 근거를 요구한다. 옛 꼴은 보지 않았다."""
        shop = fix("shop.goethe").replace("event Reserved(o, it)",
                                          "define held(stock) : Count\n  is stock.on_hand + stock.reserved\n\n"
                                          "event Reserved(o, it)")
        self.files(shop__goethe=shop)
        code, rep = run_json(self.src)
        self.assertTrue(any("정의 held" in why for _, why in self.cautions(rep, "shop.goethe")))

    # ── 쓰기: 원본은 링크를 거쳐서도 고치지 않는다 ──

    def test_symlinked_source_file_is_not_overwritten(self):
        shared = os.path.join(self.tmp, "shared")
        os.makedirs(shared)
        os.replace(os.path.join(self.src, "shop.goethe"), os.path.join(shared, "shop.goethe"))
        os.symlink(os.path.join(shared, "shop.goethe"), os.path.join(self.src, "shop.goethe"))
        before = snapshot(shared)
        code, out = run_tool(self.src, "--out", shared)
        self.assertEqual(code, 2, out)
        self.assertEqual(snapshot(shared), before)

    def test_file_argument_through_a_link_writes_only_under_out(self):
        """파일 인자가 다른 폴더의 파일을 가리키는 링크여도 묶음은 그 링크가 든 폴더다(쓸 자리가 --out 밖으로 나가지 않음)."""
        view = os.path.join(self.tmp, "view")
        os.makedirs(view)
        for n in ("shop.goethe", "take.goethe", "small.world"):
            os.symlink(os.path.join(self.src, n), os.path.join(view, n))
        before = snapshot(self.src)
        code, out = run_tool(os.path.join(view, "take.goethe"), "--out", self.out)
        self.assertEqual(snapshot(self.src), before)
        self.assertEqual(read(os.path.join(self.out, "take.goethe")), read(os.path.join(EXPECTED, "take.goethe")))

    def test_hard_link_to_a_source_in_out_is_refused(self):
        os.makedirs(self.out)
        os.link(os.path.join(self.src, "take.goethe"), os.path.join(self.out, "take.goethe"))
        before = snapshot(self.src)
        code, out = run_tool(self.src, "--out", self.out)
        self.assertEqual(code, 2, out)
        self.assertEqual(snapshot(self.src), before)

    # ── 처음 값: 옮긴 어휘가 새 꼴로 읽히지 않을 때 ──

    def test_fallback_still_lists_enum_and_number_initial_values(self):
        """옮긴 어휘가 새 꼴로 읽히지 않으면 그 글에서 타입과 필드를 바로 읽어 처음 값을 찾는다."""
        shop = (fix("shop.goethe").replace("type Count is integer, at least 0",
                                           "type Count is integer, at least 1\ntype Tier is one of Gold, Silver")
                .replace("  total : Money\n", "  total : Money\n  tier  : Tier\n")
                .replace("  lines : list of Item\n", "  lines : list of Item, unique by sku\n"))
        self.files(shop__goethe=shop)
        code, rep = run_json(self.src)
        self.assertTrue(self.handed(rep, "shop.goethe"))
        initial = self.human(rep, "initial")
        for want in [("small.world", 2, "Stock A: reserved"), ("small.world", 4, "Order o1: tier"),
                     ("small.world", 5, "Order o2: tier")]:
            self.assertIn(want, initial)

    # ── 로그 ──

    def test_log_is_compared_in_each_world(self):
        """small.world 가 없고 범위가 여럿이면 범위마다 견준다(견주지 않고 통과로 적지 않음)."""
        os.remove(os.path.join(self.src, "small.world"))
        self.files(a__world=fix("small.world").replace("world small", "world a"),
                   b__world=fix("small.world").replace("world small", "world b"))
        code, rep = run_json(self.src)
        entry = next(v for v in rep["verification"] if v["file"] == "log_ok.jsonl")
        self.assertTrue(entry["ok"])
        self.assertIn("범위 2개", entry.get("note", ""))

    def test_subject_named_like_a_record_key_is_handed_over(self):
        """대상의 소문자 이름이 2판의 키(v, seq 따위)와 같으면 새 꼴의 감시가 옮긴 줄을 옛 꼴로 읽는다."""
        fe = tool.Feat(os.path.join(self.src, "take.goethe"), os.path.join(self.src, "shop.goethe"))
        fe.svar = "v"
        lp = os.path.join(self.src, "log_ok.jsonl")
        write(lp, '{"t": 0, "dir": "in", "event": "Cancel", "v": "o1"}\n')
        text, bad, status, lfe = tool.migrate_log(lp, [fe], {}, tool.Report(self.src))
        self.assertIsNone(text)
        self.assertIn("2판의 키", bad[0][1])

    def test_migrated_log_the_new_monitor_cannot_read_is_handed_over(self):
        """옮긴 탓으로 새 꼴의 감시가 읽지 못하면(옛 꼴의 감시는 읽음) 그 로그를 넘기고 쓰지 않는다."""
        real = tool.monitor_once

        def fake(tmp, feature, world, log, old=False):
            res = real(tmp, feature, world, log, old=old)
            if os.path.basename(tmp).startswith("goethe-migrate-l-"):      # 옮긴 쪽
                res = dict(res, exit=2, errors=[{"code": "log-form", "message": "읽지 못함", "location": {}}])
            return res
        with mock.patch.object(tool, "monitor_once", fake):
            code, rep = run_json(self.src, "--out", self.out)
        self.assertEqual(self.statuses(rep)["log_ok.jsonl"], "handed-over")
        self.assertTrue(self.handed(rep, "log_ok.jsonl"))
        self.assertFalse(os.path.exists(os.path.join(self.out, "log_ok.jsonl")))

    def test_log_neither_monitor_reads_is_not_blamed_on_the_migration(self):
        """옛 꼴의 감시도 같은 범위에서 읽지 못하면(범위에 없는 인스턴스) 옮긴 탓이 아니다. 넘기지 않고 검증의 오류로 적는다."""
        self.files(log_ok__jsonl='{"t": 0, "dir": "in", "event": "Cancel", "order": "o9"}\n')
        code, rep = run_json(self.src, "--out", self.out)
        self.assertEqual(self.statuses(rep)["log_ok.jsonl"], "migrated")
        entry = next(v for v in rep["verification"] if v["file"] == "log_ok.jsonl")
        self.assertFalse(entry["ok"])
        self.assertIn("옮긴 탓이 아님", entry["note"])
        self.assertFalse(any("goethe-migrate" in e for e in entry["errors"]))
        self.assertTrue(os.path.exists(os.path.join(self.out, "log_ok.jsonl")))

    def test_approval_record_is_not_copied_for_the_log_comparison(self):
        """승인 기록은 도구가 읽지도 쓰지도 않는다(옛 꼴의 감시를 돌릴 사본에도 두지 않음)."""
        self.files(take__approval="approval of take\n")
        real, copied = shutil.copyfile, []

        def spy(a, b, *rest, **kw):
            copied.append(a)
            return real(a, b, *rest, **kw)
        with mock.patch.object(tool.shutil, "copyfile", spy):
            code, rep = run_json(self.src)
        self.assertTrue(copied)
        self.assertFalse(any(p.endswith(".approval") for p in copied))
        self.assertEqual(read(os.path.join(self.src, "take.approval")), "approval of take\n")


DESK = """vocabulary Desk                               owner: human

type Count is integer, at least 0

entity Ticket
  hits  : Count
  state : one of Open, Done

event Hit(ticket)
  effect: ticket hits increases by 1
"""

CLOSE = """feature Close                                 uses Desk
unapproved

assumes
  none

observes
  received : Go
  emitted  : Hit
  state    : Ticket.state, Ticket.hits

lifecycle Ticket.state                    resting: Open, Done
  | # | in   | on | when   | next | emits |
  | 1 | Open | Go | always | Done | Hit   |
  | 2 | Done | Go | ignored |
  requires checked

always
  I1  for every ticket in tickets: ticket.hits at most 1
      requires checked

within
  none

policy
  none

delegated
  none

outside
  none

examples
  E1  trace: Go(t1)
      expect: t1.hits equals 1
"""


class ThirdReviewTest(ReviewHelpers, Workdir):
    """세 번째 독립 검토(PR 본문의 '독립 검토')가 찾은 곳."""

    def cautions(self, rep, file):
        return [(c["line"], c["why"]) for c in rep["meaning_may_change"] if c["file"] == file]

    # ── 뜻이 바뀔 수 있는 곳 ──

    def test_old_type_line_limits_are_a_caution(self):
        """옛 꼴은 타입 줄의 한계를 읽지 않았다(결정 140). 새 꼴이 처음 보는 한계는 판정을 바꿀 수 있다."""
        shop = fix("shop.goethe").replace("type Money is decimal KRW, at least 0, step 1",
                                          "type Money is decimal KRW, at least 0, step 5")
        self.files(shop__goethe=shop)
        code, rep = run_json(self.src)
        self.assertTrue(any(ln == 4 and "step 5" in why for ln, why in self.cautions(rep, "shop.goethe")))
        # 옛 꼴의 검사와 같은 한계(at least 0, step 1)만 있는 시험 자료는 적지 않는다
        self.files(shop__goethe=fix("shop.goethe"))
        code, rep = run_json(self.src)
        self.assertFalse(any(why.startswith("type ") for _, why in self.cautions(rep, "shop.goethe")))

    def test_subtraction_define_with_a_lower_limit_above_zero_is_a_caution(self):
        """결과 타입의 아래 한계가 0 일 때만 옛 꼴의 검사(음수인지)와 같다."""
        shop = (fix("shop.goethe").replace("type Count is integer, at least 0",
                                           "type Count is integer, at least 0\ntype Pos is integer, at least 1")
                + "\ndefine spare(stock) : Pos\n  is stock.on_hand-stock.reserved\n  since Take.I1\n")
        self.files(shop__goethe=shop)
        code, rep = run_json(self.src)
        self.assertTrue(any("정의 spare" in why for _, why in self.cautions(rep, "shop.goethe")))
        self.assertFalse(any("정의 available" in why for _, why in self.cautions(rep, "shop.goethe")))

    def test_closure_is_compared_when_only_a_world_line_is_rejected(self):
        """범위의 줄 하나를 새 꼴이 받지 않아도 기능과 어휘는 읽히므로 닫힘 검사를 견준다(결정 169의 주의를 잃지 않음)."""
        shop = fix("shop.goethe").replace("  total : Money\n", "  total : Money\n  rush  : yes or no\n")
        world = fix("small.world").replace("order o1: total 0, A x 2, B x 1", "order o1: total 0, A x 2, B x 1, rush on")
        self.files(shop__goethe=shop, small__world=world)
        code, rep = run_json(self.src)
        self.assertTrue(any(h["line"] == 4 for h in self.handed(rep, "small.world")))
        self.assertTrue(any(ln == 22 and "결정 169" in why for ln, why in self.cautions(rep, "take.goethe")))

    def test_any_row_is_found_from_the_text_when_the_vocabulary_does_not_read(self):
        """옮긴 어휘가 새 꼴로 읽히지 않아 닫힘 검사를 견주지 못하면, 값을 바꾸는 조건 없는 행을 글로 찾아 적는다."""
        shop = fix("shop.goethe").replace("  lines : list of Item\n", "  lines : list of Item, unique by sku\n")
        self.files(shop__goethe=shop)
        code, rep = run_json(self.src)
        self.assertTrue(any(ln == 22 and "Released" in why and "결정 169" in why
                            for ln, why in self.cautions(rep, "take.goethe")))

    def test_definition_problems_are_told_apart_by_name(self):
        """옛 꼴에도 있던 정의의 문제가 옮긴 뒤에만 나는 다른 정의의 같은 종류의 문제를 가리지 않는다."""
        shop = (fix("shop.goethe").replace("since Take.I1", "since Take.X9")
                + "\ndefine plain(stock) : Count\n  is stock.on_hand\n  since Take.X8\n")
        self.files(shop__goethe=shop)
        code, rep = run_json(self.src)
        self.assertTrue(any("plain" in why for _, why in self.cautions(rep, "shop.goethe")))

    # ── 범위 ──

    def test_feature_without_a_world_does_not_read_another_vocabularys_small_world(self):
        """한 폴더에 어휘가 둘이고 small.world 가 다른 어휘의 것이면, 범위가 없는 기능은 범위 없이 읽는다."""
        os.remove(os.path.join(self.src, "small.world"))
        self.files(desk__goethe=DESK, close__goethe=CLOSE, small__world="world small\n  ticket t1: hits 0\n")
        code, rep = run_json(self.src)
        self.assertFalse(self.handed(rep, "small.world"))
        self.assertEqual(self.statuses(rep)["small.world"], "unchanged")
        take = next(v for v in rep["verification"] if v["file"] == "take.goethe")
        self.assertTrue(take["ok"])
        self.assertTrue(any(ln == 22 for ln, _ in self.cautions(rep, "take.goethe")))
        self.assertTrue(any(ln == 14 for ln, _ in self.cautions(rep, "close.goethe")))

    def test_fallback_lists_initial_values_of_a_named_yes_no_type(self):
        shop = (fix("shop.goethe").replace("type Count is integer, at least 0",
                                           "type Count is integer, at least 0\ntype Flag is yes or no")
                .replace("  total : Money\n", "  total : Money\n  paid  : Flag\n")
                .replace("  lines : list of Item\n", "  lines : list of Item, unique by sku\n"))
        self.files(shop__goethe=shop)
        code, rep = run_json(self.src)
        self.assertIn(("small.world", 4, "Order o1: paid"), self.human(rep, "initial"))
        self.assertFalse(any("paid" in h["why"] for h in self.handed(rep, "small.world")))

    def test_received_line_with_a_comment_is_found(self):
        shop = fix("shop.goethe") + "\nentity Shelf\n  level : Count\n  total : Money\n  state : one of Open, Closed\n"
        take = (fix("take.goethe").replace("received : Submit, Pay, Cancel",
                                           "received : Submit, Pay, Cancel, Ping   -- 알림")
                .replace("  requires checked\n\nalways", "  | 11 | Draft, Waiting, Paid, Cancelled | Ping | ignored |\n"
                                                         "  requires checked\n\nalways", 1))
        refill = CLOSE.replace("feature Close                                 uses Desk",
                               "feature Refill                                uses Shop") \
            .replace("received : Go", "received : Restock").replace("emitted  : Hit", "emitted  : Ping") \
            .replace("Ticket.state, Ticket.hits", "Shelf.state").replace("lifecycle Ticket.state", "lifecycle Shelf.state") \
            .replace("| 1 | Open | Go | always | Done | Hit   |", "| 1 | Open | Restock | always | Closed | Ping |") \
            .replace("| 2 | Done | Go | ignored |", "| 2 | Closed | Restock | ignored |") \
            .replace("resting: Open, Done", "resting: Open, Closed") \
            .replace("  I1  for every ticket in tickets: ticket.hits at most 1\n      requires checked", "  none") \
            .replace("examples\n  E1  trace: Go(t1)\n      expect: t1.hits equals 1\n", "")
        self.files(shop__goethe=shop, take__goethe=take, refill__goethe=refill,
                   shelf__world="world shelf\n  shelf s1: level 0, total 0\n")
        code, rep = run_json(self.src)
        no = next(i for i, l in enumerate(take.split("\n"), 1) if "received" in l and "Ping" in l)
        self.assertIn(no, [h["line"] for h in self.handed(rep, "take.goethe") if "Ping" in h["why"]])

    # ── 쓰기 ──

    def test_file_argument_with_dot_dot_after_a_link_is_read_like_the_system(self):
        """link/../take.goethe 의 .. 는 링크가 가리키는 폴더의 위다(글자로 지우지 않음). 그 폴더가 --out 이면 멈춘다."""
        os.makedirs(os.path.join(self.src, "inner"))
        w = os.path.join(self.tmp, "w")
        os.makedirs(w)
        for n in ("shop.goethe", "take.goethe", "small.world"):
            shutil.copy(os.path.join(FIX, n), os.path.join(w, n))
        os.symlink(os.path.join(self.src, "inner"), os.path.join(w, "link"))
        before = snapshot(self.src)
        code, out = run_tool("link/../take.goethe", "--out", self.src, cwd=w)
        self.assertEqual(code, 2, out)
        self.assertEqual(snapshot(self.src), before)

    def test_hard_link_in_out_to_a_file_outside_the_sources_is_broken_not_written_through(self):
        other = os.path.join(self.tmp, "other")
        os.makedirs(other)
        os.makedirs(self.out)
        write(os.path.join(other, "keep.approval"), "keep\n")
        os.link(os.path.join(other, "keep.approval"), os.path.join(self.out, "take.goethe"))
        code, out = run_tool(self.src, "--out", self.out)
        self.assertEqual(code, 1, out)
        self.assertEqual(read(os.path.join(other, "keep.approval")), "keep\n")
        self.assertEqual(read(os.path.join(self.out, "take.goethe")), read(os.path.join(EXPECTED, "take.goethe")))

    def test_out_folder_that_is_a_source_folder_under_another_name_is_refused(self):
        """원본의 아래 폴더가 다른 이름(바인드 마운트 따위)으로 --out 안에 있으면 멈춘다. 같은 폴더인지는 장치와 아이노드로
        본다(시험은 그 열쇠를 바꿔 끼워 흉내 냄)."""
        sub = os.path.join(self.src, "sub")
        os.makedirs(sub)
        alias = os.path.join(self.out, "alias")
        os.makedirs(alias)
        real = tool.stat_key

        def key(p):
            return real(sub) if os.path.realpath(p) == os.path.realpath(alias) else real(p)
        with mock.patch.object(tool, "stat_key", key):
            why = tool.check_dests(self.out, [os.path.join(alias, "take.goethe")], [self.src], [])
        self.assertIsNotNone(why)


def default_acl(path):
    """path 에 기본 ACL(user::rwx, group::rwx, other::r-x)을 단다. 파일 시스템이 받지 않으면 False."""
    import struct
    undefined = 0xFFFFFFFF
    value = struct.pack("<I", 2) + b"".join(struct.pack("<HHI", tag, perm, undefined)
                                           for tag, perm in ((0x01, 7), (0x04, 7), (0x20, 5)))
    try:
        os.setxattr(path, "system.posix_acl_default", value)
        return True
    except (AttributeError, OSError):
        return False


class FourthReviewTest(ReviewHelpers, Workdir):
    """네 번째 독립 검토가 찾은 곳과, 그 검토의 반박자가 권한 손질."""

    def cautions(self, rep, file):
        return [(c["line"], c["why"]) for c in rep["meaning_may_change"] if c["file"] == file]

    def log_entry(self, rep, name):
        return next(v for v in rep["verification"] if v["file"] == name)

    # ── 쓰기 ──

    def test_written_files_get_the_mode_a_plain_write_would_give(self):
        """새 파일은 open(dest, "w") 와 같은 권한이다(폴더의 기본 ACL 을 따름). 이미 있던 파일은 그 권한을 잇는다."""
        os.makedirs(self.out)
        default_acl(self.out)       # 받지 않는 파일 시스템이면 umask 만 견줌
        write(os.path.join(self.out, "plain.txt"), "x")
        write(os.path.join(self.out, "take.goethe"), "옛 글\n")
        os.chmod(os.path.join(self.out, "take.goethe"), 0o640)
        code, out = run_tool(self.src, "--out", self.out)
        self.assertEqual(code, 1, out)

        def mode(n):
            return os.stat(os.path.join(self.out, n)).st_mode & 0o777
        self.assertEqual(mode("shop.goethe"), mode("plain.txt"))
        self.assertEqual(mode("take.goethe"), 0o640)
        self.assertEqual(read(os.path.join(self.out, "take.goethe")), read(os.path.join(EXPECTED, "take.goethe")))
        self.assertFalse([n for n in os.listdir(self.out) if n.startswith(".migrate-")])

    def test_write_failure_stops_with_exit_2_and_names_what_was_written(self):
        real, calls = tool.write_new, []

        def flaky(dest, text):
            calls.append(dest)
            if len(calls) == 2:
                raise OSError(28, "No space left on device")
            real(dest, text)
        err = io.StringIO()
        with mock.patch.object(tool, "write_new", flaky), redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = tool.main([self.src, "--out", self.out])
        self.assertEqual(code, 2)
        self.assertIn("쓰지 못했습니다", err.getvalue())
        self.assertIn(calls[0], err.getvalue())
        self.assertIn(calls[1], err.getvalue())

    # ── 로그 ──

    def test_log_line_the_migration_breaks_before_the_old_monitor_stops_is_handed_over(self):
        """둘 다 읽지 못해도, 새 꼴이 옛 꼴이 읽은 줄에서 멈추면 옮긴 탓이다(넘기고 쓰지 않음)."""
        self.files(log_mix__jsonl='{"t": 0, "dir": "out", "event": "Charged", "order": 5}\n'
                                  '{"t": 1, "dir": "in", "event": "Submit", "order": "o9"}\n')
        code, rep = run_json(self.src, "--out", self.out)
        self.assertEqual(self.statuses(rep)["log_mix.jsonl"], "handed-over")
        self.assertFalse(os.path.exists(os.path.join(self.out, "log_mix.jsonl")))
        entry = self.log_entry(rep, "log_mix.jsonl")
        self.assertNotIn("옮긴 탓이 아님", entry["note"])
        self.assertIn("1번째 줄을 읽었고 2번째 줄에서 멈춤", entry["note"])

    def test_log_both_monitors_stop_on_the_same_line_compares_the_lines_before_it(self):
        """둘 다 같은 줄에서 멈추면 옮긴 탓이 아니고, 그 앞의 줄로 판정을 견준다. 빈 줄은 옮기며 빠지므로 줄을 맞춰 센다."""
        self.files(log_p__jsonl='{"t": 0, "dir": "in", "event": "Cancel", "order": "o1"}\n\n'
                                '{"t": 1, "dir": "in", "event": "Submit", "order": "o9"}\n')
        code, rep = run_json(self.src, "--out", self.out)
        self.assertEqual(self.statuses(rep)["log_p.jsonl"], "migrated")
        entry = self.log_entry(rep, "log_p.jsonl")
        self.assertFalse(entry["ok"])
        self.assertIn("3번째 줄에서 멈춤(옮긴 탓이 아님)", entry["note"])
        self.assertIn("그 앞의 1줄로 판정을 견줌", entry["note"])

    def test_log_read_in_one_world_is_ok_and_the_other_world_is_noted(self):
        """범위가 여럿이면, 옛 꼴과 새 꼴이 모두 읽는 범위가 있는 로그는 읽힌 것이다. 둘 다 읽지 못하는 범위는 말로 적는다."""
        os.rename(os.path.join(self.src, "small.world"), os.path.join(self.src, "a.world"))
        self.files(b__world="world b\n  stock A: on_hand 3\n  stock B: on_hand 1\n  order o1: total 0, A x 2, B x 1\n"
                            "  order o3: total 95, A x 2\n",
                   log2__jsonl='{"t": 0, "dir": "in", "event": "Cancel", "order": "o2"}\n')
        code, rep = run_json(self.src)
        entry = self.log_entry(rep, "log2.jsonl")
        self.assertTrue(entry["ok"], entry)
        self.assertEqual(entry["errors"], [])
        self.assertIn("범위 b.world: 옛 꼴의 로그 감시도", entry["note"])
        self.assertEqual(self.statuses(rep)["log2.jsonl"], "migrated")

    def test_log_is_compared_in_the_worlds_that_read_when_another_world_has_a_rejected_line(self):
        """범위 하나의 줄만 새 꼴이 받지 않으면, 기능과 함께 읽히는 다른 범위로 로그를 견준다."""
        shop = fix("shop.goethe").replace("type Count is integer, at least 0", "type Count is integer, at least 0, step 2")
        self.files(shop__goethe=shop,
                   small__world="world small\n  stock A: on_hand 2\n  stock B: on_hand 2\n"
                                "  order o1: total 0, A x 2, B x 2\n  order o2: total 95, A x 2\n",
                   big__world="world big\n  stock A: on_hand 3\n  stock B: on_hand 2\n"
                              "  order o1: total 0, A x 2, B x 2\n  order o2: total 95, A x 2\n")
        code, rep = run_json(self.src)
        self.assertTrue(any(h["line"] == 2 for h in self.handed(rep, "big.world")))
        entry = self.log_entry(rep, "log_ok.jsonl")
        self.assertTrue(entry["ok"], entry)
        self.assertIn("big.world", entry["note"])

    # ── 뜻이 바뀔 수 있는 곳 ──

    def test_type_caution_names_every_one_of_value_and_a_negative_lower_limit(self):
        shop = fix("shop.goethe").replace("type Count is integer, at least 0",
                                          "type Count is integer, at least 0\ntype Size is integer, one of 1, 2, 3\n"
                                          "type Gap is integer, between -5 and 5 inclusive")
        self.files(shop__goethe=shop)
        code, rep = run_json(self.src)
        whys = [why for _, why in self.cautions(rep, "shop.goethe")]
        self.assertTrue(any(w.startswith("type Size") and "one of 1, 2, 3" in w for w in whys), whys)
        self.assertTrue(any(w.startswith("type Gap") and "음수라서 막던 -5 이상 -1 이하의 값" in w for w in whys), whys)

    def test_define_with_a_one_of_or_fractional_lower_limit_is_a_caution(self):
        """결과 타입의 아래 한계를 글자로 0 이라 읽지 않는다(0.5, one of 의 가장 작은 값)."""
        for line in ("type Gap is integer, at least 0, one of 5, 10", "type Gap is decimal KRW, at least 0.5"):
            with self.subTest(line=line):
                shop = (fix("shop.goethe").replace("type Count is integer, at least 0",
                                                   "type Count is integer, at least 0\n" + line)
                        .replace("define available(stock) : Count", "define available(stock) : Gap"))
                self.files(shop__goethe=shop)
                code, rep = run_json(self.src)
                self.assertTrue(any("정의 available" in why for _, why in self.cautions(rep, "shop.goethe")))

    # ── 처음 값 ──

    def test_fallback_reads_a_yes_no_type_with_extra_spaces(self):
        shop = (fix("shop.goethe").replace("type Count is integer, at least 0",
                                           "type Count is integer, at least 0\ntype Flag is yes  or  no")
                .replace("  total : Money\n", "  total : Money\n  paid  : Flag\n")
                .replace("  lines : list of Item\n", "  lines : list of Item, unique by sku\n"))
        self.files(shop__goethe=shop)
        code, rep = run_json(self.src)
        self.assertIn(("small.world", 4, "Order o1: paid"), self.human(rep, "initial"))
        self.assertFalse(any("paid" in h["why"] for h in self.handed(rep, "small.world")))


def access_acl(path, uid):
    """path 에 접근 ACL(user::rw-, user:<uid>:rw-, group::---, mask::rw-, other::---)을 단다. 받지 않으면 None."""
    import struct
    undefined = 0xFFFFFFFF
    value = struct.pack("<I", 2) + b"".join(struct.pack("<HHI", tag, perm, ident) for tag, perm, ident in
                                           ((0x01, 6, undefined), (0x02, 6, uid), (0x04, 0, undefined),
                                            (0x10, 6, undefined), (0x20, 0, undefined)))
    try:
        os.setxattr(path, "system.posix_acl_access", value)
        return os.getxattr(path, "system.posix_acl_access")
    except (AttributeError, OSError):
        return None


class FifthReviewTest(ReviewHelpers, Workdir):
    """다섯 번째 독립 검토가 찾은 곳과, 그 검토의 반박자가 남긴 것 가운데 들인 것."""

    def log_entry(self, rep, name):
        return next(v for v in rep["verification"] if v["file"] == name)

    def test_log_line_the_old_monitor_read_before_stopping_off_the_log_is_handed_over(self):
        """옛 꼴이 로그의 줄이 아닌 곳(어휘의 재고)에서 멈춰도, 새 꼴이 멈춘 줄을 옛 꼴이 읽었으면 옮긴 탓이다. 이 범위는 옛
        꼴의 check 가 막지만(범위에 없는 재고), 감시는 범위의 재고를 보지 않으므로 그대로 돈다(lint.check_world_stocks)."""
        self.files(small__world="world small\n  stock A: on_hand 3\n  stock B: on_hand 1\n"
                                "  order o1: total 0, A x 2, B x 1\n  order o9: total 0, C x 1\n",
                   log_s__jsonl='{"t": 0, "dir": "out", "event": "Charged", "order": 5}\n'
                                '{"t": 1, "dir": "in", "event": "Submit", "order": "o9"}\n')
        code, rep = run_json(self.src, "--out", self.out)
        self.assertEqual(self.statuses(rep)["log_s.jsonl"], "handed-over")
        self.assertFalse(os.path.exists(os.path.join(self.out, "log_s.jsonl")))
        self.assertIn("1번째 줄까지를 읽고", self.log_entry(rep, "log_s.jsonl")["note"])

    def test_log_is_compared_in_every_world_even_with_small_world(self):
        """small.world 에서 둘 다 멈춰도, 다른 범위에서 옮긴 탓으로 멈추면 넘긴다(small.world 하나만 보지 않음)."""
        self.files(big__world="world big\n  stock A: on_hand 3\n  stock B: on_hand 1\n"
                              "  order o1: total 0, A x 2, B x 1\n  order o2: total 95, A x 2\n"
                              "  order o9: total 0, A x 1\n",
                   log_x__jsonl='{"t": 0, "dir": "in", "event": "Submit", "order": "o9"}\n'
                                '{"t": 1, "dir": "out", "event": "Charged", "order": 5}\n')
        code, rep = run_json(self.src, "--out", self.out)
        self.assertEqual(self.statuses(rep)["log_x.jsonl"], "handed-over")
        self.assertFalse(os.path.exists(os.path.join(self.out, "log_x.jsonl")))
        self.assertIn("범위 2개", self.log_entry(rep, "log_x.jsonl")["note"])

    def test_existing_file_keeps_its_owner_and_access_acl(self):
        os.makedirs(self.out)
        dest = os.path.join(self.out, "take.goethe")
        write(dest, "옛 글\n")
        acl = access_acl(dest, 1001)
        try:
            os.chown(dest, 65534, 65534)
            owned = True
        except OSError:
            owned = False
        before = os.stat(dest)
        code, out = run_tool(self.src, "--out", self.out)
        self.assertEqual(code, 1, out)
        after = os.stat(dest)
        self.assertEqual(read(dest), read(os.path.join(EXPECTED, "take.goethe")))
        self.assertEqual(after.st_mode & 0o777, before.st_mode & 0o777)
        if owned:
            self.assertEqual((after.st_uid, after.st_gid), (65534, 65534))
        if acl is not None:
            self.assertEqual(os.getxattr(dest, "system.posix_acl_access"), acl)

    def test_report_says_when_out_was_not_fully_written(self):
        real, calls = tool.write_new, []

        def flaky(dest, text):
            calls.append(dest)
            if len(calls) == 2:
                raise OSError(28, "No space left on device")
            real(dest, text)
        for as_json in (False, True):
            with self.subTest(as_json=as_json):
                shutil.rmtree(self.out, ignore_errors=True)
                calls.clear()
                out = io.StringIO()
                with mock.patch.object(tool, "write_new", flaky), redirect_stdout(out), redirect_stderr(io.StringIO()):
                    code = tool.main([self.src, "--out", self.out] + (["--json"] if as_json else []))
                self.assertEqual(code, 2)
                if as_json:
                    e = json.loads(out.getvalue())["write_error"]
                    self.assertEqual(e["written"], calls[:1])
                    self.assertIn(calls[1], e["not_written"])
                else:
                    self.assertIn("다 쓰지 못했습니다", out.getvalue())
                    self.assertNotIn("에 썼습니다", out.getvalue())

    def test_negative_part_of_the_type_caution_names_only_values_of_the_type(self):
        shop = fix("shop.goethe").replace("type Count is integer, at least 0",
                                          "type Count is integer, at least 0\ntype E1 is integer, one of -3, 0, 3\n"
                                          "type E2 is integer, between -10 and -4 inclusive, step 2")
        self.files(shop__goethe=shop)
        code, rep = run_json(self.src)
        whys = [c["why"] for c in rep["meaning_may_change"] if c["file"] == "shop.goethe"]
        self.assertTrue(any(w.startswith("type E1") and "음수라서 막던 음수 값 -3을" in w for w in whys), whys)
        self.assertTrue(any(w.startswith("type E2") and "-10 이상 -4 이하의 step 2 눈금 위의 값" in w for w in whys), whys)



def named_default_acl(path, uid):
    """path 에 이름 있는 사용자를 둔 기본 ACL(user::rwx, user:<uid>:rw-, group::r-x, mask::rwx, other::r-x)을 단다.
    파일 시스템이 받지 않으면 False."""
    import struct
    undefined = 0xFFFFFFFF
    value = struct.pack("<I", 2) + b"".join(struct.pack("<HHI", tag, perm, ident) for tag, perm, ident in
                                           ((0x01, 7, undefined), (0x02, 6, uid), (0x04, 5, undefined),
                                            (0x10, 7, undefined), (0x20, 5, undefined)))
    try:
        os.setxattr(path, "system.posix_acl_default", value)
        return True
    except (AttributeError, OSError):
        return False


class SixthReviewTest(ReviewHelpers, Workdir):
    """여섯 번째 독립 검토가 찾은 곳."""

    # 옛 꼴의 check 는 범위에 없는 재고(C)를 막지만, 감시는 범위의 재고를 보지 않으므로 그대로 돈다(lint.check_world_stocks)
    WORLD_C = ("world small\n  stock A: on_hand 3\n  stock B: on_hand 1\n"
               "  order o9: total 0, C x 1\n  order o1: total 0, A x 2, B x 1\n")

    def log_entry(self, rep, name):
        return next(v for v in rep["verification"] if v["file"] == name)

    def test_old_monitor_that_read_the_line_counts_even_when_the_deadline_falls_on_it(self):
        """옛 꼴이 로그의 줄이 아닌 곳에서 멈추고, 기한이 새 꼴이 멈춘 줄의 때와 같아도(로그의 끝의 기한 검사는 기한과 같은
        때도 봄) 옛 꼴이 그 줄을 읽었으면 옮긴 탓으로 넘긴다.
        W1 의 기한은 로그에 PayRequested 의 줄이 있어야 시작한다(결정 480)."""
        take = fix("take.goethe").replace(
            "within\n  none\n",
            "within\n  W1  within 5 seconds of PayRequested(order): for every other in orders: all_fit(other)\n"
            "      requires monitored\n")
        self.files(take__goethe=take, small__world=self.WORLD_C,
                   log_d__jsonl='{"t": 0, "dir": "in", "event": "Submit", "order": "o1"}\n'
                                '{"t": 0, "dir": "out", "event": "PayRequested", "order": "o1"}\n'
                                '{"t": 5, "dir": "out", "event": "Charged", "order": 5}\n'
                                '{"t": 6, "dir": "in", "event": "Cancel", "order": "o1"}\n')
        code, rep = run_json(self.src, "--out", self.out)
        self.assertEqual(self.statuses(rep)["log_d.jsonl"], "handed-over")
        self.assertFalse(os.path.exists(os.path.join(self.out, "log_d.jsonl")))
        self.assertIn("3번째 줄까지를 읽고", self.log_entry(rep, "log_d.jsonl")["note"])

    def test_monitor_that_stops_with_an_exception_in_one_world_does_not_lose_the_folder(self):
        """옛 꼴의 감시가 한 범위에서 예외로 멈춰도 묶음은 옮기고, 그 범위는 견주지 못했다고 적는다. 예전에는 기한 검사의 음수 뺄셈이 그런
        예외였다. 이제 그 기한의 위반이라(C-76) 두 범위를 모두 견주고, 멈추는 것은 검사기의 결함뿐이라 여기서 만든다."""
        take = fix("take.goethe").replace(
            "within\n  none\n",
            "within\n  W1  within 5 seconds of PayRequested(order): whenever order.state is one of Cancelled: "
            "order.total-10 at least 0\n      requires monitored\n").replace(
            "o1.total-10 equals 0", "o1.total-10 equals 20")
        self.files(take__goethe=take,
                   small__world="world small\n  stock A: on_hand 3\n  stock B: on_hand 1\n"
                                "  order o1: total 20, A x 2, B x 1\n  order o2: total 95, A x 2\n",
                   big__world="world big\n  stock A: on_hand 3\n  stock B: on_hand 1\n"
                              "  order o1: total 0, A x 2, B x 1\n",
                   log_w__jsonl='{"t": 0, "dir": "in", "event": "Submit", "order": "o1"}\n'
                                '{"t": 0, "dir": "out", "event": "PayRequested", "order": "o1"}\n'
                                '{"t": 1, "dir": "in", "event": "Cancel", "order": "o1"}\n'
                                '{"t": 6, "dir": "in", "event": "Cancel", "order": "o1"}\n')
        real, missed = tool.monitor.run_monitor, set()

        def told(args):
            res = real(args)
            missed.update(os.path.basename(args.world) for d in res.get("findings") or [] if d["code"] == "deadline-missed")
            return res
        with mock.patch.object(tool.monitor, "run_monitor", told):
            code, rep = run_json(self.src, "--out", self.out + "-whole")
        self.assertIn("범위 2개(big.world, small.world)마다 견줌", self.log_entry(rep, "log_w.jsonl")["note"])
        self.assertEqual(missed, {"big.world"})     # 음수 뺄셈인 기한을 실제로 보았다(로그에 기점의 출력이 있어야 시작함. 결정 480)

        def broken(args):
            if os.path.basename(args.world) == "big.world":
                raise RuntimeError("시험")
            return real(args)
        with mock.patch.object(tool.monitor, "run_monitor", broken):
            code, rep = run_json(self.src, "--out", self.out)
        st = self.statuses(rep)
        self.assertEqual(st["take.goethe"], "migrated", rep)
        self.assertEqual(st["log_w.jsonl"], "migrated", rep)
        self.assertTrue(os.path.exists(os.path.join(self.out, "log_w.jsonl")))
        self.assertIn("끝까지 돌지 못하고 멈춤(RuntimeError: 시험)", self.log_entry(rep, "log_w.jsonl")["note"])

    def test_note_does_not_claim_a_shortened_run_when_both_stop_off_the_log(self):
        self.files(small__world=self.WORLD_C,
                   log_n__jsonl='{"t": 0, "dir": "in", "event": "Cancel", "order": "o1"}\n'
                                '{"t": 1, "dir": "in", "event": "Submit", "order": "o9"}\n')
        code, rep = run_json(self.src, "--out", self.out)
        self.assertEqual(self.statuses(rep)["log_n.jsonl"], "migrated")
        note = self.log_entry(rep, "log_n.jsonl")["note"]
        self.assertIn("옛 꼴과 새 꼴의 로그 감시 모두 로그의 줄이 아닌 곳에서 멈춰", note)
        self.assertNotIn("새 꼴이 멈춘", note)

    def test_existing_file_without_acl_does_not_take_the_folder_default_acl(self):
        os.makedirs(self.out)
        if not named_default_acl(self.out, 1001):
            self.skipTest("파일 시스템이 ACL 을 받지 않음")
        dest = os.path.join(self.out, "take.goethe")
        fd = os.open(dest, os.O_WRONLY | os.O_CREAT, 0o640)
        os.close(fd)
        try:                                            # 기본 ACL 에서 받은 접근 ACL 을 지워 ACL 이 없는 파일로 만든다
            os.removexattr(dest, "system.posix_acl_access")
        except OSError:
            pass
        os.chmod(dest, 0o640)
        code, out = run_tool(self.src, "--out", self.out)
        self.assertEqual(code, 1, out)
        with self.assertRaises(OSError):
            os.getxattr(dest, "system.posix_acl_access")
        self.assertEqual(os.stat(dest).st_mode & 0o777, 0o640)
        # 새 파일은 open(dest, "w") 처럼 폴더의 기본 ACL 을 받는다
        self.assertTrue(os.getxattr(os.path.join(self.out, "shop.goethe"), "system.posix_acl_access"))

    def test_group_is_kept_when_the_owner_cannot_be(self):
        os.makedirs(self.out)
        dest = os.path.join(self.out, "take.goethe")
        write(dest, "옛 글\n")
        try:
            os.chown(dest, 65534, 65534)
        except OSError:
            self.skipTest("소유자를 바꿀 수 없음")
        real, calls = os.chown, []

        def chown(path, uid, gid, *a, **k):
            calls.append((uid, gid))
            if uid != -1:
                raise PermissionError(1, "Operation not permitted")
            return real(path, uid, gid, *a, **k)
        with mock.patch.object(tool.os, "chown", chown), redirect_stdout(io.StringIO()):
            code = tool.main([self.src, "--out", self.out])
        self.assertEqual(code, 1)
        self.assertEqual(calls, [(65534, 65534), (-1, 65534)])
        self.assertEqual(os.stat(dest).st_gid, 65534)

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
            # 결과 타입이 yes or no 인 정의의 맨 부름은 새 꼴에서 equals yes, equals no 로 쓴다(결정 260, 2단계의 바)
            ("all_fit(order)", "all_fit(order: order) equals yes"),
            ("not all_fit(order)", "all_fit(order: order) equals no"),
            ("not (all_fit(order))", "not (all_fit(order: order) equals yes)"),
            ("(all_fit(o1)) and not all_fit(o2)",
             "(all_fit(order: o1) equals yes) and (all_fit(order: o2) equals no)"),
            ("whenever all_fit(o1): not all_fit(o2)",
             "whenever all_fit(order: o1) equals yes: all_fit(order: o2) equals no"),
            ("available(stock of A.sku) at least 1", "available(stock: stock of A.sku) at least 1"),
            ("not o1.total at most 3", "not (o1.total at most 3)"),
            ("o1.total-1 at least 2", "(o1.total - 1) at least 2"),
            ("count of Charged(o1) at most 1", "(count of Charged(o1)) at most 1"),
            ("o1.total at most 1 and fits(stock of A.sku, A)",
             "(o1.total at most 1) and (fits(stock: stock of A.sku, item: A) equals yes)"),
            ("all_fit(o1) and all_fit(o2) and o1.total equals 0",
             "(all_fit(order: o1) equals yes) and (all_fit(order: o2) equals yes) and (o1.total equals 0)"),
            ("whenever o1.total at least 1 and all_fit(o1): o1.state equals Paid",
             "whenever ((o1.total at least 1) and (all_fit(order: o1) equals yes)): o1.state equals Paid"),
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


class PolicyTest(Workdir):
    """새 꼴에는 policy 절이 없다(2단계의 바). 도구가 none 만 적은 옛 절을 지우고, 그 절의 주석은 남긴다."""

    def test_the_section_and_its_blank_line_are_dropped(self):
        old = read(os.path.join(self.src, "take.goethe"))
        self.assertIn("\npolicy\n  none\n\ndelegated\n", old)
        code, rep = run_json(self.src, "--out", self.out)
        new = read(os.path.join(self.out, "take.goethe"))
        self.assertNotIn("policy", new)
        self.assertIn("within\n  none\n\ndelegated\n", new)
        self.assertEqual(rep["verification"][0]["errors"], [], rep["verification"])

    def test_comments_in_the_section_stay(self):
        p = os.path.join(self.src, "take.goethe")
        write(p, read(p).replace("\npolicy\n  none\n\n", "\npolicy  -- 정책\n  none  -- 아직 없음\n\n-- 맡긴 것\n"))
        run_json(self.src, "--out", self.out)
        new = read(os.path.join(self.out, "take.goethe"))
        self.assertIn("within\n  none\n\n-- 정책\n-- 아직 없음\n\n-- 맡긴 것\ndelegated\n", new)

    def test_lines_between_the_head_and_none(self):
        """머리와 none 사이의 주석 줄과 빈 줄이 있어도 none 을 남기지 않는다. 앞 절이 표이면 남은 none 을 읽지 못한다."""
        p = os.path.join(self.src, "take.goethe")
        old = read(p).replace("\npolicy\n  none\n\n", "\n")
        for mid, left in (("  -- 정책 없음\n", "\n  -- 정책 없음\n\n"), ("-- 정책 없음\n", "\n-- 정책 없음\n\n"), ("\n", "\n")):
            with self.subTest(mid=mid):
                write(p, old.replace("\nalways\n", f"\npolicy\n{mid}  none\n\nalways\n"))
                rep = run_json(self.src, "--out", self.out)[1]
                self.assertEqual(rep["verification"][0]["errors"], [], rep["verification"])
                self.assertIn(f"  requires checked\n{left}always\n", read(os.path.join(self.out, "take.goethe")))


class CorpusTest(unittest.TestCase):
    """저장소의 파일에 미리 보기(--out 없음)로 돌려도 멈추지 않는다. 파일을 고치지 않는다(1단계의 사부터 저장소의 파일은 새 꼴)."""

    def test_prototype_preview(self):
        """1단계의 사가 prototype 을 새 꼴로 옮겼으므로, 미리 보기는 어느 파일도 옮기지 않고(already-new) 남은 것이 없어
        종료 코드 0이다. 승인 기록은 옮기지 않는다는 참고만 남는다. 옛 꼴 한 벌을 옮기는 것은 tests/fixtures/c37-migrate 가 본다."""
        d = os.path.join(GOETHE_LANG, "prototype")
        before = snapshot(d)
        code, rep = run_json(d)
        self.assertEqual(code, 0, rep)
        self.assertEqual(snapshot(d), before)
        goethe = [f for f in rep["files"] if f["file"].endswith(".goethe")]
        self.assertTrue(goethe)
        self.assertEqual({f["status"] for f in goethe}, {"already-new"})
        for key in ("human_values", "handed_over", "added_declarations", "meaning_may_change", "verification"):
            self.assertEqual(rep[key], [], key)
        self.assertTrue(any(n.startswith("place_order.approval: 승인 기록은 옮기지 않습니다") for n in rep["notes"]))


if __name__ == "__main__":
    unittest.main()
