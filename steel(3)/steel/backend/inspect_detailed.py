import fitz
import sys

def inspect_detailed(pdf_path):
    doc = fitz.open(pdf_path)
    page = doc[0]
    blocks = page.get_text("blocks")
    
    print(f"Layout for {pdf_path.split('\\\\')[-1]}")
    print("-" * 30)
    
    # Find DWG DESCRIPTION block
    for idx, b in enumerate(blocks):
        text = b[4].strip()
        if "DWG DESCRIPTION" in text.upper():
            print(f"\n=== FOUND DWG DESCRIPTION at Block [{idx}] ===")
            print(f"Block [{idx}]: '{text}'")
            print(f"Position: x0={b[0]:.2f}, y0={b[1]:.2f}, x1={b[2]:.2f}, y1={b[3]:.2f}")
            
            # Show surrounding blocks
            print(f"\n--- Context (3 blocks before and after) ---")
            for i in range(max(0, idx-3), min(len(blocks), idx+4)):
                context_block = blocks[i]
                marker = ">>>" if i == idx else "   "
                print(f"{marker} [{i}] x0={context_block[0]:.2f}, y0={context_block[1]:.2f}: '{context_block[4].strip()[:60]}'")
    
    doc.close()

if __name__ == "__main__":
    pdf_path = r"D:\steel\storage\m\drawings\a111_0.pdf"
    try:
        inspect_detailed(pdf_path)
    except Exception as e:
        print(f"Error: {e}")
