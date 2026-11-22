# -*- coding: utf-8 -*-
"""실험 1: 데모 9단계를 한 작업(폴더 하나)으로 돌려 demo_output.txt 와 대조.
실험 2: Traceback 이 나는 입력을 (함수, 예외) 쌍으로 분류.
실험 3: 한 프로세스 재사용 뒤 sys.path, sys.modules 누적 여부."""
import os
import re
import sys

sys.dont_write_bytecode = True  # 저장소로 옮기며 더함: research/ 안에 __pycache__ 를 남기지 않는다
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runner  # noqa: E402

F = runner.example_files()
DEMO = [["check", "place_order.goethe"], ["check", "place_order_missing_row.goethe"],
        ["test", "place_order.goethe", "--impl", "order_service.py"],
        ["test", "place_order.goethe", "--impl", "order_service_buggy.py"],
        ["questions", "place_order.goethe"], ["diff", "place_order.goethe", "place_order_v2.goethe"],
        ["monitor", "place_order.goethe", "log_ok.jsonl"], ["monitor", "place_order.goethe", "log_late.jsonl"],
        ["audit", "place_order.goethe"]]

# demo_output.txt 를 명령별 블록으로 나눈다 (구분선과 $ 줄은 run_demo.sh 가 찍는다)
demo = open(os.path.join(runner.BASE, "demo_output.txt"), encoding="utf-8").read()
blocks = re.split(r"\n═+\n[^\n]*\n\$ python3 goethe\.py [^\n]*\n═+\n", "\n" + demo.lstrip("\n"))[1:]
golden = []
for b in blocks:
    m = re.search(r"\(종료 코드 (\d+)\)\n?$", b)
    golden.append((b[:m.start()], int(m.group(1))))

path0, mods0 = len(sys.path), len(sys.modules)
res = runner.run(F, DEMO)
same = sum(1 for r, (txt, code) in zip(res, golden) if r["stdout"] == txt and r["exit"] == code)
print("실험 1: 데모 9단계, 한 폴더, 한 프로세스 → 출력과 종료 코드 동일 %d/9" % same)
print("        걸린 시간(ms):", [r["ms"] for r in res])
res2 = runner.run(F, DEMO)
print("        두 번째 작업도 동일:", sum(1 for r, (t, c) in zip(res2, golden) if r["stdout"] == t and r["exit"] == c), "/9")
print("실험 3: sys.path %d → %d, sys.modules %d → %d" % (path0, len(sys.path), mods0, len(sys.modules)))


def variant(name, old, new, count=1):
    f = dict(F)
    assert old in f[name], (name, old)
    f[name] = f[name].replace(old, new, count)
    return f


po = F["place_order.goethe"]
cases = {
    "F01 빈 기능 파일": (dict(F, **{"place_order.goethe": ""}), ["check", "place_order.goethe"]),
    "F02 첫 줄 누락": (dict(F, **{"place_order.goethe": po.split("\n", 1)[1]}), ["check", "place_order.goethe"]),
    "F05 첫 줄 앞 빈 줄": (dict(F, **{"place_order.goethe": "\n" + po}), ["check", "place_order.goethe"]),
    "T02 표 2칸": (variant("place_order.goethe", "| 7  | AwaitingPayment | Submit                                           | ignored |", "| 7  | AwaitingPayment |"), ["check", "place_order.goethe"]),
    "T10 행 번호 8a": (variant("place_order.goethe", "| 8  | Paid ", "| 8a | Paid "), ["check", "place_order.goethe"]),
    "E05 타입 불일치": (variant("place_order.goethe", "stock.reserved at most stock.on_hand", "stock.sku at most stock.on_hand"), ["check", "place_order.goethe"]),
    "E10 timer 콜론 누락": (variant("place_order.goethe", "timer T1 : PaymentTimeout:", "timer T1  PaymentTimeout"), ["check", "place_order.goethe"]),
    "X03 trace 의 없는 주문": (variant("place_order.goethe", "E1  trace: Submit(o1)", "E1  trace: Submit(o9)"), ["check", "place_order.goethe"]),
    "V03 define 괄호 없음": (variant("commerce.goethe", "define available(stock) : Count", "define available : Count"), ["check", "place_order.goethe"]),
    "V07 entity 이름 없음": (variant("commerce.goethe", "entity Stock", "entity"), ["check", "place_order.goethe"]),
    "V11 자기 호출 define": (variant("commerce.goethe", "is stock.on_hand - stock.reserved", "is available(stock) - stock.reserved"), ["check", "place_order.goethe"]),
    "g1 entity Ticket": (variant("commerce.goethe", "entity Order\n", "entity Ticket\n"), ["check", "place_order.goethe"]),
    "O01 on_hand 오타": (variant("small.world", "stock A: on_hand 3", "stock A: onhand 3"), ["check", "place_order.goethe"]),
    "O03 world 이름 없음": (variant("small.world", "world small", "world"), ["check", "place_order.goethe"]),
    "O04 빈 world": (dict(F, **{"small.world": ""}), ["check", "place_order.goethe"]),
    "O05 world 없음": ({k: v for k, v in F.items() if k != "small.world"}, ["check", "place_order.goethe"]),
    "O06 없는 재고 Z": (variant("small.world", "order o2: A x 1", "order o2: Z x 1"), ["check", "place_order.goethe"]),
    "f4 줄 없는 주문": (variant("small.world", "order o2: A x 1", "order o2:"), ["check", "place_order.goethe"]),
    "C01 모르는 명령": (F, ["chek", "place_order.goethe"]),
    "S01 절 이름 오타": (variant("place_order.goethe", "\nassumes\n", "\nasumes\n"), ["check", "place_order.goethe"]),
}
print("실험 2: (분류) 종료 코드 / 충돌 자리")
pairs = set()
for name, (files, argv) in cases.items():
    r = runner.run(files, [argv])[0]
    if r["crash"]:
        c = r["crash"]
        pairs.add((c["where"], c["type"]))
        print("  %-22s 충돌 %s @ %s:%d  인자=%r  (앞서 나온 출력 %d줄)" % (
            name, c["type"], c["where"], c["line"], c["arg"], r["stdout"].count("\n")))
    else:
        last = (r["stdout"].strip().split("\n") or [""])[-1][:70]
        print("  %-22s 종료 %s  %s%s" % (name, r["exit"], last, "  [stderr %d자]" % len(r["stderr"]) if r["stderr"] else ""))
print("  서로 다른 (함수, 예외) 쌍 %d개: %s" % (len(pairs), sorted(pairs)))
after = runner.run(F, [DEMO[0]])[0]
print("  충돌 %d건 뒤 같은 프로세스의 check: 종료 %s, 출력 동일 %s" % (
    len(pairs), after["exit"], after["stdout"] == golden[0][0]))
