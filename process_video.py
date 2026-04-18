import os
import pytesseract
from PIL import Image, ImageSequence
import sys
import time

def extract_text_from_video(webp_path, output_txt):
    print(f"Opening video {webp_path}...")
    im = Image.open(webp_path)
    pages_text = []

    print("Extracting frames and processing OCR...")
    # Iterate through all frames but only sample one every 4 frames 
    frames = list(ImageSequence.Iterator(im))
    print(f"Total frames: {len(frames)}")
    
    last_text = ""
    for i in range(0, len(frames), 5):
        frame = frames[i]
        text = pytesseract.image_to_string(frame, lang='eng')
        clean_text = "\n".join([line.strip() for line in text.split('\n') if line.strip()])
        
        # Deduplication based on text
        # If the text is larger than 50 chars AND significantly different from last page
        if len(clean_text) > 50 and clean_text != last_text:
            # Maybe the page is transitioning, check if it's very close to existing pages
            is_duplicate = False
            for prev_text in pages_text[-2:]:
                if clean_text[:200] in prev_text or prev_text[:200] in clean_text:
                    is_duplicate = True
            
            if not is_duplicate:
                print(f"Extracted new page payload at frame {i}")
                pages_text.append(clean_text)
                last_text = clean_text

    print(f"\nWriting {len(pages_text)} extracted pages to {output_txt}...")
    with open(output_txt, 'w', encoding='utf-8') as f:
        for idx, pt in enumerate(pages_text):
            f.write(f"\n\n--- Extracted Page {idx+1} ---\n\n")
            f.write(pt)

    print("Done!")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        pass
    else:
        extract_text_from_video(sys.argv[1], sys.argv[2])
