# -*- coding: utf-8 -*-
"""goethe 2 1단계의 사(C-37 사): 소유자가 2026-12-12에 다시 정한 PR #180 남은 질문의 답 가운데 판정을 바꾸는 것(결정 232~234).

  cd goethe-lang
  python3 -m unittest tests.test_c37_answers4

모두 새 꼴(grammar: 2)에서만 바뀐다. 옛 꼴은 1단계의 사부터 파일째로 오류다(결정 140). 질문마다 클래스 하나다.
  232  (남은 질문 65) 예시의 expect 에서 예·아니오 값에 붙인 .필드(yes.value)와, for some 으로 묶은 변수에 그 모음의
       엔티티에 없는 필드를 붙인 것(for some counter in counters: counter.zzz …)은 읽을 때의 오류 example-expect 다
       (결정 223 을 넓힘)
  233  (남은 질문 68) 가정과 타이머의 if broken 의 emit 이 어휘에 선언된, 엔티티 인자가 없는 사건이면 읽을 때의 오류
       row-emit 이다(결정 226 을 넓힘)
  234  (남은 질문 69) 기능의 observes emitted: 에만 적은 사건의 이름 yes, no 는 읽을 때의 오류 row-emit 이다(결정 227 을
       넓힘. 어휘의 사건 이름을 본 결정 228 과 맞춤)
소유자가 다음 날 정한 결정 237~239 로 ExpectYesNoAndBoundFields.test_an_outer_for_some_is_hidden_by_other_binders 와
BrokenEmitsWithoutEntities.test_rows_are_errors_too 가 지키는 것이 바뀌었다. 그 결정의 시험은 test_c37_answers5 다.
시험 자료는 tests/fixtures/c37-switch/ 의 Counter(test_c37_answers3 의 expecting, alarm, emitted_only)와, 목록의 항목을
도는 for some 은 tests/fixtures/c37/ 의 Pantry 다. 출력째로 지키는 것은 적합성 사례 c37-answers-expect-yesno,
c37-answers-expect-bound, c37-answers-broken-none, c37-answers-emitted-yes 이다.
"""
import unittest

from tests.test_c37_answers3 import alarm, emitted_only, expecting
from tests.test_c37_switch import Files, codes, errors_of


# ───────────── 결정 232(남은 질문 65): expect 의 yes, no 와 for some 으로 묶은 변수의 .필드 ─────────────

PANTRY = {"vocab": "../c37/pantry.goethe", "feature": "../c37/pick_table.goethe", "world": "../c37/pantry.world"}


def picking(test, expect):
    """Pantry(대상 Order, 목록 필드 lines 의 항목 Line, 재고 Stock)의 Pick 표에 예시 E1 을 더한 사본."""
    return Files(test, **PANTRY).edit("feature", "outside\n  none\n", "outside\n  none\n\nexamples\n"
                                                                     "  E1  trace: Place(o1)\n"
                                                                     f"      expect: {expect}\n")


def yesno(value, field):
    return (f"E1: expect 의 {value}.{field} 을(를) 읽지 못했습니다. {value} 은(는) 예·아니오 값이라 .필드를 붙이지 "
            "못합니다. .필드는 범위 파일의 인스턴스 이름에 붙입니다(결정 232)")


def bound(var, field, entity, fields, binder="for some"):
    """묶은 변수의 없는 필드(bound-field). 글의 묶은 말은 결정 237 로 for every, sum of 도 된다(test_c37_answers5)."""
    return (f"E1: expect 의 {var}.{field} 을(를) 읽지 못했습니다. {var} 은(는) {binder} 이(가) 도는 {entity} 의 개체인데 "
            f"{entity} 에는 필드 {field} 이(가) 없습니다. {var} 에는 {entity} 의 필드({fields})를 붙입니다(결정 232, 237)")


