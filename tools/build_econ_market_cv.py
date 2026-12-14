from __future__ import annotations

import json
import shutil
from html import escape
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfdoc import PDFString
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    CondPageBreak,
    HRFlowable,
    KeepTogether,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "econ-market-cv.json"
OUTPUT_DIR = ROOT / "output" / "pdf"
PDF_OUTPUT = OUTPUT_DIR / "Juan_Aparicio_Economics_Job_Market_CV.pdf"
TEXT_OUTPUT = OUTPUT_DIR / "Juan_Aparicio_Economics_Job_Market_CV.txt"
WEBSITE_PDF_OUTPUT = ROOT / "assets" / "docs" / "Juan_Aparicio_Economics_Job_Market_CV.pdf"
WEBSITE_TEXT_OUTPUT = ROOT / "assets" / "docs" / "Juan_Aparicio_Economics_Job_Market_CV.txt"

INK = colors.HexColor("#182f3e")
MUTED = colors.HexColor("#505d64")
ACCENT = colors.HexColor("#21575a")
RULE = colors.HexColor("#b8c0c1")
LINK = "#21575a"
SANS = "CVHelvetica"
SANS_BOLD = "CVHelvetica-Bold"
SANS_ITALIC = "CVHelvetica-Oblique"
SERIF_BOLD = "CVTimes-Bold"


