#!/usr/bin/env python3
"""
Build The Complete Bug Bounty & Web Security Handbook as a PDF.
Converts all markdown chapters to a single HTML document then uses weasyprint to generate PDF.
"""

import os
import re
import markdown
from pathlib import Path

MANUSCRIPT_DIR = Path("/home/hexonedc/.config/Claude-3p/scratch-workspaces/b1b1f61d-b7b7-4b64-8a1c-f906017d5181/00000000-0000-4000-8000-000000000001/scratch-2026-12-17-cdc066/MANUSCRIPT")
OUTPUT_DIR = Path("/home/hexonedc/.config/Claude-3p/scratch-workspaces/b1b1f61d-b7b7-4b64-8a1c-f906017d5181/00000000-0000-4000-8000-000000000001/scratch-2026-12-17-cdc066/output")

OUTPUT_DIR.mkdir(exist_ok=True)

# Chapter files in order
CHAPTER_FILES = sorted([f for f in MANUSCRIPT_DIR.glob("chapter-*.md")],
                       key=lambda x: int(re.search(r'chapter-(\d+)', x.name).group(1)))

# Initialize markdown with extensions
md = markdown.Markdown(
    extensions=[
        'markdown.extensions.tables',
        'markdown.extensions.fenced_code',
        'markdown.extensions.codehilite',
        'markdown.extensions.toc',
        'markdown.extensions.attr_list',
        'markdown.extensions.def_list',
        'markdown.extensions.footnotes',
    ],
    extension_configs={
        'markdown.extensions.codehilite': {
            'css_class': 'highlight',
            'use_pygments': True,
        },
        'markdown.extensions.toc': {
            'permalink': True,
        }
    }
)

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>The Complete Bug Bounty &amp; Web Security Handbook</title>
    <style>
        @page {{
            size: A4;
            margin: 2.5cm 2cm;
            @top-center {{
                content: "The Complete Bug Bounty & Web Security Handbook";
                font-family: 'Georgia', serif;
                font-size: 9pt;
                color: #666;
            }}
            @bottom-center {{
                content: counter(page);
                font-family: 'Georgia', serif;
                font-size: 10pt;
                color: #333;
            }}
            @bottom-left {{
                content: "BlackRootSec";
                font-family: 'Georgia', serif;
                font-size: 9pt;
                color: #666;
            }}
            @bottom-right {{
                content: string(chapter-title);
                font-family: 'Georgia', serif;
                font-size: 9pt;
                color: #666;
            }}
        }}

        * {{
            box-sizing: border-box;
        }}

        body {{
            font-family: 'Georgia', 'Times New Roman', serif;
            font-size: 11pt;
            line-height: 1.65;
            color: #222;
            max-width: none;
        }}

        /* Title page */
        .title-page {{
            text-align: center;
            padding-top: 15%;
            page-break-after: always;
        }}

        .title-page .brand {{
            font-family: 'Helvetica', 'Arial', sans-serif;
            font-size: 14pt;
            font-weight: bold;
            letter-spacing: 3px;
            text-transform: uppercase;
            color: #1a1a2e;
            margin-bottom: 1rem;
        }}

        .title-page .main-title {{
            font-family: 'Georgia', serif;
            font-size: 36pt;
            font-weight: bold;
            color: #1a1a2e;
            line-height: 1.2;
            margin-bottom: 0.5rem;
        }}

        .title-page .subtitle {{
            font-family: 'Georgia', serif;
            font-size: 18pt;
            font-style: italic;
            color: #444;
            margin-bottom: 3rem;
        }}

        .title-page .author {{
            font-family: 'Helvetica', 'Arial', sans-serif;
            font-size: 14pt;
            font-weight: bold;
            color: #1a1a2e;
            margin-bottom: 0.5rem;
        }}

        .title-page .version {{
            font-family: 'Georgia', serif;
            font-size: 12pt;
            color: #666;
            margin-bottom: 2rem;
        }}

        /* Table of Contents */
        .toc-page {{
            page-break-after: always;
        }}

        .toc-page h1 {{
            font-family: 'Helvetica', 'Arial', sans-serif;
            font-size: 24pt;
            font-weight: bold;
            color: #1a1a2e;
            border-bottom: 3px solid #1a1a2e;
            padding-bottom: 0.5rem;
            margin-bottom: 2rem;
        }}

        .toc-page .part {{
            font-family: 'Helvetica', 'Arial', sans-serif;
            font-size: 14pt;
            font-weight: bold;
            color: #1a1a2e;
            margin-top: 1.5rem;
            margin-bottom: 0.5rem;
        }}

        .toc-page .chapter {{
            margin-left: 2rem;
            margin-bottom: 0.3rem;
        }}

        .toc-page .chapter a {{
            text-decoration: none;
            color: #222;
        }}

        .toc-page .chapter a:hover {{
            color: #1a1a2e;
        }}

        .toc-page .chapter .num {{
            font-family: 'Helvetica', 'Arial', sans-serif;
            font-weight: bold;
            color: #1a1a2e;
            margin-right: 0.5rem;
        }}

        /* Chapter styling */
        .chapter {{
            page-break-before: always;
        }}

        .chapter:first-of-type {{
            page-break-before: auto;
        }}

        .chapter-header {{
            border-bottom: 2px solid #1a1a2e;
            padding-bottom: 1rem;
            margin-bottom: 2rem;
        }}

        .chapter .part-label {{
            font-family: 'Helvetica', 'Arial', sans-serif;
            font-size: 11pt;
            font-weight: bold;
            text-transform: uppercase;
            letter-spacing: 2px;
            color: #1a1a2e;
            margin-bottom: 0.5rem;
        }}

        .chapter h1 {{
            font-family: 'Helvetica', 'Arial', sans-serif;
            font-size: 24pt;
            font-weight: bold;
            color: #1a1a2e;
            margin: 0;
            line-height: 1.3;
        }}

        .chapter .meta {{
            font-family: 'Georgia', serif;
            font-size: 10pt;
            font-style: italic;
            color: #666;
            margin-top: 0.5rem;
        }}

        /* Section headings */
        h2 {{
            font-family: 'Helvetica', 'Arial', sans-serif;
            font-size: 18pt;
            font-weight: bold;
            color: #1a1a2e;
            margin-top: 2.5rem;
            margin-bottom: 1rem;
            padding-bottom: 0.3rem;
            border-bottom: 1px solid #ddd;
        }}

        h3 {{
            font-family: 'Helvetica', 'Arial', sans-serif;
            font-size: 14pt;
            font-weight: bold;
            color: #2c3e50;
            margin-top: 2rem;
            margin-bottom: 0.8rem;
        }}

        h4 {{
            font-family: 'Helvetica', 'Arial', sans-serif;
            font-size: 12pt;
            font-weight: bold;
            color: #34495e;
            margin-top: 1.5rem;
            margin-bottom: 0.5rem;
        }}

        /* Paragraphs */
        p {{
            margin: 0 0 1rem 0;
            text-align: justify;
            hyphens: auto;
        }}

        /* Lists */
        ul, ol {{
            margin: 0.5rem 0 1rem 1.5rem;
            line-height: 1.7;
        }}

        li {{
            margin-bottom: 0.3rem;
        }}

        /* Code blocks */
        pre {{
            background-color: #f8f8f8;
            border: 1px solid #e0e0e0;
            border-radius: 4px;
            padding: 1rem;
            overflow-x: auto;
            margin: 1rem 0;
            page-break-inside: avoid;
        }}

        pre code {{
            font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
            font-size: 9pt;
            line-height: 1.5;
            color: #222;
            background: none;
            padding: 0;
        }}

        /* Inline code */
        code {{
            font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
            font-size: 9.5pt;
            background-color: #f0f0f0;
            padding: 0.15em 0.4em;
            border-radius: 3px;
            color: #c0392b;
        }}

        pre code {{
            background: none;
            padding: 0;
            color: #222;
        }}

        /* Tables */
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 1.5rem 0;
            font-size: 9.5pt;
            page-break-inside: auto;
        }}

        tr {{
            page-break-inside: avoid;
            page-break-after: auto;
        }}

        th, td {{
            border: 1px solid #ddd;
            padding: 0.5rem 0.75rem;
            text-align: left;
            vertical-align: top;
        }}

        th {{
            background-color: #1a1a2e;
            color: white;
            font-family: 'Helvetica', 'Arial', sans-serif;
            font-weight: bold;
            font-size: 9pt;
        }}

        tr:nth-child(even) td {{
            background-color: #f9f9f9;
        }}

        /* Blockquotes */
        blockquote {{
            border-left: 4px solid #1a1a2e;
            margin: 1.5rem 0;
            padding: 0.5rem 1.5rem;
            background-color: #fafafa;
            font-style: italic;
            color: #444;
        }}

        /* Figures and images */
        .figure {{
            text-align: center;
            margin: 2rem 0;
            page-break-inside: avoid;
        }}

        .figure img {{
            max-width: 100%;
            height: auto;
            border: 1px solid #ddd;
        }}

        .figure figcaption {{
            font-family: 'Georgia', serif;
            font-size: 9pt;
            font-style: italic;
            color: #666;
            margin-top: 0.5rem;
        }}

        /* Mermaid diagrams placeholder */
        .mermaid {{
            background-color: #f5f5f5;
            border: 1px dashed #ccc;
            padding: 2rem;
            text-align: center;
            color: #888;
            font-style: italic;
            margin: 1rem 0;
            page-break-inside: avoid;
        }}

        /* Horizontal rule */
        hr {{
            border: none;
            border-top: 1px solid #ddd;
            margin: 2rem 0;
        }}

        /* Links */
        a {{
            color: #1a1a2e;
            text-decoration: underline;
        }}

        /* Strong/emphasis */
        strong {{
            font-weight: bold;
            color: #1a1a2e;
        }}

        em {{
            font-style: italic;
        }}

        /* Footnotes */
        .footnote {{
            font-size: 9pt;
            color: #555;
        }}

        /* Callout boxes */
        .callout {{
            border-left: 4px solid #1a1a2e;
            background-color: #f8f9fa;
            padding: 1rem 1.5rem;
            margin: 1.5rem 0;
            page-break-inside: avoid;
        }}

        .callout.warning {{
            border-left-color: #e67e22;
        }}

        .callout.danger {{
            border-left-color: #c0392b;
        }}

        .callout.info {{
            border-left-color: #3498db;
        }}

        .callout.success {{
            border-left-color: #27ae60;
        }}

        /* Definition lists */
        dl {{
            margin: 1rem 0;
        }}

        dt {{
            font-weight: bold;
            margin-top: 0.8rem;
            color: #1a1a2e;
        }}

        dd {{
            margin: 0.3rem 0 0.8rem 1.5rem;
            color: #444;
        }}

        /* Print-specific */
        @media print {{
            .chapter {{
                page-break-before: always;
            }}
            pre, table, blockquote, .figure, .callout {{
                page-break-inside: avoid;
            }}
        }}

        /* Chapter title string for running header */
        .chapter-title-string {{
            string-set: chapter-title content();
        }}
    </style>
