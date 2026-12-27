// 책의 살아 있는 도판 (설계 3.5절, 3.6절, 4절. 10절 3단계 PG-05c, 5단계 PG-07a).
//
// 빌드가 찍은 도판은 인쇄 상태다. 스크립트가 꺼져 있으면 거기서 끝난다. 이 스크립트는 figure.plate[data-plate] 의
// 자리(data-slots)를 붙이고, 독자가 고치면 즉시 표시를 하고 워커에 {plate, slots} 를 보낸다. 자리는 네 종류와 원문
// 입력이다(press/slots.py 의 머리 주석): 행 지우기는 표의 행 번호의 단추이고, 낱말 바꾸기(<select>), 수 바꾸기([-] [+]),
// 서식으로 한 행 짓기(칸마다 <select>, 허락되면 원문 한 줄), 원문 입력(<textarea>)은 도판의 자리 줄(div.slots)에 원문의
// 그 줄과 함께 놓는다. 자리를 원문에 적용하는 일, check, 조판, 채점은 모두 워커의 파이썬(press/slots.py 의 plate_request)이
// 한다. 이 스크립트는 결과를 해석하지 않는다. 워커가 지어 준 HTML 조각(표, 판정 줄, 이 도판 밖, 해석 오류의 자리, 교정지)을
// 제자리에 갈아 끼우고, 지운 행을 인쇄 상태의 행으로 삭제선과 함께 그 자리에 다시 놓을 뿐이다(즉시 표시). 진술을 읽지
// 못한 판(해석 오류)에서는 표를 마지막으로 읽은 판 그대로 흐리게 남긴다(설계 3.4절 표의 1).
//
// 원문 입력(설계 3.5절): spellcheck="false". 한 줄은 Enter, 여러 줄은 Ctrl+Enter(⌘+Enter)로 찍고 옆에 늘 [찍기]가 있다.
// isComposing 이 참이거나 keyCode 가 229 인 keydown 은 확정으로 보지 않고, 조합 중에는 칸의 값을 건드리지 않는다.
// 검사는 찍었을 때만 돈다. 예외는 하나다: 찍은 글을 검사기가 없어 묻지 못했으면, 그 뒤의 [답 내기]가 칸에 있는 글을 그대로 묻는다(requiz).
//
// 도판의 네 상태(설계 3.6절): 인쇄(print) → 받는 중(loading) → 검사 중(checking) → 교정(proofed).
//   받는 중과 검사 중: 교정지에 aria-busy 와 "아래는 고치기 전의 결과입니다" 띠, 글자는 보조색. 판정 줄 바로 앞에 알림, 3초 뒤 [그만두기].
//   검사기나 빌드가 찍어 둔 결과를 받지 못하면 자리의 조작을 되돌린 뒤에 받지 못했다고 알린다(FAILED_NOTE). 자리는 열어
//   두고 원문 칸에 쓴 글도 그대로 둔다: 다시 누르면 다시 받는다(PG-23). 받는 중에 그만둔 때도 같다(PG-22). 모든 자리를
//   되살리면 워커에 묻지 않고 인쇄 상태로 돌아간다(그 판이 인쇄 상태다).
//
// 엔진(설계 4절): 쪽마다 모듈 워커 하나(static/worker.js, 작업실과 같은 파일). 첫 살아 있는 도판이 화면에 들어오고
// 쪽의 첫 그리기가 끝난 뒤에 받기 시작한다(글꼴과 본문이 먼저다). 640px 미만, 터치 기기, 데이터 절약 설정에서는 독자가
// 처음 누를 때 받는다. 받기 전에 sessionStorage 에 표시를 남기고 성공하면 지운다. 표시가 남아 있으면(탭이 죽어 다시
// 열림) 저절로 받지 않는다(설계 3.7절). 받는 동안은 3초 뒤 [그만두기], 90초에 끊는다. 작업의 시계는 워커가 작업을
// 시작했다고 알린 때부터 탭이 보이는 동안만 세고, 3초 뒤 [그만두기]를 보인다. 감시 장치는 진전으로 잰다(설계 4절. PG-18):
// 워커는 명령 하나가 끝날 때마다, questions 는 변이 하나가 끝날 때마다 진행을 알리고, 마지막 진전(없으면 작업 시작) 뒤로
// 30초가 지나면 워커를 끝내고 다시 만든다. 그래서 명령이 둘인 연습의 도판도 명령 하나와 변이 하나마다 30초를 받는다(작업실과
// 같은 선). 끊기거나 그만두거나 검사기가 멈추면 결과는 인쇄 상태로 되돌리고 독자가 원문 칸에 쓴 글은 칸에 그대로 둔다(PG-18.
// 받지 못한 때도 같다. PG-23).
// 끊겼을 때의 알림은 아래 CUT_NOTE 한 곳에 있다. 도판마다 가장 최근 작업 하나만 남긴다.
//
// 면주의 읽기 설정(설계 3.2절)은 static/reading.js 에 있고, 이 스크립트가 들인다.
//
// 연습(설계 6.3절. 10절 5단계 PG-07b): 연습의 살아 있는 도판(data-lesson 이 있는 것)은 워커가 채점해 준 판정(lesson: 합격이나
// 보일 힌트의 id)대로 힌트의 자리(div.hints)에서 그 문단만 보이고 나머지를 감춘다. 힌트의 글은 빌드가 찍어 둔 것이다.
// 자리와 문항이 함께 있는 연습(연습 7, 9)은 도판 바로 아래에 문항 도판(id 가 도판의 id 에 "-q")이 있다. 도판은 그 문항에 마지막으로
// [답 내기]를 한 답을 워커의 요청(quiz)에 싣고, [답 내기]를 누르면 고친 도판을 그 답으로 다시 채점한다(워커는 같은 원문과 명령을
// 다시 돌리지 않는다. press/slots.py 의 reuse). 합격과 진행 표시(차례의 ✓)는 위의 도판이 보인다(PG-18).
// 명령이 둘인 연습의 도판(연습 7~9)은 교정지 뒤에 앞서 돈 명령의 교정지(div.prior)를 싣고, 워커가 지어 준 것으로 함께 갈아 끼운다.
// data-states 가 있는 연습의 도판(연습 6)은 워커에 묻지 않는다. 워커가 그 명령을 다 돌리지 못해서다(test --impl 은 구현을 별도
// 프로세스로 돌리는데 Pyodide 에는 프로세스가 없다). 빌드가 자리의 전 조합을 워커와 같은 함수로 네이티브에서 돌려 plates.json 의
// states 에 실어 두었으므로, 고른 조합의 결과를 받아 같은 길로 갈아 끼운다(엔진은 받지 않는다).
// 문항만 있는 연습(figure.lesson[data-quiz]. 연습 1, 5)은 검사기를 돌리지 않는다. [답 내기]를 누르면 고른 답의 판정을 빌드의
// 판정표(site/engine/proofs.json. 빌드가 전 조합을 채점기로 증명한 것)에서 읽어 힌트를 보이고, 접어 둔 풀이를 연다. 답을 낸
// 뒤에야 보일 결과(div.after: 연습 5 의 diff)는 그때 보인다. 모든 문항에 답해야 [답 내기]가 눌린다. 연습 1 의 두 얼굴
// (div.faces)은 [조판 | 원문] 전환이 되고, 원문이 먼저다(설계 3.3절, 6.4절). 스크립트가 없으면 인쇄 상태 그대로다.
//
// 진행 표시, 독해 기록, 적재 표시(10절 5단계 PG-07f)는 아래 "진행 표시와 독해 기록"의 머리 주석을 본다.
// 감사 열(6장의 도판 6-3)과 전환 도판(연습 5 의 살아 있는 별지)은 아래 Column 과 Versions 의 머리 주석을 본다(5단계 PG-07c).
// 7장의 문답 도판(도판 7-1)은 아래 Dialogue 의 머리 주석을 본다(5단계 PG-07d).
//
// 자체 검사(static/selftest.js)를 위한 인자는 ?selftest=1 과 함께일 때만 듣는다.
//   manual=1  저절로 받지 않고 첫 누름에서 받는다(받는 중의 띠를 확실히 보려고)
//   block=1   엔진을 막은 상태: Pyodide 를 같은 출처의 없는 주소에서 받게 해 받기가 실패한다
// 시험 입구 window.book.adopt 는 자체 검사가 쪽에 넣은 자리의 견본(책에 싣지 않는 도판)을 살린다(PG-07a).

import "./reading.js";   // 면주의 읽기 설정. 문서 한 벌의 쪽과 작업실도 같은 모듈을 쓴다

const params = new URLSearchParams(location.search);
const SELFTEST = params.has("selftest");
const MANUAL = SELFTEST && params.has("manual");
const BLOCK = SELFTEST && params.has("block");
const LOADING_MARK = "goethe-book:engine-loading";
const ENGINE_BASE = new URL("../engine/", import.meta.url);
const SLOW_MS = 3000;
const LOAD_LIMIT_MS = 90000;
const JOB_LIMIT_MS = 30000;
let jobLimitMs = JOB_LIMIT_MS;   // 자체 검사만 바꾼다(window.book.limit)
const IS_MAC = /Mac|iPhone|iPad/.test(navigator.platform || navigator.userAgent);   // 작업실과 같은 셈이다(workshop.js)
// 감시 장치가 작업을 끊었을 때의 알림(PG-18). 문구는 이 한 곳에서 바꾼다. kept 는 독자가 원문 칸에 쓴 글이 칸에 남아 있을 때만
// cut 과 advice 사이에 붙는다. 후보와 승인은 PG-18 의 PR 본문의 "남은 질문"이다
const CUT_NOTE = {
  cut: "검사가 30초 동안 진전이 없어 끊었습니다. 인쇄된 결과로 되돌렸습니다.",
  kept: "쓰신 원문은 칸에 그대로 두었습니다.",
  advice: "범위가 크면 탐색이 오래 걸립니다.",
};
// 받지 못했을 때의 알림(PG-23, 결정 353). result 는 검사기를 쓰지 않고 빌드가 찍어 둔 결과를 받는 도판(6-3, 11-6)의 것이다.
// 두 알림의 가운데에 붙는 글(쓰신 원문은 …)은 끊었을 때와 같은 문장이다
const FAILED_NOTE = {
  engine: "검사기를 받지 못했습니다. 인쇄된 결과로 되돌렸습니다.",
  result: "결과를 받지 못했습니다. 인쇄된 결과로 되돌렸습니다.",
  advice: "인터넷 연결을 확인하고 다시 누르십시오.",
};
const noteOf = (...parts) => parts.filter(Boolean).join(" ");
function cutNote(kept) { return noteOf(CUT_NOTE.cut, kept && CUT_NOTE.kept, CUT_NOTE.advice); }
function failedNote(what, kept) { return noteOf(FAILED_NOTE[what], kept && CUT_NOTE.kept, FAILED_NOTE.advice); }

const session = {
  get(k) { try { return sessionStorage.getItem(k); } catch { return null; } },
  set(k, v) { try { sessionStorage.setItem(k, v); } catch { /* 저장이 막혀도 돈다 */ } },
  del(k) { try { sessionStorage.removeItem(k); } catch { /* 무시 */ } },
};

async function getJSON(url) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(`HTTP ${r.status} ${url}`);
  return r.json();
}

function fragment(html) {
  const t = document.createElement("template");
  t.innerHTML = html;
  return t.content;
}

// 영수증이 나오는 것(결정 271): 독자의 조작으로 새 결과가 오면 그 영수증의 조각을 출력구 아래부터 차례로 드러낸다. clip-path 만
// 움직이고(자리, 크기, DOM, 글, 속성은 그대로다) 끝나면 아무것도 남기지 않는다(fill: backwards). 첫 조각은 180ms, 뒤 조각들은
// 120ms 뒤에 320ms 에 함께 연다(8단). 판정과 결과는 이미 DOM 에 있으므로 기다리지 않는다. 동작 줄이기에서는 돌리지 않는다
// (양식의 clip-path: none 이 한 번 더 덮는다). 쪽을 열 때와 결과를 내지 못해 인쇄 상태로 되돌릴 때는 부르지 않고, 돌던 것도
// 거둔다(unfeed). 같은 결과를 다시 고른 때(같은 단계, 같은 답)도 부르지 않는다.
const STILL = matchMedia("(prefers-reduced-motion: reduce)");
const FEED = [{ clipPath: "inset(-4px -12px calc(100% - 3px) -12px)" }, { clipPath: "inset(-4px -12px -12px -12px)" }];
function unfeed(pieces) {
  for (const e of pieces) if (typeof e.getAnimations === "function") for (const a of e.getAnimations()) if (a.id === "feed") a.cancel();
}
function feed(pieces) {
  const list = [...pieces].filter((e) => e.getClientRects().length);
  unfeed(list);
  if (STILL.matches || !list.length || typeof list[0].animate !== "function") return;
  list.forEach((e, i) => {
    const a = e.animate(FEED, { duration: i ? 320 : 180, delay: i ? 120 : 0, easing: "steps(8, end)", fill: "backwards" });
    a.id = "feed";
  });
}
// 도판의 영수증 조각: 판정 줄, 이 도판 밖, 해석 오류, 교정지(DOM 의 차례). 연습의 힌트는 책의 글이라 넣지 않는다
const RECEIPT = ":scope > :is(p.verdict, p.away, div.perror, .proof)";

