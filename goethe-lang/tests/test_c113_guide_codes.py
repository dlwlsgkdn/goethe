# -*- coding: utf-8 -*-
"""C-113 의 시험(평가 반복 60바퀴의 60-1): 안내서가 적은 진단 코드가 검사기가 내는 코드다.

guide-ai.md 가 "이 글은 이 코드"라고 적은 것마다 그 글의 가장 작은 진술을 돌린다. 코드는 시험에 다시 적지 않고 안내서의 글에서 읽는다(CLAIMS 의 글의
{} 자리). 그래서 검사기의 코드가 바뀌거나 안내서의 코드를 잘못 적으면 떨어진다. 안내서에 코드를 새로 적고 여기에 그 진술을 더하지 않아도
떨어진다(CoverTest). 8절의 표는 tools/diagnostics_table.py --check 가 등록부와 견주므로 여기서 보지 않는다.

C-113 전에는 5절이 다른 엔티티의 필드를 바꾸는 does 의 코드를 row-form 이라고 적었다. C-112 가 그 코드를 row-update 로 바꾸었다.

  cd goethe-lang
  python3 -m unittest tests.test_c113_guide_codes
"""
import json
import os
import re
import shutil
import tempfile
import unittest
from unittest import mock

from tests import conformance
from tests.test_c42_review_fixes import read       # 이 줄이 prototype/ 을 찾는 길에 넣는다
from tests.test_c94_review_loop_32 import folder
from goethe_lang import check, cli, impl
from goethe_lang.registry import ENTRIES, FORBIDDEN

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
F, W, S = "fill_tank.goethe", "tanks.goethe", "small.world"
CODE = re.compile(r"`([a-z][a-z-]*)`")
# 등록부에도 있는 낱말이지만 안내서에서는 문법의 낱말이다
WORDS = {"within", "guard", "unapproved"}


TANK = read(os.path.join(ROOT, "tests", "fixtures", "c112", "tank", F))


# ── 가장 작은 진술: fixtures/c112/tank 에서 한 곳만 바꾼 것 ──

def told(res):
    return {d["code"] for d in res["diagnostics"]}


def copy(test, edits, files=()):
    c = folder(test, "tank", "c112")
    for name, old, new in edits:
        c.edit(name, old, new)
    for name, text in dict(files).items():
        c.write(name + ".goethe", text)
    return c


def run(*edits, target=F, **units):
    """tank 의 사본에 edits 를 하고 units(함수와 결정표)를 더해 check 한 코드의 모임."""
    return lambda test: told(copy(test, edits, units).check(target))


def diff(old, new):
    """tank 에 edits 를 한 두 진술의 diff 의 코드의 모임."""
    return lambda test: told(copy(test, old).run("diff", F, copy(test, new).path(F)))


def f(old, new):
    return run((F, old, new))


def v(old, new):
    return run((W, old, new))


def always(text, *more, **units):
    return run((F, "for every tank in tanks in Wait: tank.n at least 1", text), *more, **units)


def tank(text, *more, **units):
    return always("for every tank in tanks: " + text, *more, **units)


def define(text):
    return (W, "event Poured(tank)", f"{text}\n\nevent Poured(tank)")


def does(text, *more, **units):
    return run((F, "tank.n increases by 1 since guard    | Poured()", f"{text} | Poured()"), *more, **units)


def emits(text, *more, **units):
    return run((F, "tank.n increases by 1 since guard    | Poured()", f"nothing | {text}"), *more, **units)


def when(text, *more, **units):
    return run((F, "tank.n less than 9 ", text + " "), *more, **units)


def unit(gives, head="Pick(n: Count) : Count", requires="none", props="none"):
    return f"function {head}     uses Tanks  grammar: 2\nunapproved\n\nrequires\n  {requires}\ngives\n  {gives}\nalways\n  {props}\n"


def table(rows, head="Rate(n: Count, m: Count) : Count", cols="n | m", props="none"):
    lines = "".join(f"  | {i} | {row} |\n" for i, row in enumerate(rows, 1))
    return f"decision {head}     uses Tanks  grammar: 2\nunapproved\n\ntable\n  | # | {cols} | result |\n{lines}always\n  {props}\n"


def fn(text, *edits, **units):
    return run(*edits, target="fn.goethe", fn=text, **units)


def case(name):
    """적합성 사례 하나를 --json 으로 돌린 코드의 모임. 구현이나 로그가 들거나 대상이 tank 와 달라야 하는 것에 쓴다."""
    def go(test):
        where, work = os.path.join(ROOT, "tests", "conformance", name), tempfile.mkdtemp(prefix="goethe-c113-")
        test.addCleanup(shutil.rmtree, work, True)
        conformance.copy_prototype(work)
        test.assertEqual(conformance.place_inputs(where, ROOT, work), [])
        line, = conformance.command_lines(os.path.join(where, "cmd"))
        return told(json.loads(conformance.run_goethe(work, line if "--json" in line else line + " --json")[1]))
    return go


CLAIMS = []


