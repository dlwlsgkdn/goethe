"""DipBucket 의 구현. 표대로 돈다. I1(물에 담근 횟수는 세 번까지)이 깨지는 것은 진술의 잘못이라 구현이 막지 않는다."""


class Service:
    def __init__(self, world):
        self.buckets = dict.fromkeys(world["entities"]["Bucket"], "Up")

    def observe(self):
        return {"Bucket.state": dict(self.buckets)}

    def handle(self, event, bucket):
        up = self.buckets[bucket] == "Up"
        self.buckets[bucket] = "Down" if up else "Up"
        return [("Dipped", bucket)] if up else []
