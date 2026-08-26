# abw-book-gen

Render a book definition (`content.json`) into LaTeX and Word (DOCX) documents
from reusable templates.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Optionally install the package for the `abw-book-gen` console script:

```bash
pip install -e .
```

## Content format

`content.json` describes the book. Copy `content.json.example` to start, then
fill in the fields:

| Field | Description |
| --- | --- |
| `title` | Book title |
| `nama_penulis` | Author name |
| `prakata` | Preface text |
| `daftar_isi` | Table of contents (informational; LaTeX auto-generates its own) |
| `contents` | List of chapters |

Each chapter in `contents` has:

- `judul_bab` — chapter title
- `subbab` — list of `{ "judul_subbab", "narasi" }` (subchapter title + body text)
- `rangkuman` — chapter summary (one per chapter, after all subchapters)
- `sumber` — list of references
- `uji_pemahaman` — `{ "jenis": "essay", "soal": [...] }` with at least 10 questions

**Standard per chapter:** every chapter has subchapters with their narrative, a
single summary placed after all subchapter material, and at least 10 essay
comprehension questions placed after the summary.

## Usage

```bash
# Render both LaTeX and DOCX (defaults to output/<stem>.tex and output/<stem>.docx)
python -m abw_book_gen content.json

# Render a single format
python -m abw_book_gen content.json --format latex -o output/book.tex
python -m abw_book_gen content.json --format docx  -o output/book.docx

# Render both into a specific directory
python -m abw_book_gen content.json --format all -o build/

# Use custom templates
python -m abw_book_gen content.json --latex-template my_template.tex \
                                    --docx-template  my_template.docx
```

If `--output` is omitted, files are written to `output/<stem>.<ext>` where
`<stem>` is the content filename (e.g. `content.json` → `output/content.tex`).

### LaTeX → PDF

The LaTeX output can be compiled to PDF to check the page count:

```bash
pdflatex output/book.tex
```
