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
  4. 책의 5장을 같은 세 폭으로 열어 도판 5-1 의 11행 번호(지우기 자리)를 실제로 누른 뒤, 스크롤 없이 달라진 판정 줄이
     보이는지, 쪽 전체의 가로 스크롤이 없는지 본다(10절 3단계 완료 조건 4). 1440px 에서는 맨 위 쪽의 첫 그리기가
     엔진을 받기 시작한 때(워커를 만든 때. Pyodide 의 요청은 그 뒤다)보다 먼저인지도 본다(3단계 조건 6의 앞부분).
     글꼴을 받은 뒤에 잰다(본명조는 swap 이라 받는 사이에 줄이 바뀔 수 있다. PG-05d).
  5. 책에서 방주의 라벨이 있는 쪽(5장, 6장, 부록 나)을 1024, 1440px 폭으로 열어 방주 상자(라벨 a.mn 과 살아 있는 도판의 안내 .side)가
     서로 겹치지 않고 창을 넘지 않는지 잰다(10절 4단계 완료 조건 3. PG-06b). 5장에는 방주의 견본(2행의 조건을 틀리게 고쳐
     한 행에 결과 넷이 몰리는 판. press/build.py 의 margin_specimen 이 그 자리에서 짓는다)을 넣고, 도판 5-1 은 11행과 7행을
     지운 교정 상태에서도 잰다.
  6. 책의 5장을 같은 세 폭으로 열어 글꼴 요청이 모두 같은 출처이고 전송 합계가 1.5MB(1,500,000바이트) 이하인지,
     본명조(Noto Serif KR)의 조각이 실제로 받아져 쓰이고 받지 못한 글꼴이 없는지 본다(3단계 조건 6의 나머지. PG-05d).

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


BOOK_PRINTED_JS = """() => document.querySelector('#fig-5-1 p.verdict').textContent"""

BOOK_PREPARE_JS = """async () => {
  const t = performance.now();
  while (!window.book) {
    if (performance.now() - t > 30000) throw new Error('30초 안에 window.book 이 생기지 않았습니다');
    await new Promise((r) => setTimeout(r, 50));
  }
  const b = document.querySelector('#fig-5-1 button.slot[data-slot="row11"]');
  b.scrollIntoView({block: 'center'});
  return true;
}"""

BOOK_DONE_JS = """() => window.book && window.book.state('5-1').state === 'proofed'"""

BOOK_MEASURE_JS = """() => {
  const el = document.querySelector('#fig-5-1 p.verdict');
  const v = el.getBoundingClientRect();
  return {top: v.top, bottom: v.bottom, h: innerHeight, w: innerWidth,
          scrollW: document.documentElement.scrollWidth, text: el.textContent};
}"""

BOOK_PAINT_JS = """async () => {
  document.getElementById('fig-5-1').scrollIntoView();
  const t = performance.now();
  while (!performance.getEntriesByName('book-engine-start')[0] && performance.now() - t < 15000) {
    await new Promise((r) => setTimeout(r, 50));
  }
  const m = performance.getEntriesByName('book-engine-start')[0];
  const p = performance.getEntriesByName('first-contentful-paint')[0];
  return {mark: m ? m.startTime : null, paint: p ? p.startTime : null};
}"""


def run_book_layout(browser, base):
    """5장의 도판 5-1 에서 11행을 지운 뒤 스크롤 없이 달라진 판정 줄이 보이는지 본다(3단계 조건 4)."""
    out = []
    for w, h in WIDTHS:
        name = f"책 폭 {w}px: 11행을 지운 뒤 달라진 판정 줄이 스크롤 없이 보인다"
        ctx = browser.new_context(viewport={"width": w, "height": h})
        try:
            page = ctx.new_page()
            page.goto(base + "ch05.html?selftest=1")
            if w == 1440:
                m = page.evaluate(BOOK_PAINT_JS)
                ok = m["mark"] is not None and m["paint"] is not None and m["paint"] < m["mark"]
                out.append({"name": "책: 첫 그리기가 엔진의 요청보다 먼저다 (맨 위 쪽)", "ok": ok,
                            "detail": f"first-contentful-paint {m['paint']}ms · 엔진을 받기 시작 {m['mark']}ms"})
            page.evaluate(FONTS_READY_JS)
            printed = page.evaluate(BOOK_PRINTED_JS)
            page.evaluate(BOOK_PREPARE_JS)
            page.click('#fig-5-1 button.slot[data-slot="row11"]')
            page.wait_for_function(BOOK_DONE_JS, timeout=120000, polling=200)
            m = page.evaluate(BOOK_MEASURE_JS)
            ok = m["top"] >= 0 and m["bottom"] <= m["h"] and m["scrollW"] <= m["w"] and m["text"] != printed
            out.append({"name": name, "ok": ok,
                        "detail": f"판정 줄 {m['top']:.0f}~{m['bottom']:.0f}px / 창 높이 {m['h']}px, 쪽 폭 {m['scrollW']}px · {printed} → {m['text']}"})
        except Exception as e:  # noqa: BLE001  한 폭의 실패가 나머지와 결과 파일을 막지 않게 한다
            out.append({"name": name, "ok": False, "detail": f"{type(e).__name__}: {e}"[:500]})
        finally:
            ctx.close()
    return out


