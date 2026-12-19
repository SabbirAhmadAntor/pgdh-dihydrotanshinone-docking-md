import docx
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

DST = "E:/Desktop/15PGDH_DHTI_Manuscript.docx"
FIG = "figures"
IMG_W = Inches(6.0)

doc = docx.Document()

# ---------------------------------------------------------------------------
# document-wide default font
# ---------------------------------------------------------------------------
style = doc.styles["Normal"]
style.font.name = "Times New Roman"
style.font.size = Pt(12)


def add_title(text):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(16)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return p


def add_h1(text):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(14)
    return p


def add_h2(text):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(12.5)
    return p


def add_body(text, justify=True):
    p = doc.add_paragraph()
    if justify:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(text)
    r.font.size = Pt(12)
    return p


def add_image(path, width=IMG_W):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(path, width=width)
    return p


def add_caption(bold_prefix, rest):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(12)
    r1 = p.add_run(bold_prefix + " ")
    r1.bold = True
    r1.italic = True
    r1.font.size = Pt(10)
    r2 = p.add_run(rest)
    r2.italic = True
    r2.font.size = Pt(10)
    return p


def add_table(headers, rows, col_widths=None):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Light Grid Accent 1"
    hdr = t.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = ""
        p = hdr[i].paragraphs[0]
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(10.5)
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            r = p.add_run(str(val))
            r.font.size = Pt(10.5)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    return t


def add_table_caption(bold_prefix, rest):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(10)
    r1 = p.add_run(bold_prefix + " ")
    r1.bold = True
    r1.italic = True
    r1.font.size = Pt(10)
    r2 = p.add_run(rest)
    r2.italic = True
    r2.font.size = Pt(10)
    return p


# ===========================================================================
# TITLE
# ===========================================================================
add_title("Molecular Docking of Dihydrotanshinone I into Human 15-PGDH Across an "
          "Induced-Fit Structural Ensemble")
add_body(
    "Materials and methods, and results, for a pilot ensemble docking study of "
    "dihydrotanshinone I and the comparator compound panaxynol against three "
    "experimentally determined conformations of human 15-hydroxyprostaglandin "
    "dehydrogenase (15-PGDH).",
    justify=False,
)
doc.add_paragraph()

# ===========================================================================
# 2. MATERIALS AND METHODS
# ===========================================================================
add_h1("2. Materials and Methods")

add_h2("2.1. Protein structures and receptor preparation")
add_body(
    "Three experimentally determined structures of human 15-PGDH were retrieved from "
    "the RCSB Protein Data Bank (Burley et al., 2023) and used together as a small "
    "ensemble of inhibitor-bound receptor conformations, so that binding could be "
    "judged across more than one static snapshot of the enzyme. The set comprised the "
    "X-ray cocrystal structures 9PFL and 9PFM (Dodda et al., 2025) and the cryo-electron "
    "microscopy structure 8CVN (Huang et al., 2023), each solved with a bound "
    "small-molecule inhibitor and its nicotinamide cofactor. Coordinate files were "
    "downloaded in mmCIF format, since the legacy PDB format is no longer generated for "
    "some of these depositions, and parsed with gemmi (Wojdyr, 2022)."
)
add_body(
    "15-PGDH is a homodimer in which each protomer carries its own copy of the cofactor "
    "and, in these structures, its own copy of the bound inhibitor. In all three "
    "depositions the opposing protomer lay more than 6 Å from the inhibitor bound to "
    "chain A, so a single protomer together with its own cofactor was used as the "
    "docking receptor in every case, rather than the full dimer. Crystallographic "
    "waters, iodide or other ions, glycerol, and ethylene glycol were removed. The "
    "nicotinamide cofactor was kept, because the substrate pocket sits immediately "
    "against it, and its bond orders and protonation state were rebuilt from the "
    "official RCSB chemical component SMILES using RDKit (Landrum, n.d.), giving NAD "
    "for 9PFL and 9PFM and NADH for 8CVN. Residues with alternate conformers were "
    "resolved to a single altloc before preparation. Polar hydrogens were added and "
    "Gasteiger partial charges (Gasteiger & Marsili, 1980) were assigned during "
    "receptor preparation with Meeko (Forli Lab, n.d.), and each protein plus its "
    "cofactor was written out as a single rigid receptor in PDBQT format. The three "
    "structures and the inhibitor bound in each are summarised in Table 1."
)

