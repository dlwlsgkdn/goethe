# -*- coding: utf-8 -*-
"""명령줄: 명령 이름을 각 모듈의 명령 함수에 잇는다. 인자 해석은 prototype/goethe.py 가 한다.

명령마다 두 함수가 있다. run_X(args) 는 결과(result 의 꼴)를 만들고 아무것도 찍지 않으며,
print_X(res) 는 그 결과를 사람이 읽는 글로 찍는다. --json 을 주면 결과를 그대로 JSON 으로 찍는다.
검사기 오류(GoetheError)는 결과의 errors 에 들어가고, 사람용 출력에서는 '오류: …' 줄과 종료 코드 2가 된다.
"""
import json

from .check import print_check, run_check
from .diff import print_diff, run_diff
from .evidence import print_audit, run_audit
from .impl import print_test, run_test
from .monitor import print_monitor, run_monitor
from .questions import print_questions, run_questions
from .result import print_errors, print_warnings


COMMANDS = {"check": (run_check, print_check), "test": (run_test, print_test),
            "questions": (run_questions, print_questions), "diff": (run_diff, print_diff),
            "monitor": (run_monitor, print_monitor), "audit": (run_audit, print_audit)}


def execute(args):
    """goethe.py 가 해석한 인자로 명령 하나를 돌려 결과를 돌려준다. 아무것도 찍지 않는다."""
    return COMMANDS[args.cmd][0](args)


def show(res):
    """결과를 사람이 읽는 글로 찍는다. 명령이 도중에 멈췄으면 멈추기 전까지 찍고 '오류: …' 줄을 붙인다."""
    print_warnings(res)
    COMMANDS[res["command"]][1](res)
    print_errors(res)


def dumps(res):
    return json.dumps(res, ensure_ascii=False, indent=2)


def run(args):
    """명령 하나를 돌려 찍고 종료 코드를 돌려준다."""
    res = execute(args)
    if getattr(args, "json", False):
        print(dumps(res))
    else:
        show(res)
    return res["exit"]
