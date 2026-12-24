#!/usr/bin/env python3
"""Cut the 23 photographs of the plates (twelve leaves after the Appendix, PDF pages 360-371) from the scan:
artwork/plate-N.jpg, as baseline RGB JPEG (Kindle readers want baseline). Each photograph is found as the large dark
block on its half of the page (the plates print two to a page, one on p. 363), cut to it, and turned upright where the
page sets it sideways. The captions are typed in proofreading/plates.md.

    python3 scripts/figures.py
"""
import sys
from pathlib import Path

from PIL import Image, ImageFilter, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crops  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
LONGEST = 1600          # pixels on the longer side, at most

# PDF page -> (its plates' numbers, top to bottom as scanned; quarter turns clockwise to set them upright)
PAGES = {360: ([1, 2], 1), 361: ([3, 4], 1), 362: ([5, 6], 1), 363: ([7], 0), 364: ([8, 9], 1),
         365: ([10, 11], 1), 366: ([12, 13], 0), 367: ([14, 15], 0), 368: ([16, 17], 0), 369: ([18, 19], 1),
         370: ([20, 21], 1), 371: ([22, 23], 1)}


def runs(profile, need, gap=25):
    """The longest stretch where the profile reaches `need`, bridging gaps of up to `gap` pixels."""
    best, start, last = (0, 0), None, None
    for i, v in enumerate(profile + [0] * (gap + 1)):
        if v >= need:
            if start is None:
                start = i
            last = i
        elif start is not None and i - last > gap:
            if last - start > best[1] - best[0]:
                best = (start, last + 1)
            start = None
    return best


def photo(img):
    """The photograph in this part of the page: rows and columns that are mostly dark."""
    g = img.convert("L").filter(ImageFilter.MedianFilter(5))
    w, h = g.size
    dark = g.point(lambda v: 255 if v < 185 else 0)
    px = dark.load()
    cols = [sum(1 for y in range(0, h, 4) if px[x, y]) * 4 for x in range(w)]
    x0, x1 = runs(cols, 0.25 * h)
    rows = [sum(1 for x in range(x0, x1, 4) if px[x, y]) * 4 for y in range(h)]
    y0, y1 = runs(rows, 0.5 * (x1 - x0))
    cols = [sum(1 for y in range(y0, y1, 4) if px[x, y]) * 4 for x in range(w)]
    x0, x1 = runs(cols, 0.5 * (y1 - y0))
    return img.crop((x0, y0, x1, y1))


def main():
    out_dir = ROOT / "artwork"
    for pdf, (nums, turns) in PAGES.items():
        page = crops.page_image(pdf).convert("L")
        w, h = page.size
        parts = [page] if len(nums) == 1 else [page.crop((0, 0, w, h // 2)), page.crop((0, h // 2, w, h))]
        if turns:           # turned, the first plate stands lower on the scanned page
            nums = nums[::-1]
        for n, part in zip(nums, parts):
            im = photo(part)
            if turns:
                im = im.rotate(-90 * turns, expand=True)
            im = ImageOps.autocontrast(im.filter(ImageFilter.GaussianBlur(1.0)), cutoff=(0.3, 0.3))
            if max(im.size) > LONGEST:
                f = LONGEST / max(im.size)
                im = im.resize((round(im.width * f), round(im.height * f)), Image.LANCZOS)
            out = out_dir / f"plate-{n}.jpg"
            im.convert("RGB").save(out, "JPEG", quality=85, progressive=False, optimize=True)
            print(out.relative_to(ROOT), im.size, f"{out.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