add_table(
    ["PDB ID", "Method", "Cofactor", "Co-crystallized inhibitor", "Role"],
    [
        ["9PFL", "X-ray", "NAD", "A1CH2 (C21H21F2N5O3)", "Primary inhibitor-bound receptor"],
        ["9PFM", "X-ray", "NAD", "SWL (C19H23N5OS3)", "Independent X-ray receptor"],
        ["8CVN", "Cryo-EM", "NADH", "SWL / SW209415 (C19H23N5OS3)", "Independent, lid-closed conformation"],
    ],
)
add_table_caption("Table 1.", "Human 15-PGDH structures used as the docking "
                  "ensemble. All three use identical canonical residue numbering "
                  "for the flagged residues, and chain A plus its own cofactor "
                  "was used as the receptor in every case.")

add_h2("2.2. Ligand and reference-inhibitor preparation")
add_body(
    "The candidate ligand dihydrotanshinone I and the comparator compound panaxynol, "
    "also known as falcarinol, were retrieved from PubChem (Kim et al., 2023) by name "
    "and confirmed against the expected molecular formula and mass before use (Table 2). "
    "Each structure's own co-crystallized inhibitor was additionally extracted directly "
    "from its coordinate file for the redocking validation described below, and its "
    "identity was likewise confirmed against the corresponding RCSB chemical component "
    "record. Three-dimensional coordinates for dihydrotanshinone I and panaxynol were "
    "taken from PubChem, hydrogens were added, and the geometry was relaxed with the "
    "Merck molecular force field (Halgren, 1996) as implemented in RDKit. Every ligand, "
    "including the three extracted reference inhibitors, was then converted to PDBQT "
    "with Meeko."
)

add_table(
    ["Compound", "Role", "PubChem CID", "Formula", "MW (g/mol)"],
    [
        ["Dihydrotanshinone I", "Candidate", "11425923", "C18H14O3", "278.3"],
        ["Panaxynol (falcarinol)", "Comparator", "5281149", "C17H24O", "244.4"],
    ],
)
add_table_caption("Table 2.", "Identity confirmation of the docked ligands.")

add_h2("2.3. Binding site definition and docking grid")
add_body(
    "For each receptor, the search space was centred on the centroid of that "
    "structure's own co-crystallized inhibitor, using its heavy-atom coordinates, and "
    "defined as a cube 24 Å on a side. Centring the box on the experimentally "
    "observed inhibitor position anchors the search on a region already known to be "
    "the binding site, rather than on a pocket predicted by some other method, and "
    "holding the box size fixed across the three receptors keeps the resulting scores "
    "comparable between structures."
)

add_h2("2.4. Redocking validation")
add_body(
    "Before any candidate compound was docked, the protocol was validated separately "
    "for each of the three receptors by extracting that structure's own crystallographic "
    "inhibitor and redocking it into the prepared receptor and box. Agreement between "
    "the top-scoring redocked pose and the original crystallographic pose was measured "
    "as the heavy-atom root-mean-square deviation (RMSD), with atom correspondence "
    "guaranteed because the redocked ligand and the reference pose originate from the "
    "same prepared PDBQT file and atom order. A redock within approximately 2 Å was "
    "treated as evidence that the receptor preparation and grid reproduce the true "
    "binding mode. For the cryo-electron microscopy structure, where the resolution of "
    "the map limits how precisely atoms can be placed, a looser tolerance of "
    "approximately 2.5 Å was applied instead."
)

