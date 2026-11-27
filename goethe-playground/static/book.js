// 책의 살아 있는 도판 (설계 3.5절, 3.6절, 4절. 10절 3단계, PG-05c).
//
// 빌드가 찍은 도판은 인쇄 상태다. 스크립트가 꺼져 있으면 거기서 끝난다. 이 스크립트는 figure.plate[data-plate] 의
// 행 번호에 지우기 자리(단추)를 붙이고, 독자가 누르면 즉시 삭제선을 긋고 워커에 {plate, slots} 를 보낸다. 자리를
// 원문에 적용하는 일, check, 조판, 채점은 모두 워커의 파이썬(press/slots.py 의 plate_request)이 한다. 이 스크립트는
// 결과를 해석하지 않는다. 워커가 지어 준 HTML 조각(표, 판정 줄, 이 도판 밖, 교정지)을 제자리에 갈아 끼우고, 지운 행을
// 인쇄 상태의 행으로 삭제선과 함께 그 자리에 다시 놓을 뿐이다(즉시 표시).
//
// 도판의 네 상태(설계 3.6절): 인쇄(print) → 받는 중(loading) → 검사 중(checking) → 교정(proofed).
//   받는 중과 검사 중: 교정지에 aria-busy 와 "아래는 고치기 전의 결과입니다" 띠, 글자는 보조색. 방주에 알림, 3초 뒤 [그만두기].
//   받는 중에 그만두거나 엔진이 뜨지 않으면 자리의 조작을 되돌린 뒤에 "이 기기에서는 예제를 고쳐 볼 수 없습니다.
//   인쇄된 결과는 정확합니다"를 띄운다. 모든 자리를 되살리면 워커에 묻지 않고 인쇄 상태로 돌아간다(그 판이 인쇄 상태다).
//
// 엔진(설계 4절): 쪽마다 모듈 워커 하나(static/worker.js, 작업실과 같은 파일). 첫 살아 있는 도판이 화면에 들어오고
// 쪽의 첫 그리기가 끝난 뒤에 받기 시작한다(글꼴과 본문이 먼저다). 640px 미만, 터치 기기, 데이터 절약 설정에서는 독자가
// 처음 누를 때 받는다. 받기 전에 sessionStorage 에 표시를 남기고 성공하면 지운다. 표시가 남아 있으면(탭이 죽어 다시
// 열림) 저절로 받지 않는다(설계 3.7절). 받는 동안은 3초 뒤 [그만두기], 90초에 끊는다. 작업의 시계는 워커가 작업을
// 시작했다고 알린 때부터 탭이 보이는 동안만 세고, 3초 뒤 [그만두기], 30초에 워커를 끝내고 다시 만든다. 도판마다
// 가장 최근 작업 하나만 남긴다.
//
// 읽기 설정(설계 3.2절 "읽기 설정". 10절 4단계 PG-06d): 지면(기기를 따름, 밝은 지면, 어두운 지면), 맞춤(왼쪽 맞춤,
// 양끝맞춤), 문단(들여쓰기, 문단 띄우기). 면주의 "차례 · 판" 사이에 <details> 하나를 붙인다(표지는 세모가 아닌 낱말).
// 고른 것은 html 의 data-theme, data-justify, data-spacing 이 되고 양식(static/book.css)이 그것을 읽는다. 이 브라우저의
// localStorage 에 남겨 책의 모든 쪽이 같이 쓴다. 스크립트가 없으면 이 <details> 가 쪽에 없고(죽은 단추가 남지 않는다),
// 지면은 기기의 설정을 따르고 맞춤과 문단은 기본값이다. 이 부분은 살아 있는 도판이 없는 쪽에서도 돈다. 모듈은 쪽을 읽은
// 뒤에 돌므로, 첫 그림 전에 고른 값을 html 에 다는 일은 쪽 머리의 짧은 스크립트(press/build.py 의 READING_BOOT)가 한다.
//
// 자체 검사(static/selftest.js)를 위한 인자는 ?selftest=1 과 함께일 때만 듣는다.
//   manual=1  저절로 받지 않고 첫 누름에서 받는다(받는 중의 띠를 확실히 보려고)
//   block=1   엔진을 막은 상태: Pyodide 를 같은 출처의 없는 주소에서 받게 해 받기가 실패한다

