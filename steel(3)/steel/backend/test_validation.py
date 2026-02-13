import sys
sys.path.insert(0, r"d:\steel 4\steel(3)\steel\backend")

from app.services.extraction_parser import PDFParser

parser = PDFParser()

test_values = ["ANGLE", "0", "0\nGSV", "GSV", "0 GSV"]

for val in test_values:
    result = parser._is_valid_strict(val)
    print(f"_is_valid_strict('{repr(val)}'): {result}")