add_h2("2.5. Molecular docking")
add_body(
    "Docking was carried out with AutoDock Vina 1.2.7 (Eberhardt et al., 2021; "
    "Trott & Olson, 2010), run from the official prebuilt Windows executable, using an "
    "exhaustiveness of 32 and keeping the nine best-scoring poses from each run. "
    "Dihydrotanshinone I and panaxynol were each docked into all three receptor "
    "conformations under identical settings, and binding was judged from the best "
    "predicted affinity, in kcal/mol, together with the contacts made by the top-ranked "
    "pose. Predicted affinities are used throughout only as a relative estimate of "
    "binding potential and are not meant to be read as measured inhibition constants."
)

add_h2("2.6. Protein-ligand interaction analysis")
add_body(
    "Interactions made by each top-ranked pose were characterised in two independent "
    "ways, so that one method could check the other. The Protein-Ligand Interaction "
    "Profiler, PLIP (Schake et al., 2025), was used to detect hydrogen bonds, "
    "hydrophobic contacts, pi-stacking, and halogen bonds, and this was cross-checked "
    "with an atom-pairwise scan, written for this study, that reports every receptor "
    "residue with any atom within 4 Å of the ligand. Five residues that define the "
    "catalytic and inhibitor-binding environment of 15-PGDH were flagged for particular "
    "attention: the catalytic residues Ser138, Tyr151, and Lys155, and the induced-fit "
    "lid-hinge residues Phe185 and Tyr217. Because crystallographic numbering can differ "
    "between depositions, correspondence of these five residues across all three "
    "structures was confirmed by pairwise global sequence alignment with Biopython "
    "(Cock et al., 2009) before any contacts were compared, rather than simply assumed "
    "from matching residue numbers. Structure preparation and rendering additionally "
    "made use of Open Babel (O'Boyle et al., 2011) for format conversion and PyMOL "
    "(Schrodinger, LLC, n.d.) for molecular visualisation."
)

add_h2("2.7. Cross-conformation pose analysis")
add_body(
    "To test whether dihydrotanshinone I binds in a consistent orientation across the "
    "three receptor conformations, the protomers were superposed onto a common frame "
    "using their shared backbone C-alpha atoms and least-squares, Kabsch, fitting "
    "(Kabsch, 1976), with 9PFL taken as the reference. The same rigid-body rotation and "
    "translation obtained for each protomer was then applied to that structure's docked "
    "top pose of dihydrotanshinone I, bringing all three poses into one coordinate "
    "frame without altering their internal geometry. Consistency of binding was then "
    "expressed as the pairwise heavy-atom RMSD between the transformed poses, and "
    "separately as the distance between their centroids, so that a difference in "
    "overall location could be distinguished from a difference in orientation at a "
    "shared location."
)

add_h2("2.8. Seed robustness check")
add_body(
    "Because AutoDock Vina's search is stochastic, the top-ranked pose reported for "
    "dihydrotanshinone I in each structure could in principle depend on the pseudo-random "
    "seed used for a single docking run rather than reflecting a stable energy minimum. "
    "To check this, redocking of dihydrotanshinone I in 9PFL, 9PFM, and 8CVN was repeated "
    "with the same receptor, grid box, and exhaustiveness of 32 as before, but with "
    "fifteen different seed values, 1 through 15, in place of the single seed used for the "
    "main docking run. For each seed the top-ranked pose and its predicted affinity were "
    "kept. The fifteen affinities per structure were summarised by their mean, standard "
    "deviation, and range, and the fifteen poses were compared pairwise by heavy-atom "
    "RMSD, with atom correspondence again guaranteed by the shared PDBQT file. A dominant "
    "cluster was defined as the pose with the largest number of neighbouring poses within "
    "2 A, and the size of this cluster, out of fifteen, is reported together with the "
    "RMSD between its representative pose and the top pose already reported for that "
    "structure. Whether the flagged residues Ser138, Tyr151, Lys155, Phe185, and Tyr217 "
    "remained in contact with the dominant cluster's representative pose was checked with "
    "the same 4 A distance scan used for the main docking results."
)

doc.add_page_break()

# ===========================================================================
# 3. RESULTS
# ===========================================================================
add_h1("3. Results")

