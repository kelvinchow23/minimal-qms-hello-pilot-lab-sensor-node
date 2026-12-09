"""Voxelise the housing STLs (assembly coordinates, mm) onto a rectilinear grid by ray parity along z."""
import numpy as np
MF = 'C:/Users/kthch/Documents/github/minimal-qms-hello-pilot-lab-sensor-node/02_design/build_document/make_files/'
PARTS = {'tray': ('LSN-0004_tray_rev_A.stl', -14.0), 'body': ('LSN-0005_body_rev_A.stl', 0.0), 'lid': ('LSN-0006_lid_rev_A.stl', 18.0)}


def load(name):
    f, dz = PARTS[name]
    b = open(MF + f, 'rb').read()
    n = int(np.frombuffer(b[80:84], np.uint32)[0])
    t = np.frombuffer(b[84:84 + n * 50], dtype=np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]))
    v = t['v'].astype(float)
    v[:, :, 2] += dz
    return v


def solid(tri, xc, yc, zc):
    """Boolean array [nx, ny, nz]: cell centre inside the closed mesh."""
    nx, ny, nz = len(xc), len(yc), len(zc)
    hits = [[[] for _ in range(ny)] for _ in range(nx)]
    # jitter the ray positions slightly so they do not run along edges
    X = xc + 1.234e-4
    Y = yc + 2.345e-4
    for a, b_, c in tri:
        x0, x1 = min(a[0], b_[0], c[0]), max(a[0], b_[0], c[0])
        y0, y1 = min(a[1], b_[1], c[1]), max(a[1], b_[1], c[1])
        i0, i1 = np.searchsorted(X, x0), np.searchsorted(X, x1)
        j0, j1 = np.searchsorted(Y, y0), np.searchsorted(Y, y1)
        if i0 >= i1 or j0 >= j1:
            continue
        px, py = np.meshgrid(X[i0:i1], Y[j0:j1], indexing='ij')
        # barycentric in xy
        d = (b_[1] - c[1]) * (a[0] - c[0]) + (c[0] - b_[0]) * (a[1] - c[1])
        if abs(d) < 1e-12:
            continue
        l1 = ((b_[1] - c[1]) * (px - c[0]) + (c[0] - b_[0]) * (py - c[1])) / d
        l2 = ((c[1] - a[1]) * (px - c[0]) + (a[0] - c[0]) * (py - c[1])) / d
        l3 = 1 - l1 - l2
        m = (l1 >= 0) & (l2 >= 0) & (l3 >= 0)
        if not m.any():
            continue
        z = l1 * a[2] + l2 * b_[2] + l3 * c[2]
        for ii, jj in zip(*np.nonzero(m)):
            hits[i0 + ii][j0 + jj].append(z[ii, jj])
    out = np.zeros((nx, ny, nz), bool)
    for i in range(nx):
        for j in range(ny):
            h = np.sort(hits[i][j])
            if len(h) % 2:
                h = h[:-1]   # odd count: a grazing hit; drop the last
            for k in range(0, len(h), 2):
                out[i, j, (zc > h[k]) & (zc < h[k + 1])] = True
    return out