// 고친 도판에서는 판정 줄이 창의 아래에 붙고(.touched), 일이 길어지거나 결과를 내지 못하면 그 위에 알림이 선다. 방금 누른 조작 c 를 이들이
// 덮으면 창을 민다. 알림이 [그만두기]까지 보일 자리(NOTE_ROOM)를 함께 비워, 다음 누름에 알림이 떠도 다시 밀지 않는다. 그보다 높은 알림(좁은
// 창의 세 줄)이 떠 있으면 그 위까지 민다. 조작의 머리는 면주 아래에 남긴다
const NOTE_ROOM = 70;
const headBottom = () => { const h = document.querySelector(".runhead"); return h ? h.getBoundingClientRect().bottom : 0; };
const inWindow = (c) => { const r = c && c.getClientRects().length ? c.getBoundingClientRect() : null; return Boolean(r) && r.bottom > headBottom() && r.top < innerHeight; };
function uncover(fig, c) {
  if (!c) return;
  const v = fig.querySelector(":scope > p.verdict");
  const sticks = (e) => e && !e.hidden && getComputedStyle(e).position === "sticky";
  const a = c.getBoundingClientRect();
  if (a.top >= innerHeight) return;   // 창 밖의 것은 덮인 것이 아니다. 긴 판정은 창 아래로 이어지므로 겹치는지만 보면 읽던 자리에서 창을 빼앗는다
  // 가로로는 조작의 가운데가 덮였는지 본다. 판면 왼쪽의 행 번호는 영수증의 가장자리와 조금 겹칠 뿐이라, 밀면 같은 자리를 다시 눌러 되돌리지 못한다
  const x = (a.left + a.right) / 2;
  const over = [v, fig.querySelector(":scope > .engnote")].filter(sticks).map((e) => e.getBoundingClientRect());
  if (!over.some((b) => a.top < b.bottom && a.bottom > b.top && x > b.left && x < b.right)) return;
  const line = Math.min(innerHeight - (sticks(v) ? v.offsetHeight + parseFloat(getComputedStyle(v).bottom) : 0) - NOTE_ROOM,   // 긴 판정은 창의 40%까지만 붙는다
    ...over.map((b) => b.top));
  const by = Math.min(a.bottom - line + 4, a.top - headBottom() - 8);
  if (by > 0) window.scrollBy({ top: by, behavior: "instant" });
  hush(fig);
}
// 창을 밀면 가만히 있던 포인터(손가락이 누르던 자리) 밑에 붙은 줄의 고리나 [그만두기]가 온다. 같은 자리를 다시 눌러 엉뚱한 줄로 뛰거나 일을
// 그만두지 않게 그 누름은 흘린다. 포인터를 움직이거나 딴 곳을 누르거나 글쇠를 누르면 풀고, 흘린 뒤 1초가 지나도 푼다. pointer-events 로 막으면
// 누름이 붙은 줄 뒤의 표에 닿으므로 쓰지 않는다
let pressedAt = null, unhush = null;
addEventListener("pointerdown", (ev) => { pressedAt = [ev.clientX, ev.clientY]; }, true);
function hush(fig) {
  if (unhush) unhush();
  const at = pressedAt;
  if (!at) return;   // 자판으로만 쓴다
  let t = 0;
  const moved = (ev) => { if (Math.hypot(ev.clientX - at[0], ev.clientY - at[1]) > (ev.pointerType === "touch" ? 24 : 8)) off(); };
  const eat = (ev) => {
    const bar = ev.target.closest("p.verdict, .engnote");
    if (!bar || bar.parentElement !== fig) return;
    ev.preventDefault();
    ev.stopPropagation();
    clearTimeout(t);
    t = setTimeout(off, 1000);
  };
  const off = () => {
    unhush = null;
    clearTimeout(t);
    for (const k of ["pointermove", "pointerdown"]) removeEventListener(k, moved, true);
    removeEventListener("keydown", off, true);
    removeEventListener("click", eat, true);
  };
  unhush = off;
  for (const k of ["pointermove", "pointerdown"]) addEventListener(k, moved, true);
  addEventListener("keydown", off, true);
  addEventListener("click", eat, true);
}

// ───────────────────────── 엔진 ─────────────────────────

class Engine {
  constructor() {
    this.state = "idle"; // idle | loading | ready | failed
    this.worker = null;
    this.seq = 0;
    this.current = null;
    this.pending = new Map(); // 도판 id → 기다리는 작업 (도판마다 가장 최근 하나)
    this.listeners = new Set();
    this.loadSlow = false;
    this.data = null;
    this.readyPromise = null;
    this.timings = {};
    this.warm = false; // 한 번이라도 떴는가. 끊긴 뒤 다시 띄우는 동안(loading)을 첫 받기와 가른다
    this.extra = new Map(); // plates.json 밖의 도판(자체 검사가 넣는 자리의 견본. 책에 싣지 않는다)
  }

  on(fn) { this.listeners.add(fn); }
  changed() { this.listeners.forEach((fn) => fn()); }

  async loadData() {
    if (!this.data) {
      const manifest = await getJSON(new URL("manifest.json", ENGINE_BASE));
      const plates = await getJSON(new URL(manifest.plates.file, ENGINE_BASE));
      this.data = { manifest, plates: new Map(plates.plates.map((p) => [p.id, p])) };
    }
    return this.data;
  }

  start() {
    if (this.state === "loading" || this.state === "ready") return this.readyPromise;
    this.state = "loading";
    this.loadSlow = false;
    session.set(LOADING_MARK, "1");
    this.readyPromise = new Promise((resolve, reject) => { this.readyResolve = resolve; this.readyReject = reject; });
    this.readyPromise.catch(() => {});
    this.changed();
    const gen = (this.gen = (this.gen || 0) + 1);
    this.loadTimers = [
      setTimeout(() => { if (this.gen === gen && this.state === "loading") { this.loadSlow = true; this.changed(); } }, SLOW_MS),
      setTimeout(() => { if (this.gen === gen && this.state === "loading") this.fail("검사기를 받는 데 90초가 넘었습니다"); }, LOAD_LIMIT_MS),
    ];
    this.loadData().then(({ manifest }) => {
      if (this.gen !== gen || this.state !== "loading") return;
      performance.mark("book-engine-start");   // 이 뒤에야 워커가 Pyodide 를 요청한다(3단계 조건 6)
      this.timings.engineStart = performance.now();
      const w = new Worker(new URL("worker.js", import.meta.url), { type: "module" });
      this.worker = w;
      w.onmessage = (ev) => { if (this.worker === w) this.onMessage(ev.data); };
      w.onerror = (ev) => { if (this.worker === w) this.onWorkerError(ev.message || "워커가 멈췄습니다"); };
      const at = (p) => new URL(p, ENGINE_BASE).href;
      const pkg = manifest.engine.package;
      this.initId = ++this.seq;
      w.postMessage({
        id: this.initId, cmd: "init",
        indexURL: BLOCK ? new URL("blocked-engine/", ENGINE_BASE).href : manifest.pyodide.indexURL,
        engineURL: at(manifest.engine.file), engineSha256: manifest.engine.sha256,
        packageFiles: pkg.files.map((f) => ({ path: `${pkg.dir}/${f.name}`, url: at(f.file), sha256: f.sha256 })),
        runnerURL: at(manifest.runner.file), runnerSha256: manifest.runner.sha256,
        pressFiles: manifest.press.files.filter((f) => f.name !== "runner.py").map((f) => ({ path: f.name, url: at(f.file), sha256: f.sha256 })),
      });
    }, (e) => { if (this.gen === gen) this.fail(String(e && e.message ? e.message : e)); });
    return this.readyPromise;
  }

  clearLoadTimers() { (this.loadTimers || []).forEach(clearTimeout); this.loadTimers = []; }

  fail(reason) {
    this.clearLoadTimers();
    if (this.worker) this.worker.terminate();
    this.worker = null;
    this.state = "failed";
    session.del(LOADING_MARK);
    if (this.readyReject) this.readyReject(new Error(reason));
    const all = [this.current, ...this.pending.values()].filter(Boolean);
    this.current = null;
    this.pending.clear();
    all.forEach((j) => j.resolve({ failed: reason }));
    this.changed();
  }

  // 처음 받는 중의 [그만두기]: 받던 것을 버리고 처음으로 돌아간다. 이 기기가 못 하는 것이 아니므로 다시 누르면 다시 받는다
  quit() {
    this.clearLoadTimers();
    if (this.worker) this.worker.terminate();
    this.worker = null;
    this.state = "idle";
    session.del(LOADING_MARK);
    this.readyReject(new Error("받기를 그만두었습니다"));
    const all = [...this.pending.values()];
    this.pending.clear();
    all.forEach((j) => j.resolve({ cut: "unloaded" }));
    this.changed();
  }

  onWorkerError(message) {
    if (this.state === "loading") { this.fail(message); return; }
    if (this.current) this.cut("crashed", message);
  }

  onMessage(msg) {
    if (msg.id === this.initId) {
      this.clearLoadTimers();
      if (msg.ok) {
        this.state = "ready";
        this.warm = true;
        this.info = msg.result;
        this.timings.ready = performance.now();
        session.del(LOADING_MARK);
        this.readyResolve(msg.result);
        this.next();
        this.changed();
      } else {
        this.fail(msg.error);
      }
      return;
    }
    const cur = this.current;
    if (!cur || msg.id !== cur.id) return;
    if (msg.started) {
      cur.startedAt = performance.now();
      this.startClock(cur);
      cur.onStarted();
      return;
    }
    if (msg.progress) {
      // 명령 하나나 질문 뽑기의 변이 하나가 끝났다. 감시의 시계는 이것을 진전으로 센다(진전 뒤의 보이는 시간을 0 부터 다시 센다)
      cur.sinceProgressMs = 0;
      cur.progress = msg.progress;
      return;
    }
    this.stopClock(cur);
    this.current = null;
    this.next();
    this.changed();
    cur.resolve(msg.ok ? { result: msg.result, startedAt: cur.startedAt } : { error: msg.error });
  }

  // 탭이 보이는 동안의 시간만 센다(작업실과 같은 셈). 한 번에 1초를 넘게 더하지 않는다. visibleMs 는 작업 시작부터,
  // sinceProgressMs 는 마지막 진전(없으면 작업 시작)부터다. 감시 장치는 sinceProgressMs 가 JOB_LIMIT_MS 를 넘으면 끊는다(PG-18).
  startClock(cur) {
    cur.visibleMs = 0;
    cur.sinceProgressMs = 0;
    const add = (d) => { cur.visibleMs += d; cur.sinceProgressMs += d; };
    let last = performance.now();
    let wasVisible = document.visibilityState === "visible";
    cur.onVis = () => {
      const now = performance.now();
      if (document.visibilityState === "visible") { last = now; wasVisible = true; }
      else { if (wasVisible) add(Math.min(now - last, 1000)); last = now; wasVisible = false; }
    };
    document.addEventListener("visibilitychange", cur.onVis);
    cur.clock = setInterval(() => {
      const now = performance.now();
      const visible = document.visibilityState === "visible";
      if (visible && wasVisible) add(Math.min(now - last, 1000));
      last = now;
      wasVisible = visible;
      if (!cur.slow && cur.visibleMs > SLOW_MS) { cur.slow = true; this.changed(); }
      if (cur.sinceProgressMs > jobLimitMs) this.cut("timeout");
    }, 200);
  }

  stopClock(cur) {
    if (cur && cur.clock) clearInterval(cur.clock);
    if (cur && cur.onVis) document.removeEventListener("visibilitychange", cur.onVis);
  }

  // 지금 도는 작업을 끊는다. 워커를 끝내고 곧바로 새로 만든다(설계 4절). 기다리던 작업은 새 워커에서 돈다.
  cut(reason, detail) {
    const cur = this.current;
    if (!cur) return;
    this.stopClock(cur);
    this.current = null;
    if (this.worker) this.worker.terminate();
    this.worker = null;
    this.state = "idle";
    this.start();
    cur.resolve({ cut: reason, detail, visibleMs: cur.visibleMs, sinceProgressMs: cur.sinceProgressMs, progress: cur.progress || null });
  }

  // [그만두기]: 처음 받는 중이면 받기를 그만두고(quit), 검사 중이면 그 도판의 작업을 끊는다. 끊긴 뒤 워커를 다시 띄우는
  // 중(warm 이고 loading)이면 엔진은 그대로 띄우고 그 도판의 기다리는 작업만 뺀다(이 기기가 못 하는 것이 아니다).
  stop(key) {
    if (this.state === "loading" && !this.warm) { this.quit(); return; }
    const p = this.pending.get(key);
    if (p) { this.pending.delete(key); p.resolve({ cut: "stopped" }); }
    if (this.current && this.current.key === key) this.cut("stopped");
    this.changed();
  }

  // 도판의 기다리는 작업을 뺀다(자리를 모두 되살려 인쇄 상태로 돌아갈 때). 도는 작업의 결과는 받는 쪽이 버린다.
  drop(key) {
    const p = this.pending.get(key);
    if (p) { this.pending.delete(key); p.resolve({ superseded: true }); }
  }

  // key 는 대기열의 자리다(도판마다 하나. 자체 검사의 견본은 따로). plateId 는 plates.json 의 도판이다.
  submit(key, plateId, request, onStarted) {
    return new Promise((resolve) => {
      const old = this.pending.get(key);
      if (old) old.resolve({ superseded: true });
      this.pending.set(key, { key, plateId, request, resolve, onStarted });
      if (this.state === "idle" || this.state === "failed") this.start();
      this.next();
      this.changed();
    });
  }

  next() {
    if (this.state !== "ready" || this.current || !this.pending.size) return;
    const [key, entry] = this.pending.entries().next().value;
    this.pending.delete(key);
    entry.id = ++this.seq;
    this.current = entry;
    const plate = this.extra.get(entry.plateId) || this.data.plates.get(entry.plateId);
    this.worker.postMessage({ id: entry.id, cmd: "plate", plate, slots: entry.request.slots, expect: entry.request.expect || null,
      quiz: entry.request.quiz || null });
  }
}

// ───────────────────────── 도판 ─────────────────────────

// 자리의 종류(press/slots.py 의 머리 주석). data-slots 의 자리 가운데 kind 를 적지 않은 것은 행 지우기다(3단계의 꼴).
// 행 지우기는 표의 행 번호에 단추를 붙이고, 다른 자리는 도판의 "자리 줄"(div.slots)에 원문의 그 줄과 함께 놓는다.
// 자리 줄은 워커가 지어 준 조각을 갈아 끼워도 그대로 남는다(쓰던 원문 칸과 초점, 조합 중의 글을 잃지 않는다).
const kindOf = (m) => m.kind || "row";

function defaultValue(m) {
  switch (kindOf(m)) {
    case "row": return { deleted: false };
    case "word": return { choice: m.old };
    case "number": return { value: Number(m.old) };
    case "compose": return { fields: null };
    default: return { text: m.lines.join("\n") };
  }
}