add_h2("3.1. Receptor ensemble and the flagged binding-site residues")
add_body(
    "All three structures represent inhibitor-bound states of the same fold, and "
    "superposing 9PFM and 8CVN onto 9PFL gave small backbone deviations of 0.395 Å "
    "and 0.725 Å respectively, over 255 shared C-alpha atoms. This indicates that the "
    "ensemble samples closely related conformations of the pocket rather than "
    "substantially different folds, even though one structure was solved by cryo-electron "
    "microscopy and the other two by X-ray crystallography. Sequence alignment confirmed "
    "that the five flagged residues, Ser138, Tyr151, Lys155, Phe185, and Tyr217, occupy "
    "identical positions in the canonical numbering of all three depositions, so contacts "
    "identified in one structure can be compared directly with those in another. Figure 1 "
    "shows the empty pocket of 9PFL with the bound NAD cofactor and the five flagged "
    "residues."
)
add_image(f"{FIG}/fig1_9PFL_pocket_v2_docx.png")
add_caption("Figure 1.", "The 15-PGDH inhibitor pocket in 9PFL, with the bound NAD "
            "cofactor shown as yellow sticks and the flagged residues Ser138, Tyr151, "
            "Lys155, Phe185, and Tyr217 shown as green sticks and labelled.")

add_h2("3.2. Redocking validation")
add_body(
    "The docking protocol reproduced the crystallographic binding mode in all three "
    "structures (Table 3). The redocked inhibitor came to rest 0.379 Å from its "
    "crystal pose in 9PFL, 0.564 Å in 9PFM, and 1.462 Å in the cryo-electron "
    "microscopy structure 8CVN, all within the tolerances set out above. In 9PFL the "
    "redocked pose recovered the expected hydrogen bonds to Ser138 and Tyr151 and the "
    "expected pi-stacking with Phe185 and Tyr217 (Table 6), which shows that the "
    "protocol recovers the correct pattern of interactions and not merely a similar "
    "position for the ligand as a whole."
)
add_image(f"{FIG}/fig2_9PFL_redock_validation_raw.png")
add_caption("Figure 2.", "Redocking validation in 9PFL. The crystallographic "
            "inhibitor pose (yellow) is overlaid on the top-ranked redocked pose "
            "(cyan); heavy-atom RMSD, 0.379 Å.")

add_table(
    ["Structure", "Method", "Redock affinity (kcal/mol)", "RMSD to crystal (Å)", "Pass"],
    [
        ["9PFL", "X-ray", "-13.61", "0.379", "Yes"],
        ["9PFM", "X-ray", "-8.85", "0.564", "Yes"],
        ["8CVN", "Cryo-EM", "-8.82", "1.462", "Yes (<2.5)"],
    ],
)
add_table_caption("Table 3.", "Redocking validation across the three structures.")

add_h2("3.3. Docking of dihydrotanshinone I")
add_body(
    "Dihydrotanshinone I docked favourably into the inhibitor pocket in all three "
    "conformations, with best predicted affinities of -8.94, -9.56, and -10.5 kcal/mol "
    "in 9PFL, 9PFM, and 8CVN respectively (Table 4). In both X-ray structures its top "
    "pose hydrogen-bonded the catalytic residue Ser138 (2.89 Å in 9PFL, 2.83 Å in "
    "9PFM) and additionally contacted Tyr151 and the lid-hinge residue Phe185, occupying "
    "much the same hydrophobic and hydrogen-bonding sub-pocket as the crystallographic "
    "inhibitor. In the cryo-electron microscopy structure the top pose instead anchored "
    "on the two lid-hinge residues, Phe185 and Tyr217, both of which remain part of the "
    "flagged pocket-lining set even though Ser138 and Tyr151 were not reached in this "
    "conformation (Table 5; Figures 3 to 5). Across all three structures the compound "
    "contacted at least two of the five flagged residues, and Lys155 was not contacted "
    "in any pose, which is consistent with Lys155 coordinating the nicotinamide cofactor "
    "rather than lining the space occupied by the inhibitor."
)

