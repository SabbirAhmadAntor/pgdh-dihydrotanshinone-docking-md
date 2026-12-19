import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec

BASE = "/home/antor/md_15pgdh_analysis"
RAW = "/home/antor/Downloads/md_15pgdh"
SYSTEMS = ["9PFL_DHTI", "9PFM_DHTI", "8CVN_DHTI"]
COLORS = {"9PFL_DHTI": "#1b6ca8", "9PFM_DHTI": "#c0392b", "8CVN_DHTI": "#27995f"}
REPS = {
    "9PFL_DHTI": ["9PFL_DHTI", "9PFL_DHTI_2", "9PFL_DHTI_3"],
    "9PFM_DHTI": ["9PFM_DHTI", "9PFM_DHTI_2", "9PFM_DHTI_3"],
    "8CVN_DHTI": ["8CVN_DHTI", "8CVN_DHTI_2", "8CVN_DHTI_3"],
}
# GROMACS residue numbers for Phe185/Tyr217 (manuscript numbering), per system
LID_RES_GROMACS = {"9PFL_DHTI": (184, 216), "9PFM_DHTI": (185, 217), "8CVN_DHTI": (185, 217)}
# manuscript numbering = GROMACS numbering + this offset
# 9PFL's built system carries a -1 offset from tleap renumbering (source
# protein.pdb starts at residue 2, not 1), so +1 recovers manuscript numbering
RESIDUE_SHIFT = {"9PFL_DHTI": 1, "9PFM_DHTI": 0, "8CVN_DHTI": 0}
Y_RANGE = (0.0, 2.5)

# --- journal print size: 7.09 in (180 mm) wide, existing aspect ratio kept ---
FIG_WIDTH_IN = 6.5
ORIG_FIGSIZE = (15, 4.4)
FIG_HEIGHT_IN = ORIG_FIGSIZE[1] / ORIG_FIGSIZE[0] * FIG_WIDTH_IN
SAVE_DPI = 300
FIG_HEIGHT_IN = 5.4

TICK_FS = 8
AXIS_FS = 8
ANNOT_FS = 8
LABEL_FS = 9

LW_TRACE = 0.8
LW_MARKER = 0.6

plt.rcParams.update({
    "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
    "axes.spines.top": False, "axes.spines.right": False,
    "font.family": "DejaVu Sans",
    "xtick.labelsize": TICK_FS, "ytick.labelsize": TICK_FS, "axes.labelsize": AXIS_FS,
})

def load_xvg(path):
    data = []
    for line in open(path):
        if line.startswith(("#", "@")):
            continue
        parts = line.split()
        if parts:
            data.append([float(x) for x in parts])
    return np.array(data)

def gro_residue_name(gro_path, target_resnum, target_atomname="CA"):
    """Standard fixed-width .gro parsing: resid[0:5], resname[5:10], atomname[10:15]."""
    with open(gro_path) as f:
        for line in f:
            if len(line) < 15:
                continue
            try:
                resid = int(line[0:5])
            except ValueError:
                continue
            atomname = line[10:15].strip()
            if resid == target_resnum and atomname == target_atomname:
                return line[5:10].strip()
    return None

def verify_residue(sysname, gromacs_resnum, expected_resname):
    gro_path = f"{RAW}/{sysname}/gromacs/md.gro"
    found = gro_residue_name(gro_path, gromacs_resnum)
    if found is None:
        raise AssertionError(
            f"{sysname}: no CA atom found for GROMACS residue {gromacs_resnum} in {gro_path}"
        )
    if found != expected_resname:
        raise AssertionError(
            f"{sysname}: GROMACS residue {gromacs_resnum} is {found}, expected {expected_resname}. "
            f"Refusing to shift indices to force a match."
        )
    return found

# ---- Phase 0: verify residue identity before touching any numbering ----
report_lines = []
for sysname in SYSTEMS:
    phe_g, tyr_g = LID_RES_GROMACS[sysname]
    phe_name = verify_residue(sysname, phe_g, "PHE")
    tyr_name = verify_residue(sysname, tyr_g, "TYR")
    report_lines.append(
        f"{sysname}: verified GROMACS {phe_g} = {phe_name}, GROMACS {tyr_g} = {tyr_name}"
    )

fig = plt.figure(figsize=(FIG_WIDTH_IN, FIG_HEIGHT_IN))
gs = gridspec.GridSpec(2, 4, figure=fig, hspace=0.55, wspace=0.75)
axes = [fig.add_subplot(gs[0, 0:2]),
        fig.add_subplot(gs[0, 2:4]),
        fig.add_subplot(gs[1, 1:3])]

marker_report = []
mean_report = []
clip_report = []

