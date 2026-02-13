import fitz
import os
import re

class PdfExtractor:
    def __init__(self):
        # Strict mapping of fields to allowed label variations
        self.LABEL_MAP = {
            "Drawing Number": ["DRG NO", "DWG NO", "DRAWING NO", "DRG. NO", "DWG. NO"],
            "Drawing Title": ["TITLE", "DRAWING TITLE"],
            "Sheet Number": ["SHEET NO", "SHEET", "SHEET NO."],
            "Revision": ["REV", "REVISION", "REV MARK", "REV."]
        }
        # Columns for revision table detection
        self.REV_TABLE_HEADERS = {
            "rev": ["REV", "MARK", "REVISION"],
            "date": ["DATE", "DT"]
        }

    def normalize(self, text):
        """Standardize text for comparison: upper case, single spaces."""
        if not text: return ""
        text = text.strip().upper()
        text = " ".join(text.split())
        return text

    def clean_value(self, text, label):
        """
        Removes the label from the text string to get the value.
        Example: 'DRG NO: 123-ABC' -> '123-ABC'
        """
        # Escape label for regex, allow optional punctuation like : . - 
        pattern = r'^' + re.escape(label) + r'[:\.\-\s]*'
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            cleaned = text[match.end():].strip()
            return cleaned
        return None  # Label not at start, maybe value is not here

    def get_blocks(self, page):
        """Get sorted blocks from page."""
        blocks = page.get_text("blocks")
        # Format: (x0, y0, x1, y1, "lines\n", block_no, block_type)
        # Sort by vertical position (y0), then horizontal (x0)
        return sorted(blocks, key=lambda b: (b[1], b[0]))

    def get_closest_neighbor(self, target_block, all_blocks):
        """
        Find the closest block that is a candidate value.
        Prioritize: Right (Same Line) > Below > Above
        """
        x0, y0, x1, y1 = target_block[:4]
        target_center_y = (y0 + y1) / 2
        
        candidates = []
        
        for b in all_blocks:
            if b == target_block: continue
            bx0, by0, bx1, by1 = b[:4]
            b_center_y = (by0 + by1) / 2
            
            # 1. Right / Same Row
            # Vertical overlap is significant
            y_overlap = min(y1, by1) - max(y0, by0)
            if y_overlap > (y1 - y0) * 0.5: # 50% overlap
                if bx0 >= x1 - 5: # To the right (allow small error)
                    dist = bx0 - x1
                    if dist < 400: # Reasonable limit
                        candidates.append((dist, 0, b)) # Score: dist + 0 penalty
            
            # 2. Below
            # Horizontal overlap is significant
            x_overlap = min(x1, bx1) - max(x0, bx0)
            if x_overlap > 10: # Some overlap
                if by0 >= y1 - 2: # Below
                    dist = by0 - y1
                    if dist < 150:
                        candidates.append((dist, 100, b)) # Score: dist + 100 penalty
            
            # 3. Above (Less likely but possible)
            if x_overlap > 10:
                if by1 <= y0 + 2: # Above
                    dist = y0 - by1
                    if dist < 150:
                        candidates.append((dist, 200, b)) # Score: dist + 200 penalty

        if not candidates:
            return None
        
        # Sort by penalty + distance
        candidates.sort(key=lambda x: x[0] + x[1])
        return candidates[0][2]

    def extract_revision_table(self, blocks):
        """
        Locate revision table by headers and extract rows.
        Returns list of dicts: [{'rev': '0', 'date': '2023-01-01'}, ...]
        """
        # Find headers
        rev_header = None
        date_header = None
        
        # We look for a line containing both REV and DATE roughly aligned
        # OR separate blocks near each other
        
        # Simplified approach: Find "REV" block and "DATE" block with similar mid-y
        for i, b1 in enumerate(blocks):
            t1 = self.normalize(b1[4])
            if t1 in self.REV_TABLE_HEADERS['rev']:
                # Look for DATE partner
                y_mid = (b1[1] + b1[3]) / 2
                for b2 in blocks:
                    if b2 == b1: continue
                    # Check vertical alignment (same row)
                    y2_mid = (b2[1] + b2[3]) / 2
                    if abs(y_mid - y2_mid) < 5: # Precise alignment
                        t2 = self.normalize(b2[4])
                        if t2 in self.REV_TABLE_HEADERS['date']:
                            rev_header = b1
                            date_header = b2
                            break
            if rev_header: break
            
        if not rev_header:
            return []
            
        # Define Columns (x-ranges)
        # We assume left aligned or centered. Let's take a generous width.
        # But we must be careful not to cross columns.
        rows = []
        
        # Scan blocks BELOW the headers
        header_bottom = max(rev_header[3], date_header[3])
        
        # Rev Column X-range
        rev_x0, rev_x1 = rev_header[0], rev_header[2]
        # Date Column X-range
        date_x0, date_x1 = date_header[0], date_header[2]
        
        # Expand ranges slightly for sloppy tables
        rev_cx = (rev_x0 + rev_x1) / 2
        date_cx = (date_x0 + date_x1) / 2
        
        table_blocks = [b for b in blocks if b[1] > header_bottom]
        
        # Group by Y (Rows) using simple clustering
        row_map = {} # y_mid -> {'rev': text, 'date': text}
        
        for b in table_blocks:
            yc = (b[1] + b[3]) / 2
            text = b[4].strip()
            if not text: continue
            
            # Check which column
            xc = (b[0] + b[2]) / 2
            
            col_type = None
            if abs(xc - rev_cx) < 50: # Within 50px of Rev center
                col_type = 'rev'
            elif abs(xc - date_cx) < 60: # Within 60px of Date center
                col_type = 'date'
            
            if not col_type: continue
            
            # Assign to row
            found_row = False
            for r_y in row_map.keys():
                if abs(r_y - yc) < 10: # Same line tolerance
                    row_map[r_y][col_type] = text
                    found_row = True
                    break
            
            if not found_row:
                row_map[yc] = {col_type: text}
                
        # Convert to list and filter
        valid_rows = []
        for y, data in sorted(row_map.items()): # Sort top-down
            rev_val = data.get('rev', '').strip()
            date_val = data.get('date', '').strip()
            
            # Skip empty or header repeats
            if not rev_val and not date_val: continue
            if rev_val in self.REV_TABLE_HEADERS['rev']: continue
            
            valid_rows.append({'rev': rev_val, 'date': date_val})
            
        return valid_rows

    def analyze_file(self, file_path):
        doc = fitz.open(file_path)
        output_rows = []
        
        for page_num, page in enumerate(doc):
            blocks = self.get_blocks(page)
            
            extracted = {
                "Drawing Number": None,
                "Drawing Title": None,
                "Sheet Number": None,
                "Revision": None,
                "Date": None
            }
            
            # 1. Title Block Extraction (Single Labels)
            for field, labels in self.LABEL_MAP.items():
                found_val = None
                
                for b in blocks:
                    text = self.normalize(b[4])
                    # Check if block contains label
                    matched_label = None
                    for lbl in labels:
                        if lbl in text:
                            # Verify simple presence check is robust enough
                            matched_label = lbl
                            break
                    
                    if matched_label:
                        # Attempt 1: Value in SAME block?
                        val = self.clean_value(b[4].strip(), matched_label)
                        if val and len(val) > 0:
                             found_val = val
                        else:
                            # Attempt 2: Neighbor
                            neighbor = self.get_closest_neighbor(b, blocks)
                            if neighbor:
                                found_val = neighbor[4].strip()
                        
                        if found_val:
                            # Check for false positive: is found_val just another label?
                            is_label = False
                            norm_val = self.normalize(found_val)
                            for l_list in self.LABEL_MAP.values():
                                for l in l_list:
                                    if l in norm_val:
                                        is_label = True
                            
                            if not is_label:
                                break # Stop searching for this field
                            else:
                                found_val = None # Reset
                
                if found_val:
                    extracted[field] = found_val

            # 2. Revision Table Logic
            rev_rows = self.extract_revision_table(blocks)
            
            final_rev = extracted["Revision"]
            final_date = None
            
            if rev_rows:
                if final_rev:
                    # Look for matching row
                    found_match = False
                    for r in rev_rows:
                        # Extract clean revisions "A" from "Rev A" if needed
                        # But simpler equality check first
                        r_clean = r['rev'].replace('Rev', '').strip()
                        final_clean = final_rev.replace('Rev', '').strip()
                        
                        if final_clean == r_clean or final_clean in r_clean:
                            if r['date']:
                                final_date = r['date']
                            found_match = True
                            
                    # If no match found, rely on title block rev? Yes.
                    # Date remains None (Strict rule: Date must come from SAME row)
                else:
                    # No title block rev. Pick last valid row in table.
                    if rev_rows:
                        last_row = rev_rows[-1]
                        final_rev = last_row['rev']
                        final_date = last_row['date']
                        extracted["Revision"] = final_rev 
            
            extracted["Date"] = final_date
            
            # Clean up newlines in title
            if extracted["Drawing Title"]:
                extracted["Drawing Title"] = extracted["Drawing Title"].replace('\n', ' ')

            output_rows.append(extracted)
            
        doc.close()
        return output_rows

def main():
    extractor = PdfExtractor()
    
    sample_files = [
        r"d:\steel 4\steel(3)\steel\backend\sample_files\2AL46 - LINTEL ANGLE - Rev 0.pdf",
        r"d:\steel 4\steel(3)\steel\backend\sample_files\E12 - Rev 1.pdf"
    ]
    
    print(f"{'DRAWING NO':<20} | {'TITLE':<30} | {'SHEET':<10} | {'REV':<5} | {'DATE':<12}")
    print("-" * 90)
    
    for f in sample_files:
        if not os.path.exists(f): 
            print(f"File not found: {f}")
            continue
        try:
            results = extractor.analyze_file(f)
            for res in results:
                d_no = res["Drawing Number"] or ""
                title = res["Drawing Title"] or ""
                sheet = res["Sheet Number"] or ""
                rev = res["Revision"] or ""
                date = res["Date"] or ""
                
                print(f"{d_no[:19]:<20} | {title[:29]:<30} | {sheet[:9]:<10} | {rev[:5]:<5} | {date[:12]:<12}")
        except Exception as e:
            print(f"Error processing {os.path.basename(f)}: {e}")

if __name__ == "__main__":
    main()
