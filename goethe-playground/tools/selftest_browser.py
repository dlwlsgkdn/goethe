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
     글꼴을 받은 뒤에 잰다(본문 글꼴과 픽셀 글꼴은 swap 이라 받는 사이에 줄이 바뀔 수 있다. PG-05d, PG-20).
  4의 둘. 영수증이 나오는 움직임(결정 271): 책의 5장과 작업실을 1440px 폭으로 열어, 쪽을 열 때는 움직임이 없고 새 결과
     (도판 5-1 의 11행 지우기, [찍기]) 뒤에 판정 줄과 교정지가 나오며 끝나면 clip-path 와 도는 움직임이 남지 않는지, 동작 줄이기
     에서는 돌지 않는지 본다.
  5. 책에서 방주의 라벨이 있는 쪽(5장, 6장, 부록 나)을 1024, 1440px 폭으로 열어 방주 상자(라벨 a.mn 과 살아 있는 도판의 안내 .side)가
     서로 겹치지 않고 창을 넘지 않는지 잰다(10절 4단계 완료 조건 3. PG-06b). 5장에는 방주의 견본(2행의 조건을 틀리게 고쳐
     한 행에 결과 넷이 몰리는 판. press/build.py 의 margin_specimen 이 그 자리에서 짓는다)을 넣고, 도판 5-1 은 11행과 7행을
     지운 교정 상태에서도 잰다.
  6. 책의 5장을 같은 세 폭으로 열어 글꼴 요청이 모두 같은 출처이고 전송 합계가 1.5MB(1,500,000바이트) 이하인지,
     본문 글꼴(IBM Plex Sans KR 의 굵기 300, 400, 500. 결정 270)의 조각과 영수증과 포인트의 픽셀 글꼴(Galmuri11)이 실제로 받아져
     쓰이고 받지 못한 글꼴이 없는지 본다(3단계 조건 6의 나머지. PG-05d, PG-20).
  7. 책의 쪽 모두를 320px 폭(과 200% 확대에 맞먹는 640px 폭, 판의 틀이 바뀌는 720px 폭, 영수증과 패널이 판면 밖으로 넓게 나가기
     시작하는 768px 폭. 결정 270)으로 열어 쪽 전체의 가로 스크롤이 없는지(표와 코드 블록
     안은 예외), 읽기 설정을 펼친 채로도 그런지 보고, 부록 가와 3장(도판 3-1. PG-06e)을 1024px 폭으로 열어 별지(기능 파일 전체의 조판)의 진술 단이 판면(612px) 이상이고 별지가 창을
     넘지 않는지 잰다(11장의 연습 5 의 전환 도판도 같은 별지다. PG-07c). 읽기 설정으로 고른 지면이 book.js 없이 쪽 머리의 짧은 스크립트만으로 드는지 본다. 쪽마다 글(제목, 문단, 목록, 표, 원문, 교정지, 캡션)의 글자색과 지면색의 대비가 모두 4.5:1 이상인지 밝은 지면, 어두운 지면(기기의 설정),
     읽기 설정으로 고른 지면에서 잰다(10절 4단계 완료 조건 5. PG-06d). 같은 지면들과 작업실(밝은 지면, 어두운 지면)에서 제목(쪽의 h1 과
     그 안의 장 번호, 작업실의 틀 카드와 그 머리)이 쪽의 바탕 위에 있고 바탕과 다른 면(배경, 그림자, 테, 윤곽)이 없는지, 영역과
     문단의 머리(h2~h6, 표의 머리 칸, 캡션, 범례)가 제 면을 칠하지 않는지 본다(결정 271).
  8. 스크립트를 끈 브라우저로 책의 쪽 모두를 390, 1024px 폭으로 열어 쪽의 글(제목, 문단, 목록, 표, 원문과 교정지, 도판의
     판정 줄)이 모두 그려지고, 스크립트가 붙이는 것(단추, 읽기 설정)이 없고, 쪽 사이의 고리가 모두 있는 쪽을 가리키는지
     본다(10절 4단계 완료 조건 6. PG-06d).
  9. 자리의 견본(PG-07a)을 실제 키 입력만으로 다 써 보고, 11장을 처음부터 Tab 으로 지나 연습 2 를 키보드만으로 끝낸다(5단계 조건 6의
     첫째). 세 브라우저에서 같은 단계를 돈다. macOS 에서는 그 플랫폼의 키로 친다(keys). 조합을 연 채 친 Enter 는 Chromium 에서만 CDP 로
     실제 조합을 열어 본다(5단계 조건 6의 둘째의 바탕. 합성한 조합 사건은 selftest.html 이 세 브라우저 모두에서 본다. PG-07g).

세 브라우저(5단계 조건 6, PG-07g): --browser 를 chromium, firefox, webkit 으로 바꿔 한 번씩 돌린다. Firefox 와 WebKit 의 실패는
설계 8.4절대로 기록만 하되, 조건 6의 두 가지(연습 2 를 키보드만으로, 조합 중의 Enter)는 세 브라우저 모두 통과해야 한다(결정 72의 7).

쓰는 법 (Playwright 가 필요합니다. Actions 의 작업은 판을 고정해 설치합니다):
    pip install playwright==1.59.0 && python3 -m playwright install --with-deps chromium firefox webkit
    python3 goethe-playground/tools/selftest_browser.py [--browser chromium|firefox|webkit] [--channel chrome] [--short]

