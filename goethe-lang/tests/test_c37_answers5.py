# -*- coding: utf-8 -*-
"""goethe 2 1단계의 사(C-37 사): 소유자가 2026-12-13에 정한 PR #180 남은 질문의 답 가운데 판정을 바꾸는 것(결정 237~239).

  cd goethe-lang
  python3 -m unittest tests.test_c37_answers5

모두 새 꼴(grammar: 2)에서만 바뀐다. 옛 꼴은 1단계의 사부터 파일째로 오류다(결정 140). 질문마다 클래스 하나다.
  237  (남은 질문 75) 예시의 expect 에서 for every 와 sum of 로 묶은 변수에 그 모음의 엔티티에 없는 필드를 붙인 것도
       for some(결정 232)과 같게 읽을 때의 오류 example-expect 다
  238  (남은 질문 76) 목록의 항목에 붙인 .id(for some line in o1.lines: line.id …)는 읽을 때의 오류 example-expect 다.
       엔티티의 복수형(counters)의 개체에 붙인 id 는 그대로 받는다
       항목의 엔티티가 id 필드를 선언했으면 .id 는 그 필드로 읽는다(결정 241, 남은 질문 81. 판정은 그대로)
  239  (남은 질문 79) 행의 emits 칸의 사건이 어휘에 선언된, 엔티티 인자가 없는 사건이면 읽을 때의 오류 row-emit 이다
       (if broken 의 결정 233 과 맞춤)
시험 자료는 tests/fixtures/c37-switch/ 의 Counter(test_c37_answers3 의 expecting, tally)와, 목록의 항목을 도는 것은
tests/fixtures/c37/ 의 Pantry(test_c37_answers4 의 picking)다. 출력째로 지키는 것은 적합성 사례
c37-answers-expect-every, c37-answers-item-id, c37-answers-row-none 이다.
"""
import unittest

from tests.test_c37_answers3 import expecting, tally
from tests.test_c37_answers4 import PANTRY, bound, picking
from tests.test_c37_switch import Files, codes, errors_of


# ───────────── 결정 237(남은 질문 75): for every 와 sum of 로 묶은 변수의 .필드 ─────────────

COUNTER = ("Counter", "state, value")
BOX = ("Box", "size")


