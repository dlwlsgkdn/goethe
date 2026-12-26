// 작업실과 책의 모듈 워커 (설계 4절). 0단계 실험 페이지의 site/lab/worker.js 에서 왔다.
//
// Pyodide 를 manifest 가 적은 주소(press/versions.json 에서 온 것)에서 받고, 같은 출처의 엔진
// (goethe.<해시>.py.txt 와 검사기 패키지 goethe_lang/<모듈>.<해시>.py.txt)과 격리 실행 층
// (press/runner.py.txt)을 MEMFS 의 /engine 에 써서 검사기를 고치지 않고 돌린다.
// 워커는 호출 사이에 상태를 갖지 않는다. 작업 하나 = 폴더 하나다.
// 결과를 해석하지 않는다. 격리 실행 층이 goethe.run() 의 결과와 goethe.render() 의 글을 담아 준 것을
// 그대로 돌려줄 뿐이다(2단계, PG-03).
//
// 확장자를 .mjs 가 아니라 .js 로 둔 것은 python3 -m http.server 가 판과 기계에 따라 .mjs 에
// 자바스크립트 MIME 을 주지 않을 수 있어서다(0단계의 기록). 모듈 워커인 것은 같다.
//
// 요청  {id, cmd: "init", indexURL, engineURL, engineSha256, packageFiles: [{path, url, sha256}], runnerURL, runnerSha256,
//        pressFiles: [{path, url, sha256}]}
//       packageFiles 의 path 는 /engine 아래의 자리다(예: goethe_lang/cli.py).
//       pressFiles 는 책이 주는 press 의 모듈(slots.py, typeset.py, grade.py)이고 /engine 에 그 이름으로 쓴다(PG-05c).
//       작업실은 주지 않는다. 빌드가 같은 파일을 site/engine/press/ 에 싣는다(설계 4절 "싣는 법").
//       {id, cmd: "job", files: {이름: 글}, argvs: [[명령, 인자…], …], count: {feature, world} | null}
//       files 의 이름은 '<이름>' 이거나 하위 폴더 하나 아래의 '<폴더>/<이름>' 이다(press/runner.py 의 _check_name). 작업실의
//       [직전 판과 견주기]와 교정 내역이 직전 판(쇄)의 세 파일을 그 폴더에 따로 싣는다(PG-08a). 워커는 이름을 가리지 않고
//       격리 실행 층에 넘긴다. 받을 수 없는 이름이면 작업이 {ok: false} 로 끝난다.
//       {id, cmd: "plate", plate, slots: {자리 id: 값}, expect: 조건 | null, quiz: {문항: 답} | null}
//       책의 살아 있는 도판(PG-05c). plate 는 site/engine/plates.json 의 도판 정의다. 자리를 원문에 적용하고 check 를
//       돌리고 도판을 다시 짓는 일은 모두 파이썬의 press/slots.py 의 plate_request 가 한다(설계 3.5절). 워커는 넘길 뿐이다.
//       quiz 는 자리와 문항이 함께 있는 연습(연습 7, 9)의 문항의 답이다. 채점에 들어간다(PG-18).
// 응답  {id, ok: true, result} | {id, ok: false, error}
//       job 은 시작할 때 {id, started: true} 를, 명령이 하나 끝날 때마다 {id, progress: {i, run}} 을 먼저 보낸다.
//       questions 는 변이 하나를 끝낼 때마다 {id, progress: {i, mutant: {command, done, total, target, change}}} 도
//       보낸다(goethe.run 의 progress, G7). 파이썬이 도는 동안 보내므로 쪽은 작업이 끝나기 전에 받는다.
//       run 은 {argv, exit, stdout, stderr, result, crash, ms} 다(press/runner.py 의 run).
//       plate 는 시작할 때 {id, started: true} 를, 명령 하나가 끝날 때마다 {id, progress: {i, run: {exit, ms}}} 를, questions 의
//       변이 하나가 끝날 때마다 {id, progress: {i, mutant}} 를 보낸다(PG-18. 책의 감시 장치가 진전으로 센다). 결과는
//       {runs, html: {table, verdict, outside, perror, proof[, prior]}, struck, grade, ms[, lesson]} 다.
//       count 를 주면 마지막 명령이 종료 0 일 때 questions 가 만들 변이의 수를 result.mutants 로 돌려준다.

let py = null;
let runner = null;
let slots = null;
let hasPress = false;

const ms = (a, b) => Math.round((b - a) * 10) / 10;

async function sha256Hex(buf) {
  const d = new Uint8Array(await crypto.subtle.digest("SHA-256", buf));
  return Array.from(d, (b) => b.toString(16).padStart(2, "0")).join("");
}

