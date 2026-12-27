"""Make three fictional PDF resumes in ../sample_resumes for demos."""
from pathlib import Path

from reportlab.pdfgen import canvas

RESUMES = {
    "asha_menon.pdf": [
        "Asha Menon", "asha.menon@example.com", "+91 90000 00001",
        "Education: M.Tech in Computer Science, 2021",
        "Experience: 3 years teaching as a lecturer (2022 - 2025)",
        "Skills: Teaching, Research, Data Structures, Algorithms, Communication, Python",
    ],
    "karthik_raj.pdf": [
        "Karthik Raj", "karthik.raj@example.com", "+91 90000 00002",
        "Education: M.Sc Computer Science, 2024",
        "Experience: 1 year as a teaching assistant",
        "Skills: Teaching, Python, SQL, Data Structures",
    ],
    "divya_s.pdf": [
        "Divya S", "divya.s@example.com", "+91 90000 00003",
        "Education: Diploma in Commerce, 2023",
        "Experience: retail billing and customer service",
        "Skills: Excel, Sales",
    ],
}

folder = Path(__file__).resolve().parent.parent / "sample_resumes"
folder.mkdir(exist_ok=True)
for filename, lines in RESUMES.items():
    page = canvas.Canvas(str(folder / filename))
    for i, line in enumerate(lines):
        page.drawString(60, 780 - 22 * i, line)
    page.save()
print(f"Created {len(RESUMES)} sample resumes in {folder}")
