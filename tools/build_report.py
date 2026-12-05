"""
Build report/report.pdf from the markdown section files.
Covers Parts 1, 2, 4 (written findings), 6 and 7 as required by the assessment.
"""
import pathlib, re
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak, KeepTogether
)
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT  = ROOT / "report" / "report.pdf"
OUT.parent.mkdir(exist_ok=True)

# ── Styles ────────────────────────────────────────────────────────────────────
styles = getSampleStyleSheet()

DARK_BLUE  = colors.HexColor("#1F4E79")
MID_BLUE   = colors.HexColor("#2E75B6")
LIGHT_BLUE = colors.HexColor("#DEEAF1")
ORANGE     = colors.HexColor("#C55A11")
GREEN      = colors.HexColor("#375623")
RED        = colors.HexColor("#C00000")
GREY_BG    = colors.HexColor("#F2F2F2")
WHITE      = colors.white

def style(name, parent="Normal", **kw):
    s = ParagraphStyle(name, parent=styles[parent], **kw)
    return s

H1 = style("H1", "Heading1", fontSize=20, textColor=WHITE,
           backColor=DARK_BLUE, spaceAfter=6, spaceBefore=18,
           leftIndent=-1*cm, rightIndent=-1*cm, leading=28,
           borderPad=8, fontName="Helvetica-Bold")

H2 = style("H2", "Heading2", fontSize=14, textColor=DARK_BLUE,
           spaceBefore=14, spaceAfter=4, fontName="Helvetica-Bold",
           borderWidth=0, borderColor=DARK_BLUE,
           underlineWidth=1, underlineOffset=-2)

H3 = style("H3", "Heading3", fontSize=11, textColor=MID_BLUE,
           spaceBefore=10, spaceAfter=3, fontName="Helvetica-Bold")

BODY = style("Body", fontSize=9, leading=14, spaceAfter=6, alignment=TA_JUSTIFY)

CODE = style("Code", "Code", fontSize=7.5, leading=11, fontName="Courier",
             backColor=GREY_BG, leftIndent=12, rightIndent=12,
             spaceAfter=6, spaceBefore=4)

BULLET = style("Bullet", fontSize=9, leading=13, leftIndent=16, bulletIndent=6,
               spaceAfter=3)

META = style("Meta", fontSize=8, textColor=colors.grey, spaceAfter=2)

TITLE_MAIN = style("TitleMain", fontSize=26, textColor=WHITE,
                   fontName="Helvetica-Bold", alignment=TA_CENTER, leading=32)
TITLE_SUB  = style("TitleSub",  fontSize=13, textColor=LIGHT_BLUE,
                   fontName="Helvetica", alignment=TA_CENTER, leading=18)

# ── Helpers ───────────────────────────────────────────────────────────────────
def hr():
    return HRFlowable(width="100%", thickness=0.5,
                      color=colors.HexColor("#BFBFBF"), spaceAfter=6, spaceBefore=4)

def add_heading(story, text, level=1):
    if level == 1:
        story.append(Spacer(1, 0.3*cm))
        story.append(Paragraph(f"  {text}", H1))
    elif level == 2:
        story.append(Spacer(1, 0.2*cm))
        story.append(Paragraph(text, H2))
        story.append(hr())
    else:
        story.append(Paragraph(text, H3))

def add_para(story, text):
    # Simple markdown-ish: bold **text**, inline code `code`
    text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)
    text = re.sub(r'`([^`]+)`', r'<font name="Courier" size="8" color="#C55A11">\1</font>', text)
    story.append(Paragraph(text, BODY))

def parse_md_section(path):
    """Parse a markdown file into (heading_level, text) tuples."""
    lines = pathlib.Path(path).read_text(encoding="utf-8").splitlines()
    items = []
    buf = []
    for line in lines:
        if line.startswith("### "):
            if buf: items.append(("text", "\n".join(buf).strip())); buf = []
            items.append(("h3", line[4:].strip()))
        elif line.startswith("## "):
            if buf: items.append(("text", "\n".join(buf).strip())); buf = []
            items.append(("h2", line[3:].strip()))
        elif line.startswith("# "):
            if buf: items.append(("text", "\n".join(buf).strip())); buf = []
            items.append(("h1", line[2:].strip()))
        else:
            buf.append(line)
    if buf: items.append(("text", "\n".join(buf).strip()))
    return items

