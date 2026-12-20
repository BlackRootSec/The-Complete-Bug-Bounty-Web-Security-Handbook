#!/usr/bin/env python3
"""
Professional book builder v2 - converts all 25 markdown chapters to a professional PDF
using python-markdown and WeasyPrint with embedded SVG diagrams.
"""
import os
import re
import markdown
from pathlib import Path

MANUSCRIPT_DIR = Path("MANUSCRIPT")
DIAGRAMS_DIR = Path("diagrams")
OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(exist_ok=True)

CHAPTER_FILES = sorted(MANUSCRIPT_DIR.glob("chapter-*.md"))

def process_chapter(chapter_path, chapter_num):
    """Process a single chapter: insert SVG diagrams, convert markdown."""
    content = chapter_path.read_text(encoding='utf-8')
    
    # Replace diagram references ![Figure X.Y](diagrams/diagram-NNN.svg) with inline SVG
    def replace_diagram(match):
        fig_num = match.group(1)
        diag_name = match.group(2)
        svg_path = DIAGRAMS_DIR / f"{diag_name}.svg"
        if svg_path.exists():
            svg_content = svg_path.read_text(encoding='utf-8')
            svg_content = re.sub(r'<\?xml[^>]+\?>', '', svg_content)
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
    
    # Extract metadata
    part = "Cybersecurity Fundamentals"
    title = f"Chapter {chapter_num}"
    
    for line in content.split('\n'):
        if line.startswith('**Part'):
            part = line.strip('*').strip()
        elif line.startswith('# '):
            title = line.strip('#').strip()
            break
            
    # Clean markdown
    html_content = markdown.markdown(
        content,
        extensions=['fenced_code', 'tables', 'attr_list', 'nl2br', 'sane_lists']
    )
    
    return part, title, html_content

