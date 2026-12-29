# -*- coding: utf-8 -*-
"""C-91 의 시험: 평가 반복 29바퀴의 오류 1. if broken 의 emit 뒤와 observes 의 received, emitted 와 어휘의 event 줄에는 사건의 이름만 적는
것(결정 457). 이름은 언어 안내서 부록 가의 '이름'(영문자나 _ 로 시작하고 영문자, 숫자, _ 로 이어지는 낱말)이다.

  cd goethe-lang
  python3 -m unittest tests.test_c91_review_loop_29
"""
import os
import unittest

from tests.test_c42_review_fixes import Copy, errors      # 이 줄이 prototype/ 을 찾는 길에 넣는다

FIXTURE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "c91")
FEATURE, VOCAB, WORLD = "move.goethe", "basket.goethe", "one.world"
RULE = "이름은 영문자나 _ 로 시작하고 영문자, 숫자, _ 로만 이어집니다"
NOT_NAMES = ("Alarm;", "123", "1Go", "a-b", "알람")

ASSUMED = "      if broken: drop, emit Alarm\n"
STATE = "  state    : Basket.state\n"
TIMER = STATE + "  timer T1 : Go: only after Out, at most 1 in total; if broken: drop, emit Alarm\n"
OPAQUE = "assumes\n  A2  opaque: 바구니는 하나다\n      if broken: emit Alarm\n      requires assumed\n"


class Sample(unittest.TestCase):
    def changed(self, *edits, command=("check",), vocab=()):
        """고정 자료의 기능(과 어휘)을 고쳐 돌린 결과."""
        c = Copy(self, (FEATURE, VOCAB, WORLD, "service.py"), FIXTURE)
        for name, pairs in ((FEATURE, edits), (VOCAB, vocab)):
            for old, new in pairs:
                c.edit(name, old, new)
        return c.run(command[0], FEATURE, *command[1:], "--world", c.path(WORLD))

    def told(self, res):
        """(종료 코드, 오류의 (코드, 글, 줄))."""
        return res["exit"], [(d["code"], d["message"], d["location"]["line"]) for d in errors(res)]


def broken(form, item):
    """if broken 의 emit 항목 하나를 item 으로 바꾸는 고침. form 은 가정, opaque 가정, 타이머 가운데 하나."""
    if form == "가정":
        return (ASSUMED, ASSUMED.replace("emit Alarm", item)),
    if form == "opaque":
        return ("assumes\n", OPAQUE.replace("emit Alarm", item)),
    return (STATE, TIMER.replace("emit Alarm", item)),


