# -*- coding: utf-8 -*-
"""명령줄: 명령 이름을 각 모듈의 명령 함수에 잇는다. 인자 해석은 prototype/goethe.py 가 한다.

검사기 오류(GoetheError)는 여기서 '오류: …' 한 줄과 종료 코드 2로 바꾼다.
"""
from .check import cmd_check
from .diff import cmd_diff
from .errors import GoetheError
from .evidence import cmd_audit
from .impl import cmd_test
from .monitor import cmd_monitor
from .questions import cmd_questions


COMMANDS = {"check": cmd_check, "test": cmd_test, "questions": cmd_questions,
            "diff": cmd_diff, "monitor": cmd_monitor, "audit": cmd_audit}


def run(args):
    """goethe.py 가 해석한 인자로 명령 하나를 돌리고 종료 코드를 돌려준다."""
    try:
        return COMMANDS[args.cmd](args)
    except GoetheError as e:
        print(f"오류: {e}")
        return 2
