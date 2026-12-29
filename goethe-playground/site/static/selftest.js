// 작업실 0 과 책의 살아 있는 도판(3단계, PG-05c)의 자체 검사. selftest.html 의 머리 주석을 보십시오.
//
// 견주는 기준은 빌드가 네이티브 CLI 로 찍어 frames.json 에 실은 출력이다. 이 스크립트에는 검사기의
// 출력을 해석하는 규칙이 없다. 글자열이 같은지, 화면에 무엇이 떴는지만 본다.

const params = new URLSearchParams(location.search);
const LONG = params.has("long");
const items = [];
// 책의 도판 가운데 어느 확인이 본 것(id). 끝에서 책 전체의 도판과 견주어 빠진 도판을 실패로 적는다(5단계 조건 5, PG-07g).
const covered = new Set();
const cover = (...ids) => ids.forEach((id) => covered.add(id));
const unrun = [];   // 워커로 다시 돌리지 못해 건너뛴 도판(인쇄 상태만 있는 도판의 test --impl)
window.selftestResult = { status: "running", items };

// advisory 인 항목은 기계의 빠르기에 달린 측정이다. 기준을 넘기면 "기준 넘음"으로 적되 전체를 실패로 만들지 않는다.
// skipped 인 항목은 돌리지 않은 것이다. 통과로도 실패로도 세지 않는다.
function row(name, ok, detail, opts = {}) {
  items.push({ name, ok, detail, advisory: Boolean(opts.advisory), skipped: Boolean(opts.skipped) });
  const tr = document.createElement("tr");
  const a = document.createElement("td"); a.textContent = name + (opts.advisory ? " (측정)" : "");
  const b = document.createElement("td"); b.className = "r" + (ok || opts.skipped ? "" : " fail");
  b.textContent = opts.skipped ? "건너뜀" : ok ? "통과" : opts.advisory ? "기준 넘음" : "실패";
  const c = document.createElement("td");
  const pre = document.createElement("pre"); pre.textContent = detail || ""; c.append(pre);
  tr.append(a, b, c);
  document.getElementById("rows").append(tr);
}

function firstDiff(a, b) {
  if (a === b) return null;
  let i = 0;
  while (i < a.length && i < b.length && a[i] === b[i]) i++;
  const line = a.slice(0, i).split("\n").length;
  return `${line}번째 줄에서 다릅니다.\n화면: ${JSON.stringify(a.slice(i, i + 60))}\n기대: ${JSON.stringify(b.slice(i, i + 60))}`;
}

async function getJSON(url) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(`${url}: HTTP ${r.status}`);
  return r.json();
}

// 압축하지 않은 zip 을 읽는다(가운데 목록에서 이름과 위치를 얻고, 지역 머리 뒤의 바이트를 꺼낸다).
const CRC = (() => {
  const t = new Uint32Array(256);
  for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; }
  return t;
})();
function crc32(b) { let c = 0xffffffff; for (let i = 0; i < b.length; i++) c = CRC[(c ^ b[i]) & 0xff] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; }

async function readZip(blob) {
  const b = new Uint8Array(await blob.arrayBuffer());
  const v = new DataView(b.buffer);
  let end = b.length - 22;
  while (end >= 0 && v.getUint32(end, true) !== 0x06054b50) end--;
  if (end < 0) throw new Error("zip 의 끝 목록이 없습니다");
  const count = v.getUint16(end + 10, true);
  let at = v.getUint32(end + 16, true);
  const dec = new TextDecoder("utf-8");
  const out = {};
  for (let i = 0; i < count; i++) {
    if (v.getUint32(at, true) !== 0x02014b50) throw new Error("zip 의 가운데 목록이 어긋납니다");
    const method = v.getUint16(at + 10, true);
    const size = v.getUint32(at + 24, true);
    const nameLen = v.getUint16(at + 28, true), extraLen = v.getUint16(at + 30, true), commentLen = v.getUint16(at + 32, true);
    const local = v.getUint32(at + 42, true);
    const name = dec.decode(b.subarray(at + 46, at + 46 + nameLen));
    if (v.getUint32(local, true) !== 0x04034b50) throw new Error(`${name}: 지역 머리가 없습니다`);
    const lNameLen = v.getUint16(local + 26, true), lExtraLen = v.getUint16(local + 28, true);
    const lName = dec.decode(b.subarray(local + 30, local + 30 + lNameLen));
    const start = local + 30 + lNameLen + lExtraLen;
    const bytes = b.slice(start, start + size);
    const crc = v.getUint32(at + 16, true);
    const problems = [];
    if (lName !== name) problems.push("지역 머리의 이름이 다름");
    if (v.getUint32(local + 14, true) !== crc || v.getUint32(local + 18, true) !== size || v.getUint32(local + 22, true) !== size) problems.push("지역 머리의 CRC 나 크기가 다름");
    if (v.getUint32(at + 20, true) !== size) problems.push("압축 크기와 크기가 다름");
    if (crc32(bytes) !== crc) problems.push("CRC 가 내용과 다름");
    if (!(v.getUint16(at + 8, true) & 0x0800) || !(v.getUint16(local + 6, true) & 0x0800)) problems.push("UTF-8 표시가 없음");
    out[name] = { method, madeBy: v.getUint16(at + 4, true), attr: v.getUint32(at + 38, true), bytes, problems };
    at += 46 + nameLen + extraLen + commentLen;
  }
  return out;
}

let frameEl = null;
async function openWorkshop() {
  const f = document.createElement("iframe");
  frameEl = f;
  f.title = "작업실";
  f.src = "workshop.html?selftest=1";
  document.getElementById("frame-box").append(f);
  await new Promise((res) => f.addEventListener("load", res, { once: true }));
  const w = f.contentWindow;
  await w.workshop.started;
  return w;
}

const proofs = (w) => [...w.document.querySelectorAll("#runs pre.out")];

// 창 w 에서 요소 e 가 스크롤 없이 온전히 보이는가: 면주의 아래, 창의 아래 끝의 위(PG-22)
function inView(w, e) {
  if (!e || !e.getClientRects().length) return false;
  const r = e.getBoundingClientRect();
  return r.height > 0 && r.top >= w.document.querySelector(".runhead").getBoundingClientRect().bottom - 1 && r.bottom <= w.innerHeight + 1;
}

// 보증이 약해졌을 때의 별색 주. 교정 내역과 [직전 판과 견주기]가 같은 글을 쓴다: 고친 쪽은 직전 쇄나 직전 판이 아니라 지금 원고다(PG-23)
const WEAKER = "조판자 주지금 원고에서 진술의 보증이 약해졌습니다(별색의 약화 줄). 검사를 통과하려고 진술을 약하게 고친 것이 아닌지 보십시오. 사람의 재승인이 필요합니다.";

// 작업실의 자체 검사 열쇠에서 쇄를 지운다. 쇄가 남아 있으면 그 뒤의 [찍기]마다 교정 내역의 diff 가 더 돌기 때문이다(PG-08a). 쇄는 제 열쇠에
// 있고, 그 전의 판은 원고의 책에 두었다(PG-24)
const BOOK_KEY = "goethe-workshop:v1:selftest", SHELF_KEY = BOOK_KEY + ":impressions";
const stored = (k) => JSON.parse(localStorage.getItem(k)) || {};
function clearImpressions() {
  try {
    localStorage.removeItem(SHELF_KEY);
    localStorage.setItem(BOOK_KEY, JSON.stringify({ ...stored(BOOK_KEY), impressions: {} }));
  } catch { /* 저장이 막혀 있으면 쇄도 없다 */ }
}

