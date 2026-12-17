"""Build the CFD model of LSN-A-0001 rev C on a Cartesian grid from the housing STLs and the board positions read from
Fusion LSN-A-0001 v39, and write a Fluent mesh. Variant 'gap': a 1 mm lower floor and a 4 mm air gap, open on both
long sides, inserted under the floor between the chambers (everything above moves up 5 mm). Foil is an emissivity,
set in the Fluent journal. Usage: python build.py <base|gap|test> <out.msh>"""
import sys
import numpy as np
import vox
import mshwrite

variant = sys.argv[1]
# 'cad': the real CAD after the raise (LSN-0005 Body v2, LSN-A-0001 v41): body 28 mm tall, lid on top at z 28, the Pi
# 10 mm higher on its bosses. The make-files STL of the body is now v2, so the older variants no longer rebuild from it.
CAD = variant == 'cad'
ZTOP = 30 if CAD else 20
if CAD:
    vox.PARTS['lid'] = (vox.PARTS['lid'][0], 28.0)


def band(*segs):
    e = [segs[0][0]]
    for a, b, n in segs:
        e += list(np.linspace(a, b, n + 1)[1:])
    return np.array(e, float)


if len(sys.argv) > 3 and sys.argv[3] == 'coarse-y':
    # 2 mm along the unit, 1 mm across it and up: resolves a 3 mm chimney
    xe = band((-36, 36, 36)); ye = band((-22.5, 22.5, 45)); ze = band((-14, ZTOP, ZTOP + 14))
elif variant == 'test' or (len(sys.argv) > 3 and sys.argv[3] == 'coarse'):
    xe = band((-36, 36, 36)); ye = band((-22.5, 22.5, 24)); ze = band((-14, 20, 34))
elif len(sys.argv) > 3 and sys.argv[3] == 'fine':
    xe = band((-36, -32, 8), (-32, 32, 80), (32, 36, 8))
    ye = band((-22.5, -18.5, 8), (-18.5, 18.5, 46), (18.5, 22.5, 8))
    ze = band((-14, -12, 4), (-12, -8, 4), (-8, 2, 20), (2, 10, 16), (10, 18, 8), (18, 20, 4))
else:
    # medium grid, sized to the RAM free on this machine: about 135,000 cells
    xe = band((-36, -32, 6), (-32, 32, 64), (32, 36, 6))
    ye = band((-22.5, -18.5, 6), (-18.5, 18.5, 37), (18.5, 22.5, 6))
    ze = band((-14, -12, 2), (-12, -8, 2), (-8, -6.5, 2), (-6.5, 0, 10), (0, 2, 2), (2, 6, 6), (6, 7.5, 2), (7.5, 8.5, 1),
              (8.5, 10, 1), (10, 18, 6), (18, 20, 2))
xc, yc, zc = (xe[1:] + xe[:-1]) / 2, (ye[1:] + ye[:-1]) / 2, (ze[1:] + ze[:-1]) / 2
S = np.zeros((len(xc), len(yc), len(zc)), bool)
for p in ('tray', 'body', 'lid'):
    S |= vox.solid(vox.load(p), xc, yc, zc)

NAMES = ['air_sensor', 'air_pi', 'air_gap', 'petg', 'pi_pcb', 'pi_soc', 'sensor_pcb', 'sht40', 'hdc3020', 'bme688',
         'lps22hh']
FLUID = {'air_sensor', 'air_pi', 'air_gap'}
FLIP = variant.startswith('flip')
# zone 0 is always the sensor chamber's air: the lower chamber normally, the upper one when flipped
Z = (np.where(zc[None, None, :] < 0, 1, 0) if FLIP else np.where(zc[None, None, :] < 0, 0, 1)) * np.ones(S.shape, int)
Z[S] = 3


def box(code, x0, x1, y0, y1, z0, z1):
    m = []
    for c, a, b in ((xc, x0, x1), (yc, y0, y1), (zc, z0, z1)):
        s = (c > a) & (c < b)
        if not s.any():
            s[np.argmin(abs(c - (a + b) / 2))] = True
        m.append(s)
    Z[np.ix_(*m)] = code


