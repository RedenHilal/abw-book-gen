"""Command-line interface for ``abw_book_gen``.

Renders a ``content.json`` book definition into LaTeX and/or DOCX via a single
entry point::

    python -m abw_book_gen content.json --format latex -o output/book.tex
    python -m abw_book_gen content.json            # default: --format all
"""

from __future__ import annotations

import argparse
from pathlib import Path

from .content import BookContent, BookContentError
from .renderer import get_renderer

# Default Jinja2 LaTeX template location.
DEFAULT_LATEX_TEMPLATE = Path("templates/template.tex")

# Default docxtpl DOCX template location.
DEFAULT_DOCX_TEMPLATE = Path("templates/template.docx")

# Default output directory when no ``--output`` is given.
DEFAULT_OUTPUT_DIR = Path("output")

# File extension used for each format.
EXTENSIONS: dict[str, str] = {"latex": "tex", "docx": "docx"}


def build_parser() -> argparse.ArgumentParser:
    """Build the argument parser for the CLI.

    Returns:
        A configured :class:`argparse.ArgumentParser`.
    """
    parser = argparse.ArgumentParser(
        prog="abw_book_gen",
        description="Render a content.json book definition into LaTeX and/or DOCX.",
    )
    parser.add_argument(
        "content",
        type=Path,
        help="Path to the content.json book definition.",
    )
    parser.add_argument(
        "-f",
        "--format",
        choices=("latex", "docx", "all"),
        default="all",
        help="Output format (default: all).",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help=(
            "Output file for a single format, or directory when --format all. "
            "Defaults to output/<stem>.<ext>."
        ),
    )
    parser.add_argument(
        "--latex-template",
        type=Path,
        default=DEFAULT_LATEX_TEMPLATE,
        help="Jinja2 LaTeX template (default: templates/template.tex).",
    )
    parser.add_argument(
        "--docx-template",
        type=Path,
        default=DEFAULT_DOCX_TEMPLATE,
        help="docxtpl DOCX template (default: templates/template.docx).",
    )
    return parser


def _resolve_outputs(
    fmt: str, output: Path | None, stem: str
) -> dict[str, Path]:
    """Map each requested format to an output file path.

    Args:
        fmt: The CLI ``--format`` value (``latex``, ``docx``, or ``all``).
        output: The ``--output`` value, or ``None`` for the default.
        stem: The stem of the content filename, used for default naming.

    Returns:
        A mapping of format name to destination path.
    """
    formats = ["latex", "docx"] if fmt == "all" else [fmt]
    outputs: dict[str, Path] = {}
    for f in formats:
        ext = EXTENSIONS[f]
        if output is None:
            outputs[f] = DEFAULT_OUTPUT_DIR / f"{stem}.{ext}"
        elif fmt == "all":
            outputs[f] = output / f"{stem}.{ext}"
        else:
            outputs[f] = output
    return outputs


def main(argv: list[str] | None = None) -> int:
    """CLI entry point.

    Args:
        argv: Optional argument list (defaults to ``sys.argv[1:]``).

    Returns:
        Process exit code: ``0`` on success, ``2`` on a content error, and
        ``1`` on a render/template error.
    """
    args = build_parser().parse_args(argv)
    templates = {"latex": args.latex_template, "docx": args.docx_template}

    try:
        content = BookContent.from_file(args.content)
        content.validate()
    except BookContentError as exc:
        print(f"error: {exc}")
        return 2

    outputs = _resolve_outputs(args.format, args.output, args.content.stem)
    for fmt, out_path in outputs.items():
        try:
            renderer = get_renderer(fmt, templates[fmt])
            written = renderer.save(content.context, out_path)
        except (FileNotFoundError, ValueError) as exc:
            print(f"error: {exc}")
            return 1
        except Exception as exc:  # noqa: BLE001 - surface render errors cleanly
            print(f"error: failed to render {fmt}: {exc}")
            return 1
        print(f"Wrote {written}")

    return 0
