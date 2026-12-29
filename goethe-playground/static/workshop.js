// 작업실 (설계 3.1절 (다), 4절, 7절, 10절 1단계. 6단계의 본판은 이 위에 얹는다: PG-08a 의 쇄와 교정 내역부터).
//
// 이 스크립트는 검사 결과를 해석하지 않는다. 검사기의 출력 글(goethe.render 의 글)을 교정지에 그대로
// 싣고, 판정 줄은 그 글의 라벨 낱말을 세어 만든다(설계 3.4절, 1단계 방식). 2단계(PG-03)부터는 워커가
// goethe.run() 의 구조화된 결과도 함께 준다. 이 스크립트가 거기서 읽는 것은 셋뿐이다. 진단의 자리
// (location 의 file 과 line: 원문 칸에서 틀린 줄을 가리킨다), 진단의 종류 코드(code: 조판자 주를 고른다),
// questions 의 진행 알림(변이 n / N)이다. 원문을 읽는 규칙도 없다. 파일을 가려 넣을 때 첫 줄의 첫
// 낱말(vocabulary, feature)과 확장자만 본다(설계 3.1절).
//
// 쇄와 교정 내역(설계 7.4절, 10절 6단계, PG-08a): [쇄 남기기]를 누르거나 같은 이름의 파일을 다시 들이면 지금의 세 파일이
// 한 쇄로 이 브라우저에 남는다. [찍기]를 누르면 직전 쇄와 지금 원고의 의미 diff 를 저절로 돌려 면주 아래의 교정 내역에
// 싣는다. 직전 판(또는 쇄)의 세 파일은 작업 안의 하위 폴더에 따로 싣고 diff 에 --world 를 주지 않는다. diff 가 진술마다
// 제 폴더의 어휘와 small.world 를 읽으므로(goethe-lang C-20 발견 13) 두 판이 각자의 어휘와 범위로 돈다(결정 87의 3의 2).
// 그래서 두 폴더의 범위 파일은 small.world 라는 이름으로 놓는다. 교정 내역의 조판자 주도 진단의 종류 코드로 고른다
// (결정 87의 3의 3).
//
// 엔진: 쪽마다 모듈 워커 하나(static/worker.js). 대기열은 가장 최근 작업 하나만 남긴다. 탐색의
// 시계는 워커가 작업 시작을 알린 때부터, 탭이 보이는 동안만 센다. 3초가 넘으면 [그만두기]를
// 보이고, check 와 diff 는 30초에 워커를 끝내고 다시 만든다. questions 는 변이 하나를 끝낼 때마다 오는
// 진행 알림 사이가 30초를 넘으면 끊는다(2단계 뒤의 방식. 1단계에서는 예상의 2배, 30~120초였다).
// 엔진을 받는 동안은 3초 뒤 [그만두기], 90초에 끊는다(설계 4절 "취소와 상한").

const $ = (id) => document.getElementById(id);
const params = new URLSearchParams(location.search);
const SELFTEST = params.has("selftest");
// 자체 검사는 사람의 원고와 섞이지 않게 다른 열쇠를 쓴다(selftest.js 가 시작할 때 지운다).
const STORE_KEY = SELFTEST ? "goethe-workshop:v1:selftest" : "goethe-workshop:v1";
const IMPRESSION_KEY = STORE_KEY + ":impressions";   // 쇄는 원고와 다른 열쇠에 둔다("쇄" 절. PG-24)
const LOADING_MARK = "goethe-workshop:engine-loading";
const ENGINE_MARK = "goethe-workshop:engine";
const LABELS = ["오류", "충돌", "발견", "약화", "미달"];
const LABEL_LINE = /^( *)(오류|충돌|발견|약화|미달)(  )/;
const IS_MAC = /Mac|iPhone|iPad/.test(navigator.platform || navigator.userAgent);

const store = {
  get(key = STORE_KEY) {
    try { return JSON.parse(localStorage.getItem(key)); } catch { return null; }
  },
  set(v, key = STORE_KEY) {
    try { localStorage.setItem(key, JSON.stringify(v)); return true; } catch { return false; }
  },
  probe() {
    try { localStorage.setItem(STORE_KEY + ":probe", "1"); localStorage.removeItem(STORE_KEY + ":probe"); return true; } catch { return false; }
  },
  // 이 브라우저가 이 판의 엔진을 받은 적이 있는가. 표시의 글("받는 중", "여는 중")에만 쓴다
  marked(v) { try { return localStorage.getItem(ENGINE_MARK) === v; } catch { return false; } },
  mark(v) { try { localStorage.setItem(ENGINE_MARK, v); } catch { /* 무시 */ } },
};
const session = {
  get(k) { try { return sessionStorage.getItem(k); } catch { return null; } },
  set(k, v) { try { sessionStorage.setItem(k, v); } catch { /* 무시 */ } },
  del(k) { try { sessionStorage.removeItem(k); } catch { /* 무시 */ } },
};

// ───────────────────────── 엔진 ─────────────────────────

