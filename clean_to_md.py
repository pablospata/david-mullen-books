import re
import os

INPUT = "/home/pablo/Documentos/david-mullen-books/full_book.txt"
OUTPUT = "/home/pablo/Documentos/david-mullen-books/the_million_dollar_financial_services_practice.md"

# Known chapter titles (from the book's table of contents) for chapters where
# OCR may mangle the title or it spans multiple lines in weird ways.
CHAPTER_TITLES = {
    1: "The Concept Behind the Process",
    2: "Motivation",
    3: "The Numbers You Need to Succeed",
    4: "Niche Marketing",
    5: "Getting the Appointment",
    6: "The Appointment",
    7: "Turning Prospects into Clients",
    8: "Time Management for New Financial Advisors",
    9: "Balancing Clients and Prospects: The Next Step",
    10: "Wealth Management",
    11: "The Value Proposition",
    12: "Leveraging Clients to Get New Ones",
    13: "Expanding the Client Relationship",
    14: "Your Natural Market",
    15: "Client Retention",
    16: "Time Management and the Client Associate",
    17: "Teams",
    18: "The Millionaire Market",
    19: "Beyond a Million-Dollar Practice",
    20: "Seminars",
    21: "Event Marketing",
    22: "Marketing Through Social Media",
    23: "Networking",
    24: "Past Experience and Personal Contacts",
    25: "Adopt a Town",
    26: "Business Owners",
    27: "Realtors",
    28: "Executives",
    29: "Influencers",
    30: "Alumni Marketing",
    31: "Retirement Plans",
    32: "Retirees",
    33: "Money in Motion",
    34: "Nonprofits",
}

PART_TITLES = {
    1: "The Foundation",
    2: "Taking It to the Next Level",
    3: "Market Action Plans",
}

