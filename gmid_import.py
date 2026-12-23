"""Convert a Spectre psfascii gm/ID sweep (sweep.tar.gz) into nch.mat.

Setup:  pip install numpy scipy matplotlib
Run:    python gmid_import.py      (in the folder containing sweep.tar.gz)

Arrays are ordered [L, VGS, VDS, VSB].
"""
import re
import tarfile

import matplotlib.pyplot as plt
import numpy as np
from scipy.io import savemat

# ---- Settings: must match input.scs ----
ARCHIVE = "sweep.tar.gz"
INST = "NM0"
NAME = "nch"      # use "pch" for the PMOS table
W = 1e-6          # total width [m]
L = np.array([45, 60, 80, 100, 150, 200, 300, 500, 600, 800, 1000]) * 1e-9
VSB = np.array([0, 0.2, 0.4, 0.6])
VDS = np.linspace(0, 1.1, 45)
VGS = np.linspace(0, 1.1, 45)
# ----------------------------------------

shape = (len(L), len(VSB), len(VDS), len(VGS))   # sweep nesting, outer to inner
pattern = re.compile(rf'^"{re.escape(INST)}:(\w+)"\s+(\S+)', re.M)

# Read the result files straight from the archive (no unpacking needed)
files = {}
with tarfile.open(ARCHIVE) as tar:
    for member in tar:
        if member.isfile() and member.name.endswith("swgs.dc"):
            files[member.name] = tar.extractfile(member).read().decode()

expected = len(L) * len(VSB) * len(VDS)
if len(files) != expected:
    raise SystemExit(f"Found {len(files)} files, expected {expected}: "
                     "check L, VSB and VDS in the settings.")

raw = {}
for i, name in enumerate(sorted(files)):
    values = {}
    for par, val in pattern.findall(files[name].split("\nVALUE", 1)[1]):
        values.setdefault(par, []).append(float(val))
    for par, v in values.items():
        if len(v) != len(VGS):
            raise SystemExit(f"{name}: {len(v)} VGS points, expected {len(VGS)}")
        raw.setdefault(par, np.full((expected, len(VGS)), np.nan))[i] = v

# [L, VSB, VDS, VGS] -> [L, VGS, VDS, VSB]
r = {p: a.reshape(shape).transpose(0, 3, 2, 1) for p, a in raw.items()}
print("Parameters found:", ", ".join(sorted(r)))


def get(par):
    """Return a parameter, or zeros (with a warning) if it was not saved."""
    if par not in r:
        print(f"WARNING: {par} not found, using 0")
        return np.zeros((len(L), len(VGS), len(VDS), len(VSB)))
    return r[par]


cgsovl, cgdovl, cjd = get("cgsovl"), get("cgdovl"), get("cjd")
dev = {
    "L": L, "VGS": VGS, "VDS": VDS, "VSB": VSB, "W": W,
    "ID": r["ids"], "GM": r["gm"], "GDS": r["gds"], "VT": r["vth"],
    "GMB": r["gmbs"] if "gmbs" in r else get("gmb"),
    "CGG": r["cgg"] + cgsovl + cgdovl,
    "CGS": abs(r["cgs"]) + cgsovl,
    "CGD": abs(r["cgd"]) + cgdovl,
    "CDD": r["cdd"] + cgdovl + cjd,
}
if "css" in r and "cjs" in r:
    dev["CSS"] = r["css"] + cgsovl + r["cjs"]

savemat(f"{NAME}.mat", {NAME: dev})
print(f"Saved {NAME}.mat, array shape {dev['ID'].shape}")

# Check: gm/ID vs VGS at mid VDS, VSB = 0
d = len(VDS) // 2
with np.errstate(divide="ignore", invalid="ignore"):
    gm_id = dev["GM"][:, :, d, 0] / dev["ID"][:, :, d, 0]
for i, length in enumerate(L):
    plt.plot(VGS, gm_id[i], label=f"{length * 1e9:.0f} nm")
plt.xlabel("$V_{GS}$ [V]")
plt.ylabel("$g_m/I_D$ [V$^{-1}$]")
plt.title(f"$V_{{DS}}$ = {VDS[d]:.2f} V, $V_{{SB}}$ = 0")
plt.legend(title="L")
plt.grid(True)
plt.show()