async function main() {
  const [manifest, frames, examples, expected, fidelity] = await Promise.all([
    getJSON("engine/manifest.json"), getJSON("engine/frames.json"), getJSON("engine/examples.json"), getJSON("lab/expected.json"),
    getJSON("engine/selftest.json"),
  ]);
  try { for (const k of [BOOK_KEY, SHELF_KEY]) localStorage.removeItem(k); } catch { /* 저장이 막혀도 나머지는 돈다 */ }
  let w = await openWorkshop();
  let api = w.workshop;
  const t0 = performance.now();
  const info = await api.ready();
  row("판: Pyodide와 Python", info.pyodideVersion === manifest.pyodide.version && info.pythonVersion === manifest.pyodide.python,
    `Pyodide ${info.pyodideVersion} (manifest ${manifest.pyodide.version}), Python ${info.pythonVersion} (manifest ${manifest.pyodide.python}), 준비 ${Math.round(performance.now() - t0)}ms`);

  // 완료 조건 1: 틀 셋의 견본에서 교정지의 textContent 가 네이티브 CLI 의 출력과 같다.
  for (const frame of frames.frames) {
    if (frame.kind === "vocabulary") continue;   // 견본이 없는 틀은 아래 "새 어휘 틀"에서 본다
    for (const sample of frame.samples) {
      api.selectFrame(frame.id, sample.id);
      const r = await api.print();
      let ps = proofs(w);
      if (ps.length < 2 && r.run && r.run.exit === 0) { await api.questions(); ps = proofs(w); }
      const exp = sample.expected;
      const c = ps[0] ? ps[0].textContent : "";
      const q = ps[1] ? ps[1].textContent : "";
      const okC = c === exp.check.stdout && ps[0].dataset.exit === String(exp.check.exit);
      const okQ = q === exp.questions.stdout && ps[1] && ps[1].dataset.exit === String(exp.questions.exit);
      row(`교정지: ${frame.title} / ${sample.title} / check`, okC, firstDiff(c, exp.check.stdout) || `${c.length}자, 종료 ${exp.check.exit}`);
      row(`교정지: ${frame.title} / ${sample.title} / questions`, okQ, firstDiff(q, exp.questions.stdout) || `${q.length}자, 종료 ${exp.questions.exit}`);
      const label = w.document.getElementById("btn-questions").textContent;
      row(`질문 뽑기 단추: ${frame.title} / ${sample.title}`, label.includes(`변이 ${sample.mutants}개`) && !w.document.getElementById("btn-questions").disabled, label);
    }
  }

  // 완료 조건 5: check 가 실패한 원고에서는 [질문 뽑기]가 꺼져 있다.
  {
    const order = frames.frames.find((f) => f.id === "order");
    const bad = order.cannot.find((x) => x.id === "order-total");
    api.selectFrame("order", "place-order");
    api.loadFiles(api.sampleFiles("order", "place-order", bad.edits));
    await api.print();
    const b = w.document.getElementById("btn-questions");
    row("질문 뽑기 단추: check 가 실패한 원고", b.disabled, b.textContent);
  }

  // 완료 조건 4: Traceback 이 나는 입력에서 화면에 Traceback 글자가 없고 조판자 주가 뜬다.
  // 검사기가 아직 Traceback 으로 죽는 원고를 직접 만든다. 카드의 "쓸 수 없는 것"과 함정은 검사기가 고쳐지면
  // 오류 한 줄로 바뀌므로 쓰지 않는다(goethe-lang C-06 이 entity-name 과 world-unknown-field 를 오류로 바꿨다).
  // 기능 파일의 첫 줄도 goethe-lang C-21 뒤로 오류 한 줄이어서, 평가 중에 나는 예외 둘로 바꿨다(잘못된 입력 97종의
  // E05, V08). 그 가운데 "불변식이 이름을 수와 비교함"은 goethe-lang C-42(평가 반복 2바퀴의 오류 2) 뒤로 오류 한 줄
  // (value-kind)이 되어 뺐다. 남은 하나도 고쳐지면 검사기 안의 예외를 일부러 일으키는 방식으로 바꿔야 한다.
  // 남은 하나(매개변수 없는 정의의 뺄셈, 탐색의 IndexError)는 goethe-lang C-37 사가 고쳐, 정의 본문의 괄호 200겹
  // (RecursionError)으로 바꿨다(goethe-lang 결정 229, PR #180 의 남은 질문 55). 괄호의 겹은 goethe-lang C-70 이 상한을 두어 오류
  // 한 줄이 되었으므로, 더하기를 1000번 이은 정의 본문으로 바꿨다(결정 384).
  {
    const cases = [
      ["정의 본문의 더하기 1000번", "order", "place-order", (files) => { files.vocab.text = files.vocab.text.replace("is (stock.on_hand - stock.reserved)", "is (stock.on_hand - stock.reserved" + " + 0".repeat(1000) + ")"); return files; }],
    ];
    for (const [name, fid, sid, make] of cases) {
      api.selectFrame(fid, sid);
      api.loadFiles(make(api.sampleFiles(fid, sid)));
      const r = await api.print();
      const text = w.document.body.innerText;
      const notes = w.document.getElementById("notes");
      const ok = Boolean(r.run && r.run.crash) && !text.includes("Traceback") && !notes.hidden
        && notes.textContent.includes("조판자 주") && notes.textContent.includes(`검사기가 이 원고를 읽다가 멈췄습니다 (${r.run.crash.exception}`);
      row(`멈춤: ${name}`, ok, r.run && r.run.crash ? `${r.run.crash.exception} (${r.run.crash.function}) · ${notes.textContent.slice(0, 120)}` : JSON.stringify(r).slice(0, 200));
    }
  }

  // 원문 칸 하나에서 화면이 가리키는 줄(PG-22): 띠를 그은 줄(--lit 은 그 줄의 위 끝)과 별색의 줄 번호. 칸에서 고른 글과 초점도 읽는다
  const shown = (t) => {
    const lh = parseFloat(w.getComputedStyle(t).lineHeight);
    const from = t.selectionStart, to = t.selectionEnd;
    return {
      lit: t.classList.contains("lit") ? Math.round(parseFloat(t.style.getPropertyValue("--lit")) / lh) + 1 : 0,
      nums: [...w.document.querySelectorAll(`#g-${t.id.slice(2)} b`)].map((e) => Number(e.textContent)),
      line: t.value.slice(0, from).split("\n").length,
      picked: t.value.slice(from, to),
      focused: w.document.activeElement === t,
    };
  };
  // 찍은 뒤에는 원고를 고르지도 초점을 옮기지도 않고 그 줄에 띠를 긋는다. [그 줄로]를 누르면 그 줄로 가서 고른다(설계 3.5절).
  // 찍은 직후에 이어 친 글이 고른 줄을 지우지 않게 한 것이다(PG-22)
  const pointsAt = (t, want) => {
    const before = shown(t);
    const spot = w.document.getElementById("spot");
    const go = spot.querySelector("button");
    if (go) go.click();
    const after = shown(t);
    const ok = want > 0 && !before.focused && !before.picked && before.lit === want && before.nums.includes(want) && !spot.hidden && spot.textContent.includes(`${want}번째 줄`)
      && Boolean(go) && after.focused && after.line === want && after.picked === t.value.split("\n")[want - 1];
    return { ok, note: `${t.id} 띠 ${before.lit}번째 줄 (기대 ${want}) · 별색 번호 ${before.nums.join(", ") || "없음"} · 찍은 뒤 고른 글 ${JSON.stringify(before.picked)} · `
      + `[그 줄로] 뒤 ${after.line}번째 줄 ${JSON.stringify(after.picked).slice(0, 60)} · ${spot.hidden ? "자리 줄 없음" : spot.textContent}` };
  };

  // 2단계 조건 6(PG-03): 틀린 줄이 원문 입력에 보인다. 검사기가 결과에 실은 자리(파일과 줄)를 원문 칸이
  // 가리키는지 본다. 기대하는 줄은 고친 글이 든 줄이다. 줄 번호는 결과에서 읽지 않고 원문에서 센다.
  {
    const cases = [
      ["범위", "world", (files) => { files.world.text = files.world.text.replace("order o1: checkout k1, A x 2, B x 1", "order o1: checkout k1, A x 2, B x 1 total 30000"); return files; }, "total 30000"],
      // 이어 쓴 줄 안의 틀린 줄은 문장이 시작하는 줄로 온다(설계 4절 "남는 한계"). 그래서 기대하는 줄은 define 줄이다.
      ["어휘", "vocab", (files) => { files.vocab.text = files.vocab.text.replace("is (stock.on_hand - stock.reserved)", "is (stock.on_hand -"); return files; }, "define available(stock)"],
      // 행이 빠진 표의 빈 칸(empty-cell)은 생애 주기 표의 머리줄로 온다(2단계 조건 4의 줄 18).
      ["기능", "feature", (files) => { files.feature.text = examples.files["place_order_missing_row.goethe"]; return files; }, "lifecycle Order.state"],
    ];
    for (const [title, role, make, mark] of cases) {
      api.selectFrame("order", "place-order");
      api.loadFiles(make(api.sampleFiles("order", "place-order")));
      const t = w.document.getElementById("f-" + role);
      t.setSelectionRange(0, 0);
      w.document.getElementById("btn-print").focus();
      const r = await api.print();
      const at = pointsAt(t, t.value.split("\n").findIndex((l) => l.includes(mark)) + 1);
      row(`틀린 줄: ${title} 파일의 줄에 띠를 긋고, [그 줄로]가 그 줄을 고른다`, Boolean(r.run) && r.run.exit !== 0 && at.ok, at.note);
    }
  }

  // 찍는 동안 원고를 고쳤으면 옛 줄 번호로 지금의 글을 가리키지 않는다(초점도 옮기지 않는다).
  {
    api.selectFrame("order", "place-order");
    const files = api.sampleFiles("order", "place-order");
    files.world.text = files.world.text.replace("order o1: checkout k1, A x 2, B x 1", "order o1: checkout k1, A x 2, B x 1 total 30000");
    api.loadFiles(files);
    w.document.getElementById("request").focus();
    const p = api.print();
    const fw = w.document.getElementById("f-world");
    fw.value = "-- 찍는 동안 더한 줄\n" + fw.value;
    fw.dispatchEvent(new w.Event("input"));
    w.document.getElementById("request").focus();
    const r = await p;
    const spot = w.document.getElementById("spot");
    const at = shown(fw);
    row("틀린 줄: 찍는 동안 고친 원고에서는 줄을 가리키지 않는다", Boolean(r.run) && r.run.exit === 2 && w.document.activeElement.id === "request" && spot.hidden && !at.lit && !at.nums.length,
      `초점 ${w.document.activeElement && w.document.activeElement.id} · 자리 줄 ${spot.hidden ? "감춤" : spot.textContent} · 띠 ${at.lit} · 별색 번호 ${at.nums.length}개`);
  }

  // diff 의 첫 오류가 직전 판(칸에 없는 파일)의 자체 검사에서 났어도, 지금 판의 틀린 자리는 그대로 남는다. 직전 판은 늘 읽힌 판이다
  // (PG-22. 그 전에는 읽지 못한 판도 직전 판이 되어 diff 가 종료 2로 끝났다).
  {
    api.selectFrame("order", "place-order");
    const broken = api.sampleFiles("order", "place-order");
    broken.feature.text = broken.feature.text.split("\n").filter((l) => !/^\s*\| 7 /.test(l)).join("\n").replace("\n", "\n-- 한 줄 밀린 직전 판\n");
    api.loadFiles(broken);
    await api.print();
    const ff = w.document.getElementById("f-feature");
    ff.value = examples.files["place_order_missing_row.goethe"];
    ff.dispatchEvent(new w.Event("input"));
    await api.print();
    const before = w.document.getElementById("spot").textContent;
    const r = await api.compare();
    const spot = w.document.getElementById("spot");
    const first = r.run && r.run.result.diagnostics.find((d) => d.severity === "error");
    const mine = w.document.getElementById("n-feature").textContent;
    row("틀린 줄: 직전 판에서 난 diff 의 오류가 지금 판의 틀린 자리를 지우지 않는다", Boolean(first) && r.run.exit === 1 && first.location.file !== mine && before.includes("번째 줄")
      && !before.includes(`${first.location.line}번째 줄`) && !spot.hidden && spot.textContent === before,
      `diff 종료 ${r.run ? r.run.exit : JSON.stringify(r).slice(0, 80)} · 첫 오류 ${first ? `${first.location.file}:${first.location.line}` : "없음"} · 전 "${before}" · 뒤 "${spot.hidden ? "감춤" : spot.textContent}"`);
  }

  // 새 어휘 틀(설계 10절 "새 어휘 틀", PG-11). 견본이 없는 틀이다. 사람은 어휘와 범위 두 칸만 쓰고, 기능 칸에는
  // 작업실이 대는 읽기 전용 뼈대가 놓인다. 검사기는 고치지 않았다. 아래 번호는 그 절의 완료 판정 조건이다.
  {
    const nv = frames.frames.find((f) => f.kind === "vocabulary");
    const doc = w.document;
    const at = (id) => doc.getElementById(id);
    const blank = nv.samples[0];
    const READ = "검사기가 어휘와 범위를 읽었습니다. 기능은 보지 않았습니다";
    const noVerdict = (text) => !/통과|checked up to|증거/.test(text);

    // 조건 1: 머리줄만 있는 어휘와 범위에서 [찍기]를 누르면 Traceback 글자가 없고 판정 줄에 검사기의 말이 실린다.
    {
      api.selectFrame(nv.id, blank.id);
      const start = ["vocab", "world"].map((r) => at("f-" + r).value);
      const r = await api.print();
      const pre = proofs(w)[0];
      const verdict = at("verdict").textContent;
      const ok = Boolean(r.run) && !r.run.crash && start.every((t) => t.split("\n").length === 2 && t.endsWith("\n"))
        && Boolean(pre) && pre.textContent === blank.expected.check.stdout && pre.dataset.exit === String(blank.expected.check.exit)
        && verdict.includes("절 'lifecycle' 이(가) 없습니다") && at("notes").textContent.includes("one of 필드를 어휘에 하나 적고") && !doc.body.innerText.includes("Traceback");
      row("새 어휘: 머리줄만 있는 원고에서 검사기의 말로 끝난다 (Traceback 없음)", ok,
        `판정 줄 "${verdict}" · 종료 ${r.run ? r.run.exit : JSON.stringify(r).slice(0, 80)} · ${firstDiff(pre ? pre.textContent : "", blank.expected.check.stdout) || "교정지가 CLI 와 같음"}`);
    }

    // 뼈대는 읽기 전용이고 uses 가 어휘 칸 첫 줄의 이름을 따른다. 카드의 입력마다 빌드가 찍은 뼈대와 글자까지 같다.
    {
      api.selectFrame(nv.id, blank.id);
      const fv = at("f-vocab"), ff = at("f-feature");
      const before = ff.value;
      fv.value = "vocabulary Renamed  owner: human\n";
      fv.dispatchEvent(new w.Event("input"));
      const renamed = ff.value.split("\n")[0];
      fv.value = "-- 이름이 없는 첫 줄\n";
      fv.dispatchEvent(new w.Event("input"));
      const nameless = ff.value.split("\n")[0];
      const items = [...nv.catches, ...nv.misses, ...nv.limits];
      const same = items.every((x) => api.skeletonFor(nv.id, x.files.vocab) === x.files.feature);
      const ok = ff.readOnly && !at("skeleton-note").hidden && before === blank.files[blank.names.feature]
        && renamed === "feature Sketch uses Renamed  grammar: 2" && nameless === `feature Sketch uses ${nv.skeleton.fallback}  grammar: 2` && same;
      row("새 어휘: 뼈대는 읽기 전용이고 uses 가 어휘 첫 줄의 이름을 따른다", ok,
        `읽기 전용 ${ff.readOnly} · 고친 뒤 "${renamed}" · 이름이 없을 때 "${nameless}" · 카드의 입력 ${items.length}개의 뼈대가 빌드와 같음 ${same}`);
    }

    // 조건 2: 해석 오류의 시험 입력 다섯마다 "틀린 자리"가 그 파일과 줄을 가리키고 원문 칸의 그 줄에 띠가 그어진다.
    // 기대하는 줄은 결과에서 읽지 않고 원문에서 센다(카드가 표시한 글이 든 줄).
    for (const id of ["owner-robot", "effect-twice", "effect-target", "define-result", "world-unknown-field"]) {
      const item = nv.catches.find((x) => x.id === id);
      api.tryVocabItem(nv.id, "catches", id);
      const t = at("f-" + item.mark.file);
      const quiet = !doc.querySelector("textarea.src.lit");   // 견본을 고친 입력이 아니라 통째로 다른 어휘라, 찍기 전에는 가리킬 줄이 없다
      t.setSelectionRange(0, 0);
      at("btn-print").focus();
      const r = await api.print();
      const want = t.value.split("\n").indexOf(item.mark.text) + 1;
      const got = pointsAt(t, want);
      const ok = quiet && Boolean(r.run) && r.run.exit === 2 && got.ok
        && at("spot").textContent.includes(`${blank.names[item.mark.file]}의 ${want}번째 줄`) && !doc.body.innerText.includes("Traceback");
      row(`새 어휘: 틀린 자리가 그 파일과 줄을 가리킨다 (${item.title.replace(/`/g, "")})`, ok, got.note);
    }

    // 조건 3: 어휘와 범위가 읽힌 원고에서 판정 줄과 카드에 "통과", "checked up to", "증거"가 판정으로 나오지 않는다.
    // 뼈대의 진단은 판정 줄에서 오류로 세지 않고, 틀린 자리로 가리키지도 않는다.
    {
      api.tryVocabItem(nv.id, "misses", "unused-type");      // unused-define-field 는 goethe-lang C-70 부터 잡는 것이다(결정 386)
      const r = await api.print();
      const v = at("verdict");
      const notes = at("notes");
      const scope = at("scope").textContent;
      const errs = r.run ? r.run.result.diagnostics.filter((d) => d.severity === "error") : [];
      const ok = Boolean(r.run) && r.run.exit === 1 && errs.length > 0 && errs.every((d) => d.location.role === "feature" && nv.skeleton.codes.includes(d.code))
        && v.textContent === READ && noVerdict(v.textContent) && v.querySelectorAll(".spot").length === 0 && at("spot").hidden
        && !notes.hidden && notes.textContent.includes("작업실이 댄 뼈대") && /checked up to —/.test(scope) && !/checked up to [^—]/.test(scope);
      row("새 어휘: 읽힌 원고는 통과라고 하지 않고 뼈대의 진단을 오류로 세지 않는다", ok,
        `판정 줄 "${v.textContent}" · 종료 ${r.run ? r.run.exit : "?"} · 뼈대의 진단 ${errs.map((d) => d.code).join(", ")} · 자리 줄 ${at("spot").hidden ? "감춤" : at("spot").textContent} · 면주 "${scope}"`);
      at("frame-card").open = true;
      const card = at("frame-card-body").textContent;
      row("새 어휘: 카드에 통과, checked up to, 증거가 판정으로 나오지 않는다",
        noVerdict(card) && card.includes("검사기가 잡는 것") && card.includes("검사기가 잡지 못하는 것") && card.includes("알려진 한계"),
        `카드 ${card.length}자 · 넣어 보기 ${doc.querySelectorAll("#frame-card-body button.try").length}개`);
      at("frame-card").open = false;
    }

    // 뼈대가 채울 수 없는 어휘의 오류(뺄셈이 있는 정의의 since)는 종료 1 이어도 오류로 세고 그 줄을 가리킨다.
    {
      const item = nv.limits.find((x) => x.id === "subtraction-since");
      api.tryVocabItem(nv.id, "limits", item.id);
      const r = await api.print();
      const t = at("f-" + item.mark.file);
      const want = t.value.split("\n").indexOf(item.mark.text) + 1;
      const line = shown(t).lit;
      const v = at("verdict").textContent;
      const ok = Boolean(r.run) && r.run.exit === 1 && v.startsWith("결과: 어휘나 범위에 오류가 있습니다") && v.includes("오류 1") && v !== READ
        && want > 0 && line === want && !at("spot").hidden && at("notes").textContent.includes("알려진 한계");
      row("새 어휘: 뼈대가 채울 수 없는 어휘의 오류는 오류로 센다 (뺄셈이 있는 정의)", ok,
        `판정 줄 "${v}" · ${t.id} ${line}번째 줄 (기대 ${want}) · 자리 줄 ${at("spot").hidden ? "감춤" : at("spot").textContent}`);
    }

    // 조건 6: 이 틀에서는 [청탁서 복사] 둘, [질문 뽑기], [직전 판과 견주기]가 꺼져 있고 까닭이 적혀 있다.
    // 다른 틀로 옮기면 다시 켜지고 기능 칸도 고칠 수 있다.
    {
      api.tryVocabItem(nv.id, "misses", "unused-type");
      await api.print();
      const ids = ["btn-questions", "btn-diff", "btn-brief-chat", "btn-brief-agent"];
      const off = ids.filter((id) => at(id).disabled && at(id).title.includes("뼈대") || at(id).disabled && at(id).title.includes("청탁서"));
      const why = at("frame-off");
      const shown = !why.hidden && ["질문 뽑기", "직전 판과 견주기", "청탁서 복사", "뼈대"].every((x) => why.textContent.includes(x));
      const q = await api.questions();
      const c = await api.compare();
      api.selectFrame("order", "place-order");
      const back = !at("btn-brief-chat").disabled && !at("btn-brief-agent").disabled && !at("btn-brief-chat").title
        && why.hidden && !at("f-feature").readOnly && at("skeleton-note").hidden;
      row("새 어휘: 질문 뽑기, 직전 판과 견주기, 청탁서 복사가 꺼져 있고 까닭이 적혀 있다", off.length === ids.length && shown && Boolean(q.refused) && Boolean(c.refused) && back,
        `꺼진 단추 ${off.length}/${ids.length} · 까닭의 글 ${shown} · 질문 ${JSON.stringify(q).slice(0, 40)} · 견주기 ${JSON.stringify(c).slice(0, 40)} · 다른 틀에서 되돌아옴 ${back}`);
    }

    // 들이기는 어휘와 범위만 받고, 내려받기는 어휘와 범위 둘만 낸다(뼈대는 사람이 쓴 글이 아니다).
    {
      api.selectFrame(nv.id, blank.id);
      const enc = new TextEncoder();
      const item = nv.misses.find((x) => x.id === "unused-type");
      const refused = await api.importFiles([new File([enc.encode("feature F uses Lockers\n")], "f.goethe"),
        new File([enc.encode(item.files.vocab)], "lockers.goethe")]);
      const untouched = at("f-vocab").value === blank.files[blank.names.vocab];
      const took = await api.importFiles([new File([enc.encode(item.files.vocab)], "lockers.goethe"), new File([enc.encode(item.files.world)], "tiny.world")]);
      const follows = at("f-feature").value === item.files.feature && at("f-feature").readOnly;
      const zip = await readZip(api.zipBlob());
      const r = await api.print();
      row("새 어휘: 기능 파일은 들이지 않고, 내려받기는 어휘와 범위 둘만 낸다",
        refused.took.length === 0 && refused.refused.length === 1 && untouched && took.took.join(",") === "vocab,world" && follows
        && Object.keys(zip).sort().join(",") === "lockers.goethe,tiny.world" && Boolean(r.run) && at("verdict").textContent === READ,
        `받지 못한 것 ${refused.refused.join(" / ")} · 들인 것 ${took.took.join(", ")} · 뼈대가 따라옴 ${follows} · zip ${Object.keys(zip).join(", ")} · 판정 줄 "${at("verdict").textContent}"`);
    }
  }

  // 2단계 조건 7(PG-03): 질문 뽑기에 "변이 n / N" 꼴의 진행이 보인다. 변이마다 한 번씩이다.
  {
    const order = frames.frames.find((f) => f.id === "order");
    const sample = order.samples[0];
    api.selectFrame("order", sample.id);
    await api.print();
    const seen = [];
    const busy = w.document.getElementById("busy-text");
    const obs = new w.MutationObserver(() => { const m = /변이 (\d+) \/ (\d+)/.exec(busy.textContent); if (m) seen.push(m[0]); });
    obs.observe(busy, { childList: true, characterData: true, subtree: true });
    const aloud = w.document.getElementById("busy-aloud");
    const heard = [];
    const ear = new w.MutationObserver(() => { if (aloud.textContent) heard.push(aloud.textContent); });
    ear.observe(aloud, { childList: true, characterData: true, subtree: true });
    const t = performance.now();
    const r = await api.questions();
    const took = performance.now() - t;
    obs.disconnect();
    ear.disconnect();
    // 화면 읽기에는 변이의 수를 빼고 상태만 한 번씩 알린다. 0.6초 안에 끝나면 판정만 알린다(PG-22)
    row("진행은 화면 읽기에 상태마다 한 번 알린다 (변이의 수는 빼고)", aloud.getAttribute("role") === "status" && !aloud.textContent && new Set(heard).size === heard.length
      && !heard.some((x) => /\d/.test(x)) && (took < 1500 || heard.includes("질문을 뽑는 중입니다…")), `알린 말 ${heard.join(", ") || "없음"} (${Math.round(took)}ms)`);
    const distinct = [...new Set(seen)];
    const want = Array.from({ length: sample.mutants }, (_, i) => `변이 ${i + 1} / ${sample.mutants}`);
    row("질문 뽑기의 진행: 변이마다 \"변이 n / N\"이 보인다", Boolean(r.run) && r.run.exit === 0 && want.every((x) => distinct.includes(x)) && distinct.length === want.length,
      `본 것 ${distinct.join(", ") || "없음"} (변이 ${sample.mutants}개)`);
    // 그 앞에는 검사기가 묻지 않은 변이의 목록이 길다(PG-22)
    const link = [...w.document.querySelectorAll("#verdict a")].find((x) => x.textContent.startsWith("질문 "));
    const to = link ? w.document.getElementById(link.getAttribute("href").slice(1)) : null;
    row("판정 줄의 \"질문 n개\"는 사람이 답할 질문의 첫 줄로 간다", Boolean(to) && Boolean(to.closest("#runs")) && to.textContent.startsWith(`사람이 답해야 하는 ${link.textContent}`),
      `${link ? link.textContent : "고리 없음"} · 간 줄 "${to ? to.textContent.slice(0, 60).trim() : ""}"`);
  }

  // 질문 뽑기의 감시는 변이 단위다(설계 4절 "진행과 벽시계"): 진행 알림 사이가 정한 시간을 넘을 때만 끊고, 끊으면
  // 그때까지 끝낸 변이의 수를 조판자 주에 남긴다.
  // (가) 변이마다 진전이 있으면 정한 시간보다 오래 돌아도 끊지 않는다. 총 시간으로 끊는 감시라면 여기서 끊긴다.
  //     이 기계에서 질문 뽑기 전체가 정한 시간보다 짧게 끝나면 가를 수 없으므로 건너뛴 것으로 적는다.
  // (나) 진전 없는 시간을 아주 짧게 주면 끊긴다.
  {
    // 입력(주문 4개 범위)과 배수는 빌드가 selftest.json 의 questionWatch 로 싣는다(press/build.py 의 QUESTION_WATCH).
    // 정한 시간은 같은 판에서 같은 입력으로 돌린 check 의 시간에 비례한다. 진행 알림 사이의 가장 긴 간격은 상태
    // 공간 전체를 처음 탐색하는 변이에서 나고 그 탐색은 check 의 탐색과 같은 크기여서, 판이 느려지면 함께 늘어난다.
    // 고정한 3500ms 는 CI 의 브라우저에서 변이 4번의 간격이 그것을 넘어 끊겼다. 여유는 press/test_press.py 가 잰다.
    const qw = fidelity.questionWatch;
    const name = "질문 뽑기의 감시: 변이마다 진전이 있으면 정한 시간보다 오래 돌아도 끊지 않는다";
    api.selectFrame(qw.frame, qw.sample);
    api.loadFiles(api.sampleFiles(qw.frame, qw.sample, qw.edits));
    const p = await api.print();
    if (!p.run || p.run.exit !== 0) {
      row(name, false, `check 가 통과하지 않았습니다 · ${JSON.stringify(p).slice(0, 160)}`);
    } else {
      const checkMs = p.run.ms;
      const IDLE = Math.round(qw.idlePerCheck * checkMs);
      const rule = `정한 시간 ${IDLE}ms (check ${Math.round(checkMs)}ms × ${qw.idlePerCheck})`;
      api.setQuestionsIdleMs(IDLE);
      const r = await api.questions();
      api.setQuestionsIdleMs(null);
      const took = r.run ? r.run.ms : 0;
      const d = r.detail || {};
      if (r.run && took <= IDLE) {
        row(name, true, `질문 뽑기가 ${Math.round(took)}ms 에 끝나 ${rule} 보다 짧아 가를 수 없습니다`, { skipped: true });
      } else {
        row(name, Boolean(r.run) && r.run.exit === 0,
          r.run ? `질문 뽑기 ${Math.round(took)}ms, ${rule}`
            : `끊김 ${d.cut || "없음"} · ${d.progress ? `변이 ${d.progress.done} / ${d.progress.total}까지 끝냄` : "끝낸 변이 없음"} · 보이는 시간 ${Math.round(d.visibleMs || 0)}ms · ${rule} · ${JSON.stringify(r).slice(0, 120)}`);
      }
    }
    api.selectFrame("order", "place-order");
    await api.print();
    api.setQuestionsIdleMs(1);
    const c = await api.questions();
    api.setQuestionsIdleMs(null);
    const d = c.detail || {};
    const notes = w.document.getElementById("notes").textContent;
    const said = d.progress ? `변이 ${d.progress.done} / ${d.progress.total}까지 끝낸 뒤` : "첫 변이를 끝내기 전에";
    row("질문 뽑기의 감시: 진전이 없으면 끊고 끝낸 변이의 수를 남긴다", c.error === "cut" && d.cut === "idle" && notes.includes("진전이 없어") && notes.includes(said),
      `끊김 ${d.cut || "없음"} · ${notes.slice(0, 160)}`);
    await api.ready();
  }

  // 완료 조건 2: 세 파일을 끌어다 놓으면 들어오고, 내려받은 파일(zip)은 들인 파일과 바이트까지 같다.
  {
    const sample = frames.frames[0].samples[0];
    const enc = new TextEncoder();
    const vocab = enc.encode(sample.files[sample.names.vocab].replace(/\n/g, "\r\n"));
    const withBom = new Uint8Array([0xef, 0xbb, 0xbf, ...enc.encode(sample.files[sample.names.world])]);
    const feature = enc.encode(sample.files[sample.names.feature]);
    const given = [
      new File([vocab], sample.names.vocab), new File([withBom], sample.names.world), new File([feature], sample.names.feature),
      new File([enc.encode("hello\n")], "notes.txt"),
    ];
    api.selectFrame("machine", "approval");
    const dt = new w.DataTransfer();
    for (const f of given) dt.items.add(new w.File([f], f.name));
    const over = new w.DragEvent("dragover", { dataTransfer: dt, bubbles: true, cancelable: true });
    w.document.dispatchEvent(over);
    const notCancelled = w.document.dispatchEvent(new w.DragEvent("drop", { dataTransfer: dt, bubbles: true, cancelable: true }));
    const res = await w.workshop.lastImport;
    const zip = await readZip(api.zipBlob());
    const same = (a, b) => a && a.length === b.length && a.every((x, i) => x === b[i]);
    const okBytes = same(zip[sample.names.vocab] && zip[sample.names.vocab].bytes, vocab)
      && same(zip[sample.names.world] && zip[sample.names.world].bytes, withBom)
      && same(zip[sample.names.feature] && zip[sample.names.feature].bytes, feature)
      && Object.values(zip).every((e) => e.method === 0 && e.madeBy === 0x0314 && e.attr === 0x81a40000 && e.problems.length === 0);
    const handled = over.defaultPrevented && !notCancelled;
    row("끌어다 놓기와 내려받은 zip: 바이트가 같다 (CRLF, BOM 포함)", okBytes && handled && res.took.length === 3 && res.refused.length === 0 && res.ignored.length === 1 && res.boms.length === 1,
      `들인 것 ${res.took.join(", ")} · 건너뛴 것 ${res.ignored.join(", ")} · BOM ${res.boms.join(", ")} · 브라우저 기본 동작 막음 ${handled} · zip ${Object.entries(zip).map(([n, e]) => n + (e.problems.length ? "(" + e.problems.join(", ") + ")" : "")).join(", ")}`);
  }

  // 들인 파일의 줄 끝과 BOM 은 내려받은 파일을 CLI 로 돌린 결과와 같은 결과를 낸다.
  for (const c of fidelity.cases) {
    const enc = new TextEncoder();
    const files = ["vocab", "world", "feature"].map((r) => new File([enc.encode(c.files[r].text)], c.files[r].name));
    await api.importFiles(files);
    const r = await api.print();
    const got = r.run ? r.run.stdout : "";
    const pre = proofs(w)[0];
    row(`들인 원고와 CLI: ${c.title}`, r.run && got === c.expected.stdout && r.run.exit === c.expected.exit && pre && pre.textContent === c.expected.stdout,
      r.run ? firstDiff(got, c.expected.stdout) || `종료 ${r.run.exit}, ${got.split("\n")[0]}` : JSON.stringify(r).slice(0, 200));
  }

  // 받지 않는 파일: UTF-8 이 아닌 것, 점으로 시작하는 이름. 화면에 Traceback 이 없다.
  {
    const res = await api.importFiles([new File([new Uint8Array([0xc7, 0xd1, 0x0a])], "euckr.goethe"),
      new File([new TextEncoder().encode("feature F uses X\n")], ".draft.goethe")]);
    api.selectFrame("order", "place-order");
    const files = api.sampleFiles("order", "place-order");
    files.feature.name = ".draft.goethe";
    api.loadFiles(files);
    const r = await api.print();
    const text = w.document.body.innerText;
    row("받지 않는 파일과 이름", res.took.length === 0 && res.refused.length === 2 && Boolean(r.refused) && !text.includes("Traceback"),
      `받지 못한 것 ${res.refused.join(" / ")} · 찍기 ${r.refused || JSON.stringify(r).slice(0, 100)}`);
  }

  // 들이기는 한 덩어리다: 하나라도 받지 못하면 아무것도 들이지 않는다(옛 파일과 섞인 원고를 검사하지 않는다).
  {
    api.selectFrame("machine", "approval");
    const before = ["vocab", "world", "feature"].map((r) => w.document.getElementById("f-" + r).value);
    const order = frames.frames[0].samples[0];
    const enc = new TextEncoder();
    const res = await api.importFiles([new File([new Uint8Array([0x76, 0x6f, 0xff, 0x0a])], order.names.vocab),
      new File([enc.encode(order.files[order.names.world])], order.names.world),
      new File([enc.encode(order.files[order.names.feature])], order.names.feature)]);
    const after = ["vocab", "world", "feature"].map((r) => w.document.getElementById("f-" + r).value);
    row("들이기는 한 덩어리다 (셋 가운데 하나를 받지 못하면 아무것도 들이지 않는다)",
      res.took.length === 0 && res.refused.length === 1 && before.every((v, i) => v === after[i]), `받지 못한 것 ${res.refused.join(" / ")}`);
  }

  // 찍은 뒤 원고를 고치면 판정 줄과 교정지가 찍은 판의 것임을 밝힌다.
  {
    api.selectFrame("order", "place-order");
    await api.print();
    const ff = w.document.getElementById("f-feature");
    ff.value += "\n";
    ff.dispatchEvent(new w.Event("input"));
    const staleShown = !w.document.getElementById("stale").hidden;
    const scope = w.document.getElementById("scope").textContent;
    row("찍은 뒤 고친 원고: 판정 줄이 찍은 판의 것임을 밝힌다", staleShown && scope.includes("찍은 뒤 바뀜"), `알림 ${staleShown} · 면주 ${scope}`);
  }

  // 알림과 진행이 창 안에 보인다(PG-22): 들이기를 거절한 말, [넣어 보기]가 바꾼 줄과 다음에 누를 [찍기], 찍는 동안의 진행.
  // 견본만 넣어 본 원고는 글이 그대로인 입력(되돌리기 따위)이 와도 내 원고로 저장되지 않는다.
  {
    const doc = w.document;
    const at = (id) => doc.getElementById(id);
    api.selectFrame("order", "place-order");
    w.scrollTo(0, 0);
    await api.importFiles([new File([new Uint8Array([0xc7, 0xd1, 0x0a])], "euckr.goethe")]);
    const refused = inView(w, at("toast")) && at("toast").textContent.length > 0;
    at("frame-card").open = true;
    const tryIt = [...doc.querySelectorAll("#frame-card-body button.try")].pop();   // 카드의 끝: 고친 줄도 [찍기]도 창 몇 개 위에 있다
    tryIt.scrollIntoView({ block: "center" });
    tryIt.click();
    const lit = doc.querySelector("textarea.src.lit");
    const line = lit ? shown(lit).lit : 0;
    const y = lit ? lit.getBoundingClientRect().top + parseFloat(lit.style.getPropertyValue("--lit")) - lit.scrollTop : -1;
    const tried = inView(w, at("toast")) && inView(w, at("btn-print")) && doc.activeElement === at("btn-print") && line > 0 && y > 0 && y < at("bar").getBoundingClientRect().top;
    if (lit) lit.dispatchEvent(new w.Event("input", { bubbles: true }));
    const kept = !at("trial-bar").hidden;
    const p = api.print();
    const running = !at("busy").hidden && inView(w, at("busy")) && at("proof").getAttribute("aria-busy") === "true";
    await p;
    row("알림과 진행이 창 안에 보인다 (들이기 거절, 넣어 보기, 찍는 중)", refused && tried && kept && running,
      `거절 ${refused} · 넣어 보기 ${tried} (${lit ? lit.id : "띠 없음"} ${line}번째 줄) · 글이 그대로인 입력 뒤 넣어 보는 띠가 남음 ${kept} · 진행 ${running}`);
    at("btn-back").click();
  }

  // 찍지 않고 견준 판(PG-22): 판정 줄은 지금 원고를 견준 결과라 흐리지 않고, 거듭 견주어도 결과가 쌓이지 않는다. 검사 결과가 앞서 찍은
  // 판의 것이라는 말은 화면과 옮겨 적는 글에 남는다. 찍은 판을 견주면 검사의 판정도 함께 남는다.
  {
    const doc = w.document;
    const at = (id) => doc.getElementById(id);
    api.selectFrame("order", "place-order");
    await api.print();
    const before = api.proofText();
    const ff = at("f-feature");
    ff.value = examples.files["place_order_v2.goethe"];
    ff.dispatchEvent(new w.Event("input"));
    for (let i = 0; i < 3; i++) await api.compare();
    const n = doc.querySelectorAll('#runs figure[data-kind="diff"]').length;
    const v = at("verdict");
    const mine = !v.classList.contains("is-stale") && v.textContent.startsWith("판정:");
    const said = !at("stale").hidden && at("stale").textContent.includes("찍은 판의 것") && doc.getElementById("btn-copy-proof").disabled === false;
    const OLD = "# 찍은 뒤에 원고를 고쳤다. 아래는 고치기 전에 찍은 판의 결과다.\n";
    const old = doc.querySelectorAll('#runs figure:not([data-kind="diff"])').length;   // 검사가 빠른 기기에서는 질문까지 이어서 뽑아 둘이다
    const copied = !before.includes(OLD) && api.proofText().startsWith(OLD) && api.proofText().split(OLD).length === 1 + old;
    await api.print();
    await api.compare();
    const both = v.textContent.startsWith("결과:") && v.textContent.includes("판정:") && at("stale").hidden && !api.proofText().includes(OLD);
    row("찍지 않고 견준 판: 판정은 지금 원고의 것이고 결과가 쌓이지 않으며, 옛 판의 검사 결과임을 밝힌다", n === 1 && mine && said && copied && both,
      `견준 결과 ${n}개 · 판정 줄 ${mine} · 알림 "${at("stale").hidden ? "" : at("stale").textContent}" ${said} · 옮겨 적은 글 ${copied} · 찍은 뒤 견준 판정 "${v.textContent}"`);
  }

  // 견준 뒤의 원고(PG-22): 더 고치면 판정이 누구의 것인지 말하고, 찍은 판으로 되돌리면 판정도 그 판의 것으로 돌아간다. 오류로 읽지 못한
  // 판은 직전 판으로 삼지 않으므로, 오타를 고쳐 다시 찍으면 오타가 있던 판이 아니라 그 앞의 판과 견준다.
  {
    const at = (id) => w.document.getElementById(id);
    api.selectFrame("order", "place-order");
    const ff = at("f-feature"), v = at("verdict"), diff = at("btn-diff");
    const put = (t) => { ff.value = t; ff.dispatchEvent(new w.Event("input")); };
    const first = ff.value, other = examples.files["place_order_v2.goethe"], typo = first.replace("| Paid ", "| Payd ");
    await api.print();
    const printed = v.textContent;
    put(other);
    await api.compare();
    const said = v.textContent;
    const cut = api.print();
    api.state().engine.stop();
    const left = (await cut).error === "cut" && v.textContent === said && !v.classList.contains("is-stale") && at("stale").textContent.startsWith("견준 결과는")
      && at("notes").textContent.includes("그만두었습니다") && !at("notes").textContent.includes("찍은 판의 것");
    put(other + "\n");
    const moved = v.classList.contains("is-stale") && at("stale").textContent === "견준 뒤에 원고를 더 고쳤습니다. 아래의 판정은 견준 원고의 것이고, 검사 결과는 찍은 판의 것입니다.";
    put(first);
    const back = v.textContent === printed && at("stale").hidden && !v.classList.contains("is-stale") && !w.document.querySelector('#runs figure[data-kind="diff"]');
    row("견준 뒤의 원고: 찍다가 그만두면 견준 판정이 남고, 더 고치면 누구의 판정인지 말하고, 찍은 판으로 되돌리면 그 판의 판정으로 돌아간다", left && moved && back,
      `그만둔 뒤 ${left} · 더 고친 뒤 ${moved} · 되돌린 뒤 ${back} "${v.textContent}"`);
    put(typo);
    const e = await api.print();
    put(first);
    await api.print();
    const same = diff.disabled;
    put(typo);
    await api.print();
    put(other);
    await api.print();
    const c = await api.compare();
    const judged = v.textContent, cut2 = api.print();
    api.state().engine.stop();
    const kept = (await cut2).error === "cut" && judged.includes("판정:") && v.textContent === judged && at("notes").textContent.includes("찍은 판의 것");
    row("찍은 판을 견준 뒤에 찍다가 그만두어도 견준 판정이 판정 줄에 남는다", kept, `그만둔 뒤 "${v.textContent}"`);
    row("읽지 못한 판은 직전 판으로 삼지 않는다", Boolean(e.run) && e.run.exit === 2 && same && Boolean(c.run) && c.run.exit < 2 && judged.includes("판정:"),
      `오타의 종료 ${e.run ? e.run.exit : "없음"} · 오타를 고쳐 되돌아온 판에서 단추가 꺼짐 ${same} · 다른 판과 견준 판정 "${judged}"`);
    // 검사기를 받지 못했거나 검사기가 멈췄을 때의 조판자 주(PG-23): 브라우저의 말(영어)은 마침표가 없어서, 받지 못했을 때는 우리말을 다 적은 뒤 맨 끝에, 멈췄을 때는 괄호 안에 둔다
    const note = () => at("notes").lastElementChild.textContent;
    put(first);
    await api.print();
    await api.ready();
    api.state().engine.fail("TypeError: Failed to fetch");
    const shut = note();
    await api.ready();
    const die = (why) => api.state().engine.worker.dispatchEvent(new w.ErrorEvent("error", { message: why }));
    const crash = async (why) => { await api.ready(); const p = api.print(); die(why); return (await p).error === "cut" ? note() : "끊기지 않음"; };
    const dead = [await crash("Uncaught RuntimeError: unreachable"), await crash("")];
    api.state().engine.fail("TypeError: Failed to fetch");
    const late = async (end) => { const p = api.print(), was = api.state().engine.state; end(); await p; return `(${was}) ${note()}`; };   // [찍기]가 다시 받기를 기다리는 중에
    const midway = await late(() => die("")), quit = await late(() => api.state().engine.stop());
    const kept2 = " 판정 줄과 교정지는 마지막으로 찍은 판의 것입니다.";
    const again = `[찍기]를 누르면 다시 받습니다. 원고는 그대로 있고 내려받을 수 있습니다.${kept2}`;
    row("검사기를 받지 못했거나 멈췄거나 받기를 그만두었을 때의 말: 받지 못했을 때는 우리말을 다 적은 뒤 브라우저의 말을 맨 끝에, 멈췄을 때는 괄호 안에 두고, 풀이가 없는 말을 쓰지 않는다. 찍은 판이 있으면 판정 줄과 교정지가 그 판의 것이라고 말한다",
      shut === `조판자 주검사기를 받지 못했습니다. 인터넷 연결을 확인하고 [찍기]를 다시 누르십시오. 원고는 그대로 있고 내려받을 수 있습니다.${kept2} 브라우저의 말: TypeError: Failed to fetch`
      && dead[0] === `조판자 주검사기가 멈췄습니다 (Uncaught RuntimeError: unreachable).${kept2}` && dead[1] === `조판자 주검사기가 멈췄습니다.${kept2}`
      && midway === `(loading) 조판자 주검사기가 멈췄습니다. ${again}` && quit === `(loading) 조판자 주받기를 그만두었습니다. ${again}`,
      [shut, ...dead, midway, quit].join("\n"));
    await api.print();
  }

  // 판정 줄의 낱말은 교정지의 그 줄로, 교정지의 자리는 원문 칸의 그 줄로 간다(설계 3.4절의 1, 3.5절. PG-22). [달라진 줄만]이 감춘 줄이면
  // 전문을 편다. 줄 번호는 칸의 줄 수와 같다. 어휘의 첫 줄이 틀리면 검사기는 기능의 uses 를 가리키므로, 조판자 주가 어휘 칸을 보게 한다.
  // 파일을 들이면 앞 원고의 줄에 그은 띠를 거둔다.
  {
    const doc = w.document;
    const at = (id) => doc.getElementById(id);
    api.selectFrame("order", "place-order");
    const files = api.sampleFiles("order", "place-order");
    files.feature.text = examples.files["place_order_missing_row.goethe"];
    api.loadFiles(files);
    await api.print();
    const links = [...doc.querySelectorAll("#verdict a")];
    const lands = links.length > 0 && links.every((a) => {
      const to = doc.getElementById(a.getAttribute("href").slice(1));
      const lab = to && to.closest("#runs") && to.querySelector(".lab");
      return Boolean(lab) && a.textContent.startsWith(lab.textContent);
    });
    const place = [...doc.querySelectorAll("#runs a.at")].find((a) => /^기능 \d+번째 줄$/.test(a.dataset.at) && a.getAttribute("aria-label") === `${a.dataset.at}로`);
    const want = place ? Number(/\d+/.exec(place.dataset.at)[0]) : 0;
    if (place) place.click();
    const got = shown(at("f-feature"));
    const went = want > 0 && got.focused && got.line === want && got.picked === at("f-feature").value.split("\n")[want - 1];
    const nums = ["vocab", "world", "feature"].every((r) => at("g-" + r).textContent.trim().split(/\s+/).length === at("f-" + r).value.split("\n").length);
    await api.print();   // 같은 원고를 다시 찍으면 달라진 줄이 없다
    doc.querySelector('input[name="view"][value="changed"]').click();
    const again = doc.querySelector("#verdict a");
    const to = again && doc.getElementById(again.getAttribute("href").slice(1));
    const hid = Boolean(to) && !to.getClientRects().length;
    if (again) again.click();
    const opened = hid && to.getClientRects().length > 0 && doc.querySelector('input[name="view"][value="all"]').checked;
    doc.querySelector('input[name="view"][value="all"]').click();
    row("판정 줄의 고리는 교정지의 그 줄로, 교정지의 자리는 원문 칸의 그 줄로 간다", lands && went && opened && nums,
      `판정 줄의 고리 ${links.map((a) => a.textContent).join(", ") || "없음"} ${lands} · 자리 ${place ? place.dataset.at : "없음"} ${went} · 감춘 줄이면 전문을 폄 ${opened} · 줄 번호 ${nums}`);
    // 닫힘 검사의 오류를 찍은 뒤에 멈춘 판(종료 2): 앞에 찍힌 오류 줄에도 자리가 붙고, 판정은 제가 옮겨 적은 줄로 가며 오류를 모두 센다.
    // 값에 따라 갈리는 오류로 멈춘다: 재고를 그 sku 의 값으로 찾는데 재고 B 의 sku 가 재고의 이름이 아니다. 어떤 값에서도 읽지 못하는 식은 모두
    // 읽을 때의 오류가 되어(goethe-lang 결정 412) 앞의 오류를 찍기 전에 멈춘다. 멈춘 오류는 그 이름을 적은 범위의 줄을 가리킨다(결정 416)
    const cut = api.sampleFiles("order", "place-order");
    cut.feature.text = examples.files["place_order_missing_row.goethe"].replace("stock.reserved at most stock.on_hand", "stock.reserved at most available(stock: stock of stock.sku)");
    cut.world.text = cut.world.text.replace("stock B: on_hand 1", "stock B: sku C, on_hand 1");
    api.loadFiles(cut);
    const stop = await api.print();
    const spotsOf = (head) => [...doc.querySelectorAll("#runs .l")].filter((l) => head.test(l.textContent))
      .map((l) => (l.querySelector("a.at") ? l.querySelector("a.at").dataset.at : "없음"));
    const spots = spotsOf(/^ *오류(  |: )/);
    const aim = doc.querySelector("#verdict a"), hit = aim && doc.getElementById(aim.getAttribute("href").slice(1));
    const no = hit && /:(\d+): /.exec(hit.textContent);
    row("멈춘 판의 교정지: 먼저 찍힌 오류 줄에도 자리가 붙고, 판정은 멈춘 오류의 줄로 간다",
      Boolean(stop.run) && stop.run.exit === 2 && spots.length === 3 && spots.slice(0, 2).every((t) => /^기능 \d+번째 줄$/.test(t)) && Boolean(no) && spots[2] === `범위 ${no[1]}번째 줄`
        && at("verdict").textContent === `${hit.textContent.trim()} · 오류 모두 3곳`,
      `종료 ${stop.run ? stop.run.exit : "없음"} · 자리 ${spots.join(", ") || "없음"} · 판정 "${at("verdict").textContent}"`);
    // 예시가 어긋나고 그 걸음을 건너뛴 판: 검사기는 걸음의 주의를 먼저 싣고 예시의 충돌을 먼저 찍는다
    const slip = api.sampleFiles("order", "place-order");
    slip.feature.text = slip.feature.text.replace("StockReserved(line: line)", "StockReleased(line: line)");
    api.loadFiles(slip);
    const off = await api.print(), src = slip.feature.text.split("\n");
    const homes = ["E1", "E2"].map((id) => `기능 ${src.findIndex((l) => l.trim().startsWith(id + " ")) + 1}번째 줄`);
    const clash = spotsOf(/^ *충돌  /), warned = spotsOf(/^ *주의  E\d+: /);
    row("실린 차례와 찍힌 차례가 다른 줄: 예시의 충돌과 건너뛴 걸음의 주의가 저마다 그 예시의 줄로 간다",
      Boolean(off.run) && off.run.exit === 1 && clash.join() === homes.join() && warned.join() === homes.join(),
      `종료 ${off.run ? off.run.exit : "없음"} · 예시 ${homes.join(", ")} · 충돌 ${clash.join(", ") || "없음"} · 주의 ${warned.join(", ") || "없음"}`);
    const bad = api.sampleFiles("order", "place-order");
    bad.vocab.text = bad.vocab.text.replace("vocabulary", "vocabulry");
    api.selectFrame("order", "place-order");   // 앞에서 찍은 판을 잊는다: 읽힌 판이 하나도 없는 때다
    api.loadFiles(bad);
    const r = await api.print();
    const notes = at("notes").textContent, unread = at("btn-diff").disabled && at("btn-diff").textContent;
    const lit = doc.querySelectorAll("textarea.src.lit").length;
    const good = api.sampleFiles("order", "place-order").vocab;
    await api.importFiles([new File([new TextEncoder().encode(good.text)], good.name)]);
    row("파일을 들이면 앞 원고의 줄에 그은 띠를 거둔다", lit === 1 && !doc.querySelector("textarea.src.lit") && at("f-vocab").value === good.text,
      `찍은 뒤의 띠 ${lit} · 들인 뒤 ${doc.querySelectorAll("textarea.src.lit").length}`);
    row("읽지 못한 원고만 찍었으면 [직전 판과 견주기]가 꺼져 있고, 오류를 고쳐 찍으라고 적는다", unread === "직전 판과 견주기 · 오류를 고쳐 찍은 뒤에", `단추 "${unread}"`);
    row("어휘의 첫 줄이 틀린 원고: 조판자 주가 어휘 칸의 첫 줄을 보게 한다", Boolean(r.run) && r.run.exit === 2 && notes.includes("어휘 칸의 첫 줄이 vocabulary <이름> 으로 시작하는지"),
      `${r.run ? r.run.stdout.split("\n")[0] : JSON.stringify(r).slice(0, 80)} · 조판자 주 "${notes.slice(0, 120)}"`);
  }

  // 다른 틀의 견본과 이름이 같은 어휘를 들이면 틀과 청탁서가 그대로임을 알린다(PG-22). 틀은 사람이 고른다.
  {
    api.selectFrame("order", "place-order");
    const other = frames.frames.find((f) => f.id === "machine");
    const enc = new TextEncoder();
    const files = Object.values(api.sampleFiles("machine", other.samples[0].id)).map((f) => new File([enc.encode(f.text)], f.name));
    await api.importFiles(files);
    const said = w.document.getElementById("toast").textContent;
    const scope = w.document.getElementById("frame-name").textContent;
    api.selectFrame("order", "place-order");
    const order = api.sampleFiles("order", "place-order").vocab;
    await api.importFiles([new File([enc.encode(order.text)], order.name)]);
    const quiet = !w.document.getElementById("toast").textContent.includes(other.title);
    row("다른 틀의 파일을 들이면 그 틀을 알린다", said.includes(other.title) && quiet, `"${said}" · 틀 ${scope} · 제 틀의 어휘에는 알리지 않음 ${quiet}`);
  }

  // 맡긴 뒤 원고를 통째로 바꾸면 앞 작업의 결과는 화면에 싣지 않는다.
  {
    api.selectFrame("order", "place-order");
    const p = api.print();
    const busyNow = w.document.getElementById("proof").getAttribute("aria-busy");
    api.selectFrame("seats", "seats");
    const r = await p;
    await new Promise((res) => setTimeout(res, 50));
    const verdict = w.document.getElementById("verdict").textContent;
    const runs = proofs(w).length;
    const busyAfter = w.document.getElementById("proof").getAttribute("aria-busy");
    row("앞 작업의 결과를 버린다 (틀을 바꾼 뒤)", r.stale === true && verdict === "아직 찍지 않았습니다." && runs === 0,
      `결과 ${JSON.stringify(r).slice(0, 60)} · 판정 줄 "${verdict}" · 교정지 ${runs}개`);
    row("교정지의 aria-busy: 맡기면 켜지고 끝나면 꺼진다", busyNow === "true" && busyAfter === null, `맡긴 직후 ${busyNow} · 끝난 뒤 ${busyAfter}`);
  }

  // 원고의 저장: 사람이 쓴 글만 저장하고, 통째로 바꿀 때는 그 전의 원고를 지난 원고에 쌓는다. 새로 고쳐도 남는다.
  {
    const mark = (s) => `\n-- 자체 검사의 표시 ${s}\n`;
    const ff = () => w.document.getElementById("f-feature");
    const type = (s) => { ff().value += s; ff().dispatchEvent(new w.Event("input")); api.saveDraft(); };
    const book = () => api.storeGet();
    const draftHas = (key, s) => { const d = book().drafts[key]; return Boolean(d && d.files.feature.text.includes(s)); };
    const histHas = (key, s) => (book().history[key] || []).some((e) => e.files.feature.text.includes(s));
    const order = frames.frames.find((f) => f.id === "order");
    const pit = frames.pitfalls.find((x) => x.case && x.case.frame === "order");
    const c2 = order.cannot[1];
    const steps = {};
    steps.storage = api.storageOK();
    api.switchFrame("order", "place-order");
    type(mark("order"));
    api.switchFrame("seats", "seats");
    api.switchFrame("machine", "approval");
    type(mark("machine"));
    steps.unedited = !("seats/seats" in book().drafts);
    api.tryCase(pit.title, "order", "place-order", pit.case.edits);
    api.tryCase(c2.title, "order", c2.sample, c2.edits);
    await api.print();
    const bar = w.document.getElementById("trial-bar");
    steps.trial = !bar.hidden && Boolean(w.document.getElementById("btn-back")) && draftHas("order/place-order", mark("order")) && draftHas("machine/approval", mark("machine"));
    w.document.getElementById("btn-back").click();
    steps.back = ff().value.includes(mark("machine")) && w.document.getElementById("frame-name").textContent.includes("상태 기계") && bar.hidden;
    api.tryCase(pit.title, "order", "place-order", pit.case.edits);
    api.switchFrame("seats", "seats");
    api.switchFrame("order", "place-order");
    steps.discard = ff().value.includes(mark("order"));
    api.tryCase(c2.title, "order", c2.sample, c2.edits);
    type(mark("A"));
    api.tryCase(pit.title, "order", "place-order", pit.case.edits);
    type(mark("B"));
    steps.twoAdoptions = draftHas("order/place-order", mark("B")) && histHas("order/place-order", mark("A")) && histHas("order/place-order", mark("order"));
    const enc = new TextEncoder();
    await api.importFiles([new File([enc.encode(order.samples[0].files[order.samples[0].names.feature] + mark("imported"))], order.samples[0].names.feature)]);
    steps.import = draftHas("order/place-order", mark("imported")) && histHas("order/place-order", mark("B"));
    const hist = book().history["order/place-order"];
    const idx = hist.findIndex((e) => e.files.feature.text.includes(mark("order")) && !e.files.feature.text.includes(mark("A")));
    const btn = w.document.querySelector(`#history-list button[data-i="${idx}"]`);
    if (btn) btn.click();
    steps.restore = Boolean(btn) && ff().value.includes(mark("order")) && !ff().value.includes(mark("imported")) && histHas("order/place-order", mark("imported"));
    await new Promise((res) => { frameEl.addEventListener("load", res, { once: true }); w.location.reload(); });
    w = frameEl.contentWindow;
    api = w.workshop;
    await api.started;
    steps.reload = ff().value.includes(mark("order")) && w.document.getElementById("frame-name").textContent.includes("주문 접수")
      && !w.document.getElementById("history").hidden;
    const ok = Object.values(steps).every(Boolean);
    row("원고의 저장: 사람이 쓴 글을 잃지 않는다 (새로 고침 포함)", ok, Object.entries(steps).map(([k, v]) => `${k} ${v}`).join(" · "));
  }

  // 넣어 보는 동안의 되돌리기(PG-22): ⌘Z 는 [내 원고로 돌아가기]와 같고 ⇧⌘Z 는 듣지 않는다. 사건은 초점이 아니라 마지막에 친 칸에서 나므로 의뢰
  // 칸에서도 본다. 넣은 줄의 띠는 찍으면 거둔다: 찍은 뒤의 띠는 틀린 줄이다. 카드의 제목은 역따옴표를 빼고 적는다.
  {
    const at = (id) => w.document.getElementById(id);
    const x = frames.pitfalls.find((p) => p.case && p.case.frame === "order" && p.outcome.exit === 0);
    const tryIt = () => api.tryCase(x.title, "order", x.case.sample, x.case.edits);
    const press = (id, inputType) => { const e = new w.InputEvent("beforeinput", { inputType, bubbles: true, cancelable: true }); at(id).dispatchEvent(e); return e.defaultPrevented; };
    const lit = () => Boolean(w.document.querySelector("textarea.src.lit"));
    api.switchFrame("order", "place-order");
    const mine = at("f-feature").value;
    const back = ["f-feature", "request"].filter((id) => {
      tryIt();
      const there = at("f-feature").value;
      const redo = press(id, "historyRedo") && at("f-feature").value === there && !at("trial-bar").hidden;
      return redo && there !== mine && press(id, "historyUndo") && at("f-feature").value === mine && at("trial-bar").hidden;
    });
    tryIt();
    const words = !/`|을\(를\)/.test(at("trial-bar").textContent + at("toast").textContent) && at("trial-bar").textContent.includes("의 입력을 넣어 보고");
    const before = lit();
    const r = await api.print();
    const dim = before && Boolean(r.run) && r.run.exit === 0 && !lit();
    at("btn-back").click();
    row("넣어 보는 동안: 되돌리기는 내 원고로 돌아가고, 다시 하기는 듣지 않고, 찍어서 통과하면 넣은 줄의 띠를 거둔다", back.length === 2 && dim && words,
      `되돌리기와 다시 하기 ${back.join(", ") || "듣지 않음"} · 띠를 거둠 ${dim} · 띠와 알림의 말 ${words}`);
  }

  // 탭 둘: 아무것도 고치지 않은 옛 탭은 새 원고를 덮지 않고, 고치면 다른 탭의 원고를 지난 원고에 남긴다. 둘째 탭이 새로 읽고 두 탭이
  // 번갈아 고쳐도 둘째 탭이 앞서 쓴 글이 그 기록에 밀려나지 않는다(PG-22).
  // 기록이 가득 차도 되살리기가 가장 오래된 원고를 밀어내지 않는다.
  {
    const mark = (s) => `\n-- 자체 검사의 표시 ${s}\n`;
    const typeIn = (win, s) => { const f = win.document.getElementById("f-feature"); f.value += s; f.dispatchEvent(new win.Event("input")); win.workshop.saveDraft(); };
    const key = "order/place-order";
    api.switchFrame("order", "place-order");
    typeIn(w, mark("A0"));
    const second = document.createElement("iframe");
    second.title = "작업실 (둘째 탭)";
    second.src = "workshop.html?selftest=1";
    document.getElementById("frame-box").append(second);
    await new Promise((res) => second.addEventListener("load", res, { once: true }));
    const w2 = second.contentWindow;
    await w2.workshop.started;
    w2.workshop.switchFrame("order", "place-order");
    typeIn(w2, mark("B1"));
    const told = await until(() => w.document.getElementById("toast").textContent.startsWith("다른 탭에서 이 자리의 원고를 고쳤습니다"), 3000);   // 저장소의 사건은 늦게 온다
    api.saveDraft();
    w.dispatchEvent(new w.Event("pagehide"));
    const keptB = api.storeGet().drafts[key].files.feature.text.includes(mark("B1"));
    typeIn(w, mark("A2"));
    const st = api.storeGet();
    const tabOk = st.drafts[key].files.feature.text.includes(mark("A2")) && (st.history[key] || []).some((e) => e.files.feature.text.includes(mark("B1")) && e.why === "다른 탭에서 저장한 원고");
    w2.workshop.switchFrame("seats", "seats");
    w2.workshop.switchFrame("order", "place-order");
    for (const k of ["1", "2", "3"]) { typeIn(w, mark("A3-" + k)); typeIn(w2, mark("B3-" + k)); }
    const turns = api.storeGet().history[key];
    const turnsOk = turns.some((e) => e.files.feature.text.includes(mark("B1"))) && turns.filter((e) => e.why === "다른 탭에서 저장한 원고").length <= 4;
    second.remove();
    const order = frames.frames[0].samples[0];
    const enc = new TextEncoder();
    for (let i = 0; i < 13; i++) {
      await api.importFiles([new File([enc.encode(order.files[order.names.feature] + mark(`import ${i}`))], order.names.feature)]);
    }
    const before = api.storeGet().history[key];
    const oldest = before[before.length - 1];
    const newest = before[0];
    const btn = w.document.querySelector(`#history-list button[data-id="${newest.id}"]`);
    if (btn) btn.click();
    const after = api.storeGet().history[key];
    const fullOk = before.length === 12 && Boolean(btn) && after.length === 12 && after.some((e) => e.id === oldest.id)
      && w.document.getElementById("f-feature").value === newest.files.feature.text;
    row("탭 둘과 가득 찬 기록: 원고를 잃지 않는다", keptB && Boolean(told) && tabOk && turnsOk && fullOk,
      `고치지 않은 탭이 덮지 않음 ${keptB} · 다른 탭의 저장을 알림 ${Boolean(told)} · 다른 탭의 원고를 남김 ${tabOk} · 새로 읽은 뒤 번갈아 고쳐도 앞의 글이 남음 ${turnsOk} · 가득 찬 기록에서 되살려도 12벌 ${fullOk}`);
  }

  // 저장이 막힌 탭(PG-22): 막혔다가 풀려도, 막힌 채 열어도 저장소에 있던 원고를 지우지 않는다. 다른 자리의 것은 그대로 두고, 같은 자리를 다른
  // 탭이 고쳤으면 지난 원고에 쌓아 막힌 동안에도 되살린다. 막힌 동안 남긴 쇄는 이 탭에만 있다고 알리고, 풀리면 다른 탭이 남긴 쇄와 함께
  // 남는다. 막는 것은 그 틀의 저장소뿐이고, 다른 탭의 저장은 이 쪽에서 바로 쓴다
  {
    const here = "order/place-order", there = "machine/approval", at = (id) => w.document.getElementById(id);
    const full = () => { throw new DOMException("가득 찼습니다", "QuotaExceededError"); };
    const line = (s) => `\n-- 자체 검사의 표시 ${s}\n`;
    const has = (d, s) => Boolean(d) && d.files.feature.text.includes(line(s));
    const text = (win) => win.document.getElementById("f-feature").value;
    const typeIn = (win, s) => { const f = win.document.getElementById("f-feature"); f.value += line(s); f.dispatchEvent(new win.Event("input")); win.workshop.saveDraft(); };
    const book = () => stored(BOOK_KEY), shelf = () => stored(SHELF_KEY)[here] || [], write = (k, v) => localStorage.setItem(k, JSON.stringify(v));
    const other = (key, s) => { const b = book(), d = structuredClone(b.drafts[here]); d.files.feature.text += line(s); d.at = new Date().toISOString(); d.line = "자체 검사"; b.drafts[key] = d; write(BOOK_KEY, b); };
    const steps = {};

    clearImpressions();
    api.switchFrame("order", "place-order");
    typeIn(w, "막히기 전");
    const was = book().drafts[there], proto = w.Storage.prototype, put = proto.setItem;
    proto.setItem = full;
    try {
      api.switchFrame("seats", "seats");   // 이때까지 저장하지 못한 글은 없다
      other(there, "다른 자리");
      steps.막힘 = !api.storageOK() && has(api.storeGet().drafts[there], "다른 자리");
      api.switchFrame("order", "place-order");
      typeIn(w, "막힌 동안");
      other(here, "같은 자리");
      typeIn(w, "막힌 동안 둘째");
      const li = [...w.document.querySelectorAll("#history-list li")].find((x) => x.textContent.includes("다른 탭에서 저장한 원고"));
      if (li) li.querySelector("button").click();
      steps.막힌_동안_되살림 = text(w).includes(line("같은 자리")) && (api.storeGet().history[here] || []).some((e) => has(e, "막힌 동안 둘째"));
      const mine = api.impress().added;
      steps.막힌_쇄 = Boolean(mine) && mine.n === 1 && at("toast").textContent.includes("저장하지 못했습니다") && api.impressions().length === 1;
      write(SHELF_KEY, { [here]: [{ ...mine, id: "다른 탭의 쇄", at: new Date(Date.parse(mine.at) + 1000).toISOString() }] });
    } finally { proto.setItem = put; }
    typeIn(w, "풀린 뒤");
    const b = book();
    steps.풀림 = api.storageOK() && has(b.drafts[here], "풀린 뒤") && (b.history[here] || []).some((e) => has(e, "막힌 동안 둘째")) && has(b.drafts[there], "다른 자리");
    steps.풀린_쇄 = JSON.stringify(shelf().map((e) => [e.n, e.id === "다른 탭의 쇄"])) === "[[1,false],[2,true]]";

    // 모듈은 문서를 다 읽은 뒤에 돈다. 그 앞에 막으려고 새 창이 설 때까지 쉬지 않고 본다
    const f = document.createElement("iframe");
    f.title = "작업실 (저장이 막힌 채 연 탭)";
    f.src = "workshop.html?selftest=1";
    document.getElementById("frame-box").append(f);
    const loaded = new Promise((res) => f.addEventListener("load", res, { once: true }));
    const beat = new MessageChannel();
    let free = null;
    beat.port1.onmessage = () => {
      const P = f.contentWindow.Storage.prototype;
      if (P.setItem !== full) { const o = P.setItem; P.setItem = full; free = () => { P.setItem = o; }; }
      if (!f.contentWindow.workshop) beat.port2.postMessage(0);
    };
    beat.port2.postMessage(0);
    await loaded;
    const v = f.contentWindow;
    await v.workshop.started;
    steps.막힌_채_엶 = !v.workshop.storageOK() && text(v).includes(line("풀린 뒤"));
    v.workshop.impress();   // 원고를 고치지 않고 쇄만 남긴다
    steps.쇄만_남김 = v.workshop.impressions().length === 3 && shelf().length === 2;
    other(here, "쇄만 남긴 사이");
    steps.쇄만_남긴_탭은_다른_탭의_글을_둠 = has(v.workshop.storeGet().drafts[here], "쇄만 남긴 사이");
    typeIn(v, "막힌 채 연 탭");
    steps.저장소는_그대로 = !has(book().drafts[here], "막힌 채 연 탭") && has(v.workshop.storeGet().drafts[here], "막힌 채 연 탭");
    free();
    typeIn(v, "다시 풀린 뒤");
    const c = book();
    steps.다시_풀림 = has(c.drafts[here], "막힌 채 연 탭") && has(c.drafts[here], "다시 풀린 뒤") && has(c.drafts[there], "다른 자리") && (c.history[here] || []).some((e) => has(e, "막힌 동안 둘째"))
      && shelf().length === 3;
    f.remove();
    if (was) c.drafts[there] = was; else delete c.drafts[there];   // 뒤의 줄이 보는 자리를 되돌려 둔다
    write(BOOK_KEY, c);
    row("저장이 막힌 탭: 막혔다가 풀려도, 막힌 채 열어도 저장소의 원고와 쇄를 지우지 않는다", Object.values(steps).every(Boolean),
      Object.entries(steps).map(([k, v2]) => `${k.replaceAll("_", " ")} ${v2}`).join(" · "));

    // 자리가 모자란 저장소(PG-24): 원고가 먼저다. 쇄는 그것의 두 배가 더 들어갈 때만 쓰므로, 쇄를 남긴 뒤에 고친 원고와 들인 원고가 저장된다. 저장하지
    // 못한 쇄는 이름을 적어 알리고 그 곁에서 내려받는다(다른 틀에 있어도). 큰 쇄가 작은 쇄를 막지 않는다. 자리가 나면 쓰고, 옛 자리에 겹쳐 둔 쇄는
    // 자리가 모자라면 뺀다. 원고가 들어갈 자리도 없으면 알리기만 하고, 지난 원고는 하나도 지우지 않는다. 이 탭을 떠날 때도 다시 쓴다. 자리는 쇄 한 벌의
    // 크기로 세고, 글의 크기는 Safari 처럼 센다: 한글이 든 글은 한 글자에 2, 아니면 1
    const short = {}, cost = (x) => (/[^\x00-\xff]/.test(x) ? 2 : 1) * x.length, size = () => [BOOK_KEY, SHELF_KEY, BOOK_KEY + ":spare"].reduce((n, k) => n + cost(localStorage.getItem(k) || ""), 0);
    const lost = () => (at("impression-note").hidden ? "" : at("impression-note").textContent.split(": ")[1]), blocked = () => !at("storage-note").hidden;
    const small = "machine/todo", olds = () => (book().impressions || {})[here] || [], name = (n) => `주문 접수 변형 ${n}쇄 내려받기`, all = () => stored(SHELF_KEY), long = (s, n) => s.repeat(Math.round(n * one));
    const past = () => (book().history[here] || []).map((e) => ["들인 원고", "자리가 난 뒤"].find((s) => has(e, s))).join();
    const link = w.HTMLAnchorElement.prototype, click = link.click, files = [];
    const order = frames.frames.find((x) => x.id === "order").samples[0], again = (s) => api.importFiles([new File([new TextEncoder().encode(order.files[order.names.feature] + line(s))], order.names.feature)]);
    clearImpressions();
    typeIn(w, "찬 저장소");
    const start = book().drafts[here], one = JSON.stringify(start).length;
    let left;
    const room = (n) => { left = size() + 2 * n * one; };
    proto.setItem = function (k, x) { if (size() - cost(localStorage.getItem(k) || "") + cost(x) > left) full(); put.call(this, k, x); };
    let zip = null;
    link.click = function () { if (this.download) { files.push(this.download); zip = fetch(this.href).then((r) => r.blob()).then(readZip).catch(() => null); } else click.call(this); };
    try {
      room(2.5);
      api.impress();
      api.impress();   // 다시 눌러도 이미 남았다고 하지 않는다
      short.마지막_자리를_쓰지_않고_말함 = shelf().length === 0 && at("toast").textContent.includes("저장하지 못했습니다") && lost() === name(1) && !blocked();
      typeIn(w, `쇄를 남긴 뒤 ${long("가", 0.6)}`);
      short.원고는_저장됨 = has(book().drafts[here], `쇄를 남긴 뒤 ${long("가", 0.6)}`) && api.storageOK() && lost() === name(1) && !blocked();
      api.switchFrame(...small.split("/"));
      room(1.3);
      api.impress();
      api.switchFrame(frames.frames.find((x) => x.kind === "vocabulary").id);   // 어휘 틀에서 받아도 그 쇄의 틀에 맞는 파일이 든다
      const get = at("impression-note").querySelector("button");
      if (get) get.click();
      const told = at("toast").textContent, inside = Object.entries(await zip || {}).map(([k, x]) => [k, new TextDecoder().decode(x.bytes)]).sort();
      short.작은_쇄는_저장되고_큰_쇄는_다른_틀에서도_받음 = (all()[small] || []).length === 1 && told === "1쇄를 place_order.1쇄.zip 으로 내려받았습니다." && lost() === name(1) && files.join() === "place_order.1쇄.zip"
        && JSON.stringify(inside) === JSON.stringify(Object.values(start.files).map((x) => [x.name, x.text]).sort());
      api.switchFrame("order", "place-order");
      room(4);
      typeIn(w, "자리가 난 뒤");
      short.자리가_나면_저장됨 = shelf().length === 1 && lost() === "";
      write(BOOK_KEY, { ...book(), history: {}, impressions: all() });
      room(3 * JSON.stringify(book().drafts[here]).length / one - 0.5);
      api.impress();
      short.겹쳐_둔_것을_뺌 = shelf().map((e) => e.n).join() === "1,2" && Object.values(book().impressions).every((x) => x.length === 0) && has(book().drafts[here], "자리가 난 뒤") && lost() === "";
      room(1.5);
      const took = await again("들인 원고");
      short.들인_원고가_먼저 = took.impression === 3 && has(book().drafts[here], "들인 원고") && !blocked() && shelf().length === 2 && lost() === name(3)
        && at("toast").textContent.includes("다시 들인 파일을 3쇄로 받았지만 이 브라우저에 저장하지 못했습니다(저장소가 막혀 있거나 가득 찼습니다).");
      room(0.5);
      await again("또 들인 원고");
      short.원고의_자리도_없으면_지우지_않고_말함 = blocked() && has(book().drafts[here], "들인 원고") && past() === "자리가 난 뒤" && lost() === `${name(3)}, ${name(4)}`;
      api.switchFrame(...small.split("/"));
      typeIn(w, "막힌 동안");
      const stuck = blocked() && !has(book().drafts[small], "막힌 동안");
      left = Infinity;
      api.impress();   // 고치지 않고 쇄만 남겨도 밀린 원고까지 쓴다
      short.밀린_원고를_함께_씀 = stuck && has(book().drafts[here], "또 들인 원고") && has(book().drafts[small], "막힌 동안") && !blocked() && lost() === "" && shelf().length === 4 && all()[small].length === 2 && past() === "들인 원고,자리가 난 뒤";
      // 옛 자리의 쇄 둘 가운데 하나만 베낄 자리가 있다. 그 뒤에 원고가 들어갈 자리가 모자라면 베낀 것을 옛 자리에서 뺀다
      clearImpressions();
      write(BOOK_KEY, { ...book(), impressions: { [here]: [1, 2].map((n) => ({ id: `옛 ${n}쇄`, n, at: `${2100 - n}-01-01T00:00:00.000Z`, why: "쇄 남기기", files: start.files })) } });   // 사이에 시계가 뒤로 갔다
      room(3.7);
      w.document.dispatchEvent(new w.Event("visibilitychange"));
      const where = () => [shelf(), olds()].map((x) => x.map((e) => e.n).join()).join(" · "), copied = where();
      api.switchFrame("order", "place-order");
      typeIn(w, long("나", 3.2));
      short.일부만_베껴도_원고의_자리를_냄 = copied === "2 · 1,2" && where() === "2 · 1" && has(book().drafts[here], long("나", 3.2)) && !blocked() && api.impressions().map((e) => `${e.id} ${e.n}`).join() === "옛 1쇄 1,옛 2쇄 2";
      const hide = () => {
        Object.defineProperty(w.document, "visibilityState", { configurable: true, get: () => "hidden" });
        w.document.dispatchEvent(new w.Event("visibilitychange"));
        delete w.document.visibilityState;
      };
      for (const [k, go] of [["떠날_때_다시_씀", () => w.dispatchEvent(new w.Event("pagehide"))], ["가릴_때도_다시_씀", hide]]) {
        clearImpressions();
        room(1);
        api.impress();
        const kept = shelf().length;
        left = Infinity;
        go();
        short[k] = kept === 0 && shelf().length === 1 && lost() === "";
      }
      // 들인 원고만 들어갈 자리가 있다. 들이기 전의 쇄를 먼저 쓰면 그 자리가 없어진다
      const anew = () => { clearImpressions(); api.switchFrame(...small.split("/")); write(BOOK_KEY, { ...book(), history: {}, drafts: { ...book().drafts, [here]: start } }); api.switchFrame("order", "place-order"); };
      anew();
      typeIn(w, "들이기 전");
      room(3.3);
      await again(long("다", 2));
      short.들이기_전의_쇄도_원고_뒤에_씀 = has(book().drafts[here], long("다", 2)) && !blocked();
      // 기기의 시계가 뒤로 간 뒤에 남긴 쇄 둘을 자리가 나는 대로 한 벌씩(새것부터) 써도, 차례와 번호가 남긴 때와 같다
      left = Infinity;
      anew();
      write(SHELF_KEY, { [here]: [{ id: "앞선 시계", n: 1, at: "2099-01-01T00:00:00.000Z", why: "쇄 남기기", files: start.files }] });
      room(0.5);
      for (const s of ["하나", "둘"]) { typeIn(w, s); api.impress(); }
      room(3.7);
      w.dispatchEvent(new w.Event("pagehide"));
      const part = shelf().map((e) => e.n).join();
      left = Infinity;
      w.dispatchEvent(new w.Event("pagehide"));
      short.시계가_뒤로_간_뒤의_쇄도_차례대로_씀 = part === "1,3" && shelf().map((e) => e.n).join() === "1,2,3" && shelf()[0].id === "앞선 시계";
    } finally { proto.setItem = put; link.click = click; }
    row("자리가 모자란 저장소: 쇄가 들어갈 자리가 없어도 원고는 저장되고, 저장하지 못한 쇄는 이름으로 알려 곁에서 내려받게 하고, 자리가 나면 저장한다. 원고의 자리도 없으면 알리기만 하고 지난 원고를 지우지 않는다", Object.values(short).every(Boolean),
      Object.entries(short).map(([k, x]) => `${k.replaceAll("_", " ")} ${x}`).join(" · ") + ` · 받은 파일 ${files.join()}`);
    const clean = book();
    delete clean.drafts[small];   // 뒤의 줄이 보는 자리를 되돌려 둔다
    clean.drafts[here] = start;
    write(BOOK_KEY, clean);
    api.switchFrame("order", "place-order");

    // 옛 판의 스크립트로 열어 둔 탭(PG-24): 쇄를 모르는 판은 원고를 저장하며 모르는 칸을 버리고, 쇄를 원고의 책에 두던 판은 그 자리만 읽고 쓴다.
    // 앞의 것이 저장해도 쇄는 남고, 뒤의 것이 남긴 쇄는 제 열쇠에도 베끼되 그 탭이 읽도록 거기 둔다. 베끼는 때는 이 탭을 다시 볼 때와 쪽을 열 때다
    const old = {};
    clearImpressions();
    api.impress();
    typeIn(w, "둘째 쇄");
    api.impress();
    const before158 = () => { const { frame, sample, drafts, history } = book(); write(BOOK_KEY, { frame, sample, drafts, history }); };
    before158();
    old.쇄를_모르는_판이_저장해도_남음 = !("impressions" in book()) && api.impressions().map((e) => e.n).join() === "1,2";
    write(BOOK_KEY, { ...book(), impressions: { [here]: [{ ...shelf()[0], id: "옛 판의 쇄", n: 1, at: new Date(Date.now() + 1000).toISOString() }] }, 뒤의칸: 1 });
    old.옛_자리의_쇄를_보임 = Boolean(await until(() => at("impression-count").textContent === "3", 3000)) && shelf().length === 2;
    w.document.dispatchEvent(new w.Event("visibilitychange"));   // 다른 탭에서 돌아와 이 탭을 다시 본다
    old.베낌 = shelf().some((e) => e.id === "옛 판의 쇄" && e.n === 3) && olds().length === 1;
    typeIn(w, "옛 자리를 둔 채");
    old.저장해도_옛_자리와_모르는_칸을_둠 = olds().length === 1 && book().뒤의칸 === 1;
    let heard = false;
    const hear = (e) => { heard = heard || (e.key === BOOK_KEY && e.newValue === localStorage.getItem(BOOK_KEY)); };
    w.addEventListener("storage", hear);
    before158();
    old.옛_자리가_지워져도_남음 = api.impressions().map((e) => e.n).join() === "1,2,3";
    await until(() => heard, 3000);   // 원고의 책이 바뀐 소식이 지나간 뒤에 쇄의 열쇠만 바꾼다
    w.removeEventListener("storage", hear);
    write(SHELF_KEY, { ...stored(SHELF_KEY), [here]: [...shelf(), { ...shelf()[0], id: "새 판의 다른 탭", n: 4 }] });
    old.새_판의_다른_탭이_남긴_쇄를_보임 = Boolean(await until(() => at("impression-count").textContent === "4", 3000));
    write(BOOK_KEY, { ...book(), impressions: { [here]: [{ ...shelf()[0], id: "열기 전의 쇄", n: 5 }] } });
    const g = document.createElement("iframe");
    g.title = "작업실 (옛 자리에 쇄가 있을 때 연 탭)";
    g.src = "workshop.html?selftest=1";
    document.getElementById("frame-box").append(g);
    await new Promise((res) => g.addEventListener("load", res, { once: true }));
    await g.contentWindow.workshop.started;
    old.열_때_베낌 = shelf().some((e) => e.id === "열기 전의 쇄");
    g.remove();
    // 기기의 시계가 앞서 있다가 바로잡혔다: 옛 자리의 스물네 벌 가운데 앞의 절반은 남긴 때가 뒤의 것보다 늦다. 번호는 그대로고, 새로 남긴 쇄가 맨 뒤다
    clearImpressions();
    write(BOOK_KEY, { ...book(), impressions: { [here]: Array.from({ length: 24 }, (_, i) => ({ id: `옛 ${i + 1}쇄`, n: i + 1, at: `${i < 12 ? 2099 : 2026}-01-01T00:00:${i + 10}.000Z`, why: "쇄 남기기", files: start.files })) } });
    w.document.dispatchEvent(new w.Event("visibilitychange"));
    typeIn(w, "시계가 뒤로 간 뒤");
    const now = api.impress().added, line25 = [...Array.from({ length: 23 }, (_, i) => `옛 ${i + 2}쇄 ${i + 2}`), `${now.id} 25`].join();
    old.시계가_뒤로_가도_차례를_지킴 = [shelf(), api.impressions()].every((x) => x.map((e) => `${e.id} ${e.n}`).join() === line25);
    row("옛 판의 스크립트로 열어 둔 탭이 원고를 저장해도 쇄가 남고, 그 탭이 남긴 쇄도 함께 보인다", Object.values(old).every(Boolean),
      Object.entries(old).map(([k, x]) => `${k.replaceAll("_", " ")} ${x}`).join(" · "));
  }

  // [직전 판과 견주기]: 데모의 6번(늦은 승인을 무시하도록 바꾼 변경본)과 같은 diff 가 나온다.
  // 위의 들이기는 같은 이름의 파일을 다시 들여 쇄를 남겼다. 그 뒤의 [찍기]가 교정 내역을 더 돌리지 않게 지운다.
  clearImpressions();
  {
    api.selectFrame("order", "place-order");
    await api.print();
    w.document.getElementById("f-feature").value = examples.files["place_order_v2.goethe"];
    w.document.getElementById("f-feature").dispatchEvent(new Event("input"));
    const r = await api.compare();
    const demo = expected.steps.find((s) => s.argv[0] === "diff");
    // 작업실은 바꾼 원고를 칸의 이름(place_order.goethe)으로, 직전 판을 그 옆의 다른 이름으로 돌리므로 파일 이름이 데모와 다르다.
    // 제목 줄("의미 diff: A → B")과, 줄마다의 자리 "<파일>:<줄>:"(goethe-lang 발견 13)의 파일 이름만 떼고 견준다. 줄 번호는 견준다.
    // 제목 줄 앞에는 두 진술을 읽으며 낸 주의가 올 수 있다(goethe-lang C-66).
    const place = /(^|\s)[^\s:]+\.[A-Za-z]+:(\d+):/g;
    const tail = (s) => s.split("\n").map((l) => l.startsWith("의미 diff: ") ? "의미 diff" : l.replace(place, "$1<파일>:$2:")).join("\n");
    row("직전 판과 견주기: 데모의 diff 와 같다 (제목 줄과 자리 머리의 파일 이름만 빼고, 줄 번호는 견줌)", r.run && tail(r.run.stdout) === tail(demo.stdout) && r.run.exit === demo.exit,
      r.run ? firstDiff(tail(r.run.stdout), tail(demo.stdout)) || `종료 ${r.run.exit}` : JSON.stringify(r));

    // diff 의 자체 검사가 실패한 판(종료 코드 1이고 자리가 있는 오류)에서도 틀린 자리를 가리킨다(PG-12).
    // 위의 견주기가 그 판이다: 바꾼 원고는 찍지 않았고, 자체 검사의 첫 오류(observes 의 송신 사건)가 지금 원고에 놓인다.
    // 기대하는 줄은 결과에서 읽지 않고 원문에서 센다. 고르는 차례는 [찍기]와 같다(심각도가 오류인 첫 진단).
    {
      const t = w.document.getElementById("f-feature");
      const want = t.value.split("\n").indexOf("observes") + 1;
      const first = r.run ? r.run.result.diagnostics.filter((d) => d.severity === "error")[0] : null;
      const at = pointsAt(t, want);
      row("틀린 줄: diff 의 자체 검사가 실패한 판에서 틀린 자리의 줄에 띠를 긋고, [그 줄로]가 그 줄을 고른다",
        Boolean(r.run) && r.run.exit === 1 && Boolean(first) && first.location.line === want && at.ok, `diff 종료 ${r.run ? r.run.exit : "?"} · ${at.note}`);
    }
  }

  // 보증만 약해진 diff(종료 코드 1이지만 자리가 있는 오류가 없다)에서는 틀린 자리를 가리키지 않는다.
  {
    api.selectFrame("order", "place-order");
    await api.print();
    const ff = w.document.getElementById("f-feature");
    const old = "      where line.sku equals stock.sku)\n      requires checked, tested\n";
    const fits = ff.value.split(old).length === 2;
    ff.value = ff.value.replace(old, "      where line.sku equals stock.sku)\n      requires checked\n");
    ff.dispatchEvent(new w.Event("input"));
    w.document.getElementById("request").focus();
    const r = await api.compare();
    const spot = w.document.getElementById("spot");
    const errs = r.run ? r.run.result.diagnostics.filter((d) => d.severity === "error") : null;
    const red = [...w.document.querySelectorAll("#notes p.spot")].map((e) => e.textContent);
    row("직전 판과 견주기: 보증이 약해졌으면 지금 원고에서 약해졌다고 별색으로 알린다", red.length === 1 && red[0] === WEAKER, red.join("\n") || "별색의 주가 없음");
    row("틀린 줄: 보증만 약해진 diff 에서는 자리를 가리키지 않는다", fits && Boolean(r.run) && r.run.exit === 1 && errs.length === 0
      && r.run.stdout.includes("판정: 보증이 약해졌습니다") && spot.hidden && w.document.activeElement.id === "request",
      `diff 종료 ${r.run ? r.run.exit : JSON.stringify(r).slice(0, 80)} · 오류 ${errs ? errs.length : "?"}개 · 자리 줄 ${spot.hidden ? "감춤" : spot.textContent} · 초점 ${w.document.activeElement && w.document.activeElement.id}`);
  }

  // observes 의 state 줄에서 필드를 뺀 것도 약화다(goethe-lang 의 결정 433). 그 코드가 작업실의 목록(WEAKENED)에 없던 동안에는 약화 줄만
  // 별색으로 나오고 이 주가 빠졌다(C-89). 기능이 바꾸는 필드는 뺄 수 없으므로 바꾸지 않는 Stock.on_hand 를 적은 판을 찍고 뺀다.
  {
    api.selectFrame("order", "place-order");
    const ff = w.document.getElementById("f-feature");
    const line = "  state    : Order.state, Stock.reserved\n", more = "  state    : Order.state, Stock.reserved, Stock.on_hand\n";
    const fits = ff.value.split(line).length === 2;
    ff.value = ff.value.replace(line, more);
    ff.dispatchEvent(new w.Event("input"));
    await api.print();
    ff.value = ff.value.replace(more, line);
    ff.dispatchEvent(new w.Event("input"));
    const r = await api.compare();
    const red = [...w.document.querySelectorAll("#notes p.spot")].map((e) => e.textContent);
    row("직전 판과 견주기: state 줄의 필드를 뺀 원고에도 보증이 약해졌다고 별색으로 알린다", fits && Boolean(r.run) && r.run.exit === 1
      && r.run.stdout.includes("\n  약화  observes: state 에서 Stock.on_hand 이(가) 빠졌습니다") && red.length === 1 && red[0] === WEAKER,
      `diff 종료 ${r.run ? r.run.exit : JSON.stringify(r).slice(0, 80)} · ${red.join("\n") || "별색의 주가 없음"}`);
  }

  // [직전 판과 견주기]는 어휘나 범위가 바뀐 판도 견준다(PG-08a. PR #44 가 넘긴 일). 직전 판의 세 파일을 작업 안의 하위 폴더에
  // 따로 싣고 --world 를 주지 않으므로 두 판이 각자의 어휘와 범위로 돈다. 작업실의 글에 PR #36 전의 diff(새 진술의 어휘와
  // 범위를 버리고 옛것으로 양쪽을 돌림)를 설명하는 문장도, PG-08a 전의 "기능 파일만 견줍니다"도 없다(PG-12, PG-08a).
  {
    api.selectFrame("order", "place-order");
    await api.print();
    const fw = w.document.getElementById("f-world");
    const old = "  order o3: checkout k3, A x 2\n";
    const fits = fw.value.split(old).length === 2;
    fw.value = fw.value.replace(old, "");
    fw.dispatchEvent(new w.Event("input"));
    const b = w.document.getElementById("btn-diff");
    const r = await api.compare();
    const notes = w.document.getElementById("notes").textContent;
    const codes = r.run ? r.run.result.diagnostics.map((d) => d.code) : [];
    const stale = /옛것으로|버리고|차이를 보지 못합니다|기능 파일만/;
    row("직전 판과 견주기: 범위가 바뀐 판도 두 판을 각자의 어휘와 범위로 견준다", fits && b.disabled === false && Boolean(r.run) && r.run.exit !== 2
      && r.run.argv[1].startsWith("직전판/") && !r.run.argv.includes("--world") && codes.includes("world-changed") && !codes.includes("vocabulary-changed")
      && r.run.stdout.includes("직전판/small.world → small.world") && notes.includes("폴더 직전판/") && !stale.test(notes) && !stale.test(b.title),
      r.run ? `diff 종료 ${r.run.exit} · ${r.run.argv.join(" ")} · 코드 ${codes.join(", ")} · 조판자 주 "${notes.slice(0, 120)}"` : JSON.stringify(r).slice(0, 160));
  }

  // 사람의 범위 파일 이름이 small.world 가 아니어도 견준다. 교정지에는 small.world 로 찍히고 조판자 주가 그렇다고 알리며,
  // 지금 원고의 범위 파일에 놓인 오류는 범위 칸의 줄을 고른다.
  {
    api.selectFrame("order", "place-order");
    const files = api.sampleFiles("order", "place-order");
    files.world = { name: "docs.world", text: files.world.text };
    api.loadFiles(files);
    await api.print();
    const fw = w.document.getElementById("f-world");
    fw.value = fw.value.replace("order o1: checkout k1, A x 2, B x 1", "order o1: checkout k1, A x 2, B x 1 total 30000");
    fw.dispatchEvent(new w.Event("input"));
    const r = await api.compare();
    const notes = w.document.getElementById("notes").textContent;
    const want = fw.value.split("\n").findIndex((l) => l.includes("total 30000")) + 1;
    const at = pointsAt(fw, want);
    row("직전 판과 견주기: 범위 파일의 이름이 달라도 견주고, 조판자 주가 small.world 로 찍힌다고 알린다", Boolean(r.run) && r.run.exit === 2
      && notes.includes("범위 파일의 이름(docs.world)은 이 교정지에 small.world 로 찍힙니다") && at.ok && at.note.includes("docs.world"),
      r.run ? `diff 종료 ${r.run.exit} · ${at.note} · 조판자 주 "${notes.slice(0, 200)}"` : JSON.stringify(r).slice(0, 160));
  }

  // 쇄와 교정 내역(설계 7.4절, 6단계 조건 3. PG-08a). [쇄 남기기]가 쇄를 남기고, [찍기]가 직전 쇄와 지금 원고의 의미 diff 를
  // 저절로 돌려 면주 아래의 교정 내역에 싣는다. 약화 줄은 별색이고, resting 확대와 예시의 변경은 diff 의 종류 코드로 조판자 주가 뜬다.
  {
    clearImpressions();
    api.selectFrame("order", "place-order");
    await api.print();
    const box = w.document.getElementById("revisions");
    const noneBefore = box.hidden;
    const first = api.impress(), said = w.document.getElementById("toast").textContent;
    const again = api.impress();
    const ff = w.document.getElementById("f-feature");
    const cuts = [
      ["  I5  for every order in orders in Cancelled:\n      (count of RefundRequested(order)) equals (count of PaymentApproved(order))\n      requires checked, tested\n", ""],
      ["resting: Draft, Paid, Cancelled", "resting: Draft, AwaitingPayment, Paid, Cancelled"],
      ["expect: o1.state equals AwaitingPayment", "expect: o1.state equals Paid"],
    ];
    const fits = cuts.every(([a]) => ff.value.split(a).length === 2);
    for (const [a, b] of cuts) ff.value = ff.value.replace(a, b);
    ff.dispatchEvent(new w.Event("input"));
    const r = await api.print();
    const rv = r.revision || {};
    const weak = [...box.querySelectorAll("pre.out .l.weak")].map((e) => e.textContent);
    const spotNotes = [...box.querySelectorAll(".notes p.spot")].map((e) => e.textContent);
    const notes = box.querySelector(".notes") ? box.querySelector(".notes").textContent : "";
    const red = weak.length ? w.getComputedStyle(box.querySelector("pre.out .l.weak")).color : "";
    const ink = w.getComputedStyle(box.querySelector("pre.out .l:not(.weak)") || box).color;
    row("쇄: [쇄 남기기]가 1쇄를 남기고, 같은 원고는 다시 남기지 않는다", noneBefore && Boolean(first.added) && first.added.n === 1 && Boolean(again.same) && again.same.n === 1
      && api.impressions().length === 1 && w.document.querySelectorAll("#impression-list li").length === 1 && !w.document.getElementById("impressions").hidden
      && said === "지금 원고를 1쇄로 남겼습니다. 원고를 고쳐 [찍기]를 누르면 이 쇄와 견준 교정 내역이 이 쪽의 맨 위에 실립니다.",
      `처음 ${JSON.stringify(first.added ? first.added.n : first)} · 다시 ${JSON.stringify(again.same ? again.same.n : again)} · 쇄 ${api.impressions().length}벌 · 알림 "${said}"`);
    row("교정 내역(조건 3): I5를 지운 쇄의 약화가 별색으로, resting 확대와 예시의 변경이 조판자 주로 뜬다", fits && !box.hidden && Boolean(rv.run)
      && rv.run.argv.join(" ") === "diff 1쇄/place_order.goethe place_order.goethe --max-states " + frames.maxStates
      && weak.length === 1 && weak[0].startsWith("  약화  I5 이(가) 삭제되었습니다") && red !== ink
      && notes.includes("머물 수 있는 상태(resting)를 넓혔습니다") && notes.includes("검사기는 이것을 약화가 아니라 '변경'으로 적습니다.")
      && spotNotes.includes("조판자 주지금 원고에서 예시가 바뀌었습니다 (E1). 예시는 사람이 답한 것입니다. AI가 돌려준 원고라면 예시를 고치지 말라고 다시 청하십시오.")
      && spotNotes.includes(WEAKER) && box.querySelector(".rev-head").textContent.startsWith("1쇄("),
      rv.run ? `diff 종료 ${rv.run.exit} · 약화 줄 ${JSON.stringify(weak).slice(0, 120)} · 색 ${red} / ${ink} · 조판자 주 "${notes.slice(0, 300)}"` : JSON.stringify(r).slice(0, 200));
    // 교정 내역은 면주 아래에 실려 단추를 누른 자리에서는 보이지 않는다. 판정 줄의 끝에 그리로 가는 고리와 거기서 볼 것의 수가 붙고, 교정 내역에
    // 실린 교정지의 자리도 원문 칸의 그 줄로 간다(PG-22)
    const tail = [...w.document.querySelectorAll("#verdict a")].pop();
    const tells = Boolean(tail) && tail.getAttribute("href") === "#revisions" && tail.textContent === "교정 내역: 약화 1, 바뀐 예시 1, 늘어난 resting 1" && Boolean(tail.querySelector(".spot"));
    if (tail) tail.click();
    for (let i = 0; i < 40 && !inView(w, w.document.getElementById("rev-h")); i++) await new Promise((res) => setTimeout(res, 25));
    const lands = inView(w, w.document.getElementById("rev-h"));
    // 첫 자리는 두 진술을 읽으며 낸 주의의 것이다(goethe-lang C-66). 충돌한 예시 E1 의 자리를 누른다
    const place = [...box.querySelectorAll("pre.out a.at")].find((a) => /^ *충돌 /.test(a.closest(".l").textContent));
    const want = place ? Number(/\d+/.exec(place.dataset.at)[0]) : 0;
    if (place) place.click();
    const got = shown(ff);
    row("교정 내역: 판정 줄의 고리로 가고, 거기 실린 교정지의 자리는 원문 칸의 그 줄로 간다",
      tells && lands && want > 0 && place.dataset.at === `기능 ${want}번째 줄` && got.focused && got.line === want && got.picked.trim().startsWith("E1 "),
      `판정 "${w.document.getElementById("verdict").textContent}" · 교정 내역이 보임 ${lands} · 자리 ${place ? place.dataset.at : "없음"} · 고른 글 ${JSON.stringify(got.picked).slice(0, 60)}`);
    // 찍은 뒤 원고를 고치면 교정 내역이 찍은 판의 것임을 밝힌다.
    ff.value += "-- 고침\n";
    ff.dispatchEvent(new w.Event("input"));
    const staleShown = box.classList.contains("is-stale") && w.getComputedStyle(box.querySelector(".rev-stale")).display !== "none";
    row("교정 내역: 찍은 뒤 원고를 고치면 찍은 판의 내역임을 밝힌다", staleShown, `is-stale ${box.classList.contains("is-stale")}`);
  }

  // 같은 이름의 파일을 다시 들이면 새 쇄로 받는다(설계 7.4절). 들이기 전의 원고가 먼저 쇄로 남으므로 다음 [찍기]의 교정 내역이 그것과 견준다.
  {
    clearImpressions();
    api.selectFrame("order", "place-order");
    await api.print();
    const order = frames.frames.find((f) => f.id === "order").samples[0];
    const name = order.names.feature;
    const text = order.files[name].replace("      requires checked, monitored\n", "      requires checked\n");
    const res = await api.importFiles([new File([new TextEncoder().encode(text)], name)]);
    const list = api.impressions(), heard = w.document.getElementById("toast").textContent;
    const r = await api.print();
    const rv = r.revision || {};
    const weak = [...w.document.querySelectorAll("#revisions pre.out .l.weak")].map((e) => e.textContent);
    row("쇄: 같은 이름의 파일을 다시 들이면 새 쇄로 받고, 교정 내역이 들이기 전의 원고와 견준다", text !== order.files[name] && res.impression === 2
      && list.length === 2 && list[0].why === "파일을 다시 들이기 전의 원고" && list[1].why === "다시 들인 파일" && Boolean(rv.run) && rv.base.n === 1
      && weak.length === 1 && weak[0].includes("L1: 요구 증거에서 monitored 이(가) 빠졌습니다")
      && heard.includes("다시 들인 파일을 2쇄로 받았습니다. [찍기]를 누르면 직전 쇄와 견준 교정 내역이 이 쪽의 맨 위에 실립니다."),
      `쇄 ${JSON.stringify(list.map((e) => [e.n, e.why]))} · 교정 내역 ${rv.run ? rv.run.argv.join(" ") : JSON.stringify(rv).slice(0, 80)} · 약화 ${JSON.stringify(weak)}`);
    // 검사를 통과해도 교정 내역에는 볼 것이 있을 수 있다. 보증과 예시를 함께 고치면 사람이 전에 답한 예시와의 충돌과 바뀐 예시가, 범위를 좁히면
    // 직전 쇄의 범위에서만 나는 오류가, 머물 수 있는 상태를 늘리면 그것이 거기에만 실린다. 판정 줄의 끝이 그 수를 적는다(PG-22)
    const world = order.names.world, i5 = "  I5  for every order in orders in Cancelled:\n      (count of RefundRequested(order)) equals (count of PaymentApproved(order))\n      requires checked, tested\n";
    const swap = (t, cuts) => cuts.reduce((s, [a, b]) => (s.split(a).length === 2 ? s.replace(a, b) : ""), t);
    const said = ({ run }) => `${run ? run.exit : "없음"}${(w.document.querySelector("#verdict .tail") || { textContent: "" }).textContent}`;
    const again = async (feature, small) => {
      await api.importFiles([[name, feature], [world, small]].map(([n, t]) => new File([new TextEncoder().encode(t)], n)));
      return said(await api.print());
    };
    const lineOf = (n) => order.files[name].split("\n").find((l) => l.startsWith(`  | ${n} |`));
    const redone = await again(swap(order.files[name], [
      ["OrderConfirmed, RefundRequested, AssumptionAlert", "OrderConfirmed, AssumptionAlert"], [lineOf(11) + "\n", ""],
      [lineOf(12), "  | 11 | Cancelled | Submit, Cancel, PaymentApproved, PaymentDeclined, PaymentTimeout | ignored |"], [i5, ""],
      ["expect: (count of RefundRequested(o1)) equals 1", "expect: o1.state equals Cancelled"]]), order.files[world]);
    const narrowed = await again(swap(order.files[name], [["resting: Draft", "resting: AwaitingPayment, Draft"], [i5, i5 + "  I19 for every stock in stocks: stock.reserved at most 2\n      requires checked\n"]]),
      swap(order.files[world], [["  order o2: checkout k2, A x 1\n", ""]]));
    row("교정 내역: 검사를 통과한 원고라도 바뀐 예시, 늘어난 resting, 사람이 답한 예시와의 충돌, 직전 쇄의 범위에서 나는 오류를 판정 줄의 끝이 말한다",
      redone === "0 · 교정 내역: 약화 1, 충돌 1, 바뀐 예시 1" && narrowed === "0 · 교정 내역: 오류 1, 바뀐 예시 1, 늘어난 resting 1", `예시를 고침 ${redone} · 범위를 좁힘 ${narrowed}`);

    // 검사기가 읽지 못한 쇄는 건너뛴다. 오타가 든 파일을 한 번 들인 뒤에도 그 앞의 쇄와 견주므로, 오타와 함께 약해진 보증이 드러난다. 상태
    // 상한에 걸려 견주지 못한 때는 판정 줄의 끝이 그렇게 말한다(PG-22)
    clearImpressions();
    api.selectFrame("order", "place-order");
    const typo = await again(swap(order.files[name], [["resting: Draft", "restin: Draft"]]), order.files[world]);
    const mended = await again(text, order.files[world]);
    const head = (w.document.querySelector("#revisions .rev-head") || { textContent: "" }).textContent;
    const ff = w.document.getElementById("f-feature");
    const type = (s) => { ff.value = s; ff.dispatchEvent(new w.Event("input")); };
    type(ff.value + "-- 고침\n");
    api.setMaxStates(5);
    const capped = said(await api.print());
    api.setMaxStates(frames.maxStates);
    row("교정 내역: 검사기가 읽지 못한 쇄는 건너뛰고, 견주지 못한 때는 판정 줄의 끝이 그렇게 말한다",
      typo === "2" && mended === "0 · 교정 내역: 약화 1" && head.startsWith("1쇄(") && head.endsWith("(2쇄는 검사기가 읽지 못해 건너뜀)") && capped === "1 · 교정 내역: 견주지 못함",
      `오타 ${typo} · 고친 뒤 ${mended} · 머리 "${head}" · 상한 5개 ${capped}`);

    // 넣어 본 글은 이 자리의 원고가 아니고, 어휘만 같은 다른 기능은 다른 진술이다. 둘 다 쇄와 견주지 않는다. 다른 기능으로 본 것은 들일 때와 판정
    // 줄의 끝에서 말한다. AI 가 두 이름을 함께 바꿔 돌려주었으면 약화가 가려지기 때문이다. 다시 그 기능으로 돌아오면 그 기능의 쇄와 견준다고 말한다.
    // 파일 이름만 바꿔 돌려준 것은 그 파일 하나만 들여도 견준다. 견본을 넣어 보는 동안 들였으면 저장해 둔 내 원고와 견준다(PG-22)
    const box = w.document.getElementById("revisions"), S = api.state();
    const pit = frames.pitfalls.find((q) => q.case && q.case.frame === "order");
    api.tryCase(pit.title, pit.case.frame, pit.case.sample, pit.case.edits);
    const tried = said(await api.print()), apart = box.hidden && api.impressions().length === 3;
    api.selectFrame("order", "place-order");
    const take = (n, t) => api.importFiles([[order.names.vocab, order.files[order.names.vocab]], [n, t]].map(([m, s]) => new File([new TextEncoder().encode(s)], m)));
    const other = await take("other_order.goethe", order.files[name].replace("feature PlaceOrder", "feature OtherOrder"));
    const says = (t) => w.document.getElementById("toast").textContent.includes(t);
    const told = says("다른 기능으로 보았습니다. 앞의 원고나 쇄와 견주지 않습니다.") && other.took.length === 2 && other.impression === null;
    const strange = said(await api.print()), away = box.textContent.includes("다른 기능의 것이라 견주지 않았습니다") && api.impressions().length === 3;
    const weaker = swap(order.files[name], [[i5, ""]]);
    await take(name, weaker);
    const back = says("이 기능의 3쇄와 견줍니다") && said(await api.print()) === "0 · 교정 내역: 약화 1";
    clearImpressions();
    api.selectFrame("order", "place-order");
    type(ff.value + "-- 내 원고\n");
    w.document.getElementById("btn-reset").click();
    const trying = Boolean(S.trial);
    const v2 = await api.importFiles([new File([new TextEncoder().encode(weaker)], "place_order_v2.goethe")]);
    const renamed = said(await api.print()), mine = trying && v2.impression === 2 && api.impressions()[0].files.feature.text.endsWith("-- 내 원고\n");
    row("교정 내역: 넣어 본 글은 쇄와 견주지 않고, 다른 기능이면 견주지 않았다고 말하고, 같은 기능이면 파일 이름이 바뀌었어도 내 원고와 견준다",
      tried === "0" && apart && told && strange === "0 · 교정 내역: 견주지 않음" && away && back && mine && renamed === "0 · 교정 내역: 약화 1",
      `넣어 본 글 ${tried}, 감춤 ${apart} · 다른 기능 ${strange}, 들일 때 ${told}, 내역 ${away} · 돌아온 기능 ${back} · 넣어 보는 동안 들인, 파일 이름이 바뀐 기능 ${renamed}, ${v2.impression}쇄, 내 원고 ${mine}`);

    // 앞 판의 작업이 끊겨도 교정 내역은 기다리던 [찍기]를 밀어내지 않고, 뒤에 찍은 판의 것을 덮지 않는다. 교정 내역이 끊기면 까닭을 싣고, 판정은
    // 그대로 두고 그 끝에 견주지 못했다고 적는다. 쪽의 맨 위에서 기다리면 내역이 그 자리에 보이고, 거기서 읽는 동안 뒤의 결과가 와도 끌고 오지 않는다.
    // 교정지가 줄거나 늘어 브라우저가 쪽을 옮긴 것은 사람이 옮겨 간 것이 아니다. 파일을 들이지 못한 까닭은 뒤에 온 판정도, 끊긴 작업의 말도 덮지
    // 않는다(PG-22)
    const until = async (f) => { for (let i = 0; i < 4000 && !f(); i++) await new Promise((res) => setTimeout(res, 5)); return f(); };
    const runs = (kinds) => S.engine.current && kinds.includes(S.engine.current.job.kind) ? S.engine.current.job.kind : "";
    clearImpressions();
    api.selectFrame("machine", "approval");
    const own = ff.value;
    api.impress();
    type(own + "-- 앞 판\n");
    const p1 = api.print();
    await until(() => runs(["questions", "revision"]));
    type(own + "오타\n");
    const p2 = api.print();
    const cut1 = runs(["questions", "revision"]);
    S.engine.cut("timeout");
    const late = said(await p2);
    await p1;
    const last = S.printed.files.feature.text === ff.value && Boolean(S.revision) && S.revision.files.feature.text === ff.value && Boolean(S.revision.skipped);
    type(own + "-- 뒤 판\n");
    const p3 = api.print();
    const cut2 = await until(() => runs(["revision"]));
    S.engine.cut("timeout");
    const kept = said(await p3), whys = box.querySelector(".rev-note") ? box.querySelector(".rev-note").textContent : "";
    row("교정 내역: 작업이 끊겨도 마지막에 누른 [찍기]와 그 판정이 남는다",
      late === "2" && last && kept === "0 · 교정 내역: 견주지 못함" && whys.startsWith("교정 내역") && whys.includes("끊었습니다"),
      `끊은 것 ${cut1}, ${cut2} · 뒤의 [찍기] ${late}, 그 판의 것 ${last} · 교정 내역이 끊김 ${kept} "${whys}"`);

    type(own + "-- 셋째 판\n");
    ff.blur();
    const top = () => w.scrollTo({ top: 0, behavior: "instant" });
    const p4 = api.print();
    await until(() => runs(["revision"]));
    top();
    await p4;
    const h = w.document.getElementById("rev-h"), waited = !box.hidden && inView(w, h) && w.scrollY < 100;
    w.document.getElementById("verdict").scrollIntoView({ block: "center" });
    const p5 = api.questions();
    top();
    await p5;
    const read = inView(w, h) && w.document.getElementById("toast").textContent.includes("질문 ");
    type(own + "-- 넷째 판\n");
    ff.blur();
    top();
    await api.print();
    const pulled = inView(w, w.document.getElementById("verdict"));
    const p6 = api.questions();
    top();
    const broken = () => api.importFiles([new File([new Uint8Array([0xff, 0xfe, 0x00])], "broken.goethe")]);
    await broken();
    await p6;
    const refused = [says("broken.goethe") && Boolean(S.printed.questions)];
    clearImpressions();
    const stays = [];
    for (const t of ["오타\n", "-- 다섯째 판\n"]) {
      type(own + t);
      ff.blur();
      w.scrollTo({ top: w.document.documentElement.scrollHeight, behavior: "instant" });
      await new Promise((res) => w.requestAnimationFrame(() => setTimeout(res, 0)));
      const y = w.scrollY;
      await api.print();
      stays.push(`${Math.round(y)} → ${Math.round(w.scrollY)} ${inView(w, w.document.getElementById("verdict"))}`);
    }
    await broken();
    const p7 = api.questions();
    await until(() => runs(["questions"]));
    S.engine.cut("timeout");
    await p7;
    refused.push(says("broken.goethe") && w.document.getElementById("notes").textContent.includes("질문 뽑기가"));
    row("보던 자리: 교정 내역의 자리에서 기다리거나 읽는 사람을 끌고 오지 않고, 누른 자리에 있던 사람에게는 판정을 보인다", waited && read && pulled && refused.every(Boolean) && stays.every((s) => s.endsWith("true")),
      `기다림 ${waited} · 읽음 ${read} · 누른 자리 ${pulled} · 거절의 까닭 ${refused.join(", ")} "${w.document.getElementById("toast").textContent}" · 쪽 끝에서 ${stays.join(", ")}`);

    // [그만두기]는 지금 도는 일 하나를 그만두고, 그 뒤에 맡긴 다른 일은 이어서 돈다. 교정 내역이 도는 동안 같은 원고를 한 번 더 찍으려던 것은 함께
    // 거둔다. 남기면 방금 그만둔 교정 내역이 처음부터 다시 돈다. 저절로 도는 교정 내역은 3초가 지나도 제 이름을 적는다(PG-24)
    const ends = (r) => (r.run ? "냄" : r.error || "없음"), ahead = () => (S.engine.pending ? S.engine.pending.job.kind : ""), quits = [];
    const quit = async (name) => { quits.push(`${name}: ${runs([(S.engine.current || { job: {} }).job.kind])} 뒤에 ${ahead()}`); S.engine.stop(); await new Promise((res) => setTimeout(res, 0)); return w.document.getElementById("toast").textContent; };
    clearImpressions();
    api.selectFrame("machine", "approval");
    api.impress();
    type(own + "-- 여섯째 판\n");
    const a1 = api.print();
    await until(() => runs(["revision"]));
    const a2 = api.questions();
    S.engine.current.slowShown = true;   // 3초가 지났다
    S.engine.changed();
    quits.push(`${w.document.getElementById("busy-text").textContent} ${!w.document.getElementById("btn-stop").hidden}`);
    const a3 = await quit("질문을 맡김");
    quits.push(`${ends((await a1).revision)} ${ends(await a2)} ${a3 === "교정 내역을 그만두었습니다."}`);
    type(own + "-- 일곱째 판\n");
    const b1 = api.print();
    await until(() => runs(["revision"]));
    const b2 = api.print();
    await quit("한 번 더 찍음");
    quits.push(`${ends((await b1).revision)} ${(await b2).error} ${S.engine.current || S.engine.pending ? "다시 돎" : "다 멈춤"}`);
    const c1 = api.questions();
    await until(() => runs(["questions"]));
    type(own + "-- 여덟째 판\n");
    const c2 = api.print(), c3 = await quit("고쳐서 찍음");
    quits.push(`${ends(await c1)} ${ends(await c2)} ${c3.startsWith("질문 뽑기를 그만두었습니다.")}`);
    row("[그만두기]: 지금 도는 일의 이름을 끝까지 적고 그것만 그만둔다. 그 뒤에 맡긴 다른 일은 이어서 돌고, 같은 원고를 한 번 더 찍으려던 것은 함께 거둔다",
      quits.join(" / ") === "교정 내역을 내는 중입니다(직전 쇄와 견줌)… true / 질문을 맡김: revision 뒤에 questions / 교정 내역을 그만두었습니다. 냄 true / 한 번 더 찍음: revision 뒤에 check / 교정 내역을 그만두었습니다. superseded 다 멈춤 / 고쳐서 찍음: questions 뒤에 check / cut 냄 true",
      quits.join("\n"));

    // 전화기의 폭에서 쪽의 맨 위를 보면 짧은 알림의 자리에 교정 내역의 제목이 있다. 알림은 왼쪽을 비워 제목을 가리지 않는다(PG-24)
    const note = w.document.getElementById("toast"), words = w.document.createRange(), sits = [];
    words.selectNodeContents(h);
    await api.print();
    const wide = w.innerWidth;
    for (const width of ["390px", "320px", ""]) {
      frameEl.style.width = width;
      await until(() => w.innerWidth === (parseInt(width, 10) || wide));
      w.document.getElementById("verdict").scrollIntoView({ block: "center" });
      const q = api.questions();
      top();
      await q;
      for (const say of [null, broken]) {
        if (say) await say();
        const n = note.getBoundingClientRect(), r = words.getBoundingClientRect(), head = w.document.querySelector(".runhead").getBoundingClientRect().bottom;
        sits.push({ ok: inView(w, h) && n.height > 0 && n.top >= head && n.top < head + 8 && (n.left >= r.right + 4 || n.top >= r.bottom), said: `${w.innerWidth}px "${note.textContent.slice(0, 24)}" 알림 ${Math.round(n.left)}, ${Math.round(n.top)}~${Math.round(n.bottom)} · 제목 ~${Math.round(r.right)}, ${Math.round(r.top)}~${Math.round(r.bottom)}` });
      }
      w.document.body.click();
    }
    row("전화기의 폭: 면주 아래의 짧은 알림이 교정 내역의 제목을 가리지 않는다", sits.length === 6 && sits.every((s) => s.ok), sits.map((s) => s.said).join("\n"));
  }

  // 횟수 비교(6단계 조건 2, 설계 7.3절의 3): (count of Submit(order)) at most 3 에 검사기의 주의 줄과 조판자 주가 뜬다.
  {
    api.selectFrame("order", "place-order");
    const ff = w.document.getElementById("f-feature");
    const at = "  I4  for every order";
    const fits = ff.value.split(at).length === 2;
    ff.value = ff.value.replace(at, "  I19 for every order in orders: (count of Submit(order)) at most 3\n      requires checked\n" + at);
    ff.dispatchEvent(new w.Event("input"));
    const r = await api.print();
    const warn = r.run ? r.run.stdout.split("\n").find((l) => l.startsWith("주의: ") && l.includes("I19:") && l.includes("'at most 3'")) : null;
    const notes = w.document.getElementById("notes").textContent;
    const shown = proofs(w)[0] ? proofs(w)[0].textContent : "";
    row("횟수 비교(조건 2): (count of Submit(order)) at most 3 에 검사기의 주의 줄과 조판자 주가 뜬다", fits && Boolean(warn) && shown.includes(warn)
      && r.run.result.diagnostics.some((d) => d.code === "count-over-cap") && notes.includes("I19: 이 문장의 통과는 믿을 수 없습니다. 까닭은 교정지의 주의 줄에 있습니다.") && !notes.includes("undefined"),
      `주의 "${warn}" · 조판자 주 "${notes.slice(0, 240)}"`);
    // 뒤에 맡긴 작업이 끊겨도 남은 결과의 주는 지우지 않는다. 판정은 통과라고만 말하므로 이 주가 없으면 믿어도 되는 통과로 읽힌다(PG-22)
    ff.value = ff.value.replace("(count of Submit(order)) at most 3", "(count of PaymentRequested(order)) at most 3");
    ff.dispatchEvent(new w.Event("input"));
    const passed = await api.print();
    const q = api.questions();
    api.state().engine.stop();
    await q;
    const after = w.document.getElementById("notes").textContent;
    row("조판자 주: 뒤에 맡긴 작업이 끊겨도 남은 결과의 주는 그대로 있다", passed.run && passed.run.exit === 0
      && after.includes("I19: 이 문장의 통과는 믿을 수 없습니다") && after.includes("질문 뽑기를 그만두었습니다"), `종료 ${passed.run && passed.run.exit} · 조판자 주 "${after}"`);
  }

  // 청탁서: 지침 전문과 원고가 실린다.
  {
    api.selectFrame("seats", "seats");
    const chat = api.briefChat();
    const agent = api.briefAgent();
    const brief = await getJSON("engine/brief.json");
    const seats = frames.frames.find((f) => f.id === "seats");
    row("청탁서: 대화창용에 지침 전문과 틀 문단이 실린다", chat.includes(brief.guide.text.trimEnd()) && chat.includes(seats.brief) && chat.includes("book_seats.goethe"), `${chat.length}자`);
    row("청탁서: 에이전트용에 상태 상한이 실린다", agent.includes(`--max-states ${frames.maxStates}`) && agent.includes("guide-ai.md"), `${agent.length}자`);
  }

  // 완료 조건 3: 주문 6개 범위의 작업이 검사기의 상한 메시지로 끝난다. 상한 20만을 준 같은 작업은 30초에 끊기고,
  // 다음 작업이 1.5초 안에 받아진다.
  if (LONG) {
    const six = [{ file: "world", old: "  order o3: checkout k3, A x 2\n", new: "  order o3: checkout k3, A x 2\n  order o4: checkout k3, A x 1\n  order o5: checkout k3, A x 1\n  order o6: checkout k3, A x 1\n" }];
    api.selectFrame("order", "place-order");
    api.loadFiles(api.sampleFiles("order", "place-order", six));
    let t = performance.now();
    let r = await api.print();
    row("주문 6개 범위: 검사기의 상한 메시지로 끝난다", r.run && r.run.exit === 1 && r.run.stdout.includes(`상태 상한 ${frames.maxStates}개`),
      r.run ? `${Math.round(performance.now() - t)}ms · ${r.run.stdout.split("\n").find((l) => l.includes("상태 상한")) || ""}` : JSON.stringify(r));
    // 설계의 시험 인자는 상한 20만이지만, 이 기기(M1)에서 20만 상태는 39.7초에 스스로 끝났다. 더 빠른 기계에서도
    // 30초 전에 끝나지 않도록 상한을 200만으로 둔다. 감시 장치가 30초에 끊는지만 본다.
    api.setMaxStates(2000000);
    t = performance.now();
    const p1 = api.print();
    await new Promise((res) => setTimeout(res, 4500));
    const stop = () => !w.document.getElementById("btn-stop").hidden && !w.document.getElementById("busy").hidden;
    const stopBefore = stop();
    w.document.getElementById("btn-stop").focus();
    api.setMaxStates(frames.maxStates);
    const p2 = api.print();
    await new Promise((res) => setTimeout(res, 300));
    const stopAfterQueue = stop();
    r = await p1;
    const cutMs = performance.now() - t;
    const d = r.detail || {};
    row("오래 도는 작업: 30초에 끊긴다 (보이는 시간과 벽시계 모두)", r.error === "cut" && d.cut === "timeout" && d.visibleMs >= 30000 && d.visibleMs < 33000 && cutMs >= 29500 && cutMs < 40000,
      `끊김 ${d.cut || "없음"} · 보이는 시간 ${Math.round(d.visibleMs || 0)}ms · 벽시계 ${Math.round(cutMs)}ms`);
    row("오래 도는 작업의 [그만두기]: 다음 작업을 맡겨도 남는다", stopBefore && stopAfterQueue, `3초 뒤 ${stopBefore} · 다음 작업을 맡긴 뒤 ${stopAfterQueue}`);
    const moved = w.document.activeElement.id;
    row("[그만두기]가 사라지면 초점이 옆의 단추로 간다", ["btn-print", "btn-questions"].includes(moved), `초점 ${moved || w.document.activeElement.tagName}`);
    const r2 = await p2;
    const wait = r2.timing && d.cutAt ? r2.timing.startedAt - d.cutAt : NaN;
    row("끊긴 뒤 기다리던 작업이 받아진다", Boolean(r2.run && r2.run.exit === 1 && r2.run.stdout.includes(`상태 상한 ${frames.maxStates}개`)),
      `끊긴 때부터 시작까지 ${Math.round(wait)}ms`);
    row("끊긴 뒤 기다리던 작업이 1.5초 안에 받아진다", wait <= 1500, `끊긴 때부터 시작까지 ${Math.round(wait)}ms (워커를 새로 띄우는 시간)`, { advisory: true });

    // 원고를 통째로 바꾸면 옛 원고의 오래 도는 작업은 끊기고, 새 원고의 작업이 곧 돈다.
    api.selectFrame("order", "place-order");
    api.loadFiles(api.sampleFiles("order", "place-order", six));
    api.setMaxStates(2000000);
    const old = api.print();
    await new Promise((res) => setTimeout(res, 2500));
    api.setMaxStates(frames.maxStates);
    const t0 = performance.now();
    api.selectFrame("seats", "seats");
    const fresh = await api.print();
    const took = performance.now() - t0;
    const oldR = await old;
    row("원고를 바꾸면 옛 원고의 오래 도는 작업을 끊는다", oldR.stale === true && Boolean(fresh.run) && fresh.run.exit === 0 && took < 8000,
      `옛 작업 ${JSON.stringify(oldR).slice(0, 40)} · 새 원고의 찍기까지 ${Math.round(took)}ms`);
  } else {
    row("30초 감시 장치", true, "?long=1 로 열어야 돕니다", { skipped: true });
  }

  await bookChecks(fidelity);
  await specimenChecks(fidelity);
  await lessonChecks(fidelity, await getJSON("engine/proofs.json"));
  await columnChecks(fidelity);
  await versionChecks(await getJSON("engine/proofs.json"));
  await dialogueChecks(fidelity);
  await writingChecks(fidelity, await getJSON("engine/proofs.json"));
  await narrowTableChecks();
  // 서장 도판과 진행 표시는 5장의 첫 그리기를 재는 bookChecks 뒤에 둔다(앞서 다른 쪽을 열면 캐시가 데워져 그 측정이 흔들린다)
  await roundChecks(api, w, fidelity);
  await printedChecks(api, examples, await getJSON("engine/proofs.json"));
  const plates = await sourceChecks(examples, await getJSON("engine/plates.json"));
  await progressChecks(await getJSON("engine/proofs.json"));
  await readingChecks();
  coverageRow(plates);

  const ok = items.every((i) => i.ok || i.advisory || i.skipped);
  window.selftestResult.status = ok ? "pass" : "fail";
  const over = items.filter((i) => !i.ok && i.advisory).length;
  document.getElementById("summary").textContent = (ok ? `모두 통과했습니다 (${items.length}개).` : `실패 ${items.filter((i) => !i.ok && !i.advisory).length}개 / ${items.length}개.`)
    + (over ? ` 측정 ${over}개가 기준을 넘었습니다.` : "");
  document.documentElement.dataset.selftest = ok ? "pass" : "fail";
}

