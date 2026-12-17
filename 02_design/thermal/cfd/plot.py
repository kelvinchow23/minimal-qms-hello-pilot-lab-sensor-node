"""Temperature-rise slices from the Fluent results. Usage: python plot.py out.png name:mesh_grid.npz:title [...]
Each case: a vertical section through the SHT40 (x = -22.5 mm, across the unit) and one along the unit (y = 10 mm)."""
import json, sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import colors

T0 = 300.0
INK, INK2 = '#191919', '#666666'


def field(name, grid):
    g = np.load(grid)
    xe, ye, ze, Z = g['xe'], g['ye'], g['ze'], g['Z']
    xc, yc, zc = (xe[1:] + xe[:-1]) / 2, (ye[1:] + ye[:-1]) / 2, (ze[1:] + ze[:-1]) / 2
    d = json.load(open(name + '_cells.json'))
    T = np.full(Z.shape, np.nan)
    for z, v in d.items():
        c = np.asarray(v['c']).reshape(-1, 3) * 1000
        i = np.clip(np.searchsorted(xe, c[:, 0]) - 1, 0, len(xc) - 1)
        j = np.clip(np.searchsorted(ye, c[:, 1]) - 1, 0, len(yc) - 1)
        k = np.clip(np.searchsorted(ze, c[:, 2]) - 1, 0, len(zc) - 1)
        T[i, j, k] = np.asarray(v['T']) - T0
    return xe, ye, ze, Z, T


cases = [a.split(':', 2) for a in sys.argv[2:]]
fig, axes = plt.subplots(len(cases), 2, figsize=(11, 3.3 * len(cases)), dpi=150,
                         gridspec_kw={'width_ratios': [45, 72]}, squeeze=False)
norm = colors.Normalize(0, 15)
cmap = plt.get_cmap('Oranges')
for row, (name, grid, title) in zip(axes, cases):
    xe, ye, ze, Z, T = field(name, grid)
    xc, yc = (xe[1:] + xe[:-1]) / 2, (ye[1:] + ye[:-1]) / 2
    i = np.argmin(abs(xc + 22.5)); j = np.argmin(abs(yc - 10.0))
    for ax, (h, sl, zs, lab) in zip(row, ((ye, T[i], Z[i], 'across, through the SHT40'),
                                          (xe, T[:, j], Z[:, j], 'along (y = 10 mm)'))):
        m = ax.pcolormesh(h, ze, sl.T, cmap=cmap, norm=norm, shading='flat', rasterized=True)
        hc = (h[1:] + h[:-1]) / 2; zc = (ze[1:] + ze[:-1]) / 2
        ax.contour(hc, zc, (zs == 3).astype(float).T, levels=[0.5], colors=INK2, linewidths=0.5)
        ax.contour(hc, zc, np.isin(zs, (4, 5, 6)).astype(float).T, levels=[0.5], colors=INK, linewidths=0.7)
        ax.set_aspect('equal')
        ax.set_title(('%s: %s' % (title, lab)) if h is ye else lab, loc='left', fontsize=8.5, color=INK)
        ax.tick_params(labelsize=7, colors=INK2, length=0)
        for s_ in ax.spines.values():
            s_.set_visible(False)
        ax.set_xlabel('mm', fontsize=7, color=INK2)
cb = fig.colorbar(m, ax=axes, shrink=0.8, pad=0.02)
cb.set_label('Temperature above room, °C (Pi at 0.75 W)', fontsize=8, color=INK2)
cb.ax.tick_params(labelsize=7, colors=INK2, length=0)
cb.outline.set_visible(False)
fig.savefig(sys.argv[1], bbox_inches='tight')
print('wrote', sys.argv[1])
