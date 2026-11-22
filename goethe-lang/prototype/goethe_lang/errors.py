# -*- coding: utf-8 -*-
"""검사기가 내는 오류 두 가지. 둘 다 레지스트리(registry)의 코드로 만든다.

GoetheError: 입력을 해석하거나 평가하지 못함. 명령줄에서 '오류: …' 줄과 종료 코드 2가 된다(cli).
  진단 하나 이상을 담는다(diagnostics). 자리(at)는 파일을 읽는 쪽이 나중에 채울 수 있다(locate).
WDViolation: 잘 정의되지 않은 산술(뺄셈이 음수가 됨). 탐색이 잡아 '잘 정의되지 않음'으로 보고한다.
"""
from .registry import Diagnostic, part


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
