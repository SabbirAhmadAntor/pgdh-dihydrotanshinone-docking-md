import os

DST = r"E:\Desktop\mannual docking\5_Scripts_and_Parameters"

LIGANDS = [
    ("dihydrotanshinone_I.pdbqt", "Dihydrotanshinone_I"),
    ("panaxynol.pdbqt", "Panaxynol"),
    ("co-crystallized_inhibitor.pdbqt", "RedockValidation"),
]

STRUCTS = ["9PFL", "9PFM", "8CVN"]

TEMPLATE = """@echo off
echo ============================================
echo  AutoDock Vina: {struct} + {ligname}
echo ============================================
echo.
"..\\4_Vina_Program\\vina.exe" --receptor "..\\3_Ready_To_Dock_PDBQT\\{struct}\\receptor.pdbqt" --ligand "..\\3_Ready_To_Dock_PDBQT\\{struct}\\{ligfile}" --config "box_{struct}.txt" --exhaustiveness 32 --num_modes 9 --seed 42 --out "..\\7_Your_Results\\{outname}.pdbqt" > "..\\7_Your_Results\\{outname}.log" 2>&1
type "..\\7_Your_Results\\{outname}.log"
echo.
echo ============================================
echo Compare the "1" row affinity above to the expected value
echo in the Manual_Docking_Guide.docx. Full pose saved to:
echo   7_Your_Results\\{outname}.pdbqt
echo ============================================
pause
"""

for struct in STRUCTS:
    for ligfile, ligname in LIGANDS:
        outname = f"RESULT_{struct}_{ligname}"
        content = TEMPLATE.format(struct=struct, ligname=ligname, ligfile=ligfile, outname=outname)
        path = os.path.join(DST, f"Run_{struct}_{ligname}.bat")
        with open(path, "w", newline="\r\n") as f:
            f.write(content)
        print("wrote", path)