def clean_book(input_path, output_path):
    with open(input_path, 'r', encoding='utf-8') as f:
        raw = f.read()

    lines = raw.split('\n')
    cleaned = []

    # Patterns to SKIP entirely (junk lines from browser/OCR)
    skip_patterns = [
        r'^-+\s*Page\s+\d+\s*-+',                    # --- Page 123 ---
        r'^Page\s+\w+\s+of\s+\d+',                    # Page ix of 340 + 0%
        r'^Page\s+\d+\s+of\s+\d+',                    # Page 3 of 340
        r'read\.amazon\.com',                           # Amazon URL
        r'^EB\s+Kindle',                                # EB Kindle header
        r'^W\s+Kindle',                                 # W Kindle header  
        r'^B\s+Kindle',                                 # B Kindle
        r'^\*$',                                        # Lone asterisk
        r'^€\s*C',                                      # € Cc / € CG browser chrome
        r'^Kindle\s+(Library|a)',                        # Kindle Library
        r'^GT\s+Tel',                                    # GT Tel
        r'^\d+H\s+Or',                                  # 9H Or
        r'^DE\s+ciaraatl',                              # DE ciaraatl recon
        r'^LinrUcieraatt',                              # LinrUcieraatt
        r'^=kwl_kr',                                     # =kwl_kr...
        r'^eee\s',                                       # eee Page...
        r'^\(e\)\s*$',                                   # (e) alone on a line
        r'^(@)\s*$',                                     # (@) alone  
        r'^a\s+DOM$',                                    # a DOM
        r'^Cc$',                                         # Cc alone
        r'^Ra$',                                         # Ra alone
        r'^uy$',                                         # uy alone
        r'^Or$',                                         # Or alone
        r'^ray$',                                        # ray alone
        r'^\d+$',                                        # Lone numbers (page artifacts)
        r'^\d+\s+read\.',                                # 25 read.amazon...
        r'^GG\s+rt',                                     # GG rt)
        r'^GO\s+enc',                                    # GO enc
        r'^GSieceednicy',                                # GSieceednicy
        r'^Gomera$',                                     # Gomera
    ]
    skip_re = [re.compile(p, re.IGNORECASE) for p in skip_patterns]

    # Title line that repeats on every page
    title_line = "THE MILLION-DOLLAR FINANCIAL SERVICES PRACTICE: A PROVEN SYSTEM FOR BECOMING A TOP PRODUCER"

    for line in lines:
        stripped = line.strip()

        # Skip empty lines (we'll add our own spacing)
        if not stripped:
            continue

        # Skip the repeating book title header
        if stripped == title_line:
            continue
        
        # Skip junk lines
        if any(p.search(stripped) for p in skip_re):
            continue

        # Skip very short garbage lines (1-2 chars that are noise)
        if len(stripped) <= 2 and not stripped[0].isdigit():
            continue

        # Fix OCR chapter number spacing: "CHAPTER 1 O" -> "CHAPTER 10", "CHAPTER 2 3" -> "CHAPTER 23"
        chapter_spaced = re.match(r'^CHAPTER\s+(\d)\s+([O0-9])', stripped)
        if chapter_spaced:
            d1 = chapter_spaced.group(1)
            d2 = chapter_spaced.group(2).replace('O', '0')  # OCR sometimes reads 0 as O
            stripped = f"CHAPTER {d1}{d2}"

        # Remove leading single quote (OCR artifact from Kindle formatting)
        # Matches 'T, 'A, 'I etc. AND 'career, 'names etc.
        if stripped.startswith("'") and len(stripped) > 2 and stripped[1] != "'":
            stripped = stripped[1:]

        # Convert # at line start to bullet (OCR reads bullet symbol as #)
        if stripped.startswith('# ') and not stripped.startswith('# Chapter') and not stripped.startswith('# Part'):
            stripped = '- ' + stripped[2:]

        # Convert «+ and « at line start to bullet  
        if stripped.startswith('«+ '):
            stripped = '- ' + stripped[3:]
        elif stripped.startswith('« '):
            stripped = '- ' + stripped[2:]
        elif stripped.startswith('«'):
            stripped = '- ' + stripped[1:]

        # Clean (e) and (@) prefixes from line starts (but NOT "(e) PART" which is a book part header)
        if re.match(r'^\(e\)\s+', stripped) and not re.match(r'^\(e\)\s*PART', stripped, re.IGNORECASE):
            stripped = re.sub(r'^\(e\)\s+', '', stripped)
        if re.match(r'^\(@\)\s+', stripped):
            stripped = re.sub(r'^\(@\)\s+', '', stripped)

        # Remove trailing " >" artifacts from OCR  
        stripped = re.sub(r'\s+[>]$', '', stripped)

        cleaned.append(stripped)

    # Now detect structure and format as Markdown
    md_lines = []
    i = 0
    while i < len(cleaned):
        line = cleaned[i]

        # Detect PART headers: "(e) PART. 1" or "(e) PART. 2" etc.
        # These are the ONLY real book part headers.
        part_match = re.match(r'^\(e\)\s*PART\.?\s*(\d+)', line, re.IGNORECASE)
        if part_match:
            part_num = int(part_match.group(1))
            part_title = PART_TITLES.get(part_num, "")
            # Skip the next line if it contains the part title text (already known)
            if i + 1 < len(cleaned):
                next_line = cleaned[i + 1]
                # Check if next line is the part title we already know
                if part_title and part_title.upper().startswith(next_line.upper()[:10]):
                    i += 2
                else:
                    i += 1
            else:
                i += 1
            md_lines.append(f"\n---\n\n# Part {part_num}: {part_title}\n")
            continue

        # Detect CHAPTER headers
        chapter_match = re.match(r'^CHAPTER\s+(\d+)', line, re.IGNORECASE)
        if chapter_match:
            ch_num = int(chapter_match.group(1))
            ch_title = CHAPTER_TITLES.get(ch_num, "")
            
            # Skip lines that contain the chapter title (may span 1-3 lines)
            j = i + 1
            while j < len(cleaned) and j < i + 5:
                next_line = cleaned[j]
                # If it looks like body text (long paragraph), stop
                if len(next_line) > 150:
                    break
                # If it's all caps (a section header), stop
                if next_line == next_line.upper() and len(next_line) > 10:
                    break
                # If it starts with a known OCR garble for "THE FIRST STEP..."
                if re.match(r'^[\'\"]?[A-Z][a-z]', next_line) and len(next_line) > 100:
                    break
                j += 1
            
            md_lines.append(f"\n---\n\n# Chapter {ch_num}: {ch_title}\n")
            i = j
            continue

        # Detect ALL-CAPS section headers (like "BUILDING AND KEEPING MOTIVATION")
        # But NOT lines that start with common bullet prefixes
        if (line == line.upper() and 
            len(line) > 5 and 
            not line.startswith('+') and 
            not line.startswith('¢') and
            not line.startswith('#') and
            not line.startswith('-') and
            not line.startswith('*') and
            not re.match(r'^\d+\.', line) and
            len(line) < 120 and
            # Must have at least 2 words
            len(line.split()) >= 2 and
            # Exclude lines that are just noise
            not re.match(r'^[A-Z]{1,3}\s*$', line)):
            heading = line.title()
            md_lines.append(f"\n## {heading}\n")
            i += 1
            continue

        # Detect sub-headers: lines that match known sub-section patterns 
        subheader_patterns = [
            r'^Element \d+:',
            r'^Million-Dollar Producers ',
            r'^The Low-Percentage',
            r'^Your Reasons for',
            r'^The Notebook$',
            r'^A Simplified Financial',
            r'^Performance Monitoring$',
            r'^Goal \d+:',
            r'^The Bad Appointment$',
            r'^Follow-Up Letter$',
            r'^Follow-Up Call$',
            r'^Personal Information$',
            r'^Investment Information$',
            r'^Family Information$',
            r'^Retirement Information$',
            r'^Insurance and Estate Planning',
            r'^Liability Information$',
            r'^Optional: Net Worth$',
        ]
        if any(re.match(p, line) for p in subheader_patterns) and len(line) < 150:
            md_lines.append(f"\n### {line}\n")
            i += 1
            continue

        # Detect "FUNDAMENTAL TRUTH:" callouts
        if line.upper().startswith('FUNDAMENTAL TRUTH'):
            md_lines.append(f"\n> **FUNDAMENTAL TRUTH:**")
            i += 1
            # Next line is the truth itself
            if i < len(cleaned):
                md_lines.append(f"> {cleaned[i]}\n")
                i += 1
            continue

        # Bullet points - normalize to markdown
        if line.startswith('+ ') or line.startswith('¢ '):
            md_lines.append(f"- {line[2:]}")
            i += 1
            continue

        # Lines starting with "- " are already bullet points
        if line.startswith('- '):
            md_lines.append(line)
            i += 1
            continue

        # Numbered list items
        if re.match(r'^\d+[\.\)]\s+', line):
            md_lines.append(line)
            i += 1
            continue

        # Regular paragraph text
        md_lines.append(line)
        i += 1

    # Join and clean up excessive blank lines
    result = '\n'.join(md_lines)
    result = re.sub(r'\n{3,}', '\n\n', result)
    
    # Remove leftover junk fragments that slipped through
    result = re.sub(r'\na DOM\n', '\n', result)
    result = re.sub(r'\nB Kindle a\)\n', '\n', result)
    result = re.sub(r'\nCc\n', '\n', result)
    result = re.sub(r'\n(fe|ie)\s', '\n', result)  # OCR artifacts at line start
    
    # Add book title at the top
    header = """# The Million-Dollar Financial Services Practice
## A Proven System for Becoming a Top Producer
### By David J. Mullen, Jr.

---

"""
    result = header + result.strip() + '\n'

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(result)

    # Count some stats
    num_chapters = len(re.findall(r'^# Chapter', result, re.MULTILINE))
    num_parts = len(re.findall(r'^# Part', result, re.MULTILINE))
    num_sections = len(re.findall(r'^## ', result, re.MULTILINE))
    num_words = len(result.split())
    
    print(f"✅ Limpieza completa!")
    print(f"   Partes detectadas: {num_parts}")
    print(f"   Capítulos detectados: {num_chapters}")
    print(f"   Secciones detectadas: {num_sections}")
    print(f"   Palabras totales: {num_words:,}")
    print(f"   Archivo guardado en: {output_path}")

if __name__ == "__main__":
    clean_book(INPUT, OUTPUT)