add_image(f"{FIG}/fig3_9PFL_DHTI_pose_v2_docx.png")
add_caption("Figure 3.", "Top-ranked pose of dihydrotanshinone I in 9PFL. Dashed "
            "lines mark the contacts to Ser138, Tyr151, and Phe185, with the "
            "distances taken from Table 5.")

add_image(f"{FIG}/fig4_9PFM_DHTI_pose_v2_docx.png")
add_caption("Figure 4.", "Top-ranked pose of dihydrotanshinone I in 9PFM. Dashed "
            "lines mark the contacts to Ser138, Tyr151, and Phe185, with the "
            "distances taken from Table 5.")

add_image(f"{FIG}/fig5_8CVN_DHTI_pose_v2_docx.png")
add_caption("Figure 5.", "Top-ranked pose of dihydrotanshinone I in 8CVN. Dashed "
            "lines mark the contacts to Phe185 and Tyr217, with the distances "
            "taken from Table 5. Ser138 and Tyr151 are not contacted in this "
            "conformation.")

add_table(
    ["Structure", "Dihydrotanshinone I", "Panaxynol", "Reference inhibitor (redock)"],
    [
        ["9PFL", "-8.94", "-7.19", "-13.61"],
        ["9PFM", "-9.56", "-7.32", "-8.85"],
        ["8CVN", "-10.5", "-6.54", "-8.82"],
    ],
)
add_table_caption("Table 4.", "Best predicted docking affinities, in kcal/mol.")

add_table(
    ["Structure", "Ser138", "Tyr151", "Lys155", "Phe185", "Tyr217"],
    [
        ["9PFL", "2.89", "3.45", "–", "3.01", "–"],
        ["9PFM", "2.83", "3.60", "–", "3.12", "–"],
        ["8CVN", "–", "–", "–", "3.16", "3.52"],
    ],
)
add_table_caption("Table 5.", "Flagged-residue contacts of the dihydrotanshinone I "
                  "top pose, distance in Å; a dash means the residue was not "
                  "contacted within 4 Å.")

add_h2("3.4. Comparison with the comparator compound")
add_body(
    "Panaxynol also docked into the same pocket in all three structures, but with "
    "consistently weaker predicted affinities than dihydrotanshinone I, at -7.19, "
    "-7.32, and -6.54 kcal/mol in 9PFL, 9PFM, and 8CVN respectively (Table 4). In the "
    "two X-ray structures it made a broader set of contacts than dihydrotanshinone I, "
    "reaching Tyr217 in addition to Ser138, Tyr151, and Phe185, which fits with its "
    "long lipophilic chain running further down the hydrophobic channel than the more "
    "compact tricyclic scaffold of dihydrotanshinone I. Panaxynol has also been "
    "reported to act as a noncompetitive inhibitor of 15-PGDH, which would imply a "
    "binding site distinct from the orthosteric substrate pocket modelled here, so its "
    "weaker score in this pocket is not read as evidence against its reported activity. "
    "It is treated in this study as a mechanistically distinct comparator rather than as "
    "a positive control for the orthosteric site."
)

add_h2("3.5. Interaction pattern of the reference inhibitor")
add_body(
    "The redocked crystallographic inhibitor in 9PFL gave a reference interaction "
    "pattern against which the docked compounds could be compared (Table 6). It formed "
    "hydrogen bonds with Ser138 and Tyr151, pi-stacking contacts with Phe185 and Tyr217, "
    "and a halogen bond from one of its fluorine substituents to the backbone of "
    "Ile190, together recovering four of the five flagged residues. The poses of "
    "dihydrotanshinone I reproduce a subset of these same anchoring contacts in every "
    "structure, which is the basis for describing it as engaging the same "
    "inhibitor-binding region as the native ligand rather than a separate site."
)

add_table(
    ["Residue", "Interaction type", "Note"],
    [
        ["Ser138", "Hydrogen bond", "Catalytic residue"],
        ["Tyr151", "Hydrogen bond", "Catalytic residue"],
        ["Phe185", "Pi-stacking", "Lid hinge"],
        ["Tyr217", "Pi-stacking", "Lid hinge"],
        ["Ile190", "Halogen bond", "Backbone, from a ligand fluorine"],
    ],
)
add_table_caption("Table 6.", "Key interactions of the redocked reference inhibitor "
                  "in 9PFL.")

