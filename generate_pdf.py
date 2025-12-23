#!/usr/bin/env python3
"""
Generate PDF documentation from README.md
"""

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.units import inch
import re

def markdown_to_pdf(markdown_file, pdf_file):
    # Read markdown
    with open(markdown_file, 'r', encoding='utf-8') as f:
        content = f.read()

    # Simple markdown to HTML-like conversion
    # Headers
    content = re.sub(r'^# (.+)$', r'<h1>\1</h1>', content, flags=re.MULTILINE)
    content = re.sub(r'^## (.+)$', r'<h2>\1</h2>', content, flags=re.MULTILINE)
    content = re.sub(r'^### (.+)$', r'<h3>\1</h3>', content, flags=re.MULTILINE)

    # Code blocks
    content = re.sub(r'```(.*?)```', r'<code>\1</code>', content, flags=re.DOTALL)

    # Inline code
    content = re.sub(r'`([^`]+)`', r'<code>\1</code>', content)

    # Bold
    content = re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', content)

    # Split into paragraphs
    paragraphs = re.split(r'\n\n+', content)

    # Create PDF
    doc = SimpleDocTemplate(pdf_file, pagesize=letter)
    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        'Title',
        parent=styles['Heading1'],
        fontSize=24,
        spaceAfter=30,
    )

    h2_style = ParagraphStyle(
        'H2',
        parent=styles['Heading2'],
        fontSize=18,
        spaceAfter=20,
    )

    h3_style = ParagraphStyle(
        'H3',
        parent=styles['Heading3'],
        fontSize=14,
        spaceAfter=15,
    )

    code_style = ParagraphStyle(
        'Code',
        parent=styles['Normal'],
        fontName='Courier',
        fontSize=10,
        leftIndent=20,
        spaceAfter=10,
    )

    story = []

    for para in paragraphs:
        para = para.strip()
        if not para:
            continue

        if para.startswith('<h1>'):
            text = re.sub(r'</?h1>', '', para)
            story.append(Paragraph(text, title_style))
        elif para.startswith('<h2>'):
            text = re.sub(r'</?h2>', '', para)
            story.append(Paragraph(text, h2_style))
        elif para.startswith('<h3>'):
            text = re.sub(r'</?h3>', '', para)
            story.append(Paragraph(text, h3_style))
        elif para.startswith('<code>'):
            text = re.sub(r'</?code>', '', para)
            story.append(Paragraph(text, code_style))
        else:
            # Clean HTML tags for normal text
            text = re.sub(r'</?[a-z]+>', '', para)
            story.append(Paragraph(text, styles['Normal']))

        story.append(Spacer(1, 12))

    doc.build(story)

if __name__ == '__main__':
    markdown_to_pdf('README.md', 'InsightBridge_Documentation.pdf')