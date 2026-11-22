"""문서 승인 구현. 시험 자료다(C-06). 진술 approve_doc.goethe 와 별개로 쓴 평범한 코드이며, 검사기를 참조하지 않는다.

검사기가 요구하는 접점은 세 가지다.
  Service(world)              world["entities"]["Document"] = {id: {범위 파일에 적은 필드}}
  handle(event, document_id)  내보낸 사건의 목록을 돌려준다
  observe()                   {"Document.state": {id: 상태}}
"""


class Service:
    def __init__(self, world):
        self.docs = {did: {"state": "Draft", "requested": False, "answered": 0, "timeouts": 0}
                     for did in world["entities"]["Document"]}

    def observe(self):
        return {"Document.state": {did: d["state"] for did, d in self.docs.items()}}

    def handle(self, event, did):
        d = self.docs[did]
        # 가정 A1 과 타이머 T1: 검토 요청 뒤에, 한 번만. 깨지면 버리고 Alert.
        if event in ("Approve", "Reject"):
            if not d["requested"] or d["answered"] >= 1:
                return [("Alert", did)]
            d["answered"] += 1
        if event == "ReviewTimeout":
            if not d["requested"] or d["timeouts"] >= 1:
                return [("Alert", did)]
            d["timeouts"] += 1
        if d["state"] == "Draft" and event == "Submit":
            d["state"], d["requested"] = "InReview", True
            return [("ReviewRequested", did)]
        if d["state"] == "InReview":
            if event == "Approve":
                d["state"] = "Approved"
                return [("DocumentApproved", did)]
            if event in ("Reject", "ReviewTimeout"):
                d["state"] = "Rejected"
                return [("DocumentRejected", did)]
        return []
