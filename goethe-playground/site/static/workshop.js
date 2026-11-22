// 작업실 0 (설계 3.1절 (다), 4절, 7절, 10절 1단계).
//
// 이 스크립트는 검사 결과를 해석하지 않는다. 검사기의 출력 글을 교정지에 그대로 싣고, 판정 줄은
// 그 글의 라벨 낱말을 세어 만든다(설계 3.4절, 1단계 방식). 원문을 읽는 규칙도 없다. 파일을 가려
// 넣을 때 첫 줄의 첫 낱말(vocabulary, feature)과 확장자만 본다(설계 3.1절).
//
// 엔진: 쪽마다 모듈 워커 하나(static/worker.js). 대기열은 가장 최근 작업 하나만 남긴다. 탐색의
// 시계는 워커가 작업 시작을 알린 때부터, 탭이 보이는 동안만 센다. 3초가 넘으면 [그만두기]를
// 보이고, check 와 diff 는 30초, questions 는 예상의 2배(30~120초)에 워커를 끝내고 다시 만든다.
// 엔진을 받는 동안은 3초 뒤 [그만두기], 90초에 끊는다(설계 4절 "취소와 상한").

const $ = (id) => document.getElementById(id);
const params = new URLSearchParams(location.search);
const SELFTEST = params.has("selftest");
const STORE_KEY = "goethe-workshop:v1";
const LOADING_MARK = "goethe-workshop:engine-loading";
const LABELS = ["오류", "충돌", "발견", "약화", "미달"];
const LABEL_LINE = /^( *)(오류|충돌|발견|약화|미달)(  )/;
const IS_MAC = /Mac|iPhone|iPad/.test(navigator.platform || navigator.userAgent);

const store = {
  get() {
    if (SELFTEST) return null;
    try { return JSON.parse(localStorage.getItem(STORE_KEY)); } catch { return null; }
  },
  set(v) {
    if (SELFTEST) return;
    try { localStorage.setItem(STORE_KEY, JSON.stringify(v)); } catch { /* 저장이 막혀도 작업실은 돈다 */ }
  },
};
const session = {
  get(k) { try { return sessionStorage.getItem(k); } catch { return null; } },
  set(k, v) { try { sessionStorage.setItem(k, v); } catch { /* 무시 */ } },
  del(k) { try { sessionStorage.removeItem(k); } catch { /* 무시 */ } },
};

// ───────────────────────── 엔진 ─────────────────────────

class Engine {
  constructor(manifest, engineBase, hooks) {
    this.m = manifest;
    this.base = engineBase;
    this.hooks = hooks;
    this.seq = 0;
    this.worker = null;
    this.state = "idle"; // idle | loading | ready | failed
    this.readyPromise = null;
    this.current = null;
    this.pending = null;
    this.info = null;
    this.loadTimers = [];
  }

  start() {
    if (this.state === "loading" || this.state === "ready") return this.readyPromise;
    const w = new Worker(new URL("worker.js", import.meta.url), { type: "module" });
    this.worker = w;
    this.state = "loading";
    const id = ++this.seq;
    this.initId = id;
    session.set(LOADING_MARK, "1");
    this.hooks.onLoading();
    this.readyPromise = new Promise((resolve, reject) => { this.readyResolve = resolve; this.readyReject = reject; });
    this.readyPromise.catch(() => {});
    this.loadTimers = [
      setTimeout(() => { if (this.worker === w && this.state === "loading") this.hooks.onLoadingSlow(); }, 3000),
      setTimeout(() => { if (this.worker === w && this.state === "loading") this.fail("검사기를 받는 데 90초가 넘었습니다"); }, 90000),
    ];
    w.onmessage = (ev) => { if (this.worker === w) this.onMessage(ev.data); };
    w.onerror = (ev) => { if (this.worker === w) this.onWorkerError(ev.message || "워커가 멈췄습니다"); };
    const at = (p) => new URL(p, this.base).href;
    w.postMessage({
      id, cmd: "init",
      indexURL: this.m.pyodide.indexURL,
      engineURL: at(this.m.engine.file), engineSha256: this.m.engine.sha256,
      runnerURL: at(this.m.runner.file), runnerSha256: this.m.runner.sha256,
    });
    return this.readyPromise;
  }

  clearLoadTimers() { this.loadTimers.forEach(clearTimeout); this.loadTimers = []; }

  fail(reason) {
    this.clearLoadTimers();
    if (this.worker) this.worker.terminate();
    this.worker = null;
    this.state = "failed";
    session.del(LOADING_MARK);
    this.readyReject(new Error(reason));
    const all = [this.current, this.pending].filter(Boolean);
    this.current = null;
    this.pending = null;
    all.forEach((j) => j.reject({ failed: reason }));
    this.hooks.onFailed(reason);
  }

  onWorkerError(message) {
    if (this.state === "loading") { this.fail(message); return; }
    if (this.current) { this.cut("crashed", message); }
  }

