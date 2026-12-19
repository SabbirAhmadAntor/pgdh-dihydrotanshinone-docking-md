import numpy as np

BASE = "/home/antor/md_15pgdh_analysis"

def load_xvg_multiframe(path):
    """gmx traj -ox output: each row = time, x1,y1,z1,x2,y2,z2,...
    Returns t (n_frames,), coords (n_frames, n_atoms, 3)"""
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
    """Optimal rotation+translation mapping P onto Q (both Nx3, already same N, correspondence by index).
    Returns R (3x3), t (3,) such that Q_hat = (R @ P.T).T + t minimizes RMSD to Q."""
    Pc = P.mean(axis=0)
    Qc = Q.mean(axis=0)
    P0 = P - Pc
    Q0 = Q - Qc
    H = P0.T @ Q0
    U, S, Vt = np.linalg.svd(H)
    d = np.sign(np.linalg.det(Vt.T @ U.T))
    D = np.diag([1, 1, d])
    R = Vt.T @ D @ U.T
    t = Qc - R @ Pc
    return R, t

# --- load reference (9PFL frame 0) ---
_, ref_ca = load_xvg_multiframe(f"{BASE}/9PFL_DHTI/06_crossfit/ref_CA_frame0.xvg")
_, ref_lig = load_xvg_multiframe(f"{BASE}/9PFL_DHTI/06_crossfit/ref_ligand_frame0.xvg")
ref_ca = ref_ca[0]     # (255,3)
ref_lig = ref_lig[0]   # (21,3)

# --- load 8CVN full trajectory ---
t_ca, ca_traj = load_xvg_multiframe(f"{BASE}/8CVN_DHTI/06_crossfit/ca_common255_alltime.xvg")
t_lig, lig_traj = load_xvg_multiframe(f"{BASE}/8CVN_DHTI/06_crossfit/ligand_alltime.xvg")
assert ca_traj.shape[1] == 255 and ref_ca.shape[0] == 255
assert lig_traj.shape[1] == 21 and ref_lig.shape[0] == 21
assert np.allclose(t_ca, t_lig)

n_frames = len(t_ca)
ca_fit_rmsd = np.zeros(n_frames)
lig_rmsd = np.zeros(n_frames)
centroid_dist = np.zeros(n_frames)

ref_lig_centroid = ref_lig.mean(axis=0)

for i in range(n_frames):
    R, tr = kabsch(ca_traj[i], ref_ca)
    ca_fit_rmsd[i] = np.sqrt(np.mean(np.sum(((R @ ca_traj[i].T).T + tr - ref_ca) ** 2, axis=1)))
    transformed_lig = (R @ lig_traj[i].T).T + tr
    lig_rmsd[i] = np.sqrt(np.mean(np.sum((transformed_lig - ref_lig) ** 2, axis=1)))
    centroid_dist[i] = np.linalg.norm(transformed_lig.mean(axis=0) - ref_lig_centroid)

out = np.column_stack([t_ca, ca_fit_rmsd, lig_rmsd, centroid_dist])
np.savetxt(f"{BASE}/8CVN_DHTI/06_crossfit/crossfit_timeseries.dat", out,
           header="time(ps) CA_fit_RMSD(nm) ligand_heavy_RMSD_vs_9PFL(nm) ligand_centroid_dist_vs_9PFL(nm)")

t_ns = t_ca / 1000
print(f"n_frames = {n_frames}")
print(f"C-alpha Kabsch fit RMSD (255 common CA, 8CVN-vs-9PFL, per-frame): mean={ca_fit_rmsd.mean()*10:.3f} A sd={ca_fit_rmsd.std()*10:.3f} A")
print(f"  (docking study's static-structure value for comparison: 0.725 A)")
print()
print("Ligand heavy-atom RMSD (transformed 8CVN ligand vs 9PFL docked-pose ligand):")
for lo, hi in [(0,5),(5,10),(10,60),(60,65),(65,100)]:
    mask = (t_ns>=lo)&(t_ns<hi)
    if mask.sum()==0: continue
    print(f"  t={lo:3d}-{hi:3d} ns: RMSD mean={lig_rmsd[mask].mean()*10:.2f} A sd={lig_rmsd[mask].std()*10:.2f} A | centroid_dist mean={centroid_dist[mask].mean()*10:.2f} A sd={centroid_dist[mask].std()*10:.2f} A")
print()
print(f"Full-traj: RMSD mean={lig_rmsd.mean()*10:.2f} A, centroid mean={centroid_dist.mean()*10:.2f} A")
print(f"First 5 ns:  RMSD={lig_rmsd[t_ns<5].mean()*10:.2f} A, centroid={centroid_dist[t_ns<5].mean()*10:.2f} A")
print(f"Last 35 ns (65-100ns plateau): RMSD={lig_rmsd[t_ns>=65].mean()*10:.2f} +/- {lig_rmsd[t_ns>=65].std()*10:.2f} A, centroid={centroid_dist[t_ns>=65].mean()*10:.2f} +/- {centroid_dist[t_ns>=65].std()*10:.2f} A")
print()
print("Docking study's own cross-conformation reference (9PFL vs 8CVN, static structures): RMSD=9.11 A, centroid=7.17 A")
