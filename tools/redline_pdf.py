"""Mark up the build documents as they stood before build B001's corrections, from redlines.csv.

Run from the LSN repo root. Inputs: the three PDFs as approved for build (taken from git), redlines.csv.
Outputs: 02_design/build_document/redlines/<name>_redlined.pdf, one per document.
Each correction is struck through in red where its old text is found, with its number beside it; the last
pages list every correction for that document: where, the old text, the new text and the reason.
"""
import csv
import re
import sys
import textwrap

import pymupdf

OLD = sys.argv[1]
OUT = "02_design/build_document/redlines/"
RED = (0.8, 0, 0)
DOCS = {
    "ins": ("LSN-A-0001_assembly_instructions_rev_A.pdf", "Assembly instructions"),
    "A03": ("LSN-A-0001-A03_test_rev_A.pdf", "A03 Test procedure"),
    "A04": ("LSN-A-0001-A04_traveller_rev_A.pdf", "A04 Build traveller"),
}
# Which document each correction belongs to, and words to look for when the old text is not printed as written.
HOME = {"RL-001": ("ins", ["Step 4"]), "RL-002": ("ins", ["ECX-0001", "SanDisk"]), "RL-003": ("ins", ["ECP-0001", "5.1 V"]),
        "RL-004": ("ins", []), "RL-005": (None, []), "RL-006": ("ins", []), "RL-007": ("ins", []),
        "RL-008": ("ins", ["HWN-0006"]), "RL-009": ("A03", []), "RL-010": ("ins", []), "RL-011": ("ins", []),
        "RL-012": ("A04", []), "RL-013": ("A03", []), "RL-014": (None, []), "RL-015": ("A03", ["Step 4 (temperature)", "Step 4"]),
        "RL-016": ("ins", ["HWB-0036"]), "RL-017": ("ins", ["Hostname = serial number"])}
ALSO = {"RL-012": ["ins", "A03"], "RL-015": ["A04"]}

reds = list(csv.DictReader(open("02_design/build_document/redlines.csv", encoding="utf-8")))
clean = lambda t: re.sub(r"[*`]", "", t or "").strip()


def find(doc, text, extra):
    """(page index, rects) of the old text: the whole sentence if it can be found, else its first words, else a keyword."""
    words = clean(text).split()
    tries = []
    if words:
        first = re.split(r"(?<=[.;:]) ", clean(text))[0]
        tries += [first, " ".join(words[:12]), " ".join(words[:6])]
    for probe in tries:
        if len(probe) < 8:
            continue
        for i, pg in enumerate(doc):
            r = pg.search_for(probe)
            if r:
                return i, r, True
    for probe in extra:
        for i, pg in enumerate(doc):
            r = pg.search_for(probe)
            if r:
                return i, r[:1], False
    return None, [], False


