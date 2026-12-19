from rdkit import Chem
from rdkit.Chem import rdMolAlign, AllChem
from rdkit import RDLogger
RDLogger.DisableLog('rdApp.*')
import os
from collections import Counter

B = os.path.expanduser('~/pgdh_docking_backup')
SYS = {'9PFL': ('ligands/crystal_ligand_prepared.sdf', 'poses/crystal_ligand_top1.pdb'),
       '9PFM': ('ligands/9PFM/crystal_ligand_prepared.sdf', 'poses/9PFM/crystal_ligand_top1.pdb'),
       '8CVN': ('ligands/8CVN/crystal_ligand_prepared.sdf', 'poses/8CVN/crystal_ligand_top1.pdb')}
PUB = {'9PFL': 0.379, '9PFM': 0.564, '8CVN': 1.462}

def formula(m):
    return dict(Counter(a.GetSymbol() for a in m.GetAtoms()))

def strip_h(m):
    em = Chem.RWMol(m)
    for i in sorted([a.GetIdx() for a in m.GetAtoms()
                     if a.GetAtomicNum() == 1 or a.GetSymbol() == 'H'], reverse=True):
        em.RemoveAtom(i)
    return em.GetMol()

print(f"{'System':<8}{'ref':>6}{'pose':>6}{'RMSD':>9}{'published':>11}{'diff':>8}   composition")
for s, (refp, posep) in SYS.items():
    ref  = Chem.MolFromMolFile(os.path.join(B, refp), removeHs=True)
    pose = Chem.MolFromPDBFile(os.path.join(B, posep), removeHs=False, sanitize=False)
    if ref is None or pose is None:
        print(f"{s:<8} read failed"); continue
    pose = strip_h(pose)
    na, nb = ref.GetNumAtoms(), pose.GetNumAtoms()
    comp = f"ref {formula(ref)}  pose {formula(pose)}"
    if na != nb:
        print(f"{s:<8}{na:>6}{nb:>6}   mismatch                    {comp}"); continue
    try:
        pose = AllChem.AssignBondOrdersFromTemplate(ref, pose)
        r = rdMolAlign.CalcRMS(pose, ref)
        p = PUB[s]
        print(f"{s:<8}{na:>6}{nb:>6}{r:>9.3f}{p:>11.3f}{r-p:>+8.3f}")
    except Exception as e:
        print(f"{s:<8}{na:>6}{nb:>6}   template failed: {e}")
