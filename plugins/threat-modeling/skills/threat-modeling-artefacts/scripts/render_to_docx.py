#!/usr/bin/env python
"""Render a markdown file to DOCX via pandoc.

Optional fallback used when no `docx` agent skill is available.

Usage:
    python render_to_docx.py INPUT.md [--output OUTPUT.docx] [--reference-doc REFERENCE.docx]

Dependencies: pandoc. Install via:
    Windows : winget install --id JohnMacFarlane.Pandoc
    macOS   : brew install pandoc
    Linux   : sudo apt install pandoc  (or your distro's equivalent)

For Mermaid diagram rendering inline, additionally install `mermaid-filter`:
    npm install -g mermaid-filter
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path


EMU_PER_INCH = 914400
EMU_PER_CM = 360000
EMU_PER_MM = 36000
EMU_PER_PT = 12700  # 1 inch = 72pt


def check_dependencies() -> int:
    if shutil.which("pandoc") is None:
        print(
            "ERROR: pandoc not found on PATH.\n"
            "  Install: https://pandoc.org/installing.html\n"
            "  Then ensure `pandoc --version` works in your shell.",
            file=sys.stderr,
        )
        return 1
    return 0


def parse_width_to_emu(value: str) -> int:
    """Convert a CSS-style length ('9in', '24cm', '180mm', '500pt') to OOXML EMU.

    Used by --image-width. Pandoc's DOCX writer silently clamps explicit image
    widths to its computed page maximum (typically ~5.83 inches), so post-
    processing the wp:extent in document.xml is the only way to push an image
    wider than that — e.g. when it sits in a landscape section.
    """
    s = value.strip().lower()
    for suffix, factor in [
        ('in', EMU_PER_INCH), ('"', EMU_PER_INCH),
        ('cm', EMU_PER_CM),
        ('mm', EMU_PER_MM),
        ('pt', EMU_PER_PT),
    ]:
        if s.endswith(suffix):
            try:
                return int(round(float(s[: -len(suffix)].strip()) * factor))
            except ValueError as exc:
                raise ValueError(f"could not parse number in {value!r}: {exc}") from exc
    raise ValueError(
        f"unrecognised width unit in {value!r}; use in, cm, mm, or pt "
        "(e.g. '9in', '24cm', '180mm', '500pt')"
    )


def resize_images_in_docx(docx_path: Path, target_width_emu: int) -> int:
    """Rewrite every image's wp:extent (and a:ext) in word/document.xml.

    Each rewrite preserves the image's aspect ratio. This is intentionally
    blunt: it resizes every image in the document. For artefacts produced by
    this skill that's the right behaviour — the only embedded images are
    pre-rendered Mermaid diagrams and we want them all sized to fit the
    landscape page. If the user has mixed image sources and wants different
    sizes, run pandoc without --image-width and resize selectively in Word.
    """
    if not docx_path.exists():
        print(f"ERROR: cannot resize images — {docx_path} not found.", file=sys.stderr)
        return 2
    try:
        with zipfile.ZipFile(docx_path, "r") as zin:
            contents = {n: zin.read(n) for n in zin.namelist()}
    except zipfile.BadZipFile as exc:
        print(f"ERROR: {docx_path} is not a valid DOCX (zip): {exc}", file=sys.stderr)
        return 2

    doc_xml_key = "word/document.xml"
    if doc_xml_key not in contents:
        print(
            f"ERROR: {docx_path} has no word/document.xml — is this actually a DOCX?",
            file=sys.stderr,
        )
        return 2
    xml = contents[doc_xml_key].decode("utf-8")

    rewrites = 0

    def _resize(tag: str, match: re.Match[str]) -> str:
        nonlocal rewrites
        cx = int(match.group(1))
        cy = int(match.group(2))
        ratio = (cy / cx) if cx else 1.0
        new_cx = target_width_emu
        new_cy = int(round(target_width_emu * ratio))
        rewrites += 1
        return f'<{tag} cx="{new_cx}" cy="{new_cy}"'

    xml = re.sub(
        r'<wp:extent\s+cx="(\d+)"\s+cy="(\d+)"',
        lambda m: _resize("wp:extent", m),
        xml,
    )
    # The inner a:ext mirrors wp:extent inside the drawing element; keeping it
    # in sync prevents Word from showing a different size than pandoc set.
    xml = re.sub(
        r'<a:ext\s+cx="(\d+)"\s+cy="(\d+)"',
        lambda m: _resize("a:ext", m),
        xml,
    )

    if rewrites == 0:
        print(
            f"INFO: --image-width was set but {docx_path} contains no images. Nothing to resize.",
            file=sys.stderr,
        )
        return 0

    contents[doc_xml_key] = xml.encode("utf-8")
    with zipfile.ZipFile(docx_path, "w", zipfile.ZIP_DEFLATED) as zout:
        for name, data in contents.items():
            zout.writestr(name, data)
    print(
        f"OK: resized {rewrites} image extent(s) in {docx_path} to "
        f"{target_width_emu / EMU_PER_INCH:.2f}\" wide.",
        file=sys.stderr,
    )
    return 0


def render(
    input_md: Path,
    output_docx: Path,
    reference_doc: Path | None,
    use_mermaid_filter: bool,
) -> int:
    cmd: list[str] = ["pandoc", str(input_md), "-o", str(output_docx)]
    if reference_doc is not None:
        cmd.extend(["--reference-doc", str(reference_doc)])
    if use_mermaid_filter:
        # Resolve via shutil.which so we hand pandoc the absolute path. On
        # Windows the entry point is mermaid-filter.cmd; pandoc's -F lookup
        # doesn't honour PATHEXT and so fails on the bare name. shutil.which
        # honours PATHEXT and returns the full path with extension, which
        # pandoc accepts. Also probes the explicit .cmd as a belt-and-braces
        # fallback for shells with unusual PATHEXT values.
        filter_exec = (
            shutil.which("mermaid-filter")
            or shutil.which("mermaid-filter.cmd")
        )
        if filter_exec is None:
            print(
                "WARN: --mermaid was requested but `mermaid-filter` is not on PATH. "
                "Mermaid diagrams will render as fenced code blocks rather than images. "
                "Install with `npm install -g mermaid-filter` (or pre-render via "
                "`scripts/prerender_mermaid.py` and chain). Continuing without the filter.",
                file=sys.stderr,
            )
        else:
            cmd.extend(["-F", filter_exec])

    print(f"Running: {' '.join(cmd)}", file=sys.stderr)
    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError as exc:
        print(f"ERROR: pandoc returned non-zero exit ({exc.returncode}).", file=sys.stderr)
        return exc.returncode
    print(f"OK: wrote {output_docx}", file=sys.stderr)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Render markdown to DOCX via pandoc.")
    parser.add_argument("input", help="Input markdown file")
    parser.add_argument(
        "--output",
        help="Output DOCX path. Defaults to the input filename with a .docx extension.",
        default=None,
    )
    parser.add_argument(
        "--reference-doc",
        help="Optional pandoc reference DOCX for house-style fonts and headings.",
        default=None,
    )
    parser.add_argument(
        "--mermaid",
        action="store_true",
        help="Use mermaid-filter if available, to render Mermaid blocks inline.",
    )
    parser.add_argument(
        "--image-width",
        default=None,
        help=(
            "Post-process the DOCX to resize every embedded image to this width "
            "(e.g. '9in', '24cm'). Aspect ratio is preserved. Use this when an "
            "image sits in a landscape section but pandoc has clamped it to "
            "portrait page width — pandoc's DOCX writer silently caps explicit "
            "{width=...} attributes at the body section's usable width, so the "
            "only way to push an image wider is to rewrite wp:extent after "
            "pandoc has run."
        ),
    )
    args = parser.parse_args()

    rc = check_dependencies()
    if rc != 0:
        return rc

    # Validate --image-width early so a typo doesn't make us run pandoc first.
    image_width_emu: int | None = None
    if args.image_width is not None:
        try:
            image_width_emu = parse_width_to_emu(args.image_width)
        except ValueError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 2

    input_md = Path(args.input)
    if not input_md.exists():
        print(f"ERROR: input file not found: {input_md}", file=sys.stderr)
        return 2

    output_docx = Path(args.output) if args.output else input_md.with_suffix(".docx")
    reference_doc = Path(args.reference_doc) if args.reference_doc else None
    if reference_doc is not None and not reference_doc.exists():
        print(f"ERROR: reference doc not found: {reference_doc}", file=sys.stderr)
        return 2

    rc = render(input_md, output_docx, reference_doc, args.mermaid)
    if rc != 0:
        return rc

    if image_width_emu is not None:
        return resize_images_in_docx(output_docx, image_width_emu)
    return 0


if __name__ == "__main__":
    sys.exit(main())