# 방주 상자(설계 3.2절 "방주". 4단계 조건 3): 한 블록(도판, 부록 나의 단계) 안의 방주 요소(라벨 a.mn 과 살아 있는 도판의
# 안내 .side)끼리 상자가 겹치지 않고, 창의 오른쪽 끝을 넘지 않는지 잰다. 1px 의 반올림은 겹침으로 치지 않는다
MARGIN_JS = """(sel) => {
  const blocks = [...document.querySelectorAll(sel)];
  const out = {blocks: blocks.length, boxes: 0, overlaps: [], over: [], w: innerWidth, scrollW: document.documentElement.scrollWidth};
  for (const b of blocks) {
    const els = [...b.querySelectorAll('a.mn, .side')].filter((e) => e.getClientRects().length && getComputedStyle(e).visibility !== 'hidden');
    const rs = els.map((e) => ({e, r: e.getBoundingClientRect()}));
    out.boxes += rs.length;
    for (const {e, r} of rs) if (r.right > innerWidth + 0.5) out.over.push(`${b.id}: ${e.textContent.trim()} ${Math.round(r.right)}px`);
    for (let i = 0; i < rs.length; i++) for (let j = i + 1; j < rs.length; j++) {
      const a = rs[i].r, c = rs[j].r;
      const x = Math.min(a.right, c.right) - Math.max(a.left, c.left), y = Math.min(a.bottom, c.bottom) - Math.max(a.top, c.top);
      if (x > 1 && y > 1) out.overlaps.push(`${b.id}: '${rs[i].e.textContent.trim()}' / '${rs[j].e.textContent.trim()}'`);
    }
  }
  return out;
}"""

# 방주의 견본(조건 3의 견본: 2행의 조건을 틀리게 고쳐 한 행에 결과 넷이 몰리는 경우)을 5장의 도판 5-1 뒤에 넣는다.
# 견본은 책에 싣지 않으므로 빌드의 함수(press/build.py 의 margin_specimen)로 그 자리에서 짓는다
INSERT_JS = """(h) => { document.getElementById('fig-5-1').insertAdjacentHTML('afterend', h); return true; }"""
MARGIN_PAGES = [("ch05.html", "figure.plate"), ("ch06.html", "figure.plate"), ("appendix-b.html", "section.step")]   # 방주가 있는 쪽


def specimen_html():
    sys.path.insert(0, os.path.join(os.path.dirname(HERE), "press"))
    import build   # noqa: E402  검사기를 돌려 견본을 짓는다(표준 라이브러리만 쓴다)
    return build.margin_specimen()


def run_book_margins(browser, base):
    """책의 도판과 부록 나의 단계에서 방주 상자가 겹치지 않는지 1024, 1440px 에서 잰다(4단계 조건 3). 5장에는 방주의 견본을
    넣고, 도판 5-1 은 11행과 7행을 지운 교정 상태에서도 잰다(살아 있는 도판의 안내 .side 와 라벨이 함께 있다)."""
    out = []
    try:
        spec = specimen_html()
    except Exception as e:  # noqa: BLE001
        return [{"name": "방주의 견본 짓기", "ok": False, "detail": f"{type(e).__name__}: {e}"[:500]}]
    for w, h in WIDTHS[1:]:
        for page_name, sel in MARGIN_PAGES:
            name = f"방주 폭 {w}px: {page_name} 의 방주 상자가 겹치지 않는다" + (" (견본 포함)" if page_name == "ch05.html" else "")
            ctx = browser.new_context(viewport={"width": w, "height": h})
            try:
                page = ctx.new_page()
                page.goto(base + page_name + ("?selftest=1" if page_name == "ch05.html" else ""))
                page.evaluate(FONTS_READY_JS)
                if page_name == "ch05.html":
                    page.evaluate(INSERT_JS, spec)
                m = page.evaluate(MARGIN_JS, sel)
                states = [m]
                if page_name == "ch05.html":
                    page.evaluate(BOOK_PREPARE_JS)
                    for slot in ("row11", "row7"):
                        page.click(f'#fig-5-1 button.slot[data-slot="{slot}"]')
                        page.wait_for_function(BOOK_DONE_JS, timeout=120000, polling=200)
                        states.append(page.evaluate(MARGIN_JS, sel))
                ok = all(not x["overlaps"] and not x["over"] and x["scrollW"] <= x["w"] for x in states) and m["boxes"] > 0
                detail = " / ".join(f"블록 {x['blocks']}, 상자 {x['boxes']}, 쪽 폭 {x['scrollW']}px"
                                    + (f", 겹침 {x['overlaps'][:3]}" if x["overlaps"] else "")
                                    + (f", 넘침 {x['over'][:3]}" if x["over"] else "") for x in states)
                out.append({"name": name, "ok": ok, "detail": detail})
            except Exception as e:  # noqa: BLE001
                out.append({"name": name, "ok": False, "detail": f"{type(e).__name__}: {e}"[:500]})
            finally:
                ctx.close()
    return out


