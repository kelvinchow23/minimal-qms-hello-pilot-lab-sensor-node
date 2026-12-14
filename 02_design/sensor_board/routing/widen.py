"""Freerouting's user setting routes GND at the board minimum (0.20 mm). Widen every track under 0.25 mm to 0.25 mm,
then put back to its old width any track that DRC then finds too close to something (a neck into a fine-pitch pad).
   python.exe widen.py <board.kicad_pcb> <kicad-cli.exe> <work dir>"""
import json
import subprocess
import sys

import pcbnew

pcb, kc, work = sys.argv[1:4]
MM = pcbnew.FromMM
b = pcbnew.LoadBoard(pcb)
old = {}
for t in b.GetTracks():
    if t.Type() == pcbnew.PCB_TRACE_T and t.GetWidth() < MM(0.25):
        old[(t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y)] = t.GetWidth()
        t.SetWidth(MM(0.25))
b.Save(pcb)
for rnd in range(4):
    out = work + "/widen_drc.json"
    subprocess.run([kc, "pcb", "drc", "--severity-error", "--format", "json", "-o", out, pcb], capture_output=True)
    bad = []
    for v in json.load(open(out))["violations"]:
        if v["type"] in ("clearance", "copper_edge_clearance", "hole_clearance", "items_not_allowed"):
            bad += [i for i in v["items"] if i["description"].startswith("Track")]
    if not bad:
        break
    b = pcbnew.LoadBoard(pcb)
    n = 0
    for t in b.GetTracks():
        if t.Type() != pcbnew.PCB_TRACE_T:
            continue
        key = (t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y)
        if key not in old:
            continue
        for i in bad:
            px, py = MM(i["pos"]["x"]), MM(i["pos"]["y"])
            if t.HitTest(pcbnew.VECTOR2I(px, py), MM(0.05)):
                t.SetWidth(old[key])
                n += 1
                break
    b.Save(pcb)
    if not n:
        break
b = pcbnew.LoadBoard(pcb)
thin = sum(1 for t in b.GetTracks() if t.Type() == pcbnew.PCB_TRACE_T and t.GetWidth() < MM(0.25))
print("widened", len(old), "left narrow", thin)
