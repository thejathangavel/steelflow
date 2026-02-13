"""
Quick verification that the fixes are active.
Run this to confirm the extraction logic has the new fallback code.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.extraction_parser import PDFParser
import inspect

# Check if the new fallback logic exists
parser = PDFParser()
source = inspect.getsource(parser._extract_strict_data)

print("="*80)
print("VERIFICATION: Checking if fixes are active...")
print("="*80)
print()

# Check for new code patterns
checks = {
    "Fallback revision matching": "rev0_fallback" in source,
    "Aggressive REV search": "Final fallback" in source or "aggressive search" in source,
    "Enhanced DATE extraction": 'DT:' in source,
    "Remarks inference": "Infer remarks" in source or "Inferred remarks" in source,
}

all_good = True
for check_name, result in checks.items():
    status = "✓ PRESENT" if result else "✗ MISSING"
    print(f"{check_name}: {status}")
    if not result:
        all_good = False

print()
print("="*80)
if all_good:
    print("✓ ALL FIXES ARE ACTIVE!")
    print("The extraction logic has been updated successfully.")
    print()
    print("NEXT STEPS:")
    print("1. Delete the old project in the web interface")
    print("2. Create a new project")
    print("3. Upload your folder again")
    print("4. Download the NEW Excel file")
else:
    print("✗ SOME FIXES ARE MISSING!")
    print("The code may not have been saved correctly.")
print("="*80)
