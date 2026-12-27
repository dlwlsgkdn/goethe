# -*- coding: utf-8 -*-
"""goethe 2 1단계의 사(C-37 사): 소유자가 2026-12-12에 정한 PR #180 남은 질문의 답 가운데 판정을 바꾸는 것(결정 221~228).

  cd goethe-lang
  python3 -m unittest tests.test_c37_answers3

모두 새 꼴(grammar: 2)에서만 바뀐다. 옛 꼴은 1단계의 사부터 파일째로 오류다(결정 140). 질문마다 클래스 하나다.
  221  (남은 질문 4) 정의의 결과 타입에 one of 밖의 쉼표가 있으면 읽을 때의 오류 define-form 이다
  227  (남은 질문 49) 기능의 observes emitted: 에만 적은 사건의 이름이 어휘의 열거 값과 같으면 읽을 때의 오류다
  228  (남은 질문 51) 어휘의 사건 이름 yes, no 는 vocab-head 의 event-name 오류다
  224  (남은 질문 31) lifecycle 표의 in 칸의 모르는 상태는 읽을 때의 오류 unknown-state 다(next 칸과 맞춤)
  225  (남은 질문 35) 표의 겹친 행 번호는 읽을 때의 오류 duplicate-row-id 다(예전에는 lint 의 주의)
  226  (남은 질문 38) 가정과 타이머의 if broken 의 emit 이 어휘에 선언된 사건이면 행의 emits 처럼 엔티티 인자를 본다
       (엔티티 인자 가운데 표의 대상을 가리키는 것이 없으면 row-emit 의 오류)
  222  (남은 질문 21) 기능이 받는 사건의 엔티티 인자가 표의 대상을 가리키는 것 하나가 아니면 읽을 때의 오류 event-value 다
  223  (남은 질문 29) 예시의 expect 에서 대상의 인스턴스의 없는 필드(c1.zzz)와 열거 값의 .필드(Active.value)는 example-expect 다
시험 자료는 tests/fixtures/c37-switch/ 의 Counter 다(test_c37_switch.Files. reactions 표는 tests/fixtures/c37/ 의 Count).
출력째로 지키는 것은 적합성 사례 c37-answers-define-comma, c37-answers-event-yes, c37-answers-emitted-enum,
c37-answers-in-unknown, c37-answers-row-ids, c37-answers-broken-emit, c37-answers-received-entity,
c37-answers-expect-fields 이다.
"""
import unittest

from tests.test_c37_switch import Files, codes, errors_of, syntax

Collect = syntax.Collect

EVENTS = "event Increment(counter)\n"


def with_define(test, result, body="1"):
    """Counter 어휘에 결과 타입이 result 인 매개변수 없는 정의 half 를 더한 사본."""
    return Files(test).edit("vocab", EVENTS, EVENTS + f"\ndefine half : {result}\n  is {body}\n")


def emitted_only(test, name, extra=""):
    """어휘의 사건 Incremented 를 지우고, 기능의 observes emitted: 와 1행의 emits 에만 name 을 적은 사본(결정 190)."""
    f = (Files(test).edit("vocab", "event Incremented(counter)\n", "")
         .edit("feature", "  emitted  : Incremented,", f"  emitted  : {name},")
         .edit("feature", "| Incremented()      |", "| " + f"{name}()".ljust(18) + " |"))
    if extra:
        f.edit("vocab", "entity Counter\n", extra + "entity Counter\n")
    return f


