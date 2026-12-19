from rdkit import Chem
from rdkit.Chem import AllChem

nad_smiles = "NC(=O)c1ccc[n+](c1)[C@@H]2O[C@H](CO[P]([O-])(=O)O[P@](O)(=O)OC[C@H]3O[C@H]([C@H](O)[C@@H]3O)n4cnc5c(N)ncnc45)[C@@H](O)[C@H]2O"
template = Chem.MolFromSmiles(nad_smiles)
print("template atoms (heavy):", template.GetNumAtoms())

raw = Chem.MolFromPDBFile("receptor/nad_A.pdb", removeHs=False, sanitize=False)
print("raw atoms from pdb:", raw.GetNumAtoms())

mol = AllChem.AssignBondOrdersFromTemplate(template, raw)
mol = Chem.AddHs(mol, addCoords=True)
Chem.SanitizeMol(mol)
print("final atoms with H:", mol.GetNumAtoms())

# Gasteiger charges (meeko ligand prep will also assign, but compute here for sanity check)
AllChem.ComputeGasteigerCharges(mol)

conf = mol.GetConformer()
w = Chem.SDWriter("receptor/nad_A_prepared.sdf")
w.write(mol)
w.close()
print("wrote receptor/nad_A_prepared.sdf")

Chem.MolToPDBFile(mol, "receptor/nad_A_withH.pdb")
print("wrote receptor/nad_A_withH.pdb")