if FLIP:
    # kc's flip: the Pi in the lower chamber (tray, board at z -8 to -6.5, parts up) and the sensor board in the
    # upper chamber, 4 mm under the vented lid (board z 12 to 13.5, sensors on top)
    box(4, -32.5, 32.5, -13.5, 16.5, -8.0, -6.5)
    box(5, -13.0, 2.0, -7.0, 8.0, -6.5, -5.5)
    box(6, -33.0, 33.0, -14.5, 14.5, 12.0, 13.5)
    box(7, -23.25, -21.75, 9.25, 10.75, 13.5, 14.0)
    box(8, -23.75, -21.25, -4.75, -2.25, 13.5, 14.3)
    box(9, 23.0, 26.0, 4.5, 7.5, 13.5, 14.4)
    box(10, -13.5, -11.5, 9.5, 11.5, 13.5, 14.3)
    # the cable passes the floor through a grommet: with the Pi below, an open hole would let its warm air rise
    # straight into the sensor chamber
    for kl in np.nonzero((zc > 0.0) & (zc < 2.0))[0]:
        inner = (abs(xc)[:, None] < 34.0) & (abs(yc)[None, :] < 20.5)
        lay = Z[:, :, kl]
        lay[inner & (lay != 3)] = 3
        Z[:, :, kl] = lay
    if variant == 'flipv':
        # more vents on the sensor side: low inlets along both long walls of the upper chamber, at the x positions
        # of its existing y+ slots
        kk = np.argmin(abs(zc - 4.5))
        cols = Z[:, -1, kk] != 3
        lo_ = (zc > 2.0) & (zc < 6.0)
        for jj in (0, 1, -1, -2):
            sl = Z[:, jj, :]
            sl[np.ix_(cols, lo_)] = 0
else:
    # Pi Zero 2 W: board and the RP3A0 package
    dzp = 10.0 if CAD else 0.0
    box(4, -32.5, 32.5, -13.5, 16.5, 6.0 + dzp, 7.5 + dzp)
    box(5, -13.0, 2.0, -7.0, 8.0, 7.5 + dzp, 8.5 + dzp)
    # sensor board LSN-A-0002 (top face at z = -6.5) and the sensors read for temperature
    box(6, -33.0, 33.0, -14.5, 14.5, -8.0, -6.5)
    box(7, -23.25, -21.75, 9.25, 10.75, -6.5, -6.0)     # SHT40 (U2)
    box(8, -23.75, -21.25, -4.75, -2.25, -6.5, -5.7)    # HDC3020 (U3)
    box(9, 23.0, 26.0, 4.5, 7.5, -6.5, -5.6)            # BME688 (U6)
    box(10, -13.5, -11.5, 9.5, 11.5, -6.5, -5.7)        # LPS22HH (U4)

floor_top = 2.0
if variant.startswith('raise'):
    # Pi on standoffs taller by N mm: the Pi chamber gets N mm taller under the Pi (a copy of its plain wall layer
    # just above the floor, z 2 to 3), and everything above moves up
    n_up = int(variant[5:])
    k2 = int(np.searchsorted(ze, 2.0))
    lay = Z[:, :, k2:k2 + 1].copy()
    lay[lay != 3] = 1
    Z = np.concatenate([Z[:, :, :k2], np.repeat(lay, n_up, axis=2), Z[:, :, k2:]], axis=2)
    ze = np.concatenate([ze[:k2 + 1], ze[k2] + 1.0 * np.arange(1, n_up + 1), ze[k2 + 1:] + n_up])
    zc = (ze[1:] + ze[:-1]) / 2
if variant in ('gap', 'chimney', 'gap2', 'gap2v', 'gap2p'):
    k0 = int(np.searchsorted(ze, 0.0))
    lay = Z[:, :, k0:k0 + 1].copy()
    lower = lay.copy()                                   # z 0..1: a copy of the floor with its walls
    ends = (abs(xc) > 34.0)[:, None, None]
    gap = np.where(ends & (lay == 3), 3, 2) * np.ones((1, 1, 4), int)  # z 1..5: open but for the end walls
    Z = np.concatenate([Z[:, :, :k0], lower, gap, Z[:, :, k0:]], axis=2)
    ze = np.concatenate([ze[:k0 + 1], ze[k0] + 1.0 * np.arange(1, 6), ze[k0 + 1:] + 5.0])
    zc = (ze[1:] + ze[:-1]) / 2
    floor_top = 7.0
