import docx
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
import copy

SRC = "E:/Desktop/15PGDH_DHTI_Methods_Results.docx"
DST = "E:/Desktop/15PGDH_DHTI_Methods_Results_Complete.docx"

FIG_DIR = "figures"
IMG_WIDTH = Inches(6.0)


def add_image_paragraph(anchor_para, image_path, width=IMG_WIDTH):
    """Insert a new centered paragraph containing an image, immediately before anchor_para."""
    img_para = anchor_para.insert_paragraph_before()
    img_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = img_para.add_run()
    run.add_picture(image_path, width=width)
    return img_para


def add_caption_paragraph(anchor_para, caption_text, bold_prefix):
    """Insert a new centered caption paragraph before anchor_para.
    bold_prefix (e.g. 'Figure 3.') is bolded; the remainder is normal weight, both italic."""
    cap_para = anchor_para.insert_paragraph_before()
    cap_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = cap_para.add_run(bold_prefix + " ")
    r1.bold = True
    r1.italic = True
    r1.font.size = Pt(10)
    r1.font.name = "Times New Roman"
    rest = caption_text[len(bold_prefix):].strip()
    r2 = cap_para.add_run(rest)
    r2.italic = True
    r2.font.size = Pt(10)
    r2.font.name = "Times New Roman"
    return cap_para


def add_subheading_paragraph(anchor_para, text):
    """Insert a bold sub-heading paragraph (matching this doc's '2.1' style) before anchor_para."""
    h_para = anchor_para.insert_paragraph_before()
    r = h_para.add_run(text)
    r.bold = True
    r.font.size = Pt(12.5)
    r.font.name = "Times New Roman"
    return h_para


def add_body_paragraph(anchor_para, text):
    b_para = anchor_para.insert_paragraph_before()
    b_para.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = b_para.add_run(text)
    r.font.size = Pt(12)
    r.font.name = "Times New Roman"
    return b_para


def remove_paragraph(para):
    el = para._element
    el.getparent().remove(el)


def find_para(doc, needle):
    for p in doc.paragraphs:
        if needle in p.text:
            return p
    raise ValueError(f"paragraph containing {needle!r} not found")


doc = docx.Document(SRC)

# ---------------------------------------------------------------------
# Figure 1
# ---------------------------------------------------------------------
p = find_para(doc, "[Figure 1.")
cap_text = "Figure 1. The 15-PGDH inhibitor pocket with the bound cofactor and the flagged residues Ser138, Tyr151, Lys155, Phe185, and Tyr217 labelled."
add_image_paragraph(p, f"{FIG_DIR}/fig1_9PFL_pocket_raw.png")
add_caption_paragraph(p, cap_text, "Figure 1.")
remove_paragraph(p)

# ---------------------------------------------------------------------
# Figure 2
# ---------------------------------------------------------------------
p = find_para(doc, "[Figure 2.")
cap_text = "Figure 2. Redocking validation in 9PFL: the crystallographic inhibitor pose overlaid on the top redocked pose (heavy-atom RMSD 0.379 Angstrom)."
add_image_paragraph(p, f"{FIG_DIR}/fig2_9PFL_redock_validation_raw.png")
add_caption_paragraph(p, cap_text, "Figure 2.")
remove_paragraph(p)

# ---------------------------------------------------------------------
# Figures 3-5 (single placeholder -> three image+caption blocks)
# ---------------------------------------------------------------------
p = find_para(doc, "[Figures 3 to 5.")
fig345 = [
    ("figures/fig3_9PFL_DHTI_pose_raw.png", "Figure 3.",
     "Figure 3. Top-ranked pose of dihydrotanshinone I in 9PFL (X-ray), with contacts to the flagged residues shown."),
    ("figures/fig4_9PFM_DHTI_pose_raw.png", "Figure 4.",
     "Figure 4. Top-ranked pose of dihydrotanshinone I in 9PFM (X-ray), with contacts to the flagged residues shown."),
    ("figures/fig5_8CVN_DHTI_pose_raw.png", "Figure 5.",
     "Figure 5. Top-ranked pose of dihydrotanshinone I in 8CVN (cryo-EM), with contacts to the flagged residues shown."),
]
for path, prefix, cap in fig345:
    add_image_paragraph(p, path)
    add_caption_paragraph(p, cap, prefix)
remove_paragraph(p)

# ---------------------------------------------------------------------
# Figure 6
# ---------------------------------------------------------------------
p = find_para(doc, "[Figure 6.")
cap_text = "Figure 6. The three top-ranked dihydrotanshinone I poses superposed on the aligned pocket, illustrating the conserved location but divergent orientation."
add_image_paragraph(p, f"{FIG_DIR}/fig6_cross_conformation_overlay_raw.png")
add_caption_paragraph(p, cap_text, "Figure 6.")
remove_paragraph(p)

# ---------------------------------------------------------------------
# Supplementary Figures S1-S2 (PLIP interaction diagrams), inserted
# before the "Software references" heading at the end of the document
# ---------------------------------------------------------------------
refs_heading = find_para(doc, "Software references")

add_subheading_paragraph(refs_heading, "Supplementary figures")

add_body_paragraph(
    refs_heading,
    "The following supplementary figures show the full protein-ligand interaction diagrams "
    "generated with the Protein-Ligand Interaction Profiler (PLIP) for the dihydrotanshinone I "
    "top pose in the two structures not shown in Figures 1-6, complementing the distance-based "
    "contact analysis in Table 5. PLIP does not provide a two-dimensional schematic mode "
    "(as in LigPlot+, which was not installed); these are PLIP's standard three-dimensional "
    "interaction renderings, generated via its PyMOL integration."
)

add_image_paragraph(refs_heading, "figures/fig7_PLIP_9PFM_DHTI_interactions_raw.png")
add_caption_paragraph(
    refs_heading,
    "Figure S1. PLIP protein-ligand interaction diagram for the dihydrotanshinone I top pose in 9PFM. "
    "Orange = ligand; blue = interacting protein residues; dashed lines = hydrogen bonds / pi-stacking.",
    "Figure S1.",
)

add_image_paragraph(refs_heading, "figures/fig8_PLIP_8CVN_DHTI_interactions_raw.png")
add_caption_paragraph(
    refs_heading,
    "Figure S2. PLIP protein-ligand interaction diagram for the dihydrotanshinone I top pose in 8CVN. "
    "Orange = ligand; blue = interacting protein residues; dashed lines = hydrogen bonds / pi-stacking.",
    "Figure S2.",
)

doc.save(DST)
print("wrote", DST)
