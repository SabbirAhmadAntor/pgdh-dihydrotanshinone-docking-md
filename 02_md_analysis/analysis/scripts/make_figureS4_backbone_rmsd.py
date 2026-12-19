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
DISCARD_NS = {
    "9PFL_DHTI": 2, "9PFL_DHTI_2": 15, "9PFL_DHTI_3": 10,
    "9PFM_DHTI": 20, "9PFM_DHTI_2": 30, "9PFM_DHTI_3": 30,
    "8CVN_DHTI": 10, "8CVN_DHTI_2": 15, "8CVN_DHTI_3": 15,
}
REP_ALPHA = [0.95, 0.60, 0.35]
REP_LINESTYLE = ["-", "--", ":"]  # solid / dashed / dotted, survives greyscale
MARKER_LINESTYLE = "-."  # deliberately distinct from all three trace styles above

def darken(hex_color, factor=0.55):
    hex_color = hex_color.lstrip("#")
    r, g, b = (int(hex_color[k:k+2], 16) for k in (0, 2, 4))
    r, g, b = (int(v * factor) for v in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"

MARKER_COLOR = {s: darken(c) for s, c in COLORS.items()}

# --- journal print size: 7.09 in (180 mm) wide, existing aspect ratio kept ---
PUB_OUTPUT = False   # True: 600 dpi and a PDF as well
FIG_WIDTH_IN = 6.5
ORIG_FIGSIZE = (15, 4.4)
FIG_HEIGHT_IN = ORIG_FIGSIZE[1] / ORIG_FIGSIZE[0] * FIG_WIDTH_IN
SAVE_DPI = 600 if PUB_OUTPUT else 300
FIG_HEIGHT_IN = 5.4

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

# ---- pass 1: load everything, find common y-max ----
traces = {}
ymax = 0.0
for sysname in SYSTEMS:
    for rep in REPS[sysname]:
        d = load_xvg(f"{BASE}/{rep}/05_protein/backbone_rmsd.xvg")
        t_ns = d[:, 0] / 1000
        rmsd_A = d[:, 1] * 10
        traces[rep] = (t_ns, rmsd_A)
        ymax = max(ymax, rmsd_A.max())
ymax = ymax * 1.12

fig = plt.figure(figsize=(FIG_WIDTH_IN, FIG_HEIGHT_IN))
gs = gridspec.GridSpec(2, 4, figure=fig, hspace=0.55, wspace=0.75)
axes = [fig.add_subplot(gs[0, 0:2]),
        fig.add_subplot(gs[0, 2:4]),
        fig.add_subplot(gs[1, 1:3])]
for _a in axes[1:]:
    _a.sharey(axes[0])

for i, sysname in enumerate(SYSTEMS):
    ax = axes[i]
    c = COLORS[sysname]
    mc = MARKER_COLOR[sysname]
    for j, rep in enumerate(REPS[sysname]):
        t_ns, rmsd_A = traces[rep]
        ax.plot(t_ns, rmsd_A, color=c, lw=LW_TRACE, alpha=REP_ALPHA[j],
                 ls=REP_LINESTYLE[j], label=f"replica {j+1}")
        ax.axvline(DISCARD_NS[rep], color=mc, alpha=REP_ALPHA[j], lw=LW_MARKER, ls=MARKER_LINESTYLE)

    disc_vals = [DISCARD_NS[r] for r in REPS[sysname]]
    note = "Discard: " + ", ".join(str(v) for v in disc_vals) + " ns"
    ax.text(0.97, 0.04, note, transform=ax.transAxes, fontsize=ANNOT_FS, color="#333333",
            va="bottom", ha="right")

    ax.set_title(sysname.replace("_DHTI", ""), fontsize=LABEL_FS, fontweight="bold", pad=22)
    ax.set_title(["A", "B", "C"][i], loc="left", fontsize=LABEL_FS,
                 fontweight="bold", pad=22)

    ax.set_xlabel("Time (ns)")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, ymax)
    if i in (0, 2):
        ax.set_ylabel("Protein backbone RMSD (Å)")
    ax.legend(frameon=False, fontsize=LEGEND_FS, ncol=3, loc="lower center",
              bbox_to_anchor=(0.5, 1.0), columnspacing=1.0, handlelength=1.3,
              borderaxespad=0.0)

fig.savefig(f"{BASE}/FIGURE_S4_backbone_RMSD.png", dpi=SAVE_DPI, facecolor="white")
print("saved FIGURE_S4_backbone_RMSD.png")
if PUB_OUTPUT:
    fig.savefig(f"{BASE}/FIGURE_S4_backbone_RMSD.pdf", dpi=SAVE_DPI, facecolor="white")
    print("saved FIGURE_S4_backbone_RMSD.pdf")
print(f"figsize (in) = ({FIG_WIDTH_IN:.4f}, {FIG_HEIGHT_IN:.4f}), dpi = {SAVE_DPI}")
print(f"marker linestyle = '{MARKER_LINESTYLE}' (chosen instead of plain dashed: "
      f"replica 2's trace is dashed, so a dashed marker line would collide with it "
      f"in linestyle, distinguished only by color/alpha; dash-dot avoids that collision "
      f"outright for every replica, not just replica 2)")
print("marker colors (darkened tone of panel hue):", MARKER_COLOR)