// 고른 값이 원문 그대로인가(지우지 않은 행, old 를 고른 낱말과 수, 짓지 않은 행, 원문과 같은 글). press/slots.py 의
// check_value 와 같은 판단이다. 모든 자리가 원문 그대로이면 워커에 묻지 않고 인쇄 상태로 돌아간다.
function isDefault(m, v) {
  switch (kindOf(m)) {
    case "row": return !v.deleted;
    case "word": return v.choice === m.old;
    case "number": return String(v.value) === m.old;
    case "compose": return "raw" in v ? !v.raw.trim() : v.fields === null;
    default: return v.text === m.lines.join("\n");
  }
}

function el(tag, cls, text) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text !== undefined) e.textContent = text;
  return e;
}

const SLOT_LINE = "자리 줄";   // 안내에서 고리가 되는 말
// 고치는 조작(행 번호, 낱말, 수, 원문 칸, [찍기])과, 그것을 도판 안에서 다시 찾는 선택자. 표와 자리의 요소는 결과가 올 때 갈린다
const CONTROL = "button.slot, button.step, button.print, select.slot, textarea.src-in";
function controlKey(c) {
  const data = ["slot", "step", "field"].filter((k) => c.dataset[k] !== undefined).map((k) => `[data-${k}="${CSS.escape(c.dataset[k])}"]`);
  return `${c.tagName.toLowerCase()}.${c.classList[0]}${data.join("")}`;
}

class Plate {
  constructor(figure, engine) {
    this.el = figure;
    this.engine = engine;
    this.id = figure.dataset.plate;
    this.fid = figure.id;
    this.marks = JSON.parse(figure.dataset.slots);
    this.rowMarks = this.marks.filter((m) => kindOf(m) === "row");
    this.chosen = Object.fromEntries(this.marks.map((m) => [m.id, defaultValue(m)]));
    this.controls = new Map();   // 자리 id → 자리 줄의 조작(되돌릴 때 쓴다)
    this.state = "print";
    this.seq = 0;
    this.note = "";
    this.last = null;
    // 인쇄 상태를 그대로 남긴다. 되살릴 때와, 지운 행을 그 자리에 다시 놓을 때 쓴다
    this.printed = {
      table: figure.querySelector("table.lc").cloneNode(true),
      verdict: figure.querySelector("p.verdict").innerHTML,
      outside: figure.querySelector("p.away") ? figure.querySelector("p.away").outerHTML : "",
      proof: figure.querySelector("pre.out").cloneNode(true),
      prior: figure.querySelector(".proof > div.prior") ? figure.querySelector(".proof > div.prior").cloneNode(true) : null,
    };
    this.quiz = null;   // 도판 아래의 문항 도판(연습 7, 9). 쪽을 다 읽은 뒤에 이어 준다(linkQuizzes)
    this.unasked = false;   // 검사기가 없어 묻지 못한 글이 원문 칸에 남아 있는가. 결과가 올 때까지 참이다. [답 내기]는 그 칸의 글로 묻는다(requiz)
    this.asker = null;   // 이 도판에 다시 물은 [답 내기]. 그 뒤에 도판을 만지면 비운다. 창은 이 단추나 도판에서 누른 조작에 맞춘다(steady)
    this.order = [...this.printed.table.querySelectorAll("tr[data-row]")].map((tr) => tr.dataset.row);
    // 연습의 도판: 인쇄 상태에 보이는 힌트(합격이면 "pass", 없으면 null)
    this.hints = figure.querySelector("div.hints");
    this.printed.hint = openHints(this.hints);
    this.statesOnly = figure.dataset.states === "1";
    this.build();
    this.decorate();
    this.paint();
    engine.on(() => this.paint());
  }

  // 방주의 안내, 자리 줄, 판정 줄 앞의 알림 자리. 스크립트가 붙이므로 스크립트가 꺼진 화면에는 없다(설계 3.2절 "살아 있는 자리").
  build() {
    const rows = this.rowMarks.map((m) => Number(m.row)).sort((a, b) => a - b);
    const side = el("div", "side");
    const hint = el("p", "slotnote");
    const says = [];
    if (rows.length) says.push(`▸ ${rows.map((r) => r + "행").join("과 ")}의 번호를 눌러 그 행을 지워 볼 수 있습니다.`);
    // 자리 줄의 안내. 그 도판에 없는 조작은 말하지 않는다: 낱말과 수의 자리만 있는 도판(연습 3, 4, 6과 도판 4-1. PG-07b)과 원문 칸만 있는
    // 도판(연습 7, 8, 9. PG-23). 단축키는 쓰는 기기의 것 하나만 적는다: macOS 는 Control+Return 을 제 단축키로 쓰므로 Safari 에서는
    // 쪽에 닿지 않는다(결정 350)
    const kinds = new Set(this.marks.map(kindOf).filter((k) => k !== "row"));
    if (kinds.size && [...kinds].every((k) => k === "word" || k === "number")) {
      const what = kinds.has("word") && kinds.has("number") ? "낱말과 수를" : kinds.has("word") ? "낱말을" : "수를";
      says.push(`▸ 아래 자리 줄에서 ${what} 바꿔 볼 수 있습니다.`);
    } else if (kinds.size === 1 && kinds.has("text")) {
      const combo = !this.marks.some((m) => m.multiline) ? "Enter" : IS_MAC ? "Command+Enter" : "Ctrl+Enter";
      says.push(`▸ 아래 자리 줄에서 원문을 고치고 [찍기]나 ${combo}로 찍어 볼 수 있습니다.`);
    } else if (kinds.size) {
      says.push("▸ 아래 자리 줄에서 낱말과 수를 바꾸고, 행을 짓고, 원문을 고쳐 볼 수 있습니다. 원문 칸은 Enter(여러 줄이면 Ctrl+Enter나 Command+Enter)나 [찍기]로 찍습니다.");
    }
    // "자리 줄"은 그 줄로 가는 고리다: 도판의 표가 길어 한 창 넘게 떨어져 있다
    says.join(" ").split(SLOT_LINE).forEach((s, i) => {
      if (i) { const a = el("a", "", SLOT_LINE); a.href = `#${this.fid}-slots`; hint.append(a); }
      hint.append(s);
    });
    this.hint = hint;
    this.status = el("p", "engnote");
    this.status.setAttribute("aria-live", "polite");
    this.statusText = el("span");
    this.stopBtn = el("button", "stop", "그만두기");
    this.stopBtn.type = "button";
    this.stopBtn.hidden = true;
    this.stopBtn.addEventListener("click", () => this.engine.stop(this.id));
    this.status.append(this.statusText, " ", this.stopBtn);
    side.append(hint);
    this.el.querySelector("figcaption").after(side);
    this.band = el("p", "band", "아래는 고치기 전의 결과입니다");
    this.pressed = null;   // 마지막으로 누른 조작(고르개). 표는 갈아 끼우므로 요소가 아니라 찾는 글로 든다
    this.el.addEventListener("click", (ev) => {
      const c = ev.target.closest(CONTROL);
      if (c && this.el.contains(c)) this.pressed = controlKey(c);
      this.asker = null;
      const b = ev.target.closest("table.lc button.slot");
      if (b && this.el.contains(b)) this.toggle(b.dataset.slot);
      this.openProofFor(ev.target.closest("a[href^='#']"));
    }, true);
    this.el.addEventListener("focusin", (ev) => { if (ev.target.matches(CONTROL)) this.pressed = controlKey(ev.target); });
    const others = this.marks.filter((m) => kindOf(m) !== "row");
    if (others.length) {
      const strip = el("div", "slots");
      strip.id = `${this.fid}-slots`;
      strip.setAttribute("role", "group");
      strip.setAttribute("aria-label", "고칠 수 있는 자리");
      for (const m of others) strip.append(this.slotLine(m));
      this.el.querySelector("p.verdict").before(strip);
    }
    // 진행과 [그만두기]와 실패의 알림은 판정 줄 바로 앞에 두고, 보이는 동안 도판 안에서 창의 아래에 붙인다(book.css). 도판은 길어서
    // 캡션 곁의 방주에 두면 누른 자리에서 보이지 않는다(설계 3.4절 1, 3.6절. PG-22)
    this.el.querySelector("p.verdict").before(this.status);
    new ResizeObserver(() => this.measure()).observe(this.el.querySelector("p.verdict"));   // 창의 폭이 바뀌면 판정 줄의 높이도 바뀐다
  }

  // ── 자리 줄: 낱말, 수, 한 행 짓기, 원문 입력 ──

  // 원문의 한 줄을 고정폭으로 놓고, 자리의 낱말 자리에 조작을 끼운다. 조작 밖의 글은 원문 그대로다.
  codeLine(text, at, len, control) {
    const code = el("code", "sline");
    code.lang = "en";
    code.translate = false;
    code.append(text.slice(0, at), control, text.slice(at + len));
    return code;
  }

  slotLine(m) {
    const kind = kindOf(m);
    const box = el("div", "sl");
    box.dataset.slot = m.id;
    box.dataset.kind = kind;
    const head = el("p", "sh");
    if (kind === "compose") head.textContent = `${m.label} · ${m.file} ${m.after}행 뒤`;
    else if (kind === "text") head.textContent = `${m.file} ${m.line}${m.lines.length > 1 ? "–" + (m.line + m.lines.length - 1) : ""}행`;
    else head.textContent = `${m.file} ${m.line}행`;
    box.append(head);
    if (kind === "word") {
      const sel = el("select", "slot");
      sel.dataset.slot = m.id;
      sel.setAttribute("aria-label", `${m.file} ${m.line}행의 ${m.old}`);
      for (const c of m.choices) { const o = el("option", "", c); o.value = c; sel.append(o); }
      sel.value = m.old;
      sel.addEventListener("change", () => this.set(m.id, { choice: sel.value }));
      box.append(this.codeLine(m.text, m.at, m.old.length, sel));
      this.controls.set(m.id, { reset: (v) => { sel.value = v.choice; } });
    } else if (kind === "number") {
      const num = el("span", "num");
      const minus = el("button", "step", "-");
      const plus = el("button", "step", "+");
      const out = el("output", "", m.old);
      minus.type = plus.type = "button";
      minus.dataset.slot = plus.dataset.slot = m.id;
      minus.dataset.step = "-1";
      plus.dataset.step = "1";
      minus.setAttribute("aria-label", `${m.file} ${m.line}행의 수를 하나 줄이기`);
      plus.setAttribute("aria-label", `${m.file} ${m.line}행의 수를 하나 늘리기`);
      out.setAttribute("aria-live", "polite");
      const name = /\S+\s+$/.exec(m.text.slice(0, m.at));   // 수의 이름(on_hand)
      const from = name ? name.index : m.at;
      num.append(m.text.slice(from, m.at), minus, out, plus);
      // 끝값의 단추는 꺼졌다고 알리고(aria-disabled) 누름은 아래 step 이 흘린다. disabled 로 끄면 방금 누른 단추에서 초점이 사라진다
      const show = (v) => {
        out.textContent = String(v);
        for (const [b, end] of [[minus, v <= m.min], [plus, v >= m.max]]) {
          if (end) b.setAttribute("aria-disabled", "true"); else b.removeAttribute("aria-disabled");
        }
        num.classList.toggle("end", v >= m.max);
      };
      const step = (d) => {
        const v = this.chosen[m.id].value + d;
        if (v < m.min || v > m.max) return this.op || Promise.resolve();
        show(v);
        return this.set(m.id, { value: v });
      };
      minus.addEventListener("click", () => step(-1));
      plus.addEventListener("click", () => step(1));
      // 이름과 수도 누르는 자리다(설계 3.2절 "살아 있는 자리"의 on_hand 1): 누르면 하나 늘린다. 글을 끌어 고른 것은 누른 것이 아니다. 수를 빠르게
      // 이어 누른 것은 누른 것이므로 브라우저가 낱말을 고르지 않게 막는다. 자판은 두 단추를 쓴다
      num.addEventListener("mousedown", (e) => { if (e.detail > 1 && e.target.closest("output")) e.preventDefault(); });
      num.addEventListener("click", (e) => {
        if (e.target.closest("button") || String(getSelection())) return;
        this.pressed = controlKey(plus);
        step(1);
      });
      show(Number(m.old));
      box.append(this.codeLine(m.text, from, m.at + m.old.length - from, num));
      this.controls.set(m.id, { reset: (v) => show(v.value) });
    } else if (kind === "compose") {
      const sels = {};
      const code = el("code", "sline");
      code.lang = "en";
      code.translate = false;
      let last = 0;
      const holes = /\{([A-Za-z_][A-Za-z0-9_]*)\}/g;
      let hit;
      while ((hit = holes.exec(m.template))) {
        code.append(m.template.slice(last, hit.index));
        const f = m.fields.find((x) => x.name === hit[1]);
        const sel = el("select", "slot");
        sel.dataset.slot = m.id;
        sel.dataset.field = f.name;
        sel.setAttribute("aria-label", `${m.label}: ${f.name}`);
        const blank = el("option", "", "?");   // 아직 고르지 않음
        blank.value = "";
        sel.append(blank);
        for (const c of f.choices) { const o = el("option", "", c); o.value = c; sel.append(o); }
        sel.addEventListener("change", () => {
          const vals = Object.fromEntries(Object.entries(sels).map(([k, s]) => [k, s.value]));
          const full = Object.values(vals).every(Boolean);
          if (raw && full) raw.setValue("");
          this.set(m.id, { fields: full ? vals : null });
        });
        sels[f.name] = sel;
        code.append(sel);
        last = hit.index + hit[0].length;
      }
      code.append(m.template.slice(last));
      box.append(code);
      let raw = null;
      if (m.raw) {
        raw = this.textBox(m, [""], false, `${m.label}: 원문 한 줄`, (text) => {
          Object.values(sels).forEach((s) => { s.value = ""; });
          return this.set(m.id, { raw: text });
        });
        box.append(raw.wrap);
      }
      this.controls.set(m.id, {
        // keepText 이면 원문 한 줄의 칸은 그대로 둔다(끊긴 뒤에도 독자가 쓴 글을 남긴다. PG-18)
        reset: (_v, keepText) => { Object.values(sels).forEach((s) => { s.value = ""; }); if (raw && !keepText) raw.setValue(""); },
        draft: raw ? () => Boolean(raw.value().trim()) : null,
      });
    } else {
      const t = this.textBox(m, m.lines, m.multiline, `${m.file} ${m.line}행의 원문`, (text) => this.set(m.id, { text }));
      box.append(t.wrap);
      this.controls.set(m.id, { reset: (v) => t.setValue(v.text), draft: () => t.value() !== m.lines.join("\n"), typed: () => ({ text: t.value() }) });
    }
    return box;
  }

