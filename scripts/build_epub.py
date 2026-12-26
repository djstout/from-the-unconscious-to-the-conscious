#!/usr/bin/env python3
"""Build the Anamnesis Edition EPUB of *From the Unconscious to the Conscious* (Gustave Geley, translated by Stanley
De Brath; Harper & Brothers, New York and London, [1921]).

    python3 scripts/build_epub.py      # writes build/From the Unconscious to the Conscious.epub

Sources, all made from free readings of the scan and settled on the scan itself:
  proofreading/text-final.md     the text, page by page (scripts/layout.py, notes.py, find_italics.py)
  proofreading/contents.md       the Contents (pp. xxi-xxviii), typed from the scan
  proofreading/plates.md         the plates' captions, typed from the scan; artwork/plate-N.jpg (scripts/figures.py)
  proofreading/about.html        the note on the text

Markup of text-final.md, beyond paragraphs ("+ " carries a paragraph on from the page before) and *italic*:
  # Introduction, # Conclusion     a piece outside the Books
  ## Foreword, ## Chapter I: title a Part's (or Book II's) Foreword, a chapter (numbered afresh in each Part)
  ### 1. title, ### (a) title      a chapter's section
  {quote} {item} {signature}       a quotation set in, a numbered point, a signature
  {table summary}                  the Summary on pp. 71-72, set from SUMMARY below
  [^n], [^n]: text                 a footnote's mark and its text (numbered through the book; the book numbers them
                                   afresh on each page)

Page numbers: the `<!-- Page N -->` markers are PDF pages of the scan; each printed page is its PDF page less 31
(reconcile.printed_page), and PDF pages 4-31 are pp. i-xxviii. The Books and Parts open with half-titles (PDF pages in
HALF_TITLES), each with a blank behind it. The 23 photographs follow the Appendix, on twelve unnumbered leaves.

What the edition adds: the Contents link to their places, and the notes to their marks and back.
"""
import html
import re
import sys
import uuid
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import layout  # noqa: E402
import reconcile  # noqa: E402
import text as page_text  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TEXT = ROOT / "proofreading" / "text-final.md"
CONTENTS = ROOT / "proofreading" / "contents.md"
PLATES = ROOT / "proofreading" / "plates.md"
ABOUT = ROOT / "proofreading" / "about.html"
COVER = ROOT / "artwork" / "cover.jpg"
ART = ROOT / "artwork"
CSS = Path(__file__).resolve().parent / "book.css"
TITLE = "From the Unconscious to the Conscious"
AUTHOR = "Gustave Geley"
TRANSLATOR = "Stanley De Brath"
YEAR = "1921"
OUT = ROOT / "build" / f"{TITLE}.epub"
BOOK_ID = "urn:uuid:" + str(uuid.uuid5(uuid.NAMESPACE_URL, "reader-edition/from-the-unconscious-to-the-conscious/1921"))

# The Anamnesis Edition: its number (raise it for each release) and who prepared it
EDITION, EDITION_YEAR, EDITOR = "1.1", "2026", "Daniel Stout II"
REPO = "https://github.com/djstout/from-the-unconscious-to-the-conscious"
SCAN = "https://archive.org/details/fromunconscioust00geleiala"

FIRST, LAST = 8, 359                    # the Introduction (p. v) to the Appendix (p. 328)
CONTENTS_PAGES = range(24, 32)          # pp. xxi-xxviii
# The half-titles: PDF page -> kind; their numbers and titles are the Contents'
HALF_TITLES = {32: "book", 34: "part", 66: "part", 170: "part", 232: "book", 240: "part", 304: "part", 320: "part"}
DESCRIPTION = ("Gustave Geley's philosophy of evolution: the classical theories of the origin of species and of the "
               "self fail before the facts of the subconscious and of supernormal physiology, among them the "
               "materialisations he photographed; in their place an essential dynamo-psychism passing by evolution "
               "from unconsciousness to consciousness. Translated by Stanley De Brath, with a foreword by J. D. "
               "Beresford. The Harper issue (New York and London, 1921), rebuilt from a scan, keeping its page "
               "numbers, notes and 23 photographs.")

# The Summary (pp. 71-72): a table in two columns, as printed. Each row: (classical, new); a row's lines are joined
# with "\n" where the book sets each item on its own line; "\x03" marks where p. 72 begins.
SUMMARY = [
    ("The organism is a mere cellular complex. The vital dynamism is but the resultant synthesis of biologic sequence "
     "and physiological functions.",
     "The organic complex, its physiological functions, and all the vital process, are conditioned by a superior "
     "dynamism."),
    ("Primordial vital fact: mysterious.\nSpecific form: mysterious.\nFormation of the organism: mysterious.\n"
     "Maintenance of the organism: vague and insufficient hypotheses.\nRepair of the organism: vague and insufficient "
     "hypotheses.\nEmbryonic development: mysterious.\nPost-embryonic development: mysterious.\n"
     "Metamorphoses: mysterious.\nHistolysis of the Insect: mysterious.",
     "All these phenomena are easily explicable by the action of a superior dynamism, generating, directing, "
     "centralising, preserving, and repairing the organism. The concrete notion of this dynamism must be substituted "
     "for the abstract notion of a directive idea."),
    ("\x0372\x04Sensorial manifestations outside the organs of sense: mysterious.\nMotor manifestations outside the "
     "muscular system: mysterious.\nIdeoplastic manifestations: mysterious.\nMaterialisations: mysterious.",
     "All these phenomena are explicable by the action of the vital dynamism acting outside the organism. This "
     "dynamism conditions the organism in place of being conditioned by it. It can therefore separate itself from it, "
     "and even partially disorganise and reorganise it in diverse forms and representations."),
]

