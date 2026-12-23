# CMOS gm/ID automation toolkit

> [!WARNING]
> **Alpha version.** The lookup table is simulated for a single device size,
> W = 1 µm with 1 finger. Any other width is obtained by scaling the current
> linearly with W, which is **not correct** for real devices: narrow-width
> and layout (finger/stress) effects make the current density depend on W.
> See [Known limitations](#known-limitations) before using the results.

Python tools for sizing analog CMOS transistors with the **gm/ID method**, using
lookup tables simulated in Cadence Spectre on the generic 45 nm PDK (GPDK045).
The planned use is OTA design, including cascodes and differential pairs.

![Illustrative NMOS gm/ID versus VGS curves for channel lengths from 45 nm to 1000 nm](docs/gmid_example.png)

*The typical shape of NMOS gm/ID versus V<sub>GS</sub>, one curve per channel
length. These curves come from a simple EKV-style model
(`docs/make_example_figure.py`), not from the simulation data.
`plot_gmid_vgs.py` makes the same plot from your own `nch.mat`.*

## How it works

1. Spectre sweeps a 1 µm wide NMOS over L, V<sub>GS</sub>, V<sub>DS</sub> and
   V<sub>SB</sub> and saves its operating point (I<sub>D</sub>, g<sub>m</sub>,
   g<sub>ds</sub>, capacitances, ...).
2. `gmid_import.py` reads the raw results (`sweep.tar.gz`) and writes a lookup
   table, `nch.mat`.
3. [pygmid](https://pypi.org/project/pygmid/) interpolates in that table, so
   you can go from a chosen gm/ID straight to current density, f<sub>T</sub>,
   intrinsic gain and so on.

Sizing then follows from two lookups:

$$I_D = \frac{g_m}{g_m/I_D}, \qquad W = \frac{I_D}{I_D/W}$$

## Files

| File | What it does |
|---|---|
| `gmid_import.py` | Converts the Spectre sweep `sweep.tar.gz` into `nch.mat` |
| `plot_gmid_vgs.py` | Plots gm/ID versus V<sub>GS</sub> from `nch.mat` |
| `docs/make_example_figure.py` | Makes the illustrative figure above (no data needed) |
| `CLAUDE.md` | Project notes: data format, conventions, open points |

**The simulation data is not included.** `nch.mat` and the raw Spectre results
come from the PDK models, which are under the Cadence license. To use these
scripts, run the sweep with your own PDK access and import the results.

## Quick start

```
pip install numpy scipy matplotlib pygmid
python gmid_import.py       # sweep.tar.gz -> nch.mat
python plot_gmid_vgs.py     # nch.mat -> gmid_vs_vgs.png
```

Example lookup: the current density for gm/ID = 15 V⁻¹ at L = 100 nm.

```python
from pygmid import Lookup
nch = Lookup("nch.mat")
nch.lookup("ID_W", GM_ID=15, VDS=0.4, VSB=0.2, L=100e-9)   # A/m (= µA/µm)
```

## The lookup table

The arrays in `nch.mat` (struct `nch`) are 4-D, ordered **[L, VGS, VDS, VSB]**,
and all values are in SI units (L in metres).

| Axis | Values |
|---|---|
| L | 45, 60, 80, 100, 150, 200, 300, 500, 600, 800, 1000 nm |
| V<sub>GS</sub>, V<sub>DS</sub> | 0 to 1.1 V in 25 mV steps |
| V<sub>SB</sub> | 0, 0.2, 0.4, 0.6 V |

Stored quantities: `ID GM GDS GMB VT CGG CGS CGD CDD` (and `CSS` if saved).
f<sub>T</sub> is computed as g<sub>m</sub> / (2π C<sub>GG</sub>).

## Known limitations

This is an alpha version. Check every result in your simulator.

- **Only W = 1 µm, 1 finger is simulated.** Sizing computes
  W = I<sub>D</sub> / (I<sub>D</sub>/W), which assumes the current scales
  linearly with W. It does not. Example check against Spectre at
  L = 160 nm, V<sub>GS</sub> = 0.526 V, V<sub>DS</sub> = 0.4 V:

  | Device | I<sub>D</sub> table | I<sub>D</sub> Spectre | Error |
  |---|---|---|---|
  | W = 1 µm, 1 finger | 6.90 µA | 6.91 µA | 0.2 % |
  | W = 9.7 µm, 1 finger | 66.96 µA | 54.72 µA | 18 % |

  The interpolation in L, V<sub>GS</sub>, V<sub>DS</sub> and V<sub>SB</sub> is
  accurate (first row); the error comes from the W scaling (second row).
  The fix, planned for the next version, is to add finger width and number of
  fingers as sweep axes and interpolate in W as well.
- NMOS only for now. A PMOS table is planned.
- Not yet verified: whether Spectre's `cgg` and `cdd` already include the
  overlap and junction capacitance. If they do, C<sub>GG</sub> is counted
  slightly high and f<sub>T</sub> slightly low.

## License

The code is released under the [MIT License](LICENSE). This covers the scripts
only, not the PDK or any data simulated with it.
