"""
Script to extract metadata from structural steel drawing PDFs and generate Excel transmittal.
Usage: python extract_transmittal.py [folder_path]
"""
import os
import sys
from pathlib import Path
import openpyxl
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
from datetime import datetime

# Add parent directory to path to allow importing app modules
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from app.services.extraction_parser import PDFParser
except ImportError:
    # Fallback if running from a different context
    from backend.app.services.extraction_parser import PDFParser

def create_transmittal_excel(drawings_data, output_path, project_name="Project"):
    """
    Creates an Excel file strictly matching the 'Transmittal.xlsx' layout.
    Structure:
    - Row 6: Customer Name:
    - Row 7: Project Name: {project_name}
    - Row 8: Customer Project No: 24050
    - Row 9: TRANSMITTAL #... (Merged A9:F9)
    - Row 10: Headers [Sl. No., Sheet No., Drawing Title, Revision Mark, Date, Remarks]
    - Row 11: SHOP DRAWINGS (Merged A11:F11, Yellow)
    - Row 12+: Data
    """
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Transmittal"
    
    # Set column widths
    ws.column_dimensions['A'].width = 8  # Sl. No.
    ws.column_dimensions['B'].width = 15 # Sheet No.
    ws.column_dimensions['C'].width = 40 # Drawing Title
    ws.column_dimensions['D'].width = 15 # Revision Mark
    ws.column_dimensions['E'].width = 15 # Date
    ws.column_dimensions['F'].width = 30 # Remarks
    
    # Styles
    bold_font = Font(bold=True)
    center_align = Alignment(horizontal='center', vertical='center')
    left_align = Alignment(horizontal='left', vertical='center')
    thin_border = Border(left=Side(style='thin'), right=Side(style='thin'), top=Side(style='thin'), bottom=Side(style='thin'))
    yellow_fill = PatternFill(start_color="FFFF00", end_color="FFFF00", fill_type="solid")

    # --- Header Section (Rows 6-9) ---
    ws['A6'] = "Customer Name:"
    ws['A6'].font = Font(name='Calibri', size=11)
    
    ws['A7'] = f"Project Name: {project_name}"
    ws['A7'].font = Font(name='Calibri', size=11)
    
    ws['A8'] = "Customer Project No: 24050" 
    ws['A8'].font = Font(name='Calibri', size=11)
    
    # Transmittal Header (Row 9)
    transmittal_text = f"TRANSMITTAL #{datetime.now().strftime('%Y%m%d')} DT.{datetime.now().strftime('%d/%m/%Y')}"
    ws.merge_cells('A9:F9')
    cell = ws['A9']
    cell.value = transmittal_text
    cell.font = bold_font
    cell.alignment = center_align
    cell.border = thin_border
    
    # --- Column Headers (Row 10) ---
    headers = ["Sl. No.", "Sheet No.", "Drawing Title", "Revision Mark", "Date", "Remarks"]
    for col_idx, header in enumerate(headers, 1):
        cell = ws.cell(row=10, column=col_idx)
        cell.value = header
        cell.font = bold_font
        cell.alignment = center_align
        cell.border = thin_border
        
    # --- Section Header (Row 11) ---
    ws.merge_cells('A11:F11')
    cell = ws['A11']
    cell.value = "SHOP DRAWINGS"
    cell.font = bold_font
    cell.alignment = center_align
    cell.fill = yellow_fill
    cell.border = thin_border
    
    # --- Data Rows (Row 12+) ---
    current_row = 12
    
    # Sort drawings by Sheet No naturally
    import re
    def natural_keys(text):
        return [int(c) if c.isdigit() else c.lower() for c in re.split(r'(\d+)', str(text))]
    
    drawings_data.sort(key=lambda x: natural_keys(x.get('drawing_no', '')))

    sl_no = 1
    for drawing in drawings_data:
        # Step 4: Sheet No (Drawing No)
        sheet_no = drawing.get('drawing_no', '')
        
        # Step 5: Drawing Title
        title = drawing.get('description', '')
        
        # Step 6: Revision Mark (Strict 0 or A logic processed in Parser, enforce here)
        rev = drawing.get('revision_no', '')
        
        # Step 7: Remarks
        remarks = drawing.get('remarks', 'For Fabrication') # Default if empty? No, keep strict
        
        # Step 8: Date
        date_str = drawing.get('date', '')
        
        # Fill Row - STRICT ORDER matches Header
        # Sl. No. | Sheet No. | Drawing Title | Revision Mark | Date | Remarks
        row_vals = [sl_no, sheet_no, title, rev, date_str, remarks]
        
        # Skip empty rows on Sheet No (Validation check again)
        if not sheet_no: continue

        for col_idx, val in enumerate(row_vals, 1):
            cell = ws.cell(row=current_row, column=col_idx)
            cell.value = val
            cell.border = thin_border
            # Align Center for everything except Title and Remarks
            if col_idx in [1, 2, 4, 5]: # Sl. No., Sheet No., Rev, Date
                cell.alignment = center_align
            else: # Drawing Title (3), Remarks (6)
                cell.alignment = left_align
        
        current_row += 1
        sl_no += 1
    
    wb.save(output_path)
    print(f"\n✓ Excel saved to: {output_path}")
    print(f"Total Drawings Processed: {sl_no - 1}")