class BrokenEmitTest(Sample):
    """if broken 의 emit 뒤에는 이름만."""

    FORMS = {"가정": ("A1", 5), "opaque": ("A2", 5), "타이머": ("T1", 13)}

    def test_a_name_is_read_as_before(self):
        for form in self.FORMS:
            with self.subTest(form=form):
                self.assertEqual(self.told(self.changed(*broken(form, "emit Alarm"))), (0, []))

    def test_a_call_is_told_to_drop_the_brackets(self):
        for form, (sid, line) in self.FORMS.items():
            for item in ("emit Alarm()", "emit Alarm(basket)", "emit Alarm ()", "emit Alarm(basket, line)", "emit\tAlarm()"):
                with self.subTest(form=form, item=item):
                    self.assertEqual(self.told(self.changed(*broken(form, item))), (2, [(
                        "broken-action", f"{sid}: if broken 의 {item!r} 에서 괄호를 빼고 'emit Alarm' 으로 적습니다. if broken 의 emit 뒤에는 사건의 "
                        "이름만 적고, 사건은 표의 대상의 인스턴스로 나갑니다", line)]))

    def test_other_text_is_not_a_name(self):
        for form, (sid, line) in self.FORMS.items():
            for text in NOT_NAMES:
                with self.subTest(form=form, text=text):
                    self.assertEqual(self.told(self.changed(*broken(form, f"emit {text}"))), (2, [(
                        "broken-action", f"{sid}: if broken 의 emit 뒤에 적은 {text!r} 은(는) 사건의 이름이 아닙니다. emit 뒤에는 사건의 이름 하나만 "
                        f"적습니다. {RULE}", line)]))

    def test_two_words_stay_the_same_error(self):
        for form in ("가정", "타이머"):
            code, got = self.told(self.changed(*broken(form, "emit a b")))
            self.assertEqual((code, len(got)), (2, 1))
            self.assertIn("'emit a b' 을(를) 해석하지 못했습니다. drop 과 emit <사건> 만 쓸 수 있습니다", got[0][1])

    def test_undeclared_names_are_still_read(self):
        """이름 꼴이지만 선언하지 않은 사건은 결정 369대로 주의이고, opaque 가정에서는 결정 363의 3대로 받는다."""
        for form in self.FORMS:
            with self.subTest(form=form):
                more = (("emitted  : Done, Alarm", "emitted  : Done"),) if form == "가정" else ()
                res = self.changed(*broken(form, "emit Alrm"), *more)
                self.assertEqual((res["exit"], [d["code"] for d in errors(res)]), (0, []))
                notes = [d["message"] for d in res["diagnostics"] if d["code"] == "broken-unlisted"]
                self.assertEqual(notes, [] if form == "opaque" else [f"{form} {self.FORMS[form][0]} 의 if broken 이 내보내는 Alrm 이(가) observes 의 "
                                                                    "emitted 에 없습니다"])

    def test_an_event_with_an_effect_does_not_slip_by(self):
        """결정 426: 괄호를 붙인 효과가 있는 사건도 받지 않는다. 예전에는 emit Lit() 이 말없이 통과했다."""
        for form in self.FORMS:
            for item in ("emit Lit", "emit Lit()"):
                with self.subTest(form=form, item=item):
                    code, got = self.told(self.changed(*broken(form, item)))
                    self.assertEqual((code, [c for c, _, _ in got]), (2, ["row-emit" if item == "emit Lit" else "broken-action"]))

    def test_no_command_demands_an_event_that_cannot_be_sent(self):
        """예전에는 test 가 'emits Alarm()(b1)' 을 요구했고 monitor 가 바른 로그에서 없는 위반을 적었다."""
        log = Copy(self)
        log.write("log.jsonl", '{"v": 2, "seq": 0, "t": 0, "dir": "in", "event": "Go", "args": {"basket": "b1"}}\n'
                               '{"v": 2, "seq": 1, "t": 0, "dir": "out", "event": "Alarm", "args": {"basket": "b1"}}\n')
        for command in (("test", "--impl", "service.py"), ("monitor", log.path("log.jsonl")), ("questions",), ("audit",), ("expand",), ("fmt",)):
            with self.subTest(command=command[0]):
                code, got = self.told(self.changed(*broken("가정", "emit Alarm()"), command=command))
                self.assertEqual((code, [c for c, _, _ in got]), (2, ["broken-action"]))


class ObservesTest(Sample):
    """observes 의 received 와 emitted 에는 이름만."""

    LINES = {"received": ("  received : Go, Out", 10), "emitted": ("  emitted  : Done, Alarm", 11)}

    def test_text_that_is_not_a_name(self):
        for key, (line, no) in self.LINES.items():
            for text in NOT_NAMES + ("a b",):
                with self.subTest(key=key, text=text):
                    self.assertEqual(self.told(self.changed((line, f"{line}, {text}"))), (2, [(
                        "observes-line", f"observes 의 {key} 에 적은 {text!r} 은(는) 사건의 이름이 아닙니다. {key} 에는 사건의 이름만 적고, 여럿이면 쉼표로 "
                        f"잇습니다. {RULE}", no)]))

    def test_a_call_is_told_to_drop_the_brackets(self):
        for key, (line, no) in self.LINES.items():
            name = line.split(", ")[1]
            for more in ("()", "(basket)", "(basket, line)"):
                with self.subTest(key=key, more=more):
                    self.assertEqual(self.told(self.changed((line, line + more))), (2, [(
                        "observes-line", f"observes 의 {key} 에 적은 {name + more!r} 에서 괄호를 빼고 {name} 만 적습니다. {key} 에는 사건의 이름만 적습니다", no)]))

    def test_every_wrong_item_is_told_once(self):
        code, got = self.told(self.changed(("emitted  : Done, Alarm", "emitted  : Done(), 123")))
        self.assertEqual((code, [c for c, _, _ in got]), (2, ["observes-line"] * 2))

    def test_the_other_errors_of_these_lines_stay(self):
        for new, want in (("emitted  : Done, Alarm, Alrm", (1, "unused-emitted")), ("emitted  : none", (1, "emitted-none")), ("emitted  : Done,, Alarm", (2, "observes-empty")),
                          ("emitted  : Done, Alarm, yes", (2, "row-emit")), ("emitted  :", (2, "observes-empty"))):
            with self.subTest(new=new):
                code, got = self.told(self.changed(("emitted  : Done, Alarm", new)))
                self.assertEqual(code, want[0])
                self.assertIn(want[1], [c for c, _, _ in got])


