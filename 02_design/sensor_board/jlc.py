# KiCad placement file + the sensor-board BOM (bom.csv) -> JLCPCB assembly BOM and CPL.
#   jlc.py <pos.csv> <bom.csv> <outdir>
# Only lines bought from JLCPCB are assembled there. A part from another supplier (the socket J1, bought loose and
# soldered by the builder) is left out of both files and listed as fitted by hand.
# Rotation corrections (JLCPCB's part models against KiCad's footprints), checked part by part in
# JLCPCB's placement preview, are in jlc_rotations.csv beside this script. They go into the exported
# CPL only, never the footprints (kicad-design skill, Releasing 4).
import csv, sys, os

# Some models are also centred differently from the footprint's origin (a through-hole socket whose KiCad origin is
# pin 1): offset_x_mm and offset_y_mm move the CPL point, in CPL coordinates (Mid X, Mid Y).
_CORR = list(csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "jlc_rotations.csv"), encoding="utf-8")))
ROT = {r["ref"]: float(r["correction_deg"]) for r in _CORR}
OFF = {r["ref"]: (float(r.get("offset_x_mm") or 0), float(r.get("offset_y_mm") or 0)) for r in _CORR}

pos_f, bom_f, out = sys.argv[1:4]
pos = list(csv.DictReader(open(pos_f, encoding="utf-8")))
bom_all = [r for r in csv.DictReader(open(bom_f, encoding="utf-8")) if r["designators"].strip()]
bom = [r for r in bom_all if r["supplier"] == "JLCPCB"]
by_hand = sorted(d for r in bom_all if r["supplier"] != "JLCPCB" for d in r["designators"].split())
pos = [p for p in pos if p["Ref"] not in by_hand]
by_ref = {}
for r in bom:
    for d in r["designators"].split():
        by_ref[d] = r
placed = {p["Ref"] for p in pos}
missing = sorted(placed - set(by_ref))
unplaced = sorted(set(by_ref) - placed)
no_lcsc = sorted(d for d, r in by_ref.items() if r["supplier"] != "JLCPCB" or not r["supplier_pn"].startswith("C"))
with open(os.path.join(out, "LSN-A-0002_jlc_bom_rev_A.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
    for r in bom:
        fp = r["notes"].replace("Footprint ", "").split(";")[0].strip()
        w.writerow([r["manufacturer_pn"], ",".join(r["designators"].split()), fp, r["supplier_pn"]])
with open(os.path.join(out, "LSN-A-0002_jlc_cpl_rev_A.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
    for p in sorted(pos, key=lambda p: (p["Ref"][0], int("".join(c for c in p["Ref"] if c.isdigit()) or 0))):
        dx, dy = OFF.get(p["Ref"], (0.0, 0.0))
        w.writerow([p["Ref"], "%.3fmm" % (float(p["PosX"]) + dx), "%.3fmm" % (float(p["PosY"]) + dy),
                    "Top" if p["Side"].lower().startswith("t") else "Bottom", "%g" % ((float(p["Rot"]) + ROT.get(p["Ref"], 0)) % 360)])
print("jlc: rotation corrections %s; offsets %s" % (ROT or "none", {k: v for k, v in OFF.items() if v != (0.0, 0.0)} or "none"))
print("jlc: %d placed, %d BOM lines; placed without a BOM line: %s; BOM without placement: %s; no LCSC number: %s; "
      "fitted by hand, not in the files: %s" % (len(pos), len(bom), missing or "none", unplaced or "none", no_lcsc or "none",
                                                 by_hand or "none"))