def extract_from_folder(folder_path):
    """
    Extracts metadata from all PDFs in a folder (Recursive).
    Strictly ignores "Binder" folders.
    STRICT: One PDF = One Drawing = One Row logic.
    """
    parser = PDFParser()
    drawings_list = []
    
    print(f"Scanning folder: {folder_path} (Recursive)")
    
    pdf_files = []
    
    # Step 1: Traverse strictly (Subfolders, ignore Binder)
    for root, dirs, files in os.walk(folder_path):
        # Filter directories to ignore "Binder" case-insensitive
        # Modifying dirs in-place to prevent os.walk from entering them
        dirs[:] = [d for d in dirs if d.lower() != "binder"]
        
        # Double check current root path parts for "Binder"
        path_parts = Path(root).parts
        if any(p.lower() == "binder" for p in path_parts):
            continue
            
        for file in files:
            if file.lower().endswith(".pdf"):
                full_path = os.path.join(root, file)
                pdf_files.append(full_path)
    
    print(f"Found {len(pdf_files)} PDF files (excluding 'Binder' folders).")
    
    processed_count = 0
    skipped_count = 0
    
    for pdf_path in pdf_files:
        filename = os.path.basename(pdf_path)
        print(f"Processing: {filename}...", end=" ")
        
        try:
            # Step 2: PDF Validation
            # Extract Metadata
            metadata = parser.extract_metadata(pdf_path)
            
            if not metadata:
                print("✗ Skipped (No metadata)")
                skipped_count += 1
                continue

            # Check for Transmittal (Log File)
            if metadata.get("is_transmittal"):
                # Step 2 Rule: "Do NOT create an Excel row... prevents transmittal/log PDFs"
                print("✗ Skipped (Transmittal Log)")
                skipped_count += 1
                continue
                
            # Check for Valid Drawing Number (Validation Rule)
            dwg_no = metadata.get('drawing_no', '').strip()
            if not dwg_no:
                 # Check if we have a Sheet No (Parser maps them to the same field, but let's be sure)
                 print("✗ Skipped (No Drawing No found - Failed Validation)")
                 skipped_count += 1
                 continue

            # Step 3: One PDF = One Row
            drawings_list.append(metadata)
            print(f"✓ Added: {dwg_no} | {metadata.get('description', '')[:20]}...")
            processed_count += 1
            
        except Exception as e:
            print(f"✗ Error: {e}")
            skipped_count += 1

    print(f"\nSummary: Processed {processed_count} | Skipped {skipped_count}")
    return drawings_list

if __name__ == "__main__":
    import argparse
    
    print("="*60)
    print("STRICT SEQUENTIAL EXTRACTION ENGINE (Transmittal Format)")
    print("="*60)

    # Allow command line arg or interactive input
    if len(sys.argv) > 1:
        folder_path = sys.argv[1]
    else:
        # Ask user for input instead of hardcoding
        folder_path = input("Enter the full path to the MAIN FOLDER containing PDF files: ").strip()
        # Remove quotes if user added them
        folder_path = folder_path.strip('"').strip("'")
    
    # Define output path relative to script or current directory
    extracted_filename = "Extracted_Drawing_Log.xlsx"
    output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), extracted_filename)
    
    if os.path.exists(folder_path):
        data = extract_from_folder(folder_path)
        if data:
            # Try to get project name from the first drawing
            project_name = data[0].get("project_name", "Unknown Project")
            create_transmittal_excel(data, output_path, project_name)
        else:
            print("No valid drawing data extracted.")
    else:
        print(f"Error: Folder not found: {folder_path}")
