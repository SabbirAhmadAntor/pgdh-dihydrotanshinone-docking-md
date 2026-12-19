import numpy as np
BASE = "/home/antor/md_15pgdh_analysis"
docking_contacts = {
    '9PFL_DHTI': {138,139,145,183,185,190,194,210},
    '9PFM_DHTI': {138,140,145,148,151,185,191,210},
    '8CVN_DHTI': {139,185,217},
}
offset = {'9PFL_DHTI': -1, '9PFM_DHTI': 0, '8CVN_DHTI': 0}
def load_xvg(path):
    data=[]
    for line in open(path):
        if line.startswith(('#','@')): continue
        parts=line.split()
        if parts: data.append([float(x) for x in parts])
    return np.array(data)

out=[]
for sysname in ['9PFL_DHTI','9PFM_DHTI','8CVN_DHTI']:
    d = load_xvg(f'{BASE}/{sysname}/05_protein/residue_contact_occupancy.xvg')
    resnum_gro, occ = d[:,0].astype(int), d[:,1]
    off = offset[sysname]
    dock_set_gro = {r+off for r in docking_contacts[sysname]}
    out.append(f"\n=== {sysname} (residues >=30% occupancy, original PDB numbering) ===")
    for rg,o in sorted(zip(resnum_gro,occ), key=lambda x:-x[1]):
        if o>=0.30:
            orig = rg-off
            flag = "" if rg in dock_set_gro else "  NEW (not in docking Table S1 contact set)"
            out.append(f"  {orig:4d}  {o*100:5.1f}%{flag}")
with open(f"{BASE}/cross_system_comparison/newly_contacted_residues.txt","w") as f:
    f.write("\n".join(out))
print("\n".join(out))