add_h2("3.6. Cross-conformation consistency")
add_body(
    "Although dihydrotanshinone I bound favourably in every structure, its top-ranked "
    "pose was only partly conserved across the ensemble once the three receptors were "
    "superposed on a common frame (Table 7). The two X-ray structures agreed closely on "
    "where the ligand sits, with a centroid-to-centroid distance of 1.48 Å between "
    "9PFL and 9PFM, though the compact tricyclic scaffold was rotated enough between the "
    "two to give a larger heavy-atom RMSD of 5.95 Å. The cryo-electron microscopy pose "
    "sat at a distinguishably different position, 6 to 7 Å away by centroid and 7 to "
    "9 Å by heavy-atom RMSD from the two X-ray poses. Within each individual structure "
    "the docking itself was well converged, with the second- and third-ranked poses "
    "lying within about 1 to 1.7 Å of the top pose, so the divergence described here "
    "is a difference between conformations of the receptor rather than an artefact of "
    "poor convergence within any one docking run. Taken together, these results show "
    "that dihydrotanshinone I consistently occupies the 15-PGDH inhibitor pocket, but "
    "that a single rigid binding orientation across the induced-fit ensemble is not yet "
    "established by docking alone."
)

add_image(f"{FIG}/fig6_cross_conformation_overlay_v2_docx.png")
add_caption("Figure 6.", "The three top-ranked dihydrotanshinone I poses after "
            "superposing 9PFM and 8CVN onto 9PFL. Orange, 9PFL; green, 9PFM; "
            "purple, 8CVN. The two X-ray poses occupy nearly the same location; "
            "the cryo-EM pose is shifted.")

add_table(
    ["Pair", "Heavy-atom RMSD (Å)", "Centroid distance (Å)"],
    [
        ["9PFL vs 9PFM", "5.95", "1.48"],
        ["9PFL vs 8CVN", "9.11", "7.17"],
        ["9PFM vs 8CVN", "7.37", "6.32"],
    ],
)
add_table_caption("Table 7.", "Pairwise comparison of the dihydrotanshinone I "
                  "top poses after backbone superposition.")

add_h2("3.7. Seed robustness")
add_body(
    "The top-ranked pose of dihydrotanshinone I was reproducible across independent "
    "docking seeds in every structure, including the cryo-electron microscopy "
    "conformation (Table 8). Across fifteen seeds, the best predicted affinity varied "
    "by less than 0.06 kcal/mol of standard deviation in each structure, and all "
    "fifteen top-ranked poses fell into a single dominant cluster within 2 A of one "
    "another, with a maximum pairwise heavy-atom RMSD of 0.102 A in 9PFL, 0.123 A in "
    "9PFM, and 0.176 A in 8CVN. The representative pose of this dominant cluster lay "
    "within 0.1 A of the top pose already reported for that structure from the main "
    "docking run, seed 42, in every case. The residues contacted by the dominant "
    "cluster's representative pose also matched what was reported earlier for each "
    "structure (Table 9): Ser138, Tyr151, and Phe185 in the two X-ray structures, and "
    "Phe185 and Tyr217 in the cryo-electron microscopy structure, with Lys155 not "
    "contacted anywhere. The top-ranked pose of dihydrotanshinone I therefore reflects "
    "a stable energy minimum in each receptor conformation rather than an artefact of "
    "the particular seed used for the docking run reported above."
)

add_table(
    ["Structure", "Affinity, mean (SD)", "Affinity range", "Seeds in dominant cluster",
     "Max pairwise RMSD (Å)", "RMSD to reported pose (Å)"],
    [
        ["9PFL", "-8.931 (0.015)", "-8.957 to -8.882", "15 of 15", "0.102", "0.026"],
        ["9PFM", "-9.555 (0.013)", "-9.578 to -9.535", "15 of 15", "0.123", "0.044"],
        ["8CVN", "-10.515 (0.015)", "-10.540 to -10.490", "15 of 15", "0.176", "0.092"],
    ],
)
add_table_caption("Table 8.", "Distribution of dihydrotanshinone I top-pose "
                  "affinities, in kcal/mol, and pose clustering across fifteen "
                  "docking seeds per structure.")

