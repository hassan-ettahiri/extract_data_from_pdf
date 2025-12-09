#!/usr/bin/env python3
import fitz
import json
import re
import sys

# ---------------------------------
# CONFIG – TABLE COLUMNS
# ---------------------------------
columns = [
    "N° Ech.",
    "SNIT",
    "Date Naiss.",
    "Date Der. Vel.",
    "N° Lact.",
    "N° Ctrl.",
    "Qte Lait",
    "MG",
    "MP",
    "Lact.",
    "EST",
    "ESD",
    "UREE",
    "CELL",
    "Qte Midi",
    "Qte Soir",
    "Qte Matin"
]

# ---------------------------------
# EXTRACT FULL TEXT FROM PDF
# ---------------------------------
def extract_text(path):
    doc = fitz.open(path)
    return "".join([page.get_text() for page in doc])


# ---------------------------------
# MAIN MERGED SCRIPT
# ---------------------------------
def pdf_to_json(pdf_path):

    text = extract_text(pdf_path)
    lines = text.split("\n")

    # --------------------------
    # PART 1 = HEADER INFO
    # --------------------------
    eleveur = None
    controleur = None
    date_controle = None

    for i, line in enumerate(lines):

        if "Eleveur :" in line:
            if i >= 2:
                eleveur = lines[i - 2].strip()

        if "Contrôleurs" in line or "Controleurs" in line:
            if i >= 2:
                controleur = lines[i - 2].strip()

        if "Date Contrôle" in line or "Date Controle" in line:
            parts = line.split(":")
            if len(parts) > 1:
                date_controle = parts[1].strip()

    header_object = {
        "Eleveur": eleveur,
        "Controleurs": controleur,
        "Date_Controle": date_controle
    }

    # --------------------------
    # PART 2 = TABLE ROW EXTRACTION
    # strict MAR animal ID detection
    # --------------------------
    records = []

    for i, line in enumerate(lines):

        # MAR code pattern like MAR03BF001609559
        if re.search(r"\bMAR\d{2}[A-Z]{2}\d{9}\b", line):

            start = max(0, i - 1)
            end = min(len(lines), i + 1 + 12)

            combined = " ".join([lines[j].strip() for j in range(start, end)])
            parts = combined.split()

            row = {}
            for idx, col in enumerate(columns):
                row[col] = parts[idx] if idx < len(parts) else ""

            records.append(row)

    # --------------------------
    # MERGE HEADER + TABLE
    # --------------------------
    final_json = [header_object] + records

    # --------------------------
    # AUTO OUTPUT NAME
    # pdf.pdf → pdf.json
    # --------------------------
    json_output = pdf_path.rsplit(".", 1)[0] + ".json"

    # --------------------------
    # SAVE FILE
    # --------------------------
    with open(json_output, "w", encoding="utf-8") as f:
        json.dump(final_json, f, indent=4, ensure_ascii=False)

    print(f"✔ JSON file saved as {json_output}")


# ---------------------------------
# ENTRY POINT
# ---------------------------------
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: ./pdf_to_json.py <pdf_file>")
        sys.exit(1)

    pdf_file = sys.argv[1]
    pdf_to_json(pdf_file)
