# Reference — capability detection

Markdown and CSV outputs work everywhere with no tooling. Anything richer (DOCX, PDF, XLSX) needs either an installed agent skill or Python with the right libraries on the host. This reference is the runtime probe and the fallback algorithm.

## The probe — run this before any rendered-output deliverable

Run these checks **in order** and stop at the first one that succeeds for the format you need.

### 1. Inspect `available_skills`

The agent's session lists installed skills. Look for these names:

| Format needed | Agent skill name to look for |
|---|---|
| DOCX | `docx` |
| PDF | `pdf` |
| XLSX | `xlsx` |
| PPTX (for exec-summary as slides) | `pptx` |

If the relevant skill is listed, prefer it. Reasons: it produces the cleanest output, it routes through the platform's sanctioned pipeline, and it doesn't require local tooling.

### 2. Probe Python

Run:
```bash
python --version
```

On Windows, the canonical command is `python`. On macOS and Linux it is usually `python3`, occasionally `python`. Try `python` first; if it errors, try `python3`.

If either succeeds (and reports a 3.x version), Python is available and the bundled scripts under `scripts/` can be used.

### 3. Probe pandoc (DOCX or PDF)

Run:
```bash
pandoc --version
```

If pandoc is installed and reports a version, `scripts/render_to_docx.py` and `scripts/render_to_pdf.py` can be used.

For PDF specifically, pandoc also needs a PDF engine — typically `xelatex` (TeX Live, MiKTeX) or `wkhtmltopdf`. Check by running `pandoc --list-output-formats` and confirming `pdf` is in the output. If pandoc is present but no PDF engine is available, the `render_to_pdf.py` script reports the missing dependency and exits non-zero.

### 4. Probe openpyxl (XLSX)

Run:
```bash
python -c "import openpyxl; print(openpyxl.__version__)"
```

If this prints a version, `scripts/render_to_xlsx.py` can be used.

### 5. Fall back to markdown / CSV

If none of the above succeeded for the format requested, produce markdown and CSV. Tell the user briefly what wasn't available:

> *"Produced markdown only — DOCX rendering wasn't available in this environment (neither the `docx` agent skill nor pandoc was found). To render to DOCX later, you can install pandoc and re-run `scripts/render_to_docx.py` against the markdown file."*

## Format-by-format decision

### DOCX

1. Is `docx` in `available_skills`? Use the agent skill.
2. Is Python + pandoc available? Use `scripts/render_to_docx.py`.
3. Otherwise: markdown only. Note this to the user.

### PDF

1. Is `pdf` in `available_skills`? Use the agent skill.
2. Is Python + pandoc + a PDF engine available? Use `scripts/render_to_pdf.py`.
3. Otherwise: markdown only. Note this to the user.

### XLSX

1. Is `xlsx` in `available_skills`? Use the agent skill.
2. Is Python + openpyxl available? Use `scripts/render_to_xlsx.py`.
3. Otherwise: CSV only. Note this to the user.

### Mermaid lint

1. Is Python available? Use `scripts/validate_mermaid.py`.
2. Otherwise: agent does an inline regex check (balanced fences, recognised diagram type).
3. Skipping lint is acceptable when the agent has good visual confirmation (e.g. user is going to preview the markdown immediately).

### Mermaid → image (for DOCX / PDF embedding)

Pandoc embeds Mermaid blocks as fenced code, not rendered diagrams. If the user wants the *diagram* inside their Word doc or PDF rather than the raw source, the agent pre-renders the Mermaid block to an image and substitutes an image reference before pandoc runs.

Workflow when going to DOCX or PDF and the user wants diagrams:
```
python scripts/prerender_mermaid.py input.md --output input-rendered.md
python scripts/render_to_docx.py input-rendered.md --output output.docx
```

**The chain is designed to degrade gracefully.** You can run it without checking dependencies in advance — the scripts handle missing tooling themselves:

| Tooling state | What `prerender_mermaid.py` does | Final DOCX/PDF contains |
|---|---|---|
| `mmdc` on PATH (global install) | Renders each block via the local binary. | Diagrams as images. |
| `npx` on PATH (Node available, no global mmdc) | Falls back to `npx -p @mermaid-js/mermaid-cli mmdc`. First run downloads ~50MB, subsequent runs are cached. | Diagrams as images. |
| Neither `mmdc` nor `npx` (no Node at all) | Copies input to output unchanged, prints a clear "no rendering performed" note, exits 0. | Mermaid blocks as fenced code. |
| `mmdc` present but a specific block fails (browser missing, syntax error, transient crash) | Leaves that block as fenced code, continues with remaining blocks, exits 0 with a per-block warning. | Some blocks as images, failed ones as fenced code. |

