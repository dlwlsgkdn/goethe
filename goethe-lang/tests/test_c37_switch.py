# -*- coding: utf-8 -*-
"""goethe 2 1단계의 사(전환): 옛 꼴을 오류로 올리고 새 꼴의 판정을 더한 것.

  cd goethe-lang
  python3 -m unittest tests.test_c37_switch

시험 자료는 tests/fixtures/c37-switch/ 이다. 기본은 어휘 counter.goethe(Counter), 기능 count_up_down.goethe(CountUpDown),
범위 counter.world(bound Counter.value: up to 2) 이고, 시험마다 그 글을 조금 바꾼 사본을 임시 폴더에 두고 읽는다.
출력째로 지키는 것은 적합성 사례 c37-switch-* 이다.

- 옛 꼴(머리줄에 grammar: 2 가 없는 파일)은 오류다(결정 140). decimal 도 오류다(결정 146).
- 6칸 행, when 칸의 always, 경로 없는 lifecycle 머리줄은 오류다(결정 168의 3, PR #172의 남은 질문).
- 효과의 대상은 부록의 target 꼴이고, 그 기능의 대상 자신의 필드나 (changes) 가 아닌 필드에 주는 효과는 오류다.
- 다른 엔티티를 가리키는 참조끼리의 equals 는 expr-kind 다.
- 받는 사건은 어휘에 선언한다(결정 190의 check). 같은 이름을 received·resting: 에 두 번 적으면 주의다(3-1).
- 범위의 겹친 인스턴스, 겹친 필드, 둘째 world 머리줄과 기능의 겹친 문장 번호는 오류다(3-1).
- examples 의 trace 에 받지 않는 사건은 example-trace 다(5-1). 받는 사건의 값의 이름은 yes, no, 열거 값과 다르다(5-2).
- examples 의 expect 가 읽지 못하는 이름(범위에 없는 이름, 표의 대상이 아닌 인스턴스에 붙인 .필드)은 example-expect 다(6-1의
  (가), 결정 213). lifecycle 표의 next 칸의 모르는 상태는 읽을 때의 오류 next-unknown-state 다(6-2의 (가), 결정 214).
- 엔티티 이름은 범위의 줄 낱말과 다르다(PR #169의 넘길 것).
- 범위의 끝에서 끊은 탐색은 bound 안에서 닿지 못한 행을 주의로 적고(결정 156의 (나)), questions 와 diff 도 끊은 곳을
  주의로 적는다(PR #169의 넘길 것).
- 기록 형식 2판의 로그: "v" 키가 있으면 2판이고 옛 꼴의 줄은 오류다. 목록의 항목 인자는 필드의 사전이다(S-4).
  범위가 열지 않은 받은 값도 그 타입의 값이면 받아 대조하고 센다. 대상만 정한 출력으로 견준 줄의 다른 인자와 값을 본다.
- 결과의 형식 4: monitor 의 beyond_bound, unopened_values 와 audit 의 reliance 의 키는 늘 있다(있을 때만 있는 키는
  prototype/goethe_lang/result.py 의 글).
- 검사기 검토의 발견(F1~F10)을 고친 것: ReviewFixes(읽을 때의 오류와 audit 의 차례), ReviewFixesText(글),
  ReviewFixesMonitor(진술이 다음 상태를 정하지 못하는 걸음에서 멈추는 monitor).
"""
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

from tests import conformance

sys.path.insert(0, conformance.PROTOTYPE)

from goethe_lang import cli, result, syntax  # noqa: E402
from goethe_lang.errors import GoetheError  # noqa: E402
from goethe_lang.impl import short  # noqa: E402
from goethe_lang.ir import NV  # noqa: E402
from goethe_lang.model import Model  # noqa: E402

import goethe  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
FIX = os.path.join(HERE, "fixtures", "c37-switch")
NAMES = {"vocab": "counter.goethe", "feature": "count_up_down.goethe", "world": "counter.world"}


def text(name):
    with open(os.path.join(FIX, name), encoding="utf-8") as fh:
        return fh.read()


class Files:
    """시험 자료의 사본을 임시 폴더에 둔다. 바꿀 글은 (옛 글, 새 글)의 짝으로 준다."""

    def __init__(self, test, **names):
        self.dir = tempfile.mkdtemp(prefix="goethe-c37-switch-")
        test.addCleanup(shutil.rmtree, self.dir, True)
        names = dict(NAMES, **names)
        self.names = names
        self.texts = {k: text(v) for k, v in names.items()}

    def edit(self, key, old, new):
        assert old in self.texts[key], old
        self.texts[key] = self.texts[key].replace(old, new, 1)
        return self

    def put(self, name, body):
        with open(os.path.join(self.dir, name), "w", encoding="utf-8") as fh:
            fh.write(body)
        return os.path.join(self.dir, name)

    def write(self):
        """사본은 한 폴더에 둔다(자료의 하위 폴더 이름은 뗀다)."""
        for k, t in self.texts.items():
            self.put(os.path.basename(self.names[k]), t)
        return (os.path.join(self.dir, os.path.basename(self.names["feature"])),
                os.path.join(self.dir, os.path.basename(self.names["world"])))

    def load(self):
        feat, world = self.write()
        return syntax.load(feat, world)

    def errors(self):
        try:
            self.load()
        except GoetheError as e:
            return [(d.code, d.message) for d in e.diagnostics]
        raise AssertionError("오류가 나지 않았습니다")

    def run(self, *argv):
        """goethe.run 의 결과(--json 의 사전). 명령의 인자에서 {feature}, {world} 를 사본의 경로로 바꾼다."""
        feat, world = self.write()
        args = [a.format(feature=feat, world=world, dir=self.dir) for a in argv]
        with redirect_stdout(io.StringIO()):
            return goethe.run(args)


def codes(errs):
    return [c for c, _ in errs]


def errors_of(res):
    """결과의 진단 가운데 오류의 코드(차례대로). 읽을 때의 오류가 아닌 것(충돌, 닫힘 검사)은 errors 가 아니라 여기에 있다."""
    return [d["code"] for d in res["diagnostics"] if d["severity"] == "error"]


