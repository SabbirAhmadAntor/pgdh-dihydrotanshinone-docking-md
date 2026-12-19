"""
Prepare MD input files (protein/cofactor/ligand/complex PDB+SDF) for the three
15-PGDH / dihydrotanshinone I systems, built from the ORIGINAL mmCIF structures
and the docked pose coordinates -- never from the PDBQT files (which have
merged nonpolar hydrogens and Gasteiger charges, wrong for MD).

File preparation only. Does not run any simulation, install any MD engine, or
rerun any docking.
"""
import os
import math
import requests
import gemmi
from rdkit import Chem
from rdkit.Chem import AllChem, rdMolDescriptors
from meeko import PDBQTMolecule, RDKitMolCreate

BASE_OUT = r"E:\Desktop\MD simulation 15pgdh"

STANDARD_HEAVY_ATOMS = {
    "ALA": {"N", "CA", "C", "O", "CB"},
    "ARG": {"N", "CA", "C", "O", "CB", "CG", "CD", "NE", "CZ", "NH1", "NH2"},
    "ASN": {"N", "CA", "C", "O", "CB", "CG", "OD1", "ND2"},
    "ASP": {"N", "CA", "C", "O", "CB", "CG", "OD1", "OD2"},
    "CYS": {"N", "CA", "C", "O", "CB", "SG"},
    "GLN": {"N", "CA", "C", "O", "CB", "CG", "CD", "OE1", "NE2"},
    "GLU": {"N", "CA", "C", "O", "CB", "CG", "CD", "OE1", "OE2"},
    "GLY": {"N", "CA", "C", "O"},
    "HIS": {"N", "CA", "C", "O", "CB", "CG", "ND1", "CD2", "CE1", "NE2"},
    "ILE": {"N", "CA", "C", "O", "CB", "CG1", "CG2", "CD1"},
    "LEU": {"N", "CA", "C", "O", "CB", "CG", "CD1", "CD2"},
    "LYS": {"N", "CA", "C", "O", "CB", "CG", "CD", "CE", "NZ"},
    "MET": {"N", "CA", "C", "O", "CB", "CG", "SD", "CE"},
    "PHE": {"N", "CA", "C", "O", "CB", "CG", "CD1", "CD2", "CE1", "CE2", "CZ"},
    "PRO": {"N", "CA", "C", "O", "CB", "CG", "CD"},
    "SER": {"N", "CA", "C", "O", "CB", "OG"},
    "THR": {"N", "CA", "C", "O", "CB", "OG1", "CG2"},
    "TRP": {"N", "CA", "C", "O", "CB", "CG", "CD1", "CD2", "NE1", "CE2", "CE3", "CZ2", "CZ3", "CH2"},
    "TYR": {"N", "CA", "C", "O", "CB", "CG", "CD1", "CD2", "CE1", "CE2", "CZ", "OH"},
    "VAL": {"N", "CA", "C", "O", "CB", "CG1", "CG2"},
}
STANDARD_AA = set(STANDARD_HEAVY_ATOMS)

KEY_RESIDUES = {
    "9PFL": [("SER", 138), ("PHE", 185)],
    "9PFM": [("SER", 138), ("TYR", 151), ("PHE", 185)],
    "8CVN": [("PHE", 185), ("TYR", 217)],
}

SYSTEMS = {
    "9PFL": dict(
        cif="receptor/9PFL.cif", chain="A", cofactor_resname="NAD",
        cofactor_desc="NAD+ (oxidized nicotinamide adenine dinucleotide), PDB chemical component NAD",
        cofactor_resnum=302,
        docked_pdbqt="poses/dihydrotanshinone_I_docked.pdbqt",
        expected_affinity=-8.938,
        other_ligand_codes={"A1CH2"},  # this structure's own co-crystallized inhibitor (not DHT-I)
    ),
    "9PFM": dict(
        cif="receptor/9PFM/9PFM.cif", chain="A", cofactor_resname="NAD",
        cofactor_desc="NAD+ (oxidized nicotinamide adenine dinucleotide), PDB chemical component NAD",
        cofactor_resnum=301,
        docked_pdbqt="poses/9PFM/dihydrotanshinone_I_docked.pdbqt",
        expected_affinity=-9.559,
        other_ligand_codes={"SWL"},
    ),
    "8CVN": dict(
        cif="receptor/8CVN/8CVN.cif", chain="A", cofactor_resname="NAI",
        cofactor_desc="NADH (reduced, 1,4-dihydronicotinamide adenine dinucleotide), PDB chemical component NAI",
        cofactor_resnum=301,
        docked_pdbqt="poses/8CVN/dihydrotanshinone_I_docked.pdbqt",
        expected_affinity=-10.50,
        other_ligand_codes={"SWL"},
    ),
}

