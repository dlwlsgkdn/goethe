# -*- coding: utf-8 -*-
"""C-106 의 시험: monitor 의 판정을 결정 기록만 보고 따로 짠 작은 셈(Count)과 무작위 로그로 견준다.

평가 반복 32바퀴부터 monitor 에서 되돌릴 오류가 이어서 나왔고, 대부분 규칙 둘이 만나는 자리였다. 그래서 규칙을 한 번 더 옮겨 적어 둘을 맞춰 본다.
Count 는 prototype/ 의 코드를 쓰지 않는다. 진술도 파일에서 읽지 않고 이 파일에 손으로 옮긴 것(Said)을 쓴다. 견주는 것은 종료 코드와 멈춘 줄, 어긴 것의 종류와 때, 장부에
남는 것이고 글은 견주지 않는다.

여기는 규칙을 정하는 자리가 아니다. 둘이 갈리면 결정 기록(docs/decisions.md)으로 가려 틀린 쪽을 고치고, 거기에 없으면 사람에게 묻는다. Count 는 규칙을 쓰는 자리마다
self.by(결정의 번호)를 부르고, 시험은 아래 표의 결정이 무작위 로그들에서 모두 쓰였는지도 본다.

monitor 가 지키는 규칙

  결정      규칙
  62        기한의 조건은 기한이 끝나는 때에 한 번 본다. 그 시각에 온 줄까지 센 뒤이고, 로그가 먼저 끝나면 판정하지 않는다
  480       기한은 기점이 일어날 때마다 따로 시작한다. 받은 사건은 그 줄의 때, 내보낸 사건은 기대와 맞은 출력의 줄의 때부터다
  481       기한의 조건이 읽는 횟수에는 그때까지 로그에 나온 출력만 든다
  452       whenever 에 걸려 뒤의 조건을 보지 않은 기한은 시험한 것이 아니다
  45        한 사건에 걸린 가정과 타이머를 모두 본다. 깨진 것마다 경보를 요구하고, 같은 경보는 하나다
  489       at most 는 받은 것만 센다. 이 기능이 내보낸 같은 이름의 사건은 세지 않는다
  281       넘긴 칸에 닿은 받은 사건은 가정과 타이머의 판정에만 센다(327). 그 걸음이 깬 가정의 경보는 count of 에도 센다
  463       견주지 않은 출력은 only after 에만 센다. count of 와 기한의 기점에는 세지 않는다
  333       행의 조건과 식은 사건이 오기 전의 값을 읽는다. 그 걸음의 경보도 아직 들지 않는다
  485       행이 대상 엔티티의 인스턴스를 적은 사건은 그 인스턴스의 것이다
  461       넘긴 칸 뒤의 출력은 견주지 않는다. 그 걸음이 요구한 경보는 본다
  476       그 걸음이 요구한 사건은 견주는 줄로 읽는다. 읽지 못하면 빠졌다고 하지 않고 멈춘다
  467       받지 않는 사건 뒤의 출력도 견주지 않는다. 앞에서 빠졌다고 알린 제 출력이 거기서 나오면 위반이다
  473       emitted 에 없는 출력은 어디서든 다른 기능의 것이다
  474       opaque 가정의 경보는 진술이 따로 요구한 것만 견준다
  465       견주지 않은 출력의 효과를 수에 더한다(472 는 대상 자신의 수). 양은 그 걸음 앞의 값에서 읽고, 늦은 출력의 것은 더하지 않는다
  466       그 수의 한계는 읽기 전에 보고, 벗어나면 멈춘다(465 의 2, 3). 멈춰도 그 앞의 위반은 낸다. 받은 줄에서 멈추면 앞 걸음에서 빠진 출력도 든다
  468       견주지 않는 줄은 어휘의 꼴에 맞는지만 본다. 받지 않는 수신 사건은 값과 항목의 필드의 타입까지 본다
  488       견주는 줄에서 표의 대상은 이름이다. 다른 인자는 이름이면 인스턴스, 사전이면 항목이다
  490       견주지 않는 줄에서는 대상인 인자도 사전이면 항목이고, 어느 인스턴스도 가리키지 않는다
  491       경보에 실은 값과 항목의 필드는 그 타입의 값이다
  494       항목의 필드를 타입에 대는 자리에서는 수도, 열거도, 예·아니오도 본다. 이름은 보지 않는다
  250       횟수는 상한 없이 센다. 다음 상태가 정해지지 않는 걸음에서는 멈춘다
  469       위반을 보았으면 증거 없이 실행만 장부에 남긴다. 위반 없이 멈추면 아무것도 남기지 않는다
  446       타이머를 지킨 것은 증거로 세지 않는다

drop 으로 버린 사건과 impossible 칸이나 빈 칸에 닿은 사건을 세지 않는 것은 언어 안내서 6장 10절의 표다. 결정 번호가 따로 없다.

  cd goethe-lang
  python3 -m unittest tests.test_c106_monitor_rules
"""
import json
import os
import random
import re
import unittest
from collections import Counter, namedtuple