class BoundFieldsEveryAndSum(unittest.TestCase):
    """결정 237(남은 질문 75, 결정 232 가 남긴 것): 새 꼴의 예시의 expect 에서 for every 나 sum of 로 묶은 변수에 그 모음이
    담는 엔티티에 없는 필드를 붙이면(for every counter in counters: counter.zzz equals 1, sum of counter.zzz for counter in
    counters) for some 과 같게 읽을 때의 오류 example-expect(조각 bound-field, 종료 코드 2)다. 글에는 묶은 말을 적는다.
    예전에는 받아, 평가되면 그 예시의 충돌(example-conflict, 종료 코드 1)이었고 평가되지 않는 자리면 말없이 지나갔다.
    모음의 엔티티를 정하는 법과 id 를 필드로 보는 것(엔티티의 복수형의 개체)은 결정 232 와 같다."""

    def test_a_missing_field_of_a_variable_bound_by_for_every(self):
        for expect, var, field, (entity, fields) in (
                ("for every counter in counters: counter.zzz equals 1", "counter", "zzz", COUNTER),
                ("for every box in boxs: box.value equals 3", "box", "value", BOX),
                ("for every counter in counters in Active: counter.zzz.size equals 1", "counter", "zzz", COUNTER)):
            with self.subTest(expect=expect):
                self.assertEqual(expecting(self, expect).errors(),
                                 [("example-expect", bound(var, field, entity, fields, "for every"))])

    def test_a_missing_field_of_a_variable_bound_by_sum_of(self):
        """sum of 의 변수는 더하는 식에서도 where 의 조건에서도 묶인다."""
        for expect, var, field, (entity, fields) in (
                ("(sum of counter.zzz for counter in counters) equals 1", "counter", "zzz", COUNTER),
                ("(sum of box.size for box in boxs where box.zzz equals 3) equals 3", "box", "zzz", BOX),
                ("(sum of 1 for counter in counters where counter.zzz equals 3) equals 1", "counter", "zzz", COUNTER),
                ("(sum of box.value for box in boxs in Active) equals 1", "box", "value", BOX)):
            with self.subTest(expect=expect):
                self.assertEqual(expecting(self, expect).errors(),
                                 [("example-expect", bound(var, field, entity, fields, "sum of"))])

    def test_nesting_and_shadowing_across_binders(self):
        """안쪽에서 같은 이름을 다시 묶으면 어느 말로 묶었든 안쪽이 가린다. 글의 묶은 말도 안쪽의 것이다."""
        for expect, var, field, (entity, fields), binder in (
                ("for some counter in boxs: for every counter in counters: counter.zzz equals 1",
                 "counter", "zzz", COUNTER, "for every"),
                ("for every counter in counters: for some counter in boxs: counter.value equals 1",
                 "counter", "value", BOX, "for some"),
                ("for every counter in counters: (sum of counter.value for counter in boxs) equals 1",
                 "counter", "value", BOX, "sum of"),
                ("for some counter in boxs: (sum of counter.zzz for counter in counters) equals 1",
                 "counter", "zzz", COUNTER, "sum of"),
                ("for every c1 in boxs: c1.value equals 1", "c1", "value", BOX, "for every"),
                ("for every box in boxs: for every counter in counters: counter.size equals box.size",
                 "counter", "size", COUNTER, "for every")):
            with self.subTest(expect=expect):
                self.assertEqual(expecting(self, expect).errors(),
                                 [("example-expect", bound(var, field, entity, fields, binder))])

    def test_the_place_does_not_matter(self):
        """평가되지 않는 자리(whenever 의 앞쪽이 거짓일 때의 뒤쪽, 빈 모음)도 읽을 때 본다."""
        for expect, binder in (("whenever c1.value equals 5: for every counter in counters: counter.zzz equals 1",
                                "for every"),
                               ("whenever c1.value equals 5: (sum of counter.zzz for counter in counters) equals 1",
                                "sum of"),
                               ("for every counter in counters in Active: whenever counter.value equals 5: "
                                "counter.zzz equals 1", "for every")):
            with self.subTest(expect=expect):
                self.assertEqual(expecting(self, expect).errors(),
                                 [("example-expect", bound("counter", "zzz", *COUNTER, binder))])

    def test_one_error_per_example(self):
        """예시마다 처음 것 하나만 알린다. 묶은 변수의 .필드는 나온 차례다."""
        for expect, want in (
                ("for every counter in counters: counter.zzz equals counter.yyy", bound("counter", "zzz", *COUNTER,
                                                                                       "for every")),
                ("(sum of counter.yyy for counter in counters) equals (sum of box.zzz for box in boxs)",
                 bound("counter", "yyy", *COUNTER, "sum of")),
                ("for every box in boxs: box.zzz equals no.yyy",
                 "E1: expect 의 no.yyy 을(를) 읽지 못했습니다. no 은(는) 예·아니오 값이라 .필드를 붙이지 못합니다. "
                 ".필드는 범위 파일의 인스턴스 이름에 붙입니다(결정 232)")):
            with self.subTest(expect=expect):
                self.assertEqual(expecting(self, expect).errors(), [("example-expect", want)])

    def test_the_result(self):
        for expect, name, binder in (("for every counter in counters: counter.zzz equals 1", "counter.zzz", "for every"),
                                     ("(sum of box.size for box in boxs where box.zzz equals 3) equals 3", "box.zzz",
                                      "sum of")):
            with self.subTest(expect=expect):
                res = expecting(self, expect).run("check", "{feature}", "--world", "{world}", "--json")
                self.assertEqual(res["exit"], 2)
                [d] = res["errors"]
                self.assertEqual((d["code"], d["kind"], d["location"]["role"], d["location"]["section"],
                                  d["location"]["statement"], d["location"]["line"]),
                                 ("example-expect", "syntax", "feature", "examples", "E1", 35))
                self.assertEqual((d["params"]["id"], d["params"]["name"]), ("E1", name))
                self.assertIn(f"은(는) {binder} 이(가) 도는", d["message"])

    def test_fields_and_ids_still_load(self):
        """모음의 엔티티에 있는 필드와, 엔티티의 복수형의 개체에 붙인 id 는 세 말 모두 그대로 받는다."""
        for expect in ("for every counter in counters: counter.value at most 9",
                       "for every counter in counters: counter.state equals Active",
                       "(sum of counter.value for counter in counters) equals 1",
                       "(sum of box.size for box in boxs where box.size equals 3) equals 3",
                       "for every counter in counters: counter.id equals c1",
                       "for some counter in counters: counter.id equals c1",
                       "(sum of 1 for box in boxs where box.id equals b1) equals 1",
                       "for every counter in counters: (sum of box.size for box in boxs) equals counter.value",
                       "for every c1 in boxs: c1.size equals 3"):
            with self.subTest(expect=expect):
                expecting(self, expect).load()


