# -*- coding: utf-8 -*-
"""C-100 의 시험: 평가 반복 38바퀴의 발견.

38-2: 탐색이 한 번도 견주지 않은 불변식이 실제 횟수로 깨지면, check 는 "탐색에서는 성립했지만"이라고 하지 않고 견주지 않았다고 한다.
고정 자료는 fixtures/c100/porch 다. 여닫이 하나를 두드리고(Rap) 들어 올린다(Lift). 탐색은 두드린 횟수를 3에서 멈춰 센다.

  cd goethe-lang
  python3 -m unittest tests.test_c100_review_loop_38
"""
import os
import unittest

from tests.test_c42_review_fixes import read
from tests.test_c94_review_loop_32 import folder

HERE = os.path.dirname(os.path.abspath(__file__))
FOUR = "whenever (count of Rap(hatch)) at least 4: "
HELD, NEVER = "탐색에서는 성립했지만", "탐색에서는 견주지 않았고"
NONE = "이 범위에서는 whenever 의 조건이 참인 때가 없었습니다"


class UncomparedInvariantTest(unittest.TestCase):
    def notes(self, *invariants):
        """불변식마다 (실제 횟수로 깨진다는 주의의 꼴과 말과 시나리오의 길이, 견주지 않았다는 주의가 있는가, checked 를 남겼는가)."""
        c = folder(self, "porch", "c100")
        text = read(c.path("hear_raps.goethe"))
        head, rest = text.split("always\n", 1)
        body = "".join(f"  I{n}  for every hatch in hatchs: {inv}\n      requires checked\n" for n, inv in enumerate(invariants, 1))
        c.write("hear_raps.goethe", head + "always\n" + body + "\nwithin" + rest.split("\nwithin", 1)[1])
        res = c.run("check", "hear_raps.goethe", "--world", "porch.world")
        self.assertEqual(res["exit"], 0, res)
        out = {f"I{n}": [None, False, f"I{n}" in res["evidence"]["statements"]] for n in range(1, len(invariants) + 1)}
        for d in res["diagnostics"]:
            if d["code"] == "saturated" and d["params"].get("form", "").startswith("invariant"):
                said = [w for w in (HELD, NEVER) if w in d["message"]]
                out[d["params"]["id"]][0] = (d["params"]["form"], *said, len(d["trace"]))
            elif d["code"] == "statement-uncompared":
                self.assertIn(NONE, d["message"])
                out[d["location"]["statement"]][1] = True
        return [tuple(out[k]) for k in sorted(out)]

    def test_an_invariant_that_the_exploration_never_compared(self):
        self.assertEqual(self.notes(FOUR + "hatch.open equals 1"), [(("invariant-uncompared", NEVER, 4), True, False)])

    def test_the_others_are_told_as_before(self):
        """견준 불변식은 전처럼 성립했다고 하고, 실제 횟수로도 깨지지 않는 것은 이 주의가 없다."""
        self.assertEqual(self.notes("(count of Rap(hatch)) less than 5", FOUR + "hatch.open at most 1",
                                    "whenever (count of Rap(hatch)) at least 3: (count of Rap(hatch)) less than 5", "hatch.open at most 1"),
                         [(("invariant", HELD, 5), False, True), (None, True, False), (("invariant", HELD, 5), False, True), (None, False, True)])

    def test_each_invariant_by_itself(self):
        """한 기능에 둘이 함께 있어도 저마다의 말이다."""
        self.assertEqual(self.notes("(count of Rap(hatch)) less than 5", FOUR + "hatch.open equals 1"),
                         [(("invariant", HELD, 5), False, True), (("invariant-uncompared", NEVER, 4), True, False)])

    def test_the_guide_quotes_the_words(self):
        said = read(os.path.join(HERE, "..", "docs", "guide-human.md"))
        self.assertIn(HELD, said)
        self.assertIn('"성립했지만" 대신 "견주지 않았고"', said)


if __name__ == "__main__":
    unittest.main()