class ResultTypeComma(unittest.TestCase):
    """결정 221(남은 질문 4): 정의의 결과 타입의 첫 쉼표 뒤(': Number, between 9 and 1 inclusive')를 예전에는 말없이
    버렸다. 결과 타입에는 타입 이름(또는 one of …, yes or no)만 적고 한계는 type 선언에 적는다."""

    def test_a_comma_after_the_type_name_is_an_error(self):
        errs = with_define(self, "Number, between 9 and 1 inclusive").errors()
        self.assertEqual(codes(errs), ["define-form"])
        self.assertIn("define 줄을 해석하지 못했습니다. 결과 타입에 one of 밖의 쉼표가 있습니다", errs[0][1])
        self.assertIn("한계는 type 선언에 적습니다(결정 221): define half : Number, between 9 and 1 inclusive",
                      errs[0][1])

    def test_any_result_type_with_a_comma_outside_one_of(self):
        """yes or no 와 list of 뒤의 쉼표도 같다. 쉼표 앞뒤의 빈칸은 가리지 않는다. list of 의 본보기는 본문이 수라 그 정의의
        define-result 도 난다(쉼표 앞의 'list of Counter' 와 본문을 견줌)."""
        for result, body, want in (("yes or no, at least 1", "Active equals Active", ["define-form"]),
                                   ("Number ,at most 5", "1", ["define-form"]), ("Number,", "1", ["define-form"]),
                                   ("list of Counter, at least 1 item", "1", ["define-form", "define-result"])):
            with self.subTest(result=result):
                self.assertEqual(codes(with_define(self, result, body).errors()), want)

    def test_one_of_commas_are_values(self):
        """one of 의 쉼표는 값을 가른다(one 과 of 사이의 빈칸 수는 가리지 않는다)."""
        for result in ("one of Active, Active2", "one  of Active, Active2"):
            with self.subTest(result=result):
                with_define(self, result, "Active").edit("vocab", "state : one of Active", "state : one of Active, Active2").load()

    def test_names_without_a_comma_still_load(self):
        with_define(self, "Number").load()
        with_define(self, "yes or no", "Active equals Active").load()

    def test_the_define_is_still_read(self):
        """정의는 결과 타입의 쉼표 앞으로 읽어 등록해 두고 이 오류만 낸다. 그 정의를 부르는 곳이 '어휘에 없는 정의'를,
        쉼표 뒤까지 읽은 결과 타입이 define-result 를 덧붙이지 않는다."""
        f = with_define(self, "Number, at most 5").edit("feature", "I1  for every counter in counters: counter.value at most 9",
                                                        "I1  for every counter in counters: counter.value at most half")
        self.assertEqual(codes(f.errors()), ["define-form"])
        vocab = syntax.parse_vocab(f.put("counter.goethe", f.texts["vocab"]), Collect())
        self.assertEqual(vocab.defines["half"]["result"], "Number")

    def test_a_define_line_without_a_result_keeps_its_message(self):
        errs = Files(self).edit("vocab", EVENTS, EVENTS + "\ndefine half\n  is 1\n").errors()
        self.assertEqual(errs, [("define-form", "define 줄을 해석하지 못했습니다: define half")])

    def test_the_result(self):
        res = with_define(self, "Number, between 9 and 1 inclusive").run("check", "{feature}", "--world", "{world}", "--json")
        self.assertEqual(res["exit"], 2)
        [d] = res["errors"]
        self.assertEqual((d["code"], d["location"]["role"], d["params"]["text"]),
                         ("define-form", "vocabulary", "define half : Number, between 9 and 1 inclusive"))


class EmittedOnlyEnumNames(unittest.TestCase):
    """결정 227(남은 질문 49): 어휘에 선언하지 않고 기능의 observes emitted: 에만 적은 내보내는 사건(결정 190)도 이름이 그
    기능이 쓰는 어휘의 열거 값(상태의 이름 포함)과 같으면 읽을 때의 오류다(결정 215 와 같은 까닭). 예전에는 받아 출력이
    "c1: Active → Active, value 0 → 1, emits Active(c1)"처럼 읽혔다. 기능 쪽 오류라 코드는 row-emit 의 조각이다."""

    def test_a_state_name_is_an_error(self):
        errs = emitted_only(self, "Active").errors()
        self.assertEqual(codes(errs), ["row-emit"])
        self.assertEqual(errs[0][1], "observes: 내보내는 사건 Active: 이름이 어휘 Counter 의 열거 값 Active 와(과) "
                                     "같습니다. 사건의 이름과 상태·열거 값의 이름은 출력과 글에서 어느 쪽인지 갈리지 "
                                     "않으므로 다른 이름을 씁니다(결정 215, 227)")

    def test_a_value_of_an_enum_type_is_an_error(self):
        errs = emitted_only(self, "Stopped", "type Mode is one of Running, Stopped\n\n").errors()
        self.assertEqual(codes(errs), ["row-emit"])
        self.assertIn("열거 값 Stopped", errs[0][1])

    def test_the_result(self):
        res = emitted_only(self, "Active").run("check", "{feature}", "--world", "{world}", "--json")
        self.assertEqual(res["exit"], 2)
        [d] = res["errors"]
        self.assertEqual((d["code"], d["location"]["role"], d["location"]["section"], d["location"]["line"]),
                         ("row-emit", "feature", "observes", 9))

    def test_other_names_still_pass(self):
        """열거 값과 글자가 다른 이름(대소문자만 다른 것 포함)은 그대로 받는다."""
        for name in ("Activated", "ACTIVE"):
            with self.subTest(name=name):
                res = emitted_only(self, name).run("check", "{feature}", "--world", "{world}", "--json")
                self.assertEqual(res["exit"], 0, errors_of(res))

    def test_yes_and_no_are_errors_too(self):
        """emitted: 에만 적은 yes, no 는 이 답이 새로 낳은 선택이라 처음에는 보지 않았다. 소유자가 PR #180 의 남은 질문 69 에
        답해(결정 234) 같은 자리, 같은 코드의 오류다(자세한 시험은 test_c37_answers4.EmittedOnlyYesNo)."""
        res = emitted_only(self, "yes").run("check", "{feature}", "--world", "{world}", "--json")
        self.assertEqual((res["exit"], [e["code"] for e in res["errors"]]), (2, ["row-emit"]))

    def test_a_declared_event_gives_only_the_vocabulary_error(self):
        """어휘에 선언한 사건은 결정 215 의 vocab-head 한 줄이다. 기능 쪽 오류를 덧붙이지 않는다."""
        f = (Files(self).edit("vocab", "event Incremented(counter)", "event Active(counter)")
             .edit("feature", "  emitted  : Incremented,", "  emitted  : Active,")
             .edit("feature", "| Incremented()      |", "| Active()           |"))
        self.assertEqual(codes(f.errors()), ["vocab-head"])