# ───────────── 결정 238(남은 질문 76): 목록의 항목에 붙인 .id ─────────────

LINE = ("Line", "sku, quantity")


def item_id(var, binder, entity="Line", fields="sku, quantity"):
    return (f"E1: expect 의 {var}.id 을(를) 읽지 못했습니다. {var} 은(는) {binder} 이(가) 도는 목록의 항목({entity})이라 "
            f"id 가 없습니다. 목록의 항목에는 {entity} 의 필드({fields})를 붙입니다(결정 238)")


class ListItemIds(unittest.TestCase):
    """결정 238(남은 질문 76): 새 꼴의 예시의 expect 에서 목록(목록 필드 o1.lines, order.lines 와 '<목록 필드> of <모음>')을
    도는 변수에 .id 를 붙이면 읽을 때의 오류 example-expect(조각 item-id, 종료 코드 2)다. 목록의 항목에는 이름이 없다.
    예전에는 받아, 평가되면 탐색이 항목의 필드에서 id 를 찾지 못해(unknown-field) 그 예시의 충돌(종료 코드 1)이었다.
    결정 237 로 세 말(for some, for every, sum of)이 같으므로 셋 모두에 적용한다. 엔티티의 복수형(orders, stocks)의 개체에
    붙인 id 는 탐색이 인스턴스의 이름으로 읽으므로 그대로 받는다(결정 223 의 c1.id)."""

    def test_an_id_of_a_list_item(self):
        for expect, binder in (("for some line in o1.lines: line.id equals A", "for some"),
                               ("for every line in o1.lines: line.id equals A", "for every"),
                               ("(sum of 1 for line in o1.lines where line.id equals A) equals 1", "sum of"),
                               ("(sum of line.id for line in o1.lines) equals 1", "sum of")):
            with self.subTest(expect=expect):
                self.assertEqual(picking(self, expect).errors(), [("example-expect", item_id("line", binder))])

    def test_lists_of_a_collection_and_nested_lists(self):
        """'<목록 필드> of <모음>' 과 바깥에서 묶은 변수의 목록(order.lines)도 같다."""
        for expect, binder in (
                ("for some line in lines of orders: line.id equals A", "for some"),
                ("for every line in lines of orders: line.id equals A", "for every"),
                ("(sum of line.quantity for line in lines of orders where line.id equals A) equals 2", "sum of"),
                ("for every order in orders: for some line in order.lines: line.id equals A", "for some"),
                ("for some order in orders: for every line in order.lines: line.id equals A", "for every"),
                ("for every order in orders: (sum of 1 for line in order.lines where line.id equals A) equals 1",
                 "sum of")):
            with self.subTest(expect=expect):
                self.assertEqual(picking(self, expect).errors(), [("example-expect", item_id("line", binder))])

    def test_shadowing(self):
        """안쪽에서 같은 이름을 다시 묶으면 안쪽의 모음으로 정한다."""
        self.assertEqual(picking(self, "for some line in stocks: for every line in o1.lines: line.id equals A").errors(),
                         [("example-expect", item_id("line", "for every"))])
        picking(self, "for some line in o1.lines: for some line in stocks: line.id equals A").load()

    def test_one_error_per_example(self):
        """예시마다 처음 것 하나만 알린다. 묶은 변수의 .필드는 나온 차례다."""
        for expect, want in (("for some line in o1.lines: line.id equals line.zzz", item_id("line", "for some")),
                             ("for some line in o1.lines: line.zzz equals line.id",
                              bound("line", "zzz", *LINE, "for some"))):
            with self.subTest(expect=expect):
                self.assertEqual(picking(self, expect).errors(), [("example-expect", want)])

    def test_the_result(self):
        res = picking(self, "for every order in orders: for some line in order.lines: line.id equals A").run(
            "check", "{feature}", "--world", "{world}", "--json")
        self.assertEqual(res["exit"], 2)
        [d] = res["errors"]
        self.assertEqual((d["code"], d["kind"], d["location"]["role"], d["location"]["section"],
                          d["location"]["statement"], d["location"]["line"]),
                         ("example-expect", "syntax", "feature", "examples", "E1", 36))
        self.assertEqual((d["params"]["id"], d["params"]["name"]), ("E1", "line.id"))

    def test_ids_of_entity_items_still_load(self):
        """엔티티의 복수형의 개체에 붙인 id 는 세 말 모두 받는다. 바깥의 개체의 id 는 안쪽이 목록이어도 받는다."""
        for expect in ("for some order in orders: order.id equals o1",
                       "for every stock in stocks: stock.id equals stock.sku",
                       "(sum of stock.reserved for stock in stocks where stock.id equals A) equals 2",
                       "for every order in orders: for some line in order.lines: order.id equals o1",
                       "for some line in o1.lines: line.sku equals A"):
            with self.subTest(expect=expect):
                picking(self, expect).load()

    def test_unresolved_collections_are_skipped(self):
        """모음의 엔티티를 정하지 못하면(목록이 아닌 이름의 목록 lines of lines of orders) 그 변수는 보지 않는다(결정
        232 와 같음). 오류는 어휘에 없는 목록 필드 Line.lines 하나다(결정 392, C-72. 예전에는 탐색이 예시의 충돌로 알렸다)."""
        for expect in ("for some x in %s: x.id equals A", "for every x in %s: x.zzz equals 1", "(sum of x.zzz for x in %s) equals 1"):
            with self.subTest(expect=expect):
                res = picking(self, expect % "lines of lines of orders").run("check", "{feature}", "--world", "{world}", "--json")
                self.assertEqual((res["exit"], [(d["code"], d["params"]["name"]) for d in res["errors"]]), (2, [("unknown-field", "lines")]))

    def test_a_declared_id_field_is_a_field(self):
        """결정 241(남은 질문 81, 소유자가 2026-12-13 에 권고대로 정함): 항목의 엔티티가 id 라는 필드를 선언했으면 .id 는
        item-id 가 아니라 그 선언한 필드로 읽는다. 탐색도 항목의 필드를 먼저 찾아 그 값을 읽는다(참이면 통과, 거짓이면
        그 예시의 충돌). 판정은 결정 238 을 넣을 때와 같다."""
        for expect, exit_code, errors in (("for some line in o1.lines: line.id equals A", 0, []),
                                          ("(sum of line.quantity for line in o1.lines where line.id equals A) equals 2",
                                           0, []),
                                          ("for every line in o1.lines: line.id equals B", 1, ["example-conflict"])):
            with self.subTest(expect=expect):
                files = (picking(self, expect).edit("vocab", "entity Line\n  sku      : Sku", "entity Line\n  id       : Sku")
                         .edit("vocab", "stock of line.sku", "stock of line.id"))
                res = files.run("check", "{feature}", "--world", "{world}", "--json")
                self.assertEqual((res["exit"], res["errors"], errors_of(res)), (exit_code, [], errors))