class ExpectYesNoAndBoundFields(unittest.TestCase):
    """결정 232(남은 질문 65, 결정 223 이 남긴 것): 새 꼴의 예시의 expect 에서 예·아니오 값 yes, no 에 .필드를 붙이거나
    (yes.value), for some 으로 묶은 변수에 그 모음이 담는 엔티티에 없는 필드를 붙이면(for some counter in counters:
    counter.zzz equals 1) 읽을 때의 오류 example-expect 다(종료 코드 2). 예전에는 평가되면 그 예시의 충돌(example-conflict,
    종료 코드 1)이었고, 평가되지 않는 자리(whenever 의 앞쪽이 거짓일 때의 뒤쪽)면 말없이 지나갔다. 모음의 엔티티는 탐색이
    그 모음을 도는 것과 같게 정한다(엔티티의 복수형 counters 는 그 엔티티, 목록 필드 o1.lines 와 lines of orders 는 항목
    엔티티). 탐색이 인스턴스의 이름으로 읽는 id 는 필드로 본다(결정 223 의 c1.id 와 같음). for every 와 sum of 로 묶은 변수와
    목록의 항목에 붙인 id 는 결정 237, 238 이다(test_c37_answers5)."""

    def test_a_field_of_yes_or_no(self):
        for expect, value, field in (("yes.value equals 1", "yes", "value"), ("no.zzz equals 1", "no", "zzz")):
            with self.subTest(expect=expect):
                self.assertEqual(expecting(self, expect).errors(), [("example-expect", yesno(value, field))])

    def test_a_missing_field_of_a_variable_bound_by_for_some(self):
        for expect, var, field, entity, fields in (
                ("for some counter in counters: counter.zzz equals 1", "counter", "zzz", "Counter", "state, value"),
                ("for some box in boxs: box.zzz equals 3", "box", "zzz", "Box", "size"),
                ("for some box in boxs: box.value equals 1", "box", "value", "Box", "size")):
            with self.subTest(expect=expect):
                self.assertEqual(expecting(self, expect).errors(),
                                 [("example-expect", bound(var, field, entity, fields))])

    def test_items_of_a_list(self):
        """목록 필드를 도는 for some 의 변수는 그 항목 엔티티(Line)의 필드를 붙인다. 바깥의 for some 으로 묶은 변수의
        목록(order.lines)과 lines of orders 도 같다."""
        want = [("example-expect", bound("line", "zzz", "Line", "sku, quantity"))]
        for expect in ("for some line in o1.lines: line.zzz equals 2",
                       "for some line in lines of orders: line.zzz equals 2",
                       "for some order in orders: for some line in order.lines: line.zzz equals 2",
                       "for every order in orders: for some line in order.lines: line.zzz equals 2"):
            with self.subTest(expect=expect):
                self.assertEqual(picking(self, expect).errors(), want)
        self.assertEqual(picking(self, "for some stock in stocks: stock.on_hand equals 3").errors(),
                         [("example-expect", bound("stock", "on_hand", "Stock", "sku, reserved"))])

    def test_the_place_does_not_matter(self):
        """평가되지 않는 자리(whenever 의 앞쪽이 거짓일 때의 뒤쪽, and 의 앞쪽이 거짓일 때의 뒤쪽, 빈 모음의 for some)도 읽을
        때 본다. 필드 뒤의 필드도 안쪽을 먼저 본다."""
        bad = bound("counter", "zzz", "Counter", "state, value")
        for expect, want in (("whenever c1.value equals 5: yes.value equals 1", yesno("yes", "value")),
                             ("(c1.value equals 5) and (no.zzz equals 1)", yesno("no", "zzz")),
                             ("not (yes.value equals 1)", yesno("yes", "value")),
                             ("yes.value.size equals 1", yesno("yes", "value")),
                             ("whenever c1.value equals 5: for some counter in counters: counter.zzz equals 1", bad),
                             ("for some counter in counters: whenever counter.value equals 5: counter.zzz equals 1", bad),
                             ("for some counter in counters in Active: counter.zzz.size equals 1", bad)):
            with self.subTest(expect=expect):
                self.assertEqual(expecting(self, expect).errors(), [("example-expect", want)])

    def test_one_error_per_example(self):
        """예시마다 처음 것 하나만 알린다(결정 213 과 같음). 읽지 못하는 이름, 이름에 바로 붙인 .필드, 묶은 변수의 .필드의
        차례다."""
        for expect, want in (
                ("whenever yes.value equals 1: for some counter in counters: counter.zzz equals 1", yesno("yes", "value")),
                ("for some counter in counters: counter.zzz equals no.yyy", yesno("no", "yyy")),
                ("for some counter in counters: counter.zzz equals counter.yyy",
                 bound("counter", "zzz", "Counter", "state, value"))):
            with self.subTest(expect=expect):
                self.assertEqual(expecting(self, expect).errors(), [("example-expect", want)])
        errs = expecting(self, "for some counter in counters: counter.zzz equals zz").errors()
        self.assertEqual(codes(errs), ["example-expect"])
        self.assertIn("E1: expect 의 zz 을(를) 읽지 못했습니다", errs[0][1])

    def test_the_result(self):
        for expect, name in (("whenever c1.value equals 5: yes.value equals 1", "yes.value"),
                             ("whenever c1.value equals 5: for some counter in counters: counter.zzz equals 1",
                              "counter.zzz")):
            with self.subTest(expect=expect):
                res = expecting(self, expect).run("check", "{feature}", "--world", "{world}", "--json")
                self.assertEqual(res["exit"], 2)
                [d] = res["errors"]
                self.assertEqual((d["code"], d["kind"], d["location"]["section"], d["location"]["statement"],
                                  d["location"]["line"], d["params"]["name"]),
                                 ("example-expect", "syntax", "examples", "E1", 35, name))

    def test_fields_of_bound_variables_still_load(self):
        for expect in ("for some counter in counters: counter.value equals 1",
                       "for some counter in counters: counter.state equals Active",
                       "for some counter in counters: counter.id equals c1",
                       "for some box in boxs: box.size equals 3",
                       "for some counter in counters: for some box in boxs: box.size equals counter.value",
                       "c1.value equals 1"):
            with self.subTest(expect=expect):
                expecting(self, expect).load()
        for expect in ("for some line in o1.lines: line.quantity equals 2",
                       "for some order in orders: for some line in order.lines: line.sku equals A",
                       "for some stock in stocks: stock.reserved equals 0"):
            with self.subTest(expect=expect):
                picking(self, expect).load()

    def test_a_bound_name_hides_instances_and_values(self):
        """for some 의 변수는 묶인 이름이다(탐색 model.ev 가 변수를 먼저 읽음). 범위의 인스턴스 이름이나 열거 값, yes 와 같은
        이름이어도 그 변수이고, 모음의 엔티티의 필드를 붙인다."""
        for expect in ("for some b1 in boxs: b1.size equals 3", "for some c1 in boxs: c1.size equals 3",
                       "for some Active in counters: Active.value equals 1",
                       "for some yes in counters: yes.value equals 1"):
            with self.subTest(expect=expect):
                expecting(self, expect).load()
        for expect, var, field, entity, fields in (
                ("for some c1 in boxs: c1.value equals 1", "c1", "value", "Box", "size"),
                ("for some yes in counters: yes.zzz equals 1", "yes", "zzz", "Counter", "state, value"),
                ("for some counter in counters: for some counter in boxs: counter.value equals 1",
                 "counter", "value", "Box", "size")):
            with self.subTest(expect=expect):
                self.assertEqual(expecting(self, expect).errors(),
                                 [("example-expect", bound(var, field, entity, fields))])

    def test_an_outer_for_some_is_hidden_by_other_binders(self):
        """바깥의 for some 과 같은 이름을 안쪽의 for every 나 sum of 가 다시 묶으면 안쪽이 가린다. 이 답이 남긴 선택(for every
        와 sum of 로 묶은 변수의 .필드, 목록의 항목에 붙인 id)은 소유자가 2026-12-13에 정했다: 둘 다 오류다(결정 237, 238.
        test_c37_answers5)."""
        for expect in ("for some counter in boxs: for every counter in counters: counter.value equals 1",
                       "for some counter in boxs: (sum of counter.value for counter in counters) equals 1"):
            with self.subTest(expect=expect):
                expecting(self, expect).load()


