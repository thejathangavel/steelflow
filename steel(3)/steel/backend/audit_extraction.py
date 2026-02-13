import openpyxl
import os
import sys
from collections import Counter
import re

def audit_log():
    path = r"d:\steel 4\steel(3)\steel\backend\Extracted_Drawing_Log.xlsx"
    if not os.path.exists(path):
        print(f"File not found: {path}")
        return

    wb = openpyxl.load_workbook(path)
    ws = wb.active # Assuming standard sheet
    
    # Sheet No is Column 2 (B)
    # Skip header (Row 1-11) based on inspection, data starts Row 12
    
    drawing_nos = []
    
    # Iterate from row 12
    for row in ws.iter_rows(min_row=12, min_col=2, max_col=2, values_only=True):
        val = row[0]
        if val:
            drawing_nos.append(str(val).strip())

    total = len(drawing_nos)
    unique = len(set(drawing_nos))
    
    print(f"Total Rows: {total}")
    print(f"Unique Drawing Numbers: {unique}")
    
    # Check for potential garbage
    # Regex for what we EXPECT: 02D..., 04M..., a111, pl...
    # Garbage might be: S275, W200, etc.
    
    print("\n--- Top 20 Most Frequent ---")
    counts = Counter(drawing_nos)
    for dwg, freq in counts.most_common(20):
        print(f"{dwg}: {freq}")

    print("\n--- Potential Noise (Single Letter + 3/4 Digits) ---")
    print("Checking for patterns that might be Material Grades (e.g. S275, S355, G90)...")
    
    noise_candidates = []
    for dwg in unique_dwgs(drawing_nos):
        # Match the loose patterns we added
        if re.match(r'^[a-zA-Z]\d{3,4}$', dwg):
             # Exclude known good prefixes if any?
             # Just list them for review
             noise_candidates.append(dwg)
    
    # Sort and print sample
    noise_candidates.sort()
    print(f"Found {len(noise_candidates)} candidates matching simple [Char][Digits] pattern.")
    print("Sample:", noise_candidates[:30])

def unique_dwgs(dwgs):
    return sorted(list(set(dwgs)))

if __name__ == "__main__":
    audit_log()