def claim(text, *runs, where="docs/guide-ai.md"):
    """파일 where 의 글 text 의 {} 하나마다 runs 의 하나(돌릴 것 하나나 그 목록)가 짝이다."""
    CLAIMS.append((where, text, [r if isinstance(r, list) else [r] for r in runs]))
HEAD, WORDS_HEAD = "feature FillTank                         uses Tanks  grammar: 2", "vocabulary Tanks                         owner: human  grammar: 2"
A1 = "  A1  Close: only after Pour, at most 1 in total\n      if broken: drop\n      requires monitored\n"
STATE = "  state    : Tank.state, Tank.n"
OUT = "outside\n  none"
ROW6 = "  | 6 | Wait | Close | any                | Done | nothing                              | Closed() |"
ROW3 = "  | 3 | Wait | Pour  | ignored |"
LIFE = "lifecycle Tank.state                     resting: Open, Wait, Done\n"
TITLES = "  | # | in   | on    | when               | next | does                                 | emits    |\n"
I1 = "      requires checked\n\nwithin"


def opaque(more, text="the tank is clean"):
    return f(A1, A1 + f"  A2  opaque: {text}\n{more}")


# 4절: 기능 파일의 형식
claim("이 두 줄은 파일마다 한 번만 적는다(둘째 줄은 `{}`, `{}`)", f("unapproved", "feature Two uses Tanks  grammar: 2\nunapproved"),
      v(WORDS_HEAD, WORDS_HEAD + "\nvocabulary Two owner: human  grammar: 2"))
claim("`approved`의 콜론을 빼지 않는다(`{}`, 결정 371)", [f("unapproved", new) for new in
      ("approved mina, first draft", "", "approved:", "unapproved for now", "unapproved\nunapproved")])
claim("표지가 없는 옛 꼴의 파일은 오류(`{}`)", [f(HEAD, "feature FillTank uses Tanks"), v(WORDS_HEAD, "vocabulary Tanks owner: human")])
claim("다른 글은 오류다(`{}`. `reactions`의 머리는 `{}`)", [f("\nalways\n", "\nalways daily\n"), f(OUT, "outside today\n  none")],
      run((F, "lifecycle Tank.state                     resting: Open, Wait, Done", "reactions Tank daily")))
claim("같은 절은 두 번 적지 않는다(`{}`)", f(OUT, OUT + "\n\noutside\n  none"))
claim("(`none`만 적어도 `{}`)", f("delegated\n", "policy\n  none\n\ndelegated\n"))
claim("머리만 둔 절(`{}`)", f(OUT, "outside"))
claim("거듭 적은 `none`(둘 다 `{}`)", [f(OUT, "outside\n  none\n  none"), f(OUT, "outside\n  O1  who owns the tank\n  none")])
claim("맨 `none`은 오류다(`{}`)", f(STATE, STATE + "\n  none"))
claim("같은 줄을 두 번 적어도 오류다(`{}`)", f(STATE, STATE + "\n" + STATE))
claim("내보내는 `if broken`은 주의만 난다(`{}`, `{}`.", f("emitted  : Poured, Closed", "emitted  : Poured, Closed, Zed"), f("if broken: drop", "if broken: drop, emit Zed"))
claim("`state` 줄을 통째로 빼면 오류(`{}`)", [f(STATE, "  state    : Tank.state"), f(STATE + "\n", "")])
claim("이미 적힌 필드를 빼면 `diff`가 약화(`{}`)로 알린다", diff([(F, STATE, STATE + ", Tank.plain")], []))
claim("내보내는 사건이 없으면 `emitted` 줄을 뺀다(`{}`)", [f("emitted  : Poured, Closed", "emitted  : none"), f("emitted  : Poured, Closed", "emitted  : nothing")])
claim("콜론 뒤를 비우면 읽을 때의 오류다(`{}`, 결정 256, 439)", [f("received : Pour, Close", "received :"), f("emitted  : Poured, Closed", "emitted  :"), f(STATE, "  state    :")])
claim("다른 이름과 섞으면 `{}`, 결정 266)", f(STATE, STATE + ", none"))
claim("같은 번호를 두 번 쓰면 오류다(`{}`)", f(OUT, "outside\n  O1  who owns the tank\n  O1  who cleans it"))
claim("문장 번호의 꼴로 시작하면 오류다(`{}`, 결정 502)",
      [f(OUT, f"outside\n  O1  who owns the tank\n      {line}") for line in ("A3: who cleans it", "d2. who cleans it", "O2", "d2  who cleans it")])
claim("읽지 않는 자리에 적으면 오류(`{}`)", [f(OUT, "outside\n  O1  who owns the tank\n      requires checked"), f(I1, "      requires checked\n      if broken: drop\n\nwithin"),
      f(I1, "      requires checked\n      since A1\n\nwithin"), f("      requires tested", "      requires tested\n      given Other.I1")])
claim("같은 부속 절을 두 번 적어도 오류(`{}`, `{}`)", f(I1, "      given Other.I1\n      given Other.I2\n" + I1),
      [f(I1, "      requires checked\n" + I1), f("if broken: drop", "if broken: drop\n      if broken: drop")])
