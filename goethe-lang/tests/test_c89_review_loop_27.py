# -*- coding: utf-8 -*-
"""C-89 의 시험: 평가 반복 27바퀴의 오류 1. 같은 이름의 로그가 바뀐 뒤 monitor 를 다시 돌려도 옛 monitored 가 장부에 남는 경우(결정 456의 2).

  cd goethe-lang
  python3 -m unittest tests.test_c89_review_loop_27

지우는 것은 기한이 되었지만 견주지 않은 기한의 것뿐이고(test_c88_review_loop_26 의 NothingLeftTest), 여기서는 나머지를 본다. 남아도 감사는
그 로그를 다시 대조해 무효로 치고 미달이라고 한다.
"""
import json
import os
import unittest

from tests.test_c42_review_fixes import read        # 이 줄이 prototype/ 을 찾는 길에 넣는다
from tests.test_c63_review_fixes import FIX
from tests.test_c85_review_loop_25 import LEDGER
from tests.test_c88_review_loop_26 import Logs

VOID = "monitored 증거를 무효로 처리했습니다: 다시 대조한 결과가 장부와 다릅니다 (%s)."
ENDED = '{"v": 2, "seq": 0, "t": 0, "dir": "in", "event": "Ended", "args": {"job": "j1"}}\n'


class LeftoverTest(Logs):
    def monitored(self, name="JobRun"):
        with open(self.c.path(LEDGER), encoding="utf-8") as fh:
            return {sid: got["monitored"] for sid, got in json.load(fh)[name]["items"].items() if "monitored" in got}

    def audited(self, feature):
        """(monitored 를 요구한 문장마다의 상태, 무효로 쳤다는 글들)."""
        res = self.go("audit", feature)
        return {r["statement"]: r["status"] for r in res["rows"] if "monitored" in r["requires"]}, [d["message"] for d in res["voids"]]

    def test_a_deadline_that_did_not_come(self):
        """바뀐 로그에 기점 사건이 없거나, 기한이 되기 전에 로그가 끝난다."""
        seen = read(self.source(self.SEEN)).splitlines(True)
        for why, text in (("기점 사건이 없음", ENDED), ("기한 전에 끝남", "".join(seen[:3]))):
            with self.subTest(why=why):
                self.go("check", "one.goethe")
                self.monitor("one.goethe", "log.jsonl", self.SEEN)
                self.assertEqual(self.audited("one.goethe"), ({"W1": "met"}, []))
                self.c.write("log.jsonl", text)
                before = self.ledger()
                res = self.go("monitor", "one.goethe", "log.jsonl")
                self.assertEqual((res["exit"], res["evidence"], self.ledger()), (0, None, before))
                self.assertEqual(self.monitored(), {"W1": "monitored, log.jsonl"})
                self.assertEqual(self.audited("one.goethe"), ({"W1": "unmet"}, [VOID % "W1"]))

    def test_another_log_of_the_same_name(self):
        """이름이 같은 다른 폴더의 로그가 W1 을 다시 확인해 주면, 남은 글은 충족이다(결정 456의 1)."""
        for name in ("mon/log.jsonl", "tue/log.jsonl"):
            self.monitor("one.goethe", name, self.SEEN)
        self.c.write("tue/log.jsonl", ENDED)
        self.go("monitor", "one.goethe", "tue/log.jsonl")
        self.assertEqual(self.monitored(), {"W1": "monitored, log.jsonl"})
        self.assertEqual(self.audited("one.goethe"), ({"W1": "met"}, []))

    def test_an_assumption_whose_event_did_not_come(self):
        """가정 A1 의 사건이 없는 로그. 같은 로그가 기한 L1 은 시험해 증거를 적었어도 A1 의 옛것은 남는다."""
        proto = os.path.join(FIX, os.pardir, os.pardir, "prototype")
        for name in ("commerce.goethe", "small.world", "place_order.goethe"):
            self.c.write(name, read(os.path.join(proto, name)))
        lines = read(os.path.join(proto, "log_ok.jsonl")).splitlines(True)
        self.go("check", "place_order.goethe")
        self.c.write("log.jsonl", "".join(lines))
        self.assertEqual(self.go("monitor", "place_order.goethe", "log.jsonl")["evidence"]["statements"], ["A1", "L1"])
        self.assertEqual(self.audited("place_order.goethe"), ({"A1": "met", "L1": "met"}, []))
        # 주문 o2 만 남긴다: 결제를 청한 뒤 답이 없어 취소되고, 기한이 지난 뒤에 무시하는 취소 요청이 온다
        last = '{"v": 2, "seq": 11, "t": 52, "dir": "in", "event": "Cancel", "args": {"order": "o2"}}\n'
        self.c.write("log.jsonl", "".join(lines[6:11]) + last)
        self.assertEqual(self.go("monitor", "place_order.goethe", "log.jsonl")["evidence"]["statements"], ["L1"])
        self.assertEqual(sorted(self.monitored("PlaceOrder")), ["A1", "L1"])
        self.assertEqual(self.audited("place_order.goethe"), ({"A1": "unmet", "L1": "met"}, [VOID % "A1"]))


if __name__ == "__main__":
    unittest.main()
