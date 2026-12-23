/* Runs Python (Pyodide) off the main thread so user code can never freeze the page.
 * The page terminates and recreates this worker when a run takes too long. */

const PYODIDE_URL = "https://cdn.jsdelivr.net/pyodide/v0.27.5/full/";

importScripts(PYODIDE_URL + "pyodide.js");

let pyodidePromise = null;

function status(text) {
  self.postMessage({ type: "status", text });
}

async function boot(pyBase, files) {
  status("Loading Python in the browser (first time can take a few seconds)…");
  const pyodide = await loadPyodide({ indexURL: PYODIDE_URL });
  status("Loading tests…");
  pyodide.FS.mkdirTree("/learning/algos");
  await Promise.all(
    files.map(async (path) => {
      const res = await fetch(pyBase + path, { cache: "no-cache" });
      if (!res.ok) throw new Error(`Could not load ${path} (${res.status})`);
      pyodide.FS.writeFile(`/learning/${path}`, await res.text());
    })
  );
  pyodide.runPython(`
import sys
sys.path.insert(0, "/learning")
import harness
`);
  return pyodide;
}

self.onmessage = async (event) => {
  const msg = event.data;
  if (msg.type === "init") {
    pyodidePromise = boot(msg.pyBase, msg.files);
    try {
      await pyodidePromise;
      self.postMessage({ type: "ready" });
    } catch (err) {
      self.postMessage({ type: "fatal", message: err.message || String(err) });
    }
    return;
  }

  const { id } = msg;
  try {
    const pyodide = await pyodidePromise;
    const harness = pyodide.pyimport("harness");
    let json;
    if (msg.type === "run") {
      json = harness.run_tests_json(msg.algo, msg.code, msg.seed ?? null);
    } else if (msg.type === "bench") {
      const progress = (s) =>
        self.postMessage({ type: "progress", id, data: JSON.parse(s) });
      json = harness.measure_json(msg.algo, msg.code, msg.seed ?? null, progress);
    } else {
      throw new Error(`Unknown message type ${msg.type}`);
    }
    harness.destroy();
    self.postMessage({ type: "result", id, data: JSON.parse(json) });
  } catch (err) {
    self.postMessage({ type: "error", id, message: err.message || String(err) });
  }
};
