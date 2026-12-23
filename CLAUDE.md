# gm/ID design flow (GPDK045)

Python tools for sizing analog transistors with the gm/ID method, using lookup
tables simulated in Cadence Spectre. Planned use: OTAs, including cascodes and
differential pairs.

## Workflow
1. Spectre runs on a remote Linux server (folder `~/gmid`, netlist `input.scs`).
   Neither Spectre nor the PDK is available on this PC.
2. The results are packed there as `sweep.tar.gz` and copied here with scp.
3. `gmid_import.py` converts `sweep.tar.gz` to `nch.mat`.
4. `plot_gmid.py` plots fT and gm/ID versus ID/W from `nch.mat`.
   `plot_gmid_vgs.py` plots gm/ID versus VGS to `gmid_vs_vgs.png` (local only).
   The README figure `docs/gmid_example.png` is synthetic (EKV-style model,
   `docs/make_example_figure.py`). Never put simulation-derived plots in `docs/`.
5. `pygmid` is used for interpolated lookups.

Run scripts from this folder on Windows, e.g. `python plot_gmid.py`.
Packages: numpy, scipy, matplotlib, pygmid.

## Data: `nch.mat`, struct `nch`
- Arrays are 4-D, ordered **[L, VGS, VDS, VSB]**, shape (11, 45, 45, 4).
- Everything is in SI units. L is in metres (`100e-9`, not `0.1`).
- ID/W in A/m is numerically equal to uA/um.
- Axes: `L`, `VGS`, `VDS`, `VSB`. Scalar: `W` = 1e-6 (total simulated width).
- Data: `ID GM GDS GMB VT CGG CGS CGD CDD`, and `CSS` if it was saved.

| Axis | Values |
|---|---|
| L | 45 60 80 100 150 200 300 500 600 800 1000 nm |
| VGS, VDS | 0 to 1.1 V in 25 mV steps |
| VSB | 0, 0.2, 0.4, 0.6 V |

The settings at the top of `gmid_import.py` must match the sweep in `input.scs`.

## Conventions
- The source was at 0 V and the bulk was swept negative, so VSB = -Vb.
  A non-zero source voltage is covered by VSB; no extra sweep is needed.
  Convert node voltages to VGS, VDS and VSB before a lookup.
- fT = GM / (2*pi*CGG)
- Sizing: ID = gm / (gm/ID), then W = ID / (ID/W).
- CGG = cgg + cgsovl + cgdovl
- CDD = cdd + cgdovl + cjd
- CSS = css + cgsovl + cjs

Example lookup:

```python
from pygmid import Lookup
nch = Lookup("nch.mat")
nch.lookup("ID_W", GM_ID=15, VDS=0.4, VSB=0.2, L=100e-9)   # A/m
```

## Open points
- Not yet verified: whether Spectre's `cgg` and `cdd` already include overlap
  and junction capacitance. If they do, the sums above count it twice and fT is
  too low. Check: AC simulation, CGG = |Im(IG)| / (2*pi*f) at 1 MHz.
- There is no PMOS table (`pch`) yet. It will need sign handling for voltages
  and currents.

## Confidentiality
- Never open, print or quote PDK model files, `input.scs`, or the contents of
  `sweep.tar.gz` / `sweep.raw`.
- Do not print large parts of `nch.mat`. Array shapes, axis values and pass/fail
  checks are fine.
- Do not commit or upload `*.mat`, `*.tar.gz`, `sweep.raw/` or `*.scs`.

## How to work on this code
- Edit the files directly and keep changes small. Do not restructure working
  code unless asked.
- Keep everything I may want to change (VDS, VSB, L, gm/ID, limits) in a
  commented settings block at the top of each script.
- Never change the array order, units or field names in `nch.mat`.
- Warn me when a request is outside the simulated range. Do not extrapolate.
- Label plot axes with units, and state VDS and VSB in the title.
- After a change, run the script and report whether it worked.
- If a formula I give looks wrong, say so before implementing it.
- Be direct and recommend one approach. Write math in LaTeX in chat.