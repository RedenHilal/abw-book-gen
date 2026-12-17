"""Document renderers that turn a :class:`~abw_book_gen.content.BookContent`
into a LaTeX or DOCX file.

The renderers share a common lifecycle implemented by
:class:`DocumentRenderer`: load a template, render the content into a payload
(``str`` for text formats, ``bytes`` for binary formats), and write it to disk.
Subclasses only need to implement :meth:`DocumentRenderer.render`.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from io import BytesIO
from pathlib import Path
from typing import Any

from docform import DocxTemplate
from jinja2 import Environment, FileSystemLoader


class DocumentRenderer(ABC):
    """Base class for rendering a content mapping into a document file.

    Subclasses implement :meth:`render`, which returns the rendered document
    as ``str`` (text formats) or ``bytes`` (binary formats). :meth:`save`
    handles output directory creation and writing so every format shares the
    same on-disk behavior.
    """

    def __init__(self, template_path: str | Path) -> None:
        """Bind the renderer to a template file.

        Args:
            template_path: Path to the template file used by this renderer.

        Raises:
            FileNotFoundError: If the template file does not exist.
        """
        self.template_path = Path(template_path)
        if not self.template_path.is_file():
            raise FileNotFoundError(f"Template not found: {self.template_path}")

    @abstractmethod
    def render(self, content: dict[str, Any]) -> str | bytes:
        """Render ``content`` into a document payload.

        Args:
            content: The content mapping to render.

        Returns:
            The rendered document as ``str`` (text formats) or ``bytes``
            (binary formats).
        """

    def save(self, content: dict[str, Any], output_path: str | Path) -> Path:
        """Render ``content`` and write the result to ``output_path``.

        Parent directories are created as needed. Text payloads are written
        as UTF-8.

        Args:
            content: The content mapping to render.
            output_path: Destination file path.

        Returns:
            The path the document was written to.
        """
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        payload = self.render(content)
        if isinstance(payload, bytes):
            out.write_bytes(payload)
        else:
            out.write_text(payload, encoding="utf-8")
        return out


class LatexRenderer(DocumentRenderer):
    """Render content to LaTeX using a Jinja2 template (e.g. ``template.tex``).

    Autoescaping is intentionally left off so that LaTeX special characters
    such as ``&`` and ``%`` are passed through unchanged.
    """

    def __init__(
        self,
        template_path: str | Path,
        *,
        env: Environment | None = None,
    ) -> None:
        """Configure the Jinja2 environment for the template.

        Args:
            template_path: Path to the ``.tex`` Jinja2 template.
            env: Optional pre-built Jinja2 :class:`~jinja2.Environment`. If
                omitted, one is created rooted at the template's directory.
        """
        super().__init__(template_path)
        self._env = env or Environment(
            loader=FileSystemLoader(self.template_path.parent),
            keep_trailing_newline=True,
        )

    def render(self, content: dict[str, Any]) -> str:
        """Render ``content`` through the Jinja2 template into LaTeX source."""
        template = self._env.get_template(self.template_path.name)
        return template.render(**content)


class DocxRenderer(DocumentRenderer):
    """Render content to DOCX using a ``docxtpl`` template (e.g. ``template.docx``).

    The built-in :func:`chr` is injected into the rendering context under the
    key ``chr`` so templates can construct special characters.
    """

    def render(self, content: dict[str, Any]) -> bytes:
        """Render ``content`` through the docxtpl template into DOCX bytes."""
        doc = DocxTemplate(str(self.template_path))
        doc.render({**content, "chr": chr})
        buffer = BytesIO()
        doc.save(buffer)
        return buffer.getvalue()


#: Registry of available renderers, keyed by the CLI ``--format`` value.
RENDERERS: dict[str, type[DocumentRenderer]] = {
    "latex": LatexRenderer,
    "docx": DocxRenderer,
}


def get_renderer(fmt: str, template_path: str | Path) -> DocumentRenderer:
    """Instantiate the renderer registered for ``fmt``.

    Args:
        fmt: Format name (a key of :data:`RENDERERS`).
        template_path: Path to the template for the renderer.

    Returns:
        A :class:`DocumentRenderer` instance for the requested format.

    Raises:
        ValueError: If ``fmt`` is not a known format.
    """
    try:
        renderer_cls = RENDERERS[fmt]
    except KeyError as exc:
        available = ", ".join(RENDERERS)
        raise ValueError(
            f"Unknown format '{fmt}'. Choose from: {available}."
        ) from exc
    return renderer_cls(template_path)
