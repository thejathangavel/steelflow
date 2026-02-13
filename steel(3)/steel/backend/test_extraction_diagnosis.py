"""
Test script to diagnose PDF extraction issues.
This script will process a folder of PDFs and generate a detailed report
showing which PDFs have missing metadata fields.
"""
import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.extraction_parser import PDFParser

def test_folder_extraction(folder_path):
    """
    Test PDF extraction for all PDFs in a folder and generate a diagnostic report.
    """
    parser = PDFParser()
    
    # Find all PDFs recursively
    pdf_files = sorted(list(Path(folder_path).rglob("*.pdf")))
    
    if not pdf_files:
        print(f"No PDF files found in: {folder_path}")
        return
    
    print(f"="*80)
    print(f"TESTING {len(pdf_files)} PDF FILES")
    print(f"="*80)
    print()
    
    # Track statistics
    stats = {
        "total": len(pdf_files),
        "missing_drawing_no": 0,
        "missing_description": 0,
        "missing_revision": 0,
        "missing_date": 0,
        "complete": 0,
        "failed": 0
    }
    
    incomplete_pdfs = []
    
    for idx, pdf_file in enumerate(pdf_files, 1):
        print(f"\n[{idx}/{len(pdf_files)}] Processing: {pdf_file.name}")
        print("-" * 80)
        
        try:
            metadata = parser.extract_metadata(str(pdf_file))
            
            if metadata:
                # Check for missing fields
                missing_fields = []
                
                if not metadata.get("drawing_no"):
                    missing_fields.append("Drawing No")
                    stats["missing_drawing_no"] += 1
                
                if not metadata.get("description"):
                    missing_fields.append("Description")
                    stats["missing_description"] += 1
                
                if not metadata.get("revision_no"):
                    missing_fields.append("Revision")
                    stats["missing_revision"] += 1
                
                if not metadata.get("date"):
                    missing_fields.append("Date")
                    stats["missing_date"] += 1
                
                if missing_fields:
                    print(f"⚠️  INCOMPLETE - Missing: {', '.join(missing_fields)}")
                    incomplete_pdfs.append({
                        "file": pdf_file.name,
                        "path": str(pdf_file.relative_to(folder_path)),
                        "missing": missing_fields,
                        "metadata": metadata
                    })
                else:
                    print(f"✓ COMPLETE")
                    stats["complete"] += 1
                
            else:
                print(f"✗ EXTRACTION FAILED - No metadata returned")
                stats["failed"] += 1
                incomplete_pdfs.append({
                    "file": pdf_file.name,
                    "path": str(pdf_file.relative_to(folder_path)),
                    "missing": ["ALL"],
                    "metadata": None
                })
        
        except Exception as e:
            print(f"✗ ERROR: {e}")
            stats["failed"] += 1
            import traceback
            traceback.print_exc()
    
    # Print summary report
    print("\n")
    print("="*80)
    print("DIAGNOSTIC REPORT")
    print("="*80)
    print(f"\nTotal PDFs: {stats['total']}")
    print(f"Complete Extractions: {stats['complete']} ({stats['complete']/stats['total']*100:.1f}%)")
    print(f"Incomplete Extractions: {len(incomplete_pdfs)} ({len(incomplete_pdfs)/stats['total']*100:.1f}%)")
    print(f"Failed Extractions: {stats['failed']} ({stats['failed']/stats['total']*100:.1f}%)")
    print()
    print(f"Missing Fields Breakdown:")
    print(f"  - Drawing No: {stats['missing_drawing_no']} PDFs")
    print(f"  - Description: {stats['missing_description']} PDFs")
    print(f"  - Revision: {stats['missing_revision']} PDFs")
    print(f"  - Date: {stats['missing_date']} PDFs")
    
    # Print detailed list of incomplete PDFs
    if incomplete_pdfs:
        print("\n")
        print("="*80)
        print("INCOMPLETE PDFs (Detailed List)")
        print("="*80)
        
        for item in incomplete_pdfs:
            print(f"\nFile: {item['file']}")
            print(f"Path: {item['path']}")
            print(f"Missing: {', '.join(item['missing'])}")
            if item['metadata']:
                print(f"Extracted Data:")
                print(f"  Drawing No: {item['metadata'].get('drawing_no', 'N/A')}")
                print(f"  Description: {item['metadata'].get('description', 'N/A')}")
                print(f"  Revision: {item['metadata'].get('revision_no', 'N/A')}")
                print(f"  Date: {item['metadata'].get('date', 'N/A')}")
                print(f"  Remarks: {item['metadata'].get('remarks', 'N/A')}")
    
    print("\n")
    print("="*80)
    print("END OF REPORT")
    print("="*80)

if __name__ == "__main__":
    if len(sys.argv) > 1:
        folder_path = sys.argv[1]
    else:
        folder_path = input("Enter the folder path containing PDF files: ").strip().strip('"')
    
    if not os.path.exists(folder_path):
        print(f"\n✗ ERROR: Folder not found: {folder_path}")
        sys.exit(1)
    
    if not os.path.isdir(folder_path):
        print(f"\n✗ ERROR: Not a directory: {folder_path}")
        sys.exit(1)
    
    test_folder_extraction(folder_path)
