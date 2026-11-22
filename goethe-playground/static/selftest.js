// 작업실 0 의 자체 검사. selftest.html 의 머리 주석을 보십시오.
//
// 견주는 기준은 빌드가 네이티브 CLI 로 찍어 frames.json 에 실은 출력이다. 이 스크립트에는 검사기의
// 출력을 해석하는 규칙이 없다. 글자열이 같은지, 화면에 무엇이 떴는지만 본다.

const params = new URLSearchParams(location.search);
const LONG = params.has("long");
const items = [];
window.selftestResult = { status: "running", items };

function row(name, ok, detail) {
  items.push({ name, ok, detail });
  const tr = document.createElement("tr");
  const a = document.createElement("td"); a.textContent = name;
  const b = document.createElement("td"); b.className = "r" + (ok ? "" : " fail"); b.textContent = ok ? "통과" : "실패";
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

async function openWorkshop() {
  const f = document.createElement("iframe");
  f.title = "작업실";
  f.src = "workshop.html?selftest=1";
  document.getElementById("frame-box").append(f);
  await new Promise((res) => f.addEventListener("load", res, { once: true }));
  const w = f.contentWindow;
  await w.workshop.started;
  return w;
}

const proofs = (w) => [...w.document.querySelectorAll("#runs pre.out")];

async function main() {
  const [manifest, frames, examples, expected] = await Promise.all([
    getJSON("engine/manifest.json"), getJSON("engine/frames.json"), getJSON("engine/examples.json"), getJSON("lab/expected.json"),
  ]);
  const w = await openWorkshop();
  const api = w.workshop;
  const t0 = performance.now();
  const info = await api.ready();
  row("판: Pyodide와 Python", info.pyodideVersion === manifest.pyodide.version && info.pythonVersion === manifest.pyodide.python,
    `Pyodide ${info.pyodideVersion} (manifest ${manifest.pyodide.version}), Python ${info.pythonVersion} (manifest ${manifest.pyodide.python}), 준비 ${Math.round(performance.now() - t0)}ms`);

  // 완료 조건 1: 틀 셋의 견본에서 교정지의 textContent 가 네이티브 CLI 의 출력과 같다.
  for (const frame of frames.frames) {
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
  {
    const machine = frames.frames.find((f) => f.id === "machine");
    const cases = [
      ["빈 기능 파일", "order", "place-order", (files) => { files.feature.text = ""; return files; }],
      ["엔티티 이름 바꾸기", "machine", "approval", () => api.sampleFiles("machine", "approval", machine.cannot.find((x) => x.id === "entity-name").edits)],
      ["범위의 어휘에 없는 필드", "order", "place-order", () => api.sampleFiles("order", "place-order", frames.pitfalls.find((p) => p.id === "world-unknown-field").case.edits)],
    ];
    for (const [name, fid, sid, make] of cases) {
      api.selectFrame(fid, sid);
      api.loadFiles(make(api.sampleFiles(fid, sid)));
      const r = await api.print();
      const text = w.document.body.innerText;
      const notes = w.document.getElementById("notes");
      const ok = !text.includes("Traceback") && !notes.hidden && notes.textContent.includes("조판자 주") && notes.textContent.includes("멈췄습니다");
      row(`멈춤: ${name}`, ok, r.run && r.run.crash ? `${r.run.crash.exception} (${r.run.crash.function}) · ${notes.textContent.slice(0, 120)}` : JSON.stringify(r).slice(0, 200));
    }
  }

  // 완료 조건 2: 세 파일을 들이면 들어오고, 내려받은 파일은 들인 파일과 바이트까지 같다.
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
    const res = await api.importFiles(given);
    const back = api.downloadEntries();
    const same = (a, b) => a.length === b.length && a.every((x, i) => x === b[i]);
    const byName = Object.fromEntries(back.map((e) => [e.name, e.bytes]));
    const okBytes = same(byName[sample.names.vocab] || [], vocab) && same(byName[sample.names.world] || [], withBom) && same(byName[sample.names.feature] || [], feature);
    row("들이기와 내려받기: 바이트가 같다 (CRLF, BOM 포함)", okBytes && res.took.length === 3 && res.skipped.length === 1,
      `들인 것 ${res.took.join(", ")} · 가려 넣지 못한 것 ${res.skipped.join(", ")}`);
    const r = await api.print();
    row("들인 원고의 check 가 견본과 같다", r.run && r.run.stdout === sample.expected.check.stdout, r.run ? firstDiff(r.run.stdout, sample.expected.check.stdout) || "같음" : JSON.stringify(r));
  }

  // [직전 판과 견주기]: 데모의 6번(늦은 승인을 무시하도록 바꾼 변경본)과 같은 diff 가 나온다.
  {
    api.selectFrame("order", "place-order");
    await api.print();
    w.document.getElementById("f-feature").value = examples.files["place_order_v2.goethe"];
    w.document.getElementById("f-feature").dispatchEvent(new Event("input"));
    const r = await api.compare();
    const demo = expected.steps.find((s) => s.argv[0] === "diff");
    const tail = (s) => s.split("\n").slice(1).join("\n");
    row("직전 판과 견주기: 데모의 diff 와 같다 (첫 줄의 파일 이름 빼고)", r.run && tail(r.run.stdout) === tail(demo.stdout) && r.run.exit === demo.exit,
      r.run ? firstDiff(tail(r.run.stdout), tail(demo.stdout)) || `종료 ${r.run.exit}` : JSON.stringify(r));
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
    const six = [{ file: "world", old: "  order o3: A x 2\n", new: "  order o3: A x 2\n  order o4: A x 1\n  order o5: A x 1\n  order o6: A x 1\n" }];
    api.selectFrame("order", "place-order");
    api.loadFiles(api.sampleFiles("order", "place-order", six));
    let t = performance.now();
    let r = await api.print();
    row("주문 6개 범위: 검사기의 상한 메시지로 끝난다", r.run && r.run.exit === 1 && r.run.stdout.includes(`상태 상한 ${frames.maxStates}개`),
      r.run ? `${Math.round(performance.now() - t)}ms · ${r.run.stdout.split("\n").find((l) => l.includes("상태 상한")) || ""}` : JSON.stringify(r));
    api.setMaxStates(200000);
    t = performance.now();
    r = await api.print();
    const cutMs = performance.now() - t;
    const d = r.detail || {};
    row("상한 20만: 30초에 끊긴다", r.error === "cut" && d.cut === "timeout" && d.visibleMs >= 30000 && d.visibleMs < 33000,
      `끊김 ${d.cut || "없음"} · 보이는 시간 ${Math.round(d.visibleMs || 0)}ms · 벽시계 ${Math.round(cutMs)}ms`);
    api.setMaxStates(frames.maxStates);
    api.selectFrame("order", "place-order");
    r = await api.print();
    const wait = r.timing ? r.timing.startedAt - r.timing.submittedAt : NaN;
    row("끊긴 뒤 다음 작업이 1.5초 안에 받아진다", wait <= 1500 && r.run && r.run.exit === 0, `제출부터 시작까지 ${Math.round(wait)}ms`);
  } else {
    row("30초 감시 장치", true, "건너뜀 (?long=1 로 엽니다)");
  }

  const ok = items.every((i) => i.ok);
  window.selftestResult.status = ok ? "pass" : "fail";
  document.getElementById("summary").textContent = ok ? `모두 통과했습니다 (${items.length}개).` : `실패 ${items.filter((i) => !i.ok).length}개 / ${items.length}개.`;
  document.documentElement.dataset.selftest = ok ? "pass" : "fail";
}

main().catch((e) => {
  row("자체 검사가 멈췄습니다", false, String(e && e.stack ? e.stack : e));
  window.selftestResult.status = "error";
  document.getElementById("summary").textContent = "자체 검사가 멈췄습니다.";
  document.documentElement.dataset.selftest = "fail";
});
