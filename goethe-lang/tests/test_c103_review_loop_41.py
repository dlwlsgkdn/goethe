# -*- coding: utf-8 -*-
"""C-103 의 시험(평가 반복 41바퀴의 넷).

41-1: ignored 행이 처리한 타이머의 사건도 count of 에 세므로, 그 횟수를 기다리는 기한을 채운다. 예전의 check 는 처리로 끝나는 행만 보아 막았다. 고정 자료는
fixtures/c103/fitting 이다.
41-3 의 답(결정 479): 기한은 마지막 기점 뒤에 한 번도 성립하지 않은 동안만 기다린다. 한 번 채워진 뒤 머물 수 없는 상태에 다시 들어오면, 다시 들어오는 사건에서
시작하는 기한이 있어야 한다. 예전에는 조건이 지금 거짓이기만 하면 기다리는 것으로 쳤다. 고정 자료는 fixtures/c103/task 다.
41-4: README 의 모듈 표의 차례가 실제 import 와 맞는다.

출력째로 지키는 것은 적합성 사례 c103-* 이다.

  cd goethe-lang
  python3 -m unittest tests.test_c103_review_loop_41
"""
import ast
import os
import re
import unittest

from tests.test_c94_review_loop_32 import folder
from goethe_lang.lint import load
from goethe_lang.model import Model
from goethe_lang.questions import judge

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
IGNORED = "| 4 | Dropped | DayBefore | ignored |"
L1 = "  L1  within 1 hours of Begun(task): task.state equals Finished\n      requires checked\n"
L2 = "  L2  within 1 hours of Unseal(task): task.state equals Finished\n      requires checked\n"
T2 = "  timer T2 : LateAgain: only after Unseal, at most 1 in total; if broken: drop\n"
UNSEAL = "| 4 | Finished          | Unseal                  | any  | Working  | nothing | nothing |"
AUDIT = "| 3 | Working           | Audit                   | any  | Auditing | nothing | nothing |"
MET = "{} 은(는) 마지막 기점 사건 {} 뒤에 이미 성립했음"
NOT_YET = "{} 의 기점 사건 {} 이(가) 아직 일어나지 않음"


def errors(res):
    return [d for d in res["diagnostics"] if d["severity"] == "error"]


def codes(res):
    return sorted((d["code"], d["who"]) for d in errors(res))


def missing(res):
    """기다리는 기한이 없다고 한 상태와 그 까닭."""
    return {d["params"]["state"]: d["params"]["why"] for d in errors(res) if d["code"] == "no-deadline"}


class Case(unittest.TestCase):
    def check(self, name, file, *edits, more=()):
        """고정 자료 name 의 기능을 edits 만큼 고쳐 check 한 결과."""
        self.c = folder(self, name, "c103")
        for old, new in edits:
            self.c.edit(file, old, new)
        return self.c.run("check", file, "--world", "small.world", *more)

    def fitting(self, *edits, **kw):
        return self.check("fitting", "remind.goethe", *edits, **kw)

    def task(self, *edits, **kw):
        return self.check("task", "finish_task.goethe", *edits, **kw)


class IgnoredTimerTest(Case):
    """41-1. ignored 는 하는 일이 없는 전이와 같은 답을 낸다."""

    def test_an_ignored_event_is_counted(self):
        res = self.fitting()
        self.assertEqual((res["exit"], errors(res)), (0, []))
        res = self.fitting((IGNORED, "| 4 | Dropped | DayBefore | any  | Dropped | nothing | nothing |"))
        self.assertEqual((res["exit"], errors(res)), (0, []))

    def test_steps_the_table_does_not_take(self):
        """넘긴 칸과 impossible 행에 닿은 사건은 세지 않으므로 기한을 채우지 못한다. 전과 같다."""
        res = self.fitting((IGNORED, "| 4 | Dropped | DayBefore | handled by Elsewhere |"), ("delegated\n  none", "delegated\n  D1  Elsewhere: takes over"))
        self.assertIn(("within", "L1"), codes(res))
        res = self.fitting((IGNORED, "| 4 | Dropped | DayBefore | impossible since T1 |"))
        self.assertEqual([c for c, _ in codes(res)], ["impossible-reached", "within"])

    def test_ignoring_a_timer_is_not_a_way_out(self):
        """상태는 그대로이므로 머물 수 없는 상태를 벗어나게 하지는 못한다. timer-exit 는 전과 같다."""
        res = self.fitting(("resting: Fresh, Booked, Dropped", "resting: Fresh, Booked"))
        self.assertEqual([(d["code"], d["params"]["state"]) for d in errors(res)], [("timer-exit", "Dropped"), ("no-deadline", "Dropped")])

    def test_the_first_state(self):
        """처음 상태에는 시작된 기한이 있을 수 없다. 기한을 적으라고 하지 않고 resting 에 넣는 길만 말한다."""
        res = self.fitting(("resting: Fresh, Booked, Dropped", "resting: Booked, Dropped"))
        [d] = [d for d in errors(res) if d["code"] == "no-deadline"]
        self.assertEqual((d["params"]["state"], d["params"]["form"], d["trace"]), ("Fresh", "initial", []))
        self.assertTrue(d["message"].endswith("resting 에 넣습니다"))
        self.assertNotIn("within 문장을", d["message"])