EXCLUDE_RESNAMES = {"HOH", "EDO", "GOL", "IOD"}  # waters, ethylene glycol, glycerol, ions

report_lines = []


def log(msg=""):
    print(msg)
    report_lines.append(msg)


def fetch_rcsb_smiles(comp_id):
    r = requests.get(f"https://data.rcsb.org/rest/v1/core/chemcomp/{comp_id}", timeout=20)
    r.raise_for_status()
    d = r.json()
    return d["rcsb_chem_comp_descriptor"]["SMILES_stereo"], d["chem_comp"]["formula"]


def write_pdb_atoms(path, atom_records):
    """atom_records: list of dicts with serial,name,resname,chain,resnum,x,y,z,elem"""
    with open(path, "w") as f:
        for i, a in enumerate(atom_records, start=1):
            name = a["name"]
            name_field = f"{name:<4}" if len(name) == 4 else f" {name:<3}"
            f.write(
                f"HETATM{i:>5} {name_field}{'':1}{a['resname']:<3} {a['chain']:1}{a['resnum']:>4}    "
                f"{a['x']:8.3f}{a['y']:8.3f}{a['z']:8.3f}{1.00:6.2f}{0.00:6.2f}          {a['elem']:>2}\n"
            )
        f.write("END\n")


def gemmi_chain_to_records(chain, resname_filter, chain_label, resnum_map=None, altloc_ok=("\x00", "A")):
    records = []
    for res in chain:
        if resname_filter is not None and res.name not in resname_filter:
            continue
        resnum = resnum_map(res.seqid.num) if resnum_map else res.seqid.num
        for atom in res:
            if atom.altloc not in altloc_ok:
                continue
            if atom.element.name == "H":
                continue
            records.append({
                "name": atom.name, "resname": res.name, "chain": chain_label,
                "resnum": resnum, "x": atom.pos.x, "y": atom.pos.y, "z": atom.pos.z,
                "elem": atom.element.name,
            })
    return records


def write_records_as_atom(path, records, record_type="ATOM", append=False, start_serial=1):
    mode = "a" if append else "w"
    serial = start_serial
    with open(path, mode) as f:
        for a in records:
            name = a["name"]
            name_field = f"{name:<4}" if len(name) == 4 else f" {name:<3}"
            f.write(
                f"{record_type:<6}{serial:>5} {name_field}{'':1}{a['resname']:<3} {a['chain']:1}{a['resnum']:>4}    "
                f"{a['x']:8.3f}{a['y']:8.3f}{a['z']:8.3f}{1.00:6.2f}{0.00:6.2f}          {a['elem']:>2}\n"
            )
            serial += 1
    return serial


def dist(a, b):
    return math.dist((a["x"], a["y"], a["z"]), (b["x"], b["y"], b["z"]))


all_notes = {}

