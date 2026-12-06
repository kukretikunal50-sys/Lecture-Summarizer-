
import os
import re
import html
import markdown

from io import BytesIO
from bs4 import BeautifulSoup, NavigableString, Tag

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    PageBreak,
    Table,
    TableStyle,
    HRFlowable,
    Preformatted,
    KeepTogether
)


# --------------------------------------------------
# FONT REGISTRATION
# --------------------------------------------------

FONT_DIR = os.path.join(
    os.path.dirname(markdown.__file__),
    "fonts"
)

# Use ReportLab's bundled Vera fonts.
from reportlab import __file__ as reportlab_path

FONT_DIR = os.path.join(
    os.path.dirname(reportlab_path),
    "fonts"
)

pdfmetrics.registerFont(
    TTFont("Vera", os.path.join(FONT_DIR, "Vera.ttf"))
)

pdfmetrics.registerFont(
    TTFont("Vera-Bold", os.path.join(FONT_DIR, "VeraBd.ttf"))
)

pdfmetrics.registerFont(
    TTFont("Vera-Italic", os.path.join(FONT_DIR, "VeraIt.ttf"))
)

pdfmetrics.registerFont(
    TTFont("Vera-BoldItalic", os.path.join(FONT_DIR, "VeraBI.ttf"))
)

pdfmetrics.registerFontFamily(
    "Vera",
    normal="Vera",
    bold="Vera-Bold",
    italic="Vera-Italic",
    boldItalic="Vera-BoldItalic"
)


# --------------------------------------------------
# PDF GENERATION
# --------------------------------------------------

def generate_study_pdf(file_name, summary, key_points):

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=22 * mm,
        bottomMargin=22 * mm,
        title="Study-Buddy Study Materials",
        author="Study-Buddy AI"
    )

    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="CoverTitle",
        fontName="Vera-Bold",
        fontSize=30,
        leading=38,
        textColor=colors.HexColor("#7C3AED"),
        alignment=TA_CENTER,
        spaceAfter=15
    ))

    styles.add(ParagraphStyle(
        name="SectionHeading",
        fontName="Vera-Bold",
        fontSize=19,
        leading=25,
        textColor=colors.HexColor("#6D28D9"),
        spaceBefore=14,
        spaceAfter=12
    ))

    styles.add(ParagraphStyle(
        name="MarkdownH1",
        fontName="Vera-Bold",
        fontSize=17,
        leading=23,
        textColor=colors.HexColor("#6D28D9"),
        spaceBefore=14,
        spaceAfter=9
    ))

    styles.add(ParagraphStyle(
        name="MarkdownH2",
        fontName="Vera-Bold",
        fontSize=14,
        leading=19,
        textColor=colors.HexColor("#5B21B6"),
        spaceBefore=11,
        spaceAfter=7
    ))

    styles.add(ParagraphStyle(
        name="MarkdownH3",
        fontName="Vera-Bold",
        fontSize=12,
        leading=17,
        textColor=colors.HexColor("#7C3AED"),
        spaceBefore=9,
        spaceAfter=5
    ))

    styles.add(ParagraphStyle(
        name="BodyCustom",
        fontName="Vera",
        fontSize=9.5,
        leading=15,
        spaceAfter=7
    ))

    styles.add(ParagraphStyle(
        name="ListCustom",
        fontName="Vera",
        fontSize=9.5,
        leading=15,
        leftIndent=15,
        firstLineIndent=-10,
        spaceAfter=5
    ))

    styles.add(ParagraphStyle(
        name="CodeCustom",
        fontName="Courier",
        fontSize=8,
        leading=12,
        backColor=colors.HexColor("#F1F0F7"),
        borderPadding=8,
        spaceBefore=5,
        spaceAfter=8
    ))

    story = []

    # COVER PAGE
    story.append(Spacer(1, 45 * mm))

    story.append(Paragraph(
        "STUDY-BUDDY",
        styles["CoverTitle"]
    ))

    story.append(Paragraph(
        "AI-POWERED LEARNING MATERIALS",
        ParagraphStyle(
            "CoverSubtitle",
            parent=styles["BodyCustom"],
            alignment=TA_CENTER,
            fontSize=11
        )
    ))

    story.append(Spacer(1, 15 * mm))

    story.append(HRFlowable(
        width="70%",
        thickness=1.5,
        color=colors.HexColor("#A78BFA"),
        hAlign="CENTER"
    ))

    story.append(Spacer(1, 18 * mm))

    story.append(Paragraph(
        "Lecture Document",
        ParagraphStyle(
            "CoverLabel",
            parent=styles["BodyCustom"],
            alignment=TA_CENTER,
            fontSize=14
        )
    ))

    story.append(Paragraph(
        html.escape(file_name),
        ParagraphStyle(
            "FileName",
            parent=styles["BodyCustom"],
            alignment=TA_CENTER,
            fontSize=11
        )
    ))

    story.append(Spacer(1, 30 * mm))

    story.append(Paragraph(
        "Generated with Study-Buddy AI",
        ParagraphStyle(
            "CoverFooter",
            parent=styles["BodyCustom"],
            alignment=TA_CENTER
        )
    ))

    story.append(PageBreak())

    # SUMMARY
    story.append(Paragraph(
        "01. LECTURE SUMMARY",
        styles["SectionHeading"]
    ))

    story.extend(
        convert_markdown(summary, styles)
    )

    story.append(PageBreak())

    # KEY POINTS
    story.append(Paragraph(
        "02. IMPORTANT KEY POINTS",
        styles["SectionHeading"]
    ))

    story.extend(
        convert_markdown(key_points, styles)
    )

    # PAGE NUMBER FOOTER
    def add_page_number(canvas, document):

        canvas.saveState()

        canvas.setFont("Vera", 8)
        canvas.setFillColor(colors.HexColor("#777777"))

        canvas.drawCentredString(
            A4[0] / 2,
            12 * mm,
            f"Study-Buddy | Page {document.page}"
        )

        canvas.restoreState()

    doc.build(
        story,
        onFirstPage=add_page_number,
        onLaterPages=add_page_number
    )

    buffer.seek(0)

    return buffer.getvalue()

