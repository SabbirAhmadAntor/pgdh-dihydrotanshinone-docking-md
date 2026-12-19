import numpy as np

BASE = "/home/antor/md_15pgdh_analysis"
SYSTEMS = {
    "9PFL_DHTI": ["9PFL_DHTI", "9PFL_DHTI_2", "9PFL_DHTI_3"],
    "9PFM_DHTI": ["9PFM_DHTI", "9PFM_DHTI_2", "9PFM_DHTI_3"],
    "8CVN_DHTI": ["8CVN_DHTI", "8CVN_DHTI_2", "8CVN_DHTI_3"],
}
DISCARD_NS = {
    "9PFL_DHTI": 2, "9PFL_DHTI_2": 15, "9PFL_DHTI_3": 10,
    "9PFM_DHTI": 20, "9PFM_DHTI_2": 30, "9PFM_DHTI_3": 30,
    "8CVN_DHTI": 10, "8CVN_DHTI_2": 15, "8CVN_DHTI_3": 15,
}
residues = ["Ser138", "Tyr151", "Lys155", "Phe185", "Tyr217"]
lidmap = {"9PFL_DHTI":(184,216),"9PFM_DHTI":(185,217),"8CVN_DHTI":(185,217)}

def load_xvg(path):
    data = []
    for line in open(path):
        if line.startswith(("#", "@")): continue
        parts = line.split()
        if parts: data.append([float(x) for x in parts])
    return np.array(data)

def mean_sd_se(vals):
    vals = np.array(vals, dtype=float)
    n = len(vals)
    m = vals.mean()
    sd = vals.std(ddof=1) if n > 1 else 0.0
    se = sd/np.sqrt(n) if n > 1 else 0.0
    return m, sd, se, n

out = []
def p(s=""):
    out.append(s)

for base, reps in SYSTEMS.items():
    p(f"\n{'='*25} {base} (n={len(reps)} replicas) {'='*25}")

    # scalar per-replicate metrics
    lig_rmsd_mean, com_disp_mean, mindist_mean, bb_rmsd_mean, rg_mean = [], [], [], [], []
    lig_internal_mean, quinone_planarity_mean, c7n_mean = [], [], []
    rmsf_overall_mean, rmsf_phe_mean, rmsf_tyr_mean = [], [], []
    occ_full = {r: [] for r in residues}
    occ_disc = {r: [] for r in residues}
    dist_full = {r: [] for r in residues}
    hbond_occ_full, hbond_occ_disc = [], []

    for rep in reps:
        lig = f"{BASE}/{rep}/03_ligand"; con = f"{BASE}/{rep}/04_contacts"
        prot = f"{BASE}/{rep}/05_protein"; stab = f"{BASE}/{rep}/02_stability"
        disc = DISCARD_NS[rep]

        d = load_xvg(f"{lig}/ligand_rmsd_pocketframe.xvg")
        lig_rmsd_mean.append(d[:,1].mean()*10)
        d = load_xvg(f"{lig}/ligand_com_pocketframe.xvg")
        disp = np.linalg.norm(d[:,1:4]-d[0,1:4],axis=1)
        com_disp_mean.append(disp.mean()*10)
        d = load_xvg(f"{lig}/ligand_protein_mindist.xvg")
        mindist_mean.append(d[:,1].mean()*10)
        d = load_xvg(f"{lig}/ligand_internal_rmsd.xvg")
        lig_internal_mean.append(d[:,1].mean()*10)
        d = load_xvg(f"{lig}/quinone_planarity.dat")
        quinone_planarity_mean.append(d[:,1].mean()*10)
        d = load_xvg(f"{stab}/c7n_o7n_dist.xvg")
        c7n_mean.append(d[:,1].mean()*10)

        d = load_xvg(f"{prot}/backbone_rmsd.xvg")
        bb_rmsd_mean.append(d[:,1].mean()*10)
        d = load_xvg(f"{prot}/gyrate.xvg")
        rg_mean.append(d[:,1].mean()*10)
        d = load_xvg(f"{prot}/rmsf_peratom.xvg")
        resnum, rmsf = d[:,0], d[:,1]*10
        rmsf_overall_mean.append(rmsf.mean())
        phe, tyr = lidmap[base]
        rmsf_phe_mean.append(rmsf[resnum==phe][0])
        rmsf_tyr_mean.append(rmsf[resnum==tyr][0])

        for res in residues:
            d = load_xvg(f"{con}/mindist_{res}.xvg")
            tt, dist = d[:,0]/1000, d[:,1]*10
            mask = tt>=disc
            occ_full[res].append(100*np.mean(dist<=4.0))
            occ_disc[res].append(100*np.mean(dist[mask]<=4.0))
            dist_full[res].append(dist.mean())

        d = load_xvg(f"{con}/ser138_hbond_num.xvg")
        tt = d[:,0]/1000; mask = tt>=disc
        hbond_occ_full.append(100*np.mean(d[:,1]>=1))
        hbond_occ_disc.append(100*np.mean(d[mask,1]>=1))

    def report(label, vals, unit=""):
        m, sd, se, n = mean_sd_se(vals)
        vs = ", ".join(f"{v:.3f}" for v in vals)
        p(f"  {label}: replicas=[{vs}] mean={m:.3f} sd={sd:.3f} se={se:.3f} (n={n}){unit}")

    report("Ligand RMSD pocket-frame mean (A)", lig_rmsd_mean)
    report("Ligand COM displacement mean (A)", com_disp_mean)
    report("Ligand-protein mindist mean (A)", mindist_mean)
    report("Ligand internal heavy-atom RMSD mean (A)", lig_internal_mean)
    report("Quinone planarity RMSD mean (A)", quinone_planarity_mean)
    report("C7N=O7N bond mean (A)", c7n_mean)
    report("Backbone RMSD mean (A)", bb_rmsd_mean)
    report("Radius of gyration mean (A)", rg_mean)
    report("RMSF overall mean (A)", rmsf_overall_mean)
    report("RMSF Phe185 (A)", rmsf_phe_mean)
    report("RMSF Tyr217 (A)", rmsf_tyr_mean)
    for res in residues:
        report(f"{res} occupancy FULL (%)", occ_full[res])
        report(f"{res} occupancy DISCARD-adj (%)", occ_disc[res])
        report(f"{res} mean distance FULL (A)", dist_full[res])
    report("Ser138 geometric H-bond occupancy FULL (%)", hbond_occ_full)
    report("Ser138 geometric H-bond occupancy DISCARD-adj (%)", hbond_occ_disc)

with open(f"{BASE}/replicate_aggregate_stats.txt","w") as f:
    f.write("\n".join(out))
print("\n".join(out))
