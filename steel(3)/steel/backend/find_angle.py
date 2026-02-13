import fitz
import sys

pdf_path = r"D:\steel\storage\m\drawings\a111_0.pdf"
doc = fitz.open(pdf_path)
page = doc[0]
blocks = page.get_text("blocks")

output = []
output.append(f"Total blocks: {len(blocks)}\n")

# Find blocks with DWG or ANGLE
for idx, b in enumerate(blocks):
    text = b[4].strip()
    if "DWG" in text.upper() or "ANGLE" in text.upper() or "a111" in text:
        output.append(f"[{idx}] x0={b[0]:.1f}, y0={b[1]:.1f}, x1={b[2]:.1f}, y1={b[3]:.1f}")
        output.append(f"     Text: '{text}'")
        output.append("")

doc.close()

# Write to file
with open("angle_blocks.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(output))

print("Output written to angle_blocks.txt")
