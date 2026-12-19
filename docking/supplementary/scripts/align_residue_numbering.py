import gemmi
from Bio import Align
from Bio.Align import substitution_matrices

three_to_one = gemmi.ResidueInfo

def get_seq_with_numbers(cif_path, chain_name):
    st = gemmi.read_structure(cif_path)
    st.setup_entities()
    model = st[0]
    chain = None
    for c in model:
        if c.name == chain_name:
            chain = c
            break
    seq = []
    nums = []
    for res in chain:
        info = gemmi.find_tabulated_residue(res.name)
        if info and info.is_amino_acid():
            code = gemmi.find_tabulated_residue(res.name).one_letter_code.upper()
            if code == '' or code == ' ':
                continue
            seq.append(code)
            nums.append(res.seqid.num)
    return "".join(seq), nums

ref_seq, ref_nums = get_seq_with_numbers("receptor/9PFL.cif", "A")
print("9PFL length:", len(ref_seq))

aligner = Align.PairwiseAligner()
aligner.substitution_matrix = substitution_matrices.load("BLOSUM62")
aligner.open_gap_score = -10
aligner.extend_gap_score = -0.5
aligner.mode = "global"

KEY_NUMS = [138, 151, 155, 185, 217]
key_idx_in_ref = {n: ref_nums.index(n) for n in KEY_NUMS}

for pdbid, path, chain_name in [("9PFM", "receptor/9PFM/9PFM.cif", "A"), ("8CVN", "receptor/8CVN/8CVN.cif", "A")]:
    seq, nums = get_seq_with_numbers(path, chain_name)
    print(f"\n=== {pdbid} chain {chain_name}: length {len(seq)} ===")
    alignment = aligner.align(ref_seq, seq)[0]
    # Build mapping from ref index -> query index using aligned coordinates
    ref_aligned, query_aligned = alignment.aligned
    ref_to_query = {}
    for (r0, r1), (q0, q1) in zip(ref_aligned, query_aligned):
        for offset in range(r1 - r0):
            ref_to_query[r0 + offset] = q0 + offset

    for keynum in KEY_NUMS:
        ref_idx = key_idx_in_ref[keynum]
        ref_res = ref_seq[ref_idx]
        q_idx = ref_to_query.get(ref_idx)
        if q_idx is None:
            print(f"  9PFL residue {ref_res}{keynum} (ref idx {ref_idx}) -> NO ALIGNED MATCH in {pdbid}")
            continue
        q_res = seq[q_idx]
        q_num = nums[q_idx]
        match = "MATCH" if q_res == ref_res else "MISMATCH"
        same_number = "(same numbering)" if q_num == keynum else f"(DIFFERENT: {pdbid} number = {q_num})"
        print(f"  9PFL {ref_res}{keynum} -> {pdbid} {q_res}{q_num} {match} {same_number}")
