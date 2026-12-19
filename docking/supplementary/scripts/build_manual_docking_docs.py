import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

ROOT = r"E:\Desktop\mannual docking"


def new_doc():
    doc = docx.Document()
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)
    return doc


def add_title(doc, text):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(20)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return p


def add_h1(doc, text):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(15)
    r.font.color.rgb = RGBColor(0x1F, 0x4E, 0x79)
    p.paragraph_format.space_before = Pt(14)
    return p


def add_h2(doc, text):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(12.5)
    p.paragraph_format.space_before = Pt(8)
    return p


def add_body(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(text)
    r.font.size = Pt(11)
    return p


def add_bullet(doc, text, bold_lead=None):
    p = doc.add_paragraph(style="List Bullet")
    if bold_lead:
        r = p.add_run(bold_lead)
        r.bold = True
        p.add_run(text)
    else:
        p.add_run(text)
    return p


def add_numbered(doc, text, bold_lead=None):
    p = doc.add_paragraph(style="List Number")
    if bold_lead:
        r = p.add_run(bold_lead)
        r.bold = True
        p.add_run(text)
    else:
        p.add_run(text)
    return p


def add_table(doc, headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Light Grid Accent 1"
    hdr = t.rows[0].cells
    for i, h in enumerate(headers):
        p = hdr[i].paragraphs[0]
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(10)
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            p = cells[i].paragraphs[0]
            r = p.add_run(str(val))
            r.font.size = Pt(10)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    return t


def add_code(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.3)
    shading = p.paragraph_format
    r = p.add_run(text)
    r.font.name = "Consolas"
    r.font.size = Pt(9.5)
    return p


# ===========================================================================
# DOCUMENT 1: Docking_Parameters.docx
# ===========================================================================
doc = new_doc()
add_title(doc, "AutoDock Vina Docking Parameters")
add_body(doc, "Reference sheet for the parameters used in every docking run in this "
              "project. Use these exact values if you want to reproduce a run by hand "
              "instead of using the provided .bat scripts.")

add_h1(doc, "1. Search box (grid box)")
add_body(doc, "The search box tells Vina where to look. It is a cube centred on the "
              "centre of mass of that structure's own co-crystallized inhibitor, 24 "
              "Angstrom on each side, so it is large enough to cover the whole pocket "
              "and its immediate surroundings.")
add_table(
    doc,
    ["Structure", "center_x", "center_y", "center_z", "size_x", "size_y", "size_z"],
    [
        ["9PFL", "12.511", "-13.414", "-3.014", "24", "24", "24"],
        ["9PFM", "28.844", "-15.588", "7.224", "24", "24", "24"],
        ["8CVN", "122.078", "143.662", "124.176", "24", "24", "24"],
    ],
)
add_body(doc, "These same numbers are already saved as box_9PFL.txt, box_9PFM.txt, "
              "and box_8CVN.txt in this folder, in the format Vina's --config option "
              "expects.")

add_h1(doc, "2. Vina run settings")
add_table(
    doc,
    ["Setting", "Value used", "What it means"],
    [
        ["Scoring function", "vina (default)", "The standard Vina scoring function."],
        ["Exhaustiveness", "32", "How thoroughly Vina searches; higher is slower "
         "but more reliable. 32 is a thorough setting."],
        ["Number of poses (num_modes)", "9", "Vina keeps and reports the 9 best "
         "poses it finds, ranked best to worst."],
        ["Random seed", "42", "Fixes the starting point of the search so the run "
         "is reproducible. Using the same seed with the same inputs should give "
         "you the same top pose and affinity reported in the manuscript."],
    ],
)

add_h1(doc, "3. Files used for each run")
add_body(doc, "Every run needs three things: a receptor, a ligand, and a box. All of "
              "them are already prepared and sit in folder 3_Ready_To_Dock_PDBQT, "
              "organised by structure.")
add_table(
    doc,
    ["Structure", "Receptor file", "Ligand files available"],
    [
        ["9PFL", "receptor.pdbqt (protein + NAD)",
         "dihydrotanshinone_I.pdbqt, panaxynol.pdbqt, co-crystallized_inhibitor.pdbqt"],
        ["9PFM", "receptor.pdbqt (protein + NAD)",
         "dihydrotanshinone_I.pdbqt, panaxynol.pdbqt, co-crystallized_inhibitor.pdbqt"],
        ["8CVN", "receptor.pdbqt (protein + NADH)",
         "dihydrotanshinone_I.pdbqt, panaxynol.pdbqt, co-crystallized_inhibitor.pdbqt"],
    ],
)

add_h1(doc, "4. The exact command Vina runs")
add_body(doc, "This is what each .bat script runs behind the scenes (shown here for "
              "9PFL with dihydrotanshinone I; the other eight scripts are identical "
              "except for the file names and box file):")
add_code(
    doc,
    'vina.exe --receptor receptor.pdbqt --ligand dihydrotanshinone_I.pdbqt '
    '--config box_9PFL.txt --exhaustiveness 32 --num_modes 9 --seed 42 '
    '--out RESULT.pdbqt'
)
add_body(doc, "You never need to type this yourself, the .bat scripts already do it. "
              "It is written out here only so you can see exactly what is happening, "
              "or copy and adapt it if you want to try a different seed or a "
              "different ligand of your own.")

doc.save(rf"{ROOT}\5_Scripts_and_Parameters\Docking_Parameters.docx")
print("wrote Docking_Parameters.docx")


# ===========================================================================
# DOCUMENT 2: Manual_Docking_Guide.docx
# ===========================================================================
doc = new_doc()
add_title(doc, "Manual Docking Validation Guide")
add_body(doc, "This folder lets you re-run the AutoDock Vina docking calculations "
              "from the manuscript yourself, on your own computer, without needing "
              "any of the automated scripts used to build the original results. "
              "Everything you need is already here: the prepared structures, the "
              "Vina program itself, and ready-to-click scripts. This guide walks "
              "you through what to do, in order.")

add_h1(doc, "What you are validating")
add_body(doc, "The manuscript reports, for three structures of the enzyme 15-PGDH "
              "(9PFL, 9PFM, and 8CVN), the predicted docking affinity and pose of "
              "two natural compounds, dihydrotanshinone I and panaxynol, plus a "
              "redocking check against each structure's own co-crystallized "
              "inhibitor. This folder contains everything needed to redo any of "
              "those nine docking runs by hand and check that you get the same "
              "answer.")

add_h1(doc, "Folder tour")
add_bullet(doc, " Protein, cofactor, and co-crystallized inhibitor for each of the "
                "three structures, as plain PDB files, waters and buffer molecules "
                "already removed. Open these in any molecule viewer if you want to "
                "look at them.", bold_lead="1_Clean_PDB_Structures ")
add_bullet(doc, " Plain PDB files of the two candidate compounds, dihydrotanshinone "
                "I and panaxynol, with hydrogens added and 3D geometry ready.",
           bold_lead="2_Ligands_To_Dock ")
add_bullet(doc, " The same structures and ligands, already converted to the PDBQT "
                "format Vina requires. These are the files the docking runs "
                "actually use.", bold_lead="3_Ready_To_Dock_PDBQT ")
add_bullet(doc, " The AutoDock Vina program itself (vina.exe). Nothing to install.",
           bold_lead="4_Vina_Program ")
add_bullet(doc, " The search box definitions (box_9PFL.txt etc.), nine ready-to-run "
                ".bat scripts, and a Docking_Parameters.docx reference sheet.",
           bold_lead="5_Scripts_and_Parameters ")
add_bullet(doc, " The same figures embedded in the manuscript, so you can compare "
                "what you see on your own screen with what was reported.",
           bold_lead="6_Figures_From_Manuscript ")
add_bullet(doc, " Empty for now. This is where your own docking results will be "
                "saved when you run the scripts.", bold_lead="7_Your_Results ")

add_h1(doc, "What you need")
add_body(doc, "Nothing needs to be installed. AutoDock Vina is already included as "
              "vina.exe in folder 4. You just need Windows itself, which already "
              "provides the command window the scripts run in.")
add_body(doc, "Optional: if you already have a molecule viewer such as PyMOL, UCSF "
              "ChimeraX, Discovery Studio Visualizer, or Avogadro, you can open the "
              "PDB and PDBQT files in it to look at the structures in 3D. This is "
              "not required. The core validation below, comparing the predicted "
              "affinity number, needs nothing beyond what is already in this "
              "folder.")

add_h1(doc, "Step by step: running a docking check")
add_numbered(doc, "Open folder 5_Scripts_and_Parameters in File Explorer.")
add_numbered(doc, "Double-click one of the nine Run_....bat files. For example, "
                  "Run_9PFL_Dihydrotanshinone_I.bat redocks dihydrotanshinone I "
                  "into the 9PFL structure.")
add_numbered(doc, "A black command window opens and runs for a few seconds. You do "
                  "not need to type anything.")
add_numbered(doc, "When it finishes, the window prints a table headed \"mode | "
                  "affinity\". The first row, mode 1, is the top-ranked pose and its "
                  "predicted binding affinity in kcal/mol. This is the number to "
                  "compare against the expected results table below.")
add_numbered(doc, "Press any key to close the window, as it tells you to.")
add_numbered(doc, "Your results are saved in 7_Your_Results: a .pdbqt file with all "
                  "9 poses, and a .log file with the same text the window showed "
                  "you.")
add_numbered(doc, "Repeat for any of the other eight scripts. Each one is named "
                  "after the structure and the compound it docks, so "
                  "Run_8CVN_Panaxynol.bat docks panaxynol into 8CVN, and so on. "
                  "The three scripts named RedockValidation redock each "
                  "structure's own co-crystallized inhibitor, which is the "
                  "redocking check reported in Table 3 of the manuscript.")

add_h1(doc, "Expected results, to check your run against")
add_body(doc, "All nine scripts use the same random seed as the manuscript, seed 42, "
              "so your top-pose affinity should match the values below closely. A "
              "difference in the second decimal place is normal and does not mean "
              "anything went wrong; a difference of more than about 0.2 kcal/mol "
              "would be worth double-checking.")

add_h2(doc, "Dihydrotanshinone I and panaxynol (candidate compounds)")
add_table(
    doc,
    ["Structure", "Dihydrotanshinone I", "Panaxynol"],
    [
        ["9PFL", "-8.94 kcal/mol", "-7.19 kcal/mol"],
        ["9PFM", "-9.56 kcal/mol", "-7.32 kcal/mol"],
        ["8CVN", "-10.5 kcal/mol", "-6.54 kcal/mol"],
    ],
)

add_h2(doc, "Redocking validation (co-crystallized inhibitor)")
add_table(
    doc,
    ["Structure", "Top-pose affinity", "RMSD to crystal pose"],
    [
        ["9PFL", "-13.61 kcal/mol", "0.379 A (checked visually, or see note below)"],
        ["9PFM", "-8.85 kcal/mol", "0.564 A"],
        ["8CVN", "-8.82 kcal/mol", "1.462 A"],
    ],
)
add_body(doc, "Note on the RMSD column: the affinity number is printed directly by "
              "Vina and needs no extra tool to check. The RMSD, how close the "
              "redocked pose sits to the original crystal position, was measured "
              "with a short Python script during the original analysis and is not "
              "reproduced by the .bat scripts here. If you want to check it "
              "yourself, the simplest way is a visual check: open your redocked "
              ".pdbqt file from 7_Your_Results together with the matching "
              "co-crystallized_inhibitor PDB from folder 1 in the same molecule "
              "viewer, and confirm the two poses overlap closely, the way they do "
              "in Figure 2.")

add_h1(doc, "Comparing with the figures")
add_body(doc, "Folder 6_Figures_From_Manuscript contains the same images used in "
              "the manuscript. Figure 1 shows the empty pocket with the key "
              "residues labelled. Figure 2 shows what a good redocking validation "
              "should look like, the crystal pose and the redocked pose sitting "
              "almost exactly on top of each other. Figures 3 to 5 show the "
              "top-ranked dihydrotanshinone I pose in each structure, with the "
              "contacted residues and their distances marked. If you open your own "
              "result from 7_Your_Results in a viewer, the ligand should sit in the "
              "same part of the pocket shown in these pictures.")

add_h1(doc, "If a number does not match")
add_bullet(doc, "double-check you clicked the .bat file matching the structure and "
                "compound you meant to test.", bold_lead="Wrong file: ")
add_bullet(doc, "a difference of a few hundredths of a kcal/mol between runs, or "
                "even between runs on different computers, is expected and is not "
                "an error.", bold_lead="Small differences: ")
add_bullet(doc, "if the number is off by more than about 0.2 kcal/mol, check that "
                "you did not move or rename any of the files or folders, since the "
                ".bat scripts refer to the other folders by their relative "
                "position.", bold_lead="Large differences: ")

doc.save(rf"{ROOT}\Manual_Docking_Guide.docx")
print("wrote Manual_Docking_Guide.docx")
