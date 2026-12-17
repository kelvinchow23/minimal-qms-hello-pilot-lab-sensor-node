"""Route the LSN sensor board with Freerouting. Run with KiCad's python, on a copy of the project:
   python.exe freeroute.py <board.kicad_pcb> <placement.json or -> [power_width_mm]
FR_KEEP=2: keep every track already on the board (drawn by draw_power.py) and lock it; Freerouting adds the rest.
FR_KEEP=1: keep the routing except round the BMP581 (an attempt, r8 to r11). Unset: remove every track.
placement.json: {"REF": [x, y, rot_deg], ...} moves parts before routing (the housing-fixed parts are never listed).
Steps: net classes into the project file; every track, via and ground pour removed; tracks and vias kept off the
screw head round MP1; Specctra DSN exported (no via in a pad, vias shown 0.4 mm larger so each ends at least
0.2 mm from every pad, as the JLCPCB rule file asks); Freerouting 2.6.0 headless; session imported; vias back to
0.6/0.3; the two ground pours on the block put back. Zones are filled by kicad-cli drc --refill-zones --save-board.
Adapted from the photoreactor boards' fr_route.py (2026-12-09)."""
import json
import os
import re
import subprocess
import sys

import pcbnew

MM = pcbnew.FromMM
JAVA = "C:/Users/kthch/tools/freerouting/jre/bin/java.exe"
JAR = "C:/Users/kthch/tools/freerouting/freerouting-2.6.0.jar"
pcb_path, place = sys.argv[1], sys.argv[2]
PW = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5

# --- net classes: signal 0.25 mm, power from the intent list (design_notes, "Net intent")
pro = pcb_path.replace(".kicad_pcb", ".kicad_pro")
d = json.load(open(pro, encoding="utf8"))
ns = d["net_settings"]
base = dict(ns["classes"][0])
base.update(name="Default", track_width=0.25, clearance=0.2, via_diameter=0.6, via_drill=0.3)
pw = dict(base, name="Power", track_width=PW, priority=0)
ns["classes"] = [base, pw]
ns["netclass_patterns"] = [{"netclass": "Power", "pattern": p} for p in ("*+3V3_IN",)]
json.dump(d, open(pro, "w", encoding="utf8", newline="\n"), indent=2)

b = pcbnew.LoadBoard(pcb_path)
REF = lambda r: next(f for f in b.GetFootprints() if f.GetReference() == r)
if place != "-":
    for ref, (x, y, r) in json.load(open(place)).items():
        fp = REF(ref)
        fp.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y)))
        fp.SetOrientationDegrees(r)
MP1 = REF("MP1").GetPosition()
MP1 = (MP1.x / 1e6, MP1.y / 1e6)
# J1's 5 V pins (2 and 4) are not connected and keep 0.5 mm from all copper (a local pad clearance the DSN does not carry)
J1_5V = [(p.GetPosition().x / 1e6, p.GetPosition().y / 1e6) for p in REF("J1").Pads() if p.GetNumber() in ("2", "4")]
GONE = []          # removed objects stay referenced: freeing them breaks the board's lists
pours = []
for z in list(b.Zones()):
    if not z.GetIsRuleArea():
        o = z.Outline().Outline(0)
        pours.append(([(o.CPoint(i).x, o.CPoint(i).y) for i in range(o.PointCount())], z.GetLayer()))
        b.Remove(z)
        GONE.append(z)
OURS = ("Screw head and standoff", "Serial box and PN: no via", "5 V pin, not connected")
for z in list(b.Zones()):
    if z.GetIsRuleArea() and (z.GetZoneName() in OURS or z.GetZoneName().startswith("ROUTER ONLY")):
        b.Remove(z)
        GONE.append(z)
KEEP = os.environ.get("FR_KEEP") in ("1", "2")
DRAWN = os.environ.get("FR_KEEP") == "2"   # power and ground drawn by hand (draw_power.py): keep every track, lock it
if DRAWN:
    for t in b.GetTracks():
        t.SetLocked(True)
    print("drawn tracks kept and locked", len(list(b.GetTracks())))
elif not KEEP:
    for t in list(b.GetTracks()):
        b.Remove(t)
        GONE.append(t)