FONTS_READY_JS = """async () => { await document.fonts.ready; return true; }"""

# 쪽이 쓴 글꼴: 받은 @font-face 의 이름과 상태. 받지 않은 조각(unloaded)은 그 쪽에 그 조각의 글자가 없다는 뜻이다
FONT_FACES_JS = """async () => {
  await document.fonts.ready;
  const faces = [];
  document.fonts.forEach((f) => faces.push({family: f.family.replace(/["']/g, ''), status: f.status}));
  return faces;
}"""

FONT_LIMIT = 1500000   # 3단계 조건 6: 글꼴의 전송 합계 1.5MB 이하


def run_book_fonts(browser, base):
    """5장의 글꼴 요청이 모두 같은 출처이고 전송 합계가 1.5MB 이하인지 본다(3단계 조건 6의 나머지. PG-05d)."""
    out = []
    for w, h in WIDTHS:
        name = f"책 폭 {w}px: 글꼴 요청이 모두 같은 출처이고 전송 합계가 1.5MB 이하다"
        ctx = browser.new_context(viewport={"width": w, "height": h})
        try:
            page = ctx.new_page()
            fonts = []
            page.on("requestfinished", lambda r: fonts.append(r) if r.resource_type == "font" else None)
            failed = []
            page.on("requestfailed", lambda r: failed.append(r.url) if r.resource_type == "font" else None)
            page.goto(base + "ch05.html", wait_until="load")
            faces = page.evaluate(FONT_FACES_JS)
            page.wait_for_timeout(500)   # 마지막 응답의 requestfinished 가 들어오게 둔다
            sizes = [(r.url, r.sizes()) for r in fonts]
            total = sum(z["responseBodySize"] + z["responseHeadersSize"] for _, z in sizes)
            body = sum(z["responseBodySize"] for _, z in sizes)
            foreign = sorted({u for u, _ in sizes if not u.startswith(base)} | {u for u in failed if not u.startswith(base)})
            serif = [f for f in faces if f["family"] == "Noto Serif KR"]
            loaded = sum(1 for f in serif if f["status"] == "loaded")
            mono = [f["status"] for f in faces if f["family"] == "Goethe Mono"]
            errors = [f for f in faces if f["status"] == "error"]
            ok = not foreign and not failed and total <= FONT_LIMIT and loaded > 0 and "loaded" in mono and not errors
            names = sorted(u[len(base):] for u, _ in sizes if u.startswith(base))
            out.append({"name": name, "ok": ok,
                        "detail": (f"요청 {len(sizes)}개, 전송 {total:,}바이트(본문 {body:,}) / 한도 {FONT_LIMIT:,} · "
                                   f"본명조 조각 {loaded}/{len(serif)}개를 받음 · Goethe Mono {mono} · "
                                   f"다른 출처 {foreign or '없음'} · 받지 못함 {failed or '없음'}\n"
                                   + " ".join(n.replace("fonts/", "") for n in names))})
        except Exception as e:  # noqa: BLE001  한 폭의 실패가 나머지와 결과 파일을 막지 않게 한다
            out.append({"name": name, "ok": False, "detail": f"{type(e).__name__}: {e}"[:500]})
        finally:
            ctx.close()
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description="헤드리스 브라우저로 작업실과 책의 자체 검사를 돌립니다.")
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
                items += run_book_layout(browser, base)
            except Exception as e:  # noqa: BLE001
                items.append({"name": "책의 폭별 배치", "ok": False, "detail": f"{type(e).__name__}: {e}"[:500]})
            try:
                items += run_book_margins(browser, base)
            except Exception as e:  # noqa: BLE001
                items.append({"name": "책의 방주 상자", "ok": False, "detail": f"{type(e).__name__}: {e}"[:500]})
            try:
                items += run_book_fonts(browser, base)
            except Exception as e:  # noqa: BLE001
                items.append({"name": "책의 글꼴 요청", "ok": False, "detail": f"{type(e).__name__}: {e}"[:500]})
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
