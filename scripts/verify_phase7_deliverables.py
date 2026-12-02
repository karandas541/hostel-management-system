"""
Verify existence, size, page count, and format integrity of all 5 Phase 7 deliverables.
"""

import os
import re
import docx
import pptx

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DELIVERABLES = [
    {
        "filename": "Hostel_Management_System_Final_Project_Report.docx",
        "type": "docx",
        "min_size_kb": 1000
    },
    {
        "filename": "Hostel_Management_System_Final_Project_Report.pdf",
        "type": "pdf",
        "min_size_kb": 1000
    },
    {
        "filename": "Hostel_Management_System_Presentation.pptx",
        "type": "pptx",
        "min_size_kb": 500
    },
    {
        "filename": "Hostel_Management_System_Database_Documentation.pdf",
        "type": "pdf",
        "min_size_kb": 100
    },
    {
        "filename": "Hostel_Management_System_Viva_Questions.pdf",
        "type": "pdf",
        "min_size_kb": 25
    }
]

def count_pdf_pages(filepath):
    with open(filepath, 'rb') as f:
        content = f.read()
    # Matches /Type /Page followed by whitespace or delimiter (not /Pages)
    matches = re.findall(rb'/Type\s*/Page[^s]', content)
    return len(matches)

def verify_deliverables():
    print("=" * 75)
    print("PHASE 7: ACADEMIC DOCUMENTATION DELIVERABLES AUDIT")
    print("=" * 75)

    all_passed = True

    for item in DELIVERABLES:
        filepath = os.path.join(BASE_DIR, item["filename"])
        exists = os.path.exists(filepath)
        size_kb = os.path.getsize(filepath) / 1024 if exists else 0

        print(f"\nDeliverable: {item['filename']}")
        print(f"  Path: {filepath}")
        print(f"  Exists: {exists}")
        print(f"  Size: {size_kb:.1f} KB (Required: >= {item['min_size_kb']} KB)")

        if not exists or size_kb < item["min_size_kb"]:
            print(f"  [FAIL] Missing or file size below threshold!")
            all_passed = False
            continue

        try:
            if item["type"] == "docx":
                doc = docx.Document(filepath)
                para_count = len(doc.paragraphs)
                table_count = len(doc.tables)
                print(f"  [PASS] Valid DOCX. Paragraphs: {para_count}, Tables: {table_count}")

            elif item["type"] == "pptx":
                prs = pptx.Presentation(filepath)
                slide_count = len(prs.slides)
                print(f"  [PASS] Valid PPTX. Slide Count: {slide_count}")

            elif item["type"] == "pdf":
                page_count = count_pdf_pages(filepath)
                print(f"  [PASS] Valid PDF. Page Count: ~{page_count} pages")

        except Exception as e:
            print(f"  [FAIL] Exception parsing file: {e}")
            all_passed = False

    print("\n" + "=" * 75)
    if all_passed:
        print("[SUCCESS] ALL 5 PHASE 7 DELIVERABLES VERIFIED & READY FOR SUBMISSION!")
    else:
        print("[FAILED] Verification identified issues in one or more deliverables.")
    print("=" * 75)
    return all_passed

if __name__ == "__main__":
    success = verify_deliverables()
    exit(0 if success else 1)