const QUIT = "받기를 그만두었습니다";   // 사람이 그만둔 것이지 받지 못한 것이 아니다. 말도 그렇게 한다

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
    this.loadSlow = false;
  }

  changed() { this.hooks.onChange(); }

  // 작업 하나를 끝낸다. 같은 작업을 다시 맡긴 사람(followers)에게도 같은 결과를 준다.
  settle(entry, ok, value) {
    for (const w of [entry, ...(entry.followers || [])]) (ok ? w.resolve : w.reject)(value);
  }

  start() {
    if (this.state === "loading" || this.state === "ready") return this.readyPromise;
    const w = new Worker(new URL("worker.js", import.meta.url), { type: "module" });
    this.worker = w;
    this.state = "loading";
    this.had = store.marked(this.m.pyodide.indexURL);   // 이 브라우저가 같은 판을 받은 적이 있다: 받는 중이 아니라 여는 중이다
    this.loadSlow = false;
    this.quit = false;
    const id = ++this.seq;
    this.initId = id;
    session.set(LOADING_MARK, "1");
    this.hooks.onStart();
    this.changed();
    this.readyPromise = new Promise((resolve, reject) => { this.readyResolve = resolve; this.readyReject = reject; });
    this.readyPromise.catch(() => {});
    this.loadTimers = [
      setTimeout(() => { if (this.worker === w && this.state === "loading") { this.loadSlow = true; this.changed(); } }, 3000),
      setTimeout(() => { if (this.worker === w && this.state === "loading") this.fail("검사기를 받는 데 90초가 넘었습니다"); }, 90000),
    ];
    w.onmessage = (ev) => { if (this.worker === w) this.onMessage(ev.data); };
    w.onerror = (ev) => { if (this.worker === w) this.onWorkerError(ev.message); };
    const at = (p) => new URL(p, this.base).href;
    const pkg = this.m.engine.package;   // 검사기 패키지 goethe_lang/ 의 모듈들 (설계 8.3)
    w.postMessage({
      id, cmd: "init",
      indexURL: this.m.pyodide.indexURL,
      engineURL: at(this.m.engine.file), engineSha256: this.m.engine.sha256,
      packageFiles: pkg ? pkg.files.map((f) => ({ path: `${pkg.dir}/${f.name}`, url: at(f.file), sha256: f.sha256 })) : [],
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
    this.quit = reason === QUIT;
    session.del(LOADING_MARK);
    this.readyReject(new Error(reason));
    const all = [this.current, this.pending].filter(Boolean);
    this.current = null;
    this.pending = null;
    all.forEach((j) => this.settle(j, false, { failed: reason }));
    this.hooks.onFailed(reason);
    this.changed();
  }

  onWorkerError(message) {
    if (this.state === "loading") { this.fail(message || "검사기가 멈췄습니다"); return; }
    if (this.current) { this.cut("crashed", message); }
  }

  onMessage(msg) {
    if (msg.id === this.initId) {
      this.clearLoadTimers();
      if (msg.ok) {
        this.state = "ready";
        store.mark(this.m.pyodide.indexURL);
        this.info = msg.result;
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
      this.changed();
      return;
    }
    if (msg.progress) {
      // questions 의 진행(변이 n / N). 감시의 시계는 이 알림을 진전으로 센다: 진전 뒤의 보이는 시간을 0 부터 다시 센다.
      if (msg.progress.mutant) {
        cur.progress = msg.progress.mutant;
        cur.sinceProgressMs = 0;
        this.changed();
      }
      return;
    }
    this.stopClock(cur);
    this.current = null;
    this.next();
    this.changed();
    if (msg.ok) this.settle(cur, true, { result: msg.result, submittedAt: cur.submittedAt, startedAt: cur.startedAt, visibleMs: cur.visibleMs });
    else this.settle(cur, false, { error: msg.error });
  }

  // 탭이 보이는 동안의 시간만 센다. 앞 틱과 이번 틱이 모두 보일 때만 그 사이를 더하고, 한 번에 1초를
  // 넘게 더하지 않는다. 가려진 탭은 타이머가 늦게 돌아 돌아온 첫 틱의 간격이 길기 때문이다.
  startClock(cur) {
    cur.visibleMs = 0;
    cur.sinceProgressMs = 0; // 마지막 진행 알림(없으면 작업 시작) 뒤의 보이는 시간. questions 의 감시가 쓴다
    const add = (d) => { cur.visibleMs += d; cur.sinceProgressMs += d; };
    let last = performance.now();
    let wasVisible = document.visibilityState === "visible";
    // 가려지는 순간까지는 세고, 보이게 되는 순간부터 다시 센다. 가려진 동안의 틱은 늦게 오므로 쓰지 않는다.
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
      if (!cur.slowShown && cur.visibleMs > 3000) { cur.slowShown = true; this.changed(); }
      if (cur.visibleMs > cur.job.limitMs) { this.cut("timeout"); return; }
      if (cur.job.idleMs && cur.sinceProgressMs > cur.job.idleMs) { this.cut("idle"); return; }
      // 원고가 통째로 바뀐 뒤에도 옛 원고의 작업이 1초를 넘겨 돌고 있으면 끊는다(결과는 어차피 버린다).
      if (this.latestGen !== undefined && cur.job.gen !== this.latestGen && cur.visibleMs > 1000) this.cut("stale");
    }, 200);
  }

  stopClock(cur) {
    if (cur && cur.clock) clearInterval(cur.clock);
    if (cur && cur.onVis) document.removeEventListener("visibilitychange", cur.onVis);
  }

  // 원고가 통째로 바뀐 뒤: 옛 원고의 작업 가운데 기다리던 것은 빼고, 도는 것은 1초가 넘었으면 끊는다.
  // 짧은 작업은 끊어서 워커를 다시 띄우는 것(약 1초)보다 끝나기를 기다리는 편이 빠르다. 결과는 어차피 버린다.
  dropOlder(gen) {
    this.latestGen = gen;
    if (this.pending && this.pending.job.gen !== gen) {
      const p = this.pending;
      this.pending = null;
      this.settle(p, false, { superseded: true });
    }
    const cur = this.current;
    if (cur && cur.job.gen !== gen && (cur.visibleMs > 1000 || !cur.startedAt)) this.cut("stale");
    this.changed();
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
    this.settle(cur, false, { cut: reason, detail, visibleMs: cur.visibleMs, job: cur.job, cutAt: performance.now(), progress: cur.progress || null });
  }

  // [그만두기]: 받는 중이면 받기를 그만두고, 검사 중이면 지금 도는 작업을 끊는다. 기다리던 작업은 새 워커에서 돈다: 그 뒤에 맡긴 다른 일이다(PG-24).
  // 이미 찍은 원고를 한 번 더 찍으려던 것(job.again)만 뺀다. 남기면 방금 그만둔 교정 내역이 처음부터 다시 돈다
  stop() {
    if (this.state === "loading") { this.fail(QUIT); return; }
    const p = this.pending;
    if (p && p.job.again) {
      this.pending = null;
      this.settle(p, false, { superseded: true });
    }
    if (this.current) this.cut("stopped");
    this.changed();
  }

  submit(job) {
    return new Promise((resolve, reject) => {
      const entry = { job, resolve, reject, submittedAt: performance.now(), visibleMs: 0, followers: [] };
      // 지금 도는 작업과 똑같은 작업(두 번 누름)은 따로 돌리지 않고 그 결과를 함께 받는다.
      const key = JSON.stringify([job.kind, job.gen, job.files, job.argvs]);
      if (this.current && this.current.key === key) { this.current.followers.push(entry); return; }
      entry.key = key;
      if (this.pending) this.settle(this.pending, false, { superseded: true });
      this.pending = entry;
      if (this.state === "idle" || this.state === "failed") this.start();
      this.next();
      this.changed();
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
  marks: null,     // 마지막 결과가 오류나 충돌을 둔 줄들 {files, at: {역할: 줄들}}. 줄 번호에 표시한다
  judged: null,    // 판정 줄이 말하는 원고. [찍기]와 [질문 뽑기]에서는 찍은 판이고, [직전 판과 견주기]에서는 견준 원고다
  from: 0,         // 작업을 맡긴 때나 판정을 보인 때 쪽이 굴러 있던 자리. 그 뒤에 사람이 옮겨 갔는지 본다(revealVerdict)
  said: null,      // 마지막 결과의 판정 줄. 뒤에 맡긴 작업이 끊기거나 실패하면 이것으로 되돌린다
  pace: {},        // 자리마다 마지막으로 뽑은 질문이 실제로 걸린 시간 {ms: 변이 하나에 걸린 시간, check: 그 판의 검사 시간}. 예상 시간에 쓴다
  shown: [],
  revision: null,  // 교정 내역: 마지막으로 낸 {files, base: 쇄, over: 건너뛴 쇄들, run, passed: 검사의 통과} 또는 {files, base, error} 나 {…, skipped, alien: 쇄가 다른 기능의 것뿐임, tail: 판정 줄의 끝말}
  maxStates: 20000,
  questionsIdleMs: 30000, // questions 의 감시: 진행 알림 없이 이만큼 지나면 끊는다(설계 4절). 시험에서만 바꾼다
  spot: null,      // 마지막으로 찍은 판의 틀린 자리 {role, line, statement, message}. 원문 칸에서 가리킨다
  trial: null,     // 넣어 본 입력을 보는 중이면 {key, label, origin: {frame, sample}}. 이때는 아무것도 저장하지 않는다
  dirty: false,    // 불러온 뒤 사람이 고쳤는가. 고치지 않은 글은 저장하지 않는다
  line: null,      // 이 탭이 지금 이어 고치는 글의 줄기. 원고 칸이 통째로 바뀔 때마다 새로 매긴다. 지난 원고를 줄일 때 쓴다(pushHistory)
  seen: {},        // 자리마다 이 탭이 마지막으로 읽거나 쓴 원고. 다른 탭의 저장을 알아보는 데 쓴다
  replaceWhy: null, // 원고 칸이 통째로 바뀐 뒤 처음 저장할 때 그 전의 원고를 쌓으며 붙일 까닭
  engine: null,
  gen: 0,          // 원고를 통째로 바꿀 때마다 오른다. 그 전에 맡긴 작업의 결과는 버린다
  lazyNote: false,
};

const ta = (role) => $("f-" + role);
const frameById = (id) => S.data.frames.find((f) => f.id === id);
const sampleOf = (frame, id) => frame.samples.find((s) => s.id === id) || frame.samples[0];

// ───────────────────────── 새 어휘 틀의 뼈대 ─────────────────────────
//
// 견본이 없는 틀(kind 가 vocabulary, 설계 10절 "새 어휘 틀")에서는 사람이 어휘와 범위 두 칸만 쓴다. 기능 칸에는
// 작업실이 대는 읽기 전용 뼈대가 놓이고, 뼈대의 uses 는 어휘 칸 첫 줄의 이름을 따른다. 검사기는 고치지 않는다.
// 어휘에서 읽는 것은 첫 줄의 이름 하나뿐이다. 검사기가 어휘를 찾는 규칙(첫 줄을 공백에서 나눈 첫 두 낱말이
// vocabulary 와 그 이름)이고, 빌드(press/build.py 의 vocab_name)가 같은 규칙으로 카드의 뼈대를 찍는다.

const isVocabFrame = (frame = S.frame) => Boolean(frame && frame.kind === "vocabulary");
// 파이썬의 str.split() 이 나누는 공백. 자바스크립트의 \s 와 달리 BOM(U+FEFF)은 공백이 아니다.
const PY_SPACE = /[\t\n\v\f\r \x1c-\x1f\x85\xa0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000]+/;

function vocabName(text) {
  const first = text.split(/\r\n|\r|\n/)[0].split(PY_SPACE).filter((w) => w !== "");
  return first.length >= 2 && first[0] === "vocabulary" ? first[1] : null;
}

// 들인 어휘의 이름이 지금 틀의 견본에는 없고 다른 틀의 견본에 있으면 그 틀
function otherFrameOf(text) {
  const name = vocabName(text.replace(/^\uFEFF/, ""));
  const has = (f) => f.samples.some((s) => vocabName(s.files[s.names.vocab]) === name);
  if (!name || isVocabFrame() || has(S.frame)) return null;
  return S.data.frames.find((f) => !isVocabFrame(f) && has(f)) || null;
}

function skeletonFor(frame, vocabText) {
  const sk = frame.skeleton;
  return sk.text.replace(sk.placeholder, vocabName(vocabText) || sk.fallback);
}

// 기능 칸의 뼈대를 지금의 어휘 칸에 맞춘다. 저장된 원고에 든 뼈대는 쓰지 않고 늘 새로 댄다.
function syncSkeleton() {
  if (!isVocabFrame()) return;
  const text = skeletonFor(S.frame, ta("vocab").value);
  if (ta("feature").value === text && S.names.feature === S.frame.skeleton.name) return;
  setFile("feature", S.frame.skeleton.name, text, null);
}

// 틀의 종류에 맞게 기능 칸과 단추의 말을 바꾼다.
function applyFrameKind() {
  const v = isVocabFrame();
  ta("feature").readOnly = v;
  ta("feature").rows = v ? 6 : 24;   // 뼈대는 읽기만 하는 글이라 낮게 둔다
  $("skeleton-note").hidden = !v;
  $("frame-off").hidden = !v;
  $("request-box").hidden = v;   // 의뢰는 청탁서에만 실린다. 이 틀에는 청탁서가 없다
  $("btn-reset").textContent = v ? "빈 자리로 되돌리기" : "견본으로 되돌리기";
  $("frame-card-summary").textContent = v ? "이 틀에서 검사기가 잡는 것과 잡지 못하는 것" : "이 틀에서 쓸 수 있는 것과 쓸 수 없는 것";
}

// 검사기의 결과를 새 어휘 틀의 눈으로 가른다. 가르는 데는 검사기가 결과에 실은 종료 코드, 자리의 role, 종류
// 코드만 쓴다. 뼈대의 진단(자리가 기능 파일이고 코드가 틀의 skeleton.codes 에 드는 오류)은 어휘의 오류로 세지 않는다.
//   read   어휘와 범위가 읽혔고 뼈대의 진단만 남았다. "통과"가 아니다. 기능은 보지 않았다
//   error  어휘나 범위의 오류다(종료 2, 또는 종료 1 에 어휘·범위에 놓인 오류)
//   odd    그 밖. 뼈대가 예상과 다르게 돌았다
function vocabReading(run) {
  const codes = S.frame.skeleton.codes;
  const errs = ((run.result && run.result.diagnostics) || []).filter((d) => d.severity === "error");
  const own = (d) => (d.location || {}).role === "feature" && codes.includes(d.code);
  const others = errs.filter((d) => !own(d));
  const inManuscript = others.every((d) => ["vocabulary", "world"].includes((d.location || {}).role));
  let kind = "odd";
  if (run.crash) kind = "crash";
  else if (run.exit === 2) kind = "error";
  else if (run.exit === 1 && !others.length && errs.length) kind = "read";
  else if (run.exit === 1 && others.length && inManuscript) kind = "error";
  return { kind, others, own: errs.length - others.length };
}

const READ_VERDICT = "검사기가 어휘와 범위를 읽었습니다. 기능은 보지 않았습니다";

function vocabVerdictParts(run) {
  const rd = vocabReading(run);
  if (rd.kind === "crash") return verdictParts(run, "check");
  if (rd.kind === "read") return [{ t: READ_VERDICT }];
  if (rd.kind === "odd") return [{ t: "결과: 뼈대가 예상과 다르게 돌았습니다", spot: true }];
  const err = lineStarting(run.stdout, "오류: ");
  if (run.exit === 2 && err) return [{ t: err, spot: true }];
  return [{ t: "결과: 어휘나 범위에 오류가 있습니다", spot: true }, { t: ` · 오류 ${rd.others.length}`, spot: true }];
}

const checkVerdict = (run) => (isVocabFrame() ? vocabVerdictParts(run) : verdictParts(run, "check"));

const FRAME_OFF = {
  questions: "이 틀의 기능 파일은 작업실이 대는 뼈대라 뽑을 질문이 없습니다.",
  diff: "이 틀의 기능 파일은 작업실이 대는 뼈대라 견줄 진술이 없습니다. 작업실의 [직전 판과 견주기]와 교정 내역은 기능의 진술을 견줍니다.",
  brief: "청탁서는 기능의 진술을 AI에게 맡기는 글입니다. 어휘는 사람이 문장마다 확정하므로 이 틀에서는 싣지 않습니다.",
};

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
  S.gen += 1;
  for (const r of ROLES) { setFile(r, files[r].name, files[r].text, files[r].bytes); ta(r).scrollTop = ta(r).scrollLeft = 0; }
  syncSkeleton();
  S.replaceWhy = "원고를 통째로 바꾸기 전의 원고";
  manuscriptReplaced();
  invalidate();
}

// 원고가 통째로 바뀌었다. 옛 원고의 띠를 거두고 새 줄기로 삼는다. 옛 원고로 맡긴 작업은 결과를 버리고, 기다리던 것은 빼고, 오래 도는 것은
// 끊는다.
function manuscriptReplaced() {
  dimLines();
  S.line = newId();
  if (S.engine) S.engine.dropOlder(S.gen);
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

// ───────────────────────── 원고의 저장 ─────────────────────────
//
// 원고는 틀과 견본마다 한 벌이다(drafts[key]). 원고를 통째로 바꾸는 일이 있으면 그 전의 원고를 그 자리의
// "지난 원고"(history[key], 최근 12벌)에 쌓는다. 그래서 사람이 쓴 글은 기록이 넘치기 전에는 사라지지
// 않는다. 통째로 바꾸는 일은 넷이다: 넣어 본 입력(견본, 카드의 입력)을 고치기 시작함, 파일 들이기,
// 지난 원고 되살리기, 다른 탭이 그사이 저장한 원고를 이 탭의 원고로 덮음.
//
// 저장하는 것은 사람이 쓴 글뿐이다. 넣어 보는 동안(S.trial)과, 불러온 뒤 고치지 않은 글(S.dirty 가 거짓)은
// 저장하지 않는다. 그래서 찍기, 틀 바꾸기, 새로 고침은 원고를 바꾸지 않는다. 저장할 때마다 저장소를 새로
// 읽고 그 자리 하나만 고쳐 쓴다. 저장소가 막혀 있으면 이 탭의 메모리에만 두고 화면에 그렇다고 알린다.

const HISTORY_MAX = 12;
const mem = { book: null };
let storageOK = true;

const isObj = (v) => v !== null && typeof v === "object" && !Array.isArray(v);
function normBook(v) {
  const b = isObj(v) ? v : {};
  return {
    ...b,   // 모르는 칸은 그대로 둔다. 버리면 뒤에 칸을 더한 판의 것을 이 판의 스크립트로 열어 둔 탭이 지운다(쇄가 그렇게 지워졌다. PG-24)
    frame: typeof b.frame === "string" ? b.frame : null,
    sample: typeof b.sample === "string" ? b.sample : null,
    drafts: isObj(b.drafts) ? b.drafts : {},
    history: isObj(b.history) ? b.history : {},
    impressions: isObj(b.impressions) ? b.impressions : {},   // 옛 자리의 쇄. 새로 남긴 것은 제 열쇠에 둔다("쇄" 절)
  };
}
// 저장하지 못한 자리(자리 → 그때 저장소에 있던 원고). 저장이 막힌 동안에도 책은 저장소에서 읽고 이 자리들만 메모리의 것으로 덮는다. 메모리의
// 책만 읽으면, 가득 찬 채로 열었을 때와 막혔다가 풀렸을 때 저장소의 다른 원고를 지운다. 그사이 다른 탭이 그 자리를 고쳤으면 지난 원고에 쌓는다(PG-22)
const unsaved = new Map();
function readBook() {
  const b = normBook(store.get()), m = normBook(mem.book);
  for (const [key, was] of unsaved) {
    const other = b.drafts[key], own = m.drafts[key], mine = historyOf(m, key);
    b.history[key] = [...mine, ...historyOf(b, key).filter((e) => !mine.some((x) => sameDraft(x, e)))].slice(0, HISTORY_MAX);
    if (!validDraft(own) || sameDraft(own, was)) continue;
    b.drafts[key] = own;
    if (validDraft(other) && !sameDraft(other, was) && !sameDraft(other, b.drafts[key])) pushHistory(b, key, other, TAB_WHY, `tab-${other.at}`);   // 읽을 때마다 쌓으므로 늘 같은 id 다
  }
  return b;
}
// 쓸 때마다 저장소에 써 본다. 막혔다가 풀리면 메모리에 쌓인 것까지 함께 쓴다. key 는 이번에 고친 자리다
function writeBook(b, key) {
  let ok = store.set(b);
  if (!ok) {   // 자리가 모자라면 제 열쇠에 베껴 둔 옛 쇄만 빼고 다시 써 본다. 지난 원고는 하나뿐인 글일 수 있어 덜지 않는다(PG-24)
    const less = { ...b, impressions: { ...b.impressions } };
    ok = shedCopies(less) && store.set(less);
    if (ok) b = less;
  }
  mem.book = b;
  if (ok) unsaved.clear();
  else if (key && !unsaved.has(key)) unsaved.set(key, normBook(store.get()).drafts[key]);
  if (ok !== storageOK) {
    storageOK = ok;
    renderStorageNote();
    if (!ok) toast("원고를 이 브라우저에 저장하지 못했습니다(저장소가 막혀 있거나 가득 찼습니다). 이 탭을 닫기 전에 [원고 내려받기]로 남겨 두십시오.");
  }
  if (ok) saveHeld();   // 원고가 먼저다. 남는 자리에 쇄를 쓴다
}

function draftKey() { return S.frame.id + "/" + S.sample.id; }
const validDraft = (d) => isObj(d) && isObj(d.files) && ROLES.every((r) => isObj(d.files[r]) && typeof d.files[r].text === "string" && typeof d.files[r].name === "string");
const sameDraft = (a, b) => validDraft(a) && validDraft(b) && sameFiles(a.files, b.files) && (a.request || "") === (b.request || "");
const historyOf = (b, key) => (Array.isArray(b.history[key]) ? b.history[key].filter(validDraft) : []);

const TAB_WHY = "다른 탭에서 저장한 원고";
let idSeq = 0;
const newId = () => `${Date.now().toString(36)}-${(idSeq++).toString(36)}-${Math.random().toString(36).slice(2, 7)}`;

function pushHistory(b, key, draft, why, id = newId()) {
  if (!validDraft(draft)) return;
  let list = historyOf(b, key).filter((e) => !sameDraft(e, draft));
  // 다른 탭의 원고를 잇달아 덮을 때는 같은 줄기(그 탭에서 이어 고친 글)의 옛 판만 뺀다. 그래야 기록이 그 탭의 판으로 차지 않고,
  // 다른 글이 그것에 밀려나지도 않는다(맨 위의 것을 바꾸면, 두 탭을 오가다 새로 읽은 탭이 앞서 쓴 글을 잃는다. PG-22)
  if (why === TAB_WHY) list = list.filter((e) => !(e.why === TAB_WHY && e.line && e.line === draft.line));
  list.unshift({ id, files: draft.files, request: draft.request || "", at: draft.at || null, line: draft.line || null, why });
  b.history[key] = list.slice(0, HISTORY_MAX);
}

// 다른 탭이 이 자리의 원고를 저장했으면 알린다. 이 탭의 글은 그대로 두고, 이 탭에서 고치면 그 원고는 지난 원고에 남는다(saveDraft)
function noticeOtherTab() {
  if (!S.frame || S.trial || document.visibilityState === "hidden") return;
  const key = draftKey();
  const stored = readBook().drafts[key];
  if (!validDraft(stored) || sameDraft(stored, S.seen[key]) || sameDraft(stored, { files: currentFiles(), request: $("request").value })) return;
  toast("다른 탭에서 이 자리의 원고를 고쳤습니다. 이 탭에서 고치면 이 탭의 글이 이 자리의 원고가 되고, 다른 탭의 원고는 지난 원고에 남습니다.", { keep: true });
}

let draftTimer = null;
function saveDraftSoon() { clearTimeout(draftTimer); draftTimer = setTimeout(() => saveDraft(), 400); }

// 지금 화면의 원고를 그 자리에 저장한다. why 를 주면(통째로 바꾸는 일) 그 전의 원고를 지난 원고에 쌓는다.
// 다른 탭이 그사이 같은 자리에 저장했으면 그 원고도 지난 원고에 쌓는다.
function saveDraft(why) {
  clearTimeout(draftTimer);
  draftTimer = null;
  if (!S.frame || S.trial || !S.dirty) return;
  const key = draftKey();
  const b = readBook();
  const stored = b.drafts[key];
  const cur = { files: currentFiles(), request: $("request").value, at: new Date().toISOString(), line: S.line };
  // 이 탭이 마지막으로 읽거나 쓴 뒤 화면이 그대로면 쓰지 않는다. 그사이 다른 탭이 저장했을 수 있고,
  // 아무것도 고치지 않은 탭이 닫히거나 가려질 때 옛 글로 새 원고를 덮으면 안 되기 때문이다.
  if (!why && sameDraft(cur, S.seen[key])) return;
  const reason = why || S.replaceWhy;
  if (validDraft(stored) && !sameDraft(stored, cur)) {
    if (reason) pushHistory(b, key, stored, reason);
    else if (!sameDraft(stored, S.seen[key])) pushHistory(b, key, stored, TAB_WHY);
  }
  b.drafts[key] = cur;
  b.frame = S.frame.id;
  b.sample = S.sample.id;
  writeBook(b, key);
  S.seen[key] = cur;
  S.replaceWhy = null;
  renderHistory();
}

// 사람이 원고를 고쳤다. 넣어 보는 중이었으면 그 글을 이 자리의 원고로 삼고 그 전의 원고를 지난 원고에 쌓는다.
function markEdited() {
  // 되돌리기(⌘Z)처럼 글이 그대로인 입력은 고친 것이 아니다. 넣어 본 글이 내 원고로 저장되지 않게 한다
  if (S.trial && sameFiles(S.trial.files, currentFiles()) && S.trial.request === $("request").value) return;
  S.dirty = true;
  if (S.trial) {
    const why = `${withTried(S.trial.label)} 넣고 고치기 전의 원고`;
    S.trial = null;
    renderTrialBar();
    saveDraft(why);
  } else {
    saveDraftSoon();
  }
}

const placeName = (frame, sample) => frame.title + (frame.samples.length > 1 ? ` (${sample.title})` : "");

function renderTrialBar() {
  const bar = $("trial-bar");
  if (!S.trial) { bar.hidden = true; bar.replaceChildren(); return; }
  bar.hidden = false;
  const o = S.trial.origin;
  const here = placeName(S.frame, S.sample);
  const elsewhere = o.frame !== S.frame.id || o.sample !== S.sample.id;
  bar.replaceChildren(`원고 칸에 ${withTried(S.trial.label)} 넣어 보고 있습니다. 고치기 전에는 저장되지 않습니다. 고치기 시작하면(의뢰 칸 포함) 이 글이 '${here}' 자리의 원고가 되고, 그 자리의 전 원고는 "지난 원고"에 남습니다.`
    + (elsewhere ? " 넣기 전에 보던 틀의 원고는 그 틀에 그대로 있습니다. " : " "),
    el("button", { type: "button", class: "try", id: "btn-back", onclick: backToOrigin }, "내 원고로 돌아가기"));
}

function fmtTime(at) {
  if (!at) return "시각 모름";
  const d = new Date(at);
  if (Number.isNaN(d.getTime())) return "시각 모름";
  const p2 = (n) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${p2(d.getMonth() + 1)}-${p2(d.getDate())} ${p2(d.getHours())}:${p2(d.getMinutes())}`;
}

function renderHistory() {
  const box = $("history");
  if (!S.frame) { box.hidden = true; return; }
  const list = historyOf(readBook(), draftKey());
  box.hidden = list.length === 0;
  $("history-count").textContent = String(list.length);
  $("history-list").replaceChildren(...list.map((e, i) => el("li", {},
    `${fmtTime(e.at)} · ${e.why || "지난 원고"} · ${e.files[isVocabFrame() ? "vocab" : "feature"].name} `,
    el("button", { type: "button", class: "try", "data-i": String(i), "data-id": e.id || "", onclick: () => restoreHistory(e.id || i) }, "되살리기"))));
}

function renderStorageNote() {
  $("storage-note").hidden = storageOK;
}

// 카드의 제목을 글로만 적는 자리(넣어 보는 띠, 알림, 지난 원고의 까닭)에서는 코드를 감싼 역따옴표를 뺀다
const plain = (title) => title.replaceAll("`", "");
const withTried = (label) => `'${label}'${/[가-힣]$/.test(label) ? josa(label, "을", "를") : "의 입력을"}`;

// 견본이나 카드의 입력을 원고 칸에 넣어 본다. 지금 원고는 먼저 저장한다(고친 것이 있을 때만).
function startTrial(frameId, sampleId, makeFiles, label) {
  saveDraft();
  const origin = S.trial ? S.trial.origin : { frame: S.frame.id, sample: S.sample.id };
  S.trial = null;
  selectFrame(frameId, sampleId, { fresh: true, keepRequest: true, noSave: true, trial: true });
  if (makeFiles) loadFiles(makeFiles());
  S.trial = { key: draftKey(), label: plain(label), origin, files: currentFiles(), request: $("request").value };
  S.dirty = false;
  renderTrialBar();
}

function backToOrigin() {
  if (!S.trial) return;
  const o = S.trial.origin;
  const held = document.activeElement === $("btn-back");   // 이 단추는 띠와 함께 사라진다. 초점은 돌아온 틀에 둔다
  S.trial = null;
  selectFrame(o.frame, o.sample, { noSave: true });
  if (held) document.querySelector('#frame-list input:checked').focus({ preventScroll: true });
  toast("내 원고로 돌아왔습니다.");
}

// 되살릴 기록은 번호가 아니라 id 로 찾는다(그사이 다른 탭이 기록을 쌓아도 누른 것을 되살린다).
function restoreHistory(ref) {
  saveDraft();
  const key = draftKey();
  const b = readBook();
  const list = historyOf(b, key);
  const entry = typeof ref === "string" ? list.find((e) => e.id === ref) : list[ref];
  if (!entry) { toast("그 지난 원고를 찾지 못했습니다. 다른 탭에서 바뀌었을 수 있습니다."); renderHistory(); return; }
  b.history[key] = list.filter((e) => e !== entry);
  if (validDraft(b.drafts[key])) pushHistory(b, key, b.drafts[key], "되살리기 전의 원고");
  b.drafts[key] = { files: entry.files, request: entry.request || "", at: new Date().toISOString() };
  writeBook(b, key);
  const held = $("history-list").contains(document.activeElement);   // 목록을 새로 그리므로 초점은 표지에 둔다
  S.trial = null;
  selectFrame(S.frame.id, S.sample.id, { noSave: true });
  if (held) ($("history").hidden ? document.querySelector("#frame-list input:checked") : $("history").querySelector("summary")).focus({ preventScroll: true });
  toast("지난 원고를 되살렸습니다. 되살리기 전의 원고는 지난 원고에 남겼습니다.");
}

// ───────────────────────── 쇄 ─────────────────────────
//
// 쇄는 틀과 견본마다 쌓인다(최근 IMPRESSION_MAX 벌). 번호(n쇄)는 지워진 쇄가 있어도 이어서 붙인다.
// 쇄가 남는 때는 둘이다: [쇄 남기기]를 누름, 같은 이름의 파일이나 같은 기능의 파일을 다시 들임(그 전의 원고와 들인 원고가 함께 남는다).
// 지금 원고가 마지막 쇄와 같으면 새로 남기지 않는다. 쇄는 화면이 손대지 않은 원문 그대로이고 [내려받기]로 zip 이 된다.
//
// 쇄는 제 열쇠(IMPRESSION_KEY)에 {자리: 쇄들}로 둔다. 원고와 한 열쇠에 두면, 쇄 하나가 들어갈 자리가 없을 때 그 뒤에 고친 원고도 쓰지 못하고,
// 쇄를 모르는 판의 스크립트로 열어 둔 탭이 원고를 저장하며 쇄를 지운다(PG-24). 그 전의 판(PR #158~#222)은 원고의 책(b.impressions)에 두었다.
// 거기 있는 것은 제 열쇠에 베끼고 지우지 않는다: 그 판의 스크립트로 열어 둔 탭은 그 자리만 읽고 쓴다. 자리가 모자랄 때만 베낀 것을 뺀다(shedCopies).
// 다른 탭이 저장했다는 사건에 답해서는 쓰지 않는다. 두 탭이 한꺼번에 읽고 쓰면 뒤의 것이 앞의 것을 지운다

const IMPRESSION_MAX = 24;
const held = new Map();   // 저장하지 못해 이 탭만 들고 있는 쇄(자리 → 쇄들). 이 탭이 원고를 저장할 때와 떠날 때 다시 써 본다
const listAt = (o, key) => joinImpressions([], isObj(o) && Array.isArray(o[key]) ? o[key].filter((e) => validDraft(e) && Number.isInteger(e.n)) : []);   // 차례를 적지 않던 판의 쇄는 놓인 순서가 차례다

// 다른 데 있는 쇄를 합친다. 번호가 이어지면 뒤에 붙인다. 두 탭이 서로 모르고 같은 번호를 붙였으면 남긴 차례로 놓고 뒤의 것을 하나 올린다. 차례(turn)는
// 남긴 때이되 앞의 쇄보다 이르지 않게 적어 둔다. 남긴 때만 보면, 기기의 시계가 뒤로 갔을 때 새로 남긴 쇄가 옛 자리에 남은 쇄의 앞에 끼어 24벌에서 밀려난다
const turn = (e) => Math.max(e.turn || 0, Date.parse(e.at) || 0);
function joinImpressions(kept, own) {
  const more = own.filter((e) => !kept.some((x) => x.id === e.id)), list = [...kept, ...more];
  if (more.some((e) => kept.some((x) => x.n >= e.n))) list.sort((a, b) => turn(a) - turn(b) || a.n - b.n);
  let n = 0, t = 0;
  return list.slice(-IMPRESSION_MAX).map((e) => ({ ...e, n: (n = Math.max(n + 1, e.n)), turn: (t = Math.max(t, turn(e))) }));
}
const adds = (kept, own) => joinImpressions(kept, own).some((e) => !kept.some((x) => x.id === e.id));   // 24벌에서 밀려난 쇄는 더할 것이 아니다

const impressionsAt = (key) => joinImpressions(joinImpressions(listAt(store.get(IMPRESSION_KEY), key), listAt(normBook(store.get()).impressions, key)), held.get(key) || []);
const currentImpressions = () => (S.frame && S.sample ? impressionsAt(draftKey()) : []);

// 쇄의 열쇠를 쓴다. 늘어난 것의 두 배가 더 들어갈 때만 쓴다: 쇄가 마지막 자리까지 차지하면 그 뒤에 고치거나 들인 원고가 들어가지 못한다.
// 재 보는 글은 쇄처럼 한글이다. Safari 는 라틴 글자만 든 값을 한 글자에 1바이트로, 한글이 든 값을 2바이트로 센다
function storeShelf(all) {
  const spare = STORE_KEY + ":spare", text = JSON.stringify(all);
  let ok = false;
  try {
    localStorage.setItem(spare, "가".repeat(2 * Math.max(0, text.length - (localStorage.getItem(IMPRESSION_KEY) || "").length)));
    localStorage.setItem(IMPRESSION_KEY, text);
    ok = true;
  } catch { /* 자리가 모자라거나 막혀 있다 */ }
  try { localStorage.removeItem(spare); } catch { /* 막혀 있으면 쓴 것도 없다 */ }
  return ok;
}
// 쇄를 제 열쇠에 더하고 들어가지 않은 것을 돌려준다. 한꺼번에 들어가지 않으면 가까운 것부터 한 벌씩 쓴다: 큰 쇄가 작은 쇄를 막지 않는다
function shelve(key, list) {
  const add = (more) => {
    const all = store.get(IMPRESSION_KEY), kept = listAt(all, key);
    return !adds(kept, more) || storeShelf({ ...(isObj(all) ? all : {}), [key]: joinImpressions(kept, more) });
  };
  return add(list) ? [] : [...list].reverse().filter((e) => !add([e])).reverse();
}
function saveHeld() {
  if (!held.size) return;
  for (const [key, list] of held) {
    const left = shelve(key, list);
    if (left.length) held.set(key, left);
    else held.delete(key);
  }
  renderImpressions();
}
// 밀린 것을 쓴다. 저장하지 못한 원고가 있으면 그것이 먼저다
const catchUp = () => { if (storageOK) saveHeld(); else writeBook(readBook()); };
// 옛 자리의 쇄를 제 열쇠에 베낀다. 이 쪽을 열 때와 다시 볼 때 한다
function copyOld() {
  const old = normBook(store.get()).impressions;
  for (const key of Object.keys(old)) shelve(key, listAt(old, key));
}
// 제 열쇠에 베껴 둔 쇄를 책에서 뺀다. 빼면 책이 줄어 들어갈 자리가 난다
function shedCopies(b) {
  const kept = store.get(IMPRESSION_KEY);
  let shed = false;
  for (const key of Object.keys(b.impressions)) {
    const list = listAt(b.impressions, key), left = list.filter((e) => adds(listAt(kept, key), [e]));
    if (left.length === list.length) continue;
    b.impressions[key] = left;
    shed = true;
  }
  return shed;
}

// 지금 원고(또는 준 원고)를 쇄로 남긴다. 남긴 쇄(또는 이미 같은 쇄가 있으면 그 쇄)를 돌려준다. 이름이 받을 수 없는 원고는 남기지 않는다.
function addImpression(why, f = currentFiles()) {
  const bad = checkFilesValid(f);
  if (bad) return { refused: bad };
  const key = draftKey();
  const last = currentImpressions().pop();
  const same = Boolean(last) && sameFiles(last.files, f);
  const entry = same ? last : { id: newId(), n: last ? last.n + 1 : 1, at: new Date().toISOString(), turn: last ? last.turn : 0, why, files: f };
  if (!same) held.set(key, [...(held.get(key) || []), entry].slice(-IMPRESSION_MAX));
  catchUp();
  if (held.size) { const b = readBook(); if (shedCopies(b)) writeBook(b); }   // 책이 줄면 쇄를 다시 써 본다(writeBook)
  renderImpressions();
  return { [same ? "same" : "added"]: entry, held: isHeld(entry) };
}
const isHeld = (e) => [...held.values()].some((list) => list.some((x) => x.id === e.id));

// [쇄 남기기]. 넣어 보는 입력(견본, 카드의 입력)은 아직 이 자리의 원고가 아니므로 남기지 않는다.
function impress() {
  if (S.trial) {
    const why = "넣어 보는 입력은 쇄로 남기지 않습니다. 고치기 시작하면 이 자리의 원고가 되고, 그때 남길 수 있습니다.";
    toast(why);
    return { refused: why };
  }
  const r = addImpression("쇄 남기기");
  if (r.refused) toast(`쇄로 남기지 않았습니다. ${r.refused}`);
  else if (r.held) toast(`지금 원고를 ${(r.added || r.same).n}쇄로 남겼지만 이 브라우저에 저장하지 못했습니다(저장소가 막혀 있거나 가득 찼습니다). 이 탭을 닫기 전에 그 쇄를 내려받으십시오.`);
  else if (r.same) toast(`지금 원고는 이미 ${r.same.n}쇄로 남아 있습니다.`);
  else toast(`지금 원고를 ${r.added.n}쇄로 남겼습니다.${isVocabFrame() ? "" : " 원고를 고쳐 [찍기]를 누르면 이 쇄와 견준 교정 내역이 이 쪽의 맨 위에 실립니다."}`);
  updateButtons();
  return r;
}

// 교정 내역이 견줄 직전 쇄: 지금 원고와 다른 쇄 가운데 가장 최근의 것. 마지막 쇄가 지금 원고와 같으면 그 앞의 쇄다. 검사기가 읽지 못한 쇄는
// 건너뛴다(over). 오타가 든 쇄와 견주면 diff 가 멈춰, 오타와 함께 약해진 보증을 말하지 못한다. [직전 판과 견주기]의 wasRead 와 같은 규칙이다
const unread = new Set();   // 읽지 못한 쇄의 id. 견주다 알게 된 것을 이 탭이 기억한다(revise)
// 같은 진술의 판인가. 어휘만 같은 다른 기능은 파일 이름도 첫 줄의 이름도 다르다. 하나라도 같으면 같은 진술로 본다. AI 가 파일 이름만 바꿔 돌려주기도 한다
const titleOf = (text) => text.replace(/^\ufeff/, "").split("\n")[0].trim().split(/\s+/)[1];
const kin = (a, b) => a.name === b.name || (Boolean(titleOf(a.text)) && titleOf(a.text) === titleOf(b.text));
function revisionBase(f) {
  const all = currentImpressions(), own = all.filter((e) => kin(e.files.feature, f.feature)), list = own.filter((e) => !sameFiles(e.files, f)).reverse();
  const i = list.findIndex((e) => !unread.has(e.id));
  return { base: list[i] || null, over: i < 0 ? list : list.slice(0, i), alien: own.length ? null : all[all.length - 1] || null };   // alien: 이 자리의 쇄가 모두 다른 기능의 것
}

function downloadImpression(entry, frame = S.frame) {
  const roles = downloadRoles(frame);
  const enc = new TextEncoder();
  const stem = (entry.files[isVocabFrame(frame) ? "vocab" : "feature"].name || "goethe").replace(/\.goethe$/, "");
  const a = el("a", { href: URL.createObjectURL(zipStore(roles.map((r) => ({ name: entry.files[r].name, bytes: enc.encode(entry.files[r].text) })))),
    download: `${stem}.${entry.n}쇄.zip` });
  document.body.append(a);
  a.click();
  setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
  toast(`${entry.n}쇄를 ${stem}.${entry.n}쇄.zip 으로 내려받았습니다.`);
}

// 저장하지 못한 쇄를 하나씩 적고 곁에 [내려받기]를 둔다. 다른 틀로 옮겨 가 있어도, 쇄의 목록이 접혀 있어도 어느 쇄를 어디서 받는지 보인다.
// 달라졌을 때만 다시 적는다. 소리로 알리는 자리이고, 단추에 초점이 있을 수 있다(PG-24)
function renderUnkept() {
  const p = $("impression-note"), list = [...held.keys()].flatMap((key) => impressionsAt(key).filter(isHeld).map((e) => ({ key, e })));
  const now = list.map(({ e }) => `${e.id} ${e.n}`).join();
  if (p.dataset.now === now) return;
  p.dataset.now = now;
  p.hidden = !now;
  p.replaceChildren(...(now ? ["이 브라우저에 저장하지 못한 쇄가 있습니다(저장소가 막혀 있거나 가득 찼습니다). 이 쪽을 떠나거나 새로 고치면 사라지니 내려받아 두십시오: "] : []), ...list.flatMap(({ key, e }, i) => {
    const [f, s] = key.split("/"), frame = frameById(f), name = `${placeName(frame, sampleOf(frame, s))} ${e.n}쇄`;
    return [i ? ", " : "", el("span", { class: "one" }, `${name} `, el("button", { type: "button", class: "try", "aria-label": `${name} 내려받기`, onclick: () => downloadImpression(e, frame) }, "내려받기"))];
  }));
}

function renderImpressions() {
  const box = $("impressions");
  renderUnkept();
  if (!S.frame) { box.hidden = true; return; }
  const list = currentImpressions();
  box.hidden = list.length === 0;
  $("impression-count").textContent = String(list.length);
  $("impression-list").replaceChildren(...list.slice().reverse().map((e) => el("li", { "data-n": String(e.n) },
    `${e.n}쇄 · ${fmtTime(e.at)} · ${e.why || "쇄"} `,
    el("button", { type: "button", class: "try", "aria-label": `${e.n}쇄 내려받기`, onclick: () => downloadImpression(e) }, "내려받기"))));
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
  // 틀이 그대로면 라디오를 새로 만들지 않는다: 화살표로 고르던 초점이 사라진다
  if (box.dataset.frame !== S.frame.id) box.replaceChildren(...S.frame.samples.map((s) => el("label", {},
    el("input", { type: "radio", name: "sample", value: s.id, onchange: () => selectFrame(S.frame.id, s.id) }), " ", s.title)));
  box.dataset.frame = S.frame.id;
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

// 새 어휘 틀의 카드. 표의 항목은 원고 칸에 넣을 글만 갖고, "실제로 나오는 글"은 빌드가 뼈대와 함께 돌려 찍은 것이다.
function vocabOutcomeCell(o) {
  const kids = [];
  if (o.lines.length) kids.push(el("pre", { lang: "ko", text: o.lines.join("\n") }));
  else kids.push(el("p", { class: "why" }, "어휘와 범위에 대해 아무 말도 하지 않습니다. 남는 것은 뼈대의 진단뿐입니다."));
  kids.push(el("p", { class: "why" }, `종료 코드 ${o.exit}`));
  return el("td", {}, kids);
}

function vocabCardTable(caption, items) {
  return el("table", {},
    el("caption", { text: caption }),
    el("thead", {}, el("tr", {}, el("th", { scope: "col", text: "넣어 볼 것" }), el("th", { scope: "col", text: "실제로 나오는 글" }), el("th", { scope: "col", text: "까닭" }))),
    el("tbody", {}, items.map((x) => el("tr", {},
      el("th", { scope: "row" }, inline(x.title), el("br"),
        el("button", { type: "button", class: "try", "data-item": x.id, onclick: () => tryVocabItem(x) }, "넣어 보기")),
      vocabOutcomeCell(x.outcome),
      el("td", { class: "why" }, inline(x.why))))));
}

function renderVocabCard() {
  const f = S.frame;
  const body = el("div", { class: "fc" });
  body.append(el("p", {}, inline(f.lede)));
  body.append(el("h2", { text: "쓸 수 있는 것" }), el("ul", {}, f.can.map((x) => el("li", {}, inline(x)))));
  body.append(el("h2", { text: "알아 둘 것" }), el("ul", {}, f.keep.map((x) => el("li", {}, inline(x)))));
  body.append(vocabCardTable("이 틀에서 검사기가 잡는 것 (빌드가 뼈대와 함께 실제로 돌려 찍은 글)", f.catches));
  body.append(vocabCardTable("이 틀에서 검사기가 잡지 못하는 것 (말없이 읽힙니다)", f.misses));
  if (f.limits.length) body.append(vocabCardTable("알려진 한계 (이 틀에서는 확인할 수 없는 것)", f.limits));
  body.append(el("p", { class: "why" }, "검사기가 어휘를 읽었다는 것은 어휘가 옳다는 뜻이 아닙니다. 어휘가 뜻한 대로인지는 그 어휘로 기능을 써서 검사할 때 드러납니다."));
  $("frame-card-body").replaceChildren(body);
}

// 넣어 본 줄로 쪽을 굴리면 "넣어 보고 있습니다 … [내 원고로 돌아가기]"가 화면 위로 밀리므로, 내 원고가 남아 있다는 말을 알림에도 적는다
const triedText = (label) => `원고 칸에 '${plain(label)}'의 입력을 넣었습니다. [찍기]를 눌러 보십시오. 내 원고는 그대로 있습니다(위쪽의 [내 원고로 돌아가기]).`;

function tryVocabItem(item) {
  const frame = S.frame;
  const names = frame.samples[0].names;
  startTrial(frame.id, frame.samples[0].id, () => Object.fromEntries(ROLES.map((r) => [r, { name: names[r], text: item.files[r] }])), item.title);
  toast(triedText(item.title));
  showTried(null, "vocab");   // 견본을 고친 입력이 아니라 통째로 다른 어휘라 가리킬 줄이 없다
}

function renderCard() {
  if (isVocabFrame()) { renderVocabCard(); return; }
  const f = S.frame;
  const c = S.data;
  const body = el("div", { class: "fc" });
  body.append(el("p", {}, inline(f.lede)));
  body.append(el("h2", { text: "쓸 수 있는 것" }), el("ul", {}, f.can.map((x) => el("li", {}, inline(x)))));
  if (f.keep && f.keep.length) body.append(el("h2", { text: "그대로 써야 하는 것" }), el("ul", {}, f.keep.map((x) => el("li", {}, inline(x)))));
  body.append(el("h2", { text: "고정 낱말" }), el("p", {}, inline(c.fixedWordsNote)),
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
    el("caption", { text: "알려진 함정" }),
    el("thead", {}, el("tr", {}, el("th", { scope: "col", text: "함정" }), el("th", { scope: "col", text: "설명" }), el("th", { scope: "col", text: "실제로 나오는 글" }))),
    el("tbody", {}, pits.map((p) => el("tr", {},
      el("th", { scope: "row" }, inline(p.title), p.case ? [el("br"), tryButton(p.title, p.frame, p.sample, p.case.edits)] : null),
      el("td", {}, inline(p.text)),
      outcomeCell(p.outcome))))));
  body.append(el("p", { class: "why" }, "작업실은 횟수 비교에만 조판자 주를 답니다(설계 7.3절). 통과했다고 나와도 위의 함정에 걸리지 않았는지 보십시오."));
  $("frame-card-body").replaceChildren(body);
}

// 틀과 견본을 고른다. 넣어 보는 중이었으면 그 입력은 버린다(저장하지 않는다). fresh 이면 저장된 원고 대신 견본을 싣는다.
function selectFrame(frameId, sampleId, opts = {}) {
  if (S.trial) { S.trial = null; clearTimeout(draftTimer); }
  else if (S.frame && S.sample && !opts.noSave) saveDraft();
  S.frame = frameById(frameId) || S.data.frames[0];
  S.sample = sampleOf(S.frame, sampleId);
  applyFrameKind();
  const key = draftKey();
  const b = readBook();
  const stored = validDraft(b.drafts[key]) ? b.drafts[key] : null;
  if (stored && !opts.fresh) {
    loadFiles(stored.files);
    $("request").value = stored.request || "";
    S.replaceWhy = null;
  } else {
    loadFiles(sampleFiles(S.frame, S.sample));
    if (!opts.keepRequest) $("request").value = "";
    S.replaceWhy = stored ? "견본으로 바꾸기 전의 원고" : null;
  }
  S.seen[key] = stored;
  S.dirty = false;
  S.printed = null;
  S.previous = null;
  S.revision = null;
  renderRevision();
  renderImpressions();
  $("frame-name").textContent = S.frame.title + (S.frame.samples.length > 1 ? ` (${S.sample.title})` : "");
  renderSampleList();
  renderCard();
  clearProof();
  setVerdict(NOT_YET);
  updateScope(null);
  updateButtons();
  renderTrialBar();
  renderHistory();
  // 넣어 보는 틀로는 자리를 옮기지 않는다. 새로 고치면 넣기 전의 틀이 열린다.
  if (!opts.trial) { const b2 = readBook(); b2.frame = S.frame.id; b2.sample = S.sample.id; writeBook(b2); }
}

function tryCase(label, frameId, sampleId, edits) {
  startTrial(frameId, sampleId, () => sampleFiles(frameById(frameId), sampleOf(frameById(frameId), sampleId), edits), label);
  toast(triedText(label));
  showTried(sampleFiles(frameById(frameId), sampleOf(frameById(frameId), sampleId)), "feature");
}

// 넣어 본 입력이 견본(base)과 처음 달라지는 줄에 띠를 긋고 그 칸을 화면에 들인다. 카드는 접고(펼친 카드는 두 화면이 넘는다) 초점은 다음에
// 누를 [찍기]에 둔다. 칸에 두면 쪽을 내리려고 누른 빈칸 하나가 넣어 본 글을 내 원고로 만든다
function showTried(base, fallback) {
  $("frame-card").open = false;
  const now = currentFiles();
  let at = { role: fallback, line: 0 };
  for (const r of base ? ROLES : []) {
    const a = base[r].text.split("\n"), b = now[r].text.split("\n");
    const i = b.findIndex((l, n) => l !== a[n]);
    if (i >= 0 && !ta(r).readOnly) { at = { role: r, line: i + 1 }; break; }
  }
  dimLines();
  if (at.line) lightLine(at.role, at.line);
  bringLine(at.role, at.line || 1);
  $("btn-print").focus({ preventScroll: true });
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

// 판정 줄의 항목이 가리키는 자리(설계 3.4절): 그 명령의 교정지에서 그 라벨이 처음 나오는 줄. 검사가 멈춘 판이면 판정이 옮겨 적은
// "오류: " 줄이다(그 앞에 닫힘 검사의 오류가 있을 수 있다). showRuns 가 같은 id 를 단다
const LABEL_ID = { 오류: "error", 충돌: "conflict" };
const firstOf = (kind, label) => `run-${kind}-${LABEL_ID[label]}`;
const OPEN_QS = /^사람이 답해야 하는 질문 (\d+)개/m, OPEN_ID = "run-questions-open";   // 그 앞에는 묻지 않는 변이의 목록이 한두 화면 있다

function verdictParts(run, kind) {
  if (run.crash) return [{ t: "결과: 검사기가 멈췄습니다", spot: true }];
  const err = lineStarting(run.stdout, "오류: ");
  if (kind === "diff") {
    const line = lineStarting(run.stdout, "판정: ");
    if (line) return [{ t: "판정", spot: run.exit !== 0, to: `run-${kind}` }, { t: line.slice(2), spot: run.exit !== 0 }];
  }
  if (kind === "questions") {
    const m = OPEN_QS.exec(run.stdout);
    if (m) return [{ t: `질문 ${m[1]}개`, to: OPEN_ID }];
  }
  const res = lineStarting(run.stdout, "결과: ");
  if (res) {
    const word = res.slice(4).split(".")[0].trim();
    const n = countLabels(run.stdout);
    const parts = [{ t: `결과: ${word}`, spot: run.exit !== 0 }];
    for (const l of ["오류", "충돌"]) parts.push({ t: " · " }, { t: `${l} ${n[l]}`, spot: n[l] > 0, to: n[l] > 0 ? firstOf(kind, l) : null });
    return parts;
  }
  if (err) {   // 읽지 못한 원고(종료 2): 첫 오류의 글. 오류가 여럿이면 몇 곳인지도 적는다(멈추기 전에 찍은 닫힘 검사의 오류까지)
    const n = ((run.result || {}).diagnostics || []).filter((d) => d.label === "오류").length;
    return [{ t: "오류", spot: true, to: firstOf(kind, "오류") }, { t: err.slice(2), spot: true }, ...(n > 1 ? [{ t: ` · 오류 모두 ${n}곳` }] : [])];
  }
  if (run.exit !== 0) return [{ t: `종료 코드 ${run.exit}`, spot: true }];
  return [{ t: "끝났습니다" }];
}

// 아직 찍지 않은 판정 줄은 영수증이 아니다(결정 271): 종이 없이 출력구만 있다(.blank). 결과나 거절이 오면 종이가 된다.
const NOT_YET = "아직 찍지 않았습니다.";

function setVerdict(parts) {
  const v = $("verdict");
  unfeed();   // 돌던 영수증의 움직임은 거둔다. 새 결과이면 revealVerdict 가 다시 낸다(결정 271)
  v.classList.toggle("blank", parts === NOT_YET);
  if (typeof parts === "string") { v.textContent = parts; return; }
  v.replaceChildren(...parts.map((p) => {
    const word = p.spot ? el("span", { class: "lab spot", text: p.t }) : p.t;
    return p.to ? el("a", { href: "#" + p.to }, word) : word;
  }));
}

function updateScope(checkRun) {
  const sc = $("scope");
  const limit = `상한 ${S.maxStates}`;
  if (isVocabFrame()) {
    // 이 틀은 기능을 검사하지 않으므로 범위까지 확인했다는 말을 하지 않는다.
    sc.textContent = `checked up to — (이 틀은 기능을 검사하지 않습니다) · ${limit}`;
  } else if (checkRun === "stale") {
    sc.textContent = `checked up to — (찍은 뒤 바뀜) · ${limit}`;
  } else if (checkRun && checkRun.exit === 0) {
    const w = /범위 ([^:\s]+):/.exec(checkRun.stdout);
    const st = /도달 가능한 상태 (\d+)개/.exec(checkRun.stdout);
    sc.replaceChildren("checked up to ", el("b", { text: w ? w[1] : "?" }), ` · 상태 ${st ? st[1] : "?"} · ${limit}`);
  } else if (checkRun) {
    sc.textContent = `checked up to — (통과 전) · ${limit}`;
  } else {
    sc.textContent = `checked up to — · ${limit}`;
  }
}

// 결과의 진단 가운데 종류 코드가 code 인 것이 있는가. 조판자 주는 출력의 글자가 아니라 코드로 고른다(설계 4절).
function hasCode(run, code) {
  const res = run.result;
  return Boolean(res && (res.diagnostics || []).some((d) => d.code === code));
}

function notesFor(run, kind) {
  const out = [];
  if (run.crash) {
    out.push(`검사기가 이 원고를 읽다가 멈췄습니다 (${run.crash.exception}, ${run.crash.function}). 검사기가 메시지를 달지 못한 예외라 교정지에는 아무 글도 없고 종료 코드는 3입니다(터미널에서는 파이썬의 예외 보고와 종료 코드 1입니다). 흔한 까닭은 틀 카드의 "쓸 수 없는 것"에 있습니다.`);
  }
  if (hasCode(run, "truncated")) {
    out.push(`이 작업실은 상태 ${S.maxStates}개까지만 탐색합니다. 더 큰 범위는 터미널에서 --max-states 를 주고 돌리시면 됩니다.`);
  }
  if (hasCode(run, "vacuous")) {
    out.push("공허함은 범위 안에서 그 행에 닿는 시나리오가 없다는 뜻입니다. 범위는 모든 행이 쓰이도록 골라야 합니다.");
  }
  if (hasCode(run, "vocabulary-not-found")) {   // 검사기는 이름을 찾은 줄(uses)을 가리키지만 고칠 곳은 어휘 칸의 첫 줄일 때가 많다
    out.push((isVocabFrame() ? "뼈대의 uses 는 어휘 칸 첫 줄의 이름을 따릅니다." : "기능의 uses 에 적은 이름은 어휘 칸 첫 줄의 이름과 같아야 합니다.")
      + " 어휘 칸의 첫 줄이 vocabulary <이름> 으로 시작하는지 보십시오.");
  }
  // 횟수 비교(설계 7.3절의 3, 6단계 조건 2): 검사기의 주의 줄과 함께 책의 말을 단다. 문장이나 행마다 하나다(같은 글은 uniqNotes 가 하나로 줄인다).
  for (const d of diagnosticsOf(run, "count-over-cap")) {
    // 주의의 꼴(params 의 form)마다 싣는 값이 다르므로(횟수끼리의 비교에는 수가 없다) 까닭은 주의 줄에 맡긴다. does 와 emits 칸은 행이다
    const p = d.params || {};
    const what = p.form === "cell" ? "이 행" : "이 문장";
    out.push(`${p.where || what}: ${what}의 통과는 믿을 수 없습니다. 까닭은 교정지의 주의 줄에 있습니다.`);
  }
  if (isVocabFrame() && kind === "check" && !run.crash) {
    const rd = vocabReading(run);
    out.push(`이 교정지는 작업실이 댄 뼈대(${S.frame.skeleton.name})와 함께 돌린 것입니다.`
      + (rd.own ? " 기능 쪽의 오류(없는 lifecycle 절, 머물 수 있다고 선언하지 않은 상태, 벗어나게 해 줄 타이머)는 뼈대의 것이고 어휘의 잘못이 아닙니다." : ""));
    if (run.exit === 2 && rd.own && !rd.others.length) {   // 어휘에 one of 필드가 없으면 검사기가 뼈대의 없는 표에서 멈춘다(goethe-lang C-81)
      out.push("검사기가 뼈대에 표가 없다며 여기서 멈췄습니다. 뼈대에는 표를 적을 수 없으니, 상태를 적는 one of 필드를 어휘에 하나 적고 다시 찍어 보십시오. 그러면 검사기가 그 필드를 생애 주기로 삼고 끝까지 읽습니다.");
    }
    if (rd.kind === "odd") {
      out.push("뼈대가 예상과 다르게 돌았습니다. 어휘와 범위가 읽혔는지 이 결과로는 말할 수 없습니다. 교정지의 글을 직접 읽어 주십시오.");
    }
    if (run.result && (run.result.errors || []).some((d) => d.code === "world-field" && /생애 주기의 상태라/.test(d.message))) {
      out.push("뼈대에는 표가 없어서 검사기가 어휘에서 처음 나오는 one of 필드를 생애 주기의 상태로 봅니다. 기능이 다룰 엔티티를 어휘의 맨 앞에 두고 다시 찍어 보십시오.");
    }
    if (hasCode(run, "sub-no-since") || hasCode(run, "sub-unknown-basis") || hasCode(run, "no-basis")) {
      out.push("결과가 타입의 한계를 넘을 수 있는 정의의 since 근거는 기능의 문장을 가리켜야 합니다. 이 틀에는 기능이 없어 근거가 맞는지 확인할 수 없습니다. 다른 기능의 문장을 적으면 오류는 없어지지만, 검사기는 그 문장이 있는지 보지 않습니다(틀 카드의 \"알려진 한계\").");
    }
  }
  if (S.frame.id !== "order" && /주문/.test(run.stdout)) {
    out.push("출력에 남는 \"주문\" 낱말은 검사기의 주문 도메인에서 온 것입니다. 이 틀에서는 청탁한 대상으로 읽으십시오.");
  }
  if (kind === "diff" || kind === "revision") out.push(...diffNotes(run, kind));
  if (hasCode(run, "bad-arguments")) {
    out.push("검사기가 명령의 인자를 받지 못했습니다. 파일 이름에 공백이나 특수한 글자가 없는지 보십시오.");
  }
  return out;
}

// 조판자 주는 글이거나 {t, spot} 이다. spot 이면 별색으로 띄운다(예: "지금 원고에서 예시가 바뀌었습니다").
const noteText = (n) => (typeof n === "string" ? n : n.t);
const noteNode = (n) => el("p", typeof n === "string" || !n.spot ? {} : { class: "spot" }, el("span", { class: "tag", text: "조판자 주" }), noteText(n));
const uniqNotes = (list) => list.filter((n, i, a) => a.findIndex((m) => noteText(m) === noteText(n)) === i);

function setNotes(list) {
  const box = $("notes");
  box.hidden = list.length === 0;
  box.replaceChildren(...list.map(noteNode));
}

// ───────────────────────── 의미 diff 의 꼴과 조판자 주 ─────────────────────────
//
// [직전 판과 견주기]와 교정 내역은 같은 꼴의 작업을 맡긴다. 지금 원고는 작업 폴더의 맨 위에, 직전 판(쇄)의 세 파일은 하위
// 폴더 하나에 둔다(press/runner.py 가 한 단계의 하위 폴더를 받는다). diff 에 --world 를 주지 않으면 검사기가 진술마다 제
// 폴더의 어휘와 small.world 를 읽으므로, 두 폴더의 범위 파일은 그 이름으로 놓는다. 사람의 범위 파일 이름이 다르면 교정지에는
// small.world 로 찍히고, 조판자 주가 그렇다고 알린다(결정 87의 3의 2). 검사기는 고치지 않는다.

const DIFF_WORLD = "small.world";
const WEAKENED = ["statement-removed", "requires-lowered", "deadline-extended", "impossible-removed", "statement-moved-out", "inputs-removed", "state-field-removed"];
const EXAMPLE_TEXT = ["statement-removed", "statement-added", "statement-changed", "clause-changed", "statement-moved", "statement-moved-in", "statement-moved-out"];

function diffJob(base, f, folder) {
  const files = { [f.vocab.name]: f.vocab.text, [DIFF_WORLD]: f.world.text, [f.feature.name]: f.feature.text };
  files[`${folder}/${base.vocab.name}`] = base.vocab.text;
  files[`${folder}/${DIFF_WORLD}`] = base.world.text;
  files[`${folder}/${base.feature.name}`] = base.feature.text;
  const argv = ["diff", `${folder}/${base.feature.name}`, f.feature.name, "--max-states", String(S.maxStates)];
  return { files, argv, folder, worlds: [base.world.name, f.world.name] };
}

function diagnosticsOf(run, code) {
  const res = run.result;
  return res ? (res.diagnostics || []).filter((d) => d.code === code) : [];
}

const listOf = (s) => String(s || "").split(",").map((x) => x.trim()).filter(Boolean);
const restingOf = (run) => diagnosticsOf(run, "clause-changed").filter((x) => (x.params || {}).clause === "resting").map((x) => [listOf(x.params.before), listOf(x.params.after)]);

function diffNotes(run, kind) {
  const out = [];
  const folder = diffFolder(run);
  const who = kind === "revision" ? "직전 쇄" : "직전 판";
  out.push(`${who}${kind === "revision" ? "는" : "은"} 그 판의 어휘와 범위로, 지금 원고는 지금의 어휘와 범위로 돌았습니다. 작업실은 ${who}의 세 파일을 작업 안의 폴더 ${folder}/ 에 따로 싣고 diff 에 범위를 주지 않습니다.`);
  const worlds = (run.worlds || []).filter((w, i, a) => w && w !== DIFF_WORLD && a.indexOf(w) === i);
  if (worlds.length) {
    out.push(`범위 파일의 이름(${worlds.join(", ")})은 이 교정지에 ${DIFF_WORLD} 로 찍힙니다. diff 는 범위를 주지 않으면 폴더마다 ${DIFF_WORLD} 를 읽으므로 작업실이 두 판의 범위 파일을 그 이름으로 놓았습니다. 원고와 내려받는 파일의 이름은 그대로입니다.`);
  }
  if (WEAKENED.some((c) => diagnosticsOf(run, c).length)) {
    // 바꾼 쪽은 늘 지금 원고다. "이 쇄"라고 하면 화면에 보이는 하나뿐인 쇄, 곧 견준 앞의 쇄로 읽힌다(PG-23)
    out.push({ t: "지금 원고에서 진술의 보증이 약해졌습니다(별색의 약화 줄). 검사를 통과하려고 진술을 약하게 고친 것이 아닌지 보십시오. 사람의 재승인이 필요합니다.", spot: true });
  }
  for (const d of diagnosticsOf(run, "clause-changed").filter((x) => (x.params || {}).clause === "resting")) {
    const before = listOf(d.params.before);
    const after = listOf(d.params.after);
    const wider = after.length > before.length && before.every((x) => after.includes(x));
    out.push(`머물 수 있는 상태(resting)를 ${wider ? "넓혔습니다" : "바꿨습니다"}: ${d.params.before || "없음"} → ${d.params.after || "없음"}. 검사기는 이것을 약화가 아니라 '변경'으로 적습니다. ${wider ? "넓힌 상태에 머문 채 끝나는 시나리오를 검사기가 더는 잡지 않으니" : "머물 수 있는 상태가 달라지면 검사기가 잡는 시나리오도 달라지니"} 까닭을 확인하십시오.`);
  }
  const res = run.result;
  const examples = res ? (res.diagnostics || []).filter((d) => EXAMPLE_TEXT.includes(d.code) && (d.location || {}).section === "examples") : [];
  if (examples.length) {
    const ids = [...new Set(examples.map((d) => (d.params || {}).id).filter(Boolean))];
    out.push({ t: `지금 원고에서 예시가 바뀌었습니다${ids.length ? ` (${ids.join(", ")})` : ""}. 예시는 사람이 답한 것입니다. AI가 돌려준 원고라면 예시를 고치지 말라고 다시 청하십시오.`, spot: true });
  }
  return out;
}

let toastTimer = null, toastOff = null;
// 앞말의 받침에 맞는 조사(을/를, 이/가). 앞말이 한글로 끝나지 않으면 둘을 다 적는다
function josa(word, closed, open) {
  const c = word.charCodeAt(word.length - 1) - 0xac00;
  if (!(c >= 0 && c <= 11171)) return `${closed}(${open})`;
  return c % 28 ? closed : open;
}

// 알림은 면주 아래에 뜬다(책의 적재 표시와 같은 자리). 단추가 어디에 있든 화면 안이다. 8초 뒤에 지우고, keep 이면(거절) 다음에 누를 때까지 둔다
function toast(text, opts = {}) {
  const t = $("toast");
  const clear = () => { t.textContent = ""; toastOff = null; };
  t.replaceChildren(opts.silent ? el("span", { "aria-hidden": "true", text }) : text);
  clearTimeout(toastTimer);
  if (toastOff) removeEventListener("click", toastOff, true);
  toastOff = null;
  if (opts.keep) { toastOff = clear; addEventListener("click", clear, { capture: true, once: true }); }
  else toastTimer = setTimeout(clear, 8000);
}

const KIND_TEXT = { check: "검사 중입니다…", questions: "질문을 뽑는 중입니다…", diff: "직전 판과 견주는 중입니다…", revision: "교정 내역을 내는 중입니다(직전 쇄와 견줌)…" };

// 진행을 소리로 알리는 자리(#busy-aloud). 보이는 표시창은 변이의 수가 자꾸 바뀌고 감춰지기도 해서 알리는 자리로 쓰지 않는다. 금방
// 끝나는 검사에서는 판정만 들리도록 0.6초 넘게 이어진 상태만 적는다
let aloudTimer = null, aloudText = "";
function sayBusy(text) {
  if (text === aloudText) return;
  aloudText = text;
  clearTimeout(aloudTimer);
  if (!text) $("busy-aloud").textContent = "";
  else aloudTimer = setTimeout(() => { $("busy-aloud").textContent = text; }, 600);
}

// 진행 줄과 [그만두기]와 교정지의 aria-busy 는 작업의 약속이 아니라 엔진의 상태에서 정한다.
// 그래야 대기열의 작업이 바뀌거나 앞 작업이 끊겨도 도는 작업의 [그만두기]가 사라지지 않는다.
function refreshBusy() {
  const e = S.engine;
  const b = $("busy");
  let text = null;
  let stop = false;
  let idle = false;   // 아직 받지 않은 검사기의 안내: 일이 도는 것이 아니므로 표시등을 켜지 않는다(결정 271)
  if (e && e.state === "loading") {
    text = e.info ? "검사기를 다시 띄우는 중입니다…" : e.had ? "검사기를 여는 중입니다…" : "검사기를 받는 중입니다 (약 6MB, 처음 한 번)…";
    stop = e.loadSlow;
  } else if (e && e.current) {
    text = KIND_TEXT[e.current.job.kind] || "검사 중입니다…";
    stop = e.current.slowShown;
    if (stop && e.current.job.kind !== "revision") text = "아직 탐색하고 있습니다.";   // 교정 내역은 저절로 돈다. 맡긴 일이 도는 줄 알고 그만두지 않게 제 글을 그대로 둔다(PG-24)
  } else if (e && e.pending) {
    text = "앞 작업이 끝나기를 기다리는 중입니다…";
  } else if (e && e.state === "failed") {
    text = `${e.quit ? QUIT : "검사기를 받지 못했습니다"}. [찍기]를 누르면 다시 받습니다.`;
    idle = true;
  } else if (S.lazyNote && e && e.state === "idle") {
    text = "검사기는 처음 [찍기]를 누를 때 받습니다 (약 6MB).";
    idle = true;
  }
  b.hidden = !text;
  b.classList.toggle("idle", idle);
  const pr = e && e.current && e.current.progress;
  $("busy-text").textContent = text ? text + (pr ? ` 변이 ${pr.done} / ${pr.total}` : "") : "";
  sayBusy(text || "");
  const held = document.activeElement === $("btn-stop");
  $("btn-stop").hidden = !stop;
  if (held && !stop) ($("btn-questions").disabled ? $("btn-print") : $("btn-questions")).focus({ preventScroll: true });
  // 다시 내는 곳만 흐려진다. 교정 내역의 diff 가 도는 동안 교정지는 그대로다
  const kinds = e ? [e.current, e.pending].filter(Boolean).map((j) => j.job.kind) : [];
  for (const [id, on] of [["proof", kinds.some((k) => k !== "revision")], ["revisions", kinds.includes("revision")]]) {
    if (on) $(id).setAttribute("aria-busy", "true");
    else $(id).removeAttribute("aria-busy");
  }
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

// 진단의 파일이 놓인 칸. diff 는 지금 원고의 범위 파일을 small.world 라는 이름으로 돌린다(diffJob). 직전 판의 폴더에 든 파일은 칸이 없다
function roleOf(run, f, file) {
  return ROLES.find((r) => f[r].name === file) || (run.worlds && file === DIFF_WORLD ? "world" : null);
}

// 문제 줄 끝의 자리표("기능 24번째 줄"). 검사기가 결과의 진단에 실은 자리(파일과 줄)를, 그 진단의 글이 찍힌 줄에 잇는다.
// 진단은 대개 찍힌 차례로 실리지만 뒤바뀌는 곳이 있어(건너뛴 걸음의 주의와 그 예시의 충돌), 이미 이은 줄만 빼고 처음부터 찾는다.
// 검사를 멈추게 한 오류(errors)도 diagnostics 안에 있다.
// 글은 data-at 이고 CSS 가 그리므로 교정지의 글(textContent)은 검사기의 출력 그대로다
function placesOf(run, lines, f) {
  const at = new Map(), used = new Set();
  if (!f || !run.result) return at;
  for (const d of run.result.diagnostics || []) {
    const loc = d.location || {}, message = (d.message || "").split("\n")[0];
    const role = roleOf(run, f, loc.file);
    if (d.severity === "note" || !message) continue;
    const i = lines.findIndex((l, n) => !used.has(n) && l.includes(message) && (!d.label || l.includes(d.label)));
    if (i < 0) continue;
    used.add(i);
    if (role && Number.isInteger(loc.line) && loc.line > 0 && !(isVocabFrame() && role === "feature")) at.set(i, { role, line: loc.line });
  }
  return at;
}

function placeLink(at, f) {
  const text = `${ROLE_NAME[at.role]} ${at.line}번째 줄`;
  const a = el("a", { class: "at", href: "#f-" + at.role, "data-at": text, "aria-label": `${text}로` });
  a.addEventListener("click", (ev) => {
    ev.preventDefault();
    if (currentFiles()[at.role].text !== f[at.role].text) toast("찍은 뒤에 이 칸을 고쳐서 줄이 어긋날 수 있습니다.");
    selectLine(at.role, at.line);
  });
  return a;
}

function lineSpan(line, changed, link) {
  const weak = /^ *약화  /.test(line);   // 보증의 약화는 줄 전체를 별색으로 보인다(설계 7.4절의 교정 내역)
  const span = el("span", { class: "l" + (changed ? " chg" : "") + (weak ? " weak" : "") });
  const h = hangOf(line);
  if (h) span.style.setProperty("--h", h + "px");
  const end = link && line.endsWith("\n") ? "\n" : "";
  const text = end ? line.slice(0, -1) : line;
  const m = LABEL_LINE.exec(text) || /^()(오류)(: )/.exec(text);
  if (m) {
    span.append(m[1], el("span", { class: "lab", text: m[2] }), text.slice(m[1].length + m[2].length));
  } else {
    span.append(text);
  }
  if (link) span.append(link, end);
  return span;
}

// 셸에 그대로 붙여 넣어도 같은 인자가 되게 따옴표를 친다(POSIX sh 의 작은따옴표).
function shq(a) {
  return /^[\p{L}\p{N}_.\/:,+@%-][\p{L}\p{N}_.\/=:,+@%-]*$/u.test(a) ? a : "'" + a.replace(/'/g, "'\\''") + "'";
}
const cmdLine = (argv) => argv.map(shq).join(" ");

function renderRun(run, kind, prevRun, skeleton, f) {
  const lines = splitLines(run.stdout);
  const marks = prevRun ? lcsMarks(splitLines(prevRun.stdout).map((s) => s.replace(/\n$/, "")), lines.map((s) => s.replace(/\n$/, ""))) : lines.map(() => false);
  const secs = run.ms < 1000 ? `${Math.round(run.ms)}ms` : `${(run.ms / 1000).toFixed(1)}초`;
  const places = placesOf(run, lines, f);
  const pre = el("pre", { class: "out", lang: "ko", translate: "no", "data-kind": kind, "data-exit": String(run.exit) },
    lines.map((l, i) => lineSpan(l, marks[i], places.has(i) ? placeLink(places.get(i), f) : null)));
  const fig = el("figure", { class: "run", "data-kind": kind },
    el("figcaption", { text: `$ python3 goethe.py ${cmdLine(run.argv)}  · 종료 ${run.exit} · ${secs}` }), pre);
  if (run.stderr) fig.append(el("pre", { class: "err", lang: "en", text: run.stderr }));
  if (kind === "diff" || kind === "revision") fig.append(el("p", { class: "runnote", text: diffRunNote(run, kind) }));
  if (skeleton) fig.append(el("p", { class: "runnote", text: `${run.argv[1]}: 작업실이 댄 뼈대입니다. 사람이 쓴 기능이 아니고 내려받은 원고에는 없습니다.` }));
  return fig;
}

const diffFolder = (run) => String(run.argv[1] || "").split("/")[0];

function diffRunNote(run, kind) {
  const folder = diffFolder(run);
  return `${folder}/: ${kind === "revision" ? `${folder}의` : "직전에 찍은 판의"} 세 파일(어휘, 범위, 기능)을 실은 작업실 안의 폴더입니다. 두 판의 범위 파일은 ${DIFF_WORLD} 라는 이름으로 놓입니다. 내려받은 원고에는 없습니다.`;
}

function clearProof() {
  S.shown = [];
  S.judged = null;
  S.said = null;
  S.marks = null;
  S.spot = null;
  renderSpot();
  $("runs").replaceChildren();
  setNotes([]);
  $("btn-copy-proof").disabled = true;
}

function showRuns(entries) {
  const at = window.scrollY;
  S.shown = entries;
  $("runs").replaceChildren(...entries.map((e) => renderRun(e.run, e.kind, e.prev, e.skeleton, e.files || (S.printed && S.printed.files))));
  for (const kind of new Set(entries.map((e) => e.kind))) {
    const fig = [...$("runs").children].filter((x) => x.dataset.kind === kind).pop();
    fig.id = "run-" + kind;
    for (const l of Object.keys(LABEL_ID)) {
      const labs = [...fig.querySelectorAll("pre.out .lab")].filter((x) => x.textContent === l);
      const lab = labs.find((x) => x.parentElement.textContent.startsWith(l + ": ")) || labs[0];
      if (lab) lab.parentElement.id = firstOf(kind, l);
    }
    const open = kind === "questions" && [...fig.querySelectorAll("pre.out .l")].find((x) => OPEN_QS.test(x.textContent));
    if (open) open.id = OPEN_ID;
  }
  $("btn-copy-proof").disabled = entries.length === 0;
  showNotes();
  S.from += window.scrollY - at;   // 교정지가 늘거나 줄어 브라우저가 쪽을 옮긴 몫은 사람이 옮겨 간 것이 아니다(revealVerdict)
}

// 실린 결과의 조판자 주에 작업실의 말을 잇는다. 뒤에 맡긴 작업이 끊기거나 실패해도 남은 결과의 주는 지우지 않는다
function showNotes() { setNotes(uniqNotes(S.shown.flatMap((e) => notesFor(e.run, e.kind))).concat(S.extraNotes || [])); }

// 이 결과가 지금 원고가 아니라 고치기 전에 찍은 판의 것인가
function isOld(e) {
  const f = e.files || (S.printed && S.printed.files);
  return Boolean(f) && !sameFiles(f, currentFiles());
}

// 옮겨 적은 글은 화면의 알림에서 떨어지므로, 옛 판의 결과라는 말을 글 안에도 적는다
function proofText() {
  return S.shown.map((e) => (!isOld(e) ? "" : e.kind === "diff" ? "# 견준 뒤에 원고를 고쳤다. 아래는 고치기 전의 원고를 견준 결과다.\n"
    : "# 찍은 뒤에 원고를 고쳤다. 아래는 고치기 전에 찍은 판의 결과다.\n")
    + (e.kind === "diff" ? `# ${diffFolder(e.run)}/: 직전에 찍은 판의 세 파일을 실은 폴더다(작업실 안에만 있다). 두 판의 범위 파일은 ${DIFF_WORLD} 라는 이름으로 놓인다.\n` : "")
    + (e.skeleton ? `# ${e.run.argv[1]}: 작업실이 댄 뼈대다(사람이 쓴 기능이 아니다). 기능 쪽의 오류는 뼈대의 것이다.\n` : "")
    + `$ python3 goethe.py ${cmdLine(e.run.argv)}\n${e.run.stdout}${e.run.stderr}(종료 코드 ${e.run.exit})\n`
    + (e.run.crash ? `[조판자 주] 검사기가 이 원고를 읽다가 멈췄습니다 (${e.run.crash.exception}, ${e.run.crash.function}).\n` : "")).join("\n");
}

// ───────────────────────── 틀린 자리 ─────────────────────────
//
// 검사기가 결과의 진단에 실은 자리(location 의 file, line, statement)로 원문 칸의 틀린 줄을 가리킨다(설계 3.5절,
// 10절 2단계의 조건 6. 편집기가 들어오기 전까지는 <textarea> 의 그 줄에 띠를 긋고, [그 줄로]가 그 줄을 고른다). 멈추게 한 오류
// (errors)를 먼저 보고, 없으면 심각도가 error 인 첫 진단을 본다. 자리의 파일 이름이 세 칸의 이름과 같을
// 때만 가리킨다(diff 의 직전 판처럼 칸에 없는 파일은 가리키지 않는다). 줄이 없으면 "어딘가"라고 적는다(설계 4절).

const ROLE_OF = { vocabulary: "vocab", world: "world", feature: "feature" };

function spotOf(run, f) {
  const res = run.result;
  if (!res) return null;
  const pool = [...(res.errors || []), ...(res.diagnostics || []).filter((d) => d.severity === "error")];
  for (const d of pool) {
    const at = d.location || {};
    const role = roleOf(run, f, at.file);
    if (!role) continue;
    if (isVocabFrame() && role === "feature") continue;   // 뼈대는 사람이 고칠 수 없다
    return { role, line: Number.isInteger(at.line) && at.line > 0 ? at.line : null, statement: at.statement || null,
      code: d.code, files: f };
  }
  return null;
}

function spotText(sp) {
  const where = `${ROLE_NAME[sp.role]} 파일 ${sp.files[sp.role].name}`;
  if (sp.line) return `${where}의 ${sp.line}번째 줄`;
  if (sp.statement) return `${where}의 문장 ${sp.statement} 어딘가 (검사기가 줄을 알리지 않습니다)`;
  return `${where} 어딘가 (검사기가 줄을 알리지 않습니다)`;
}

// 원문 칸 role 의 line 번째 줄에 띠를 긋고 칸 안에서 그 줄까지 굴린다. 쪽은 굴리지 않는다(판정 줄이 화면에 남게). 초점과 고름도 옮기지
// 않는다: 줄 전체가 골라진 채로 자판을 치면 그 줄이 지워진다(PG-22). 줄 높이가 고정이고 줄을 접지 않으므로 띠는 칸의 바탕으로 그린다(workshop.css 의 textarea.src.lit)
function lightLine(role, line) {
  for (const r of ROLES) if (r !== role) ta(r).classList.remove("lit");
  const t = ta(role);
  const lh = parseFloat(getComputedStyle(t).lineHeight) || 21;
  t.style.setProperty("--lit", `${(line - 1) * lh}px`);
  t.classList.add("lit");
  t.scrollTop = Math.max(0, (line - 1) * lh - t.clientHeight / 3);
  t.scrollLeft = 0;
}

function dimLines() { for (const r of ROLES) ta(r).classList.remove("lit"); }

// [그 줄로]와 교정지의 자리표: 그 줄로 가서 고른다. 사람이 청했을 때만 부른다
function selectLine(role, line) {
  const t = ta(role);
  const v = t.value;
  let start = 0;
  for (let i = 1; i < line; i++) {
    const k = v.indexOf("\n", start);
    if (k < 0) return false;
    start = k + 1;
  }
  let end = v.indexOf("\n", start);
  if (end < 0) end = v.length;
  lightLine(role, line);
  bringLine(role, line);
  t.focus({ preventScroll: true });
  t.setSelectionRange(start, end);
  return true;
}

// 띠를 그은 줄이 면주(와 그 아래의 알림) 아래, 붙은 단추 줄 위에 보이게 쪽을 굴린다. 칸이 창에 들면 칸을 통째로 들이고, 창이 칸보다 낮으면(전화기를
// 눕혔을 때) 칸의 끝이 아니라 그 줄에 맞춘다
function bringLine(role, line) {
  const t = ta(role);
  t.scrollIntoView({ block: "nearest" });
  const cs = getComputedStyle(t);
  const lh = parseFloat(cs.lineHeight) || 21;
  const y = t.getBoundingClientRect().top + parseFloat(cs.paddingTop) + (line - 1) * lh - t.scrollTop;
  const from = Math.max(document.querySelector(".runhead").getBoundingClientRect().bottom, $("toast").textContent ? $("toast").getBoundingClientRect().bottom : 0) + lh;
  const to = Math.min($("bar").getBoundingClientRect().top, window.innerHeight) - 2 * lh;
  const by = y < from ? y - from : y > to ? Math.min(y - to, y - from) : 0;
  if (by) window.scrollBy({ top: by, behavior: "instant" });
}

function renderSpot() {
  const box = $("spot");
  const sp = S.spot;
  const fresh = sp && sameFiles(sp.files, currentFiles());
  box.hidden = !fresh;
  if (!fresh) { box.replaceChildren(); return; }
  const kids = ["틀린 자리: ", spotText(sp)];
  if (sp.line) {
    const b = el("button", { type: "button", class: "small", text: "그 줄로" });
    b.addEventListener("click", () => selectLine(sp.role, sp.line));
    kids.push(" ", b);
  }
  box.replaceChildren(...kids);
}

// 찍은 판의 틀린 자리를 적고, 줄이 있으면 원문 칸의 그 줄에 띠를 긋는다. 맡긴 뒤에 원고를 고쳤으면 그 줄 번호는 지금의
// 글과 맞지 않으므로 긋지 않는다(자리 줄도 renderSpot 이 감춘다). keepOld 면 이 결과에 가리킬 자리가 없을 때
// 앞서 적은 자리를 그대로 둔다(diff 의 오류가 칸에 없는 직전 판에서 났을 때).
function showSpot(run, f, opts = {}) {
  const sp = spotOf(run, f);
  if (!sp && opts.keepOld) return;
  S.spot = sp;
  renderSpot();
}

// 찍은 뒤 첫 오류의 줄을 원문 칸에 보인다. 그사이 원고를 고쳤으면 두지 않는다(줄이 어긋난다)
function pickSpot(f) {
  const sp = S.spot;
  if (sp && sp.line && sameFiles(sp.files, currentFiles()) && sameFiles(f, currentFiles())) lightLine(sp.role, sp.line);
}

// ───────────────────────── 찍기, 질문, diff ─────────────────────────

function argvFor(cmd, f) {
  return [cmd, f.feature.name, "--world", f.world.name, "--max-states", String(S.maxStates)];
}

// 격리 실행 층(press/runner.py 의 _check_name)이 받는 이름만 맡긴다. 거기서 거절되면 작업이 통째로 실패한다.
function nameProblem(name) {
  if (!name) return "이름이 없습니다";
  if (name.startsWith(".")) return "점(.)으로 시작하는 이름은 받지 않습니다";
  if (/[\/\\\u0000]/.test(name)) return "이름에 / 나 \\ 가 들어 있습니다";
  if (new TextEncoder().encode(name).length > 200) return "이름이 너무 깁니다 (UTF-8 로 200바이트까지)";
  return null;
}

// 대소문자나 한글 자모의 조합 꼴만 다른 이름은 macOS 와 Windows 에서 같은 파일이 된다.
const nameKey = (name) => name.normalize("NFC").toLowerCase();

function checkFilesValid(f) {
  for (const r of ROLES) {
    const why = nameProblem(f[r].name);
    if (why) return `${ROLE_NAME[r]} 파일 ${f[r].name || ""}: ${why}.`;
  }
  const names = ROLES.map((r) => nameKey(f[r].name));
  if (new Set(names).size !== names.length) return "세 파일의 이름이 겹칩니다 (대소문자만 다른 것도 겹치는 것으로 봅니다).";
  return null;
}

const AUTO_QUESTIONS_MS = 3000;   // 예상이 이 안이면 [찍기]가 질문까지 이어서 뽑는다(설계 3.6절)

function estimateMs(p) {
  if (!p || !p.check || p.check.exit !== 0 || p.mutants === null || p.mutants === undefined) return null;
  const q = S.pace[draftKey()];   // 다른 틀에서 잰 것은 쓰지 않는다: 같은 견본이 앞서 무엇을 찍었느냐에 따라 이어지다 말다 한다
  return p.mutants * Math.max(q ? q.ms * p.check.ms / q.check : p.check.ms, 1);
}

function estimateLabel(ms) {
  if (ms < 1000) return "1초 미만";
  return `약 ${Math.round(ms / 1000)}초`;
}

function invalidate() {
  updateButtons();
}

// 원고 칸 왼쪽의 줄 번호. 줄 수가 바뀐 칸만 다시 쓰고, 세로 굴림은 칸을 따라간다. 표시한 줄 사이의 번호는 글 하나로 잇는다(줄마다 글을 두면
// 수 MB 의 원고에서 줄 하나를 더할 때마다 수십만 개를 다시 짓는다)
const lineNos = (from, to) => Array.from({ length: Math.max(to - from + 1, 0) }, (_, i) => `${from + i}\n`).join("");
function paintNums() {
  const f = currentFiles();
  const at = S.marks && sameFiles(S.marks.files, f) ? S.marks.at : null;   // 고친 원고에서는 줄이 어긋나므로 거둔다
  for (const r of ROLES) {
    const g = $("g-" + r);
    const n = f[r].text.split("\n").length;
    const marks = at ? [...at[r]].join() : "";
    if (g.lines !== n || g.marks !== marks) {
      g.lines = n;
      g.marks = marks;
      const bits = [];
      let next = 1;
      for (const i of (at ? [...at[r]] : []).sort((a, b) => a - b)) { bits.push(lineNos(next, i - 1), el("b", { text: String(i) }), "\n"); next = i + 1; }
      g.replaceChildren(el("span", {}, bits, lineNos(next, n)));
    }
    rollNums(r);
  }
}

function rollNums(role) { $("g-" + role).firstChild.style.transform = `translateY(${-ta(role).scrollTop}px)`; }

// 검사기가 오류나 충돌을 둔 줄들. 줄 번호에 표시한다(첫 자리에는 띠도 긋는다: pickSpot)
function marksOf(run, f) {
  const at = Object.fromEntries(ROLES.map((r) => [r, new Set()]));
  const res = run.result || {};
  for (const d of [...(res.errors || []), ...(res.diagnostics || [])]) {
    const loc = d.location || {};
    const role = roleOf(run, f, loc.file);
    if (d.severity !== "error" || !role || !Number.isInteger(loc.line) || loc.line < 1) continue;
    if (!(isVocabFrame() && role === "feature")) at[role].add(loc.line);   // 뼈대는 사람이 고칠 수 없다
  }
  return { files: f, at };
}

// 원고가 찍은 판과 다르다는 알림. 찍지 않고 견줬으면 판정 줄은 지금 원고의 것이고, 그 뒤에 더 고쳤으면 어느 쪽의 것도 아니다
const STALE = {
  printed: "원고가 찍은 판과 다릅니다. 아래의 판정과 교정지는 찍은 판의 것입니다.",
  compared: "견준 결과는 지금 원고의 것이고, 검사 결과는 찍은 판의 것입니다. 지금 원고는 아직 찍지 않았습니다.",
  moved: "견준 뒤에 원고를 더 고쳤습니다. 아래의 판정은 견준 원고의 것이고, 검사 결과는 찍은 판의 것입니다.",
};

// 찍지 않고 견준 원고를 찍은 판으로 되돌렸으면 화면도 찍은 뒤의 것으로 되돌린다. 검사기는 결정적이라 다시 돌리지 않는다
function backToPrinted(p) {
  S.judged = p.files;
  S.marks = marksOf(p.check, p.files);
  showRuns(S.shown.filter((e) => e.kind !== "diff"));
  showSpot(p.check, p.files);
  judge(printedParts(p));
}

function updateButtons() {
  paintNums();
  const f = currentFiles();
  const p = S.printed;
  const fresh = p && sameFiles(p.files, f);
  if (fresh && S.judged && !sameFiles(S.judged, f)) backToPrinted(p);
  // 찍은 뒤 원고가 바뀌었으면 판정 줄과 교정지가 누구의 것인지 밝히고, 면주의 checked up to 를 거둔다.
  const stale = Boolean(p) && !fresh;
  const judged = Boolean(S.judged) && sameFiles(S.judged, f);
  $("stale").hidden = !stale;
  $("stale").textContent = judged ? STALE.compared : p && S.judged && !sameFiles(S.judged, p.files) ? STALE.moved : STALE.printed;
  $("verdict").classList.toggle("is-stale", stale && !judged);
  updateScope(p ? (fresh ? p.check : "stale") : null);
  renderSpot();
  const box = $("revisions"), old = Boolean(S.revision) && !sameFiles(S.revision.files, f);
  if (S.revision && box.classList.contains("is-stale") !== old) holdView(() => box.classList.toggle("is-stale", old));
  const q = $("btn-questions");
  const d = $("btn-diff");
  const off = isVocabFrame();
  for (const id of ["btn-brief-chat", "btn-brief-agent"]) { $(id).disabled = off; $(id).title = off ? FRAME_OFF.brief : ""; }
  q.title = off ? FRAME_OFF.questions : "";
  if (off) {
    q.disabled = true; q.textContent = "질문 뽑기";
    d.disabled = true; d.title = FRAME_OFF.diff; d.textContent = "직전 판과 견주기";
    return;
  }
  const est = estimateMs(p);
  if (!p) { q.disabled = true; q.textContent = "질문 뽑기 · 찍은 뒤에"; }
  else if (!fresh) { q.disabled = true; q.textContent = "질문 뽑기 · 다시 찍은 뒤에"; }
  else if (p.check.exit !== 0) { q.disabled = true; q.textContent = "질문 뽑기 · 검사를 통과한 뒤에"; }
  else if (est === null) { q.disabled = true; q.textContent = "질문 뽑기 · 변이 수를 셀 수 없습니다"; }
  else { q.disabled = false; q.textContent = `질문 뽑기 · 변이 ${p.mutants}개, ${estimateLabel(est)}`; }
  const base = diffBase(f);
  d.disabled = !base.ok;
  d.title = base.why || "";
  d.textContent = "직전 판과 견주기" + (base.short ? ` · ${base.short}` : "");   // 까닭은 이름에 적는다. title 은 마우스를 올려야만 보인다
}

// 검사기가 읽은 판인가(종료 0이나 1). 오류로 읽지 못한 판과는 견줄 수 없으므로 직전 판으로 삼지 않는다: 오타를 고쳐 다시 찍으면
// 오타가 있던 판이 아니라 그 앞의 판과 견준다
const wasRead = (p) => p.check.exit < 2;

// 직전 판: 마지막으로 찍은 판이 지금 원고와 다르고 읽힌 판이면 그 판, 아니면 그 앞에 읽힌 판이다. 어휘나 범위가 바뀐 판도 견준다.
// 직전 판의 세 파일을 하위 폴더에 따로 실어 각자의 어휘와 범위로 돌리기 때문이다(PG-08a. diffJob).
function diffBase(f) {
  const p = S.printed;
  if (!p) return { ok: false, short: "찍은 뒤에", why: "아직 찍은 판이 없습니다." };
  const base = !sameFiles(p.files, f) && wasRead(p) ? p : S.previous;
  if (!base) {
    return wasRead(p) ? { ok: false, short: "원고를 고친 뒤에", why: "견줄 직전 판이 없습니다. 원고를 고친 뒤에 누르십시오." }
      : { ok: false, short: "오류를 고쳐 찍은 뒤에", why: "견줄 직전 판이 없습니다. 검사기가 읽은 판이 아직 없습니다." };
  }
  if (sameFiles(base.files, f)) return { ok: false, short: "원고를 고친 뒤에", why: "직전 판과 원고가 같습니다." };
  if (checkFilesValid(base.files)) return { ok: false, why: "직전 판의 파일 이름을 작업실이 받지 못합니다." };
  return { ok: true, base };
}

// 워커가 돌려준 오류 글에는 파이썬의 Traceback 이 들 수 있다. 화면에는 마지막 한 줄만 싣는다.
function lastLine(text) {
  const lines = String(text || "").split("\n").map((l) => l.trim()).filter((l) => l && !/^Traceback\b/.test(l) && !/^File "/.test(l));
  const last = lines.length ? lines[lines.length - 1] : "알 수 없는 오류";
  return last.length > 200 ? last.slice(0, 200) + "…" : last;
}

// 찍은 판의 판정. 질문을 뽑았으면 그 수까지, 오래 걸려 저절로 뽑지 않았으면 그렇다는 말까지 적는다
function printedParts(p) {
  const parts = checkVerdict(p.check);
  if (p.questions) return [...parts, { t: " · " }, ...verdictParts(p.questions, "questions")];
  const est = estimateMs(p);
  return est !== null && est > AUTO_QUESTIONS_MS ? [...parts, { t: " · 질문 뽑기 전" }] : parts;
}

// 결과의 판정을 적는다. 뒤에 맡긴 작업이 끊기거나 실패하면 이것으로 되돌린다(restoreVerdict)
function judge(parts) {
  S.said = parts;
  setVerdict(parts);
  sayRevision();
}

// 교정 내역에서 사람이 볼 것의 수: 약해진 보증, 직전 쇄의 범위에서만 나는 오류, 사람이 전에 답한 예시와의 충돌, 답이나 사건열이 바뀐 예시,
// 새로 머물 수 있게 된 상태(resting). 뒤의 넷은 검사를 통과한 원고에도 있고, 그때 판정은 통과라고만 말한다. 검사가 이미 말한 오류는 되풀이하지 않는다.
// 지운 예시는 검사기가 약화로 세고, 더한 예시는 사람이 질문에 답한 것이라 세지 않는다
function alarmsIn({ run, files, passed }) {
  if (run.exit > 1) return [UNDONE];
  const r = run.result || {};
  const own = (d) => d.severity === "error" && (d.location || {}).file === files.feature.name;
  const redone = (r.diagnostics || []).filter((d) => /-changed$/.test(d.code) && (d.location || {}).section === "examples").map((d) => (d.params || {}).id);
  const rests = restingOf(run).flatMap(([was, now]) => now.filter((x) => !was.includes(x)));
  const n = { 약화: countLabels(run.stdout)["약화"], 오류: passed ? (r.self_check || []).filter(own).length : 0, 충돌: (r.conflicts || []).length, "바뀐 예시": new Set(redone).size, "늘어난 resting": rests.length };
  return Object.keys(n).filter((l) => n[l]).map((l) => `${l} ${n[l]}`);
}

// 교정 내역은 면주 아래에 실려 단추를 누른 자리에서는 보이지 않는다. 판정이 말하는 원고의 것이면 판정 줄의 끝에 그리로 가는 고리와
// 그 수를 적는다. 판정 줄을 다시 짓지 않고 끝만 갈아 끼워, 나오고 있는 영수증(feed)을 거두지 않는다
const UNDONE = "견주지 못함", APART = "견주지 않음";   // 다른 기능이라 견주지 않은 것은 흠이 아니라서 별색으로 적지 않는다
function sayRevision() {
  const v = $("verdict"), rv = S.revision, was = v.querySelector(".tail");
  if (was) was.remove();
  const told = !rv ? [] : rv.run ? alarmsIn(rv) : rv.error ? [UNDONE] : rv.tail ? [rv.tail] : [];
  if (!S.said || !rv || (!rv.run && !told.length) || !sameFiles(rv.files, S.judged)) return;
  const text = [told.length ? "교정 내역: " : "교정 내역", ...told.flatMap((t, i) => [i ? ", " : "", el("span", { class: "one", text: t })])];   // 라벨과 수는 한 줄에 둔다(.one)
  v.append(el("span", { class: "tail" }, " · ", el("a", { href: "#revisions" }, told.length && !told.includes(APART) ? el("span", { class: "lab spot" }, text) : text)));
}

function setRevision(rv) {
  S.revision = rv;
  renderRevision();
  sayRevision();
}

// 판정 줄을 작업을 맡기기 전의 것(마지막 결과의 판정)으로 되돌린다. 끊기거나 실패한 작업의 말은 조판자 주에만 싣는다. 찍지 않고 견준 결과가
// 남으면 누구의 것인지는 단추 줄의 알림(STALE)이 말하므로, 찍은 판의 것이라고 적지 않는다
function restoreVerdict(fallback) {
  if (S.said) judge(S.said);
  else setVerdict(S.engine.quit ? NOT_YET : [{ t: fallback, spot: true }]);
  if (S.printed) updateButtons();
}
const keptText = () => (S.printed && sameFiles(S.judged, S.printed.files) ? " 판정 줄과 교정지는 마지막으로 찍은 판의 것입니다." : "");

// 엔진을 받지 못한 까닭. 작업실의 말이면 그대로 앞에 두고, 브라우저의 말(영어 오류와 주소)이면 맨 끝에 둔다: 끝에 마침표가 없어서
// 뒤에 문장을 이으면 한 문장으로 읽힌다(PG-23). kept 는 그 앞에 둘 글이다. [찍기]를 누르면 엔진을 다시 받는다(EngineClient.submit)
function failedText(why, kept = "") {
  const line = lastLine(why), ours = /[가-힣]/.test(line);
  return (ours ? `${line}. [찍기]를 누르면 다시 받습니다.` : "검사기를 받지 못했습니다. 인터넷 연결을 확인하고 [찍기]를 다시 누르십시오.")
    + ` 원고는 그대로 있고 내려받을 수 있습니다.${kept}${ours ? "" : ` 브라우저의 말: ${line}`}`;
}

function cutText(e, what) {
  const s = Math.round((e.visibleMs || 0) / 1000);
  const idle = Math.round(((e.job && e.job.idleMs) || 0) / 1000);
  const done = e.progress ? `변이 ${e.progress.done} / ${e.progress.total}까지 끝낸 뒤` : "첫 변이를 끝내기 전에";
  return e.cut === "timeout" ? `${what}${josa(what, "이", "가")} ${s}초를 넘겨 끊었습니다. 범위를 줄이거나 터미널에서 돌려 보십시오.`
    : e.cut === "idle" ? `${what}${josa(what, "이", "가")} ${done} ${idle ? idle + "초" : "정한 시간"} 동안 진전이 없어 끊었습니다. 변이 하나의 탐색이 그만큼 걸리는 범위입니다. 범위를 줄이거나 터미널에서 돌려 보십시오.`
    : e.cut === "stopped" ? `${what}${josa(what, "을", "를")} 그만두었습니다.` : `검사기가 멈췄습니다${e.detail ? ` (${lastLine(e.detail)})` : ""}.`;
}

function handleJobError(e, what) {
  if (e && e.superseded) return "superseded";
  if (e && e.cut) {
    const why = cutText(e, what);
    S.extraNotes = [why + keptText()];
    showNotes();
    if (!toastOff) toast(why);   // 조판자 주는 화면 밖일 수 있고 소리로 알려지지 않는다. 거절한 까닭(누를 때까지 두는 알림)은 덮지 않는다
    restoreVerdict("결과: 끊었습니다");
    return "cut";
  }
  if (e && e.failed) {
    restoreVerdict("검사기를 띄우지 못했습니다");
    S.extraNotes = [failedText(e.failed, keptText())];
    showNotes();
    return "failed";
  }
  restoreVerdict("검사기에 맡기지 못했습니다");
  S.extraNotes = [`작업실이 이 작업을 검사기에 맡기지 못했습니다 (${lastLine(e && e.error ? e.error : e)}).`];
  showNotes();
  return "error";
}

const timing = { last: null };

// 맡긴 뒤에 원고가 통째로 바뀌었으면(틀 바꾸기, 들이기, 넣어 보기) 그 작업의 결과는 화면에 싣지 않는다.
function staleSince(gen) { return gen !== S.gen; }

async function print() {
  S.from = window.scrollY;
  toast("");   // 앞의 알림("…넣었습니다. [찍기]를 눌러 보십시오.")은 할 일을 다 했다
  const f = currentFiles();
  const bad = checkFilesValid(f);
  if (bad) { setVerdict([{ t: bad, spot: true }]); return { refused: bad }; }
  const gen = S.gen, trial = Boolean(S.trial);
  let res;
  try {
    res = await S.engine.submit({ kind: "check", files: jobFiles(f), argvs: [argvFor("check", f)],
      count: { feature: f.feature.name, world: f.world.name }, limitMs: 30000, gen, again: Boolean(S.printed && sameFiles(S.printed.files, f)) });
  } catch (e) {
    if (staleSince(gen)) return { stale: true, detail: e };
    return { error: handleJobError(e, "검사"), detail: e };
  }
  if (staleSince(gen)) return { stale: true };
  S.extraNotes = [];
  timing.last = { submittedAt: res.submittedAt, startedAt: res.startedAt };
  const run = res.result.runs[0];
  const before = S.printed;
  const again = Boolean(before && sameFiles(before.files, f));
  if (!again && before && wasRead(before)) S.previous = before;
  // 같은 원고를 다시 찍었으면 이미 뽑은 질문은 그대로 둔다(검사기는 결정적이다).
  const keepQ = again && before.questions && before.check.stdout === run.stdout ? before.questions : null;
  S.printed = { files: f, check: run, mutants: res.result.mutants, questions: keepQ };
  S.judged = f;
  S.marks = marksOf(run, f);
  const prevCheck = before ? before.check : null;
  const entries = [{ run, kind: "check", prev: prevCheck, skeleton: isVocabFrame() }];
  if (keepQ) entries.push({ run: keepQ, kind: "questions", prev: keepQ });
  showRuns(entries);
  dimLines();   // 넣어 본 줄의 띠를 거둔다. 찍은 뒤의 띠는 틀린 줄만 가리킨다(pickSpot)
  showSpot(run, f);
  const est = estimateMs(S.printed);
  judge(printedParts(S.printed));
  updateButtons();
  revealVerdict();
  pickSpot(f);
  const out = { run, mutants: res.result.mutants, timing: timing.last };
  // 이어서 저절로 뽑는 질문은 같은 [찍기]의 결과라 영수증을 다시 내지 않는다(결정 271)
  if (!keepQ && est !== null && est <= AUTO_QUESTIONS_MS) out.questions = await questions({ auto: true, prevQuestions: before ? before.questions : null });
  if (staleSince(gen)) return out;
  if (trial) setRevision(null);   // 넣어 본 글은 이 자리의 원고가 아니라서 쇄와 견주지 않는다(impress 와 같다)
  else out.revision = await revise(f, run);
  return out;
}

// 교정 내역(설계 7.4절, 6단계 조건 3): [찍기]마다 직전 쇄와 지금 원고의 의미 diff 를 저절로 돌려 면주 아래에 싣는다.
// 읽지 못한 원고(check 의 종료 2)와 검사기가 멈춘 원고에서는 돌리지 않는다. 같은 쇄와 같은 원고로 이미 낸 내역은 다시 돌리지 않는다.
async function revise(f, checkRun) {
  if (isVocabFrame()) return { refused: FRAME_OFF.diff };
  const { base, over, alien } = revisionBase(f), last = over[0] || base || alien;
  if (!last) { setRevision(null); return { none: true }; }
  // 고리가 붙으면 판정이 한 줄 늘 수 있다. 그사이 교정지로 내려간 사람은 조금이라도 끌어올리지 않는다
  const put = (rv) => { setRevision(rv); if ($("verdict").querySelector(".tail")) revealVerdict({ quiet: true, near: 1 }); };
  const blind = checkRun.exit === 2 || checkRun.crash;   // 판정이 이미 읽지 못했다고 말한다
  const why = alien ? "이 자리에 남긴 쇄는 다른 기능의 것이라 견주지 않았습니다. 기능 파일의 이름도 첫 줄의 이름도 다릅니다."
    : blind ? "지금 원고를 검사기가 읽지 못해 교정 내역을 내지 않았습니다. 원고를 고쳐 다시 찍으십시오."
    : base ? null : "남긴 쇄를 검사기가 읽지 못해 교정 내역을 내지 않았습니다.";
  if (why) { put({ files: f, base: last, alien, skipped: why, tail: blind ? null : alien ? APART : UNDONE }); return { skipped: true }; }
  const old = S.revision;
  if (old && old.run && old.base.id === base.id && sameFiles(old.files, f)) { renderRevision(); return { run: old.run, base, reused: true }; }
  const job = diffJob(base.files, f, `${base.n}쇄`);
  const gen = S.gen;
  const moved = () => staleSince(gen) || S.printed.files !== f;   // 틀이 바뀌었거나 그사이 다른 원고를 찍었다
  // 엔진은 기다리는 일을 하나만 든다. 저절로 맡기는 이 일은 사람이 맡긴 일을 밀어내지 않고, 그것에 밀리면 그 뒤에 다시 맡긴다. 다른 원고의 검사가
  // 돌고 있으면 끝나기를 기다린다. 끝나면 이 내역은 앞 판의 것이다. 사람이 받기를 그만둔 검사기는 저절로 다시 받지 않는다
  const inTurn = async (files, argv) => {
    while (!moved()) {
      if (S.engine.state === "failed") throw { failed: S.engine.quit ? QUIT : "검사기를 받지 못했습니다" };
      if (S.engine.pending || (S.engine.current && S.engine.current.job.kind === "check")) { await new Promise((r) => setTimeout(r, 100)); continue; }
      try {
        return (await S.engine.submit({ kind: "revision", files, argvs: [argv], limitMs: 30000, gen })).result.runs[0];
      } catch (e) {
        if (!(e && e.superseded)) throw e;
      }
    }
    return null;
  };
  let run;
  try {
    run = await inTurn(job.files, job.argv);
    // 견주지 못했으면 그 쇄가 읽히는 것인지 따로 본다. 읽히지 않으면 적어 두고 그 앞의 쇄로 간다
    const alone = run && run.exit > 1 && !hasCode(run, "truncated") ? await inTurn(jobFiles(base.files), argvFor("check", base.files)) : null;
    if (alone && alone.exit > 1 && !moved()) { unread.add(base.id); return revise(f, checkRun); }
  } catch (e) {
    if (moved()) return { stale: true, detail: e };
    const why = e && e.cut ? cutText(e, "교정 내역") : `교정 내역을 내지 못했습니다 (${lastLine(e && (e.error || e.failed) ? (e.error || e.failed) : e)}).`;
    put({ files: f, base, error: why });
    if (!toastOff) toast(why);
    return { error: why, detail: e };
  }
  if (!run || moved()) return { stale: true };
  run.worlds = job.worlds;
  put({ files: f, base, over, run, passed: checkRun.exit === 0 });
  return { run, base };
}

// 교정 내역은 원고 칸과 판정 줄보다 위에 있다. 늘거나 줄어도 보던 자리가 밀리지 않게 그만큼 쪽을 굴린다(스크롤 앵커가 없는 브라우저도 있다).
// 판정 줄을 떠나 교정 내역의 자리를 보고 있으면 굴리지 않는다. 굴리면 기다리던 내역이 면주 위로 사라진다. 보이는 칸에 치고 있으면 그 칸을 붙든다
const showing = (e) => { const r = e.getBoundingClientRect(); return r.bottom > runheadH() && r.top < window.innerHeight; };
function holdView(change) {
  const v = $("verdict"), box = $("revisions"), y = () => v.getBoundingClientRect().top, was = y(), at = window.scrollY;
  const pen = document.activeElement, waits = !showing(v) && showing(box.hidden ? $("card-h") : box) && !(pen.matches("textarea") && showing(pen));
  change();
  const moved = y() - was, off = waits ? at - window.scrollY : moved;
  if (off) window.scrollBy({ top: off, behavior: "instant" });
  S.from += window.scrollY - at;   // 브라우저가 스스로 붙든 몫까지 센다
}
const renderRevision = () => holdView(paintRevision);

function paintRevision() {
  const box = $("revisions");
  const rv = S.revision;
  if (!rv) { box.hidden = true; $("revision-body").replaceChildren(); return; }
  box.hidden = false;
  box.classList.toggle("is-stale", !sameFiles(rv.files, currentFiles()));
  const over = (rv.over || []).map((e) => `${e.n}쇄`).reverse().join(", ");
  const kids = rv.alien ? [] : [el("p", { class: "rev-head" }, `${rv.base.n}쇄(${fmtTime(rv.base.at)}) → 지금 원고${over ? ` (${over}는 검사기가 읽지 못해 건너뜀)` : ""}`)];
  if (rv.run) {
    const notes = uniqNotes(notesFor(rv.run, "revision"));
    const verdict = lineStarting(rv.run.stdout, "판정: ");
    if (verdict) kids.push(el("p", { class: "rev-verdict" + (rv.run.exit !== 0 ? " spot" : "") }, verdict));
    if (notes.length) kids.push(el("div", { class: "notes rev-notes" }, notes.map(noteNode)));
    kids.push(renderRun(rv.run, "revision", null, false, rv.files));
  } else {
    kids.push(el("p", { class: "rev-note" }, rv.error || rv.skipped));
  }
  $("revision-body").replaceChildren(...kids);
}

async function questions(opts = {}) {
  if (!opts.auto) S.from = window.scrollY;
  const p = S.printed;
  const f = currentFiles();
  if (isVocabFrame()) return { refused: FRAME_OFF.questions };
  if (!p || !sameFiles(p.files, f) || p.check.exit !== 0) return { refused: true };
  // 끝나는 시각이 아니라 변이 사이의 진전을 감시한다(설계 4절 "진행과 벽시계"). 예상 시간은 단추에만 쓴다.
  const gen = S.gen;
  let res;
  try {
    res = await S.engine.submit({ kind: "questions", files: jobFiles(f), argvs: [argvFor("questions", f)], idleMs: S.questionsIdleMs, gen });
  } catch (e) {
    if (staleSince(gen)) return { stale: true, detail: e };
    return { error: handleJobError(e, "질문 뽑기"), detail: e };
  }
  // 그사이 같은 원고를 다시 찍었으면 그 판에 붙인다. 원고가 바뀌었으면 버린다.
  const cur = S.printed;
  if (staleSince(gen) || !cur || !sameFiles(cur.files, f) || cur.check.exit !== 0) return { stale: true };
  S.extraNotes = [];
  const run = res.result.runs[0];
  const prevQ = opts.prevQuestions !== undefined && cur === p ? opts.prevQuestions : p.questions;
  cur.questions = run;
  S.judged = f;
  if (run.ms > 0 && cur.mutants && cur.check.ms > 0) S.pace[draftKey()] = { ms: run.ms / cur.mutants, check: cur.check.ms };
  const head = S.shown[0] && S.shown[0].kind === "check" && S.shown[0].run === cur.check ? S.shown[0].prev : null;
  const diffs = S.shown.filter((e) => e.kind === "diff");
  showRuns([{ run: cur.check, kind: "check", prev: head }, { run, kind: "questions", prev: prevQ }, ...diffs]);
  judge([...verdictParts(cur.check, "check"), { t: " · " }, ...verdictParts(run, "questions")]);
  revealVerdict({ quiet: Boolean(opts.auto) });
  return { run };
}

async function compare() {
  S.from = window.scrollY;
  const f = currentFiles();
  if (isVocabFrame()) { toast(FRAME_OFF.diff); return { refused: FRAME_OFF.diff }; }
  const b = diffBase(f);
  if (!b.ok) { toast(b.why); return { refused: b.why }; }
  const bad = checkFilesValid(f);
  if (bad) { setVerdict([{ t: bad, spot: true }]); return { refused: bad }; }
  const job = diffJob(b.base.files, f, "직전판");
  const gen = S.gen;
  let res;
  try {
    res = await S.engine.submit({ kind: "diff", files: job.files, argvs: [job.argv], limitMs: 30000, gen });
  } catch (e) {
    if (staleSince(gen)) return { stale: true, detail: e };
    return { error: handleJobError(e, "직전 판과 견주기"), detail: e };
  }
  if (staleSince(gen)) return { stale: true };
  S.extraNotes = [];
  const run = res.result.runs[0];
  run.worlds = job.worlds;
  // 견준 결과는 마지막 하나만 둔다. 같은 단추를 거듭 눌러도 쌓이지 않는다
  showRuns([...S.shown.filter((e) => e.kind !== "diff"), { run, kind: "diff", prev: null, files: f }]);
  // 읽지 못한 판(종료 2)뿐 아니라 자체 검사가 실패한 판(종료 1)에서도 지금 원고에 놓인 첫 오류를 가리킨다.
  // 가리킬 오류가 없으면(보증만 약해졌거나 오류가 칸에 없는 직전 판에 놓였으면) 앞서 적은 자리를 그대로 둔다.
  if (run.exit !== 0) showSpot(run, f, { keepOld: true });
  // 찍은 판을 견줬으면 검사의 판정도 함께 남긴다
  const p = S.printed;
  S.judged = f;
  judge(p && sameFiles(p.files, f) ? [...checkVerdict(p.check), { t: " · " }, ...verdictParts(run, "diff")] : verdictParts(run, "diff"));
  if (run.exit !== 0) S.marks = marksOf(run, f);
  updateButtons();
  revealVerdict();
  if (run.exit !== 0) pickSpot(f);
  return { run };
}

// 판정 줄과 그 아래의 틀린 자리 줄이 함께 보이게 한다. 맡긴 뒤에 스스로 옮겨 간 사람(S.from 에서 굴러 갔다)은 끌고 오지 않고 판정을 알림으로만
// 알린다. 판정 줄의 고리가 쪽의 맨 위인 교정 내역으로 보내는데, 거기서 읽는 동안 뒤의 결과가 온다
const runheadH = () => document.querySelector(".runhead").offsetHeight;
function revealVerdict(opts = {}) {
  const v = $("verdict"), last = $("spot").hidden ? v : $("spot");
  const low = () => last.getBoundingClientRect().bottom > window.innerHeight, high = () => v.getBoundingClientRect().top < runheadH();
  if ((low() || high()) && Math.abs(window.scrollY - S.from) > (opts.near || 100)) {
    if (!toastOff) toast(v.textContent, { silent: true });   // 판정 줄이 제 글을 소리로 알린다. 다음에 누를 때까지 두는 알림(파일을 들이지 못한 까닭)은 덮지 않는다
  } else {
    if (low()) last.scrollIntoView({ block: "nearest" });
    if (high()) v.scrollIntoView({ block: "nearest" });
    S.from = window.scrollY;
  }
  if (!opts.quiet) feed();
}

// 영수증이 나오는 것(결정 271): [찍기], [질문 뽑기], [직전 판과 견주기]의 새 결과가 오면 판정 줄(과 그 둘째 줄인 첫 오류의 자리)과
// 교정지의 종이를 출력구 아래부터 차례로 드러낸다. clip-path 만 움직이고(자리, 크기, DOM, 글은 그대로다) 끝나면 아무것도 남기지
// 않는다(fill: backwards). 첫 조각은 180ms, 뒤 조각들은 120ms 뒤에 320ms 에 함께 연다(8단). 기다리지 않는다. 동작 줄이기에서는
// 돌리지 않는다(양식의 clip-path: none 이 한 번 더 덮는다). 거절과 오류, 틀 바꾸기에서는 부르지 않고(revealVerdict 를 부르는 세 곳만),
// 돌던 것은 setVerdict 가 거둔다. [찍기]에 이어 저절로 뽑는 질문의 결과에서도 다시 내지 않는다.
const STILL = matchMedia("(prefers-reduced-motion: reduce)");
const FEED = [{ clipPath: "inset(-4px -12px calc(100% - 3px) -12px)" }, { clipPath: "inset(-4px -12px -12px -12px)" }];
function unfeed() {
  for (const e of [$("verdict"), $("spot"), $("proof")]) {
    if (e && typeof e.getAnimations === "function") for (const a of e.getAnimations()) if (a.id === "feed") a.cancel();
  }
}
function feed() {
  const v = $("verdict");
  const spot = v.nextElementSibling && v.nextElementSibling.matches(".spot-line:not([hidden])") ? v.nextElementSibling : null;
  const list = [v, spot, $("proof")].filter((e) => e && e.getClientRects().length);
  unfeed();
  if (STILL.matches || typeof v.animate !== "function") return;
  list.forEach((e, i) => {
    const a = e.animate(FEED, { duration: i ? 320 : 180, delay: i ? 120 : 0, easing: "steps(8, end)", fill: "backwards" });
    a.id = "feed";
  });
}

// ───────────────────────── 들이기와 내려받기 ─────────────────────────

// 검사기와 같은 규칙으로 가린다: 어휘는 이름이 .goethe 로 끝나고 첫 줄이 vocabulary 로 시작하는 파일이고
// (goethe.py 의 find_vocab), 기능은 첫 줄이 feature 로 시작하는 .goethe 파일이다(load 는 첫 줄만 읽는다).
// 첫 줄이 주석이면 검사기가 읽지 못하므로 받지 않는다.
function firstWord(text) {
  return (text.split("\n")[0] || "").trim().split(/\s+/)[0] || "";
}

function classify(name, text) {
  if (name.endsWith(".world")) return "world";
  if (name.endsWith(".goethe")) {
    const w = firstWord(text);
    if (w === "vocabulary") return "vocab";
    if (w === "feature") return "feature";
  }
  return null;
}

// 원고 파일로 보이는 이름: .goethe, .world 와, 대소문자가 다르거나 뒤에 확장자가 하나 더 붙은 것(.goethe.txt).
const looksManuscript = (name) => /\.(goethe|world)(\.[^.]+)?$/i.test(name);

// 검사기(goethe.py)는 파일을 encoding="utf-8" 로 연다. 그래서 UTF-8 이 아닌 파일은 받지 않고, 맨 앞의
// BOM 은 지우지 않고 글에 남긴다(ignoreBOM). 작업실의 결과가 내려받은 파일을 CLI 로 돌린 결과와 같게 하려는 것이다.
// 들이기는 한 덩어리로 한다. 원고 파일(.goethe, .world) 가운데 하나라도 받지 못하면 아무것도 들이지 않는다.
// 그래야 받지 못한 파일 대신 그 자리의 옛 파일이 남아 엉뚱한 원고를 검사하는 일이 없다.
async function importFiles(fileList) {
  const got = {};
  const refused = [];
  const ignored = [];
  for (const file of Array.from(fileList)) {
    if (!looksManuscript(file.name)) { ignored.push(file.name); continue; }
    const bytes = new Uint8Array(await file.arrayBuffer());
    const bad = nameProblem(file.name)
      || (!/\.(goethe|world)$/.test(file.name) ? "이름 끝이 소문자 .goethe 나 .world 여야 합니다(검사기가 이 이름으로 어휘를 찾습니다)" : null);
    if (bad) { refused.push(`${file.name} (${bad})`); continue; }
    let text;
    try {
      text = new TextDecoder("utf-8", { fatal: true, ignoreBOM: true }).decode(bytes);
    } catch {
      refused.push(`${file.name} (UTF-8 이 아닙니다. 검사기는 UTF-8 만 읽습니다)`);
      continue;
    }
    const role = classify(file.name, text.replace(/^﻿/, ""));
    if (!role) { refused.push(`${file.name} (첫 줄이 vocabulary 나 feature 로 시작하지 않습니다. 검사기는 첫 줄만 봅니다)`); continue; }
    if (got[role]) { refused.push(`${file.name} (${ROLE_NAME[role]} 파일이 둘입니다: ${got[role].name})`); continue; }
    if (role === "feature" && isVocabFrame()) { refused.push(`${file.name} (이 틀은 기능 파일을 받지 않습니다. 기능 칸에는 작업실이 대는 뼈대가 놓입니다)`); continue; }
    got[role] = { name: file.name, text, bytes };
  }
  let took = ROLES.filter((r) => got[r]);
  if (!refused.length && took.length) {
    const next = currentFiles();
    for (const r of took) next[r] = { name: got[r].name, text: got[r].text };
    const clash = checkFilesValid(next);
    if (clash) { refused.push(clash); }
  }
  if (refused.length) took = [];
  const boms = took.filter((r) => got[r].text.startsWith("﻿")).map((r) => got[r].name);
  // 같은 이름의 파일이나 같은 기능의 파일을 다시 들이면 새 쇄로 받는다(설계 7.4절). 들이기 전의 원고를 먼저 쇄로 남기고, 들인 원고를 다음 쇄로
  // 남긴다. 그래야 다음 [찍기]의 교정 내역이 들이기 전의 원고와 견준다. 넣어 보는 동안 들였으면 칸에 있는 입력이 아니라 이 자리에 저장해 둔 내
  // 원고가 들이기 전의 원고다. 저장해 둔 것이 없으면 들인 원고만 남긴다
  const lead = isVocabFrame() ? "vocab" : "feature";   // 어휘만 같은 다른 기능을 들인 것은 다시 들인 것이 아니다
  const kept = readBook().drafts[draftKey()], mine = validDraft(kept), was = S.trial && mine ? kept.files : currentFiles();
  const again = took.length > 0 && (got[lead] ? kin(got[lead], was[lead]) : took.some((r) => got[r].name === was[r].name));
  // 다른 기능으로 보았으면 그렇게 말한다. AI 가 파일 이름과 기능 이름을 함께 바꿔 돌려준 것이면 약화가 가려진다. 쇄도 고친 원고도 없는 자리에 어휘까지 새로 들인 것은 새 원고를 여는 일이라 말하지 않는다
  const apart = took.includes("feature") && !again && (mine || S.dirty || currentImpressions().length > 0 || !got.vocab || got.vocab.name === was.vocab.name);
  const before = again && (mine || !S.trial);
  let taken = null;
  if (took.length) {
    saveDraft();  // 아직 저장하지 않은 입력을 먼저 저장한다
    const why = S.trial ? `${withTried(S.trial.label)} 넣고 파일을 들이기 전의 원고` : "파일을 들이기 전의 원고";
    S.trial = null;
    renderTrialBar();
    S.gen += 1;
    for (const r of took) setFile(r, got[r].name, got[r].text, got[r].bytes);
    syncSkeleton();
    manuscriptReplaced();
    S.dirty = true;
    saveDraft(why);
    if (before) addImpression("파일을 다시 들이기 전의 원고", was);   // 쇄는 원고를 저장한 뒤에 쓴다. 자리가 모자라면 원고의 것이다(PG-24)
    if (again) taken = addImpression("다시 들인 파일");
    invalidate();
  }
  const impression = taken && (taken.added || taken.same);
  const parts = [];
  if (took.length) parts.push(`들였습니다: ${took.map((r) => `${ROLE_NAME[r]} ${got[r].name}`).join(", ")}.`);
  const base = isVocabFrame() ? null : revisionBase(currentFiles()).base;
  if (apart) parts.push(`파일 이름도 첫 줄의 이름도 달라서 다른 기능으로 보았습니다. ${base ? `[찍기]를 누르면 이 기능의 ${base.n}쇄와 견줍니다.` : "앞의 원고나 쇄와 견주지 않습니다."}`);
  if (impression) parts.push(`다시 들인 파일을 ${impression.n}쇄로 ${taken.held ? "받았지만 이 브라우저에 저장하지 못했습니다(저장소가 막혀 있거나 가득 찼습니다). 이 탭을 닫기 전에 그 쇄를 내려받으십시오." : "받았습니다."}${base ? " [찍기]를 누르면 직전 쇄와 견준 교정 내역이 이 쪽의 맨 위에 실립니다." : ""}`);
  if (refused.length) parts.push(`아무것도 들이지 않았습니다. 받지 못한 파일이 있습니다: ${refused.join(", ")}.`);
  if (!took.length && !refused.length) parts.push("들인 파일이 없습니다. .goethe 와 .world 파일만 받습니다.");
  if (ignored.length) parts.push(`원고 파일이 아니라 건너뛴 것: ${ignored.join(", ")}.`);
  const other = took.includes("vocab") ? otherFrameOf(got.vocab.text) : null;
  if (other) parts.push(`이 어휘는 '${other.title}' 틀의 것입니다. 청탁서에는 지금 고른 '${S.frame.title}' 틀의 제약이 실립니다.`);
  if (boms.length) parts.push(`맨 앞에 BOM 이 있는 파일: ${boms.join(", ")}. 검사기도 이 글자를 읽으므로 실패할 수 있습니다.`);
  toast(parts.join(" "), { keep: !took.length || boms.length > 0 || Boolean(other) });
  return { took, refused, ignored, boms, impression: impression ? impression.n : null };
}

// 새 어휘 틀에서는 어휘와 범위 둘만 내려받는다. 뼈대는 사람이 쓴 글이 아니다.
const downloadRoles = (frame) => (isVocabFrame(frame) ? ["vocab", "world"] : ROLES);

function downloadEntries() {
  return downloadRoles().map((r) => {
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
    // 만든 곳(version made by)은 Unix(3), 판 2.0. 바깥 속성은 일반 파일 0644. 이것이 없으면 macOS 의
    // unzip 이 이름을 DOS 글자로 읽어 한글 이름에서 멈춘다.
    cen.setUint32(0, 0x02014b50, true); cen.setUint16(4, 0x0314, true); cen.setUint16(6, 20, true); cen.setUint16(8, 0x0800, true);
    cen.setUint16(10, 0, true); cen.setUint16(12, 0, true); cen.setUint16(14, 0x21, true);
    cen.setUint32(16, crc, true); cen.setUint32(20, e.bytes.length, true); cen.setUint32(24, e.bytes.length, true);
    cen.setUint16(28, name.length, true); cen.setUint32(38, 0x81a40000, true); cen.setUint32(42, offset, true);
    central.push(new Uint8Array(cen.buffer), name);
    offset += 30 + name.length + e.bytes.length;
  }
  const size = central.reduce((a, c) => a + c.length, 0);
  const end = new DataView(new ArrayBuffer(22));
  end.setUint32(0, 0x06054b50, true); end.setUint16(8, entries.length, true); end.setUint16(10, entries.length, true);
  end.setUint32(12, size, true); end.setUint32(16, offset, true);
  return new Blob([...chunks, ...central, new Uint8Array(end.buffer)], { type: "application/zip" });
}

function zipBlob() { return zipStore(downloadEntries()); }

function download() {
  const clash = checkFilesValid(currentFiles());
  if (clash) { toast(`내려받지 않았습니다. ${clash}`); return; }
  const stem = (S.names[isVocabFrame() ? "vocab" : "feature"] || "goethe").replace(/\.goethe$/, "");
  const a = el("a", { href: URL.createObjectURL(zipBlob()), download: `${stem}.zip` });
  document.body.append(a);
  a.click();
  setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
  toast(isVocabFrame() ? `어휘와 범위 두 파일을 ${stem}.zip 으로 내려받았습니다. 뼈대는 넣지 않았습니다. 압축을 풀면 화면의 원문 그대로입니다.`
    : `세 파일을 ${stem}.zip 으로 내려받았습니다. 압축을 풀면 화면의 원문 그대로입니다.`);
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
  if (S.data.fixedWords.length) lines.push("고정 낱말: " + S.data.fixedWords.join(", "));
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
    `검사: python3 goethe-lang/prototype/goethe.py ${cmdLine(argvFor("check", f))}`,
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

async function copyWith(label, text, more = "") {
  const ok = await copyText(text);
  toast(ok ? `${label}${josa(label, "을", "를")} 복사했습니다 (${text.length.toLocaleString("ko-KR")}자).${more}` : `${label}${josa(label, "을", "를")} 복사하지 못했습니다. 브라우저가 클립보드를 막았습니다.`);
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
  if (!r.ok) throw new Error(`HTTP ${r.status} ${url}`);
  return r.json();
}

// HTML 의 단추는 꺼져 있고 칸은 읽기만 된다. 자료를 받아 처리기를 단 뒤에 푼다: 그 전에 누른 단추는 아무 일도 하지 않고, 그 전에
// 친 글은 견본이나 저장된 원고에 덮인다. 청탁서, 질문, 견주기의 단추는 updateButtons 가 정하고 기능 칸은 틀이 정한다(applyFrameKind)
function openUp() {
  for (const id of ["btn-print", "btn-import", "btn-download", "btn-impress", "btn-reset"]) $(id).disabled = false;
  for (const t of [ta("vocab"), ta("world"), $("request")]) t.readOnly = false;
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
    onChange: refreshBusy,
    onStart: () => { if (S.failNote) { S.failNote = false; S.extraNotes = []; showNotes(); if (!S.printed) setVerdict(NOT_YET); } },
    onFailed: (why) => {
      S.failNote = true;
      restoreVerdict("검사기를 띄우지 못했습니다");
      setNotes([failedText(why, keptText())]);
    },
  });

  renderFrameList();
  storageOK = store.probe();
  renderStorageNote();
  const start = readBook();
  copyOld();
  selectFrame(params.get("frame") || start.frame || "order", params.get("sample") || start.sample, { noSave: true });

  for (const r of ROLES) ta(r).addEventListener("scroll", () => rollNums(r), { passive: true });
  for (const r of ROLES) ta(r).addEventListener("input", () => { dimLines(); if (r === "vocab") syncSkeleton(); markEdited(); invalidate(); });   // 고친 원고에서는 줄이 어긋난다
  $("request").addEventListener("input", () => markEdited());
  // 넣어 보는 동안의 되돌리기는 넣은 것을 되돌리는 일이다: [내 원고로 돌아가기]와 같다. 다시 하기는 앞 원고에 친 것이라 듣지 않는다(두면 넣은 글이
  // 내 원고가 된다). 사건은 초점이 아니라 마지막에 고친 칸에서 난다
  for (const t of [...ROLES.map(ta), $("request")]) {
    t.addEventListener("beforeinput", (e) => {
      if (!S.trial || !/^history/.test(e.inputType)) return;
      e.preventDefault();
      if (e.inputType === "historyUndo") backToOrigin();
    });
  }
  // 탭을 닫거나 가릴 때 아직 저장하지 않은 입력(400ms 안의 것)과 쇄를 저장한다.
  const leave = () => { saveDraft(); catchUp(); };
  window.addEventListener("pagehide", leave);
  window.addEventListener("storage", (e) => {
    if (e.key === STORE_KEY) { renderHistory(); noticeOtherTab(); }
    if (e.key === STORE_KEY || e.key === IMPRESSION_KEY) renderImpressions();
  });
  document.addEventListener("visibilitychange", () => { if (document.visibilityState === "hidden") leave(); else { renderHistory(); copyOld(); renderImpressions(); noticeOtherTab(); } });
  $("btn-print").addEventListener("click", () => print());
  $("btn-questions").addEventListener("click", () => questions());
  $("btn-diff").addEventListener("click", () => compare());
  $("btn-copy-proof").addEventListener("click", () => {
    const old = S.shown.filter(isOld).length;
    copyWith("교정지", proofText(), !old ? "" : old === S.shown.length ? " 지금 원고가 아니라 고치기 전의 것입니다." : " 검사 결과는 앞서 찍은 판의 것입니다.");
  });
  $("btn-brief-chat").addEventListener("click", () => { if (!isVocabFrame()) copyWith("대화창용 청탁서", briefChat()); });
  $("btn-brief-agent").addEventListener("click", () => { if (!isVocabFrame()) copyWith("에이전트용 청탁서", briefAgent()); });
  $("btn-download").addEventListener("click", download);
  $("btn-impress").addEventListener("click", () => impress());
  $("btn-stop").addEventListener("click", () => S.engine.stop());
  $("btn-import").addEventListener("click", () => $("file-input").click());
  $("file-input").addEventListener("change", (e) => { if (e.target.files.length) importFiles(e.target.files); e.target.value = ""; });
  $("btn-reset").addEventListener("click", () => {
    const what = isVocabFrame() ? "빈 원고" : "견본";
    startTrial(S.frame.id, S.sample.id, null, what);
    toast(`원고 칸에 ${what}${isVocabFrame() ? "를" : "을"} 넣었습니다. 고치기 시작하면 이 글이 이 자리의 원고가 되고, 그 전의 원고는 한 벌 남습니다.`);
  });
  for (const i of document.querySelectorAll('input[name="view"]')) {
    i.addEventListener("change", () => $("runs").classList.toggle("changed-only", i.value === "changed" && i.checked));
  }
  // 감춘 줄([달라진 줄만])로 가는 고리를 누르면 전문을 먼저 편다. 고리는 그 뒤에 브라우저가 따라간다(book.js 의 openProofFor 와 같다)
  $("verdict").addEventListener("click", (e) => {
    const a = e.target.closest("a"), to = a && $(a.getAttribute("href").slice(1));
    if (to && !to.getClientRects().length) document.querySelector('input[name="view"][value="all"]').click();
  });
  // 면주와 붙는 단추 줄의 높이. 초점과 치는 줄이 그 밑에 가리지 않게 하는 여백이 쓴다(workshop.css 의 scroll-padding)
  const heads = [["--head", document.querySelector(".runhead")], ["--foot", $("bar")]];
  const sizes = new ResizeObserver(() => { for (const [k, e] of heads) document.documentElement.style.setProperty(k, `${e.offsetHeight}px`); });
  for (const [, e] of heads) sizes.observe(e, { box: "border-box" });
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
    window.workshop.lastImport = importFiles(e.dataTransfer.files);
  });

  openUp();
  if (!lazyEngine()) S.engine.start();
  else { S.lazyNote = true; refreshBusy(); }
  document.documentElement.dataset.workshop = "ready";
}

// selftest.html 이 쓰는 손잡이. 화면의 단추가 부르는 것과 같은 함수다.
window.workshop = {
  started: main().catch((e) => {
    document.documentElement.dataset.workshop = "error";
    // 판정 줄과 조판자 주는 첫 화면 밖이다. 꺼진 단추 곁에 할 일을 적는다
    $("busy").classList.add("idle");
    $("busy-text").textContent = $("busy-aloud").textContent = "작업실을 열지 못했습니다. 인터넷 연결을 확인하고 이 쪽을 새로 고치십시오.";
    setVerdict([{ t: "작업실을 열지 못했습니다", spot: true }]);
    setNotes([`작업실의 자료를 받지 못했습니다. 인터넷 연결을 확인하고 이 쪽을 새로 고치십시오. 브라우저의 말: ${lastLine(e && e.message ? e.message : e)}`]);
    throw e;
  }),
  ready: () => S.engine.start(),
  engineInfo: () => S.engine && S.engine.info,
  selectFrame: (f, s) => selectFrame(f, s, { fresh: true }),
  switchFrame: (f, s) => selectFrame(f, s),
  tryCase, saveDraft, backToOrigin, restoreHistory,
  tryVocabItem: (frameId, kind, itemId) => { selectFrame(frameId, null, { fresh: true }); tryVocabItem(S.frame[kind].find((x) => x.id === itemId)); },
  skeletonFor: (frameId, vocabText) => skeletonFor(frameById(frameId), vocabText),
  storeGet: () => JSON.parse(JSON.stringify(readBook())),
  storageOK: () => storageOK,
  loadFiles: (files) => { loadFiles(files); },
  sampleFiles: (f, s, edits) => sampleFiles(frameById(f), sampleOf(frameById(f), s), edits),
  print, questions, compare, importFiles, downloadEntries, zipBlob,
  impress, impressions: () => JSON.parse(JSON.stringify(currentImpressions())), revision: () => S.revision,
  lastImport: null,
  briefChat, briefAgent, proofText,
  setMaxStates: (n) => { S.maxStates = n; updateButtons(); },
  setQuestionsIdleMs: (ms) => { S.questionsIdleMs = ms || 30000; },
  state: () => S,
};