class EventNamedYesNo(unittest.TestCase):
    """결정 228(남은 질문 51): 어휘의 사건 이름 yes, no 는 결정 215 와 같은 자리에서 vocab-head 의 event-name 오류다(결정 212
    와 같은 까닭). 예전에는 받아 출력이 "emits yes(c1)"였다. 엔티티의 소문자 이름과 필드 이름은 그대로다(결정 215의 4)."""

    def renamed(self, name):
        return (Files(self).edit("vocab", "event Incremented(counter)", f"event {name}(counter)")
                .edit("feature", "  emitted  : Incremented,", f"  emitted  : {name},")
                .edit("feature", "| Incremented()      |", "| " + f"{name}()".ljust(18) + " |"))

    def test_yes_and_no_are_errors(self):
        for name in ("yes", "no"):
            with self.subTest(name=name):
                errs = self.renamed(name).errors()
                self.assertEqual(codes(errs), ["vocab-head"])
                self.assertIn(f"사건 {name} 의 이름이 예·아니오 값 {name} 와(과) 같습니다", errs[0][1])

    def test_the_result(self):
        res = self.renamed("yes").run("check", "{feature}", "--world", "{world}", "--json")
        self.assertEqual(res["exit"], 2)
        [d] = res["errors"]
        self.assertEqual((d["code"], d["location"]["role"], d["params"]["text"]),
                         ("vocab-head", "vocabulary", "event yes(counter)"))

    def test_lower_case_names_still_pass(self):
        """엔티티의 소문자 이름, 필드 이름, 대문자로 쓴 Yes 는 그대로 받는다(결정 215의 4가 넘긴 것)."""
        for name in ("counter", "value", "Yes"):
            with self.subTest(name=name):
                res = self.renamed(name).run("check", "{feature}", "--world", "{world}", "--json")
                self.assertEqual(res["exit"], 0, errors_of(res))


# ───────────── 결정 224~226(남은 질문 31, 35, 38): 표의 in 칸과 행 번호, if broken 의 emit ─────────────

ROW1 = "| 1 | Active | Increment"
END_ROW = "  requires checked\n\nalways"      # 표의 끝(requires 줄) 앞에 행을 더할 자리


def with_row(test, row):
    """Counter 의 lifecycle 표 끝에 행 하나를 더한 사본."""
    return Files(test).edit("feature", END_ROW, f"  {row}\n{END_ROW}")


def tally(test):
    """reactions 표의 본보기(tests/fixtures/c37/ 의 Count, Tally)의 사본."""
    return Files(test, vocab="../c37/tally.goethe", feature="../c37/tally_table.goethe",
                 world="../c37/tally.world")


