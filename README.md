<p align="center">
  <img src="artwork/cover.jpg" alt="Cover of the Anamnesis Edition: From the Unconscious to the Conscious, by Gustave Geley, 1921" width="260">
</p>

<h1 align="center">From the Unconscious to the Conscious</h1>

<p align="center">
  <em>By Gustave Geley, translated by Stanley De Brath · Harper &amp; Brothers, 1921</em><br>
  An Anamnesis Edition for phones, e-readers and print
</p>

<p align="center">
  <a href="https://github.com/djstout/from-the-unconscious-to-the-conscious/releases/latest/download/From.the.Unconscious.to.the.Conscious.epub"><b>Anamnesis Edition EPUB</b></a> ·
  <a href="https://github.com/djstout/from-the-unconscious-to-the-conscious/releases/latest/download/From.the.Unconscious.to.the.Conscious.pdf"><b>Anamnesis Edition PDF</b></a> ·
  <a href="https://github.com/djstout/from-the-unconscious-to-the-conscious/releases/latest/download/From.the.Unconscious.to.the.Conscious.mobi"><b>Kindle MOBI</b></a><br>
  <a href="https://archive.org/download/fromunconscioust00geleiala/fromunconscioust00geleiala.pdf">Original book (PDF)</a> ·
  <a href="https://github.com/djstout/from-the-unconscious-to-the-conscious/releases">All releases</a>
</p>

---

*From the Unconscious to the Conscious* is Gustave Geley's philosophy of evolution. The first Book argues that the
classical theories cannot explain the origin of species and instincts, or the unity of the self. He tests them
against the facts of the subconscious, of the supernormal, and of the materialisations he observed and photographed
with the medium Eva C. The second Book puts in their place an essential "dynamo-psychism", passing by evolution from
unconsciousness to consciousness, in the individual and in the universe. Geley was the director of the Institut
Métapsychique International. This Anamnesis Edition rebuilds Stanley De Brath's translation from a scan, so you can
read it comfortably on a phone or e-reader, or print it.

## Downloads

### The Anamnesis Edition

