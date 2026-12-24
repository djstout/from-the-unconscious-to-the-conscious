"""Number the notes and tie each to its reference mark in the text.

The book numbers its notes with superior figures afresh on each page. The readings garble the small figures, often
into !, ?, *, °, ® or •, and set them off from the word as a separate token. So, in proofreading/text.md (from
scripts/layout.py):

  - the notes are numbered through the book (the EPUB's note numbers), and each figure read is checked against its
    place on its page; a note carried over from the page before ("[+] …") is joined to it;
  - on each page, the marks in the text are found in order: a symbol, or a figure equal to the number of a note on the
    page, standing after a word or a closing mark; there must be as many as the page has notes. MARKS (below), checked
    on the scan, gives the mark's exact text where this finds the wrong one or none.

Writes proofreading/text-notes.md: the text with each mark as [^n] and each note as "[^n]: text".
Reports problems in proofreading/notes-check.md.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEXT = ROOT / "proofreading" / "text.md"
OUT = ROOT / "proofreading" / "text-notes.md"
REPORT = ROOT / "proofreading" / "notes-check.md"

SYMBOL = r"[*°®•]"
PUNCT_SYMBOL = r"[!?]"     # a figure read as ! or ?: only after a stop or a closing mark
# Marks settled on the scan, where the search finds the wrong ones or none: PDF page -> [(text as read, text with ⟨⟩
# where the mark stands)], one for each note on the page, in order. The readings often take a superior figure for a
# closing quotation mark, or drop it.
MARKS = {
    199: [('life. *', 'life.⟨⟩'), ('* What are we, in fact, ^', '‘What are we, in fact,⟨⟩')],
    16: [('bring out.!', 'bring out.⟨⟩'), ('epiphenomenon2 resulting', 'epiphenomenon⟨⟩ resulting')],
    17: [('* The signs of pain, * says Richet, * * do not', '‘The signs of pain,’ says Richet,⟨⟩ ‘do not')],
    40: [('no advantage!', 'no advantage.⟨⟩')],
    45: [('‘bathmism, an energy', '‘bathmism,’⟨⟩ an energy')],
    54: [('Transformisme ^ thus', 'Transformisme,⟨⟩ thus')],
    81: [('can make new representations.', 'can make new representations.⟨⟩')],
    82: [('named below! I', 'named below.⟨⟩ I')],
    107: [('Hoeffding, Paulhan, 2 Wundt, 3 and', 'Hoeffding,⟨⟩ Paulhan,⟨⟩ Wundt,⟨⟩ and'), ('reason for unity. * *', 'reason for unity.’⟨⟩')],
    109: [('Jan., 1917. ^', 'Jan., 1917.⟨⟩')],
    114: [('the former ‘1 There', 'the former.’⟨⟩ There'), ('those elements J’ ^ The', 'those elements.’⟨=⟩ The')],
    116: [('importance of the subconscious.', 'importance of the subconscious.⟨⟩')],
    129: [('### 3. Lucidity *', '### 3. Lucidity⟨⟩')],
    130: [('points of research! As', 'points of research.⟨⟩ As')],
    138: [('by morbidity!', 'by morbidity.⟨⟩'), ('psychiatry; 2 but', 'psychiatry;⟨⟩ but')],
    139: [('Dr Pascal Serph. He', 'Dr Pascal Serph.⟨⟩ He')],
    144: [('dormitive virtue. ‘1', 'dormitive virtue.’⟨⟩')],
    148: [('as follows:-1', 'as follows:—⟨⟩'), ('anterior to it? which', 'anterior to it,⟨⟩ which'), ('dissociations2 only', 'dissociations⟨=⟩ only')],
    157: [('renewed, ^ in', 'renewed,⟨⟩ in'), ('in this respect. “Mr Hanna', 'in this respect.⟨⟩ Mr Hanna')],
    162: [("of our muscles.’ 1", "of our muscles.’⟨⟩"), ("Beaunis 2 who", "Beaunis⟨⟩ who")],
    185: [("in freedom of action created it.’ 1", "in freedom of action created it.’⟨⟩")],
    236: [("I must shrink. ‘1", "I must shrink.’⟨⟩")],
    242: [("Basis of This Concept. 1", "Basis of This Concept.⟨⟩")],
    250: [("over a reduced area? 1", "over a reduced area.’⟨⟩")],
    297: [("by Madame de W., seem", "by Madame de W.,⟨⟩ seem")],
}

SEP = "\x01"   # between a page's lines: no pattern's \s matches it, so a replacement never moves a line break
VISION = ROOT / "proofreading" / "readings" / "vision"
VISION_MARK = re.compile(r"([A-Za-zàâéè’'-]{2,}[.,;:’']?)(\s?\^|[!?¹²³⁴*]|[1-4tl](?=[.,;:—)?!\-]|\s|$))(?=[.,;:—)?!\-]|\s|$)")   # after the word or its stop


def vision_marks(page, count, reading="vision", stars=True):
    """The marks of a page's notes where the vote lost them: Vision reads a superior figure glued to its word, as a
    figure or as "!", "?", "t" or "l" ("empirically!.", "unreal?."). Each such word above the notes, in order, where
    the word without it is a word and with it is not, gives a (text, text with the mark) pair as MARKS does; None if
    they are not as many as the notes, or a word is not found once in the page's text."""
    f = VISION.parent / reading / f"{page:04d}.txt"
    if not f.exists():
        return None
    import layout
    found = []
    words = []                                          # the words read before this line
    for line in f.read_text(encoding="utf-8").splitlines():
        if re.match(r"[1-4¹²³=*]\s", line):
            break                                       # the notes begin
        for m in VISION_MARK.finditer(line):
            word, mark = m.group(1), m.group(2).strip()
            if reading == "ia" and not stars and mark == "*":
                continue                                        # the Archive's reading of a quotation mark
            if m.start() == 0 and words and words[-1].endswith("-"):     # a word broken at the line end before
                word = words[-1][:-1] + word
            nxt = line[m.end():m.end() + 1]
            bare = word.lower().strip("’'-.,;:").split("-")[-1]
            if mark in "?!" and word[-1] not in ".,;:’'" and not (nxt and nxt in ".,;:" or mark == "!" and not nxt):
                continue                                # a question or an exclamation
            if mark in "tl" and word[-1] not in ".,;:’'" and not (nxt and nxt in ".,;:" and layout.in_dictionary(bare)
                                     and not layout.in_dictionary(bare + mark)):
                continue                                # a figure glued to its word is a mark as it stands
            nxt = nxt if nxt and nxt in ".,;:—)-?" else ""
            word = word.replace("'", "’")
            ctx = (words[:-1] if m.start() == 0 and words and words[-1].endswith("-") else words)
            found.append((word + mark + nxt, word + nxt, word, (ctx + line[:m.start()].replace("'", "’").split())[-4:]))
        words = (words + line.replace("'", "’").split())[-4:]
    return found if count is None or len(found) == count else None
