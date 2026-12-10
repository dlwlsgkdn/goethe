# -*- coding: utf-8 -*-
"""평가 반복 5바퀴의 반영 가운데 검사기(C-46). 프로젝트 세션이 main 에서 한 평가의 오류 1: 꼴이 어긋난 증거 장부.

  cd goethe-lang
  python3 -m unittest tests.test_c46_review_fixes

고치기 전에는 기능 항목이나 그 안의 items, tested_impl, monitored_logs 의 꼴이 어긋난 장부를 check, test --impl,
monitor, audit 가 Traceback 으로 멈췄다(--json 은 internal-error). 장부를 읽는 한곳(ledger.ledger_load)이 처리하는
기능의 항목의 꼴을 보고 어긋나면 ledger-syntax 오류 한 줄로 끝낸다. 판정은 바꾸지 않았다. 꼴을 보지 않는 자리
(증거의 글, spec_hash, checked_run, tested_impl 의 실행 인자)가 어긋난 장부는 지금처럼 감사가 증거를 무효로 판정한다.
문법과 의미는 다르게 정하지 않았다. 출력째로 지키는 것은 적합성 사례 c46-ledger-* 이다.
발견의 목록과 처리는 docs/reviews/2026-12-09-review-loop-5.md 에 있다.
"""
import copy
import json
import os
import shutil
import tempfile
import unittest

from tests import conformance
from tests.test_c42_review_fixes import cli, codes

FIXTURES = os.path.join(conformance.GOETHE_LANG, "tests", "fixtures")
LEDGER = conformance.LEDGER

# 옛 꼴(place_order)과 새 꼴(vend_watch). 기능마다 장부를 쓰는 세 명령과 감사가 있다
FORMS = {
    "old": {"files": [os.path.join(conformance.PROTOTYPE, n) for n in
                      ("commerce.goethe", "place_order.goethe", "small.world", "order_service.py", "log_ok.jsonl")],
            "feature": "place_order.goethe", "name": "PlaceOrder", "world": None,
            "impl": "order_service.py", "log": "log_ok.jsonl"},
    "new": {"files": [os.path.join(FIXTURES, "c37", "vending.goethe"), os.path.join(FIXTURES, "c37", "vending.world"),
                      os.path.join(FIXTURES, "c37-log", "vend_watch.goethe"),
                      os.path.join(FIXTURES, "c37-log", "vend_impl.py"),
                      os.path.join(FIXTURES, "c37-log", "vend_ok.jsonl")],
            "feature": "vend_watch.goethe", "name": "VendWatch", "world": "vending.world",
            "impl": "vend_impl.py", "log": "vend_ok.jsonl"},
}
COMMANDS = ("check", "test", "monitor", "audit")

# ledger-syntax 의 조각마다 메시지에 들어가는 글
REASONS = {
    "entry": "의 항목은 사전이어야 합니다",
    "items": "의 items 는 문장의 이름을 열쇠로 하는 사전이어야 합니다",
    "item": "의 증거는 증거의 종류를 열쇠로 하는 사전이어야 합니다",
    "tested_impl": "의 tested_impl 은 글 path 와 hash 를 가진 사전이어야 합니다",
    "monitored_logs": "의 monitored_logs 는 로그마다 글 path 를 가진 사전을 두는 사전이어야 합니다",
}


class Folder:
    """한 꼴의 파일을 임시 폴더에 두고 명령을 돌린다(같은 인터프리터의 goethe.run). 원본은 건드리지 않는다."""

    def __init__(self, form):
        self.form = FORMS[form]
        self.dir = tempfile.mkdtemp(prefix="goethe-c46-")
        for f in self.form["files"]:
            shutil.copy(f, self.dir)

    def remove(self):
        shutil.rmtree(self.dir, True)

    def path(self, name):
        return os.path.join(self.dir, name)

    def argv(self, command):
        f = self.form
        world = ["--world", self.path(f["world"])] if f["world"] else []
        more = {"check": [], "test": ["--impl", self.path(f["impl"]), "--walks", "2", "--length", "3"],
                "monitor": [self.path(f["log"])], "audit": []}[command]
        return [command, self.path(f["feature"])] + more + world

    def run(self, command):
        return cli.run(self.argv(command))

    def put(self, ledger):
        with open(self.path(LEDGER), "w", encoding="utf-8") as fh:
            json.dump(ledger, fh, ensure_ascii=False, indent=2)

    def ledger(self):
        with open(self.path(LEDGER), encoding="utf-8") as fh:
            return json.load(fh)