  onMessage(msg) {
    if (msg.id === this.initId) {
      this.clearLoadTimers();
      if (msg.ok) {
        this.state = "ready";
        this.info = msg.result;
        session.del(LOADING_MARK);
        this.readyResolve(msg.result);
        this.hooks.onReady(msg.result);
        this.next();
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
      this.hooks.onStarted(cur.job);
      return;
    }
    if (msg.progress) { this.hooks.onProgress(cur.job, msg.progress); return; }
    this.stopClock(cur);
    this.current = null;
    if (msg.ok) cur.resolve({ result: msg.result, submittedAt: cur.submittedAt, startedAt: cur.startedAt, visibleMs: cur.visibleMs });
    else cur.reject({ error: msg.error });
    this.next();
  }

  startClock(cur) {
    cur.visibleMs = 0;
    let last = performance.now();
    cur.clock = setInterval(() => {
      const now = performance.now();
      if (document.visibilityState === "visible") cur.visibleMs += now - last;
      last = now;
      if (!cur.slowShown && cur.visibleMs > 3000) { cur.slowShown = true; this.hooks.onSlow(cur.job); }
      if (cur.visibleMs > cur.job.limitMs) this.cut("timeout");
    }, 200);
  }

  stopClock(cur) { if (cur && cur.clock) clearInterval(cur.clock); }

  // 지금 도는 작업을 끊는다. 워커를 끝내고 곧바로 새로 만든다(설계 4절). 기다리던 작업은 새 워커에서 돈다.
  cut(reason, detail) {
    const cur = this.current;
    if (!cur) return;
    this.stopClock(cur);
    this.current = null;
    if (this.worker) this.worker.terminate();
    this.worker = null;
    this.state = "idle";
    cur.reject({ cut: reason, detail, visibleMs: cur.visibleMs, job: cur.job });
    this.start();
  }

  // [그만두기]: 받는 중이면 받기를 그만두고, 검사 중이면 그 작업을 끊는다.
  stop() {
    if (this.state === "loading") { this.fail("받기를 그만두었습니다"); return; }
    if (this.current) this.cut("stopped");
  }

  submit(job) {
    return new Promise((resolve, reject) => {
      const entry = { job, resolve, reject, submittedAt: performance.now(), visibleMs: 0 };
      if (this.pending) this.pending.reject({ superseded: true });
      this.pending = entry;
      if (this.state === "idle" || this.state === "failed") this.start();
      this.next();
    });
  }

  next() {
    if (this.state !== "ready" || this.current || !this.pending) return;
    const entry = this.pending;
    this.pending = null;
    entry.id = ++this.seq;
    this.current = entry;
    const { files, argvs, count } = entry.job;
    this.worker.postMessage({ id: entry.id, cmd: "job", files, argvs, count: count || null });
  }
}

// ───────────────────────── 상태 ─────────────────────────

const ROLES = ["vocab", "world", "feature"];
const ROLE_NAME = { vocab: "어휘", world: "범위", feature: "기능" };
const S = {
  data: null, brief: null, manifest: null,
  frame: null, sample: null,
  names: { vocab: "", world: "", feature: "" },
  orig: { vocab: null, world: null, feature: null },
  printed: null, previous: null,
  shown: [],
  maxStates: 20000,
  undo: null,
  engine: null,
};

const ta = (role) => $("f-" + role);
const frameById = (id) => S.data.frames.find((f) => f.id === id);
const sampleOf = (frame, id) => frame.samples.find((s) => s.id === id) || frame.samples[0];

function currentFiles() {
  const out = {};
  for (const r of ROLES) out[r] = { name: S.names[r], text: ta(r).value };
  return out;
}
const sameFiles = (a, b) => a && b && ROLES.every((r) => a[r].name === b[r].name && a[r].text === b[r].text);
const jobFiles = (f) => Object.fromEntries(ROLES.map((r) => [f[r].name, f[r].text]));
const lf = (s) => s.replace(/\r\n?/g, "\n");

function setFile(role, name, text, bytes) {
  S.names[role] = name;
  ta(role).value = text;
  S.orig[role] = { text: lf(text), bytes: bytes || null };
  $("n-" + role).textContent = name;
}

function loadFiles(files) {
  for (const r of ROLES) setFile(r, files[r].name, files[r].text, files[r].bytes);
  invalidate();
}

function sampleFiles(frame, sample, edits) {
  const files = {};
  for (const r of ROLES) files[r] = { name: sample.names[r], text: sample.files[sample.names[r]] };
  for (const e of edits || []) {
    const t = files[e.file].text;
    if (t.split(e.old).length !== 2) throw new Error("고침이 견본에 들어맞지 않습니다: " + e.old.slice(0, 40));
    files[e.file].text = t.replace(e.old, e.new);
  }
  return files;
}

function draftKey() { return S.frame.id + "/" + S.sample.id; }

function saveDraft() {
  const st = store.get() || { drafts: {} };
  st.frame = S.frame.id;
  st.sample = S.sample.id;
  st.drafts = st.drafts || {};
  st.drafts[draftKey()] = { files: currentFiles(), request: $("request").value };
  store.set(st);
}

// ───────────────────────── 틀과 카드 ─────────────────────────

function el(tag, attrs, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v === null || v === undefined || v === false) continue;
    if (k === "class") e.className = v;
    else if (k === "text") e.textContent = v;
    else if (k.startsWith("on")) e.addEventListener(k.slice(2), v);
    else e.setAttribute(k, v === true ? "" : v);
  }
  for (const k of kids.flat()) if (k !== null && k !== undefined && k !== false) e.append(k);
  return e;
}

