# -*- coding: utf-8 -*-
"""검사기가 내는 오류 두 가지. 둘 다 레지스트리(registry)의 코드로 만든다.

GoetheError: 입력을 해석하거나 평가하지 못함. 명령줄에서 '오류: …' 줄과 종료 코드 2가 된다(cli).
  진단 하나 이상을 담는다(diagnostics). 자리(at)는 파일을 읽는 쪽이 나중에 채울 수 있다(locate).
WDViolation: 잘 정의되지 않은 산술(뺄셈이 음수가 됨). 탐색이 잡아 '잘 정의되지 않음'으로 보고한다.
"""
import re

from .registry import Diagnostic, part

MAX_DIGITS = 4300   # 파일에 적은 정수의 자릿수의 상한(whole)


class GoetheError(Exception):
    def __init__(self, code, at=None, **params):
        self.diagnostics = [Diagnostic(code, at, **params)]
        super().__init__(self.diagnostics[0].message)

    @classmethod
    def collect(cls, errors):
        """여러 GoetheError 를 하나로 묶는다. 사람용 출력은 진단마다 '오류: …' 한 줄이다."""
        e = cls.__new__(cls)
        e.diagnostics = [d for err in errors for d in err.diagnostics]
        Exception.__init__(e, e.diagnostics[0].message)
        return e

    def locate(self, **at):
        """아직 비어 있는 자리 칸만 채운다. 안쪽에서 더 정확한 자리를 이미 채웠으면 그것을 둔다."""
        for d in self.diagnostics:
            for k, v in at.items():
                if d.at.get(k) is None:
                    d.at[k] = v
        return self

    @property
    def code(self):
        return self.diagnostics[0].code


class WDViolation(Exception):
    """잘 정의되지 않은 산술 (Count가 음수가 됨). 문안은 레지스트리 'negative' 의 조각이다."""

    def __init__(self, piece, **params):
        super().__init__(part("negative", piece, **params))


def glued(text, words):
    """글 text 가 앞말 words 로 시작하는데 그 뒤에 이름이 빈칸 없이 붙었는가: one offline, requireschecked, impossible sinceA1,
    handled byKiosk. 예전에는 앞말만 떼고 나머지를 값이나 이름으로 읽었다(결정 451의 1, C-85). 이름은 글자, 숫자, 밑줄, 점, 붙임표로 시작하는 것으로 본다."""
    return re.match(re.escape(words) + r"[\w.-]", text) is not None


def whole(text, at=None):
    """글로 적은 정수 text 를 수로. 자릿수가 MAX_DIGITS 를 넘으면 자리 at 의 number-digits 오류다(없으면 부르는 쪽이 채움).

    Python 은 3.10.7 부터 4300자리를 넘는 글을 정수로 바꾸지 않는다(ValueError). 예전에는 어휘, 범위, 기능, 함수, 결정표에 그런 수를
    적으면 Traceback 으로 멈췄다(평가 반복 17바퀴의 오류 1, C-63). 상한이 없는 Python 에서도 같은 판정이 되게 여기서 센다."""
    digits = len(text) - text.startswith("-")
    if digits > MAX_DIGITS:
        raise GoetheError("number-digits", at, digits=digits, most=MAX_DIGITS)
    return int(text)
