"""Plot gm/ID versus VGS for several channel lengths, from nch.mat.

Run:    python plot_gmid_vgs.py
Output: gmid_vs_vgs.png (simulation data: keep local, do not publish)
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.io import loadmat

# ---- Settings ----
MATFILE = "nch.mat"
NAME = "nch"
VDS = 0.6                                       # [V], must be on the sweep grid
VSB = 0.0                                       # [V], must be on the sweep grid
L_PLOT = [45e-9, 100e-9, 200e-9, 500e-9, 1000e-9]   # [m], must be swept values
REGIONS = True                                  # shade weak/moderate/strong inversion
WEAK, STRONG = 20, 10                           # gm/ID region limits [1/V]
OUTFILE = "gmid_vs_vgs.png"                   # stays local (*.png is ignored)
SHOW = True                                     # also open a window
# ------------------

# Blue ordinal ramp, light (short L) to dark (long L)
COLORS = ["#84b9f3", "#519ced", "#257de0", "#1b64be", "#0e3d7e"]
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"

dev = loadmat(MATFILE, squeeze_me=True)[NAME]
L, VGS, VDS_ax, VSB_ax = (dev[k].item() for k in ("L", "VGS", "VDS", "VSB"))
ID, GM = dev["ID"].item(), dev["GM"].item()


def index(axis, value, name):
    """Index of a value on a sweep axis; refuse anything off the grid."""
    i = int(np.argmin(abs(axis - value)))
    if not np.isclose(axis[i], value, rtol=0, atol=1e-12 + 1e-6 * abs(value)):
        raise SystemExit(f"{name} = {value:g} is not on the simulated grid "
                         f"({axis.min():g} to {axis.max():g}); no extrapolation.")
    return i


d, b = index(VDS_ax, VDS, "VDS"), index(VSB_ax, VSB, "VSB")
if len(L_PLOT) > len(COLORS):
    raise SystemExit(f"At most {len(COLORS)} lengths, got {len(L_PLOT)}.")

fig, ax = plt.subplots(figsize=(8, 4.5), dpi=200)

if REGIONS:
    top = 36
    for lo, hi, text in [(WEAK, top, "weak inversion"),
                         (STRONG, WEAK, "moderate inversion"),
                         (0, STRONG, "strong inversion")]:
        ax.axhspan(lo, hi, color="#f4f4f4" if text.startswith("m") else "white",
                   zorder=0, lw=0)
        ax.text(1.09, (lo + hi) / 2 + 2.5, text, ha="right", va="center",
                fontsize=9, color=INK2, zorder=1)

for color, length in zip(COLORS, L_PLOT):
    i = index(L, length, "L")
    with np.errstate(divide="ignore", invalid="ignore"):
        gm_id = GM[i, :, d, b] / ID[i, :, d, b]
    ax.plot(VGS, gm_id, color=color, lw=2, label=f"{length * 1e9:.0f} nm",
            solid_capstyle="round", zorder=3)

ax.set_xlim(VGS.min(), VGS.max())
ax.set_ylim(0, 36)
ax.set_xlabel("$V_{GS}$ [V]", color=INK2)
ax.set_ylabel("$g_m/I_D$ [V$^{-1}$]", color=INK2)
ax.set_title(f"NMOS $g_m/I_D$ vs $V_{{GS}}$  ($V_{{DS}}$ = {VDS:.2f} V, "
             f"$V_{{SB}}$ = {VSB:.2f} V)", color=INK, loc="left")
ax.grid(True, color=GRID, lw=0.6, zorder=2)
ax.tick_params(colors=INK2, length=0)
for side, spine in ax.spines.items():
    spine.set_visible(side in ("left", "bottom"))
    spine.set_color(AXIS)
legend = ax.legend(title="L", frameon=False, loc="lower left", fontsize=9)
plt.setp(legend.get_texts(), color=INK2)
legend.get_title().set_color(INK2)

fig.tight_layout()
Path(OUTFILE).parent.mkdir(exist_ok=True)
fig.savefig(OUTFILE, facecolor="white")
print(f"Saved {OUTFILE}")
if SHOW:
    plt.show()
