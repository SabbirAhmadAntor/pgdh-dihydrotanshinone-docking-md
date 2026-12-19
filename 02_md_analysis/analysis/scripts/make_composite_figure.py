import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec

BASE = "/home/antor/md_15pgdh_analysis"
SYSTEMS = ["9PFL_DHTI", "9PFM_DHTI", "8CVN_DHTI"]
COLORS = {"9PFL_DHTI": "#1b6ca8", "9PFM_DHTI": "#c0392b", "8CVN_DHTI": "#27995f"}
REPS = {
    "9PFL_DHTI": ["9PFL_DHTI", "9PFL_DHTI_2", "9PFL_DHTI_3"],
    "9PFM_DHTI": ["9PFM_DHTI", "9PFM_DHTI_2", "9PFM_DHTI_3"],
    "8CVN_DHTI": ["8CVN_DHTI", "8CVN_DHTI_2", "8CVN_DHTI_3"],
}
REP_STYLE = [dict(ls="-", alpha=0.95), dict(ls="-", alpha=0.55), dict(ls="-", alpha=0.30)]
residues = ["Ser138", "Tyr151", "Lys155", "Phe185", "Tyr217"]
DISCARD_NS = {
    "9PFL_DHTI": 2, "9PFL_DHTI_2": 15, "9PFL_DHTI_3": 10,
    "9PFM_DHTI": 20, "9PFM_DHTI_2": 30, "9PFM_DHTI_3": 30,
    "8CVN_DHTI": 10, "8CVN_DHTI_2": 15, "8CVN_DHTI_3": 15,
}
lidmap = {"9PFL_DHTI":(184,216),"9PFM_DHTI":(185,217),"8CVN_DHTI":(185,217)}

# --- journal print size: 7.09 in (180 mm) wide, existing aspect ratio kept ---
FIG_WIDTH_IN = 7.09
ORIG_FIGSIZE = (15, 9.5)
FIG_HEIGHT_IN = ORIG_FIGSIZE[1] / ORIG_FIGSIZE[0] * FIG_WIDTH_IN
SAVE_DPI = 300

TICK_FS = 7
AXIS_FS = 8
LEGEND_FS = 7
ANNOT_FS = 6.5
LABEL_FS = 9

LW_TRACE = 0.8
LW_MARKER = 0.6

