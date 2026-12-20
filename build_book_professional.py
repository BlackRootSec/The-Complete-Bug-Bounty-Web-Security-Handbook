#!/usr/bin/env python3
"""
Professional book builder - converts markdown chapters to a beautifully designed PDF
with embedded SVG diagrams, professional typography, proper markdown parsing, and publication-quality layout.
"""
import os
import re
import subprocess
import sys
from pathlib import Path
import markdown

MANUSCRIPT_DIR = Path("MANUSCRIPT")
DIAGRAMS_DIR = Path("diagrams")
OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(exist_ok=True)

CHAPTER_FILES = sorted(MANUSCRIPT_DIR.glob("chapter-*.md"))

def process_chapter(chapter_path, chapter_num):
    """Process a single chapter file: replace diagram refs, convert markdown to HTML."""
    content = chapter_path.read_text(encoding='utf-8')

    # 1. Replace diagram references with inline SVG embeds
    # The pattern matches: ![Figure X.Y](diagrams/diagram-NNN.svg)
    def replace_diagram(match):
        fig_num = match.group(1)
        diagram_file = match.group(2)
        svg_path = DIAGRAMS_DIR / f"{diagram_file}.svg"
        if svg_path.exists():
            svg_content = svg_path.read_text(encoding='utf-8')
            # Clean up SVG - remove XML declaration, ensure proper styling
            svg_content = re.sub(r'<\?xml[^>]+\?>', '', svg_content)
            # Add a class for styling
            svg_content = re.sub(r'<svg ', '<svg class="figure-img" ', svg_content, count=1)
            return f'''
<div class="figure">
    <div class="figure-content">
        {svg_content}
    </div>
    <p class="figure-caption">Figure {fig_num}</p>
</div>'''
        return match.group(0)

    content = re.sub(r'!\[Figure\s+(\d+\.\d+)\]\(diagrams/(diagram-\d+)\.svg\)', replace_diagram, content)

    # 2. Extract title if present (first # heading)
    title_match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
    chapter_title = title_match.group(1) if title_match else f"Chapter {chapter_num}"

    # Remove the main title header from content so we can render it specially in the chapter header
    # and avoid double titles.
    content = re.sub(r'^#\s+.+$', '', content, count=1, flags=re.MULTILINE)

    # 3. Clean up the "Chapter X:" prefix in titles if it exists to avoid redundancy
    clean_title = re.sub(r'^Chapter\s+\d+[:\s-]*', '', chapter_title)

    # 4. Convert markdown to HTML
    html_content = markdown.markdown(
        content,
        extensions=['fenced_code', 'tables', 'attr_list', 'nl2br', 'sane_lists']
    )

    return clean_title, html_content

def build_html_book():
    """Build the complete HTML book with professional styling."""
    chapters_html = []
    toc_entries = []

    for i, chapter_file in enumerate(CHAPTER_FILES, 1):
        print(f"Processing Chapter {i}: {chapter_file.name}")
        chapter_title, html_content = process_chapter(chapter_file, i)

        toc_entries.append((i, chapter_title, f"chapter-{i}"))

        chapter_html = f'''
<section id="chapter-{i}" class="chapter">
    <header class="chapter-header">
        <span class="chapter-number">Chapter {i}</span>
        <h1 class="chapter-title">{chapter_title}</h1>
    </header>
    <div class="chapter-content">
{html_content}
    </div>
</section>
'''
        chapters_html.append(chapter_html)

    # Build Table of Contents HTML
    toc_html = '<nav class="table-of-contents" id="toc">\n    <h2>Table of Contents</h2>\n    <ol>\n'
    for num, title, anchor in toc_entries:
        toc_html += f'        <li><a href="#{anchor}"><span class="toc-chap-num">Chapter {num}</span> <span class="toc-chap-title">{title}</span></a></li>\n'
    toc_html += '    </ol>\n</nav>\n'

    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>The Complete Bug Bounty & Web Security Handbook</title>
    <style>
{get_professional_css()}
    </style>