async function fetchChecked(url, sha) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(`${url} 을(를) 받지 못했습니다 (HTTP ${r.status})`);
  const buf = await r.arrayBuffer();
  const got = await sha256Hex(buf);
  if (got !== sha) throw new Error(`${url} 의 해시가 manifest 와 다릅니다 (받은 것 ${got.slice(0, 12)}, manifest ${sha.slice(0, 12)})`);
  return new Uint8Array(buf);
}

async function init(req) {
  const t0 = performance.now();
  const { loadPyodide } = await import(req.indexURL + "pyodide.mjs");
  py = await loadPyodide({ indexURL: req.indexURL });
  const t1 = performance.now();
  const pkg = req.packageFiles || [];
  for (const f of pkg) {
    if (!/^[A-Za-z_][A-Za-z0-9_]*\/[A-Za-z_][A-Za-z0-9_]*\.py$/.test(f.path)) {
      throw new Error(`검사기 패키지의 파일 자리가 올바르지 않습니다: ${f.path}`);
    }
  }
  const press = req.pressFiles || [];
  for (const f of press) {
    if (!/^[a-z_][a-z0-9_]*\.py$/.test(f.path) || f.path === "runner.py" || f.path === "goethe.py") {
      throw new Error(`press 의 파일 자리가 올바르지 않습니다: ${f.path}`);
    }
  }
  const [engine, runnerBytes, ...rest] = await Promise.all([
    fetchChecked(req.engineURL, req.engineSha256),
    fetchChecked(req.runnerURL, req.runnerSha256),
    ...pkg.map((f) => fetchChecked(f.url, f.sha256)),
    ...press.map((f) => fetchChecked(f.url, f.sha256)),
  ]);
  const pkgBytes = rest.slice(0, pkg.length);
  const pressBytes = rest.slice(pkg.length);
  py.FS.mkdirTree("/engine");
  py.FS.mkdirTree("/run");
  py.FS.writeFile("/engine/goethe.py", engine);
  pkg.forEach((f, i) => {
    py.FS.mkdirTree("/engine/" + f.path.split("/")[0]);
    py.FS.writeFile("/engine/" + f.path, pkgBytes[i]);
  });
  py.FS.writeFile("/engine/runner.py", runnerBytes);
  press.forEach((f, i) => py.FS.writeFile("/engine/" + f.path, pressBytes[i]));
  hasPress = press.length > 0;
  py.runPython("import sys; sys.path.insert(0, '/engine')");
  runner = py.pyimport("runner");
  const importMs = runner.prepare("/engine");
  const info = JSON.parse(py.runPython(
    "import json, sys; json.dumps({'python': sys.version.split()[0], 'dontWriteBytecode': sys.dont_write_bytecode})"));
  return {
    pyodideVersion: py.version,
    pythonVersion: info.python,
    dontWriteBytecode: info.dontWriteBytecode,
    loadPyodideMs: ms(t0, t1),
    importGoetheMs: importMs,
    totalMs: ms(t0, performance.now()),
  };
}

// 책의 도판 하나(PG-05c). 자리 적용, check, 조판, 채점은 모두 파이썬의 plate_request 가 한다.
function plate(id, req) {
  if (!hasPress) throw new Error("이 워커는 press 의 모듈을 싣지 않았습니다");
  if (!slots) slots = py.pyimport("slots");
  self.postMessage({ id, started: true });
  const onProgress = (text) => { self.postMessage({ id, progress: JSON.parse(text) }); };
  return JSON.parse(slots.plate_request(JSON.stringify({ plate: req.plate, slots: req.slots || {}, expect: req.expect || null, quiz: req.quiz || null }),
    "/run", onProgress));
}

function job(id, req) {
  self.postMessage({ id, started: true });
  const dir = runner.open_job(JSON.stringify(req.files));
  const runs = [];
  let mutants = null;
  try {
    for (let i = 0; i < req.argvs.length; i++) {
      const onMutant = (text) => { self.postMessage({ id, progress: { i, mutant: JSON.parse(text) } }); };
      const r = JSON.parse(runner.run(dir, JSON.stringify(req.argvs[i]), onMutant));
      runs.push(r);
      self.postMessage({ id, progress: { i, run: r } });
    }
    if (req.count && runs.length && runs[runs.length - 1].exit === 0) {
      const n = runner.mutant_count(dir, req.count.feature, req.count.world);
      mutants = n === undefined ? null : n;
    }
  } finally {
    runner.close_job(dir);
  }
  return { runs, mutants };
}

self.onmessage = async (ev) => {
  const { id, cmd } = ev.data;
  try {
    let result;
    if (cmd === "init") result = await init(ev.data);
    else if (cmd === "job") result = job(id, ev.data);
    else if (cmd === "plate") result = plate(id, ev.data);
    else throw new Error("모르는 요청입니다: " + cmd);
    self.postMessage({ id, ok: true, result });
  } catch (e) {
    const msg = String(e && e.message ? e.message : e);
    self.postMessage({ id, ok: false, error: msg.length > 1200 ? "…" + msg.slice(-1200) : msg });
  }
};