def main():
    print("Building professional PDF book...")
    chapters = []
    chapter_htmls = []
    
    for i, file_path in enumerate(CHAPTER_FILES, 1):
        print(f"Processing {file_path.name}...")
        part, title, html_content = process_chapter(file_path, i)
        anchor = f"chapter-{i}"
        
        chapters.append({
            'num': i,
            'title': title,
            'part': part,
            'anchor': anchor
        })
        
        chap_html = f'''
<div class="chapter" id="{anchor}">
    <div class="chapter-header">
        <div class="part-label">{part}</div>
        <h1 class="chapter-title">{title}</h1>
    </div>
    <div class="chapter-body">
        {html_content}
    </div>
</div>
'''
        chapter_htmls.append(chap_html)
        
    # Build TOC
    toc_html = []
    current_part = ""
    for chap in chapters:
        if chap['part'] != current_part:
            current_part = chap['part']
            toc_html.append(f'<div class="toc-part">{current_part}</div>')
        toc_html.append(f'<div class="toc-item"><a href="#{chap["anchor"]}"><span class="toc-num">{chap["num"]}.</span> <span class="toc-title">{chap["title"]}</span></a></div>')
        
    full_toc = '\n'.join(toc_html)
    
    html_doc = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>The Complete Bug Bounty &amp; Web Security Handbook</title>
    <style>
        @page {{
            size: A4;
            margin: 25mm 20mm;
            @top-center {{
                content: "The Complete Bug Bounty & Web Security Handbook";
                font-family: 'Georgia', serif;
                font-size: 8.5pt;
                color: #666;
            }}
            @bottom-center {{
                content: counter(page);
                font-family: 'Helvetica', 'Arial', sans-serif;
                font-size: 9pt;
                color: #666;
            }}
        }}
        @page cover {{
            margin: 0;
            @top-center {{ content: none; }}
            @bottom-center {{ content: none; }}
        }}
        
        body {{
            font-family: 'Georgia', serif;
            font-size: 10.5pt;
            line-height: 1.6;
            color: #2c3e50;
            background: #fff;
        }}
        
        .cover-page {{
            page: cover;
            page-break-after: always;
            height: 297mm;
            width: 210mm;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            text-align: center;
            background: linear-gradient(135deg, #0f2027 0%, #203a43 50%, #2c5364 100%);
            color: white;
            padding: 40mm;
        }}
        
        .cover-title {{
            font-size: 38pt;
            font-weight: bold;
            line-height: 1.2;
            margin-bottom: 8mm;
            font-family: 'Helvetica', 'Arial', sans-serif;
        }}
        
        .cover-subtitle {{
            font-size: 15pt;
            font-weight: 300;
            color: #bdc3c7;
            margin-bottom: 20mm;
            font-family: 'Helvetica', 'Arial', sans-serif;
        }}
        
        .cover-meta {{
            font-size: 11pt;
            letter-spacing: 2px;
            text-transform: uppercase;
            color: #3498db;
            font-family: 'Helvetica', 'Arial', sans-serif;
        }}
        
        .title-page {{
            page-break-after: always;
            height: 100vh;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            text-align: center;
            padding: 40mm;
        }}
        
        .title-page h1 {{
            font-size: 26pt;
            color: #1a1a2e;
            margin-bottom: 6mm;
            font-family: 'Helvetica', 'Arial', sans-serif;
        }}
        
        .toc-page {{
            page-break-after: always;
        }}
        
        .toc-page h1 {{
            font-size: 22pt;
            color: #1a1a2e;
            border-bottom: 2px solid #1a1a2e;
            padding-bottom: 4mm;
            margin-bottom: 8mm;
            font-family: 'Helvetica', 'Arial', sans-serif;
        }}
        
        .toc-part {{
            font-size: 12pt;
            font-weight: bold;
            color: #2980b9;
            margin-top: 6mm;
            margin-bottom: 2mm;
            font-family: 'Helvetica', 'Arial', sans-serif;
            text-transform: uppercase;
            letter-spacing: 1px;
        }}
        
        .toc-item {{
            margin-bottom: 2.5mm;
            font-size: 10pt;
        }}
        
        .toc-item a {{
            text-decoration: none;
            color: #2c3e50;
            display: flex;
            justify-content: space-between;
        }}
        
        .toc-item a::after {{
            content: leader(".") target-counter(attr(href), page);
            color: #95a5a6;
            margin-left: 5mm;
        }}
        
        .toc-num {{
            font-weight: bold;
            color: #1a1a2e;
            margin-right: 2mm;
        }}
        
        .chapter {{
            page-break-before: always;
        }}
        
        .chapter-header {{
            border-bottom: 2px solid #1a1a2e;
            padding-bottom: 4mm;
            margin-bottom: 8mm;
        }}
        
        .part-label {{
            font-family: 'Helvetica', 'Arial', sans-serif;
            font-size: 10pt;
            font-weight: bold;
            text-transform: uppercase;
            letter-spacing: 2px;
            color: #2980b9;
            margin-bottom: 2mm;
        }}
        
        .chapter-title {{
            font-family: 'Helvetica', 'Arial', sans-serif;
            font-size: 20pt;
            font-weight: bold;
            color: #1a1a2e;
            margin: 0;
            line-height: 1.3;
        }}
        
        h2 {{
            font-family: 'Helvetica', 'Arial', sans-serif;
            font-size: 15pt;
            font-weight: bold;
            color: #1a1a2e;
            margin-top: 8mm;
            margin-bottom: 3mm;
            border-bottom: 1px solid #ddd;
            padding-bottom: 2mm;
        }}
        
        h3 {{
            font-family: 'Helvetica', 'Arial', sans-serif;
            font-size: 12.5pt;
            font-weight: bold;
            color: #2c3e50;
            margin-top: 6mm;
            margin-bottom: 2mm;
        }}
        
        p {{
            margin-bottom: 4mm;
            text-align: justify;
            hyphens: auto;
        }}
        
        ul, ol {{
            margin: 3mm 0 4mm 6mm;
            line-height: 1.6;
        }}
        
        li {{
            margin-bottom: 1.5mm;
        }}
        
        pre {{
            background: #f8f9fa;
            border: 1px solid #e0e0e0;
            border-radius: 4px;
            padding: 4mm 5mm;
            font-family: 'Consolas', 'Courier New', monospace;
            font-size: 8.5pt;
            line-height: 1.45;
            overflow-x: auto;
            margin: 5mm 0;
            page-break-inside: avoid;
        }}
        
        code {{
            font-family: 'Consolas', 'Courier New', monospace;
            font-size: 9pt;
            background: #f0f0f0;
            padding: 0.15em 0.4em;
            border-radius: 3px;
            color: #c0392b;
        }}
        
        pre code {{
            background: none;
            border: none;
            padding: 0;
            color: #222;
        }}
        
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 6mm 0;
            font-size: 9.5pt;
            page-break-inside: avoid;
        }}
        
        th, td {{
            border: 1px solid #ddd;
            padding: 2.5mm 3.5mm;
            text-align: left;
            vertical-align: top;
        }}
        
        th {{
            background: #1a1a2e;
            color: white;
            font-family: 'Helvetica', 'Arial', sans-serif;
            font-weight: bold;
        }}
        
        tr:nth-child(even) td {{
            background: #f9f9f9;
        }}
        
        blockquote {{
            border-left: 4px solid #1a1a2e;
            background: #f8f9fa;
            padding: 3mm 5mm;
            margin: 5mm 0;
            font-style: italic;
            color: #555;
            page-break-inside: avoid;
        }}
        
        .figure {{
            text-align: center;
            margin: 8mm 0;
            page-break-inside: avoid;
        }}
        
        .figure-content {{
            background: white;
            border: 1px solid #ddd;
            border-radius: 6px;
            padding: 4mm;
            display: inline-block;
            max-width: 100%;
            box-shadow: 0 2px 6px rgba(0,0,0,0.05);
        }}
        
        .figure-img {{
            max-width: 100%;
            height: auto;
            display: block;
            margin: 0 auto;
        }}
        
        .figure-caption {{
            font-family: 'Georgia', serif;
            font-size: 9.5pt;
            font-style: italic;
            color: #666;
            margin-top: 3mm;
        }}
        
        hr {{
            border: none;
            border-top: 1px solid #ddd;
            margin: 6mm 0;
        }}
    </style>
