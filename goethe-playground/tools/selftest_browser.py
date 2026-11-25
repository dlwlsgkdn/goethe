"""브라우저 selftest 의 구동기. 헤드리스 브라우저로 site/selftest.html 을 열어 결과를 받는다.

설계 8.4절의 selftest 다. 사이트를 찍는 빌드는 이 스크립트에도 Playwright 에도 기대지 않는다. 브라우저는
검사의 대조에만 쓴다. 로컬에서는 scripts/check.sh --full 이 Playwright 가 있는 Python 을 찾으면 이 스크립트를
돌리고, GitHub Actions 에서는 ci.yml 의 goethe-playground-selftest 가 주 1회 예약과 손으로 시작할 때 돌린다.
PR 마다는 돌지 않는다(최상위 CONVENTIONS.md 의 "검사").

하는 일:
  1. site/ 를 python3 -m http.server 로 띄운다(빈 포트, 127.0.0.1).
  2. selftest.html?long=1 을 열고 document.documentElement.dataset.selftest 가 pass 나 fail 이 될 때까지 기다린다.
     작업실의 교정지를 네이티브 출력과 견주고, 들이기와 내려받기, 멈춤의 조판자 주, 30초 감시 장치를 본다.
  3. 작업실을 390, 1024, 1440px 폭으로 열어 [찍기]를 실제로 누른 뒤 스크롤 없이 판정 줄이 보이는지,
     쪽 전체의 가로 스크롤이 없는지 본다(10절 1단계 완료 조건 6).

쓰는 법 (Playwright 가 필요합니다. Actions 의 작업은 판을 고정해 설치합니다):
    pip install playwright==1.59.0 && python3 -m playwright install --with-deps chromium
    python3 goethe-playground/tools/selftest_browser.py [--browser chromium|firefox|webkit] [--channel chrome] [--short]

하나라도 실패하면 1 로, 브라우저를 띄우지 못하면 2 로 끝난다.
"""
import argparse
import contextlib
import json
import os
import socket
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(os.path.dirname(HERE), "site")
WIDTHS = [(390, 844), (1024, 768), (1440, 900)]


def free_port():
    with contextlib.closing(socket.socket()) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@contextlib.contextmanager
def serve():
    port = free_port()
    p = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1", "--directory", SITE],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(50):
            with contextlib.closing(socket.socket()) as s:
                if s.connect_ex(("127.0.0.1", port)) == 0:
                    break
            time.sleep(0.1)
        yield f"http://127.0.0.1:{port}/"
    finally:
        p.terminate()
        p.wait(timeout=10)


def run_selftest(page, base, long):
    page.goto(base + "selftest.html" + ("?long=1" if long else ""))
    page.wait_for_function("document.documentElement.dataset.selftest", timeout=8 * 60 * 1000, polling=1000)
    return page.evaluate("window.selftestResult")


LAYOUT_JS = """async () => {
  await window.workshop.started;
  await window.workshop.ready();
  const b = document.getElementById('btn-print');
  b.scrollIntoView({block: 'center'});
  return true;
}"""

MEASURE_JS = """() => {
  const v = document.getElementById('verdict').getBoundingClientRect();
  return {top: v.top, bottom: v.bottom, h: innerHeight, w: innerWidth,
          scrollW: document.documentElement.scrollWidth, text: document.getElementById('verdict').textContent};
}"""


# 엔진이 쉬고(도는 작업도 기다리는 작업도 없고) 판정 줄이 결과를 보일 때까지 기다린다.
# questions 가 [찍기]에 이어 도는지는 기계의 빠르기에 달렸으므로 기다리는 조건에 넣지 않는다.
IDLE_JS = """() => {
  const e = window.workshop.state().engine;
  return e && !e.current && !e.pending && document.getElementById('verdict').textContent.startsWith('결과:');
}"""