class InCellStates(unittest.TestCase):
    """결정 224(남은 질문 31): 새 꼴의 lifecycle 표의 in 칸에 대상의 상태 필드의 값이 아닌 이름을 적으면 읽을 때의 오류
    unknown-state(종료 코드 2)다. 결정 214 가 읽을 때의 오류로 올린 next 칸(next-unknown-state)과 맞춘다. 예전에는 닫힘
    검사의 오류(종료 코드 1)였다. 처리 행(7칸)과 끝 행(4칸: ignored, impossible since, handled by)을 모두 본다. 코드는
    예전 그대로 unknown-state 이고 글은 next-unknown-state 처럼 상태의 목록을 알린다."""

    TAIL = " 은(는) 어휘에 없는 상태입니다. in 칸에는 Counter.state 의 상태(Active) 가운데 하나를 씁니다"

    def test_a_typo_in_a_transition_row(self):
        errs = Files(self).edit("feature", ROW1, "| 1 | Actve  | Increment").errors()
        self.assertEqual(errs, [("unknown-state", "lifecycle #1: in 칸의 Actve" + self.TAIL)])

    def test_end_rows_and_every_state_of_a_row(self):
        """끝 행의 in 칸도 같다. in 칸에 상태를 여럿 적으면 모르는 상태마다 오류 하나다."""
        errs = with_row(self, "| 5 | Idle, Active, Off | Increment | ignored |").errors()
        self.assertEqual(errs, [("unknown-state", "lifecycle #5: in 칸의 Idle" + self.TAIL),
                                ("unknown-state", "lifecycle #5: in 칸의 Off" + self.TAIL)])

    def test_the_result(self):
        res = Files(self).edit("feature", ROW1, "| 1 | Actve  | Increment").run(
            "check", "{feature}", "--world", "{world}", "--json")
        self.assertEqual(res["exit"], 2)
        got = [(e["code"], e["kind"], e["location"]["section"], str(e["location"]["row"]), e["location"]["line"],
                e["params"]["state"]) for e in res["errors"]]
        self.assertEqual(got, [("unknown-state", "syntax", "lifecycle", "1", 14, "Actve")])
        self.assertEqual(res["warnings"], [])

    def test_known_states_still_load(self):
        Files(self).load()
        with_row(self, "| 5 | Active | Increment | ignored |").load()     # 겹침은 닫힘 검사가 본다(읽을 때가 아님)

    def test_reactions_tables_have_no_in_cell(self):
        """reactions 표의 행에는 in 칸이 없다(펼친 꼴의 in 은 상태 없음 하나)."""
        tally(self).load()

    def test_the_closure_check_stays(self):
        """닫힘 검사의 unknown-state 는 옛 자리에 그대로 둔다(되돌리는 법). 새 꼴의 입력은 읽을 때 막히므로 펼친 꼴을 고쳐
        본다."""
        from goethe_lang.closure import closure
        vocab, feat, _ = Files(self).load()
        feat.rows[0]["in"] = ["Actve"]
        got = [(p["code"], p["message"]) for p in closure(feat, vocab) if p["code"] == "unknown-state"]
        self.assertEqual(got, [("unknown-state", "lifecycle #1: in 칸의 Actve" + self.TAIL)])


class RowIds(unittest.TestCase):
    """결정 225(남은 질문 35): 새 꼴의 표(lifecycle, reactions)에서 같은 행 번호를 두 행에 쓰면 읽을 때의 오류
    duplicate-row-id(종료 코드 2)다. 행 번호는 진단과 근거가 가리키는 자리다. 결정 210 의 2(같은 문장 번호는
    duplicate-statement-id 의 오류)와 같은 꼴이다. 예전에는 lint 의 주의였다. 보는 행은 lint 가 보던 대로 표의 모든
    행(끝 행 포함)이고, 겹친 둘째 행부터 행마다 오류 하나다."""

    def test_two_rows(self):
        errs = Files(self).edit("feature", "| 2 | Active | Increment", "| 1 | Active | Increment").errors()
        self.assertEqual(errs, [("duplicate-row-id", "lifecycle 의 행 번호 #1 이(가) 여러 행에 쓰였습니다. 행 번호는 "
                                                     "표 안에서 한 번만 씁니다")])

    def test_three_rows_and_end_rows(self):
        f = (Files(self).edit("feature", "| 2 | Active | Increment", "| 1 | Active | Increment")
             .edit("feature", "| 3 | Active | Decrement", "| 1 | Active | Decrement"))
        self.assertEqual(codes(f.errors()), ["duplicate-row-id", "duplicate-row-id"])
        errs = with_row(self, "| 4 | Active | Increment | ignored |").errors()
        self.assertEqual(codes(errs), ["duplicate-row-id"])

    def test_reactions_tables(self):
        errs = tally(self).edit("feature", "| 2 | Add", "| 1 | Add").errors()
        self.assertEqual(errs, [("duplicate-row-id", "reactions 의 행 번호 #1 이(가) 여러 행에 쓰였습니다. 행 번호는 "
                                                     "표 안에서 한 번만 씁니다")])

    def test_the_result(self):
        res = Files(self).edit("feature", "| 2 | Active | Increment", "| 1 | Active | Increment").run(
            "check", "{feature}", "--world", "{world}", "--json")
        self.assertEqual(res["exit"], 2)
        got = [(e["code"], e["severity"], e["kind"], e["location"]["section"], str(e["location"]["row"]),
                e["location"]["line"]) for e in res["errors"]]
        self.assertEqual(got, [("duplicate-row-id", "error", "syntax", "lifecycle", "1", 15)])
        self.assertEqual(res["warnings"], [])

    def test_different_ids_still_load(self):
        Files(self).load()
        tally(self).load()


