import os
import re
import xml.sax.saxutils as saxutils
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable


def escape_pdf_text(text: str) -> str:
    """Format markdown inline styles into ReportLab tags while escaping special XML characters."""
    # Convert bold **text** -> <b>text</b>
    text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', text)
    # Convert italic *text* or _text_ -> <i>text</i>
    text = re.sub(r'\*(.*?)\*', r'<i>\1</i>', text)
    # Convert inline code `text` -> <font name="Courier">\1</font>
    text = re.sub(r'`(.*?)`', r'<font name="Courier" color="#C7254E">\1</font>', text)
    
    # Escape any remaining unescaped ampersands or angle brackets outside tags
    # Standard replacement for standalone &
    text = re.sub(r'&(?!amp;|lt;|gt;|quot;)', '&amp;', text)
    
    return text


def markdown_to_pdf(md_content: str, output_pdf_path: str, title: str = "AI Research Assistant Report"):
    """Convert Markdown content into a styled PDF document using ReportLab."""
    doc = SimpleDocTemplate(
        output_pdf_path,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54,
    )

    styles = getSampleStyleSheet()

    # Define custom design styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=28,
        textColor=colors.HexColor('#1A202C'),
        spaceAfter=12,
    )

    h1_style = ParagraphStyle(
        'Heading1_Custom',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=18,
        leading=22,
        textColor=colors.HexColor('#2B6CB0'),
        spaceBefore=16,
        spaceAfter=8,
        keepWithNext=True,
    )

    h2_style = ParagraphStyle(
        'Heading2_Custom',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=14,
        leading=18,
        textColor=colors.HexColor('#2D3748'),
        spaceBefore=12,
        spaceAfter=6,
        keepWithNext=True,
    )

    h3_style = ParagraphStyle(
        'Heading3_Custom',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=15,
        textColor=colors.HexColor('#4A5568'),
        spaceBefore=10,
        spaceAfter=4,
        keepWithNext=True,
    )

    body_style = ParagraphStyle(
        'Body_Custom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#2D3748'),
        spaceAfter=8,
    )

    bullet_style = ParagraphStyle(
        'Bullet_Custom',
        parent=body_style,
        leftIndent=15,
        firstLineIndent=-10,
        spaceAfter=4,
    )

    code_style = ParagraphStyle(
        'Code_Custom',
        parent=styles['Normal'],
        fontName='Courier',
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor('#2B2D42'),
        backColor=colors.HexColor('#F7FAFC'),
        borderColor=colors.HexColor('#E2E8F0'),
        borderWidth=1,
        borderPadding=6,
        spaceBefore=6,
        spaceAfter=8,
        leftIndent=10,
        rightIndent=10,
    )

    story = []

    # Document Header
    story.append(Paragraph(saxutils.escape(title), title_style))
    story.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor('#3182CE'), spaceAfter=15))

    lines = md_content.split('\n')
    in_code_block = False
    code_lines = []

    for line in lines:
        stripped = line.strip()

        # Code blocks handling
        if stripped.startswith("```"):
            if in_code_block:
                code_text = "\n".join(code_lines)
                escaped_code = saxutils.escape(code_text).replace("\n", "<br/>")
                story.append(Paragraph(escaped_code, code_style))
                code_lines = []
                in_code_block = False
            else:
                in_code_block = True
            continue

        if in_code_block:
            code_lines.append(line)
            continue

        if not stripped:
            story.append(Spacer(1, 4))
            continue

        # Horizontal Rule
        if stripped in ("---", "***", "___"):
            story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#E2E8F0'), spaceBefore=8, spaceAfter=8))
            continue

        # Headings
        if stripped.startswith("# "):
            text = escape_pdf_text(stripped[2:])
            story.append(Paragraph(text, h1_style))
        elif stripped.startswith("## "):
            text = escape_pdf_text(stripped[3:])
            story.append(Paragraph(text, h2_style))
        elif stripped.startswith("### "):
            text = escape_pdf_text(stripped[4:])
            story.append(Paragraph(text, h3_style))
        elif stripped.startswith("#### "):
            text = escape_pdf_text(stripped[5:])
            story.append(Paragraph(text, h3_style))
        # Bullet list items
        elif stripped.startswith("- ") or stripped.startswith("* "):
            text = escape_pdf_text(stripped[2:])
            formatted_bullet = f"&bull; {text}"
            story.append(Paragraph(formatted_bullet, bullet_style))
        # Numbered list items
        elif re.match(r'^\d+\.\s', stripped):
            match = re.match(r'^(\d+\.)\s+(.*)', stripped)
            if match:
                num, text = match.groups()
                formatted_num = f"<b>{num}</b> {escape_pdf_text(text)}"
                story.append(Paragraph(formatted_num, bullet_style))
            else:
                story.append(Paragraph(escape_pdf_text(stripped), body_style))
        # Normal Paragraph
        else:
            story.append(Paragraph(escape_pdf_text(stripped), body_style))

    # Build PDF document
    doc.build(story)
    return output_pdf_path
