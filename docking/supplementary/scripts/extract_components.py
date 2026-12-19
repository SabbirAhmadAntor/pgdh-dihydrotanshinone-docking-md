import gemmi

st = gemmi.read_structure("receptor/9PFL.cif")
st.setup_entities()
model = st[0]

STANDARD_AA = {
    "ALA","ARG","ASN","ASP","CYS","GLN","GLU","GLY","HIS","ILE",
    "LEU","LYS","MET","PHE","PRO","SER","THR","TRP","TYR","VAL",
    "MSE","SEC","PYL"
}

def write_selected(out_path, chain_filter, res_filter, keep_hetflag=None):
    doc_st = gemmi.Structure()
    doc_st.name = st.name
    doc_st.cell = st.cell
    doc_st.spacegroup_hm = st.spacegroup_hm
    m2 = gemmi.Model(model.num)
    for chain in model:
        if chain_filter and chain.name not in chain_filter:
            continue
        c2 = gemmi.Chain(chain.name)
        for res in chain:
            if not res_filter(res):
                continue
            c2.add_residue(res)
        if len(c2) > 0:
            m2.add_chain(c2)
    doc_st.add_model(m2)
    doc_st.setup_entities()
    doc_st.write_pdb(out_path)
    print("wrote", out_path)

# 1. Protein only, chain A, standard residues
write_selected(
    "receptor/protein_A.pdb",
    {"A"},
    lambda r: r.name in STANDARD_AA,
)

# 2. NAD cofactor, chain A
write_selected(
    "receptor/nad_A.pdb",
    {"A"},
    lambda r: r.name == "NAD",
)

# 3. Co-crystallized inhibitor A1CH2, chain A
write_selected(
    "receptor/crystal_ligand_A.pdb",
    {"A"},
    lambda r: r.name == "A1CH2",
)

print("Done.")