def alarm(test, broken="drop, emit Alert", event="event Alert(alarm)", opaque=False):
    """Counter 어휘에 엔티티 Alarm 과 사건 event 를 더하고, 기능의 가정 A1 의 if broken 을 broken 으로 둔 사본. Alert 는
    emitted: 에도 적는다."""
    text = "opaque: the counter shop pays on time" if opaque else "Increment: only after Decrement, at most 1 in total"
    return (Files(test).edit("vocab", "entity Counter\n", "entity Alarm\n  level : Number\n\nentity Counter\n")
            .edit("vocab", EVENTS, EVENTS + event + "\n")
            .edit("feature", "assumes\n  none", f"assumes\n  A1  {text}\n      if broken: {broken}\n"
                                                "      requires monitored")
            .edit("feature", "  emitted  : Incremented,", "  emitted  : Alert, Incremented,"))


class BrokenEmits(unittest.TestCase):
    """결정 226(남은 질문 38): 새 꼴의 가정과 타이머의 if broken 의 emit <사건> 도 행의 emits 처럼 어휘의 사건 선언과
    견준다. 어휘에 선언된 사건이 엔티티 인자를 받는데 그 가운데 표의 대상(Counter)을 가리키는 것이 없으면 읽을 때의 오류
    row-emit 이다(행의 emits 라면 결정 113 의 entity). if broken 의 emit 에는 인자를 적을 수 없으므로 조각(broken-entity)과
    글이 다르다. 예전에는 받아 탐색이 Alert(c1)을 냈다. 어휘에 선언하지 않은 사건(결정 190)은 지금 그대로 받는다."""

    MESSAGE = ("A1 if broken: 내보내는 사건 Alert: 엔티티 인자 alarm 은(는) 표의 대상 Counter 이(가) 아니라 Alarm 을(를) "
               "가리킵니다. if broken 의 emit 은 인자를 적지 않고 표의 대상의 인스턴스로 내보내므로, 대상을 가리키는 엔티티 "
               "인자가 있는 사건을 씁니다(결정 113, 226)")

    def test_an_assumption(self):
        self.assertEqual(alarm(self).errors(), [("row-emit", self.MESSAGE)])

    def test_a_timer(self):
        f = (alarm(self, broken="drop")
             .edit("feature", "  state    : Counter.state", "  timer T1 : Decrement: only after Increment, at most 1 "
                                                              "in total; if broken: drop, emit Alert\n"
                                                              "  state    : Counter.state"))
        self.assertEqual(f.errors(), [("row-emit", self.MESSAGE.replace("A1 if broken", "T1 if broken"))])

    def test_the_result(self):
        res = alarm(self).run("check", "{feature}", "--world", "{world}", "--json")
        self.assertEqual(res["exit"], 2)
        [d] = res["errors"]
        self.assertEqual((d["code"], d["kind"], d["location"]["role"], d["location"]["section"],
                          d["location"]["statement"], d["location"]["line"]),
                         ("row-emit", "syntax", "feature", "assumes", "A1", 6))
        self.assertEqual((d["params"]["place"], d["params"]["event"]), ("A1 if broken", "Alert"))

    def test_rows_give_the_same_judgment(self):
        """행의 emits 에 인자 없이 적은 Alert() 는 예전부터 결정 113 의 entity 오류다."""
        f = alarm(self, broken="drop").edit("feature", "| Incremented()      |", "| Alert()            |")
        self.assertEqual(codes(f.errors()), ["row-emit"])

    def test_every_entity_argument_is_named(self):
        """엔티티 인자가 여럿이고 그 가운데 대상이 없으면 모두 적는다. 한 문장의 같은 사건은 한 번만 알린다."""
        f = (alarm(self, broken="drop, emit Alert, emit Alert", event="event Alert(alarm, box)")
             .edit("vocab", "entity Counter\n", "entity Box\n  label : Number\n\nentity Counter\n"))
        self.assertEqual(f.errors(), [("row-emit", self.MESSAGE.replace("alarm 은(는)", "alarm, box 은(는)")
                                                   .replace("Alarm 을(를)", "Alarm, Box 을(를)"))])

    def test_events_of_the_subject_and_undeclared_events_still_load(self):
        for broken, event in (("drop, emit Alert", "event Alert(counter)"), ("drop, emit Alarmed", "event Alert(counter)"),
                              ("drop", "event Alert(alarm)")):
            with self.subTest(broken=broken, event=event):
                f = alarm(self, broken, event)
                if "Alarmed" in broken:
                    f.edit("feature", "  emitted  : Alert,", "  emitted  : Alarmed, Alert,")
                f.load()

    def test_the_narrowest_form_for_the_new_choices(self):
        """이 답이 새로 낳은 선택은 가장 좁은 꼴로 두었다(PR #180 의 남은 질문). 지금 그대로 받는 것: 대상과 다른 엔티티를
        함께 받는 사건(대상만 정한 출력. test_c37_switch.Logs 의 Alert(counter, box, level)), 대상을 가리키되 값을 싣는
        사건(행의 emits 라면 missing), 탐색이 내보내지 않는 opaque 가정의 if broken. 엔티티 인자가 없는 사건은 소유자가 남은
        질문 68 에 답해(결정 233) row-emit 의 오류다(자세한 시험은 test_c37_answers4.BrokenEmitsWithoutEntities)."""
        for kw in ({"event": "event Alert(counter, alarm)"}, {"event": "event Alert(counter, level: Number)"},
                   {"opaque": True, "broken": "emit Alert"}):     # opaque 의 drop 은 오류다(결정 363, C-66)
            with self.subTest(**kw):
                alarm(self, **kw).load()
        for event in ("event Alert()", "event Alert(level: Number)"):
            with self.subTest(event=event):
                self.assertEqual(codes(alarm(self, event=event).errors()), ["row-emit"])