# Quotation marks and the like, read on the scan, in the text with its marks: (as read, as printed); each once.
FIXES = []


# A note on a note: PDF page -> (text in the note before, with ⟨⟩ where the last note's mark stands).
NOTE_IN_NOTE = {}


def candidates(body, numbers):
    """(start, end) of each likely mark in a page's text, in order."""
    found = []
    for m in re.finditer(rf"(?<=[\w.,;:’”)\]])\s?(\d\s?{SYMBOL}|{SYMBOL}(?: ?{SYMBOL})?|(?<=[.,;:’”)]){PUNCT_SYMBOL}|\d{{1,2}})"
                         rf"(?=[\s.,;:’”)—\x01]|$)", body):
        tok = m.group(1)
        if tok == "*" and not m.group(0).startswith(" "):
            continue        # the asterisk of an italic phrase
        if re.fullmatch(r"\d{1,2}", tok) and (m.start() == 0 or body[m.start() - 1] in "\n\x01" or m.group(0)[0] in "\n\x01"):
            continue        # the figure of a numbered paragraph
        if re.fullmatch(rf"\d\s?{SYMBOL}", tok) and int(tok[0] + "0") // 10 not in {n // 10 for n in numbers if n >= 10}:
            continue
        if re.fullmatch(r"\d{1,2}", tok):
            if int(tok) not in numbers:
                continue
            before = body[max(0, m.start() - 12):m.start()]
            # a figure in a reference (Part I, 52; Ch. II, 15) or a date is not a mark
            if re.search(r"(?:Part|Ch|Sect|Bk|Book|[IVX]+|\d)[.,]?\s?$", before):
                continue
        found.append((m.start(), m.end()))
    return found