def register_fonts() -> None:
    """Embed platform fonts so the public PDF renders portably."""
    font_sets = [
        {
            SANS: (Path("/System/Library/Fonts/Helvetica.ttc"), 0),
            SANS_BOLD: (Path("/System/Library/Fonts/Helvetica.ttc"), 1),
            SANS_ITALIC: (Path("/System/Library/Fonts/Helvetica.ttc"), 2),
            SERIF_BOLD: (
                Path("/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf"),
                0,
            ),
        },
        {
            SANS: (
                Path("/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf"),
                0,
            ),
            SANS_BOLD: (
                Path("/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"),
                0,
            ),
            SANS_ITALIC: (
                Path("/usr/share/fonts/truetype/liberation2/LiberationSans-Italic.ttf"),
                0,
            ),
            SERIF_BOLD: (
                Path("/usr/share/fonts/truetype/liberation2/LiberationSerif-Bold.ttf"),
                0,
            ),
        },
        {
            SANS: (Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"), 0),
            SANS_BOLD: (Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"), 0),
            SANS_ITALIC: (
                Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf"),
                0,
            ),
            SERIF_BOLD: (
                Path("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"),
                0,
            ),
        },
    ]
    fonts = next(
        (candidate for candidate in font_sets if all(path.exists() for path, _ in candidate.values())),
        None,
    )
    if fonts is None:
        searched = sorted({str(path) for candidate in font_sets for path, _ in candidate.values()})
        raise FileNotFoundError(f"No complete embeddable CV font set found. Searched: {', '.join(searched)}")
    for name, (path, subfont_index) in fonts.items():
        if name not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont(name, str(path), subfontIndex=subfont_index))
    pdfmetrics.registerFontFamily(
        SANS,
        normal=SANS,
        bold=SANS_BOLD,
        italic=SANS_ITALIC,
        boldItalic=SANS_BOLD,
    )


def linked(text: str, url: str | None = None, bold: bool = False) -> str:
    label = escape(text)
    if bold:
        label = f"<b>{label}</b>"
    if not url:
        return label
    return f'<a href="{escape(url, quote=True)}" color="{LINK}">{label}</a>'


def build_styles():
    register_fonts()
    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            name="CVName",
            parent=styles["Title"],
            fontName=SERIF_BOLD,
            fontSize=30,
            leading=33,
            alignment=TA_LEFT,
            textColor=INK,
            spaceAfter=4,
        )
    )
    styles.add(
        ParagraphStyle(
            name="CVContact",
            parent=styles["BodyText"],
            fontName=SANS,
            fontSize=10,
            leading=12.2,
            alignment=TA_LEFT,
            textColor=MUTED,
            spaceAfter=1,
        )
    )
    styles.add(
        ParagraphStyle(
            name="CVSection",
            parent=styles["Heading2"],
            fontName=SANS_BOLD,
            fontSize=10.3,
            leading=12.7,
            textColor=ACCENT,
            spaceBefore=8,
            spaceAfter=3,
            keepWithNext=True,
        )
    )
    styles.add(
        ParagraphStyle(
            name="CVSubsection",
            parent=styles["Heading3"],
            fontName=SANS_BOLD,
            fontSize=10.3,
            leading=12.4,
            textColor=INK,
            spaceBefore=5,
            spaceAfter=2,
            keepWithNext=True,
        )
    )
    styles.add(
        ParagraphStyle(
            name="CVBody",
            parent=styles["BodyText"],
            fontName=SANS,
            fontSize=10,
            leading=12.15,
            textColor=INK,
            spaceAfter=3.2,
        )
    )
    styles.add(
        ParagraphStyle(
            name="CVBodyTight",
            parent=styles["CVBody"],
            leading=11.1,
            spaceAfter=2,
        )
    )
    styles.add(
        ParagraphStyle(
            name="CVDate",
            parent=styles["CVBody"],
            fontName=SANS_BOLD,
            textColor=MUTED,
            alignment=TA_LEFT,
        )
    )
    styles.add(
        ParagraphStyle(
            name="CVEntryTitle",
            parent=styles["CVBody"],
            fontName=SANS_BOLD,
            fontSize=10,
            leading=12.2,
            spaceBefore=3,
            spaceAfter=1.3,
            keepWithNext=True,
        )
    )
    styles.add(
        ParagraphStyle(
            name="CVMeta",
            parent=styles["CVBody"],
            fontName=SANS_ITALIC,
            fontSize=9.4,
            textColor=MUTED,
            leading=11.4,
            spaceBefore=2,
            spaceAfter=3.5,
        )
    )
    styles.add(
        ParagraphStyle(
            name="CVAbstract",
            parent=styles["CVBody"],
            leftIndent=0,
            rightIndent=0,
            borderColor=RULE,
            borderWidth=0,
            borderPadding=0,
            leading=12.4,
            spaceBefore=1,
            spaceAfter=4,
        )
    )
    styles.add(
        ParagraphStyle(
            name="CVBullet",
            parent=styles["CVBody"],
            leftIndent=13,
            firstLineIndent=-8,
            bulletIndent=0,
            leading=11.6,
            spaceAfter=1.4,
        )
    )
    styles.add(
        ParagraphStyle(
            name="CVReference",
            parent=styles["CVBody"],
            leading=12,
            spaceAfter=0,
        )
    )
    styles.add(
        ParagraphStyle(
            name="CVReferenceCompact",
            parent=styles["CVReference"],
            fontSize=8.7,
            leading=10.2,
        )
    )
    return styles


def section_components(title: str, styles) -> list:
    return [
        Paragraph(escape(title).upper(), styles["CVSection"]),
        HRFlowable(
            width="100%",
            thickness=0.55,
            color=RULE,
            spaceBefore=0,
            spaceAfter=4,
        ),
    ]


def section_heading(story: list, title: str, styles, minimum_space: float = 0.72 * inch) -> None:
    story.append(CondPageBreak(minimum_space))
    story.extend(section_components(title, styles))


def dated_table(items: list[dict], styles, label_key: str, institution_key: str = "institution") -> Table:
    rows = []
    for item in items:
        left = Paragraph(escape(item["dates"]), styles["CVDate"])
        title = escape(item[label_key])
        institution = escape(item.get(institution_key, ""))
        first_line = f"<b>{title}</b>"
        if institution:
            first_line += f", {institution}"
        details = item.get("details")
        if details:
            first_line += f"<br/>{escape(details)}"
        right = Paragraph(first_line, styles["CVBodyTight"])
        rows.append([left, right])
    table = Table(rows, colWidths=[1.12 * inch, 5.93 * inch], hAlign="LEFT")
    table.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (0, -1), 8),
                ("RIGHTPADDING", (1, 0), (1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 1.5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
            ]
        )
    )
    return table


