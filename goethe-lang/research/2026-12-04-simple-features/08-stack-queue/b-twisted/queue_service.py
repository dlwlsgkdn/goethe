"""큐 구현(우회본). 실제로 값을 줄 세운다. 검사기를 참조하지 않는다."""
from collections import deque


class Service:
    def __init__(self, world):
        self.q = {k: {"cap": v["capacity"], "items": deque(), "next": 1, "last": None}
                  for k, v in world["entities"].get("Queue", {}).items()}

    def handle(self, event, k):
        q = self.q[k]
        if event == "Enqueue":
            if len(q["items"]) < q["cap"]:
                q["items"].append(q["next"])
                q["next"] += 1
                return [("Enqueued", k)]
            return [("EnqueueRefused", k)]
        if event == "Dequeue":
            if q["items"]:
                q["last"] = q["items"].popleft()
                return [("Dequeued", k)]
            return [("DequeueRefused", k)]
        return []

    def observe(self):
        return {"Queue.state": {k: "Open" for k in self.q},
                "Queue.size": {k: len(q["items"]) for k, q in self.q.items()}}