  // 원문 입력의 칸(설계 3.5절): <textarea> 에 spellcheck="false". 한 줄은 Enter, 여러 줄은 Ctrl+Enter(⌘+Enter)로 찍고,
  // 옆에 늘 [찍기]가 있다. isComposing 이 참이거나 keyCode 가 229 인 keydown 은 확정으로 보지 않는다(한글 조합 중의 Enter).
  // 조합 중에는 값을 건드리지 않는다: 되돌릴 값은 조합이 끝난 뒤에 넣는다. 치는 것만으로는 검사하지 않는다.
  textBox(m, lines, multiline, label, commit) {
    const wrap = el("div", "tin");
    const ta = el("textarea", "src-in");
    ta.dataset.slot = m.id;
    ta.spellcheck = false;
    ta.lang = "en";
    ta.translate = false;
    ta.setAttribute("autocapitalize", "off");
    ta.setAttribute("autocomplete", "off");
    ta.setAttribute("autocorrect", "off");
    ta.setAttribute("aria-label", label);
    ta.rows = Math.max(multiline ? 2 : 1, lines.length);   // 여러 줄을 적는 칸은 처음부터 두 줄 높이다
    ta.wrap = multiline ? "off" : "soft";
    ta.value = lines.join("\n");
    if (!multiline) ta.setAttribute("aria-multiline", "false");
    // 한 줄 칸은 넘치는 글을 접어 다 보인다(고칠 낱말이 칸 밖에 숨지 않게. PG-22). 값은 그대로 한 줄이다
    const fit = () => { if (!multiline) { ta.style.height = "auto"; ta.style.height = `${ta.scrollHeight + ta.offsetHeight - ta.clientHeight}px`; } };
    if (!multiline) {
      let was = 0;
      new ResizeObserver(() => { if (ta.offsetWidth !== was) { was = ta.offsetWidth; fit(); } }).observe(ta);
      ta.addEventListener("input", fit);
    }
    const btn = el("button", "print", "찍기");
    btn.type = "button";
    btn.dataset.slot = m.id;
    let composing = false;
    let later = null;   // 조합 중에 되돌리라는 값. 조합이 끝나면 넣는다
    const value = () => (multiline ? ta.value : ta.value.replace(/\r\n|\r|\n/g, " "));
    const fire = () => {
      ta.dataset.committed = value();
      return commit(value());
    };
    ta.addEventListener("compositionstart", () => { composing = true; });
    ta.addEventListener("compositionend", () => {
      composing = false;
      if (later !== null) { ta.value = later; later = null; fit(); }
    });
    ta.addEventListener("keydown", (ev) => {
      if (ev.key !== "Enter") return;
      if (ev.isComposing || ev.keyCode === 229) return;   // 조합 중의 Enter 는 확정이 아니다
      if (multiline && !(ev.ctrlKey || ev.metaKey)) return; // 여러 줄에서 Enter 는 줄바꿈이다
      ev.preventDefault();
      this.lastCommit = fire();
    });
    btn.addEventListener("click", () => { this.lastCommit = fire(); });
    wrap.append(ta, " ", btn);
    return {
      wrap,
      setValue: (v) => { if (composing) later = v; else { ta.value = v; fit(); } },
      value: () => (composing && later !== null ? later : value()),
    };
  }

  label(m, deleted) { return `${m.row}행 ${deleted ? "되살리기" : "지우기"}`; }

  // 그 자리의 행. 삭제선과 함께 다시 놓은 인쇄 상태의 행(data-orig)이 먼저다. 지운 행과 같은 번호의 행을 새로 지었으면
  // 새 행은 자리가 아니다(지우기 단추를 달지 않는다).
  rowEl(m) {
    const t = this.el.querySelector("table.lc");
    return t.querySelector(`tr[data-orig][data-row="${CSS.escape(m.row)}"]`) || t.querySelector(`tr#${CSS.escape(this.fid + "-r" + m.row)}`);
  }

  // 표의 행 번호에 지우기 단추를 붙인다. 표를 갈아 끼울 때마다 다시 붙인다.
  decorate() {
    for (const m of this.rowMarks) {
      const tr = this.rowEl(m);
      if (!tr) continue;
      const th = tr.querySelector("th.no");
      if (th.querySelector("button.slot")) continue;
      const deleted = this.chosen[m.id].deleted;
      const b = document.createElement("button");
      b.type = "button";
      b.className = "slot";
      b.dataset.slot = m.id;
      b.textContent = m.row;
      b.setAttribute("aria-pressed", String(deleted));
      b.setAttribute("aria-label", this.label(m, deleted));
      b.title = this.label(m, deleted);
      th.textContent = "";
      th.append(b);
      tr.classList.toggle("struck", deleted);
    }
  }

  anyChosen() { return this.marks.some((m) => !isDefault(m, this.chosen[m.id])); }
  request() {
    const req = { slots: Object.fromEntries(this.marks.map((m) => [m.id, this.chosen[m.id]])) };
    if (this.quiz) req.quiz = { ...this.quiz.given };
    return req;
  }

  // 독자가 행 번호를 눌렀다. 즉시 삭제선(또는 되살림)을 보이고 워커에 묻는다.
  toggle(sid) {
    const m = this.rowMarks.find((x) => x.id === sid);
    if (!m) return this.op || Promise.resolve();
    const deleted = !this.chosen[sid].deleted;
    const tr = this.rowEl(m);
    if (tr) {
      tr.classList.toggle("struck", deleted);
      const b = tr.querySelector("button.slot");
      b.setAttribute("aria-pressed", String(deleted));
      b.setAttribute("aria-label", this.label(m, deleted));
      b.title = this.label(m, deleted);
    }
    return this.set(sid, { deleted });
  }

  // 자리 하나의 값을 바꾸고 워커에 묻는다. 모든 자리가 원문 그대로이면 묻지 않고 인쇄 상태로 돌아간다. 묻지 못한 글이 있던 도판에서 다시 찍은 글도
  // 결과가 올 때까지는 묻지 못한 글이다(unasked 는 그대로 둔다)
  set(sid, value) {
    this.chosen[sid] = value;
    this.asker = null;
    if (!this.anyChosen()) return this.reprint();
    this.note = "";
    this.clickedAt = performance.now();
    const mine = ++this.seq;
    if (this.statesOnly) {
      // 빌드가 찍어 둔 조합의 결과(press/build.py 의 state_key 와 같은 열쇠)
      this.state = "checking";
      this.paint();
      const key = this.marks.map((m) => JSON.stringify(this.chosen[m.id])).join("|");
      this.op = this.engine.loadData().then((d) => {
        const st = (d.plates.get(this.id).states || {})[key];
        return this.settle(mine, st ? { result: st } : { error: "빌드가 찍지 않은 조합입니다" });
      }, (e) => this.settle(mine, { failed: String(e && e.message ? e.message : e) }));
      return this.op;
    }
    return this.ask(mine);
  }

  // 모든 자리를 되살렸다: 그 판이 곧 인쇄 상태다. 워커에 묻지 않고, 묻던 것은 거둔다. 다른 결과가 보이던 때에만 독자의 조작이 낸 새 결과이므로
  // 영수증으로 나온다(결정 271). 받는 중이나 검사 중에 되돌리면 인쇄된 결과가 내내 보였으므로 내지 않는다
  reprint() {
    this.unasked = false;
    this.note = "";
    this.seq++;
    this.engine.drop(this.id);
    const shown = this.el.classList.contains("touched");
    this.steady(() => this.restore());
    this.state = "print";
    this.paint();
    if (shown) feed(this.el.querySelectorAll(RECEIPT));
    this.op = Promise.resolve({ printed: true });
    return this.op;
  }

  ask(mine) {
    this.state = this.engine.state === "ready" ? "checking" : "loading";
    this.paint();
    this.op = this.engine.submit(this.id, this.id, this.request(), () => {
      if (mine === this.seq) { this.state = "checking"; this.paint(); }
    }).then((r) => this.settle(mine, r));
    return this.op;
  }

  // 문항 도판에서 [답 내기]를 눌렀다(연습 7, 9). 고친 도판이면 그 답으로 다시 묻는다. 워커는 같은 원문과 명령을 다시 돌리지
  // 않고 채점만 다시 한다(press/slots.py 의 reuse). 고치지 않은 도판(인쇄 상태)은 문항과 함께 보아도 합격이 아니다(빌드의 증명).
  // 검사기가 없어 묻지 못한 글이 칸에 남았으면 다시 받아 칸에 지금 있는 글로 묻는다(결정 353). 그 글의 결과는 도판에 없으므로, 찍은 뒤에 고쳤어도
  // 보이는 글을 채점한다. 칸의 글이 원문 그대로면 물을 것이 없다: 앞서 찍은 글을 묻고 있었어도 거두고 인쇄 상태로 되돌린다. 결과가 보일 때의
  // [답 내기]는 그 결과를 낸 글, 곧 마지막으로 찍은 글을 채점한다
  requiz() {
    if (this.unasked) for (const m of this.marks) { const c = this.controls.get(m.id); if (c && c.typed) this.chosen[m.id] = c.typed(); }
    if (this.statesOnly || !(this.unasked || this.anyChosen())) return this.op || Promise.resolve();
    this.asker = this.quiz.btn;
    if (!this.anyChosen()) return this.reprint();
    this.note = "";
    this.clickedAt = performance.now();
    return this.ask(++this.seq);
  }

  settle(mine, r) {
    if (mine !== this.seq || r.superseded) return r;   // 더 새 조작이 있다. 그 결과를 기다린다
    const held = this.el.contains(document.activeElement);
    let c;   // 창에 붙들어 둔 조작(steady). 그사이 딴 곳으로 굴려 갔으면 없고, 창을 밀지 않는다
    if (r.result) {
      this.unasked = false;
      c = this.steady(() => this.apply(r.result));
      this.state = "proofed";
      this.last = { clickToProofMs: performance.now() - this.clickedAt, workerMs: r.result.ms, grade: r.result.grade };
    } else {
      // 받지 못함, 그만둠, 끊김, 워커의 오류: 자리의 조작을 되돌린 뒤에 알린다(설계 3.6절). 독자가 원문 칸에 쓴 글은 칸에 그대로
      // 둔다(PG-18, PG-23). 그 글은 찍지 않은 글이 되고, 다시 찍으면 다시 묻는다. 받지 못했던 것이면 그때 다시 받는다
      for (const m of this.marks) this.chosen[m.id] = defaultValue(m);
      let kept = false;
      c = this.steady(() => { this.restore(); kept = this.resetControls(true); });
      this.unasked = Boolean(this.quiz && kept && (r.failed || (r.cut && this.state === "loading")));   // 받는 중에 그만둔 것도 묻지 못한 것이다
      this.state = "print";
      this.note = r.failed ? failedNote(this.statesOnly ? "result" : "engine", kept)
        : r.cut === "timeout" ? cutNote(kept)
        : r.cut === "unloaded" ? "받기를 그만두었습니다. 다시 누르면 다시 받습니다."
        : r.cut === "stopped" ? "검사를 그만두었습니다. 인쇄된 결과로 되돌렸습니다."
        : r.cut ? `검사기가 멈췄습니다. 인쇄된 결과로 되돌렸습니다.`
        : `검사기가 결과를 내지 못했습니다. 인쇄된 결과로 되돌렸습니다.`;
      this.last = { error: r };
    }
    this.paint();
    if (c && c === this.asker) { if (!this.quiz.gone()) this.quiz.follow(); }   // 단추 아래의 말이 받는 중의 한 줄에서 여러 줄의 힌트로 바뀌었다
    else uncover(this.el, c);   // 결과의 판정 줄도, 내지 못했다는 알림도 다시 누를 조작을 덮지 않는다
    if (r.result) feed(this.el.querySelectorAll(RECEIPT));
    else if (held) this.refocus();
    return r;
  }

  // 고친 도판에서는 판정 줄이 창의 아래에 붙는다. 그 높이를 양식에 알려 알림이 그 위에 서고, 초점을 받은 조작이 비켜 서고, 긴 판정은 창의
  // 40%까지만 붙게 한다(book.css 의 --vb)
  measure() {
    if (this.el.classList.contains("touched")) this.el.style.setProperty("--vb", this.el.querySelector("p.verdict").offsetHeight + "px");
  }

  // 결과를 갈아 끼우면 위의 진술에 붙은 문장이 생기거나 사라져 그 아래가 밀린다. 방금 누른 조작이 창에 보이고 있었으면 그 자리에 붙들어 둔다.
  // 고쳐 쓰고 다시 누를 것이 손가락 밑에서 달아나지 않는다(PG-22). 이 도판에 다시 물은 [답 내기](도판 밖에 있다)가 보이면 그것을, 보이지 않으면
  // 도판 안에서 마지막으로 누른 것을 붙든다: 답을 내고 도판으로 굴려 올라가 있을 수 있다(PG-23). 표의 단추는 갈리므로 바꾼 뒤에 다시 찾는다.
  // 붙든 조작을 돌려준다. 보이는 것이 없으면 창을 움직이지 않고 아무것도 돌려주지 않는다
  steady(change) {
    const find = [() => this.asker, () => this.pressed && this.el.querySelector(this.pressed)].find((f) => inWindow(f()));
    const was = find && find().getBoundingClientRect().top;
    change();
    const c = find ? find() : null;
    const by = c && c.getClientRects().length ? c.getBoundingClientRect().top - was : 0;
    if (by) window.scrollBy({ top: by, behavior: "instant" });
    return c;
  }

  // 되돌린 뒤에 초점이 갈 곳을 잃었으면(감춰진 [그만두기], 꺼진 [달라진 줄만]) 누르던 조작으로, 누르던 것이 없으면 알림으로 옮긴다
  refocus() {
    const now = document.activeElement;
    if (now && now !== document.body && !now.disabled && now.getClientRects().length) return;
    const c = this.pressed && this.el.querySelector(this.pressed);
    if (c) { c.focus({ preventScroll: true }); return; }
    if (this.status.hidden) return;
    this.status.tabIndex = -1;
    this.status.focus({ preventScroll: true });
  }