else:
    # keep the board's routing except round the BMP581 (U4): rip up every track within 1 mm of its mask opening, then
    # every track or via left leading nowhere; lock the rest so the router only adds the missing connections
    u4 = REF("U4")
    op = [g.GetBoundingBox() for g in u4.GraphicalItems() if g.GetLayer() == pcbnew.F_Mask][0]
    box = pcbnew.BOX2I(op.GetOrigin(), op.GetSize())
    box.Inflate(MM(1.0))
    for t in list(b.GetTracks()):
        if box.Intersects(t.GetBoundingBox()):
            b.Remove(t)
            GONE.append(t)
    pads = [q for f in b.GetFootprints() for q in f.Pads()]
    while True:
        tr = list(b.GetTracks())
        def touches(pt, me, layer):
            for t in tr:
                if t is me or t.GetNetCode() != me.GetNetCode():
                    continue
                if t.Type() == pcbnew.PCB_VIA_T:
                    if t.HitTest(pt):
                        return True
                elif (layer is None or t.GetLayer() == layer) and (t.GetStart() == pt or t.GetEnd() == pt or t.HitTest(pt, 1000)):
                    return True
            return any(q.GetNetCode() == me.GetNetCode() and (layer is None or q.IsOnLayer(layer)) and q.HitTest(pt) for q in pads)
        dead = []
        for t in tr:
            if t.Type() == pcbnew.PCB_VIA_T:
                ends = [q for u in tr if u is not t and u.Type() == pcbnew.PCB_TRACE_T and u.GetNetCode() == t.GetNetCode()
                        for q in (u.GetStart(), u.GetEnd())]
                hits = sum(1 for q in ends if t.HitTest(q))
                if hits < 2 and t.GetNetname() != "GND":
                    dead.append(t)
            elif not touches(t.GetStart(), t, t.GetLayer()) or not touches(t.GetEnd(), t, t.GetLayer()):
                dead.append(t)
        if not dead:
            break
        for t in dead:
            b.Remove(t)
            GONE.append(t)
    for t in b.GetTracks():
        t.SetLocked(True)
    print("kept and locked", len(list(b.GetTracks())))


def rule_area(x0, y0, x1, y1, name, tracks=True):
    z = pcbnew.ZONE(b)
    ls = pcbnew.LSET()
    ls.AddLayer(pcbnew.F_Cu)
    ls.AddLayer(pcbnew.B_Cu)
    z.SetLayerSet(ls)
    o = z.Outline()
    o.NewOutline()
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        o.Append(MM(x), MM(y))
    z.SetIsRuleArea(True)
    z.SetDoNotAllowTracks(tracks)
    z.SetDoNotAllowVias(True)
    z.SetDoNotAllowPads(False)
    z.SetDoNotAllowFootprints(False)
    z.SetDoNotAllowZoneFills(False)
    z.SetZoneName(name)
    b.Add(z)


# M2.5 pan head (4.5 mm) on top and the nylon standoff's 4.5 mm hex below: no track or via within 2.75 mm
hx, hy = MP1
rule_area(hx - 2.75, hy - 2.75, hx + 2.75, hy + 2.75, "Screw head and standoff")
# the serial-number box and the part number on the bottom silkscreen: no via under them (kicad-design, Layout 17)
rule_area(103.4, 112.9, 114.6, 118.3, "Serial box and PN: no via", tracks=False)
# The BMP581 (U4) has one solder-mask opening round all ten pads: no track may pass a pad of another net inside it.
# The router gets a keep-out over the opening (0.2 mm beyond it) that stands 0.21 mm back from every pad, just over
# its 0.2 mm clearance: a pad can be left outward, two neighbouring pads of one net can be joined, and no track fits
# past a pad of another net or across the middle. A keep-out that overlaps a pin is ignored by the router for that
# pin's net, hence the margin. The keep-out is taken out again after the import.
U4F = REF("U4")
ops = [g.GetBoundingBox() for g in U4F.GraphicalItems() if g.GetLayer() == pcbnew.F_Mask]
if ops:
    ox0, oy0, ox1, oy1 = (v / 1e6 for v in (ops[0].GetLeft(), ops[0].GetTop(), ops[0].GetRight(), ops[0].GetBottom()))
    cx, cy = (ox0 + ox1) / 2, (oy0 + oy1) / 2
    # the keep-out is the opening less the pads and stubs (0.21 mm apart, just over the router's 0.2 mm clearance, so no 0.25 mm track fits between): a keep-out that overlaps a pin is ignored
    # by the router for that pin's net
    ko = pcbnew.SHAPE_POLY_SET()
    ko.NewOutline()
    for x, y in ((ox0 - 0.2, oy0 - 0.2), (ox1 + 0.2, oy0 - 0.2), (ox1 + 0.2, oy1 + 0.2), (ox0 - 0.2, oy1 + 0.2)):
        ko.Append(MM(x), MM(y))
    cut = pcbnew.SHAPE_POLY_SET()
    for q in U4F.Pads():
        q.TransformShapeToPolygon(cut, pcbnew.F_Cu, MM(0.21), MM(0.002), pcbnew.ERROR_OUTSIDE)
    ko.BooleanSubtract(cut)
    ko.Fracture()
    for i in range(ko.OutlineCount()):
        z = pcbnew.ZONE(b)
        ls = pcbnew.LSET(); ls.AddLayer(pcbnew.F_Cu); z.SetLayerSet(ls)
        o = z.Outline(); o.NewOutline()
        ol = ko.Outline(i)
        for k in range(ol.PointCount()):
            o.Append(ol.CPoint(k).x, ol.CPoint(k).y)
        z.SetIsRuleArea(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True)
        z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False); z.SetDoNotAllowZoneFills(False)
        z.SetZoneName("ROUTER ONLY: U4 mask opening")
        b.Add(z)
    print("U4 keep-out outlines", ko.OutlineCount(), "points", sum(ko.Outline(i).PointCount() for i in range(ko.OutlineCount())))