</head>
<body>
    <div class="cover-page">
        <div class="cover-title">The Complete Bug Bounty<br>&amp; Web Security Handbook</div>
        <div class="cover-subtitle">A Comprehensive Guide to Web Application Security Testing,<br>Vulnerability Discovery, and Responsible Disclosure</div>
        <div class="cover-meta">25 Chapters &bull; 59 Professional Diagrams &bull; Reference Edition</div>
    </div>
    
    <div class="title-page">
        <h1>The Complete Bug Bounty &amp; Web Security Handbook</h1>
        <p style="font-size: 13pt; color: #7f8c8d; margin-bottom: 10mm;">Professional Reference Edition for GitHub Distribution</p>
        <p style="font-size: 12pt; margin-bottom: 20mm;">BlackRootSec &bull; December 2026</p>
        <div style="border: 1px solid #bdc3c7; background: #f8f9fa; padding: 6mm 10mm; border-radius: 6px; max-width: 120mm;">
            <p style="font-size: 9pt; color: #555; margin: 0;"><strong>Educational and Authorized Testing Purposes Only</strong><br>Always obtain proper authorization before testing any systems.</p>
        </div>
    </div>
    
    <div class="toc-page">
        <h1>Table of Contents</h1>
        {full_toc}
    </div>
    
    <div class="chapters">
        {''.join(chapter_htmls)}
    </div>
</body>
</html>
'''
    
    html_path = OUTPUT_DIR / "handbook_v2.html"
    html_path.write_text(html_doc, encoding='utf-8')
    print(f"HTML written to {html_path}")
    
    # Convert with WeasyPrint
    pdf_path = OUTPUT_DIR / "The_Complete_Bug_Bounty_Web_Security_Handbook_Professional.pdf"
    print(f"Converting to PDF: {pdf_path}")
    
    from weasyprint import HTML
    HTML(string=html_doc).write_pdf(str(pdf_path))
    print(f"PDF generated successfully: {pdf_path}")
    
    # Create ZIP
    import zipfile
    zip_path = OUTPUT_DIR / "The_Complete_Bug_Bounty_Web_Security_Handbook_Professional.zip"
    print(f"Creating ZIP archive: {zip_path}")
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        zf.write(pdf_path, arcname=pdf_path.name)
        zf.writestr("README.md", "# The Complete Bug Bounty & Web Security Handbook\n\nProfessional Edition with 59 embedded SVG diagrams.")
    print(f"ZIP created: {zip_path}")
    
    pdf_size = pdf_path.stat().st_size / (1024 * 1024)
    zip_size = zip_path.stat().st_size / (1024 * 1024)
    print(f"PDF size: {pdf_size:.2f} MB")
    print(f"ZIP size: {zip_size:.2f} MB")
    print("Done!")

if __name__ == '__main__':
    main()
