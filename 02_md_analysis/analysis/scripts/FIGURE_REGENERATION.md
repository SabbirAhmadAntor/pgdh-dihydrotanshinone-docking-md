# Regeneration of the MD figures for journal submission

The three MD figures were rebuilt to meet the target journal's figure
requirements: maximum 2250 px wide and 2625 px high at 300 dpi, text at
8 pt or larger at final print size, and no caption text inside the image.

`make_plos_figure.py` produces the main-text MD figure. It is derived
from `make_composite_figure.py`, which remains in this directory
unchanged and produces the original wide-canvas version. The changes
are layout only; no analysis, no data selection and no plotted value
differs between the two. Specifically: the canvas is 7.5 x 8.75 in
rather than 15 x 9.5 in, the six panels are arranged in three rows of
two rather than two rows of three, fonts are set explicitly at 8 pt,
legends are placed above each panel rather than inside the axes, and
the output is written as a 300 dpi TIFF as well as PNG and PDF.

`make_figureS4_backbone_rmsd.py` and `make_figureS5_rmsf_profile.py`
were changed the same way: canvas reduced to 6.5 in wide, panels
rearranged to two on the top row and one centred below, fonts set to
8 pt, and in-panel annotations repositioned clear of the traces. Two
labels were shortened and the removed detail moved into the figure
captions: the discard-window note in S4 now prints the three values
without their replica prefixes, in replica 1, 2, 3 order, and the
S5 y-axis label no longer repeats the replicate count.

Plotted data are identical to the previous versions in every case.