하나라도 실패하면 1 로, 브라우저를 띄우지 못하면 2 로 끝난다.
"""
import argparse
import contextlib
import json
import os
import re
import socket
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(os.path.dirname(HERE), "site")
WIDTHS = [(390, 844), (1024, 768), (1440, 900)]
MAC = sys.platform == "darwin"


def keys(kind):
    """키보드 확인이 누르는 키(5단계 조건 6의 세 브라우저, PG-07g). Linux 와 Windows 에서는 그대로다. macOS 에서는 셋이 다르다.
    WebKit(Safari)은 기본 설정에서 Tab 이 글 칸과 고르기 칸에만 가고 단추와 고리를 건너뛰므로 ⌥(Alt)+Tab 으로 옮긴다(Playwright 의
    시험도 그렇게 한다). Firefox 는 macOS 의 키보드 탐색 설정을 따르므로 띄울 때 accessibility.tabfocus 를 7(모든 것)로 준다(main). 글 칸 안에서 End 와 Ctrl+End 는 커서를 옮기지 않고 스크롤만 하므로 ⌘+→, ⌘+↓ 를 쓴다. 여러 줄 칸의 찍기는
    macOS 의 단축키인 ⌘+Enter 로 친다(책은 Ctrl+Enter 와 ⌘+Enter 를 함께 받는다. ControlOrMeta 는 macOS 에서 ⌘ 이다).
    닫힌 고르기 칸(<select>)에서 ↑, ↓ 는 macOS 의 Chromium 과 WebKit 에서 값을 바꾸지 않고 목록을 펼치므로, 그 플랫폼에서는 후보의 첫
    글자를 쳐서 고른다(낱말 자리의 후보 at least, more than 은 첫 글자가 다르다). macOS 의 갈래는 Chromium 에서만
    돌려 보았다(2026-12-26)."""
    alt = "Alt+" if MAC and kind == "webkit" else ""
    return {"tab": alt + "Tab", "back": alt + "Shift+Tab", "end": "Meta+ArrowRight" if MAC else "End",
            "doc_end": "Meta+ArrowDown" if MAC else "Control+End", "commit": "ControlOrMeta+Enter",
            "pick_next": "m" if MAC else "ArrowDown", "pick_back": "a" if MAC else "ArrowUp"}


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
    # 연습 7~9(PG-07e)의 견본 서른넷을 워커로 다시 돌리면서(견본마다 check 와 questions 로 6~7초) 클라우드 세션의 Chromium 에서
    # 7분 반쯤 걸렸다(2026-11-29). 8분이던 기다림을 15분으로 늘린다. 2026-12-21 의 클라우드 세션에서는 긴 판(long=1)이 15분을
    # 넘겨 두 번 끊겼고(PR #201, 약 17분), 기다림만 30분으로 늘린 실행은 통과했다. 결정 282 와 같은 까닭으로 30분으로 늘린다
    # (C-58, 결정 298). 기다림이 길어질 뿐 판정은 같다
    page.wait_for_function("document.documentElement.dataset.selftest", timeout=30 * 60 * 1000, polling=1000)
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


# 영수증이 나오는 움직임(결정 271): 쪽의 스크립트가 부르는 Element.animate 가운데 clip-path 의 것(영수증이 나오는 것)을 적는다.
# 쪽이 뜨기 전에 심는다. 끝난 뒤 남은 것(clip-path, 도는 움직임)도 잰다
# 움직임을 부를 때마다 조각의 이름과, 부른 바로 뒤의 계산된 clip-path(움직임이 실제로 먹는지)를 적는다
FEED_INIT_JS = """(() => {
  const seen = window.__feeds = [], clips = window.__feedClips = [];
  const animate = Element.prototype.animate;
  Element.prototype.animate = function (frames, opts) {
    const a = animate.call(this, frames, opts);
    if (Array.isArray(frames) && frames[0] && 'clipPath' in frames[0]) {
      seen.push(this.id || this.className.split(' ')[0]);
      clips.push(getComputedStyle(this).clipPath);
    }
    return a;
  };
})();"""
FEED_SEEN_JS = """(sel) => ({seen: window.__feeds.slice(), clips: window.__feedClips.slice(),
  clip: getComputedStyle(document.querySelector(sel)).clipPath,
  running: document.getAnimations().filter((a) => a.id === 'feed').length})"""
# 양식의 덮개: 판정 줄에 clip-path 의 움직임을 손으로 걸고 바로 계산된 값을 읽는다(동작 줄이기에서는 none 이어야 한다)
FEED_FORCE_JS = """(sel) => { const e = document.querySelector(sel);
  const a = e.animate([{clipPath: 'inset(0px 0px 50% 0px)'}, {clipPath: 'inset(0px 0px 0px 0px)'}], {duration: 1000});
  const cp = getComputedStyle(e).clipPath; a.cancel(); return cp; }"""


def run_receipt_feed(browser, base):
    """영수증이 나오는 움직임(결정 271): 쪽을 열 때는 돌지 않고, 새 결과(책은 도판 5-1 의 11행 지우기, 작업실은 [찍기])가 오면
    판정 줄과 교정지가 한 번씩 나오고(판정 줄은 부른 바로 뒤에 출력구 아래로 잘려 있다) 끝나면 아무것도 남지 않는다. 동작
    줄이기에서는 스크립트가 부르지 않고, 손으로 건 움직임도 양식이 덮는다."""
    out = []
    for motion in ("no-preference", "reduce"):
        for where in ("책", "작업실"):
            name = (f"영수증이 나오는 움직임 ({where}): 쪽을 열 때는 없고 새 결과의 판정 줄과 교정지가 나온 뒤 남지 않는다"
                    if motion == "no-preference" else f"영수증이 나오는 움직임 ({where}): 동작 줄이기에서는 돌지 않는다")
            ctx = browser.new_context(viewport={"width": 1440, "height": 900}, reduced_motion=motion)
            try:
                ctx.add_init_script(FEED_INIT_JS)
                page = ctx.new_page()
                if where == "책":
                    page.goto(base + "ch05.html?selftest=1")
                    page.evaluate(FONTS_READY_JS)
                    page.evaluate(BOOK_PREPARE_JS)
                    loaded = page.evaluate(FEED_SEEN_JS, "#fig-5-1 p.verdict")["seen"]
                    page.click('#fig-5-1 button.slot[data-slot="row11"]')
                    page.wait_for_function(BOOK_DONE_JS, timeout=120000, polling=200)
                    sel = "#fig-5-1 p.verdict"
                else:
                    page.goto(base + "workshop.html?selftest=1")
                    page.evaluate(LAYOUT_JS)
                    loaded = page.evaluate(FEED_SEEN_JS, "#verdict")["seen"]
                    page.click("#btn-print")
                    page.wait_for_function(IDLE_JS, timeout=120000, polling=200)
                    sel = "#verdict"
                page.wait_for_timeout(800)   # 가장 긴 조각이 120ms 뒤에 320ms
                m = page.evaluate(FEED_SEEN_JS, sel)
                forced = page.evaluate(FEED_FORCE_JS, sel)
                got = set(m["seen"])
                first = m["clips"][m["seen"].index("verdict")] if "verdict" in m["seen"] else None
                if motion == "no-preference":
                    ok = (not loaded and {"verdict", "proof"} <= got and m["seen"].count("verdict") == 1
                          and str(first).startswith("inset(") and m["clip"] == "none" and m["running"] == 0
                          and forced.startswith("inset("))
                else:
                    ok = not loaded and not m["seen"] and forced == "none"
                out.append({"name": name, "ok": ok,
                            "detail": f"쪽을 열 때 {loaded} · 결과 뒤 {m['seen']} · 판정 줄의 처음 clip-path {first} · 끝난 뒤 {m['clip']}"
                                      f" · 도는 것 {m['running']} · 손으로 건 움직임 {forced}"})
            except Exception as e:  # noqa: BLE001  한 경우의 실패가 나머지와 결과 파일을 막지 않게 한다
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
# 방주가 있는 쪽. 부록 가와 3장의 도판 3-1 은 별지(기능 파일 전체의 조판)의 방주 단에 증거 표시가 있다(PG-06c 가 넘기고
# PG-06d 가 더함. 도판 3-1 은 PG-06e)
MARGIN_PAGES = [("ch05.html", "figure.plate"), ("ch06.html", "figure.plate"), ("appendix-b.html", "section.step"),
                ("appendix-a.html", "div.ftype"), ("ch03.html", "div.ftype")]
# 별지가 있는 쪽: 부록 가의 기능 파일들과 3장의 도판 3-1(PG-06e), 11장의 연습 5 의 전환 도판(살아 있는 별지. PG-07c)
SHEET_PAGES = ["appendix-a.html", "ch03.html", "ch11.html"]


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


# 자리의 견본(5단계 PG-07a): 네 종류와 원문 입력을 모은 도판. 책에 싣지 않으므로 빌드가 selftest.json 의 specimens 에 실은
# 것을 5장에 넣고 static/book.js 의 시험 입구(book.adopt)로 살린다. 여기서는 실제 키 입력(Playwright 의 키보드)만으로 자리를
# 다 써 본다: Tab 으로 옮기고, Enter·Space 로 누르고, 화살표로 고르고, 원문 칸에 쳐서 Enter(여러 줄은 Ctrl+Enter)로 찍는다.
# Chromium 에서는 CDP 의 Input.imeSetComposition 으로 실제 조합을 열어 둔 채 Enter 를 쳐서 찍히지 않는지 본다(5단계 조건 6의
# 바탕. 실제 한글 입력기는 아니다). 합성한 키 사건(isComposing, keyCode 229)의 확인은 static/selftest.js 가 한다.
SPEC_INSERT_JS = """(s) => {
  document.getElementById(s.after).insertAdjacentHTML('afterend', s.html);
  window.book.adopt('fig-s-1', s.plate);
  return window.book.ready().then(() => true);
}"""
SPEC_STATE_JS = """() => { const s = window.book.state('s-1'); return {state: s.state, seq: s.seq,
  proof: document.querySelector('#fig-s-1 pre.out').textContent,
  unread: document.getElementById('fig-s-1').classList.contains('unread'),
  struck: [...document.querySelectorAll('#fig-s-1 tr.struck')].map((t) => t.dataset.row)}; }"""
SPEC_SETTLED_JS = """() => window.book.settled('s-1').then(() => true)"""


def specimen_data():
    with open(os.path.join(SITE, "engine", "selftest.json"), encoding="utf-8") as fh:
        return json.load(fh)["specimens"][0]


def run_book_slots(browser, base, kind):
    """자리의 견본을 키보드만으로 다 써 본다(PG-07a. 5단계 조건 2와 6의 바탕). 교정지를 빌드의 견본과 견준다."""
    out = []
    spec = specimen_data()
    want = {s["id"]: s["expected"]["stdout"] for s in spec["samples"]}
    k = keys(kind)
    ctx = browser.new_context(viewport={"width": 1024, "height": 768})
    try:
        page = ctx.new_page()
        page.goto(base + "ch05.html?selftest=1")
        page.wait_for_function("window.book", timeout=30000)
        page.evaluate(SPEC_INSERT_JS, spec)

        def st():
            return page.evaluate(SPEC_STATE_JS)

        def settle():
            page.evaluate(SPEC_SETTLED_JS)
            page.wait_for_function("window.book.state('s-1').state !== 'loading' && window.book.state('s-1').state !== 'checking'",
                                   timeout=120000, polling=100)
            return st()

        def tab_to(sel, back=False, limit=600):
            for _ in range(limit):
                if page.evaluate("(s) => Boolean(document.activeElement && document.activeElement.matches(s))", sel):
                    return
                page.keyboard.press(k["back"] if back else k["tab"])
            raise AssertionError(f"Tab 으로 {sel} 에 닿지 못했습니다")

        def item(name, ok, detail):
            out.append({"name": f"자리 키보드: {name}", "ok": bool(ok), "detail": detail})

        printed = want["printed"]
        tab_to('#fig-s-1 button.slot[data-slot="row7"]')
        page.keyboard.press("Enter")
        a = settle()
        page.keyboard.press("Space")
        b = settle()
        item("Tab 으로 7행 번호에 가서 Enter 로 지우고 Space 로 되살린다",
             a["proof"] == want["row7"] and a["struck"] == ["7"] and b["state"] == "print" and b["proof"] == printed,
             f"지움 {a['state']} {a['struck']} · 되살림 {b['state']}")

        tab_to('#fig-s-1 select[data-slot="word-bound"]')
        page.keyboard.press(k["pick_next"])
        a = settle()
        if MAC:   # 닫힌 고르기 칸은 잇따라 친 글자를 한 낱말로 모아 찾는다. 바로 치면 m 뒤의 a 가 "ma" 가 되어 고르지 못하므로 비워질 때까지 기다린다
            page.wait_for_timeout(1500)
        page.keyboard.press(k["pick_back"])
        b = settle()
        item("낱말 자리에서 " + ("첫 글자로" if MAC else "화살표로") + " more than 을 고르고 at least 로 돌린다",
             a["proof"] == want["word"] and b["state"] == "print" and b["proof"] == printed, f"{a['state']} → {b['state']}")

        tab_to('#fig-s-1 .step[data-step="1"]')
        page.keyboard.press("Space")
        two = settle()
        page.keyboard.press(k["back"])
        page.keyboard.press("Enter")
        settle()
        page.keyboard.press("Enter")
        zero = settle()
        page.keyboard.press(k["tab"])
        page.keyboard.press("Space")
        one = settle()
        item("수 자리에서 [+] 와 [-] 를 키보드로 눌러 2, 0, 1 로 바꾼다",
             two["proof"] == want["number-2"] and zero["proof"] == want["number-0"] and one["state"] == "print" and one["proof"] == printed,
             f"2 {two['proof'] == want['number-2']} · 0 {zero['proof'] == want['number-0']} · 1 {one['state']}")

        tab_to('#fig-s-1 textarea[data-slot="text-world"]')
        page.keyboard.press(k["end"])
        page.keyboard.press("Backspace")
        page.keyboard.press("Backspace")
        page.keyboard.press("Enter")
        a = settle()
        page.keyboard.type(" 2")
        page.keyboard.press("Enter")
        b = settle()
        item("한 줄 원문 칸에 쳐서 Enter 로 찍으면 해석 오류이고, 고쳐 Enter 로 찍으면 인쇄 상태다",
             a["proof"] == want["text-world"] and a["unread"] and b["state"] == "print" and b["proof"] == printed,
             f"해석 오류 {a['unread']} · {b['state']}")

        name = "조합(CDP 의 Input.imeSetComposition)을 연 채 친 Enter 는 찍지 않는다"
        if kind == "chromium":
            cdp = ctx.new_cdp_session(page)
            seq0 = st()["seq"]
            cdp.send("Input.imeSetComposition", {"text": "가", "selectionStart": 1, "selectionEnd": 1})
            page.keyboard.press("Enter")
            page.wait_for_timeout(300)
            mid = st()
            val = page.evaluate("document.querySelector('#fig-s-1 textarea[data-slot=\"text-world\"]').value")
            cdp.send("Input.insertText", {"text": ""})   # 조합을 끝낸다(조합 중의 글을 빈 글로 바꾼다)
            page.evaluate("document.querySelector('#fig-s-1 textarea[data-slot=\"text-world\"]').value = '  stock A: on_hand 3, max_per_line 2'")
            # CDP 가 흉내 낸 Enter 는 조합을 닫은 뒤 줄바꿈을 넣기도 한다(실제 입력기는 그 Enter 를 조합의 확정에 쓴다). 조합 중의
            # keydown 은 기본 동작을 막지 않으므로(입력기를 깨지 않게) 줄바꿈이 남을 수 있고, 한 줄 칸은 찍을 때 줄바꿈을 빈칸으로
            # 바꾼다. 여기서 보는 것은 찍히지 않았다는 것과 조합한 글이 그대로라는 것이다
            item(name, mid["seq"] == seq0 and mid["state"] == "print" and "가" in val,
                 f"찍은 수 {mid['seq'] - seq0} · 도판 {mid['state']} · 칸 {val!r}")
        else:
            # Firefox 와 WebKit 에는 Playwright 가 입력기의 조합을 여는 길이 없다. 합성한 조합 사건(compositionstart, isComposing,
            # keyCode 229)의 확인은 selftest.html 의 "한 줄 원문 칸에서 조합 중의 Enter 는 찍지 않고…" 항목이 이 브라우저에서도 본다.
            # 실제 한글 입력기의 조합은 소유자가 손으로 본다(docs/measurements/2026-11-30-stage5-browsers.md)
            out.append({"name": f"자리 키보드: {name}", "ok": True, "skipped": True,
                        "detail": "Chromium 에서만 봅니다. 합성한 조합 사건은 selftest.html 의 항목이 이 브라우저에서도 보고, 실제 입력기는 손으로 봅니다"})

        tab_to('#fig-s-1 textarea[data-slot="text-e2"]')
        page.keyboard.press(k["doc_end"])
        seq0 = st()["seq"]
        page.keyboard.press("Enter")
        nl = page.evaluate("document.querySelector('#fig-s-1 textarea[data-slot=\"text-e2\"]').value.endsWith('\\n')") and st()["seq"] == seq0
        page.keyboard.press("Backspace")
        page.keyboard.press("Backspace")
        page.keyboard.type("2")
        page.keyboard.press(k["commit"])
        a = settle()
        page.keyboard.press("Backspace")
        page.keyboard.type("1")
        page.keyboard.press(k["tab"])
        page.keyboard.press("Enter")
        b = settle()
        item("여러 줄 원문 칸에서 Enter 는 줄바꿈이고, " + ("⌘+Enter" if MAC else "Ctrl+Enter") + " 와 Tab 으로 간 [찍기] 가 찍는다",
             nl and a["proof"] == want["text-e2"] and b["state"] == "print" and b["proof"] == printed,
             f"줄바꿈 {nl} · {k['commit']} {a['proof'] == want['text-e2']} · [찍기] {b['state']}")
    except Exception as e:  # noqa: BLE001
        out.append({"name": "자리 키보드", "ok": False, "detail": f"{type(e).__name__}: {e}"[:500]})
    finally:
        ctx.close()
    return out


FONTS_READY_JS = """async () => { await document.fonts.ready; return true; }"""

# 쪽이 쓴 글꼴: 받은 @font-face 의 이름과 굵기와 상태. 받지 않은 조각(unloaded)은 그 쪽에 그 조각의 글자가 없거나 그 굵기를
# 쓰지 않는다는 뜻이다
FONT_FACES_JS = """async () => {
  await document.fonts.ready;
  const faces = [];
  document.fonts.forEach((f) => faces.push({family: f.family.replace(/["']/g, ''), weight: f.weight, status: f.status}));
  return faces;
}"""

FONT_LIMIT = 1500000   # 3단계 조건 6: 글꼴의 전송 합계 1.5MB 이하


def run_book_fonts(browser, base):
    """5장의 글꼴 요청이 모두 같은 출처이고 전송 합계가 1.5MB 이하인지 본다(3단계 조건 6의 나머지. PG-05d, PG-20)."""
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
            sans = [f for f in faces if f["family"] == "IBM Plex Sans KR"]   # 본문 글꼴의 굵기 셋의 조각(결정 270)
            loaded = sum(1 for f in sans if f["status"] == "loaded")
            weights = {}   # {굵기: [받은 조각 수, 조각 수]}
            for f in sans:
                got = weights.setdefault(str(f["weight"]), [0, 0])
                got[0] += f["status"] == "loaded"
                got[1] += 1
            mono = [f["status"] for f in faces if f["family"] == "Goethe Mono"]
            pixel = [f["status"] for f in faces if f["family"] == "Galmuri11"]   # 판정 줄과 교정지의 머리 줄(결정 258)
            errors = [f for f in faces if f["status"] == "error"]
            ok = (not foreign and not failed and total <= FONT_LIMIT and loaded > 0 and "loaded" in mono and "loaded" in pixel
                  and not errors)
            names = sorted(u[len(base):] for u, _ in sizes if u.startswith(base))
            out.append({"name": name, "ok": ok,
                        "detail": (f"요청 {len(sizes)}개, 전송 {total:,}바이트(본문 {body:,}) / 한도 {FONT_LIMIT:,} · "
                                   f"IBM Plex Sans KR 조각 {loaded}/{len(sans)}개를 받음("
                                   + ", ".join(f"굵기 {w} {a}/{b}" for w, (a, b) in sorted(weights.items())) + ") · "
                                   f"Goethe Mono {mono} · Galmuri11 {pixel} · "
                                   f"다른 출처 {foreign or '없음'} · 받지 못함 {failed or '없음'}\n"
                                   + " ".join(n.replace("fonts/", "") for n in names))})
        except Exception as e:  # noqa: BLE001  한 폭의 실패가 나머지와 결과 파일을 막지 않게 한다
            out.append({"name": name, "ok": False, "detail": f"{type(e).__name__}: {e}"[:500]})
        finally:
            ctx.close()
    return out


# ───────────── 4단계 조건 5와 6 (PG-06d): 폭별 배치, 별지, 대비, 스크립트 없이 읽기 ─────────────

def book_pages():
    """책의 쪽 파일들(차례, 앞붙이의 새 글, 장과 장 앞의 새 글, 뒷붙이, 부록, 판권). 조판 지시서(manuscript/imposition.json)의
    차례다. 새 글(이 책을 읽는 법, 의뢰서)은 PG-06e 부터다."""
    with open(os.path.join(os.path.dirname(HERE), "manuscript", "imposition.json"), encoding="utf-8") as fh:
        imp = json.load(fh)
    chapters = [f for c in imp["chapters"] for f in [w["file"] for w in c.get("before", [])] + [c["file"]]]
    return (["index.html"] + [w["file"] for w in imp.get("front", [])] + chapters + [b["file"] for b in imp["back"]]
            + [a["file"] for a in imp["appendices"]] + [imp["colophon"]["file"]])


# 쪽 전체의 가로 넘침. 넘친 요소가 블록 안에서 가로로 미는 곳(overflow-x 가 auto 나 scroll) 안에 있으면 예외다(조건 5의 괄호).
# 닫힌 <details> 의 안(표지 말고)은 그려지지 않으므로 보지 않는다(브라우저가 상자를 셈해 두기도 한다)
REFLOW_JS = """() => {
  const d = document.documentElement, over = [];
  for (const e of document.querySelectorAll('body *')) {
    const fold = e.parentElement && e.parentElement.closest('details');
    if (fold && !fold.open && !e.closest('summary')) continue;
    const r = e.getBoundingClientRect();
    if (!r.width || r.right <= innerWidth + 0.5 && r.left >= -0.5) continue;
    let p = e.parentElement, inner = false;
    while (p && p !== document.body) { const o = getComputedStyle(p).overflowX; if (o === 'auto' || o === 'scroll') { inner = true; break; } p = p.parentElement; }
    if (!inner) over.push(`${e.tagName.toLowerCase()}${e.className && typeof e.className === 'string' ? '.' + e.className.split(' ')[0] : ''} ${Math.round(r.left)}..${Math.round(r.right)}px`);
  }
  // 접어 둔 이름 풀이(과녁일 때만 보임)가 그려졌는가. 좁은 폭의 쌓은 표가 그것을 펴 버린 적이 있다(PG-06d 의 검토)
  const gloss = [...document.querySelectorAll('.gloss')].filter((g) => !g.matches(':target') && g.getClientRects().length).length;
  return {w: d.clientWidth, scrollW: d.scrollWidth, over: over.slice(0, 4), gloss};
}"""

# 별지: 진술 단(별지의 내용 상자. 번호 단과 방주 단을 뺀 폭)과 별지 상자
SHEET_JS = """() => [...document.querySelectorAll('.listing.feature > .ftype, figure.plate.sheet > .ftype, figure.plate.sheet > .leaf .ftype')]
  .filter((e) => e.getClientRects().length).map((e) => {
  const r = e.getBoundingClientRect(), c = getComputedStyle(e);
  const col = e.clientWidth - parseFloat(c.paddingLeft) - parseFloat(c.paddingRight);
  const kids = [...e.querySelectorAll(':scope > *')].map((k) => k.getBoundingClientRect()).filter((k) => k.width);
  const out = kids.filter((k) => k.left < r.left - 0.5 || k.right > r.right + 0.5).length;
  return {id: e.id, left: r.left, right: r.right, column: col, out};
})"""

# 대비: 쪽의 글(제목, 문단, 목록, 표의 칸, 원문과 교정지, 캡션, 고리와 방주의 라벨, 문제의 라벨 낱말, 문장 번호, 장 번호)마다 글자색과 그 뒤의 지면색의 대비를 재어 가장 낮은 것을 낸다.
# 지면색은 그 요소에서 위로 올라가며 처음 칠한 배경이다. 그려지지 않은 것(접어 둔 것)은 뺀다
CONTRAST_JS = """() => {
  const rgb = (s) => (s.match(/[\\d.]+/g) || []).slice(0, 4).map(Number);
  const lum = ([r, g, b]) => [r, g, b].map((v) => { v /= 255; return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; })
    .reduce((a, v, i) => a + v * [0.2126, 0.7152, 0.0722][i], 0);
  const paper = (e) => { for (let p = e; p; p = p.parentElement) { const c = rgb(getComputedStyle(p).backgroundColor);
    if (c.length === 3 || (c.length === 4 && c[3] > 0)) return c; } return [255, 255, 255]; };
  let worst = null, n = 0;
  for (const e of document.querySelectorAll('main article :is(p, li, th, td, pre, h1, h2, h3, figcaption, caption, summary, a, .lab, .sn, .ev, .k, .chap)')) {
    if (!e.getClientRects().length || !e.textContent.trim() || getComputedStyle(e).visibility === 'hidden') continue;
    const fg = rgb(getComputedStyle(e).color), bg = paper(e);
    const [a, b] = [lum(fg), lum(bg)].sort((x, y) => y - x);
    const r = (a + 0.05) / (b + 0.05);
    n += 1;
    if (!worst || r < worst.ratio) worst = {ratio: r, fg: getComputedStyle(e).color, bg: `rgb(${bg.slice(0, 3).join(', ')})`, what: e.tagName.toLowerCase() + (e.className ? '.' + e.className : '')};
  }
  const body = getComputedStyle(document.body);
  return Object.assign(worst || {ratio: 0}, {n, body: `${body.color} / ${body.backgroundColor}`});
}"""

# 제목의 바탕(결정 271 의 1): 쪽의 제목(h1 과 그 안의 장 번호, 작업실의 틀 카드와 그 머리)마다 그 요소에서 위로 올라가며
# 처음 칠한 배경(색이나 그림)이 쪽(body)의 배경과 같고, 그 요소와 ::before, ::after 에 칠한 면, 그림자, 보이는 테와 윤곽이
# 없는지 본다. 영역과 문단의 머리(h2~h6, 표의 머리 칸, 캡션, 범례)는 그 영역의 면 위에 있으므로 제 바탕만 칠하지 않는지 본다
TITLE_GROUND_JS = """() => {
  const painted = (s) => { const c = (s.match(/[\\d.]+/g) || []).map(Number); return c.length === 3 || (c.length === 4 && c[3] > 0); };
  const surface = (s) => painted(s.backgroundColor) || s.backgroundImage !== 'none' || s.boxShadow !== 'none';
  const name = (e) => e.tagName.toLowerCase() + (typeof e.className === 'string' && e.className ? '.' + e.className.trim().split(/\\s+/).join('.') : '');
  const own = (e) => {
    const s = getComputedStyle(e), why = [];
    if (surface(s)) why.push(`면 ${s.backgroundColor} ${s.backgroundImage} ${s.boxShadow}`);
    if (['Top', 'Right', 'Bottom', 'Left'].some((k) => parseFloat(s['border' + k + 'Width']) > 0 && s['border' + k + 'Style'] !== 'none' && painted(s['border' + k + 'Color']))) why.push('테');
    if (s.outlineStyle !== 'none' && parseFloat(s.outlineWidth) > 0 && painted(s.outlineColor)) why.push('윤곽');
    for (const p of ['::before', '::after']) { const q = getComputedStyle(e, p); if (q.content !== 'none' && q.content !== 'normal' && surface(q)) why.push(p + '의 면'); }
    return why;
  };
  const body = getComputedStyle(document.body).backgroundColor, bad = [];
  let h1 = 0, chap = 0, card = 0, heads = 0;
  for (const e of document.querySelectorAll('main h1, main h1 *, main section.card, main section.card .card-top')) {
    if (!e.getClientRects().length) continue;
    if (e.matches('main h1')) h1 += 1;
    if (e.matches('.chap')) chap += 1;
    if (e.matches('section.card')) card += 1;
    let ground = body;
    for (let p = e; p && p !== document.body; p = p.parentElement) {
      const s = getComputedStyle(p);
      if (painted(s.backgroundColor) || s.backgroundImage !== 'none') { ground = s.backgroundImage !== 'none' ? s.backgroundImage : s.backgroundColor; break; }
    }
    const why = own(e);
    if (ground !== body) why.unshift(`바탕 ${ground}`);
    if (why.length) bad.push(`${name(e)}: ${why.join(', ')}`);
  }
  for (const e of document.querySelectorAll('main :is(h2, h3, h4, h5, h6, caption, figcaption, legend, th)')) {
    if (!e.getClientRects().length) continue;
    heads += 1;
    const s = getComputedStyle(e), why = [];
    if (surface(s)) why.push(`제 면 ${s.backgroundColor} ${s.backgroundImage} ${s.boxShadow}`);
    for (const p of ['::before', '::after']) { const q = getComputedStyle(e, p); if (q.content !== 'none' && q.content !== 'normal' && surface(q)) why.push(p + '의 면'); }
    if (why.length) bad.push(`${name(e)}: ${why.join(', ')}`);
  }
  return {n: h1 + chap + card + heads, h1, chap, card, heads, body, bad};
}"""



def paper_colors():
    """책의 지면색 {"light": "rgb(…)", "dark": "rgb(…)"}(설계 3.2절의 색). 값을 옮겨 적지 않고 찍은 site/static/book.css 의
    :root 와 :root[data-theme="dark"] 의 바탕(--chassis. 결정 270 의 이름)을 읽는다(양식을 바꿀 때 이 상수만 옛 색으로 남지
    않게. PG-20)."""
    with open(os.path.join(SITE, "static", "book.css"), encoding="utf-8") as fh:
        css = fh.read()

    def rgb(selector):
        m = re.search(re.escape(selector) + r"\s*\{[^}]*--chassis:\s*#([0-9a-fA-F]{6})\b", css)
        if not m:
            raise SystemExit(f"site/static/book.css 에서 {selector} 의 --chassis 를 찾지 못했습니다")
        h = m.group(1)
        return "rgb(%d, %d, %d)" % tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    return {"light": rgb(":root"), "dark": rgb(':root[data-theme="dark"]')}


# 전환 도판(살아 있는 별지. PG-07c)의 둘째 판(v2)으로 바꾼다. 감춘 판은 재지 못하므로 별지의 측정은 두 판을 차례로 본다
SHOW_V2_JS = """() => { const b = document.querySelectorAll('figure.plate.sheet > .leaf > .verview button')[1]; if (!b) return false; b.click(); return true; }"""

# 별지의 문장 라벨(a.mn)이 놓인 곳: 1248px 부터는 별지의 방주 단(별지의 오른쪽 끝 - 24 - 288px), 그보다 좁으면 그 문장 아래
# (진술 단의 첫 칸). 둘이 아니면 그 라벨을 낸다
SHEET_LABELS_JS = """(three) => {
  const bad = [], seen = [];
  for (const f of document.querySelectorAll('.listing.feature > .ftype, figure.plate.sheet > .ftype, figure.plate.sheet > .leaf .ftype')) {
    if (!f.getClientRects().length) continue;   // 전환 도판의 감춘 판
    const fr = f.getBoundingClientRect(), c = getComputedStyle(f);
    const colLeft = fr.left + parseFloat(c.paddingLeft);
    for (const a of f.querySelectorAll('.stmts a.mn')) {
      const r = a.getBoundingClientRect();
      const want = three ? fr.right - 24 - 288 : colLeft;
      seen.push(Math.round(r.left));
      if (Math.abs(r.left - want) > 1 || (three && Math.abs(r.width - 288) > 1)) bad.push(`${a.closest('.st') ? a.closest('.st').id : f.id}: ${Math.round(r.left)} (바람 ${Math.round(want)})`);
    }
  }
  return {bad: bad.slice(0, 5), n: seen.length, xs: [...new Set(seen)]};
}"""

# 인쇄의 글 크기: 그려진 글 가운데 머리(h1~h3) 밖에서 본문(body)보다 큰 글자 크기를 가진 것
PRINT_SIZES_JS = """() => {
  const body = parseFloat(getComputedStyle(document.body).fontSize), big = [];
  let n = 0;
  for (const e of document.querySelectorAll('main *')) {
    if (!e.getClientRects().length || e.closest('h1, h2, h3')) continue;
    const own = [...e.childNodes].some((t) => t.nodeType === 3 && t.textContent.trim());
    if (!own) continue;
    n += 1;
    const sz = parseFloat(getComputedStyle(e).fontSize);
    if (sz > body + 0.01) big.push(`${e.tagName.toLowerCase()}${e.className && typeof e.className === 'string' ? '.' + e.className.split(' ')[0] : ''} ${sz}px`);
  }
  return {body: body + 'px', bg: getComputedStyle(document.body).backgroundColor, n, big: [...new Set(big)].slice(0, 6)};
}"""

OPEN_READING_JS = """() => { const d = document.querySelector('details.reading'); if (!d) return false; d.open = true; return true; }"""
READING_KEY = "goethe-book:reading"


def run_book_reflow(browser, base):
    """4단계 조건 5: 320px 에서 쪽 전체의 가로 스크롤이 없음(읽기 설정을 펼친 채로도), 1024px 에서 별지의 진술 단이 612px 이상이고
    가로 넘침이 없음, 본문 대비가 4.5:1 이상(밝은 지면, 어두운 지면, 읽기 설정으로 고른 지면)."""
    paper = paper_colors()
    out, pages = [], book_pages()
    # 320px(조건 5. 1280px 창의 400% 확대와 같은 폭)과 640px(설계 3.8절의 200% 확대). 720px 은 판의 틀이 왼쪽 여백을 얻고 표를
    # 쌓지 않게 되는 폭, 768px 은 영수증과 패널이 판면 밖으로 넓게(16px, 출력구는 그보다 8px) 나가기 시작하는 폭이다(결정 270)
    for w, what in ((320, "조건 5"), (640, "200% 확대"), (720, "판의 틀이 바뀌는 폭"), (768, "영수증이 넓게 나가는 폭")):
        bad, rows = [], []
        ctx = browser.new_context(viewport={"width": w, "height": 720})
        try:
            page = ctx.new_page()
            for name in pages:
                page.goto(base + name)
                page.evaluate(FONTS_READY_JS)
                m = page.evaluate(REFLOW_JS)
                opened = page.evaluate(OPEN_READING_JS)
                m2 = page.evaluate(REFLOW_JS) if opened else {"scrollW": 0, "w": 0, "over": []}
                if m["scrollW"] > m["w"] or m["over"] or m2["scrollW"] > m2["w"] or m2["over"] or not opened or m["gloss"]:
                    bad.append(f"{name}: 쪽 폭 {m['scrollW']}/{m['w']}px {m['over']} · 읽기 설정을 편 채 {m2['scrollW']}/{m2['w']}px {m2['over']}"
                               + ("" if opened else " · 읽기 설정이 없음") + (f" · 과녁이 아닌데 펴진 이름 풀이 {m['gloss']}" if m["gloss"] else ""))
                rows.append(name)
        except Exception as e:  # noqa: BLE001
            bad.append(f"{type(e).__name__}: {e}"[:300])
        finally:
            ctx.close()
        out.append({"name": f"책 폭 {w}px({what}): 쪽 전체의 가로 스크롤이 없고 접어 둔 이름 풀이가 펴지지 않았다 (표와 코드 블록 안은 예외, 읽기 설정을 편 채로도)",
                    "ok": not bad and len(rows) == len(pages), "detail": "\n".join(bad) or f"쪽 {len(rows)}개 모두 넘침 없음"})
    # 1024px 의 별지(부록 가와 3장의 도판 3-1)
    for sp in SHEET_PAGES:
        name = f"책 폭 1024px: {sp} 의 별지의 진술 단이 판면(612px) 이상이고 가로 넘침이 없다"
        ctx = browser.new_context(viewport={"width": 1024, "height": 768})
        try:
            page = ctx.new_page()
            page.goto(base + sp)
            page.evaluate(FONTS_READY_JS)
            sheets = page.evaluate(SHEET_JS)
            m = page.evaluate(REFLOW_JS)
            if page.evaluate(SHOW_V2_JS):   # 전환 도판이면 v2 의 판도 잰다
                sheets += page.evaluate(SHEET_JS)
                m2 = page.evaluate(REFLOW_JS)
                m = dict(m, scrollW=max(m["scrollW"], m2["scrollW"]), over=m["over"] + m2["over"])
            ok = (bool(sheets) and all(x["column"] >= 612 and x["left"] >= -0.5 and x["right"] <= m["w"] + 0.5 and not x["out"] for x in sheets)
                  and m["scrollW"] <= m["w"] and not m["over"])
            out.append({"name": name, "ok": ok, "detail": " · ".join(
                f"{x['id']}: 진술 단 {x['column']:.0f}px, 별지 {x['left']:.0f}..{x['right']:.0f}px, 넘친 자식 {x['out']}" for x in sheets)
                + f" · 쪽 폭 {m['scrollW']}/{m['w']}px" + (f" · 넘침 {m['over']}" if m["over"] else "")})
        except Exception as e:  # noqa: BLE001
            out.append({"name": name, "ok": False, "detail": f"{type(e).__name__}: {e}"[:500]})
        finally:
            ctx.close()
    # 별지의 문장 라벨: 1440px 은 방주 단, 1024px 은 그 문장 아래(설계 3.7절)
    for sp in SHEET_PAGES:
        for w, three in ((1440, True), (1024, False)):
            name = f"책 폭 {w}px: {sp} 의 별지에서 문장의 라벨이 " + ("별지의 방주 단에 선다" if three else "그 문장 아래에 접힌다")
            ctx = browser.new_context(viewport={"width": w, "height": 900})
            try:
                page = ctx.new_page()
                page.goto(base + sp)
                page.evaluate(FONTS_READY_JS)
                m = page.evaluate(SHEET_LABELS_JS, three)
                if page.evaluate(SHOW_V2_JS):   # 전환 도판이면 v2 의 판의 라벨도 잰다
                    m2 = page.evaluate(SHEET_LABELS_JS, three)
                    m = {"bad": m["bad"] + m2["bad"], "n": m["n"] + m2["n"], "xs": sorted(set(m["xs"]) | set(m2["xs"]))}
                out.append({"name": name, "ok": m["n"] > 0 and not m["bad"],
                            "detail": f"라벨 {m['n']}개, x {m['xs']}" + (f" · 어긋남 {m['bad']}" if m["bad"] else "")})
            except Exception as e:  # noqa: BLE001
                out.append({"name": name, "ok": False, "detail": f"{type(e).__name__}: {e}"[:500]})
            finally:
                ctx.close()
    # 인쇄: 머리(h1~h3)가 아닌 글이 종이의 본문보다 크지 않다. Chromium 의 인쇄는 A4 의 폭(793px)으로 미디어 쿼리를 본다
    name = "책을 인쇄할 때 머리가 아닌 글이 본문보다 크지 않다 (A4 폭, 어두운 지면을 골라 둔 채)"
    ctx = browser.new_context(viewport={"width": 793, "height": 1122}, color_scheme="dark")
    try:
        ctx.add_init_script(f"try {{ localStorage.setItem({json.dumps(READING_KEY)}, JSON.stringify({{theme: 'dark'}})); }} catch (e) {{}}")
        page = ctx.new_page()
        page.emulate_media(media="print")
        bad, n = [], 0
        for pname in pages:
            page.goto(base + pname)
            page.evaluate(FONTS_READY_JS)
            m = page.evaluate(PRINT_SIZES_JS)
            n += m["n"]
            if m["big"] or m["bg"] != "rgb(255, 255, 255)":
                bad.append(f"{pname}: 본문 {m['body']} · 지면 {m['bg']} · 본문보다 큰 글 {m['big']}")
        out.append({"name": name, "ok": not bad and n > 0, "detail": "\n".join(bad) or f"쪽 {len(pages)}개의 글 {n:,}개 모두 본문 이하, 흰 종이"})
    except Exception as e:  # noqa: BLE001
        out.append({"name": name, "ok": False, "detail": f"{type(e).__name__}: {e}"[:500]})
    finally:
        ctx.close()
    # 대비. 같은 쪽에서 제목의 바탕(TITLE_GROUND_JS)도 잰다
    titles, title_bad = [], []

    def measure_titles(page, where, chapter):
        """제목의 바탕을 재어 titles 와 title_bad 에 더한다. 재지 못하면 그 까닭을 title_bad 에 적고 대비의 항목은 멈추지 않는다.
        책의 쪽마다 h1 이 있고, 장과 부록의 쪽에는 장 번호가 있어야 한다(재는 것이 비어 통과하지 않게)"""
        try:
            t = page.evaluate(TITLE_GROUND_JS)
        except Exception as e:  # noqa: BLE001
            title_bad.append(f"{where}: 재지 못함 {type(e).__name__}: {e}"[:300])
            return
        titles.append(t)
        title_bad.extend(f"{where}: {b}" for b in t["bad"])
        if not t["h1"] or (chapter and not t["chap"]):
            title_bad.append(f"{where}: 제목 {t['h1']}개, 장 번호 {t['chap']}개")
    for scheme, theme in (("light", None), ("dark", None), ("dark", "light"), ("light", "dark")):
        what = {None: "기기의 설정", "light": "읽기 설정의 밝은 지면", "dark": "읽기 설정의 어두운 지면"}[theme]
        name = f"책의 본문 대비가 4.5:1 이상이다 (기기 {'어두움' if scheme == 'dark' else '밝음'}, {what})"
        ctx = browser.new_context(viewport={"width": 1024, "height": 768}, color_scheme=scheme)
        try:
            if theme:
                ctx.add_init_script(f"try {{ localStorage.setItem({json.dumps(READING_KEY)}, JSON.stringify({{theme: {json.dumps(theme)}}})); }} catch (e) {{}}")
            page = ctx.new_page()
            low, seen = [], []
            for pname in pages:
                page.goto(base + pname)
                page.wait_for_load_state("load")
                c = page.evaluate(CONTRAST_JS)
                seen.append(c)
                measure_titles(page, f"{pname} ({what}, 기기 {scheme})", re.search(r"(?:^|/)(?:ch\d+|appendix-[a-z]+)\.html$", pname))
                if c["ratio"] < 4.5 or not c["n"]:
                    low.append(f"{pname}: 가장 낮은 대비 {c['ratio']:.2f} ({c.get('what')}: {c.get('fg')} / {c.get('bg')}), 잰 글 {c['n']}개")
            # 고른 지면이 실제로 들었는가: 지면색이 그 지면의 색이다(대비만 보면 기기의 지면으로 남아도 통과한다)
            want_bg = paper["dark" if (theme or scheme) == "dark" else "light"]
            off = [pn for pn, c in zip(pages, seen) if not c["body"].endswith(want_bg)]
            if off:
                low.append(f"지면이 {want_bg} 가 아닌 쪽: {off[:5]} ({seen[pages.index(off[0])]['body']})")
            worst = min(seen, key=lambda c: c["ratio"])
            out.append({"name": name, "ok": not low and len(seen) == len(pages),
                        "detail": "\n".join(low) or (f"쪽 {len(seen)}개의 글 {sum(c['n'] for c in seen):,}개, 가장 낮은 대비 {worst['ratio']:.2f} "
                                                      f"({worst['what']}: {worst['fg']} / {worst['bg']}) · 본문 {seen[1]['body']}")})
        except Exception as e:  # noqa: BLE001
            out.append({"name": name, "ok": False, "detail": f"{type(e).__name__}: {e}"[:500]})
        finally:
            ctx.close()
    # 제목의 바탕(결정 271 의 1): 위의 네 지면의 쪽 모두와, 작업실의 밝은 지면과 어두운 지면
    name = "제목은 쪽의 바탕 위에 있고 바탕과 다른 면이 없다 (책의 쪽 모두와 작업실, 두 지면과 읽기 설정)"
    try:
        for scheme in ("light", "dark"):
            ctx = browser.new_context(viewport={"width": 1024, "height": 768}, color_scheme=scheme)
            try:
                page = ctx.new_page()
                page.goto(base + "workshop.html")
                page.wait_for_load_state("load")
                # 틀 카드의 몸(표와 그 머리 칸, 소제목)은 자료를 받은 뒤에 그려진다. 그려진 뒤에 재야 그 머리도 본다
                page.wait_for_function("document.querySelector('#frame-card-body .fc')", timeout=30000)
                before = len(titles)
                measure_titles(page, f"workshop.html (기기 {scheme})", False)
                if len(titles) > before and titles[-1]["card"] != 1:
                    title_bad.append(f"workshop.html (기기 {scheme}): 틀 카드 {titles[-1]['card']}개")
            finally:
                ctx.close()
        want = 4 * len(pages) + 2
        if len(titles) < want and not title_bad:
            title_bad.append(f"쪽 {want - len(titles)}개를 재지 못함(대비 검사가 그 지면에서 멈췄다)")
        out.append({"name": name, "ok": not title_bad and len(titles) == want,
                    "detail": "\n".join(title_bad[:8]) or (f"잰 쪽 {len(titles)}개(바람 {want}개). 쪽의 제목 {sum(t['h1'] + t['chap'] + t['card'] for t in titles):,}개가 "
                                                              f"모두 쪽의 바탕({', '.join(sorted({t['body'] for t in titles}))}) 위에 면, 테, 윤곽 없이 있고, "
                                                              f"영역의 머리 {sum(t['heads'] for t in titles):,}개가 제 면을 칠하지 않는다")})
    except Exception as e:  # noqa: BLE001
        out.append({"name": name, "ok": False, "detail": f"{type(e).__name__}: {e}"[:500]})
    # 쪽 머리의 짧은 스크립트(press/build.py 의 READING_BOOT)만으로 고른 지면이 드는가: book.js 를 막고 연다.
    # 이것이 든다는 것은 모듈(book.js)을 기다리지 않고 첫 그림부터 고른 지면이라는 뜻이다
    name = "책: 읽기 설정으로 고른 지면이 book.js 없이 쪽 머리의 스크립트만으로 첫 그림 전에 든다"
    ctx = browser.new_context(viewport={"width": 1024, "height": 768}, color_scheme="light")
    try:
        ctx.add_init_script(f"try {{ localStorage.setItem({json.dumps(READING_KEY)}, JSON.stringify({{theme: 'dark', justify: 'on'}})); }} catch (e) {{}}")
        ctx.route("**/static/book.js", lambda r: r.abort())
        page = ctx.new_page()
        bad = []
        for pname in pages:
            page.goto(base + pname)
            got = page.evaluate("() => [document.documentElement.dataset.theme || '', document.documentElement.dataset.justify || '', "
                                "getComputedStyle(document.body).backgroundColor, !!document.querySelector('details.reading')]")
            if got[0] != "dark" or got[1] != "on" or got[2] != paper["dark"] or got[3]:
                bad.append(f"{pname}: {got}")
        out.append({"name": name, "ok": not bad, "detail": "\n".join(bad) or f"쪽 {len(pages)}개 모두 data-theme=dark, data-justify=on, 지면 {paper['dark']}"})
    except Exception as e:  # noqa: BLE001
        out.append({"name": name, "ok": False, "detail": f"{type(e).__name__}: {e}"[:500]})
    finally:
        ctx.close()
    return out


# 스크립트 없이: 쪽의 글이 그려졌는가. 접어 둔 것(<details> 의 안, 이름 풀이)과 화면 읽기만을 위한 것(감춘 머리행)은 뺀다
NOSCRIPT_JS = """() => {
  const art = document.querySelector('main article');
  const folded = (e) => (e.closest('details') && !e.closest('details').open && !e.matches('summary') && !e.closest('summary')) || e.closest('.gloss');
  const items = [...art.querySelectorAll('h1, h2, h3, p, li, pre, table, figure, figcaption, caption, summary, nav, .verdict')].filter((e) => !folded(e));
  const blank = items.filter((e) => !e.getClientRects().length || !e.textContent.trim()).map((e) => `${e.tagName.toLowerCase()}.${e.className || ''}`);
  const hidden = [...art.querySelectorAll('[hidden]')].length;
  const links = [...document.querySelectorAll('a[href]')].map((a) => a.getAttribute('href'))
    .filter((h) => !/^[a-z]+:/.test(h) && !h.startsWith('#'));
  const ids = new Set([...document.querySelectorAll('[id]')].map((e) => e.id));
  const anchors = [...document.querySelectorAll('a[href^="#"]')].map((a) => a.getAttribute('href').slice(1)).filter((h) => h && !ids.has(h));
  return {items: items.length, blank: blank.slice(0, 5), nblank: blank.length, hidden, text: art.innerText.length,
          buttons: document.querySelectorAll('button, input, select, textarea').length, reading: !!document.querySelector('details.reading'),
          links: [...new Set(links)], anchors: anchors.slice(0, 5)};
}"""


def run_book_noscript(browser, base):
    """4단계 조건 6: 스크립트를 끈 브라우저에서 책 전체가 읽힌다. 쪽마다 글이 그려지고, 스크립트가 붙이는 것이 없고, 쪽 사이와
    쪽 안의 고리가 모두 과녁을 가리키는지 390, 1024px 에서 본다. 도판을 고치라고 말하는 두 쪽은 지금은 고칠 수 없다고 적는다(PG-23)."""
    import urllib.request
    out, pages = [], book_pages()
    for w, h in ((390, 844), (1024, 768)):
        name = f"스크립트를 끈 책 폭 {w}px: 쪽 모두의 글이 그려지고 고리가 모두 과녁을 가리킨다"
        ctx = browser.new_context(viewport={"width": w, "height": h}, java_script_enabled=False)
        bad, total, chars, links = [], 0, 0, set()
        try:
            page = ctx.new_page()
            for pname in pages:
                page.goto(base + pname)
                page.wait_for_load_state("load")
                m = page.evaluate(NOSCRIPT_JS)
                total += m["items"]
                chars += m["text"]
                links |= set(m["links"])
                if m["nblank"] or m["hidden"] or m["buttons"] or m["reading"] or m["anchors"] or m["text"] < 200:
                    bad.append(f"{pname}: 빈 블록 {m['nblank']} {m['blank']} · 감춘 것 {m['hidden']} · 단추 {m['buttons']} · "
                               f"읽기 설정 {m['reading']} · 과녁 없는 고리 {m['anchors']} · 글자 {m['text']}")
            if "ch05.html" in pages:
                page.goto(base + "ch05.html")
                v = page.evaluate("() => { const e = document.querySelector('#fig-5-1 p.verdict'); return e && e.getClientRects().length ? e.textContent : ''; }")
                if not v.startswith("결과:"):
                    bad.append(f"ch05.html: 도판 5-1 의 인쇄 상태 판정 줄이 보이지 않음 ({v!r})")
            for pname in ("index.html", "ch11.html"):
                page.goto(base + pname)
                v = page.evaluate("() => [...document.querySelectorAll('p.tnote[data-note]')].map((e) => e.innerText)")
                if len(v) != 1 or not v[0].endswith("돌아옵니다. 지금은 스크립트가 꺼져 있어 고칠 수 없습니다."):
                    bad.append(f"{pname}: 고칠 수 없다는 말이 보이지 않음 ({v!r})")
            # 쪽 사이의 고리: 그 쪽이 있고, #과녁이 있으면 그 쪽에 그 id 가 있다
            missing, bodies = [], {}
            for href in sorted(links):
                target, _, frag = href.partition("#")
                if target in ("", ".", "./"):
                    target = "index.html"   # 차례의 고리(./)
                try:
                    if target not in bodies:
                        with urllib.request.urlopen(base + target, timeout=30) as r:
                            bodies[target] = r.read().decode("utf-8", "replace") if r.status == 200 else None
                    if bodies[target] is None:
                        missing.append(f"{href} (쪽 없음)")
                    elif frag and f'id="{frag}"' not in bodies[target]:
                        missing.append(f"{href} (과녁 없음)")
                except Exception as e:  # noqa: BLE001
                    missing.append(f"{href} {type(e).__name__}")
            if missing:
                bad.append(f"없는 쪽을 가리키는 고리: {missing[:5]}")
            out.append({"name": name, "ok": not bad, "detail": "\n".join(bad) or
                        f"쪽 {len(pages)}개, 그려진 블록 {total}개, 글자 {chars:,}자, 쪽 밖으로 가는 고리 {len(links)}개 모두 있음"})
        except Exception as e:  # noqa: BLE001
            out.append({"name": name, "ok": False, "detail": f"{type(e).__name__}: {e}"[:500]})
        finally:
            ctx.close()
    return out



def run_lesson_keyboard(browser, base, kind):
    """연습 2 를 키보드만으로 끝낸다(5단계 조건 6의 첫째, PG-07b). 11장을 처음부터 Tab 으로 지나 연습 2 의 도판(11-2)의 7행 번호에
    닿고 Enter 로 지우면 합격의 문단이 보인다. 마우스와 시험 입구의 누르기를 쓰지 않는다(엔진을 띄우는 것만 시험 입구로 한다)."""
    out = []
    ctx = browser.new_context(viewport={"width": 1024, "height": 768})
    try:
        page = ctx.new_page()
        page.goto(base + "ch11.html?selftest=1")
        page.wait_for_function("window.book", timeout=30000)
        page.evaluate("() => window.book.ready()")
        sel = '#fig-11-2 button.slot[data-slot="row7"]'
        tab = keys(kind)["tab"]
        steps = 0
        while not page.evaluate("(s) => Boolean(document.activeElement && document.activeElement.matches(s))", sel):
            page.keyboard.press(tab)
            steps += 1
            if steps > 800:
                raise AssertionError("Tab 으로 연습 2 의 7행 번호에 닿지 못했습니다")
        page.keyboard.press("Enter")
        page.wait_for_function("window.book.state('11-2').state === 'proofed' || window.book.state('11-2').state === 'print'",
                               timeout=120000, polling=100)
        hint = page.evaluate("() => window.book.hint('11-2')")
        visible = page.evaluate("() => { const p = document.querySelector('#fig-11-2 p.hint.pass'); return Boolean(p && !p.hidden && p.offsetParent); }")
        out.append({"name": f"연습 2 를 키보드만으로 끝낸다 ({kind}): Tab 으로 7행 번호에 가서 Enter 를 누르면 합격의 문단이 보인다",
                    "ok": hint == "pass" and visible, "detail": f"{tab} {steps}번 · 보인 문단 {hint} · 보임 {visible}"})
    except Exception as e:  # noqa: BLE001
        out.append({"name": f"연습 2 를 키보드만으로 끝낸다 ({kind})", "ok": False, "detail": f"{type(e).__name__}: {e}"})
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
            opts = {"firefox_user_prefs": {"accessibility.tabfocus": 7}} if args.browser == "firefox" and MAC else {}
            try:
                browser = kind.launch(channel=args.channel, **opts) if args.channel else kind.launch(**opts)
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
                items += run_receipt_feed(browser, base)
            except Exception as e:  # noqa: BLE001
                items.append({"name": "영수증이 나오는 움직임", "ok": False, "detail": f"{type(e).__name__}: {e}"[:500]})
            try:
                items += run_book_margins(browser, base)
            except Exception as e:  # noqa: BLE001
                items.append({"name": "책의 방주 상자", "ok": False, "detail": f"{type(e).__name__}: {e}"[:500]})
            try:
                items += run_book_slots(browser, base, args.browser)
                items += run_lesson_keyboard(browser, base, args.browser)
            except Exception as e:  # noqa: BLE001
                items.append({"name": "자리 키보드", "ok": False, "detail": f"{type(e).__name__}: {e}"[:500]})
            try:
                items += run_book_fonts(browser, base)
            except Exception as e:  # noqa: BLE001
                items.append({"name": "책의 글꼴 요청", "ok": False, "detail": f"{type(e).__name__}: {e}"[:500]})
            try:
                items += run_book_reflow(browser, base)
            except Exception as e:  # noqa: BLE001
                items.append({"name": "책의 폭별 배치와 대비", "ok": False, "detail": f"{type(e).__name__}: {e}"[:500]})
            try:
                items += run_book_noscript(browser, base)
            except Exception as e:  # noqa: BLE001
                items.append({"name": "스크립트 없이 읽는 책", "ok": False, "detail": f"{type(e).__name__}: {e}"[:500]})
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