# The plates: a short description of each photograph, for a reader who cannot see it (the caption follows it)
PLATE_ALT = {
    1: "The medium seated, holding a long pale band of substance stretched between her hands.",
    2: "The medium in the dark, a long pale skein of substance hanging from her face to her lap.",
    3: "The medium beside a curtain, a pale mass of substance lying on her left shoulder and down her arm.",
    4: "The medium's bowed head in the dark, a small pale head at her mouth, her hands below.",
    5: "A small pale head glimmering in the dark beside the medium.",
    6: "The medium's face with closed eyes, a small pale face below it at her right.",
    7: "A pale face with large dark eyes, its lower part unformed, against black.",
    8: "The medium with her arm held, a small pale face on her breast.",
    9: "The same, seen from the side: the medium, and a small pale face on her breast.",
    10: "The medium with bowed head, a small pale face and a wisp of a body on her breast.",
    11: "The same, a few seconds later.",
    12: "A woman's face with dark bobbed hair, in a round frame.",
    13: "The medium in the dark, a small veiled face beside her shoulder.",
    14: "The medium in a wicker chair, a small veiled face on her breast; her hand points down.",
    15: "The same, the medium leaning back in the chair.",
    16: "The medium's bent head, a veiled face partly hidden behind it.",
    17: "Hands raised before the medium, the veiled face at her shoulder.",
    18: "The medium's bowed head; on her breast only the veil and the hair of the head remain.",
    19: "The medium's face, and beside it a woman's face in a pale veil.",
    20: "A woman's face in a pale veil, enlarged.",
    21: "A woman's face in a pale veil, beside the medium's, enlarged.",
    22: "A pale woman's face framed in dark hair, enlarged.",
    23: "A pale woman's face against the dark, enlarged.",
}
ROMAN = reconcile.ROMAN_NUMERALS


def page_label(pdf):
    if 4 <= pdf <= LAST:
        return str(reconcile.printed_page(pdf))
    return None


def roman_value(r):
    v = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}
    return sum(-v[a] if i + 1 < len(r) and v[a] < v[r[i + 1]] else v[a] for i, a in enumerate(r))


# ---------------------------------------------------------------------------------------------------------------
# Typesetting
# ---------------------------------------------------------------------------------------------------------------

PB_OPEN, PB_CLOSE = "\x03", "\x04"
NBSP = "\u00a0"
NOTES = {}             # a footnote's number -> its text


def pb(label):
    return (f'<span class="pb" id="p{label}" epub:type="pagebreak" role="doc-pagebreak" '
            f'aria-label="Page {label}" title="Page {label}"></span>')


def small_caps(s):
    """Words the book sets in capitals as small capitals; not roman numerals."""
    def sc(m):
        w = m.group(0)
        if re.fullmatch(r"[IVXLC]+", w):
            return w
        return f'<span class="sc">{w[0] + w[1:].lower()}</span>'
    return re.sub(r"(?<![\w&;.])[A-Z][A-Z’]*[A-Z](?![\w’.])", sc, s)


def typeset(s, note_ref=None):
    """Escape, then italics (*...*), capitals, the notes' marks, page markers."""
    if s.count("*") % 2:
        sys.exit(f"unbalanced emphasis: {s[:120]!r}")
    s = html.escape(s, quote=False)
    s = re.sub(r"\*([^*]+)\*", r"<i>\1</i>", s)
    s = small_caps(s)
    if note_ref:
        s = re.sub(r"\[\^(\d+)\]", lambda m: note_ref(m.group(1)), s)
    if re.search(r"\[\^\d+\]|\{[a-z]", s):
        sys.exit(f"markup not understood: {s[:120]!r}")
    s = s.replace(". . . .", f".{NBSP}.{NBSP}.{NBSP}.").replace(". . .", f".{NBSP}.{NBSP}.")
    s = re.sub(r"[ \t]{2,}", " ", s).strip()
    s = re.sub(PB_OPEN + r"([^" + PB_CLOSE + r"]+)" + PB_CLOSE, lambda m: pb(m.group(1)), s)
    return s


