import docx
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

DST = r"E:\Desktop\Why_These_Vina_Parameters.docx"

doc = docx.Document()
style = doc.styles["Normal"]
style.font.name = "Times New Roman"
style.font.size = Pt(12)


def add_title(text):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(18)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return p


def add_question(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(10)
    r = p.add_run("Q: ")
    r.bold = True
    r2 = p.add_run(text)
    r2.bold = True
    r2.italic = True
    return p


def add_h2(text):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(13)
    p.paragraph_format.space_before = Pt(12)
    return p


def add_body(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run(text)
    r.font.size = Pt(12)
    return p


add_title("Why These AutoDock Vina Parameters Were Used")

add_question("Why did you use those parameters in AutoDock Vina?")

add_h2("Box center and size: a 24 A cube centred on the co-crystallized inhibitor's centroid")
add_body(
    "Centring the search box on the experimentally observed ligand position, rather "
    "than docking blindly across the whole protein, means the search is validated "
    "against a real, known binding site instead of a computationally predicted "
    "pocket. A 24 Angstrom cube is generous but fairly standard for this kind of "
    "focused redocking: large enough to comfortably contain the whole pocket plus "
    "room for the ligand to explore alternate orientations and induced-fit "
    "movement, but not so large that it starts including unrelated parts of the "
    "protein surface and wastes search effort on irrelevant space. This size was "
    "not tuned by testing multiple box sizes; it is a conventional choice for "
    "\"dock into a known site\" studies. Its adequacy is exactly what the "
    "redocking validation step was designed to check, and it passed: 0.38 to 1.46 "
    "Angstrom RMSD to the crystal pose across all three structures."
)

add_h2("Exhaustiveness = 32")
add_body(
    "Vina's default exhaustiveness is 8. This setting controls how many "
    "independent Monte Carlo search trajectories Vina runs internally before "
    "reporting its best results; higher values reduce the chance of missing the "
    "true energy minimum, at a roughly linear cost in runtime. A value of 32, "
    "four times the default, is a commonly used \"thorough\" setting, and it "
    "remained cheap to run for these small ligands, about five seconds per run. "
    "The seed-robustness check performed afterward, docking the same ligand into "
    "the same box under fifteen different random seeds per structure, confirmed "
    "that 32 was enough: the top pose converged to within 0.1 to 0.2 Angstrom "
    "regardless of seed, so the search was not under-sampling."
)

add_h2("num_modes = 9")
add_body(
    "This is Vina's own default and was left unchanged. Keeping nine poses per "
    "run, rather than only the single best, was useful in its own right: "
    "comparing modes 2 through 9 against mode 1 is what allowed each docking run "
    "to be checked for internal convergence, and poses 2 and 3 typically sat "
    "within about 1 to 2 Angstrom of the top pose."
)

add_h2("Seed = 42 for the main reported results")
add_body(
    "This value has no scientific significance. It is a fixed, arbitrary integer "
    "(a common programming convention, originating from The Hitchhiker's Guide to "
    "the Galaxy) chosen so that the docking runs would be exactly reproducible "
    "rather than different every time they were executed. Any fixed integer would "
    "have served equally well; what mattered was selecting one value and using it "
    "consistently, and then separately checking that it was not a lucky or "
    "unlucky outlier. That check is exactly what the fifteen-seed robustness "
    "analysis (seeds 1 through 15, again chosen only for simplicity) was for."
)

add_h2("Summary")
add_body(
    "The box definition and exhaustiveness are conventional default choices "
    "appropriate for a focused pilot study, rather than values swept and "
    "optimised against alternatives. Their adequacy for this particular system "
    "is supported empirically, by the redocking validation and by the "
    "seed-robustness results, rather than simply assumed."
)

doc.save(DST)
print("wrote", DST)