def valid_ledger(form):
    """check, test --impl, monitor 가 쓴 바른 장부."""
    w = Folder(form)
    try:
        for c in ("check", "test", "monitor"):
            res = w.run(c)
            assert res["exit"] == 0, (form, c, res["diagnostics"])
        return w.ledger()
    finally:
        w.remove()


LEDGERS = {}


def ledger_of(form):
    if form not in LEDGERS:
        LEDGERS[form] = valid_ledger(form)
    return copy.deepcopy(LEDGERS[form])


def not_internal(test, res, what):
    """검사기가 멈추지 않았다. 사람용 CLI 의 Traceback 은 goethe.run 에서 internal-error 다."""
    test.assertNotIn("internal-error", [d["code"] for d in res["diagnostics"]], (what, res["diagnostics"]))
    test.assertIn(res["exit"], (0, 1, 2), what)


def ledger_syntax(test, res, piece, what):
    """오류가 ledger-syntax 하나뿐이고 종료 코드 2 다. 메시지에 그 조각의 글이 있다."""
    test.assertEqual((res["exit"], codes(res)), (2, ["ledger-syntax"]), (what, res["diagnostics"]))
    d = [x for x in res["diagnostics"] if x["code"] == "ledger-syntax"][0]
    test.assertIn(REASONS[piece], d["message"], what)
    test.assertEqual(d["location"]["role"], "ledger")
    return d


class EvaluationShapesTest(unittest.TestCase):
    """평가가 적은 네 꼴. 고치기 전에는 1, 2는 네 명령 모두, 3은 audit 가 멈췄다. 4(monitored_logs 의 항목이 글)는
    고치기 전의 main 에서 멈추지 않았다(감사가 그 기록을 거르고 monitored 를 무효로 판정, 종료 코드 1). 지시대로 꼴이 어긋난
    장부로 보고 ledger-syntax 로 끝낸다."""

    def shapes(self, form):
        name = FORMS[form]["name"]
        led = ledger_of(form)
        h = led[name]["spec_hash"]
        third = ledger_of(form)
        third[name]["tested_impl"]["path"] = [third[name]["tested_impl"]["path"]]
        fourth = ledger_of(form)
        fourth[name]["monitored_logs"] = {k: k for k in fourth[name]["monitored_logs"]}
        return [("1 기능 항목이 수", {name: 5}, "entry"),
                ("2 items 가 수", {name: {"spec_hash": h, "items": 5}}, "items"),
                ("3 tested_impl 의 path 가 목록", third, "tested_impl"),
                ("4 monitored_logs 의 항목이 글", fourth, "monitored_logs")]

    def test_both_forms_and_all_commands(self):
        for form in FORMS:
            for label, led, piece in self.shapes(form):
                for c in COMMANDS:
                    with self.subTest(form=form, shape=label, command=c):
                        w = Folder(form)
                        self.addCleanup(w.remove)
                        w.put(led)
                        d = ledger_syntax(self, w.run(c), piece, (form, label, c))
                        self.assertIn(f"기능 {FORMS[form]['name']} ", d["message"])
                        self.assertEqual(w.ledger(), led)    # 장부는 그대로다

    def test_the_first_repro(self):
        """지시의 재현: 옛 꼴의 check 가 {"PlaceOrder": 5} 를 한 줄 오류(종료 코드 2)로 끝낸다."""
        w = Folder("old")
        self.addCleanup(w.remove)
        w.put({"PlaceOrder": 5})
        d = ledger_syntax(self, w.run("check"), "entry", "check")
        self.assertTrue(d["message"].startswith("증거 장부 "), d["message"])   # 경로는 지금 폴더에서 본 것이다
        self.assertTrue(d["message"].endswith(".goethe-evidence.json 을(를) 읽지 못했습니다: "
                                              "기능 PlaceOrder 의 항목은 사전이어야 합니다"), d["message"])