// `코드` 로 감싼 토막만 <code> 로 바꾼다. 카드의 글은 빌드가 실은 것 그대로다.
function inline(text) {
  const parts = String(text).split(/`([^`]+)`/);
  return parts.map((p, i) => (i % 2 ? el("code", { lang: "en", text: p }) : p));
}

function renderFrameList() {
  const box = $("frame-list");
  box.replaceChildren(...S.data.frames.map((f) => el("label", {},
    el("input", { type: "radio", name: "frame", value: f.id, onchange: () => selectFrame(f.id) }), " ", f.title)));
}

function renderSampleList() {
  const box = $("sample-list");
  const many = S.frame.samples.length > 1;
  $("sample-box").hidden = !many;
  box.replaceChildren(...S.frame.samples.map((s) => el("label", {},
    el("input", { type: "radio", name: "sample", value: s.id, onchange: () => selectFrame(S.frame.id, s.id) }), " ", s.title)));
  for (const i of document.querySelectorAll('input[name="frame"]')) i.checked = i.value === S.frame.id;
  for (const i of document.querySelectorAll('input[name="sample"]')) i.checked = i.value === S.sample.id;
}

function outcomeCell(o) {
  if (!o) return el("td", { class: "why", text: "—" });
  const lines = [...o.lines];
  const kids = [];
  if (lines.length) kids.push(el("pre", { lang: "ko", text: lines.join("\n") }));
  if (o.crash) kids.push(el("p", { class: "why" }, `검사기가 읽다가 멈춥니다 (${o.crash.exception}, ${o.crash.function}). 작업실에는 조판자 주가 뜹니다.`));
  kids.push(el("p", { class: "why" }, `종료 코드 ${o.exit}`));
  return el("td", {}, kids);
}

function tryButton(label, frameId, sampleId, edits) {
  return el("button", { type: "button", class: "try", onclick: () => tryCase(label, frameId, sampleId, edits) }, "넣어 보기");
}

function renderCard() {
  const f = S.frame;
  const c = S.data;
  const body = el("div", { class: "fc" });
  body.append(el("p", {}, inline(f.lede)));
  body.append(el("h3", { text: "쓸 수 있는 것" }), el("ul", {}, f.can.map((x) => el("li", {}, inline(x)))));
  if (f.keep && f.keep.length) body.append(el("h3", { text: "그대로 써야 하는 것" }), el("ul", {}, f.keep.map((x) => el("li", {}, inline(x)))));
  body.append(el("h3", { text: "고정 낱말" }), el("p", {}, inline(c.fixedWordsNote)),
    el("ul", { class: "fixed" }, c.fixedWords.map((w) => el("li", {}, el("code", { lang: "en", text: w })))));
  if (f.cannot.length) {
    body.append(el("table", {},
      el("caption", { text: "이 틀에서 쓸 수 없는 것 (빌드가 실제로 돌려 찍은 글)" }),
      el("thead", {}, el("tr", {}, el("th", { scope: "col", text: "쓰려는 것" }), el("th", { scope: "col", text: "실제로 나오는 글" }), el("th", { scope: "col", text: "까닭" }))),
      el("tbody", {}, f.cannot.map((x) => el("tr", {},
        el("th", { scope: "row" }, x.title, el("br"), tryButton(x.title, f.id, x.sample, x.edits)),
        outcomeCell(x.outcome),
        el("td", { class: "why" }, inline(x.why)))))));
  }
  const pits = [...(f.pitfalls || []).map((p) => ({ ...p, frame: f.id, sample: p.case && p.case.sample })),
    ...c.pitfalls.map((p) => ({ ...p, frame: p.case && p.case.frame, sample: p.case && p.case.sample }))];
  body.append(el("table", {},
    el("caption", { text: "알려진 함정 (검사기가 아직 경고하지 않는 것)" }),
    el("thead", {}, el("tr", {}, el("th", { scope: "col", text: "함정" }), el("th", { scope: "col", text: "설명" }), el("th", { scope: "col", text: "실제로 나오는 글" }))),
    el("tbody", {}, pits.map((p) => el("tr", {},
      el("th", { scope: "row" }, inline(p.title), p.case ? [el("br"), tryButton(p.title, p.frame, p.sample, p.case.edits)] : null),
      el("td", {}, inline(p.text)),
      outcomeCell(p.outcome))))));
  body.append(el("p", { class: "why" }, "검사기가 2단계에서 이런 입력에 경고를 붙이기 전까지는 작업실이 따로 경고하지 않습니다(설계 7.3절). 통과했다고 나와도 위의 함정에 걸리지 않았는지 보십시오."));
  $("frame-card-body").replaceChildren(body);
}

function selectFrame(frameId, sampleId, opts = {}) {
  if (S.frame && S.sample && !opts.noSave) saveDraft();
  S.frame = frameById(frameId) || S.data.frames[0];
  S.sample = sampleOf(S.frame, sampleId);
  const saved = !opts.fresh && (store.get() || {}).drafts;
  const draft = saved && saved[draftKey()];
  if (draft && draft.files && ROLES.every((r) => draft.files[r])) {
    loadFiles(draft.files);
    $("request").value = draft.request || "";
  } else {
    loadFiles(sampleFiles(S.frame, S.sample));
    if (!opts.keepRequest) $("request").value = "";
  }
  S.printed = null;
  S.previous = null;
  $("frame-name").textContent = S.frame.title + (S.frame.samples.length > 1 ? ` (${S.sample.title})` : "");
  renderSampleList();
  renderCard();
  clearProof();
  setVerdict("아직 찍지 않았습니다.");
  updateScope(null);
  updateButtons();
  if (!opts.noSave) saveDraft();
}

function tryCase(label, frameId, sampleId, edits) {
  const before = { frame: S.frame.id, sample: S.sample.id, files: currentFiles(), request: $("request").value };
  selectFrame(frameId, sampleId, { fresh: true, keepRequest: true });
  loadFiles(sampleFiles(S.frame, S.sample, edits));
  S.undo = before;
  saveDraft();
  toast(`원고를 '${label}'의 입력으로 바꿨습니다. [찍기]를 눌러 보십시오.`, { undo: true });
  ta("feature").focus({ preventScroll: true });
}

function undoCase() {
  const u = S.undo;
  if (!u) return;
  S.undo = null;
  selectFrame(u.frame, u.sample, { fresh: true, keepRequest: true });
  loadFiles(u.files);
  $("request").value = u.request;
  saveDraft();
  toast("원고를 되돌렸습니다.");
}

// ───────────────────────── 판정 줄, 면주, 조판자 주 ─────────────────────────

function countLabels(stdout) {
  const n = Object.fromEntries(LABELS.map((l) => [l, 0]));
  for (const line of stdout.split("\n")) {
    const m = LABEL_LINE.exec(line);
    if (m) n[m[2]] += 1;
  }
  return n;
}

function lineStarting(stdout, prefix) {
  return stdout.split("\n").find((l) => l.startsWith(prefix)) || null;
}

function verdictParts(run, kind) {
  if (run.crash) return [{ t: "결과: 검사기가 멈췄습니다", spot: true }];
  const err = lineStarting(run.stdout, "오류: ");
  if (kind === "diff") {
    const line = lineStarting(run.stdout, "판정: ");
    if (line) return [{ t: line, spot: run.exit !== 0 }];
  }
  if (kind === "questions") {
    const m = /사람이 답해야 하는 질문 (\d+)개/.exec(run.stdout);
    if (m) return [{ t: `질문 ${m[1]}개` }];
  }
  const res = lineStarting(run.stdout, "결과: ");
  if (res) {
    const word = res.slice(4).split(".")[0].trim();
    const n = countLabels(run.stdout);
    const parts = [{ t: `결과: ${word}`, spot: run.exit !== 0 }];
    for (const l of ["오류", "충돌"]) parts.push({ t: ` · ${l} ${n[l]}`, spot: n[l] > 0 });
    return parts;
  }
  if (err) return [{ t: err, spot: true }];
  if (run.exit !== 0) return [{ t: `종료 코드 ${run.exit}`, spot: true }];
  return [{ t: "끝났습니다" }];
}

function setVerdict(parts) {
  const v = $("verdict");
  if (typeof parts === "string") { v.textContent = parts; return; }
  v.replaceChildren(...parts.flatMap((p) => [p.spot ? el("span", { class: "lab spot", text: p.t }) : p.t]));
}

function updateScope(checkRun) {
  const sc = $("scope");
  const limit = `상한 ${S.maxStates}`;
  if (checkRun && checkRun.exit === 0) {
    const w = /범위 ([^:\s]+):/.exec(checkRun.stdout);
    const st = /도달 가능한 상태 (\d+)개/.exec(checkRun.stdout);
    sc.replaceChildren("checked up to ", el("b", { text: w ? w[1] : "?" }), ` · 상태 ${st ? st[1] : "?"} · ${limit}`);
  } else if (checkRun) {
    sc.textContent = `checked up to — (통과 전) · ${limit}`;
  } else {
    sc.textContent = `checked up to — · ${limit}`;
  }
}

function notesFor(run, kind) {
  const out = [];
  if (run.crash) {
    out.push(`검사기가 이 원고를 읽다가 멈췄습니다 (${run.crash.exception}, ${run.crash.function}). 교정지에는 멈추기 전까지 나온 출력만 있습니다. 흔한 까닭은 틀 카드의 "쓸 수 없는 것"에 있습니다.`);
  }
  if (run.stdout.includes("상태 상한")) {
    out.push(`이 작업실은 상태 ${S.maxStates}개까지만 탐색합니다. 더 큰 범위는 터미널에서 --max-states 를 주고 돌리시면 됩니다.`);
  }
  if (run.stdout.includes("공허함")) {
    out.push("공허함은 범위 안에서 그 행에 닿는 시나리오가 없다는 뜻입니다. 범위는 모든 행이 쓰이도록 골라야 합니다.");
  }
  if (S.frame.id !== "order" && /주문/.test(run.stdout)) {
    out.push("출력에 남는 \"주문\" 낱말은 검사기의 주문 도메인에서 온 것입니다. 이 틀에서는 청탁한 대상으로 읽으십시오.");
  }
  if (kind === "diff") {
    out.push("의미 diff 는 어휘와 범위의 차이를 보지 못합니다. 두 판 모두 지금의 어휘와 범위로 돌았습니다.");
  }
  if (run.exit === 2 && run.stderr) {
    out.push("검사기가 명령의 인자를 받지 못했습니다. 파일 이름에 공백이나 특수한 글자가 없는지 보십시오.");
  }
  return out;
}

function setNotes(list) {
  const box = $("notes");
  box.hidden = list.length === 0;
  box.replaceChildren(...list.map((t) => el("p", {}, el("span", { class: "tag", text: "조판자 주" }), t)));
}

let toastTimer = null;
function toast(text, opts = {}) {
  const t = $("toast");
  t.replaceChildren(text, opts.undo ? [" ", el("button", { type: "button", class: "try", onclick: undoCase }, "되돌리기")] : []);
  clearTimeout(toastTimer);
  if (!opts.undo) toastTimer = setTimeout(() => { t.textContent = ""; }, 6000);
}

function busy(text, showStop) {
  const b = $("busy");
  if (!text) { b.hidden = true; $("proof").removeAttribute("aria-busy"); return; }
  b.hidden = false;
  $("busy-text").textContent = text;
  $("btn-stop").hidden = !showStop;
}

// ───────────────────────── 교정지 ─────────────────────────

let measureCtx = null;
function textWidth(s) {
  if (!measureCtx) {
    measureCtx = document.createElement("canvas").getContext("2d");
  }
  measureCtx.font = '14px "Goethe Mono", monospace';
  return measureCtx.measureText(s).width;
}

// 이어진 줄의 내어쓰기: 줄 머리의 공백과 첫 낱말과 그 뒤의 공백만큼 (견본의 --h 와 같은 규칙).
function hangOf(line) {
  const m = /^( *\S+ +)\S/.exec(line);
  if (!m || m[1].length > 40) return 0;
  return Math.round(textWidth(m[1]));
}

function lcsMarks(oldLines, newLines) {
  const n = oldLines.length, m = newLines.length;
  const changed = new Array(m).fill(true);
  if (!n) return changed;
  const dp = Array.from({ length: n + 1 }, () => new Uint16Array(m + 1));
  for (let i = n - 1; i >= 0; i--) {
    for (let j = m - 1; j >= 0; j--) {
      dp[i][j] = oldLines[i] === newLines[j] ? dp[i + 1][j + 1] + 1 : Math.max(dp[i + 1][j], dp[i][j + 1]);
    }
  }
  let i = 0, j = 0;
  while (i < n && j < m) {
    if (oldLines[i] === newLines[j]) { changed[j] = false; i++; j++; }
    else if (dp[i + 1][j] >= dp[i][j + 1]) i++;
    else j++;
  }
  return changed;
}

function splitLines(text) {
  const out = [];
  let at = 0;
  while (at < text.length) {
    const k = text.indexOf("\n", at);
    const end = k < 0 ? text.length : k + 1;
    out.push(text.slice(at, end));
    at = end;
  }
  return out;
}

function lineSpan(line, changed) {
  const span = el("span", { class: changed ? "l chg" : "l" });
  const h = hangOf(line);
  if (h) span.style.setProperty("--h", h + "px");
  const m = LABEL_LINE.exec(line) || /^()(오류)(: )/.exec(line);
  if (m) {
    span.append(m[1], el("span", { class: "lab", text: m[2] }), line.slice(m[1].length + m[2].length));
  } else {
    span.append(line);
  }
  return span;
}

function renderRun(run, kind, prevRun) {
  const lines = splitLines(run.stdout);
  const marks = prevRun ? lcsMarks(splitLines(prevRun.stdout).map((s) => s.replace(/\n$/, "")), lines.map((s) => s.replace(/\n$/, ""))) : lines.map(() => false);
  const secs = run.ms < 1000 ? `${Math.round(run.ms)}ms` : `${(run.ms / 1000).toFixed(1)}초`;
  const pre = el("pre", { class: "out", lang: "ko", translate: "no", "data-kind": kind, "data-exit": String(run.exit) },
    lines.map((l, i) => lineSpan(l, marks[i])));
  const fig = el("figure", { class: "run", "data-kind": kind },
    el("figcaption", { text: `$ python3 goethe.py ${run.argv.join(" ")}  · 종료 ${run.exit} · ${secs}` }), pre);
  if (run.stderr) fig.append(el("pre", { class: "err", lang: "en", text: run.stderr }));
  return fig;
}

function clearProof() {
  S.shown = [];
  $("runs").replaceChildren();
  setNotes([]);
  $("btn-copy-proof").disabled = true;
}

function showRuns(entries) {
  S.shown = entries;
  $("runs").replaceChildren(...entries.map((e) => renderRun(e.run, e.kind, e.prev)));
  $("btn-copy-proof").disabled = entries.length === 0;
  setNotes(entries.flatMap((e) => notesFor(e.run, e.kind)).filter((t, i, a) => a.indexOf(t) === i).concat(S.extraNotes || []));
}

function proofText() {
  return S.shown.map((e) => `$ python3 goethe.py ${e.run.argv.join(" ")}\n${e.run.stdout}${e.run.stderr}(종료 코드 ${e.run.exit})\n`
    + (e.run.crash ? `[조판자 주] 검사기가 이 원고를 읽다가 멈췄습니다 (${e.run.crash.exception}, ${e.run.crash.function}).\n` : "")).join("\n");
}

// ───────────────────────── 찍기, 질문, diff ─────────────────────────

function argvFor(cmd, f) {
  return [cmd, f.feature.name, "--world", f.world.name, "--max-states", String(S.maxStates)];
}

function checkFilesValid(f) {
  for (const r of ROLES) {
    if (!f[r].name) return `${ROLE_NAME[r]} 파일의 이름이 없습니다.`;
  }
  const names = ROLES.map((r) => f[r].name);
  if (new Set(names).size !== names.length) return "세 파일의 이름이 겹칩니다.";
  return null;
}

function estimateMs(p) {
  if (!p || !p.check || p.check.exit !== 0 || p.mutants === null || p.mutants === undefined) return null;
  return p.mutants * Math.max(p.check.ms, 1);
}

function estimateLabel(ms) {
  if (ms < 1000) return "1초 미만";
  return `약 ${Math.round(ms / 1000)}초`;
}

function invalidate() {
  updateButtons();
}

function updateButtons() {
  const f = currentFiles();
  const p = S.printed;
  const fresh = p && sameFiles(p.files, f);
  const q = $("btn-questions");
  const est = estimateMs(p);
  if (!p) { q.disabled = true; q.textContent = "질문 뽑기"; }
  else if (!fresh) { q.disabled = true; q.textContent = "질문 뽑기 · 다시 찍은 뒤에"; }
  else if (p.check.exit !== 0) { q.disabled = true; q.textContent = "질문 뽑기 · 검사를 통과한 뒤에"; }
  else if (est === null) { q.disabled = true; q.textContent = "질문 뽑기 · 변이 수를 셀 수 없습니다"; }
  else { q.disabled = false; q.textContent = `질문 뽑기 · 변이 ${p.mutants}개, ${estimateLabel(est)}`; }
  const d = $("btn-diff");
  const base = diffBase(f);
  d.disabled = !base.ok;
  d.title = base.why || "";
  d.textContent = "직전 판과 견주기";
}

function diffBase(f) {
  const p = S.printed;
  if (!p) return { ok: false, why: "아직 찍은 판이 없습니다." };
  const base = f.feature.text !== p.files.feature.text ? p : S.previous;
  if (!base) return { ok: false, why: "견줄 직전 판이 없습니다. 기능 파일을 고친 뒤에 누르십시오." };
  if (base.files.vocab.text !== f.vocab.text || base.files.world.text !== f.world.text) {
    return { ok: false, why: "어휘나 범위가 바뀌어 의미 diff 를 낼 수 없습니다. diff 는 새 진술의 어휘와 범위를 버리고 옛것으로 양쪽을 돌리기 때문입니다." };
  }
  if (base.files.feature.text === f.feature.text) return { ok: false, why: "직전 판과 기능 파일이 같습니다." };
  return { ok: true, base };
}

function handleJobError(e, what) {
  if (e && e.superseded) return "superseded";
  if (e && e.cut) {
    const s = Math.round((e.visibleMs || 0) / 1000);
    const why = e.cut === "timeout" ? `${what}이(가) ${s}초를 넘겨 끊었습니다. 범위를 줄이거나 터미널에서 돌려 보십시오.`
      : e.cut === "stopped" ? `${what}을(를) 그만두었습니다.` : `검사기의 워커가 멈췄습니다 (${e.detail || ""}).`;
    S.extraNotes = [why];
    setNotes(S.extraNotes);
    setVerdict([{ t: "결과: 끊었습니다", spot: true }]);
    return "cut";
  }
  if (e && e.failed) {
    setVerdict([{ t: "검사기를 띄우지 못했습니다", spot: true }]);
    S.extraNotes = [`${e.failed}. 원고는 그대로 있고 내려받을 수 있습니다.`];
    setNotes(S.extraNotes);
    return "failed";
  }
  setVerdict([{ t: "검사기에 맡기지 못했습니다", spot: true }]);
  S.extraNotes = [String(e && e.error ? e.error : e)];
  setNotes(S.extraNotes);
  return "error";
}

const timing = { last: null };

async function print() {
  const f = currentFiles();
  const bad = checkFilesValid(f);
  if (bad) { setVerdict([{ t: bad, spot: true }]); return { refused: bad }; }
  S.extraNotes = [];
  busy("검사 중입니다…", false);
  $("proof").setAttribute("aria-busy", "true");
  let res;
  try {
    res = await S.engine.submit({ kind: "check", files: jobFiles(f), argvs: [argvFor("check", f)],
      count: { feature: f.feature.name, world: f.world.name }, limitMs: 30000 });
  } catch (e) {
    busy(null);
    const k = handleJobError(e, "검사");
    return { error: k, detail: e };
  }
  busy(null);
  timing.last = { submittedAt: res.submittedAt, startedAt: res.startedAt };
  const run = res.result.runs[0];
  const before = S.printed;
  if (!before || !sameFiles(before.files, f)) S.previous = before;
  S.printed = { files: f, check: run, mutants: res.result.mutants, questions: null };
  const prevCheck = before ? before.check : null;
  showRuns([{ run, kind: "check", prev: prevCheck }]);
  setVerdict(verdictParts(run, "check"));
  updateScope(run);
  updateButtons();
  saveDraft();
  revealVerdict();
  const est = estimateMs(S.printed);
  if (est !== null && est <= 3000) await questions({ auto: true, prevQuestions: before ? before.questions : null });
  return { run, mutants: res.result.mutants, timing: timing.last };
}

async function questions(opts = {}) {
  const p = S.printed;
  const f = currentFiles();
  if (!p || !sameFiles(p.files, f) || p.check.exit !== 0) return { refused: true };
  S.extraNotes = [];
  const est = estimateMs(p) || 0;
  const limitMs = Math.min(120000, Math.max(30000, 2 * est));
  busy(`질문을 뽑는 중입니다 (변이 ${p.mutants}개)…`, false);
  $("proof").setAttribute("aria-busy", "true");
  let res;
  try {
    res = await S.engine.submit({ kind: "questions", files: jobFiles(f), argvs: [argvFor("questions", f)], limitMs });
  } catch (e) {
    busy(null);
    const k = handleJobError(e, "질문 뽑기");
    return { error: k, detail: e };
  }
  busy(null);
  const run = res.result.runs[0];
  const prevQ = opts.prevQuestions !== undefined ? opts.prevQuestions : p.questions;
  p.questions = run;
  showRuns([{ run: p.check, kind: "check", prev: S.shown[0] && S.shown[0].kind === "check" ? S.shown[0].prev : null }, { run, kind: "questions", prev: prevQ }]);
  setVerdict([...verdictParts(p.check, "check"), { t: " · " }, ...verdictParts(run, "questions")]);
  revealVerdict();
  return { run };
}

async function compare() {
  const f = currentFiles();
  const b = diffBase(f);
  if (!b.ok) { toast(b.why); return { refused: b.why }; }
  S.extraNotes = [];
  let prevName = f.feature.name.replace(/\.goethe$/, "") + ".직전.goethe";
  while (ROLES.some((r) => f[r].name === prevName)) prevName = "_" + prevName;
  const files = jobFiles(f);
  files[prevName] = b.base.files.feature.text;
  const argv = ["diff", prevName, f.feature.name, "--world", f.world.name, "--max-states", String(S.maxStates)];
  busy("직전 판과 견주는 중입니다…", false);
  let res;
  try {
    res = await S.engine.submit({ kind: "diff", files, argvs: [argv], limitMs: 30000 });
  } catch (e) {
    busy(null);
    return { error: handleJobError(e, "의미 diff"), detail: e };
  }
  busy(null);
  const run = res.result.runs[0];
  showRuns([...S.shown, { run, kind: "diff", prev: null }]);
  setVerdict(verdictParts(run, "diff"));
  revealVerdict();
  return { run };
}

function revealVerdict() {
  const v = $("verdict");
  const r = v.getBoundingClientRect();
  if (r.top < 48 || r.bottom > window.innerHeight) v.scrollIntoView({ block: "nearest" });
}

// ───────────────────────── 들이기와 내려받기 ─────────────────────────

function firstWord(text) {
  for (const line of text.split("\n")) {
    const t = line.trim();
    if (t && !t.startsWith("--")) return t.split(/\s+/)[0];
  }
  return "";
}

function classify(name, text) {
  if (/\.world$/i.test(name)) return "world";
  if (/\.goethe$/i.test(name)) {
    const w = firstWord(text);
    if (w === "vocabulary") return "vocab";
    if (w === "feature") return "feature";
  }
  return null;
}

async function importFiles(fileList) {
  const got = {};
  const skipped = [];
  for (const file of Array.from(fileList)) {
    const bytes = new Uint8Array(await file.arrayBuffer());
    const text = new TextDecoder("utf-8").decode(bytes);
    const role = classify(file.name, text);
    if (!role) { skipped.push(file.name); continue; }
    got[role] = { name: file.name, text, bytes };
  }
  for (const r of ROLES) if (got[r]) setFile(r, got[r].name, got[r].text, got[r].bytes);
  invalidate();
  saveDraft();
  const took = ROLES.filter((r) => got[r]).map((r) => `${ROLE_NAME[r]} ${got[r].name}`);
  const msg = (took.length ? `들였습니다: ${took.join(", ")}.` : "들인 파일이 없습니다.")
    + (skipped.length ? ` 가려 넣지 못한 파일: ${skipped.join(", ")} (첫 줄이 vocabulary 나 feature 인 .goethe, 또는 .world 만 받습니다).` : "");
  toast(msg);
  return { took: Object.keys(got), skipped };
}

function downloadEntries() {
  return ROLES.map((r) => {
    const o = S.orig[r];
    const value = ta(r).value;
    const bytes = o && o.bytes && value === o.text ? o.bytes : new TextEncoder().encode(value);
    return { name: S.names[r], bytes };
  });
}

const CRC = (() => {
  const t = new Uint32Array(256);
  for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; }
  return t;
})();
function crc32(b) { let c = 0xffffffff; for (let i = 0; i < b.length; i++) c = CRC[(c ^ b[i]) & 0xff] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; }

// 압축하지 않는(stored) zip 한 벌. 파일 이름은 UTF-8 표시(비트 11)를 단다.
function zipStore(entries) {
  const enc = new TextEncoder();
  const chunks = [];
  const central = [];
  let offset = 0;
  for (const e of entries) {
    const name = enc.encode(e.name);
    const crc = crc32(e.bytes);
    const head = new DataView(new ArrayBuffer(30));
    head.setUint32(0, 0x04034b50, true); head.setUint16(4, 20, true); head.setUint16(6, 0x0800, true);
    head.setUint16(8, 0, true); head.setUint16(10, 0, true); head.setUint16(12, 0x21, true);
    head.setUint32(14, crc, true); head.setUint32(18, e.bytes.length, true); head.setUint32(22, e.bytes.length, true);
    head.setUint16(26, name.length, true); head.setUint16(28, 0, true);
    chunks.push(new Uint8Array(head.buffer), name, e.bytes);
    const cen = new DataView(new ArrayBuffer(46));
    cen.setUint32(0, 0x02014b50, true); cen.setUint16(4, 20, true); cen.setUint16(6, 20, true); cen.setUint16(8, 0x0800, true);
    cen.setUint16(10, 0, true); cen.setUint16(12, 0, true); cen.setUint16(14, 0x21, true);
    cen.setUint32(16, crc, true); cen.setUint32(20, e.bytes.length, true); cen.setUint32(24, e.bytes.length, true);
    cen.setUint16(28, name.length, true); cen.setUint32(42, offset, true);
    central.push(new Uint8Array(cen.buffer), name);
    offset += 30 + name.length + e.bytes.length;
  }
  const size = central.reduce((a, c) => a + c.length, 0);
  const end = new DataView(new ArrayBuffer(22));
  end.setUint32(0, 0x06054b50, true); end.setUint16(8, entries.length, true); end.setUint16(10, entries.length, true);
  end.setUint32(12, size, true); end.setUint32(16, offset, true);
  return new Blob([...chunks, ...central, new Uint8Array(end.buffer)], { type: "application/zip" });
}

function download() {
  const entries = downloadEntries();
  const stem = (S.names.feature || "goethe").replace(/\.goethe$/, "");
  const a = el("a", { href: URL.createObjectURL(zipStore(entries)), download: `${stem}.zip` });
  document.body.append(a);
  a.click();
  setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
  toast(`세 파일을 ${stem}.zip 으로 내려받았습니다. 압축을 풀면 화면의 원문 그대로입니다.`);
}

// ───────────────────────── 청탁서 ─────────────────────────

function fill(s) { return s.replaceAll("{maxStates}", String(S.maxStates)); }

function cannotLines() {
  return S.frame.cannot.map((x) => {
    const said = x.outcome.lines.join(" / ") || "(메시지 없음)";
    const crash = x.outcome.crash ? ` / 그 뒤 검사기가 멈춤 (${x.outcome.crash.exception})` : "";
    return `- ${x.title}: ${said}${crash}. ${x.why}`;
  });
}

function frameBlock() {
  const f = S.frame;
  const lines = [`틀: ${f.title}`];
  if (f.brief) lines.push(f.brief);
  lines.push("이 틀에서 쓸 수 있는 것: " + f.can.join(", ") + ".");
  if (f.keep && f.keep.length) lines.push("그대로 써야 하는 것: " + f.keep.join(" ").replace(/`/g, ""));
  lines.push("고정 낱말: " + S.data.fixedWords.join(", "));
  lines.push("이 틀에서 쓸 수 없는 것 (작업실의 검사기가 실제로 낸 글):", ...cannotLines());
  return lines.join("\n");
}