def plain(s):
    """A heading for the contents and the tab: no marks or asterisks."""
    return re.sub(PB_OPEN + "[^" + PB_CLOSE + "]*" + PB_CLOSE, "", s).replace("*", "")



# ---------------------------------------------------------------------------------------------------------------
# The Contents
# ---------------------------------------------------------------------------------------------------------------

def contents_entries():
    """[(kind, number, title as printed, page as printed)] from proofreading/contents.md."""
    out = []
    for line in CONTENTS.read_text(encoding="utf-8").splitlines():
        if line.startswith("%") or not line.strip():
            continue
        kind, num, title, page = line.split("|")
        out.append((kind, num, title, page))
    return out


def title_case(caps):
    small = {"of", "in", "as", "and", "the", "to", "a", "an", "by", "or", "on", "for", "from", "with", "is", "are", "at"}
    words = caps.lower().split(" ")
    out = []
    for i, w in enumerate(words):
        if i and w in small and not out[-1].endswith(("—", ":")):
            out.append(w)
        else:
            out.append(re.sub(r"[a-z]", lambda m: m.group(0).upper(), w, count=1))
    s = " ".join(out)
    return re.sub(r"(?<=[—-])([a-z])", lambda m: m.group(1).upper(), s).replace("’S ", "’s ").replace("’S", "’s")


# ---------------------------------------------------------------------------------------------------------------
# The text: sections and their blocks
# ---------------------------------------------------------------------------------------------------------------

class Section:
    def __init__(self, kind, first, title, file, kicker=None):
        self.kind, self.first, self.title, self.file, self.kicker = kind, first, title, file, kicker
        self.marks = ""
        self.subtitle = None
        self.blocks = []          # [kind, ...]
        self.heads = []           # the sections within: (number or None, title, anchor, PDF page)


def load_pages():
    t = TEXT.read_text(encoding="utf-8")
    return {int(n): [x for x in b.split("\n") if x.strip()]
            for n, b in re.findall(r"<!-- Page (\d+) -->\n(.*?)(?=<!-- Page |\Z)", t, re.S)}


FRONT_FILES = {"Introduction": "introduction.xhtml", "Translator’s Note": "translator.xhtml",
               "Preface": "preface.xhtml", "Conclusion": "conclusion.xhtml", "Appendix": "appendix.xhtml"}


def mend_italics(prev, rest):
    """A word the page broke, whose italic was found on one side of the break only (the slant is read word by word on
    each page): the whole word in italic."""
    if prev.endswith("*-"):
        prev = prev[:-2] + "-"
        if rest.startswith("*"):
            rest = rest[1:]
        else:
            n = re.match(r"[^\s.,;:)”’]*", rest).end()
            rest = rest[:n] + "*" + rest[n:]
    elif prev.endswith("-") and rest.startswith("*") and prev.count("*") % 2 == 0:
        k = prev.rfind(" ") + 1
        prev = prev[:k] + "*" + prev[k:]
        rest = rest[1:]
    return prev, rest