</head>
<body>
    <div class="title-page">
        <div class="brand">BlackRootSec</div>
        <div class="main-title">The Complete Bug Bounty &amp;<br>Web Security Handbook</div>
        <div class="subtitle">From Fundamentals to Advanced Defensive Security</div>
        <div class="author">BlackRootSec</div>
        <div class="version">Version 1.0 — Draft</div>
    </div>

    <div class="toc-page">
        <h1>Table of Contents</h1>
        {toc}
    </div>

    {content}
</body>
</html>
"""

CHAPTER_TEMPLATE = """
<div class="chapter">
    <div class="chapter-header">
        <div class="part-label">{part}</div>
        <h1 class="chapter-title-string">{title}</h1>
        <div class="meta">{meta}</div>
    </div>
    {content}
</div>
"""

def extract_chapter_metadata(content):
    """Extract part and title from chapter markdown."""
    lines = content.split('\n')
    part = ""
    title = ""
    meta = ""
    for line in lines:
        if line.startswith('**Part I') or line.startswith('**Part II') or line.startswith('**Part III') or \
           line.startswith('**Part IV') or line.startswith('**Part V') or line.startswith('**Part VI') or \
           line.startswith('**Part VII') or line.startswith('**Part VIII') or line.startswith('**Part IX'):
            part = line.strip('*').strip()
        elif line.startswith('# Chapter'):
            title = line.strip('#').strip()
        elif line.startswith('**Book:'):
            meta = line.strip('*').strip()
    return part, title, meta

def process_mermaid_blocks(html):
    """Convert mermaid code blocks to styled placeholder divs."""
    # Pattern to match mermaid code blocks
    pattern = r'<pre><code class="language-mermaid">(.*?)</code></pre>'
    def replace_mermaid(match):
        mermaid_code = match.group(1)
        # Try to extract diagram type
        diagram_type = "Diagram"
        first_line = mermaid_code.strip().split('\n')[0].strip()
        if first_line.startswith('flowchart') or first_line.startswith('graph'):
            diagram_type = "Flowchart"
        elif first_line.startswith('sequenceDiagram'):
            diagram_type = "Sequence Diagram"
        elif first_line.startswith('classDiagram'):
            diagram_type = "Class Diagram"
        elif first_line.startswith('stateDiagram'):
            diagram_type = "State Diagram"
        elif first_line.startswith('erDiagram'):
            diagram_type = "ER Diagram"
        elif first_line.startswith('journey'):
            diagram_type = "User Journey"
        elif first_line.startswith('gantt'):
            diagram_type = "Gantt Chart"
        elif first_line.startswith('pie'):
            diagram_type = "Pie Chart"
        elif first_line.startswith('timeline'):
            diagram_type = "Timeline"

        return f'<div class="mermaid">[Mermaid {diagram_type} — renders in HTML/PDF viewers with Mermaid support]</div>'

    return re.sub(pattern, replace_mermaid, html, flags=re.DOTALL)

def build_toc(chapters):
    """Build table of contents HTML."""
    toc_parts = {}
    for chap in chapters:
        part = chap['part'] or "Unknown Part"
        if part not in toc_parts:
            toc_parts[part] = []
        toc_parts[part].append(chap)

    toc_html = []
    for part, chaps in toc_parts.items():
        toc_html.append(f'<div class="part">{part}</div>')
        for chap in chaps:
            toc_html.append(
                f'<div class="chapter">'
                f'<a href="#{chap["anchor"]}">'
                f'<span class="num">{chap["num"]}.</span>'
                f'{chap["title"]}'
                f'</a>'
                f'</div>'
            )
    return '\n'.join(toc_html)

def main():
    print("Building The Complete Bug Bounty & Web Security Handbook PDF...")
    print(f"Found {len(CHAPTER_FILES)} chapters")

    chapters = []
    all_html_content = []

    for i, chapter_file in enumerate(CHAPTER_FILES):
        print(f"Processing {chapter_file.name}...")

        with open(chapter_file, 'r', encoding='utf-8') as f:
            content = f.read()

        # Extract metadata
        part, title, meta = extract_chapter_metadata(content)

        # Chapter number from filename
        match = re.search(r'chapter-(\d+)', chapter_file.name)
        chap_num = int(match.group(1)) if match else i + 1

        # Convert markdown to HTML
        md.reset()
        html_content = md.convert(content)

        # Process mermaid blocks
        html_content = process_mermaid_blocks(html_content)

        # Create anchor for TOC
        anchor = f"chapter-{chap_num}"

        # Wrap in chapter template
        chapter_html = CHAPTER_TEMPLATE.format(
            part=part,
            title=title,
            meta=meta,
            content=html_content
        )

        # Add anchor to first heading or chapter div
        chapter_html = chapter_html.replace('<div class="chapter">',
                                             f'<div class="chapter" id="{anchor}">')

        chapters.append({
            'num': chap_num,
            'title': title,
            'part': part,
            'anchor': anchor
        })

        all_html_content.append(chapter_html)

    # Build TOC
    toc_html = build_toc(chapters)

    # Combine all content
    full_html = HTML_TEMPLATE.format(
        toc=toc_html,
        content='\n'.join(all_html_content)
    )

    # Write HTML for debugging
    html_path = OUTPUT_DIR / "handbook.html"
    with open(html_path, 'w', encoding='utf-8') as f:
        f.write(full_html)
    print(f"HTML written to {html_path}")

    # Generate PDF with weasyprint
    try:
        from weasyprint import HTML, CSS
        from weasyprint.text.fonts import FontConfiguration

        pdf_path = OUTPUT_DIR / "The_Complete_Bug_Bounty_Web_Security_Handbook.pdf"
        print("Generating PDF with weasyprint...")

        font_config = FontConfiguration()
        html_doc = HTML(string=full_html, base_url=str(MANUSCRIPT_DIR))
        html_doc.write_pdf(
            str(pdf_path),
            font_config=font_config,
            optimize_size=('fonts', 'images')
        )

        print(f"PDF generated: {pdf_path}")
        print(f"PDF size: {pdf_path.stat().st_size / (1024*1024):.2f} MB")

    except Exception as e:
        print(f"Error generating PDF: {e}")
        import traceback
        traceback.print_exc()
        return 1

    # Create zip file
    import zipfile
    zip_path = OUTPUT_DIR / "The_Complete_Bug_Bounty_Web_Security_Handbook.zip"
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
        zf.write(pdf_path, pdf_path.name)
    print(f"ZIP created: {zip_path}")
    print(f"ZIP size: {zip_path.stat().st_size / (1024*1024):.2f} MB")

    return 0

if __name__ == "__main__":
    exit(main())