function fileBlock(title, name, text) {
  return `--- ${title}: ${name} ---\n${text.endsWith("\n") ? text : text + "\n"}--- 끝: ${name} ---`;
}

function requestText() {
  const r = $("request").value.trim();
  return r || "(의뢰 칸이 비어 있다. 무엇을 만들지 사람에게 먼저 묻는다.)";
}

function briefChat() {
  const b = S.data.brief;
  const f = currentFiles();
  const s = S.sample;
  return [
    b.chatIntro,
    "",
    `===== 작업 지침: ${S.brief.guide.source} =====`,
    S.brief.guide.text.trimEnd(),
    "",
    "===== 의뢰 =====",
    requestText(),
    "",
    "===== 틀 =====",
    frameBlock(),
    "",
    `===== 참고 예시: 틀의 견본 (${s.title}) =====`,
    ...ROLES.map((r) => fileBlock(ROLE_NAME[r], s.names[r], s.files[s.names[r]])),
    "",
    "===== 지금의 원고 (사람이 작업실에 넣어 둔 것) =====",
    ...ROLES.map((r) => fileBlock(ROLE_NAME[r], f[r].name, f[r].text)),
    "",
    "===== 이번 일의 조건 =====",
    fill(b.chatNoShell),
    "",
  ].join("\n");
}

