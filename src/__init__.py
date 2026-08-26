"""abw-book-gen: render a ``content.json`` book definition into LaTeX and DOCX.

Public API::

    from abw_book_gen import BookContent, LatexRenderer, DocxRenderer

    content = BookContent.from_file("content.json")
    content.validate()
    LatexRenderer("templates/template.tex").save(content.context, "output/book.tex")
    DocxRenderer("templates/template.docx").save(content.context, "output/book.docx")
"""

from __future__ import annotations

from .content import BookContent, BookContentError
from .renderer import (
    RENDERERS,
    DocxRenderer,
    DocumentRenderer,
    LatexRenderer,
    get_renderer,
)

__all__ = [
    "BookContent",
    "BookContentError",
    "DocumentRenderer",
    "LatexRenderer",
    "DocxRenderer",
    "RENDERERS",
    "get_renderer",
]

__version__ = "1.0.0"
