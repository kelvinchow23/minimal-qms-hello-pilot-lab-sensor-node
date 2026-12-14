"""Draw the LSN sensor board's power and ground by hand (kicad-design, Routing 11: critical nets first, drawn
deliberately, then locked), on the placement chosen by the rounds (r4) with C5, C6 and C8 turned so each
capacitor's supply and ground pads face the pins they serve. Also drawn: the BMP581's and SHT40's bus exits,
the only way out of that corner. Every track and via is removed first. Then freeroute.py with FR_KEEP=2 routes
the rest round these locked tracks.
   python.exe draw_power.py <board.kicad_pcb>   (on the r4 board: placement_r4.json applied)
Coordinates in mm. F = top, B = bottom. Widths: +3V3_IN 0.5 mm (Power class); the rest 0.25 mm (design notes,
"Net intent": 250 mA at most, and the fine-pitch sensor pads take no wider track)."""
import sys

import pcbnew

MM = pcbnew.FromMM
pcb = sys.argv[1]
b = pcbnew.LoadBoard(pcb)
F = {f.GetReference(): f for f in b.GetFootprints()}
GONE = []
for t in list(b.GetTracks()):
    b.Remove(t)
    GONE.append(t)
for ref in ("C5", "C6", "C8"):
    F[ref].SetOrientationDegrees((F[ref].GetOrientationDegrees() + 180) % 360)


def net(name):
    for code, n in b.GetNetsByNetcode().items():
        if n.GetNetname() == name or n.GetNetname().endswith("/" + name):
            return n
    raise KeyError(name)


def path(name, layer, pts, w=0.25):
    n = net(name)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(pcbnew.VECTOR2I(MM(x0), MM(y0)))
        t.SetEnd(pcbnew.VECTOR2I(MM(x1), MM(y1)))
        t.SetWidth(MM(w))
        t.SetLayer(pcbnew.F_Cu if layer == "F" else pcbnew.B_Cu)
        t.SetNet(n)
        t.SetLocked(True)
        b.Add(t)


def via(name, x, y):
    v = pcbnew.PCB_VIA(b)
    v.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y)))
    v.SetWidth(MM(0.6))
    v.SetDrill(MM(0.3))
    v.SetNet(net(name))
    v.SetLocked(True)
    b.Add(v)


# --- +3V3_IN: J1 pin 1 straight down to the polyfuse
path("+3V3_IN", "F", [(108.37, 104.77), (108.37, 107.6)], 0.5)

# --- +3V3 on the block (top): F1 out, under F1 to the ID memory and C11; down the left of U7 to a line under it
#     that feeds TP1 and the spare port J2; up the left edge to the LED resistor and through the neck
path("+3V3", "F", [(111.05, 107.6), (111.05, 108.93), (112.9, 108.93), (113.475, 109.505)])
path("+3V3", "F", [(113.6, 109.695), (116.5, 109.695)])
path("+3V3", "F", [(111.05, 108.93), (106.9, 108.93), (106.9, 114.3)])
path("+3V3", "F", [(100.9, 114.3), (113.5, 114.3), (113.5, 115.725)])
path("+3V3", "F", [(101.8, 114.3), (101.8, 115.2)])
path("+3V3", "F", [(100.9, 114.3), (100.9, 109.05)])
path("+3V3", "F", [(102.175, 109.05), (95.4, 109.05)])
# tongue, right part (VOC sensor): C8 (now +3V3 on top) at U5's VDDH pin; up the right of C7 to R19
path("+3V3", "F", [(93.75, 110.0), (94.35, 110.0), (95.3, 109.05)])
path("+3V3", "F", [(95.4, 109.05), (95.4, 106.5), (93.9, 105.0), (93.425, 105.0)])
# over the bridge to the left part (pressure, T/RH): C5 at the BMP581's pin 10, C6 at pin 1
path("+3V3", "F", [(93.425, 105.0), (93.425, 104.0), (85.95, 104.0), (85.45, 103.5)])
path("+3V3", "F", [(87.0, 104.0), (87.0, 105.225)])
path("+3V3", "F", [(85.287, 105.5), (86.6, 105.5)])
path("+3V3", "F", [(84.75, 105.213), (84.75, 104.15), (85.2, 103.7), (85.2, 103.3)])
# BMP581 pin 6 (CSB, tied high) down to a via, along the bottom to the T/RH sensor's C3
path("+3V3", "F", [(84.25, 106.787), (84.25, 108.3)])
via("+3V3", 84.25, 108.3)
# fed from the tongue's +3V3 by a via beside the BMP581 (not across its pads)
via("+3V3", 85.5, 104.45)
path("+3V3", "F", [(85.5, 104.45), (85.95, 104.0)])
path("+3V3", "B", [(85.5, 104.45), (85.5, 107.05), (84.25, 108.3)])
path("+3V3", "B", [(84.25, 108.3), (85.9, 109.95), (85.9, 114.7), (86.8, 115.6), (87.0, 115.6)])
via("+3V3", 87.0, 115.6)
path("+3V3", "F", [(87.0, 115.6), (87.0, 114.275)])
path("+3V3", "F", [(85.2, 113.9), (85.8, 113.9), (86.175, 114.275), (87.0, 114.275)])