def places(entry, at=()):
    """기능 항목 안의 자리(열쇠의 길). 문장(items 의 열쇠)과 로그는 종류마다 처음 것 하나만 본다."""
    yield at
    if isinstance(entry, dict):
        seen = set()
        for k, v in entry.items():
            if at in (("items",), ("monitored_logs",)):
                sig = tuple(sorted(v)) if isinstance(v, dict) else ()
                if sig in seen:
                    continue
                seen.add(sig)
            yield from places(v, at + (k,))


OTHERS = [5, "x", [1], {}, None, True]
DELETED = object()


def kind(v):
    return type(v).__name__ if not isinstance(v, bool) else "bool"


def expected(at, v):
    """변이에서 ledger-syntax 가 될 조각. 꼴을 보지 않는 자리이거나 꼴이 그대로면 None(지금처럼 판정한다)."""
    gone = v is DELETED
    if at == ():
        return "entry" if not isinstance(v, dict) else "items"     # 빈 사전에는 items 가 없다
    if at == ("items",):
        return None if isinstance(v, dict) else "items"
    if len(at) == 2 and at[0] == "items":
        return None if gone or isinstance(v, dict) else "item"
    if at == ("tested_impl",):
        return None if gone else "tested_impl"                   # 바꾼 값은 모두 path 와 hash 가 없다
    if len(at) == 2 and at[0] == "tested_impl" and at[1] in ("path", "hash"):
        return None if isinstance(v, str) else "tested_impl"
    if at == ("monitored_logs",):
        return None if gone or v == {} else "monitored_logs"
    if len(at) == 2 and at[0] == "monitored_logs":
        return None if gone else "monitored_logs"
    if len(at) == 3 and at[0] == "monitored_logs" and at[2] == "path":
        return None if isinstance(v, str) else "monitored_logs"
    return None


class MutationSweepTest(unittest.TestCase):
    """바른 장부의 기능 항목에서 값 하나를 지우거나 다른 종류의 값으로 바꾼 변이. 어느 명령도 멈추지 않는다.
    꼴을 보는 자리가 어긋나면 ledger-syntax, 꼴을 보지 않는 자리는 ledger-syntax 가 아니다(판정은 그대로).

    장부를 쓰는 세 명령(check, test --impl, monitor)은 같은 ledger_record 를 거친다. 모든 변이는 monitor 로 돌리고,
    check 와 test 는 조각마다 처음 변이만 돌린다. audit 는 모든 변이로 돌리되, 옛 꼴에서 꼴을 보지 않는 자리는 자리마다
    처음 변이만 돌린다(그 감사는 test 를 다시 돌려 오래 걸린다). 모든 변이를 네 명령으로 돌린 실험은
    docs/reviews/2026-12-09-review-loop-5.md 4절에 있다."""

    def mutations(self, form):
        name = FORMS[form]["name"]
        led = ledger_of(form)
        for at in places(led[name]):
            cur = led[name]
            for k in at:
                cur = cur[k]
            # 같은 종류의 값으로는 바꾸지 않는다(사전과 목록은 내용이 다르면 바꾼다)
            values = ([DELETED] if at else []) + [o for o in OTHERS if kind(o) != kind(cur)
                                                  or (isinstance(o, (dict, list)) and o != cur)]
            for v in values:
                m = copy.deepcopy(led)
                if not at:
                    m[name] = copy.deepcopy(v)
                else:
                    parent = m[name]
                    for k in at[:-1]:
                        parent = parent[k]
                    if v is DELETED:
                        del parent[at[-1]]
                    else:
                        parent[at[-1]] = copy.deepcopy(v)
                label = "/".join(map(str, at)) or "(항목)"
                yield (f"{'지움' if v is DELETED else '바꿈'} {label}" + ("" if v is DELETED else f" = {v!r}"),
                       at, m, expected(at, v))

    def test_no_command_stops(self):
        for form in FORMS:
            first, audited = set(), set()
            for label, at, led, piece in self.mutations(form):
                commands = ["monitor"]
                if piece or form != "old" or at not in audited:
                    audited.add(at)
                    commands.append("audit")
                if piece not in first:
                    first.add(piece)
                    commands = list(COMMANDS)
                for c in commands:
                    with self.subTest(form=form, mutation=label, command=c):
                        w = Folder(form)
                        self.addCleanup(w.remove)
                        w.put(led)
                        res = w.run(c)
                        not_internal(self, res, (form, label, c))
                        if piece:
                            ledger_syntax(self, res, piece, (form, label, c))
                        else:
                            self.assertNotIn("ledger-syntax", codes(res), (form, label, c))

    def test_the_sweep_reaches_every_piece(self):
        """변이가 꼴을 보는 조각 다섯과 꼴을 보지 않는 자리를 모두 지난다."""
        for form in FORMS:
            pieces = {piece for _, _, _, piece in self.mutations(form)}
            self.assertEqual(pieces, set(REASONS) | {None}, form)


