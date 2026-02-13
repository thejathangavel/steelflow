import openpyxl
import sys

def inspect_excel(path):
    try:
        wb = openpyxl.load_workbook(path)
        ws = wb.active
        print(f"Sheet Title: {ws.title}")
        print("-" * 40)
        
        # Check explicit cell values for text content
        for r_idx, row in enumerate(ws.iter_rows(max_row=15, values_only=True), 1):
            row_vals = [str(x) if x is not None else "" for x in row]
            print(f"Row {r_idx}: {row_vals}")
            
        print("-" * 40)
        # Check Merged Ranges
        print("Merged Cells:")
        for merge in list(ws.merged_cells.ranges)[:10]: # First 10
            print(merge)

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    path = r"D:\steel 4\steel(3)\steel\backend\Transmittal.xlsx"
    inspect_excel(path)
