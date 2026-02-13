# PDF Extraction Improvements - February 11, 2026

## Problem Statement

The transmittal Excel file was showing incomplete data for some PDFs:
- Some rows had complete data: Sheet No, Drawing Title, Rev "0", Date "28/07/2025", Remarks "For Fabrication"
- Other rows had incomplete data: Sheet No, Drawing Title (e.g., "Beam Detail"), but missing Rev, Date, and Remarks

This indicated that the extraction logic was failing to extract revision table data from certain PDFs with different title block formats.

## Improvements Made

### 1. Enhanced Drawing Title Extraction
**File**: `app/services/extraction_parser.py`

Added **APPROACH 3** for title extraction - a spatial search fallback that:
- Searches for text blocks in the title block area (bottom 30% of page)
- Filters out labels, dates, and noise
- Accepts meaningful text (3+ characters, contains letters)
- Handles cases where title labels are missing or obscured

**Keywords added**: "BEAM DETAIL" to the structural keywords list

### 2. Improved Revision Table Detection
**File**: `app/services/extraction_parser.py`

Added comprehensive debug logging to track:
- Each revision entry found from text lines
- Total number of revision entries
- Which Rev 0 and Rev A entries matched the criteria
- Which revision was selected as primary

This helps identify when and why revision table extraction fails.

### 3. Added Fallback Logic for Missing Revisions
**File**: `app/services/extraction_parser.py`

Added **Step 6** - Date Fallback Logic:
- When revision is found but date is missing
- Searches for DATE labels in title block
- Validates the value looks like a date
- Normalizes the date format
- Infers remarks based on revision ("For Fabrication" for Rev 0, "For Approval" for Rev A)

### 4. Comprehensive Extraction Logging
**File**: `app/services/extraction_parser.py`

Added extraction summary logging for each PDF:
```
[EXTRACTION SUMMARY] File: example.pdf
  Drawing No: 02B1001
  Description: Beam Detail
  Revision: 0
  Date: 2025-07-28
  Remarks: For Fabrication
```

Plus warnings for missing fields:
```
[WARNING] No revision extracted for: example.pdf
[WARNING] No date extracted for: example.pdf
```

## Diagnostic Tool

### Purpose
A new diagnostic script helps identify which PDFs have extraction issues and what fields are missing.

### Usage

```powershell
# Navigate to backend directory
cd "d:\steel 4\steel(3)\steel\backend"

# Run the diagnostic script
python test_extraction_diagnosis.py "path\to\your\pdf\folder"
```

### Output
The script generates a comprehensive report showing:
1. **Statistics**:
   - Total PDFs processed
   - Complete vs incomplete extractions
   - Breakdown of missing fields

2. **Detailed List**:
   - Which PDFs have missing data
   - What fields are missing
   - What data was successfully extracted

### Example Report

```
================================================================================
DIAGNOSTIC REPORT
================================================================================

Total PDFs: 100
Complete Extractions: 85 (85.0%)
Incomplete Extractions: 12 (12.0%)
Failed Extractions: 3 (3.0%)

Missing Fields Breakdown:
  - Drawing No: 2 PDFs
  - Description: 5 PDFs
  - Revision: 8 PDFs
  - Date: 10 PDFs

================================================================================
INCOMPLETE PDFs (Detailed List)
================================================================================

File: 02B1001.pdf
Path: Drawings/D-Sheet/24x36/02B1001.pdf
Missing: Revision, Date
Extracted Data:
  Drawing No: 02B1001
  Description: Beam Detail
  Revision: N/A
  Date: N/A
  Remarks: N/A
```

## How to Test

### Step 1: Run the Diagnostic Tool
```powershell
cd "d:\steel 4\steel(3)\steel\backend"
python test_extraction_diagnosis.py "path\to\your\uploaded\folder"
```

### Step 2: Review the Report
- Check which PDFs have missing fields
- Note the folder paths (e.g., are they all in "24x36" subfolder?)
- Review the debug logs in the console

### Step 3: Test Transmittal Generation
```powershell
python generate_transmittal.py "path\to\your\uploaded\folder"
```

### Step 4: Check the Excel Output
- Open the generated `Transmittal_Output.xlsx`
- Verify that previously incomplete rows now have data
- Compare with the diagnostic report

## Expected Results

After these improvements:
1. **More PDFs should have complete data** - The fallback logic should catch cases where revision tables are missing
2. **Better visibility** - Debug logs will show exactly what's being extracted from each PDF
3. **Easier troubleshooting** - The diagnostic tool identifies problem PDFs immediately

## Next Steps if Issues Persist

If some PDFs still have missing data after these improvements:

1. **Run the diagnostic tool** to identify which PDFs are affected
2. **Share a sample PDF** that's failing extraction
3. **Review the debug logs** to see what the parser is finding
4. **Check the PDF format**:
   - Does it have a revision table?
   - Does it have REV and DATE labels in the title block?
   - Is the title block in a non-standard location?

## Files Modified

1. `app/services/extraction_parser.py` - Enhanced extraction logic
2. `test_extraction_diagnosis.py` - New diagnostic tool (created)
3. `PDF_EXTRACTION_IMPROVEMENTS.md` - This documentation (created)

## Technical Details

### Extraction Priority Order

1. **Drawing Number**: Label search → Pattern recognition
2. **Description**: Label search → Keyword search → Spatial search
3. **Revision**: Revision table → REV label fallback
4. **Date**: Revision table → DATE label fallback (only if revision exists)
5. **Remarks**: Revision table description → Inferred from revision

### Fallback Chain

```
Revision Table Found?
  YES → Use Rev 0 or Rev A data
  NO  → Search for REV label
        Found? → Use it
                 Search for DATE label
                 Found? → Use it, infer remarks
                 Not Found? → Leave blank
        Not Found? → Leave blank
```

This ensures we extract as much data as possible while maintaining strict validation rules.
