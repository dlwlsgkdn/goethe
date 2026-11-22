"""문서 승인 구현의 결함판. 시험 자료다(C-06). 검토 시간이 끝나면 반려하지 않고 승인한다."""
from document_service import Service as _Base


class Service(_Base):
    def handle(self, event, did):
        d = self.docs[did]
        if event == "ReviewTimeout" and d["state"] == "InReview" and d["timeouts"] == 0:
            d["timeouts"] += 1
            d["state"] = "Approved"
            return [("DocumentApproved", did)]
        return super().handle(event, did)