claim("(비우거나 `0`, `1a`처럼 적으면 `{}`)", [f("| 3 | Wait", f"| {n} | Wait") for n in (" ", "0", "1a")])
claim("표 안에서 겹치지 않는다(`{}`)", f("| 3 | Wait", "| 2 | Wait"))
claim("세로 막대 하나로 열고 하나로 닫는다(`{}`. 여는 막대가 없으면 `{}`. 결정표의 줄도 같고 어기면 `{}`이다", [f(ROW3, line) for line in (ROW3[:-2], ROW3.replace("  |", "  ||", 1), ROW3 + "|")], f(ROW3, ROW3.replace("  | 3", "  3")),
      [fn(table(["any | any | 1"]).replace("  | 1 | any | any | 1 |", line)) for line in ("  1 | any | any | 1 |", "  | 1 | any | any | 1", "  || 1 | any | any | 1 |")])
claim("(6칸 행과 `when` 칸의 `always`는 오류, `{}`)", [f(ROW6, ROW6.replace("| any                ", "")), f(ROW6, ROW6.replace("any   ", "always"))])
claim("`| # | on | when | does | emits |`. 다르면 `{}`)", [f("  | # | in   | on ", "  | # | on   | in "), f("| when               | next", "| if                 | next")])
claim("(없거나 행 뒤에 있으면 `{}`)", [f(TITLES, ""), run((F, TITLES, ""), (F, ROW6 + "\n", ROW6 + "\n" + TITLES))])
claim("`(changes)`를 붙여도 아직 바꾸지 못한다(`{}`. 결정 177)", [does(text, (W, old, old + " (changes)")) for text, old in
      (("tank.shelf becomes tank.shelf", "shelf : Shelf"), ("tank.lines becomes tank.lines", "lines : list of Line"))]
      + [does("tank.tag becomes tank.tag", (W, "  plain : Count", "  plain : Count\n  tag   : Tag (changes)"))])
claim("대상을 다시 적으면 `{}`. 결정 396)", emits("Poured(tank: tank)"))
claim("누구의 사건인지 정해지지 않으므로 `{}` 오류다(결정 492)", case("c106-check-item-subject"))
claim("괄호를 붙이면(`emit Alarm()`) `{}` 오류다(결정 457)", run((F, "if broken: drop", "if broken: drop, emit Alarm()"), (F, "Poured, Closed", "Poured, Closed, Alarm"), define("event Alarm(tank)")))
claim("여기에 적으면 오류다(`{}`, 결정 426)", run((F, "if broken: drop", "if broken: drop, emit Alarm"), (F, "Poured, Closed", "Poured, Closed, Alarm"),
                                     define("event Alarm(tank)\n  effect: shelf of tank.shelf n increases by 1")))
claim("`drop`이나 다른 글은 `{}` 오류다.", [opaque("      if broken: drop\n"), opaque("      if broken: shout\n"), opaque("      drop\n"), opaque("      emit Poured\n")])
claim("같은 줄에 적으면 `{}` 오류이고", [f("in total\n      if broken: drop", "in total if broken: drop"), opaque("", "the tank is clean if broken: call mina")])
claim("한글 이름은 `{}` 오류다", [f("emitted  : Poured, Closed", f"emitted  : Poured, {name}") for name in ("Closed()", "Closed;", "2Closed", "닫힘")])
claim("콜론 앞의 빈 항목은 읽을 때의 오류다(`{}`, 결정 264)", [f("A1  Close:", "A1  Zed:"), f("A1  Close:", "A1  Close, :"), f("only after Pour,", "only after Zed,")])
claim("읽을 때의 주의(`{}`, 결정 276)", f("A1  Close:", "A1  Close, Close:"))
claim("처리할지 정할 수 없어서 오류(`{}`)다", run((F, A1, A1 + "  A2  Close: only after Pour, at most 2 in total\n      if broken: emit Alarm\n      requires monitored\n"),
                                       (F, "Poured, Closed", "Poured, Closed, Alarm"), define("event Alarm(tank)")))
claim("표준형이 아니거나 단수로 쓰면 오류(`{}`)다", [f("within 2 days", f"within {text}") for text in ("172800 seconds", "48 hours", "1 day")])
claim("붙여 쓴 `requireschecked`는 읽을 때의 오류다(`{}`, 결정 371, 387, 451)", [f(I1, f"      {text}\n\nwithin") for text in ("requires checked,", "requires", "requireschecked")])
claim("남기지 않고 알린다(`{}`, 결정 454.", case("c87-json-test-unheld"))
claim("감사에서 미달이다(`{}`, `{}`, 결정 450, 452)", tank("whenever tank.n more than 9: tank.n equals 0"), case("c86-json-monitor-uncompared"))
claim("판정과 `checked`는 그대로다(`{}`, 결정 455)", case("c88-json-check-example"))

# 4절: 함수와 결정표
BIG = "  values Count: 0, 1, 2, 3, 4, 5, 6, 7, 8, 9"
TWO = "when n equals 0: 1\n  when not (n equals 0): 2"
claim("`yes`, `no`처럼 쓰지 못한다(`{}`, 필드에 바로 적은 `one of`이면 `{}`.", run(define("type Kind is one of Big, any")), v("size  : one of Small, Large\n  lit", "size  : one of Small, any\n  lit"))
claim("줄로 열 값을 적어야 한다(없으면 `{}`, `{}`)", fn(unit("n"), (S, BIG, "")),
      fn(table(["equals 0 | any | 1", "is not 0 | equals 0 | 1", "is not 0 | is not 0 | 2"]), (S, BIG, "")))
