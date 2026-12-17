from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak

ROOT = Path(__file__).parent
SOURCE = ROOT / "Lab7_Report_70151283.md"
OUTPUT = ROOT / "Lab7_Report_70151283.pdf"
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="Body9", parent=styles["BodyText"], fontSize=8.7, leading=11.5, spaceAfter=5))
styles.add(ParagraphStyle(name="H1x", parent=styles["Heading1"], fontSize=18, leading=22, textColor=colors.HexColor("#20243a"), spaceBefore=8, spaceAfter=8))
styles.add(ParagraphStyle(name="H2x", parent=styles["Heading2"], fontSize=12.5, leading=15, textColor=colors.HexColor("#263b67"), spaceBefore=9, spaceAfter=5))
styles.add(ParagraphStyle(name="Titlex", parent=styles["Title"], fontSize=23, leading=28, alignment=1, textColor=colors.HexColor("#20243a")))
styles.add(ParagraphStyle(name="Cell", parent=styles["BodyText"], fontSize=7.2, leading=8.5))
styles.add(ParagraphStyle(name="HeaderCell", parent=styles["Cell"], textColor=colors.white))

def clean(text):
    return text.replace("**", "").replace("`", "")

story = []
lines = SOURCE.read_text(encoding="utf-8").splitlines()
i = 0
while i < len(lines):
    line = lines[i].strip()
    if not line:
        story.append(Spacer(1, 2)); i += 1; continue
    if line.startswith("# "):
        story.append(Paragraph(clean(line[2:]), styles["Titlex"])); i += 1; continue
    if line.startswith("## "):
        story.append(Paragraph(clean(line[3:]), styles["H1x"])); i += 1; continue
    if line.startswith("### "):
        story.append(Paragraph(clean(line[4:]), styles["H2x"])); i += 1; continue
    if line.startswith("- "):
        story.append(Paragraph("&#8226; " + clean(line[2:]), styles["Body9"])); i += 1; continue
    if line.startswith("1. ") or line.startswith("2. ") or line.startswith("3. "):
        story.append(Paragraph(clean(line), styles["Body9"])); i += 1; continue
    if line.startswith("|") and i + 1 < len(lines) and lines[i + 1].strip().startswith("|---"):
        rows = []
        while i < len(lines) and lines[i].strip().startswith("|"):
            cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
            if not all(set(c) <= set("-:") for c in cells):
                cell_style = styles["HeaderCell"] if not rows else styles["Cell"]
                rows.append([Paragraph(clean(c), cell_style) for c in cells])
            i += 1
        table = Table(rows, colWidths=[170 * mm / len(rows[0]) for _ in rows[0]], repeatRows=1)
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#263b67")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), .35, colors.HexColor("#ccd2dd")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("PADDING", (0, 0), (-1, -1), 4),
        ]))
        story += [table, Spacer(1, 5)]
        continue
    story.append(Paragraph(clean(line), styles["Body9"])); i += 1

doc = SimpleDocTemplate(str(OUTPUT), pagesize=A4, rightMargin=18 * mm, leftMargin=18 * mm, topMargin=15 * mm, bottomMargin=15 * mm, title="Lab 7 Report 70151283")
doc.build(story)
print(OUTPUT)