</head>
<body>
    <div class="book">
        <!-- Cover Page -->
        <div class="cover-page">
            <div class="cover-content">
                <h1 class="book-title">The Complete Bug Bounty<br>&amp; Web Security Handbook</h1>
                <p class="book-subtitle">A Comprehensive Guide to Web Application Security Testing,<br>Vulnerability Discovery, and Responsible Disclosure</p>
                <div class="cover-meta">
                    <p>25 Chapters • 59 Professional Diagrams • Reference Edition</p>
                </div>
                <div class="cover-decoration"></div>
            </div>
        </div>

        <!-- Title Page -->
        <div class="title-page">
            <div class="title-page-content">
                <h1>The Complete Bug Bounty &amp; Web Security Handbook</h1>
                <p class="edition">Professional Reference Edition for GitHub Distribution</p>
                <p class="author">BlackRootSec</p>
                <p class="date">December 2026</p>
                <div class="license-box">
                    <p><strong>Educational and Authorized Testing Purposes Only</strong></p>
                    <p>Always obtain proper authorization before testing any systems.</p>
                </div>
            </div>
        </div>

        <!-- Table of Contents -->
        {toc_html}

        <!-- Chapters -->
        <div class="chapters">
            {''.join(chapters_html)}
        </div>
    </div>
</body>
</html>'''

    output_html = OUTPUT_DIR / "book_professional.html"
    output_html.write_text(html, encoding='utf-8')
    print(f"HTML written to {output_html}")
    return output_html

def get_professional_css():
    """Return professional publication CSS optimized for WeasyPrint."""
    return '''
@import url('https://fonts.googleapis.com/css2?family=Merriweather:ital,wght@0,300;0,400;0,700;1,300&family=Source+Sans+Pro:wght@300;400;600;700&family=Source+Code+Pro:wght@400;600&display=swap');

:root {
    --font-serif: "Merriweather", "Georgia", serif;
    --font-sans: "Source Sans Pro", "Helvetica Neue", Arial, sans-serif;
    --font-mono: "Source Code Pro", monospace;
    --color-text: #2c3e50;
    --color-heading: #1a252f;
    --color-accent: #2980b9;
    --color-accent-light: #3498db;
    --color-border: #dcdde1;
    --color-bg-light: #f8f9fa;
    --color-code-bg: #2d3436;
    --color-code-text: #dfe6e9;
}

@page {
    size: A4;
    margin: 25mm 20mm 25mm 20mm;
    @top-left {
        content: "The Complete Bug Bounty & Web Security Handbook";
        font-family: var(--font-sans);
        font-size: 8pt;
        color: #7f8c8d;
    }
    @top-right {
        content: string(chapter-title);
        font-family: var(--font-sans);
        font-size: 8pt;
        color: #7f8c8d;
    }
    @bottom-center {
        content: counter(page);
        font-family: var(--font-sans);
        font-size: 9pt;
        color: #7f8c8d;
    }
}

@page cover {
    margin: 0;
    @top-left { content: none; }
    @top-right { content: none; }
    @bottom-center { content: none; }
}

@page titlepage {
    margin: 20mm;
    @top-left { content: none; }
    @top-right { content: none; }
    @bottom-center { content: none; }
}

@page toc {
    margin: 25mm 20mm;
    @top-right { content: "Table of Contents"; }
}