def sections_from_text(pages, words):
    """The pieces before the Books, the two Books with their Parts (each a half-title), Forewords and chapters, and the
    Conclusion and Appendix. A page with no text (a half-title, a blank) gives its marker to the next text."""
    halves = iter([e for e in contents_entries() if e[0] in ("book", "part")])
    secs = []
    sec = None
    pending = []                  # page labels not yet placed
    book = part = None

    def mark():
        nonlocal pending
        s = "".join(f"{PB_OPEN}{l}{PB_CLOSE}" for l in pending)
        pending = []
        return s

    def new(s):
        nonlocal sec
        sec = s
        sec.marks = mark()
        secs.append(sec)

    def last_text_block():
        for b in reversed(sec.blocks):
            if b[0] in ("p", "item", "quote"):
                return b
            return None
        return None

    for pdf in range(FIRST, LAST + 1):
        if pdf in CONTENTS_PAGES:
            continue
        if pdf != 103:              # p. 72's marker stands in the Summary, whose last row begins the page
            pending.append(page_label(pdf))
        if pdf in HALF_TITLES:
            kind, num, title, _ = next(halves)
            if kind != HALF_TITLES[pdf]:
                sys.exit(f"PDF page {pdf}: the Contents' next half-title is a {kind}")
            if kind == "book":
                book, part = roman_value(num), None
                s = Section("book", pdf, title_case(title), f"book{book}.xhtml", f"Book {num}")
            else:
                part = roman_value(num)
                s = Section("part", pdf, title, f"book{book}-part{part}.xhtml", f"Part {num}")
            new(s)
        for line in pages.get(pdf, []):
            m = re.match(r"# (.+)", line)
            if m:
                name, _, sub = m.group(1).partition(": ")
                s = Section("front", pdf, sub or name, FRONT_FILES[name], name if sub else None)
                new(s)
                continue
            m = re.match(r"## Foreword(?:: (.+))?$", line)
            if m:
                where = f"book{book}" + (f"-part{part}" if part else "")
                new(Section("foreword", pdf, "Foreword", f"{where}-foreword.xhtml"))
                sec.subtitle = m.group(1)
                continue
            m = re.match(r"## Chapter ([IVX]+): (.+)", line)
            if m:
                new(Section("chapter", pdf, m.group(2),
                            f"book{book}-part{part}-chapter{roman_value(m.group(1))}.xhtml", f"Chapter {m.group(1)}"))
                continue
            m = re.match(r"### (?:(\d+)\. |\(([a-e])\) )?(.+)", line)
            if m:
                anchor = f"h{len(sec.heads) + 1}"
                sec.heads.append((m.group(1), m.group(3), anchor, pdf))
                label = f"{m.group(1)}. " if m.group(1) else f"({m.group(2)}) " if m.group(2) else ""
                sec.blocks.append(["h2", mark() + label + m.group(3), anchor])
                continue
            m = re.match(r"\{signature\} (.+)", line)
            if m:
                if sec.blocks and sec.blocks[-1][0] == "signature":
                    sec.blocks[-1][1].append(mark() + m.group(1))
                else:
                    sec.blocks.append(["signature", [mark() + m.group(1)]])
                continue
            if line == "{table summary}":
                sec.blocks.append(["table", mark()])
                continue
            m = re.match(r"\[\^(\d+)\]: (.+)", line)
            if m:
                NOTES[m.group(1)] = m.group(2)
                continue
            if line.startswith("+ "):
                prev = last_text_block()
                if prev is None:
                    sys.exit(f"page {pdf}: a line carries on, but nothing is open: {line[:60]!r}")
                prev[1], rest = mend_italics(prev[1], line[2:])
                joined = layout.join_lines(prev[1], rest, words)
                cut = len(joined) - len(rest)
                if joined.endswith(rest) and prev[1].endswith("-") and cut == len(prev[1]) - 1:
                    cut += re.match(r"[^\s]*", rest).end()          # after the word the page broke
                prev[1] = joined[:cut] + mark() + joined[cut:]
                continue
            m = re.match(r"\{(quote|item)\} (.+)", line)
            if m:
                if m.group(1) == "quote" and re.fullmatch(r"\*[^*]+\*\.?", m.group(2)):
                    sec.blocks.append(["h3", mark() + m.group(2).rstrip(".").strip("*")])     # a group's heading
                elif m.group(1) == "quote" and re.match(r"[a-z]", m.group(2)) and sec.blocks \
                        and sec.blocks[-1][0] in ("quote", "p"):
                    # a paragraph carried over the page, whose last line there and first line here were read
                    # as of two kinds: one kind, a quotation's where it opens with a quote after a colon ("says:—")
                    prev = sec.blocks[-1]
                    if prev[0] == "p":
                        before = next((b for b in reversed(sec.blocks[:-1]) if b[0] in ("p", "quote")), None)
                        if prev[1].lstrip(PB_OPEN).startswith("‘") and before and before[1].endswith(":—"):
                            prev[0] = "quote"
                    joined = layout.join_lines(prev[1], m.group(2), words)
                    cut = len(joined) - len(m.group(2))
                    prev[1] = joined[:cut] + mark() + joined[cut:]
                else:
                    sec.blocks.append([m.group(1), mark() + m.group(2)])
                continue
            if re.match(r"[{#\[>|]", line):
                sys.exit(f"page {pdf}: markup not understood: {line[:60]!r}")
            sec.blocks.append(["p", mark() + line])
    if pending:
        sys.exit(f"page markers with nowhere to go: {pending}")
    if next(halves, None):
        sys.exit("a half-title of the Contents not in the text")
    return secs


# ---------------------------------------------------------------------------------------------------------------
# Documents
# ---------------------------------------------------------------------------------------------------------------

def page_doc(title, body):
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="en" lang="en">
<head>
  <meta charset="UTF-8"/>
  <title>{html.escape(title)}</title>
  <link rel="stylesheet" type="text/css" href="style.css"/>
</head>
<body>
{body}
</body>
</html>
"""


def header(h, kicker=None, marks=""):
    out = '<div class="chapter-header">'
    if kicker:
        out += f'<p class="chapter-kicker">{marks}{kicker}</p>'
    out += f'<h1 class="chapter-title">{"" if kicker else marks}{h}</h1>'
    return out + '<p class="chapter-fleuron" aria-hidden="true">❦</p></div>'


class Notes:
    """The chapter's footnotes, set at its end, each linked to its mark and back."""

    def __init__(self):
        self.used = []

    def ref(self, n):
        if n not in NOTES:
            sys.exit(f"reference {n} but no such note")
        if n in self.used:      # the book marks one note twice (pp. 83, 117): the second mark links to it too
            return (f'<a class="fn-ref again" id="fnref-{n}-2" href="#fn-{n}" epub:type="noteref" '
                    f'role="doc-noteref"><sup>{n}</sup></a>')
        self.used.append(n)
        return (f'<a class="fn-ref" id="fnref-{n}" href="#fn-{n}" epub:type="noteref" role="doc-noteref">'
                f'<sup>{n}</sup></a>')

    def html(self):
        if not self.used:
            return ""
        rows = [f'<aside class="footnote" epub:type="footnote" role="doc-footnote" id="fn-{n}"><p>'
                f'<a class="fn-back" href="#fnref-{n}" title="Back to the text">{n}.</a> '
                f'{typeset(NOTES[n]).replace("\u2028| ", "<br/>")}</p></aside>'
                for n in self.used]
        heading = "Note" if len(self.used) == 1 else "Notes"
        return ('<section class="footnotes" epub:type="footnotes" role="doc-endnotes">'
                f'<h2 class="footnotes-heading">{heading}</h2>' + "\n".join(rows) + "</section>")



