import time
import os
import mss
import mss.tools
import pytesseract
import pyautogui

def extract_chapter(output_file, num_pages):
    print(f"Starting extraction to {output_file} for {num_pages} pages...")
    print("Capturing will start in 3 seconds. Ensure the Kindle window is active!")
    time.sleep(15)
    
    with mss.mss() as sct:
        monitor = sct.monitors[0]  # Capture whole screen
        
        with open(output_file, 'a', encoding='utf-8') as f:
            for i in range(num_pages):
                print(f"--- Processing page {i+1}/{num_pages} ---")
                
                # Take screenshot
                img_path = f"/tmp/kindle_page_{i}.png"
                sct_img = sct.grab(monitor)
                mss.tools.to_png(sct_img.rgb, sct_img.size, output=img_path)
                
                # Run OCR
                print("- Running OCR...")
                text = pytesseract.image_to_string(img_path, lang='eng')
                
                # Clean up text a bit
                clean_text = "\n".join([line.strip() for line in text.split('\n') if line.strip()])
                
                # Append to file
                f.write(f"\n\n--- Page {i+1} ---\n\n")
                f.write(clean_text)
                
                # Press Right Arrow
                print("- Sending Right Arrow to advance page...")
                pyautogui.press('right')
                
                # Wait for page to load
                time.sleep(1.5)

    print(f"Extraction complete! Saved to {output_file}")

if __name__ == "__main__":
    # Extrayendo la Introducción (aproximadamente 6 páginas a este nivel de zoom)
    extract_chapter("/home/pablo/Documentos/david-mullen-books/00_introduction.txt", 6)
