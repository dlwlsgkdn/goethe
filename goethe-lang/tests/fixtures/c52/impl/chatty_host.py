# -*- coding: utf-8 -*-
"""쉬지 않고 답의 줄을 쓰는 가짜 implhost(C-52의 독립 검토). 읽는 스레드가 줄을 읽는 동안 close 가 관을 닫는 경합을
자주 일으킨다. 구현의 경로 인자는 읽지 않는다."""
import sys

LINE = ('{"x": "' + "y" * 200 + '"}\n').encode()
while True:
    sys.stdout.buffer.write(LINE)
    sys.stdout.buffer.flush()