# ───────────── 결정 233(남은 질문 68): if broken 의 emit 과 엔티티 인자가 없는 사건 ─────────────

def broken_none(place="A1", event="Alert"):
    return (f"{place} if broken: 내보내는 사건 {event}: 엔티티 인자가 없습니다. if broken 의 emit 은 인자를 적지 않고 표의 "
            "대상의 인스턴스로 내보내므로, 대상을 가리키는 엔티티 인자가 있는 사건을 씁니다(결정 226, 233)")


class BrokenEmitsWithoutEntities(unittest.TestCase):
    """결정 233(남은 질문 68, 결정 226 이 남긴 것): 새 꼴의 가정과 타이머의 if broken 의 emit <사건> 이 어휘에 선언된 사건인데
    엔티티 인자를 하나도 받지 않으면(인자가 없는 사건 event Alert(), 값만 싣는 사건 event Alert(level: Number)) 읽을 때의
    오류 row-emit 이다(종료 코드 2). 결정 226 의 broken-entity 와 같은 까닭이다: if broken 의 emit 에는 인자를 적을 수
    없고 탐색은 그 사건을 표의 대상의 인스턴스로 낸다. 예전에는 받아 탐색이 Alert(c1) 을 냈다. 나머지(대상과 다른
    엔티티를 함께 받는 사건, 대상을 가리키되 값을 싣는 사건, opaque 가정, 어휘에 선언하지 않은 사건)는 그대로 받는다."""

    def test_an_event_without_arguments(self):
        self.assertEqual(alarm(self, event="event Alert()").errors(), [("row-emit", broken_none())])

    def test_an_event_that_carries_only_values(self):
        for event in ("event Alert(level: Number)", "event Alert(level: Number, loud: yes or no)"):
            with self.subTest(event=event):
                self.assertEqual(alarm(self, event=event).errors(), [("row-emit", broken_none())])

    def test_a_timer(self):
        f = (alarm(self, broken="drop", event="event Alert()")
             .edit("feature", "  state    : Counter.state", "  timer T1 : Decrement: only after Increment, at most 1 "
                                                              "in total; if broken: drop, emit Alert\n"
                                                              "  state    : Counter.state"))
        self.assertEqual(f.errors(), [("row-emit", broken_none("T1"))])

    def test_once_per_statement(self):
        """한 문장의 같은 사건은 한 번만 알린다. 엔티티 인자가 있는 사건과 섞이면 사건마다 알린다."""
        f = alarm(self, broken="drop, emit Alert, emit Alert", event="event Alert()")
        self.assertEqual(f.errors(), [("row-emit", broken_none())])
        f = (alarm(self, broken="drop, emit Alert, emit Beep", event="event Alert()\nevent Beep(alarm)")
             .edit("feature", "  emitted  : Alert,", "  emitted  : Alert, Beep,"))
        self.assertEqual(codes(f.errors()), ["row-emit", "row-emit"])

    def test_the_result(self):
        res = alarm(self, event="event Alert(level: Number)").run("check", "{feature}", "--world", "{world}", "--json")
        self.assertEqual(res["exit"], 2)
        [d] = res["errors"]
        self.assertEqual((d["code"], d["kind"], d["location"]["role"], d["location"]["section"],
                          d["location"]["statement"], d["location"]["line"]),
                         ("row-emit", "syntax", "feature", "assumes", "A1", 6))
        self.assertEqual((d["params"]["place"], d["params"]["event"]), ("A1 if broken", "Alert"))

    def test_a_broken_declaration_gives_only_its_own_error(self):
        """선언이 인자를 거절한 사건(엔티티를 값 꼴로 적은 c: Counter, 두 번 적은 값)에는 덧붙이지 않는다. 선언을 고친 뒤에
        본다(결정 222 의 check_received 와 같음)."""
        for event in ("event Alert(c: Counter)", "event Alert(level: Number, level: Number)"):
            with self.subTest(event=event):
                errs = alarm(self, event=event).errors()
                self.assertEqual(codes(errs), ["event-value"])

    def test_the_rest_still_load(self):
        """대상과 다른 엔티티를 함께 받는 사건, 대상을 가리키되 값을 싣는 사건, 탐색이 내보내지 않는 opaque 가정, 어휘에
        선언하지 않은 사건은 그대로 받는다(결정 233 이 남긴 것)."""
        for kw in ({"event": "event Alert(counter, alarm)"}, {"event": "event Alert(counter, level: Number)"},
                   {"event": "event Alert()", "opaque": True, "broken": "emit Alert"},     # opaque 의 drop 은 오류다(결정 363)
                   {"event": "event Alert(level: Number)", "opaque": True, "broken": "emit Alert"}):
            with self.subTest(**kw):
                alarm(self, **kw).load()
        f = (alarm(self, broken="drop, emit Alarmed", event="event Alert()")
             .edit("feature", "  emitted  : Alert,", "  emitted  : Alarmed, Alert,"))
        f.load()

    def test_rows_are_errors_too(self):
        """행의 emits 칸에 적은 엔티티 인자가 없는 사건도 오류다(남은 질문 79, 결정 239. 조각 none. test_c37_answers5 의
        RowEmitsWithoutEntities). 예전에는 받아 탐색이 Alert(c1), Alert(c1, level: 1) 을 냈다."""
        for event, emit in (("event Alert()", "Alert()"), ("event Alert(level: Number)", "Alert(level: 1)")):
            with self.subTest(event=event):
                f = alarm(self, broken="drop", event=event).edit("feature", "| Incremented()      |",
                                                                 "| " + emit.ljust(18) + " |")
                self.assertEqual(f.errors(), [("row-emit", "lifecycle #1: 내보내는 사건 Alert: 엔티티 인자가 없습니다. "
                                                           "행의 emits 는 사건을 표의 대상의 인스턴스로 내보내므로, 대상을 "
                                                           "가리키는 엔티티 인자가 있는 사건을 씁니다(결정 233, 239)")])