claim("갈래가 다섯을 넘으면 결정표로 쓰고(`{}`)", [
      fn(unit("when (n equals 0) and (m equals 0): 1\n  when not ((n equals 0) and (m equals 0)): 2", head="Pick(n: Count, m: Count) : Count")),
      fn(unit("\n  ".join(f"when n equals {i}: {i}" for i in range(5)) + "\n  when n at least 5: 5"))])
claim("결정표는 함수의 `when` 갈래로 쓴다(`{}`)", fn(table(["equals 0 | 1", "is not 0 | 2"], head="Rate(n: Count) : Count", cols="n")))
claim("사유가 어긋나면 `{}`, `{}`다", [fn(unit("when n equals 0: refused Empty\n  when not (n equals 0): 2")), fn(unit(TWO, head="Pick(n: Count) : Count, refuses Empty"))],
      fn(table(["equals 0 | any | refused Empty", "is not 0 | equals 0 | 1", "is not 0 | is not 0 | 2"])))
YES = unit("n at least 5", head="Big(n: Count) : yes or no")
claim("(맨 부름 `when Big(n: n)`은 `{}`.", run((F, "tank.n less than 9 ", "Big(n: tank.n) "), (F, "tank.n equals 9    ", "not (Big(n: tank.n)) "), big=YES))
claim("그 자리들에 담지 못한다(`{}`)", does("tank.lit becomes (tank.n at least 5)", (W, "lit   : yes or no", "lit   : yes or no (changes)")))
HALF = unit("n", head="Half(n: Count) : Count", requires="n at least 1", props="I1  result at most 9\n      requires checked")
PICK = unit("n", props="I1  result at most 9\n      requires checked")
SHY = unit("when n equals 0: refused Empty\n  when not (n equals 0): n", head="Shy(n: Count) : Count, refuses Empty")
FLAG = unit("when ok equals yes: 1\n  when ok equals no: 0", head="Flag(ok: yes or no) : Count")
SPLIT = ["equals 0 | any | {}", "is not 0 | equals 0 | 1", "is not 0 | is not 0 | 2"]
claim("예시, 어휘의 정의)에서나 `{}`이다(결정 402, 413.", [run(*edits, pick=PICK) for edits in (
      [(F, "tank.n increases by 1 since guard", "tank.n becomes Pick(n: tank.n) since Pick.I9")],
      [(F, "for every tank in tanks in Wait: tank.n at least 1", "for every tank in tanks: (Pick(n: tank.n) since Pick.I9) at least 0")],
      [(F, "tank.state is one of Wait, Done", "(Pick(n: tank.n) since Pick.I9) at least 0")],
      [(F, OUT, OUT + "\n\nexamples\n  E1  trace: Pour(t1)\n      expect (Pick(n: t1.n) since Pick.I9) at least 0")])])
claim("함수와 결정표에서는 읽을 때의 오류 `{}`, `{}`)", fn(unit("Half(n: n) since Half.I9", head="Out(n: Count) : Count"), half=HALF),
      fn(table([row.format("Half(n: m) since Half.I9") for row in SPLIT]), half=HALF))
claim("읽을 때의 오류 `{}`가 먼저 난다", tank("(Flag(ok: tank.lit) since Pick.I1) at least 0", pick=PICK, flag=FLAG))
claim("넘기는 인자에서 거짓이면 `{}`다", case("c74-json-check-cite-false"))
claim("`values`)도 열어야 한다(아니면 `{}`)", case("c57-json-callee-basis"))
claim("어느 근거를 들었든 오류다(`{}`, 결정 322)", fn(
      unit("Pick(n: n) since Pick.I1", head="Out(n: Count) : Count", requires="Low(n: n) equals yes"), (S, BIG, "  values Count: 0, 1, 2, 3, 4, 6, 7, 8, 9"),
      pick=PICK, low=unit("when n less than 5: yes\n  when n more than 5: yes", head="Low(n: Count) : yes or no")))
claim("부르는 쪽이 근거를 보이고(`{}`.", does("tank.n becomes Half(n: tank.n)", half=HALF))
claim("닿지 않음을 보일 때만 부른다(`{}`)", does("tank.n becomes Shy(n: tank.n)", shy=SHY))
claim("돌아 부르는 것도 같다(`{}`, `{}`)", [fn(unit("Out(n: n)", head="Out(n: Count) : Count")), fn(unit("n", head="Out(n: Count) : Count", props="I1  Out(n: n) at least 0")),
      fn(unit("Back(n: n)", head="Out(n: Count) : Count"), back=unit("Out(n: n)", head="Back(n: Count) : Count"))],
      fn(table([row.format("Rate(n: n, m: m)") for row in SPLIT])))