for i, sysname in enumerate(SYSTEMS):
    ax = axes[i]
    c = COLORS[sysname]
    shift = RESIDUE_SHIFT[sysname]
    arrs = []
    resnum_gromacs = None
    for rep in REPS[sysname]:
        d = load_xvg(f"{BASE}/{rep}/05_protein/rmsf_peratom.xvg")
        resnum_gromacs = d[:, 0]
        arrs.append(d[:, 1] * 10)
    arrs = np.vstack(arrs)  # (3, n_res)
    mean_curve = arrs.mean(axis=0)
    lo = arrs.min(axis=0)
    hi = arrs.max(axis=0)
    overall_mean = mean_curve.mean()
    mean_report.append((sysname, overall_mean))

    resnum = resnum_gromacs + shift  # manuscript numbering

    ax.fill_between(resnum, lo, hi, color=c, alpha=0.22, linewidth=0)
    ax.plot(resnum, mean_curve, color=c, lw=LW_TRACE)
    ax.axhline(overall_mean, color="#666666", lw=LW_MARKER, ls=":")
    ax.text(0.03, 0.03, f"mean = {overall_mean:.2f} Å", transform=ax.transAxes,
            fontsize=ANNOT_FS, color="#666666", va="bottom", ha="left")

    ytop = Y_RANGE[1]
    true_peak_idx = mean_curve.argmax()
    true_peak_val = mean_curve[true_peak_idx]
    true_peak_res_gromacs = resnum_gromacs[true_peak_idx]
    true_peak_res_manuscript = resnum[true_peak_idx]
    clipped = true_peak_val > ytop
    label_before = f"res {true_peak_res_gromacs:.0f}: {true_peak_val:.2f} A (GROMACS numbering)"
    label_after = f"res {true_peak_res_manuscript:.0f}: {true_peak_val:.2f} A (manuscript numbering)"
    clip_report.append((sysname, clipped, label_before, label_after))

    phe_g, tyr_g = LID_RES_GROMACS[sysname]
    phe_manuscript = phe_g + shift
    tyr_manuscript = tyr_g + shift
    assert phe_manuscript == 185, (
        f"{sysname}: Phe185 marker landed at manuscript residue {phe_manuscript}, expected 185"
    )
    assert tyr_manuscript == 217, (
        f"{sysname}: Tyr217 marker landed at manuscript residue {tyr_manuscript}, expected 217"
    )
    marker_report.append((sysname, phe_manuscript, tyr_manuscript))

    for res, label, dy in [(phe_manuscript, "Phe185", 1), (tyr_manuscript, "Tyr217", -1)]:
        ax.axvline(res, color="#222222", lw=LW_MARKER, ls="--", alpha=0.6)
        ytxt = ytop * (0.93 if dy == 1 else 0.80)
        ax.text(res, ytxt, label, fontsize=ANNOT_FS, rotation=90, va="top" if dy == 1 else "bottom",
                ha="right", color="#222222")

    ax.set_title(sysname.replace("_DHTI", ""), fontsize=LABEL_FS,
                 fontweight="bold", color="black", pad=8)
    ax.set_title(["A", "B", "C"][i], loc="left", fontsize=LABEL_FS,
                 fontweight="bold", color="black", pad=8)

    ax.set_xlabel("Residue number")
    ax.set_xlim(resnum.min(), resnum.max())
    ax.set_ylim(*Y_RANGE)
    if clipped:
        ax.annotate(f"res {true_peak_res_manuscript:.0f}: {true_peak_val:.2f} Å",
                    xy=(true_peak_res_manuscript, ytop), xytext=(0, 3), textcoords="offset points",
                    fontsize=ANNOT_FS, color=c, ha="center", va="bottom",
                    arrowprops=dict(arrowstyle="-|>", color=c, lw=LW_MARKER))
    if i in (0, 2):
        ax.set_ylabel("C-alpha RMSF (Å)")

fig.savefig(f"{BASE}/FIGURE_S5_RMSF_profile.png", dpi=SAVE_DPI, facecolor="white")

print("saved FIGURE_S5_RMSF_profile.png")
print(f"figsize (in) = ({FIG_WIDTH_IN:.4f}, {FIG_HEIGHT_IN:.4f}), dpi = {SAVE_DPI}")
print()
print("Residue identity checks:")
for line in report_lines:
    print(" ", line)
print()
print("Marker x-positions drawn per panel (manuscript numbering):")
for sysname, phe, tyr in marker_report:
    print(f"  {sysname}: Phe185 -> x={phe}, Tyr217 -> x={tyr}")
print()
print("Protein-wide mean RMSF per system:")
for sysname, m in mean_report:
    print(f"  {sysname}: mean = {m:.2f} A")
print()
print("Clipped-spike annotation (y-range capped at {:.1f}-{:.1f} A):".format(*Y_RANGE))
for sysname, clipped, before, after in clip_report:
    status = "CLIPPED, annotated" if clipped else "not clipped"
    print(f"  {sysname}: {status}")
    print(f"    before shift: {before}")
    print(f"    after shift:  {after}")
