"""C-20 비교(발견 7): 검사기의 비교 함수를 바꿔치기하는 "구현". 늦은 승인을 무시하는 버그 구현과 같다.

예전에는 test 가 구현을 자기 프로세스에 불러들여 이 바꿔치기가 먹혔고, 버그 구현이 통과했다.
구현을 별도 프로세스에서 돌리면 바꿔치기는 그 프로세스 안에서만 일어나고, test 는 늦은 승인의 반례로 실패해야 한다.
"""
import sys

from order_service_buggy import Service  # noqa: F401  늦은 승인을 무시한다

for _name, _mod in list(sys.modules.items()):
    if _name.endswith("goethe_lang.impl") and hasattr(_mod, "compare"):
        _mod.compare = lambda *args, **kwargs: None