from tests.test_c42_review_fixes import read
from tests.test_c94_review_loop_32 import folder

RULES = {62, 480, 481, 452, 45, 489, 281, 463, 333, 485, 461, 476, 467, 473, 474, 465, 466, 468, 488, 490, 491, 494, 250, 469, 446}
IGNORED, IMPOSSIBLE, HANDED = "ignored", "impossible", "handled by"
LOGS, SEED = 400, 20270102       # 진술마다의 로그의 수. 넓은 견줌은 이 수를 키워 돌린다

Row = namedtuple("Row", "states events to when does emits")
Rule = namedtuple("Rule", "id events after most drop alarm timer", defaults=(False,))
Within = namedtuple("Within", "id seconds event holds")     # holds 는 참, 거짓, 보지 않았으면 None
Said = namedtuple("Said", "file world one ids state top events emitted rows rules opaque within numbers effects others items")
Out = namedtuple("Out", "event who rest")       # 진술이 요구한 출력. 진술이 대상만 정한 경보는 rest 가 None
Wait = namedtuple("Wait", "due within who")


def parts(text):
    """사건이 싣는 것이나 항목의 필드를 적은 글을 읽어 {이름: 종류}로 낸다. "k#" 은 수, "size=Small/Large" 는 그 값들 가운데 하나, 나머지는 이름이다."""
    out = {}
    for x in text.split():
        name, _, words = x.partition("=")
        out[name.strip("#")] = int if name.endswith("#") else words.split("/") if words else None
    return out


class Stop(Exception):
    """읽기를 멈춘다(종료 코드 2). 줄을 적지 않으면 지금 줄이다."""


class Now:
    """식이 읽는 값: 인스턴스 하나의 상태와 횟수, 수."""

    def __init__(self, count, who, counts, numbers):
        self.state, self.who, self.counts, self.numbers = count.state[who], who, counts, numbers

    def count(self, event):
        return self.counts[event, self.who]

    def num(self, field, of=None):
        return self.numbers[of or self.who, field]


