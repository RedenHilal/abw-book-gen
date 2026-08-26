"""Loading and validation of book content definitions (``content.json``).

A :class:`BookContent` wraps the raw mapping consumed by the renderers and
performs lightweight structural validation so that mistakes in a hand-edited
``content.json`` surface with a clear message before rendering begins.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class BookContentError(ValueError):
    """Raised when a content file is missing, unreadable, or structurally invalid."""


class BookContent:
    """A validated book content definition loaded from JSON.

    The renderers consume the raw mapping exposed by :attr:`context`; this
    class only adds loading and validation so callers cannot hand in a
    half-formed definition.
    """

    #: Top-level keys that every content file must define.
    REQUIRED_TOP_LEVEL: tuple[str, ...] = (
        "title",
        "nama_penulis",
        "prakata",
        "daftar_isi",
        "contents",
    )

    #: Keys that every entry in ``contents`` must define.
    REQUIRED_CHAPTER_KEYS: tuple[str, ...] = ("judul_bab", "subbab")

    def __init__(self, data: dict[str, Any]) -> None:
        """Store the raw content mapping.

        Args:
            data: The parsed ``content.json`` object.
        """
        self._data = data

    @classmethod
    def from_file(cls, path: str | Path) -> "BookContent":
        """Load a :class:`BookContent` from a JSON file.

        Args:
            path: Path to the ``content.json`` file (UTF-8 encoded).

        Returns:
            A :class:`BookContent` wrapping the parsed object.

        Raises:
            BookContentError: If the file is missing, contains invalid JSON,
                or its top level is not a JSON object.
        """
        p = Path(path)
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except FileNotFoundError as exc:
            raise BookContentError(f"Content file not found: {p}") from exc
        except json.JSONDecodeError as exc:
            raise BookContentError(f"Invalid JSON in {p}: {exc}") from exc

        if not isinstance(data, dict):
            raise BookContentError(f"Top-level JSON in {p} must be an object.")
        return cls(data)

    @property
    def context(self) -> dict[str, Any]:
        """The raw mapping passed to a renderer's ``render`` method."""
        return self._data

    def validate(self) -> None:
        """Validate the structure of the content.

        Ensures every required top-level key is present and that each chapter
        declares the fields the templates rely on.

        Raises:
            BookContentError: If a required key is missing or a chapter is
                malformed.
        """
        missing = [k for k in self.REQUIRED_TOP_LEVEL if k not in self._data]
        if missing:
            raise BookContentError(
                f"Missing top-level key(s): {', '.join(missing)}"
            )

        contents = self._data["contents"]
        if not isinstance(contents, list):
            raise BookContentError("'contents' must be a list of chapters.")

        for index, chapter in enumerate(contents):
            if not isinstance(chapter, dict):
                raise BookContentError(
                    f"Chapter #{index} must be an object, got {type(chapter).__name__}."
                )
            missing_chapter = [
                k for k in self.REQUIRED_CHAPTER_KEYS if k not in chapter
            ]
            if missing_chapter:
                raise BookContentError(
                    f"Chapter #{index} ('{chapter.get('judul_bab', '?')}') "
                    f"missing key(s): {', '.join(missing_chapter)}"
                )