def render_md_block(story, text):
    """Render a markdown text block: tables, code fences, bullets, paragraphs."""
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]

        # Code fence
        if line.strip().startswith("```"):
            code_lines = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i].replace("&","&amp;").replace("<","&lt;").replace(">","&gt;"))
                i += 1
            if code_lines:
                story.append(Paragraph("<br/>".join(code_lines), CODE))
            i += 1
            continue

        # Markdown table
        if line.startswith("|") and i + 1 < len(lines) and lines[i+1].startswith("|---"):
            table_lines = [line]
            i += 1
            while i < len(lines) and lines[i].startswith("|"):
                if not lines[i].startswith("|---"):
                    table_lines.append(lines[i])
                i += 1
            # Build table data
            data = []
            for tl in table_lines:
                cells = [c.strip() for c in tl.strip().strip("|").split("|")]
                data.append(cells)
            if data:
                col_w = (16*cm) / max(len(r) for r in data)
                col_widths = [col_w] * len(data[0])
                # Header row style
                tbl_data = []
                for ri, row in enumerate(data):
                    styled = []
                    for cell in row:
                        cell = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', cell)
                        cell = re.sub(r'`([^`]+)`', r'<font name="Courier" size="7">\1</font>', cell)
                        fs = 8 if ri > 0 else 8
                        st = ParagraphStyle("tc", fontSize=fs, leading=11,
                                            fontName="Helvetica-Bold" if ri==0 else "Helvetica")
                        styled.append(Paragraph(cell, st))
                    tbl_data.append(styled)
                tbl = Table(tbl_data, colWidths=col_widths, repeatRows=1)
                tbl.setStyle(TableStyle([
                    ("BACKGROUND", (0,0), (-1,0), DARK_BLUE),
                    ("TEXTCOLOR",  (0,0), (-1,0), WHITE),
                    ("BACKGROUND", (0,1), (-1,-1), WHITE),
                    ("ROWBACKGROUNDS", (0,1), (-1,-1), [WHITE, LIGHT_BLUE]),
                    ("GRID",       (0,0), (-1,-1), 0.3, colors.HexColor("#CCCCCC")),
                    ("VALIGN",     (0,0), (-1,-1), "TOP"),
                    ("TOPPADDING", (0,0), (-1,-1), 4),
                    ("BOTTOMPADDING",(0,0),(-1,-1),4),
                    ("LEFTPADDING", (0,0),(-1,-1), 5),
                ]))
                story.append(tbl)
                story.append(Spacer(1, 0.2*cm))
            continue

        # Bullet
        if line.startswith("- ") or line.startswith("* "):
            text_b = line[2:].strip()
            text_b = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text_b)
            text_b = re.sub(r'`([^`]+)`', r'<font name="Courier" size="8" color="#C55A11">\1</font>', text_b)
            story.append(Paragraph(f"• {text_b}", BULLET))
            i += 1
            continue

        # Numbered list
        if re.match(r'^\d+\.\s', line):
            text_b = re.sub(r'^\d+\.\s', '', line).strip()
            text_b = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text_b)
            story.append(Paragraph(f"• {text_b}", BULLET))
            i += 1
            continue

        # Horizontal rule
        if line.strip() in ("---", "***", "___"):
            story.append(hr()); i += 1; continue

        # Empty line → spacer
        if not line.strip():
            story.append(Spacer(1, 0.15*cm)); i += 1; continue

        # Normal paragraph
        add_para(story, line.strip())
        i += 1

# ── Build story ───────────────────────────────────────────────────────────────
story = []
W, H = A4

# ── Cover page ────────────────────────────────────────────────────────────────
story.append(Spacer(1, 2*cm))
cover_data = [[Paragraph("QA Engineer Take-Home Assessment", TITLE_MAIN)]]
cover_tbl = Table(cover_data, colWidths=[16*cm])
cover_tbl.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,-1), DARK_BLUE),
    ("TOPPADDING",    (0,0),(-1,-1), 20),
    ("BOTTOMPADDING", (0,0),(-1,-1), 20),
    ("LEFTPADDING",   (0,0),(-1,-1), 12),
    ("RIGHTPADDING",  (0,0),(-1,-1), 12),
]))
story.append(cover_tbl)
story.append(Spacer(1, 0.5*cm))
for sub in [
    "Algohire Technologies · QA Engineer (Fresher, 0–1 year)",
    "Assessment submission · 2026-12-05 / 06",
    "Website tested: automationintesting.online (Shady Meadows B&B, v2.2)",
    "API tested: restful-booker.herokuapp.com",
    "Environment: Windows 11 · Chromium 159.0.8154.6 · 1440×900",
]:
    story.append(Paragraph(sub, TITLE_SUB))