def summary_html(marks):
    """The Summary on pp. 71-72, in two columns as printed."""
    def cell(s):
        s = s.replace("\x0372\x04", PB_OPEN + "72" + PB_CLOSE)
        return "<br/>".join(typeset(x) for x in s.split("\n"))
    rows = "".join(f"<tr><td>{cell(a)}</td><td>{cell(b)}</td></tr>" for a, b in SUMMARY)
    return (f'<div class="table-wrap">{typeset(marks)}<table class="book-table summary">'
            '<caption>Summary.</caption>'
            '<thead><tr><th scope="col"><i>Classical Concepts.</i></th><th scope="col"><i>New Concept.</i></th></tr>'
            f'</thead><tbody>{rows}</tbody></table></div>')


def body_html(sec, notes):
    out = []
    after = "heading"
    quote = []

    def close_quote():
        if quote:
            out.append('<blockquote class="set-in">' + "".join(quote) + "</blockquote>")
            quote.clear()

    for b in sec.blocks:
        kind = b[0]
        if kind != "quote":
            close_quote()
        if kind == "h2":
            out.append(f'<h2 class="section-heading" id="{b[2]}">{typeset(b[1], notes.ref)}</h2>')
        elif kind == "h3":
            out.append(f'<h3 class="subheading"><i>{typeset(b[1])}</i></h3>')
        elif kind == "p":
            bare = re.sub(PB_OPEN + "[^" + PB_CLOSE + "]*" + PB_CLOSE, "", b[1])
            if after == "heading":
                cls = ' class="first"'
            elif after == "display" and re.match(r"[a-z]", bare):
                cls = ' class="cont"'
            else:
                cls = ""
            out.append(f"<p{cls}>{typeset(b[1], notes.ref)}</p>")
        elif kind == "item":
            m = re.match(r"((?:\x03[^\x04]*\x04)*)(\d+\.|\((?:\*?[a-z]\*?|\d+)\))\s+(.*)", b[1], re.S)
            num, rest = (m.group(1) + m.group(2), m.group(3)) if m else ("", b[1])
            out.append(f'<p class="point"><span class="item-num">{typeset(num)}</span> {typeset(rest, notes.ref)}</p>')
        elif kind == "quote":
            quote.append(f"<p>{typeset(b[1], notes.ref)}</p>")
        elif kind == "signature":
            out.append('<div class="signature">' + "".join(f"<p>{typeset(l)}</p>" for l in b[1]) + "</div>")
        elif kind == "table":
            out.append(summary_html(b[1]))
        if kind in ("h2", "h3"):
            after = "heading"
        elif kind in ("item", "quote", "table"):
            after = "display"
        else:
            after = "text"
    close_quote()
    return out


def doc_title(sec):
    if sec.kind in ("book", "part"):
        return f"{sec.kicker}: {plain(sec.title)}"
    return f"{sec.kicker}: {plain(sec.title)}" if sec.kicker else plain(sec.title)


def section_doc(sec):
    notes = Notes()
    if sec.kind in ("book", "part"):
        title = typeset(sec.title) if sec.kind == "book" else f"<i>{typeset(sec.title)}</i>"
        head = (f'<div class="part-header solo"><p class="part-number">{typeset(sec.marks)}{sec.kicker}</p>'
                f'<h1 class="part-title">{title}</h1></div>')
    else:
        head = header(typeset(sec.title), sec.kicker, typeset(sec.marks))
        if sec.subtitle:
            head = head.replace('<p class="chapter-fleuron"',
                                f'<p class="chapter-subtitle">{typeset(sec.subtitle)}</p><p class="chapter-fleuron"', 1)
    body = "\n".join(body_html(sec, notes))
    return page_doc(doc_title(sec), head + body + notes.html())


def plates():
    out = []
    for line in PLATES.read_text(encoding="utf-8").splitlines():
        if line.startswith("%") or not line.strip():
            continue
        n, cap = line.split("|", 1)
        out.append((int(n), cap))
    if [n for n, _ in out] != list(range(1, 24)):
        sys.exit("plates.md: not plates 1-23")
    return out