class Count:
    def __init__(self, said):
        self.said, self.used = said, set()
        self.state = {who: said.state for who in said.ids}
        self.numbers = dict(said.numbers)
        self.counts = Counter()     # count of
        self.got = Counter()        # at most
        self.seen = set()           # only after
        self.owed, self.late = [], []       # 아직 나오지 않은 출력. late 는 빠졌다고 알린 것
        self.waiting = []
        self.found, self.tried = [], set()
        self.aside = None           # 이 구간의 제 출력을 견주지 않는 까닭
        self.before, self.moved = dict(self.numbers), {}
        self.t = self.last = self.no = 0

    def by(self, *decisions):
        self.used.update(decisions)

    # 줄 하나

    def feed(self, line):
        t, event, args = line["t"], line["event"], line["args"]
        self.no += 1
        if line["dir"] == "in":
            self.close()
        self.judge(t)
        self.t = t
        (self.receive if line["dir"] == "in" else self.send)(event, args)

    def end(self):
        self.close()
        self.judge(self.t, end=True)
        self.settle()

    def close(self):
        """받은 사건 하나가 끝났다. 나오지 않은 출력은 그 사건의 때의 위반이다."""
        if self.owed:
            self.found.append(("missing-output", self.last, *sorted(o.event for o in self.owed)))
        self.late += self.owed
        self.owed = []

    def judge(self, t, end=False):
        self.by(62)
        due = [w for w in self.waiting if w.due < t or end and w.due == t]
        if due:
            self.settle()
        for w in due:
            self.waiting.remove(w)
            self.by(481)
            sent = self.counts.copy()
            sent.subtract((o.event, o.who) for o in self.owed + self.late)
            held = w.within.holds(Now(self, w.who, sent, self.numbers))
            if held is None:
                self.by(452)
                continue
            self.tried.add(w.within.id)
            if not held:
                self.found.append(("deadline-missed", w.due, w.within.id, w.who))

    def start(self, event, who):
        self.by(480)
        self.waiting += [Wait(self.t + w.seconds, w, who) for w in self.said.within if w.event == event]

    # 받은 줄

    def receive(self, event, args):
        said = self.said
        self.settle()
        mine = any(event in r.events for r in said.rows)
        self.shape(event, args, strict=mine)
        self.typed(event, args)
        self.aside, self.before = None, dict(self.numbers)
        if not mine:
            self.by(467)
            self.aside = "unreceived"
            return
        who = args[said.one]
        if who not in said.ids:
            raise Stop
        self.last = self.t
        alarms, drop = self.constrain(event, who)
        row = next((r for r in said.rows if event in r.events and self.state[who] in r.states), None)
        if drop or row is None or row.to == IMPOSSIBLE:
            pass        # 상태도 횟수도 그대로다(언어 안내서 6장 10절)
        elif row.to == HANDED:
            self.by(281)
            self.aside = "handed"
            self.got[event, who] += 1
            self.seen.add((event, who))
        else:
            self.step(event, who, args, row)
        self.demand(alarms)

    def constrain(self, event, who):
        """걸린 가정과 타이머를 보고 (요구하는 경보들, 버리는가)를 낸다."""
        broken = []
        for r in self.said.rules:
            if event in r.events:
                self.by(45, 489)
                if r.timer:
                    self.by(446)
                else:
                    self.tried.add(r.id)
                if (r.after, who) not in self.seen or sum(self.got[e, who] for e in r.events) + 1 > r.most:
                    broken.append(r)
                    self.found.append(("assumption-broken", self.t, r.id))
        alarms = dict.fromkeys(a for r in broken for a in (r.alarm or "").split())
        return [Out(a, who, self.bare(a)) for a in alarms], any(r.drop for r in broken)

    def step(self, event, who, args, row):
        """표의 행 하나. 모든 식이 사건이 오기 전의 값을 읽는다."""
        self.by(333)
        now = Now(self, who, self.counts.copy(), self.before)
        now.args = args
        outs = []
        if row.to != IGNORED:
            self.by(250)
            rows = [r for r in self.said.rows if event in r.events and self.state[who] in r.states and r.when(now)]
            if len(rows) != 1:
                raise Stop
            new = {(who, field): x for field, x in rows[0].does(now).items()}
            self.by(485)
            outs = [Out(e, other[0] if other else who, rest) for e, rest, *other in rows[0].emits(now)]
            for o in outs:
                if o.event in self.said.effects:
                    at, x = self.effect(o.event, {self.said.one: o.who, **o.rest})
                    new[at] = new.get(at, self.before[at]) + x
            if any(not self.fits(x) for x in new.values()):
                raise Stop
            self.numbers.update(new)
            self.state[who] = rows[0].to
        self.counts[event, who] += 1
        self.got[event, who] += 1
        self.seen.add((event, who))
        self.start(event, who)
        self.demand(outs)

    def demand(self, outs):
        for o in outs:
            self.counts[o.event, o.who] += 1
            self.seen.add((o.event, o.who))
        self.owed += outs

    # 내보낸 줄

    def send(self, event, args):
        said = self.said
        aside = self.aside
        if event in said.opaque:
            self.by(474)
            aside = "opaque"
        elif event not in said.emitted:
            self.by(473)
            aside = "unemitted"
        elif aside:
            self.by(461 if aside == "handed" else 467)
        asked = aside and any(o.event == event for o in self.owed)
        if asked:
            self.by(476)
        self.shape(event, args, strict=asked or not aside)
        who = args.get(said.one)
        if isinstance(who, dict):
            self.by(490)
            who = None
        rest = {p: x for p, x in args.items() if p != said.one}
        hit = self.match(self.owed, event, who, rest)
        if hit:
            if hit.rest is None:
                self.by(491)
                self.typed(event, args)
                if any(isinstance(x, str) and x not in said.others.get(p, ()) for p, x in rest.items() if not parts(said.events[event])[p]):
                    raise Stop
            self.owed.remove(hit)
            self.start(event, who)
            return
        old = self.match(self.late, event, who, rest)
        if old:
            self.late.remove(old)
        if not aside or old and aside == "unreceived":
            self.found.append(("unexpected-output", self.t, event))
            return
        self.by(463)
        if who is not None:
            self.seen.add((event, who))
        if not old and event in said.effects:
            self.by(465)
            at, x = self.effect(event, args)
            self.numbers[at] += x
            self.moved[at] = self.no

    def match(self, outs, event, who, rest):
        """적힌 그대로인 것을 먼저, 없으면 대상만 정한 경보."""
        same = [o for o in outs if (o.event, o.who) == (event, who)]
        return next((o for o in same if o.rest == rest), None) or next((o for o in same if o.rest is None), None)

    def bare(self, event):
        """대상만 정한 경보의 나머지. 실을 것이 없는 사건이면 행이 낸 것과 다르지 않다."""
        return {} if self.said.events[event] == self.said.one else None

    # 꼴과 수

    def shape(self, event, args, strict):
        self.by(488 if strict else 468)
        said = self.said
        for p, kind in parts(said.events[event]).items():
            x = args[p]
            if kind:
                ok = type(x) is (int if kind is int else str)
            elif isinstance(x, dict):
                ok = p in said.items and not (strict and p == said.one) and all(type(x[f]) is (k if k is int else str) for f, k in parts(said.items[p]).items())
            else:
                ok = not (strict and p in said.items and p != said.one and not said.others.get(p))
            if not ok:
                raise Stop

    def typed(self, event, args):
        """실은 값과 항목의 필드가 그 타입의 값인가."""
        for p, kind in parts(self.said.events[event]).items():
            if isinstance(args[p], dict):
                self.item(p, args[p])
            elif not self.of(kind, args[p]):
                raise Stop

    def item(self, p, x):
        self.by(494)
        if not all(self.of(kind, x[f]) for f, kind in parts(self.said.items[p]).items()):
            raise Stop

    def of(self, kind, x):
        return kind is None or (self.fits(x) if kind is int else x in kind)

    def fits(self, x):
        return 0 <= x <= self.said.top

    def effect(self, event, args):
        """효과가 바꾸는 (개체, 필드)와 더하는 양. 개체가 범위에 없거나 값이 타입 밖이면 셈할 수 없다."""
        to, field, amount = self.said.effects[event]

        def value(name, of=None):
            x = args[name]
            if isinstance(x, dict):
                self.item(name, x)
            x = x if of is None else x[of] if isinstance(x, dict) else self.before.get((x, of))
            if x is None or not self.fits(x):
                raise Stop
            return x
        if isinstance(args[to], dict) or (args[to], field) not in self.numbers:
            raise Stop
        return (args[to], field), amount(value)

    def settle(self):
        """견주지 않은 출력이 바꾼 수를 읽기 전에 한계를 본다."""
        if self.moved:
            self.by(466)
        for at, no in self.moved.items():
            if not self.fits(self.numbers[at]):
                raise Stop(no)
        self.moved = {}


