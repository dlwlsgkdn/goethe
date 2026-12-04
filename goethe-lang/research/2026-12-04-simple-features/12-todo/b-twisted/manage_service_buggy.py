"""할 일 목록 구현(우회본). 미리 둔 자리마다 상태와 바꾼 횟수를 둔다. 검사기를 참조하지 않는다."""


class Service:
    def __init__(self, world):
        self.t = {k: {"max": v["max_renames"], "renames": 0, "state": "Empty"}
                  for k, v in world["entities"].get("Item", {}).items()}

    def handle(self, event, k):
        t = self.t[k]
        s = t["state"]
        if event == "Add":
            if s == "Empty":
                t["state"] = "Open"
                return [("Added", k)]
            return [("Refused", k)]
        if s == "Empty":
            return [("Refused", k)]
        if event == "Rename":
            if t["renames"] < t["max"]:
                t["renames"] += 1
                return [("Renamed", k)]
            return [("Refused", k)]
        if event == "Complete":
            if s == "Open":
                t["state"] = "Done"
                return [("Completed", k)]
            return [("Refused", k)]
        if event == "Undo":
            # 결함: 열린 할 일을 되돌리면 완료로 만든다
            if s in ("Done", "Open"):
                t["state"] = "Open" if s == "Done" else "Done"
                return [("Reopened", k)]
            return [("Refused", k)]
        if event == "Delete":
            t["state"], t["renames"] = "Empty", 0
            return [("Deleted", k), ("RenamesCleared", k)]
        return []

    def observe(self):
        return {"Item.state": {k: t["state"] for k, t in self.t.items()},
                "Item.renames": {k: t["renames"] for k, t in self.t.items()}}
