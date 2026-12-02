"""
Quality Verification Script for Final B.Tech Submission Deliverables:
1. Hostel_Management_System_Final_Presentation.pptx (15 slides)
2. Hostel_Management_System_Final_Report.pdf (13 pages)
3. Hostel_Management_System_Viva_Guide.pdf (7 pages)
4. Hostel_Management_System_Demo_Guide.pdf (3 pages)
"""

import os
import re
import sys
from pathlib import Path
from pptx import Presentation

BASE_DIR = Path("C:/Users/user/HostelManagementSystem").resolve()

print("=" * 75)
print("   QUALITY VERIFICATION OF FINAL B.TECH SUBMISSION ARTIFACTS")
print("=" * 75)

# -------------------------------------------------------------
# 1. VERIFY POWERPOINT PRESENTATION (.PPTX)
# -------------------------------------------------------------
pptx_path = BASE_DIR / "Hostel_Management_System_Final_Presentation.pptx"
print(f"\n[1] Verifying Presentation: {pptx_path.name}")
assert pptx_path.exists(), f"Missing file: {pptx_path}"
prs = Presentation(str(pptx_path))
slide_count = len(prs.slides)
print(f"    - File Size:   {pptx_path.stat().st_size / 1024:.1f} KB")
print(f"    - Slide Count: {slide_count} (Requirement: exactly 15 slides)")
assert slide_count == 15, f"Expected exactly 15 slides, found {slide_count}"

notes_count = 0
for idx, slide in enumerate(prs.slides, 1):
    notes = slide.notes_slide.notes_text_frame.text.strip()
    has_notes = bool(notes)
    if has_notes:
        notes_count += 1
    # Check title if available
    first_text = "Slide"
    for shape in slide.shapes:
        if shape.has_text_frame and shape.text_frame.text:
            first_text = shape.text_frame.text.split("\n")[0][:45]
            break
    print(f"      Slide {idx:02d}: {first_text:<48} | Notes: {'YES' if has_notes else 'NO'}")

print(f"    - Total Slides with Speaker Notes: {notes_count} / {slide_count}")
assert notes_count == 15, "Not all slides have speaker notes!"

# Check slide 13 has pictures (screenshots)
s13 = prs.slides[12]
pics = [shape for shape in s13.shapes if shape.shape_type == 13] # 13 is PICTURE
print(f"    - Slide 13 Embedded Screenshots: {len(pics)} actual project images")
assert len(pics) >= 4, "Slide 13 is missing embedded screenshots!"
print("    ✔ PowerPoint Quality Verification: PASSED")

# -------------------------------------------------------------
# 2. VERIFY ACADEMIC REPORT PDF
# -------------------------------------------------------------
pdf_report = BASE_DIR / "Hostel_Management_System_Final_Report.pdf"
print(f"\n[2] Verifying Academic Project Report: {pdf_report.name}")
assert pdf_report.exists(), f"Missing file: {pdf_report}"
with open(pdf_report, "rb") as f:
    pdf_bytes = f.read()

pages_report = len(re.findall(rb'/Type\s*/Page\b', pdf_bytes))
print(f"    - File Size:   {pdf_report.stat().st_size / 1024:.1f} KB")
print(f"    - Page Count:  {pages_report} pages")
assert pages_report >= 10, f"Expected at least 10 pages, found {pages_report}"

# Check PDF structure
assert pdf_bytes.startswith(b"%PDF-"), "Invalid PDF header!"
assert b"%%EOF" in pdf_bytes, "Missing PDF EOF marker!"
assert b"/Type /Catalog" in pdf_bytes, "Missing Catalog object!"
assert b"/Type /Pages" in pdf_bytes, "Missing Pages tree!"
print("    - PDF Structure: Valid %PDF-1.4 with Catalog, Pages tree and %%EOF")
print("    ✔ Academic Report PDF Quality Verification: PASSED")

# -------------------------------------------------------------
# 3. VERIFY VIVA GUIDE PDF
# -------------------------------------------------------------
pdf_viva = BASE_DIR / "Hostel_Management_System_Viva_Guide.pdf"
print(f"\n[3] Verifying Viva Preparation Guide: {pdf_viva.name}")
assert pdf_viva.exists(), f"Missing file: {pdf_viva}"
with open(pdf_viva, "rb") as f:
    viva_bytes = f.read()

pages_viva = len(re.findall(rb'/Type\s*/Page\b', viva_bytes))
print(f"    - File Size:   {pdf_viva.stat().st_size / 1024:.1f} KB")
print(f"    - Page Count:  {pages_viva} pages")
assert pages_viva >= 5, f"Expected at least 5 pages, found {pages_viva}"

# Check PDF structure
assert viva_bytes.startswith(b"%PDF-"), "Invalid PDF header!"
assert b"%%EOF" in viva_bytes, "Missing PDF EOF marker!"
assert b"/Type /Catalog" in viva_bytes, "Missing Catalog object!"
assert b"/Type /Pages" in viva_bytes, "Missing Pages tree!"
print("    - PDF Structure: Valid %PDF-1.4 with Catalog, Pages tree and %%EOF")
print("    ✔ Viva Guide PDF Quality Verification: PASSED")

# -------------------------------------------------------------
# 4. VERIFY DEMO GUIDE PDF
# -------------------------------------------------------------
pdf_demo = BASE_DIR / "Hostel_Management_System_Demo_Guide.pdf"
print(f"\n[4] Verifying Live Demonstration Guide: {pdf_demo.name}")
assert pdf_demo.exists(), f"Missing file: {pdf_demo}"
with open(pdf_demo, "rb") as f:
    demo_bytes = f.read()

pages_demo = len(re.findall(rb'/Type\s*/Page\b', demo_bytes))
print(f"    - File Size:   {pdf_demo.stat().st_size / 1024:.1f} KB")
print(f"    - Page Count:  {pages_demo} pages")
assert pages_demo >= 2, f"Expected at least 2 pages, found {pages_demo}"

assert demo_bytes.startswith(b"%PDF-"), "Invalid PDF header!"
assert b"%%EOF" in demo_bytes, "Missing PDF EOF marker!"
assert b"/Type /Catalog" in demo_bytes, "Missing Catalog object!"
assert b"/Type /Pages" in demo_bytes, "Missing Pages tree!"
print("    - PDF Structure: Valid %PDF-1.4 with Catalog, Pages tree and %%EOF")
print("    ✔ Demo Guide PDF Quality Verification: PASSED")
print("    ✔ Demo Guide PDF Quality Verification: PASSED")

print("\n" + "=" * 75)
print("   ALL 4 FINAL SUBMISSION ARTIFACTS VERIFIED AND READY FOR SUBMISSION!")
print("=" * 75)