class OldForm(unittest.TestCase):
    def test_old_form_feature_is_an_error(self):
        f = Files(self).edit("feature", "uses Counter  grammar: 2", "uses Counter")
        errs = f.errors()
        self.assertEqual(codes(errs), ["grammar-form"])
        self.assertIn("옛 꼴", errs[0][1])

    def test_old_form_vocabulary_is_an_error(self):
        f = Files(self).edit("vocab", "owner: human  grammar: 2", "owner: human")
        self.assertIn("grammar-form", codes(f.errors()))

    def test_decimal_is_an_error(self):
        f = Files(self).edit("vocab", "type Number is integer, between 0 and 9 inclusive",
                             "type Number is decimal, between 0 and 9 inclusive")
        self.assertIn("type-limit", codes(f.errors()))


class Rows(unittest.TestCase):
    ROW1 = "| 1 | Active | Increment | counter.value less than 9       | Active | counter.value increases by 1 since guard | Incremented()      |"

    def test_six_cell_row_is_an_error(self):
        f = Files(self).edit("feature", self.ROW1,
                             "| 1 | Active | Increment | counter.value less than 9 | Active | Incremented() |")
        self.assertIn("row-form", codes(f.errors()))

    def test_always_in_the_when_cell_is_an_error(self):
        f = Files(self).edit("feature", "| 4 | Active | Decrement | not (counter.value at least 1)  |",
                             "| 4 | Active | Decrement | always                          |")
        errs = f.errors()
        self.assertIn("row-form", codes(errs))

    def test_lifecycle_header_without_a_path_is_an_error(self):
        f = Files(self).edit("feature", "lifecycle Counter.state ", "lifecycle               ")
        self.assertIn("row-form", codes(f.errors()))


class Effects(unittest.TestCase):
    def test_spaced_target_is_an_error(self):
        f = Files(self).edit("vocab", "event Incremented(counter)\n",
                             "event Incremented(counter)\n  effect: counter value increases by 1\n")
        self.assertIn("effect-target", codes(f.errors()))

    def test_effect_on_the_subjects_own_field_is_an_error(self):
        f = Files(self).edit("vocab", "event Incremented(counter)\n",
                             "event Incremented(counter)\n  effect: counter.value increases by 1\n")
        errs = f.errors()
        self.assertIn("effect-target", codes(errs))
        self.assertTrue(any("does" in m for c, m in errs if c == "effect-target"), errs)

    def test_effect_on_a_field_that_does_not_change_is_an_error(self):
        f = Files(self).edit("vocab", "entity Counter\n",
                             "entity Box\n  total : Number\n\nentity Counter\n")
        f.edit("vocab", "event Incremented(counter)\n",
               "event Incremented(counter, box)\n  effect: box.total increases by 1\n")
        f.edit("feature", "Incremented()      |", "Incremented(box: b1) |")
        f.edit("world", "  counter c1: value 0\n", "  box b1: total 0\n  counter c1: value 0\n")
        errs = f.errors()
        self.assertIn("effect-target", codes(errs))
        self.assertTrue(any("changes" in m for c, m in errs if c == "effect-target"), errs)


class References(unittest.TestCase):
    def test_equals_between_references_to_different_entities_is_an_error(self):
        f = Files(self).edit("vocab", "entity Counter\n",
                             "entity Box\n  label : Number\n\nentity Tag\n  label : Number\n\n"
                             "entity Counter\n  box   : Box\n  tag   : Tag\n")
        f.edit("world", "  counter c1: value 0\n", "  box b1: label 0\n  tag t1: label 0\n  counter c1: box b1, tag t1, value 0\n")
        f.edit("feature", "  I1  for every counter in counters: counter.value at most 9\n",
               "  I1  for every counter in counters: not (counter.box equals counter.tag)\n")
        errs = f.errors()
        self.assertIn("expr-kind", codes(errs))


class Received(unittest.TestCase):
    def test_undeclared_received_event_is_an_error(self):
        f = Files(self, feature="count_reset.goethe")
        errs = f.errors()
        self.assertEqual(codes(errs), ["received-undeclared"])
        self.assertIn("event Reset(<대상>)", errs[0][1])

    def test_declaring_it_clears_the_error(self):
        f = Files(self, feature="count_reset.goethe").edit("vocab", "event Increment(counter)\n",
                                                           "event Increment(counter)\nevent Reset(counter)\n")
        f.load()

    def test_names_listed_twice_are_warnings(self):
        res = Files(self, feature="count_twice.goethe").run("check", "{feature}", "--world", "{world}", "--json")
        self.assertEqual(res["exit"], 0)
        warns = [d for d in res["diagnostics"] if d["code"] == "listed-twice"]
        self.assertEqual(len(warns), 2)
        self.assertEqual({d["location"]["section"] for d in warns} >= {"observes"}, True)


class Duplicates(unittest.TestCase):
    def test_twice_instance(self):
        self.assertEqual(codes(Files(self, world="twice_instance.world").errors()), ["world-field"])

    def test_twice_field(self):
        self.assertEqual(codes(Files(self, world="twice_field.world").errors()), ["world-field"])

    def test_twice_world(self):
        errs = Files(self, world="twice_world.world").errors()
        self.assertEqual(codes(errs), ["world-field"])
        self.assertIn("앞의 이름 counter", errs[0][1])

    def test_statement_ids_used_twice_are_an_error(self):
        errs = Files(self, feature="count_ids.goethe").errors()
        self.assertEqual(codes(errs), ["duplicate-statement-id"])


class Examples(unittest.TestCase):
    def test_trace_event_that_is_not_received_is_an_error(self):
        errs = Files(self, feature="count_trace.goethe").errors()
        self.assertEqual(codes(errs), ["example-trace"])
        self.assertIn("received 에 없습니다", errs[0][1])

    def test_received_trace_events_still_pass(self):
        f = Files(self, feature="count_trace.goethe").edit("feature", "Increment(c1), Incremented(c1)",
                                                           "Increment(c1), Increment(c1)")
        f.edit("feature", "expect: c1.value equals 1", "expect: c1.value equals 2")
        f.load()


EXPECT = {"vocab": "expect/counter.goethe", "feature": "expect/count_expect.goethe", "world": "expect/counter.world"}
# expect/count_expect.goethe 의 예시 가운데 읽지 못하는 이름을 쓴 둘. E1(c1.value)과 E4(for some box in boxs)는 읽힌다
E2E3 = ("  E2  trace: Increment(c1)\n      expect: b1.size equals 3\n"
        "  E3  trace: Increment(c1)\n      expect: (count of Incremented(c9)) equals 0\n")


