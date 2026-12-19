import numpy as np

BASE = "/home/antor/md_15pgdh_analysis"
SYSTEMS = ["9PFL_DHTI", "9PFM_DHTI", "8CVN_DHTI"]
DISCARD_NS = {"9PFL_DHTI": 2, "9PFM_DHTI": 20, "8CVN_DHTI": 10}
residues = ["Ser138", "Tyr151", "Lys155", "Phe185", "Tyr217"]
docking_ref = {
    "9PFL_DHTI": {"Ser138":2.89, "Tyr151":3.45, "Lys155":None, "Phe185":3.01, "Tyr217":None},
    "9PFM_DHTI": {"Ser138":2.83, "Tyr151":3.60, "Lys155":None, "Phe185":3.12, "Tyr217":None},
    "8CVN_DHTI": {"Ser138":None, "Tyr151":None, "Lys155":None, "Phe185":3.16, "Tyr217":3.52},
}

def load_xvg(path):
    data = []
    for line in open(path):
        if line.startswith(("#", "@")): continue
        parts = line.split()
        if parts: data.append([float(x) for x in parts])
    return np.array(data)

out = []
def p(s=""):
    out.append(s)

for sysname in SYSTEMS:
    p(f"\n{'='*20} {sysname} {'='*20}")
    stab = f"{BASE}/{sysname}/02_stability"
    lig = f"{BASE}/{sysname}/03_ligand"
    con = f"{BASE}/{sysname}/04_contacts"
    prot = f"{BASE}/{sysname}/05_protein"

    # energies
    e = load_xvg(f"{stab}/energies.xvg")
    t = e[:,0]
    labels = ["Potential(kJ/mol)","TotalE(kJ/mol)","Temp(K)","Pressure(bar)","Volume(nm3)","Density(kg/m3)"]
    for i,lab in enumerate(labels):
        col = e[:,i+1]
        slope,_ = np.polyfit(t, col, 1)
        p(f"  {lab}: mean={col.mean():.4g} sd={col.std():.4g} drift(full run)={slope*t[-1]:.4g}")

    # C7NO7N
    d = load_xvg(f"{stab}/c7n_o7n_dist.xvg")
    slope,_ = np.polyfit(d[:,0], d[:,1], 1)
    p(f"  C7N=O7N: mean={d[:,1].mean()*10:.4f} A sd={d[:,1].std()*10:.4f} A drift={slope*d[-1,0]*10:.5f} A")

    # ligand internal RMSD
    d = load_xvg(f"{lig}/ligand_internal_rmsd.xvg")
    p(f"  Ligand internal RMSD: mean={d[:,1].mean()*10:.3f} A sd={d[:,1].std()*10:.3f} A max={d[:,1].max()*10:.3f} A")

    # ligand RMSD pocket frame
    d = load_xvg(f"{lig}/ligand_rmsd_pocketframe.xvg")
    t_ns = d[:,0]/1000
    p(f"  Ligand RMSD (pocket frame): mean={d[:,1].mean()*10:.3f} A sd={d[:,1].std()*10:.3f} A max={d[:,1].max()*10:.3f} A at t={t_ns[d[:,1].argmax()]:.1f}ns")
    p(f"    first-10ns mean={d[t_ns<=10,1].mean()*10:.3f} A, last-10ns mean={d[t_ns>=90,1].mean()*10:.3f} A")

    # ligand COM displacement
    d = load_xvg(f"{lig}/ligand_com_pocketframe.xvg")
    disp = np.linalg.norm(d[:,1:4]-d[0,1:4],axis=1)
    p(f"  Ligand COM displacement: mean={disp.mean()*10:.3f} A max={disp.max()*10:.3f} A final={disp[-1]*10:.3f} A")

    # mindist ligand-protein
    d = load_xvg(f"{lig}/ligand_protein_mindist.xvg")
    p(f"  Ligand-protein mindist: mean={d[:,1].mean()*10:.3f} A sd={d[:,1].std()*10:.3f} A max={d[:,1].max()*10:.3f} A; frames>4.5A: {(d[:,1]*10>4.5).sum()}/{len(d)}")

    # per-residue occupancy full + discard
    disc = DISCARD_NS[sysname]
    for res in residues:
        d = load_xvg(f"{con}/mindist_{res}.xvg")
        tt, dist = d[:,0]/1000, d[:,1]*10
        mask = tt>=disc
        occ_f = 100*np.mean(dist<=4.0); occ_d = 100*np.mean(dist[mask]<=4.0)
        dock = docking_ref[sysname][res]
        dockstr = f"{dock:.2f}A" if dock else "not-contacted"
        p(f"  {res}: occ_full={occ_f:.1f}% occ_discard={occ_d:.1f}% mean_full={dist.mean():.2f}+/-{dist.std():.2f}A mean_discard={dist[mask].mean():.2f}+/-{dist[mask].std():.2f}A docking={dockstr}")

    # hbond
    d = load_xvg(f"{con}/ser138_hbond_num.xvg")
    p(f"  Ser138 Hbond: mean#={d[:,1].mean():.3f} occ(>=1)={100*np.mean(d[:,1]>=1):.1f}%")

    # backbone RMSD
    d = load_xvg(f"{prot}/backbone_rmsd.xvg")
    tt = d[:,0]/1000
    p(f"  Backbone RMSD: mean={d[:,1].mean()*10:.3f}A sd={d[:,1].std()*10:.3f}A max={d[:,1].max()*10:.3f}A")

    # RMSF lid
    d = load_xvg(f"{prot}/rmsf_peratom.xvg")
    lidmap = {"9PFL_DHTI":(184,216),"9PFM_DHTI":(185,217),"8CVN_DHTI":(185,217)}
    phe,tyr = lidmap[sysname]
    resnum,rmsf = d[:,0], d[:,1]*10
    p(f"  RMSF overall: mean={rmsf.mean():.3f}A median={np.median(rmsf):.3f}A max={rmsf.max():.3f}A@res{resnum[rmsf.argmax()]:.0f}")
    p(f"  RMSF Phe185(gro{phe})={rmsf[resnum==phe][0]:.3f}A  Tyr217(gro{tyr})={rmsf[resnum==tyr][0]:.3f}A")

    # Rg
    d = load_xvg(f"{prot}/gyrate.xvg")
    p(f"  Rg: mean={d[:,1].mean()*10:.3f}A sd={d[:,1].std()*10:.3f}A")

    # DSSP
    d = load_xvg(f"{prot}/dssp_counts.xvg")
    tt=d[:,0]/1000
    p(f"  DSSP alpha-helix: mean={d[:,10].mean():.1f} first10ns={d[tt<=10,10].mean():.1f} last10ns={d[tt>=90,10].mean():.1f}")
    p(f"  DSSP beta-strand: mean={d[:,8].mean():.1f} first10ns={d[tt<=10,8].mean():.1f} last10ns={d[tt>=90,8].mean():.1f}")

with open(f"{BASE}/summary_numbers.txt","w") as f:
    f.write("\n".join(out))
print("\n".join(out))
