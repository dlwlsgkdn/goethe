// 실험 페이지의 모듈 워커. 0단계의 것이고, 1단계에서 static/worker.mjs 로 옮겨 간다.
//
// Pyodide 를 manifest 가 적은 주소(press/versions.json 에서 온 것)에서 받고, 같은 출처의 엔진
// (goethe.<해시>.py.txt)과 runner 를 MEMFS 의 /engine 에 써서 goethe.py 를 고치지 않고 돌린다.
// 확장자를 .mjs 가 아니라 .js 로 둔 것은 python3 -m http.server 가 판과 기계에 따라 .mjs 에
// 자바스크립트 MIME 을 주지 않을 수 있어서다. 모듈 워커인 것은 같다.
//
// 요청  {id, cmd: "init", indexURL, engineURL, engineSha256, packageFiles: [{path, url, sha256}], runnerURL}
//       packageFiles 는 검사기 패키지 goethe_lang/ 의 모듈들이다(goethe-lang C-02 부터). path 는 /engine 아래의 자리다.
//       {id, cmd: "job", files: {이름: 글}, argvs: [[명령, 인자…], …]}
// 응답  {id, ok: true, result} | {id, ok: false, error}
//       job 은 명령이 하나 끝날 때마다 {id, progress: {i, …}} 를 먼저 보낸다.

let py = null;
let runner = null;

const ms = (a, b) => Math.round((b - a) * 10) / 10;

async function sha256Hex(buf) {
  const d = new Uint8Array(await crypto.subtle.digest("SHA-256", buf));
  return Array.from(d, (b) => b.toString(16).padStart(2, "0")).join("");
}

async function fetchOk(url) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(`${url} 를 받지 못했습니다 (HTTP ${r.status})`);
  return r;
}

async function init(req) {
  const t0 = performance.now();
  const { loadPyodide } = await import(req.indexURL + "pyodide.mjs");
  const t1 = performance.now();
  py = await loadPyodide({ indexURL: req.indexURL });
  const t2 = performance.now();

  const pkg = req.packageFiles || [];
  for (const f of pkg) {
    if (!/^[A-Za-z_][A-Za-z0-9_]*\/[A-Za-z_][A-Za-z0-9_]*\.py$/.test(f.path)) {
      throw new Error(`검사기 패키지의 파일 자리가 올바르지 않습니다: ${f.path}`);
    }
  }
  const [engineBuf, runnerText, ...pkgBufs] = await Promise.all([
    fetchOk(req.engineURL).then((r) => r.arrayBuffer()),
    fetchOk(req.runnerURL).then((r) => r.text()),
    ...pkg.map((f) => fetchOk(f.url).then((r) => r.arrayBuffer())),
  ]);
  const engineSha = await sha256Hex(engineBuf);
  if (engineSha !== req.engineSha256) {
    throw new Error(`엔진 파일의 해시가 manifest 와 다릅니다 (받은 것 ${engineSha.slice(0, 12)}, manifest ${req.engineSha256.slice(0, 12)})`);
  }
  for (let i = 0; i < pkg.length; i++) {
    const got = await sha256Hex(pkgBufs[i]);
    if (got !== pkg[i].sha256) {
      throw new Error(`${pkg[i].path} 의 해시가 manifest 와 다릅니다 (받은 것 ${got.slice(0, 12)}, manifest ${pkg[i].sha256.slice(0, 12)})`);
    }
  }
  py.FS.mkdirTree("/engine");
  py.FS.mkdirTree("/run");
  py.FS.writeFile("/engine/goethe.py", new Uint8Array(engineBuf));
  pkg.forEach((f, i) => {
    py.FS.mkdirTree("/engine/" + f.path.split("/")[0]);
    py.FS.writeFile("/engine/" + f.path, new Uint8Array(pkgBufs[i]));
  });
  py.FS.writeFile("/engine/runner.py", runnerText, { encoding: "utf8" });
  py.runPython("import sys; sys.path.insert(0, '/engine')");
  runner = py.pyimport("runner");
  const t3 = performance.now();
  const importGoetheMs = runner.prepare("/engine");
  const t4 = performance.now();

  const versions = JSON.parse(py.runPython(
    "import json, sys; json.dumps({'python': sys.version, 'platform': sys.platform, 'dontWriteBytecode': sys.dont_write_bytecode})"));
  return {
    importPyodideMjsMs: ms(t0, t1),
    loadPyodideMs: ms(t1, t2),
    engineFetchWriteMs: ms(t2, t3),
    importGoetheMs: ms(t3, t4),
    importGoethePyMs: importGoetheMs,
    totalMs: ms(t0, t4),
    pyodideVersion: py.version,
    pythonVersion: versions.python,
    platform: versions.platform,
    dontWriteBytecode: versions.dontWriteBytecode,
    engineSha256: engineSha,
    crossOriginIsolated: self.crossOriginIsolated,
    resources: resourceEntries(),
  };
}

function resourceEntries() {
  return performance.getEntriesByType("resource").map((e) => ({
    name: e.name,
    initiatorType: e.initiatorType,
    transferSize: e.transferSize,
    encodedBodySize: e.encodedBodySize,
    decodedBodySize: e.decodedBodySize,
    durationMs: Math.round(e.duration),
  }));
}

function job(id, req) {
  const t0 = performance.now();
  const dir = runner.open_job(JSON.stringify(req.files));
  const runs = [];
  for (let i = 0; i < req.argvs.length; i++) {
    const t = performance.now();
    const r = JSON.parse(runner.run(dir, JSON.stringify(req.argvs[i])));
    r.wallMs = ms(t, performance.now());
    r.i = i;
    runs.push(r);
    self.postMessage({ id, progress: r });
  }
  const leftFiles = JSON.parse(runner.close_job(dir));
  return { dir, runs, leftFiles, totalMs: ms(t0, performance.now()) };
}

self.onmessage = async (ev) => {
  const { id, cmd } = ev.data;
  try {
    let result;
    if (cmd === "init") result = await init(ev.data);
    else if (cmd === "job") result = job(id, ev.data);
    else throw new Error("모르는 요청입니다: " + cmd);
    self.postMessage({ id, ok: true, result });
  } catch (e) {
    const msg = String(e && e.message ? e.message : e);
    self.postMessage({ id, ok: false, error: msg.length > 1200 ? "…" + msg.slice(-1200) : msg });
  }
};