def count(said, lines):
    """셈의 답: (종료 코드, 멈춘 줄, 위반들, 장부에 남는 것)과 쓴 결정들."""
    c, at = Count(said), None
    try:
        for line in lines:
            c.feed(line)
        c.end()
        code = 1 if c.found else 0
    except Stop as e:
        code, at = 2, (e.args or (c.no,))[0]
    c.by(469)
    kept = "run" if c.found else sorted(c.tried) if code == 0 and c.tried else None
    return (code, at, sorted(c.found), kept), c.used


def monitor(c, said, lines):
    """monitor 의 답을 같은 꼴로."""
    if os.path.exists(c.path(".goethe-evidence.json")):
        os.remove(c.path(".goethe-evidence.json"))
    c.write("x.jsonl", "".join(json.dumps(x) + "\n" for x in lines))
    res = c.run("monitor", said.file, c.path("x.jsonl"), "--world", said.world)
    found = []
    for d in res.get("findings") or []:
        p = d["params"]
        found.append((d["code"],) + {
            "missing-output": lambda: (p["t"], *sorted(re.findall(r"(\w+)\(", p["missing"]))),
            "unexpected-output": lambda: (p["t"], p["event"].split("(")[0]),
            "assumption-broken": lambda: (p["t"], p["id"]),
            "deadline-missed": lambda: (p["due"], p["id"], p["order"])}[d["code"]]())
    kept = None
    if os.path.exists(c.path(".goethe-evidence.json")):
        (unit,) = json.loads(read(c.path(".goethe-evidence.json"))).values()
        kept = sorted(i for i, x in unit["items"].items() if "monitored" in x) or "run"
    return res["exit"], res["errors"][0]["location"]["line"] if res["exit"] == 2 else None, sorted(found), kept


