"""placement_check.py: the board as JLCPCB should place it, for checking against JLCPCB's placement preview.

Draws the top side from the JSON that placement_dump.py writes (pads, outline, footprints): every pad grey, the parts JLCPCB places outlined, and pin 1 of every
part whose orientation matters filled red and labelled with what to look for on JLCPCB's model.
Usage: python placement_check.py placement.json out.png
"""
import json, math, sys
from PIL import Image, ImageDraw, ImageFont

CHECK = {  # ref: what pin 1 is and how to recognise it on JLCPCB's model (audit of 2026-12-14, H1)
    "U4": "BMP581: pin 1 VDDIO top right; dot top right (Bosch top view, Fig. 23)",
    "U2": "SHT40: pin 1 SDA top left; laser dot top left",
    "U5": "SGP40: pin 1 VDD top left; die-pad chamfer top left",
    "U7": "EEPROM SOIC-8: pin 1 top left; dot / bevel on the pin-1 side",
    "D1": "LED: pad 1 cathode on the left; cathode mark left",
    "J2": "Qwiic: pin 1 GND on the left; opening toward the bottom edge",
    "F1": "Fuse: not polarized",
}
BELOW = {"U5"}  # labels that would sit on a neighbour
NOT_PLACED = {"MP1", "TP1", "TP2", "TP3", "TP4", "J1"}
d = json.load(open(sys.argv[1]))
xs = [v for e in d["edge"] for v in (e[1], e[3])]; ys = [v for e in d["edge"] for v in (e[2], e[4])]
x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys)
K, M, TH = 44, 40, 330  # px per mm, margin, table height
W, H = int((x1 - x0) * K + 2 * M), int((y1 - y0) * K + 2 * M)
img = Image.new("RGB", (W, H + TH), "white"); g = ImageDraw.Draw(img)
P = lambda x, y: (M + (x - x0) * K, M + (y - y0) * K)
try:
    F = ImageFont.truetype("arial.ttf", 18); FB = ImageFont.truetype("arialbd.ttf", 20); FS = ImageFont.truetype("arial.ttf", 15)
except OSError:
    F = FB = FS = ImageFont.load_default()
for e in d["edge"]:  # 0 segment, 1 rect, 2 arc, 3 circle
    if e[0] == 2:
        cx, cy = e[5], e[6]; r = math.hypot(e[1] - cx, e[2] - cy)
        a0 = math.degrees(math.atan2(e[2] - cy, e[1] - cx)); a1 = math.degrees(math.atan2(e[4] - cy, e[3] - cx))
        pts = []
        sweep = (a1 - a0) % 360
        if sweep > 180: a0, sweep = a1, 360 - sweep
        for i in range(21):
            a = math.radians(a0 + sweep * i / 20); pts.append(P(cx + r * math.cos(a), cy + r * math.sin(a)))
        g.line(pts, fill="black", width=3)
    else:
        g.line([P(e[1], e[2]), P(e[3], e[4])], fill="black", width=3)
for fp in d["fps"]:
    placed = fp["ref"] not in NOT_PLACED
    for p in fp["pads"]:
        red = fp["ref"] in CHECK and fp["ref"] != "F1" and p["n"] == "1"
        g.polygon([P(*q) for q in p["pts"]], fill=(214, 40, 40) if red else (150, 150, 150) if placed else (205, 205, 205))
    if placed:
        b = fp["bb"]; g.rectangle([P(b[0], b[1]), P(b[2], b[3])], outline=(40, 90, 200) if fp["ref"] in CHECK else (120, 120, 120), width=2)
        lab = fp["ref"]; tx, ty = P(b[0], b[3] + 0.55) if fp["ref"] in BELOW else P(b[0], b[1] - 0.5); g.text((tx, ty), lab, fill="black", font=FB if fp["ref"] in CHECK else F)
g.text((M, H - 30), "Top side, as seen from above (as in JLCPCB's preview). Red: pin 1. Blue box: check its orientation. "
       "Grey pads not boxed: not placed by JLCPCB.", fill="black", font=FS)
y = H + 6
g.text((M, y), "Check each in JLCPCB's placement preview (and again in its placement confirmation after ordering):", fill="black", font=FB)
for ref, txt in CHECK.items():
    y += 30
    g.rectangle([M, y + 4, M + 14, y + 18], fill=(214, 40, 40) if ref != "F1" else (150, 150, 150))
    g.text((M + 24, y), "%s  %s" % (ref, txt), fill="black", font=F)
g.text((M, y + 40), "A part placed 180 degrees round kills the board (audit H1, finding ECR6-53). Record the result with the date in jlc_rotations.csv.", fill=(150, 0, 0), font=FS)
img.save(sys.argv[2]); print("wrote", sys.argv[2], img.size)
