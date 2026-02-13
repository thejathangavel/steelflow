"""
Quick test script to extract metadata from a single PDF and show detailed output.
Usage: python test_single_pdf.py "path/to/pdf/file.pdf"
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.extraction_parser import PDFParser

def test_single_pdf(pdf_path):
    """Test extraction on a single PDF file."""
    if not os.path.exists(pdf_path):
        print(f"ERROR: File not found: {pdf_path}")
        return
    
    print("="*80)
    print(f"TESTING PDF: {os.path.basename(pdf_path)}")
    print("="*80)
    print()
    
    parser = PDFParser()
    
    try:
        metadata = parser.extract_metadata(pdf_path)
        
        print("\n" + "="*80)
        print("EXTRACTION RESULTS")
        print("="*80)
        
        if metadata:
            print(f"\nDrawing No:    {metadata.get('drawing_no', 'NOT FOUND')}")
            print(f"Description:   {metadata.get('description', 'NOT FOUND')}")
            print(f"Revision:      {metadata.get('revision_no', 'NOT FOUND')}")
            print(f"Date:          {metadata.get('date', 'NOT FOUND')}")
            print(f"Remarks:       {metadata.get('remarks', 'NOT FOUND')}")
            print(f"Rev 0 Date:    {metadata.get('rev0_date', 'N/A')}")
            print(f"Rev A Date:    {metadata.get('reva_date', 'N/A')}")
            
            # Show all revisions found
            all_revs = metadata.get('revisions', [])
            if all_revs:
                print(f"\nAll Revisions Found ({len(all_revs)}):")
                for rev in all_revs:
                    print(f"  - Rev {rev.get('rev')}: {rev.get('date')} - {rev.get('desc')}")
            else:
                print("\nNo revisions found in revision table")
        else:
            print("\nERROR: No metadata extracted!")
        
        print("\n" + "="*80)
        
    except Exception as e:
        print(f"\nERROR during extraction: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    if len(sys.argv) > 1:
        pdf_path = sys.argv[1].strip().strip('"')
    else:
        pdf_path = input("Enter the PDF file path: ").strip().strip('"')
    
    test_single_pdf(pdf_path)
