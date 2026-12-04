"""최댓값과 정렬 구현(우회본). 항목마다 오름차순 순위를 매긴다. 검사기를 참조하지 않는다."""


class Service:
    def __init__(self, world):
        ents = world["entities"]
        self.rank = {i: 0 for i in ents.get("Item", {})}
        self.jobs = {j: {"entries": list(v["entries"]), "max": 0, "state": "Ready"}
                     for j, v in ents.get("Job", {}).items()}

    def handle(self, event, j):
        job = self.jobs[j]
        if event != "Process" or job["state"] != "Ready":
            return []
        values = [value for _, value in job["entries"]]
        job["max"] = max(values[:-1]) if len(values) > 1 else values[0]   # 결함: 마지막 항목을 보지 않음
        job["state"] = "Done"
        out = [("MaxFound", j)]
        for item, value in job["entries"]:
            self.rank[item] = 1 + sum(1 for v in values if v < value)
            out.append(("Ranked", j, item, value))
        return out

    def observe(self):
        return {"Job.state": {k: v["state"] for k, v in self.jobs.items()},
                "Job.max": {k: v["max"] for k, v in self.jobs.items()},
                "Item.rank": dict(self.rank)}
