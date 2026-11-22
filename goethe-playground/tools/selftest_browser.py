"""CI 의 selftest job 이 쓰는 구동기. 헤드리스 브라우저로 site/selftest.html 을 열어 결과를 받는다.

설계 8.4절의 selftest 다. 사이트를 찍는 빌드는 이 스크립트에도 Playwright 에도 기대지 않는다. 브라우저는
CI 의 대조에만 쓴다.

하는 일:
  1. site/ 를 python3 -m http.server 로 띄운다(빈 포트, 127.0.0.1).
  2. selftest.html?long=1 을 열고 document.documentElement.dataset.selftest 가 pass 나 fail 이 될 때까지 기다린다.
     작업실의 교정지를 네이티브 출력과 견주고, 들이기와 내려받기, 멈춤의 조판자 주, 30초 감시 장치를 본다.
  3. 작업실을 390, 1024, 1440px 폭으로 열어 [찍기]를 실제로 누른 뒤 스크롤 없이 판정 줄이 보이는지,
     쪽 전체의 가로 스크롤이 없는지 본다(10절 1단계 완료 조건 6).

쓰는 법 (Playwright 가 필요합니다. CI 는 판을 고정해 설치합니다):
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


def run_layout(browser, base):
    out = []
    for w, h in WIDTHS:
        ctx = browser.new_context(viewport={"width": w, "height": h})
        page = ctx.new_page()
        page.goto(base + "workshop.html?selftest=1")
        page.evaluate(LAYOUT_JS)
        page.click("#btn-print")
        page.wait_for_function("document.getElementById('verdict').textContent.includes('질문')", timeout=120000)
        m = page.evaluate(MEASURE_JS)
        ok = m["top"] >= 0 and m["bottom"] <= m["h"] and m["scrollW"] <= m["w"]
        out.append({"name": f"폭 {w}px: [찍기] 뒤 판정 줄이 스크롤 없이 보인다", "ok": ok,
                    "detail": f"판정 줄 {m['top']:.0f}~{m['bottom']:.0f}px / 창 높이 {m['h']}px, 쪽 폭 {m['scrollW']}px · {m['text']}"})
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
    with serve() as base, sync_playwright() as p:
        kind = getattr(p, args.browser)
        try:
            browser = kind.launch(channel=args.channel) if args.channel else kind.launch()
        except Exception as e:  # noqa: BLE001
            print(f"브라우저를 띄우지 못했습니다: {e}")
            return 2
        info = f"{args.browser}{' (' + args.channel + ')' if args.channel else ''} {browser.version}"
        page = browser.new_page()
        result = run_selftest(page, base, not args.short)
        items = list(result["items"]) + run_layout(browser, base)
        browser.close()
    failed = [i for i in items if not i["ok"]]
    print(f"브라우저: {info}")
    for i in items:
        print(f"  {'통과' if i['ok'] else '실패'}  {i['name']}")
        if not i["ok"] or "ms" in (i.get("detail") or ""):
            for line in (i.get("detail") or "").splitlines():
                print(f"        {line}")
    print(f"\n{'모두 통과했습니다' if not failed else f'실패 {len(failed)}개'} ({len(items)}개).")
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump({"browser": info, "items": items}, fh, ensure_ascii=False, indent=2)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
