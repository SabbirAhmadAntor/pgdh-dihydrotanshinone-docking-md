import sys
import docx

path = sys.argv[1]
d = docx.Document(path)
for i, para in enumerate(d.paragraphs):
    style = para.style.name if para.style else ''
    text = para.text
    print(f'{i:4d} [{style:20s}] {text}')

print("--- INLINE SHAPES (existing images) ---")
print("count:", len(d.inline_shapes))
