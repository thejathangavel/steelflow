"""
Test script to diagnose sheet number extraction issues.
Run this to see what's being extracted from your PDFs.
"""

import sys
import os

# Add the backend directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.extraction_parser import PDFParser

def test_extraction(pdf_path):
    """Test extraction on a single PDF file"""
    if not os.path.exists(pdf_path):
        print(f"ERROR: File not found: {pdf_path}")
        return
    
    print(f"\n{'='*80}")
    print(f"Testing extraction for: {os.path.basename(pdf_path)}")
    print(f"{'='*80}\n")
    
    parser = PDFParser()
    metadata = parser.extract_metadata(pdf_path)
    
    print("\n" + "="*80)
    print("EXTRACTION RESULTS:")
    print("="*80)
    
    if isinstance(metadata, dict):
        if metadata.get("is_transmittal"):
            print("Type: TRANSMITTAL")
            print(f"Number of drawings: {len(metadata.get('drawings', []))}")
            for i, drawing in enumerate(metadata.get('drawings', []), 1):
                print(f"\n  Drawing {i}:")
                print(f"    Sheet No: '{drawing.get('drawing_no', 'NOT FOUND')}'")
                print(f"    Title: '{drawing.get('description', 'NOT FOUND')}'")
                print(f"    Revision: '{drawing.get('revision_no', 'NOT FOUND')}'")
                print(f"    Date: '{drawing.get('date', 'NOT FOUND')}'")
        else:
            print("Type: SINGLE DRAWING")
            print(f"  Sheet No (drawing_no): '{metadata.get('drawing_no', 'NOT FOUND')}'")
            print(f"  Sheet No (sheet_no): '{metadata.get('sheet_no', 'NOT FOUND')}'")
            print(f"  Title (description): '{metadata.get('description', 'NOT FOUND')}'")
            print(f"  Revision: '{metadata.get('revision_no', 'NOT FOUND')}'")
            print(f"  Date: '{metadata.get('date', 'NOT FOUND')}'")
            print(f"  Remarks: '{metadata.get('remarks', 'NOT FOUND')}'")
    else:
        print("ERROR: Unexpected metadata format")
        print(metadata)
    
    print("\n" + "="*80 + "\n")

if __name__ == "__main__":
    # Test with a sample PDF
    # You can modify this path or pass it as a command line argument
    
    if len(sys.argv) > 1:
        # Use command line argument
        test_pdf = sys.argv[1]
    else:
        # Default: Look for PDFs in the current directory
        print("Usage: python test_sheet_extraction.py <path_to_pdf>")
        print("\nLooking for PDF files in current directory...")
        
        # Find first PDF in current directory
        pdf_files = [f for f in os.listdir('.') if f.lower().endswith('.pdf')]
        if pdf_files:
            test_pdf = pdf_files[0]
            print(f"Found: {test_pdf}")
        else:
            print("No PDF files found. Please specify a path.")
            sys.exit(1)
    
    test_extraction(test_pdf)
