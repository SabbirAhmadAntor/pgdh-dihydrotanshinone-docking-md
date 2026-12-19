import sys
from rdkit import Chem
from rdkit.Chem import AllChem

pdb_in = sys.argv[1]
sdf_out = sys.argv[2]
smiles = sys.argv[3]

template = Chem.MolFromSmiles(smiles)
print("template heavy atoms:", template.GetNumAtoms())

raw = Chem.MolFromPDBFile(pdb_in, removeHs=False, sanitize=False)
print("raw atoms from pdb:", raw.GetNumAtoms())

mol = AllChem.AssignBondOrdersFromTemplate(template, raw)
mol = Chem.AddHs(mol, addCoords=True)
Chem.SanitizeMol(mol)
print("final atoms with H:", mol.GetNumAtoms())

w = Chem.SDWriter(sdf_out)
w.write(mol)
w.close()
print("wrote", sdf_out)
