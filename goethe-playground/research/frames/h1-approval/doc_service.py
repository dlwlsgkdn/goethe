"""문서 승인 구현. 검사기 접점(Service(world), handle, observe)에 맞춘 것."""
class Service:
    def __init__(self, world):
        self.docs = {d: {"state": "Draft", "requested": False, "answered": False, "timed": False}
                     for d in world["orders"]}
    def observe(self):
        return {"order_state": {d: x["state"] for d, x in self.docs.items()}, "reserved": {}}
    def handle(self, event, doc_id):
        d = self.docs[doc_id]
        if event == "Submit":
            if d["state"] == "Draft":
                d["state"], d["requested"] = "InReview", True
                return [("ReviewRequested", doc_id)]
            return []
        if event in ("Approve", "Reject"):
            if not d["requested"] or d["answered"]:
                return [("Alert", doc_id)]
            d["answered"] = True
            if d["state"] == "InReview":
                d["state"] = "Approved" if event == "Approve" else "Rejected"
                return [("DocumentApproved" if event == "Approve" else "DocumentRejected", doc_id)]
            return []
        if event == "ReviewTimeout":
            if not d["requested"] or d["timed"]:
                return [("Alert", doc_id)]
            d["timed"] = True
            if d["state"] == "InReview":
                d["state"] = "Rejected"
                return [("DocumentRejected", doc_id)]
            return []