class ReenteredStateTest(Case):
    """결정 479 의 앞뒤 비교 표. 예전의 검사기는 COVERED 와 BLOCKED 를 모두 통과시켰다."""
    BEGUN = (UNSEAL, UNSEAL.replace("| nothing | nothing |", "| nothing | Begun() |"))
    TO_AUDIT = (UNSEAL, UNSEAL.replace("Working ", "Auditing"))
    COUNTS = (L1, L1.replace("task.state equals Finished", "(count of Closed(task)) equals (count of Begun(task))"))
    CLOSED = (("emitted  : Begun\n", "emitted  : Begun, Closed\n"),
              ("| 2 | Working, Auditing | Finish, Late, LateAgain | any  | Finished | nothing | nothing |",
               "| 2 | Working, Auditing | Finish, Late, LateAgain | any  | Finished | nothing | Closed() |"))
    COVERED = (
        ("다시 여는 사건에도 기한이 있음", ()),
        ("기점이 들어올 때마다 다시 일어남", ((L2, ""), BEGUN)),
        ("채워지기 전에 다른 머물 수 없는 상태로 옮겨 감", ((L2, ""), (UNSEAL, UNSEAL.replace("Working ", "Finished")))),
        ("조건이 두 횟수를 견줌. 기점이 다시 일어남", ((L2, ""), BEGUN, COUNTS) + CLOSED),
    )
    BLOCKED = (
        ("다시 들어오는데 기한이 첫 사건에만 있음", ((L2, ""),), {"Working": MET.format("L1", "Begun"), "Auditing": MET.format("L1", "Begun")}),
        ("채워진 뒤 다른 머물 수 없는 상태로 들어감", ((L2, ""), TO_AUDIT), {"Auditing": MET.format("L1", "Begun")}),
    )

    def test_the_table(self):
        for name, edits in self.COVERED:
            with self.subTest(name):
                res = self.task(*edits)
                self.assertEqual((res["exit"], errors(res)), (0, []))
        for name, edits, states in self.BLOCKED:
            with self.subTest(name):
                res = self.task(*edits)
                self.assertEqual((res["exit"], missing(res), len(errors(res))), (1, states, len(states)))

    def test_what_the_error_says(self):
        """다시 들어온 상태이면 들어온 사건의 이름과 함께 거기서 시작하는 기한을 적으라고 한다. 처음 들어온 상태이면 전의 할 일이다."""
        again, first = errors(self.task((L2, "")))
        self.assertEqual((again["params"]["state"], again["params"]["form"], again["params"]["enter"]), ("Working", "again", "Unseal"))
        self.assertEqual(again["trace"], [["Begin", "a"], ["Finish", "a"], ["Unseal", "a"]])
        self.assertIn("다시 들어오는 사건 Unseal 에서 시작하고", again["message"])
        self.assertEqual((first["params"]["state"], first["params"].get("form")), ("Auditing", None))
        self.assertIn("이 상태에 들어갈 때의 사건에서 시작하고", first["message"])

    def test_the_search_itself_is_the_same(self):
        """따로 걷는 것은 탐색의 상태와 전이의 수, --max-states 의 뜻을 바꾸지 않는다."""
        whole = self.task()["exploration"]
        res = self.task((L2, ""))
        self.assertEqual((res["exploration"]["states"], res["exploration"]["edges"]), (whole["states"], whole["edges"]))
        res = self.task((L2, ""), more=("--max-states", str(whole["states"])))
        self.assertEqual((res["exploration"]["truncated"], list(missing(res))), (False, ["Working", "Auditing"]))

    def test_every_instance(self):
        self.c = folder(self, "task", "c103")
        self.c.edit("finish_task.goethe", L2, "")
        self.c.write("small.world", "world small\n  task a:\n  task b:\n")
        res = self.c.run("check", "finish_task.goethe", "--world", "small.world")
        self.assertEqual(set(missing(res)), {"Working", "Auditing"})
        self.c.edit("finish_task.goethe", L1, L1 + L2)
        self.assertEqual(self.c.run("check", "finish_task.goethe", "--world", "small.world")["exit"], 0)

    def test_the_timer_error_names_only_what_waits(self):
        """다시 들어온 상태의 타이머가 빠진 오류는 거기서 기다리는 L2 만 적는다. 예전에는 이미 채워진 L1 도 적었다(결정 477 의 5)."""
        res = self.task((T2, ""), (", LateAgain\n", "\n"), ("Auditing | Finish, Late, LateAgain |", "Auditing | Finish, Late |"),
                        ("Begin, Finish, Late, LateAgain |", "Begin, Finish, Late |"),
                        ("  | 8 | Waiting           | LateAgain               | impossible since T2 |\n", ""))
        self.assertIn(("timer-exit", "L2"), codes(res))
        self.assertNotIn("L1", [w for c, who in codes(res) if c == "timer-exit" for w in who.split(", ")])