// ───────────────────────── 책: 빠진 도판 (5단계, PG-07g) ─────────────────────────
//
// 앞 단위들이 selftest 에 넣지 않은 도판을 채운다(설계 8.4절 selftest 의 (가), 5단계 조건 5).
//
// (1) 인쇄 상태만 있는 도판. 6장의 도판 6-1, 6-2 와 8장의 도판 8-1 은 4단계부터 쪽에 엔진이 뜨지 않는 도판이고, 11장의 연습 5(도판 11-5)는
//     문항만 있는 연습이라 lessonChecks 가 검사기를 돌리지 않는다. 그 명령을 작업실의 워커로 다시 돌려 마지막 명령의 교정지가 쪽에 찍힌 빌드의
//     글과 글자까지 같은지 본다(연습 5 는 proofs.json 의 시작 상태의 견본과 종료 코드도). 명령은 조판 지시서(manuscript/imposition.json 의
//     run. 연습 5 는 lessons/ex05-…/lesson.json 의 runs)를 옮겨 적은 것이다. 사이트에는 그 파일이 실리지 않으므로 여기에 두고, 마지막 명령이
//     쪽의 교정지 머리와 다르면 실패로 적어 옮겨 적은 것이 낡았음을 알린다. 파일은 예시 파일 전부(engine/examples.json)다.
//     워커는 test --impl 을 돌리지 못한다(검사기가 구현을 별도 프로세스로 돌리는데 Pyodide 에는 프로세스가 없다). 그 명령이 종료 2 로 끝나
//     교정지가 다르면 건너뛴 것으로 적는다. 쪽에는 빌드가 네이티브로 돌린 결과가 찍혀 있다.
// (2) 도판의 원문. 원문 얼굴(pre.src)이 있는 도판마다 줄(span.l 의 data-line)이 워커가 받는 원문(도판의 정의 plates.json 의 files, 없으면
//     examples.json)의 그 줄과 같은지 본다. 교정지가 없는 도판(도판 3-1 의 기능 전문)은 이것이 시작 상태의 견줌이다.
// (3) 책의 도판 모두(차례가 가리키는 쪽의 figure.plate)가 위의 확인이나 앞 단위들의 확인(cover) 가운데 하나에 들었는지 본다.
const PRINTED = [
  { page: "ch06.html", fig: "fig-6-1", runs: [["test", "place_order.goethe", "--impl", "order_service_buggy.py"]] },
  { page: "ch06.html", fig: "fig-6-2", runs: [["check", "place_order.goethe"], ["test", "place_order.goethe", "--impl", "order_service.py"], ["audit", "place_order.goethe"]] },
  { page: "ch08.html", fig: "fig-8-1", runs: [["diff", "place_order.goethe", "place_order_v2.goethe"]] },
  { page: "ch11.html", fig: "fig-11-5", runs: [["diff", "place_order.goethe", "place_order_v2.goethe"]], lesson: 5 },
];