const params = new URLSearchParams(location.search);
const SELFTEST = params.has("selftest");
const MANUAL = SELFTEST && params.has("manual");
const BLOCK = SELFTEST && params.has("block");
const LOADING_MARK = "goethe-book:engine-loading";
const ENGINE_BASE = new URL("../engine/", import.meta.url);
const SLOW_MS = 3000;
const LOAD_LIMIT_MS = 90000;
const JOB_LIMIT_MS = 30000;
const FAILED_NOTE = "이 기기에서는 예제를 고쳐 볼 수 없습니다. 인쇄된 결과는 정확합니다.";

const session = {
  get(k) { try { return sessionStorage.getItem(k); } catch { return null; } },
  set(k, v) { try { sessionStorage.setItem(k, v); } catch { /* 저장이 막혀도 돈다 */ } },
  del(k) { try { sessionStorage.removeItem(k); } catch { /* 무시 */ } },
};

async function getJSON(url) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(`${url} 을(를) 받지 못했습니다 (HTTP ${r.status})`);
  return r.json();
}

function fragment(html) {
  const t = document.createElement("template");
  t.innerHTML = html;
  return t.content;
}

// ───────────────────────── 읽기 설정 ─────────────────────────

const READING_KEY = "goethe-book:reading";
const READING = [
  { key: "theme", legend: "지면", options: [["auto", "기기를 따름"], ["light", "밝은 지면"], ["dark", "어두운 지면"]] },
  { key: "justify", legend: "맞춤", options: [["off", "왼쪽 맞춤"], ["on", "양끝맞춤"]] },
  { key: "spacing", legend: "문단", options: [["off", "들여쓰기"], ["on", "문단 띄우기"]] },
];

const reading = {
  get() {
    let v = {};
    try { v = JSON.parse(localStorage.getItem(READING_KEY) || "{}") || {}; } catch { v = {}; }
    const out = {};
    for (const s of READING) out[s.key] = s.options.some(([o]) => o === v[s.key]) ? v[s.key] : s.options[0][0];
    return out;
  },
  // 저장이 막혀도 이 쪽에는 든다. 고른 것은 아래 readingNow 가 들고 있으므로 다른 설정이 기본값으로 돌아가지 않는다
  set(v) { try { localStorage.setItem(READING_KEY, JSON.stringify(v)); } catch { /* 이 쪽에만 든다 */ } },
  // 기본값(각 목록의 첫 값)은 속성을 지운다. 양식은 속성이 없을 때 기본값이다
  apply(v) {
    const root = document.documentElement;
    for (const s of READING) {
      if (v[s.key] === s.options[0][0]) delete root.dataset[s.key];
      else root.dataset[s.key] = v[s.key];
    }
  },
};
// 지금 고른 것. 저장소가 막혀 있으면 reading.get() 은 늘 기본값이므로, 고칠 때는 이것에 덧붙인다
let readingNow = reading.get();
reading.apply(readingNow);