| File | Description |
|---|---|
| [**EPUB**](https://github.com/djstout/from-the-unconscious-to-the-conscious/releases/latest/download/From.the.Unconscious.to.the.Conscious.epub) | For a phone, tablet or e-reader: Apple Books, KOReader, Kobo, Moon+ Reader, ReadEra, Thorium and others. This is the edition at its best: the Contents and the notes are links. |
| [**PDF**](https://github.com/djstout/from-the-unconscious-to-the-conscious/releases/latest/download/From.the.Unconscious.to.the.Conscious.pdf) | For a computer, or for printing: 349 pages at 6 × 9 inches, with every link working. |
| [**MOBI**](https://github.com/djstout/from-the-unconscious-to-the-conscious/releases/latest/download/From.the.Unconscious.to.the.Conscious.mobi) | For a Kindle: its web browser downloads this file straight to the Kindle (a Kindle's browser will not download an EPUB). It reads like the EPUB, with the same links and notes. |

### The original book

| File | Description |
|---|---|
| [**PDF**](https://archive.org/download/fromunconscioust00geleiala/fromunconscioust00geleiala.pdf) | The book as scanned, page by page. Use it to check anything in this edition. |

It comes from the [Internet Archive's copy](https://archive.org/details/fromunconscioust00geleiala), from the University
of California.

## Why this edition

The book is in the public domain, but it is not on Project Gutenberg, Standard Ebooks, Wikisource or Faded Page. There
are only scans, their raw OCR, and commercial e-books.

## What the edition adds

- **The 1921 page numbers.** Each original page is marked, so "go to page" in your reader uses the printed numbers.
- **The Contents, linked.** Every Book, Part, chapter and section in the Contents is a link to its place.
- **The notes**, each linked to its mark and back.
- **The 23 photographs** of materialisations, one to a page with their captions, turned upright, each with a short
  description for readers who cannot see it.
- **The Summary** contrasting the classical and the new concepts of the individual, set as a table in its two columns.
- **The italics.** None of the readings keeps them. They were recovered by measuring the slant of every word on the
  scan, and the titles cited in the notes were checked by eye.
- **A layout that adapts.** Your reader's font, size and day, sepia and dark modes are respected.

## How accurate is it?

No paid OCR was used. The text was read from the scan by free readings: the Internet Archive's OCR of this copy and
of two other scanned copies (one of them the Collins issue of 1920), and Apple Vision's reading of all three. Where
they differ, the reading most of them share was taken, and every place where that did not settle it was checked on
the scan.

- The corrections live in [`scripts/proofreading.py`](scripts/proofreading.py), each checked against the scan. They
  cover misreadings that all the readings shared (the Greek words, the first words of chapters set in capitals) and
  the book's two obvious misprints, which are listed in [`proofreading/book-errors.md`](proofreading/book-errors.md)
  with the words as printed.
- Paragraphs, headings and notes were laid out from the position of every printed line.

A misreading that all the readings share can still slip through. Before you quote the book, check the scan: every
page is marked.

### Found a mistake?

[Open an issue](https://github.com/djstout/from-the-unconscious-to-the-conscious/issues) with the page number, what the
edition says, and what the scan says. Corrections confirmed against the scan go into the next release.

## Building it yourself

Everything is built from the readings of the scan in `proofreading/readings/` and `original/`, which are never
edited. All corrections live in the scripts and the lists in `proofreading/`, so every change to the text can be
traced.

You'll need Python 3 and Pillow. The PDF needs [WeasyPrint](https://weasyprint.org), and checking needs
[EPUBCheck](https://www.w3.org/publishing/epubcheck/). Remaking the readings of the scan needs macOS (for Apple
Vision), OpenJPEG, and the page images and OCR of the three copies from the Internet Archive (see `scripts/read_scan.py`,
`scripts/read_witnesses.py` and `docs/plan.md`). Their readings and the settled text are already in `proofreading/`, so
the steps from `layout.py` on need none of them, and the plates are already cut into `artwork/`.

```sh
python3 scripts/reconcile.py     # the readings compared and settled
python3 scripts/layout.py        # the text laid out from the settled readings and the line geometry
python3 scripts/notes.py         # the footnotes, tied to their marks
python3 scripts/read_slant.py    # the slant of every word on the scan (needs the page images)
python3 scripts/find_italics.py  # the italics, from that slant
python3 scripts/figures.py       # the 23 photographs, cut from the plates (needs the page images)
python3 scripts/build_epub.py    # the EPUB, in a few seconds
python3 scripts/check_epub.py    # XML errors, broken links and leftovers
python3 scripts/build_pdf.py     # the PDF (brew install weasyprint)
epubcheck "build/From the Unconscious to the Conscious.epub"   # the official validator (brew install epubcheck)
```

### What's where

```
original/        the scan, its OCR (the Internet Archive's hOCR) and its page numbers
artwork/         the cover and the 23 photographs
scripts/
  read_scan.py         the Apple Vision reading of every page
  read_witnesses.py    Apple Vision's reading of the two other copies
  reconcile.py         the readings compared and settled, word by word (settled.py: the places decided by eye)
  proofreading.py      every correction, checked against the scan
  text.py              the settled text with those corrections, which the other scripts read
  layout.py            paragraphs, headings and notes, from the position of each line
  notes.py             the footnotes
  read_slant.py        measures how much every word on the scan leans
  find_italics.py      turns that into the italics
  figures.py           cuts the photographs from the plates
  build_epub.py        turns all that into the EPUB
  build_pdf.py         typesets the EPUB as a PDF
  check_epub.py        checks a build and counts known problems
  make_release.py      builds, checks and publishes a GitHub release
  tools/               the Apple Vision helpers the scripts compile
proofreading/    the readings, the settled text, the italics, the Contents and the plates' captions (typed from the
                 scan), the book's own mistakes, and the note on the text
docs/            the plan
build/           the EPUB (the PDF is attached to releases instead)
```

## Copyright and sources

**This edition is in the public domain.** The translation was published in 1920–21, so it is in the public domain in
the United States. Geley died in 1924 and De Brath in 1937, so it is in the public domain too in the UK, the EU and
other countries that count seventy years from the author's death.

The scan comes from the [Internet Archive](https://archive.org/details/fromunconscioust00geleiala).
