#!/usr/bin/env python3
"""
Divide el archivo Markdown completo del libro en capítulos individuales.
Uso: python3 scripts/split-chapters.py the_million_dollar_financial_services_practice.md
"""

import re
import os
import sys
from pathlib import Path

# Definición de las secciones del libro con sus nombres de archivo
SECTIONS = [
    # (regex del header, nombre de archivo)
    (r"^# The Million-Dollar Financial Services Practice", "00-title-and-acknowledgments"),
    (r"^# Part 1: The Foundation", "00-part1-introduction"),
    (r"^# Chapter 1:", "01-the-concept-behind-the-process"),
    (r"^# Chapter 2:", "02-motivation"),
    (r"^# Chapter 3:", "03-the-numbers-you-need-to-succeed"),
    (r"^# Chapter 4:", "04-niche-marketing"),
    (r"^# Chapter 5:", "05-getting-the-appointment"),
    (r"^# Chapter 6:", "06-the-appointment"),
    (r"^# Chapter 7:", "07-turning-prospects-into-clients"),
    (r"^# Chapter 8:", "08-time-management-for-new-advisors"),
    (r"^# Part 2:", "00-part2-introduction"),
    (r"^# Chapter 9:", "09-balancing-clients-and-prospects"),
    (r"^# Chapter 10:", "10-wealth-management"),
    (r"^# Chapter 11:", "11-the-value-proposition"),
    (r"^# Chapter 12:", "12-leveraging-clients"),
    (r"^# Chapter 13:", "13-expanding-the-client-relationship"),
    (r"^# Chapter 14:", "14-your-natural-market"),
    (r"^# Chapter 15:", "15-client-retention"),
    (r"^# Chapter 16:", "16-time-management-and-client-associate"),
    (r"^# Chapter 17:", "17-teams"),
    (r"^# Chapter 18:", "18-the-millionaire-market"),
    (r"^# Chapter 19:", "19-beyond-a-million-dollar-practice"),
    (r"^# Part 3:", "00-part3-introduction"),
    (r"^# Chapter 20:", "20-seminars"),
    (r"^# Chapter 21:", "21-event-marketing"),
    (r"^# Chapter 22:", "22-marketing-through-social-media"),
    (r"^# Chapter 23:", "23-networking"),
    (r"^# Chapter 24:", "24-past-experience-and-personal-contacts"),
    (r"^# Chapter 25:", "25-adopt-a-town"),
    (r"^# Chapter 26:", "26-business-owners"),
    (r"^# Chapter 27:", "27-realtors"),
    (r"^# Chapter 28:", "28-executives"),
    (r"^# Chapter 29:", "29-influencers"),
    (r"^# Chapter 30:", "30-alumni-marketing"),
    (r"^# Chapter 31:", "31-retirement-plans"),
    (r"^# Chapter 32:", "32-retirees"),
    (r"^# Chapter 33:", "33-money-in-motion"),
    (r"^# Chapter 34:", "34-nonprofits"),
]


def split_book(md_path):
    base_dir = Path(md_path).parent
    src_dir = base_dir / "src"
    src_dir.mkdir(exist_ok=True)

    with open(md_path, "r", encoding="utf-8") as f:
        content = f.read()

    lines = content.split("\n")

    # Find the start line of each section
    section_starts = []
    for i, line in enumerate(lines):
        for regex, filename in SECTIONS:
            if re.match(regex, line):
                section_starts.append((i, filename, line.strip()))
                break

    # Extract each section
    for idx, (start, filename, header) in enumerate(section_starts):
        if idx + 1 < len(section_starts):
            end = section_starts[idx + 1][0]
        else:
            end = len(lines)

        # Get the section content, strip trailing separators
        section_lines = lines[start:end]
        # Remove trailing --- and blank lines
        while section_lines and section_lines[-1].strip() in ("---", ""):
            section_lines.pop()

        section_content = "\n".join(section_lines) + "\n"

        output_path = src_dir / f"{filename}.txt"
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(section_content)

        line_count = len(section_lines)
        print(f"  ✓ {filename}.txt ({line_count} líneas) — {header[:60]}")

    print(f"\n✅ {len(section_starts)} archivos generados en {src_dir}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python3 scripts/split-chapters.py <archivo.md>")
        sys.exit(1)

    md_path = sys.argv[1]
    if not os.path.isabs(md_path):
        md_path = os.path.join(os.getcwd(), md_path)

    if not os.path.exists(md_path):
        print(f"Error: No se encontró '{md_path}'")
        sys.exit(1)

    print(f"Dividiendo: {os.path.basename(md_path)}\n")
    split_book(md_path)