add_table(
    ["Structure", "Ser138", "Tyr151", "Lys155", "Phe185", "Tyr217"],
    [
        ["9PFL", "kept", "kept", "–", "kept", "–"],
        ["9PFM", "kept", "kept", "–", "kept", "–"],
        ["8CVN", "–", "–", "–", "kept", "kept"],
    ],
)
add_table_caption("Table 9.", "Flagged-residue contacts of the dominant cluster's "
                  "representative pose from the seed-robustness check; a dash "
                  "means the residue was not contacted within 4 Å, matching the "
                  "pattern already reported in Table 5.")

# ===========================================================================
# Supplementary figures
# ===========================================================================
add_h2("Supplementary figures")
add_body(
    "The two panels below give the full PLIP interaction diagrams for the "
    "dihydrotanshinone I top pose in 9PFM and 8CVN, complementing the distance-based "
    "contact analysis summarised in Table 5. PLIP does not provide a two-dimensional "
    "schematic mode of the kind produced by LigPlot+; installing LigPlot+ for this "
    "purpose was attempted but not completed, because the EBI distribution requires an "
    "academic-license application by email that is approved manually and was not "
    "practical to obtain within the scope of this study. The panels below are "
    "therefore PLIP's own three-dimensional interaction rendering, generated through "
    "its PyMOL integration, with residue labels added for interpretability."
)

add_image(f"{FIG}/fig7_PLIP_9PFM_DHTI_interactions_v2_docx.png")
add_caption("Figure S1.", "PLIP interaction diagram for the dihydrotanshinone I "
            "top pose in 9PFM. Orange, ligand; blue, interacting protein "
            "residues; dashed lines, hydrogen bonds or pi-stacking.")

add_image(f"{FIG}/fig8_PLIP_8CVN_DHTI_interactions_v2_docx.png")
add_caption("Figure S2.", "PLIP interaction diagram for the dihydrotanshinone I "
            "top pose in 8CVN. Orange, ligand; blue, interacting protein "
            "residues; dashed lines, hydrogen bonds or pi-stacking.")

doc.add_page_break()

# ===========================================================================
# REFERENCES
# ===========================================================================
add_h1("References")