class ExpectNames(unittest.TestCase):
    """결정 213(6-1의 (가)): 새 꼴의 예시의 expect 가 읽지 못하는 이름은 읽을 때의 오류 example-expect(종료 코드 2)다.
    예전에는 탐색이 그 예시를 견줄 때 평가가 멈춰 그 예시의 충돌(example-conflict, 종료 코드 1)이었고, 평가되지 않는
    자리(whenever 의 앞쪽이 거짓일 때의 뒤쪽)면 말없이 지나갔다. 자료는 표의 대상이 아닌 엔티티 Box 와 그 인스턴스 b1 을
    둔 expect/ 의 사본이다."""

    def files(self):
        return Files(self, **EXPECT)

    def readable(self):
        return self.files().edit("feature", E2E3, "")

    def check(self, f):
        return f.run("check", "{feature}", "--world", "{world}", "--json")

    def test_unreadable_names_are_errors(self):
        errs = self.files().errors()
        self.assertEqual(codes(errs), ["example-expect", "example-expect"])
        self.assertEqual(errs[0][1], "E2: expect 의 b1.size 을(를) 읽지 못했습니다. b1 은(는) 표의 대상 Counter 의 인스턴스가 "
                                     "아니라 Box 의 인스턴스라서 .필드를 바로 붙이지 못합니다. box of b1 로 찾아 정의의 인자로 "
                                     "넘기거나 for some 으로 고릅니다")
        self.assertEqual(errs[1][1], "E3: expect 의 c9 을(를) 읽지 못했습니다. c9 은(는) 범위 파일의 인스턴스 이름도, 열거 값도, "
                                     "yes 나 no 도 아닙니다. expect 에서는 범위 파일의 인스턴스 이름을 그대로 씁니다")

    def test_the_result(self):
        res = self.check(self.files())
        self.assertEqual(res["exit"], 2)
        got = [(e["code"], e["kind"], e["location"]["section"], e["location"]["statement"], e["location"]["line"])
               for e in res["errors"]]
        self.assertEqual(got, [("example-expect", "syntax", "examples", "E2", 37),
                               ("example-expect", "syntax", "examples", "E3", 39)])

    def test_readable_names_pass(self):
        res = self.check(self.readable())
        self.assertEqual(res["exit"], 0, res["errors"])

    def test_the_place_does_not_matter(self):
        """평가되지 않는 자리도 읽을 때 본다. 예전에는 이 셋 가운데 앞의 둘이 말없이 지나갔다."""
        for expect in ("whenever c1.value equals 5: b1.size equals 3", "whenever c1.value equals 5: zz equals 3",
                       "not (b1.size equals 3)"):
            with self.subTest(expect=expect):
                f = self.readable().edit("feature", "expect: c1.value equals 1", "expect: " + expect)
                self.assertEqual(codes(f.errors()), ["example-expect"])

    def test_a_bound_name_is_not_an_instance(self):
        """for some 의 변수는 묶인 이름이다. 범위의 인스턴스와 이름이 같아도 그 변수다."""
        self.readable().edit("feature", "for some box in boxs: box.size equals 3",
                             "for some b1 in boxs: b1.size equals 3").load()

    def test_a_missing_field_of_a_subject_instance(self):
        """6-1의 두 갈래에 들지 않던 대상의 인스턴스의 없는 필드도 PR #180 남은 질문 29 의 답(결정 223)으로 자리와 상관없이
        읽을 때의 오류다. 예전에는 평가되면 그 예시의 충돌이고, whenever 의 앞쪽이 거짓이면 말없이 지나갔다(자세한 것은
        test_c37_answers3.ExpectFields)."""
        for expect in ("c1.zzz equals 1", "whenever c1.value equals 5: c1.zzz equals 1"):
            with self.subTest(expect=expect):
                f = self.readable().edit("feature", "expect: c1.value equals 1", "expect: " + expect)
                res = self.check(f)
                self.assertEqual((res["exit"], [e["code"] for e in res["errors"]]), (2, ["example-expect"]))


class NextCell(unittest.TestCase):
    """결정 214(6-2의 (가)): 새 꼴의 lifecycle 표의 next 칸에 어휘에 없는 상태(오타, 미뤄 둔 same)를 적으면 읽을 때의 오류
    next-unknown-state(종료 코드 2)다. 예전에는 lint 의 주의였고 탐색이 그 상태로 갔다."""

    def test_unknown_states_are_errors(self):
        errs = Files(self, feature="count_next.goethe").errors()
        tail = " 은(는) 어휘에 없는 상태입니다. next 칸에는 Counter.state 의 상태(Active) 가운데 하나를 씁니다"
        self.assertEqual(errs, [("next-unknown-state", "lifecycle #2: next 칸의 Actve" + tail),
                                ("next-unknown-state", "lifecycle #4: next 칸의 same" + tail)])

    def test_the_result(self):
        res = Files(self, feature="count_next.goethe").run("check", "{feature}", "--world", "{world}", "--json")
        self.assertEqual(res["exit"], 2)
        got = [(e["code"], e["kind"], e["location"]["section"], str(e["location"]["row"])) for e in res["errors"]]
        self.assertEqual(got, [("next-unknown-state", "syntax", "lifecycle", "2"),
                               ("next-unknown-state", "syntax", "lifecycle", "4")])
        self.assertEqual(res["warnings"], [])

    def test_reactions_tables_are_unchanged(self):
        """reactions 표에는 next 칸이 없다(펼친 꼴의 next 는 상태 없음 하나)."""
        tally = os.path.join(HERE, "fixtures", "c37")
        syntax.load(os.path.join(tally, "tally_table.goethe"), os.path.join(tally, "tally.world"))

    def test_the_in_cell_is_a_read_error_too(self):
        """in 칸의 어휘에 없는 상태도 읽을 때의 오류 unknown-state(종료 코드 2)다(PR #180 남은 질문 31, 결정 224. 예전에는
        닫힘 검사의 오류, 종료 코드 1). 자세한 것은 test_c37_answers3.InCellStates 가 본다."""
        f = Files(self).edit("feature", "| 1 | Active | Increment", "| 1 | Actve  | Increment")
        res = f.run("check", "{feature}", "--world", "{world}", "--json")
        self.assertEqual(res["exit"], 2)
        self.assertEqual([d["code"] for d in res["errors"]], ["unknown-state"])


