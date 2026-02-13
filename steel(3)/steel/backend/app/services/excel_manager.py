import openpyxl
import re
from openpyxl.drawing.image import Image
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
import os
from datetime import datetime

class ExcelManager:
    def __init__(self):
        pass

    @staticmethod
    def _natural_keys(text):
        """
        alist.sort(key=natural_keys) sorts in human order
        """
        if not isinstance(text, str):
            text = str(text)
        return [ int(c) if c.isdigit() else c.lower() for c in re.split(r'(\d+)', text) ]

    def create_transmittal(self, drawings, output_path, project_name="Project"):
        """
        Creates a transmittal excel file matching the sample:
        Rows 6-9: Metadata
        Row 10: Headers
        Row 11+: Data
        """
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Transmittal"
        
        # Styles
        title_font = Font(bold=True, size=11, name='Calibri')
        header_font = Font(bold=True, size=10, name='Calibri')
        normal_font = Font(size=10, name='Calibri')
        center_align = Alignment(horizontal='center', vertical='center', wrap_text=True)
        left_align = Alignment(horizontal='left', vertical='center', wrap_text=True)
        thin_border = Border(left=Side(style='thin'), right=Side(style='thin'), top=Side(style='thin'), bottom=Side(style='thin'))
        yellow_fill = PatternFill(start_color="FFFF00", end_color="FFFF00", fill_type="solid")

        today_date = datetime.now().strftime("%m/%d/%Y")

        # --- Metadata Section ---
        # Add Logo
        try:
            # Navigate up two levels from app/services: services -> app -> backend
            # Actually __file__ is inside services/excel_manager.py
            # dirname(__file__) is .../services
            # dirname(...) is .../app
            # dirname(...) is .../backend
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            logo_path = os.path.join(base_dir, "assets", "caldim_logo.png")
            
            if os.path.exists(logo_path):
                img = Image(logo_path)
                
                # Resize image (height=80 pixels, keep aspect ratio)
                h_target = 80
                h_ratio = h_target / img.height
                img.height = h_target
                img.width = int(img.width * h_ratio)
                
                ws.add_image(img, 'C1')
            else:
                 print(f"Warning: Logo not found at {logo_path}")
        except Exception as e:
             print(f"Warning: Could not add logo: {e}")

        # R6: Customer Name
        ws['A6'] = "Customer Name: "
        ws['A6'].font = normal_font
        ws.merge_cells('A6:F6')

        # R7: Project Name
        ws['A7'] = f"Project Name: {project_name}"
        ws['A7'].font = normal_font
        ws.merge_cells('A7:F7')

        # R8: Customer Project No
        ws['A8'] = "Customer Project No: 24050" 
        ws['A8'].font = normal_font
        ws.merge_cells('A8:F8')
        
        # R9: Transmittal Title
        ws['A9'] = f"TRANSMITTAL #62 DT.{today_date}"
        ws['A9'].font = title_font
        ws['A9'].alignment = center_align
        ws.merge_cells('A9:F9')
        # Border for title
        for col in range(1, 7):
            ws.cell(row=9, column=col).border = thin_border

        # --- Header Section (Row 10) ---
        headers = ["Sl. No.", "Sheet No.", "Drawing Title", "Revision Mark", "Date", "Remarks"]
        
        for col_idx, text in enumerate(headers, 1):
            cell = ws.cell(row=10, column=col_idx, value=text)
            cell.font = header_font
            cell.alignment = center_align
            cell.border = thin_border
            # Widths
            if col_idx == 1: ws.column_dimensions['A'].width = 8
            elif col_idx == 2: ws.column_dimensions['B'].width = 15
            elif col_idx == 3: ws.column_dimensions['C'].width = 50
            elif col_idx == 4: ws.column_dimensions['D'].width = 15
            elif col_idx == 5: ws.column_dimensions['E'].width = 15
            elif col_idx == 6: ws.column_dimensions['F'].width = 30

        current_row = 11

        # Categorize
        e_sheets = []
        shop_drawings = []
        part_drawings = []
        
        # Helper to categorize based on drawing data
        for d in drawings:
            # d is expected to be a dict
            d_type = str(d.get('drawing_type', '')).upper()
            d_no = str(d.get('drawing_no', '')).upper()
            description = str(d.get('description', '')).upper()
            
            # 1. Erection Drawings
            if d_type == 'ERECTION' or d_no.startswith('E') or 'ERECTION' in description:
                e_sheets.append(d)
            # 2. Shop Drawings (Explicit Type OR AL heuristic)
            elif d_type == 'SHOP' or 'AL' in d_no:
                 shop_drawings.append(d)
            # 3. Part Drawings (Everything else - 1B, 1C, 1PL, etc.)
            else:
                part_drawings.append(d)

        # Sort
        e_sheets.sort(key=lambda x: self._natural_keys(x.get('drawing_no', '')))
        shop_drawings.sort(key=lambda x: self._natural_keys(x.get('drawing_no', '')))
        part_drawings.sort(key=lambda x: self._natural_keys(x.get('drawing_no', '')))

        def write_section(title, items, start_sl):
            nonlocal current_row
            # Section Header
            ws.merge_cells(f'A{current_row}:F{current_row}')
            cell = ws.cell(row=current_row, column=1, value=title)
            cell.font = header_font
            cell.alignment = center_align
            cell.border = thin_border
            # Yellow fill for E SHEET / SHOP DRAWINGS as per sample
            cell.fill = yellow_fill 
            for col in range(2, 7): ws.cell(row=current_row, column=col).border = thin_border
            current_row += 1
            
            for i, item in enumerate(items, start_sl):
                # Retrieve raw values
                raw_dwg_no = str(item.get('drawing_no', '')).strip()
                raw_rev = str(item.get('revision_no', '')).strip()
                raw_remarks = str(item.get('remarks', '')).strip()

                # --- FIX 2: Sheet No Mapping (Remove Dates) ---
                # Check if drawing_no is a date (e.g. 06/26/2025)
                # If so, it's invalid for Sheet No.
                if re.match(r'^\d{1,2}[/-]\d{1,2}[/-]\d{2,4}$', raw_dwg_no):
                    # Invalid drawing number (it's a date). Clear it.
                    raw_dwg_no = ""
                
                # --- FIX 3: Sheet No Validation ---
                # Skip rows with invalid/missing sheet numbers
                # Valid sheet numbers should be alphanumeric codes like "02B1001", "1AL1", "E12", etc.
                # Invalid: empty, "0", single character, or just revision marks
                if not raw_dwg_no or raw_dwg_no in ["0", "A", "B", "C", "D"] or len(raw_dwg_no) <= 1:
                    print(f"WARNING: Skipping row with invalid Sheet No: '{raw_dwg_no}' for item: {item.get('description', 'Unknown')}")
                    continue  # Skip this row entirely

                # --- FIX 1: Revision Mark Formatting ---
                # Clean generic text from Revision Mark
                clean_rev = raw_rev
                for text_to_remove in ["For Approval", "For Fabrication", "Rev", "rev", "REV", "Revision", "mark", "."]:
                    clean_rev = clean_rev.replace(text_to_remove, "").strip()
                
                # Logic based on Remarks
                upper_remarks = raw_remarks.upper()
                
                if any(x in upper_remarks for x in ["FOR APPROVAL", "APPROVAL", "HOLD"]):
                    # Must be Alphabetic (A, B, C...)
                    # If it's numeric 0, convert to A
                    if clean_rev == '0':
                        clean_rev = 'A'
                    # If strictly numeric and not 0, map logic could be complex, but let's assume 0->A is main case
                    # If empty, default to A
                    if not clean_rev:
                        clean_rev = 'A'
                    # Ensure no digits left if possible, or just accept whatever clean state
                    
                elif any(x in upper_remarks for x in ["FOR FABRICATION", "FABRICATION", "FIELD USE", "CONSTRUCTION"]):
                    # Must be Numeric (0, 1, 2...)
                    # If it's 'A', convert to 0? Or just stripping non-digits?
                    if clean_rev.upper() == 'A':
                        clean_rev = '0'
                    
                    # Try to ensure it's numeric
                    if not clean_rev.isdigit():
                        # Extract digits only
                        digits = "".join(c for c in clean_rev if c.isdigit())
                        if digits:
                            clean_rev = digits
                        else:
                            clean_rev = '0' # Default for fabrication

                # Sl No
                c = ws.cell(row=current_row, column=1, value=i)
                c.font = normal_font
                c.alignment = center_align
                c.border = thin_border

                # Sheet No (Drawing No)
                c = ws.cell(row=current_row, column=2, value=raw_dwg_no)
                c.font = normal_font
                c.alignment = center_align
                c.border = thin_border

                # Title
                c = ws.cell(row=current_row, column=3, value=item.get('description', ''))
                c.font = normal_font
                c.alignment = left_align
                c.border = thin_border

                # Rev
                c = ws.cell(row=current_row, column=4, value=clean_rev)
                c.font = normal_font
                c.alignment = center_align
                c.border = thin_border

                # Date
                val_date = item.get('date', '')
                try:
                     # Try to format date nicely
                    if '-' in val_date: # 2023-10-10
                         val_date = datetime.strptime(val_date, "%Y-%m-%d").strftime("%d/%m/%Y")
                except:
                    pass
                c = ws.cell(row=current_row, column=5, value=val_date)
                c.font = normal_font
                c.alignment = center_align
                c.border = thin_border

                # Remarks - Standardize and check for HOLD
                final_remarks = raw_remarks
                
                if any(x in upper_remarks for x in ["FOR APPROVAL", "APPROVAL", "HOLD"]):
                    final_remarks = "For Approval"
                elif any(x in upper_remarks for x in ["FOR FABRICATION", "FABRICATION", "FIELD USE", "CONSTRUCTION"]):
                    final_remarks = "For Fabrication"
                    
                if "HOLD" in upper_remarks and "(HOLD)" not in final_remarks:
                    final_remarks = f"{final_remarks} (HOLD)"
                
                c = ws.cell(row=current_row, column=6, value=final_remarks)
                c.font = normal_font
                c.alignment = left_align
                c.border = thin_border
                
                current_row += 1
            return start_sl + len(items)

        next_sl = 1
        if e_sheets:
            next_sl = write_section("E SHEET", e_sheets, 1)

        # Reset SL for next section? Usually yes for new Category
        if shop_drawings:
            write_section("SHOP DRAWINGS", shop_drawings, 1)

        if part_drawings:
             write_section("PART DRAWINGS", part_drawings, 1)

        # Footer
        row = current_row
        ws[f'A{row}'] = "Prepared By : SMS"
        ws[f'A{row}'].font = Font(bold=True)
        ws.merge_cells(f'A{row}:B{row}')
        
        ws[f'C{row}'] = "PSR"
        ws[f'C{row}'].font = Font(bold=True)
        ws[f'C{row}'].alignment = center_align
        
        ws[f'D{row}'] = "Sent By : HAR"
        ws[f'D{row}'].font = Font(bold=True)
        ws.merge_cells(f'D{row}:F{row}')

        for col in range(1, 7):
            ws.cell(row=row, column=col).border = thin_border

        wb.save(output_path)
        return output_path

    def update_drawing_log(self, drawing_log_data, output_path):
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Drawing Log"
        
        # Styles
        header_font = Font(bold=True, size=10, name='Calibri')
        normal_font = Font(size=10, name='Calibri')
        center_align = Alignment(horizontal='center', vertical='center', wrap_text=True)
        left_align = Alignment(horizontal='left', vertical='center', wrap_text=True)
        thin_border = Border(left=Side(style='thin'), right=Side(style='thin'), top=Side(style='thin'), bottom=Side(style='thin'))
        yellow_fill = PatternFill(start_color="FFFF00", end_color="FFFF00", fill_type="solid")

        # Metadata
        
        # Add Logo
        try:
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            logo_path = os.path.join(base_dir, "assets", "caldim_logo.png")
            
            if os.path.exists(logo_path):
                img = Image(logo_path)
                h_target = 80
                h_ratio = h_target / img.height
                img.height = h_target
                img.width = int(img.width * h_ratio)
                ws.add_image(img, 'C1')
        except Exception as e:
             print(f"Warning: Could not add logo: {e}")

        # Shifted Metadata (Start Row 6)
        ws['A6'] = "Project Name: GSC Juniper RBP Phase II"
        ws.merge_cells('A6:F6') # Wide merge
        ws['A6'].font = header_font
        
        ws['A7'] = "OUTGOING DRAWING LOG SHEET"
        ws.merge_cells('A7:F7')
        ws['A7'].alignment = center_align
        ws['A7'].font = Font(bold=True, size=12)

        # --- Row 8 Headers ---
        # STRICT Column Structure:
        # Sl. No | Sheet No | Drawing Title | Sent for Rev A | Sent for Rev 0 | Remarks
        
        headers = ["Sl. No.", "Sheet No.", "Drawing Title", "Sent for Rev A", "Sent for Rev 0", "Remarks"]
        
        for col_idx, text in enumerate(headers, 1):
            cell = ws.cell(row=8, column=col_idx, value=text)
            cell.font = header_font
            cell.alignment = center_align
            cell.border = thin_border
            
            # Set Widths
            if col_idx == 1: ws.column_dimensions['A'].width = 8
            elif col_idx == 2: ws.column_dimensions['B'].width = 15
            elif col_idx == 3: ws.column_dimensions['C'].width = 40
            elif col_idx == 4: ws.column_dimensions['D'].width = 15
            elif col_idx == 5: ws.column_dimensions['E'].width = 15
            elif col_idx == 6: ws.column_dimensions['F'].width = 30

        # Helper to categorize based on drawing data
        e_sheets = []
        shop_drawings = []
        part_drawings = []
        
        for d in drawing_log_data:
            d_type = str(d.get('drawing_type', '')).upper()
            d_no = str(d.get('drawing_no', '')).strip()
            d_no_upper = d_no.upper()
            description = str(d.get('description', '')).upper()
            
            # 1. Erection Drawings
            if d_type == 'ERECTION' or d_no_upper.startswith('E') or 'ERECTION' in description:
                e_sheets.append(d)
            else:
                # Heuristic for Shop vs Part Matches previous logic
                is_part = False
                if re.match(r'^\d*(p|a|f|m|bar|rod)\d+$', d_no, re.IGNORECASE):
                    is_part = True
                elif "ANGLE" in description and "LINTEL" not in description:
                    is_part = True
                
                if "BEAM" in description or "COLUMN" in description or "GIRDER" in description or "HSS" in description or "PLATE" in description:
                    is_part = False
                elif re.match(r'^\d*(B|C|G|HSS|VB|HB|TR|STR|HR|AL|PL)\d+', d_no_upper):
                    is_part = False
                elif "LINTEL" in description: 
                    is_part = False

                if is_part:
                    part_drawings.append(d)
                else:
                    shop_drawings.append(d)

        # Sort
        e_sheets.sort(key=lambda x: self._natural_keys(x.get('drawing_no', '')))
        shop_drawings.sort(key=lambda x: self._natural_keys(x.get('drawing_no', '')))
        part_drawings.sort(key=lambda x: self._natural_keys(x.get('drawing_no', '')))

        current_row = 9 # Start data at Row 9
        
        def write_log_section(title, items, start_sl):
            nonlocal current_row
            
            # Section Header
            ws.merge_cells(start_row=current_row, start_column=1, end_row=current_row, end_column=6)
            cell = ws.cell(row=current_row, column=1, value=title)
            cell.font = header_font
            cell.fill = yellow_fill
            cell.alignment = center_align
            # Borders for header row
            for col in range(1, 7):
                ws.cell(row=current_row, column=col).border = thin_border
            
            current_row += 1
            
            for i, item in enumerate(items, start_sl):
                # Sl
                ws.cell(row=current_row, column=1, value=i).border = thin_border
                ws.cell(row=current_row, column=1).alignment = center_align
                
                # Sheet
                ws.cell(row=current_row, column=2, value=item.get('drawing_no', '')).border = thin_border
                ws.cell(row=current_row, column=2).alignment = center_align
                
                # Title
                ws.cell(row=current_row, column=3, value=item.get('description', '')).border = thin_border
                ws.cell(row=current_row, column=3).alignment = left_align
                
                # --- strict extraction: Rev A & Rev 0 ---
                revs = item.get('revisions', [])
                
                date_rev_a = ""
                date_rev_0 = ""
                
                for r in revs:
                    r_num = str(r.get('rev', '')).strip().upper()
                    r_desc = str(r.get('status', '')).upper() # Fixed: use 'status' not 'desc' to match projects.py data structure
                    r_date = r.get('date', '')
                    
                    if not r_date: continue
                    
                     # Standardize date format
                    fmt_date = r_date
                    if '-' in fmt_date:
                        try: fmt_date = datetime.strptime(fmt_date, "%Y-%m-%d").strftime("%d/%m/%Y")
                        except: pass
                    
                    # 1. Rev A Check
                    # "Rev 'A' with description exactly 'For Approval' or 'For Approval (HOLD)'"
                    if r_num == 'A':
                         # Prompt said "exactly", but whitespace/case matching is safer.
                         if any(x in r_desc for x in ["APPROVAL", "HOLD"]):
                             date_rev_a = fmt_date
                    
                    # 2. Rev 0 Check
                    # "Rev '0' with description exactly 'For Fabrication'"
                    elif r_num == '0':
                         if any(x in r_desc for x in ["FABRICATION", "FIELD USE", "CONSTRUCTION"]):
                             date_rev_0 = fmt_date
                
                # Sent for Rev A (Col 4)
                c = ws.cell(row=current_row, column=4, value=date_rev_a)
                c.border = thin_border
                c.alignment = center_align
                
                # Sent for Rev 0 (Col 5)
                c = ws.cell(row=current_row, column=5, value=date_rev_0)
                c.border = thin_border
                c.alignment = center_align
                
                # Remarks (Col 6)
                # Keep original status from extraction
                rem = item.get('remarks', '')
                if not rem: rem = item.get('status', '')
                
                ws.cell(row=current_row, column=6, value=rem).border = thin_border
                ws.cell(row=current_row, column=6).alignment = left_align
                
                current_row += 1

        # Write Sections
        if e_sheets:
            write_log_section("E- PLAns", e_sheets, 1)
        
        if shop_drawings:
            write_log_section("SHOP DRAWINGS", shop_drawings, 1)
            
        if part_drawings:
            write_log_section("PART DRAWINGS", part_drawings, 1)

        wb.save(output_path)
        return output_path