def research_entry(item: dict, styles, include_summary: bool = True) -> KeepTogether:
    title = linked(item["title"], item.get("url"), bold=True)
    flowables = [Paragraph(title, styles["CVEntryTitle"])]

    meta_bits = []
    if item.get("authors"):
        meta_bits.append(escape(item["authors"]))
    if item.get("coauthors"):
        meta_bits.append(escape(item["coauthors"]))
    if item.get("venue"):
        meta_bits.append(f"<i>{escape(item['venue'])}</i>")
    if item.get("status"):
        meta_bits.append(escape(item["status"]))
    if meta_bits:
        flowables.append(Paragraph(". ".join(meta_bits) + ".", styles["CVMeta"]))

    if item.get("note"):
        flowables.append(Paragraph(escape(item["note"]), styles["CVBodyTight"]))
    if include_summary and item.get("summary"):
        flowables.append(Paragraph(escape(item["summary"]), styles["CVBodyTight"]))
    return KeepTogether(flowables)


def reference_table(references: list[dict], styles) -> Table:
    columns = 4 if len(references) == 4 else 3
    reference_style = styles["CVReferenceCompact"] if columns == 4 else styles["CVReference"]
    cells = []
    for ref in references:
        email_text = escape(ref["email"])
        if (columns == 4 or len(ref["email"]) > 28) and "@" in ref["email"]:
            local, domain = ref["email"].split("@", 1)
            email_text = f"{escape(local)}<br/>@{escape(domain)}"
        email = f'<a href="mailto:{escape(ref["email"], quote=True)}" color="{LINK}">{email_text}</a>'
        cells.append(
            Paragraph(
                f"<b>{escape(ref['name'])}</b><br/>"
                f"{escape(ref.get('short_title', ref['title']))}<br/>"
                f"{escape(ref.get('short_institution', ref['institution']))}<br/>"
                f"{email}",
                reference_style,
            )
        )
    while len(cells) % columns:
        cells.append(Paragraph("", reference_style))
    rows = [cells[index : index + columns] for index in range(0, len(cells), columns)]
    table = Table(rows, colWidths=[6.24 * inch / columns] * columns, hAlign="LEFT")
    table.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (0, -1), 0),
                ("LEFTPADDING", (1, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-2, -1), 8),
                ("RIGHTPADDING", (-1, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    return table


def draw_page(canvas, doc, data) -> None:
    canvas.saveState()
    width, height = letter
    canvas.setTitle(data["document_title"])
    canvas.setAuthor(data["name"])
    canvas.setSubject("Academic curriculum vitae")
    canvas.setCreator("Juan P. Aparicio CV builder")
    canvas.setKeywords("economics, political economy, applied microeconomics, curriculum vitae")
    canvas._doc.Catalog.Lang = PDFString("en-US")

    if doc.page > 1:
        canvas.setFont(SANS_BOLD, 8.6)
        canvas.setFillColor(MUTED)
        canvas.drawString(0.62 * inch, height - 0.34 * inch, data["name"])
        canvas.setFont(SANS, 8.6)
        canvas.drawRightString(width - 0.62 * inch, height - 0.34 * inch, data["document_title"])
        canvas.setStrokeColor(RULE)
        canvas.setLineWidth(0.45)
        canvas.line(0.62 * inch, height - 0.43 * inch, width - 0.62 * inch, height - 0.43 * inch)

    canvas.setStrokeColor(ACCENT)
    canvas.setLineWidth(0.55)
    canvas.line(0.62 * inch, 0.43 * inch, width - 0.62 * inch, 0.43 * inch)
    canvas.setFont(SANS, 8.4)
    canvas.setFillColor(MUTED)
    canvas.drawString(0.62 * inch, 0.27 * inch, f"Updated {data['updated']}")
    canvas.drawRightString(width - 0.62 * inch, 0.27 * inch, f"Page {doc.page}")
    canvas.restoreState()


def build_pdf(data: dict) -> None:
    styles = build_styles()
    story = []

    contact = data["contact"]
    story.append(Paragraph(escape(data["name"]), styles["CVName"]))
    contact_line_1 = " &nbsp;&bull;&nbsp; ".join(
        item for item in [
            linked(contact["email"], f"mailto:{contact['email']}") ,
            escape(contact.get("phone", "")),
            escape(contact.get("location", "")),
        ] if item
    )
    contact_line_2 = " &nbsp;&bull;&nbsp; ".join(
        [
            linked("Website", contact["website"]),
            linked("Google Scholar", contact["scholar"]),
            linked("ORCID", contact["orcid"]),
        ]
    )
    story.append(Paragraph(contact_line_1, styles["CVContact"]))
    story.append(Paragraph(contact_line_2, styles["CVContact"]))
    story.append(Spacer(1, 2))

    story.append(Paragraph(escape(data["profile"]), styles["CVBody"]))

    section_heading(story, "Experience", styles)
    story.append(dated_table(data["experience"], styles, "title"))

    section_heading(story, "Additional Professional Activities", styles)
    story.append(dated_table(data["additional_professional_activities"], styles, "title"))

    section_heading(story, "Education", styles)
    story.append(dated_table(data["education"], styles, "degree"))

    section_heading(story, "Research and Teaching Interests", styles)
    fields = data["fields"]
    story.append(
        Paragraph(
            f"<b>Research interests:</b> {escape(fields['research_interests'])}",
            styles["CVBodyTight"],
        )
    )
    story.append(
        Paragraph(
            f"<b>Teaching interests:</b> {escape(fields['teaching_interests'])}",
            styles["CVBodyTight"],
        )
    )

    section_heading(story, "Publications", styles, minimum_space=1.05 * inch)
    for item in data["publications"]:
        story.append(research_entry(item, styles, include_summary=False))
    report = data["policy_report"]
    story.append(
        KeepTogether(
            [
                Paragraph(linked(report["title"], report["url"], bold=True), styles["CVEntryTitle"]),
                Paragraph(
                    f"<b>Policy report.</b> <i>{escape(report['venue'])}</i>. {escape(report['note'])}",
                    styles["CVMeta"],
                ),
            ]
        )
    )

    section_heading(story, "Working Papers", styles)
    for item in data["working_papers"]:
        story.append(research_entry(item, styles, include_summary=item.get("show_summary_on_cv", True)))

    grants_block = section_components("Grants and Awards", styles) + [
        dated_table(data["grants_and_awards"], styles, "title", institution_key="unused")
    ]
    story.append(CondPageBreak(2.15 * inch))
    story.append(KeepTogether(grants_block))

    presentations_block = section_components("Selected Presentations", styles)
    presentations_block.extend(
        Paragraph(f"- {escape(item)}", styles["CVBullet"]) for item in data["presentations"]
    )
    story.append(CondPageBreak(1.55 * inch))
    story.append(KeepTogether(presentations_block))

    section_heading(story, "Teaching Experience", styles)
    story.append(dated_table(data["teaching"], styles, "course"))

    section_heading(story, "Service and Supervision", styles)
    for item in data["service"]:
        story.append(Paragraph(f"- {escape(item)}", styles["CVBullet"]))

    if data.get("include_technical", True):
        story.append(Spacer(1, 4))
        story.append(
            Paragraph(
                f"<b>Software:</b> {escape(data['technical']['software'])}. "
                f"<b>Languages:</b> {escape(data['technical']['languages'])}.",
                styles["CVBodyTight"],
            )
        )

    if data.get("references"):
        references_block = section_components("References", styles) + [reference_table(data["references"], styles)]
        story.append(CondPageBreak(1.45 * inch))
        story.append(KeepTogether(references_block))

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(PDF_OUTPUT),
        pagesize=letter,
        leftMargin=0.62 * inch,
        rightMargin=0.62 * inch,
        topMargin=0.58 * inch,
        bottomMargin=0.56 * inch,
        title=f"{data['name']} - {data['document_title']}",
        author=data["name"],
        subject="Curriculum vitae of an applied microeconomist",
        invariant=1,
        initialFontName=SANS,
        initialFontSize=10,
        initialLeading=12,
        lang="en-US",
        keywords=[
            "Juan P. Aparicio",
            "curriculum vitae",
            "applied microeconomics",
            "political economy",
            "development economics",
            "conflict",
            "research reproducibility",
        ],
    )
    doc.build(
        story,
        onFirstPage=lambda canvas, doc: draw_page(canvas, doc, data),
        onLaterPages=lambda canvas, doc: draw_page(canvas, doc, data),
    )
    WEBSITE_PDF_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(PDF_OUTPUT, WEBSITE_PDF_OUTPUT)


def build_text(data: dict) -> None:
    lines = [
        data["name"],
        data["document_title"],
        f"Updated {data['updated']}",
        " | ".join(data["contact"][key] for key in ("location", "phone", "email") if data["contact"].get(key)),
        data["profile"],
        f"{data['contact']['website']} | {data['contact']['scholar']} | {data['contact']['orcid']}",
        "",
    ]

    def heading(title: str) -> None:
        lines.extend([title.upper(), ""])

    def dated(items: list[dict], label_key: str) -> None:
        for item in items:
            institution = item.get("institution", "")
            line = f"{item['dates']} | {item[label_key]}"
            if institution:
                line += f", {institution}"
            lines.append(line)
            if item.get("details"):
                lines.append(item["details"])
        lines.append("")

    heading("Experience")
    dated(data["experience"], "title")
    heading("Additional Professional Activities")
    dated(data["additional_professional_activities"], "title")
    heading("Education")
    dated(data["education"], "degree")
    heading("Research and Teaching Interests")
    lines.extend(
        [
            f"Research interests: {data['fields']['research_interests']}",
            f"Teaching interests: {data['fields']['teaching_interests']}",
            "",
        ]
    )
    heading("Publications")
    for item in data["publications"]:
        lines.append(item["title"])
        lines.append(f"{item.get('authors', '')}. {item.get('venue', '')}.")
        if item.get("note"):
            lines.append(item["note"])
        if item.get("url"):
            lines.append(item["url"])
        lines.append("")
    report = data["policy_report"]
    lines.extend(
        [
            report["title"],
            f"Policy report. {report['venue']}. {report['note']}",
            report["url"],
            "",
        ]
    )
    heading("Working Papers")
    for item in data["working_papers"]:
        lines.append(item["title"])
        lines.append(f"{item.get('authors', item.get('coauthors', ''))}. {item.get('status', '')}.")
        if item.get("summary") and item.get("show_summary_on_cv", True):
            lines.append(item["summary"])
        if item.get("url"):
            lines.append(item["url"])
        lines.append("")
    heading("Grants and Awards")
    dated(data["grants_and_awards"], "title")
    heading("Selected Presentations")
    lines.extend(f"- {item}" for item in data["presentations"])
    lines.append("")
    heading("Teaching Experience")
    dated(data["teaching"], "course")
    heading("Service and Supervision")
    lines.extend(f"- {item}" for item in data["service"])
    lines.append("")
    if data.get("include_technical", True):
        heading("Software and Languages")
        lines.extend(
            [
                f"Software: {data['technical']['software']}",
                f"Languages: {data['technical']['languages']}",
                "",
            ]
        )
    if data.get("references"):
        heading("References")
        for ref in data["references"]:
            lines.extend(
                [
                    ref["name"],
                    ref["title"],
                    ref["institution"],
                    ref["email"],
                    "",
                ]
            )
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    TEXT_OUTPUT.write_text("\n".join(lines).strip() + "\n", encoding="utf-8")
    WEBSITE_TEXT_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(TEXT_OUTPUT, WEBSITE_TEXT_OUTPUT)


def main() -> None:
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    build_pdf(data)
    build_text(data)
    print(PDF_OUTPUT)
    print(TEXT_OUTPUT)
    print(WEBSITE_PDF_OUTPUT)
    print(WEBSITE_TEXT_OUTPUT)


if __name__ == "__main__":
    main()
