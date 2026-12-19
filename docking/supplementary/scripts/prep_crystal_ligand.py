from rdkit import Chem
from rdkit.Chem import AllChem
import numpy as np

smi = "CN1C(=O)N2C=CC(=CC2=N1)N3CCOc4c3ccc(c4)C(=O)N5CCC(CC5)(F)F"
template = Chem.MolFromSmiles(smi)
print("template heavy atoms:", template.GetNumAtoms())

raw = Chem.MolFromPDBFile("receptor/crystal_ligand_A.pdb", removeHs=False, sanitize=False)
print("raw atoms from pdb:", raw.GetNumAtoms())

mol = AllChem.AssignBondOrdersFromTemplate(template, raw)
mol = Chem.AddHs(mol, addCoords=True)
Chem.SanitizeMol(mol)
print("final atoms with H:", mol.GetNumAtoms())

w = Chem.SDWriter("ligands/crystal_ligand_prepared.sdf")
w.write(mol)
w.close()
print("wrote ligands/crystal_ligand_prepared.sdf")

conf = mol.GetConformer()
coords = np.array([list(conf.GetAtomPosition(i)) for i in range(mol.GetNumAtoms())])
centroid = coords.mean(axis=0)
print("Crystal ligand centroid (heavy+H):", centroid)

# also centroid using only original heavy (crystal) atoms for the docking box reference
raw_conf = raw.GetConformer()
heavy_coords = np.array([list(raw_conf.GetAtomPosition(i)) for i in range(raw.GetNumAtoms())])
heavy_centroid = heavy_coords.mean(axis=0)
print("Crystal ligand centroid (heavy atoms only, from PDB):", heavy_centroid)

np.save("ligands/crystal_centroid.npy", heavy_centroid)