class EventValues(unittest.TestCase):
    def check(self, name, extra=""):
        f = Files(self).edit("vocab", "event Increment(counter)", f"event Increment(counter, {name}: Number)")
        if extra:
            f.edit("vocab", "entity Counter\n", extra + "entity Counter\n")
        errs = f.errors()
        self.assertIn("event-value", codes(errs))
        return errs

    def test_yes_and_no(self):
        self.check("yes")
        self.check("no")

    def test_enum_value(self):
        self.check("Active")


class EventNames(unittest.TestCase):
    """새 꼴에서 어휘에 선언한 사건의 이름이 그 어휘의 열거 값(상태의 이름 포함)과 같으면 어휘의 오류다(7-1의 (가),
    결정 215). 예전에는 받아 출력이 "c1: Active → Active, value 0 → 1, emits Active(c1)"처럼 읽혔다."""

    def renamed(self, name, extra=""):
        """내보내는 사건 Incremented 의 이름을 name 으로 바꾼 사본."""
        f = (Files(self).edit("vocab", "event Incremented(counter)", f"event {name}(counter)")
             .edit("feature", "  emitted  : Incremented,", f"  emitted  : {name},")
             .edit("feature", "| Incremented()      |", "| " + f"{name}()".ljust(18) + " |"))
        if extra:
            f.edit("vocab", "entity Counter\n", extra + "entity Counter\n")
        return f

    def test_an_event_named_like_a_state_is_an_error(self):
        errs = self.renamed("Active").errors()
        self.assertEqual(codes(errs), ["vocab-head"])
        self.assertIn("사건 Active 의 이름이 열거 값 Active 와(과) 같습니다", errs[0][1])

    def test_an_event_named_like_a_value_of_an_enum_type_is_an_error(self):
        errs = self.renamed("Stopped", "type Mode is one of Running, Stopped\n\n").errors()
        self.assertEqual(codes(errs), ["vocab-head"])
        self.assertIn("사건 Stopped 의 이름이 열거 값 Stopped", errs[0][1])

    def test_any_declared_event(self):
        """받는 사건이든 내보내는 사건이든 그 기능이 쓰지 않는 사건이든 어휘의 선언이면 같다."""
        f = (Files(self).edit("vocab", "event Increment(counter)\n", "event Increment(counter)\nevent Running(counter)\n")
             .edit("vocab", "entity Counter\n", "type Mode is one of Running, Stopped\n\nentity Counter\n"))
        self.assertEqual(codes(f.errors()), ["vocab-head"])

    def test_the_result(self):
        res = self.renamed("Active").run("check", "{feature}", "--world", "{world}", "--json")
        self.assertEqual(res["exit"], 2)
        [d] = res["errors"]
        self.assertEqual((d["code"], d["location"]["role"]), ("vocab-head", "vocabulary"))

    def test_other_names_still_pass(self):
        """열거 값과 글자가 다른 이름(대소문자만 다른 것 포함)은 그대로 받는다."""
        for name in ("Activated", "ACTIVE"):
            with self.subTest(name=name):
                res = self.renamed(name).run("check", "{feature}", "--world", "{world}", "--json")
                self.assertEqual(res["exit"], 0, errors_of(res))

    def test_an_emitted_event_not_declared_in_the_vocabulary_is_an_error_too(self):
        """어휘에 선언하지 않고 기능의 observes 에만 적은 내보내는 사건도 같은 판정이다. 기능 쪽 오류(row-emit 의 enum-name,
        PR #180 남은 질문 49, 결정 227)이고 자세한 것은 test_c37_answers3.EmittedOnlyEnumNames 가 본다."""
        f = (Files(self).edit("vocab", "event Incremented(counter)\n", "")
             .edit("feature", "  emitted  : Incremented,", "  emitted  : Active,")
             .edit("feature", "| Incremented()      |", "| Active()           |"))
        res = f.run("check", "{feature}", "--world", "{world}", "--json")
        self.assertEqual(res["exit"], 2)
        self.assertEqual([(d["code"], d["location"]["role"]) for d in res["errors"]], [("row-emit", "feature")])


class WorldWords(unittest.TestCase):
    def test_entity_named_after_a_world_word_is_an_error(self):
        for word in ("Values", "Bound", "World"):
            with self.subTest(word=word):
                f = Files(self).edit("vocab", "entity Counter\n", f"entity {word}\n  size : Number\n\nentity Counter\n")
                self.assertIn("entity-form", codes(f.errors()))


class ScopeEdge(unittest.TestCase):
    def test_rows_not_reached_within_the_bound_are_noted(self):
        res = Files(self).run("check", "{feature}", "--world", "{world}", "--json")
        self.assertEqual(res["exit"], 0)
        notes = [d for d in res["diagnostics"] if d["code"] == "bound-unreached"]
        self.assertEqual([(d["severity"], str(d["location"]["row"])) for d in notes], [("warning", "2")])

    def test_without_a_bound_nothing_is_noted(self):
        f = Files(self).edit("world", "  bound Counter.value: up to 2\n", "")
        res = f.run("check", "{feature}", "--world", "{world}", "--json")
        self.assertFalse([d for d in res["diagnostics"] if d["code"] in ("bound-unreached", "scope-edge")])

    def test_questions_note_the_cut(self):
        res = Files(self).run("questions", "{feature}", "--world", "{world}", "--json")
        self.assertIn("scope-edge-compare", [d["code"] for d in res["diagnostics"]])
        self.assertGreaterEqual(res["scope_edges"], 1)

    def test_diff_notes_the_cut(self):
        f = Files(self)
        new = f.put("new.goethe", f.texts["feature"].replace("counter.value at most 9", "counter.value at most 8"))
        res = f.run("diff", "{feature}", new, "--world", "{world}", "--json")
        self.assertIn("scope_edges", res)