# 5절: 조건식의 문법
claim("한 어휘에 선언하면 오류다(`{}`, 결정 501)", run(define("entity TANK\n  n : Count")))
claim("(c less than d)`. 없으면 `{}`)", [tank(text) for text in ("tank.n + 1 less than 9", "count of Poured(tank) at least 1", "tank.n less than 9 and tank.plain less than 9")])
claim("50겹까지다(넘으면 `{}`, 결정 384)", tank("(" * 51 + "tank.n at least 0" + ")" * 51))
E1, E2, E3 = "(tank.n at least 0)", "(tank.n equals 1)", "(tank.n equals 2)"
claim("(d equals 0))`. 없으면 `{}`)", [tank(text) for text in (f"{E1} and either {E2} or {E3}", f"not either {E1} or {E2}", f"whenever either {E1} or {E2}: {E3}",
                                                          f"{E1} exactly when either {E2} or {E3}", f"either {E1} or {E2} or {E3}")])
TOP = [(W, "  n    : Count (changes)\n  size", "  n    : Count (changes)\n  top  : Shelf\n  size"), (S, "shelf s1: n 1,", "shelf s1: n 1, top s1,")]
claim("평가에서 `{}`이고, 갱신의 대상(`booking.room.taken becomes yes`)은 `{}`, `expect`의 두 겹은 `{}`다",
      [tank("tank.shelf.top.n at least 0", *TOP), run(define("define on_shelf(tank) : Count\n  is tank.shelf.n"), (F, "for every tank in tanks in Wait: tank.n at least 1", "for every tank in tanks: on_shelf(tank: tank) at least 0"))],
      does("tank.shelf.n becomes 1"), run(*TOP, (F, OUT, OUT + "\n\nexamples\n  E1  trace: Pour(t1)\n      expect t1.shelf.top.n at least 0")))
claim("그 식을 평가하면 `{}`이다)", always("for every tank in tankes: tank.n at least 0"))
claim("없는 이름이면 `{}`)", [always(f"for every tank in tanks in {state}: tank.n at least 0") for state in ("Small", "Zed")])
claim("(`lines egg x 2`는 `{}`)", run((S, "rice x 2", "lines rice x 2")))
claim("읽을 때의 오류다(`{}`). 결과가", [tank(text) for text in ("tank.id equals Small", "tank.id equals 1", "tank.id equals yes", "(tank.id + 1) at least 0", "tank.id at most tank.id", "tank.id")]
      + [tank("for every t in tank.id: t.n at least 0")])
claim("본문에 `.id`만 적으면 `{}`다", run(define("define named(tank) : Count\n  is tank.id")))
EXPECT = [f(OUT, OUT + f"\n\nexamples\n  E1  trace: Pour(t1)\n      expect {text}") for text in
          ("s1.n at least 0", "zz.n at least 0", "t1.zzz at least 0", "Small.value equals 0", "t1.state.zzz equals 0", "t1.shelf.zzz equals 0")]
claim("읽을 때의 오류(`{}`, 종료 코드 2)이고", EXPECT)
claim("선언이 없으면 `{}`)", run((W, "event Close(tank)\n", "")))
claim("가리키는 것 하나뿐이고(아니면 `{}`)", [v("event Close(tank)", new) for new in ("event Close(tank, shelf)", "event Close()", "event Close(shelf)")])
claim("`since` 따위)도 쓰지 못한다(`{}`.", [v("event Close(tank)", f"event Close(tank, {name}: Count)") for name in ("yes", "no", "Small", "by", "of", "in", "and", "equals", "is", "any", "since")])
claim("그 필드는 행의 `does`가 바꾼다(`{}`)", v("event Poured(tank)", "event Poured(tank)\n  effect: tank.n increases by 1"))
claim("둘 이상이면 오류다(`{}`).", v("event Poured(tank)", "event Poured(tank)" + "\n  effect: shelf of tank.shelf n increases by 1" * 2))
claim("부르지 않아도 오류다(`{}`, 결정 386)", [run(define(f"define spare(tank) : Count\n  is {text}")) for text in ("tank.zzz", "ghost(tank: tank)")])
claim("모르는 이름(`{}`), 어휘에 없는 필드(`{}`)와 정의(`{}`), 정의에 넘겨야만 읽는 다른 인스턴스의 필드(`{}`)", tank("tank.n at least zzz"), tank("tank.zzz at least 0"),
      tank("ghost(tank: tank) at least 0"), tank("s1.n at least 0"))
claim("함수와 결정표를 부르지 못한다(`{}`)", [run(define("define twice(tank) : Count\n  is Pick(n: tank.n)"), pick=PICK),
      run((W, "event Poured(tank)", "event Poured(tank)\n  effect: shelf of tank.shelf n increases by Pick(n: tank.n)"), pick=PICK)])
claim("맞지 않으면 `{}`)", tank("full(shelf: tank) equals 0", define("define full(tank) : Count\n  is tank.n")))
claim("이름과 달라야 한다(`{}`, `{}`.", [run(define(f"define {name} : Count\n  is 1")) for name in ("Small", "tank", "now", "yes", "no")], run(define("define t1 : Count\n  is 1")))
claim("쓰지 않는 정의여도 오류다(`{}`, 결정 453)", [run(define(f"define spare(tank) : {kind}\n  is {text}")) for kind, text in
      (("Count", "tank.n at least 1"), ("yes or no", "tank.n"), ("Kind", "tank.size"))] )
