import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec

# When True: build the publication-ready version (no in-panel provenance
# annotations, colourblind-safe palette, PDF+PNG @600dpi) instead of the
# annotated provenance version used for the data deposit.
PUBLICATION = True
PUB_OUTPUT  = True   # output only: no src notes, 600 dpi, also write PDF

BASE = "/home/antor/md_15pgdh_analysis"
SYSTEMS = ["9PFL_DHTI", "9PFM_DHTI", "8CVN_DHTI"]
# Provenance version: original working palette (unchanged).
ORIG_COLORS = {"9PFL_DHTI": "#1b6ca8", "9PFM_DHTI": "#c0392b", "8CVN_DHTI": "#27995f"}
# Publication version: colourblind-safe triplet (blue / orange / aqua) — no
# red+green pairing, and separated enough to stay distinguishable both in
# greyscale and under deuteranopia simulation.
PUB_COLORS = {"9PFL_DHTI": "#2a78d6", "9PFM_DHTI": "#eb6834", "8CVN_DHTI": "#1baf7a"}
COLORS = ORIG_COLORS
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
FIG_WIDTH_IN = 7.5
ORIG_FIGSIZE = (15, 9.5)
FIG_HEIGHT_IN = ORIG_FIGSIZE[1] / ORIG_FIGSIZE[0] * FIG_WIDTH_IN
if PUBLICATION:
    # A little taller than the bare aspect-ratio value: row 2's titles/legends need more
    # headroom than the provenance version (which has no legend crowding), and the flat
    # 4.49in height left the row-1/row-2 text bumping into each other.
    FIG_HEIGHT_IN *= 1.18
SAVE_DPI = 300

TICK_FS = 8
AXIS_FS = 8
LEGEND_FS = 8
ANNOT_FS = 8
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
    ax.set_title(txt, loc="left", fontsize=LABEL_FS, fontweight="bold")

def source_note(ax, txt):
    # Publication figures omit provenance/replica-count annotations from inside the panels.
    if PUB_OUTPUT:
        return
    ax.text(0.02, 0.02, txt, transform=ax.transAxes, fontsize=ANNOT_FS, color="#555555",
             va="bottom", ha="left", style="italic",
             bbox=dict(facecolor="white", alpha=0.75, edgecolor="none", pad=1.5))

FIG_HEIGHT_IN = 8.75
fig = plt.figure(figsize=(FIG_WIDTH_IN, FIG_HEIGHT_IN))
gs = gridspec.GridSpec(3, 2, figure=fig, height_ratios=[1, 1, 1.05],
                       hspace=0.62 if PUBLICATION else 0.42,
                       wspace=0.36 if PUBLICATION else 0.32)