def run_layout(browser, base):
    out = []
    for w, h in WIDTHS:
        name = f"폭 {w}px: [찍기] 뒤 판정 줄이 스크롤 없이 보인다"
        ctx = browser.new_context(viewport={"width": w, "height": h})
        try:
            page = ctx.new_page()
            page.goto(base + "workshop.html?selftest=1")
            page.evaluate(LAYOUT_JS)
            page.click("#btn-print")
            page.wait_for_function(IDLE_JS, timeout=120000, polling=200)
            m = page.evaluate(MEASURE_JS)
            ok = m["top"] >= 0 and m["bottom"] <= m["h"] and m["scrollW"] <= m["w"]
            out.append({"name": name, "ok": ok,
                        "detail": f"판정 줄 {m['top']:.0f}~{m['bottom']:.0f}px / 창 높이 {m['h']}px, 쪽 폭 {m['scrollW']}px · {m['text']}"})
        except Exception as e:  # noqa: BLE001  한 폭의 실패가 나머지와 결과 파일을 막지 않게 한다
            out.append({"name": name, "ok": False, "detail": f"{type(e).__name__}: {e}"[:500]})
        finally:
            ctx.close()
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description="헤드리스 브라우저로 작업실의 자체 검사를 돌립니다.")
    ap.add_argument("--browser", default="chromium", choices=["chromium", "firefox", "webkit"])
    ap.add_argument("--channel", default=None, help="chromium 의 채널 (예: chrome). 주지 않으면 Playwright 의 브라우저를 씁니다.")
    ap.add_argument("--short", action="store_true", help="30초 감시 장치를 건너뜁니다.")
    ap.add_argument("--out", default=None, help="결과를 JSON 으로 쓸 경로")
    args = ap.parse_args(argv)
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("Playwright 가 없습니다. pip install playwright==1.59.0 && python3 -m playwright install chromium 을 먼저 돌려 주십시오.")
        return 2
    items, info = [], args.browser
    code = 0
    try:
        with serve() as base, sync_playwright() as p:
            kind = getattr(p, args.browser)
            try:
                browser = kind.launch(channel=args.channel) if args.channel else kind.launch()
            except Exception as e:  # noqa: BLE001
                print(f"브라우저를 띄우지 못했습니다: {e}")
                items.append({"name": "브라우저 띄우기", "ok": False, "detail": str(e)[:500]})
                return 2
            info = f"{args.browser}{' (' + args.channel + ')' if args.channel else ''} {browser.version}"
            page = browser.new_page()
            try:
                result = run_selftest(page, base, not args.short)
                items += list(result["items"])
            except Exception as e:  # noqa: BLE001  렌더러가 죽어도 모은 데까지는 남긴다
                try:
                    got = page.evaluate("window.selftestResult && window.selftestResult.items") or []
                except Exception:  # noqa: BLE001
                    got = []
                items += list(got) + [{"name": "자체 검사가 끝나지 않았습니다", "ok": False, "detail": f"{type(e).__name__}: {e}"[:500]}]
            try:
                items += run_layout(browser, base)
            except Exception as e:  # noqa: BLE001
                items.append({"name": "폭별 배치", "ok": False, "detail": f"{type(e).__name__}: {e}"[:500]})
            try:
                browser.close()
            except Exception:  # noqa: BLE001
                pass
    finally:
        failed = [i for i in items if not i["ok"] and not i.get("advisory") and not i.get("skipped")]
        over = [i for i in items if not i["ok"] and i.get("advisory")]
        print(f"브라우저: {info}")
        for i in items:
            mark = "건너뜀" if i.get("skipped") else "통과" if i["ok"] else ("기준 넘음" if i.get("advisory") else "실패")
            print(f"  {mark}  {i['name']}")
            if not i["ok"] or "ms" in (i.get("detail") or ""):
                for line in (i.get("detail") or "").splitlines():
                    print(f"        {line}")
        tail = "" if not over else f" 측정 {len(over)}개가 기준을 넘었습니다(실패로 치지 않습니다)."
        print(f"\n{'모두 통과했습니다' if not failed else f'실패 {len(failed)}개'} ({len(items)}개).{tail}")
        if args.out:
            with open(args.out, "w", encoding="utf-8") as fh:
                json.dump({"browser": info, "items": items}, fh, ensure_ascii=False, indent=2)
        code = 1 if failed or not items else code
    return code


if __name__ == "__main__":
    sys.exit(main())