claim("식에 쓰지 못하므로(`{}`)", run(define("define grade(tank) : one of High, Low\n  is High")))
OWNER = [v("owner: human", new) for new in ("owner: mina", "owner:", "owner: human, mina")]
claim("`human`이어야 한다(`{}`)", OWNER)
claim("- `{}`, `{}`, `{}`는 어휘 파일의 오류다", v("event Poured(tank)", "event Poured(tank)" + "\n  effect: shelf of tank.shelf n increases by 1" * 2),
      run(define("define spare(tank) : Count\n  is tank.n at least 1")), OWNER)
claim("다른 자리의 것은 읽을 때의 오류다(`{}`, 결정 397)", [does("tank.n becomes ((tank.n - 1) since guard) + 1"), tank("(tank.n since A1) at least 0")])
claim("(`box.level becomes Low since guard`) `{}`다", does("tank.size becomes Small since guard", (W, "  size  : one of Small, Large\n  lit", "  size  : one of Small, Large (changes)\n  lit")))
claim("정해지지 않아 `{}` 오류다(결정 495)", case("c106-check-count-item"))
claim("읽을 때의 오류다(`{}`, 종료 코드 2). 중간값에는", tank("tank.n at least shelf_price(tank: tank)", (W, "type Count", "type Won is integer KRW, between 0 and 9 inclusive\n\ntype Count"),
      define("define shelf_price(tank) : Won\n  is 1")))
claim("두르지 않으면 오류다(`{}`).", [tank(text) for text in (f"whenever {E1} and {E2}: {E3}", f"whenever {E1}: {E2} and {E3}", f"{E1} exactly when {E2} and {E3}",
                                                      f"whenever {E1}: whenever {E2}: {E3}", f"whenever {E1}: whenever tank.n equals 1: {E3}")])
claim("그 자리에 쓰면 오류다(`{}`).", [when("whenever tank.n less than 9: tank.n less than 9"), when("(tank.n less than 9) exactly when (tank.n less than 9)"),
      fn(unit("when whenever n equals 0: n equals 0: 1\n  when not (n equals 0): 2")), run(define("define spare(tank) : yes or no\n  is tank.n between 0 and 9 inclusive"))])
claim("맨 `A or B`는 오류다(`{}`)", [tank(f"{E1} or {E2}"), tank("tank.n at least 0 or tank.n equals 1")])
claim("예·아니오 값끼리의 견주기는 `{}`.", [tank(text) for text in ("tank.lit is not yes", "yes equals tank.lit", "tank.lit equals tank.lit")])

# 6~10절
claim("하나는 있어야 한다(없으면 `{}`, 결정 477, 479)", case("c102-json-check-no-deadline"))
claim("기한과 가정에 적은 `given`(`{}`)과 한 불변식의 둘째 `given` 줄(`{}`)은 오류다", [f("      requires tested", "      given Other.I1\n      requires tested"), f("      requires monitored", "      given Other.I1\n      requires monitored")],
      f(I1, "      given Other.I1\n      given Other.I2\n" + I1))
claim("줄을 나누어 적으면 `{}`이거나", f(I1, "      given Other.I1,\n      given Other.I2\n" + I1))


def log(text, extra=""):
    """'in:사건 out:사건 …' 를 하루 간격의 2판의 로그로 적어 monitor 를 돌린 코드의 모임."""
    lines = [json.dumps({"v": 2, "seq": i, "t": 86400 * i, "dir": item.split(":")[0], "event": item.split(":")[1], "args": {"tank": "t1"}})
             for i, item in enumerate(text.split())]

    def go(test):
        c = copy(test, []).write("day.jsonl", "\n".join(lines) + "\n" + extra)
        return told(c.run("monitor", F, c.path("day.jsonl")))
    return go


def stopped(test):
    """검사기가 메시지를 달지 못한 멈춤. 그런 입력은 나올 때마다 고치므로 탐색이 멈추는 것으로 대신한다."""
    with mock.patch.object(check, "explore", side_effect=RecursionError("deep")):
        return run()(test)


claim("벗어나면 그 줄에서 멈춘다(`{}`, 결정 465, 472)", case("c95-json-monitor-handed-limit"))
claim("옛 꼴의 줄은 오류(`{}`)다", log("", '{"t": 1, "dir": "in", "event": "Pour", "order": "t1"}\n'))
claim("글이나 식을 고치라는 코드(`{}`, `{}` 따위)도 자리가 어휘나 범위 파일이면 아래 표의 어휘·범위 행(`{}`의 행)",
      run(define("define spare(tank) : Count\n  is tank.n +")), run((S, BIG, "  values Count: " + "9" * 4301)), run((S, "plain 1, peer t2", "plane 1, peer t2")))
