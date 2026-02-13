import fitz
import os
import sys

# Force UTF-8 output for Windows Console
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

def inspect_layout(file_path):
    doc = fitz.open(file_path)
    page = doc[0]
    blocks = page.get_text("blocks")
    
    print(f"Layout for {os.path.basename(file_path)}")
    print("-" * 50)
    for i, b in enumerate(blocks):
        text = b[4].strip()
        if not text: continue
        # Print text, truncated if needed, sanitized
        print(f"[{i}] {repr(text)}")
    doc.close()

if __name__ == "__main__":
    pdf_path = r"D:\steel\storage\n\drawings\03B1042_0.pdf" 
    try:
        inspect_layout(pdf_path)
    except Exception as e:
        print(f"Error: {e}")
