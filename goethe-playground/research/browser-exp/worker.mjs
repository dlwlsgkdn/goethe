// 실험용 모듈 워커. Pyodide 를 jsDelivr CDN 에서 불러와 goethe.py 를 수정 없이 실행한다.
const BASE = "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/";
let pyodide = null;
let runCli = null;

async function init() {
  const t0 = performance.now();
  const { loadPyodide } = await import(BASE + "pyodide.mjs");
  const t1 = performance.now();
  const lines = [];
  pyodide = await loadPyodide({
    indexURL: BASE,
    stdout: (s) => lines.push(s),
    stderr: (s) => lines.push(s),
  });
  const t2 = performance.now();
  const ver = pyodide.runPython("import sys; sys.version");
  const res = performance.getEntriesByType("resource").map((e) => ({
    name: e.name.split("/").pop(),
    transferSize: e.transferSize,
    encodedBodySize: e.encodedBodySize,
    decodedBodySize: e.decodedBodySize,
    duration: Math.round(e.duration),
  }));
  return {
    importMs: Math.round(t1 - t0),
    loadPyodideMs: Math.round(t2 - t1),
    totalMs: Math.round(t2 - t0),
    pyodideVersion: pyodide.version,
    pythonVersion: ver,
    resources: res,
    crossOriginIsolated: self.crossOriginIsolated,
    hasSAB: typeof SharedArrayBuffer !== "undefined",
  };
}

self.onmessage = async (ev) => {
  const { id, cmd, payload } = ev.data;
  try {
    let result;
    if (cmd === "init") {
      result = await init();
    } else if (cmd === "fs") {
      pyodide.FS.mkdirTree("/work");
      pyodide.FS.mkdirTree("/exp");
      for (const [name, text] of Object.entries(payload.work)) {
        pyodide.FS.writeFile("/work/" + name, text, { encoding: "utf8" });
      }
      pyodide.FS.writeFile("/exp/runner.py", payload.runner, { encoding: "utf8" });
      pyodide.runPython("import sys; sys.path.insert(0, '/exp')");
      runCli = pyodide.pyimport("runner").run_cli;
      result = pyodide.FS.readdir("/work");
    } else if (cmd === "run") {
      const t = performance.now();
      const r = JSON.parse(runCli("/work", pyodide.toPy(payload.argv)));
      r.wallMs = Math.round(performance.now() - t);
      result = r;
    } else if (cmd === "readFile") {
      result = pyodide.FS.readFile(payload.path, { encoding: "utf8" });
    } else if (cmd === "py") {
      const t = performance.now();
      const v = pyodide.runPython(payload.code);
      result = { value: v === undefined ? null : String(v), ms: Math.round(performance.now() - t) };
    } else if (cmd === "setInterruptBuffer") {
      pyodide.setInterruptBuffer(payload.buf);
      result = true;
    }
    self.postMessage({ id, ok: true, result });
  } catch (e) {
    self.postMessage({ id, ok: false, error: String(e && e.message ? e.message : e).slice(-600) });
  }
};