claim("종료 코드 3(`{}`)은", stopped)
claim("이미 성립했어도 판정하지 않는다(`{}`)", log("in:Pour out:Poured"))
claim("n은 100까지이고 넘으면 `check`가 실패한다(`{}`)", f("at most 1 in total", "at most 101 in total"))
claim("상태 상한(`{}`)에 걸릴 수 있다", lambda test: told(copy(test, []).check(F, "--max-states", "3")))
claim('근거가 바뀐 것은 동작이 같아도 "변경"(`{}`)으로 적는다', diff([], [(F, "increases by 1 since guard", "increases by 1 since guard, I1")]))
claim('차이가 드러나지 않으면 "참고"(`{}`)가 그 행을 적는다', diff([], [(F, "tank.n less than 9", "tank.n at most 8  ")]))
claim('차례도 바뀌므로 "참고"(`{}`)가 그 사건을 적고', case("c105-json-diff-argument-order"))
claim("늘어난 기한은 약화(`{}`)로", diff([], [(F, "within 2 days", "within 3 days")]))
claim("빠진 필드는 약화(`{}`)로, 더한 필드는 강화(`{}`)로 나온다", diff([(F, STATE, STATE + ", Tank.plain")], []), diff([], [(F, STATE, STATE + ", Tank.plain")]))
claim("받는 입력이 줄면 약화(`{}`)다", case("c54-json-diff-requires"))
claim("결과가 같아도 적는다(`{}`.", case("c54-json-diff-called-unit"))

# 언어 안내서와 README.md 가 적은 코드. 치트북과 다른 장에는 코드가 없다
def told_row(row):
    """reactions 표에 행 row 하나만 둔 진술."""
    table_text = TANK[TANK.index("lifecycle"):TANK.index("  requires checked\n\nalways")]
    return f(table_text, "reactions Tank\n  | # | on    | when | does    | emits    |\n" + row)


A, L, R = "docs/language/appendix-a-grammar.md", "docs/language/05-lifecycle.md", "README.md"
claim("아니면 가정에서는 `{}`, 다른 문장에서는 `{}` 오류입니다", f("if broken: drop", "if  broken: drop"), f("      requires tested", "      requires tested\n      if  broken: drop"), where=A)
claim("가 아니면 오류(`{}`)입니다. `received`", f(STATE, STATE + "\n  handled  : Pour"), where=A)
claim("빈 항목이 있어도 오류(`{}`)입니다", [f("received : Pour, Close", new) for new in ("received :", "received : Pour, , Close", "received : Pour, Close,")], where=A)
claim("(칸 수가 다르면 `lifecycle`은 `{}`, 그 가운데 6칸은 `{}`이고, `reactions`는 `{}`)", f(ROW3, "  | 3 | Wait | Pour  | any | ignored |"), f(ROW6, ROW6.replace("| any                ", "")), [told_row(row) for row in
      ("  | 1 | Pour  | any  | nothing |\n", "  | 1 | Pour  | any  | Wait | nothing | Poured() |\n")], where=A)
claim("번호 칸이 비었으면 오류(`{}`. 여는 막대가 없으면 `{}`)입니다", [f("| 3 | Wait", "|   | Wait"), f("| 3 | Wait", "| 0 | Wait"), f(ROW3, ROW3[:-2]), f(TITLES, TITLES[:-2] + "\n"), f(TITLES, TITLES[:-1] + "|\n")],
      [f(ROW3, ROW3.replace("  | 3", "  3")), f(TITLES, TITLES.replace("  | #", "  #"))], where=A)
claim("단수이면 오류(`{}`)이고, 다섯 밖의 낱말은 꼴의 오류(`{}`)입니다", [f("within 2 days", f"within {text}") for text in ("48 hours", "1 day")], f("within 2 days", "within 2 months"), where=A)
claim("열이 다르면 `{}`입니다(결정 293, 301)", [f(TITLES, ""), f("| when               | next", "| if                 | next")], where=L)
claim("어기면 `{}`(여는 막대가 없으면 `{}`)이고, 겹친 번호는 `{}`입니다(결정 432)", [f("| 3 | Wait", "| 0 | Wait"), f(ROW3, ROW3[:-2])], f(ROW3, ROW3.replace("  | 3", "  3")), f("| 3 | Wait", "| 2 | Wait"), where=L)
claim("(`goethe-lang/docs/guide-ai.md` 8절의 `{}`)", case("c37-switch-json-scope-edge-compare"), where="docs/language/11-examples.md")
claim("메시지를 달지 못한 예외(`{}`)입니다", stopped, where=R)
claim("표준 출력에 `{}`의 결과가 찍힙니다", lambda test: told(cli.run(["check"])), where=R)
claim("`v` 키가 없는 줄)은 오류입니다(`{}`의", log("", '{"t": 1, "dir": "in", "event": "Pour", "order": "t1"}\n'), where=R)
claim("읽을 때 오류로 봅니다(`{}`, 결정 190)", run((W, "event Close(tank)\n", "")), where=R)


P = "docs/adapter-protocol.md"


def adapter(text, mode=0o755):
    """실행 파일로 둔 어댑터 text 로 test 를 돌린 코드의 모임. 시간 제한은 1초로 줄인다."""
    def go(test):
        c = copy(test, []).write("adapter", text)
        os.chmod(c.path("adapter"), mode)
        with mock.patch.object(impl, "IMPL_TIMEOUT", 1):
            return told(c.run("test", F, "--impl", c.path("adapter")))
    return go


