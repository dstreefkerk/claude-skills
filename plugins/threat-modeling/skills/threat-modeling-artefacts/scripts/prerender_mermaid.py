#!/usr/bin/env python
"""Pre-render Mermaid blocks in a markdown file to PNG images.

Why: pandoc on its own embeds Mermaid blocks as fenced code, not as rendered
diagrams. To get diagrams *in* a DOCX or PDF, you need to render them
separately and embed the resulting images.

This script:

1. Finds every ```mermaid block in the input markdown.
2. Writes each block to a temp .mmd file.
3. Renders each block to a PNG via the local Mermaid CLI (`mmdc`).
4. Writes a copy of the markdown where each successfully-rendered block is
   replaced with `![Diagram N](relative/path/to/diagram.png)`. Blocks that
   could not be rendered are left as fenced code so pandoc still produces a
   readable document.

Then run `scripts/render_to_docx.py` (or `render_to_pdf.py`) on the rendered
markdown to get a DOCX / PDF with diagrams embedded as images.

## Resilience contract

The default behaviour is **graceful degradation** — the script always
produces an output markdown file and exits 0 unless something genuinely
unrecoverable happens (input missing, can't write output). Specifically:

- No Mermaid CLI (no `mmdc`, no `npx`, no Node installed): copy input
  unchanged to output, print a clear "no rendering performed" note,
  return 0. The user can run the next pipeline step (`render_to_docx.py`)
  on the output and get a document with the original fenced Mermaid blocks
  rather than diagrams.
- Mermaid CLI present but a specific block fails (browser missing,
  syntax error, transient crash): keep that block as fenced code in the
  output, log a per-block warning, continue with remaining blocks.
- All blocks fail: same — output equals input, exit 0 with a summary.

To get the old fail-fast behaviour (useful in CI), pass `--strict`.

Dependencies:
- Python 3.8+ (standard library only).
- Mermaid CLI (`mmdc`). Detected automatically; preferred order:
    1. `mmdc` on PATH.
    2. `npx -p @mermaid-js/mermaid-cli mmdc` (downloaded on first use; needs
       Node.js and a Chrome/Edge install since mermaid-cli v10+ uses
       puppeteer-core against the system browser).

Install Mermaid CLI globally if you'd rather not rely on npx-on-demand:
    npm install -g @mermaid-js/mermaid-cli

Usage:
    python prerender_mermaid.py INPUT.md [--output OUT.md] [--image-dir DIR]
                                         [--format png|svg] [--theme default|dark|forest|neutral]
                                         [--width N] [--scale N] [--strict]

The default image directory is `<output-stem>-images/` next to the output
file. Image files are named `<input-stem>-diagram-1.png`, `-2.png`, ...

Then chain with the DOCX renderer:
    python prerender_mermaid.py threat-model.md --output tm-rendered.md
    python render_to_docx.py tm-rendered.md --output threat-model.docx
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

MERMAID_BLOCK_RE = re.compile(
    r"^([ \t]*)```\s*mermaid\s*\r?\n(.*?)^\1```\s*$",
    re.MULTILINE | re.DOTALL,
)


def find_mmdc() -> list[str] | None:
    """Return the command (as a list of argv tokens) to invoke mmdc, or None.

    On Windows, `shutil.which` returns the resolved path with the right
    extension (`npx.cmd`, `mmdc.cmd`), which is what subprocess.run needs.
    """
    mmdc = shutil.which("mmdc")
    if mmdc is not None:
        return [mmdc]
    npx = shutil.which("npx")
    if npx is not None:
        return [npx, "--yes", "-p", "@mermaid-js/mermaid-cli", "mmdc"]
    return None


def diagnose_missing_mermaid_cli() -> str:
    """Build a human-readable explanation of why no Mermaid CLI could be found."""
    node = shutil.which("node")
    npm = shutil.which("npm")
    npx = shutil.which("npx")
    parts = []
    if node is None:
        parts.append("Node.js is not on PATH (looked for `node`).")
    else:
        parts.append(f"Node.js found at {node}.")
    if npm is None:
        parts.append("npm is not on PATH (looked for `npm`).")
    else:
        parts.append(f"npm found at {npm}.")
    if npx is None:
        parts.append("npx is not on PATH (looked for `npx`).")
    else:
        parts.append(f"npx found at {npx}.")
    parts.append("`mmdc` is not on PATH either, so neither the direct binary nor the npx fallback could be selected.")
    return " ".join(parts)


def render_block(
    mmdc_cmd: list[str],
    block: str,
    out_path: Path,
    fmt: str,
    theme: str,
    width: int | None,
    scale: int | None,
) -> int:
    """Render one Mermaid source string to an image at out_path.

    Returns 0 on success, non-zero on failure. Caller decides whether to
    abort (strict mode) or continue (default).
    """
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".mmd", delete=False, encoding="utf-8"
    ) as tmp:
        tmp.write(block)
        tmp_path = Path(tmp.name)
    try:
        # mmdc 11.x infers the output format from the output-file extension, so
        # `-f` is unnecessary and (combined with width/scale) causes mmdc to
        # reject the command with "too many arguments". `-w` and `-s` are
        # PNG-only — passing them for SVG output also errors. So only attach
        # them when rendering PNG.
        cmd = list(mmdc_cmd) + ["-i", str(tmp_path), "-o", str(out_path), "-t", theme]
        if fmt == "png":
            if width is not None:
                cmd.extend(["-w", str(width)])
            if scale is not None:
                cmd.extend(["-s", str(scale)])
        print(f"Rendering: {' '.join(cmd)}", file=sys.stderr)
        try:
            subprocess.run(cmd, check=True)
        except FileNotFoundError as exc:
            print(
                f"  Mermaid CLI command not executable ({exc}). "
                "If this is the npx fallback path, check that node and npx are installed.",
                file=sys.stderr,
            )
            return 1
        except subprocess.CalledProcessError as exc:
            print(
                f"  mmdc exited {exc.returncode} for this block. Common causes: "
                "no Chrome/Edge install for puppeteer-core, network error fetching mermaid-cli, "
                "or syntactically invalid Mermaid (try `python scripts/validate_mermaid.py` "
                "but note that the static lint misses grammar-level errors).",
                file=sys.stderr,
            )
            return exc.returncode
    finally:
        try:
            tmp_path.unlink()
        except OSError:
            pass
    return 0


def _copy_input_to_output(input_md: Path, output_md: Path) -> None:
    output_md.write_text(input_md.read_text(encoding="utf-8"), encoding="utf-8")


def _stamp_png_dpi(path: Path, dpi: int) -> None:
    """Re-save a PNG with explicit DPI metadata.

    Without DPI, pandoc computes a 97-inch natural width (96 DPI default), which
    forces Word to aggressively downsample on display. Stamping a sensible DPI
    keeps the natural size in a printable range and gives Word a smaller
    downsample factor — sharper on-screen rendering.

    Fails silently if Pillow is unavailable or the file isn't a PNG; the caller
    falls back to the un-stamped image which still renders, just with worse
    on-screen sharpness in Word.
    """
    try:
        from PIL import Image
    except ImportError:
        return
    try:
        with Image.open(path) as img:
            img.save(path, format="PNG", dpi=(dpi, dpi))
    except Exception:
        # Worst case: we leave the file as it was. Not fatal.
        return


# Raw OOXML to insert before / after a landscape diagram. Pandoc's `=openxml`
# raw block lets us hand the bytes directly to the DOCX writer; non-DOCX
# writers drop the block.
#
# Each <w:p> with a <w:sectPr> in pPr ends the current section with those
# section properties. So:
#   - The "portrait" block ends the section that PRECEDES it (the body of
#     the document so far) as portrait.
#   - The "landscape" block ends the section that contains the diagram (the
#     paragraph between the two blocks) as landscape.
#   - The implicit body-level sectPr at the end of the document then makes
#     the section AFTER the diagram portrait again.
#
# Page size values use OOXML twentieths-of-a-point (twips): 1 inch = 1440 twips.
# A4 is 11906 x 16838 twips (210mm x 297mm). Margins are 1440 twips (1 inch).
SECTION_BREAK_PORTRAIT_OOXML = (
    '```{=openxml}\n'
    '<w:p xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
    '<w:pPr><w:sectPr>'
    '<w:pgSz w:w="11906" w:h="16838"/>'
    '<w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" '
    'w:header="708" w:footer="708" w:gutter="0"/>'
    '</w:sectPr></w:pPr></w:p>\n'
    '```'
)
SECTION_BREAK_LANDSCAPE_OOXML = (
    '```{=openxml}\n'
    '<w:p xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
    '<w:pPr><w:sectPr>'
    '<w:pgSz w:w="16838" w:h="11906" w:orient="landscape"/>'
    '<w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" '
    'w:header="708" w:footer="708" w:gutter="0"/>'
    '</w:sectPr></w:pPr></w:p>\n'
    '```'
)


def _build_replacement(
    idx: int,
    indent: str,
    image_ref: str,
    landscape: bool,
    image_width: str | None,
) -> str:
    """Build the markdown replacement for a Mermaid block.

    image_ref is the path the markdown reference will use, e.g. "tm-images/foo.png".

    Note on width attributes: pandoc's DOCX writer silently clamps explicit
    {width=...} attributes to the body section's usable width (typically about
    5.83 inches), so an inline width hint doesn't push an image wider than that
    even if a landscape section follows. The reliable way to make the image
    9 inches wide on a landscape DOCX page is to post-process the .docx after
    pandoc — `render_to_docx.py --image-width 9in` does this by rewriting
    wp:extent directly. The pandoc PDF writer behaves differently: it honours
    the width attribute but lets the image overflow if the value exceeds the
    page text-width, sometimes dropping it entirely. So we only emit a width
    attribute when the user explicitly passes --image-width.
    """
    if image_width:
        img_md = f"{indent}![Diagram {idx}]({image_ref}){{width={image_width}}}"
    else:
        img_md = f"{indent}![Diagram {idx}]({image_ref})"

    if not landscape:
        return img_md

    # Surround the image with section breaks. The 'before' break closes the
    # preceding portrait section; the 'after' break closes the landscape
    # section that contains the image. Pandoc drops `=openxml` raw blocks
    # when generating non-DOCX outputs (PDF, HTML), so the same markdown
    # also renders cleanly in those formats — just without the section
    # orientation change.
    return (
        f"{indent}{SECTION_BREAK_PORTRAIT_OOXML}\n\n"
        f"{img_md}\n\n"
        f"{indent}{SECTION_BREAK_LANDSCAPE_OOXML}"
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Pre-render Mermaid blocks in a markdown file to PNG/SVG images."
    )
    parser.add_argument("input", help="Input markdown file")
    parser.add_argument(
        "--output",
        default=None,
        help="Output markdown file with image references in place of Mermaid blocks. "
             "Defaults to <input-stem>-rendered<input-suffix>.",
    )
    parser.add_argument(
        "--image-dir",
        default=None,
        help="Directory to write image files. Defaults to <output-stem>-images/ "
             "next to the output file.",
    )
    parser.add_argument(
        "--format",
        default="png",
        choices=["png", "svg"],
        help=(
            "Output image format. Default: png at high resolution (--width 3200 --scale 2) "
            "which downsamples sharply at Word's typical column widths. "
            "SVG is also supported and produces a smaller, vector image, but pandoc's "
            "DOCX writer needs `rsvg-convert` (from librsvg) installed to embed SVG in "
            "Word documents — without it, the SVG is dropped silently from the .docx. "
            "Use --format svg only if rsvg-convert is available on PATH, or if your "
            "downstream target is PDF (where pandoc handles SVG via the PDF engine) "
            "or HTML (where browsers render SVG natively)."
        ),
    )
    parser.add_argument(
        "--theme",
        default="default",
        choices=["default", "dark", "forest", "neutral"],
        help="Mermaid theme. Default: default.",
    )
    parser.add_argument(
        "--width",
        type=int,
        default=3200,
        help=(
            "Image width in pixels (PNG only — SVG is vector and ignores this). "
            "Default: 3200. The previous default of 1600 produced blurry text after "
            "Word downsampled the image to fit a typical page width; 3200 gives Word "
            "enough source pixels to render sharply."
        ),
    )
    parser.add_argument(
        "--scale",
        type=int,
        default=2,
        help=(
            "Image scale factor (PNG only). Default: 2. Multiplies the effective DPI of "
            "the rendered PNG. Combined with --width 3200, this produces roughly 6400 "
            "effective pixels wide — sharp even at high Word zoom levels."
        ),
    )
    parser.add_argument(
        "--landscape",
        action="store_true",
        help=(
            "Wrap each diagram in a landscape section (DOCX only). Inserts raw OOXML "
            "section breaks before and after the image so the diagram sits on its own "
            "landscape page. Recommended for wide DFDs — gives the image ~9.7\" of "
            "horizontal space instead of ~6.5\", so Word doesn't have to shrink it as "
            "aggressively and on-screen rendering stays sharp. Has no effect on PDF or "
            "HTML targets (pandoc drops the openxml raw blocks for non-DOCX outputs)."
        ),
    )
    parser.add_argument(
        "--image-width",
        default=None,
        help=(
            "Explicit display width attached to each image reference (e.g. '9in', "
            "'24cm', '90%'). Overrides Word's auto-fit. When --landscape is set, "
            "defaults to '9in' (a good fit for A4 / US-Letter landscape minus 1\" "
            "margins). When not set and not landscape, pandoc auto-fits to column "
            "width."
        ),
    )
    parser.add_argument(
        "--png-dpi",
        type=int,
        default=300,
        help=(
            "DPI metadata to stamp into the rendered PNG (PNG only). Default: 300. "
            "mmdc writes PNGs without DPI metadata, which makes pandoc compute a "
            "97-inch natural size that Word then aggressively downsamples on display. "
            "Stamping a sensible DPI (300 = print quality) brings the natural size "
            "down to a printable range and reduces Word's downsample factor."
        ),
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Fail-fast: exit non-zero if Mermaid CLI is missing or any block fails to render. "
             "Default is graceful — copy input to output unchanged when no CLI is available, "
             "and leave failed blocks as fenced code while continuing on the rest.",
    )
    args = parser.parse_args()

    input_md = Path(args.input)
    if not input_md.exists():
        print(f"ERROR: input file not found: {input_md}", file=sys.stderr)
        return 2

    output_md = (
        Path(args.output)
        if args.output
        else input_md.with_name(input_md.stem + "-rendered" + input_md.suffix)
    )

    # Ensure the output directory exists before we try to write into it.
    output_md.parent.mkdir(parents=True, exist_ok=True)

    mmdc_cmd = find_mmdc()
    if mmdc_cmd is None:
        diagnosis = diagnose_missing_mermaid_cli()
        if args.strict:
            print(
                "ERROR: no Mermaid CLI found and --strict requested.\n"
                f"  {diagnosis}\n"
                "  Install one of:\n"
                "    npm install -g @mermaid-js/mermaid-cli   (recommended; puts `mmdc` on PATH)\n"
                "    npx -p @mermaid-js/mermaid-cli mmdc      (on-demand; needs Node + npx)\n"
                "  Mermaid CLI v10+ also needs a Chrome or Edge install for headless rendering.",
                file=sys.stderr,
            )
            return 1
        # Graceful: copy input to output unchanged so the chain can continue with
        # Mermaid blocks left as fenced code in the final DOCX / PDF.
        print(
            "INFO: no Mermaid CLI available. Copying input to output unchanged. "
            "The resulting DOCX / PDF will show Mermaid blocks as fenced code rather than diagrams.\n"
            f"  Reason: {diagnosis}\n"
            "  To embed diagrams, install Mermaid CLI (`npm install -g @mermaid-js/mermaid-cli`) "
            "and re-run this script.",
            file=sys.stderr,
        )
        _copy_input_to_output(input_md, output_md)
        print(str(output_md))
        return 0

    print(f"INFO: using Mermaid CLI: {' '.join(mmdc_cmd)}", file=sys.stderr)

    text = input_md.read_text(encoding="utf-8")
    blocks = list(MERMAID_BLOCK_RE.finditer(text))
    if not blocks:
        print(f"INFO: no Mermaid blocks found in {input_md}. Writing input unchanged.", file=sys.stderr)
        _copy_input_to_output(input_md, output_md)
        print(str(output_md))
        return 0

    print(f"INFO: found {len(blocks)} Mermaid block(s) in {input_md}.", file=sys.stderr)

    image_dir = (
        Path(args.image_dir)
        if args.image_dir
        else output_md.with_name(output_md.stem + "-images")
    )
    image_dir.mkdir(parents=True, exist_ok=True)

    # Phase 1 — try to render each block. Record per-block outcomes so we can
    # substitute selectively without aborting the whole pipeline on the first
    # failure (unless --strict was requested).
    ext = "svg" if args.format == "svg" else "png"
    try:
        rel_image_dir = image_dir.relative_to(output_md.parent).as_posix()
    except ValueError:
        # image_dir is not under output_md.parent. Use an absolute path with
        # forward slashes — pandoc accepts that on Windows too.
        rel_image_dir = image_dir.as_posix()

    replacements: list[str | None] = []
    rendered_count = 0
    failed_indices: list[int] = []

    # Don't emit an implicit width attribute when --landscape is set. Reasons:
    #   - For DOCX, pandoc silently clamps any explicit width to the body
    #     section's usable width (~5.83"), so the attribute can't make the
    #     image wider — `render_to_docx.py --image-width 9in` does that via
    #     post-processing of wp:extent.
    #   - For PDF, pandoc HONOURS width=9in but the resulting `\includegraphics`
    #     overflows the portrait textwidth (6.5") and either logs an overfull
    #     hbox warning or drops the image. Leaving the attribute off lets
    #     pandoc auto-fit to textwidth — sensible default for PDF output.
    # If the user genuinely wants an explicit width hint baked into the
    # markdown (e.g. for HTML rendering), --image-width still does that.
    effective_image_width = args.image_width

    for idx, m in enumerate(blocks, start=1):
        indent = m.group(1)
        body = m.group(2)
        img_path = image_dir / f"{input_md.stem}-diagram-{idx}.{ext}"
        rc = render_block(mmdc_cmd, body, img_path, args.format, args.theme, args.width, args.scale)
        if rc == 0:
            # Stamp DPI metadata on PNGs so pandoc embeds them at a sensible natural
            # size rather than a 97-inch monster that Word has to shrink for display.
            if ext == "png":
                _stamp_png_dpi(img_path, args.png_dpi)
            image_ref = f"{rel_image_dir}/{input_md.stem}-diagram-{idx}.{ext}"
            replacements.append(
                _build_replacement(idx, indent, image_ref, args.landscape, effective_image_width)
            )
            rendered_count += 1
        else:
            if args.strict:
                print(
                    f"ERROR: block {idx} failed to render and --strict was set. Aborting.",
                    file=sys.stderr,
                )
                return rc
            print(
                f"WARN: block {idx} failed to render — leaving as fenced Mermaid code in output.",
                file=sys.stderr,
            )
            replacements.append(None)
            failed_indices.append(idx)

    # Phase 2 — substitute replacements into the source. A None replacement
    # means keep the original fenced block intact.
    counter = [0]

    def _replace(match: re.Match[str]) -> str:
        counter[0] += 1
        repl = replacements[counter[0] - 1]
        if repl is None:
            return match.group(0)
        return repl

    rendered = MERMAID_BLOCK_RE.sub(_replace, text)
    output_md.write_text(rendered, encoding="utf-8")

    print(
        f"OK: wrote {output_md} — rendered {rendered_count}/{len(blocks)} Mermaid block(s) as images.",
        file=sys.stderr,
    )
    if failed_indices:
        print(
            f"WARN: {len(failed_indices)} block(s) left as fenced code (indices: {failed_indices}). "
            "Run with --strict to fail on these instead.",
            file=sys.stderr,
        )
    print(f"OK: images in {image_dir}/", file=sys.stderr)
    print(str(output_md))
    return 0


if __name__ == "__main__":
    sys.exit(main())