  // 감춘 줄([달라진 줄만])로 가는 고리를 누르면 전문을 먼저 편다. 고리는 그 뒤에 브라우저가 따라간다
  openProofFor(link) {
    if (!link || !this.el.contains(link)) return;
    const to = document.getElementById(decodeURIComponent(link.getAttribute("href").slice(1)));
    if (to && to.closest(".proof.only-changed") && !to.getClientRects().length) this.setDiffView(false);
  }

  // 자리 줄의 조작을 지금 고른 값으로 되돌린다. keepText 이면 원문 칸(원문 입력과 한 행 짓기의 원문 한 줄)의 글은 그대로
  // 둔다(PG-18). 원문 그대로가 아닌 글이 칸에 남았으면 참을 돌려준다.
  resetControls(keepText) {
    let kept = false;
    for (const m of this.marks) {
      const c = this.controls.get(m.id);
      if (!c) continue;
      const draft = keepText && c.draft ? c.draft() : false;
      if (!(draft && kindOf(m) === "text")) c.reset(this.chosen[m.id], draft);
      kept = kept || draft;
    }
    return kept;
  }

  // 인쇄 상태로 되돌린다. 돌던 영수증의 움직임은 거둔다(결정 271)
  restore() {
    unfeed(this.el.querySelectorAll(RECEIPT));
    this.swapTable(this.printed.table.cloneNode(true));
    this.el.querySelector("p.verdict").innerHTML = this.printed.verdict;
    this.setOutside(this.printed.outside);
    this.setPerror("");
    this.el.querySelector("pre.out").replaceWith(this.printed.proof.cloneNode(true));
    this.setPrior(this.printed.prior ? this.printed.prior.outerHTML : "");
    this.el.classList.remove("touched", "unread");
    this.setDiffView(false);
    this.showHint(this.printed.hint);
  }

  // 힌트의 자리에서 그 문단 하나만 보인다(합격이면 "pass" 의 문단, null 이면 아무것도). 판정을 해석하지 않는다.
  showHint(id) {
    if (!this.hints) return;
    for (const p of this.hints.querySelectorAll("p.hint")) p.hidden = p.dataset.hint !== id;
    this.el.dataset.hint = id || "";
  }

  // 표를 갈아 끼운다. 초점이 표 안의 자리 단추에 있었으면 새 표의 같은 자리 단추로 옮긴다(키보드로 쓰는 독자).
  swapTable(table) {
    const old = this.el.querySelector("table.lc");
    const a = document.activeElement;
    const focused = a && old.contains(a) && a.matches("button.slot") ? a.dataset.slot : null;
    old.replaceWith(table);
    this.decorate();
    if (focused) {
      const b = table.querySelector(`button.slot[data-slot="${CSS.escape(focused)}"]`);
      if (b) b.focus({ preventScroll: true });
    }
  }

  setOutside(html) {
    const old = this.el.querySelector("p.away");
    const neu = html ? fragment(html).firstElementChild : null;
    if (old && neu) old.replaceWith(neu);
    else if (old) old.remove();
    else if (neu) this.el.querySelector("p.verdict").after(neu);
  }

  // 해석 오류의 자리(설계 3.4절 표의 1): 조판하지 않은 원문과 그 줄의 괘선, 줄 아래의 문장. 교정지 바로 앞에 둔다.
  setPerror(html) {
    const old = [...this.el.children].find((c) => c.classList.contains("perror") || (c.classList.contains("tnote") && c.dataset.perror));
    if (old) old.remove();
    const neu = html ? fragment(html).firstElementChild : null;
    if (!neu) return;
    if (neu.classList.contains("tnote")) neu.dataset.perror = "1";
    this.el.querySelector(".proof").before(neu);
  }

  // 워커가 지은 조각을 갈아 끼운다. 지운 행은 인쇄 상태의 행을 삭제선과 함께 원문의 자리에 다시 놓는다. 진술을 읽지
  // 못했으면(해석 오류) 표는 마지막으로 읽은 판을 흐리게 남긴다(설계 3.4절 표의 1).
  apply(res) {
    const html = res.html;
    if (html.table) {
      const table = fragment(html.table).firstElementChild;
      for (const row of res.struck) this.placeStruck(table, row);
      this.swapTable(table);
    }
    this.el.classList.toggle("unread", !html.table);
    this.el.querySelector("p.verdict").innerHTML = fragment(html.verdict).firstElementChild.innerHTML;
    this.setOutside(html.outside);
    this.setPerror(html.perror || "");
    this.el.querySelector("pre.out").replaceWith(fragment(html.proof).firstElementChild);
    if (html.prior !== undefined) this.setPrior(html.prior);
    this.el.classList.add("touched");
    this.setDiffView(this.diffOnly);
    if (res.lesson) this.showHint(res.lesson.pass ? "pass" : res.lesson.hint);
    if (res.lesson && res.lesson.pass) markDone(this.el);
  }

  // 앞서 돈 명령의 교정지(div.prior. 명령이 둘인 연습의 도판)를 갈아 끼운다. 도판의 교정지(pre.out) 바로 뒤다.
  setPrior(html) {
    const old = this.el.querySelector(".proof > div.prior");
    const neu = html ? fragment(html).firstElementChild : null;
    if (old && neu) old.replaceWith(neu);
    else if (old) old.remove();
    else if (neu) this.el.querySelector(".proof > pre.out").after(neu);
  }

  placeStruck(table, row) {
    const src = this.printed.table.querySelector(`tr[data-row="${CSS.escape(row)}"]`);
    if (!src) return;
    const state = src.closest("tbody").dataset.in;
    const tr = src.cloneNode(true);
    tr.classList.add("struck");
    tr.dataset.orig = "1";
    // 같은 번호의 행을 새로 지었으면(한 행 짓기) id 는 새 행의 것이다. 교정지와 방주의 고리가 새 행을 가리킨다
    if (table.querySelector(`tr#${CSS.escape(tr.id)}`)) tr.removeAttribute("id");
    const here = (r) => {
      const t = table.querySelector(`tr[data-row="${CSS.escape(r)}"]`);
      return t && t.closest("tbody").dataset.in === state ? t : null;
    };
    const k = this.order.indexOf(row);
    for (let i = k - 1; i >= 0; i--) {
      let prev = here(this.order[i]);
      if (prev) {
        while (prev.nextElementSibling && prev.nextElementSibling.classList.contains("res")) prev = prev.nextElementSibling;
        prev.after(tr);
        return;
      }
    }
    for (let i = k + 1; i < this.order.length; i++) {
      const next = here(this.order[i]);
      if (next) { next.before(tr); return; }
    }
    const body = [...table.tBodies].find((b) => b.dataset.in === state);
    if (body) body.querySelector("tr.grp").after(tr);
    else table.append(tr);
  }

  // 교정지의 [달라진 줄만 | 전문] (설계 3.4절 4). 전문은 DOM 에 그대로 있고 달라진 줄만 볼 때도 CSS 로 감출 뿐이다.
  setDiffView(only) {
    this.diffOnly = Boolean(only);
    const proof = this.el.querySelector(".proof");
    const some = Boolean(proof.querySelector("pre.out .pl.chg"));   // 달라진 줄이 하나도 없으면 전문을 보인다(빈 종이를 두지 않는다)
    const now = this.diffOnly && some;
    proof.classList.toggle("only-changed", now && this.el.classList.contains("touched"));
    let sw = proof.querySelector(".view");
    if (!this.el.classList.contains("touched")) { if (sw) sw.remove(); return; }
    if (!sw) {
      sw = document.createElement("span");
      sw.className = "view";
      const mk = (text, val) => {
        const b = document.createElement("button");
        b.type = "button";
        b.textContent = text;
        b.addEventListener("click", () => this.setDiffView(val));
        return b;
      };
      sw.append(" ", mk("달라진 줄만", true), " | ", mk("전문", false));
      proof.querySelector(".ph").append(sw);
    }
    const [a, b] = sw.querySelectorAll("button");
    a.setAttribute("aria-pressed", String(now));
    b.setAttribute("aria-pressed", String(!now));
    a.disabled = !some;
    a.title = some ? "" : "달라진 줄이 없습니다";
  }

  // 상태를 화면에 옮긴다: 교정지의 띠와 aria-busy, 판정 줄 앞의 알림과 [그만두기]. 띠와 알림은 도판의 높이를 바꾸므로 누른 조작을 붙들고 넣는다.
  // 스크롤 앵커가 없는 Safari 에서는 그 아래의 [답 내기]가 두 줄만큼 밀렸다(PG-23)
  paint() {
    clearTimeout(this.later);
    if (this.state === "loading" && this.engine.state === "ready") this.state = "checking";
    const busy = this.state === "loading" || this.state === "checking";
    const cur = this.engine.current;
    const mineRunning = cur && cur.key === this.id;
    let text = this.note;
    let stop = false;
    if (this.state === "loading") {
      text = this.engine.warm ? "검사기를 다시 띄우는 중입니다" : "검사기를 받는 중입니다 (약 6MB, 처음 한 번)";
      stop = this.engine.loadSlow;
    } else if (this.state === "checking") {
      text = mineRunning && cur.slow ? "아직 탐색하고 있습니다" : "검사하고 있습니다";
      stop = Boolean(mineRunning && cur.slow);
      // 검사는 거의 모두 0.4초 안에 끝난다. 그때마다 알림을 띄웠다 지우면 아래의 결과가 밀렸다 돌아오므로 0.6초 넘게 이어질 때 띄운다(작업실의
      // 진행 알림과 같다). 그동안은 띠와 보조색의 판정이 알린다. 이미 떠 있던 알림(받는 중)은 글만 바꾼다
      const left = 600 - (performance.now() - this.clickedAt);
      if (this.status.hidden && left > 0) { text = ""; this.later = setTimeout(() => this.paint(), left + 5); }
    }
    const onStop = document.activeElement === this.stopBtn;
    const came = this.status.hidden && Boolean(text);
    const c = this.steady(() => {
      this.el.dataset.state = this.state;   // 알림의 표시등도 이것이 켜고 끈다. 좁은 창에서는 등 하나에 알림이 한 줄 늘거나 준다
      const proof = this.el.querySelector(".proof");
      const pre = proof.querySelector("pre.out");
      proof.classList.toggle("stale", busy);
      if (busy) {
        pre.setAttribute("aria-busy", "true");
        if (!this.band.isConnected) proof.querySelector(".ph").after(this.band);
      } else {
        pre.removeAttribute("aria-busy");
        this.band.remove();
      }
      this.statusText.textContent = text;
      this.stopBtn.hidden = !stop;
      this.status.hidden = !text;
    });
    if (onStop && !stop) this.refocus();
    this.measure();
    if (came) uncover(this.el, c);
    if (this.quiz) this.quiz.echo();
  }
}

// ───────────────────────── 연습: 문항과 두 얼굴 (PG-07b) ─────────────────────────

// 힌트의 자리: 찍힌 쪽에는 인쇄 상태의 문단 하나와 모든 문단을 담은 <template> 이 있다(press/typeset.py 의 hints_html).
// template 의 문단을 모두 꺼내 놓고 인쇄 상태의 것만 보인다. 인쇄 상태에 보이던 힌트의 id(없으면 null)를 돌려준다.
function openHints(box) {
  if (!box) return null;
  const tpl = box.querySelector("template");
  const now = box.querySelector(":scope > p.hint");
  const shown = now ? now.dataset.hint : null;
  if (tpl) {
    box.replaceChildren(...tpl.content.cloneNode(true).children);
    for (const p of box.querySelectorAll("p.hint")) p.hidden = p.dataset.hint !== shown;
  }
  return shown;
}

let proofsPromise = null;
function proofs() {
  if (!proofsPromise) proofsPromise = getJSON(new URL("proofs.json", ENGINE_BASE)).catch((e) => { proofsPromise = null; throw e; });
  return proofsPromise;
}

class Quiz {
  constructor(figure) {
    this.el = figure;
    this.lesson = figure.dataset.quiz;
    const box = figure.querySelector("div.quiz");
    this.mode = box.dataset.form;
    // 찍힌 문항을 폼으로 바꾸고 보기마다 고르는 칸을 붙인다(찍힌 쪽에는 조작이 없다)
    this.form = document.createElement("form");
    this.form.className = "quiz";
    this.form.id = box.id;
    this.form.dataset.form = this.mode;
    this.form.dataset.lesson = box.dataset.lesson;
    this.form.append(...box.childNodes);
    box.replaceWith(this.form);
    for (const qi of this.form.querySelectorAll("div.qi")) {
      const ask = qi.querySelector("p.qa, p.ask");
      const list = qi.querySelector("ul.opts");
      list.setAttribute("role", this.mode === "choose" ? "radiogroup" : "group");
      if (ask) list.setAttribute("aria-labelledby", ask.id);
      for (const li of list.querySelectorAll("li.opt")) {
        const input = document.createElement("input");
        input.type = this.mode === "choose" ? "radio" : "checkbox";
        input.value = li.dataset.value;
        if (this.mode === "choose") input.name = `${figure.id}-${qi.dataset.item}`;
        else input.dataset.item = li.dataset.item;
        const label = el("label", "opt");
        label.append(input, " ", ...li.childNodes);
        li.append(label);
      }
    }
    this.marks = this.form.querySelector("div.qi.marks");
    this.hints = figure.querySelector("div.hints");
    openHints(this.hints);
    this.after = figure.querySelector("div.after");
    this.explains = [...figure.querySelectorAll("details.explain")];
    this.items = this.mode === "choose"
      ? [...this.form.querySelectorAll("div.qi")].map((f) => f.dataset.item)
      : [...this.form.querySelectorAll("input[data-item]")].map((i) => i.dataset.item);
    // 답을 내기 전에는 풀이와 답을 낸 뒤의 결과를 감춘다(스크립트가 없으면 인쇄 상태 그대로 보인다)
    this.explains.forEach((d) => { d.hidden = true; });
    if (this.after) this.after.hidden = true;
    const bar = el("p", "answer");
    this.btn = el("button", "submit", "답 내기");
    this.btn.type = "submit";
    bar.append(this.btn);
    this.form.append(bar);
    // 위의 도판이 채점하는 연습(7, 9)은 판정이 창 몇 개 위에 놓인다. 그 도판에 지금 보이는 힌트(합격)를 단추 아래에 한 번 더 보인다
    this.echoed = el("div", "hints echo");
    this.echoed.setAttribute("aria-live", "polite");
    this.echoed.hidden = true;
    bar.after(this.echoed);
    this.faceAt = {};   // 문항마다 마지막으로 답을 고를 때 보이던 얼굴(독해 기록. PG-07f)
    this.given = {};    // 마지막으로 [답 내기]를 한 답. 위의 도판(연습 7, 9)이 워커의 요청에 싣는다(PG-18)
    this.plate = null;
    this.form.addEventListener("change", (ev) => {
      const t = ev.target;
      const item = t && (t.dataset.item || (t.closest && t.closest("div.qi") ? t.closest("div.qi").dataset.item : null));
      if (item) this.faceAt[item] = faceOf(this.el);
      this.sync();
    });
    this.form.addEventListener("submit", (ev) => { ev.preventDefault(); this.op = this.submit(); });
    this.sync();
  }