# --- SGP40_VDD: R19 to C7 to the VOC sensor's VDD pin (datasheet Fig. 5)
path("SGP40_VDD", "F", [(91.775, 105.0), (91.775, 105.95), (91.15, 106.575), (91.15, 107.3)])
path("SGP40_VDD", "F", [(91.15, 107.3), (91.15, 108.6), (91.45, 108.9), (91.45, 109.2)])

# --- GND. The block has its two pours; the tongue has no pour (heat, RISK-016), so ground goes there as tracks:
#     on the bottom through the neck and over the bridge, up to each part by a short via.
# VOC sensor: pins 2 and 4 to its centre pad, C7 down to it, C8 (now ground below) from pin 4; a via beside C8
path("GND", "F", [(91.45, 110.0), (92.6, 110.0)])
path("GND", "F", [(93.75, 110.8), (92.6, 110.8)])
path("GND", "F", [(93.05, 107.3), (93.05, 109.5)])
path("GND", "F", [(93.75, 110.8), (94.6, 110.8), (94.75, 110.95), (95.4, 110.95)])
via("GND", 96.75, 110.3)
path("GND", "F", [(96.75, 110.3), (96.1, 110.95), (95.4, 110.95)])
path("GND", "B", [(101.0, 110.3), (96.75, 110.3)])
# on the bottom along the foot of the VOC section and up its slot side, leaving the side towards the neck free
path("GND", "B", [(96.75, 110.3), (96.75, 112.4), (96.15, 113.0), (91.0, 113.0), (90.3, 112.3), (90.3, 104.4),
                  (89.5, 103.6), (83.25, 103.6)])
# BMP581: pin 3 out to a via at the upper left, pin 5 out and down to a via; SDA (pin 4) leaves between them and SCL
# (pin 2) leaves upward, both to the left edge and down to the T/RH sensor (U2), the only way out of this corner
path("GND", "F", [(83.713, 105.5), (83.15, 105.5), (82.85, 105.2)])
via("GND", 82.85, 105.2)
path("GND", "B", [(82.85, 105.2), (83.25, 105.2)])
path("GND", "F", [(83.713, 106.5), (83.25, 106.5), (83.25, 107.5)])
via("GND", 83.25, 107.5)
path("GND", "B", [(83.25, 103.6), (83.25, 107.5)])
# C6's ground by its own via (C6 sits above the BMP581, its pads turned: ground on the left)
path("GND", "F", [(83.725, 103.0), (82.75, 103.0)])
via("GND", 82.75, 103.0)
path("GND", "B", [(82.75, 103.0), (82.75, 103.1), (83.25, 103.6)])
path("I2C_SCL", "F", [(84.25, 105.213), (84.25, 104.6), (83.65, 104.0), (81.6, 104.0), (81.6, 113.2), (82.3, 113.9),
                      (83.8, 113.9)])
path("I2C_SDA", "F", [(83.713, 106.0), (82.3, 106.0), (82.3, 112.6), (82.8, 113.1), (83.8, 113.1)])
path("GND", "F", [(84.75, 106.787), (84.75, 107.35), (86.3, 107.35), (86.75, 106.9)])
path("GND", "F", [(85.287, 106.5), (86.7, 106.5)])
path("GND", "F", [(85.287, 106.0), (85.85, 106.0), (86.35, 106.5)])
path("GND", "F", [(87.0, 106.775), (87.0, 107.9)])
via("GND", 87.0, 107.9)
path("GND", "B", [(87.75, 103.6), (87.75, 107.15), (87.0, 107.9), (87.0, 111.6)])
via("GND", 87.0, 111.6)
# SHT40: pin 4 to C3
path("GND", "F", [(87.0, 111.6), (87.0, 112.725)])
path("GND", "F", [(85.2, 113.1), (85.6, 113.1), (85.975, 112.725), (87.0, 112.725)])
# stitching vias joining the block's two pours
for x, y in ((106.75, 101.0), (116.9, 101.2), (117.4, 106.5), (117.4, 112.5), (101.2, 120.3), (104.5, 120.3),
             (108.6, 120.3), (117.4, 117.2), (110.2, 106.0)):
    via("GND", x, y)
b.Save(pcb)
print("drawn:", sum(1 for t in b.GetTracks() if t.Type() == pcbnew.PCB_TRACE_T), "tracks,",
      sum(1 for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T), "vias")