class UnreadPlacesTest(unittest.TestCase):
    """꼴을 보지 않는 곳은 지금처럼 판정한다."""

    def test_other_features_entries_are_not_read(self):
        """처리하지 않는 기능의 항목은 읽지 않는다. 꼴이 어긋나도 오류가 아니고, 쓰는 명령은 그대로 남긴다."""
        for form in FORMS:
            for c in COMMANDS:
                with self.subTest(form=form, command=c):
                    w = Folder(form)
                    self.addCleanup(w.remove)
                    led = ledger_of(form)
                    led["Other"] = 5
                    w.put(led)
                    res = w.run(c)
                    not_internal(self, res, c)
                    self.assertNotIn("ledger-syntax", codes(res))
                    self.assertEqual(w.ledger()["Other"], 5)

    def test_a_record_without_run_arguments_is_still_void(self):
        """tested_impl 에 path 와 hash 만 있는 손으로 쓴 장부(c20-ledger-hand)는 꼴이 맞다. 감사가 실행 인자가 없다고
        tested 를 무효로 판정한다(C-20)."""
        w = Folder("old")
        self.addCleanup(w.remove)
        shutil.copy(os.path.join(FIXTURES, "c20-ledger-hand", LEDGER), w.dir)
        res = w.run("audit")
        self.assertEqual(res["exit"], 1)
        self.assertIn("tested-void", [d["code"] for d in res["diagnostics"]])
        self.assertNotIn("ledger-syntax", codes(res))

    def test_implementation_path_that_is_a_folder(self):
        """tested_impl 의 path 가 폴더를 가리키면(빈 글, ".") 구현 파일이 없는 것이다. 고치기 전에는 audit 가
        IsADirectoryError 로 멈췄다(변이를 넓혀 본 실험에서 찾은 이웃)."""
        for path in ("", ".", ".."):
            with self.subTest(path=path):
                w = Folder("old")
                self.addCleanup(w.remove)
                led = ledger_of("old")
                led["PlaceOrder"]["tested_impl"]["path"] = path
                w.put(led)
                res = w.run("audit")
                not_internal(self, res, path)
                void = [d for d in res["diagnostics"] if d["code"] == "tested-void"]
                self.assertEqual(len(void), 1, res["diagnostics"])
                self.assertIn(f"구현 {path} 을(를) 찾을 수 없습니다", void[0]["message"])


class MessageTest(unittest.TestCase):
    """JSON 이 아닌 장부의 글은 그대로다. 맨 위가 사전이 아닌 JSON 은 이제 그렇게 적는다(고치기 전에는 'JSON 이 아닙니다')."""

    def test_not_json_and_top(self):
        for text, tail in (("{not json", "JSON 이 아닙니다"), ("[1]", "맨 위는 기능의 이름을 열쇠로 하는 사전이어야 합니다"),
                           ("null", "맨 위는 기능의 이름을 열쇠로 하는 사전이어야 합니다")):
            with self.subTest(text=text):
                w = Folder("old")
                self.addCleanup(w.remove)
                with open(w.path(LEDGER), "w", encoding="utf-8") as fh:
                    fh.write(text)
                res = w.run("audit")
                self.assertEqual((res["exit"], codes(res)), (2, ["ledger-syntax"]))
                d = [x for x in res["diagnostics"] if x["code"] == "ledger-syntax"][0]
                self.assertTrue(d["message"].endswith(f".goethe-evidence.json 을(를) 읽지 못했습니다: {tail}"))
                self.assertEqual(d["params"]["reason"], tail)


if __name__ == "__main__":
    unittest.main()