# ───────────── 결정 234(남은 질문 69): observes emitted: 에만 적은 yes, no ─────────────

def emitted_yesno(name, vocab="Counter"):
    return (f"observes: 내보내는 사건 {name}: 이름이 어휘 {vocab} 의 예·아니오 값 {name} 와(과) 같습니다. 사건의 이름과 "
            "상태·열거 값의 이름은 출력과 글에서 어느 쪽인지 갈리지 않으므로 다른 이름을 씁니다(결정 215, 227)")


class EmittedOnlyYesNo(unittest.TestCase):
    """결정 234(남은 질문 69, 결정 227 이 남긴 것): 어휘에 선언하지 않고 기능의 observes emitted: 에만 적은 내보내는 사건
    (결정 190)의 이름이 예·아니오 값 yes, no 이면 읽을 때의 오류다(종료 코드 2). 어휘의 사건 이름 yes, no 를 막은 결정
    228 과 맞춘다. 예전에는 받아 출력이 "emits yes(c1)"였다. 자리와 코드는 결정 227 의 열거 값과 같다(row-emit 의
    enum-name, 무엇과 같은지는 vocab-head 의 clash-yesno)."""

    def test_yes_and_no_are_errors(self):
        for name in ("yes", "no"):
            with self.subTest(name=name):
                self.assertEqual(emitted_only(self, name).errors(), [("row-emit", emitted_yesno(name))])

    def test_the_result(self):
        res = emitted_only(self, "no").run("check", "{feature}", "--world", "{world}", "--json")
        self.assertEqual(res["exit"], 2)
        [d] = res["errors"]
        self.assertEqual((d["code"], d["kind"], d["location"]["role"], d["location"]["section"], d["location"]["line"],
                          d["params"]["event"]), ("row-emit", "syntax", "feature", "observes", 9, "no"))

    def test_other_names_still_pass(self):
        """글자가 다른 이름(대문자로 쓴 Yes, NO)은 그대로 받는다(결정 228 의 어휘 쪽과 같음)."""
        for name in ("Yes", "NO", "yesno"):
            with self.subTest(name=name):
                res = emitted_only(self, name).run("check", "{feature}", "--world", "{world}", "--json")
                self.assertEqual(res["exit"], 0, errors_of(res))

    def test_a_declared_event_gives_only_the_vocabulary_error(self):
        """어휘에 선언한 사건 yes 는 결정 228 의 vocab-head 한 줄이다. 기능 쪽 오류를 덧붙이지 않는다."""
        f = (Files(self).edit("vocab", "event Incremented(counter)", "event yes(counter)")
             .edit("feature", "  emitted  : Incremented,", "  emitted  : yes,")
             .edit("feature", "| Incremented()      |", "| yes()              |"))
        self.assertEqual(codes(f.errors()), ["vocab-head"])

    def test_once_per_name(self):
        """두 번 적은 이름은 한 번만 알린다(겹침은 lint 의 listed-twice 주의)."""
        f = emitted_only(self, "yes").edit("feature", "  emitted  : yes,", "  emitted  : yes, yes,")
        self.assertEqual(f.errors(), [("row-emit", emitted_yesno("yes"))])


if __name__ == "__main__":
    unittest.main()
