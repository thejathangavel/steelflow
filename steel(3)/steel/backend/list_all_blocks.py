import fitz

pdf_path = r"D:\steel\storage\m\drawings\a111_0.pdf"
doc = fitz.open(pdf_path)
page = doc[0]
blocks = page.get_text("blocks")

output = []
output.append(f"Total blocks: {len(blocks)}\n")
output.append("=" * 80)

for idx, b in enumerate(blocks):
    text = b[4].strip()[:50]  # First 50 chars
    output.append(f"[{idx:2d}] x0={b[0]:6.1f} y0={b[1]:6.1f} x1={b[2]:6.1f} y1={b[3]:6.1f} | {text}")

doc.close()

with open("all_blocks_a111.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(output))

print("Written to all_blocks_a111.txt")