async function fetchDoc(page) {
  const r = await fetch(page);
  if (!r.ok) throw new Error(`${page}: HTTP ${r.status}`);
  return new DOMParser().parseFromString(await r.text(), "text/html");
}

async function printedChecks(api, examples, proofsData) {
  const S = api.state();
  const docs = {};
  for (const g of PRINTED) {
    const name = `책: 도판 ${g.fig.slice(4)} 의 명령을 워커로 다시 돌린 교정지가 쪽에 찍힌 빌드의 글과 같다`;
    try {
      const doc = docs[g.page] || (docs[g.page] = await fetchDoc(g.page));
      const fig = doc.getElementById(g.fig);
      const pre = fig && doc.getElementById(g.fig + "-proof");
      const head = pre && pre.closest(".proof").querySelector(":scope > p.ph code");
      if (!pre || !head) { row(name, false, `${g.page} 에 ${g.fig} 의 교정지가 없습니다`); continue; }
      const last = g.runs[g.runs.length - 1];
      if (head.textContent !== "python3 goethe.py " + last.join(" ")) {
        row(name, false, `교정지 머리 '${head.textContent}' 가 selftest.js 의 명령 '${last.join(" ")}' 과 다릅니다. PRINTED 를 조판 지시서에 맞추십시오`);
        continue;
      }
      cover(g.fig);
      const want = pre.textContent;
      const t0 = performance.now();
      const r = await S.engine.submit({ kind: "selftest", files: { ...examples.files }, argvs: g.runs, limitMs: 60000, gen: S.gen });
      const runs = r.result.runs;
      const got = runs[runs.length - 1].stdout;
      const exits = runs.map((x) => x.exit);
      const impl = runs.findIndex((x, i) => g.runs[i].includes("--impl") && x.exit === 2);
      if (got !== want && impl >= 0) {
        const said = ((runs[impl].stdout || "") + "\n" + (runs[impl].stderr || "")).split("\n").map((l) => l.trim()).filter(Boolean);
        const why = said.find((l) => /오류|Error|error/.test(l)) || said[said.length - 1] || "";
        unrun.push(g.fig);
        row(name, true, `워커는 test --impl 을 돌리지 못합니다(${runs[impl].argv.join(" ")}: 종료 2 · ${why}). 쪽에는 빌드가 네이티브로 돌린 결과가 찍혀 있습니다`, { skipped: true });
        continue;
      }
      const extra = [];
      if (g.lesson) {
        const p = proofsData.lessons.find((x) => x.number === g.lesson);
        const s0 = p && p.samples.find((x) => !Object.keys(x.quiz).length);
        if (!s0) extra.push(`proofs.json 에 연습 ${g.lesson} 의 시작 상태가 없습니다`);
        else {
          if (s0.stdout !== want) extra.push("proofs.json 의 시작 상태와 쪽의 교정지: " + firstDiff(want, s0.stdout));
          if (JSON.stringify(s0.exits) !== JSON.stringify(exits)) extra.push(`종료 ${exits} (proofs.json ${s0.exits})`);
        }
      }
      row(name, got === want && !extra.length,
        firstDiff(got, want) || extra.join("\n") || `${want.length}자, 종료 ${exits}, 워커 ${Math.round(performance.now() - t0)}ms`);
    } catch (e) {
      row(name, false, `${e && e.message ? e.message : JSON.stringify(e).slice(0, 300)}`);
    }
  }
}

