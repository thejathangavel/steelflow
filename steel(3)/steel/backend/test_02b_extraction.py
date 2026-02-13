import sys
sys.path.insert(0, r"d:\steel 4\steel(3)\steel\backend")

from app.services.extraction_parser import PDFParser

pdf_path = r"D:\steel\storage\m\drawings\02B1001_0.pdf"
parser = PDFParser()

# Redirect stdout to capture print statements
import io
output_buffer = io.StringIO()
sys.stdout = output_buffer

try:
    result = parser.extract_metadata(pdf_path)
except Exception as e:
    print(f"Error extracting metadata: {e}")
    result = {}

sys.stdout = sys.__stdout__

with open("02b_full_result.txt", "w", encoding="utf-8") as f:
    f.write("=" * 60 + "\n")
    f.write("EXTRACTION RESULT for 02B1001_0.pdf\n")
    f.write("=" * 60 + "\n")
    f.write(f"Drawing No: '{result.get('drawing_no', '')}'\n")
    f.write(f"Sheet No: '{result.get('sheet_no', '')}'\n")
    f.write(f"Description: '{result.get('description', '')}'\n")
    f.write(f"Revision: '{result.get('revision_no', '')}'\n")
    f.write(f"Date: '{result.get('date', '')}'\n")
    f.write(f"Remarks: '{result.get('remarks', '')}'\n")
    f.write("=" * 60 + "\n")
    
    # Also include any captured stdout/stderr from the extraction process
    f.write("\n--- CAPTURED STDOUT ---\n")
    f.write(output_buffer.getvalue())

print("Full result written to 02b_full_result.txt")
