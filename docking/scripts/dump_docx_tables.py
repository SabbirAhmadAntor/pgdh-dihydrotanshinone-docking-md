import sys
import docx

path = sys.argv[1]
d = docx.Document(path)
print("table count:", len(d.tables))
for ti, t in enumerate(d.tables):
    print(f"=== table {ti} ({len(t.rows)}x{len(t.columns)}) ===")
    for row in t.rows:
        print(" | ".join(c.text for c in row.cells))

# also check body element order (paragraphs vs tables interleaving)
print("\n--- body element sequence ---")
body = d.element.body
for i, child in enumerate(body):
    tag = child.tag.split('}')[-1]
    print(i, tag)