if variant == 'chimney':
    # The gap is open to the room along the y- side only. Along the y+ side it turns up into a 3 mm chimney inside
    # the Pi chamber's y+ wall (y 17.5 to 20.5), behind a 1 mm wall, to an exit in the lid top. The Pi chamber's own
    # y+ wall slots are closed, so the chimney vents only at the top.
    cx = abs(xc) < 30.0
    gz = (zc > 1.0) & (zc < 5.0)
    Z[np.ix_(np.ones(len(xc), bool), yc > 20.5, gz)] = 3                      # gap closed on the y+ side
    up = zc > 5.0
    Z[np.ix_(cx, (yc > 16.5) & (yc < 17.5), up & (zc < 23.0))] = 3          # chimney inner wall, up to the lid top
    Z[np.ix_(cx, (yc > 17.5) & (yc < 20.5), up)] = 2                         # chimney air, out through the lid top
    Z[np.ix_(np.ones(len(xc), bool), yc > 20.5, (zc > 7.0) & (zc < 19.0))] = 3   # y+ body wall without slots
    Z[np.ix_(~cx, (yc > 16.5) & (yc < 20.5), up & (zc < 23.0))] = np.where(
        Z[np.ix_(~cx, (yc > 16.5) & (yc < 20.5), up & (zc < 23.0))] == 2, 3, Z[np.ix_(~cx, (yc > 16.5) & (yc < 20.5), up & (zc < 23.0))])


if variant in ('gap2', 'gap2v', 'gap2p'):
    # the cable passes the lower floor through a sealed grommet: close its hole
    kl = int(np.searchsorted(ze, 0.0))
    inner = (abs(xc)[:, None] < 34.0) & (abs(yc)[None, :] < 20.5)
    lay = Z[:, :, kl]
    lay[inner & (lay != 3)] = 3
    Z[:, :, kl] = lay
if variant == 'gap2v':
    # sensor-chamber vents about twice as tall: every tray-wall slot column opened from z -11.5 to -1
    zs = (zc > -11.5) & (zc < -1.0)
    zmid = np.argmin(abs(zc + 7.0))
    for ax_, idx in ((0, 0), (0, -1), (1, 0), (1, -1)):
        if ax_ == 0:
            col = Z[idx, :, zmid] != 3          # a slot at mid height in an x wall
            Z[idx][np.ix_(col, zs)] = 0
            Z[idx + (1 if idx == 0 else -1)][np.ix_(col, zs)] = 0
        else:
            col = Z[:, idx, zmid] != 3
            sl = Z[:, idx, :]; sl[np.ix_(col, zs)] = 0
            sl2 = Z[:, idx + (1 if idx == 0 else -1), :]; sl2[np.ix_(col, zs)] = 0

if variant == 'tweak':
    # least-effort fix on the current housing: the cable hole in the floor sealed (grommet or tape round the
    # cable) and aluminium foil tape on both faces of the floor
    for kl in np.nonzero((zc > 0.0) & (zc < 2.0))[0]:
        inner = (abs(xc)[:, None] < 34.0) & (abs(yc)[None, :] < 20.5)
        lay = Z[:, :, kl]
        lay[inner & (lay != 3)] = 3
        Z[:, :, kl] = lay
if variant == 'gap2p':
    # Pi chamber: low inlets along both long walls, just above its floor, at the x positions of the y+ slots
    kk = np.argmin(abs(zc - 9.5))
    cols = Z[:, -1, kk] != 3
    lo_ = (zc > 7.0) & (zc < 11.0)
    for jj in (0, 1, -1, -2):
        sl = Z[:, jj, :]
        sl[np.ix_(cols, lo_)] = 1


def tag(lo, hi, axis, coord):
    if axis == 2 and abs(coord) < 1e-6 and (lo, hi) == (0, 3) and variant in ('gap2', 'gap2v', 'gap2p', 'tweak'):
        return 'lowfloor_bottom'
    """The floor's top face in the Pi chamber gets its own zone, for the foil variant."""
    if axis == 2 and abs(coord - floor_top) < 1e-6 and (lo, hi) == (1, 3):
        return 'floor_top'
    return None


print('cells', Z.size, {n: int((Z == i).sum()) for i, n in enumerate(NAMES)})
mshwrite.write(sys.argv[2], xe, ye, ze, Z, NAMES, FLUID, tag)
np.savez(sys.argv[2].replace('.msh', '_grid.npz'), xe=xe, ye=ye, ze=ze, Z=Z)