# ───────────── 결정 222, 223(남은 질문 21, 29): 받는 사건의 엔티티 인자, expect 의 .필드 ─────────────

BOX = "entity Box\n  size : Number\n\n"
RECEIVED = "  received : Increment, Decrement"


def receiving(test, event):
    """Counter 어휘에 엔티티 Box 와 사건 event 를 더하고 기능의 observes received 에 그 사건을 더한 사본."""
    name = event.split()[1].split("(")[0]
    return (Files(test).edit("vocab", "entity Counter\n", BOX + "entity Counter\n")
            .edit("vocab", EVENTS, EVENTS + event + "\n")
            .edit("feature", RECEIVED, f"{RECEIVED}, {name}"))


class ReceivedEntityArgs(unittest.TestCase):
    """결정 222(남은 질문 21): 새 꼴의 기능이 observes 의 received 에 적은 사건은 어휘의 선언에서 엔티티 인자가 표의
    대상을 가리키는 것 하나뿐이어야 한다. 아니면(다른 엔티티를 가리키는 인자가 있거나 엔티티 인자가 없으면) 읽을 때의
    오류 event-value 다(종료 코드 2). 남은 질문 15 를 (가)로 두어 monitor 가 그런 사건을 기록 형식 2판의 로그에서 받지
    않으므로(log-syntax 의 in-params) 같은 조건을 check 가 먼저 본다. 예전에는 check 가 받고 탐색은 그 사건을 대상의
    인스턴스로 넣었다. 자리는 어휘의 그 사건의 줄이고(받는 사건의 effect: 와 같은 자리) 값은 보지 않는다."""

    RULE = "기능 CountUpDown 이(가) 받는 사건의 엔티티 인자는 표의 대상 Counter 을(를) 가리키는 counter 하나입니다"
    OTHER = "사건 Pack 의 인자 box: Box 을(를) 가리킵니다. " + RULE + (". 다른 엔티티의 사건은 그 엔티티를 표의 대상으로 "
                                                                    "하는 기능이 받습니다(결정 222)")
    NONE = "사건 Tick 의 인자 counter: 없습니다. " + RULE + "(결정 222)"

    def test_an_event_of_another_entity(self):
        self.assertEqual(receiving(self, "event Pack(box)").errors(), [("event-value", self.OTHER)])

    def test_the_subject_with_another_entity(self):
        """대상을 가리키는 인자가 있어도 다른 엔티티를 가리키는 인자가 함께 있으면 오류다. 글은 대상이 아닌 인자만 적는다."""
        for event in ("event Pack(counter, box)", "event Pack(box, counter)", "event Pack(box, counter, flag: yes or no)"):
            with self.subTest(event=event):
                self.assertEqual(receiving(self, event).errors(), [("event-value", self.OTHER)])

    def test_no_entity_argument(self):
        for event in ("event Tick()", "event Tick(flag: yes or no)"):
            with self.subTest(event=event):
                self.assertEqual(receiving(self, event).errors(), [("event-value", self.NONE)])

    def test_a_broken_declaration_gives_only_its_own_error(self):
        """엔티티의 이름이 아닌 인자(zzz)나 두 번 적은 인자, 엔티티를 값 꼴로 적은 인자(c: Counter)는 그 선언의
        event-value 하나만 낸다. 이 오류를 덧붙이지 않는다. 선언이 인자를 거절한 사건은 그 선언을 고친 뒤에 본다(독립 검토의
        발견. 값 꼴로 적은 엔티티는 엔티티 인자에 들지 않아 '없습니다'가 덧붙었다)."""
        for event, piece in (("event Pack(zzz)", "엔티티의 이름이 아닙니다"),
                             ("event Pack(counter, zzz)", "엔티티의 이름이 아닙니다"),
                             ("event Pack(counter, counter)", "두 번 있습니다"),
                             ("event Pack(box, box)", "두 번 있습니다"),
                             ("event Pack(c: Counter)", "은(는) 엔티티입니다"),
                             ("event Pack(box: Box)", "은(는) 엔티티입니다")):
            with self.subTest(event=event):
                errs = receiving(self, event).errors()
                self.assertEqual(codes(errs), ["event-value"])
                self.assertIn(piece, errs[0][1])

    def test_the_result(self):
        res = receiving(self, "event Pack(box)").run("check", "{feature}", "--world", "{world}", "--json")
        self.assertEqual(res["exit"], 2)
        [d] = res["errors"]
        self.assertEqual((d["code"], d["kind"], d["location"]["role"], d["location"]["file"].endswith("counter.goethe"),
                          d["location"]["line"]), ("event-value", "syntax", "vocabulary", True, 14))
        self.assertEqual((d["params"]["event"], d["params"]["name"], d["params"]["subject"]), ("Pack", "box", "Counter"))
        self.assertEqual(res["warnings"], [])

    def test_events_of_the_subject_still_load(self):
        for event in ("event Pack(counter)", "event Pack(counter, flag: yes or no)"):
            with self.subTest(event=event):
                receiving(self, event).load()

    def test_events_this_feature_does_not_receive_are_not_looked_at(self):
        """어휘의 사건은 그 사건을 받는 기능에서만 본다(한 어휘를 대상이 다른 기능들이 함께 쓴다)."""
        (Files(self).edit("vocab", "entity Counter\n", BOX + "entity Counter\n")
         .edit("vocab", EVENTS, EVENTS + "event Pack(box)\nevent Tick()\n").load())

    def test_reactions_tables(self):
        f = (tally(self).edit("vocab", "entity Tally\n", BOX.replace("Number", "Count") + "entity Tally\n")
             .edit("vocab", "event Peek(tally)\n", "event Peek(tally)\nevent Pack(box)\n")
             .edit("feature", "  received : Add, Clear, Peek", "  received : Add, Clear, Peek, Pack"))
        self.assertEqual(f.errors(), [("event-value", self.OTHER.replace("CountUpDown", "Count")
                                       .replace("Counter 을(를) 가리키는 counter", "Tally 을(를) 가리키는 tally"))])

    def test_the_monitor_stops_at_the_check(self):
        """monitor 도 진술을 읽을 때 멈춘다. 기록 형식 2판의 in-params 에는 새 꼴의 입력으로는 닿지 않는다(코드는 둔다)."""
        f = receiving(self, "event Pack(box)")
        f.put("pack.jsonl", '{"v": 2, "seq": 1, "t": 0, "dir": "in", "event": "Pack", "args": {"box": "b1"}}\n')
        res = f.run("monitor", "{feature}", "{dir}/pack.jsonl", "--world", "{world}", "--json")
        self.assertEqual((res["exit"], [e["code"] for e in res["errors"]]), (2, ["event-value"]))


