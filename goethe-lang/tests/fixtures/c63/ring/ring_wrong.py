"""ring_once.goethe 의 틀린 구현. 가정이 깨진 걸음의 경보를 먼저 세고 그 횟수로 행을 고른다."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ring_right  # noqa: E402


class Service(ring_right.Service):
    COUNT_FIRST = True