def stray_quotes(body):
    """(start, end) of each closing quotation mark with no opening one before it on the page: the readings often take
    a superior figure for one ("justification.’ Difficult"). An apostrophe within or ending a word is not one."""
    out, open_ = [], {"’": 0, "”": 0}
    for m in re.finditer(r"[‘“’”]", body):
        c = m.group(0)
        if c in "‘“":
            if c == "‘" and m.start() and body[m.start() - 1].isalpha():
                continue
            open_["’" if c == "‘" else "”"] += 1
            continue
        if c == "’" and m.end() < len(body) and body[m.end()].isalpha():
            continue                                    # don’t, Bergson’s
        if c == "’" and re.search(r"(?:s|in)$", body[max(0, m.start() - 3):m.start()]) and \
                re.match(r" [a-z]", body[m.end():m.end() + 2]) and not open_["’"]:
            pass                                        # a plural possessive (the senses’ data) is also stray
        if open_[c]:
            open_[c] -= 1
            continue
        if m.start() and re.match(r"[\w.,;:)]", body[m.start() - 1]) and re.match(r"\s|$", body[m.end():m.end() + 1]):
            out.append((m.start(), m.end()))
    return out


def stray_openers(para):
    """An opening quotation mark just after a note's mark, which nothing in the paragraph closes, is the figure read
    twice."""
    for m in reversed(list(re.finditer(r"(?<=\]) ([‘“])(?=\w)", para))):
        a, b = ("‘", "’") if m.group(1) == "‘" else ("“", "”")
        rest = para[m.end():]
        if len(re.findall(rf"{b}(?!\w)", rest)) <= rest.count(a):
            para = para[:m.start()] + " " + para[m.end():]
    return para


def stray_marks(para):
    """The readings take many a quotation mark for "*" or "•": each left in the text (the notes' marks are placed by
    now) is set as an opening or a closing mark, whichever the quotation marks before it in the paragraph call for;
    "• • •" and "•.." are an ellipsis."""
    para = re.sub(r"• ?• ?•|•\s?\.\.\.?", "...", para)
    head = re.match(r"(?:\[\^\d+\]: |> \+ |> |\+ |\{\w[\w-]*\} )*", para).end()
    out, depth, i = [para[:head]], 0, head
    for m in re.finditer(r"[‘’*•]", para[head:]):
        a = head + m.start()
        out.append(para[i:a])
        c = m.group()
        if c == "‘":
            depth += 1
            out.append(c)
        elif c == "’":
            if not (a + 1 < len(para) and para[a + 1].isalpha() and a and para[a - 1].isalpha()):
                depth = max(0, depth - 1)        # not an apostrophe
            out.append(c)
        elif depth:
            depth -= 1
            while out and out[-1].endswith(" "):
                out[-1] = out[-1][:-1]
            out.append("’")
        else:
            depth += 1
            out.append("‘")
            i = a + 1
            while i < len(para) and para[i] == " ":
                i += 1
            continue
        i = a + 1
    out.append(para[i:])
    return "".join(out)