function briefAgent() {
  const b = S.data.brief;
  const f = currentFiles();
  return [
    ...b.agentLines.map((l) => "- " + fill(l)),
    "",
    "의뢰:",
    requestText(),
    "",
    frameBlock(),
    "",
    `원고: 어휘 ${f.vocab.name}, 범위 ${f.world.name}, 기능 ${f.feature.name}. 사람이 작업실에서 내려받은 zip 에 들어 있다.`,
    `검사: python3 goethe-lang/prototype/goethe.py check ${f.feature.name} --world ${f.world.name} --max-states ${S.maxStates}`,
    "",
  ].join("\n");
}

async function copyText(text) {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch {
    const t = el("textarea", { readonly: true, style: "position:fixed;top:0;left:0;opacity:0" });
    t.value = text;
    document.body.append(t);
    t.select();
    let ok = false;
    try { ok = document.execCommand("copy"); } catch { ok = false; }
    t.remove();
    return ok;
  }
}

async function copyWith(label, text) {
  const ok = await copyText(text);
  toast(ok ? `${label}을(를) 복사했습니다 (${text.length.toLocaleString("ko-KR")}자).` : `${label}을(를) 복사하지 못했습니다. 브라우저가 클립보드를 막았습니다.`);
  return ok;
}

// ───────────────────────── 시작 ─────────────────────────