# --------------------------------------------------
# MARKDOWN CONVERSION
# --------------------------------------------------

def convert_markdown(content, styles):

    # Normalize problematic characters.
    content = content.replace("\u2011", "-")
    content = content.replace("\u2013", "-")
    content = content.replace("\u2014", "-")
    content = content.replace("\u00a0", " ")

    # Convert Markdown into HTML.
    rendered_html = markdown.markdown(
        content,
        extensions=[
            "tables",
            "fenced_code",
            "sane_lists"
        ]
    )

    # BeautifulSoup safely handles imperfect HTML.
    soup = BeautifulSoup(rendered_html, "html.parser")

    story = []

    for element in soup.contents:

        if not isinstance(element, Tag):
            continue

        tag = element.name.lower()

        if tag in ["h1", "h2", "h3", "h4", "h5", "h6"]:

            level = int(tag[1])

            style_name = (
                "MarkdownH1" if level == 1 else
                "MarkdownH2" if level == 2 else
                "MarkdownH3"
            )

            story.append(Paragraph(
                get_inline_content(element),
                styles[style_name]
            ))

        elif tag == "p":

            story.append(Paragraph(
                get_inline_content(element),
                styles["BodyCustom"]
            ))

        elif tag in ["ul", "ol"]:

            story.extend(convert_list(element, styles))

        elif tag == "blockquote":

            story.append(Paragraph(
                get_inline_content(element),
                ParagraphStyle(
                    "QuoteCustom",
                    parent=styles["BodyCustom"],
                    leftIndent=12,
                    borderColor=colors.HexColor("#A78BFA"),
                    borderWidth=2,
                    borderPadding=7
                )
            ))

        elif tag == "table":

            table = convert_table(element, styles)

            if table:
                story.append(table)
                story.append(Spacer(1, 10))

        elif tag == "pre":

            code = element.get_text()

            story.append(Preformatted(
                code,
                styles["CodeCustom"]
            ))

        elif tag == "hr":

            story.append(HRFlowable(
                width="100%",
                thickness=0.7,
                color=colors.HexColor("#D8D4E8"),
                spaceBefore=8,
                spaceAfter=8
            ))

    return story


# --------------------------------------------------
# INLINE MARKDOWN FORMATTING
# --------------------------------------------------

def get_inline_content(element):

    def convert_element(node):

        if isinstance(node, NavigableString):
            return html.escape(str(node))

        if not isinstance(node, Tag):
            return ""

        tag = node.name.lower()

        content = "".join(
            convert_element(child)
            for child in node.children
        )

        if tag in ["strong", "b"]:
            return f"<b>{content}</b>"

        if tag in ["em", "i"]:
            return f"<i>{content}</i>"

        if tag == "code":
            return (
                '<font name="Courier" size="8">'
                + content +
                "</font>"
            )

        if tag == "br":
            return "<br/>"

        if tag == "del":
            return f"<strike>{content}</strike>"

        return content

    return convert_element(element)


# --------------------------------------------------
# LIST CONVERSION
# --------------------------------------------------

def convert_list(element, styles):

    items = []

    ordered = element.name.lower() == "ol"

    list_items = element.find_all("li", recursive=False)

    for index, item in enumerate(list_items):

        # Get direct text and inline formatting.
        inline_content = ""

        for child in item.children:

            if isinstance(child, Tag) and child.name.lower() in ["ul", "ol"]:
                continue

            inline_content += get_inline_content(child)

        marker = (
            f"{index + 1}."
            if ordered else
            "&#8226;"
        )

        items.append(Paragraph(
            marker + " " + inline_content,
            styles["ListCustom"]
        ))

        # Process nested lists.
        for child in item.find_all(["ul", "ol"], recursive=False):
            items.extend(convert_list(child, styles))

    return items


# --------------------------------------------------
# TABLE CONVERSION
# --------------------------------------------------

def convert_table(element, styles):

    rows = []

    for row in element.find_all("tr"):

        cells = []

        for cell in row.find_all(["th", "td"], recursive=False):

            cell_content = get_inline_content(cell)

            cell_style = ParagraphStyle(
                "TableCell",
                parent=styles["BodyCustom"],
                fontSize=8,
                leading=11,
                spaceAfter=0
            )

            if cell.name.lower() == "th":
                cell_style.textColor = colors.white
                cell_style.fontName = "Vera-Bold"

            cells.append(Paragraph(
                cell_content,
                cell_style
            ))

        if cells:
            rows.append(cells)

    if not rows:
        return None

    column_count = max(len(row) for row in rows)

    for row in rows:
        while len(row) < column_count:
            row.append("")

    table = Table(
        rows,
        repeatRows=1,
        hAlign="LEFT"
    )

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0),
         colors.HexColor("#6D28D9")),

        ("GRID", (0, 0), (-1, -1),
         0.5, colors.HexColor("#D8D4E8")),

        ("BACKGROUND", (0, 1), (-1, -1),
         colors.HexColor("#FAF9FF")),

        ("VALIGN", (0, 0), (-1, -1), "TOP"),

        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),

        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6)
    ]))

    return table
