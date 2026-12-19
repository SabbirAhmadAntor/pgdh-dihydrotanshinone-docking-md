import sys
from rdkit import Chem
from rdkit.Chem import AllChem, rdMolDescriptors

sdf_in = sys.argv[1]
sdf_out = sys.argv[2]

mol = Chem.MolFromMolFile(sdf_in, removeHs=False)
if mol is None:
    raise SystemExit(f"Failed to parse {sdf_in}")

mol = Chem.AddHs(mol, addCoords=True)

# Confirm 3D
conf = mol.GetConformer()
has3d = any(abs(conf.GetAtomPosition(i).z) > 1e-4 for i in range(mol.GetNumAtoms()))
if not has3d:
    print("No 3D coords found, embedding...")
    AllChem.EmbedMolecule(mol, randomSeed=42, useRandomCoords=True)
    AllChem.MMFFOptimizeMolecule(mol, maxIters=2000)
else:
    # light optimization to relax added hydrogens
    try:
        AllChem.MMFFOptimizeMolecule(mol, maxIters=1000)
    except Exception as e:
        print("MMFF opt skipped:", e)

Chem.SanitizeMol(mol)
formula = rdMolDescriptors.CalcMolFormula(mol)
print("Formula (with H):", formula)

w = Chem.SDWriter(sdf_out)
w.write(mol)
w.close()
print("wrote", sdf_out)