plt.rcParams.update({
    "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
    "axes.spines.top": False, "axes.spines.right": False,
    "xtick.labelsize": TICK_FS, "ytick.labelsize": TICK_FS,
    "axes.labelsize": AXIS_FS, "legend.fontsize": LEGEND_FS,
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

def panel_label(ax, txt):
    ax.text(-0.14, 1.05, txt, transform=ax.transAxes, fontsize=LABEL_FS, fontweight="bold", va="bottom")

def source_note(ax, txt):
    ax.text(0.02, 0.02, txt, transform=ax.transAxes, fontsize=ANNOT_FS, color="#555555",
             va="bottom", ha="left", style="italic",
             bbox=dict(facecolor="white", alpha=0.75, edgecolor="none", pad=1.5))

fig = plt.figure(figsize=(FIG_WIDTH_IN, FIG_HEIGHT_IN))
gs = gridspec.GridSpec(2, 3, figure=fig, height_ratios=[1, 1.05], hspace=0.42, wspace=0.32)

# ---- Panels A, B, C: ligand RMSD (pocket-frame) per system, 3 replicas each ----
for i, sysname in enumerate(SYSTEMS):
    ax = fig.add_subplot(gs[0, i])
    for j, rep in enumerate(REPS[sysname]):
        d = load_xvg(f"{BASE}/{rep}/03_ligand/ligand_rmsd_pocketframe.xvg")
        t_ns = d[:, 0] / 1000
        ax.plot(t_ns, d[:, 1] * 10, color=COLORS[sysname], lw=LW_TRACE, label=f"replica {j+1}", **REP_STYLE[j])
    ax.set_xlabel("Time (ns)")
    ax.set_ylabel("Ligand RMSD (Å, fit on protein backbone)")
    ax.legend(frameon=False, fontsize=LEGEND_FS, loc="best")
    panel_label(ax, ["A", "B", "C"][i])
    source_note(ax, f"{sysname} n=3 replicas\nsrc: <replica>/03_ligand/ligand_rmsd_pocketframe.xvg")
    ax.set_title(sysname.replace("_DHTI", ""), fontsize=LABEL_FS, fontweight="bold", pad=14)

# ---- Panel D: 8CVN cross-fit convergence onto 9PFL docked pose ----
ax = fig.add_subplot(gs[1, 0])
for j, rep in enumerate(REPS["8CVN_DHTI"]):
    d = load_xvg(f"{BASE}/{rep}/06_crossfit/crossfit_timeseries_vs9pflref.dat")
    t_ns = d[:, 0] / 1000
    ax.plot(t_ns, d[:, 2] * 10, color=COLORS["8CVN_DHTI"], lw=LW_TRACE, label=f"replica {j+1}", **REP_STYLE[j])
# stability-control reference bands (9PFL self and 9PFM, replicate-mean full-run values)
pfl_vals, pfm_vals = [], []
for rep in REPS["9PFL_DHTI"]:
    d = load_xvg(f"{BASE}/{rep}/06_crossfit/crossfit_timeseries_vs9pflref.dat")
    pfl_vals.append(d[:, 2].mean() * 10)
for rep in REPS["9PFM_DHTI"]:
    d = load_xvg(f"{BASE}/{rep}/06_crossfit/crossfit_timeseries_vs9pflref.dat")
    pfm_vals.append(d[:, 2].mean() * 10)
ax.axhline(np.mean(pfl_vals), color=COLORS["9PFL_DHTI"], ls="--", lw=LW_MARKER,
           label=f"9PFL self (stable pose, {np.mean(pfl_vals):.1f}Å avg)")
ax.axhline(np.mean(pfm_vals), color=COLORS["9PFM_DHTI"], ls="--", lw=LW_MARKER,
           label=f"9PFM (distinct pose, {np.mean(pfm_vals):.1f}Å avg)")
ax.set_xlabel("Time (ns)")
ax.set_ylabel("Ligand heavy-atom RMSD vs 9PFL\ndocked pose (Å, per-frame Cα Kabsch fit)")
ax.legend(frameon=False, fontsize=LEGEND_FS, loc="center right")
panel_label(ax, "D")
source_note(ax, "8CVN n=3 replicas (+9PFL/9PFM n=3 controls)\nsrc: <replica>/06_crossfit/crossfit_timeseries_vs9pflref.dat")
ax.set_title("8CVN cross-fit onto 9PFL pose", fontsize=LABEL_FS, fontweight="bold", pad=14)

# ---- Panel E: contact occupancy, replicate mean +/- SD, full-run ----
ax = fig.add_subplot(gs[1, 1])
n_res = len(residues)
width = 0.25
x = np.arange(n_res)
for k, sysname in enumerate(SYSTEMS):
    means, sds = [], []
    for res in residues:
        vals = []
        for rep in REPS[sysname]:
            d = load_xvg(f"{BASE}/{rep}/04_contacts/mindist_{res}.xvg")
            dist = d[:, 1] * 10
            vals.append(100 * np.mean(dist <= 4.0))
        means.append(np.mean(vals)); sds.append(np.std(vals, ddof=1))
    ax.bar(x + (k - 1) * width, means, width, yerr=sds, capsize=2.5,
           color=COLORS[sysname], label=sysname.replace("_DHTI", ""), edgecolor="white", linewidth=0.4)
ax.set_xticks(x); ax.set_xticklabels(residues, rotation=20)
ax.set_ylabel("Contact occupancy, full-run (%)\nmean ± SD, n=3 replicas")
ax.set_ylim(0, 108)
ax.legend(frameon=False, fontsize=LEGEND_FS)
panel_label(ax, "E")
source_note(ax, "all systems n=3 replicas\nsrc: <replica>/04_contacts/mindist_<Res>.xvg")
ax.set_title("Contact occupancy (4Å heavy-atom cutoff)", fontsize=LABEL_FS, fontweight="bold", pad=14)

# ---- Panel F: RMSF summary (overall / Phe185 / Tyr217), replicate mean +/- SD ----
ax = fig.add_subplot(gs[1, 2])
cats = ["Overall\nmean", "Phe185", "Tyr217"]
xk = np.arange(len(cats))
for k, sysname in enumerate(SYSTEMS):
    overall, phe, tyr = [], [], []
    phe_res, tyr_res = lidmap[sysname]
    for rep in REPS[sysname]:
        d = load_xvg(f"{BASE}/{rep}/05_protein/rmsf_peratom.xvg")
        resnum, rmsf = d[:, 0], d[:, 1] * 10
        overall.append(rmsf.mean()); phe.append(rmsf[resnum == phe_res][0]); tyr.append(rmsf[resnum == tyr_res][0])
    means = [np.mean(overall), np.mean(phe), np.mean(tyr)]
    sds = [np.std(overall, ddof=1), np.std(phe, ddof=1), np.std(tyr, ddof=1)]
    ax.bar(xk + (k - 1) * width, means, width, yerr=sds, capsize=2.5,
           color=COLORS[sysname], label=sysname.replace("_DHTI", ""), edgecolor="white", linewidth=0.4)
ax.set_xticks(xk); ax.set_xticklabels(cats)
ax.set_ylabel("Cα RMSF (Å)\nmean ± SD, n=3 replicas")
ax.legend(frameon=False, fontsize=LEGEND_FS)
panel_label(ax, "F")
source_note(ax, "all systems n=3 replicas\nsrc: <replica>/05_protein/rmsf_peratom.xvg")
ax.set_title("Per-residue RMSF", fontsize=LABEL_FS, fontweight="bold", pad=14)

fig.savefig(f"{BASE}/MD_MANUSCRIPT_FIGURE.png", dpi=SAVE_DPI, facecolor="white")
print("saved", f"{BASE}/MD_MANUSCRIPT_FIGURE.png")
print(f"figsize (in) = ({FIG_WIDTH_IN:.4f}, {FIG_HEIGHT_IN:.4f}), dpi = {SAVE_DPI}")
panel_titles = [t.get_text() for t in [ax.title for ax in fig.axes] if t.get_text()]
print("panel titles present (content/order check):", panel_titles)