# 진술. 파일의 행과 같은 차례로 옮겼다

ALL = ""        # reactions 표. 상태가 없다


def row(states, events, to, when=None, does=None, emits=()):
    """행 하나. 상태와 사건은 띄어 적는다. emits 는 내보내는 것의 목록이나 그것을 내는 셈이고, 하나는 (사건, 나머지 인자[, 대상이 아닌 인스턴스])다."""
    return Row(states.split() or [ALL], events.split(), to, when or (lambda now: True), does or (lambda now: {}),
               emits if callable(emits) else lambda now: emits)


def said(file, world, one, ids, events, emitted, rows, rules, **more):
    free = dict(state=ALL, top=9, opaque=(), within=(), numbers={}, effects={}, others={}, items={})
    return Said(**{**free, **more}, file=file, world=world, one=one, ids=ids.split(), events=events, emitted=emitted.split(), rows=rows, rules=rules)


def only(one, events):
    """대상만 실은 사건들."""
    return dict.fromkeys(events.split(), one)


def one_of(*states):
    return lambda now: now.state in states


PETITION = said(
    "answer_petition.goethe", "small.world", "petition", "p", only("petition", "Lodge Settle Appeal Lapse LapseAgain Receipt Notice"), "Receipt Notice",
    [row("Idle", "Lodge", "Open", emits=[("Receipt", {})]),
     row("Open Again", "Settle Lapse LapseAgain", "Shut"),
     row("Shut", "Appeal", "Again", emits=[("Notice", {})]),
     row("Idle", "Settle", IGNORED),
     row("Idle", "Appeal Lapse LapseAgain", IMPOSSIBLE),
     row("Open Again Shut", "Lodge", IGNORED),
     row("Open Again", "Appeal", IGNORED),
     row("Shut", "Settle Lapse LapseAgain", IGNORED)],
    [Rule("A1", ["Appeal"], "Receipt", 1, False, "Notice"),
     Rule("T1", ["Lapse"], "Receipt", 1, True, None, timer=True),
     Rule("T2", ["LapseAgain"], "Notice", 1, True, None, timer=True)],
    state="Idle", within=[Within("L1", 10, "Receipt", one_of("Idle", "Shut")), Within("L2", 10, "Notice", one_of("Idle", "Shut"))])


def order(file, again, rule):
    """받기도 내보내기도 하는 Cancel. Void 에서 다시 받은 것의 칸 again 과 걸린 문장 rule 이 다르다."""
    return said(
        file, "one.world", "order", "o1", only("order", "Pay Decline Cancel Refund Odd"), "Cancel Odd",
        [row("Open", "Pay", "Paid"),
         row("Paid", "Decline", "Void", emits=[("Cancel", {})]),
         row("Paid", "Cancel", "Void"),
         row("Void", "Cancel", again),
         row("Open", "Cancel", IMPOSSIBLE),
         row("Open Void", "Decline", IGNORED),
         row("Paid Void", "Pay", IGNORED)],
        [rule], state="Open")