class Mutants(unittest.TestCase):
    """제안 문서 17.2의 할 일 13의 남은 변이 연산자: does 의 양을 step 만큼 바꿈(amount), 반올림 방향과 larger·smaller
    맞바꿈(value-shape)."""

    def test_amount_mutants_are_made(self):
        res = Files(self).run("questions", "{feature}", "--world", "{world}", "--json")
        ops = [x["operator"] for x in res["excluded"]] + [x.get("operator") for x in res.get("open", [])]
        self.assertIn("amount", ops)
        changes = [x["change"] for x in res["excluded"] if x["operator"] == "amount"]
        self.assertTrue(any("양 → 양 - 1" in c for c in changes), changes)


PROTO = conformance.PROTOTYPE
C37 = os.path.join(HERE, "fixtures", "c37")


class ReviewLoopFixes(unittest.TestCase):
    """평가 반복의 오류 가운데 1단계의 사가 문법과 의미를 바꾸지 않고 고친 것. 셋 모두 main(a55524d)의 검사기에서는
    실패한다(같은 사본을 그 검사기로 돌려 보았다. diff 의 것은 shop_step 의 Bonus 효과를 그 검사기가 읽는 옛 대상 꼴
    machine credit 으로 되돌려 돌렸다)."""

    def test_a_timer_problem_without_within_names_its_table(self):
        """4바퀴의 오류 5: 기한 문장이 없는 기능의 타이머 탈출 문제의 머리 낱말이 비었다([])."""
        f = Files(self, vocab=os.path.join(PROTO, "commerce.goethe"),
                  feature=os.path.join(PROTO, "place_order.goethe"), world=os.path.join(PROTO, "small.world"))
        f.edit("feature", "  timer T1 : PaymentTimeout: only after PaymentRequested, at most 1 in total; "
                          "if broken: drop, emit AssumptionAlert\n", "")
        f.edit("feature", "  L1  within 35 seconds of PaymentRequested(order): order.state is one of Paid, Cancelled\n"
                          "      requires checked, monitored\n", "  none\n")
        res = f.run("check", "{feature}", "--world", "{world}", "--json")
        self.assertEqual([d["who"] for d in res["diagnostics"] if d["code"] == "timer-exit"], ["lifecycle"])
        self.assertIn("[lifecycle] 상태 AwaitingPayment 에서 벗어나게 해 줄 타이머가", cli.render(res))

    def test_a_reactions_table_is_not_called_lifecycle(self):
        """4바퀴의 오류 5: reactions 표의 문제를 lifecycle 이라 적었다."""
        f = Files(self, vocab=os.path.join(C37, "tally.goethe"), feature=os.path.join(C37, "tally_table.goethe"),
                  world=os.path.join(C37, "tally.world"))
        f.edit("feature", "| not ((tally.total + amount) at most 3)  |", "| (tally.total + amount) at least 9       |")
        res = f.run("check", "{feature}", "--world", "{world}", "--json")
        self.assertEqual([d["who"] for d in res["diagnostics"] if d["code"] == "guard"], ["reactions"])
        # C-59(평가 반복 15바퀴의 오류 2): 글의 머리에 칸(reactions × 사건)을 적는다
        self.assertIn("[reactions] reactions × Add: 조건이 정확히 하나만 성립해야 하는데 0개가 성립합니다", cli.render(res))

    def test_diff_shows_what_an_effect_on_another_instance_changed(self):
        """3바퀴의 오류 8: 다른 개체(서랍)에 주는 효과의 양만 다른 두 진술의 diff 가 같은 글의 이전·이후 두 줄을 보였다."""
        f = Files(self, vocab=os.path.join(C37, "shop_step.goethe"), feature=os.path.join(C37, "till_step.goethe"),
                  world=os.path.join(C37, "shop_step.world"))
        f.write()
        new = os.path.join(f.dir, "new")
        os.mkdir(new)
        for name, body in (("shop_step.goethe", f.texts["vocab"].replace("total increases by 500 as KRW",
                                                                         "total increases by 400 as KRW")),
                           ("till_step.goethe", f.texts["feature"]), ("shop_step.world", f.texts["world"])):
            f.put(os.path.join("new", name), body)
        res = f.run("diff", "{feature}", os.path.join(new, "till_step.goethe"), "--world", "{world}", "--json")
        [x] = res["behaviour"]
        self.assertNotEqual(x["before"], x["after"])
        self.assertIn("d1.total 0 → 500", x["before"])
        self.assertIn("d1.total 0 → 400", x["after"])


PANTRY = {"vocab": "pantry.goethe", "feature": "pick.goethe", "world": "pantry.world"}


