import sys
from rdkit import Chem
from rdkit.Chem import AllChem
import numpy as np

pdb_in = sys.argv[1]
sdf_out = sys.argv[2]
centroid_out = sys.argv[3]
smiles = sys.argv[4]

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

raw_conf = raw.GetConformer()
heavy_coords = np.array([list(raw_conf.GetAtomPosition(i)) for i in range(raw.GetNumAtoms())])
heavy_centroid = heavy_coords.mean(axis=0)
print("Crystal ligand centroid (heavy atoms only, from PDB):", heavy_centroid)
np.save(centroid_out, heavy_centroid)