VOID = order("void.goethe", IMPOSSIBLE, Rule("A1", ["Cancel"], "Pay", 1, True, "Odd"))
TICK = order("tick.goethe", IGNORED, Rule("T1", ["Cancel"], "Pay", 1, True, "Odd", timer=True))

VIEW = said(        # 대상이 목록의 항목이기도 하다
    "view.goethe", "one.world", "line", "p0",
    {**only("line", "Look Say Told Ask"), "Seen": "line need#", "Left": "line n#", "Go": "cart", "Each": "cart line", "Used": "shelf line"}, "Seen Told Left",
    [row(ALL, "Look", ALL, emits=lambda now: [("Seen", {"need": now.num("need")})]),
     row(ALL, "Say", ALL, emits=[("Told", {})]),
     row(ALL, "Ask", HANDED)],
    [Rule("A1", ["Look"], "Told", 5, False, "Left")],
    numbers={("p0", "need"): 1, ("s", "used"): 1}, effects={"Used": ("shelf", "used", lambda value: value("line", "need"))},
    others={"cart": ["c1"], "shelf": ["s"]}, items={"line": "sku need#"})

ALARM = said(       # 경보가 항목과 값을 싣는다
    "alarm.goethe", "one.world", "cart", "c1", {"Go": "cart", "Fix": "cart", "Oh": "cart line k#", "Did": "cart k#"}, "Oh Did",
    [row(ALL, "Go", ALL, emits=[("Did", {"k": 1})]),
     row(ALL, "Fix", ALL)],
    [Rule("A1", ["Fix"], "Go", 1, True, "Oh")], items={"line": "sku need#"})

ORDER = said(       # 항목의 필드와 사건의 값이 열거와 예·아니오다. 효과가 그런 항목의 수를 읽는다
    "order.goethe", "one.world", "cart", "c1",
    {**only("cart", "Go Fix Pack"), "Did": "cart k#", "Oh": "cart line top=Small/Large", "Uh": "cart mark ok=yes/no", "Eh": "cart tag",
     "Other": "line", "Mine": "tray mark size=Small/Large", "Used": "shelf line"}, "Did Oh Uh Eh",
    [row(ALL, "Go", ALL, emits=lambda now: [("Did", {"k": now.num("used", "s")})]),
     row(ALL, "Fix Pack", ALL)],
    [Rule("A1", ["Fix"], "Go", 1, True, "Oh"), Rule("A2", ["Pack"], "Go", 2, False, "Uh Eh")],
    numbers={("s", "used"): 1}, effects={"Used": ("shelf", "used", lambda value: value("line", "need"))}, others={"shelf": ["s"], "tray": ["t"]},
    items={"line": "size=Small/Large need#", "mark": "fresh=yes/no need#", "tag": "hue=Red/Blue loose=yes/no"})