  answers() {
    const out = {};
    if (this.mode === "choose") {
      for (const id of this.items) {
        const c = this.form.querySelector(`div.qi[data-item="${CSS.escape(id)}"] input:checked`);
        if (c) out[id] = c.value;
      }
    } else {
      for (const i of this.form.querySelectorAll("input[data-item]")) out[i.dataset.item] = i.checked ? this.marks.dataset.on : this.marks.dataset.off;
    }
    return out;
  }

  sync() { const a = this.answers(); this.btn.disabled = !this.items.every((id) => id in a); }

  // 판정표의 열쇠는 문항의 차례대로 답을 '|' 로 이은 것이다(press/build.py 의 quiz_key)
  async submit() {
    const a = this.answers();
    if (!this.items.every((id) => id in a)) return null;
    const key = this.items.map((id) => a[id]).join("|");
    this.given = { ...a };
    // 위의 도판(연습 7, 9)이 그 답으로 다시 채점한다. 이 도판의 판정표는 값이 모두 null 이어서 받을 것 없이 풀이만 편다
    if (this.plate) this.plate.requiz();
    this.at = this.btn.getBoundingClientRect().top;
    let got = null;
    if (!this.plate) {
      try {
        const p = (await proofs()).lessons.find((x) => x.lesson === this.lesson);
        got = p && key in p.table ? p.table[key] : undefined;
        this.say("");
      } catch (e) {
        got = undefined;
        this.say("채점표를 받지 못했습니다. 인터넷 연결을 확인하고 [답 내기]를 다시 누르십시오.");
      }
    }
    // 채점표를 기다리는 동안 위로 옮겨 간 사람은 끌고 오지 않는다. 읽던 문항은 앞의 풀이가 펴져도 그 자리에 붙든다(스크롤 앵커가 없는 브라우저도 있다)
    const gone = this.gone(), read = gone && [...this.form.children].find((e) => e.getBoundingClientRect().top >= headBottom());
    const y = read && read.getBoundingClientRect().top;
    this.sent = true;
    this.echo();
    this.explains.forEach((d) => { d.hidden = false; });
    // 답을 낸 뒤의 결과(판정 줄과 교정지)는 처음 펼 때 영수증으로 나온다(결정 271)
    const reveal = Boolean(this.after && this.after.hidden);
    if (this.after) this.after.hidden = false;
    if (reveal) feed(this.after.querySelectorAll("p.verdict, p.away, .proof"));
    const leaf = this.el.querySelector(".leaf");
    if (leaf && leaf.versions) leaf.versions.reveal();
    this.show(got === undefined ? null : got);
    if (read) window.scrollBy({ top: read.getBoundingClientRect().top - y, behavior: "instant" });
    if (!gone) this.follow();
    else if (this.said) this.form.after(this.said);   // 받지 못했다는 알림은 도판의 알림처럼 창의 아래에 붙는다. 풀이만 펴지면 채점이 끝난 줄 안다
    this.at = gone ? -Infinity : this.btn.getBoundingClientRect().top;   // 기다리는 동안 두 번 눌렀으면 뒤의 것도 같은 자리에서 잰다
    if (got === undefined) return { error: true };
    if (got === "pass") markDone(this.el);
    const logged = await logReading(this, a, got);
    return { is: got, key, logged };
  }

  // [답 내기]를 누른 뒤 위로 옮겨 갔는가: 단추가 누를 때보다 창에서 40px 넘게 내려가 있다. 휠 한 칸이면 넘고(48~100px), 손가락이 조금 미끄러진 것은
  // 세지 않는다. 아래로 간 사람은 단추 아래에 나올 판정을 찾는 것이라 세지 않는다(PG-24)
  gone() { return this.btn.getBoundingClientRect().top - this.at > 40; }

  show(id) {
    if (!this.hints) return;
    for (const p of this.hints.querySelectorAll("p.hint")) p.hidden = p.dataset.hint !== id;
    this.el.dataset.hint = id || "";
  }

  // 답을 내면 문항마다 [풀이]가 펴져 단추와 그 아래의 말(알림, 힌트)이 아래로 밀린다. 창 밖으로 나갔으면 그만큼 창을 민다
  follow() {
    const near = [this.said, this.echoed, this.hints && this.hints.querySelector("p.hint:not([hidden])")].find((e) => e && !e.hidden && e.getClientRects().length);
    if (!near) return;
    const r = near.getBoundingClientRect();
    const by = Math.min(r.bottom - innerHeight + 12, r.top - headBottom() - 8);
    if (by > 0) window.scrollBy({ top: by, behavior: "instant" });
  }

  // [답 내기] 아래의 알림(상태 표시창). 글이 없으면 요소도 없다. 위의 도판의 알림을 옮긴 것이면 소리는 도판의 것이 낸다
  say(text) {
    if (!text) { if (this.said) this.said.remove(); this.said = null; return; }
    if (!this.said) { this.said = el("p", "engnote"); if (!this.plate) this.said.setAttribute("role", "status"); this.echoed.before(this.said); }
    this.said.textContent = text;
  }

  // 위의 도판에 지금 보이는 힌트(합격)를 단추 아래에 옮겨 보인다. 앞에 그 도판의 이름을 고리로 단다. 답을 한 번 낸 뒤에만 한다. 검사기가
  // 없어 칸의 원문을 묻지 못한 동안에는 도판에 인쇄된 원문의 힌트가 있고, 그 힌트는 칸의 글과 맞지 않는다. 그때는 도판의 알림을 옮긴다(PG-23)
  echo() {
    if (!this.plate || !this.sent) return;
    const wait = this.plate.unasked;
    this.say(wait ? this.plate.statusText.textContent : "");
    const now = !wait && this.plate.hints && this.plate.hints.querySelector("p.hint:not([hidden])");
    this.echoed.hidden = !now;
    if (!now) { this.echoed.replaceChildren(); return; }
    const cap = this.plate.el.querySelector("figcaption").textContent.split(" · ")[0];
    const p = now.cloneNode(true);
    const a = el("a", "from", cap);
    a.href = "#" + this.plate.el.id;
    p.prepend(a, " ");
    if (this.echoed.textContent !== p.textContent) this.echoed.replaceChildren(p);
  }
}

// 두 얼굴(설계 3.3절): 원문이 먼저이고 [조판 | 원문]으로 바꾼다. 고른 얼굴은 data-face 에 남는다.
function attachFaces(box) {
  const src = box.querySelector(".src-face");
  const ts = box.querySelector("details.ts-face");
  const tsBody = el("div", "face ts-face");
  [...ts.childNodes].filter((n) => !(n.nodeType === 1 && n.tagName === "SUMMARY")).forEach((n) => tsBody.append(n));
  ts.replaceWith(tsBody);
  const sw = el("p", "faceview");
  const mk = (text, face) => {
    const b = el("button", "", text);
    b.type = "button";
    b.dataset.face = face;
    b.addEventListener("click", () => set(face));
    return b;
  };
  const bt = mk("조판", "typeset");
  const bs = mk("원문", "source");
  sw.append(bt, " | ", bs);
  box.prepend(sw);
  box.seen = [];   // 독자가 본 얼굴의 차례(독해 기록. PG-07f)
  const set = (face) => {
    box.dataset.face = face;
    if (!box.seen.includes(face)) box.seen.push(face);
    src.hidden = face !== "source";
    tsBody.hidden = face !== "typeset";
    bt.setAttribute("aria-pressed", String(face === "typeset"));
    bs.setAttribute("aria-pressed", String(face === "source"));
  };
  set("source");
  return set;
}

// 전환 도판(연습 5. 설계 3.7절, 3.3절. 10절 5단계 PG-07c): 살아 있는 별지(figure.plate.sheet)의 div.leaf 에 판 둘(원본과 v2)이 있다.
// 찍힌 쪽에서는 첫 판의 조판이 보이고 원문과 둘째 판은 접혀 있다. 이 스크립트는 [원본 | v2]와 [조판 | 원문] 전환을 붙인다. 판을
// 바꿔도 창의 스크롤 위치(와 원문 블록의 가로 스크롤)는 그대로다: 같은 자리에서 바꿔 본다. 얼굴은 두 판이 같이 쓴다. 고른 판과 얼굴은
// leaf 의 data-version, data-face 에 남는다(PG-07f 의 독해 기록이 읽는다). 달라진 줄(빌드가 판마다 data-chg 에 적은 줄 번호)의
// 세로줄은 답을 낸 뒤에만 긋는다(reveal).
let runheadTracked = false;
function trackRunhead() {
  if (runheadTracked) return;
  runheadTracked = true;
  const rh = document.querySelector(".runhead");
  const set = () => document.documentElement.style.setProperty("--rh", (rh ? rh.offsetHeight : 0) + "px");
  set();
  if (rh && "ResizeObserver" in window) new ResizeObserver(set).observe(rh);
}

class Versions {
  constructor(leaf) {
    this.leaf = leaf;
    this.fig = leaf.closest("figure");
    leaf.versions = this;
    this.vers = [...leaf.querySelectorAll(":scope > .ver")].map((v) => {
      let box = v;
      if (v.tagName === "DETAILS") {
        box = el("div", "ver");
        for (const a of v.getAttributeNames()) box.setAttribute(a, v.getAttribute(a));
        const sum = v.querySelector(":scope > .vh");   // 접은 판의 머리(press/build.py 의 versions_leaf)
        const head = el("p", "vh");
        head.append(...sum.childNodes);
        const rest = [...v.childNodes].filter((n) => n !== sum);
        box.append(head, ...rest);
        v.replaceWith(box);
      }
      const faces = box.querySelector(".faces");
      const det = faces.querySelector("details.src-face");
      const src = el("div", "face src-face");
      [...det.childNodes].filter((n) => !(n.nodeType === 1 && n.tagName === "SUMMARY")).forEach((n) => src.append(n));
      det.replaceWith(src);
      return { box, faces, ts: faces.querySelector(".ts-face"), src,
        chg: new Set((box.dataset.chg || "").split(" ").filter(Boolean).map(Number)) };
    });
    const mk = (text, on) => {
      const b = el("button", "", text);
      b.type = "button";
      b.addEventListener("click", on);
      return b;
    };
    this.vb = this.vers.map((v, k) => mk(v.box.dataset.label, () => this.version(k)));
    this.fb = { typeset: mk("조판", () => this.face("typeset")), source: mk("원문", () => this.face("source")) };
    // 전환은 별지를 읽는 동안 면주 바로 아래에 붙어 있다(비교하는 그 자리에서 바꾼다). 면주의 높이를 --rh 로 준다
    const bar = el("p", "verview");
    bar.append(this.vb[0], " | ", this.vb[1], " · ", this.fb.typeset, " | ", this.fb.source);
    leaf.prepend(bar);
    trackRunhead();
    this.v = 0;
    this.f = "typeset";
    this.paint();
  }

  // 보이는 판의 가로 스크롤 블록들(원문 블록, 표의 블록)
  scrollers(k) { return [...this.vers[k].box.querySelectorAll(".scroll")].filter((x) => x.offsetParent !== null); }

  // 창의 스크롤 위치와, 보이던 블록의 가로 스크롤을 그대로 둔 채 fn 으로 바꾼다(같은 차례의 블록에 옮긴다)
  keep(fn) {
    const x = window.scrollX, y = window.scrollY;
    const was = this.v;
    const lefts = this.scrollers(was).map((sc) => sc.scrollLeft);
    fn();
    const now = this.scrollers(this.v);
    now.forEach((sc, k) => { if (k < lefts.length) sc.scrollLeft = lefts[k]; });
    window.scrollTo(x, y);
  }

  version(k) { this.keep(() => { this.v = k; this.paint(); }); }
  face(f) { this.keep(() => { this.f = f; this.paint(); }); }

  paint() {
    this.vers.forEach((v, k) => {
      v.box.hidden = k !== this.v;
      v.faces.dataset.face = this.f;
      v.ts.hidden = this.f !== "typeset";
      v.src.hidden = this.f !== "source";
      this.vb[k].setAttribute("aria-pressed", String(k === this.v));
    });
    this.fb.typeset.setAttribute("aria-pressed", String(this.f === "typeset"));
    this.fb.source.setAttribute("aria-pressed", String(this.f === "source"));
    this.leaf.dataset.version = String(this.v);
    this.leaf.dataset.face = this.f;
    this.leaf.seen = this.leaf.seen || [];   // 독자가 본 얼굴의 차례(독해 기록. PG-07f)
    if (!this.leaf.seen.includes(this.f)) this.leaf.seen.push(this.f);
  }

  // 답을 낸 뒤: 판마다 달라진 줄(조판의 행과 문장의 줄, 원문의 줄)에 세로줄
  reveal() {
    for (const v of this.vers) {
      for (const n of v.box.querySelectorAll("[data-line]")) if (v.chg.has(Number(n.dataset.line))) n.classList.add("chg");
    }
    this.fig.dataset.answered = "1";
  }
}