// 차례(index.html)가 가리키는 책의 쪽. 작업실과 자체 검사는 뺀다
async function bookPages() {
  const doc = await fetchDoc("index.html");
  const out = ["index.html"];
  for (const a of doc.querySelectorAll("a[href]")) {
    const h = a.getAttribute("href").split("#")[0];
    if (!/^[\w-]+\.html$/.test(h) || h === "workshop.html" || h === "selftest.html" || out.includes(h)) continue;
    out.push(h);
  }
  return out;
}

function sourceFile(pre, fig) {
  const ver = pre.closest("[data-file]");
  if (ver) return ver.dataset.file;
  const box = pre.closest(".scroll");
  const fn = box && box.previousElementSibling;
  if (fn && fn.matches("p.fn") && fn.querySelector("code")) return fn.querySelector("code").textContent;
  const src = (fig.dataset.src || "").split(":");
  return src[0].startsWith("lessons/") ? src[1] : src[0].split("/").pop();
}

async function sourceChecks(examples, platesData) {
  const own = Object.fromEntries((platesData.plates || []).map((p) => [p.fig, p.files || {}]));
  const all = [];
  for (const page of await bookPages()) {
    const doc = await fetchDoc(page);
    const figs = [...doc.querySelectorAll("figure.plate[id]")];
    if (!figs.length) continue;
    const bad = [];
    let lines = 0, n = 0;
    for (const fig of figs) {
      all.push({ page, id: fig.id });
      const pres = [...fig.querySelectorAll("pre.src")];
      if (!pres.length) continue;
      n += 1;
      let ok = true;
      for (const pre of pres) {
        const file = sourceFile(pre, fig);
        const text = (own[fig.id] || {})[file] ?? examples.files[file];
        if (text === undefined) { bad.push(`${fig.id}: ${file} 를 찾지 못했습니다`); ok = false; continue; }
        const src = text.split("\n");
        for (const l of pre.querySelectorAll("span.l[data-line]")) {
          lines += 1;
          const k = Number(l.dataset.line);
          if (l.textContent.replace(/\n$/, "") !== src[k - 1]) {
            ok = false;
            bad.push(`${fig.id}: ${file}:${k} ${JSON.stringify(l.textContent.slice(0, 50))} (원문 ${JSON.stringify((src[k - 1] || "").slice(0, 50))})`);
            break;
          }
        }
      }
      if (ok && !fig.querySelector("pre.out")) cover(fig.id);   // 교정지가 없는 도판은 원문이 곧 시작 상태다
    }
    if (n) row(`책: ${page} 의 도판 ${n}개의 원문 얼굴이 워커가 받는 원문과 줄마다 같다`, !bad.length, bad.slice(0, 5).join("\n") || `${lines}줄`);
  }
  return all;
}

function coverageRow(plates) {
  const miss = plates.filter((p) => !covered.has(p.id));
  row(`책의 도판 ${plates.length}개가 모두 자체 검사의 어느 확인에 든다 (설계 8.4절 selftest 의 (가)·(나))`, plates.length > 0 && !miss.length,
    (miss.length ? "빠진 도판: " + miss.map((p) => `${p.page}#${p.id}`).join(", ") : plates.map((p) => p.id.slice(4)).join(" "))
    + (unrun.length ? `\n워커로 다시 돌리지 못해 원문 얼굴만 견준 도판: ${unrun.map((id) => id.slice(4)).join(", ")}` : ""));
}

// ───────────────────────── 책: 서장 도판 "한 바퀴" (5단계, PG-07f) ─────────────────────────
//
// 서장 도판(앞붙이의 round.html)은 모두 인쇄 상태다. 설계 8.4절 selftest 의 (가)대로, 명령을 돌린 도판마다 그 진술의 원문(selftest.json 의
// round 의 feature. 의뢰서의 첫 초안, 원본, 예시 E3 를 넣은 판)을 작업실의 워커로 다시 돌려 교정지가 빌드의 것과 글자까지 같은지 보고,
// 찍힌 쪽의 도판이 빌드의 HTML 과 같으며 도판에 고른 줄이 워커의 교정지의 그 줄들과 같은지 본다. 쪽에는 엔진이 뜨지 않는다.
async function roundChecks(api, w, fidelity) {
  const groups = fidelity.round || [];
  if (!groups.length) { row("책: 서장 도판의 견본", false, "selftest.json 에 서장 도판의 견본이 없습니다"); return; }
  const got = {};
  // 머리의 주의 줄은 진술의 파일 이름을 적는데(goethe-lang C-66) 작업실은 도판 0-3 의 진술을 place_order.goethe 로 돌린다. 이름만 떼고 견준다
  const unnamed = (s) => s.replace(/^(주의: )[^\s:]+(:\d+: )/gm, "$1<파일>$2");
  for (const g of groups) {
    if (!g.runs) continue;
    api.selectFrame("order", "place-order");
    const files = api.sampleFiles("order", "place-order");
    files.feature.text = g.feature;
    api.loadFiles(files);
    await api.print();
    let ps = proofs(w);
    if (g.runs.questions && ps.length < 2) { await api.questions(); ps = proofs(w); }
    got[g.plate] = {};
    ["check", "questions"].forEach((cmd, k) => {
      if (!g.runs[cmd]) return;
      const p = ps[k];
      const text = p ? p.textContent : "";
      got[g.plate][cmd] = text;
      const want = g.runs[cmd];
      row(`책: 서장 도판 ${g.plate} 의 ${cmd} 를 워커로 다시 돌린 교정지가 빌드의 것과 같다`,
        Boolean(p) && unnamed(text) === unnamed(want.stdout) && p.dataset.exit === String(want.exit),
        firstDiff(unnamed(text), unnamed(want.stdout)) || `${text.length}자, 종료 ${p ? p.dataset.exit : "없음"} (빌드 ${want.exit})`);
    });
  }
  const bw = await openBook("", groups[0].page);
  for (const g of groups) {
    const fig = bw.document.getElementById(g.fig);
    if (fig) cover(g.fig);
    const t = bw.document.createElement("template");
    t.innerHTML = g.html;
    const want = t.content.firstElementChild.outerHTML;
    const html = fig ? fig.outerHTML : "";
    const extra = [];
    for (const [cmd, pk] of Object.entries(g.picks || {})) {
      const lines = ((got[g.plate] || {})[cmd] || "").split("\n");
      const pre = bw.document.getElementById(pk.fig + "-proof");
      const shown = pre ? pre.textContent.split("\n") : [];
      if (JSON.stringify(shown) !== JSON.stringify(pk.lines.map((n) => lines[n - 1]))) extra.push(`${cmd} 의 고른 줄이 워커의 교정지의 줄 ${pk.lines.join(", ")} 과 다릅니다`);
    }
    row(`책: 서장 도판 ${g.plate} 의 인쇄 상태가 빌드의 글과 같다` + (g.picks && Object.keys(g.picks).length ? "(고른 줄은 워커의 교정지 그대로)" : ""),
      html === want && !extra.length && bw.book.engineState() === "idle",
      extra.join(" · ") || firstDiff(html, want) || `엔진 ${bw.book.engineState()}`);
  }
  if (bookFrame) bookFrame.remove();
  bookFrame = null;
}

// 진행 표시와 독해 기록(PG-07f. 설계 6.3절 끝, 7.6절). 책은 ?selftest=1 이면 독자의 기록과 따로 된 열쇠(goethe-book:selftest:…)를 쓰므로
// 이 검사는 독자의 마친 연습과 독해 기록을 건드리지 않는다. 연습 1 에 원문 얼굴에서 답을 고르고 조판 얼굴로 바꾼 뒤 [답 내기]를 눌러 맞게 답하고,
// 이어 조판 얼굴에서 한 문항을 틀리게 다시 답한다. 저장된 마친 연습과 독해 기록(답을 낸 때의 얼굴, 문항마다 고를 때의 얼굴과 맞음, 얼굴마다의 수,
// 본 얼굴의 차례)을 본다. 앞 장의 도판 4-1 에는 채점이 없어 완료 표시를 주지 않고, 11-3 의 합격은 연습 3 을 남긴다. 차례에서 연습 1 과 3 에만
// 표시가 붙고, 기록의 [지우기]는 한 번 더 물은 뒤 기록만 지운다. 시험 전후에 자체 검사의 열쇠를 지운다.
async function progressChecks(proofsData) {
  const keys = ["goethe-book:selftest:done", "goethe-book:selftest:reading-log"];
  const real = ["goethe-book:done", "goethe-book:reading-log"];
  const read = (ks) => { try { return ks.map((k) => localStorage.getItem(k)); } catch { return null; } };
  const clear = () => { try { keys.forEach((k) => localStorage.removeItem(k)); } catch { /* 막혀 있으면 아래가 실패로 알린다 */ } };
  const realBefore = JSON.stringify(read(real));
  clear();
  try {
    const ex1 = proofsData.lessons.find((x) => x.lesson === "ex01-read-the-table");
    const key = ex1 && ex1.key;
    if (!key) { row("책: 진행 표시와 독해 기록", false, "proofs.json 의 연습 1 에 key 가 없습니다"); return; }
    const items = Object.keys(key);
    const wrong = Object.fromEntries(items.map((id, k) => [id, k === 0 ? (key[id] === "①" ? "②" : "①") : key[id]]));
    let w = await openBook("", "ch11.html");
    let api = w.book;
    api.face("fig-11-1", "source");
    api.pick("fig-11-1", key);
    api.face("fig-11-1", "typeset");
    const r1 = await api.submit("fig-11-1");
    const r2 = await api.answer("fig-11-1", wrong);
    const done = api.done();
    const log = api.log();
    const a = log[0] || {}, b = log[1] || {};
    const file = JSON.parse(api.logFile());
    row("책: 연습 1 에 합격하면 마친 연습으로 남고, 문항마다 고를 때 보던 얼굴과 맞음이 독해 기록에 남는다",
      r1 && r1.is === "pass" && r1.logged === true && Boolean(done["1"]) && Object.keys(done).length === 1 && log.length === 2
      && a.exercise === 1 && a.face === "typeset" && JSON.stringify(a.seen) === JSON.stringify(["source", "typeset"]) && a.verdict === "pass"
      && (a.items || []).every((x) => x.correct === true && x.face === "source")
      && a.byFace.source.answered === items.length && a.byFace.source.correct === items.length && !a.byFace.typeset
      && b.face === "typeset" && b.verdict === (r2 && r2.is) && b.verdict !== "pass" && b.items[0].correct === false && b.items[0].face === "typeset"
      && Array.isArray(file.entries) && file.entries.length === 2,
      `판정 ${r1 && r1.is} / ${r2 && r2.is} · 마친 연습 ${Object.keys(done).join(",")} · 기록 ${log.length}개 · 낸 때의 얼굴 ${a.face}, ${b.face} · 고를 때의 얼굴 ${(a.items || []).map((x) => x.face).join(",")}`);
    // 도판 4-1 에서 연습 3 의 모범 답(more than)을 골라도 연습 3 은 마친 것이 되지 않는다(4-1 에는 채점이 없다). 11장의 도판 11-3 에서
    // 같은 답을 고르면 워커의 채점이 합격이고 연습 3 이 마친 것이 된다(자리가 있는 연습의 길)
    w = await openBook("", "ch04.html");
    api = w.book;
    const r4 = await api.choose("4-1", { bound: { choice: "more than" } });
    const done4 = api.done();
    row("책: 앞 장의 도판 4-1 에서 연습 3 의 답을 골라도 마친 연습으로 남지 않는다",
      Boolean(r4 && r4.result) && !r4.result.lesson && !("3" in done4) && Object.keys(done4).length === 1,
      `채점 ${JSON.stringify(r4 && r4.result && r4.result.lesson)} · 마친 연습 ${Object.keys(done4).join(",")}`);
    w = await openBook("", "ch11.html");
    api = w.book;
    const r3 = await api.choose("11-3", { bound: { choice: "more than" } });
    const done3 = api.done();
    row("책: 연습 3(도판 11-3)에 합격하면 마친 연습으로 남는다",
      Boolean(r3 && r3.result && r3.result.lesson && r3.result.lesson.pass) && api.hint("11-3") === "pass" && Boolean(done3["3"]),
      `채점 ${JSON.stringify(r3 && r3.result && r3.result.lesson)} · 마친 연습 ${Object.keys(done3).join(",")}`);
    w = await openBook("", "index.html");
    const marks = [...w.document.querySelectorAll("nav.book-toc li[data-exercise]")].filter((li) => li.querySelector(":scope > span.done")).map((li) => li.dataset.exercise);
    const mark = w.document.querySelector('nav.book-toc li[data-exercise="1"] > span.done');
    const box = w.document.getElementById("reading-log");
    const btns = box ? [...box.querySelectorAll("button")] : [];
    row("책: 차례에서 마친 연습 1 과 3 에만 표시가 붙고(이름 \"마침\", 크기가 있음), 독해 기록의 수와 단추가 보인다",
      JSON.stringify(marks) === JSON.stringify(["1", "3"]) && mark && mark.getAttribute("aria-label") === "마침" && mark.getBoundingClientRect().width > 0
      && Boolean(box) && box.textContent.includes("적어 둔 기록 2개") && btns.length === 2 && [box.querySelector(".count"), ...btns].every((x) => x.getClientRects().length > 0),
      `표시 ${marks.join(",") || "없음"} · ${box ? box.querySelector(".count").textContent : "기록 상자 없음"}`);
    // [지우기]는 한 번 더 묻는다: 거절하면 그대로, 받아들이면 기록만 지우고 초점이 상자의 머리로 간다
    const asked = [];
    w.confirm = (m) => { asked.push(m); return false; };
    btns[1] && btns[1].click();
    const kept = w.book.log().length;
    w.confirm = (m) => { asked.push(m); return true; };
    btns[1] && btns[1].click();
    const bar = box.querySelector(".logbar");
    const seen = (e) => e.getClientRects().length > 0;
    row("책: 독해 기록의 [지우기]는 한 번 더 물은 뒤 기록만 지우고 마친 연습은 둔다",
      kept === 2 && asked.length === 2 && asked[0].includes("2개") && w.book.log().length === 0 && Boolean(w.book.done()["1"]) && Boolean(w.book.done()["3"])
      && !seen(bar) && w.document.activeElement && w.document.activeElement.id === "reading-log-h",
      `물음 ${asked.length}번 · 거절 뒤 ${kept}개 · 지운 뒤 ${w.book.log().length}개 · 초점 ${w.document.activeElement && w.document.activeElement.id}`);
    // 적어 둔 기록이 없는 쪽에는 할 수 없는 단추와 0 이 적힌 창을 두지 않는다. 무엇을 적는지는 알린다(PG-23)
    w = await openBook("", "index.html");
    const none = w.document.getElementById("reading-log");
    const parts = [...none.children].map((e) => [e.localName, seen(e)]);
    row("책: 적어 둔 독해 기록이 없으면 제목과 안내만 보이고 수와 단추의 줄은 없다",
      JSON.stringify(parts) === JSON.stringify([["h2", true], ["p", true], ["p", false]]) && ![...none.querySelectorAll("button, .count")].some(seen),
      parts.map(([k, on]) => `${k} ${on ? "보임" : "감춤"}`).join(" · "));
    row("책: 자체 검사가 독자의 마친 연습과 독해 기록(따로 된 열쇠)을 건드리지 않는다", JSON.stringify(read(real)) === realBefore, `전 ${realBefore} · 뒤 ${JSON.stringify(read(real))}`);
  } finally {
    clear();
    if (bookFrame) bookFrame.remove();
    bookFrame = null;
  }
}

// ───────────────────────── 읽기 설정 (PG-06d, PG-22) ─────────────────────────
//
// 한 곳에서 고른 지면이 책의 쪽, 문서 한 벌의 쪽, 작업실에서 같다. 저장된 값을 바꿔 가며 쪽을 새로 열어 바탕색과 고르는 판을 본다.
// 이 열쇠는 사람이 고른 값과 같은 것이므로 끝나면 되돌린다.

async function readingChecks() {
  const KEY = "goethe-book:reading";
  const name = "읽기 설정: 고른 지면이 책과 문서의 쪽과 작업실에서 같다";
  let kept;
  try { kept = localStorage.getItem(KEY); } catch { row(name, true, "이 브라우저는 저장소를 막아 두어 볼 수 없습니다", { skipped: true }); return; }
  const said = [];
  const grounds = [];
  let ok = true;
  try {
    for (const theme of ["dark", "light"]) {
      localStorage.setItem(KEY, JSON.stringify({ theme }));
      const seen = new Set();
      for (const src of ["ch05.html?manual=1", "cheatsheet.html", "guide-ai.html", "vocabulary.html", "language/index.html", "workshop.html?selftest=1"]) {
        const f = document.createElement("iframe");
        f.title = "읽기 설정";
        f.src = src;
        document.getElementById("frame-box").append(f);
        await new Promise((res) => f.addEventListener("load", res, { once: true }));
        const d = f.contentDocument;
        const on = await until(() => d.querySelector('details.reading input[name="reading-theme"]:checked'), 5000);
        const sets = d.querySelectorAll("details.reading fieldset").length;
        const want = src.startsWith("workshop") ? 1 : src.startsWith("ch") && !src.startsWith("cheat") ? 3 : 2;   // 쪽마다 듣는 묶음만 있다(reading.js)
        seen.add(f.contentWindow.getComputedStyle(d.body).backgroundColor);
        if (!on || on.value !== theme || sets !== want) { ok = false; said.push(`${src}: 고른 값 ${on ? on.value : "없음"}, 묶음 ${sets}`); }
        f.remove();
      }
      if (seen.size !== 1) { ok = false; said.push(`${theme}: 바탕이 갈린다 ${[...seen].join(" / ")}`); }
      grounds.push([...seen][0]);
    }
  } finally {
    if (kept === null) localStorage.removeItem(KEY); else localStorage.setItem(KEY, kept);
  }
  row(name, ok && grounds[0] !== grounds[1], said.join("\n") || `어두운 지면 ${grounds[0]} · 밝은 지면 ${grounds[1]} · 쪽 여섯`);
}

// ───────────────────────── 책: 5장의 살아 있는 도판 (3단계, PG-05c) ─────────────────────────
//
// 5장(ch05.html?selftest=1)을 iframe 으로 열고 static/book.js 가 내놓는 window.book 으로 자리를 누른다. 견주는 기준은
// 빌드가 워커와 같은 함수(press/slots.py 의 plate_job)를 네이티브에서 돌려 selftest.json 의 plates 에 실은 견본이다
// (설계 8.4절 selftest 의 (가) 도판의 시작 상태, (나) 자리 적용부터 워커 경로로 다시 돌린 견본). 3단계의 완료 조건 3, 5,
// 6 가운데 첫 그리기, 7 을 여기서 본다. 조건 4(폭별로 스크롤 없이 보이는 판정)는 tools/selftest_browser.py 가 본다.

let bookFrame = null;
async function openBook(query, page) {
  if (bookFrame) bookFrame.remove();
  const f = document.createElement("iframe");
  bookFrame = f;
  f.title = page || "5장";
  f.src = (page || "ch05.html") + "?selftest=1" + (query ? "&" + query : "");
  document.getElementById("frame-box").append(f);
  f.getBoundingClientRect();   // 배치를 먼저 시킨다. 바쁜 기기에서는 쪽의 스크립트가 배치보다 먼저 돌아 창을 좁다고 알고 엔진을 미리 받지 않는다
  await new Promise((res) => f.addEventListener("load", res, { once: true }));
  return f.contentWindow;
}

// 요소 e 를 창 w 의 아래 끝에 놓는다. scrollIntoView 는 붙은 줄만큼 비켜 서므로(scroll-margin) 쓰지 않는다
function toEdge(w, e) { w.scrollBy({ top: e.getBoundingClientRect().bottom - w.innerHeight + 4, behavior: "instant" }); }
// 요소 e 를 창 w 의 위에서 200px 에 놓는다. 아래에 여러 줄의 힌트가 올 자리가 있다
function toTop(w, e) { w.scrollBy({ top: e.getBoundingClientRect().top - 200, behavior: "instant" }); }
// 도판의 판정 줄이 요소 e 를 덮지 않는가
function uncovered(w, fig, e) {
  const a = e.getBoundingClientRect(), b = fig.querySelector("p.verdict").getBoundingClientRect();
  return { ok: inView(w, e) && (a.bottom <= b.top || a.top >= b.bottom),
    note: `누른 것 y ${Math.round(a.top)}–${Math.round(a.bottom)} · 판정 줄 y ${Math.round(b.top)}–${Math.round(b.bottom)} (창 ${w.innerHeight})` };
}

// 도판의 알림이 요소 e 를 덮지 않는가. 알림은 도판이 보이는 동안 창의 아래에 붙는다
function unnoted(w, fig, e) {
  const n = fig.querySelector(":scope > .engnote"), a = e.getBoundingClientRect(), b = n.getBoundingClientRect();
  return { ok: !n.hidden && w.getComputedStyle(n).position === "sticky" && inView(w, e) && a.bottom <= b.top,
    note: `누른 것 y ${Math.round(a.top)}–${Math.round(a.bottom)} · 알림 y ${Math.round(b.top)}–${Math.round(b.bottom)} (창 ${w.innerWidth}×${w.innerHeight})` };
}

const wait = (ms) => new Promise((r) => setTimeout(r, ms));
async function until(fn, ms) {
  const t = performance.now();
  while (performance.now() - t < ms) { const v = fn(); if (v) return v; await wait(50); }
  return null;
}