def plates_doc():
    rows = []
    for n, cap in plates():
        with Image.open(ART / f"plate-{n}.jpg") as im:
            w, h = im.size
        rows.append(f'<div class="figure plate" id="plate{n}"><p class="figure-img"><img src="images/plate-{n}.jpg" '
                    f'width="{w}" height="{h}" alt="{html.escape(PLATE_ALT[n])}"/></p>'
                    f'<p class="figure-caption">{n}. {typeset(cap)}</p></div>')
    return page_doc("Illustrations", header("Illustrations") + "\n".join(rows))


def title_page():
    return page_doc(TITLE, f"""<div class="title-page" epub:type="titlepage">
  <p class="edition-tag">{pb("i")}1921 · Anamnesis Edition</p>
  <h1 class="book-title">From the Unconscious to the Conscious</h1>
  <hr class="ornament-rule"/>
  <p class="book-by">By</p>
  <p class="book-author">Dr. Gustave Geley</p>
  <p class="book-author-sub">Director of the <i>Institut Métapsychique International</i></p>
  <p class="book-and">Translated from the French by</p>
  <p class="book-author-sub">S. De Brath, M.I.C.E.</p>
  <p class="book-and">With a Foreword by</p>
  <p class="book-author-sub">J. D. Beresford</p>
  <p class="colophon-small">Harper &amp; Brothers Publishers · New York and London</p>
  <p class="colophon-small">{pb("ii")}Anamnesis Edition {EDITION} · Prepared by {EDITOR}</p>
</div>""")


def dedication_page():
    return page_doc("Dedication", f"""<div class="dedication-page">
  <p class="centre">{pb("iii")}To</p>
  <p class="centre"><span class="sc">Signor Professor Rocco Santoliquido</span>,</p>
  <p class="centre"><span class="sc">Italian Councillor of State, Deputy,</span></p>
  <p class="centre"><span class="sc">Grand Officer of the Legion of Honour,</span></p>
  <p class="centre"><span class="sc">I Dedicate This Book</span></p>
  <p class="centre"><span class="sc">With Respect, Gratitude and Affection</span></p>
  <p class="centre">G. <span class="sc">Geley</span>{pb("iv")}</p>
</div>""")


def contents_page(secs):
    """The Contents as printed (pp. xxi-xxviii), each entry linked to its place. Each page the Contents give is
    checked against the page the heading stands on in the text, and each title against the half-title's."""
    halves = iter(s for s in secs if s.kind in ("book", "part"))
    pieces = iter(s for s in secs if s.kind in ("front", "foreword", "chapter"))
    cur = None
    heads = iter(())
    out = []
    mk = ""
    for kind, num, title, page in contents_entries():
        if kind == "page":
            mk += pb(title)
            continue
        pg = f' <span class="toc-pg">{page}</span>' if page else ""
        if kind != "part":              # the Contents set their titles in capitals: here in title case
            title = title_case(title)
        here, mk = mk, ""
        if kind in ("book", "part"):
            s = next(halves)
            if s.kind != kind or s.kicker != f"{kind.title()} {num}":
                sys.exit(f"Contents: {kind} {num} is not the text's next half-title ({s.kicker})")
            if kind == "book":
                out.append(f'<h2 class="toc-group">{here}<a href="{s.file}">Book {num}</a></h2>'
                           f'<p class="toc-book"><a href="{s.file}">{typeset(title)}</a></p>')
            else:
                out.append(f'<p class="toc-book">{here}<a href="{s.file}">Part {num}</a></p>'
                           f'<p class="toc-argument"><i>{typeset(title)}</i></p>')
            continue
        if kind == "group":
            out.append(f'<p class="toc-summary">{here}{typeset(title)}</p>')
            continue
        if kind == "front" and title == "Illustrations":
            out.append(f'<p class="abstract-chapter">{here}<a href="plates.xhtml">Illustrations</a>{pg}</p>')
            continue
        if kind in ("front", "foreword", "chapter"):
            cur = next(pieces)
            heads = iter(cur.heads)
            want = {"front": "front", "foreword": "foreword", "chapter": "chapter"}[kind]
            if cur.kind != want or (kind == "chapter" and cur.kicker != f"Chapter {num}"):
                sys.exit(f"Contents: {kind} {num} {title[:30]!r} is not the text's next piece ({cur.kicker} {cur.title})")
            if page and page != page_label(cur.first):
                sys.exit(f"Contents: {title[:40]!r} is given p. {page}, the text has it on p. {page_label(cur.first)}")
            label = f"Chapter {num}—{typeset(title)}" if kind == "chapter" else typeset(title)
            out.append(f'<p class="abstract-chapter">{here}<a href="{cur.file}">{label}</a>{pg}</p>')
            continue
        # a section: the chapter's next numbered heading
        for hnum, htitle, anchor, hpdf in heads:
            if hnum == num:
                break
        else:
            sys.exit(f"Contents: § {num} {title[:40]!r} is not in {cur.file}")
        if page != page_label(hpdf):
            sys.exit(f"Contents: § {num} {title[:40]!r} is given p. {page}, the text has it on p. {page_label(hpdf)}")
        out.append(f'<p class="abstract-section">{here}<span class="abstract-num"><a href="{cur.file}#{anchor}">§ {num}.'
                   f'</a></span> {typeset(title)}{pg}</p>')
    out.append(f'<ul class="toc-list"><li><a href="about.xhtml">About This Edition</a></li></ul>')
    return page_doc("Contents", header("Contents", marks=pb("xxi")) + "\n".join(out))