references = [
    "Burley, S. K., Bhikadiya, C., Bi, C., Bittrich, S., Chao, H., Chen, L., Craig, "
    "P. A., Crichlow, G. V., Dalenberg, K., Duarte, J. M., Dutta, S., Fayazi, M., "
    "Feng, Z., Flatt, J. W., Ganesan, S., Ghosh, S., Goodsell, D. S., Green, R. K., "
    "Guranovic, V., . . . Zardecki, C. (2023). RCSB Protein Data Bank (RCSB.org): "
    "Delivery of experimentally-determined PDB structures alongside one million "
    "computed structure models of proteins from artificial intelligence/machine "
    "learning. Nucleic Acids Research, 51(D1), D488–D508. "
    "https://doi.org/10.1093/nar/gkac1077",

    "Cock, P. J. A., Antao, T., Chang, J. T., Chapman, B. A., Cox, C. J., Dalke, A., "
    "Friedberg, I., Hamelryck, T., Kauff, F., Wilczynski, B., & de Hoon, M. J. L. "
    "(2009). Biopython: Freely available Python tools for computational molecular "
    "biology and bioinformatics. Bioinformatics, 25(11), 1422–1423. "
    "https://doi.org/10.1093/bioinformatics/btp163",

    "Dodda, L. S., Campos, S., Ciccone, D., Carreiro, S., Leit, S., Brennan, D., "
    "Zephyr, J., Jacques-O'Hagan, S., Kumar, S., Kuo, F. S., Shaik, M. M., Price, "
    "D. J., Loh, C., Edmondson, S. D., Tummino, P., & Kaila, N. (2025). Knowledge "
    "and structure-based drug design of 15-PGDH inhibitors. Journal of Medicinal "
    "Chemistry, 68, 18436–18462. https://doi.org/10.1021/acs.jmedchem.5c01231",

    "Eberhardt, J., Santos-Martins, D., Tillack, A. F., & Forli, S. (2021). AutoDock "
    "Vina 1.2.0: New docking methods, expanded force field, and Python bindings. "
    "Journal of Chemical Information and Modeling, 61(8), 3891–3898. "
    "https://doi.org/10.1021/acs.jcim.1c00203",

    "Forli Lab. (n.d.). Meeko: Preparation of small molecules for AutoDock "
    "[Computer software]. GitHub. Retrieved July 2026, from "
    "https://github.com/forlilab/Meeko",

    "Gasteiger, J., & Marsili, M. (1980). Iterative partial equalization of orbital "
    "electronegativity: A rapid access to atomic charges. Tetrahedron, 36(22), "
    "3219–3228. https://doi.org/10.1016/0040-4020(80)80168-2",

    "Halgren, T. A. (1996). Merck molecular force field. I. Basis, form, scope, "
    "parameterization, and performance of MMFF94. Journal of Computational "
    "Chemistry, 17(5–6), 490–519.",

    "Huang, W., Li, H., Kiselar, J., Fink, S. P., Regmi, S., Day, A., Yuan, Y., "
    "Chance, M., Ready, J. M., Markowitz, S. D., & Taylor, D. J. (2023). Small "
    "molecule inhibitors of 15-PGDH exploit a physiologic induced-fit closing "
    "system. Nature Communications, 14, Article 784. "
    "https://doi.org/10.1038/s41467-023-36463-7",

    "Kabsch, W. (1976). A solution for the best rotation to relate two sets of "
    "vectors. Acta Crystallographica Section A, 32(5), 922–923. "
    "https://doi.org/10.1107/S0567739476001873",

    "Kim, S., Chen, J., Cheng, T., Gindulyte, A., He, J., He, S., Li, Q., Shoemaker, "
    "B. A., Thiessen, P. A., Yu, B., Zaslavsky, L., Zhang, J., & Bolton, E. E. "
    "(2023). PubChem 2023 update. Nucleic Acids Research, 51(D1), D1373–D1380. "
    "https://doi.org/10.1093/nar/gkac956",

    "Landrum, G. (n.d.). RDKit: Open-source cheminformatics [Computer software]. "
    "Retrieved July 2026, from https://www.rdkit.org",

    "O'Boyle, N. M., Banck, M., James, C. A., Morley, C., Vandermeersch, T., & "
    "Hutchison, G. R. (2011). Open Babel: An open chemical toolbox. Journal of "
    "Cheminformatics, 3, Article 33. https://doi.org/10.1186/1758-2946-3-33",

    "Schake, P., Bolz, S. N., Linnemann, K., & Schroeder, M. (2025). PLIP 2025: "
    "Introducing protein-protein interactions to the protein-ligand interaction "
    "profiler. Nucleic Acids Research, 53(W1), W463–W465. "
    "https://doi.org/10.1093/nar/gkaf361",

    "Schrodinger, LLC. (n.d.). The PyMOL molecular graphics system (Version 3.2) "
    "[Computer software].",

    "Trott, O., & Olson, A. J. (2010). AutoDock Vina: Improving the speed and "
    "accuracy of docking with a new scoring function, efficient optimization, and "
    "multithreading. Journal of Computational Chemistry, 31(2), 455–461. "
    "https://doi.org/10.1002/jcc.21334",

    "Wojdyr, M. (2022). GEMMI: A library for structural biology. Journal of Open "
    "Source Software, 7(73), Article 4200. https://doi.org/10.21105/joss.04200",
]

for ref in references:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.5)
    p.paragraph_format.first_line_indent = Inches(-0.5)
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run(ref)
    r.font.size = Pt(11)

doc.save(DST)
print("wrote", DST)