def printed_style(s):
    """As the book sets them: ellipses spaced (". . .", and four dots set off from the word, "before . . . . as";
    after the two sentences they end, "to light. . . . Nothing", a full stop and three)."""
    s = re.sub(r"(?<=\w) ?\.\.\.\.", " . . . .", s)
    s = s.replace("to light . . . .", "to light. . . .").replace("Mr Squeers . . . .", "Mr Squeers. . . .")
    s = re.sub(r"“\s?\.\.\.\s?", "“. . . ", s)
    s = re.sub(r"\s?\.\.\.(?=\S)(?![”’.])", " . . . ", s)
    s = re.sub(r"\s?\.\.\.", " . . .", s)
    return s


def main():
    lines = TEXT.read_text(encoding="utf-8").split("\n")
    # pass 1: number the notes
    seq, on_page, chapter, page = 0, 0, "Preface", None
    in_chapter = 0    # the book numbers its notes afresh in each chapter
    printed = {}      # the EPUB's number -> the figure the book prints
    notes = {}        # line index -> (page, number, chapter, text)
    report = []
    last = None       # the line index of the last note, which a "[+]" line carries on
    for i, l in enumerate(lines):
        m = re.match(r"<!-- Page (\d+)", l)
        if m:
            page, on_page = int(m.group(1)), 0
        elif re.match(r"#{1,2} ", l):
            chapter = l.lstrip("# ")
            in_chapter = 0
        elif l.startswith("[+] "):
            if last is None:
                sys.exit(f"page {page}: a note carried on with no note before it")
            if notes[last][0] in NOTE_IN_NOTE:      # the note on a note is whole; the note it belongs to carries on
                last = sorted(notes)[-2]
            p0, n0, ch0, b0 = notes[last]
            notes[last] = (p0, n0, ch0, (b0[:-1] + l[4:]) if b0.endswith("-") else b0 + " " + l[4:])
            lines[i] = None
        elif re.match(r"\[[^\]]*\] ", l):
            seq += 1
            on_page += 1
            in_chapter += 1
            printed[seq] = on_page
            mark, body = re.match(r"\[([^\]]*)\] (.*)", l).groups()
            body = re.sub(rf"^(?:{SYMBOL}\s?)+", "", body)   # a mark read twice ("1 ° Cf.")
            if mark.isdigit() and int(mark) != on_page and not (page in NOTE_IN_NOTE and int(mark) == 1):
                report.append(f"| {page} | {chapter} | note {on_page} on the page | figure read as {mark} |")
            notes[i] = (page, seq, chapter, body)
            last = i
    # pass 2: the marks, page by page
    by_page = {}
    for i, (p, n, ch, _) in notes.items():
        by_page.setdefault(p, []).append(n)
    out, page, cur_chapter = [], None, "Preface"
    unmatched = 0
    page_lines = []

    def emit_page():
        nonlocal unmatched
        if page is None:
            return
        nums = by_page.get(page, [])
        inner = None
        if page in NOTE_IN_NOTE:
            inner, nums = nums[-1], nums[:-1]
            old, new = NOTE_IN_NOTE[page]
            k = next(k for k, l in enumerate(page_lines) if l.startswith(f"[^{nums[-1]}]: "))
            if page_lines[k].count(old) != 1:
                sys.exit(f"NOTE_IN_NOTE[{page}]: {old!r} not in note {nums[-1]}")
            page_lines[k] = page_lines[k].replace(old, new.replace("⟨⟩", f"[^{inner}]"))
        # a mark settled in MARKS may stand in a heading (Appendix X's title)
        body_idx = [j for j, l in enumerate(page_lines)
                    if l and not l.startswith(("<!--", "[^", "{figure", "{signature", "{qsource")) and (page in MARKS or not l.startswith("#"))]
        joined = SEP.join(page_lines[j] for j in body_idx)
        if page not in MARKS and nums and len(candidates(joined, {printed[n] for n in nums})) != len(nums):
            auto = (vision_marks(page, len(nums)) or vision_marks(page, len(nums), "ia", stars=False)
                    or vision_marks(page, len(nums), "ia"))
            if auto:
                pairs = []
                for glued, bare, word, before in auto:  # the reading kept the mark as Vision read it, or lost it
                    pair = None
                    for strict, k in [(s, k) for s in (True, False) for k in range(len(before) + 1)]:
                        # the fewest words before it that find it once: first as read with a mark, then without
                        nxt = bare[len(word):]
                        mark = r"\s?[!?1234¹²³lt‘’'“]\s?" if strict else r"(?:\s?[!?1234¹²³lt‘’'“]\s?)?"
                        target = re.escape(word) + mark + (re.escape(nxt) + "?" if nxt else "")
                        pat = r"\s+".join([re.escape(w) for w in before[len(before) - k:]] + [target]) + r"(?![\w’])"
                        hits = [h.group(0) for h in re.finditer(pat, joined)]
                        if len(hits) == 1 and joined.count(hits[0]) == 1:
                            head = hits[0][:hits[0].rindex(word)]
                            tail = hits[0][len(head) + len(word):].strip(" !?1234¹²³lt‘’'“")
                            pair = (hits[0], head + word + "⟨⟩" + tail)
                            break
                    pairs.append(pair)
                if all(pairs):
                    MARKS[page] = pairs
        if page in MARKS:
            fixes = MARKS[page]     # a mark "⟨=⟩" repeats the note before (the book sets one note's figure twice)
            if sum(new.count("⟨⟩") for _, new in fixes) != len(nums):
                sys.exit(f"MARKS[{page}]: {len(fixes)} marks for notes {nums}")
            it, n = iter(nums), None
            for old, new in fixes:
                if joined.count(old) != 1:
                    sys.exit(f"MARKS[{page}]: {old!r} occurs {joined.count(old)} times")
                while "⟨⟩" in new:
                    n = next(it)
                    new = new.replace("⟨⟩", f"[^{n}]", 1)
                joined = joined.replace(old, new.replace("⟨=⟩", f"[^{n}]"))
            spans = []
        else:
            spans = candidates(joined, {printed[n] for n in nums}) if nums else []   # figures as printed: per page
            if nums and len(spans) < len(nums):
                more = sorted(set(spans) | set(stray_quotes(joined)))
                if len(more) == len(nums):
                    spans = more
        if nums and page not in MARKS and len(spans) != len(nums):
            unmatched += 1
            report.append(f"| {page} | {cur_chapter} | notes {', '.join(map(str, nums))} | "
                          f"{len(spans)} marks found: {'; '.join(repr(joined[max(0, a - 15):b]) for a, b in spans)} |")
            spans = []
        for (a, b), n in sorted(zip(spans, nums), reverse=True):
            joined = joined[:a] + f"[^{n}]" + joined[b:]
        new = joined.split(SEP) if body_idx else []
        for j, k in enumerate(body_idx):
            page_lines[k] = new[j]
        out.extend(page_lines)

    for i, l in enumerate(lines):
        if l is None:
            continue
        if l.startswith("<!-- Page"):
            emit_page()
            page = int(re.match(r"<!-- Page (\d+)", l).group(1))
            page_lines = [l]
            continue
        if re.match(r"#{1,2} ", l):
            cur_chapter = l.lstrip("# ")
        if i in notes:
            _, n, _, body = notes[i]
            l = f"[^{n}]: {body}"
        page_lines.append(l)
    emit_page()
    text = "\n".join(l for l in out if l is not None)
    for old, new in FIXES:
        if text.count(old) != 1:
            sys.exit(f"FIXES: {old!r} occurs {text.count(old)} times")
        text = text.replace(old, new)
    text = text.replace("Brit. Fourn.", "Brit. Journ.")          # the italic J read as F
    text = "\n".join(stray_openers(l) if l.startswith(("#", "<!--")) else stray_openers(stray_marks(l))
                     for l in text.split("\n"))
    OUT.write_text(printed_style(text), encoding="utf-8")
    REPORT.write_text("# Notes to check on the scan\n\n| PDF | chapter | notes | problem |\n|---|---|---|---|\n"
                      + "\n".join(report) + "\n", encoding="utf-8")
    print(f"{len(notes)} notes; {unmatched} pages with marks to settle; {len(report)} lines in {REPORT.name}")


if __name__ == "__main__":
    main()