function lazyEngine() {
  if (SELFTEST) return false;
  if (session.get(LOADING_MARK)) return true; // 지난번에 받다가 탭이 죽었을 수 있다(설계 3.7절)
  const small = matchMedia("(max-width: 639px)").matches || matchMedia("(pointer: coarse)").matches;
  const save = navigator.connection && navigator.connection.saveData;
  return small || Boolean(save);
}

async function getJSON(url) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(`${url} 을(를) 받지 못했습니다 (HTTP ${r.status})`);
  return r.json();
}

async function main() {
  $("kbd").textContent = IS_MAC ? "⌘↵" : "Ctrl↵";
  if (document.fonts && document.fonts.load) document.fonts.load('14px "Goethe Mono"').catch(() => {});
  const engineBase = new URL("engine/", location.href);
  const [manifest, frames, brief] = await Promise.all([
    getJSON(new URL("manifest.json", engineBase)),
    getJSON(new URL("frames.json", engineBase)),
    getJSON(new URL("brief.json", engineBase)),
  ]);
  S.manifest = manifest;
  S.data = frames;
  S.brief = brief;
  const ms = parseInt(params.get("max_states") || "", 10);
  S.maxStates = Number.isFinite(ms) && ms > 0 ? ms : frames.maxStates;
  S.engine = new Engine(manifest, engineBase, {
    onLoading: () => { busy("검사기를 받는 중입니다 (약 6MB, 처음 한 번)…", false); },
    onLoadingSlow: () => { busy("검사기를 받는 중입니다 (약 6MB, 처음 한 번)…", true); },
    onReady: () => { if (!S.engine.current) busy(null); },
    onFailed: (why) => { busy(null); setVerdict([{ t: "검사기를 띄우지 못했습니다", spot: true }]); setNotes([`${why}. 원고는 그대로 있고 내려받을 수 있습니다.`]); },
    onStarted: (job) => { busy(job.kind === "questions" ? "질문을 뽑는 중입니다…" : "검사 중입니다…", false); },
    onSlow: () => { busy("아직 탐색하고 있습니다.", true); },
    onProgress: () => {},
  });

  renderFrameList();
  const st = store.get();
  selectFrame(params.get("frame") || (st && st.frame) || "order", params.get("sample") || (st && st.sample), { noSave: true });

  for (const r of ROLES) ta(r).addEventListener("input", () => { invalidate(); saveDraftSoon(); });
  $("request").addEventListener("input", saveDraftSoon);
  $("btn-print").addEventListener("click", () => print());
  $("btn-questions").addEventListener("click", () => questions());
  $("btn-diff").addEventListener("click", () => compare());
  $("btn-copy-proof").addEventListener("click", () => copyWith("교정지", proofText()));
  $("btn-brief-chat").addEventListener("click", () => copyWith("대화창용 청탁서", briefChat()));
  $("btn-brief-agent").addEventListener("click", () => copyWith("에이전트용 청탁서", briefAgent()));
  $("btn-download").addEventListener("click", download);
  $("btn-stop").addEventListener("click", () => S.engine.stop());
  $("btn-import").addEventListener("click", () => $("file-input").click());
  $("file-input").addEventListener("change", (e) => { if (e.target.files.length) importFiles(e.target.files); e.target.value = ""; });
  $("btn-reset").addEventListener("click", () => {
    S.undo = { frame: S.frame.id, sample: S.sample.id, files: currentFiles(), request: $("request").value };
    selectFrame(S.frame.id, S.sample.id, { fresh: true, keepRequest: true });
    toast("견본으로 되돌렸습니다.", { undo: true });
  });
  for (const i of document.querySelectorAll('input[name="view"]')) {
    i.addEventListener("change", () => $("runs").classList.toggle("changed-only", i.value === "changed" && i.checked));
  }
  document.addEventListener("keydown", (e) => {
    if (e.isComposing || e.keyCode === 229) return;
    if (e.key === "Enter" && (e.metaKey || e.ctrlKey)) { e.preventDefault(); print(); }
  });
  let depth = 0;
  document.addEventListener("dragenter", (e) => { if (e.dataTransfer && [...e.dataTransfer.types].includes("Files")) { depth++; document.body.classList.add("dragging"); } });
  document.addEventListener("dragleave", () => { depth = Math.max(0, depth - 1); if (!depth) document.body.classList.remove("dragging"); });
  document.addEventListener("dragover", (e) => { if (e.dataTransfer && [...e.dataTransfer.types].includes("Files")) e.preventDefault(); });
  document.addEventListener("drop", (e) => {
    if (!e.dataTransfer || !e.dataTransfer.files.length) return;
    e.preventDefault();
    depth = 0;
    document.body.classList.remove("dragging");
    importFiles(e.dataTransfer.files);
  });

  if (!lazyEngine()) S.engine.start();
  else busy("검사기는 처음 [찍기]를 누를 때 받습니다 (약 6MB).", false);
  document.documentElement.dataset.workshop = "ready";
}

let draftTimer = null;
function saveDraftSoon() { clearTimeout(draftTimer); draftTimer = setTimeout(saveDraft, 400); }

// selftest.html 이 쓰는 손잡이. 화면의 단추가 부르는 것과 같은 함수다.
window.workshop = {
  started: main().catch((e) => {
    document.documentElement.dataset.workshop = "error";
    setVerdict([{ t: "작업실을 열지 못했습니다", spot: true }]);
    setNotes([String(e && e.message ? e.message : e)]);
    throw e;
  }),
  ready: () => S.engine.start(),
  engineInfo: () => S.engine && S.engine.info,
  selectFrame: (f, s) => selectFrame(f, s, { fresh: true }),
  loadFiles: (files) => { loadFiles(files); },
  sampleFiles: (f, s, edits) => sampleFiles(frameById(f), sampleOf(frameById(f), s), edits),
  print, questions, compare, importFiles, downloadEntries,
  briefChat, briefAgent, proofText,
  setMaxStates: (n) => { S.maxStates = n; updateScope(null); },
  state: () => S,
};
