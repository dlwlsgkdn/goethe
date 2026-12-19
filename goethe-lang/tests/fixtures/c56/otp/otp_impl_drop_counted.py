# -*- coding: utf-8 -*-
"""C-56의 시험 자료(평가 반복 12바퀴의 오류 2): 일회용 인증 코드(예제 58, docs/proposals/goethe-2-examples/otp/)의 틀린 구현.

타이머 T1 을 깨 drop 으로 버린 Expire 도 받은 횟수에 센다. 진술은 버린 사건을 세지 않으므로, 보내기 전에 온 Expire 를 버린 뒤
보내고 오는 Expire 를 이 구현은 다시 버린다(가장 짧은 반례는 Expire, Issue, Expire 의 사건 3개). 전수 대조는 탐색이 낸 상태에서
한 걸음씩이라 이 어긋남에 닿지 않고, 무작위 실행이 찾는다. 그 반례의 길이는 씨앗마다 다르다(--seed 1, 2, 3 에서 7, 9, 7개)."""


class Service:
    def __init__(self, world):
        ch = world["entities"]["Challenge"]
        self.state = {c: "Idle" for c in ch}
        self.secret = {c: f["secret"] for c, f in ch.items()}
        self.sent = {c: 0 for c in ch}
        self.expired = {c: 0 for c in ch}

    def handle(self, event, c, **values):
        s = self.state[c]
        if event == "Expire":
            ok = self.sent[c] >= 1 and self.expired[c] < 1
            self.expired[c] += 1          # 틀림: 버린 Expire 도 센다
            if not ok:
                return [("Stray", c)]
            if s in ("Fresh", "Warned"):
                self.state[c] = "Expired"
                return [("TimedOut", c)]
            return []
        if event == "Issue":
            if s == "Idle":
                self.state[c] = "Fresh"
                self.sent[c] += 1
                return [("Sent", c)]
            return []
        if event == "Submit":
            if s not in ("Fresh", "Warned"):
                return []
            if values["code"] == self.secret[c]:
                self.state[c] = "Verified"
                return [("Passed", c)]
            if s == "Fresh":
                self.state[c] = "Warned"
                return [("Mismatch", c)]
            self.state[c] = "Locked"
            return [("LockedOut", c)]
        return []

    def observe(self):
        return {"Challenge.state": dict(self.state)}
