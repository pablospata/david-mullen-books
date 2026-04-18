import os
import glob
import pytesseract
from PIL import Image

def process_images_to_text(input_folder, output_file):
    print(f"Starting OCR on images in {input_folder}...")
    
    # Get all png files and sort them alphabetically (page_0001.png, page_0002.png, etc.)
    image_files = sorted(glob.glob(os.path.join(input_folder, "*.png")))
    
    if not image_files:
        print("No PNG images found!")
        return
        
    print(f"Found {len(image_files)} images.")
    
    with open(output_file, 'w', encoding='utf-8') as f:
        for idx, img_path in enumerate(image_files, 1):
            print(f"[{idx}/{len(image_files)}] Running OCR on {os.path.basename(img_path)}...")
            try:
                # Run OCR
                text = pytesseract.image_to_string(Image.open(img_path), lang='eng')
                
                # Clean up text
                clean_text = "\n".join([line.strip() for line in text.split('\n') if line.strip()])
                
                # Write to file
                f.write(f"\n\n--- Page {idx} ---\n\n")
                f.write(clean_text)
                
            except Exception as e:
                print(f"Error processing {img_path}: {e}")

    print(f"\nOCR Complete! Text saved to {output_file}")

if __name__ == "__main__":
    process_images_to_text(
        "/home/pablo/Documentos/david-mullen-books/raw_pages",
        "/home/pablo/Documentos/david-mullen-books/full_book.txt"
    )