.cover-page {
    page: cover;
    page-break-after: always;
    height: 297mm;
    width: 210mm;
    display: flex;
    align-items: center;
    justify-content: center;
    text-align: center;
    background: linear-gradient(135deg, #0f2027 0%, #203a43 50%, #2c5364 100%);
    color: white;
}

.cover-content {
    padding: 30mm;
    max-width: 160mm;
}

.cover-page .book-title {
    font-family: var(--font-serif);
    font-size: 36pt;
    font-weight: 700;
    line-height: 1.2;
    margin-bottom: 8mm;
    color: #ffffff;
    letter-spacing: -0.01em;
}

.cover-page .book-subtitle {
    font-family: var(--font-sans);
    font-size: 14pt;
    font-weight: 300;
    line-height: 1.5;
    color: #bdc3c7;
    margin-bottom: 15mm;
}

.cover-meta {
    font-family: var(--font-sans);
    font-size: 10pt;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #3498db;
}

.cover-decoration {
    width: 60px;
    height: 3px;
    background: #3498db;
    margin: 10mm auto 0 auto;
}

.title-page {
    page: titlepage;
    page-break-after: always;
    height: 100%;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    text-align: center;
}

.title-page-content h1 {
    font-family: var(--font-serif);
    font-size: 26pt;
    color: var(--color-heading);
    margin-bottom: 6mm;
    border: none;
}

.title-page-content .edition {
    font-family: var(--font-sans);
    font-size: 13pt;
    color: var(--color-accent);
    margin-bottom: 10mm;
    font-weight: 600;
}

.title-page-content .author {
    font-family: var(--font-serif);
    font-size: 14pt;
    color: var(--color-text);
    margin-bottom: 6mm;
}

.title-page-content .date {
    font-family: var(--font-sans);
    font-size: 11pt;
    color: #7f8c8d;
    margin-bottom: 20mm;
}

.license-box {
    border: 1px solid var(--color-border);
    background: var(--color-bg-light);
    padding: 6mm 10mm;
    border-radius: 6px;
    max-width: 120mm;
    margin: 0 auto;
}

.license-box p {
    font-family: var(--font-sans);
    font-size: 9pt;
    color: #555;
    margin-bottom: 2mm;
    text-align: center;
}

.table-of-contents {
    page: toc;
    page-break-after: always;
}

.table-of-contents h2 {
    font-family: var(--font-serif);
    font-size: 22pt;
    color: var(--color-heading);
    border-bottom: 2px solid var(--color-accent);
    padding-bottom: 3mm;
    margin-bottom: 8mm;
    text-align: center;
}

.table-of-contents ol {
    list-style: none;
    padding: 0;
}

.table-of-contents li {
    padding: 2.5mm 0;
    border-bottom: 1px dotted var(--color-border);
    font-family: var(--font-sans);
    font-size: 10pt;
}

.table-of-contents a {
    text-decoration: none;
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    color: var(--color-text);
}

.table-of-contents a:hover {
    color: var(--color-accent);
}

.toc-chap-num {
    font-weight: 600;
    color: var(--color-accent);
    width: 25mm;
    flex-shrink: 0;
}

.toc-chap-title {
    flex-grow: 1;
}

.table-of-contents a::after {
    content: leader(".") target-counter(attr(href), page);
    color: #95a5a6;
    margin-left: 5mm;
    font-size: 9.5pt;
}

/* Chapter Styling */
.chapter {
    page-break-before: always;
    string-set: chapter-title content(text);
}

.chapter-header {
    margin-bottom: 8mm;
    padding-bottom: 4mm;
    border-bottom: 2px solid var(--color-accent);
}

.chapter-number {
    font-family: var(--font-sans);
    font-size: 10pt;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.15em;
    color: var(--color-accent);
    display: block;
    margin-bottom: 2mm;
}

.chapter-title {
    font-family: var(--font-serif);
    font-size: 22pt;
    font-weight: 700;
    color: var(--color-heading);
    line-height: 1.25;
}

/* Body Typography */
body {
    font-family: var(--font-serif);
    font-size: 10pt;
    line-height: 1.55;
    color: var(--color-text);
    background: white;
}

p {
    margin-bottom: 3.5mm;
    text-align: justify;
    hyphens: auto;
    orphans: 3;
    widows: 3;
}

h1, h2, h3, h4, h5, h6 {
    font-family: var(--font-sans);
    color: var(--color-heading);
    font-weight: 600;
    margin-top: 6mm;
    margin-bottom: 2.5mm;
    page-break-after: avoid;
}

h1 { font-size: 15pt; border-bottom: 1px solid var(--color-border); padding-bottom: 2mm; }
h2 { font-size: 12.5pt; color: var(--color-accent); }
h3 { font-size: 11pt; color: #2c3e50; }
h4 { font-size: 10pt; }

strong { font-weight: 700; color: var(--color-heading); }
em { font-style: italic; }

ul, ol {
    margin: 3mm 0 3mm 6mm;
    padding: 0;
}

li {
    margin-bottom: 1.5mm;
    line-height: 1.45;
}

code {
    font-family: var(--font-mono);
    font-size: 8.5pt;
    background: var(--color-bg-light);
    border: 1px solid var(--color-border);
    padding: 0.1em 0.3em;
    border-radius: 3px;
    color: #c0392b;
}

pre {
    font-family: var(--font-mono);
    font-size: 8pt;
    line-height: 1.4;
    background: var(--color-code-bg);
    color: var(--color-code-text);
    padding: 4mm 5mm;
    border-radius: 6px;
    margin: 4mm 0;
    overflow-x: auto;
    page-break-inside: avoid;
    border: 1px solid #1e272e;
}

pre code {
    background: none;
    border: none;
    padding: 0;
    color: inherit;
    font-size: inherit;
}

blockquote {
    border-left: 3px solid var(--color-accent);
    background: var(--color-bg-light);
    padding: 3mm 5mm;
    margin: 4mm 0;
    border-radius: 0 4px 4px 0;
    font-style: italic;
    color: #555;
    page-break-inside: avoid;
}

table {
    width: 100%;
    border-collapse: collapse;
    margin: 5mm 0;
    font-size: 9pt;
    page-break-inside: avoid;
}

th, td {
    border: 1px solid var(--color-border);
    padding: 2.5mm 3mm;
    text-align: left;
    vertical-align: top;
}

th {
    background: var(--color-accent);
    color: white;
    font-family: var(--font-sans);
    font-weight: 600;
}

tr:nth-child(even) td {
    background: var(--color-bg-light);
}

.figure {
    margin: 6mm 0;
    page-break-inside: avoid;
    text-align: center;
}

.figure-content {
    background: white;
    border: 1px solid var(--color-border);
    border-radius: 6px;
    padding: 3mm;
    display: inline-block;
    max-width: 100%;
    box-shadow: 0 2px 4px rgba(0,0,0,0.05);
}

.figure-img {
    max-width: 100%;
    height: auto;
    display: block;
    margin: 0 auto;
}

.figure-caption {
    font-family: var(--font-sans);
    font-size: 9pt;
    font-weight: 600;
    color: #7f8c8d;
    margin-top: 2mm;
    text-align: center;
    font-style: italic;
}

hr {
    border: none;
    border-top: 1px solid var(--color-border);
    margin: 6mm 0;
}
'''

def html_to_pdf(html_path, pdf_path):
    """Convert HTML to PDF using weasyprint."""
    print(f"Converting to PDF: {pdf_path}")
    try:
        result = subprocess.run(
            ['weasyprint', str(html_path), str(pdf_path)],
            capture_output=True, text=True, timeout=600
        )
        if result.returncode != 0:
            print(f"WeasyPrint stderr: {result.stderr}")
            return False
        print(f"PDF created successfully: {pdf_path}")
        return True
    except Exception as e:
        print(f"Error during PDF conversion: {e}")
        return False

def create_zip(pdf_path, zip_path):
    """Create zip archive for GitHub distribution."""
    import zipfile
    print(f"Creating zip archive: {zip_path}")
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        zf.write(pdf_path, arcname=pdf_path.name)
        readme_content = f"""# The Complete Bug Bounty & Web Security Handbook

Professional Edition - December 2026

## Contents
- 25 comprehensive chapters covering web security testing and vulnerability discovery
- 59 professional SVG diagrams embedded inline
- Publication-quality typography and layout
- Ready for GitHub distribution and professional study

## Usage
Intended for educational purposes and authorized security testing only.
"""
        zf.writestr("README.md", readme_content)
    print(f"Zip created: {zip_path}")

def main():
    print("=" * 60)
    print("PROFESSIONAL BOOK BUILDER (PARSER FIX)")
    print("=" * 60)

    html_path = build_html_book()

    pdf_path = OUTPUT_DIR / "The_Complete_Bug_Bounty_Web_Security_Handbook_Professional.pdf"
    if not html_to_pdf(html_path, pdf_path):
        sys.exit(1)

    zip_path = OUTPUT_DIR / "The_Complete_Bug_Bounty_Web_Security_Handbook_Professional.zip"
    create_zip(pdf_path, zip_path)

    pdf_size = pdf_path.stat().st_size / (1024 * 1024)
    zip_size = zip_path.stat().st_size / (1024 * 1024)
    print(f"\nPDF size: {pdf_size:.2f} MB")
    print(f"ZIP size: {zip_size:.2f} MB")
    print(f"\nOutput files:")
    print(f"  - {pdf_path}")
    print(f"  - {zip_path}")
    print("\nDone!")

if __name__ == "__main__":
    main()