class Logs(unittest.TestCase):
    def monitor(self, f, lines):
        log = f.put("run.jsonl", "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in lines))
        return f.run("monitor", "{feature}", log, "--world", "{world}", "--json")

    @staticmethod
    def line(seq, d, evn, **args):
        return {"v": 2, "seq": seq, "t": 0, "dir": d, "event": evn, "args": args}

    def test_old_form_lines_are_an_error(self):
        f = Files(self, **PANTRY)
        res = self.monitor(f, [{"t": 0, "dir": "in", "event": "Place", "order": "o1"}])
        self.assertEqual(res["exit"], 2)
        self.assertIn("옛 꼴", res["errors"][0]["message"])

    def test_a_v_key_makes_a_v2_line(self):
        f = Files(self, **PANTRY)
        res = self.monitor(f, [{"v": 2, "seq": 0, "t": 0, "dir": "in", "event": "Place", "args": {"order": "o1"},
                                "order": "o1"}])
        self.assertEqual(res["exit"], 2)
        self.assertIn("없는 키 order", res["errors"][0]["message"])

    def test_list_items_are_dicts_of_their_fields(self):
        f = Files(self, **PANTRY)
        res = self.monitor(f, [self.line(1, "in", "Place", order="o1"),
                               self.line(2, "out", "Reserved", order="o1", line={"sku": "A", "quantity": 2}),
                               self.line(3, "out", "Reserved", order="o1", line={"sku": "B", "quantity": 1}),
                               self.line(4, "out", "OrderPlaced", order="o1", count=3)])
        self.assertEqual((res["exit"], res["findings"]), (0, []))
        self.assertEqual((res["beyond_bound"], res["unopened_values"]), (0, 0))

    def test_item_fields_must_match(self):
        f = Files(self, **PANTRY)
        res = self.monitor(f, [self.line(1, "in", "Place", order="o1"),
                               self.line(2, "out", "Reserved", order="o1", line={"sku": "A", "quantity": "2"})])
        self.assertEqual(res["exit"], 2)
        self.assertIn("line.quantity", res["errors"][0]["message"])

    VALUED = ("event Increment(counter)", "event Increment(counter, step: Step)")
    STEP = "type Step is integer, between 1 and 3 inclusive\n"

    def valued(self):
        f = Files(self).edit("vocab", *self.VALUED)
        f.edit("vocab", "type Number", self.STEP + "type Number")
        f.edit("world", "  counter c1: value 0\n", "  values Step: 1\n  counter c1: value 0\n")
        f.edit("feature", "| Active | counter.value increases by 1 since guard | Incremented()      |",
               "| Active | counter.value increases by 1 since guard | Incremented()      |")
        return f

    def test_values_the_world_does_not_open_are_compared_and_counted(self):
        f = self.valued()
        res = self.monitor(f, [self.line(1, "in", "Increment", counter="c1", step=2),
                               self.line(2, "out", "Incremented", counter="c1")])
        self.assertEqual(res["exit"], 0, res["errors"])
        self.assertEqual(res["unopened_values"], 1)

    def test_values_outside_the_type_are_an_error(self):
        f = self.valued()
        res = self.monitor(f, [self.line(1, "in", "Increment", counter="c1", step=5)])
        self.assertEqual(res["exit"], 2)
        self.assertIn("타입 Step 의 값", res["errors"][0]["message"])

    def alarmed(self):
        f = Files(self).edit("vocab", "event DecrementRefused(counter)\n",
                             "event DecrementRefused(counter)\nevent Alert(counter, box, level: Level)\n"
                             "\nentity Box\n  label : Number\n")
        f.edit("vocab", "type Number", "type Level is integer, between 0 and 3 inclusive\ntype Number")
        f.edit("world", "  counter c1: value 0\n", "  box b1: label 0\n  counter c1: value 0\n")
        f.edit("feature", "assumes\n  none\n",
               "assumes\n  A1  Decrement: only after Increment, at most 1 in total\n"
               "      if broken: drop, emit Alert\n      requires monitored\n")
        f.edit("feature", "emitted  : Incremented, IncrementRefused, Decremented, DecrementRefused",
               "emitted  : Incremented, IncrementRefused, Decremented, DecrementRefused, Alert")
        return f

    def test_subject_only_outputs_check_the_other_arguments(self):
        # 깨진 가정은 발견(종료 코드 1)이고, 경보는 대상만 정한 출력이라 (Alert, c1)로 견준다. 다른 인자가 범위에 없거나
        # 값이 타입 밖이면 log-syntax(종료 코드 2)다
        for box, level, code in (("b1", 2, 1), ("b9", 2, 2), ("b1", 7, 2)):
            with self.subTest(box=box, level=level):
                f = self.alarmed()
                res = self.monitor(f, [self.line(1, "in", "Decrement", counter="c1"),
                                       self.line(2, "out", "Alert", counter="c1", box=box, level=level)])
                self.assertEqual(res["exit"], code, res.get("errors"))
                if code == 1:
                    self.assertEqual([d["code"] for d in res["findings"]], ["assumption-broken"])


class Implementations(unittest.TestCase):
    def test_item_events_compare_in_the_positional_form(self):
        f = Files(self, **PANTRY)
        vocab, feat, world = f.load()
        model = Model(vocab, feat, world)
        self.assertEqual(short(model, ("Reserved", "o1", "A", 2)), ("Reserved", "o1"))
        self.assertIsNone(short(model, ("Reserved", "o1", "A")))
        self.assertIsNone(short(model, ("Reserved", "o1", "A", "2")))
        self.assertEqual(short(model, ("OrderPlaced", "o1", NV("count", 3))), ("OrderPlaced", "o1"))
        self.assertIsNone(short(model, ("OrderPlaced", "o1", NV("count", 10))))     # Qty 0~9 밖


class Format(unittest.TestCase):
    def test_format_is_4(self):
        self.assertEqual(result.FORMAT, 4)

    def test_new_keys_are_always_present(self):
        f = Files(self, **PANTRY)
        res = f.run("monitor", "{feature}", os.path.join(FIX, "pick_ok.jsonl"), "--world", "{world}", "--json")
        self.assertIn("beyond_bound", res)
        self.assertIn("unopened_values", res)
        aud = Files(self).run("audit", "{feature}", "--world", "{world}", "--json")
        self.assertIn("log_edges", aud["reliance"])


ROW1_NEXT = "| 1 | Active | Increment | counter.value less than 9       | Active |"


class ReviewFixes(unittest.TestCase):
    """이 PR의 검사기 검토가 찾은 것 가운데 읽을 때의 오류와 audit 의 차례(F1~F7). 모두 고치기 전의 검사기에서는 실패한다."""

    def test_lifecycle_header_without_a_path_reports_only_that(self):
        """F1: 경로가 없으면 어휘의 첫 one of 필드(Mode.kind)를 대상으로 삼아 범위와 행에 거짓 오류를 냈다."""
        f = Files(self).edit("vocab", "entity Counter\n", "entity Mode\n  kind : one of A, B\n\nentity Counter\n")
        f.edit("feature", "lifecycle Counter.state ", "lifecycle               ")
        errs = f.errors()
        self.assertEqual(codes(errs), ["row-form"], errs)
        self.assertIn("'lifecycle <엔티티>.<필드>'", errs[0][1])

    def test_lifecycle_header_without_a_path_does_not_check_effects_on_a_guessed_subject(self):
        """F1: 짐작한 대상(어휘의 첫 one of 필드의 Member)으로 effect-target 의 own 을 보았다. 이 기능의 대상은 Counter
        이고, 경로를 적으면 오류가 없다."""
        f = Files(self).edit("vocab", "entity Counter\n", "entity Member\n  state : one of In, Out\n"
                             "  count : Number (changes)\n\nentity Counter\n  member : Member\n")
        f.edit("vocab", "event Incremented(counter)\n",
               "event Incremented(counter)\n  effect: member of counter.member count increases by 1\n")
        f.edit("world", "  counter c1: value 0\n", "  member m1: state In, count 0\n  counter c1: value 0, member m1\n")
        f.edit("feature", "\n  state    : ", "\n  state    : Member.count, ")
        f.load()
        f.edit("feature", "lifecycle Counter.state ", "lifecycle               ")
        self.assertEqual(codes(f.errors()), ["row-form"])

    def test_event_line_with_a_read_error_is_not_also_undeclared(self):
        """F2: 읽기 오류로 등록되지 못한 event 줄의 사건에 '선언되어 있지 않습니다'를 덧붙였다."""
        f = Files(self).edit("vocab", "event Increment(counter)\n", "event Increment\n")
        self.assertEqual(codes(f.errors()), ["event-form"])

    def test_event_line_with_a_clashing_name_is_not_also_undeclared(self):
        """F2: 같은 이름의 define 뒤의 event 줄(결정 162의 twice-other)."""
        f = Files(self).edit("vocab", "event Increment(counter)\n",
                             "define Increment(counter) : Number\n  is counter.value\n\nevent Increment(counter)\n")
        self.assertEqual(codes(f.errors()), ["vocab-head"])

    def test_effect_errors_do_not_hide_the_other_read_errors(self):
        """F3: 효과의 own 오류가 범위, 받는 사건, 행의 오류를 가렸다. 차례는 어휘, 범위, 받는 사건, 행이다."""
        f = Files(self).edit("vocab", "event Incremented(counter)\n",
                             "event Incremented(counter)\n  effect: counter.value increases by 1\n")
        f.edit("feature", "received : Increment, Decrement", "received : Increment, Decrement, Reset")
        f.edit("feature", ROW1_NEXT, ROW1_NEXT.replace("| Active |", "| Activ  |"))
        f.edit("world", "  counter c1: value 0\n", "  counter c1: value 0\n  counter c1: value 1\n")
        errs = f.errors()
        # 1행의 in 칸도 Activ 라 그 오류(unknown-state)도 읽을 때 함께 난다(PR #180 남은 질문 31, 결정 224)
        self.assertEqual(codes(errs), ["effect-target", "world-field", "received-undeclared", "unknown-state",
                                       "next-unknown-state"])
        self.assertIn("does", errs[0][1])

    def test_changes_errors_do_not_hide_the_other_read_errors(self):
        """F3: (changes) 가 아닌 필드에 주는 효과의 오류도 같다. 범위에 그 필드의 값을 적지 않아도 덧붙는 오류가 없다."""
        f = Files(self).edit("vocab", "entity Counter\n", "entity Box\n  total : Number\n\nentity Counter\n  box   : Box\n")
        f.edit("vocab", "event Incremented(counter)\n",
               "event Incremented(counter, box)\n  effect: box.total increases by 1\n")
        f.edit("feature", "Incremented()      |", "Incremented(box: counter.box) |")
        f.edit("feature", "received : Increment, Decrement", "received : Increment, Decrement, Reset")
        f.edit("world", "  counter c1: value 0\n", "  box b1:\n  counter c1: value 0, box b1\n")
        errs = f.errors()
        self.assertEqual(codes(errs), ["effect-target", "received-undeclared"])
        self.assertIn("changes", errs[0][1])

    def test_requires_on_the_reactions_table_has_no_statement(self):
        """F4: reactions 표의 requires 의 주의가 있지도 않은 문장 번호 reactions 를 가리켰다."""
        f = Files(self, vocab=os.path.join(C37, "tally.goethe"), feature=os.path.join(C37, "tally_table.goethe"),
                  world=os.path.join(C37, "tally.world"))
        f.edit("feature", "  | 4 | Peek  | ignored |\n  requires checked\n",
               "  | 4 | Peek  | ignored |\n  requires checkd\n")
        res = f.run("check", "{feature}", "--world", "{world}", "--json")
        [d] = [d for d in res["diagnostics"] if d["code"] == "requires-unknown-kind"]
        self.assertEqual(d["location"]["section"], "reactions")
        self.assertIsNone(d["location"]["statement"])

    def test_clashing_value_name_reports_only_the_clash(self):
        """F5: 결정 212의 clash 가 그 사건의 값을 모두 버려, 내보내는 행에 '인자가 아닙니다'가 덧붙었다."""
        f = Files(self).edit("vocab", "event Incremented(counter)\n", "event Incremented(counter, Active: Number)\n")
        f.edit("feature", "Incremented()      |", "Incremented(Active: counter.value) |")
        errs = f.errors()
        self.assertEqual(codes(errs), ["event-value"])
        self.assertIn("열거 값 Active", errs[0][1])

    def test_clashing_value_name_is_not_bound_by_the_rows(self):
        """F5의 고침이 겹친 값을 행이 받은 값으로 묶어, 그 이름(열거 값)을 읽는 행의 예시에 거짓 example-trace 가 덧붙었다."""
        f = Files(self).edit("vocab", "event Increment(counter)\n", "event Increment(counter, Active: Number)\n")
        f.edit("world", "  counter c1: value 0\n", "  values Number: 1\n  counter c1: value 0\n")
        f.edit("feature", "| counter.value less than 9       |", "| counter.state equals Active     |")
        f.texts["feature"] += "\nexamples\n  E1  trace: Increment(c1)\n      expect: c1.value equals 1\n"
        errs = f.errors()
        self.assertEqual(codes(errs), ["event-value"], errs)
        self.assertIn("열거 값 Active", errs[0][1])

    def test_undeclared_event_listed_twice_is_reported_once(self):
        """F6: received 에 두 번 적은 선언하지 않은 사건의 오류가 두 번 나왔다."""
        f = Files(self).edit("feature", "received : Increment, Decrement", "received : Increment, Decrement, Zap, Zap")
        errs = f.errors()
        self.assertEqual(codes(errs), ["received-undeclared"])
        self.assertIn("Zap", errs[0][1])

    def test_named_enum_states_follow_the_declared_order(self):
        """F7: 이름 붙은 열거 타입(type Lamp is one of Lit, Dark)의 필드의 도달한 값이 글자의 차례였다."""
        from goethe_lang.evidence import declared_order
        f = Files(self).edit("vocab", "entity Counter\n", "type Lamp is one of Lit, Dark\n\nentity Counter\n")
        f.edit("vocab", "  value : Number (changes)\n", "  value : Number (changes)\n  lamp  : Lamp (changes)\n")
        f.edit("world", "  counter c1: value 0\n", "  counter c1: value 0, lamp Lit\n")
        vocab, _, _ = f.load()
        self.assertEqual(declared_order(vocab, "Counter", "lamp", {"Dark", "Lit"}), ["Lit", "Dark"])
        self.assertEqual(declared_order(vocab, "Counter", "state", {"Active"}), ["Active"])
        self.assertEqual(declared_order(vocab, "Counter", "value", {2, 0, 1}), [0, 1, 2])


class ReviewFixesText(unittest.TestCase):
    """검사기 검토가 찾은 것 가운데 글이 사실과 달랐던 것(F8, F9). 고치기 전의 글에서는 실패한다."""

    def test_format_4_history_says_which_keys_are_present_only_sometimes(self):
        """F8: 결과의 형식 4의 글이 as_sites, inputs[].read, branches[].pair 도 늘 있다고 적었다."""
        doc = " ".join(result.__doc__.split())
        self.assertNotIn("이 키들은 늘 있다", doc)
        for words in ("inputs 의 read 는 표가 읽는 값일 때", "branches 의 pair 는 결정 199의 짝일 때",
                      "questions 의 as_sites 는 단위를 바꿔 붙인 식이 있을 때"):
            self.assertIn(words, doc)
        res = Files(self).run("questions", "{feature}", "--world", "{world}", "--json")
        self.assertEqual(res["format"], 4)
        self.assertNotIn("as_sites", res)       # as 가 붙은 식이 없다(결정 170)

    def test_migrate_names_decision_208_for_per_line_log_lines(self):
        """F9: 이전 도구가 줄마다 내보낸 사건의 로그 줄을 '꼴이 정해지지 않음'이라며 넘겼다(꼴은 결정 208이 정함)."""
        from tests import test_c37_migrate as migrate
        src = tempfile.mkdtemp(prefix="goethe-c37-switch-migrate-")
        self.addCleanup(shutil.rmtree, src, True)
        for n in migrate.OLD_FILES:
            shutil.copy(os.path.join(migrate.FIX, n), os.path.join(src, n))
        _, rep = migrate.run_json(src)
        [h] = [h for h in rep["handed_over"] if h["file"] == "log_lines.jsonl"]
        self.assertIn("결정 208", h["why"])
        self.assertNotIn("정해지지 않음", h["why"])


class ReviewFixesMonitor(unittest.TestCase):
    """F10: monitor 가 받아 대조한 걸음에서 진술이 다음 상태를 정하지 못하면(safe_step 의 wd, guard-error) 그 걸음을 아무 일도
    없던 걸음으로 지나갔다. 그래서 '위반 없음'이나 엉뚱한 '진술에 없는 출력'이 났다. 이제 그 줄의 log-syntax 오류로 멈춘다."""

    line = staticmethod(Logs.line)

    def monitor(self, f, lines):
        return Logs.monitor(self, f, lines)

    def stepped(self):
        """받는 사건 Increment 가 값 step(1~3)을 싣고 1행이 value 를 step 만큼 올린다. 범위는 step 1만 연다. 그래서 check 는
        통과하지만, 로그의 step 3 은 value 8 에서 11 을 만들어 Number 의 한계 0~9 밖이다(값이 정해지지 않음)."""
        f = Files(self).edit("vocab", "event Increment(counter)", "event Increment(counter, step: Step)")
        f.edit("vocab", "type Number", "type Step is integer, between 1 and 3 inclusive\ntype Number")
        f.edit("world", "  counter c1: value 0\n", "  values Step: 1\n  counter c1: value 0\n")
        f.edit("feature", "counter.value increases by 1 since guard", "counter.value increases by step since guard")
        return f

    def steps(self, *sizes):
        out = []
        for s in sizes:
            out.append(self.line(len(out) + 1, "in", "Increment", counter="c1", step=s))
            out.append(self.line(len(out) + 1, "out", "Incremented", counter="c1"))
        return out

    def assert_stops(self, res, no, words):
        self.assertEqual(res["exit"], 2, res.get("findings"))
        [err] = res["errors"]
        self.assertEqual((err["code"], err["params"]["why"], err["location"]["line"]), ("log-syntax", "undefined", no))
        self.assertIn("진술이 다음 상태를 정하지 못합니다", err["message"])
        for w in words:
            self.assertIn(w, err["message"])

    def test_an_undefined_value_stops_the_monitor(self):
        f = self.stepped()
        self.assertEqual(f.run("check", "{feature}", "--world", "{world}", "--json")["exit"], 0)
        res = self.monitor(f, self.steps(3, 3, 2))      # 진술이 정하는 걸음은 그대로 대조한다(value 8)
        self.assertEqual((res["exit"], res["findings"], res["unopened_values"]), (0, [], 3))
        # 넷째 Increment(step 3)를 받은 뒤 구현이 Incremented 를 냈든(진술의 1행) 내지 않았든 그 줄에서 멈춘다
        for lines in (self.steps(3, 3, 2, 3), self.steps(3, 3, 2, 3)[:-1]):
            with self.subTest(n=len(lines)):
                self.assert_stops(self.monitor(f, lines), 7,
                                  ["Increment(c1, step: 3)", "Counter(c1).value 의 값 11 이(가) Number 의 한계 0~9 밖입니다"])

    def test_conditions_that_do_not_hold_exactly_once_stop_the_monitor(self):
        # 2행의 조건을 1행과 겹치게 고친 진술(check 는 탐색의 guard 로 거절하지만 monitor 는 읽는다. C-54 다 전에는 guard-pair).
        # value 1 에서 둘 다 성립한다
        f = Files(self).edit("feature", "| not (counter.value less than 9) |", "| counter.value at least 1        |")
        res = self.monitor(f, [self.line(1, "in", "Increment", counter="c1"),
                               self.line(2, "out", "Incremented", counter="c1"),
                               self.line(3, "in", "Increment", counter="c1")])
        self.assert_stops(res, 3, ["Increment(c1)", "Active × Increment: 조건이 정확히 하나만 성립해야 하는데 2개가 성립합니다 (#1, #2)"])


if __name__ == "__main__":
    unittest.main()
