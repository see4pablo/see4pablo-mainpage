# see4pablo — mainpage

Static personal site for [dev.see4pablo.cl](https://dev.see4pablo.cl): curriculum, tools, and downloads.

Built for **GitHub Pages** (no server required).

## Local preview

With Nix (recommended):

```bash
nix-shell
serve          # http://localhost:8080 — optional: serve 9000
```

Or without Nix, from this folder:

```bash
python -m http.server 8080
```

Then visit `http://localhost:8080`. You can also open `index.html` directly in a browser.

## GitHub Pages

1. Create a GitHub repo and push this project.
2. Settings → Pages → Deploy from branch `master` (or `main`), folder `/` (root).
3. Optional custom domain: set `dev.see4pablo.cl` in Pages and put the same name in the `CNAME` file.
4. At NIC Chile, point DNS to GitHub Pages (A/AAAA or CNAME as GitHub documents).

Future subdomain idea (separate site or Pages project): `music.see4pablo.cl`.

## SheetQuery downloads

Place release zips here (not committed until you add them):

| File | Platform |
|------|----------|
| `downloads/SheetQuery-windows.zip` | Windows package from SheetQuery `build_windows_exe.py` |
| `downloads/SheetQuery-macos.zip` | macOS package (when available) |

The `/sheetquery/` page links to those paths. Until a file exists, the button stays disabled in the UI once you wire real URLs—or replace the `href`s when you publish a [GitHub Release](https://docs.github.com/en/repositories/releasing-projects-on-github) and point the buttons there instead.

## Learning

`/learning/` is an interview-prep page: pick an algorithm, recall it (summary, complexity, hints, pseudocode, reference solution behind toggles), write it in Python and run it in the browser.

- Python runs in Pyodide inside a Web Worker (`assets/js/learning/worker.js`), so an infinite loop only costs a timeout and a restart.
- **Run tests**: fixed edge cases + random cases compared against the reference (the seed is shown so a failure can be reproduced).
- **Measure complexity**: times growing input sizes, fits the log-log slope and compares it with the expected complexity.

Add an algorithm:

1. `learning/py/algos/<id>.py` — tests, generators and the reference solution between `# --- solution ---` markers (see the docstring at the top of `learning/py/harness.py`).
2. An entry with the same `id` in `assets/js/learning/catalog.js` (summary, hints, pseudocode, starter template).
3. Check every reference passes its own tests: `python learning/py/harness.py --self-test` (add `--bench` to also time them).

## Cache busting

GitHub Pages lets browsers cache CSS/JS for up to 4 hours, while HTML is refreshed after 10 minutes. A new HTML page with an old cached script breaks the page, so every local CSS/JS URL carries a version: `styles.css?v=20261223`.

**When you change any file under `assets/`, bump the version** everywhere it appears (all HTML pages plus `WORKER_URL` in `assets/js/learning/app.js`):

```bash
grep -rl '?v=20261223' --include=*.html --include=*.js . | xargs sed -i 's/?v=20261223/?v=NEWVERSION/g'
```

## Content

- Curriculum copy in `index.html` is a **placeholder** until you drop in your real CV.
- English only for the public CV, as requested.