def nav_doc(secs, page_targets):
    toc = ['<li><a href="title.xhtml">Title Page</a></li>', '<li><a href="dedication.xhtml">Dedication</a></li>']
    for s in secs:
        if s.kind == "front" and s.file in ("introduction.xhtml", "translator.xhtml", "preface.xhtml"):
            toc.append(f'<li><a href="{s.file}">{html.escape(doc_title(s))}</a></li>')
    toc.append('<li><a href="contents.xhtml">Contents</a></li>')
    i = 0
    while i < len(secs):
        s = secs[i]
        if s.kind == "book":
            j = i + 1
            parts = []
            while j < len(secs) and secs[j].kind not in ("book", "front"):
                if secs[j].kind == "part":
                    k = j + 1
                    kids = []
                    while k < len(secs) and secs[k].kind in ("foreword", "chapter"):
                        kids.append(secs[k])
                        k += 1
                    sub = "".join(f'<li><a href="{c.file}">{html.escape(doc_title(c))}</a></li>' for c in kids)
                    parts.append(f'<li><a href="{secs[j].file}">{html.escape(doc_title(secs[j]))}</a><ol>{sub}</ol></li>')
                    j = k
                else:
                    parts.append(f'<li><a href="{secs[j].file}">{html.escape(doc_title(secs[j]))}</a></li>')
                    j += 1
            toc.append(f'<li><a href="{s.file}">{html.escape(doc_title(s))}</a><ol>{"".join(parts)}</ol></li>')
            i = j
            continue
        if s.kind == "front" and s.file in ("conclusion.xhtml", "appendix.xhtml"):
            toc.append(f'<li><a href="{s.file}">{html.escape(doc_title(s))}</a></li>')
        i += 1
    toc.append('<li><a href="plates.xhtml">Illustrations</a></li>')
    toc.append('<li><a href="about.xhtml">About This Edition</a></li>')
    plist = "\n".join(f'<li><a href="{f}#p{l}">{l}</a></li>' for l, f in page_targets)
    first = next(s for s in secs if s.kind == "book")
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="en" lang="en">
<head><meta charset="UTF-8"/><title>Contents</title><link rel="stylesheet" type="text/css" href="style.css"/></head>
<body>
<nav epub:type="toc" id="toc"><h1>Contents</h1><ol>
{chr(10).join(toc)}
</ol></nav>
<nav epub:type="page-list" id="page-list" hidden="hidden"><h1>Pages</h1><ol>
{plist}
</ol></nav>
<nav epub:type="landmarks" id="landmarks" hidden="hidden"><h1>Landmarks</h1><ol>
<li><a epub:type="titlepage" href="title.xhtml">Title Page</a></li>
<li><a epub:type="toc" href="contents.xhtml">Contents</a></li>
<li><a epub:type="bodymatter" href="{first.file}">Book I</a></li>
</ol></nav>
</body>
</html>
"""


def edition_credit():
    return (f'<h2 class="section-heading">This Edition</h2>'
            f'<p class="first">Anamnesis Edition {EDITION}, {EDITION_YEAR}. Prepared by {EDITOR}.</p>'
            f'<p>The latest version, the scan it was made from and the scripts that build it are at '
            f'<a href="{REPO}">{REPO.removeprefix("https://")}</a>, where you can also report a mistake.</p>')


def about_page():
    body = ABOUT.read_text(encoding="utf-8") if ABOUT.exists() else ""
    return page_doc("About This Edition", header("About This Edition") + body + edition_credit())


def opf(files, images):
    modified = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    items = ['<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>',
             '<item id="css" href="style.css" media-type="text/css"/>']
    for f in files:
        items.append(f'<item id="x-{Path(f).stem}" href="{f}" media-type="application/xhtml+xml"/>')
    for img in images:
        props = ' properties="cover-image"' if img == "cover.jpg" else ""
        items.append(f'<item id="img-{Path(img).stem}" href="images/{img}" media-type="image/jpeg"{props}/>')
    spine = "\n".join(f'<itemref idref="x-{Path(f).stem}"/>' for f in files)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bookid" xml:lang="en">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
<dc:identifier id="bookid">{BOOK_ID}</dc:identifier>
<dc:title>{TITLE}</dc:title>
<dc:creator id="author">{AUTHOR}</dc:creator>
<dc:contributor id="translator">{TRANSLATOR}</dc:contributor>
<meta refines="#translator" property="role" scheme="marc:relators">trl</meta>
<dc:contributor id="editor">{EDITOR}</dc:contributor>
<meta refines="#editor" property="role" scheme="marc:relators">edt</meta>
<dc:language>en</dc:language>
<dc:date>{YEAR}</dc:date>
<dc:publisher>Anamnesis Edition</dc:publisher>
<dc:description>{html.escape(DESCRIPTION)}</dc:description>
<dc:source>{SCAN}</dc:source>
<meta property="dcterms:modified">{modified}</meta>
<meta property="schema:accessMode">textual</meta>
<meta property="schema:accessMode">visual</meta>
<meta property="schema:accessModeSufficient">textual</meta>
<meta property="schema:accessibilityFeature">alternativeText</meta>
<meta property="schema:accessibilityFeature">structuralNavigation</meta>
<meta property="schema:accessibilityFeature">printPageNumbers</meta>
<meta property="schema:accessibilityFeature">tableOfContents</meta>
<meta property="schema:accessibilityHazard">none</meta>
<meta property="schema:accessibilitySummary">Headings, the printed page numbers, a linked table of contents and linked footnotes. The 23 photographs have short descriptions; their printed captions are set beneath them.</meta>
<meta property="pageBreakSource">From the Unconscious to the Conscious, Harper &amp; Brothers, New York and London, 1921</meta>
</metadata>
<manifest>
{chr(10).join(items)}
</manifest>
<spine>
{spine}
</spine>
</package>
"""