# ───────────── 결정 239(남은 질문 79): 행의 emits 칸과 엔티티 인자가 없는 사건 ─────────────

ROW1 = "| Incremented()      |"


def row_none(place, event):
    return (f"{place}: 내보내는 사건 {event}: 엔티티 인자가 없습니다. 행의 emits 는 사건을 표의 대상의 인스턴스로 "
            "내보내므로, 대상을 가리키는 엔티티 인자가 있는 사건을 씁니다(결정 233, 239)")


def emitting(test, event, cell):
    """Counter 어휘에 사건 event 를 더하고 observes emitted: 에 적은 뒤, lifecycle 1행의 emits 를 cell 로 바꾼 사본."""
    name = event.split()[1].split("(")[0]
    return (Files(test).edit("vocab", "event Incremented(counter)\n", f"event Incremented(counter)\n{event}\n")
            .edit("feature", "  emitted  : Incremented,", f"  emitted  : Incremented, {name},")
            .edit("feature", ROW1, "| " + cell.ljust(18) + " |"))


def pantry_sending(test, event, send):
    """Pantry 어휘에 사건 event 를 더하고 Pick 표 1행의 'for every line in order.lines: Reserved(line: line)' 을
    'for every line in order.lines: <send>' 로 바꾼 사본."""
    name = event.split()[1].split("(")[0]
    return (Files(test, **PANTRY)
            .edit("vocab", "event OrderPlaced(order, count: Qty)\n", f"event OrderPlaced(order, count: Qty)\n{event}\n")
            .edit("feature", "  emitted  : Reserved, OrderPlaced", f"  emitted  : Reserved, OrderPlaced, {name}")
            .edit("feature", "for every line in order.lines: Reserved(line: line)", f"for every line in order.lines: {send}"))


