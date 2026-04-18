import pytesseract
from PIL import Image
import sys

files = [
    "/home/pablo/.gemini/antigravity/brain/2358c467-a166-442b-a186-f52027395c3a/check_chapter_1_1776004160909.png",
    "/home/pablo/.gemini/antigravity/brain/2358c467-a166-442b-a186-f52027395c3a/locate_chapter_1_1776004172259.png",
    "/home/pablo/.gemini/antigravity/brain/2358c467-a166-442b-a186-f52027395c3a/page_4_check_1776004182438.png",
    "/home/pablo/.gemini/antigravity/brain/2358c467-a166-442b-a186-f52027395c3a/page_6_check_1776004193005.png"
]

out = "/home/pablo/Documentos/david-mullen-books/00_introduction_test.txt"

pages = []
for f in files:
    try:
        im = Image.open(f)
        text = pytesseract.image_to_string(im, lang='eng')
        clean = "\n".join([line.strip() for line in text.split('\n') if line.strip()])
        pages.append(clean)
    except Exception as e:
        print(f"Error {f}: {e}")

with open(out, "w") as f:
    for i, p in enumerate(pages):
        f.write(f"\n\n--- OCR PAGE {i} ---\n")
        f.write(p)
print("Done OCR")
