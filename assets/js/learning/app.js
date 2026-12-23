(() => {
  const CATALOG = window.LEARNING_CATALOG;
  const PY_BASE = new URL("py/", window.location.href).href;
  const WORKER_URL = "../assets/js/learning/worker.js?v=20261223"; // bump with the ?v= in the HTML
  const RUN_TIMEOUT_MS = 10000;
  const BENCH_TIMEOUT_MS = 60000;

  const $ = (id) => document.getElementById(id);
  const el = (tag, attrs = {}, ...children) => {
    const node = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (k === "class") node.className = v;
      else node.setAttribute(k, v);
    }
    for (const c of children) node.append(c);
    return node;
  };

  const runBtn = $("lr-run");
  const benchBtn = $("lr-bench");
  const statusEl = $("lr-status");
  const resultsEl = $("lr-results");
  const seedEl = $("lr-seed");

  let current = null;
  const drafts = new Map(); // in-memory only: survives switching algorithms, not reloads

  /* ---------- editor (CodeMirror, plain textarea as fallback) ---------- */

  const textarea = $("lr-code");
  let editor;
  if (window.CodeMirror) {
    const cm = CodeMirror.fromTextArea(textarea, {
      mode: "python",
      lineNumbers: true,
      indentUnit: 4,
      tabSize: 4,
      indentWithTabs: false,
      viewportMargin: Infinity,
      extraKeys: {
        Tab: (c) =>
          c.somethingSelected()
            ? c.indentSelection("add")
            : c.replaceSelection("    ", "end"),
        "Shift-Tab": (c) => c.indentSelection("subtract"),
        "Ctrl-Enter": () => runTests(),
        "Cmd-Enter": () => runTests(),
      },
    });
    editor = { get: () => cm.getValue(), set: (v) => cm.setValue(v), refresh: () => cm.refresh() };
  } else {
    textarea.classList.add("lr-plain-editor");
    textarea.addEventListener("keydown", (e) => {
      if (e.key === "Tab") {
        e.preventDefault();
        textarea.setRangeText("    ", textarea.selectionStart, textarea.selectionEnd, "end");
      } else if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) {
        e.preventDefault();
        runTests();
      }
    });
    editor = { get: () => textarea.value, set: (v) => (textarea.value = v), refresh: () => {} };
  }

  /* ---------- worker ---------- */

  let worker = null;
  let readyPromise = null;
  let nextId = 1;
  let booted = false; // boot progress is only shown on the first load, not after a restart
  const pending = new Map();

  function startWorker() {
    worker = new Worker(WORKER_URL);
    readyPromise = new Promise((resolve, reject) => {
      worker.onmessage = ({ data }) => {
        if (data.type === "status") return booted || setStatus(data.text);
        if (data.type === "ready") return resolve();
        if (data.type === "fatal") return reject(new Error(data.message));
        const job = pending.get(data.id);
        if (!job) return;
        if (data.type === "progress") return job.onProgress?.(data.data);
        pending.delete(data.id);
        clearTimeout(job.timer);
        if (data.type === "result") job.resolve(data.data);
        else job.reject(new Error(data.message));
      };
      worker.onerror = (e) => reject(new Error(e.message || "Worker failed"));
    });
    readyPromise.catch(() => {});
    worker.postMessage({ type: "init", pyBase: PY_BASE, files: window.LEARNING_PY_FILES });
  }

  // Python is only downloaded when it is first needed (first Run / Measure click)
  function ensureWorker() {
    if (!worker) {
      startWorker();
      readyPromise.then(
        () => (booted = true),
        () => {
          worker.terminate(); // let the next click retry
          worker = null;
        }
      );
    }
    return readyPromise;
  }

  function restartWorker() {
    worker.terminate();
    for (const job of pending.values()) clearTimeout(job.timer);
    pending.clear();
    startWorker();
  }

  async function call(type, payload, timeoutMs, onProgress) {
    await ensureWorker();
    const id = nextId++;
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => {
        pending.delete(id);
        restartWorker();
        reject(new Error("timeout"));
      }, timeoutMs);
      pending.set(id, { resolve, reject, timer, onProgress });
      worker.postMessage({ type, id, ...payload });
    });
  }

  /* ---------- UI helpers ---------- */

  function setStatus(text, kind) {
    statusEl.textContent = text;
    if (kind) statusEl.dataset.kind = kind;
    else delete statusEl.dataset.kind;
  }

  function setBusy(btn, busy) {
    if (busy) {
      btn.dataset.label = btn.textContent.trim();
      btn.textContent = btn.dataset.busy;
    } else if (btn.dataset.label) {
      btn.textContent = btn.dataset.label;
    }
    btn.classList.toggle("is-loading", busy);
    runBtn.disabled = busy;
    benchBtn.disabled = busy;
  }

  function seed() {
    const v = seedEl.value.trim();
    return /^\d+$/.test(v) ? Number(v) : null;
  }

  /* ---------- navigation ---------- */

  // Same markup as the Learning tab on the main page: category label + a row of boxes
  function renderNav() {
    const nav = $("lr-nav");
    const groups = new Map();
    for (const a of CATALOG) {
      if (!groups.has(a.category)) groups.set(a.category, []);
      groups.get(a.category).push(a);
    }
    for (const [category, algos] of groups) {
      const boxes = el("ul", { class: "algo-boxes" });
      for (const a of algos) {
        const link = el("a", { href: `?algo=${a.id}`, class: "algo-box", "data-algo": a.id }, a.title);
        link.addEventListener("click", (e) => {
          if (e.metaKey || e.ctrlKey || e.shiftKey) return; // let "open in new tab" work
          e.preventDefault();
          if (current?.id === a.id) return;
          select(a.id, true);
          document.querySelector(".lr-main").scrollIntoView({ behavior: "smooth" });
        });
        boxes.append(el("li", {}, link));
      }
      nav.append(el("div", { class: "algo-group" }, el("p", { class: "learning-cat" }, category), boxes));
    }
  }

  // id = null (or unknown) shows only the algorithm list, as on the landing view
  function select(id, push) {
    const algo = CATALOG.find((a) => a.id === id) || null;
    if (current) drafts.set(current.id, editor.get());
    current = algo;

    document.querySelectorAll(".algo-box").forEach((a) => {
      if (algo && a.dataset.algo === algo.id) a.setAttribute("aria-current", "page");
      else a.removeAttribute("aria-current");
    });
    if (push) {
      const url = new URL(window.location.href);
      if (algo) url.searchParams.set("algo", algo.id);
      else url.searchParams.delete("algo");
      window.history.pushState({}, "", url);
    }
    const article = document.querySelector(".lr-main");
    article.hidden = !algo;
    if (!algo) {
      document.title = "Learning — see4pablo";
      return;
    }

    $("lr-category").textContent = algo.category;
    $("lr-title").textContent = algo.title;
    $("lr-summary").textContent = algo.summary;
    $("lr-time").textContent = algo.time;
    $("lr-space").textContent = algo.space;
    $("lr-pseudo").textContent = algo.pseudocode;
    $("lr-hints").replaceChildren(...algo.hints.map((h) => el("li", {}, h)));
    document.querySelectorAll(".lr-reveal").forEach((d) => (d.open = false));
    $("lr-solution").textContent = "Loading…";
    $("lr-solution-box").dataset.loaded = "";
    editor.set(drafts.get(algo.id) ?? algo.template);
    editor.refresh(); // CodeMirror cannot measure itself while hidden
    resultsEl.replaceChildren();
    if (booted) setStatus("Ready.");
    document.title = `${algo.title} — Learning — see4pablo`;
  }

  // back/forward between the list and the algorithms
  window.addEventListener("popstate", () => {
    select(new URLSearchParams(window.location.search).get("algo"), false);
  });

  $("lr-solution-box").addEventListener("toggle", async (e) => {
    const box = e.currentTarget;
    if (!box.open || box.dataset.loaded) return;
    box.dataset.loaded = "1";
    const id = current.id;
    try {
      const res = await fetch(`${PY_BASE}algos/${id}.py`);
      const text = await res.text();
      const m = text.match(/# --- solution ---\n([\s\S]*?)# --- end solution ---/);
      if (current.id === id) $("lr-solution").textContent = m ? m[1].trim() : "Not found.";
    } catch {
      box.dataset.loaded = "";
      $("lr-solution").textContent = "Could not load the solution.";
    }
  });

  /* ---------- results ---------- */

  function cell(text, cls) {
    return el("td", cls ? { class: cls } : {}, text);
  }

  function renderTests(r) {
    const nodes = [];
    if (r.error) {
      nodes.push(el("pre", { class: "lr-code-block lr-error" }, r.error));
    } else {
      const rows = r.cases.map((c) =>
        el(
          "tr",
          { class: c.ok ? "is-ok" : "is-fail" },
          cell(c.ok ? "✓" : "✗", "lr-mark"),
          cell(c.kind),
          cell(c.input, "lr-mono"),
          cell(c.expected, "lr-mono"),
          cell(c.got, "lr-mono"),
          cell(c.msg, "lr-msg")
        )
      );
      if (r.random_hidden) {
        const td = el("td", { colspan: "6" }, `+ ${r.random_hidden} random cases passed`);
        rows.push(el("tr", { class: "is-ok lr-more" }, td));
      }
      const head = el(
        "tr",
        {},
        ...["", "Case", "Input", "Expected", "Got", ""].map((h) => el("th", { scope: "col" }, h))
      );
      nodes.push(
        el("div", { class: "table-scroll" },
          el("table", { class: "lr-table" }, el("thead", {}, head), el("tbody", {}, ...rows)))
      );
    }
    if (r.stdout) {
      nodes.push(el("p", { class: "lr-sub" }, "Your prints (stdout)"));
      nodes.push(el("pre", { class: "lr-code-block lr-stdout" }, r.stdout));
    }
    resultsEl.replaceChildren(...nodes);
  }

  function fmtTime(t) {
    return t < 0.001 ? `${(t * 1e6).toFixed(0)} µs` : t < 1 ? `${(t * 1000).toFixed(1)} ms` : `${t.toFixed(2)} s`;
  }

  function renderBench(points, final) {
    const rows = points.map((p, i) => {
      const prev = points[i - 1];
      const ratio = prev ? `×${(p.t / prev.t).toFixed(2)} for ×${(p.n / prev.n).toFixed(0)} n` : "";
      return el("tr", {}, cell(p.n.toLocaleString("en-US"), "lr-mono"), cell(fmtTime(p.t), "lr-mono"), cell(ratio, "lr-msg"));
    });
    const head = el("tr", {}, ...["n", "Time", "Growth"].map((h) => el("th", { scope: "col" }, h)));
    const nodes = [
      el("div", { class: "table-scroll" },
        el("table", { class: "lr-table lr-bench" }, el("thead", {}, head), el("tbody", {}, ...rows))),
    ];
    if (final?.note) nodes.push(el("p", { class: "meta-row lr-note" }, final.note));
    if (final) {
      nodes.push(
        el("p", { class: "meta-row lr-note" },
          "Timing in the browser is noisy: treat the exponent as a rough estimate (n log n usually shows as ≈ n^1.1–1.3).")
      );
    }
    resultsEl.replaceChildren(...nodes);
  }

  /* ---------- actions ---------- */

  async function runTests() {
    if (runBtn.disabled) return;
    setBusy(runBtn, true);
    try {
      await ensureWorker();
      setStatus("Running tests…");
      const r = await call("run", { algo: current.id, code: editor.get(), seed: seed() }, RUN_TIMEOUT_MS);
      renderTests(r);
      if (r.error) setStatus("Your code raised an error before the tests could run.", "err");
      else if (r.passed === r.total) setStatus(`All ${r.total} tests passed (seed ${r.seed}).`, "ok");
      else setStatus(`${r.passed}/${r.total} tests passed (seed ${r.seed} — set it above to reproduce).`, "err");
    } catch (err) {
      resultsEl.replaceChildren();
      setStatus(
        err.message === "timeout"
          ? `Timed out after ${RUN_TIMEOUT_MS / 1000}s: probably an infinite loop. Python was restarted.`
          : booted
            ? `Error: ${err.message}`
            : `Could not load Python: ${err.message}`,
        "err"
      );
    } finally {
      setBusy(runBtn, false);
    }
  }

  async function measure() {
    if (benchBtn.disabled) return;
    setBusy(benchBtn, true);
    resultsEl.replaceChildren();
    const points = [];
    try {
      await ensureWorker();
      setStatus("Checking correctness, then timing increasing input sizes…");
      const r = await call(
        "bench",
        { algo: current.id, code: editor.get(), seed: seed() },
        BENCH_TIMEOUT_MS,
        (p) => {
          points.push(p);
          setStatus(`Measured n = ${p.n.toLocaleString("en-US")}…`);
          renderBench(points, null);
        }
      );
      if (r.points.length) renderBench(r.points, r);
      else if (r.note) resultsEl.replaceChildren(el("p", { class: "meta-row lr-note" }, r.note));
      setStatus(`Expected ${r.expected}. ${r.verdict}`, r.kind === "ok" ? "ok" : "err");
    } catch (err) {
      setStatus(
        err.message === "timeout"
          ? "Timed out: much slower than expected, or an infinite loop. Python was restarted."
          : `Error: ${err.message}`,
        "err"
      );
    } finally {
      setBusy(benchBtn, false);
    }
  }

  runBtn.addEventListener("click", runTests);
  benchBtn.addEventListener("click", measure);
  $("lr-reset").addEventListener("click", () => {
    if (editor.get() !== current.template && !window.confirm("Discard your code for this algorithm?")) return;
    editor.set(current.template);
    drafts.delete(current.id);
  });

  /* ---------- boot ---------- */

  renderNav();
  select(new URLSearchParams(window.location.search).get("algo"), false);
})();