Pass `--strict` to `prerender_mermaid.py` if you need the old fail-fast behaviour (useful in CI where you want to know if Mermaid rendering broke).

### Image format trade-off (PNG vs SVG)

`prerender_mermaid.py --format` defaults to **PNG at high resolution** (`--width 3200 --scale 2`, producing ~6400 effective pixels wide). The reason: pandoc's DOCX writer needs `rsvg-convert` (from librsvg) to embed SVG into a .docx — without it, the SVG is silently dropped from the document. PNG always embeds cleanly.

Use `--format svg` when:
- The target is **PDF** (pandoc handles SVG via the PDF engine — xelatex, wkhtmltopdf, etc.).
- The target is **HTML** (browsers render SVG natively).
- The target is **DOCX and `rsvg-convert` is installed** (then SVG embeds as a vector that Word 2016+ renders sharply at any zoom).

If a user reports blurry diagrams in their Word doc:
1. Confirm `--format png` was used (the default).
2. If `--width` and `--scale` were overridden lower, push them back to at least `--width 3200 --scale 2`.
3. As a higher-fidelity alternative, suggest `winget install GNOME.LibRSVG` (or the equivalent for their OS) and switching to `--format svg`.

### Mermaid filter in pandoc (alternative)

`mermaid-filter` is an npm-installable pandoc filter that does the prerender-and-embed step inside pandoc. `render_to_docx.py` and `render_to_pdf.py` both accept `--mermaid` to enable it. Practical caveats:

- On Windows, `mermaid-filter` is installed as a `.cmd` shim, and pandoc's `-F` lookup doesn't honour PATHEXT. The render scripts resolve via `shutil.which` (which does honour PATHEXT) and pass the full path with extension to pandoc. Without this, pandoc errors with "Error running filter mermaid-filter".
- If `mermaid-filter` is not installed at all, the render scripts emit a `WARN` and continue without the filter — the resulting DOCX has Mermaid blocks as fenced code. The script still exits 0.
- The `prerender_mermaid.py` + `render_to_docx.py` chain is the more-explicit alternative and gives better control over output resolution and format.

### Threat-ID lint

1. Is Python available? Use `scripts/threat_id_check.py`.
2. Otherwise: agent does an inline check (regex for IDs, cross-reference between TM doc / register / criteria).
3. Skipping lint is acceptable for one-off deliverables; required for engagement-level deliverables.

## What "available_skills" actually means

In Claude Code and Claude.ai, the running agent has access to a list of installed skills via the system message and the available-skills enumeration. The agent inspects this list at decision time.

Pseudocode:

```python
def have_agent_skill(name):
    return name in available_skills

def have_python():
    return shutil.which("python") is not None or shutil.which("python3") is not None

def have_pandoc():
    return shutil.which("pandoc") is not None

def have_openpyxl():
    try:
        import openpyxl  # noqa
        return True
    except ImportError:
        return False
```

The agent doesn't literally run that code — it inspects the environment using the available tools (Bash for command probing, the system context for skill enumeration). The pseudocode shows the intent.

## On Windows specifically

Windows users typically have `python` but not `python3`. The bundled scripts use `#!/usr/bin/env python` for cross-platform compatibility, but on Windows the user invokes them as `python scripts/foo.py` rather than `./scripts/foo.py`.

If running on Windows in PowerShell, also note:
- Paths use backslashes (`C:\Users\...`). The scripts accept forward slashes too.
- `python --version` works; `python3 --version` typically doesn't.
- Pandoc on Windows is usually installed via Chocolatey, winget, or the standalone installer. Confirm `pandoc.exe` is on PATH.

## On macOS / Linux specifically

- `python3 --version` is the canonical probe.
- Pandoc is in Homebrew, apt, dnf, pacman repos.
- PDF rendering typically uses xelatex from TeX Live or MacTeX.

## What to tell the user

When the capability path used isn't the highest one, tell the user briefly:

- *"Produced DOCX via the `docx` agent skill."* — happy path.
- *"Produced DOCX via pandoc; the `docx` agent skill wasn't available."* — second-choice path used.
- *"Produced markdown only; DOCX rendering wasn't available in this environment. To convert later: install pandoc and run `pandoc your-file.md -o your-file.docx`."* — floor.

Keep the note to one sentence. The user doesn't need a full diagnostic — they need to know what they got and how to upgrade if they want.

## See also

- Scripts directory: `scripts/`.
- Per-format reference: `threat-model-document.md` (DOCX), `risk-register.md` (XLSX), `executive-summary.md` (DOCX/PDF).
- Skill probing in general: the agent skill's own documentation, e.g. `/mnt/skills/public/docx/SKILL.md` in Claude.ai when present.