EXPECT_FILES = {"vocab": "expect/counter.goethe", "feature": "expect/count_expect.goethe", "world": "expect/counter.world"}
# expect/count_expect.goethe 의 예시 가운데 E1(c1.value)과 E4(for some box in boxs)만 남긴다(test_c37_switch.ExpectNames)
E2E3 = ("  E2  trace: Increment(c1)\n      expect: b1.size equals 3\n"
        "  E3  trace: Increment(c1)\n      expect: (count of Incremented(c9)) equals 0\n")
E1 = "expect: c1.value equals 1"


def expecting(test, expect):
    """expect/ 의 사본에서 E1 의 expect 를 expect 로 바꾼 것."""
    return Files(test, **EXPECT_FILES).edit("feature", E2E3, "").edit("feature", E1, "expect: " + expect)


class ExpectFields(unittest.TestCase):
    """결정 223(남은 질문 29): 새 꼴의 예시의 expect 에서 표의 대상의 인스턴스에 그 엔티티에 없는 필드를 붙이거나(c1.zzz),
    열거 값에 .필드를 붙이면(Active.value) 읽을 때의 오류 example-expect 다(종료 코드 2. 결정 213 을 넓힘). 예전에는 평가되면
    그 예시의 충돌(example-conflict, 종료 코드 1)이었고, 평가되지 않는 자리(whenever 의 앞쪽이 거짓일 때의 뒤쪽)면 말없이
    지나갔다. 자리와 상관없이 읽을 때 본다."""

    NO_FIELD = ("E1: expect 의 c1.zzz 을(를) 읽지 못했습니다. Counter 에는 필드 zzz 이(가) 없습니다. 표의 대상의 "
                "인스턴스에는 Counter 의 필드(state, value)를 붙입니다(결정 223)")
    ENUM = ("E1: expect 의 Active.value 을(를) 읽지 못했습니다. Active 은(는) 열거 값이라 .필드를 붙이지 못합니다. .필드는 "
            "범위 파일의 인스턴스 이름에 붙입니다(결정 223)")

    def test_a_missing_field_of_a_subject_instance(self):
        self.assertEqual(expecting(self, "c1.zzz equals 1").errors(), [("example-expect", self.NO_FIELD)])

    def test_a_field_of_an_enum_value(self):
        self.assertEqual(expecting(self, "Active.value equals 1").errors(), [("example-expect", self.ENUM)])

    def test_the_place_does_not_matter(self):
        """평가되지 않는 자리도 읽을 때 본다. 예전에는 whenever 의 둘이 말없이 지나갔다. 필드 뒤의 필드도 안쪽을 먼저 본다."""
        for expect, want in (("whenever c1.value equals 5: c1.zzz equals 1", self.NO_FIELD),
                             ("whenever c1.value equals 5: Active.value equals 1", self.ENUM),
                             ("not (c1.zzz equals 1)", self.NO_FIELD),
                             ("c1.zzz.size equals 1", self.NO_FIELD),
                             ("Active.value.size equals 1", self.ENUM)):
            with self.subTest(expect=expect):
                self.assertEqual(expecting(self, expect).errors(), [("example-expect", want)])

    def test_the_result(self):
        res = expecting(self, "whenever c1.value equals 5: c1.zzz equals 1").run(
            "check", "{feature}", "--world", "{world}", "--json")
        self.assertEqual(res["exit"], 2)
        [d] = res["errors"]
        self.assertEqual((d["code"], d["kind"], d["location"]["section"], d["location"]["statement"],
                          d["location"]["line"], d["params"]["name"]),
                         ("example-expect", "syntax", "examples", "E1", 35, "c1.zzz"))

    def test_fields_of_the_subject_still_load(self):
        for expect in ("c1.value equals 1", "c1.state equals Active", "whenever c1.value equals 5: c1.state equals Active"):
            with self.subTest(expect=expect):
                expecting(self, expect).load()

    def test_reactions_tables(self):
        f = tally(self).edit("feature", "outside\n  none", "outside\n  none\n\nexamples\n  E1  trace: Clear(t1)\n"
                                                         "      expect: t1.zzz equals 0")
        self.assertEqual(f.errors(), [("example-expect", "E1: expect 의 t1.zzz 을(를) 읽지 못했습니다. Tally 에는 필드 zzz "
                                                         "이(가) 없습니다. 표의 대상의 인스턴스에는 Tally 의 필드(total)를 "
                                                         "붙입니다(결정 223)")])

    def test_the_narrowest_form_for_the_new_choices(self):
        """이 답이 새로 낳은 선택은 가장 좁은 꼴로 두었다(PR #180 의 남은 질문). 지금 그대로 받는 것: 탐색이 인스턴스의
        이름으로 읽는 c1.id. yes, no 에 붙인 .필드와 for some 으로 묶인 변수의 없는 필드는 소유자가 남은 질문 65 에 답해
        (결정 232) example-expect 의 오류다(자세한 시험은 test_c37_answers4.ExpectYesNoAndBoundFields. for every, sum of 로
        묶인 변수와 목록의 항목에 붙인 id 는 결정 237, 238 이다. test_c37_answers5)."""
        expecting(self, "c1.id equals c1").load()
        for expect in ("yes.value equals 1", "whenever c1.value equals 5: no.zzz equals 1",
                       "for some counter in counters: counter.zzz equals 1"):
            with self.subTest(expect=expect):
                self.assertEqual(codes(expecting(self, expect).errors()), ["example-expect"])


if __name__ == "__main__":
    unittest.main()