class RowEmitsWithoutEntities(unittest.TestCase):
    """결정 239(남은 질문 79, 결정 233 이 남긴 것): 새 꼴의 표의 행의 emits 칸에 적은 사건이 어휘에 선언된 사건인데 엔티티
    인자를 하나도 받지 않으면(인자가 없는 event Ping(), 값만 싣는 event Beep(level: Number)) 읽을 때의 오류 row-emit(조각
    none, 종료 코드 2)이다. if broken 의 결정 233 과 맞춘다. 행의 emits 는 사건을 표의 대상의 인스턴스로 내보내는데, 엔티티
    인자가 없으면 무엇을 가리키는지 적을 자리가 없다. 예전에는 받아 탐색이 Ping(c1), Beep(c1, level: 1) 을 냈다.
    lifecycle 과 reactions 의 행, for every 로 내보내는 것이 모두 같다(table.check_send). 인자 이름의 오류(두 번 적은 인자,
    사건의 인자가 아닌 이름)는 예전처럼 먼저 본다. 선언이 인자를 거절한 사건에는 덧붙이지 않는다. 어휘에 선언하지 않은
    사건(결정 190)은 그대로 받는다."""

    def test_an_event_without_arguments(self):
        self.assertEqual(emitting(self, "event Ping()", "Ping()").errors(), [("row-emit", row_none("lifecycle #1", "Ping"))])

    def test_an_event_that_carries_only_values(self):
        """값을 적지 않아도(Beep()) 값의 missing 이 아니라 none 하나다."""
        for event, cell in (("event Beep(level: Number)", "Beep(level: 1)"),
                            ("event Beep(level: Number, loud: yes or no)", "Beep(level: 1, loud: yes)"),
                            ("event Beep(level: Number)", "Beep()")):
            with self.subTest(event=event, cell=cell):
                self.assertEqual(emitting(self, event, cell).errors(), [("row-emit", row_none("lifecycle #1", "Beep"))])

    def test_a_declared_event_of_the_table_loses_its_entity(self):
        """표의 대상을 가리키던 사건의 선언에서 엔티티 인자를 빼도 같다(1행의 Incremented())."""
        for event in ("event Incremented()", "event Incremented(level: Number)"):
            with self.subTest(event=event):
                f = Files(self).edit("vocab", "event Incremented(counter)", event)
                if "level" in event:
                    f.edit("feature", ROW1, "| Incremented(level: 1) |")
                self.assertEqual(f.errors(), [("row-emit", row_none("lifecycle #1", "Incremented"))])

    def test_reactions_tables(self):
        for old, new, rid, name in (("event Full(tally)", "event Full()", "2", "Full"),
                                    ("event Added(tally, total: Count)", "event Added(total: Count)", "1", "Added")):
            with self.subTest(event=new):
                f = tally(self).edit("vocab", old, new)
                self.assertEqual(f.errors(), [("row-emit", row_none(f"reactions #{rid}", name))])

    def test_sends_of_for_every(self):
        for event, send in (("event Ping()", "Ping()"), ("event Beep(count: Qty)", "Beep(count: line.quantity)")):
            with self.subTest(event=event):
                name = event.split()[1].split("(")[0]
                self.assertEqual(pantry_sending(self, event, send).errors(),
                                 [("row-emit", row_none("lifecycle #1", name))])

    def test_each_send_and_row(self):
        """한 칸의 둘째 사건과 다른 행의 사건도 사건마다 알린다."""
        f = (emitting(self, "event Ping()", "Incremented(), Ping()")
             .edit("vocab", "event Ping()\n", "event Ping()\nevent Beep(level: Number)\n")
             .edit("feature", "  emitted  : Incremented, Ping,", "  emitted  : Incremented, Ping, Beep,")
             .edit("feature", "| Decremented()      |", "| Beep(level: 2)     |"))
        self.assertEqual(f.errors(), [("row-emit", row_none("lifecycle #1", "Ping")),
                                      ("row-emit", row_none("lifecycle #3", "Beep"))])

    def test_argument_name_errors_come_first(self):
        """두 번 적은 인자와 사건의 인자가 아닌 이름은 예전의 오류 그대로다."""
        self.assertEqual(emitting(self, "event Ping()", "Ping(level: 1)").errors(),
                         [("row-emit", "lifecycle #1: 내보내는 사건 Ping: level 은(는) 이 사건의 인자가 아닙니다. "
                                       "인자는 없음 입니다")])
        self.assertEqual(emitting(self, "event Beep(level: Number)", "Beep(level: 1, level: 2)").errors(),
                         [("row-emit", "lifecycle #1: 내보내는 사건 Beep: 인자 level 이(가) 두 번 있습니다")])

    def test_a_broken_declaration_gives_only_its_own_error(self):
        """선언이 인자를 거절한 사건(엔티티를 값 꼴로 적은 c: Counter, 두 번 적은 값)에는 덧붙이지 않는다. 선언을 고친 뒤에
        본다(결정 233 과 같음)."""
        for event in ("event Ping(c: Counter)", "event Ping(level: Number, level: Number)"):
            with self.subTest(event=event):
                self.assertEqual(codes(emitting(self, event, "Ping()").errors()), ["event-value"])

    def test_the_result(self):
        """check 의 오류가 예전의 탐색 출력(emits Incremented(c1), Ping(c1))을 갈음한다."""
        res = emitting(self, "event Ping()", "Incremented(), Ping()").run("check", "{feature}", "--world", "{world}",
                                                                          "--json")
        self.assertEqual(res["exit"], 2)
        [d] = res["errors"]
        self.assertEqual((d["code"], d["kind"], d["location"]["role"], d["location"]["section"], d["location"]["row"],
                          d["location"]["line"]), ("row-emit", "syntax", "feature", "lifecycle", "1", 14))
        self.assertEqual((d["params"]["place"], d["params"]["event"]), ("lifecycle #1", "Ping"))
        self.assertNotIn("rows", res)

    def test_the_rest_still_load(self):
        """표의 대상을 가리키는 엔티티 인자가 있는 사건(값을 함께 실어도), 어휘에 선언하지 않은 사건은 그대로 받는다."""
        for event, cell in (("event Ping(counter)", "Incremented(), Ping()"),
                            ("event Ping(counter, level: Number)", "Incremented(), Ping(level: 1)")):
            with self.subTest(event=event):
                res = emitting(self, event, cell).run("check", "{feature}", "--world", "{world}", "--json")
                self.assertEqual(res["exit"], 0, errors_of(res))
        f = (Files(self).edit("feature", "  emitted  : Incremented,", "  emitted  : Incremented, Pinged,")
             .edit("feature", ROW1, "| Incremented(), Pinged() |"))
        res = f.run("check", "{feature}", "--world", "{world}", "--json")
        self.assertEqual(res["exit"], 0, errors_of(res))
        [row1] = [r for r in res["rows"] if r["row"] == "1"]
        self.assertIn("emits Incremented(c1), Pinged(c1)", row1["outcome"]["text"])


if __name__ == "__main__":
    unittest.main()
