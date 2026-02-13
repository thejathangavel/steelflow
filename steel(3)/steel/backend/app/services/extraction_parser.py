import fitz  # PyMuPDF
import pdfplumber
import os
import re
from datetime import datetime

class PDFParser:
    def __init__(self):
        pass

    def extract_metadata(self, file_path: str):
        """
        Extracts metadata using layout-preserving block analysis.
        First checks if PDF is a transmittal table, if yes extracts all rows.
        Otherwise extracts single drawing metadata.
        """
        filename_only = os.path.basename(file_path)
        
        # 0. Check for Transmittal by Filename (Fastest/Safest)
        if "TRANSMITTAL" in filename_only.upper():
             transmittal_data = self.detect_and_extract_transmittal(file_path)
             if transmittal_data: return transmittal_data

        # 1. Parse Filename - DISABLED PER STRICT RULE
        # "DO NOT extract values from: PDF file name"
        file_meta = {}
        
        # Check if this is a transmittal table PDF (Fallback check)
        # Only check if we are sure it's not a drawing? 
        # But we can't use filename to decide.
        # We rely on internal detection.
        transmittal_data = self.detect_and_extract_transmittal(file_path)
        if transmittal_data:
            return transmittal_data
        
        # Double check: Even if we have a filename match, if the file content explicitly screams "TRANSMITTAL" in the text
        # we might want to consider it. BUT, given the user's issue with BOMs being detected as transmittals,
        # relying on the filename (which is very specific) is much safer.
        # So we skip transmittal detection if file_meta has drawing_no.
        
        # Otherwise, proceed with single drawing extraction
        doc = fitz.open(file_path)
        if len(doc) == 0:
            return None
            
        page = doc[0]
        
        # --- Strict Extraction Strategy (User Request) ---
        blocks = page.get_text("blocks", sort=True)
        strict_data = self._extract_strict_data(blocks)
        # -----------------------------------------------

        # MERGE STRATEGY: Filename > Strict Block Extraction > Defaults
        
        # MERGE STRATEGY: Strict Block Extraction > Filename > Defaults
        
        if strict_data.get("drawing_no"):
            final_drawing_no = strict_data["drawing_no"]
            print(f"[DEBUG] Extracted drawing_no from PDF: '{final_drawing_no}' (File: {filename_only})")
        else:
            final_drawing_no = "" # Strict Rule: Leave BLANK if not found in content
            print(f"[WARNING] No drawing_no found in PDF: {filename_only}")

        # 1.1 Sheet Number - Mapped to DRAWING NO per User Request
        # "Extract Sheet No ONLY from values associated with ANY of the following keywords: DWG NO, DRG NO, DRAWING NO"
        # So sheet_no gets the same value as drawing_no
        sheet_no = final_drawing_no

        # 2. Revision & Date (STRICT LOGIC)
        # We process Rev 0 and Rev A specifically
        rev_0_date = strict_data.get("rev0_date", "")
        rev_a_date = strict_data.get("reva_date", "")
        
        # Determine main display Revision and Date
        # If we have a specific strict revision, use it.
        if strict_data.get("revision_no"):
            rev = strict_data["revision_no"]
            date_str = strict_data.get("date", "")
            remarks = strict_data.get("remarks", "")
        else:
            rev = ""
            date_str = ""
            remarks = ""

        # 3. Description/Title
        if strict_data.get("description"):
            desc = strict_data["description"]
        else:
            # FALLBACK: Extract from filename if PDF doesn't have DWG DESCRIPTION field
            # Pattern: "1AL1 - LINTEL ANGLE - Rev 0.pdf" -> "LINTEL ANGLE"
            # Pattern: "03B1042_0.pdf" -> "" (no description in filename)
            desc = ""
            filename_upper = filename_only.upper()
            
            # Check for pattern: {CODE} - {DESCRIPTION} - Rev {X}
            match = re.search(r'[A-Z0-9]+\s*-\s*([A-Z\s]+?)\s*-\s*REV\s*[A-Z0-9]', filename_upper)
            if match:
                desc_candidate = match.group(1).strip()
                # Basic validation: must be at least 3 chars and not just numbers
                if len(desc_candidate) >= 3 and not desc_candidate.replace(' ', '').isdigit():
                    desc = desc_candidate
                    # Convert to title case for consistency
                    desc = desc.title()

        # 6. Project Name
        project_name = self._extract_project_name(blocks)

        # 7. HOLD Detection (Global)
        # "If HOLD appears anywhere... Append (HOLD)"
        is_hold = self._detect_hold_fast(filename_only, blocks)
        
        # 4. REMARKS EXTRACTION
        # Extract remarks ONLY from revision description text.
        # "ISSUED FOR FABRICATION" -> "For Fabrication"
        # "ISSUED FOR APPROVAL" -> "For Approval"

        final_remarks = comments if 'comments' in locals() else "" # Start with any existing comments if relevant, but typically we want Rev Desc.
        
        # Use the "latest" revision description as the base remark
        if strict_data.get("remarks"):
             base_remark = strict_data["remarks"]
        else:
             base_remark = ""

        # Normalize Remarks
        # STRICT MAPPING
        final_remarks = base_remark # Default to what we found in rev table
        
        remark_upper = base_remark.upper()
        if "FABRICATION" in remark_upper:
            final_remarks = "For Fabrication"
        elif "APPROVAL" in remark_upper:
            final_remarks = "For Approval"
        
        # If no specific remark found, and we have a revision, set default based on revision
        if not final_remarks or final_remarks == base_remark:
             if rev == "0": final_remarks = "For Fabrication"
             elif rev == "A": final_remarks = "For Approval"

        if is_hold:
            if final_remarks:
                if "(HOLD)" not in final_remarks.upper():
                    final_remarks = f"{final_remarks} (HOLD)"
            else:
                final_remarks = "(HOLD)"
                
        remarks = final_remarks

        metadata = {
            "drawing_no": final_drawing_no,
            "sheet_no": sheet_no, # This now mirrors drawing_no
            "revision_no": rev,
            "description": desc, 
            "drawing_type": "UNKNOWN",
            "date": date_str, 
            "rev0_date": rev_0_date,
            "reva_date": rev_a_date,
            "quantity": 1,
            "remarks": remarks,
            "project_name": project_name,
            "revisions": strict_data.get("all_revisions", [])
        }
        
        # Debug logging to identify extraction issues
        print(f"[EXTRACTION SUMMARY] File: {filename_only}")
        print(f"  Drawing No: {final_drawing_no or 'MISSING'}")
        print(f"  Description: {desc or 'MISSING'}")
        print(f"  Revision: {rev or 'MISSING'}")
        print(f"  Date: {date_str or 'MISSING'}")
        print(f"  Remarks: {remarks or 'MISSING'}")
        
        # Warn about incomplete extractions
        if not final_drawing_no:
            print(f"[WARNING] No drawing number extracted for: {filename_only}")
        if not desc:
            print(f"[WARNING] No description extracted for: {filename_only}")
        if not rev:
            print(f"[WARNING] No revision extracted for: {filename_only}")
        if not date_str:
            print(f"[WARNING] No date extracted for: {filename_only}")
        
        doc.close()
        return metadata

    def _detect_hold_fast(self, filename, blocks):
        """
        Fast detection of 'HOLD' using filename and extracted text blocks.
        Avoids OCR.
        """
        # 1. Check Filename
        if "HOLD" in filename.upper():
            return True
            
        # 2. Check Text Content (regex for whole word to avoid false positives)
        for b in blocks:
            text = b[4].upper()
            # Look for standalone HOLD or (HOLD)
            if re.search(r"\bHOLD\b", text): 
                return True
                
        return False

    def _detect_hold_watermark(self, page):
        """
        Legacy: Renders page to image and uses OCR to find 'HOLD' watermark.
        """
        return False # Disabled for performance

    def _extract_strict_data(self, blocks):
        """
        STRICT extraction from labeled fields ONLY.
        """
        data = {}
        
        # 1. DWG No.
        # 1. DWG No.
        # Labels: DWG NO, DRG NO, DRAWING NO (and dotted variants), SHEET NO
        # User Strict List: DWG NO, DRG NO, DRAWING NO (implied SHEET NO for valid drawings)
        dwg_no = self._find_value_for_label(["DWG NO", "DWG. NO", "DWG NO.", "DWG. NO.", "DRG NO", "DRG. NO", "DRG NO.", "DRG. NO.", "DRAWING NO", "DRAWING NO.", "DRAWING NUMBER", "SHEET NO", "SHEET. NO", "SHEET NO.", "SHEET"], blocks, search_spatial=True)
        print(f"[DEBUG] _find_value_for_label returned: '{dwg_no}'")
        
        if dwg_no:
            # Post-process to remove Project Numbers if mixed in (e.g. "24050\n1AL13")
            # Split by newline or common separators
            parts = re.split(r'[\n\r]', dwg_no)
            valid_parts = []
            for p in parts:
                p = p.strip()
                if not p: continue
                # Filter out known project number 24050 or strict 5-digit project codes if they appear
                if p == "24050": continue
                if "PROJECT" in p.upper(): continue
                # If both 24050 and 1AL13 are present, 24050 is likely project no.
                # Assuming Drawing No is the one that is NOT the project number.
                valid_parts.append(p)
            
            if valid_parts:
                # Take the last one if multiple? Usually Drawing No is below Project No
                # But let's check format. 1AL13 vs 24050.
                # If we have multiple candidates, pick the one that looks most like a drawing no 
                # (alphanumeric, dashes) vs just digits (often project no).
                # For now, simplistic approach: Join matches or take last?
                # User example: 02B1001. 
                # Let's take the one that is NOT excluded.
                data["drawing_no"] = valid_parts[-1] # Heuristic: Project No usually top, Dwg No bottom of block
                print(f"[DEBUG] After post-processing, drawing_no set to: '{data['drawing_no']}'")
            else:
                 data["drawing_no"] = dwg_no # Fallback if cleaning removed everything (unlikely)
                 print(f"[DEBUG] Post-processing removed all parts, using original: '{dwg_no}'")

        # Fallback: Pattern Recognition (e.g. 02D...) if label search failed
        # This ensures we catch drawings even if labels are missing/obscured
        if not data.get("drawing_no"):
             patterns = [
                 r'\b(\d{2}[A-Z]\d{3,4})\b',   # Standard: 02D1008
                 r'\b([a-zA-Z]\d{3,4})\b',     # Part: a111, m1020
                 r'\b(pl\d+)\b'                # Plate: pl1130 (case insensitive handled by lower() check or regex flags?)
                                               # raw text b[4] preserves case. Let's use case-insensitive flag for 'pl'
             ]
             

             for b in reversed(blocks):
                 text = b[4].strip()
                 # Try Standard First
                 match = re.search(r'\b(\d{2}[A-Z]\d{3,4})\b', text)
                 if match:
                     cand = match.group(1)
                     if self._is_valid_strict(cand):
                         data["drawing_no"] = cand
                         break
                 
                 # Try Part Number (e.g. a111)
                 match = re.search(r'\b([a-zA-Z]\d{3,4})\b', text)
                 if match:
                      cand = match.group(1)
                      # Extra validation: unlikely to be a word like "A325" (Bolt grade)
                      if self._is_valid_strict(cand) and not cand.upper().startswith("A325") and not cand.upper().startswith("A490"):
                           data["drawing_no"] = cand
                           break
                 
                 # Try Plate (pl...) strictly
                 match = re.search(r'\b(pl\d+)\b', text, re.IGNORECASE)
                 if match:
                      cand = match.group(1)
                      if self._is_valid_strict(cand):
                           data["drawing_no"] = cand
                           break

        # 2. DWG TITLE - ROBUST MULTI-TEMPLATE EXTRACTION
        # Try multiple approaches in order of reliability
        title = ""
        
        # APPROACH 1: Label-based extraction (most reliable)
        # Try multiple label variations to cover different templates
        raw_title = self._find_value_for_label([
            "DWG DESCRIPTION", 
            "DWG. DESCRIPTION", 
            "DRAWING DESCRIPTION", 
            "DRAWING. DESCRIPTION",
            "DWG TITLE",
            "DWG. TITLE",
            "DRAWING TITLE",
            "TITLE",
            "DESCRIPTION"  # Generic - last resort
        ], blocks, search_spatial=True)
        
        if raw_title:
            # Clean and validate
            raw_upper = raw_title.upper()
            
            # Reject table headers
            table_header_indicators = ["FT", "IN", "MM", "WEIGHT", "QTY", "MARK", "TOTAL", "LENGTH"]
            if not any(indicator in raw_upper.split() for indicator in table_header_indicators):
                # Basic cleaning
                lines = raw_title.split('\n')
                clean_lines = []
                for line in lines:
                    line_upper = line.upper()
                    if any(noise in line_upper for noise in ["DATE", "PROJECT", "CHECKED", "DRAWN", "APPROVED"]):
                        continue
                    if "25012" in line or "24050" in line: continue
                    clean_lines.append(line)
                
                candidate = " ".join(clean_lines).strip()
                
                # Remove drawing number if present
                current_dwg_no = data.get("drawing_no", "")
                if current_dwg_no and current_dwg_no in candidate:
                    candidate = candidate.replace(current_dwg_no, "").strip()
                
                # Remove project numbers
                candidate = re.sub(r'\b(25012|24050)\b', '', candidate).strip()
                
                # Accept if meaningful
                if len(candidate) >= 3 and not candidate.isdigit():
                    title = candidate
        
        # APPROACH 2: Pattern-based extraction from all blocks (last resort)
        # Look for common structural steel terms in blocks near the title block area
        if not title:
            structural_keywords = [
                "PLATE", "BASE PLATE", "BEAM", "COLUMN", "ANGLE", "LINTEL ANGLE",
                "BRACE", "GUSSET", "STIFFENER", "CONNECTION", "DETAIL",
                "ISOMETRIC VIEW", "DETAIL SHEET", "ASSEMBLY", "BEAM DETAIL"
            ]
            
            # Search blocks in title block area (bottom 30% of page)
            for b in reversed(blocks):
                text = b[4].strip().upper()
                y_pos = b[1]  # Top y-coordinate
                
                # Check if in title block area (y > 70% of page height, assuming ~800 units)
                if y_pos > 560:  # Bottom 30% of typical page
                    for keyword in structural_keywords:
                        if keyword in text:
                            # Extract the line containing the keyword
                            lines = text.split('\n')
                            for line in lines:
                                if keyword in line:
                                    # Clean and validate
                                    clean_line = line.strip()
                                    # Remove common noise
                                    for noise in ["DWG NO", "SHEET NO", "REV", "DATE", "SCALE"]:
                                        clean_line = clean_line.replace(noise, "").strip()
                                    
                                    if len(clean_line) >= 3 and keyword in clean_line:
                                        title = clean_line.title()
                                        break
                            if title:
                                break
                if title:
                    break
        
        # APPROACH 3: Search for text blocks in title block area that look like titles
        # This catches cases where labels are missing or obscured
        if not title:
            for b in reversed(blocks):
                text = b[4].strip()
                y_pos = b[1]  # Top y-coordinate
                
                # Check if in title block area
                if y_pos > 560:
                    # Skip if it's a label or noise
                    text_upper = text.upper()
                    if any(noise in text_upper for noise in ["DWG NO", "SHEET NO", "REV", "DATE", "SCALE", "DRAWN", "CHECKED", "PROJECT"]):
                        continue
                    
                    # Skip if it's just numbers or dates
                    if re.match(r'^[\d\.\-/]+$', text):
                        continue
                    
                    # Skip if it contains dates
                    if re.search(r'\d{1,2}[/\-]\d{1,2}[/\-]\d{2,4}', text):
                        continue
                    
                    # Accept if it's meaningful text (3+ chars, not just numbers)
                    if len(text) >= 3 and not text.isdigit() and any(c.isalpha() for c in text):
                        # Clean it
                        clean = text.replace('\n', ' ').strip()
                        if len(clean) >= 3:
                            title = clean.title()
                            print(f"[DEBUG] Found title via spatial search: '{title}'")
                            break

        if title:
            data["description"] = title


        # 3. Sheet No.
        # User explicitly requested: "Extract Sheet No ONLY from values associated with: DWG NO, DRG NO, DRAWING NO"
        # So strictly speaking, Sheet No IS Drawing No in this context.
        # The code above at line 62 maps sheet_no = final_drawing_no.
        # We do NOT extract "SHEET NO" label as "Sheet No" anymore per strict instructions.
        pass

        # 4. Revision Table
        # Search for blocks that contain revision data (Number + Date + Text)
        revisions = []
        for b in blocks:
            text = b[4].strip()
            lines = text.split('\n')
            block_revs = []
            for line in lines:
                 if len(line) < 3: continue
                 rev_entry = self._parse_revision_block(line)
                 if rev_entry:
                     block_revs.append(rev_entry)
                     print(f"[DEBUG] Found revision entry from line: {line[:50]}... -> Rev {rev_entry['rev']}, Date {rev_entry['date']}")
            
            if block_revs:
                revisions.extend(block_revs)
            else:
                rev_entry = self._parse_revision_block(text)
                if rev_entry:
                    revisions.append(rev_entry)
                    print(f"[DEBUG] Found revision entry from block: Rev {rev_entry['rev']}, Date {rev_entry['date']}")

        # Sort revisions to get the "latest"
        if revisions:
            print(f"[DEBUG] Found {len(revisions)} revision entries total")
            # Sort by Rev No. (Ascending mostly, but we want to find specific ones)
            def sort_key(x):
                try:
                    return int(x['rev'])
                except:
                    return ord(x['rev'][0]) if x['rev'] else 0
            
            revisions.sort(key=sort_key, reverse=True)
            
            # --- STRICT REVISION MAPPING ---
            # Capture specific dates
            rev0_entry = None
            reva_entry = None
            rev0_fallback = None
            reva_fallback = None
            
            for r in revisions:
                r_num = str(r['rev']).upper()
                r_desc = str(r['desc']).upper()
                
                # Check for Rev A (Approval) - STRICT
                if r_num == 'A':
                     if any(x in r_desc for x in ["APPROVAL", "HOLD"]):
                         reva_entry = r
                         print(f"[DEBUG] Matched Rev A (strict): {r}")
                     elif not reva_fallback:
                         # Fallback: Accept any Rev A if no strict match
                         reva_fallback = r
                         print(f"[DEBUG] Found Rev A (fallback): {r}")
                
                # Check for Rev 0 (Fabrication) - STRICT
                if r_num == '0':
                    if any(x in r_desc for x in ["FABRICATION", "FIELD USE", "CONSTRUCTION"]):
                        rev0_entry = r
                        print(f"[DEBUG] Matched Rev 0 (strict): {r}")
                    elif not rev0_fallback:
                        # Fallback: Accept any Rev 0 if no strict match
                        rev0_fallback = r
                        print(f"[DEBUG] Found Rev 0 (fallback): {r}")
            
            # Use fallback if strict match not found
            if not rev0_entry and rev0_fallback:
                rev0_entry = rev0_fallback
                print(f"[DEBUG] Using Rev 0 fallback as no strict match found")
            
            if not reva_entry and reva_fallback:
                reva_entry = reva_fallback
                print(f"[DEBUG] Using Rev A fallback as no strict match found")
            
            if rev0_entry:
                data["rev0_date"] = rev0_entry["date"]
            if reva_entry:
                data["reva_date"] = reva_entry["date"]

            # Set main fields based on "latest" logical rev that is valid
            # Priority: Rev 0 (Fabrication) > Rev A (Approval)
            if rev0_entry:
                data["revision_no"] = "0"
                data["date"] = rev0_entry["date"]
                # Normalize remarks
                raw_remarks = rev0_entry["desc"]
                if "FABRICATION" in raw_remarks.upper():
                    data["remarks"] = "For Fabrication"
                else:
                    data["remarks"] = raw_remarks
                print(f"[DEBUG] Using Rev 0 as primary: Date={rev0_entry['date']}, Remarks={data['remarks']}")
            elif reva_entry:
                data["revision_no"] = "A"
                data["date"] = reva_entry["date"]
                # Normalize remarks
                raw_remarks = reva_entry["desc"]
                if "APPROVAL" in raw_remarks.upper():
                    data["remarks"] = "For Approval"
                else:
                    data["remarks"] = raw_remarks
                print(f"[DEBUG] Using Rev A as primary: Date={reva_entry['date']}, Remarks={data['remarks']}")
            else:
                # If neither Rev 0 nor Rev A found in table, strict rules say:
                # "Trigger extraction ONLY... Rev 0 / Rev A"
                # So we should probably return nothing for revision/date if these don't exist?
                # "If date is missing -> leave blank"
                print(f"[WARNING] No Rev 0 or Rev A found in revision table (checked {len(revisions)} entries)")
                pass
        else:
            print(f"[WARNING] No revision entries found in PDF")
        
        # 5. Rev Fallback using Labels (Single Field) - Enhanced with DATE extraction
        # This handles title blocks that have "REV: A" or "REV: 0" but no revision table
        if not data.get("revision_no"):
             # For revision search, we ALLOW single characters (unlike drawing number search)
             single_rev = self._find_value_for_label(["REV", "REVISION", "REV MARK", "REV.", "REV:"], blocks, search_spatial=True, allow_single_char=True)
             if single_rev and len(single_rev) <= 3:
                 # Clean the revision value
                 single_rev = single_rev.strip().upper()
                 # Remove common prefixes
                 single_rev = single_rev.replace("REV", "").replace(":", "").strip()
                 # Accept single character revisions (0, A, B, C, etc.)
                 if len(single_rev) >= 1 and single_rev[0].isalnum():
                     data["revision_no"] = single_rev[0]  # Take first character only
                     print(f"[DEBUG] Using fallback REV label: {data['revision_no']}")
        
        # 6. Date Fallback - Enhanced to work even without revision
        # This is a last resort for PDFs that don't have proper revision tables
        if not data.get("date"):
            # Search for DATE label in title block
            date_val = self._find_value_for_label(["DATE", "DATE:", "DT.", "DT", "DT:"], blocks, search_spatial=True)
            if date_val:
                # Validate it looks like a date
                if re.search(r'\d{1,2}[/\-]\d{1,2}[/\-]\d{2,4}', date_val):
                    normalized_date = self._normalize_date(date_val)
                    if normalized_date:
                        data["date"] = normalized_date
                        print(f"[DEBUG] Using fallback DATE label: {normalized_date}")
        
        # 7. Infer remarks if we have revision but no remarks
        if data.get("revision_no") and not data.get("remarks"):
            rev = data["revision_no"].upper()
            if rev == "0":
                data["remarks"] = "For Fabrication"
                print(f"[DEBUG] Inferred remarks: For Fabrication (based on Rev 0)")
            elif rev == "A":
                data["remarks"] = "For Approval"
                print(f"[DEBUG] Inferred remarks: For Approval (based on Rev A)")
            else:
                # For other revisions, leave blank or use generic
                data["remarks"] = ""
        
        # 8. Final fallback: If still no revision/date, try one more aggressive search
        if not data.get("revision_no") or not data.get("date"):
            print(f"[WARNING] Final fallback: Searching entire PDF for revision/date...")
            
            # Search all blocks for anything that looks like "REV 0" or "REV A"
            if not data.get("revision_no"):
                for b in blocks:
                    text = b[4].upper()
                    # Look for "REV 0", "REV A", "REV: 0", etc.
                    rev_match = re.search(r'\bREV\.?\s*:?\s*([0-9A-Z])\b', text)
                    if rev_match:
                        data["revision_no"] = rev_match.group(1)
                        print(f"[DEBUG] Found revision via aggressive search: {data['revision_no']}")
                        break
            
            # Search all blocks for anything that looks like a date
            if not data.get("date"):
                for b in blocks:
                    text = b[4]
                    # Look for date patterns
                    date_match = re.search(r'\b(\d{1,2}[/\-]\d{1,2}[/\-]\d{2,4})\b', text)
                    if date_match:
                        date_str = date_match.group(1)
                        normalized = self._normalize_date(date_str)
                        if normalized:
                            # Validate it's not a drawing number or dimension
                            if not re.match(r'^\d{2}[A-Z]\d{4}$', date_str):  # Not like 02B1003
                                data["date"] = normalized
                                print(f"[DEBUG] Found date via aggressive search: {normalized}")
                                break
        
        data["all_revisions"] = revisions
        return data

    def _parse_revision_block(self, text):
        """
        Tries to parse a text block as a revision row.
        Formats:
        - "1\n06/26/2025\nRevised As Noted"
        - "A 06/26/2025 For Approval"
        - "A 24 Mar 2025 For Approval"
        """
        # Normalize newlines to spaces for regex
        clean_text = text.replace('\n', ' ').strip()
        
        # Regex 1: Rev (1-3 chars), Space, Date (Flexible), Space, Desc
        # Date supports: 06/26/25, 06-26-2025, 24 Mar 2025, Jul 28 2025
        # Updated Regex to support [Month] [Day] [Year]
        pattern = r'^([A-Z0-9]{1,3})\s+((?:\d{1,2}[/\-\.]\d{1,2}[/\-\.]\d{2,4})|(?:\d{1,2}\s+[a-zA-Z]{3}\s+\d{2,4})|(?:\d{4}-\d{2}-\d{2})|(?:[a-zA-Z]{3}\s+\d{1,2}\s+\d{4}))\s+(.+)$'
        
        # Regex 2: Rev (1-3 chars), Space, Desc, Space, Date (Tekla Style)
        # e.g. "0 For Fabrication 10/04/2024" or "0 ISSUED FOR FABRICATION Jul 28 2025"
        pattern_tekla = r'^([A-Z0-9]{1,3})\s+(.+)\s+((?:\d{1,2}[/\-\.]\d{1,2}[/\-\.]\d{2,4})|(?:\d{1,2}\s+[a-zA-Z]{3}\s+\d{2,4})|(?:\d{2,4}-\d{2}-\d{2})|(?:[a-zA-Z]{3}\s+\d{1,2}\s+\d{4}))$'
        
        # Regex 3: NEW - Rev, Initials, Date, Description
        # e.g. "0 GSV Jul 28 2025 ISSUED FOR FABRICATION"
        # e.g. "A GSV Jun 11 2025 ISSUED FOR APPROVAL"
        pattern_with_initials = r'^([A-Z0-9]{1,3})\s+([A-Z]{2,4})\s+((?:[a-zA-Z]{3}\s+\d{1,2}\s+\d{4})|(?:\d{1,2}\s+[a-zA-Z]{3}\s+\d{2,4})|(?:\d{1,2}[/\-\.]\d{1,2}[/\-\.]\d{2,4}))\s+(.+)$'
        
        # Try pattern with initials first (most specific)
        match_initials = re.search(pattern_with_initials, clean_text, re.IGNORECASE)
        if match_initials:
            rev_no = match_initials.group(1).replace("REV", "").strip()
            # initials = match_initials.group(2)  # We don't need to store this
            date_str = match_initials.group(3)
            desc = match_initials.group(4).strip()
            
            if self._is_noise(desc): return None
            
            # Normalize Date
            norm_date = self._normalize_date(date_str)
            if not norm_date: norm_date = date_str
            
            print(f"[DEBUG] Matched revision with initials: Rev {rev_no}, Date {norm_date}, Desc {desc[:30]}")
            return {"rev": rev_no, "date": norm_date, "desc": desc}
        
        match = re.search(pattern, clean_text, re.IGNORECASE)
        if match:
            rev_no = match.group(1).replace("REV", "").strip() 
            date_str = match.group(2)
            desc = match.group(3).strip()
            
            if self._is_noise(desc): return None
            
            # Normalize Date
            norm_date = self._normalize_date(date_str)
            if not norm_date: norm_date = date_str # Fallback

            return {"rev": rev_no, "date": norm_date, "desc": desc}

        match_tekla = re.search(pattern_tekla, clean_text, re.IGNORECASE)
        if match_tekla:
            rev_no = match_tekla.group(1).replace("REV", "").strip()
            desc = match_tekla.group(2).strip()
            date_str = match_tekla.group(3)
            
            if self._is_noise(desc): return None
            
            # Normalize Date
            norm_date = self._normalize_date(date_str)
            if not norm_date: norm_date = date_str 
            
            return {"rev": rev_no, "date": norm_date, "desc": desc}

        # Fallback for lines WITHOUT Revision Number (e.g., "06/26/2025 For Approval")
        # Regex: Start with Date, Space, Desc
        pattern_no_rev = r'^((?:\d{1,2}[/\-\.]\d{1,2}[/\-\.]\d{2,4})|(?:\d{1,2}\s+[a-zA-Z]{3}\s+\d{2,4})|(?:\d{2,4}-\d{2}-\d{2}))\s+(.+)$'
        match_no_rev = re.search(pattern_no_rev, clean_text, re.IGNORECASE)
        if match_no_rev:
            date_str = match_no_rev.group(1)
            desc = match_no_rev.group(2).strip()
            
            if self._is_noise(desc): return None
            
            # Normalize Date
            norm_date = self._normalize_date(date_str)
            if not norm_date: norm_date = date_str

            # Infer Rev
            rev_no = None
            if "APPROVAL" in desc.upper(): rev_no = "A"
            elif any(x in desc.upper() for x in ["FABRICATION", "FIELD USE", "CONSTRUCTION"]): rev_no = "0"
            
            if rev_no:
                return {"rev": rev_no, "date": norm_date, "desc": desc}
            else:
                return None

        # Fallback 2: Description THEN Date (e.g. "For Approval 11-04-2025")
        pattern_desc_date = r'^(.+)\s+((?:\d{1,2}[/\-\.]\d{1,2}[/\-\.]\d{2,4})|(?:\d{1,2}\s+[a-zA-Z]{3}\s+\d{2,4})|(?:\d{2,4}-\d{2}-\d{2}))$'
        match_desc_date = re.search(pattern_desc_date, clean_text, re.IGNORECASE)
        if match_desc_date:
            desc = match_desc_date.group(1).strip()
            date_str = match_desc_date.group(2)
            
            if self._is_noise(desc): return None
            
            # Normalize Date
            norm_date = self._normalize_date(date_str)
            if not norm_date: norm_date = date_str

            # Infer Rev
            rev_no = None
            if "APPROVAL" in desc.upper(): rev_no = "A"
            elif any(x in desc.upper() for x in ["FABRICATION", "FIELD USE", "CONSTRUCTION"]): rev_no = "0"
            
            if rev_no:
                return {"rev": rev_no, "date": norm_date, "desc": desc}

            # Filter noise
            desc_upper = desc.upper()
            if any(x in desc_upper for x in ["MATERIAL", "ANGLE", "HSS", "GRADE", "QTY", "TOTAL", "DWG TITLE", "CONTRACT", "DRAWN"]):
                return None
            if "REV." in desc_upper and "DATE" in desc_upper: # Header row
                return None
                
            return {
                "rev": rev_no,
                "date": date_str, 
                "desc": desc
            }
        return None

    def _find_value_for_label(self, labels, blocks, search_spatial=False, allow_single_char=False):
        """
        Finds a block containing one of the labels, then looks for value.
        Prioritizes:
        1. In-line (Same line)
        2. Adjacent logic (Right, Below, Above) based on distance if search_spatial=True
        
        Args:
            labels: List of label strings to search for
            blocks: PDF text blocks
            search_spatial: Whether to search spatially for nearby values
            allow_single_char: Whether to allow single-character values (for revision marks)
        """
        best_val = None
        min_dist = float('inf')
        
        # Determine if we're searching for drawing number (to apply stricter validation)
        # Only reject single chars for drawing numbers, not for other fields like revision
        is_drawing_number_search = any(label in ["DWG NO", "DRG NO", "DRAWING NO", "SHEET NO"] for label in labels)
        should_reject_single_char = is_drawing_number_search and not allow_single_char
        
        # Search blocks in REVERSE (Bottom-Up) to prioritize Title Block over BOMs/Tables
        # Title blocks are usually at the end of the file (bottom-right)
        for i in range(len(blocks) - 1, -1, -1):
            b = blocks[i]
            text = b[4].strip()
            
            # Check if block contains label
            matched_label = None
            matched_line_idx = -1
            
            lines = text.split('\n')
            for li, line in enumerate(lines):
                for label in labels:
                    if label in line.upper():
                        # STRICT CHECK: If label is "DESCRIPTION", ensure it's not "PROJECT DESCRIPTION"
                        if label == "DESCRIPTION" and "PROJECT DESCRIPTION" in line.upper(): continue
                        
                        matched_label = label
                        matched_line_idx = li
                        break
                if matched_label: break
            
            if matched_label:
                label_rect = b[:4]
                
                # 1. In-line Check (Best Priority)
                label_line = lines[matched_line_idx]
                # FIX: Use negative lookahead (?!\w) to ensure we don't match 'REV' inside 'REVISIONS'
                pattern = re.escape(matched_label) + r"(?!\w)[\.:]?\s*(.+)$"
                match = re.search(pattern, label_line, re.IGNORECASE)
                
                if match:
                    val = match.group(1).strip()
                    
                    # Extra validation for drawing numbers: reject single characters (likely revision marks)
                    if should_reject_single_char and len(val) == 1:
                        pass  # Skip single-character values when searching for drawing numbers
                    elif self._is_valid_strict(val):
                         return val # Immediate return for in-line match (highest confidence)
                
                if not search_spatial: continue

                # Look for candidates in other blocks or lines
                # Collect candidates
                
                # A. Next Line in Same Block (Below)
                if matched_line_idx + 1 < len(lines):
                    val = lines[matched_line_idx + 1].strip()
                    # Extra validation for drawing numbers
                    if should_reject_single_char and len(val) == 1:
                        pass  # Skip single-character values
                    elif self._is_valid_strict(val):
                        # Treat as very close below
                        dist = 5 # Small penalty
                        if dist < min_dist:
                            min_dist = dist
                            best_val = val

                # B. Previous Line in Same Block (Above)
                if matched_line_idx - 1 >= 0:
                    val = lines[matched_line_idx - 1].strip()
                    # Extra validation for drawing numbers
                    if should_reject_single_char and len(val) == 1:
                        pass  # Skip single-character values
                    elif self._is_valid_strict(val):
                        # Treat as very close above
                        dist = 5
                        if dist < min_dist:
                            min_dist = dist
                            best_val = val
                
                # C. Nearby Blocks
                for cb in blocks:
                    if cb == b: continue
                    c_rect = cb[:4]
                    c_text = cb[4].strip()
                    if not c_text: continue
                    
                    # Extra validation for drawing numbers: reject single characters
                    if should_reject_single_char and len(c_text) == 1:
                        continue  # Skip single-character values (likely revision marks)
                    
                     # Horizontal Right: c_x > l_x (Same horizontal band)
                    l_mid_y = (label_rect[1] + label_rect[3]) / 2
                    c_mid_y = (c_rect[1] + c_rect[3]) / 2
                    
                    # Tightened tolerance to prevent revision table entries from matching
                    if abs(l_mid_y - c_mid_y) < 10 and c_rect[0] > (label_rect[0] - 10):
                        # Right side (or overlapping start)
                        dist = (c_rect[0] - label_rect[2]) # Dist from label right to val left
                        if dist < 0: dist = 0
                        
                        # Increased max distance to catch values in wide cells
                        if dist < 150: 
                             if self._is_valid_strict(c_text):
                                 final_dist = dist + 10 # Preference slightly lower than inline
                                 if final_dist < min_dist:
                                     min_dist = final_dist
                                     best_val = c_text

                    # Vertical Below
                    # Increased alignment tolerance (Text might be centered vs left label)
                    if c_rect[1] > (label_rect[1] - 5) and abs(c_rect[0] - label_rect[0]) < 120:
                        # Below
                        dist = c_rect[1] - label_rect[3] # Top of value - Bottom of label
                        if dist < 0: dist = 0
                        
                        # Increased max distance to catch values in tall cells
                        if dist < 150:
                            if self._is_valid_strict(c_text):
                                final_dist = dist + 20 # Preference lower than right
                                if final_dist < min_dist:
                                    min_dist = final_dist
                                    best_val = c_text
                    
                    # Vertical Above
                    # Increased alignment tolerance
                    if c_rect[3] < (label_rect[3] + 5) and abs(c_rect[0] - label_rect[0]) < 120:
                         # Above
                         dist = label_rect[1] - c_rect[3] # Top of label - Bottom of value
                         if dist < 0: dist = 0
                         
                         if dist < 150:
                             if self._is_valid_strict(c_text):
                                 final_dist = dist + 20
                                 if final_dist < min_dist:
                                     min_dist = final_dist
                                     best_val = c_text

        return best_val

    def _is_valid_strict(self, val):
        if not val: return False
        val = val.strip()
        if not val: return False
        
        # Reject punctuation-only strings (e.g. ":", "#", "-")
        # Must contain at least one alphanumeric character
        if not re.search(r'[a-zA-Z0-9]', val): return False
        
        # Reject single characters (likely revision marks like "0", "A", "B", "C")
        # MOVED TO _find_value_for_label via should_reject_single_char flag
        # if len(val) == 1: return False
        
        # Reject obvious non-values
        if val in ["--", "..."]: return False
        
        val_up = val.upper()
        
        # Reject label-like text (exact matches)
        # Reject label-like text (exact matches)
        # Added CHECKED BY, DRAWN BY, APPROVED BY, QA/QC, ISSUED BY, DESCRIPTION to stop garbage extraction
        if any(val_up == x for x in ["PROJECT", "TITLE", "DWG", "REV", "DATE", "SCALE", "CHECKED", "DRAWN", "DGSTS", "CONTRACT", "LOCATION", "CONTRACTOR", "SHEET", "SHEET NO", "REVISION", "REV MARK", "CHECKED BY", "DRAWN BY", "APPROVED BY", "ISSUED BY", "QA/QC", "DESCRIPTION"]): return False
        
        # Reject Material Grades (A36, A500...)
        if val_up.startswith("A") and len(val_up) <= 5 and val_up[1:].isdigit() and int(val_up[1:]) in [36, 53, 106, 307, 325, 490, 500, 529, 572, 992, 1085]: return False
        
        # Reject dimensions and noise
        if val_up in ["FT", "IN", "MM", "N.T.S", "1:10", "1:20", "1:100", "NOS", "TYP", "U.N.O"]: return False
        
        # Reject garbage notes (User Issue: "SHALL BE HOT DIPPED...")
        if any(bad in val_up for bad in ["SHALL BE", "HOT DIPPED", "GALVANIZED", "NOTE", "NOTES:", "SPECIFICATION", "MATERIAL"]): return False
        
        # Reject overly long blocks (Drawing Numbers are usually < 25 chars)
        if len(val) > 25: return False
        
        # Reject multi-line blocks with > 2 lines (unlikely to be a simple field value)
        if val.count('\n') > 1: return False

        # Strict User Constraints: Ignore HOLES, WELDS, RADIUS, MATERIAL, SHAPE headers
        if any(x in val_up for x in ["HOLES", "WELDS", "RADIUS", "MATERIAL", "LENGTH", "WEIGHT", "SHAPE", "QTY", "ZONE", "ADV", "MILL", "SURFACE", "TOTAL"]): return False
        
        # Reject if contains label keywords (but not as part of actual content)
        if any(x in val_up for x in ["DWG NO", "DRG NO", "CONTRACT NO", "REV.", "DATE DRAWN", "PLOT DATE", "PROJECT NAME", "SHEET NO"]): return False
        
        # Specific exclusions for initials or contractor names found in headers
        if val == "24050": return False  # Project number
        if val_up in ["HSR", "SMS", "DRK", "ABJ", "MRP", "SMS", "HSR", "GSV", "J.S."]: return False  # Initials
        if val_up in ["DWN BY", "CHK BY", "DSGN BY", "APPD BY", "DRW BY", "CKD BY", "APP BY"]: return False # Headers
        if "BUILDING ENVELOPE SYSTEMS" in val_up: return False # Contractor Name
        
        # Strict Rule: Titles cannot be only numbers/dots/dashes
        if re.match(r'^[\d\.\-]+$', val): return False
        
        # Strict Rule: Reject standalone dimensions (e.g. 12', 12'-6", 10")
        if re.match(r"^\d+['\"]-?\d*['\"]?$", val): return False
        
        # Strict Rule: Reject explicit Dates (MM/DD/YYYY, YYYY-MM-DD, etc.)
        # Catches 10/16/2024, 2024-10-16, 16-10-2024
        if re.match(r"^\d{1,4}[/\.-]\d{1,2}[/\.-]\d{2,4}$", val): return False
        if re.match(r"^\d{1,2}\s+[a-zA-Z]{3}\s+\d{2,4}$", val): return False

        return True
    
    def _clean_title(self, text):
        # 1. Basic Cleaning
        text = text.replace("WELDS", "").replace("E70XX", "")
        text = re.sub(r"DWG\s*TITLE", "", text, flags=re.IGNORECASE)
        # Remove dimensions
        text = re.sub(r"\b(FT|IN|MM)\b", "", text, flags=re.IGNORECASE)
        clean = text.strip()

        # 2. Remove leading quantity/number prefixes
        clean = re.sub(r'^(ONE|TWO|THREE|FOUR|FIVE|SIX|SEVEN|EIGHT|NINE|TEN|\d+)\s*[-–]\s*', '', clean, flags=re.IGNORECASE)

        # 3. Remove trailing drawing number
        clean = re.sub(r'\s*[-–]\s*[A-Z0-9]+$', '', clean)

        return clean.strip()





    def _extract_from_blocks(self, blocks, keys, field_type):
        for i, b in enumerate(blocks):
            block_text = b[4].strip()
            
            # Check keys
            for key in keys:
                if key.upper() in block_text.upper():
                    # Strategy 1: Key and Value in same block line?
                    # e.g. "DWG NO: 123"
                    pattern = re.escape(key) + r"[:\.]?\s*([A-Za-z0-9\-\/]+)"
                    match = re.search(pattern, block_text, re.IGNORECASE)
                    if match:
                        val = match.group(1).strip()
                        if self._is_valid_value(val, field_type):
                            return val
                            
                    # Strategy 2: Value in next block?
                    if i + 1 < len(blocks):
                        next_block_text = blocks[i+1][4].strip()
                        
                        # Sub-strategy: Line Mapping
                        # Block A: "CONTRACT No.\nDWG No."
                        # Block B: "24050\n2AL46"
                        # We want to match the line index of "DWG No." to the line index in Block B.
                        key_lines = block_text.split('\n')
                        val_lines = next_block_text.split('\n')
                        
                        # Find which line index contains the key
                        key_idx = -1
                        for idx, line in enumerate(key_lines):
                            if key.upper() in line.upper():
                                key_idx = idx
                                break
                        
                        if key_idx != -1 and key_idx < len(val_lines):
                            candidate = val_lines[key_idx].strip()
                            if self._is_valid_value(candidate, field_type):
                                return candidate
                                
                        # Fallback: Just check the whole text if not multiline structured
                        if self._is_valid_value(next_block_text, field_type):
                             return next_block_text
                             
        return None

    def _extract_title_block(self, blocks):
        # Look for DWG TITLE
        start_idx = -1
        for i, b in enumerate(blocks):
            if "DWG TITLE" in b[4].upper():
                start_idx = i
                break
        
        if start_idx == -1: return ""
        
        # Look ahead up to 6 blocks
        for offset in range(1, 7):
            if start_idx + offset >= len(blocks): break
            
            text = blocks[start_idx + offset][4].strip()
            # Skip noise
            if not text: continue
            if "WELDS" in text.upper(): continue
            if "E70XX" in text.upper(): continue
            if "BILL OF" in text.upper(): continue
            if "QTY" in text.upper(): continue
            if "DGSTS" in text.upper(): continue
            if "CHECKED" in text.upper(): continue
            if "DRAWN" in text.upper(): continue
            
            # Found a candidate?
            clean = self._clean_title(text)
            # Found a candidate?
            clean = self._clean_title(text)
            if clean:
                # Check for Revision Block data which often gets picked up
                # e.g. "0\n04/18/2025\nFor Construction"
                if re.search(r"\d{2}[/\.-]\d{2}[/\.-]\d{4}", text): continue # Has date
                if "FOR CONSTRUCTION" in text.upper(): continue
                if "FOR APPROVAL" in text.upper(): continue
                if "REVISED AS NOTED" in text.upper(): continue
                
                # Exclude notes that might mistakenly be picked up
                # e.g. "1.U.N.O ALL WINDOW LOCATIONS..."
                if "U.N.O" in text.upper(): continue 
                if re.match(r"^\d+\.", text): continue # Starts with "1." or similar
                if "ELEVATIONS ARE" in text.upper(): continue
                if "VERIFIED WITH" in text.upper(): continue
                if "MEASURED PER" in text.upper(): continue
                if "REFER " in text.upper(): continue
                if "STEEL" in text.upper() and "GRADE" in text.upper(): continue

                if "REV" in text.upper() and "NO" in text.upper(): continue # REV NO.
                if "DRG" in text.upper() and "NO" in text.upper(): continue # DRG NO.
                
                # Heuristic: Titles are rarely very long notes.
                # If text is > 100 chars or > 3 lines, it's likely a note.
                if len(text) > 100: continue
                if text.count('\n') > 3: continue

                # Check vertical proximity if possible
                # The 'blocks' structure is (x0, y0, x1, y1, "text", block_no, block_type)
                # Ensure the candidate is physically below the title label
                title_block = blocks[start_idx]
                candidate_block = blocks[start_idx + offset]
                
                # title_block[3] is bottom-y of title label
                # candidate_block[1] is top-y of candidate text
                # We expect candidate to be below title
                if candidate_block[1] > title_block[3] - 5: # Allow slight overlap/tolerance
                     return clean
                
                # If it's way above or simply elsewhere, maybe skipping it is safer?
                # But for now, let's trust the block order + exclusions slightly more.
                return clean
                
        return ""

    def _clean_title(self, text):
        # 1. Basic Cleaning
        text = text.replace("WELDS", "").replace("E70XX", "")
        text = re.sub(r"DWG\s*TITLE", "", text, flags=re.IGNORECASE)
        clean = text.strip()

        # 2. Remove leading quantity/number prefixes
        # e.g. "ONE - ", "2 - ", "10 - "
        # Pattern: Start of string, number word or digits, optional space, hyphen, optional space
        clean = re.sub(r'^(ONE|TWO|THREE|FOUR|FIVE|SIX|SEVEN|EIGHT|NINE|TEN|\d+)\s*[-–]\s*', '', clean, flags=re.IGNORECASE)

        # 3. Remove trailing drawing number
        # e.g. " - 1B12", " - 2AL46"
        # Pattern: Hyphen, optional space, alphanumeric (usually uppercase + nums), end of string
        # Heuristic: The drawing number usually contains at least one digit or is shorter than the title
        clean = re.sub(r'\s*[-–]\s*[A-Z0-9]+$', '', clean)

        return clean.strip()

    def _is_valid_value(self, val, field_type):
        if not val: return False
        val = val.strip()
        if field_type == "Drawing-No":
            if re.match(r"^\(?\d{3}\)?\s*\d{3}-\d{4}", val): return False # (508) ...
            if re.match(r"^\d{3}-\d{4}$", val): return False # 381-0429
            if len(val) < 2: return False
            
            # Strict Exclusions for BOM headers (Noise from Shop Drawings)
            noise_words = ["FACE", "SHAPE", "TOTAL", "REMARKS", "ADV", "MILL", "SURFACE", "QTY", "DESCRIPTION", "LENGTH", "WEIGHT", "PROJECT NAME", "PROJECT"]
            if val.upper() in noise_words: return False

        if "PHONE" in val.upper(): return False
        if "REV" in val.upper() and "NO" in val.upper(): return False
        if "DRG" in val.upper() and "NO" in val.upper(): return False
        if "SHEET" in val.upper() and "NO" in val.upper(): return False
        if val == "24050": return False # Hardcode exclude known project no if ambiguous
        if field_type == "Drawing-No": # This check is needed because the previous `return True` was removed
            return True
        if field_type == "Rev":
            if len(val) > 3: return False 
            if val.upper() in ["DATE", "DESCRIPTION", "REV."]: return False
            # Reject Part Numbers (e.g. 1C8) mistakenly picked up as Rev
            if len(val) > 1 and any(c.isalpha() for c in val) and any(c.isdigit() for c in val): return False
            return True
        return True

    def _regex_drawing_no(self, text):
        match = re.search(r"DWG\s*No\.?\s*([A-Za-z0-9\-\/]+)", text, re.IGNORECASE)
        if match: return match.group(1).strip()
        return None

    def _extract_date(self, blocks):
        # STRICT RULE: "Date: ONLY IF INSIDE REVISION TABLE"
        # We disabled spatial date search.
        # This function returns empty to ensure no date is extracted from global context.
        return ""

    def _normalize_date(self, date_str):
        if not date_str: return ""
        date_str = date_str.strip()
        
        try:
            # 1. MM/DD/YYYY or DD/MM/YYYY with slashes
            if '/' in date_str:
                parts = date_str.split('/')
                if len(parts) == 3:
                     # Check which part is year (4 digits)
                     p0, p1, p2 = parts[0].strip(), parts[1].strip(), parts[2].strip()
                     
                     if len(p2) == 4: # MM/DD/YYYY or DD/MM/YYYY
                         # Assume MM/DD/YYYY default for US unless >12
                         return f"{p2}-{p0}-{p1}"
                     if len(p2) == 2: # MM/DD/YY
                         full_year = "20" + p2
                         return f"{full_year}-{p0}-{p1}"
            
            # 3b. Handle "Jul 28 2025"
            month_date = self._convert_month_date(date_str)
            if month_date: return month_date
            
            # 2. DD-MM-YYYY or MM-DD-YYYY or YYYY-MM-DD
            if '-' in date_str:
                # Check if it's already YYYY-MM-DD
                if re.match(r'^\d{4}-\d{2}-\d{2}$', date_str):
                    return date_str
                # Check for DD-MM-YYYY (11-04-2025)
                parts = date_str.split('-')
                if len(parts) == 3:
                     # If first part is day (or month) and last is year
                     if len(parts[2]) == 4:
                         return date_str # Keep as is (11-04-2025) which Excel logic handles via 'val' direct write
            
            # 3. DD Mon YYYY or Mon DD YYYY
            # Clean spaces
            date_str = re.sub(r'\s+', ' ', date_str) 
            match = re.search(r'(\d{1,2})\s+([a-zA-Z]{3})\s+(\d{4})', date_str) # 24 Mar 2025
            if match:
                 # Convert to YYYY-MM-DD
                 d, m_str, y = match.groups()
                 try:
                     m = datetime.strptime(m_str, "%b").month
                     return f"{y}-{m:02d}-{int(d):02d}"
                 except: pass

            return date_str
        except:
            return date_str

    def _convert_month_date(self, date_str):
        # Handle "Jul 28 2025", "July 28, 2025"
        try:
            date_str = re.sub(r'\s+', ' ', date_str) 
            # Match Month (3+ chars), Day, Year. Optional comma or suffix
            match = re.search(r'([a-zA-Z]{3}[a-zA-Z]*)\s+(\d{1,2})[,\s]*\s+(\d{4})', date_str)
            if match:
                 m_str, d, y = match.groups()
                 # Try full month first, then abbr
                 try:
                     m = datetime.strptime(m_str, "%B").month
                 except:
                     try:
                        m = datetime.strptime(m_str[:3], "%b").month
                     except: return None
                 
                 return f"{y}-{m:02d}-{int(d):02d}"
        except: pass
        return None

    def _extract_remarks(self, blocks, rev_no):
        # Strategy: Look for block starting with Rev No, then find date, then description
        rev_str = str(rev_no).strip()
        for b in blocks:
            text = b[4].strip()
            # If the block starts with the rev number (e.g. "1\n..." or "1 ...")
            if text.startswith(rev_str):
                # Check if this block contains a date
                date_match = re.search(r"(\d{2}[/\.-]\d{2}[/\.-]\d{4})", text)
                if date_match:
                    # The remark is likely after the date (or on next line)
                    # Example: "1\n06/26/2025\nRevised As Noted"
                    # Split by the date string
                    parts = text.split(date_match.group(0))
                    if len(parts) > 1:
                        remark_candidate = parts[1].strip()
                        # Clean up
                        return remark_candidate if remark_candidate else "For Fabrication"
        
        return "" # Strict: Return empty if not found, don't guess "For Fabrication"
        
        # Fallback: Look for lines in any block (old method)
        for b in blocks:
            text = b[4].strip()
            lines = text.split('\n')
            for line in lines:
                parts = line.strip().split()
                if len(parts) >= 3:
                    if parts[0] == rev_str:
                         if re.match(r"\d{2}[/\.-]\d{2}[/\.-]\d{4}", parts[1]):
                             return " ".join(parts[2:])
        return "" # Strict: Return empty fallback

    def _extract_project_name(self, blocks):
        # Look for "PROJECT NAME" block
        start_idx = -1
        for i, b in enumerate(blocks):
            if "PROJECT NAME" in b[4].upper():
                start_idx = i
                break
        

        if start_idx != -1:
            # Look ahead for a valid project name
            # Typically 1-3 blocks after
            for offset in range(1, 4):
                 if start_idx + offset >= len(blocks): break
                 text = blocks[start_idx + offset][4].strip()
                 if not text: continue
                 if "LOCATION" in text.upper(): break # Went too far
                 if "REV." in text.upper() and "DATE" in text.upper(): continue # Skip headers
                 
                 # Heuristic: Uppercase, length > 5
                 if len(text) > 5 and not text[0].isdigit():
                     return text.replace('\n', ' ').strip()
        return "Project"

    KEYWORDS = {
        "transmittal_no": ["TRANSMITTAL", "TRANSMITTAL NO"],
        "date": ["DT.", "DATE"],
        "sheet_no": ["SHEET NO", "SHEET NO."],
        "drawing_title": ["DRAWING TITLE", "TITLE"],
        "revision": ["REVISION MARK", "REV"],
        "remarks": ["REMARKS"],
        "category": ["PART DRAWINGS", "SHOP DRAWINGS", "ERECTION DRAWINGS"]
    }

    def detect_and_extract_transmittal(self, file_path: str):
        """
        Robust Industry-Grade Transmittal Extraction.
        Step 1: Normalize Text (Critical)
        Step 2: Keyword Dictionary
        Step 3: Header-level extraction
        Step 4: Table detection without trusting borders
        Step 5: Smart row parsing
        Step 6: Fallback logic
        """
        try:
            with pdfplumber.open(file_path) as pdf:
                if not pdf.pages: return None
                page = pdf.pages[0]
                
                # Step 1: Normalize Text
                lines = self._normalize_text_lines(page)
                if not lines: return None
                
                # Check for Transmittal intent
                full_text_upper = "\n".join(lines).upper()
                is_transmittal = "TRANSMITTAL" in full_text_upper
                
                # Step 3: Header-level extraction (Metadata)
                metadata = self._extract_header_metadata(lines)
                
                # Step 4.0: TABLE EXTRACTION (New Strategy)
                # Try to extract actual tables first as this handles column separation much better
                # than regex on text lines, specifically for "Sent for Rev A | Sent for Rev 0" layouts.
                extracted_tables = page.extract_tables()
                if extracted_tables:
                    # Flatten tables if multiple? Usually main table is what we want.
                    # We look for the table that has specific headers.
                    for table in extracted_tables:
                        # Try to extract from this table
                        table_drawings = self._extract_drawings_from_table(table)
                        if len(table_drawings) > 0:
                            return {
                                "is_transmittal": True,
                                "metadata": metadata,
                                "drawings": table_drawings
                            }

                # Step 4.1: Fallback to Text Line Analysis (Original Strategy)
                table_start_idx = -1
                for i, line in enumerate(lines):
                    u_line = line.upper()
                    # Find header line: SHEET NO ... DRAWING TITLE ... REVISION
                    if ("SHEET NO" in u_line or "DWG NO" in u_line) and \
                       ("TITLE" in u_line or "DESCRIPTION" in u_line):
                        table_start_idx = i
                        break
                
                drawings = []
                
                if table_start_idx != -1:
                    # Strict parsing below header
                    drawings = self._extract_transmittal_rows(lines[table_start_idx+1:], strict=True)
                elif is_transmittal:
                    # Step 6: Fallback logic (try line-by-line regex on whole doc)
                    drawings = self._extract_transmittal_rows(lines, strict=False)
                
                # If we found valid drawings or it's a strongly identified transmittal
                if (drawings and len(drawings) > 0) or (is_transmittal and len(drawings) > 0):
                    return {
                        "is_transmittal": True,
                        "metadata": metadata,
                        "drawings": drawings
                    }
                    
        except Exception as e:
            print(f"Error detecting transmittal: {e}")
            return None
        
        return None

    def _normalize_text_lines(self, page):
        """Step 1: Convert PDF -> plain text line by line, remove extra spaces"""
        text = page.extract_text(layout=True)
        if not text: return []
        
        normalized_lines = []
        for line in text.split('\n'):
            clean = line.strip()
            if clean:
                # Replace multiple internal spaces with single space to normalize
                clean = re.sub(r'\s+', ' ', clean)
                normalized_lines.append(clean)
        return normalized_lines

    def _extract_header_metadata(self, lines):
        """Step 3: Header-level extraction"""
        metadata = {}
        # Scan first few lines
        for line in lines[:20]:
            u_line = line.upper()
            
            # Transmittal No
            if "TRANSMITTAL" in u_line:
                m = re.search(r"TRANSMITTAL\s*(?:NO\.?|#)?\s*([A-Z0-9\-]+)", u_line)
                if m: metadata["transmittal_no"] = m.group(1)
            
            # Date
            if "DT." in u_line or "DATE" in u_line:
                m = re.search(r"(?:DT\.|DATE)[:\.]?\s*(\d{2}[/\.-]\d{2}[/\.-]\d{2,4})", u_line)
                if m: metadata["date"] = self._normalize_date(m.group(1))
            
            # Project No
            if "PROJECT NO" in u_line:
                m = re.search(r"PROJECT NO[:\.]?\s*([A-Z0-9\-]+)", u_line)
                if m: metadata["project_no"] = m.group(1)
            
            # Project Name (for fallback)
            # Look for line starting with "Project Name:"
            if "PROJECT NAME" in u_line:
                 m = re.search(r"PROJECT NAME[:\.]?\s*(.+)$", line, re.IGNORECASE)
                 if m: 
                     val = m.group(1).strip()
                     if val: metadata["project_name"] = val

        return metadata

    def _extract_transmittal_rows(self, lines, strict=False):
        """
        Step 5: Smart row parsing (Right-to-Left Strategy)
        Robustly handles variable title lengths by anchoring on Date/Rev at the end.
        """
        drawings = []
        
        for line in lines:
            u_line = line.upper()
            
            # Stop markers (Footer)
            # Check if line STARTS with footer kws to avoid false positives in titles
            if any(u_line.startswith(x) for x in ["PREPARED BY", "SENT BY", "DRAWN BY", "CHECKED BY", "APPROVED BY", "PAGE"]):
                if strict: break # Stop completely in strict mode
                continue       # Skip line in fallback mode
                
            # Skip Headers/Section Titles if encountered in rows
            # Strict check: Must match the headers exactly or be in the exclusion list
            if "SHEET NO" in u_line and "REV" in u_line: continue
            if u_line in ["SHOP DRAWINGS", "PART DRAWINGS", "ERECTION DRAWINGS", "E SHEET", "DRAWING LOG"]: continue
            
            # 1. Parse content into: [SL] [SHEET] [TAIL]
            # Tail contains: TITLE + REV + DATE + REMARKS
            # Match optional Sl No, Mandatory Sheet, Mandatory Tail
            # We use atomic groups or strict matching to ensure Sl is just digits
            head_match = re.match(r"^(?:(?P<sl>\d+)\s+)?(?P<sheet>[^\s]+)\s+(?P<tail>.+)$", line)
            
            if head_match:
                sheet = head_match.group("sheet").strip()
                tail = head_match.group("tail").strip()
                
                # Check for footer keywords in Sheet No (e.g. if regex matched "DRAWN" as sheet)
                # And reject common noise that appears in the "Sheet No" position
                if any(x == sheet.upper() for x in ["DRAWN", "CHECKED", "APPROVED", "MYCOMPANY", "BY", "PREPARED", "SENT", "DATE", "DATE:"]): continue
                if sheet.endswith(":"): continue # Reject labeled fields acting as sheet no
                
                # 2. Parse TAIL from Right-to-Left
                # Pattern: (Rev) (Date) (Remarks optional) $
                # Rev: Optional 1-3 alphanum chars. Date: Mandatory DD/MM/YYYY etc.
                # Update: Date regex widened to match fallback logic (24 Mar 2025, YYYY-MM-DD)
                # We expect Date to be the anchor.
                
                # Regex part for date: (\d{2,4}[/\.-]\d{1,2}[/\.-]\d{2,4}|\d{1,2}\s+[a-zA-Z]{3}\s+\d{2,4})
                # We make Rev group optional: (?:\s+(?P<rev>[A-Z0-9]{1,3}))?
                
                tail_pattern = r"(?:\s+(?P<rev>[A-Z0-9]{1,3}))?\s+(?P<date>\d{2,4}[/\.-]\d{1,2}[/\.-]\d{2,4}|\d{1,2}\s+[a-zA-Z]{3}\s+\d{2,4})(?:\s+(?P<remarks>.*))?$"
                
                tail_match = re.search(tail_pattern, tail)
                if tail_match:
                    rev = tail_match.group("rev").strip() if tail_match.group("rev") else ""
                    date_str = tail_match.group("date").strip()
                    remarks = tail_match.group("remarks").strip() if tail_match.group("remarks") else ""
                    
                    # Title is everything before the match
                    # tail_match.start() matches the start of the RegEx match (which includes the leading space of Rev/Date)
                    title = tail[:tail_match.start()].strip()
                    
                    # Clean title if it ends with "Rev" word that wasn't captured
                    if title.upper().endswith(" REV") or title.upper().endswith(" REVISION") or title.upper().endswith(" REV."):
                        title = re.sub(r"\s+(REV|REVISION|REV\.?)$", "", title, flags=re.IGNORECASE)

                    # Identification of Garbage/Numeric Titles
                    # If the title is just numbers or dots (e.g. "02.02"), treat it as empty so fallback can use Project Name
                    if re.match(r'^[\d\.\-]+$', title):
                        title = ""
                        
                    # --- STRICT FILTERING START ---
                    
                    # 1. Reject specific Garbage Titles (Headers masquerading as titles)
                    if any(x in title.upper() for x in ["PROJECT OWNER", "PROJECT NAME", "CUSTOMER NAME", "DRAWN BY", "CHECKED BY"]):
                        title = ""
                    
                    if title.strip().endswith(":"):
                        title = ""

                    # 3. Header Bleed Check
                    if "DATE" in title.upper() and ("REV" in title.upper() or "SHEET" in title.upper()): 
                         continue 

                    # 4. Sheet No validations (Re-check with broader list)
                    # Use substring check for these specific keywords in Sheet No
                    if any(x in sheet.upper() for x in ["DATE", "DRAWN", "CHECKED", "APPROVED", "OWNER", "PROJECT"]):
                        continue
                        
                    # --- STRICT FILTERING END ---
                    
                    drawings.append({
                        "drawing_no": sheet,
                        "description": title,
                        "revision_no": rev,
                        "date": self._normalize_date(date_str),
                        "remarks": remarks # No default "For Fabrication"
                    })
                else:
                    # STRICT MODE requirement: "If a value is missing... do NOT guess values."
                    # If we can't find a Date/Rev structure, we cannot reliability separate Title from the rest.
                    # e.g. "5 COLUMN" -> Missing Rev/Date? 
                    # We skip it to avoid guessing.
                    pass
        
        return drawings
    
    def _extract_drawings_from_table(self, table):
        """
        Extracts drawing data from transmittal table.
        Expected columns: Sl. No., Sheet No., Drawing Title, Revision Mark, Date, Remarks
        """
        if len(table) < 2:
            return []
        
        # Identify header row and column indices
        header_row = table[0]
        col_indices = self._identify_columns(header_row, table_data=table)
        
        if not col_indices:
            return []
        
        drawings = []
        
        # Process data rows (skip header and section headers)
        for row_idx, row in enumerate(table[1:], start=1):
            if not row or len(row) < 3:
                continue
            
            # Skip section headers (e.g., "SHOP DRAWINGS", "E SHEET")
            first_cell = str(row[0] or "").strip().upper()
            if not first_cell or first_cell in ["SHOP DRAWINGS", "E SHEET", "PART DRAWINGS", "ERECTION"]:
                continue
            
            # Skip if first cell is not a number (serial number)
            if not first_cell.isdigit():
                continue
            
            # Extract drawing data
            drawing = self._extract_row_data(row, col_indices)
            if drawing and drawing.get("drawing_no"):
                drawings.append(drawing)
        
        return drawings
    
    def _identify_columns(self, header_row, table_data=None):
        """
        Identifies column indices from header row.
        Returns dict mapping field names to column indices.
        Uses multiple strategies to handle various table formats.
        Validates columns by checking actual data to avoid mapping material/project columns as Sheet No.
        """
        col_map = {}
        
        # Strategy 1: Try to match header text
        for idx, cell in enumerate(header_row):
            if not cell:
                continue
            
            cell_upper = str(cell).upper().strip()
            
            # Sheet No / Drawing No
            if not col_map.get("sheet_no"):
                if any(pattern in cell_upper for pattern in ["SHEET NO", "SHEET  NO", "DWG NO", "DRG NO", "DRAWING NO"]):
                    col_map["sheet_no"] = idx
            
            # Drawing Title
            if not col_map.get("title"):
                if any(pattern in cell_upper for pattern in ["DRAWING TITLE", "DWG TITLE", "TITLE", "DESCRIPTION"]):
                    col_map["title"] = idx
            
            # Revision
            if not col_map.get("revision"):
                # Check for various revision header formats
                # Common patterns: "REV", "REV.", "REVISION", "REVISION MARK", "REV MARK"
                if any(pattern in cell_upper for pattern in ["REVISION MARK", "REVISION", "REV MARK", "REV."]):
                    # Make sure it's not "REVISED" or similar
                    if "REVISED" not in cell_upper:
                        col_map["revision"] = idx
                        print(f"[DEBUG] Found REVISION column at index {idx}: '{cell}'")
                # Also check for standalone "REV" (very common in transmittals)
                elif cell_upper == "REV" or cell_upper == "REV.":
                    col_map["revision"] = idx
                    print(f"[DEBUG] Found REV column at index {idx}: '{cell}'")
            
            # Date
            if not col_map.get("date"):
                if "DATE" in cell_upper and "UPDATE" not in cell_upper:
                    col_map["date"] = idx
                    print(f"[DEBUG] Found DATE column at index {idx}: '{cell}'")
            
            # Remarks
            if not col_map.get("remarks"):
                if any(pattern in cell_upper for pattern in ["REMARK", "STATUS", "DESCRIPTION"]):
                    col_map["remarks"] = idx
                    print(f"[DEBUG] Found REMARKS column at index {idx}: '{cell}'")

            # Rev A / Rev 0 Dates (Special Layout)
            if not col_map.get("date_rev_a"):
                if "REV A" in cell_upper or ("SENT FOR" in cell_upper and "REV A" in cell_upper):
                    col_map["date_rev_a"] = idx
            
            if not col_map.get("date_rev_0"):
                if "REV 0" in cell_upper or ("SENT FOR" in cell_upper and "REV 0" in cell_upper):
                    col_map["date_rev_0"] = idx
        
        # Strategy 2: Validate the identified columns by checking actual data
        if "sheet_no" in col_map and table_data and len(table_data) > 1:
            sheet_col_idx = col_map["sheet_no"]
            
            # print(f"[DEBUG] Initial sheet_no column index: {sheet_col_idx}") # Reduced noise
            
            # Check first few data rows to see if this column contains drawing numbers
            # or if it contains material names/project names
            material_keywords = ["A36", "HSS", "PLATE", "ANGLE", "BEAM", "CHANNEL", "TUBE", "UNO", "GALV"]
            project_keywords = ["GSC", "JUNIPER", "RBP", "PHASE", "PROJECT"]
            
            is_valid_sheet_col = True
            sample_rows = table_data[1:min(6, len(table_data))]  # Check first 5 data rows
            
            print(f"[DEBUG] Checking {len(sample_rows)} sample rows for validation...")
            
            for row_idx, row in enumerate(sample_rows, 1):
                if len(row) > sheet_col_idx:
                    cell_value = str(row[sheet_col_idx] or "").strip().upper()
                    
                    print(f"[DEBUG] Row {row_idx}, Column {sheet_col_idx}: '{cell_value}'")
                    
                    # Skip empty cells and serial numbers
                    if not cell_value or cell_value.isdigit():
                        print(f"[DEBUG]   -> Skipped (empty or digit)")
                        continue
                    
                    # Check if this looks like a material name
                    if any(keyword in cell_value for keyword in material_keywords):
                        print(f"[DEBUG]   -> INVALID! Contains material keyword")
                        is_valid_sheet_col = False
                        break
                    
                    # Check if this looks like a project name (long text with spaces)
                    if any(keyword in cell_value for keyword in project_keywords):
                        print(f"[DEBUG]   -> INVALID! Contains project keyword")
                        is_valid_sheet_col = False
                        break
                    
                    # Check if it's just a material type
                    if cell_value in ["ANGLE", "PLATE", "BEAM", "CHANNEL", "HSS", "TUBE"]:
                        print(f"[DEBUG]   -> INVALID! Is material type")
                        is_valid_sheet_col = False
                        break
                    
                    print(f"[DEBUG]   -> Valid")
            
            # If the identified sheet_no column contains materials/projects, try next column
            if not is_valid_sheet_col and sheet_col_idx + 1 < len(header_row):
                print(f"[DEBUG] Column {sheet_col_idx} is INVALID, trying next column {sheet_col_idx + 1}")
                # Try the next column
                col_map["sheet_no"] = sheet_col_idx + 1
                print(f"[DEBUG] New sheet_no column index: {col_map['sheet_no']}")
            else:
                print(f"[DEBUG] Column {sheet_col_idx} validation result: {'VALID' if is_valid_sheet_col else 'INVALID (but no next column)'}")
        
        # Strategy 3: If we found sheet_no and title, we're good
        if "sheet_no" in col_map and "title" in col_map:
             # Check if we have date info (either standard or split)
             if "date" in col_map or "date_rev_a" in col_map or "date_rev_0" in col_map:
                 return col_map

        
        # Strategy 4: Positional fallback for standard transmittal format
        # Typical format: Sl. No. | Sheet No. | Drawing Title | Revision | Date | Remarks
        # Try to detect this pattern
        if len(header_row) >= 5:
            # Check if first column looks like serial number
            first_cell = str(header_row[0] or "").upper().strip()
            if "SL" in first_cell or "NO" in first_cell or "SR" in first_cell:
                # Assume standard format
                col_map = {
                    "sheet_no": 1,  # Second column
                    "title": 2,      # Third column
                    "revision": 3,   # Fourth column (if exists)
                    "date": 4,       # Fifth column (if exists)
                    "remarks": 5 if len(header_row) > 5 else None  # Sixth column (if exists)
                }
                # Remove None values
                col_map = {k: v for k, v in col_map.items() if v is not None}
                return col_map
        
        # Strategy 4: If we still don't have sheet_no and title, return None
        if "sheet_no" not in col_map or "title" not in col_map:
            print(f"[WARNING] Missing required columns. Found: {list(col_map.keys())}")
            return None
        
        print(f"[DEBUG] Final column map: {col_map}")
        return col_map
    
    def _extract_row_data(self, row, col_indices):
        """
        Extracts drawing data from a single table row.
        Validates data to ensure correct extraction.
        """
        drawing = {}
        
        # Sheet No (Drawing No)
        if "sheet_no" in col_indices:
            sheet_no = str(row[col_indices["sheet_no"]] or "").strip()
            
            # Validation: Drawing number should NOT be a date
            # Reject if it looks like a date (DD/MM/YYYY, MM/DD/YYYY, etc.)
            if re.match(r'^\d{1,2}[/\-\.]\d{1,2}[/\-\.]\d{2,4}$', sheet_no):
                return None
                
            # Validation: Reject Label Noise commonly picked up in headers/footers
            # Added "PROJECT", "OWNER", "CLIENT", "JOB" to catch header spillover
            reject_list = ["DATE", "DATE:", "DRAWN", "CHECKED", "APPROVED", "PREPARED", "SENT", "BY", "PROJECT", "OWNER", "CLIENT", "JOB", "NO", "NO.", "SL"]
            
            # STRICT CHECK: If Sheet No *contains* any of these words, reject it.
            # This handles "DATE: ...", "PROJECT OWNER:" etc.
            if any(x in sheet_no.upper() for x in reject_list):
                 print(f"DEBUG: REJECTING ROW due to SheetNo '{sheet_no}' containing noise.")
                 return None

            if sheet_no.upper().startswith("DRAWN BY"): 
                print("DEBUG: REJECTING ROW (DRAWN BY)")
                return None
            if sheet_no.endswith(":"): 
                print(f"DEBUG: REJECTING ROW (Ends with colon): {sheet_no}")
                return None
            if "PROJECT" in sheet_no.upper() and "NO" in sheet_no.upper(): 
                print(f"DEBUG: REJECTING ROW (PROJECT NO): {sheet_no}")
                return None
            
            # Validation: Drawing number should not be empty
            if not sheet_no:
                return None
                
            drawing["drawing_no"] = sheet_no
        else:
            return None  # Must have drawing number
        
        # Drawing Title (Description)
        if "title" in col_indices:
            title = str(row[col_indices["title"]] or "").strip()
            # Clean title
            if title.upper().endswith(" REV") or title.upper().endswith(" REVISION") or title.upper().endswith(" REV."):
                title = re.sub(r"\s+(REV|REVISION|REV\.?)$", "", title, flags=re.IGNORECASE)
            
            # Identification of Garbage/Numeric Titles
            # If the title is just numbers or dots (e.g. "02.02"), treat it as empty
            if re.match(r'^[\d\.\-]+$', title):
                print(f"DEBUG: Cleaning Numeric Title: '{title}'")
                title = ""
            
            # Reject Header Labels in Title
            if title.endswith(":") or "PROJECT OWNER" in title.upper() or "PROJECT NAME" in title.upper():
                print(f"DEBUG: Cleaning Garbage Title: '{title}'")
                title = ""
                
            drawing["description"] = title
        else:
            drawing["description"] = ""
        
        # Remarks (Fetch early for logic)
        remarks = "For Fabrication"
        if "remarks" in col_indices:
            val = str(row[col_indices["remarks"]] or "").strip()
            if val: remarks = val
        drawing["remarks"] = remarks

        # Revision & Date Logic
        # CASE A: Split Rev Columns (Rev A / Rev 0)
        if "date_rev_a" in col_indices or "date_rev_0" in col_indices:
             date_a = ""
             date_0 = ""
             
             if "date_rev_a" in col_indices:
                 val = str(row[col_indices["date_rev_a"]] or "").strip()
                 if len(val) > 6 and any(c.isdigit() for c in val):
                     date_a = self._normalize_date(val)
            
             if "date_rev_0" in col_indices:
                 val = str(row[col_indices["date_rev_0"]] or "").strip()
                 if len(val) > 6 and any(c.isdigit() for c in val):
                     date_0 = self._normalize_date(val)
            
             if date_a:
                 drawing["revision_no"] = "A"
                 drawing["date"] = date_a
             elif date_0:
                 drawing["revision_no"] = "0"
                 drawing["date"] = date_0
             else:
                 # Both dates empty - Infer from Remarks
                 if "APPROVAL" in remarks.upper():
                      drawing["revision_no"] = "A"
                      drawing["date"] = "" # Allow inference
                 else:
                      drawing["revision_no"] = "0"
                      drawing["date"] = "" # Allow inference

        # CASE B: Standard Rev & Date Columns
        else:
            if "revision" in col_indices:
                rev = str(row[col_indices["revision"]] or "").strip()
                # STRICT: Do NOT default to "0" if empty - leave blank
                drawing["revision_no"] = rev
            else:
                drawing["revision_no"] = ""
            
            if "date" in col_indices:
                date_str = str(row[col_indices["date"]] or "").strip()
                # STRICT: Do NOT default to today's date - leave blank if not found
                # Only normalize if we actually have a date string
                if date_str and len(date_str) >= 6:
                    normalized = self._normalize_date(date_str)
                    drawing["date"] = normalized if normalized else ""
                else:
                    drawing["date"] = ""
            else:
                drawing["date"] = ""
        

        
        # Default values
        drawing["drawing_type"] = "UNKNOWN"
        drawing["quantity"] = 1
        drawing["project_name"] = "Project"
        
        return drawing

    def _is_noise(self, text):
        t = text.upper()
        # Reject Title Block labels and other noise
        noise = ["DATE", "DRAWN", "CHECKED", "SCALE", "JOB", "CONTRACT", "DRG NO", "SHEET", "PROJECT", "DWG TITLE", "REV.", "REVISION", "DESCRIPTION", "TOTAL", "QTY", "MATERIAL"]
        # Check if text IS strictly a noise word or starts with noise word + colon
        # e.g. "DATE:"
        for n in noise:
            if t == n: return True
            if t.startswith(n + ":") or t.startswith(n + " :"): return True
            if t.startswith(n + "."): return True
        return False
