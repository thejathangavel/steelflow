import sys
sys.path.insert(0, r"d:\steel 4\steel(3)\steel\backend")

from app.services.extraction_parser import PDFParser

pdf_path = r"D:\steel\storage\m\drawings\a111_0.pdf"
parser = PDFParser()

# Redirect stdout to file
import io
output_buffer = io.StringIO()
sys.stdout = output_buffer

result = parser.extract_metadata(pdf_path)

# Restore stdout
sys.stdout = sys.__stdout__

# Write to file
with open("debug_full.txt", "w", encoding="utf-8") as f:
    f.write(output_buffer.getvalue())

print("Debug output written to debug_full.txt")
print(f"Description extracted: '{result.get('description', '')}'")
print(f"Drawing No extracted: '{result.get('drawing_no', '')}'")