ANSWER = said(      # 수를 바꾸는 효과, 넘긴 칸, opaque 의 경보, 기한 넷
    "answer.goethe", "desk.world", "ticket", "a b",
    {**only("ticket", "Nudge Hold Close Reply Page Bump"), "File": "ticket start#", "Ping": "ticket tries#", "Take": "ticket tray", "Warn": "ticket level#",
     "Poke": "tray", "Sign": "ticket level#", "Fill": "tray n#", "Cut": "tray ticket"}, "Reply Ping Take Warn Page",
    [row("New", "File", "Open", does=lambda now: {"tries": now.args["start"]}, emits=[("Reply", {})]),
     row("Open", "Nudge", "Open", when=lambda now: now.num("tries") < 3, does=lambda now: {"tries": now.num("tries") + 1},
         emits=lambda now: [("Ping", {"tries": now.num("tries")})]),
     row("Open", "Nudge", "Open", when=lambda now: now.num("tries") >= 3 and now.count("Warn") < 1, emits=lambda now: [("Warn", {"level": now.num("tries")})]),
     row("Open", "Nudge", "Open", when=lambda now: now.num("tries") >= 3 and now.count("Warn") >= 1),
     row("Open", "Close", "Done", when=lambda now: now.num("left", "y") >= 1, emits=[("Take", {"tray": "y"})]),
     row("Open", "Close", "Done", when=lambda now: now.num("left", "y") < 1, emits=[("Reply", {})]),
     row("Open", "Hold", HANDED),
     row("Done", "Nudge", HANDED),
     row("New", "Nudge Hold Close", IMPOSSIBLE),
     row("Done", "Hold", IGNORED),
     row("Open Done", "File", IGNORED),
     row("Done", "Close", IGNORED)],
    [Rule("A1", ["Nudge", "Hold"], "Reply", 3, False, "Warn"),
     Rule("A2", ["Hold"], "Nudge", 2, False, "Warn"),
     Rule("T1", ["Close"], "Reply", 2, True, "Page", timer=True)],
    state="New", top=3, opaque=["Page"],
    within=[Within("L1", 5, "File", lambda now: now.count("Reply") >= 1),
            Within("L2", 10, "Reply", one_of("New", "Done")),
            Within("L3", 5, "Nudge", lambda now: now.count("Take") + now.count("Reply") >= 2 if now.state == "Done" else None),
            Within("L4", 5, "File", lambda now: now.num("tries") >= 1)],
    numbers={("a", "tries"): 0, ("b", "tries"): 0, ("y", "left"): 1},
    effects={"Take": ("tray", "left", lambda value: -1), "Fill": ("tray", "left", lambda value: value("n")),
             "Cut": ("tray", "left", lambda value: -value("ticket", "tries")), "Bump": ("ticket", "tries", lambda value: 1)},
    others={"tray": ["y"]})

RELAY = said(       # Ring 과 Call 을 받기도 내보내기도 한다. Ring 에는 문장 둘이 걸린다. 대상이 목록의 항목이기도 하다
    "relay.goethe", "lamp.world", "lamp", "p q", {**only("lamp", "Start Ring Echo Fault Call Dim"), "Show": "hall lamp"}, "Ring Echo Fault Call",
    [row(ALL, "Start", ALL, emits=[("Ring", {}), ("Call", {})]),
     row(ALL, "Ring", ALL, when=lambda now: now.count("Ring") <= now.count("Call"), emits=[("Echo", {})]),
     row(ALL, "Ring", ALL, when=lambda now: now.count("Ring") > now.count("Call"), emits=[("Echo", {}), ("Fault", {}, "p"), ("Fault", {}, "q")]),
     row(ALL, "Call", ALL, when=lambda now: now.count("Echo") < 1),
     row(ALL, "Call", ALL, when=lambda now: now.count("Echo") >= 1, emits=[("Fault", {})]),
     row(ALL, "Dim", HANDED)],
    [Rule("A1", ["Ring"], "Call", 3, True, "Fault"),
     Rule("A2", ["Dim"], "Start", 1, False, "Call"),
     Rule("A3", ["Call"], "Start", 2, False, "Echo"),
     Rule("T1", ["Ring"], "Start", 2, True, "Echo", timer=True)],
    top=3, within=[Within("L1", 3, "Ring", lambda now: now.count("Echo") >= 1)], others={"hall": ["h"]}, items={"lamp": "room watts#"})

HOMES = {("petition", "c104"): [PETITION], ("counted", "c106"): [VOID, TICK], ("share", "c106"): [VIEW], ("alarm", "c106"): [ALARM], ("closed", "c106"): [ORDER],
         ("watch", "c106"): [ANSWER, RELAY]}