function attachReading() {
  const r = document.querySelector(".runhead .r");
  if (!r || r.querySelector("details.reading")) return;
  const now = readingNow;
  const d = document.createElement("details");
  d.className = "reading";
  const sum = document.createElement("summary");
  sum.textContent = "읽기 설정";
  const panel = document.createElement("div");
  panel.className = "panel";
  for (const s of READING) {
    const fs = document.createElement("fieldset");
    const lg = document.createElement("legend");
    lg.textContent = s.legend;
    fs.append(lg);
    for (const [val, text] of s.options) {
      const lab = document.createElement("label");
      const inp = document.createElement("input");
      inp.type = "radio";
      inp.name = "reading-" + s.key;
      inp.value = val;
      inp.checked = now[s.key] === val;
      inp.autocomplete = "off";   // 뒤로 가기에서 브라우저가 떠날 때의 선택을 되살려 지금의 지면과 어긋나지 않게 한다
      inp.addEventListener("change", () => {
        readingNow = { ...readingNow, [s.key]: val };
        reading.set(readingNow);
        reading.apply(readingNow);
      });
      lab.append(inp, " " + text);
      fs.append(lab);
    }
    panel.append(fs);
  }
  d.append(sum, panel);
  // "차례 · 판" 의 판 앞에 둔다: 차례 · 읽기 설정 · 판 (설계 3.1절 와이어프레임)
  const ban = r.querySelector('a[href="#colophon"]');
  if (ban) r.insertBefore(d, ban), r.insertBefore(document.createTextNode(" · "), ban);
  else r.append(" · ", d);
  // 펼친 판은 Esc 와 바깥 누름으로 닫는다. 닫을 때 Esc 면 표지로 초점을 돌린다
  // 마우스로 연 판에서 초점이 판 밖(본문)에 있어도 Esc 가 닫도록 문서에서 듣는다(Safari 와 macOS 의 Firefox 는 누른 표지에 초점을 주지 않는다)
  document.addEventListener("keydown", (ev) => {
    if (ev.key !== "Escape" || !d.open) return;
    const inside = d.contains(document.activeElement);
    d.open = false;
    if (inside) sum.focus();
  });
  document.addEventListener("click", (ev) => { if (d.open && !d.contains(ev.target)) d.open = false; });
  // 초점이 판 밖으로 나가면(Tab) 닫는다. 펼친 판이 초점을 받은 본문을 덮지 않게 한다
  d.addEventListener("focusout", (ev) => { if (d.open && ev.relatedTarget && !d.contains(ev.relatedTarget)) d.open = false; });
}
attachReading();
function syncReading() {
  reading.apply(readingNow);
  document.querySelectorAll("details.reading input").forEach((i) => { i.checked = readingNow[i.name.slice("reading-".length)] === i.value; });
}
// 다른 탭에서 고친 설정(저장소를 통째로 비운 것 포함)을 이 탭에도 들인다
addEventListener("storage", (ev) => {
  if (ev.key !== null && ev.key !== READING_KEY) return;
  readingNow = reading.get();
  syncReading();
});
// 뒤로 가기로 돌아온 쪽(bfcache 에서 되살아난 쪽 포함): 다른 쪽에서 고친 것을 들이고 단추를 지금의 값에 맞춘다.
// 저장소가 막혀 있으면 이 쪽이 들고 있던 값 그대로다
addEventListener("pageshow", () => {
  try { if (localStorage.getItem(READING_KEY) !== null) readingNow = reading.get(); } catch { /* 이 쪽의 값 그대로 */ }
  syncReading();
});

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
    this.stopClock(cur);
    this.current = null;
    this.next();
    this.changed();
    cur.resolve(msg.ok ? { result: msg.result, startedAt: cur.startedAt } : { error: msg.error });
  }

  // 탭이 보이는 동안의 시간만 센다(작업실과 같은 셈). 한 번에 1초를 넘게 더하지 않는다.
  startClock(cur) {
    cur.visibleMs = 0;
    let last = performance.now();
    let wasVisible = document.visibilityState === "visible";
    cur.onVis = () => {
      const now = performance.now();
      if (document.visibilityState === "visible") { last = now; wasVisible = true; }
      else { if (wasVisible) cur.visibleMs += Math.min(now - last, 1000); last = now; wasVisible = false; }
    };
    document.addEventListener("visibilitychange", cur.onVis);
    cur.clock = setInterval(() => {
      const now = performance.now();
      const visible = document.visibilityState === "visible";
      if (visible && wasVisible) cur.visibleMs += Math.min(now - last, 1000);
      last = now;
      wasVisible = visible;
      if (!cur.slow && cur.visibleMs > SLOW_MS) { cur.slow = true; this.changed(); }
      if (cur.visibleMs > JOB_LIMIT_MS) this.cut("timeout");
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
    cur.resolve({ cut: reason, detail });
  }

  // [그만두기]: 처음 받는 중이면 받기를 그만두고, 검사 중이면 그 도판의 작업을 끊는다. 끊긴 뒤 워커를 다시 띄우는
  // 중(warm 이고 loading)이면 엔진은 그대로 띄우고 그 도판의 기다리는 작업만 뺀다(이 기기가 못 하는 것이 아니다).
  stop(key) {
    if (this.state === "loading" && !this.warm) { this.fail("받기를 그만두었습니다"); return; }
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
    const plate = this.data.plates.get(entry.plateId);
    this.worker.postMessage({ id: entry.id, cmd: "plate", plate, slots: entry.request.slots, expect: entry.request.expect || null });
  }
}

// ───────────────────────── 도판 ─────────────────────────

class Plate {
  constructor(el, engine) {
    this.el = el;
    this.engine = engine;
    this.id = el.dataset.plate;
    this.fid = el.id;
    this.marks = JSON.parse(el.dataset.slots);
    this.chosen = Object.fromEntries(this.marks.map((m) => [m.id, false]));
    this.state = "print";
    this.seq = 0;
    this.note = "";
    this.last = null;
    this.disabled = false;
    // 인쇄 상태를 그대로 남긴다. 되살릴 때와, 지운 행을 그 자리에 다시 놓을 때 쓴다
    this.printed = {
      table: el.querySelector("table.lc").cloneNode(true),
      verdict: el.querySelector("p.verdict").innerHTML,
      outside: el.querySelector("p.away") ? el.querySelector("p.away").outerHTML : "",
      proof: el.querySelector("pre.out").cloneNode(true),
    };
    this.order = [...this.printed.table.querySelectorAll("tr[data-row]")].map((tr) => tr.dataset.row);
    this.build();
    this.decorate();
    this.paint();
    engine.on(() => this.paint());
  }

  // 방주의 안내와 알림 자리. 스크립트가 붙이므로 스크립트가 꺼진 화면에는 없다(설계 3.2절 "살아 있는 자리").
  build() {
    const rows = this.marks.map((m) => Number(m.row)).sort((a, b) => a - b);
    const side = document.createElement("div");
    side.className = "side";
    const hint = document.createElement("p");
    hint.className = "slotnote";
    hint.textContent = `▸ ${rows.map((r) => r + "행").join("과 ")}의 번호를 눌러 그 행을 지워 볼 수 있습니다.`;
    this.hint = hint;
    this.status = document.createElement("p");
    this.status.className = "engnote";
    this.status.setAttribute("aria-live", "polite");
    this.statusText = document.createElement("span");
    this.stopBtn = document.createElement("button");
    this.stopBtn.type = "button";
    this.stopBtn.className = "stop";
    this.stopBtn.textContent = "그만두기";
    this.stopBtn.hidden = true;
    this.stopBtn.addEventListener("click", () => this.engine.stop(this.id));
    this.status.append(this.statusText, " ", this.stopBtn);
    side.append(hint, this.status);
    this.el.querySelector("figcaption").after(side);
    this.band = document.createElement("p");
    this.band.className = "band";
    this.band.textContent = "아래는 고치기 전의 결과입니다";
    this.el.addEventListener("click", (ev) => {
      const b = ev.target.closest("button.slot");
      if (b && this.el.contains(b)) this.toggle(b.dataset.slot);
    });
  }

  label(m, deleted) { return `${m.row}행 ${deleted ? "되살리기" : "지우기"}`; }

  // 표의 행 번호에 지우기 단추를 붙인다. 표를 갈아 끼울 때마다 다시 붙인다.
  decorate() {
    for (const m of this.marks) {
      const tr = this.el.querySelector(`table.lc tr#${CSS.escape(this.fid + "-r" + m.row)}`);
      if (!tr) continue;
      const th = tr.querySelector("th.no");
      if (th.querySelector("button.slot")) continue;
      const deleted = this.chosen[m.id];
      const b = document.createElement("button");
      b.type = "button";
      b.className = "slot";
      b.dataset.slot = m.id;
      b.textContent = m.row;
      b.setAttribute("aria-pressed", String(deleted));
      b.setAttribute("aria-label", this.label(m, deleted));
      b.title = this.label(m, deleted);
      b.disabled = this.disabled;
      th.textContent = "";
      th.append(b);
      tr.classList.toggle("struck", deleted);
    }
  }

  anyChosen() { return Object.values(this.chosen).some(Boolean); }
  request() { return { slots: Object.fromEntries(Object.entries(this.chosen).map(([k, v]) => [k, { deleted: v }])) }; }

  // 독자가 행 번호를 눌렀다. 즉시 삭제선(또는 되살림)을 보이고 워커에 묻는다.
  toggle(sid) {
    const m = this.marks.find((x) => x.id === sid);
    if (!m) return this.op || Promise.resolve();
    this.chosen[sid] = !this.chosen[sid];
    this.note = "";
    this.clickedAt = performance.now();
    const tr = this.el.querySelector(`table.lc tr#${CSS.escape(this.fid + "-r" + m.row)}`);
    if (tr) {
      tr.classList.toggle("struck", this.chosen[sid]);
      const b = tr.querySelector("button.slot");
      b.setAttribute("aria-pressed", String(this.chosen[sid]));
      b.setAttribute("aria-label", this.label(m, this.chosen[sid]));
      b.title = this.label(m, this.chosen[sid]);
    }
    const mine = ++this.seq;
    if (!this.anyChosen()) {
      // 모든 자리를 되살렸다: 그 판이 곧 인쇄 상태다. 워커에 묻지 않는다
      this.engine.drop(this.id);
      this.restore();
      this.state = "print";
      this.paint();
      this.op = Promise.resolve({ printed: true });
      return this.op;
    }
    this.state = this.engine.state === "ready" ? "checking" : "loading";
    this.paint();
    this.op = this.engine.submit(this.id, this.id, this.request(), () => {
      if (mine === this.seq) { this.state = "checking"; this.paint(); }
    }).then((r) => this.settle(mine, r));
    return this.op;
  }

  settle(mine, r) {
    if (mine !== this.seq || r.superseded) return r;   // 더 새 조작이 있다. 그 결과를 기다린다
    if (r.result) {
      this.apply(r.result);
      this.state = "proofed";
      this.last = { clickToProofMs: performance.now() - this.clickedAt, workerMs: r.result.ms, grade: r.result.grade };
    } else {
      // 받지 못함, 그만둠, 끊김, 워커의 오류: 자리의 조작을 모두 되돌린 뒤에 알린다(설계 3.6절)
      for (const k of Object.keys(this.chosen)) this.chosen[k] = false;
      // 엔진이 뜨지 않았으면 이 기기에서는 고쳐 볼 수 없다고 알리므로 자리도 닫는다(쪽을 다시 열면 다시 해 본다)
      if (r.failed) { this.disabled = true; this.hint.hidden = true; }
      this.restore();
      this.state = "print";
      this.note = r.failed ? FAILED_NOTE
        : r.cut === "timeout" ? "검사가 30초를 넘어 끊었습니다. 인쇄된 결과로 되돌렸습니다."
        : r.cut === "stopped" ? "검사를 그만두었습니다. 인쇄된 결과로 되돌렸습니다."
        : r.cut ? `검사기가 멈췄습니다. 인쇄된 결과로 되돌렸습니다.`
        : `검사기가 결과를 내지 못했습니다. 인쇄된 결과로 되돌렸습니다.`;
      this.last = { error: r };
    }
    this.paint();
    return r;
  }

  // 인쇄 상태로 되돌린다.
  restore() {
    this.swapTable(this.printed.table.cloneNode(true));
    this.el.querySelector("p.verdict").innerHTML = this.printed.verdict;
    this.setOutside(this.printed.outside);
    this.el.querySelector("pre.out").replaceWith(this.printed.proof.cloneNode(true));
    this.el.classList.remove("touched");
    this.setDiffView(false);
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
      if (b && !b.disabled) b.focus({ preventScroll: true });
    }
  }

  setOutside(html) {
    const old = this.el.querySelector("p.away");
    const neu = html ? fragment(html).firstElementChild : null;
    if (old && neu) old.replaceWith(neu);
    else if (old) old.remove();
    else if (neu) this.el.querySelector("p.verdict").after(neu);
  }

  // 워커가 지은 조각을 갈아 끼운다. 지운 행은 인쇄 상태의 행을 삭제선과 함께 원문의 자리에 다시 놓는다.
  apply(res) {
    const html = res.html;
    if (html.table) {
      const table = fragment(html.table).firstElementChild;
      for (const row of res.struck) this.placeStruck(table, row);
      this.swapTable(table);
    }
    this.el.querySelector("p.verdict").innerHTML = fragment(html.verdict).firstElementChild.innerHTML;
    this.setOutside(html.outside);
    this.el.querySelector("pre.out").replaceWith(fragment(html.proof).firstElementChild);
    this.el.classList.add("touched");
    this.setDiffView(this.diffOnly);
  }

  placeStruck(table, row) {
    const src = this.printed.table.querySelector(`tr[data-row="${CSS.escape(row)}"]`);
    if (!src) return;
    const state = src.closest("tbody").dataset.in;
    const tr = src.cloneNode(true);
    tr.classList.add("struck");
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
    proof.classList.toggle("only-changed", this.diffOnly && this.el.classList.contains("touched"));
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
    a.setAttribute("aria-pressed", String(this.diffOnly));
    b.setAttribute("aria-pressed", String(!this.diffOnly));
  }

  // 상태를 화면에 옮긴다: 교정지의 띠와 aria-busy, 방주의 알림과 [그만두기].
  paint() {
    if (this.state === "loading" && this.engine.state === "ready") this.state = "checking";
    this.el.dataset.state = this.state;
    const busy = this.state === "loading" || this.state === "checking";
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
    const cur = this.engine.current;
    const mineRunning = cur && cur.key === this.id;
    let text = this.note;
    let stop = false;
    if (this.state === "loading") {
      text = this.engine.warm ? "조판기를 다시 띄우는 중입니다" : "조판기를 받는 중입니다 (약 6MB, 처음 한 번)";
      stop = this.engine.loadSlow;
    } else if (this.state === "checking") {
      text = mineRunning && cur.slow ? "아직 탐색하고 있습니다" : "검사하고 있습니다";
      stop = Boolean(mineRunning && cur.slow);
    }
    this.statusText.textContent = text;
    this.stopBtn.hidden = !stop;
    this.status.hidden = !text;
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
// 받는 중에 쪽을 떠나면(링크, 닫기) 받기 전의 표시를 지운다. 표시는 탭이 죽은 경우만 남겨야 한다(설계 3.7절).
// 탭이 죽으면 pagehide 가 오지 않는다.
addEventListener("pagehide", () => { if (engine.state === "loading") session.del(LOADING_MARK); });
const plates = [...document.querySelectorAll("figure.plate[data-plate][data-slots]")].map((el) => new Plate(el, engine));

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
    state: (id) => { const p = byId(id); return { state: p.state, chosen: { ...p.chosen }, note: p.note, last: p.last }; },
    // 단추를 실제로 누른다. 도판이 자리를 잡으면(교정, 인쇄, 되돌림) 풀리는 약속을 돌려준다
    press: (id, sid) => {
      const p = byId(id);
      const b = p.el.querySelector(`button.slot[data-slot="${CSS.escape(sid)}"]`);
      if (!b) return Promise.reject(new Error(`자리 단추가 없습니다: ${sid}`));
      b.click();
      return p.op;
    },
    settled: (id) => byId(id).op || Promise.resolve(),
    // 쪽을 건드리지 않고 워커에 견본 하나를 묻는다. 자체 검사가 빌드의 견본과 견준다
    job: (id, slotsReq, expect) => engine.submit("selftest:" + id, id, { slots: slotsReq, expect: expect || null }, () => {}),
    stop: (id) => engine.stop(id),
  };
}