# no track between J1's top row and the board edge (it splits the ground pour round J1): router only
J1Y = min(q.GetPosition().y for q in REF("J1").Pads()) / 1e6
if not KEEP or DRAWN:
    rule_area(100.3, 100.0, 117.7, J1Y - 0.85 - 0.05, "ROUTER ONLY: edge above J1")
for jx, jy in J1_5V:
    rule_area(jx - 1.15, jy - 1.15, jx + 1.15, jy + 1.15, "5 V pin, not connected")
b.Save(pcb_path)

dsn = pcb_path.replace(".kicad_pcb", ".dsn")
ses = pcb_path.replace(".kicad_pcb", ".ses")
for f in (dsn, ses):
    if os.path.exists(f):
        os.remove(f)
assert pcbnew.ExportSpecctraDSN(b, dsn), "DSN export failed"
txt = open(dsn, encoding="utf8").read()
k = txt.index('    (via "')
txt = txt[:k] + "    (control (via_at_smd off))\n" + txt[k:]
m = re.search(r'\(padstack "Via\[0-\d\]_(\d+):\d+_um"\n(?:\s*\(shape \(circle [\w.]+ \d+\)\)\n)+', txt)
assert m, "via padstack not found"
blk = re.sub(r"\(circle ([FB]\.Cu) %s\)" % m.group(1), lambda q: "(circle %s %d)" % (q.group(1), int(m.group(1)) + 400), m.group(0))
txt = txt.replace(m.group(0), blk)
# The SHT40 footprint's keep-out (no copper under the sensor) has notches that fit its pads exactly; the router adds
# its clearance to the keep-out and can then not leave the pads. In the router's copy it becomes the strip between
# the two pad columns; KiCad's DRC still checks the footprint's own keep-out.
i0 = txt.index('(image "Sensor_Humidity:Sensirion_DFN-4')
i1 = txt.index('(keepout "" (polygon F.Cu 0', i0)
i2 = txt.index('))', i1) + 2
# between the pad columns, and bands above and below the pads: with the router's 0.2 mm clearance a track can only
# leave a pad sideways, away from the sensor, which is what the footprint's keep-out allows
txt = txt[:i1] + ('(keepout "" (polygon F.Cu 0  -250 -750  250 -750  250 750  -250 750))\n'
                  '      (keepout "" (polygon F.Cu 0  -950 750  950 750  950 950  -950 950))\n'
                  '      (keepout "" (polygon F.Cu 0  -950 -950  950 -950  950 -750  -950 -750))') + txt[i2:]
open(dsn, "w", encoding="utf8", newline="\n").write(txt)
r = subprocess.run([JAVA, "-Xmx2g", "-jar", JAR, "-de", dsn + "+" + pro + "+" + pcb_path, "-do", ses], capture_output=True, text=True,
                   timeout=1800)
log = (r.stdout + r.stderr).splitlines()
for line in log:
    if "Auto-routing stage completed" in line or "Optimization was completed" in line or "not 45 degree" in line:
        print("FR:", line[line.find("]") + 2:][:170])
assert os.path.exists(ses), "no session file: " + " | ".join(log[-8:])
assert pcbnew.ImportSpecctraSES(b, ses), "SES import failed"
b.Save(pcb_path)

b = pcbnew.LoadBoard(pcb_path)
for t in b.GetTracks():
    t.SetLocked(False)
for z in list(b.Zones()):
    if z.GetIsRuleArea() and z.GetZoneName().startswith("ROUTER ONLY"):
        b.Remove(z)
        GONE.append(z)
pads = [q for f in b.GetFootprints() for q in f.Pads()]
for t in list(b.GetTracks()):
    if t.Type() == pcbnew.PCB_VIA_T and any(q.GetNetCode() == t.GetNetCode() and q.HitTest(t.GetPosition()) for q in pads):
        b.Remove(t)
        GONE.append(t)
        print("via in a pad removed at", t.GetPosition().x / 1e6, t.GetPosition().y / 1e6)
n = 0
for t in list(b.GetTracks()):
    if t.Type() == pcbnew.PCB_VIA_T:
        t.SetWidth(pcbnew.F_Cu, MM(0.6))
        t.SetDrill(MM(0.3))
        n += 1
    elif t.GetLength() < MM(0.02):
        b.Remove(t)
        GONE.append(t)
for pts, layer in pours:
    z = pcbnew.ZONE(b)
    z.SetLayer(layer)
    o = z.Outline()
    o.NewOutline()
    for x, y in pts:
        o.Append(x, y)
    z.SetNet(b.FindNet("GND"))
    z.SetLocalClearance(MM(0.25))
    z.SetMinThickness(MM(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(MM(0.3))
    z.SetThermalReliefSpokeWidth(MM(0.4))
    b.Add(z)
b.Save(pcb_path)
print("vias", n, "pours back", len(pours))
