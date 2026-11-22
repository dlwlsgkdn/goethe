# -*- coding: utf-8 -*-
"""검사기가 내는 오류 두 가지.

GoetheError: 입력을 해석하거나 평가하지 못함. 명령줄에서 '오류: …' 한 줄과 종료 코드 2가 된다(cli).
WDViolation: 잘 정의되지 않은 산술(뺄셈이 음수가 됨). 탐색이 잡아 '잘 정의되지 않음'으로 보고한다.
"""


class GoetheError(Exception):
    pass


class WDViolation(Exception):
    """잘 정의되지 않은 산술 (Count가 음수가 됨)."""