async function bookChecks(fidelity) {
  const group = (fidelity.plates || []).find((g) => g.plate === "5-1");
  if (!group) { row("책: 도판 5-1 의 견본", false, "selftest.json 에 도판 5-1 의 견본이 없습니다"); return; }
  cover("fig-5-1");
  const sample = Object.fromEntries(group.samples.map((s) => [s.id, s]));
  const printed = sample.printed.expected;
  const html = (s) => { const t = document.createElement("template"); t.innerHTML = s; return t.content.firstElementChild; };

  // (1) 저절로 받는 쪽: 첫 그리기가 엔진(Pyodide)의 요청보다 먼저다. 엔진은 워커를 만든 뒤에야 Pyodide 를 요청하므로
  //     워커를 만든 때(book-engine-start 표지)를 그 아래 끝으로 쓴다(3단계 조건 6의 앞부분).
  let w = await openBook("");
  let api = w.book;
  w.document.getElementById("fig-5-1").scrollIntoView();   // 첫 살아 있는 도판이 화면에 들어올 때 받기 시작한다(설계 4절)
  const mark = await until(() => w.performance.getEntriesByName("book-engine-start")[0], 15000);
  const paint = w.performance.getEntriesByName("first-contentful-paint")[0] || w.performance.getEntriesByName("first-paint")[0];
  // startTime 은 화면에 나간 시각이라 기기가 바쁘면 늦고, 4ms 눈금으로 올려 적힌다. 그리기를 끝낸 시각(paintTime)을 주는 브라우저에서는 그것을 본다
  const drawn = paint && (paint.paintTime || paint.startTime);
  if (!mark) row("책: 첫 그리기가 엔진의 요청보다 먼저다", false, "15초 안에 엔진을 받기 시작하지 않았습니다");
  else if (!paint) row("책: 첫 그리기가 엔진의 요청보다 먼저다", true, "이 브라우저는 iframe 의 첫 그리기 시각을 주지 않습니다(tools/selftest_browser.py 가 맨 위 쪽에서 봅니다)", { skipped: true });
  else row("책: 첫 그리기가 엔진의 요청보다 먼저다", drawn < mark.startTime, `${paint.name} ${Math.round(drawn)}ms · 엔진을 받기 시작 ${Math.round(mark.startTime)}ms`);
  const t0 = performance.now();
  let info = null;
  try { info = await api.ready(); } catch (e) { info = null; }
  row("책: 엔진이 뜬다", Boolean(info), info ? `Pyodide ${info.pyodideVersion}, Python ${info.pythonVersion}, 기다림 ${Math.round(performance.now() - t0)}ms` : "엔진이 뜨지 않았습니다");
  if (!info) return;

  // (2) 견본마다: 워커의 교정지 글, 도판의 HTML 조각 넷, 지운 행, 채점이 빌드가 네이티브에서 찍은 것과 같다(조건 7).
  for (const s of group.samples) {
    const r = await api.job("5-1", s.slots, s.expect);
    const res = r.result;
    const e = s.expected;
    const diffs = [];
    if (!res) diffs.push(JSON.stringify(r).slice(0, 160));
    else {
      if (res.runs[0].stdout !== e.stdout) diffs.push("교정지의 글: " + firstDiff(res.runs[0].stdout, e.stdout));
      if (res.runs[0].exit !== e.exit) diffs.push(`종료 ${res.runs[0].exit} (기대 ${e.exit})`);
      for (const k of ["table", "verdict", "outside", "proof"]) if (res.html[k] !== e.html[k]) diffs.push(`${k}: ` + firstDiff(String(res.html[k]), String(e.html[k])));
      if (JSON.stringify(res.struck) !== JSON.stringify(e.struck)) diffs.push(`지운 행 ${res.struck} (기대 ${e.struck})`);
      if (res.grade !== true) diffs.push(`채점 ${res.grade}`);
    }
    row(`책: 견본 ${s.title} — 교정지, 도판, 채점이 빌드와 같다`, diffs.length === 0,
      diffs.join("\n") || `종료 ${e.exit}, 교정지 ${e.stdout.length}자, 워커 ${Math.round(res.ms)}ms`);
  }

  // (3) 데워진 뒤: 11행을 지우면 1초 안에 교정된다(조건 3의 시간). 다시 누르면 워커에 묻지 않고 인쇄 상태로 돌아간다.
  {
    const fig = w.document.getElementById("fig-5-1");
    const parts = () => ({ table: fig.querySelector("table.lc").outerHTML, proof: fig.querySelector("pre.out").outerHTML, verdict: fig.querySelector("p.verdict").outerHTML,
      outside: fig.querySelector("p.away") ? fig.querySelector("p.away").outerHTML : "" });
    const before = parts();
    const t = performance.now();
    await api.press("5-1", "row11");
    const took = performance.now() - t;
    const proofed = api.state("5-1").state === "proofed" && fig.querySelector("pre.out").textContent === sample.row11.expected.stdout;
    row("책: 데워진 뒤 11행을 지우면 1초 안에 교정된다", proofed && took <= 1000,
      `누른 때부터 교정까지 ${Math.round(took)}ms (워커 ${Math.round((api.state("5-1").last || {}).workerMs || 0)}ms) · 교정지 ${proofed ? "같음" : "다름"}`, { advisory: proofed });
    if (!proofed) row("책: 데워진 뒤 11행을 지운 교정지", false, firstDiff(fig.querySelector("pre.out").textContent, sample.row11.expected.stdout));
    await api.press("5-1", "row11");
    const back = parts();
    row("책: 자리를 모두 되살리면 인쇄 상태로 돌아간다", JSON.stringify(back) === JSON.stringify(before) && !fig.classList.contains("touched")
      && api.state("5-1").state === "print",
      `표 ${back.table === before.table ? "같음" : "다름"} · 교정지 ${back.proof === before.proof ? "같음" : "다름"} · 판정 줄 ${back.verdict === before.verdict ? "같음" : "다름"} · 이 도판 밖 ${back.outside === before.outside ? "같음" : "다름"}`);

    // 두 행을 차례로 지운다: 쪽의 길(삭제선 친 행을 제 묶음에 다시 놓기, 빈 행 둘)을 브라우저에서 지난다.
    // 키보드로 누른 단추는 표를 갈아 끼운 뒤에도 초점을 잃지 않는다(설계 3.8절).
    const btn = (sid) => fig.querySelector(`button.slot[data-slot="${sid}"]`);
    btn("row7").focus();
    btn("row7").click();
    await api.settled("5-1");
    const kept = w.document.activeElement === btn("row7");
    await api.press("5-1", "row11");
    const both = sample["row11-row7"].expected.stdout;
    const s7 = fig.querySelector('tbody[data-in="AwaitingPayment"] tr.struck[data-row="7"]');
    const s11 = fig.querySelector('tbody[data-in="Cancelled"] tr.struck[data-row="11"]');
    const e7 = fig.querySelector('tbody[data-in="AwaitingPayment"] tr.empty[data-cell="AwaitingPayment Submit"]');
    const e11 = fig.querySelector('tbody[data-in="Cancelled"] tr.empty[data-cell="Cancelled PaymentApproved"]');
    // 삭제선 친 행은 인쇄 상태의 자리에 놓인다: 7행은 6행 바로 뒤(6행 아래의 결과가 있으면 그 뒤), 11행은 12행 바로 앞.
    // 점선 빈 행은 그 묶음의 끝(7행보다 뒤)이다.
    let p6 = fig.querySelector("tr#fig-5-1-r6");
    while (p6 && p6.nextElementSibling && p6.nextElementSibling.classList.contains("res")) p6 = p6.nextElementSibling;
    const atGroupEnd = (e) => [...e.parentElement.children].slice([...e.parentElement.children].indexOf(e) + 1).every((t) => t.classList.contains("res"));
    const order7 = Boolean(s7 && e7 && p6 && p6.nextElementSibling === s7 && (s7.compareDocumentPosition(e7) & Node.DOCUMENT_POSITION_FOLLOWING) && atGroupEnd(e7)
      && s11 && e11 && s11.nextElementSibling === fig.querySelector("tr#fig-5-1-r12") && atGroupEnd(e11));
    row("책: 7행과 11행을 지우면 삭제선 친 행이 제 묶음에, 점선 빈 행이 그 묶음 끝에 놓인다",
      fig.querySelector("pre.out").textContent === both && Boolean(s7 && s11 && e7 && e11 && order7),
      firstDiff(fig.querySelector("pre.out").textContent, both) || `7행 ${Boolean(s7)} · 11행 ${Boolean(s11)} · 빈 행 ${Boolean(e7)}/${Boolean(e11)} · 제자리(7행은 6행 뒤, 11행은 12행 앞, 빈 행은 그 뒤) ${order7}`);
    row("책: 키보드로 누른 자리 단추는 표를 갈아 끼운 뒤에도 초점을 지킨다", kept,
      `초점 ${w.document.activeElement && (w.document.activeElement.dataset.slot || w.document.activeElement.tagName)}`);
    await api.press("5-1", "row7");
    await api.press("5-1", "row11");
    row("책: 두 자리를 되살리면 인쇄 상태로 돌아간다", fig.querySelector("table.lc").outerHTML === before.table && fig.querySelector("pre.out").outerHTML === before.proof,
      `도판 ${api.state("5-1").state}`);
    // 고치지 않은 도판의 단추를 창의 아래 끝에서 누르면, 그때부터 창 아래에 붙는 판정 줄이 그 단추를 덮지 않게 쪽을 조금 굴린다. 넓은 창의 행
    // 번호는 판정 줄의 가장자리와 조금 겹칠 뿐이므로 굴리지 않는다: 같은 자리를 다시 누르면 행이 되살아난다(PG-22)
    const size = async (width) => { bookFrame.style.width = width ? width + "px" : ""; await until(() => !width || w.innerWidth === width, 2000); };
    const pressLow = async () => { toEdge(w, btn("row7")); const y = w.scrollY; await api.press("5-1", "row7"); return Math.round(w.scrollY - y); };
    await size(1000);
    const b0 = (toEdge(w, btn("row7")), btn("row7").getBoundingClientRect());
    const still = await pressLow();
    const same = w.document.elementFromPoint((b0.left + b0.right) / 2, (b0.top + b0.bottom) / 2);
    const again = Boolean(same) && same.closest("button.slot") === btn("row7");
    await api.press("5-1", "row7");
    await size(390);
    const pushed = await pressLow();
    const clear = uncovered(w, fig, btn("row7"));
    row("책: 창 아래에 붙은 판정 줄이 방금 누른 단추를 덮지 않고, 비켜 선 행 번호에서는 창을 밀지 않아 같은 자리를 다시 누를 수 있다",
      clear.ok && pushed > 0 && still === 0 && again, `창 390px: ${clear.note}, 창 ${pushed}px · 창 1000px: 창 ${still}px, 그 자리의 단추 ${again}`);
    await size(0);
    // [달라진 줄만]이 감춘 줄로 가는 고리(방주의 "참고" 따위)를 누르면 전문을 편다(PG-22)
    const views = [...fig.querySelectorAll(".proof .view button")];
    views[0].click();
    const target = (a) => w.document.getElementById(decodeURIComponent(a.getAttribute("href").slice(1)));
    const link = [...fig.querySelectorAll("a[href^='#']")].find((a) => a.getClientRects().length && target(a) && target(a).closest(".proof") && !target(a).getClientRects().length);
    if (link) link.click();
    row("책: [달라진 줄만]이 감춘 줄로 가는 고리를 누르면 전문을 편다", Boolean(link) && target(link).getClientRects().length > 0 && !fig.querySelector(".proof.only-changed"),
      link ? `${link.textContent} → ${target(link).textContent.slice(0, 60)}` : `감춘 줄로 가는 고리가 없음 (전환 ${views.map((b) => b.textContent).join(" | ")})`);
  }

  // (4) 첫 누름에서 받는 쪽: 인쇄 상태, 받는 중의 띠(조건 5의 앞부분), 11행을 지운 교정(조건 3).
  w = await openBook("manual=1");
  api = w.book;
  {
    const fig = w.document.getElementById("fig-5-1");
    const proof = () => fig.querySelector("pre.out");
    row("책: 도판 5-1 의 인쇄 상태가 빌드의 글과 같다", proof().textContent === printed.stdout && fig.dataset.state === "print" && !fig.querySelector(".band")
      && api.engineState() === "idle", firstDiff(proof().textContent, printed.stdout) || `교정지 ${printed.stdout.length}자 · 엔진 ${api.engineState()}`);
    fig.querySelector('button.slot[data-slot="row11"]').scrollIntoView({ block: "center" });
    const p = api.press("5-1", "row11");
    const word = fig.querySelector(".engnote");
    row("책: 받는 중의 알림이 판정 줄 바로 앞에 있고, 누른 자리에서 스크롤 없이 보인다", word.nextElementSibling === fig.querySelector("p.verdict") && inView(w, word) && !inView(w, w.document.querySelector(".runhead .loadnote")),
      `알림 y ${Math.round(word.getBoundingClientRect().top)}–${Math.round(word.getBoundingClientRect().bottom)} (창 ${w.innerHeight}) · 판정 줄 바로 앞 ${word.nextElementSibling === fig.querySelector("p.verdict")}`);
    const band = fig.querySelector(".proof .band");
    const r11 = fig.querySelector("tr#fig-5-1-r11");
    const loading = api.engineState() === "loading" && fig.dataset.state === "loading";
    row("책: 받는 중에는 교정지에 \"고치기 전의 결과\" 띠가 있다", loading && Boolean(band) && band.textContent.includes("고치기 전의 결과")
      && proof().getAttribute("aria-busy") === "true" && r11.classList.contains("struck")
      && fig.querySelector(".engnote span").textContent === "검사기를 받는 중입니다 (약 6MB, 처음 한 번)",
      `엔진 ${api.engineState()} · 도판 ${fig.dataset.state} · 띠 ${band ? band.textContent : "없음"} · aria-busy ${proof().getAttribute("aria-busy")} · 삭제선 ${r11.classList.contains("struck")}`);
    await p;
    const want = sample.row11.expected.stdout;
    const empty = fig.querySelector('tbody[data-in="Cancelled"] tr.empty[data-cell="Cancelled PaymentApproved"]');
    const struck = fig.querySelector('tbody[data-in="Cancelled"] tr.struck[data-row="11"]');
    row("책: 11행을 지우면 교정지가 demo_output.txt:48-83 과 같고 점선 빈 행이 Cancelled 묶음에 놓인다",
      proof().textContent === want && Boolean(empty) && Boolean(struck) && !fig.querySelector(".band") && !proof().hasAttribute("aria-busy")
      && fig.querySelector("p.verdict").textContent === html(sample.row11.expected.html.verdict).textContent,
      firstDiff(proof().textContent, want) || `점선 빈 행 ${Boolean(empty)} · 삭제선 친 11행 ${Boolean(struck)} · ${fig.querySelector("p.verdict").textContent}`);
  }

  // (5) 엔진을 막은 상태: 받기가 실패하면 삭제선이 되돌려지고 받지 못했다고 알린다(조건 5의 뒷부분). 자리는 닫지 않고, 다시 누르면 다시
  //     받는다(PG-23).
  w = await openBook("manual=1&block=1");
  api = w.book;
  {
    const fig = w.document.getElementById("fig-5-1");
    fig.querySelector('button.slot[data-slot="row11"]').focus();
    const r = await api.press("5-1", "row11");
    const r11 = fig.querySelector("tr#fig-5-1-r11");
    const btn = r11 && r11.querySelector("button.slot");
    const note = fig.querySelector(".engnote span").textContent;
    row("책: 엔진을 막은 상태에서는 삭제선이 되돌려진다", Boolean(r.failed) && Boolean(r11) && !r11.classList.contains("struck") && btn.getAttribute("aria-pressed") === "false"
      && fig.querySelector("pre.out").textContent === printed.stdout && !fig.querySelector(".band") && note === "검사기를 받지 못했습니다. 인쇄된 결과로 되돌렸습니다. 인터넷 연결을 확인하고 다시 누르십시오.",
      `받기 ${r.failed ? "실패" : JSON.stringify(r).slice(0, 80)} · 삭제선 ${r11 && r11.classList.contains("struck")} · 알림 "${note}"`);
    row("책: 검사기를 받지 못해도 자리를 닫지 않고, 초점은 누르던 단추에 있고 알림이 보인다", !btn.disabled && w.document.activeElement === btn && inView(w, fig.querySelector(".engnote"))
      && !fig.querySelector(".slotnote").hidden && w.getComputedStyle(btn).textDecorationLine === "underline",
      `단추 ${btn.disabled ? "꺼짐" : "켜짐"} · 초점 ${w.document.activeElement.className || w.document.activeElement.tagName}`);
    btn.click();
    const again = api.engineState();
    const r2 = await api.settled("5-1");
    row("책: 받지 못한 뒤 다시 누르면 다시 받는다", again === "loading" && Boolean(r2 && r2.failed) && fig.querySelector(".engnote span").textContent === note,
      `다시 누른 뒤의 엔진 ${again} · 그 받기 ${r2 && r2.failed ? "실패(막은 상태)" : JSON.stringify(r2).slice(0, 80)}`);
  }
  bookFrame.remove();
  bookFrame = null;
}

// ───────────────────────── 책: 자리의 견본 (5단계, PG-07a) ─────────────────────────
//
// 자리 네 종류(행 지우기, 낱말 바꾸기, 수 바꾸기, 서식으로 한 행 짓기)와 원문 입력을 한 도판에 모은 견본이다. 책에 싣지
// 않으므로 빌드가 짓고 증명해 selftest.json 의 specimens 에 실은 것을 5장의 쪽에 넣고 book.adopt 로 살린다. 견주는 기준은
// 빌드가 워커와 같은 함수를 네이티브에서 돌린 견본이다. 화면의 조작(고르기, 단추, 원문 칸)을 실제로 써서 교정지가 견본과
// 같은지 보고, 원문 칸은 합성한 키 사건으로 조합 중의 Enter(isComposing, keyCode 229)가 찍히지 않는지 본다(5단계 조건 2와
// 6의 바탕). 키보드만으로 쓰는 것과 실제 키 입력은 tools/selftest_browser.py 가 본다.

function key(target, opts, keyCode) {
  const ev = new KeyboardEvent("keydown", { key: "Enter", code: "Enter", bubbles: true, cancelable: true, ...opts });
  if (keyCode !== undefined) Object.defineProperty(ev, "keyCode", { get: () => keyCode });
  target.dispatchEvent(ev);
  return ev;
}

async function specimenChecks(fidelity) {
  const spec = (fidelity.specimens || []).find((s) => s.plate.id === "s-1");
  if (!spec) { row("책: 자리의 견본", false, "selftest.json 에 자리의 견본이 없습니다"); return; }
  const sample = Object.fromEntries(spec.samples.map((s) => [s.id, s]));
  let w = await openBook("");
  let api = w.book;
  const adopt = () => {
    w.document.getElementById(spec.after).insertAdjacentHTML("afterend", spec.html);
    return api.adopt("fig-s-1", spec.plate);
  };
  adopt();
  const fig = w.document.getElementById("fig-s-1");
  const kinds = [...fig.querySelectorAll(".slots .sl")].map((e) => e.dataset.kind);
  row("책: 자리의 견본에 네 종류와 원문 입력의 조작이 붙는다",
    fig.querySelectorAll("table.lc button.slot").length === 2 && JSON.stringify(kinds) === JSON.stringify(["word", "number", "compose", "text", "text"])
    && fig.querySelector('select[data-slot="word-bound"]') && fig.querySelectorAll('.step[data-slot="number-stock"]').length === 2
    && fig.querySelectorAll('select[data-slot="compose-row11"]').length === 3 && fig.querySelectorAll("textarea").length === 3
    && [...fig.querySelectorAll("textarea")].every((t) => t.spellcheck === false && t.nextElementSibling && t.nextElementSibling.textContent === "찍기"),
    `행 단추 ${fig.querySelectorAll("table.lc button.slot").length} · 자리 줄 ${kinds.join(", ")} · 원문 칸 ${fig.querySelectorAll("textarea").length}`);
  let info = null;
  try { info = await api.ready(); } catch (e) { info = null; }
  if (!info) { row("책: 자리의 견본의 엔진이 뜬다", false, "엔진이 뜨지 않았습니다"); return; }

  // (1) 견본마다 워커의 교정지 글, 도판의 HTML 조각 다섯, 지운 행, 채점이 빌드가 네이티브에서 찍은 것과 같다.
  for (const s of spec.samples) {
    const r = await api.job("s-1", s.slots, s.expect);
    const res = r.result;
    const e = s.expected;
    const diffs = [];
    if (!res) diffs.push(JSON.stringify(r).slice(0, 160));
    else {
      if (res.runs[0].stdout !== e.stdout) diffs.push("교정지의 글: " + firstDiff(res.runs[0].stdout, e.stdout));
      if (res.runs[0].exit !== e.exit) diffs.push(`종료 ${res.runs[0].exit} (기대 ${e.exit})`);
      for (const k of ["table", "verdict", "outside", "perror", "proof"]) if (res.html[k] !== e.html[k]) diffs.push(`${k}: ` + firstDiff(String(res.html[k]), String(e.html[k])));
      if (JSON.stringify(res.struck) !== JSON.stringify(e.struck)) diffs.push(`지운 행 ${res.struck} (기대 ${e.struck})`);
      if (res.grade !== true) diffs.push(`채점 ${res.grade}`);
    }
    row(`책: 자리의 견본 ${s.title} — 교정지, 도판, 채점이 빌드와 같다`, diffs.length === 0,
      diffs.join("\n") || `종료 ${e.exit}, 교정지 ${e.stdout.length}자, 워커 ${Math.round(res.ms)}ms`);
  }

  const proof = () => fig.querySelector("pre.out").textContent;
  const st = () => api.state("s-1");
  const printed = sample.printed.expected.stdout;
  const before = fig.querySelector("table.lc").outerHTML;
  const same = (want) => proof() === want.expected.stdout && st().state === "proofed";
  const back = () => st().state === "print" && proof() === printed && fig.querySelector("table.lc").outerHTML === before && !fig.classList.contains("touched");

  // (2) 낱말 바꾸기: <select> 에서 more than 을 고르면 교정되고, at least 로 돌리면 인쇄 상태다.
  {
    const sel = fig.querySelector('select[data-slot="word-bound"]');
    sel.value = "more than";
    sel.dispatchEvent(new Event("change", { bubbles: true }));
    await api.settled("s-1");
    const ok1 = same(sample.word);
    const got = proof();
    sel.value = "at least";
    sel.dispatchEvent(new Event("change", { bubbles: true }));
    await api.settled("s-1");
    row("책: 낱말 자리에서 at least 를 more than 으로 고르면 교정되고, 되돌리면 인쇄 상태다", ok1 && back(),
      firstDiff(got, sample.word.expected.stdout) || `되돌림 ${back()}`);
  }

  // (3) 수 바꾸기: [+] 로 2, [-] 두 번으로 0(그때 [-] 가 꺼졌다고 알리고 더 줄지 않으며, 초점은 그 단추에 남는다. PG-22), [+] 로
  //     1(원문)이면 인쇄 상태다.
  {
    const [minus, plus] = fig.querySelectorAll('.step[data-slot="number-stock"]');
    const out = fig.querySelector('.sl[data-slot="number-stock"] output');
    plus.click();
    await api.settled("s-1");
    const two = same(sample["number-2"]) && out.textContent === "2";
    minus.click(); await api.settled("s-1");
    minus.focus();
    minus.click(); await api.settled("s-1");
    minus.click(); await api.settled("s-1");
    const zero = same(sample["number-0"]) && out.textContent === "0" && minus.getAttribute("aria-disabled") === "true" && !plus.hasAttribute("aria-disabled")
      && w.document.activeElement === minus;
    out.click(); await api.settled("s-1");   // 수와 그 이름도 누르는 자리다: 하나 늘린다(PG-22)
    row("책: 수 자리의 [+] [-] 로 재고를 2, 0 으로 바꾸면 교정되고, 수를 눌러 1 로 돌리면 인쇄 상태다", two && zero && back() && out.textContent === "1",
      `2: ${two} · 0: ${zero} · 되돌림 ${back()} (${out.textContent})`);
    // 수의 이름을 옮겨 적으려고 끌어 고른 것은 누른 것이 아니다. 빠르게 이어 누른 것은 누른 것이라 브라우저가 낱말을 고르지 못하게 한다(PG-22)
    w.getSelection().selectAllChildren(out);
    out.click();
    const dragged = out.textContent, kept = dragged === "1" && back();
    w.getSelection().removeAllRanges();
    if (!kept) { minus.click(); await api.settled("s-1"); }
    const held = [1, 2].map((detail) => { const ev = new w.MouseEvent("mousedown", { bubbles: true, cancelable: true, detail }); out.dispatchEvent(ev); return ev.defaultPrevented; });
    row("책: 수를 끌어 고르면 늘지 않고, 빠르게 이어 누른 것은 낱말을 고르지 않는다", kept && !held[0] && held[1],
      `끌어 고른 뒤 ${dragged} · 첫 누름을 막음 ${held[0]} · 이어 누름을 막음 ${held[1]}`);
  }

  // (4) 한 행 짓기: 칸을 다 고르면 11행이 하나 더 지어지고, 11행을 지우면 지은 행이 그 자리에 선다. 원문 한 줄로 지으면
  //     해석 오류이고 표는 흐리게 남고 해석 오류의 자리가 교정지 앞에 선다.
  {
    const sels = Object.fromEntries([...fig.querySelectorAll('select[data-slot="compose-row11"]')].map((s) => [s.dataset.field, s]));
    const pick = async (vals) => {
      for (const [k, v] of Object.entries(vals)) { sels[k].value = v; sels[k].dispatchEvent(new Event("change", { bubbles: true })); }
      await api.settled("s-1");
    };
    await pick({ when: "any", next: "Cancelled" });
    const partial = st().state === "print";
    await pick({ emits: "RefundRequested()" });
    const twice = same(sample["compose-twice"]);
    await api.press("s-1", "row11");
    const built = same(sample.compose) && fig.querySelector('tr.struck[data-row="11"]') && fig.querySelector('tr[data-row="11"]:not(.struck)');
    const raw = fig.querySelector('textarea[data-slot="compose-row11"]');
    raw.value = "  | 11 | Cancelled | PaymentApproved | ignore |";
    key(raw, {});
    await api.settled("s-1");
    const unread = same(sample["compose-raw"]) && fig.classList.contains("unread") && fig.querySelector(":scope > .perror")
      && fig.querySelector(":scope > .perror").nextElementSibling === fig.querySelector(".proof") && Object.values(sels).every((s) => s.value === "");
    raw.value = "";
    key(raw, {});
    await api.settled("s-1");
    await api.press("s-1", "row11");
    row("책: 한 행 짓기 자리에서 칸을 다 고르면 행이 지어지고, 원문 한 줄의 해석 오류는 표를 흐리게 남긴다",
      partial && twice && Boolean(built) && Boolean(unread) && back() && !fig.querySelector(":scope > .perror"),
      `칸을 덜 고르면 인쇄 ${partial} · 둘째 11행 ${twice} · 지어 바꿈 ${Boolean(built)} · 해석 오류 ${Boolean(unread)} · 되돌림 ${back()}`);
  }

  // (5) 원문 입력, 한 줄: 조합 중의 Enter(isComposing 참, keyCode 229)는 찍지 않고 칸의 글도 건드리지 않는다. 조합이 끝난 뒤의
  //     Enter 가 찍는다. 원문 그대로 다시 찍으면 인쇄 상태다.
  {
    const ta = fig.querySelector('textarea[data-slot="text-world"]');
    const orig = ta.value;
    const half = sample["text-world"].slots["text-world"].text;
    ta.focus();
    ta.dispatchEvent(new CompositionEvent("compositionstart", { bubbles: true, data: "" }));
    ta.value = half;
    const seq0 = st().seq;
    const e1 = key(ta, { isComposing: true });
    const e2 = key(ta, {}, 229);
    const held = st().seq === seq0 && st().state === "print" && !e1.defaultPrevented && !e2.defaultPrevented && ta.value === half;
    ta.dispatchEvent(new CompositionEvent("compositionend", { bubbles: true, data: "" }));
    const e3 = key(ta, {});
    await api.settled("s-1");
    const fired = e3.defaultPrevented && same(sample["text-world"]) && fig.classList.contains("unread") && ta.value === half;
    ta.value = orig;
    key(ta, {});
    await api.settled("s-1");
    row("책: 한 줄 원문 칸에서 조합 중의 Enter 는 찍지 않고, 조합이 끝난 뒤의 Enter 가 찍는다", held && fired && back(),
      `조합 중 ${held} (isComposing, keyCode 229) · 찍음 ${fired} · 되돌림 ${back()}`);
  }

  // (6) 원문 입력, 여러 줄: Enter 는 줄바꿈이고(찍지 않는다), Ctrl+Enter 와 [찍기] 가 찍는다.
  {
    const ta = fig.querySelector('textarea[data-slot="text-e2"]');
    const orig = ta.value;
    ta.value = sample["text-e2"].slots["text-e2"].text;
    const seq0 = st().seq;
    const e1 = key(ta, {});
    const nl = !e1.defaultPrevented && st().seq === seq0;
    const e2 = key(ta, { ctrlKey: true });
    await api.settled("s-1");
    const fired = e2.defaultPrevented && same(sample["text-e2"]);
    ta.value = orig;
    ta.nextElementSibling.click();
    await api.settled("s-1");
    row("책: 여러 줄 원문 칸에서 Enter 는 줄바꿈이고 Ctrl+Enter 와 [찍기] 가 찍는다", nl && fired && back(),
      `Enter ${nl} · Ctrl+Enter ${fired} · [찍기]로 되돌림 ${back()}`);
  }

  // (7) 검사기를 받지 못한 때(PG-23): 고른 낱말은 원문으로 돌아가지만 원문 칸에 쓴 글은 남고 자리는 열려 있다. 받을 수 있게 되어 다시 찍으면
  //     그 글의 결과가 나온다. 받지 못한 까닭은 검사기의 목록(manifest.json)을 막은 것이다: 책과 같은 길로 실패하고, 막은 것을 풀면 받는다.
  w = await openBook("manual=1");
  api = w.book;
  adopt();
  {
    const f = w.document.getElementById("fig-s-1");
    const sel = f.querySelector('select[data-slot="word-bound"]');
    const ta = f.querySelector('textarea[data-slot="text-e2"]');
    const real = w.fetch;
    w.fetch = () => Promise.reject(new TypeError("Failed to fetch"));
    const draft = ta.value = sample["text-e2"].slots["text-e2"].text;
    sel.value = "more than";
    sel.dispatchEvent(new Event("change", { bubbles: true }));
    const r = await api.settled("s-1");
    const note = f.querySelector(".engnote span").textContent;
    row("책: 검사기를 받지 못하면 고른 낱말은 원문으로 돌아가고, 원문 칸에 쓴 글은 남고, 자리는 닫히지 않는다",
      Boolean(r && r.failed) && sel.value === "at least" && !sel.disabled && !ta.disabled && ta.value === draft && f.querySelector("pre.out").textContent === sample.printed.expected.stdout
      && note === "검사기를 받지 못했습니다. 인쇄된 결과로 되돌렸습니다. 쓰신 원문은 칸에 그대로 두었습니다. 인터넷 연결을 확인하고 다시 누르십시오." && note === api.failedNote("engine", true),
      `받기 ${r && r.failed ? "실패" : JSON.stringify(r).slice(0, 80)} · 낱말 ${sel.value} · 쓴 글 ${ta.value === draft ? "남음" : "바뀜"} · 닫힘 ${sel.disabled}/${ta.disabled} · 알림 "${note}"`);
    w.fetch = real;
    ta.nextElementSibling.click();
    const r2 = await api.settled("s-1");
    row("책: 받지 못한 뒤 남은 글을 그대로 다시 찍으면 다시 받아 그 글의 결과가 나온다", Boolean(r2 && r2.result) && ta.value === draft
      && f.querySelector("pre.out").textContent === sample["text-e2"].expected.stdout && f.querySelector(".engnote").hidden,
      firstDiff(f.querySelector("pre.out").textContent, sample["text-e2"].expected.stdout) || `엔진 ${api.engineState()} · 도판 ${api.state("s-1").state}`);
  }
  bookFrame.remove();
  bookFrame = null;
}

// ───────────────────────── 책: 연습의 증명 (5단계, PG-07b) ─────────────────────────
//
// 설계 8.4절 selftest 의 (나): 빌드가 proofs.json 에 실은 연습의 견본(시작 상태, 모범 답안, 틀린 답의 견본)을 브라우저의 워커
// 경로로 다시 돌려 견준다. 자리가 있는 연습(4장의 도판 4-1, 11장의 연습 2, 3, 4, 6)은 견본마다 명령별 종료 코드, 마지막 명령의
// 교정지 글, 도판의 HTML 조각, 워커의 채점(보일 힌트가 그 견본의 것이라는 조건 하나와 lesson 의 판정)이 빌드와 같은지 본다.
// 문항만 있는 연습(연습 1, 5)은 검사기를 돌리지 않으므로 쪽의 [답 내기]로 고른 답의 판정이 빌드의 판정과 같은지 본다.
// 끝으로 연습 2 를 누르기만으로 끝내 본다(7행의 번호를 누르면 합격의 문단이 보인다. 5단계 조건 2의 연습 2).

