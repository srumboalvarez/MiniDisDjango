import pypdf
import os

pdf_path = "Accés a Dades - BA3 Practica Albarans - Django.pdf"
output_path = "pdf_content.txt"

try:
    reader = pypdf.PdfReader(pdf_path)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(f"Number of pages: {len(reader.pages)}\n\n")
        
        for i, page in enumerate(reader.pages):
            text = page.extract_text()
            f.write(f"--- Page {i+1} ---\n")
            f.write(text)
            f.write("\n------------------\n\n")
            
    print(f"Successfully extracted text to {output_path}")
        
except Exception as e:
    print(f"Error reading PDF: {e}")