// 감사 열(6장의 도판 6-3. 설계 3.4절 표의 8, 10절 5단계 조건 3. PG-07c): 빈 장부에서 증거를 한 명령씩 쌓으며 다시 돌린 감사를
// 열마다 놓은 표다. 인쇄 상태는 모든 열이 보이고 교정지는 마지막 열의 감사다. 이 스크립트는 열 머리(th[data-stage])를 단추로
// 바꾼다. 열 k 를 누르면 그 열까지만 보이고(뒤의 열은 자리를 남긴 채 비운다) 판정 줄과 교정지가 그 열의 감사로 바뀐다. 한 번에
// 한 명령씩 쌓으므로 지금 열의 다음 열까지만 누를 수 있고, 앞의 열로는 언제든 돌아간다. 워커에 묻지 않는다: 워커는 test --impl
// 과 감사가 다시 돌리는 test 를 돌리지 못하므로(Pyodide 에는 프로세스가 없다) 빌드가 열마다 네이티브로 돌린 결과를 plates.json 의
// 그 도판(column 이 참)의 stages 에 실어 두었다. 열 k(k ≥ 1)의 교정지는 앞 열의 교정지와 달라진 줄에 세로줄이 있다.
class Column {
  constructor(figure, engine) {
    this.el = figure;
    this.id = figure.dataset.column;
    this.engine = engine;
    this.heads = [...figure.querySelectorAll("table.column thead th[data-stage]")];
    this.last = this.heads.length - 1;
    this.stage = this.last;
    this.state = "print";
    this.note = "";
    this.op = null;
    this.seq = 0;
    this.printed = {
      verdict: figure.querySelector("p.verdict").outerHTML,
      head: figure.querySelector(".proof > p.ph").outerHTML,
      proof: figure.querySelector("pre.out").outerHTML,
    };
    const side = el("div", "side");
    this.hint = el("p", "slotnote", "▸ 열 머리를 차례로 눌러 빈 장부에서 증거를 한 명령씩 쌓아 볼 수 있습니다.");
    this.status = el("p", "engnote");
    this.status.setAttribute("aria-live", "polite");
    this.status.hidden = true;
    side.append(this.hint);
    figure.querySelector("figcaption").after(side);
    figure.querySelector("p.verdict").before(this.status);   // 도판의 알림과 같은 자리다(판정 줄 바로 앞. PG-22)
    this.buttons = this.heads.map((th, k) => {
      const b = el("button", "stage");
      b.type = "button";
      b.dataset.stage = String(k);
      b.append(...th.childNodes);
      b.addEventListener("click", () => { this.op = this.select(k); });
      th.append(b);
      return b;
    });
    this.paint();
  }

  // 지금 열까지 보이고, 다음 열까지 누를 수 있다
  paint() {
    for (const c of this.el.querySelectorAll("table.column td[data-stage]")) c.classList.toggle("later", Number(c.dataset.stage) > this.stage);
    this.buttons.forEach((b, k) => {
      b.setAttribute("aria-pressed", String(k <= this.stage));
      b.disabled = k > this.stage + 1;
    });
    this.el.dataset.stage = String(this.stage);
    this.el.dataset.state = this.state;
    this.status.hidden = !this.note;
    this.status.textContent = this.note;
  }

  swap(html) {
    const put = (sel, h) => { const now = this.el.querySelector(sel); now.replaceWith(fragment(h)); };
    // 판정 줄은 role="status" 인 그 요소의 안만 바꾼다(새 요소로 갈면 화면 낭독기가 알리지 않는다. Plate 와 같다)
    const v = fragment(html.verdict).firstElementChild;
    this.el.querySelector("p.verdict").innerHTML = v.innerHTML;
    put(".proof > p.ph", html.head);
    put("pre.out", html.proof);
  }

  async select(k) {
    if (k < 0 || k > this.last || k > this.stage + 1) return { refused: true };
    const mine = ++this.seq;
    const was = this.stage;
    const same = k === was && this.state === "proofed";   // 보이는 단계를 다시 골랐다: 영수증을 다시 내지 않는다
    this.stage = k;
    this.note = "";
    this.paint();
    let st;
    try {
      const d = await this.engine.loadData();
      st = ((d.plates.get(this.id) || {}).stages || [])[k];
    } catch (e) { st = undefined; }
    if (mine !== this.seq) return { superseded: true };
    if (!st) {
      // 빌드가 실은 결과를 받지 못했다: 인쇄 상태로 되돌린 뒤에 알린다(설계 3.6절)
      this.stage = this.last;
      this.state = "print";
      unfeed(this.el.querySelectorAll(RECEIPT));
      this.swap(this.printed);
      this.el.classList.remove("touched");
      this.note = failedNote("result");
      this.paint();
      uncover(this.el, this.buttons[k]);
      return { failed: true, from: was };
    }
    this.swap(st.html);
    this.state = "proofed";
    this.el.classList.add("touched");   // 바뀐 판정 줄이 창 안에 보이게 도판 안에서 창의 아래에 붙는다(book.css)
    this.paint();
    uncover(this.el, this.buttons[k]);
    if (!same) feed(this.el.querySelectorAll(RECEIPT));
    return { stage: k, unmet: st.unmet };
  }
}

// 문답 도판(7장의 도판 7-1. 설계 3.4절 표의 6, 3.8절, 6.5절. 10절 5단계 조건 4, PG-07d): 검사기의 질문 하나(section.q)에 답 단추
// 셋을 붙인다. 단추는 fieldset 과 legend 로 묶은 실제 <button> 이고, 이름과 물음은 빌드가 교정지의 그 질문의 끝줄에서 읽어 둔 것
// (data-answers, data-legend)이라 이 스크립트에는 글이 없다. 셋은 같은 꼴(무게가 같다)이고 정답 표시는 없다. 답마다 보일 것(글,
// 예시의 두 줄, 다시 돌린 결과)은 빌드가 찍어 template 에 두었으므로(press/build.py 의 qa_html) 누른 답의 것만 보인다. 다른 답을
// 누르면 그 답의 것으로 바뀐다. 워커와 엔진은 쓰지 않는다. 스크립트가 없으면 단추도 답도 없는 인쇄 상태다.
class Dialogue {
  constructor(item) {
    this.el = item;
    this.id = item.dataset.item;
    this.chosen = null;
    this.box = item.querySelector("div.qa-ans");
    const tpl = this.box && this.box.querySelector("template");
    if (tpl) this.box.replaceChildren(...tpl.content.cloneNode(true).children);
    this.panes = this.box ? [...this.box.querySelectorAll(":scope > div.ans")] : [];
    this.panes.forEach((p) => { p.hidden = true; });
    const fs = document.createElement("fieldset");
    fs.className = "answers";
    const lg = document.createElement("legend");
    lg.textContent = item.dataset.legend;
    fs.append(lg);
    this.buttons = JSON.parse(item.dataset.answers).map((name) => {
      const b = el("button", "answer", name);
      b.type = "button";
      b.dataset.answer = name;
      b.setAttribute("aria-pressed", "false");
      b.addEventListener("click", () => this.choose(name));
      fs.append(b);
      return b;
    });
    (this.box || document.getElementById(item.dataset.q)).before(fs);
    this.fieldset = fs;
  }

  choose(name) {
    if (!this.buttons.some((b) => b.dataset.answer === name)) return null;
    const changed = this.chosen !== name;
    this.chosen = name;
    for (const b of this.buttons) b.setAttribute("aria-pressed", String(b.dataset.answer === name));
    for (const p of this.panes) p.hidden = p.dataset.answer !== name;
    this.el.dataset.answer = name;
    // 새로 고른 답의 판정은 영수증으로 나온다(결정 271). 같은 답을 다시 누르면 그대로 둔다
    const pane = this.panes.find((p) => !p.hidden);
    if (changed && pane) feed(pane.querySelectorAll("p.verdict, p.away, .proof"));
    return name;
  }
}

// ───────────────────────── 진행 표시와 독해 기록 (PG-07f) ─────────────────────────
//
// 진행 표시(설계 6.3절 끝): 연습(11장의 도판 가운데 data-exercise 가 있는 것)에 합격하면 그 번호를 이 브라우저의 localStorage 에
// 남기고, 차례(index.html)의 연습 목록에서 마친 연습 옆에 표시(span.done. 모양은 양식이 그린다)를 단다. 잠금은 없다. 앞 장의 도판(4-1)은
// 같은 레슨이어도 data-exercise 가 없어 남기지 않는다. 합격은 워커의 채점(lesson.pass)이나, 문항만 있는 연습의 판정표의 pass 다.
//
// 독해 기록(설계 7.6절): 결함을 찾는 연습(문항만 있는 연습 1, 5)에 답을 낼 때마다 한 줄을 localStorage 에 남긴다. 그때 보이던 얼굴(조판,
// 원문), 본 얼굴의 차례, 문항마다 고른 답과 맞았는지와 고를 때 보이던 얼굴, 판정이다. 정답은 빌드의 판정표(proofs.json 의 key)에서 읽는다.
// 서버로 보내지 않는다. 차례 쪽에 그 기록의 수와, 파일(JSON)로 내려받는 단추와 지우는 단추를 붙인다(스크립트가 없으면 아무것도 붙지
// 않는다). 기록이 없으면 제목과 안내만 두고 수와 단추의 줄은 감춘다(PG-23).
//
// 적재 표시(설계 3.6절의 받는 중을 쪽 전체로): 엔진을 받는 동안 면주에 "검사기를 받는 중입니다 (약 6MB, 처음 한 번)"를 띄운다. 독자가
// 아직 도판을 누르지 않았어도(첫 그리기 뒤에 저절로 받기 시작한 때) 무엇을 받는지 보이게 하려는 것이다. 다 받거나 실패하면 지운다(실패의
// 알림은 누른 도판이 띄운다).

// 자체 검사(?selftest=1)는 독자의 기록을 건드리지 않도록 따로 된 열쇠를 쓴다(작업실의 저장과 같은 꼴)
const DONE_KEY = SELFTEST ? "goethe-book:selftest:done" : "goethe-book:done";
const LOG_KEY = SELFTEST ? "goethe-book:selftest:reading-log" : "goethe-book:reading-log";
const LOG_FILE = "goethe-reading-log.json";
const store = {
  get(k, fallback) {
    try { const v = JSON.parse(localStorage.getItem(k)); return v === null || v === undefined ? fallback : v; } catch { return fallback; }
  },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); return true; } catch { return false; } },
  del(k) { try { localStorage.removeItem(k); return true; } catch { return false; } },
};

function doneMap() {
  const d = store.get(DONE_KEY, {});
  return d && typeof d === "object" && !Array.isArray(d) ? d : {};
}

function markDone(fig) {
  const n = fig && fig.dataset.exercise;
  if (!n) return false;
  const d = doneMap();
  if (!d[n]) { d[n] = new Date().toISOString(); store.set(DONE_KEY, d); }
  paintDone();
  return true;
}

function paintDone() {
  const d = doneMap();
  for (const li of document.querySelectorAll("nav.toc li[data-exercise]")) {
    let m = li.querySelector(":scope > span.done");
    const on = Boolean(d[li.dataset.exercise]);
    if (on && !m) {
      m = el("span", "done");
      m.setAttribute("role", "img");
      m.setAttribute("aria-label", "마침");
      li.append(" ", m);
    } else if (!on && m) {
      if (m.previousSibling && m.previousSibling.nodeType === 3) m.previousSibling.remove();
      m.remove();
    }
  }
}

// 도판에서 지금 보이는 얼굴: 연습 1 의 두 얼굴(div.faces)이나 연습 5 의 전환 도판(div.leaf)
function faceBox(fig) { return fig.querySelector("div.leaf") || fig.querySelector("div.faces"); }
function faceOf(fig) { const b = faceBox(fig); return b ? b.dataset.face || null : null; }

function readingLog() {
  const v = store.get(LOG_KEY, []);
  return Array.isArray(v) ? v : [];
}

async function logReading(quiz, answers, verdict) {
  const fig = quiz.el;
  const box = faceBox(fig);
  if (!fig.dataset.exercise || !box) return false;
  let key = {};
  try {
    const p = (await proofs()).lessons.find((x) => x.lesson === quiz.lesson);
    key = (p && p.key) || {};
  } catch (e) { key = {}; }
  const items = quiz.items.map((id) => ({
    item: id, answer: answers[id], correct: id in key ? answers[id] === key[id] : null, face: quiz.faceAt[id] || faceOf(fig),
  }));
  const byFace = {};
  for (const it of items) {
    const f = it.face || "unknown";
    byFace[f] = byFace[f] || { answered: 0, correct: 0 };
    byFace[f].answered += 1;
    if (it.correct) byFace[f].correct += 1;
  }
  const entry = {
    exercise: Number(fig.dataset.exercise), lesson: quiz.lesson, at: new Date().toISOString(),
    face: faceOf(fig), seen: [...(box.seen || [])], verdict, items, byFace,
  };
  const log = readingLog();
  log.push(entry);
  const ok = store.set(LOG_KEY, log);
  paintLog();
  return ok;
}

let logBox = null;
function attachLog() {
  const toc = document.querySelector("nav.book-toc");
  if (!toc || !toc.querySelector("li[data-exercise]")) return;
  logBox = el("section", "readlog");
  logBox.id = "reading-log";
  logBox.setAttribute("aria-labelledby", "reading-log-h");
  const h = el("h2", "", "독해 기록");
  h.id = "reading-log-h";
  h.tabIndex = -1;   // 지운 뒤 초점을 둘 곳(단추의 줄이 감춰지며 초점이 사라지지 않게)
  const p = el("p", "", "연습 1과 5에 답을 낼 때마다, 그때 보던 얼굴(조판이나 원문)과 문항마다 맞게 골랐는지를 이 브라우저에만 적어 둡니다. 어디로도 보내지 않습니다.");
  const bar = el("p", "logbar");
  const count = el("span", "count");
  count.setAttribute("aria-live", "polite");
  const down = el("button", "", "내려받기");
  down.type = "button";
  down.addEventListener("click", () => downloadLog());
  const clear = el("button", "", "지우기");
  clear.type = "button";
  // 되돌릴 수 없으므로 한 번 더 묻는다
  clear.addEventListener("click", () => {
    const n = readingLog().length;
    if (!n || !confirm(`적어 둔 기록 ${n}개를 지웁니다. 지운 기록은 되살릴 수 없습니다.`)) return;
    store.del(LOG_KEY);
    paintLog();
    h.focus();
  });
  bar.append(count, " ", down, " ", clear);
  logBox.append(h, p, bar);
  toc.after(logBox);
  logBox.parts = { bar, count };
  paintLog();
}

function paintLog() {
  if (!logBox) return;
  const n = readingLog().length;
  logBox.parts.count.textContent = `적어 둔 기록 ${n}개`;
  logBox.parts.bar.hidden = n === 0;
}