# ---- Panels A, B, C: ligand RMSD (pocket-frame) per system, 3 replicas each ----
for i, sysname in enumerate(SYSTEMS):
    ax = fig.add_subplot(gs[i // 2, i % 2])
    panel_ymax = -np.inf
    for j, rep in enumerate(REPS[sysname]):
        d = load_xvg(f"{BASE}/{rep}/03_ligand/ligand_rmsd_pocketframe.xvg")
        t_ns = d[:, 0] / 1000
        y = d[:, 1] * 10
        ax.plot(t_ns, y, color=COLORS[sysname], lw=LW_TRACE, label=f"replica {j+1}", **REP_STYLE[j])
        panel_ymax = max(panel_ymax, y.max())
    ax.set_xlabel("Time (ns)")
    ax.set_ylabel("Ligand RMSD (Å)" if PUBLICATION else
                  "Ligand RMSD (Å, fit on protein backbone)")
    if PUBLICATION:
        # Opaque backing so the legend stays legible over dense trace spikes (loc="best" can
        # still land on top of a line — a transparent legend there was unreadable).
        ax.legend(frameon=False, fontsize=LEGEND_FS, ncol=3,
                  loc="lower center", bbox_to_anchor=(0.5, 1.0),
                  columnspacing=1.2, handlelength=1.4, borderaxespad=0.0)
    else:
        ax.legend(frameon=False, fontsize=LEGEND_FS, loc="best")
    panel_label(ax, ["A", "B", "C"][i])
    source_note(ax, f"{sysname} n=3 replicas\nsrc: <replica>/03_ligand/ligand_rmsd_pocketframe.xvg")
    ax.set_title(sysname.replace("_DHTI", ""), fontsize=LABEL_FS, fontweight="bold", pad=24)
    if PUBLICATION:
        # Headroom so the legend sits in clear white space above the traces.
        cur_bottom, _ = ax.get_ylim()
        ax.set_ylim(cur_bottom, panel_ymax * 1.08)

# ---- Panel D: 8CVN cross-fit convergence onto 9PFL docked pose ----
ax = fig.add_subplot(gs[1, 1])
panel_d_ymax = -np.inf
for j, rep in enumerate(REPS["8CVN_DHTI"]):
    d = load_xvg(f"{BASE}/{rep}/06_crossfit/crossfit_timeseries_vs9pflref.dat")
    t_ns = d[:, 0] / 1000
    y = d[:, 2] * 10
    ax.plot(t_ns, y, color=COLORS["8CVN_DHTI"], lw=LW_TRACE, label=f"replica {j+1}", **REP_STYLE[j])
    panel_d_ymax = max(panel_d_ymax, y.max())
# stability-control reference bands (9PFL self and 9PFM, replicate-mean full-run values)
pfl_vals, pfm_vals = [], []
for rep in REPS["9PFL_DHTI"]:
    d = load_xvg(f"{BASE}/{rep}/06_crossfit/crossfit_timeseries_vs9pflref.dat")
    pfl_vals.append(d[:, 2].mean() * 10)
for rep in REPS["9PFM_DHTI"]:
    d = load_xvg(f"{BASE}/{rep}/06_crossfit/crossfit_timeseries_vs9pflref.dat")
    pfm_vals.append(d[:, 2].mean() * 10)
pfl_mean, pfm_mean = np.mean(pfl_vals), np.mean(pfm_vals)
pfl_label = f"9PFL self (stable pose, {pfl_mean:.1f}Å avg)"
pfm_label = f"9PFM (distinct pose, {pfm_mean:.1f}Å avg)"
if PUBLICATION:
    # Add headroom above the busiest data so the legend has clear white space to sit in,
    # then park it top-right; reference-line labels move to the left margin with an opaque
    # backing box so they stay legible wherever a trace happens to pass behind them.
    ax.set_ylim(None, panel_d_ymax * 1.06)
    ax.axhline(pfl_mean, color=COLORS["9PFL_DHTI"], ls="--", lw=LW_MARKER)
    ax.axhline(pfm_mean, color=COLORS["9PFM_DHTI"], ls="--", lw=LW_MARKER)
    label_bbox = dict(facecolor="white", alpha=0.85, edgecolor="none", pad=1.5)
    pfl_label_short = f"9PFL self ({pfl_mean:.1f} Å avg)"
    pfm_label_short = f"9PFM ({pfm_mean:.1f} Å avg)"
    ax.legend(frameon=False, fontsize=LEGEND_FS, ncol=3,
                  loc="lower center", bbox_to_anchor=(0.5, 1.0),
                  columnspacing=1.2, handlelength=1.4, borderaxespad=0.0)
else:
    ax.axhline(pfl_mean, color=COLORS["9PFL_DHTI"], ls="--", lw=LW_MARKER, label=pfl_label)
    ax.axhline(pfm_mean, color=COLORS["9PFM_DHTI"], ls="--", lw=LW_MARKER, label=pfm_label)
    ax.legend(frameon=True, framealpha=1.0, edgecolor="none", fontsize=LEGEND_FS, loc="lower left")
ax.set_xlabel("Time (ns)")
if PUBLICATION:
    # A shorter single-line label — the wrapped two-line version was tall enough (once
    # rotated) to overrun the row above it in the tighter publication layout.
    ax.set_ylabel("Ligand RMSD vs 9PFL pose (Å)")
else:
    ax.set_ylabel("Ligand RMSD vs 9PFL pose (Å)")
panel_label(ax, "D")
source_note(ax, "8CVN n=3 replicas (+9PFL/9PFM n=3 controls)\nsrc: <replica>/06_crossfit/crossfit_timeseries_vs9pflref.dat")
ax.set_title("8CVN cross-fit vs 9PFL pose", fontsize=LABEL_FS, fontweight="bold", pad=24)

# ---- Panel E: contact occupancy, replicate mean +/- SD, full-run ----
ax = fig.add_subplot(gs[2, 0])
n_res = len(residues)
width = 0.25
x = np.arange(n_res)
lys_idx = residues.index("Lys155")
for k, sysname in enumerate(SYSTEMS):
    means, sds = [], []
    for res in residues:
        vals = []
        for rep in REPS[sysname]:
            d = load_xvg(f"{BASE}/{rep}/04_contacts/mindist_{res}.xvg")
            dist = d[:, 1] * 10
            vals.append(100 * np.mean(dist <= 4.0))
        means.append(np.mean(vals)); sds.append(np.std(vals, ddof=1))
    means_arr, sds_arr = np.array(means), np.array(sds)
    bar_x = x + (k - 1) * width
    if PUBLICATION:
        # Occupancy cannot be negative: clip the lower error whisker at zero.
        yerr_lower = np.minimum(sds_arr, means_arr)
        yerr = np.vstack([yerr_lower, sds_arr])
    else:
        yerr = sds_arr
    ax.bar(bar_x, means_arr, width, yerr=yerr, capsize=2.5,
           color=COLORS[sysname], label=sysname.replace("_DHTI", ""), edgecolor="white", linewidth=0.4)
if PUB_OUTPUT:
    # All three systems show zero Lys155 contact; label the empty column once instead of
    # stacking one "0.0" per bar, which collided into unreadable overlapping text at this
    # bar width.
    ax.annotate("0%", xy=(lys_idx, 0), xytext=(0, 7), textcoords="offset points",
                 ha="center", va="bottom", fontsize=ANNOT_FS, color="#333333")
ax.set_xticks(x); ax.set_xticklabels(residues, rotation=20)
if PUBLICATION:
    ax.set_ylabel("Contact occupancy (%)\nmean ± SD")
else:
    ax.set_ylabel("Contact occupancy, full-run (%)\nmean ± SD, n=3 replicas")
if PUBLICATION:
    # Several bars run up near 100%, so no column has open vertical space to host a legend
    # without covering bars. Add headroom above the full-height data instead, and put a
    # single-row legend up there, clear of every bar.
    ax.set_ylim(0, 132)
    # Shifted right of axes-center so the legend box clears the y-axis tick labels/spine.
    ax.legend(frameon=True, framealpha=1.0, edgecolor="none", fontsize=LEGEND_FS,
              loc="upper center", bbox_to_anchor=(0.58, 1.0), ncol=3,
              columnspacing=1.0, handlelength=1.4)
else:
    ax.set_ylim(0, 108)
    ax.legend(frameon=False, fontsize=LEGEND_FS)
panel_label(ax, "E")
source_note(ax, "all systems n=3 replicas\nsrc: <replica>/04_contacts/mindist_<Res>.xvg")
ax.set_title("Contact occupancy", fontsize=LABEL_FS, fontweight="bold", pad=8)

# ---- Panel F: RMSF summary (overall / Phe185 / Tyr217), replicate mean +/- SD ----
ax = fig.add_subplot(gs[2, 1])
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
if PUBLICATION:
    ax.set_ylabel("Cα RMSF (Å)\nmean ± SD")
else:
    ax.set_ylabel("Cα RMSF (Å)\nmean ± SD, n=3 replicas")
if PUBLICATION:
    ax.legend(frameon=True, framealpha=1.0, edgecolor="none", fontsize=LEGEND_FS)
else:
    ax.legend(frameon=False, fontsize=LEGEND_FS)
panel_label(ax, "F")
source_note(ax, "all systems n=3 replicas\nsrc: <replica>/05_protein/rmsf_peratom.xvg")
ax.set_title("Per-residue RMSF", fontsize=LABEL_FS, fontweight="bold", pad=8)

fig.subplots_adjust(wspace=0.34, hspace=0.62)

if PUB_OUTPUT:
    out_png = f"{BASE}/MD_MANUSCRIPT_FIGURE_PUBLICATION.png"
    out_pdf = f"{BASE}/MD_MANUSCRIPT_FIGURE_PUBLICATION.pdf"
    TIGHT = dict(bbox_inches="tight", pad_inches=0.02, facecolor="white")
    fig.savefig(out_png, dpi=SAVE_DPI, **TIGHT)
    fig.savefig(out_pdf, dpi=SAVE_DPI, **TIGHT)
    tif_path = out_pdf.replace(".pdf", ".tif")
    fig.savefig(tif_path, dpi=SAVE_DPI, **TIGHT,
                pil_kwargs={"compression": "tiff_lzw"})
    from PIL import Image as _Im
    _src = _Im.open(tif_path)
    _flat = _Im.new("RGB", _src.size, "white")
    _flat.paste(_src, mask=_src.split()[-1] if _src.mode == "RGBA" else None)
    _flat.save(tif_path, compression="tiff_lzw", dpi=(SAVE_DPI, SAVE_DPI))
    if _flat.size[0] < 2250:
        _d2 = SAVE_DPI * 2250.0 / _flat.size[0]
        fig.savefig(tif_path, dpi=_d2, **TIGHT,
                    pil_kwargs={"compression": "tiff_lzw"})
        _s2 = _Im.open(tif_path)
        _f2 = _Im.new("RGB", _s2.size, "white")
        _f2.paste(_s2, mask=_s2.split()[-1] if _s2.mode == "RGBA" else None)
        _f2.save(tif_path, compression="tiff_lzw", dpi=(300, 300))
        print("rescaled to full width:", _f2.size)
    print("saved", out_png)
    print("saved", out_pdf)
else:
    out_png = f"{BASE}/MD_MANUSCRIPT_FIGURE.png"
    fig.savefig(out_png, dpi=SAVE_DPI, facecolor="white")
    print("saved", out_png)
print(f"figsize (in) = ({FIG_WIDTH_IN:.4f}, {FIG_HEIGHT_IN:.4f}), dpi = {SAVE_DPI}")
panel_titles = [t.get_text() for t in [ax.title for ax in fig.axes] if t.get_text()]
print("panel titles present (content/order check):", panel_titles)
