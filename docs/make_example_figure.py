"""Make the illustrative gm/ID vs VGS figure for README.md.

This uses a simple EKV-style model, NOT simulation data, so the repository can
show a figure without publishing anything derived from the PDK models.

Run:    python docs/make_example_figure.py
Output: docs/gmid_example.png
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

# ---- Settings ----
UT = 0.0259                     # thermal voltage [V]
VGS = np.linspace(0, 1.1, 221)  # [V]
# label, slope factor n, threshold VT [V], mobility/vsat degradation theta [1/V]
DEVICES = [
    ("45 nm",   1.35, 0.33, 1.6),
    ("100 nm",  1.22, 0.38, 1.0),
    ("200 nm",  1.18, 0.41, 0.75),
    ("500 nm",  1.16, 0.43, 0.6),
    ("1000 nm", 1.15, 0.44, 0.55),
]
WEAK, STRONG = 20, 10           # gm/ID region limits [1/V]
OUTFILE = Path(__file__).with_name("gmid_example.png")
# ------------------

COLORS = ["#84b9f3", "#519ced", "#257de0", "#1b64be", "#0e3d7e"]
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"


def gm_over_id(n, vt, theta):
    """EKV interpolation for ID, with a smooth overdrive degradation term."""
    x = (VGS - vt) / (2 * n * UT)
    f = np.logaddexp(0, x)                    # ln(1 + e^x), overflow-safe
    vov = 2 * n * UT * f                      # smooth effective overdrive
    log_id = 2 * np.log(f) - np.log1p(theta * vov)
    return np.gradient(log_id, VGS)           # gm/ID = d ln(ID) / dVGS


fig, ax = plt.subplots(figsize=(8, 4.5), dpi=200)
top = 36
for lo, hi, text in [(WEAK, top, "weak inversion"),
                     (STRONG, WEAK, "moderate inversion"),
                     (0, STRONG, "strong inversion")]:
    ax.axhspan(lo, hi, color="#f4f4f4" if text.startswith("m") else "white",
               zorder=0, lw=0)
    ax.text(1.09, (lo + hi) / 2 + 2.5, text, ha="right", va="center",
            fontsize=9, color=INK2, zorder=1)

for color, (label, n, vt, theta) in zip(COLORS, DEVICES):
    ax.plot(VGS, gm_over_id(n, vt, theta), color=color, lw=2, label=label,
            solid_capstyle="round", zorder=3)

ax.set_xlim(VGS.min(), VGS.max())
ax.set_ylim(0, top)
ax.set_xlabel("$V_{GS}$ [V]", color=INK2)
ax.set_ylabel("$g_m/I_D$ [V$^{-1}$]", color=INK2)
ax.set_title("NMOS $g_m/I_D$ vs $V_{GS}$  ($V_{DS}$ = 0.60 V, "
             "$V_{SB}$ = 0.00 V)", color=INK, loc="left")
ax.text(0, -0.17, "Illustrative curves from an EKV-style model, "
        "not simulation data due to PDK licensing reasons.",
        transform=ax.transAxes, fontsize=8, color=INK2)
ax.grid(True, color=GRID, lw=0.6, zorder=2)
ax.tick_params(colors=INK2, length=0)
for side, spine in ax.spines.items():
    spine.set_visible(side in ("left", "bottom"))
    spine.set_color(AXIS)
legend = ax.legend(title="L", frameon=False, loc="lower left", fontsize=9)
plt.setp(legend.get_texts(), color=INK2)
legend.get_title().set_color(INK2)

fig.tight_layout()
fig.savefig(OUTFILE, facecolor="white")
print(f"Saved {OUTFILE}")