function logFile() {
  return JSON.stringify({ book: "Goethe 읽는 법", made: new Date().toISOString(), entries: readingLog() }, null, 2) + "\n";
}

function downloadLog() {
  const url = URL.createObjectURL(new Blob([logFile()], { type: "application/json" }));
  const a = document.createElement("a");
  a.href = url;
  a.download = LOG_FILE;
  document.body.append(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

addEventListener("storage", (ev) => {
  if (ev.key === null || ev.key === DONE_KEY) paintDone();
  if (ev.key === null || ev.key === LOG_KEY) paintLog();
});
addEventListener("pageshow", () => { paintDone(); paintLog(); });

// 면주의 "연습 n / 9" (설계 3.2절 면주): 연습이 있는 장에서 쪽 번호의 자리에 지금 읽는 연습의 번호를 보인다. 11장은 창 수십 개 길이라 자리를
// 잃기 쉽다. 누르면 그 쪽의 연습 차례로 간다. 첫 연습의 머리에 닿기 전에는 없다
function attachExerciseNo() {
  const heads = [...document.querySelectorAll("p.ex[id]")];
  const toc = document.querySelector("nav.ex-toc[id]");
  const r = document.querySelector(".runhead .r");
  if (!heads.length || !toc || !r) return;
  const a = el("a", "exno");
  a.href = "#" + toc.id;
  const dot = document.createTextNode(" · ");
  let shown = 0;
  let due = false;
  const paint = () => {
    due = false;
    const line = 120;   // 면주(47px)와 머리의 위 여백 아래. 고리로 온 연습의 머리는 이 위에 놓인다
    let n = 0;
    while (n < heads.length && heads[n].getBoundingClientRect().top <= line) n++;
    if (n === shown) return;
    shown = n;
    if (!n) { a.remove(); dot.remove(); return; }
    a.textContent = `연습 ${n} / ${heads.length}`;
    if (!a.isConnected) r.prepend(a, dot);
  };
  const ask = () => { if (!due) { due = true; requestAnimationFrame(paint); } };
  addEventListener("scroll", ask, { passive: true });
  addEventListener("resize", ask);
  paint();
}

// 이름 풀이(설계 3.4절의 2): 이름을 누르면 행 아래에 정의가 펴진다(양식의 :target. 스크립트 없이도 된다). 펴진 이름을 다시 누르거나 Esc 를
// 누르면 접는다. 펼 때도 접을 때도 창은 그대로 둔다(누른 이름이 누른 자리에 있어야 다시 누를 수 있다). 접을 때는 과녁을 그 고리가 든 행으로 옮긴다
function closeGloss() {
  const g = document.querySelector(".gloss:target");
  if (!g) return false;
  const back = document.querySelector(`a[href="#${CSS.escape(g.id)}"]`);
  const row = (back && back.closest("[id]:not(.gloss)")) || document.querySelector("article[id]");
  const x = window.scrollX, y = window.scrollY;
  location.replace("#" + row.id);
  window.scrollTo(x, y);
  if (back) back.focus({ preventScroll: true });
  return true;
}
document.addEventListener("click", (ev) => {
  const a = ev.target.closest && ev.target.closest("a[href^='#']");
  if (!a || ev.defaultPrevented || ev.metaKey || ev.ctrlKey || ev.shiftKey) return;
  const g = document.querySelector(".gloss:target");
  if (g && a.getAttribute("href") === "#" + g.id) { ev.preventDefault(); closeGloss(); return; }
  if (!a.matches(".nm")) return;
  ev.preventDefault();
  const x = window.scrollX, y = window.scrollY;
  location.hash = a.getAttribute("href");
  window.scrollTo(x, y);
  const to = document.querySelector(".gloss:target");
  if (to && to.getBoundingClientRect().bottom > innerHeight) to.scrollIntoView({ block: "nearest", behavior: "instant" });
});
// 글을 쓰는 칸의 Esc 는 그 칸의 것이다: 멀리 펴 둔 풀이를 접으며 초점을 빼앗지 않는다. 읽기 설정을 닫은 Esc 도 그 판의 것이다(reading.js 가
// 막아 둔다)
document.addEventListener("keydown", (ev) => {
  if (ev.key === "Escape" && !ev.defaultPrevented && !ev.isComposing && !ev.target.closest("textarea, input, select")) closeGloss();
});

let loadNote = null;
function paintLoad(engine) {
  const head = document.querySelector(".runhead .wrap");
  if (!head) return;
  const on = engine.state === "loading" && !engine.warm;
  if (on && !loadNote) {
    loadNote = el("p", "loadnote", "검사기를 받는 중입니다 (약 6MB, 처음 한 번)");
    loadNote.setAttribute("role", "status");
    head.append(loadNote);
  } else if (!on && loadNote) {
    loadNote.remove();
    loadNote = null;
  }
}

// ───────────────────────── 쪽 ─────────────────────────

function eager() {
  if (MANUAL) return false;
  if (session.get(LOADING_MARK)) return false;   // 지난번에 받다가 탭이 죽었다
  const narrow = !matchMedia("(min-width: 640px)").matches;
  const touch = matchMedia("(pointer: coarse)").matches;
  const save = Boolean(navigator.connection && navigator.connection.saveData);
  return !(narrow || touch || save);
}

// 첫 그리기 뒤: load 뒤의 다음 프레임이 그려진 다음이다. 글꼴과 본문이 먼저고 엔진은 그다음이다(설계 4절).
function afterFirstPaint() {
  const loaded = document.readyState === "complete" ? Promise.resolve() : new Promise((r) => addEventListener("load", r, { once: true }));
  return loaded.then(() => new Promise((r) => requestAnimationFrame(() => setTimeout(r, 0))));
}

const engine = new Engine();
engine.on(() => paintLoad(engine));
// 받는 중에 쪽을 떠나면(링크, 닫기) 받기 전의 표시를 지운다. 표시는 탭이 죽은 경우만 남겨야 한다(설계 3.7절).
// 탭이 죽으면 pagehide 가 오지 않는다.
addEventListener("pagehide", () => { if (engine.state === "loading") session.del(LOADING_MARK); });
const plates = [...document.querySelectorAll("figure.plate[data-plate][data-slots]")].map((el) => new Plate(el, engine));
const versions = [...document.querySelectorAll("figure.plate.sheet > div.leaf")].map((leaf) => new Versions(leaf));
const quizzes = [...document.querySelectorAll("figure.lesson[data-quiz]")].map((el) => new Quiz(el));
// 도판 아래의 문항 도판(id 가 도판의 id 에 "-q". 연습 7, 9)을 그 도판에 잇는다
for (const q of quizzes) {
  const p = plates.find((x) => x.fid + "-q" === q.el.id);
  if (!p) continue;
  p.quiz = q;
  q.plate = p;
  // 도판의 힌트가 "이제 문항이 남았습니다"라고 할 때 문항은 긴 교정지 아래에 있다. 힌트 바로 밑에 가는 고리를 둔다(PG-22)
  const go = el("p", "toquiz"), a = el("a", "", "이 연습의 문항으로");
  a.href = "#" + q.el.id;
  go.append(a);
  p.hints.after(go);
}
// 전환 도판의 두 얼굴은 Versions 가 두 판에 같이 건다
const faces = [...document.querySelectorAll("div.faces")].filter((box) => !box.closest(".leaf")).map((box) => ({ box, set: attachFaces(box) }));
const columns = [...document.querySelectorAll("figure.plate[data-column]")].map((el) => new Column(el, engine));
const dialogues = [...document.querySelectorAll("figure.plate[data-qa] div.qa-item")].map((el) => new Dialogue(el));
paintDone();
attachLog();
attachExerciseNo();

if (plates.length && eager() && "IntersectionObserver" in window) {
  const io = new IntersectionObserver((entries) => {
    if (!entries.some((e) => e.isIntersecting)) return;
    io.disconnect();
    afterFirstPaint().then(() => { if (engine.state === "idle") engine.start(); });
  });
  plates.forEach((p) => io.observe(p.el));
}

if (SELFTEST) {
  const byId = (id) => plates.find((p) => p.id === id);
  window.book = {
    plates: plates.map((p) => p.id),
    ready: () => engine.start(),
    engineState: () => engine.state,
    timings: () => ({ ...engine.timings }),
    marks: (id) => byId(id).marks,
    state: (id) => { const p = byId(id); return { state: p.state, chosen: JSON.parse(JSON.stringify(p.chosen)), note: p.note, last: p.last, seq: p.seq }; },
    // 단추를 실제로 누른다. 도판이 자리를 잡으면(교정, 인쇄, 되돌림) 풀리는 약속을 돌려준다
    press: (id, sid) => {
      const p = byId(id);
      const b = p.el.querySelector(`button.slot[data-slot="${CSS.escape(sid)}"]`);
      if (!b) return Promise.reject(new Error(`자리 단추가 없습니다: ${sid}`));
      b.click();
      return p.op;
    },
    settled: (id) => byId(id).op || Promise.resolve(),
    // 자리의 값을 한꺼번에 고른다(주지 않은 자리는 원문 그대로). 마지막 자리로 묻는다. 자체 검사가 data-states 의 도판을 견준다
    choose: (id, values) => {
      const p = byId(id);
      for (const m of p.marks) p.chosen[m.id] = values[m.id] || defaultValue(m);
      p.resetControls();
      const last = p.marks[p.marks.length - 1];
      return p.set(last.id, p.chosen[last.id]);
    },
    // 연습의 도판에서 지금 보이는 힌트(합격이면 "pass")
    hint: (id) => byId(id).el.dataset.hint || null,
    // 문항만 있는 연습: 답을 고르고 [답 내기]를 누른다. 판정(합격이면 "pass", 힌트의 id)을 돌려준다
    quizzes: quizzes.map((q) => q.el.id),
    // 답을 고르는 것(pick)과 [답 내기](submit)를 나눠서도 쓴다. 고를 때마다 실제 change 사건을 내므로 문항마다 고를 때의 얼굴이
    // 독해 기록에 남는다(PG-07f)
    pick: (figId, answers) => {
      const q = quizzes.find((x) => x.el.id === figId);
      for (const [item, v] of Object.entries(answers)) {
        let input;
        if (q.mode === "choose") {
          input = q.form.querySelector(`div.qi[data-item="${CSS.escape(item)}"] input[value="${CSS.escape(v)}"]`);
          input.checked = true;
        } else {
          input = q.form.querySelector(`input[data-item="${CSS.escape(item)}"]`);
          input.checked = v === q.marks.dataset.on;
        }
        input.dispatchEvent(new Event("change", { bubbles: true }));
      }
      q.sync();
    },
    submit: (figId) => { const q = quizzes.find((x) => x.el.id === figId); q.btn.click(); return q.op; },
    answer: async (figId, answers) => {
      window.book.pick(figId, answers);
      return window.book.submit(figId);
    },
    // 전환 도판: 판(0, 1)과 얼굴(typeset, source)을 실제 단추로 고른다. 지금의 판, 얼굴, 답을 냈는지, 세로줄의 수를 돌려준다
    leaf: (figId, pick) => {
      const v = versions.find((x) => x.fig.id === figId);
      if (pick && pick.version !== undefined) v.vb[pick.version].click();
      if (pick && pick.face) v.fb[pick.face].click();
      return { version: v.v, face: v.f, answered: v.fig.dataset.answered === "1",
        chg: v.vers.map((x) => [...x.box.querySelectorAll(".chg")].map((n) => Number(n.dataset.line))) };
    },
    // 감사 열: 열 k 를 누른다(실제 단추). 지금 열과 상태를 돌려준다
    columns: columns.map((c) => c.id),
    stage: (id, k) => {
      const c = columns.find((x) => x.id === id);
      if (k === undefined) return { stage: c.stage, state: c.state, note: c.note };
      c.buttons[k].click();
      return c.op;
    },
    // 문답 도판: 문항(data-item)의 답을 실제 단추로 누른다. 지금 고른 답과 보이는 답의 HTML 을 돌려준다
    dialogues: dialogues.map((d) => d.id),
    qa: (item, name) => {
      const d = dialogues.find((x) => x.id === item);
      if (name !== undefined) d.buttons.find((b) => b.dataset.answer === name).click();
      const shown = d.panes.filter((p) => !p.hidden);
      return { chosen: d.chosen, shown: shown.map((p) => p.dataset.answer), pressed: d.buttons.filter((b) => b.getAttribute("aria-pressed") === "true").map((b) => b.dataset.answer) };
    },
    quizHint: (figId) => quizzes.find((x) => x.el.id === figId).el.dataset.hint || null,
    // 진행 표시와 독해 기록(PG-07f): 저장된 값과 내려받을 파일의 글
    done: () => doneMap(),
    log: () => readingLog(),
    logFile: () => logFile(),
    loadNote: () => (loadNote ? loadNote.textContent : null),
    face: (figId, face) => { const f = faces.find((x) => x.box.closest("figure").id === figId); if (face) f.set(face); return f.box.dataset.face; },
    // 쪽을 건드리지 않고 워커에 견본 하나를 묻는다. 자체 검사가 빌드의 견본과 견준다
    job: (id, slotsReq, expect, quiz) => engine.submit("selftest:" + id, id, { slots: slotsReq, expect: expect || null, quiz: quiz || null }, () => {}),
    // 끊겼을 때(CUT_NOTE)와 받지 못했을 때(FAILED_NOTE)의 알림. 자체 검사가 쪽의 알림과 견준다
    cutNote: (kept) => cutNote(kept),
    failedNote: (what, kept) => failedNote(what, kept),
    // 감시 장치의 한도(ms)를 바꾼다. null 이면 JOB_LIMIT_MS 로 되돌린다. 끊겼을 때를 짧게 보려는 것이다
    limit: (ms) => { jobLimitMs = ms || JOB_LIMIT_MS; },
    stop: (id) => engine.stop(id),
    // 자체 검사가 쪽에 넣은 자리의 견본(selftest.json 의 specimens)을 살린다. plate 는 그 도판의 정의다(PG-07a)
    adopt: (figId, plate) => {
      engine.extra.set(plate.id, plate);
      const p = new Plate(document.getElementById(figId), engine);
      plates.push(p);
      window.book.plates.push(p.id);
      return p.id;
    },
  };
}
