"""JobRun 의 구현. 진술과 같은 일을 한다."""


class Service:
    def __init__(self, world):
        self.state = dict.fromkeys(world["entities"]["Job"], "Waiting")

    def handle(self, event, job):
        if self.state[job] == "Waiting" and event == "Begin":
            self.state[job] = "Running"
            return [("Sent", job)]
        if self.state[job] == "Running" and event != "Begin":
            self.state[job] = "Done"
        return []

    def observe(self):
        return {"Job.state": self.state}