class VocabularyEventTest(Sample):
    """어휘의 event 줄의 이름도 같다. 예전에는 event 123(basket) 을 받았다."""

    def test_the_name_of_an_event(self):
        for name in ("123", "1Go", "알람"):
            with self.subTest(name=name):
                res = self.changed(vocab=(("event Alarm(basket)\n", f"event Alarm(basket)\nevent {name}(basket)\n"),))
                self.assertEqual(self.told(res), (2, [(
                    "event-form", f"event 줄의 {name} 은(는) 사건의 이름으로 쓸 수 없습니다. {RULE}: event {name}(basket)", 13)]))

    def test_names_stay(self):
        for name in ("Go2", "_x", "again"):
            with self.subTest(name=name):
                self.assertEqual(self.told(self.changed(vocab=(("event Alarm(basket)\n", f"event Alarm(basket)\nevent {name}(basket)\n"),))), (0, []))


class PlacesTest(Sample):
    """사건의 이름이 드는 다른 자리. 이름 꼴이 아닌 글을 말없이 받는 자리가 없다."""

    PLACES = {
        "가정의 콜론 앞": lambda x: ("A1  Go: only", f"A1  Go, {x}: only"),
        "가정의 only after 뒤": lambda x: ("only after Out,", f"only after {x},"),
        "타이머의 콜론 앞": lambda x: (STATE, TIMER.replace("T1 : Go", f"T1 : {x}")),
        "타이머의 only after 뒤": lambda x: (STATE, TIMER.replace("after Out", f"after {x}")),
        "표의 on 칸": lambda x: ("| Out | ignored", f"| Out, {x} | ignored"),
        "표의 emits 칸": lambda x: ("| Done() ", f"| Done(), {x} "),
        "count of": lambda x: ("b.lit at most 9", f"(count of {x}(b)) at most 3"),
        "within 의 of": lambda x: ("within\n  none", f"within\n  W1  within 5 minutes of {x}(b): b.state equals Full\n      requires monitored"),
        "trace": lambda x: ("trace: Out(b1)", f"trace: {x}, Out(b1)"),
    }

    RIGHT = {"가정의 only after 뒤": "Out", "타이머의 only after 뒤": "Out", "표의 emits 칸": "Alarm()", "within 의 of": "Done", "trace": "Out(b1)"}

    def test_every_place_takes_a_name(self):
        """바른 이름(표의 on 칸과 가정의 콜론 앞에는 받는 사건 Go 와 Out)이면 읽는다. 아래 시험이 다른 까닭으로 떨어지는 것이 아님을 지킨다."""
        for place, edit in self.PLACES.items():
            with self.subTest(place=place):
                code, got = self.told(self.changed(edit(self.RIGHT.get(place, "Go"))))
                self.assertNotEqual(code, 2, got)

    def test_no_place_takes_it_silently(self):
        for place, edit in self.PLACES.items():
            for text in ("Alarm(b)", "Alarm;", "123", "a-b", "a b"):
                with self.subTest(place=place, text=text):
                    code, got = self.told(self.changed(edit(text)))
                    self.assertIn(code, (1, 2))
                    self.assertTrue(got)


class DeclaredIdTest(Sample):
    """오류 2: 엔티티가 id 필드를 선언하지 않았으면 id 는 인스턴스의 이름이고, 선언했으면 그 필드다(결정 241). 안내서의 글을 지킨다."""

    FIELD, VALUE = ("  lit   : N (changes)\n", "  lit   : N (changes)\n  id    : N\n"), ("lit 0", "lit 0, id 3")

    def asked(self, condition, declared, value):
        c = Copy(self, (FEATURE, VOCAB, WORLD), FIXTURE)
        c.edit(FEATURE, "b.lit at most 9", condition)
        if declared:
            c.edit(VOCAB, *self.FIELD)
        if value:
            c.edit(WORLD, *self.VALUE)
        res = c.run("check", FEATURE, "--world", c.path(WORLD))
        return res["exit"], [d["code"] for d in errors(res)]

    def test_which_id(self):
        for condition, declared, value, want in (("b.id equals b1", False, False, (0, [])), ("b.id at least 3", False, False, (2, ["expr-kind"])),
                                                 ("b.id at least 3", True, True, (0, [])), ("b.id equals b1", True, True, (2, ["expr-kind"])),
                                                 ("b.id at least 3", True, False, (2, ["world-field"])), ("b.id equals b1", False, True, (2, ["world-field"]))):
            with self.subTest(condition=condition, declared=declared, value=value):
                self.assertEqual(self.asked(condition, declared, value), want)


if __name__ == "__main__":
    unittest.main()