async function lessonChecks(fidelity, proofsData) {
  const byPlate = Object.fromEntries((fidelity.plates || []).map((g) => [g.plate, g]));
  const lessonPlates = (fidelity.plates || []).filter((g) => g.plate !== "5-1" && !g.column);   // 감사 열은 columnChecks 가 본다
  const pages = [...new Set(lessonPlates.map((g) => g.chapter))];
  for (const page of pages) {
    const w = await openBook("", page);
    const api = w.book;
    let info = null;
    try { info = await api.ready(); } catch (e) { info = null; }
    if (!info) { row(`책: ${page} 의 엔진이 뜬다`, false, "엔진이 뜨지 않았습니다"); continue; }
    for (const g of lessonPlates.filter((x) => x.chapter === page)) {
      const gfig = w.document.getElementById("fig-" + g.plate);
      if (gfig) cover(gfig.id);
      if (gfig && gfig.dataset.states === "1") {
        // 워커가 다 돌리지 못하는 연습(연습 6): 빌드가 찍어 둔 조합의 결과를 쪽이 제자리에 놓는지 본다
        for (const s of g.samples) {
          await api.choose(g.plate, s.slots);
          const shown = gfig.querySelector("pre.out").textContent;
          const want = s.expected.lesson ? (s.expected.lesson.pass ? "pass" : s.expected.lesson.hint) : null;
          const isPrint = !Object.keys(s.slots).length;
          row(`책: 도판 ${g.plate} 의 견본 ${s.title} — 빌드가 찍은 조합의 결과를 놓는다(워커에 묻지 않음)`,
            shown === s.expected.stdout && api.hint(g.plate) === want,
            firstDiff(shown, s.expected.stdout) || `보인 문단 ${api.hint(g.plate)} (기대 ${want}) · 도판 ${api.state(g.plate).state}${isPrint ? " (인쇄 상태)" : ""}`);
        }
        continue;
      }
      for (const s of g.samples) {
        const r = await api.job(g.plate, s.slots, s.expect, s.quiz);
        const res = r.result;
        const e = s.expected;
        const diffs = [];
        if (!res) diffs.push(JSON.stringify(r).slice(0, 160));
        else {
          const last = res.runs[res.runs.length - 1];
          const exits = res.runs.map((x) => x.exit);
          if (JSON.stringify(exits) !== JSON.stringify(e.exits)) diffs.push(`종료 ${exits} (기대 ${e.exits})`);
          if (last.stdout !== e.stdout) diffs.push("교정지의 글: " + firstDiff(last.stdout, e.stdout));
          for (const k of ["table", "verdict", "outside", "proof", "prior"]) if (res.html[k] !== e.html[k]) diffs.push(`${k}: ` + firstDiff(String(res.html[k]), String(e.html[k])));
          if (res.grade !== true) diffs.push(`채점 ${res.grade}`);
          const sameLesson = (a, b) => (!a && !b) || (a && b && a.pass === b.pass && a.hint === b.hint && JSON.stringify(a.fired) === JSON.stringify(b.fired));
          if (!sameLesson(res.lesson, e.lesson)) diffs.push(`판정 ${JSON.stringify(res.lesson)} (기대 ${JSON.stringify(e.lesson)})`);
        }
        row(`책: 도판 ${g.plate} 의 견본 ${s.title} — 명령, 교정지, 도판, 채점이 빌드와 같다`, diffs.length === 0,
          diffs.join("\n") || `종료 ${e.exits}, 판정 ${e.lesson ? (e.lesson.pass ? "합격" : e.lesson.hint) : "없음"}, 워커 ${Math.round(res.ms)}ms`);
      }
    }
    const asked = proofsData.lessons.find((x) => x.plate === null && w.document.getElementById(x.figure));
    if (asked) {
      // 채점표를 받지 못하면 [답 내기] 아래에 그렇다고 알리고, 받은 뒤에 다시 내면 거둔다. 이 쪽에서 처음 답하는 자리라 문항마다 [풀이]가 펴지는데,
      // 창의 아래 끝에서 눌러도 단추와 그 아래의 말이 창 안에 남는다(PG-22)
      const box = w.document.getElementById(asked.figure);
      const submit = box.querySelector("button.submit");
      const quiz = asked.samples.find((s) => Object.keys(s.quiz).length).quiz;
      const real = w.fetch;
      toEdge(w, submit);
      w.fetch = () => Promise.reject(new TypeError("자체 검사가 막았습니다"));
      const got = await api.answer(asked.figure, quiz);
      const note = box.querySelector("p.engnote");
      const said = note ? note.textContent : "";
      const live = Boolean(note) && note.getAttribute("role") === "status" && inView(w, note) && inView(w, submit);
      // 채점표를 기다리는 동안 위로 옮겨 간 사람은 끌고 오지 않는다. 스크롤 앵커가 없는 브라우저에서 앞의 풀이가 펴져도 읽던 문항은 그 자리에 있고, 받지
      // 못했다는 알림은 창의 아래에 붙는다. 단추 아래에 나올 판정을 찾아 내려갔거나, 돌아와 다시 누른 사람에게는 그 말을 보인다. 두 번 눌렀거나 손가락이
      // 조금 미끄러진 사람은 옮겨 간 것이 아니다. 알림이 단추 바로 아래에 있다(PG-24)
      const items = [...box.querySelectorAll("div.qi")], roll = (y) => w.scrollBy({ top: y, behavior: "instant" }), waited = {};
      const late = async (move, end) => {
        for (const d of box.querySelectorAll("details.explain")) d.hidden = true;   // 이 쪽에서 처음 답하는 때처럼
        const comes = [];
        w.fetch = () => new Promise((res, rej) => { comes.push({ res, rej }); });
        toEdge(w, submit);
        const op = api.submit(asked.figure);
        await move();
        const read = items.find((q) => inView(w, q)), y = read && read.getBoundingClientRect().top;
        w.fetch = real;
        for (const c of comes) await end(c);
        const r = await op;
        return { r, moved: read ? Math.round(read.getBoundingClientRect().top - y) : null, note: inView(w, box.querySelector("p.engnote")), home: inView(w, box.querySelector(".answer + .engnote")) };
      };
      const fails = (c) => c.rej(new TypeError("자체 검사가 막았습니다"));
      w.document.documentElement.style.overflowAnchor = "none";
      const down = await late(() => roll(130), fails), slip = await late(() => roll(-25), fails), both = await late(() => { roll(130); api.submit(asked.figure); }, fails);
      const twice = await late(() => { roll(-300); api.submit(asked.figure); }, fails);
      const up = await late(() => roll(-300), fails), near = await late(() => roll(-60), fails);   // 알림을 창의 아래로 옮기므로 뒤에 본다
      const far = await late(() => roll(-300), async (c) => c.res(await real.call(w, "engine/proofs.json")));   // 받으면 다시 받지 않으므로 맨 끝이다
      w.document.documentElement.style.overflowAnchor = "";
      waited.위로_간_사람은_그대로 = far.moved === 0 && !far.r.error && up.moved === 0 && near.moved === 0;
      waited.받지_못했다는_알림이_보임 = Boolean(up.r.error) && up.note;
      waited.아래로_간_사람에게_보임 = down.home;
      waited.조금_미끄러진_사람에게_보임 = slip.home;
      waited.두_번_누른_사람에게_보임 = both.home;
      waited.다시_누른_사람에게_보임 = twice.home;
      row(`책: 연습 ${asked.number} 에서 채점표가 늦게 와도, 그사이 위로 옮겨 간 사람을 [답 내기]로 끌고 오지 않는다`, Boolean(live) && Object.values(waited).every(Boolean),
        Object.entries(waited).map(([k, x]) => `${k.replaceAll("_", " ")} ${x}`).join(" · ") + ` · 읽던 문항이 움직인 거리 ${far.moved}px, ${up.moved}px, ${near.moved}px`);
      toEdge(w, submit);
      const again = await api.answer(asked.figure, quiz);
      const hint = box.querySelector("p.hint:not([hidden])");
      row(`책: 연습 ${asked.number} 의 채점표를 받지 못하면 단추 아래에 알리고, 다시 내면 채점한다(창 아래 끝에서 눌러도 보인다)`, Boolean(got && got.error) && live
        && said.startsWith("채점표를 받지 못했습니다") && Boolean(again) && !again.error && !box.querySelector("p.engnote") && inView(w, hint),
        `"${said}" ${live} · 다시 낸 판정 ${again && again.is} · 힌트가 보임 ${inView(w, hint)}`);
    }
    for (const p of proofsData.lessons.filter((x) => x.plate === null)) {
      const fig = w.document.getElementById(p.figure);
      if (!fig) continue;
      cover(p.figure);
      for (const s of p.samples) {
        if (!Object.keys(s.quiz).length) continue;   // 답하지 않은 시작 상태는 [답 내기]가 눌리지 않는다
        const got = await api.answer(p.figure, s.quiz);
        row(`책: 연습 ${p.number} 의 견본 ${s.name} — 고른 답의 판정이 빌드와 같다`, got && got.is === s.is && api.quizHint(p.figure) === s.is,
          `판정 ${got && got.is} · 보인 문단 ${api.quizHint(p.figure)} (기대 ${s.is})`);
      }
    }
    if (page === "ch11.html") {
      const fig = w.document.getElementById("fig-11-1");
      const faces = fig && fig.querySelector(".faces");
      const first = api.face("fig-11-1");
      api.face("fig-11-1", "typeset");
      const ts = faces && !faces.querySelector(".ts-face").hidden && faces.querySelector(".src-face").hidden;
      api.face("fig-11-1", "source");
      row("책: 연습 1 의 도판은 원문 얼굴에서 시작하고 [조판 | 원문]으로 바뀐다", first === "source" && ts && api.face("fig-11-1") === "source",
        `처음 ${first} · 조판으로 바꿈 ${ts}`);
      // 이름을 누르면 풀이가 펴지고, 다시 누르거나 Esc 를 누르면 접힌다. 글을 쓰는 칸의 Esc 는 풀이를 접지도 초점을 옮기지도 않는다(PG-22)
      api.face("fig-11-1", "typeset");
      const nm = fig.querySelector("a.nm");
      const gloss = () => w.document.querySelector(".gloss:target");
      const esc = (t) => t.dispatchEvent(new w.KeyboardEvent("keydown", { key: "Escape", bubbles: true, cancelable: true }));
      const field = w.document.querySelector("#fig-11-9 textarea");
      const panel = w.document.querySelector("details.reading");
      const did = [];
      nm.scrollIntoView({ block: "center" });
      const y = nm.getBoundingClientRect().top;
      const still = () => Math.abs(nm.getBoundingClientRect().top - y) < 2;
      nm.click(); did.push(await until(gloss, 2000) && still());
      nm.click(); did.push(await until(() => !gloss(), 2000) && still());
      nm.click(); did.push(await until(gloss, 2000));
      field.focus(); esc(field); await wait(100); did.push(gloss() && w.document.activeElement === field);
      panel.open = true; esc(w.document.body); await wait(100); did.push(gloss() && !panel.open);
      esc(w.document.body); did.push(await until(() => !gloss() && w.document.activeElement === nm, 2000));
      api.face("fig-11-1", "source");
      row("책: 이름을 누르면 풀이가 제자리에서 펴지고, 다시 누르거나 Esc 를 누르면 접힌다(글을 쓰는 칸과 읽기 설정의 Esc 는 두고)", did.every(Boolean),
        `폄, 다시 눌러 접음, 폄, 칸의 Esc, 읽기 설정의 Esc, Esc: ${did.map(Boolean).join(", ")}`);
      // 창의 아래 끝에서 수를 누르면 창이 밀려 그 수가 보인다. 그 자리에 온 판정 줄의 고리는 같은 자리를 다시 누른 것을 흘리고, 포인터를 움직이면
      // 듣는다(PG-22)
      {
        const pf = w.document.getElementById("fig-11-4");
        const num = pf.querySelector(".num output");
        const was = num.textContent;
        toEdge(w, num);
        const r = num.getBoundingClientRect();
        const spot = { clientX: r.left + 4, clientY: r.top + 4, bubbles: true, cancelable: true, pointerType: "mouse" };
        num.dispatchEvent(new w.PointerEvent("pointerdown", spot));
        num.click();
        await api.settled("11-4");
        const clear = uncovered(w, pf, num);
        const link = pf.querySelector("p.verdict a");
        const at = w.location.hash;
        link.dispatchEvent(new w.MouseEvent("click", spot));
        const held = w.location.hash === at;
        w.dispatchEvent(new w.PointerEvent("pointermove", { ...spot, clientX: spot.clientX + 40 }));
        link.click();
        const freed = await until(() => w.location.hash === link.getAttribute("href"), 2000);
        row("책: 창의 아래 끝에서 수를 누르면 그 수가 보이고, 같은 자리를 다시 눌러도 판정 줄의 고리로 뛰지 않는다", num.textContent !== was && clear.ok && held && Boolean(freed),
          `수 ${was} → ${num.textContent} · ${clear.note} · 다시 누름을 흘림 ${held} · 포인터를 움직인 뒤의 고리 ${Boolean(freed)}`);
        await api.choose("11-4", {});
      }
      // 면주에 지금 읽는 연습이 적히고, 그 고리가 쪽 안의 차례로 간다(설계 3.2절의 면주 행. PG-22)
      const no = () => { const a = w.document.querySelector(".runhead .exno"); return a ? a.textContent : ""; };
      w.scrollTo(0, 0);
      const seen = [await until(() => !no() && "처음", 2000)];
      const items = [...w.document.querySelectorAll("nav#toc.ex-toc li a")];
      for (const n of [1, 5, 9]) {
        items[n - 1].click();
        seen.push(await until(() => no() === `연습 ${n} / 9` && inView(w, w.document.querySelector(items[n - 1].hash)) && no(), 2000));
      }
      row("책: 11장의 차례를 누르면 그 연습의 머리가 보이고 면주에 몇 번째 연습인지 적힌다", items.length === 9 && seen.every(Boolean)
        && w.document.querySelector(".runhead .exno").getAttribute("href") === "#toc", `차례 ${items.length}개 · ${seen.map((x) => x || "없음").join(", ")}`);
      // 문항과 도판이 함께 있는 연습(7, 9): 힌트는 도판 아래에 놓이고, 답을 낸 단추 곁에도 같은 글이 도판의 이름과 함께 보인다(PG-22)
      for (const p of proofsData.lessons.filter((x) => x.plate !== null && w.document.getElementById(`fig-${x.plate}-q`))) {
        const q = `fig-${p.plate}-q`;
        const box = w.document.getElementById(q);
        const said = box.querySelector(".echo");
        const quiet = said.hidden;
        toEdge(w, box.querySelector("button.submit"));
        const first = Object.fromEntries([...box.querySelectorAll("div.qi")].map((d) => [d.dataset.item, d.querySelector("input").value]));
        await api.answer(q, first);
        await api.settled(p.plate);
        const hint = w.document.querySelector(`#fig-${p.plate} p.hint:not([hidden])`);
        const near = said.getBoundingClientRect().top - box.querySelector("button.submit").getBoundingClientRect().bottom;
        row(`책: 연습 ${p.number} 의 답을 내면 단추 곁에도 힌트가 보인다`, quiet && Boolean(hint) && !said.hidden && inView(w, said) && said.textContent.endsWith(hint.textContent)
          && said.querySelector("a").getAttribute("href") === `#fig-${p.plate}` && near >= -1 && near < 40,
          `단추 아래 ${Math.round(near)}px · "${said.textContent.slice(0, 80)}"`);
      }
      const p2 = byPlate["11-2"];
      if (p2) {
        await api.press("11-2", "row7");
        const shown = api.hint("11-2");
        row("책: 연습 2 를 누르기만으로 끝낸다(7행을 지우면 합격의 문단이 보인다)", shown === "pass" && api.state("11-2").state === "proofed",
          `보인 문단 ${shown} · 도판 ${api.state("11-2").state}`);
        await api.press("11-2", "row7");
        row("책: 연습 2 에서 7행을 되살리면 인쇄 상태의 힌트로 돌아간다", api.hint("11-2") === "2-1" && api.state("11-2").state === "print", `보인 문단 ${api.hint("11-2")}`);
      }
    }
  }
  if (bookFrame) bookFrame.remove();
  bookFrame = null;
}

// ───────────────────────── 책: 감사 열 (5단계, PG-07c) ─────────────────────────
//
// 6장의 도판 6-3(5단계 조건 3). 빌드가 열마다 네이티브로 돌린 감사(selftest.json 의 그 도판의 견본, plates.json 의 stages)를 쪽이
// 그대로 놓는지 본다. 인쇄 상태(모든 열, 마지막 감사의 교정지)가 빌드의 글과 같고(설계 8.4절 selftest 의 (가)), 빈 장부의 열부터
// 열 머리를 차례로 누르면 판정 줄, 교정지 머리, 교정지가 그 열의 견본과 같고 미달이 13 → 5 → 2 → 0 으로 준다. 다음 열 너머는 누를 수
// 없고(한 명령씩), 워커는 받지 않는다(엔진이 idle 그대로).

async function columnChecks(fidelity) {
  const groups = (fidelity.plates || []).filter((g) => g.column);
  if (!groups.length) { row("책: 감사 열의 견본", false, "selftest.json 에 감사 열의 견본이 없습니다"); return; }
  for (const g of groups) {
    const w = await openBook("", g.chapter);
    const api = w.book;
    const fig = w.document.getElementById("fig-" + g.plate);
    if (fig) cover(fig.id);
    const last = g.samples[g.samples.length - 1];
    const out = () => fig.querySelector("pre.out");
    const later = () => fig.querySelectorAll("table.column .later").length;
    const nowStage = api.stage(g.plate);
    row(`책: 도판 ${g.plate} 의 인쇄 상태가 빌드의 글과 같다(모든 열, 마지막 감사)`,
      out().textContent === last.expected.stdout && later() === 0 && nowStage.stage === g.samples.length - 1 && nowStage.state === "print"
      && fig.querySelector("p.verdict").outerHTML === last.expected.html.verdict,
      firstDiff(out().textContent, last.expected.stdout) || `열 ${nowStage.stage + 1} · 감춘 칸 ${later()} · ${fig.querySelector("p.verdict").textContent}`);
    // 빌드가 찍어 둔 결과를 받지 못하면 인쇄 상태로 되돌리고 그렇다고 알린다. 막은 것을 풀고 다시 누르면 받는다(아래의 견본. PG-23)
    const real = w.fetch, first = fig.querySelector("th[data-stage] button");
    w.fetch = () => Promise.reject(new TypeError("자체 검사가 막았습니다"));
    toEdge(w, first);
    const missed = await api.stage(g.plate, 0);
    w.fetch = real;
    const note = fig.querySelector(".engnote").textContent, bare = unnoted(w, fig, first);
    row(`책: 도판 ${g.plate} 의 결과를 받지 못하면 인쇄 상태로 되돌리고 그렇다고 알린다. 알림은 방금 누른 열 머리를 덮지 않는다`, Boolean(missed && missed.failed) && later() === 0
      && out().textContent === last.expected.stdout && note === "결과를 받지 못했습니다. 인쇄된 결과로 되돌렸습니다. 인터넷 연결을 확인하고 다시 누르십시오." && bare.ok,
      `감춘 칸 ${later()} · 알림 "${note}" · ${bare.note}`);
    const seen = [];
    for (const s of g.samples) {
      const r = await api.stage(g.plate, s.stage);
      const diffs = [];
      if (!r || r.stage !== s.stage) diffs.push(JSON.stringify(r));
      if (fig.querySelector("p.verdict").outerHTML !== s.expected.html.verdict) diffs.push("판정 줄: " + firstDiff(fig.querySelector("p.verdict").outerHTML, s.expected.html.verdict));
      if (fig.querySelector(".proof > p.ph").outerHTML !== s.expected.html.head) diffs.push("교정지 머리: " + firstDiff(fig.querySelector(".proof > p.ph").outerHTML, s.expected.html.head));
      if (out().outerHTML !== s.expected.html.proof) diffs.push("교정지: " + firstDiff(out().outerHTML, s.expected.html.proof));
      if (out().textContent !== s.expected.stdout) diffs.push("교정지의 글: " + firstDiff(out().textContent, s.expected.stdout));
      const shown = [...fig.querySelectorAll("table.column tfoot td[data-stage]")].filter((td) => !td.classList.contains("later")).length;
      if (shown !== s.stage + 1) diffs.push(`보이는 열 ${shown} (기대 ${s.stage + 1})`);
      // 열 머리의 단추 이름은 어느 열에서나 보인다(뒤 열의 칸만 비운다)
      const hiddenHeads = [...fig.querySelectorAll("button.stage")].filter((b) => !b.textContent.trim()
        || [...b.querySelectorAll("*")].concat([b]).some((n) => w.getComputedStyle(n).visibility !== "visible")).map((b) => b.dataset.stage);
      if (hiddenHeads.length) diffs.push(`감춰진 열 머리 ${hiddenHeads}`);
      const next = fig.querySelector(`button.stage[data-stage="${s.stage + 2}"]`);
      if (next && !next.disabled) diffs.push(`열 ${s.stage + 3} 의 단추가 눌립니다(한 명령씩 쌓아야 합니다)`);
      seen.push(r && r.unmet);
      row(`책: 도판 ${g.plate} 의 ${s.title}(${s.stage ? "앞서 명령 " + (s.expected.exits.length - 1) + "개" : "빈 장부"}) — 판정 줄, 교정지가 빌드와 같다`,
        diffs.length === 0, diffs.join("\n") || `미달 ${r.unmet}건 · ${fig.querySelector("p.verdict").textContent}`);
    }
    // 되돌린 도판의 첫 열 머리를 창의 아래 끝에서 눌러도 판정 줄에 덮이지 않는다. 판정 줄의 오른쪽 밖에 있는 열 머리에서는 창이 그대로다(PG-22)
    await api.stage(g.plate, g.samples.length - 1);
    const head = fig.querySelector("button.stage");
    fig.classList.remove("touched");
    toEdge(w, head);
    await api.stage(g.plate, 0);
    const clear = uncovered(w, fig, head);
    const second = fig.querySelectorAll("button.stage")[1];
    toEdge(w, second);
    const sy = w.scrollY;
    await api.stage(g.plate, 1);
    const apart = second.getBoundingClientRect().left >= fig.querySelector("p.verdict").getBoundingClientRect().right;
    const calm = apart ? w.scrollY === sy : uncovered(w, fig, second).ok;
    row(`책: 도판 ${g.plate} 의 판정 줄이 방금 누른 열 머리를 덮지 않고, 비켜 선 열 머리에서는 창을 밀지 않는다`, clear.ok && calm,
      `${clear.note} · 둘째 열은 판정 줄의 ${apart ? "밖" : "위"}, 창 ${Math.round(w.scrollY - sy)}px`);
    const want = g.samples.map((s) => s.expected.unmet);
    row(`책: 도판 ${g.plate} 에서 열 머리를 차례로 누르면 미달이 ${want.join(" → ")} 으로 준다(워커에 묻지 않음)`,
      JSON.stringify(seen) === JSON.stringify(want) && api.engineState() === "idle",
      `미달 ${seen.join(" → ")} · 엔진 ${api.engineState()}`);
  }
  // 연습 6 의 도판도 빌드가 찍어 둔 결과를 받는다: 받지 못한 것은 검사기가 아니라 결과다(PG-23)
  for (const g of (fidelity.plates || []).filter((x) => x.plate === "11-6")) {
    const w = await openBook("manual=1", g.chapter);
    const api = w.book;
    const fig = w.document.getElementById("fig-" + g.plate);
    const s = g.samples.find((x) => Object.keys(x.slots).length);
    const real = w.fetch;
    w.fetch = () => Promise.reject(new TypeError("자체 검사가 막았습니다"));
    const r = await api.choose(g.plate, s.slots);
    w.fetch = real;
    const note = fig.querySelector(".engnote span").textContent;
    const back = api.state(g.plate).state === "print";
    await api.choose(g.plate, s.slots);
    row(`책: 도판 ${g.plate} 의 결과를 받지 못하면 그렇다고 알리고, 다시 고르면 받아 놓는다`, Boolean(r && r.failed) && back
      && note === "결과를 받지 못했습니다. 인쇄된 결과로 되돌렸습니다. 인터넷 연결을 확인하고 다시 누르십시오." && fig.querySelector("pre.out").textContent === s.expected.stdout,
      `알림 "${note}" · ` + (firstDiff(fig.querySelector("pre.out").textContent, s.expected.stdout) || `다시 고른 도판 ${api.state(g.plate).state}`));
  }
  if (bookFrame) bookFrame.remove();
  bookFrame = null;
}

// ───────────────────────── 책: 연습 5 의 전환 도판 (5단계, PG-07c) ─────────────────────────
//
// 살아 있는 별지의 [원본 | v2] 전환(설계 3.7절): 원본의 조판에서 시작하고, 판을 바꿔도 창의 스크롤 위치와 원문 블록의 가로 스크롤이
// 그대로이고, [조판 | 원문]은 두 판이 같이 쓰며, 달라진 줄의 세로줄은 답을 낸 뒤에만 그어진다(빌드가 판마다 적은 줄 번호 그대로).

async function versionChecks(proofsData) {
  const w = await openBook("", "ch11.html");
  const api = w.book;
  const fig = w.document.getElementById("fig-11-5");
  const leaf = fig && fig.querySelector(".leaf");
  if (!leaf) { row("책: 연습 5 의 전환 도판", false, "11장에 전환 도판(div.leaf)이 없습니다"); return; }
  cover("fig-11-5");
  const vers = [...leaf.querySelectorAll(":scope > .ver")];
  const want = vers.map((v) => (v.dataset.chg || "").split(" ").filter(Boolean).map(Number));
  let st = api.leaf("fig-11-5");
  row("책: 연습 5 의 전환 도판은 원본의 조판에서 시작하고 세로줄이 없다",
    st.version === 0 && st.face === "typeset" && !st.answered && st.chg.every((a) => !a.length) && !vers[0].hidden && vers[1].hidden
    && !vers[0].querySelector(".ts-face").hidden && vers[0].querySelector(".src-face").hidden,
    `판 ${st.version} · 얼굴 ${st.face} · 세로줄 ${st.chg.map((a) => a.length)}`);
  // 원본 12행이 화면 가운데에 오게 두고 판을 바꾼다: 창의 스크롤 위치와 별지의 자리가 그대로다
  w.document.getElementById("fig-11-5-v0-t-r12").scrollIntoView({ block: "center" });
  const y0 = w.scrollY, top0 = leaf.getBoundingClientRect().top;
  st = api.leaf("fig-11-5", { version: 1 });
  const y1 = w.scrollY, top1 = leaf.getBoundingClientRect().top;
  row("책: [원본 | v2]를 바꿔도 창의 스크롤 위치가 그대로다", st.version === 1 && y1 === y0 && top1 === top0 && vers[0].hidden && !vers[1].hidden
    && leaf.dataset.version === "1", `scrollY ${y0} → ${y1} · 별지 머리 ${Math.round(top0)} → ${Math.round(top1)}px`);
  st = api.leaf("fig-11-5", { face: "source" });
  const sc1 = vers[1].querySelector(".src-face .scroll");
  sc1.scrollLeft = 160;
  const left1 = sc1.scrollLeft;
  const y2 = w.scrollY;
  st = api.leaf("fig-11-5", { version: 0 });
  const sc0 = vers[0].querySelector(".src-face .scroll");
  row("책: [조판 | 원문]은 두 판이 같이 쓰고, 판을 바꿔도 원문 블록의 가로 스크롤이 그대로다",
    st.face === "source" && !vers[0].querySelector(".src-face").hidden && vers[0].querySelector(".ts-face").hidden
    && sc0.scrollLeft === left1 && w.scrollY === y2 && leaf.dataset.face === "source",
    `얼굴 ${st.face} · 가로 스크롤 ${left1} → ${sc0.scrollLeft} · scrollY ${y2} → ${w.scrollY}`);
  api.leaf("fig-11-5", { face: "typeset" });
  const p = proofsData.lessons.find((x) => x.lesson === "ex05-review-a-change");
  const ref = p && p.samples.find((s) => s.is === "pass");
  if (!ref) { row("책: 연습 5 의 모범 답안", false, "proofs.json 에 연습 5 의 합격 견본이 없습니다"); return; }
  const before = api.leaf("fig-11-5").chg.every((a) => !a.length);
  await api.answer("fig-11-5", ref.quiz);
  st = api.leaf("fig-11-5");
  const uniq = (a) => [...new Set(a)].sort((x, y) => x - y);
  const same = st.chg.every((a, k) => JSON.stringify(uniq(a)) === JSON.stringify(want[k]));
  const r11 = w.document.querySelector("#fig-11-5-v0-t-r11 > :first-child");
  const bar = r11 ? w.getComputedStyle(r11).boxShadow : "";
  row("책: 연습 5 에 답을 낸 뒤에야 달라진 줄에 세로줄이 그어진다(원본 30, 31, 48행 · v2 30, 47행)",
    before && st.answered && same && bar.includes("inset") && api.quizHint("fig-11-5") === "pass",
    `답하기 전 세로줄 없음 ${before} · 그은 줄 ${st.chg.map((a) => uniq(a).join(",")).join(" / ")} (기대 ${want.map((a) => a.join(",")).join(" / ")}) · 11행 ${bar}`);
  if (bookFrame) bookFrame.remove();
  bookFrame = null;
}

// ───────────────────────── 책: 휴대 전화 폭의 장의 표 (PG-23) ─────────────────────────
//
// 장의 괘선 표는 좁은 화면에서도 표 그대로다(결정 270의 12). 640px 미만에서는 칸 사이를 좁히고 코드를 접어, 360px 창에서도 옆으로 밀지
// 않고 모든 열이 보인다(결정 348). 글자는 줄이지 않는다. 표가 있는 장은 찍힌 쪽에서 찾는다.

async function narrowTableChecks() {
  const TABLE = ".prose:not(.sheet) > .scroll > table.tb:not(.imprint)";
  const seen = [], bad = [];
  for (const page of await bookPages()) {
    if (!(await fetchDoc(page)).querySelector(TABLE)) continue;
    const w = await openBook("", page);
    const de = w.document.documentElement;
    // 굴림 막대가 자리를 차지하는 브라우저에서도 글이 놓이는 폭이 width 가 되게 한다
    const size = async (width) => {
      bookFrame.style.width = width + "px";
      await until(() => w.innerWidth === width, 2000);
      const bar = w.innerWidth - de.clientWidth;
      if (bar) { bookFrame.style.width = width + bar + "px"; await until(() => de.clientWidth === width, 2000); }
    };
    await w.document.fonts.ready;
    const letter = (t) => w.getComputedStyle(t.querySelector("tbody td")).fontSize;
    for (const t of w.document.querySelectorAll(TABLE)) {
      await size(900);
      const wide = letter(t);
      await size(360);
      const name = t.caption ? t.caption.textContent : page, over = t.parentElement.scrollWidth - t.parentElement.clientWidth;
      seen.push(`${name} ${t.parentElement.scrollWidth}/${t.parentElement.clientWidth}px`);
      if (over > 0 || de.clientWidth !== 360 || letter(t) !== wide) bad.push(`${name}: ${over}px 넘침, 글자 ${wide} → ${letter(t)}, 창 ${de.clientWidth}px`);
    }
  }
  row("책: 360px 창에서도 장의 괘선 표는 글자를 줄이지 않은 채 옆으로 밀지 않고 모든 열이 보인다", seen.length === 6 && !bad.length,
    `${bad.length ? bad.join(" · ") + " | " : ""}${seen.join(" · ")}`);
  if (bookFrame) bookFrame.remove();
  bookFrame = null;
}

// ───────────────────────── 책: 7장의 문답 도판 (5단계, PG-07d) ─────────────────────────
//
// 도판 7-1(5단계 조건 4). 인쇄 상태가 빌드의 글과 같고(설계 8.4절 selftest 의 (가): 문항마다 판정 줄, 교정지 머리, 교정지), 스크립트가
// 질문의 지문 뒤에 fieldset 과 legend 로 묶은 실제 단추 셋(이름은 교정지의 그 줄 그대로)을 붙이며 셋의 꼴이 같은지(무게가 같다), 답을
// 누르면 그 답의 것만 보이고 그 HTML 이 빌드가 찍은 것(selftest.json 의 dialogues)과 같은지 본다. 첫 문항의 [현재 진술] 뒤에는 이미
// 답한 변이 3개와 질문 6개, 둘째 문항의 [둘 다 아님] 뒤에는 의뢰서 3번으로 가는 고리가 보인다. 정답 표시는 없고 엔진은 받지 않는다.

