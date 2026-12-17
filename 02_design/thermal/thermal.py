"""Steady-state heat-flow model of the LSN housing, rev B (one chamber) and rev C (Pi chamber over sensor chamber).

A thermal network: nodes are the Pi, the air of each chamber, the shells, the floor and the sensor board; links
are convection, radiation and conduction. Coefficients that are not known (convection, Pi power, bench contact,
vent exchange) are sampled over plausible ranges. Only samples whose rev B prediction matches what the two B001
units measured (4.5 to 6 degC above room) are kept, and the same samples then predict rev C.
Geometry in metres, from the CAD (fus_measure.py, geom.json) and the rev B build.
Outputs: rise of each sensor above room, as quantiles, for rev C and its variants.
"""
import json
import numpy as np

rng = np.random.default_rng(1)
N = 400_000
U = lambda a, b: rng.uniform(a, b, N)

# uncertain coefficients (same draw used for rev B and rev C)
Q_PI = U(0.45, 1.1)       # W: Pi Zero 2 W idle on Wi-Fi, logging every 5 s
H_OUT = U(7.0, 14.0)      # W/m2K outside surfaces, natural convection + radiation
H_IN = U(1.5, 6.0)        # W/m2K inside small closed chambers
EPS = U(0.80, 0.95)       # emissivity, PETG and solder mask
H_R = 6.1 * EPS           # W/m2K linearised radiation at ~300 K
H_BENCH = U(3.0, 25.0)    # W/m2K equivalent, base resting on a bench
GV_PI = U(0.003, 0.03)    # W/K vent exchange of the Pi chamber (low ports, lid slots)
GV_S = U(0.001, 0.02)     # W/K vent exchange of the sensor chamber (side slots at one height only)
R_VIEW = U(0.0, 0.1)      # rev B: share of the Pi-to-air difference the BME280 sees (its view of the Pi)
JOINT = U(0.3, 1.0)       # tray-to-body joint: share of full wall conduction across the printed contact
Q_SB = U(0.005, 0.02)
GV_GAP = U(0.005, 0.04)    # W/K room air through an open gap under the floor, two long sides open     # W: sensor-board own heat (SGP40 and BME688 heaters, LED, mux), spread over the board
K = 0.2                   # W/mK PETG
K_AIR = 0.026

A_PI = 0.065 * 0.030      # one side of the Pi
A_FLOOR = 0.068 * 0.041
A_SB = 0.066 * 0.029      # sensor board


def solve(G, q, n):
    """Steady state for every sample: G is a dict {(i, j): conductance array}, j = -1 is room; q[i] power."""
    M = np.zeros((N, n, n))
    for (i, j), g in G.items():
        M[:, i, i] += g
        if j >= 0:
            M[:, j, j] += g
            M[:, i, j] -= g
            M[:, j, i] -= g
    b = np.stack([q.get(i, np.zeros(N)) for i in range(n)], axis=1)
    return np.linalg.solve(M, b[..., None])[..., 0]


def rev_b():
    # nodes: 0 Pi, 1 air, 2 shell. Base 95 x 72 x 26 mm, one chamber with the sensor boards beside the Pi
    a_out = 0.095 * 0.072 + 2 * (0.095 + 0.072) * 0.026
    a_in = 2 * 0.091 * 0.068 + 2 * (0.091 + 0.068) * 0.022
    G = {(0, 1): H_IN * (2 * A_PI), (0, 2): H_R * 2 * A_PI * 0.8, (1, 2): H_IN * a_in,
         (1, -1): GV_PI, (2, -1): H_OUT * a_out + H_BENCH * 0.095 * 0.072}
    T = solve(G, {0: Q_PI}, 3)
    return T[:, 1] + R_VIEW * (T[:, 0] - T[:, 1])