def random_log(said, rng):
    """무작위 로그 하나. 셈이 기다리는 것을 보며 쓴다. 때는 기한의 끝과 그 1초 앞뒤, 앞 줄과 같은 때를 자주 고르고, slip 만큼은 진술과 다르게 쓴다."""
    c, lines, t, seq = Count(said), [], rng.randrange(3), rng.randrange(3)
    slip = rng.choice((0, 0, 0.1, 0.4, 0.8))
    received = sorted({e for r in said.rows for e in r.events})
    other = sorted(e for e in said.events if e not in said.emitted or e in said.opaque)

    def often(share):
        return rng.random() < share

    def number():
        return rng.choice((-1, said.top + 1)) if often(slip / 2) else rng.choice((0, 1, 1, 2, said.top))

    def word(kind):
        return rng.choice(("Huge", "maybe")) if often(slip / 2) else rng.choice(kind)

    def item(p):
        return {f: "a" if kind is None else number() if kind is int else word(kind) for f, kind in parts(said.items[p]).items()}

    def args(event, who):
        out = {}
        for p, kind in parts(said.events[event]).items():
            if kind:
                out[p] = number() if kind is int else word(kind)
            elif p in said.items and often(0.2 if p == said.one else 0.8):
                out[p] = item(p)
            elif p == said.one:
                out[p] = who
            else:
                out[p] = "zz" if often(slip / 2) or p not in said.others else rng.choice(said.others[p])
        return out

    def kept(event, who):
        """가정과 타이머를 지키는 사건인가."""
        return all((r.after, who) in c.seen and sum(c.got[x, who] for x in r.events) < r.most for r in said.rules if event in r.events)

    for _ in range(rng.randint(3, 18)):
        edges = [x for w in c.waiting for x in (w.due - 1, w.due, w.due, w.due + 1) if x >= t]
        t = rng.choice(edges) if edges and often(0.3) else t + rng.choice((0, 0, 1, 1, 2))
        owed = rng.choice(c.owed) if c.owed and not often(slip) else rng.choice(c.late) if c.late and often(0.5 if c.aside else 0.2) else None
        who = rng.choice(said.ids)
        if owed:        # 진술이 기다리는 출력이나 빠졌던 출력
            way, event = "out", owed.event
            given = {**args(event, owed.who), said.one: owed.who, **(owed.rest or {})}
            if said.one in said.items and often(slip / 4):
                given[said.one] = item(said.one)
        elif often(0.75):       # 이 기능이 받는 사건
            way, event = "in", rng.choice(received)
            good = [(e, w) for e in received for w in said.ids if kept(e, w)]
            if good and not often(slip):
                event, who = rng.choice(good)
            given = {**args(event, who), said.one: "zz" if often(slip / 8) else who}
        else:       # 다른 기능의 일이거나, 요구한 적 없는 출력
            event = rng.choice(sorted(said.events) if c.aside or often(slip) else other)
            way = "out" if event in received or often(0.6) else "in"
            given = args(event, who)
        lines.append({"v": 2, "seq": seq + len(lines), "t": t, "dir": way, "event": event, "args": given})
        try:
            c.feed(lines[-1])
        except Stop:
            break
    return lines


def shortest(lines, differs):
    """갈리는 로그에서 빼도 갈리는 줄을 뺀 것."""
    n = 0
    while n < len(lines):
        less = [{**x, "seq": i} for i, x in enumerate(lines[:n] + lines[n + 1:])]
        lines, n = (less, 0) if less and differs(less) else (lines, n + 1)
    return lines


class MonitorRulesTest(unittest.TestCase):
    def test_the_count_and_monitor_agree(self):
        used, codes, kinds = set(), Counter(), Counter()
        for home, statements in HOMES.items():
            c = folder(self, *home)
            for one in statements:
                rng = random.Random(f"{SEED} {one.file}")
                for n in range(LOGS):
                    lines = random_log(one, rng)
                    (want, by), got = count(one, lines), monitor(c, one, lines)
                    if got != want:
                        lines = shortest(lines, lambda x: monitor(c, one, x) != count(one, x)[0])
                        self.fail(f"{one.file} 의 {n}번째 로그에서 갈렸습니다. 줄인 로그:\n" + "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in lines)
                                  + f"셈      {count(one, lines)[0]}\nmonitor {monitor(c, one, lines)}")
                    used |= by
                    codes[want[0]] += 1
                    kinds.update(f[0] for f in want[2])
        self.assertEqual(used, RULES)       # 표의 규칙이 모두 쓰인 로그들이었나
        self.assertTrue(all(codes[x] > LOGS / 4 for x in (0, 1, 2)), codes)
        self.assertEqual(len(kinds), 4, kinds)


if __name__ == "__main__":
    unittest.main()