async function dialogueChecks(fidelity) {
  const groups = fidelity.dialogues || [];
  if (!groups.length) { row("책: 문답 도판의 견본", false, "selftest.json 에 문답 도판의 견본이 없습니다"); return; }
  for (const g of groups) {
    const w = await openBook("", g.chapter);
    const api = w.book;
    const fig = w.document.getElementById(g.fig);
    if (fig) cover(g.fig);
    for (const it of g.items) {
      const item = fig.querySelector(`div.qa-item[data-item="${it.item}"]`);
      const verdict = [...item.querySelectorAll(":scope > p.verdict")];
      const out = item.querySelector(":scope > .proof > pre.out");
      const st = api.qa(it.item);
      row(`책: 도판 ${g.plate} 의 문항 ${it.item} 의 인쇄 상태가 빌드의 글과 같고 답은 감춰져 있다`,
        verdict.length === 1 && verdict[0].outerHTML === it.printed.verdict && item.querySelector(":scope > .proof > p.ph").outerHTML === it.printed.head
        && out.textContent === it.printed.stdout && st.chosen === null && st.shown.length === 0 && st.pressed.length === 0,
        firstDiff(out.textContent, it.printed.stdout) || `판정 줄 ${verdict.length} · 보이는 답 ${st.shown}`);
      const fs = item.querySelector("fieldset.answers");
      const buttons = fs ? [...fs.querySelectorAll(":scope > button")] : [];
      const sec = w.document.getElementById(it.q);
      const look = (b) => { const c = w.getComputedStyle(b); return [c.fontSize, c.fontWeight, c.color, c.backgroundColor, c.borderTopWidth, c.borderTopColor, c.paddingLeft, c.height].join(" "); };
      const looks = buttons.map(look);
      row(`책: 문항 ${it.item} 의 답 단추는 fieldset 과 legend 로 묶은 실제 단추 셋이고 꼴이 같다(교정지의 이름 그대로)`,
        Boolean(fs) && fs.querySelector(":scope > legend").textContent === it.legend && buttons.length === 3
        && JSON.stringify(buttons.map((b) => b.textContent)) === JSON.stringify(it.answers) && buttons.every((b) => b.type === "button")
        && new Set(looks).size === 1 && sec && sec.nextElementSibling === fs && !/정답/.test(fig.textContent),
        `${fs ? fs.querySelector("legend").textContent : "fieldset 없음"} · ${buttons.map((b) => b.textContent).join(" / ")} · 꼴 ${new Set(looks).size}가지`);
      for (const name of it.answers) {
        const r = api.qa(it.item, name);
        const shown = [...item.querySelectorAll("div.qa-ans > div.ans")].filter((p) => !p.hidden);
        // 빌드는 ' 를 &#x27; 로 찍고 브라우저는 그대로 내보낸다: 기대도 쪽의 문서에서 한 번 읽혀 같은 꼴로 내보낸 것과 견준다
        const t = w.document.createElement("template");
        t.innerHTML = it.panes[name];
        const want = t.content.firstElementChild.outerHTML;
        const got = shown.length === 1 ? shown[0].outerHTML : "";
        const extra = [];
        if (name === "현재 진술" && it.item === "q1") {
          const t = shown[0] ? shown[0].textContent : "";
          if (!t.includes("이미 답한 변이 3개") || !t.includes("사람이 답해야 하는 질문 6개")) extra.push("이미 답한 변이 3개, 질문 6개가 보이지 않습니다");
        }
        const link = shown[0] && shown[0].querySelector("p.say > a.brief");
        if (!link || !link.href.endsWith("brief.html#brief-3") || link.textContent !== "의뢰서 3번과 견주어 보십시오." || link.getBoundingClientRect().height === 0) extra.push("의뢰서 3번의 고리가 보이지 않습니다");
        row(`책: 문항 ${it.item} 에 [${name}]을 누르면 그 답의 글만 보이고 빌드가 찍은 것과 같다`,
          r.chosen === name && JSON.stringify(r.pressed) === JSON.stringify([name]) && got === want && !extra.length && api.engineState() === "idle",
          extra.join(" · ") || firstDiff(got, want) || `보이는 답 ${r.shown} · 엔진 ${api.engineState()}`);
      }
    }
  }
  if (bookFrame) bookFrame.remove();
  bookFrame = null;
}

// ───────────────────────── 책: 원문 입력으로 쓰는 연습 (5단계, PG-07e) ─────────────────────────
//
// 11장의 연습 7~9(도판 11-7, 11-8, 11-9). 견본마다 워커 경로로 다시 돌린 결과는 lessonChecks 가 본다(설계 8.4절 selftest 의 (나)).
// 여기서는 (가) 인쇄 상태의 교정지와 앞서 돈 명령의 교정지와 힌트가 빌드의 시작 상태와 같은지, 원문 칸에 모범 답안을 실제로 써서
// 찍으면(여러 줄은 Ctrl+Enter, 한 줄은 Enter) 워커가 낸 판정의 문단이 보이는지(5단계 조건 2의 연습 7, 8, 9), 원문 그대로 다시 찍으면
// 인쇄 상태로 돌아오는지 본다. 자리와 문항이 함께 있는 연습 7, 9 는 문항에 답하기 전에는 "이제 문항이 남았습니다"의 힌트(7-6, 9-7)가
// 보이고, 도판 아래의 문항 도판에서 정답으로 [답 내기]를 하면 위의 도판이 그 답으로 다시 채점해 합격과 차례의 ✓ 가 보인다(PG-18).
// 문항 도판 자신은 풀이만 펴고 힌트와 합격을 보이지 않는다(판정표의 값이 모두 null). 연습 8 은 모범 답안으로 곧 합격과 ✓ 다.

async function writingChecks(fidelity, proofsData) {
  const groups = Object.fromEntries((fidelity.plates || []).map((g) => [g.plate, g]));
  const ids = ["11-7", "11-8", "11-9"].filter((id) => groups[id]);
  if (ids.length !== 3) { row("책: 연습 7~9 의 견본", false, `selftest.json 에 도판이 ${ids.length}개입니다`); return; }
  const w = await openBook("", "ch11.html");
  const api = w.book;
  let info = null;
  try { info = await api.ready(); } catch (e) { info = null; }
  if (!info) { row("책: 연습 7~9 의 엔진이 뜬다", false, "엔진이 뜨지 않았습니다"); return; }
  const verdictOf = (s) => (s.expected.lesson ? (s.expected.lesson.pass ? "pass" : s.expected.lesson.hint) : null);
  const priorText = (fig) => [...fig.querySelectorAll(".proof > div.prior pre.out")].map((p) => p.textContent);
  const drift = [];   // 찍은 뒤에 원문 칸이 창 안에서 움직인 거리와, 칸을 붙들어 두려고 창을 민 거리
  for (const id of ids) {
    const g = groups[id];
    const start = g.samples.find((s) => s.id === "시작 상태");
    const ref = g.samples.find((s) => s.id === "모범 답안");
    const before = g.samples.find((s) => s.id === "모범 답안, 문항에 답하기 전");
    const fig = w.document.getElementById("fig-" + id);
    const qfig = w.document.getElementById("fig-" + id + "-q");
    if (fig) cover(fig.id);
    if (qfig) cover(qfig.id);
    const p = proofsData.lessons.find((x) => x.plate === id);
    const shown = fig.querySelector("pre.out").textContent;
    // 인쇄 상태에서 보이는 힌트는 찍힌 쪽의 문단이다(도판의 data-hint 는 자리를 고친 뒤에야 붙는다)
    const para = [...fig.querySelectorAll("div.hints p.hint")].filter((x) => !x.hidden).map((x) => x.dataset.hint);
    row(`책: 도판 ${id} 의 인쇄 상태가 빌드의 시작 상태와 같다`, shown === start.expected.stdout && para.join() === String(verdictOf(start)),
      firstDiff(shown, start.expected.stdout) || `보인 문단 ${para.join() || "없음"} (기대 ${verdictOf(start)})`);
    // 앞서 돈 명령(check)의 교정지가 도판에 있다. 힌트가 인용하는 check 의 문구("충돌", "공허함", "통과")가 독자에게 보인다(PG-18)
    const prior = priorText(fig);
    const wantPrior = (start.expected.html.prior || "") !== "";
    row(`책: 도판 ${id} 에 앞서 돈 명령의 교정지가 있다`, wantPrior && prior.length === start.expected.exits.length - 1,
      `앞선 교정지 ${prior.length}개 (명령 ${start.expected.exits.length}개)`);
    const m = api.marks(id)[0];
    const ta = fig.querySelector(`textarea[data-slot="${m.id}"]`);
    // 안내는 이 도판에 있는 조작만, 쓰는 기기의 단축키 하나로 말한다(PG-23)
    const combo = !m.multiline ? "Enter" : /Mac|iPhone|iPad/.test(navigator.platform || navigator.userAgent) ? "Command+Enter" : "Ctrl+Enter";
    const says = fig.querySelector(".slotnote").textContent;
    row(`책: 도판 ${id} 의 안내가 원문을 고쳐 찍는 법만 한 문장으로 말한다`, says === `▸ 아래 자리 줄에서 원문을 고치고 [찍기]나 ${combo}로 찍어 볼 수 있습니다.`
      && [...fig.querySelectorAll(".slots :is(select, button.step, textarea)")].length === 1, says);
    const orig = ta.value;
    ta.scrollIntoView({ block: "center" });
    ta.focus();
    ta.click();   // 초점이 없는 창에서는 focusin 이 오지 않는다
    ta.value = ref.slots[m.id].text;
    const y = ta.getBoundingClientRect().top, sy = w.scrollY;
    const e = key(ta, m.multiline ? { ctrlKey: true } : {});
    await api.settled(id);
    drift.push([id, Math.round(ta.getBoundingClientRect().top - y), Math.round(w.scrollY - sy)]);
    const got = fig.querySelector("pre.out").textContent;
    const st = api.state(id);
    const first = qfig ? before : ref;   // 문항이 있는 연습은 아직 답하지 않았다
    row(`책: 연습 ${id.slice(3)} 을 원문 칸에 모범 답안을 써서 찍으면 워커의 판정이 보인다(${m.multiline ? "Ctrl+Enter" : "Enter"})`,
      Boolean(first) && e.defaultPrevented && st.state === "proofed" && got === ref.expected.stdout && api.hint(id) === verdictOf(first),
      firstDiff(got, ref.expected.stdout) || `보인 문단 ${api.hint(id)} (기대 ${first && verdictOf(first)}) · 도판 ${st.state} · 워커 ${Math.round((st.last || {}).workerMs || 0)}ms`);
    if (qfig) {
      // 문항 도판에서 정답으로 [답 내기]: 문항 도판은 풀이만 펴고, 위의 도판이 그 답으로 다시 채점한다(워커는 명령을 다시 돌리지 않는다)
      const r = await api.answer(qfig.id, p.key);
      const opened = [...qfig.querySelectorAll("details.explain")].every((d) => !d.hidden);
      row(`책: 연습 ${p.number} 의 문항 도판은 [답 내기]로 풀이를 펴고 스스로 판정하지 않는다`,
        Boolean(r) && r.is === null && opened && api.quizHint(qfig.id) === null, `판정 ${r && r.is} · 풀이 ${opened ? "폄" : "접힘"}`);
      await api.settled(id);
      const st2 = api.state(id);
      row(`책: 연습 ${p.number} 의 모범 답안에 문항의 정답을 내면 위의 도판에 합격과 차례의 ✓ 가 보인다`,
        st2.state === "proofed" && api.hint(id) === verdictOf(ref) && verdictOf(ref) === "pass" && Boolean(api.done()[String(p.number)]),
        `보인 문단 ${api.hint(id)} (기대 ${verdictOf(ref)}) · 진행 표시 ${Boolean(api.done()[String(p.number)])} · 다시 채점 ${Math.round((st2.last || {}).clickToProofMs || 0)}ms`);
    } else {
      row(`책: 연습 ${p.number} 의 모범 답안이 합격이면 차례의 ✓ 가 남는다`, api.hint(id) === "pass" && Boolean(api.done()[String(p.number)]),
        `보인 문단 ${api.hint(id)} · 진행 표시 ${Boolean(api.done()[String(p.number)])}`);
    }
    ta.value = orig;
    ta.nextElementSibling.click();
    await api.settled(id);
    // [답 내기] 곁에 옮겨 보인 힌트도 도판의 것으로 돌아간다(PG-22)
    const echo = qfig ? qfig.querySelector(".echo").textContent : null;
    row(`책: 연습 ${id.slice(3)} 의 원문을 그대로 되돌려 찍으면 인쇄 상태다`, api.state(id).state === "print" && api.hint(id) === verdictOf(start)
      && fig.querySelector("pre.out").textContent === start.expected.stdout && priorText(fig).join("\n") === prior.join("\n")
      && (echo === null || echo.endsWith(fig.querySelector("p.hint:not([hidden])").textContent)),
      `도판 ${api.state(id).state} · 보인 문단 ${api.hint(id)}${echo === null ? "" : ` · 단추 곁 "${echo.slice(0, 60)}"`}`);
  }
  // 연습 9 의 모범 답안은 위의 진술에 붙은 문장을 바꿔 그 아래를 민다. 칸은 누른 자리에 남고 창이 그만큼 따라간다(PG-22)
  row("책: 찍은 결과가 위의 진술을 늘리거나 줄여도 원문 칸은 창의 그 자리에 있다", drift.every((d) => Math.abs(d[1]) <= 1) && drift.some((d) => d[2] !== 0),
    drift.map(([id, by, scrolled]) => `도판 ${id} 칸 ${by}px, 창 ${scrolled}px`).join(" · "));
  // 작업 전체에 30초를 걸던 때(PG-07e) 브라우저에서 끊기던 견본(selftest.json 의 cut. 연습 9 의 "기점 사건을 Submit 으로 바꿈", 네이티브
  // 에서 명령 둘이 약 22초): 쪽에서 실제로 찍어 본다. 감시 장치가 명령 하나마다 30초를 거는 뒤로(PG-18) 판정이 빌드와 같아야 한다. 그래도
  // 끊기면 "기준 넘음"이고, 그때 도판은 인쇄 상태로 돌아가고 원문 칸의 글은 남으며 끊었다는 알림(CUT_NOTE)이 뜬다. 기대는 문항에 정답을
  // 낸 뒤의 판정이다(위에서 답을 냈다)
  for (const id of ids) {
    for (const c of groups[id].cut || []) {
      const fig = w.document.getElementById("fig-" + id);
      const m = api.marks(id)[0];
      const ta = fig.querySelector(`textarea[data-slot="${m.id}"]`);
      const orig = ta.value;
      ta.value = c.slots[m.id].text;
      const t = performance.now();
      key(ta, m.multiline ? { ctrlKey: true } : {});
      const r = await api.settled(id);
      const took = performance.now() - t;
      const cutNow = Boolean(r && r.cut === "timeout");
      const note = fig.querySelector(".engnote span").textContent;
      const kept = api.state(id).state === "print" && ta.value === c.slots[m.id].text && note === api.cutNote(true);
      row(`책: 도판 ${id} 의 견본 ${c.id} — 브라우저에서 명령마다 30초 안에 판정이 나온다`, !cutNow && api.hint(id) === c.is,
        cutNow ? `${Math.round(took)}ms 에 끊김(마지막 진전 뒤 ${Math.round(r.sinceProgressMs || 0)}ms) · 알림 "${note}" · 인쇄 상태로 돌아가고 글이 남음 ${kept}`
          : `보인 문단 ${api.hint(id)} (기대 ${c.is}) · ${Math.round(took)}ms`,
        { advisory: cutNow && kept });
      ta.value = orig;
      ta.nextElementSibling.click();
      await api.settled(id);
    }
  }
  // 끊겼을 때 원문 칸의 글을 남긴다(PG-18): 도판 11-7 에 오래 도는 범위를 써서 찍고, 감시 장치의 한도를 잠깐 줄여 끊는다. 창의 아래 끝에서
  // 두 번 누르고, 두 번 다 끊었다는 알림이 [찍기]를 덮지 않는지도 본다(PG-23, 결정 353). 30초에 끊길 때는 짧은 진행 알림이 떠 있다가 이 긴 알림으로
  // 바뀐다. 한도를 줄이면 첫 누름은 진행 알림이 뜨기 전에 끊기고, 앞의 알림이 떠 있는 채로 다시 누르는 둘째가 그 길을 지난다
  {
    const id = "11-7";
    const fig = w.document.getElementById("fig-" + id);
    const m = api.marks(id)[0];
    const ta = fig.querySelector(`textarea[data-slot="${m.id}"]`), btn = ta.nextElementSibling;
    const orig = ta.value;
    const draft = orig.replace("  stock A: on_hand 3", "  stock A: on_hand 4");
    api.limit(1);
    ta.value = draft;
    const cuts = [];
    for (let k = 0; k < 2; k++) {
      toEdge(w, btn);
      btn.click();
      const r = await api.settled(id);
      cuts.push({ cut: r && r.cut, ...unnoted(w, fig, btn) });
    }
    api.limit(null);
    const note = fig.querySelector(".engnote span").textContent;
    row("책: 감시 장치가 끊으면 인쇄 상태로 돌아가고 원문 칸의 글은 남으며, 알림이 뜨고 방금 누른 [찍기]를 덮지 않는다(다시 눌러도)",
      cuts.every((c) => c.cut === "timeout" && c.ok) && api.state(id).state === "print" && ta.value === draft && note === api.cutNote(true)
        && fig.querySelector("pre.out").textContent === groups[id].samples.find((s) => s.id === "시작 상태").expected.stdout,
      `끊김 ${cuts.map((c) => c.cut).join(", ")} · 도판 ${api.state(id).state} · 칸의 글 ${ta.value === draft ? "남음" : "바뀜"} · 알림 "${note}" · ${cuts.map((c) => c.note).join(" · ")}`);
    ta.value = orig;
    await api.settled(id);
  }
  // 읽지 못한 원고의 판정은 오류의 글 전체라 전화기에서는 창을 거의 다 덮는다. 창에 붙는 것은 위쪽 40%까지라, 고칠 칸과 [찍기]가 그 위에 보인다(PG-22)
  {
    const id = "11-9";
    const fig = w.document.getElementById("fig-" + id);
    const ta = fig.querySelector("textarea.src-in"), btn = ta.nextElementSibling;
    const box = (e) => { const r = e.getBoundingClientRect(); return [Math.round(r.top), Math.round(r.bottom)]; };
    Object.assign(bookFrame.style, { width: "320px", height: "568px" });
    await until(() => w.innerWidth === 320, 2000);
    ta.value = ta.value.replace("at most 2", "at most two");
    toEdge(w, btn);
    btn.click();
    await api.settled(id);
    const said = fig.querySelector("p.verdict");
    const v = box(said), t = box(ta), b = box(btn);   // 찍은 바로 뒤
    toEdge(w, btn);   // 판정 줄이 제자리에 있지 못하고 창에 붙는 자리
    const share = 1 - said.getBoundingClientRect().top / w.innerHeight;
    row("책: 오류의 글이 창의 절반을 넘어도 판정은 창의 40%까지만 붙고, 고칠 칸과 [찍기]가 그 위에 보인다", fig.classList.contains("unread")
      && v[1] - v[0] > w.innerHeight / 2 && t[0] >= box(w.document.querySelector(".runhead"))[1] && t[1] <= v[0] && b[1] <= v[0] && Math.abs(share - 0.4) < 0.01,
      `판정 ${v[1] - v[0]}px, 창 ${w.innerHeight}px · 찍은 뒤 칸 y ${t.join("–")}, [찍기] y ${b.join("–")}, 판정의 머리 y ${v[0]} · 붙었을 때 창의 ${Math.round(share * 100)}%`);
    // 다시 찍고 나서 위로 굴려 가면 단추는 창 밖이고, 긴 판정은 창 아래로 이어져 그 단추와 겹친다. 덮인 것으로 보고 창을 끌고 가면 안 된다(PG-22)
    ta.value = ta.value.replace("at most two", "at most too");
    btn.click();
    w.scrollBy({ top: btn.getBoundingClientRect().top - w.innerHeight - 90, behavior: "instant" });
    const read = w.document.elementFromPoint(100, w.innerHeight * 0.3), y = read.getBoundingClientRect().top, off = box(btn)[0];
    await api.settled(id);
    const pulled = Math.round(read.getBoundingClientRect().top - y);
    row("책: 찍고 나서 딴 곳으로 굴려 갔으면 결과가 와도 읽던 자리를 빼앗지 않는다", off >= w.innerHeight && read.isConnected && Math.abs(pulled) <= 1
      && said.textContent.includes("too"), `단추 y ${off}, 창 ${w.innerHeight}px · 읽던 자리(${read.tagName.toLowerCase()})가 움직인 거리 ${pulled}px`);
  }
  await regradeChecks(w, groups["11-7"], proofsData);
  await glanceChecks(w, groups["11-9"], proofsData);
  await refetchChecks(groups["11-7"], proofsData);
  bookFrame.remove();
  bookFrame = null;
}

// 합격을 본 뒤 틀린 답으로 다시 [답 내기]를 누르면, 단추 아래의 합격 한 줄이 여러 줄의 힌트로 바뀐다. 창의 아래 끝에서 눌러도 그 힌트가 다 보인다(PG-23)
async function regradeChecks(w, g, proofsData) {
  const id = g.plate, api = w.book, q = w.document.getElementById("fig-" + id + "-q");
  const ta = w.document.querySelector(`#fig-${id} textarea.src-in`), send = q.querySelector("button.submit"), echo = q.querySelector(".echo");
  Object.assign(bookFrame.style, { width: "390px", height: "" });
  await until(() => w.innerWidth === 390, 2000);
  ta.value = g.samples.find((s) => s.id === "모범 답안").slots[api.marks(id)[0].id].text;
  ta.nextElementSibling.click();
  await api.settled(id);
  const seen = [];
  for (const answers of [proofsData.lessons.find((x) => x.plate === id).key, { q1: "④" }]) {
    api.pick(q.id, answers);
    toEdge(w, send);
    send.click();
    await api.settled(id);
    seen.push([api.hint(id), echo.offsetHeight]);
  }
  const y = (e) => { const r = e.getBoundingClientRect(); return `${Math.round(r.top)}–${Math.round(r.bottom)}`; };
  row("책: 합격한 뒤 창의 아래 끝에서 틀린 답으로 [답 내기]를 눌러도 그 단추와, 한 줄에서 여러 줄로 늘어난 힌트가 창 안에 다 보인다",
    seen[0][0] === "pass" && seen[1][0] === "7-6" && seen[1][1] > seen[0][1] + 60 && inView(w, send) && inView(w, echo),
    `보인 문단 ${seen.map((s) => `${s[0]} ${s[1]}px`).join(", ")} · 단추 y ${y(send)} · 힌트 y ${y(echo)} (창 ${w.innerWidth}×${w.innerHeight})`);
  // 누르고 위로 옮겨 갔으면, 단추가 아직 창 안에 있어도 늘어난 힌트를 보이려고 끌고 오지 않는다(PG-24)
  api.pick(q.id, proofsData.lessons.find((x) => x.plate === id).key);
  send.click();
  await api.settled(id);
  api.pick(q.id, { q1: "④" });
  toEdge(w, send);
  w.scrollBy({ top: 150, behavior: "instant" });
  send.click();
  w.scrollBy({ top: -100, behavior: "instant" });
  const top = send.getBoundingClientRect().top;
  await api.settled(id);
  const moved = send.getBoundingClientRect().top - top;
  row("책: 연습 7 에서 [답 내기]를 누르고 위로 옮겨 갔으면, 단추가 창 안에 남아 있어도 늘어난 힌트로 끌고 오지 않는다",
    api.hint(id) === "7-6" && inView(w, send) && Math.abs(moved) <= 1 && !inView(w, echo), `단추 y ${y(send)}, 움직인 거리 ${Math.round(moved)}px · 힌트 y ${y(echo)} (창 ${w.innerWidth}×${w.innerHeight})`);
}

// 답을 낸 뒤 도판으로 굴려 올라가 있으면 [답 내기]는 창 밖이다. 결과가 와서 위의 진술이 바뀌어도 창은 보고 있던 [찍기]에 맞춘다(PG-23)
async function glanceChecks(w, g, proofsData) {
  const id = g.plate, api = w.book, q = w.document.getElementById("fig-" + id + "-q");
  const ta = w.document.querySelector(`#fig-${id} textarea.src-in`), btn = ta.nextElementSibling;
  const at = () => { const y = btn.getBoundingClientRect().top; return [Math.round(y), Math.round(y + w.scrollY)]; };
  await api.choose(id, {});   // 인쇄 상태에서 시작한다
  ta.value = g.samples.find((s) => s.id === "모범 답안").slots[api.marks(id)[0].id].text;
  btn.click();
  api.stop(id);   // 검사기를 다시 띄우게 한다. 그동안 찍고 답을 낸 뒤 굴려 올라간다
  await api.settled(id);
  btn.click();
  api.pick(q.id, proofsData.lessons.find((x) => x.plate === id).key);
  await api.submit(q.id);
  toTop(w, btn);
  const was = at(), waits = api.state(id).state;
  await api.settled(id);
  const is = at();
  row("책: 답을 내고 도판으로 굴려 올라가 있으면, 결과가 와서 위의 진술이 바뀌어도 보고 있던 [찍기]가 창의 그 자리에 있다",
    waits === "loading" && api.hint(id) === "pass" && Math.abs(is[1] - was[1]) > 20 && Math.abs(is[0] - was[0]) <= 1,
    `굴려 올라간 때 ${waits} · 창에서 y ${was[0]} → ${is[0]}, 쪽에서 ${was[1]} → ${is[1]} · 보인 문단 ${api.hint(id)}`);
}

// 연습 7 에서 검사기를 받지 못하거나 받기를 그만둔 뒤(PG-23, 결정 353): 칸의 글은 남고, [찍기]뿐 아니라 [답 내기]도 검사기를 다시 받는다. [답 내기]는
// 칸에 지금 있는 글을 묻는다: 찍은 뒤에 고쳤으면 고친 글이고, 원문 그대로면 묻지 않는다. 결과가 올 때까지 단추 아래에는 인쇄된 원문의 힌트가 아니라
// 도판의 알림이 온다. 창의 아래 끝에서 누른 [찍기]는 알림이 덮지 않고, 거기서 누른 [답 내기]와 뒤에 온 힌트는 창 안에 남는다. Safari 에는 스크롤
// 앵커가 없으므로 끄고 본다: 도판의 높이가 바뀌어도 누른 단추를 붙드는 일은 책의 스크립트가 해야 한다
async function refetchChecks(g, proofsData) {
  const id = g.plate, w = await openBook("manual=1", "ch11.html"), api = w.book;
  w.document.documentElement.style.overflowAnchor = "none";
  const fig = w.document.getElementById("fig-" + id), q = w.document.getElementById("fig-" + id + "-q");
  const ta = fig.querySelector("textarea.src-in"), btn = ta.nextElementSibling, send = q.querySelector("button.submit");
  const slot = api.marks(id)[0].id, sample = (name) => g.samples.find((s) => s.id === name), printed = ta.value;
  const draft = sample("모범 답안").slots[slot].text, edited = sample("재고 B 0개").slots[slot].text, is = sample("재고 B 0개").expected.lesson.hint;
  const echo = q.querySelector(".echo");
  const near = () => { const said = q.querySelector(".engnote"); return (echo.hidden ? "" : "힌트 ") + (said ? said.textContent : ""); };
  const real = w.fetch;
  w.fetch = (u, ...rest) => (/engine\/manifest\.json/.test(String(u)) ? Promise.reject(new TypeError("자체 검사가 막았습니다")) : real.call(w, u, ...rest));
  ta.value = draft;
  const bare = [];
  for (const width of ["390px", ""]) {   // 좁은 창에서는 알림이 세 줄이다
    bookFrame.style.width = width;
    await until(() => (w.innerWidth === 390) === Boolean(width), 2000);
    toEdge(w, btn);
    btn.click();
    await api.settled(id);
    bare.push(unnoted(w, fig, btn));
  }
  row("책: 검사기를 받지 못했다는 알림이 방금 누른 [찍기]를 덮지 않는다(좁은 창과 넓은 창)", bare.every((x) => x.ok), bare.map((x) => x.note).join(" · "));
  await api.answer(q.id, proofsData.lessons.find((x) => x.plate === id).key);
  await api.settled(id);
  const missed = near(), quits = [], again = [];
  w.fetch = real;
  for (const b of [send, btn]) {   // 받지 못한 뒤의 [답 내기]와, 그것을 그만둔 뒤의 [찍기]
    b.click();
    again.push(`${api.state(id).state} ${near()}`);
    api.stop(id);
    await api.settled(id);
    quits.push(near());
  }
  bookFrame.style.width = "390px";   // 힌트가 다섯 줄이다
  await until(() => w.innerWidth === 390, 2000);
  ta.value = edited;   // 찍지 않고 [답 내기]를 누른다
  toEdge(w, send);
  send.click();
  const asked = api.state(id).chosen[slot].text;
  again.push(`${api.state(id).state} ${near()}`);
  const early = [], watch = new w.MutationObserver(() => { if (api.state(id).state !== "proofed") early.push(near()); });   // 받는 중에서 검사 중으로 바뀔 때도 본다
  watch.observe(q, { childList: true, subtree: true, attributes: true, characterData: true });
  await api.settled(id);
  watch.disconnect();
  const loading = "loading 검사기를 받는 중입니다 (약 6MB, 처음 한 번)", quit = "받기를 그만두었습니다. 다시 누르면 다시 받습니다.";
  row("책: 연습 7 에서 검사기를 받지 못했거나 받기를 그만둔 뒤 [답 내기]를 누르면 다시 받아 칸에 있는 글로 채점하고, 결과가 올 때까지 단추 아래에 인쇄된 원문의 힌트를 보이지 않는다",
    missed === api.failedNote("engine", true) && quits.every((s) => s === quit) && again.every((s) => s === loading)
    && early.length > 0 && !early.some((s) => s.startsWith("힌트")) && asked === edited && ta.value === edited && api.state(id).state === "proofed" && api.hint(id) === is && !q.querySelector(".engnote") && !echo.hidden,
    `받지 못한 뒤 "${missed}" · 그만둔 뒤 "${quits.join('", "')}" · 누른 뒤 "${again.join('", "')}" · 기다리는 동안 "${[...new Set(early)].join('", "')}" · 물은 글 ${asked === edited ? "칸의 글" : "앞서 찍은 글"} · 도판 ${api.state(id).state}, 보인 문단 ${api.hint(id)} (기대 ${is})`);
  const y = (e) => { const r = e.getBoundingClientRect(); return `${Math.round(r.top)}–${Math.round(r.bottom)}`; };
  row("책: 창의 아래 끝에서 누른 [답 내기]로 다시 받으면 그 단추와 뒤에 온 힌트가 창 안에 다 보인다", inView(w, send) && inView(w, echo) && echo.offsetHeight > 60,
    `단추 y ${y(send)} · 힌트 y ${y(echo)} (창 ${w.innerWidth}×${w.innerHeight})`);
  // 검사 중에 그만두면 검사기를 다시 띄운다. 그동안 다시 찍고 그만둔 글도 묻지 못한 글이다
  const quitTwice = async () => {
    const seen = [];
    for (let i = 0; i < 2; i++) { btn.click(); seen.push(api.state(id).state); api.stop(id); await api.settled(id); }
    return seen.join(", ") === "checking, loading";
  };
  const left = await quitTwice(), stopped = near();
  bookFrame.style.width = "353px";   // 그만둔 알림이 꼭 한 줄이고, 표시등이 켜지면 두 줄이 되는 폭이다
  await until(() => w.innerWidth === 353, 2000);
  toTop(w, send);
  const top = () => send.getBoundingClientRect().top, tops = [top()];
  send.click();
  tops.push(top());
  row("책: 연습 7 에서 검사기를 다시 띄우는 중에 그만둔 뒤에도 [답 내기]를 누르면 칸에 있는 글을 묻고, 단추 아래에 인쇄된 원문의 힌트를 보이지 않는다",
    left && stopped === "검사를 그만두었습니다. 인쇄된 결과로 되돌렸습니다."
    && api.state(id).state === "loading" && api.state(id).chosen[slot].text === edited && near() === "검사기를 다시 띄우는 중입니다",
    `그만둔 뒤 "${stopped}" · 누른 뒤 "${api.state(id).state} ${near()}"`);
  await api.settled(id);
  tops.push(top());
  row("책: 다시 받는 [답 내기]를 누르면 도판에 알림과 띠가 생기고 결과가 와도 그 단추가 창의 그 자리에 있다", api.state(id).state === "proofed" && Math.max(...tops) - Math.min(...tops) <= 1,
    `단추 y ${tops.map((t) => Math.round(t * 10) / 10).join(" → ")} (창 ${w.innerWidth}×${w.innerHeight}, 스크롤 앵커 없이)`);
  const ready = await quitTwice();
  send.click();
  const before = api.state(id).state;
  ta.value = printed;
  send.click();
  const now = api.state(id), start = sample("시작 상태").expected.lesson.hint;
  row("책: 다시 받는 중에 칸을 원문으로 되돌리고 [답 내기]를 누르면 앞서 찍은 글을 묻던 것을 거두고 인쇄 상태로 돌아간다",
    ready && before === "loading" && now.state === "print" && now.chosen[slot].text === printed && !now.note && near() === "힌트 " && api.hint(id) === start,
    `${before} → ${now.state} · 물은 글 ${now.chosen[slot].text === printed ? "원문" : "앞서 찍은 글"} · 단추 아래 "${near()}" · 보인 문단 ${api.hint(id)} (기대 ${start})`);
}

main().catch((e) => {
  row("자체 검사가 멈췄습니다", false, String(e && e.stack ? e.stack : e));
  window.selftestResult.status = "error";
  document.getElementById("summary").textContent = "자체 검사가 멈췄습니다.";
  document.documentElement.dataset.selftest = "fail";
});