story.append(Spacer(1, 1.5*cm))

# TOC-like summary table
toc_data = [
    [Paragraph("Part", ParagraphStyle("th", fontSize=9, fontName="Helvetica-Bold", textColor=WHITE)),
     Paragraph("Title", ParagraphStyle("th", fontSize=9, fontName="Helvetica-Bold", textColor=WHITE)),
     Paragraph("Weight", ParagraphStyle("th", fontSize=9, fontName="Helvetica-Bold", textColor=WHITE))],
    ["1", "Product Understanding", "10%"],
    ["2", "Exploratory Testing (3 sessions)", "10%"],
    ["3", "Test Case Design (35 cases, summary)", "20%"],
    ["4", "API Testing (written findings)", "20%"],
    ["5", "SQL Data Verification (summary)", "15%"],
    ["6", "Bug Reports (14 bugs)", "15%"],
    ["7", "Test Strategy & Improvements", "5%"],
    ["8", "Bonus Automation (17/18 pass)", "+5%"],
]
toc_tbl = Table(toc_data, colWidths=[1.5*cm, 10*cm, 2*cm])
toc_tbl.setStyle(TableStyle([
    ("BACKGROUND", (0,0),(-1,0), DARK_BLUE),
    ("TEXTCOLOR",  (0,0),(-1,0), WHITE),
    ("ROWBACKGROUNDS",(0,1),(-1,-1),[WHITE, LIGHT_BLUE]),
    ("GRID",       (0,0),(-1,-1), 0.3, colors.HexColor("#CCCCCC")),
    ("FONTSIZE",   (0,1),(-1,-1), 9),
    ("TOPPADDING", (0,0),(-1,-1), 5),
    ("BOTTOMPADDING",(0,0),(-1,-1),5),
]))
story.append(toc_tbl)
story.append(PageBreak())

# ── Sections ──────────────────────────────────────────────────────────────────
SECTIONS = [
    ("report/sections/01-product-understanding.md", "Part 1 — Product Understanding"),
    ("report/sections/02-exploratory-sessions.md",  "Part 2 — Exploratory Testing"),
    ("report/sections/04-api-testing.md",           "Part 4 — API Testing (Written Findings)"),
    ("report/sections/06-bug-reports.md",           "Part 6 — Bug Reports"),
    ("report/sections/07-test-strategy.md",         "Part 7 — Test Strategy & Improvements"),
]

for rel_path, section_title in SECTIONS:
    full_path = ROOT / rel_path
    if not full_path.exists():
        print(f"WARNING: {rel_path} not found — skipping")
        continue
    items = parse_md_section(full_path)
    first = True
    for kind, text in items:
        if kind == "h1":
            if first:
                story.append(Paragraph(f"  {text}", H1))
                first = False
            else:
                story.append(Paragraph(f"  {text}", H2))
        elif kind == "h2":
            story.append(Paragraph(text, H2))
            story.append(hr())
        elif kind == "h3":
            story.append(Paragraph(text, H3))
        elif kind == "text" and text:
            render_md_block(story, text)
    story.append(PageBreak())

# ── Build PDF ─────────────────────────────────────────────────────────────────
doc = SimpleDocTemplate(
    str(OUT),
    pagesize=A4,
    leftMargin=2*cm, rightMargin=2*cm,
    topMargin=2*cm,  bottomMargin=2*cm,
    title="Algohire QA Assessment Report",
    author="QA Engineer Candidate",
    subject="Take-home assessment — QA Engineer",
)

def on_page(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 7)
    canvas.setFillColor(colors.grey)
    canvas.drawString(2*cm, 1.2*cm, "Algohire QA Assessment · Confidential")
    canvas.drawRightString(A4[0]-2*cm, 1.2*cm, f"Page {doc.page}")
    canvas.restoreState()

doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
print(f"PDF saved: {OUT} ({OUT.stat().st_size:,} bytes)")
