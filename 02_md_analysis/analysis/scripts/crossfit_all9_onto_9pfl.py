import numpy as np

BASE = "/home/antor/md_15pgdh_analysis"
REPS = ["9PFL_DHTI","9PFL_DHTI_2","9PFL_DHTI_3",
        "9PFM_DHTI","9PFM_DHTI_2","9PFM_DHTI_3",
        "8CVN_DHTI","8CVN_DHTI_2","8CVN_DHTI_3"]

def load_xvg_multiframe(path):
    rows = []
    for line in open(path):
        if line.startswith(("#", "@")):
            continue
        parts = line.split()
        if parts:
            rows.append([float(x) for x in parts])
    arr = np.array(rows)
    t = arr[:, 0]
    coords = arr[:, 1:].reshape(len(t), -1, 3)
    return t, coords

def kabsch(P, Q):
    Pc = P.mean(axis=0); Qc = Q.mean(axis=0)
    P0 = P - Pc; Q0 = Q - Qc
    H = P0.T @ Q0
    U, S, Vt = np.linalg.svd(H)
    d = np.sign(np.linalg.det(Vt.T @ U.T))
    D = np.diag([1, 1, d])
    R = Vt.T @ D @ U.T
    t = Qc - R @ Pc
    return R, t

# fixed reference: 9PFL replica-1, frame 0
_, ref_ca = load_xvg_multiframe(f"{BASE}/9PFL_DHTI/06_crossfit/ref_CA_frame0.xvg")
_, ref_lig = load_xvg_multiframe(f"{BASE}/9PFL_DHTI/06_crossfit/ref_ligand_frame0.xvg")
ref_ca = ref_ca[0]
ref_lig = ref_lig[0]
ref_lig_centroid = ref_lig.mean(axis=0)

for rep in REPS:
    t_ca, ca_traj = load_xvg_multiframe(f"{BASE}/{rep}/06_crossfit/ca_common255_alltime.xvg")
    t_lig, lig_traj = load_xvg_multiframe(f"{BASE}/{rep}/06_crossfit/ligand_alltime.xvg")
    assert ca_traj.shape[1] == 255 and ref_ca.shape[0] == 255
    assert lig_traj.shape[1] == 21 and ref_lig.shape[0] == 21
    assert np.allclose(t_ca, t_lig)

    n = len(t_ca)
    ca_fit_rmsd = np.zeros(n)
    lig_rmsd = np.zeros(n)
    centroid_dist = np.zeros(n)
    for i in range(n):
        R, tr = kabsch(ca_traj[i], ref_ca)
        ca_fit_rmsd[i] = np.sqrt(np.mean(np.sum(((R @ ca_traj[i].T).T + tr - ref_ca) ** 2, axis=1)))
        transformed = (R @ lig_traj[i].T).T + tr
        lig_rmsd[i] = np.sqrt(np.mean(np.sum((transformed - ref_lig) ** 2, axis=1)))
        centroid_dist[i] = np.linalg.norm(transformed.mean(axis=0) - ref_lig_centroid)

    out = np.column_stack([t_ca, ca_fit_rmsd, lig_rmsd, centroid_dist])
    np.savetxt(f"{BASE}/{rep}/06_crossfit/crossfit_timeseries_vs9pflref.dat", out,
               header="time(ps) CA_fit_RMSD(nm) ligand_heavy_RMSD_vs_9PFLref(nm) ligand_centroid_dist_vs_9PFLref(nm)")

    t_ns = t_ca / 1000
    print(f"=== {rep} ===")
    print(f"  CA Kabsch fit RMSD: mean={ca_fit_rmsd.mean()*10:.3f} sd={ca_fit_rmsd.std()*10:.3f} A")
    for lo, hi in [(0,5),(5,10),(10,20),(20,30),(30,40),(40,50),(50,60),(60,65),(65,70),(70,80),(80,90),(90,100)]:
        mask = (t_ns>=lo)&(t_ns<hi)
        if mask.sum()==0: continue
        print(f"    t={lo:3d}-{hi:3d} ns: lig_RMSD={lig_rmsd[mask].mean()*10:6.2f}+/-{lig_rmsd[mask].std()*10:5.2f} A | centroid={centroid_dist[mask].mean()*10:6.2f}+/-{centroid_dist[mask].std()*10:5.2f} A")
    print(f"  FULL: lig_RMSD={lig_rmsd.mean()*10:.2f}+/-{lig_rmsd.std()*10:.2f} A, centroid={centroid_dist.mean()*10:.2f}+/-{centroid_dist.std()*10:.2f} A")
    print(f"  First5ns: lig_RMSD={lig_rmsd[t_ns<5].mean()*10:.2f} A centroid={centroid_dist[t_ns<5].mean()*10:.2f} A")
    print(f"  Last35ns(65-100): lig_RMSD={lig_rmsd[t_ns>=65].mean()*10:.2f}+/-{lig_rmsd[t_ns>=65].std()*10:.2f} A centroid={centroid_dist[t_ns>=65].mean()*10:.2f}+/-{centroid_dist[t_ns>=65].std()*10:.2f} A")
    print(f"  Last10ns(90-100): lig_RMSD={lig_rmsd[t_ns>=90].mean()*10:.2f}+/-{lig_rmsd[t_ns>=90].std()*10:.2f} A centroid={centroid_dist[t_ns>=90].mean()*10:.2f}+/-{centroid_dist[t_ns>=90].std()*10:.2f} A")
    print()