def main():
    raw = page_text.load()
    words = layout.unbroken_words(raw)
    secs = sections_from_text(load_pages(), words)

    docs = {}
    with Image.open(COVER) as im:
        cw, ch = im.size
    docs["cover.xhtml"] = page_doc("Cover", f'<div class="cover"><img src="images/cover.jpg" alt="Cover" '
                                   f'width="{cw}" height="{ch}"/></div>')
    docs["title.xhtml"] = title_page()
    docs["dedication.xhtml"] = dedication_page()
    front = [s for s in secs if s.file in ("introduction.xhtml", "translator.xhtml", "preface.xhtml")]
    for s in front:                     # before the Contents, as printed
        docs[s.file] = section_doc(s)
    docs["contents.xhtml"] = contents_page(secs)
    for s in secs:
        if s not in front:
            docs[s.file] = section_doc(s)
    docs["plates.xhtml"] = plates_doc()
    docs["about.xhtml"] = about_page()

    page_targets = []
    for f, x in docs.items():
        page_targets += [(l, f) for l in re.findall(r'<span class="pb" id="p([^"]+)"', x)]
    order = {l: i for i, l in enumerate([*ROMAN, *map(str, range(1, 1000))])}
    page_targets.sort(key=lambda t: order[t[0]])
    labels = [l for l, _ in page_targets]
    if len(set(labels)) != len(labels):
        sys.exit(f"page markers in the book twice: {sorted({l for l in labels if labels.count(l) > 1}, key=order.get)}")
    want = ROMAN + [str(n) for n in range(1, reconcile.printed_page(LAST) + 1)]
    lost = [l for l in want if l not in set(labels)]
    if lost:
        sys.exit(f"pages with no marker: {lost}")
    nnotes = "".join(docs.values()).count('class="fn-ref"')        # each note's first mark
    if nnotes != len(NOTES):
        sys.exit(f"{nnotes} note marks for {len(NOTES)} notes")

    files = list(docs)
    images = ["cover.jpg"] + [f"plate-{n}.jpg" for n in range(1, 24)]
    OUT.parent.mkdir(exist_ok=True)
    tmp = OUT.with_suffix(".tmp.epub")
    with zipfile.ZipFile(tmp, "w") as z:
        z.writestr(zipfile.ZipInfo("mimetype"), "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/container.xml", """<?xml version="1.0" encoding="UTF-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
<rootfiles><rootfile full-path="OEBPS/package.opf" media-type="application/oebps-package+xml"/></rootfiles>
</container>
""", compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/package.opf", opf(files, images), compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/nav.xhtml", nav_doc(secs, page_targets), compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/style.css", CSS.read_text(encoding="utf-8"), compress_type=zipfile.ZIP_DEFLATED)
        for f, d in docs.items():
            z.writestr(f"OEBPS/{f}", d, compress_type=zipfile.ZIP_DEFLATED)
        z.write(COVER, "OEBPS/images/cover.jpg", compress_type=zipfile.ZIP_STORED)
        for img in images[1:]:
            z.write(ART / img, f"OEBPS/images/{img}", compress_type=zipfile.ZIP_STORED)
    tmp.replace(OUT)
    print(f"Built {OUT.relative_to(ROOT)} ({OUT.stat().st_size / 1e6:.1f} MB): {len(secs)} pieces, "
          f"{len(page_targets)} page markers, {nnotes} footnotes, 23 plates")


if __name__ == "__main__":
    main()