for sysname, cfg in SYSTEMS.items():
    log("=" * 70)
    log(f"SYSTEM {sysname}")
    log("=" * 70)
    outdir = os.path.join(BASE_OUT, f"{sysname}_DHTI")
    os.makedirs(outdir, exist_ok=True)
    notes = {"system": sysname}

    st = gemmi.read_structure(cfg["cif"])
    st.setup_entities()
    model = st[0]
    chainA = [ch for ch in model if ch.name == cfg["chain"]][0]

    # --- non-standard residues present in this chain, for reporting/exclusion ---
    other_resnames = sorted({res.name for res in chainA if res.name not in STANDARD_AA
                              and res.name not in (cfg["cofactor_resname"],)})
    log(f"Non-protein, non-cofactor HETATM residues in chain A (excluded from protein.pdb): {other_resnames}")
    known = EXCLUDE_RESNAMES | cfg["other_ligand_codes"]
    unexpected = [r for r in other_resnames if r not in known]
    crystal_ligs = [r for r in other_resnames if r in cfg["other_ligand_codes"]]
    if crystal_ligs:
        log(f"  (of which {crystal_ligs} is/are this structure's own co-crystallized inhibitor, correctly excluded -- DHT-I is not co-crystallized here, it is the docked pose used below)")
    if unexpected:
        log(f"  FLAG: unrecognized residue codes not accounted for: {unexpected} -- check before proceeding")
    notes["excluded_hetero"] = other_resnames

    # --- protein ---
    prot_records = gemmi_chain_to_records(chainA, STANDARD_AA, "A")
    protein_pdb = os.path.join(outdir, "protein.pdb")
    write_records_as_atom(protein_pdb, prot_records, record_type="ATOM")
    resnums = sorted({r["resnum"] for r in prot_records})
    n_res = len(resnums)
    n_atoms = len(prot_records)
    log(f"protein.pdb: {n_res} residues, {n_atoms} heavy atoms, residue range {resnums[0]}-{resnums[-1]}")

    gaps = [(a, b) for a, b in zip(resnums, resnums[1:]) if b - a > 1]
    if gaps:
        log(f"  FLAG chain breaks / missing residues (numbering gaps): {gaps}")
    else:
        log("  No numbering gaps in chain A (no missing residues / chain breaks detected).")

    # altloc B (or other) atoms dropped, for the record
    all_alt_records = gemmi_chain_to_records(chainA, STANDARD_AA, "A", altloc_ok=("\x00", "A", "B", "C"))
    n_dropped_alt = len(all_alt_records) - len(prot_records)
    log(f"  Alternate-conformer atoms present in mmCIF and resolved to altloc A: {n_dropped_alt} atoms dropped (kept altloc A / blank only)")

    # missing side-chain atoms
    by_res = {}
    for a in prot_records:
        by_res.setdefault((a["resnum"], a["resname"]), set()).add(a["name"])
    incomplete = []
    for (resnum, resname), names in sorted(by_res.items()):
        expected = STANDARD_HEAVY_ATOMS.get(resname)
        if expected is None:
            continue
        missing = expected - names
        if missing:
            incomplete.append((resnum, resname, sorted(missing)))
    if incomplete:
        log(f"  FLAG missing side-chain heavy atoms: {incomplete}")
    else:
        log("  No missing side-chain heavy atoms detected (standard atom set complete for every residue).")
    notes["gaps"] = gaps
    notes["incomplete_residues"] = incomplete
    notes["n_protein_residues"] = n_res
    notes["n_protein_atoms"] = n_atoms
    notes["alt_atoms_dropped"] = n_dropped_alt

    # --- cofactor ---
    cof_records = gemmi_chain_to_records(chainA, {cfg["cofactor_resname"]}, "A")
    if not cof_records:
        log(f"  FLAG: no {cfg['cofactor_resname']} residue found in chain A!")
    cof_resnum_actual = cof_records[0]["resnum"] if cof_records else None
    cofactor_pdb = os.path.join(outdir, "cofactor.pdb")
    write_records_as_atom(cofactor_pdb, cof_records, record_type="HETATM")
    log(f"cofactor.pdb: {cfg['cofactor_desc']}, residue code {cfg['cofactor_resname']}{cof_resnum_actual}, {len(cof_records)} heavy atoms (no explicit H -- consistent with protein.pdb, the MD setup tool / force-field template adds them)")
    notes["cofactor_desc"] = cfg["cofactor_desc"]
    notes["cofactor_resname"] = cfg["cofactor_resname"]
    notes["cofactor_resnum"] = cof_resnum_actual
    notes["n_cofactor_atoms"] = len(cof_records)

    # bond-order reference SDF for the cofactor (not one of the 4 required files,
    # extra evidence that bond orders / connectivity are correct and available for
    # GAFF2 parameterisation if a published NAD/NADH force field is not used instead)
    smiles, rcsb_formula = fetch_rcsb_smiles(cfg["cofactor_resname"])
    template = Chem.MolFromSmiles(smiles)
    raw = Chem.MolFromPDBFile(cofactor_pdb, removeHs=False, sanitize=False)
    try:
        cof_mol = AllChem.AssignBondOrdersFromTemplate(template, raw)
        cof_mol = Chem.AddHs(cof_mol, addCoords=True)
        Chem.SanitizeMol(cof_mol)
        cof_formula = rdMolDescriptors.CalcMolFormula(cof_mol)
        cof_charge = Chem.GetFormalCharge(cof_mol)
        ref_sdf = os.path.join(outdir, "cofactor_bondorders_reference.sdf")
        w = Chem.SDWriter(ref_sdf)
        w.write(cof_mol)
        w.close()
        log(f"  Bond-order check (reference only, via RCSB SMILES for {cfg['cofactor_resname']}): reconstructed formula {cof_formula} (RCSB {rcsb_formula}), formal charge {cof_charge} -> cofactor_bondorders_reference.sdf")
        notes["cofactor_formula"] = cof_formula
        notes["cofactor_charge"] = cof_charge
    except Exception as e:
        log(f"  FLAG: could not reconstruct cofactor bond orders automatically ({e}); cofactor.pdb atom names/residue code are still correct, but bond-order reference SDF was not produced")
        notes["cofactor_formula"] = None
        notes["cofactor_charge"] = None

    # --- ligand: recover bond orders from the docked PDBQT via Meeko (never from a bare PDBQT guess) ---
    pm = PDBQTMolecule.from_file(cfg["docked_pdbqt"], skip_typing=True)
    pm._current_pose = 0
    top_affinity = pm.score
    mols = RDKitMolCreate.from_pdbqt_mol(pm)
    lig_mol = mols[0]  # has one conformer per pose; conformer 0 = mode 1 = top pose
    top_pose_positions = [lig_mol.GetConformer(0).GetAtomPosition(i) for i in range(lig_mol.GetNumAtoms())]
    lig_mol.RemoveAllConformers()  # drop poses 2-9, keep only the top pose
    only_conf = Chem.Conformer(lig_mol.GetNumAtoms())
    for i, p in enumerate(top_pose_positions):
        only_conf.SetAtomPosition(i, p)
    lig_mol.AddConformer(only_conf, assignId=True)

    lig_formula = rdMolDescriptors.CalcMolFormula(lig_mol)
    lig_charge = Chem.GetFormalCharge(lig_mol)
    lig_natoms = lig_mol.GetNumAtoms()
    ok_formula = (lig_formula == "C18H14O3")
    ok_affinity = abs(top_affinity - cfg["expected_affinity"]) < 0.02

    log(f"ligand top-pose affinity from docked PDBQT (mode 1): {top_affinity:.3f} kcal/mol (expected {cfg['expected_affinity']:.3f}) -> {'MATCH' if ok_affinity else 'FLAG: MISMATCH'}")
    log(f"ligand reconstructed formula: {lig_formula}, atom count (incl. H): {lig_natoms}, formal net charge: {lig_charge} -> {'MATCH C18H14O3' if ok_formula else 'FLAG: formula mismatch'}")

    # give the ligand residue a distinct, clearly-arbitrary 3-letter code (DHT-I
    # was not co-crystallized in these structures, so there is no official PDB
    # chemical-component code for it)
    lig_resname = "DTI"
    lig_chain = "A"
    lig_resnum = 1
    elem_counts = {}
    atom_names = []
    for atom in lig_mol.GetAtoms():
        elem = atom.GetSymbol()
        elem_counts[elem] = elem_counts.get(elem, 0) + 1
        aname = f"{elem}{elem_counts[elem]}"
        atom_names.append(aname)
        info = Chem.AtomPDBResidueInfo()
        info.SetResidueName(f"{lig_resname:<3}")
        info.SetChainId(lig_chain)
        info.SetResidueNumber(lig_resnum)
        info.SetIsHeteroAtom(True)
        info.SetName(f" {aname:<3}" if len(aname) < 4 else aname)
        atom.SetMonomerInfo(info)

    ligand_sdf = os.path.join(outdir, "ligand.sdf")
    w = Chem.SDWriter(ligand_sdf)
    w.write(lig_mol)
    w.close()
    ligand_pdb = os.path.join(outdir, "ligand.pdb")
    Chem.MolToPDBFile(lig_mol, ligand_pdb)
    log(f"ligand.sdf / ligand.pdb written: {lig_natoms} atoms (all H included), residue code {lig_resname} (arbitrary, not an official PDB component), chain {lig_chain}, resnum {lig_resnum}")

    notes["ligand_formula"] = lig_formula
    notes["ligand_charge"] = lig_charge
    notes["ligand_natoms"] = lig_natoms
    notes["ligand_affinity"] = top_affinity
    notes["ligand_affinity_expected"] = cfg["expected_affinity"]
    notes["ligand_affinity_match"] = ok_affinity
    notes["ligand_formula_match"] = ok_formula

    # cross-check ligand heavy-atom coordinates against the already-existing docked
    # complex PDB for this system (built earlier from the same top1 pose)
    existing_complex = f"poses/{'' if sysname=='9PFL' else sysname+'/'}dihydrotanshinone_I_complex.pdb"
    heavy_idx = [atom.GetIdx() for atom in lig_mol.GetAtoms() if atom.GetSymbol() != "H"]
    conf = lig_mol.GetConformer(0)
    new_heavy_xyz = [tuple(conf.GetAtomPosition(i)) for i in heavy_idx]

    old_lig_atoms = []
    for l in open(existing_complex):
        if l.startswith("HETATM") and l[17:20].strip() not in ("NAD", "NAI", "HOH"):
            old_lig_atoms.append((float(l[30:38]), float(l[38:46]), float(l[46:54])))
    if len(old_lig_atoms) == len(new_heavy_xyz):
        max_d = max(math.dist(a, b) for a, b in zip(sorted(new_heavy_xyz), sorted(old_lig_atoms)))
        log(f"  Cross-check vs existing docked complex ({existing_complex}): {len(old_lig_atoms)} heavy atoms, "
            f"max pairwise-sorted coordinate difference {max_d:.3f} A (sorted-order sanity check, not atom-matched)")
    else:
        log(f"  Cross-check vs existing docked complex: atom count differs ({len(old_lig_atoms)} vs {len(new_heavy_xyz)} heavy atoms) -- FLAG, needs manual look")

    # --- complex.pdb: protein (chain A, heavy) + cofactor (chain B, heavy) + ligand (chain C, incl. H) ---
    complex_pdb = os.path.join(outdir, "complex.pdb")
    serial = write_records_as_atom(complex_pdb, prot_records, record_type="ATOM", append=False, start_serial=1)
    with open(complex_pdb, "a") as f:
        f.write("TER\n")
    cof_records_b = [dict(r, chain="B") for r in cof_records]
    serial = write_records_as_atom(complex_pdb, cof_records_b, record_type="HETATM", append=True, start_serial=serial)
    with open(complex_pdb, "a") as f:
        f.write("TER\n")
    lig_records_c = []
    for atom in lig_mol.GetAtoms():
        p = conf.GetAtomPosition(atom.GetIdx())
        lig_records_c.append({
            "name": atom_names[atom.GetIdx()], "resname": lig_resname, "chain": "C", "resnum": 1,
            "x": p.x, "y": p.y, "z": p.z, "elem": atom.GetSymbol(),
        })
    serial = write_records_as_atom(complex_pdb, lig_records_c, record_type="HETATM", append=True, start_serial=serial)
    with open(complex_pdb, "a") as f:
        f.write("TER\nEND\n")
    log(f"complex.pdb written: chain A = protein ({n_atoms} heavy atoms), chain B = cofactor ({len(cof_records)} heavy atoms, resnum {cof_resnum_actual}), chain C = ligand ({len(lig_records_c)} atoms incl. H, resnum 1)")

    # --- clash + key-contact check on the assembled complex ---
    all_prot = prot_records
    all_cof = cof_records_b
    lig_heavy = [r for r in lig_records_c if r["elem"] != "H"]

    def min_dist_to_prot(other_atoms):
        contacts = {}
        for p in all_prot:
            for o in other_atoms:
                d = dist(p, o)
                key = (p["resname"], p["resnum"])
                if key not in contacts or d < contacts[key]:
                    contacts[key] = d
        return contacts

    lig_contacts = min_dist_to_prot(lig_heavy)
    clashes = [(k, v) for k, v in lig_contacts.items() if v < 1.5]
    if clashes:
        log(f"  FLAG potential steric clash(es) between ligand and protein (<1.5 A): {clashes}")
    else:
        log("  No steric clashes (<1.5 A) between ligand and protein heavy atoms.")

    cof_contacts_prot = min_dist_to_prot(all_cof)
    cof_clashes = [(k, v) for k, v in cof_contacts_prot.items() if v < 1.5]
    if cof_clashes:
        log(f"  FLAG potential steric clash(es) between cofactor and protein (<1.5 A): {cof_clashes}")
    else:
        log("  No steric clashes (<1.5 A) between cofactor and protein heavy atoms.")

    log(f"  Key-residue contact check (<=4.0 A to ligand, expected: {KEY_RESIDUES[sysname]}):")
    for resname, resnum in KEY_RESIDUES[sysname]:
        d = lig_contacts.get((resname, resnum))
        status = f"CONTACT (min {d:.2f} A)" if d is not None and d <= 4.0 else "NO CONTACT within 4 A -- FLAG"
        log(f"    {resname}{resnum}: {status}")

    notes["complex_ligand_clashes"] = clashes
    notes["complex_cofactor_clashes"] = cof_clashes
    notes["key_contacts"] = {f"{rn}{rnum}": lig_contacts.get((rn, rnum)) for rn, rnum in KEY_RESIDUES[sysname]}

    all_notes[sysname] = notes
    log()

log("ALL SYSTEMS DONE")

with open(os.path.join(BASE_OUT, "_prepare_md_inputs_report.txt"), "w") as f:
    f.write("\n".join(report_lines))

import json
with open(os.path.join(BASE_OUT, "_prepare_md_inputs_notes.json"), "w") as f:
    json.dump(all_notes, f, indent=2, default=str)