def unread(test):
    """2판의 로그가 아직 읽지 않는 내보낸 사건의 줄."""
    c = copy(test, [(F, "Poured, Closed", "Poured, Closed, Alert"), (F, "if broken: drop", "if broken: drop, emit Alert"), define("event Alert(shelf, tank)")])
    c.write("day.jsonl", json.dumps({"v": 2, "seq": 0, "t": 0, "dir": "out", "event": "Alert", "args": {"shelf": "s1", "tank": "t1"}}) + "\n")
    return told(c.run("monitor", F, c.path("day.jsonl")))


SLOW, DEAD = "#!/bin/sh\nsleep 5\n", "#!/bin/sh\nexit 0\n"
claim("시간 제한에 걸린다. 그때 `{}`의 줄은", adapter(SLOW), where=P)
claim("실행하지 못하면 `{}`(종료 코드 2)다", [adapter(DEAD, 0o644), adapter("no first line")], where=P)
claim("시간 제한에서야 알고(`{}`)", adapter(SLOW), where=P)
claim("2판이 아직 읽지 않는다(`monitor`의 `{}`의", unread, where=P)
claim("시나리오를 대지 못해 `{}`(종료 코드 2)이 된다", case("c20-compare-json-test-unstable"), where=P)
claim("그 시나리오의 불일치(`{}`, 종료 코드 1)", case("c37-test-impl-json-coin"), where=P)
claim("프로토콜을 어김 | `{}`(종료 코드 2)", [adapter(DEAD), adapter("#!/bin/sh\necho no\n")], where=P)
claim("대조를 끝내지 못함 | `{}`(종료 코드 2)", adapter(SLOW), where=P)

PAGES = sorted([os.path.join("docs", n) for n in os.listdir(DOCS) if n.endswith(".md") and n not in ("decisions.md", "research.md")]
               + [os.path.join("docs", "language", n) for n in os.listdir(os.path.join(DOCS, "language")) if n.endswith(".md")] + [R])


def places(where):
    """파일 where 에서 진단 코드를 적은 자리 {(시작, 끝): 코드}. 8절의 표는 뺀다(tools/diagnostics_table.py 가 등록부에서 찍는다)."""
    text, out = read(os.path.join(ROOT, where)), {}
    head, tail = (text.index("\n## 8. "), text.index("\n## 9. ")) if where == "docs/guide-ai.md" else (len(text), len(text))
    for m in CODE.finditer(text):
        row = text[text.rfind("\n", 0, m.start()) + 1] == "|" and head < m.start() < tail
        if m.group(1) in ENTRIES and m.group(1) not in WORDS and not row:
            out[m.span(1)] = m.group(1)
    return text, out


class GuideCodesTest(unittest.TestCase):
    """안내서가 적은 코드와 검사기의 코드."""

    def found(self):
        """(파일, 글, 코드의 자리, 그 코드, 돌릴 것들)."""
        for where, phrase, runs in CLAIMS:
            text = read(os.path.join(ROOT, where))
            hits = list(re.finditer(re.escape(phrase).replace(r"\{\}", "([a-z][a-z-]*)"), text))
            self.assertEqual(len(hits), 1, (where, phrase))
            self.assertEqual(len(hits[0].groups()), len(runs), (where, phrase))
            for i, tries in enumerate(runs, 1):
                yield where, phrase, hits[0].span(i), hits[0].group(i), tries

    def test_each_written_code_is_the_code_the_checker_gives(self):
        for where, phrase, _, code, tries in self.found():
            for i, go in enumerate(tries):
                with self.subTest(where=where, text=phrase, code=code, number=i):
                    self.assertIn(code, go(self))

    def test_every_written_code_is_run(self):
        """코드를 새로 적었으면 CLAIMS 에 그 진술을 더한다."""
        seen = {}
        for where, _, span, _, _ in self.found():
            seen.setdefault(where, set()).add(span)
        for where in PAGES:
            text, spans = places(where)
            left = [(code, text[max(0, a - 60):b + 1]) for (a, b), code in spans.items() if (a, b) not in seen.get(where, ())]
            self.assertEqual(left, [], where)

    def test_no_name_looks_like_a_code(self):
        """코드처럼 이은 이름은 등록부의 코드이거나 금지되는 수리의 아이디, 코드의 조각이다. 없앤 코드가 글에 남으면 떨어진다."""
        known = set(ENTRIES) | set(FORBIDDEN) | {name for e in ENTRIES.values() for name in e.parts or ()}
        for where in PAGES:
            names = set(re.findall(r"`([a-z]+(?:-[a-z]+)+)`", read(os.path.join(ROOT, where))))
            self.assertEqual(sorted(n for n in names - known if not n.startswith("goethe-")), [], where)

    def test_the_statement_itself_passes(self):
        res = copy(self, []).check(F)
        self.assertEqual((res["exit"], [d["code"] for d in res["diagnostics"] if d["severity"] == "error"]), (0, []))


if __name__ == "__main__":
    unittest.main()