def rev_c(floor='as designed', vents=1.0, q_pi=None, board_heat=False, gap_pi=0.0048, foil_top=False, vent_gap=False):
    """nodes: 0 Pi, 1 Pi-chamber air, 2 body and lid shell, 3 floor, 4 sensor-chamber air, 5 sensor board, 6 tray."""
    q_pi = Q_PI if q_pi is None else q_pi
    taller = gap_pi - 0.0048                            # a raised Pi makes the body taller by the same
    a_w1_in = 2 * (0.068 + 0.041) * (0.016 + taller) + A_FLOOR    # body walls and lid, inside
    a_w1_out = 0.072 * 0.045 + 2 * (0.072 + 0.045) * (0.020 + taller)
    a_w2_in = A_FLOOR + 2 * (0.068 + 0.041) * 0.012
    a_w2_side = 2 * (0.072 + 0.045) * 0.014
    # floor to the sensor board below it: still air (warm over cool, no convection) plus radiation
    g_f_air = K_AIR / 0.0065 * A_SB + K_AIR / 0.012 * (A_FLOOR - A_SB)
    g_f_rad = H_R * A_SB * 0.9
    if floor == 'foil under the floor':                 # aluminium tape, emissivity 0.05, on the floor underside
        g_f_rad = g_f_rad * 0.05 / EPS
    if floor == 'double floor, 3 mm air gap':           # second 1.2 mm floor, sealed 3 mm gap between
        g_gap = (K_AIR / 0.003 + H_R / 2) * A_FLOOR
        g_f_air = 1 / (1 / g_f_air + 1 / g_gap)
        g_f_rad = 1 / (1 / g_f_rad + 1 / g_gap)
    wall = K * 0.002 * 2 * (0.072 + 0.045) / 0.012 * JOINT
    G = {(0, 1): H_IN * (A_PI + 0.0002), (0, 2): H_R * A_PI * 0.8,
         (0, 3): (K_AIR / gap_pi + (H_R * 0.05 / EPS if foil_top else H_R)) * A_PI,
         (1, 2): H_IN * a_w1_in, (1, 3): 0.5 * H_IN * A_FLOOR, (1, -1): GV_PI,
         (2, -1): H_OUT * a_w1_out, (2, 3): K * 0.002 * 2 * (0.068 + 0.041) / 0.012,
         (2, 6): wall,
         (3, 4): g_f_air, (3, 5): g_f_rad,
         (5, 4): H_IN * 2 * A_SB, (5, 6): H_R * A_SB * 0.9,
         (4, 6): H_IN * a_w2_in, (4, -1): GV_S * vents,
         (6, -1): H_OUT * a_w2_side + H_BENCH * 0.072 * 0.045}
    q = {0: q_pi}
    if board_heat:
        q[5] = Q_SB
    n = 7
    if vent_gap:
        # floor 3 -> gap air 7 (open to room both sides) and radiation -> lower floor 8 -> sensor chamber
        h_gap = K_AIR / 0.002 * 0.5          # gap air to each floor face, 4 mm gap
        g_lo_rad = (H_R * 0.05 / EPS if floor == 'foil under the floor' else H_R) * A_FLOOR
        for key in ((3, 4), (3, 5)):
            G.pop(key)
        G.update({(3, 7): h_gap * A_FLOOR, (7, 8): h_gap * A_FLOOR, (3, 8): g_lo_rad, (7, -1): GV_GAP,
                  (8, 4): g_f_air, (8, 5): H_R * A_SB * 0.9, (8, 6): wall})
        n = 9
    T = solve(G, q, n)
    # a T/H sensor reads its own board spot and the air round it: half board, half chamber air
    return 0.5 * T[:, 5] + 0.5 * T[:, 4], T


b = rev_b()
keep = (b >= 4.5) & (b <= 6.0)
print('rev B samples matching the B001 measurement: %d of %d' % (keep.sum(), N))

def q(x):
    x = x[keep]
    return [round(float(np.percentile(x, p)), 2) for p in (10, 50, 90)]

out = {'rev B (calibration, measured 4.5 to 6)': q(b)}
s, T = rev_c()
out['rev C as designed, Pi only'] = q(s)
out['  Pi chamber air'] = q(T[:, 1])
out['  floor'] = q(T[:, 3])
s_bh, _ = rev_c(board_heat=True)
out['rev C as designed, Pi and board heaters'] = q(s_bh)
out['rev C, foil under the floor'] = q(rev_c('foil under the floor')[0])
out['rev C, double floor 3 mm air gap'] = q(rev_c('double floor, 3 mm air gap')[0])
out['rev C, 3x sensor-chamber vents'] = q(rev_c(vents=3.0)[0])
out['rev C, double floor and 3x vents'] = q(rev_c('double floor, 3 mm air gap', vents=3.0)[0])
out['rev C, Pi busy (x2 power)'] = q(rev_c(q_pi=2 * Q_PI)[0])
out['rev C, Pi raised 5 mm'] = q(rev_c(gap_pi=0.0098)[0])
out['rev C, foil on both floor faces'] = q(rev_c('foil under the floor', foil_top=True)[0])
out['rev C, vented gap under the floor'] = q(rev_c(vent_gap=True)[0])
out['rev C, vented gap + foil both faces'] = q(rev_c('foil under the floor', foil_top=True, vent_gap=True)[0])
out['rev C, vented gap + foil + Pi raised 5 mm + 3x vents'] = q(rev_c('foil under the floor', foil_top=True, vent_gap=True, gap_pi=0.0098, vents=3.0)[0])
# where the heat reaching the sensor chamber comes through, as designed (median sample)
k = np.flatnonzero(keep)
Tm = T[k]
for name, val in out.items():
    print('%-45s 10%%: %5.2f  median: %5.2f  90%%: %5.2f' % ((name,) + tuple(val)))
json.dump(out, open(r'C:\Users\kthch\AppData\Local\Temp\claude\s\004997047407\scratchpad\kc\thermal.json', 'w'), indent=1)
# share of variance: what drives the rev C sensor rise
names = ['Q_PI', 'H_OUT', 'H_IN', 'H_BENCH', 'GV_PI', 'GV_S', 'JOINT', 'EPS']
vals = dict(Q_PI=Q_PI, H_OUT=H_OUT, H_IN=H_IN, H_BENCH=H_BENCH, GV_PI=GV_PI, GV_S=GV_S, JOINT=JOINT, EPS=EPS)
for nme in names:
    print('corr rev C sensor vs %-8s %+.2f' % (nme, np.corrcoef(vals[nme][keep], s[keep])[0, 1]))
