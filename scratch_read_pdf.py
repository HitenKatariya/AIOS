import pypdf

reader = pypdf.PdfReader("docs/AI OS – Autonomous Personal & Business Operating System.pdf")
print("Total pages:", len(reader.pages))

with open("docs/pdf_content.txt", "w", encoding="utf-8") as f:
    for idx, page in enumerate(reader.pages):
        f.write(f"--- PAGE {idx + 1} ---\n")
        f.write(page.extract_text() or "")
        f.write("\n\n")

print("Done extracting!")
