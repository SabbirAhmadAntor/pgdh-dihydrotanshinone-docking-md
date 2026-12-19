import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os

BASE = "/home/antor/md_15pgdh_analysis"
SYSTEMS = ["9PFL_DHTI", "9PFM_DHTI", "8CVN_DHTI"]
COLORS = {"9PFL_DHTI": "#1b6ca8", "9PFM_DHTI": "#c0392b", "8CVN_DHTI": "#27995f"}
DISCARD_NS = {"9PFL_DHTI": 2, "9PFM_DHTI": 20, "8CVN_DHTI": 10}

plt.rcParams.update({
    "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
    "font.size": 11, "axes.spines.top": False, "axes.spines.right": False,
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

def savefig(fig, path):
    fig.tight_layout()
    fig.savefig(path, dpi=150, facecolor="white")
    plt.close(fig)

# ============ Per-system plots ============
for sysname in SYSTEMS:
    plotdir = f"{BASE}/{sysname}/plots"
    os.makedirs(plotdir, exist_ok=True)
    stab = f"{BASE}/{sysname}/02_stability"
    lig = f"{BASE}/{sysname}/03_ligand"
    con = f"{BASE}/{sysname}/04_contacts"
    prot = f"{BASE}/{sysname}/05_protein"
    c = COLORS[sysname]

    # --- Phase 2: energies ---
    e = load_xvg(f"{stab}/energies.xvg")
    t = e[:, 0] / 1000  # ns
    labels = ["Potential (kJ/mol)", "Total Energy (kJ/mol)", "Temperature (K)",
              "Pressure (bar)", "Volume (nm^3)", "Density (kg/m^3)"]
    fnames = ["potential", "total_energy", "temperature", "pressure", "volume", "density"]
    for i, (lab, fn) in enumerate(zip(labels, fnames)):
        fig, ax = plt.subplots(figsize=(6, 3.2))
        ax.plot(t, e[:, i + 1], color=c, lw=0.4)
        ax.set_xlabel("Time (ns)"); ax.set_ylabel(lab)
        savefig(fig, f"{plotdir}/02_{fn}.png")

    # --- Phase 2: C7N=O7N bond ---
    d = load_xvg(f"{stab}/c7n_o7n_dist.xvg")
    fig, ax = plt.subplots(figsize=(6, 3.2))
    ax.plot(d[:, 0] / 1000, d[:, 1] * 10, color=c, lw=0.4)
    ax.axhline(1.230, color="grey", ls="--", lw=1, label="eqm 0.1230 nm")
    ax.set_xlabel("Time (ns)"); ax.set_ylabel("C7N=O7N distance (A)"); ax.legend(frameon=False)
    savefig(fig, f"{plotdir}/02_c7n_o7n_bond.png")

    # --- Phase 2: ligand internal RMSD ---
    d = load_xvg(f"{lig}/ligand_internal_rmsd.xvg")
    fig, ax = plt.subplots(figsize=(6, 3.2))
    ax.plot(d[:, 0] / 1000, d[:, 1] * 10, color=c, lw=0.5)
    ax.set_xlabel("Time (ns)"); ax.set_ylabel("Ligand internal heavy-atom RMSD (A)")
    savefig(fig, f"{plotdir}/02_ligand_internal_rmsd.png")

    # --- Phase 2: quinone planarity ---
    d = load_xvg(f"{lig}/quinone_coords.xvg")
    tq = d[:, 0] / 1000
    coords = d[:, 1:].reshape(len(tq), 8, 3)
    planarity = np.zeros(len(tq))
    for i in range(len(tq)):
        pts = coords[i]; centroid = pts.mean(axis=0); centered = pts - centroid
        _, _, vh = np.linalg.svd(centered); normal = vh[2]
        planarity[i] = np.sqrt(((centered @ normal) ** 2).mean())
    fig, ax = plt.subplots(figsize=(6, 3.2))
    ax.plot(tq, planarity * 10, color=c, lw=0.5)
    ax.set_xlabel("Time (ns)"); ax.set_ylabel("Quinone ring RMS deviation from plane (A)")
    savefig(fig, f"{plotdir}/02_quinone_planarity.png")
    np.savetxt(f"{lig}/quinone_planarity.dat", np.column_stack([d[:,0], planarity]),
               header="time(ps) planarity_rmsd(nm)")

    # --- Phase 3: ligand RMSD pocket frame ---
    d = load_xvg(f"{lig}/ligand_rmsd_pocketframe.xvg")
    fig, ax = plt.subplots(figsize=(6, 3.2))
    ax.plot(d[:, 0] / 1000, d[:, 1] * 10, color=c, lw=0.5)
    ax.set_xlabel("Time (ns)"); ax.set_ylabel("Ligand heavy-atom RMSD, pocket frame (A)")
    savefig(fig, f"{plotdir}/03_ligand_rmsd_pocketframe.png")

    # --- Phase 3: ligand COM displacement ---
    d = load_xvg(f"{lig}/ligand_com_pocketframe.xvg")
    disp = np.linalg.norm(d[:, 1:4] - d[0, 1:4], axis=1)
    fig, ax = plt.subplots(figsize=(6, 3.2))
    ax.plot(d[:, 0] / 1000, disp * 10, color=c, lw=0.5)
    ax.set_xlabel("Time (ns)"); ax.set_ylabel("Ligand COM displacement from t=0 (A)")
    savefig(fig, f"{plotdir}/03_ligand_com_displacement.png")

    # --- Phase 3: ligand-protein mindist ---
    d = load_xvg(f"{lig}/ligand_protein_mindist.xvg")
    fig, ax = plt.subplots(figsize=(6, 3.2))
    ax.plot(d[:, 0] / 1000, d[:, 1] * 10, color=c, lw=0.5)
    ax.set_xlabel("Time (ns)"); ax.set_ylabel("Ligand-protein min. heavy-atom distance (A)")
    savefig(fig, f"{plotdir}/03_ligand_protein_mindist.png")

    # --- Phase 4: per-residue mindist, 5 residues on one plot ---
    fig, ax = plt.subplots(figsize=(7, 4))
    for res, rc in zip(["Ser138", "Tyr151", "Lys155", "Phe185", "Tyr217"],
                        ["#1b6ca8", "#c0392b", "#7f7f7f", "#27995f", "#9b59b6"]):
        d = load_xvg(f"{con}/mindist_{res}.xvg")
        ax.plot(d[:, 0] / 1000, d[:, 1] * 10, lw=0.4, label=res, color=rc)
    ax.axhline(4.0, color="black", ls="--", lw=1, alpha=0.6)
    ax.set_xlabel("Time (ns)"); ax.set_ylabel("Min. heavy-atom distance (A)")
    ax.legend(frameon=False, ncol=3, fontsize=9)
    savefig(fig, f"{plotdir}/04_contact_mindist_5residues.png")

    # --- Phase 4: Ser138 hbond count ---
    d = load_xvg(f"{con}/ser138_hbond_num.xvg")
    fig, ax = plt.subplots(figsize=(6, 3.2))
    ax.plot(d[:, 0] / 1000, d[:, 1], color=c, lw=0.4)
    ax.set_xlabel("Time (ns)"); ax.set_ylabel("Ser138-DTI H-bond count")
    ax.set_yticks([0, 1, 2])
    savefig(fig, f"{plotdir}/04_ser138_hbond_count.png")

    # --- Phase 5: backbone RMSD ---
    d = load_xvg(f"{prot}/backbone_rmsd.xvg")
    fig, ax = plt.subplots(figsize=(6, 3.2))
    ax.plot(d[:, 0] / 1000, d[:, 1] * 10, color=c, lw=0.5)
    ax.axvline(DISCARD_NS[sysname], color="grey", ls="--", lw=1)
    ax.set_xlabel("Time (ns)"); ax.set_ylabel("Protein backbone RMSD (A)")
    savefig(fig, f"{plotdir}/05_backbone_rmsd.png")

    # --- Phase 5: RMSF per residue ---
    d = load_xvg(f"{prot}/rmsf_peratom.xvg")
    fig, ax = plt.subplots(figsize=(8, 3.5))
    ax.plot(d[:, 0], d[:, 1] * 10, color=c, lw=0.8)
    lidmap = {"9PFL_DHTI": (184, 216), "9PFM_DHTI": (185, 217), "8CVN_DHTI": (185, 217)}
    phe, tyr = lidmap[sysname]
    for resn, lab in [(phe, "Phe185"), (tyr, "Tyr217")]:
        ax.axvline(resn, color="black", ls=":", lw=1)
        ax.annotate(lab, (resn, ax.get_ylim()[1]*0.9), fontsize=8, ha="center")
    ax.set_xlabel("Residue number (GROMACS numbering)"); ax.set_ylabel("C-alpha RMSF (A)")
    savefig(fig, f"{plotdir}/05_rmsf_per_residue.png")

    # --- Phase 5: Rg ---
    d = load_xvg(f"{prot}/gyrate.xvg")
    fig, ax = plt.subplots(figsize=(6, 3.2))
    ax.plot(d[:, 0] / 1000, d[:, 1] * 10, color=c, lw=0.5)
    ax.set_xlabel("Time (ns)"); ax.set_ylabel("Radius of gyration (A)")
    savefig(fig, f"{plotdir}/05_radius_of_gyration.png")

    # --- Phase 5: DSSP secondary structure (helix + strand counts) ---
    d = load_xvg(f"{prot}/dssp_counts.xvg")
    fig, ax = plt.subplots(figsize=(6, 3.2))
    ax.plot(d[:, 0] / 1000, d[:, 10], color="#8e44ad", lw=0.6, label="alpha-helix residues")
    ax.plot(d[:, 0] / 1000, d[:, 8], color="#16a085", lw=0.6, label="beta-strand residues")
    ax.set_xlabel("Time (ns)"); ax.set_ylabel("Residue count")
    ax.legend(frameon=False)
    savefig(fig, f"{plotdir}/05_dssp_secondary_structure.png")

    print(f"{sysname}: per-system plots done")

# ============ Cross-system comparison plots ============
cdir = f"{BASE}/cross_system_comparison"
os.makedirs(cdir, exist_ok=True)

fig, ax = plt.subplots(figsize=(7, 3.8))
for sysname in SYSTEMS:
    d = load_xvg(f"{BASE}/{sysname}/05_protein/backbone_rmsd.xvg")
    ax.plot(d[:, 0] / 1000, d[:, 1] * 10, color=COLORS[sysname], lw=0.5, label=sysname)
ax.set_xlabel("Time (ns)"); ax.set_ylabel("Protein backbone RMSD (A)")
ax.legend(frameon=False)
savefig(fig, f"{cdir}/backbone_rmsd_3systems.png")

fig, ax = plt.subplots(figsize=(7, 3.8))
for sysname in SYSTEMS:
    d = load_xvg(f"{BASE}/{sysname}/03_ligand/ligand_rmsd_pocketframe.xvg")
    ax.plot(d[:, 0] / 1000, d[:, 1] * 10, color=COLORS[sysname], lw=0.5, label=sysname)
ax.set_xlabel("Time (ns)"); ax.set_ylabel("Ligand heavy-atom RMSD, pocket frame (A)")
ax.legend(frameon=False)
savefig(fig, f"{cdir}/ligand_rmsd_3systems.png")

fig, ax = plt.subplots(figsize=(7, 3.8))
for sysname in SYSTEMS:
    d = load_xvg(f"{BASE}/{sysname}/03_ligand/ligand_com_pocketframe.xvg")
    disp = np.linalg.norm(d[:, 1:4] - d[0, 1:4], axis=1)
    ax.plot(d[:, 0] / 1000, disp * 10, color=COLORS[sysname], lw=0.5, label=sysname)
ax.set_xlabel("Time (ns)"); ax.set_ylabel("Ligand COM displacement from t=0 (A)")
ax.legend(frameon=False)
savefig(fig, f"{cdir}/ligand_com_displacement_3systems.png")

# occupancy grouped bar chart (full trajectory, no discard)
residues = ["Ser138", "Tyr151", "Lys155", "Phe185", "Tyr217"]
occ_data = {s: [] for s in SYSTEMS}
for sysname in SYSTEMS:
    for res in residues:
        d = load_xvg(f"{BASE}/{sysname}/04_contacts/mindist_{res}.xvg")
        occ_data[sysname].append(100 * np.mean(d[:, 1] * 10 <= 4.0))

x = np.arange(len(residues)); width = 0.25
fig, ax = plt.subplots(figsize=(8, 4))
for i, sysname in enumerate(SYSTEMS):
    ax.bar(x + (i - 1) * width, occ_data[sysname], width, label=sysname, color=COLORS[sysname])
ax.set_xticks(x); ax.set_xticklabels(residues)
ax.set_ylabel("Contact occupancy, full trajectory (%)")
ax.legend(frameon=False)
savefig(fig, f"{cdir}/occupancy_comparison_bar.png")

# C7N=O7N comparison
fig, ax = plt.subplots(figsize=(7, 3.8))
for sysname in SYSTEMS:
    d = load_xvg(f"{BASE}/{sysname}/02_stability/c7n_o7n_dist.xvg")
    ax.plot(d[:, 0] / 1000, d[:, 1] * 10, color=COLORS[sysname], lw=0.3, alpha=0.8, label=sysname)
ax.axhline(1.230, color="grey", ls="--", lw=1)
ax.set_xlabel("Time (ns)"); ax.set_ylabel("C7N=O7N distance (A)")
ax.legend(frameon=False)
savefig(fig, f"{cdir}/c7n_o7n_3systems.png")

print("Cross-system comparison plots done")