class CutWalkTest(Case):
    """따로 걷는 것이 상한에 걸리면 통과시키지 않고, 다 보지 못했다고 한다(결정 479 의 5)."""

    def many(self, k):
        """다시 여는 사건을 k 개 더한 task. 저마다 한 번씩 오고 저마다의 타이머와 기한이 있다. 어느 사건으로 마지막에 들어왔는지는 상태에 없으므로
        같은 상태에서 기다리는 기한이 여럿으로 갈린다."""
        opens, lates = [f"Return{i}" for i in range(k)], [f"LateReturn{i}" for i in range(k)]
        both = list(enumerate(zip(opens, lates)))
        more = "".join(f", {e}" for e in opens)
        out = "".join(f", {e}" for e in lates)
        assumed = "".join(f"  A{i + 2}  {e}: only after Begin, at most 1 in total\n      if broken: drop\n" for i, (e, _) in both)
        timers = "".join(f"  timer T{i + 3} : {t}: only after {e}, at most 1 in total; if broken: drop\n" for i, (e, t) in both)
        rows = "".join(f"  | {12 + 2 * i} | Waiting | {e} | impossible since A{i + 2} |\n  | {13 + 2 * i} | Waiting | {t} | impossible since T{i + 3} |\n"
                       for i, (e, t) in both)
        dues = "".join(f"  L{i + 3}  within 1 hours of {e}(task): task.state equals Finished\n      requires checked\n" for i, (e, _) in both)
        self.c = folder(self, "task", "c103")
        for old, new in (("Late, LateAgain\n  emitted", f"Late, LateAgain{more}{out}\n  emitted"), ("\nobserves", assumed + "\nobserves"),
                         ("\nlifecycle", timers + "\nlifecycle"), ("Auditing | Finish, Late, LateAgain", "Auditing | Finish, Late, LateAgain" + out),
                         ("Begin, Finish, Late, LateAgain", "Begin, Finish, Late, LateAgain" + out), ("Finished          | Unseal", "Finished | Unseal" + more),
                         ("| Begin, Unseal", "| Begin, Unseal" + more), ("  requires checked\n\nalways", rows + "  requires checked\n\nalways"),
                         ("\ndelegated", dues + "\ndelegated")):
            self.c.edit("finish_task.goethe", old, new)
        self.c.edit("tasks.goethe", "event Unseal(task)\n", "event Unseal(task)\n" + "".join(f"event {e}(task)\n" for e in opens + lates))

    def test_it_says_so(self):
        self.many(3)
        command = ("finish_task.goethe", "--world", "small.world")
        res = self.c.run("check", *command)
        self.assertEqual((res["exit"], errors(res), res["exploration"]["truncated"]), (0, [], False))
        limit = str(res["exploration"]["states"])
        res = self.c.run("check", *command, "--max-states", limit)
        [d] = errors(res)
        self.assertEqual((res["exit"], d["code"], d["params"]["form"], res["exploration"]["truncated"]), (1, "truncated", "deadlines", False))
        self.assertIn(f"상태 상한 {limit}개에 걸려, 다시 들어온 상태를 기다리는 기한이 있는지 모두 보지는 못했습니다", d["message"])
        res = self.c.run("questions", *command, "--max-states", limit)      # 원본이 틀린 것이 아니므로 예전처럼 2 다
        self.assertEqual((res["exit"], [x["params"].get("form") for x in errors(res)]), (2, ["deadlines"]))
        # 변이의 탐색에서도 이 알림은 기각의 근거가 아니다. 상한에서 끊은 탐색처럼 다 보지 못한 것으로 센다
        vocab, feat, world, _ = load(self.c.path("finish_task.goethe"), self.c.path("small.world"))
        self.assertEqual(judge(Model(vocab, feat, world), int(limit)), ([], False))
        self.assertEqual(judge(Model(vocab, feat, world), 10 * int(limit)), ([], True))


class ReadmeModulesTest(unittest.TestCase):
    """41-4. README 의 모듈 표는 모든 모듈을 한 번씩 적고, 파일의 머리에서 가져오는 모듈을 모두 위에 둔다."""

    def test_the_order(self):
        with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as fh:
            text = fh.read()
        table = text[text.index("검사기 `prototype/goethe_lang/`의 모듈입니다."):text.index("## 지금 되지 않는 것")]
        named = re.findall(r"(?m)^\| `(\w+)\.py` \|", table)
        folder_ = os.path.join(ROOT, "prototype", "goethe_lang")
        self.assertEqual(sorted(named), sorted(f[:-3] for f in os.listdir(folder_) if f.endswith(".py") and f != "__init__.py"))
        for m in named:
            with open(os.path.join(folder_, m + ".py"), encoding="utf-8") as fh:
                body = ast.parse(fh.read()).body
            for n in body:
                if isinstance(n, ast.ImportFrom) and n.level == 1:
                    for used in [n.module] if n.module else [a.name for a in n.names]:
                        self.assertLess(named.index(used), named.index(m), f"{m} 이(가) {used} 을(를) 가져온다")


if __name__ == "__main__":
    unittest.main()