report = []
for key, (name, title) in DOCS.items():
    doc = pymupdf.open(OLD + "/" + name)
    listed = []
    notes = {}
    taken = set()
    for r in reds:
        home, extra = HOME[r["id"]]
        if home != key and key not in ALSO.get(r["id"], []):
            continue
        i, rects, exact = find(doc, r["was"], extra)
        where = "not marked on a page"
        if rects:
            pg = doc[i]
            if exact:
                # strike every sentence of the old text that is printed on this page, not only the first
                for sent in re.split(r"(?<=[.;:]) ", clean(r["was"]))[1:]:
                    if len(sent) >= 8:
                        rects = rects + pg.search_for(sent)
                for q in rects:
                    a = pg.add_strikeout_annot(q)
                    a.set_colors(stroke=RED)
                    a.set_info(title=r["id"], content="Now: " + clean(r["now"]))
                    a.update()
            else:
                a = pg.add_rect_annot(rects[0] + (-2, -2, 2, 2))
                a.set_colors(stroke=RED)
                a.set_border(width=1.2)
                a.set_info(title=r["id"], content="Now: " + clean(r["now"]))
                a.update()
            x0 = 8      # in the left margin, level with the mark, so the label never covers text
            y0 = rects[0].y0
            while (i, round(y0 / 16)) in taken:      # two corrections at one place: the later label goes below
                y0 += 16
            taken.add((i, round(y0 / 16)))
            pg.insert_text((x0, y0 + 6), r["id"], fontsize=7, color=RED, fontname="hebo")
            pg.insert_text((x0, y0 + 13), r["raised"], fontsize=5.5, color=RED, fontname="helv")   # the date it was raised
            pg.draw_line((x0, y0 + 15), (x0 + 30, y0 + 15), color=RED, width=0.8)
            if not exact:      # a boxed mark also carries its number under the box, where nothing is printed there
                spot = pymupdf.Rect(rects[0].x0, rects[0].y1 + 2, rects[0].x0 + 22, rects[0].y1 + 8)
                if not any(pymupdf.Rect(w[:4]).intersects(spot) for w in pg.get_text("words")):
                    pg.insert_text((spot.x0, spot.y1 - 1), r["id"], fontsize=5, color=RED, fontname="hebo")
            notes.setdefault(i, []).append(f"{r['id']} ({r['raised']})  now:  " + clean(r["now"]))
            where = f"page {i + 1}, " + ("old text struck through" if exact else "line boxed")
        listed.append((r, where))
        report.append((r["id"], key, where))
    # the new text, in red, in the free space under the page's content (where there is room)
    for i, items in notes.items():
        pg = doc[i]
        blocks = [b for b in pg.get_text("blocks") if b[4].strip()]
        footer = min([b[1] for b in blocks if b[1] > pg.rect.height - 60] or [pg.rect.height - 40])
        used = [b[3] for b in blocks if b[3] < footer]
        used += [im["bbox"][3] for im in pg.get_image_info() if im["bbox"][3] < footer + 30]
        used += [d["rect"].y1 for d in pg.get_drawings() if d["rect"].y1 < footer + 30 and d["rect"].height < pg.rect.height * 0.9]
        yy = max(used or [60]) + 16
        for it in items:
            lines = textwrap.wrap(it, 118)
            need = len(lines) * 10 + 6
            if yy + need > footer - 6:
                break
            for ln in lines:
                pg.insert_text((50, yy), ln, fontsize=7.5, color=RED, fontname="helv")
                yy += 10
            yy += 6
    # the list pages
    W, H = doc[0].rect.width, doc[0].rect.height
    pg = doc.new_page(width=W, height=H)
    y = 50

    def put(text, size=9, color=(0, 0, 0), font="helv", indent=0, gap=3):
        global pg, y
        width = int((W - 100 - indent) / (size * 0.5))
        for para in str(text).split("\n"):
            for ln in textwrap.wrap(para, width) or [""]:
                if y > H - 50:
                    pg = doc.new_page(width=W, height=H)
                    y = 50
                pg.insert_text((50 + indent, y), ln, fontsize=size, color=color, fontname=font)
                y += size + 3
        y += gap

    put(f"Redlines: {title}, LSN-A-0001 rev A", 14, RED, "hebo", gap=6)
    dates = sorted(r["raised"] for r, _ in listed)
    if dates:
        put(f"{len(listed)} corrections, raised {dates[0]} to {dates[-1]}. Each mark on the pages carries its number and the date it was raised.", 9, RED, gap=6)
    put("This is the document as it stood on 2026-12-02, approved for build at G2, before build B001. The red marks are the "
        "corrections found while building and testing the two units. They were added to this copy afterwards by the AI agent, "
        "from 02_design/build_document/redlines.csv; they are not hand markup by the builder. Each number is listed below with "
        "the old text, the new text and the reason. All corrections are in the released document "
        "(03_build_package/, file names ending _rev_A_261204). Pictures were also rendered again for the released document "
        "(orange housing, 72 mm wide, 10 inserts); those are not marked here.", 9, gap=10)
    for r, where in listed:
        put(f"{r['id']}   {r['raised']}   {r['where']}   ({where})", 9.5, RED, "hebo")
        if clean(r["was"]):
            put("Was:  " + clean(r["was"]), 8.5, (0.35, 0.35, 0.35), indent=12)
        put("Now:  " + clean(r["now"]), 8.5, indent=12)
        put("Why:  " + clean(r["reason"]) + "   Raised by: " + clean(r["raised_by"]), 8.5, (0.35, 0.35, 0.35), indent=12, gap=9)
    out = OUT + name.replace(".pdf", "_redlined.pdf")
    doc.save(out, garbage=3, deflate=True)
    print(out, doc.page_count, "pages,", len(listed), "corrections")
for row in report:
    print(row)
