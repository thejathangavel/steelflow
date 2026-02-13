# Sheet Number Display Issue - Resolution Guide

## Problem Summary
The "Sheet No." column in the generated Excel transmittal is showing "0" instead of the actual drawing/sheet numbers (like "02B1001", "1AL1", "ANGLE", etc.).

## Root Causes Identified

### 1. **Missing Drawing Numbers in Database**
   - The `drawing_no` field in the database may be empty or contain invalid values
   - This happens when the PDF extraction fails to find the drawing number in the PDF

### 2. **Invalid Values Being Displayed**
   - Single character values like "0", "A", "B" (revision marks) were being shown as sheet numbers
   - Empty strings were being written to the Excel

## Fixes Applied

### Fix 1: Excel Manager Validation (excel_manager.py)
**Location:** `app/services/excel_manager.py`, lines 164-172

**What it does:**
- Validates sheet numbers before writing to Excel
- Skips rows with invalid sheet numbers (empty, "0", single characters, revision marks)
- Adds warning messages to help identify problematic data

**Code:**
```python
# Skip rows with invalid/missing sheet numbers
if not raw_dwg_no or raw_dwg_no in ["0", "A", "B", "C", "D"] or len(raw_dwg_no) <= 1:
    print(f"WARNING: Skipping row with invalid Sheet No: '{raw_dwg_no}' for item: {item.get('description', 'Unknown')}")
    continue  # Skip this row entirely
```

### Fix 2: Enhanced Debug Logging (extraction_parser.py)
**Location:** `app/services/extraction_parser.py`, multiple locations

**What it does:**
- Tracks what drawing numbers are being extracted from PDFs
- Shows the extraction process step-by-step
- Helps identify which PDFs are failing to extract properly

**Debug messages added:**
- `[DEBUG] _find_value_for_label returned: '{value}'`
- `[DEBUG] After post-processing, drawing_no set to: '{value}'`
- `[DEBUG] Extracted drawing_no from PDF: '{value}'`
- `[WARNING] No drawing_no found in PDF: {filename}`

### Fix 3: Test Script (test_sheet_extraction.py)
**Location:** `backend/test_sheet_extraction.py`

**What it does:**
- Allows testing extraction on individual PDF files
- Shows exactly what data is being extracted
- Helps diagnose extraction issues

**Usage:**
```bash
cd backend
python test_sheet_extraction.py path/to/your/file.pdf
```

## How to Diagnose the Issue

### Step 1: Check the Backend Logs
When you upload PDFs, watch the backend console for debug messages:

```
[DEBUG] _find_value_for_label returned: '02B1001'
[DEBUG] After post-processing, drawing_no set to: '02B1001'
[DEBUG] Extracted drawing_no from PDF: '02B1001' (File: sample.pdf)
```

If you see:
```
[WARNING] No drawing_no found in PDF: sample.pdf
```

This means the extraction is failing for that PDF.

### Step 2: Test Individual PDFs
Use the test script to check specific PDFs:

```bash
python test_sheet_extraction.py "path/to/problematic.pdf"
```

This will show you exactly what's being extracted.

### Step 3: Check Excel Generation
When generating the transmittal, watch for warnings:

```
WARNING: Skipping row with invalid Sheet No: '0' for item: ANGLE
```

This indicates that the database has invalid data for that drawing.

## Common Issues and Solutions

### Issue 1: Drawing Number Not Found in PDF
**Symptoms:**
- `[WARNING] No drawing_no found in PDF: filename.pdf`
- Sheet No. shows as "0" or is blank

**Possible Causes:**
1. PDF doesn't have a "DWG NO", "DRG NO", or "SHEET NO" label
2. Drawing number is in an unexpected location
3. PDF uses non-standard labeling

**Solution:**
- Check the PDF manually to see where the drawing number is located
- The extraction looks for these labels: "DWG NO", "DRG NO", "DRAWING NO", "SHEET NO"
- If the PDF uses different labels, the extraction logic needs to be updated

### Issue 2: Wrong Value Extracted
**Symptoms:**
- Drawing number shows as "24050" (project number) instead of actual drawing number
- Drawing number shows as a date or other field

**Possible Causes:**
- Multiple values near the label (e.g., project number and drawing number stacked)
- Spatial proximity logic picking the wrong value

**Solution:**
- The code already filters out "24050" (known project number)
- Check debug logs to see what value is being found
- May need to adjust the spatial search logic in `_find_value_for_label`

### Issue 3: Revision Number Shown as Sheet Number
**Symptoms:**
- Sheet No. shows "0", "A", "B", etc. (revision marks)

**Possible Causes:**
- Database has revision number stored in drawing_no field
- Extraction confused revision with drawing number

**Solution:**
- The Excel validation now skips these rows
- Need to fix the source data in the database
- Re-upload the PDFs to re-extract with corrected logic

## Next Steps

### Immediate Actions:
1. **Restart the backend server** to apply the logging changes
2. **Re-upload a problematic PDF** and watch the console logs
3. **Run the test script** on a PDF that's showing "0" as sheet number
4. **Check the output** to see what's being extracted

### If Extraction is Failing:
1. Share the debug output from the console
2. Share a sample PDF (if possible) or screenshot of the title block
3. We can adjust the extraction logic to handle your specific PDF format

### If Data is Already in Database:
1. The invalid rows will now be skipped in Excel generation
2. To fix existing data, you may need to:
   - Delete the project and re-upload
   - Or manually update the database

## Testing the Fix

1. **Start the backend:**
   ```bash
   cd backend
   python -m uvicorn app.main:app --reload
   ```

2. **Upload a test PDF** through the frontend

3. **Watch the console** for debug messages

4. **Generate the transmittal** and check if sheet numbers appear correctly

5. **If issues persist**, run the test script:
   ```bash
   python test_sheet_extraction.py "path/to/test.pdf"
   ```

## Files Modified

1. `app/services/excel_manager.py` - Added validation to skip invalid sheet numbers
2. `app/services/extraction_parser.py` - Added debug logging throughout extraction
3. `test_sheet_extraction.py` - New diagnostic tool

## Additional Notes

- The system now provides much better visibility into what's happening during extraction
- Invalid sheet numbers are filtered out rather than displayed as "0"
- You can use the test script to verify extraction before uploading to the system
- All debug messages are printed to the console, so keep an eye on the backend logs
