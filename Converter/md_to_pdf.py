#!/usr/bin/env python3
"""
Markdown to PDF Converter
Converts .md files to .pdf format using markdown and weasyprint
"""

import argparse
import sys
from pathlib import Path
from typing import Optional

import markdown
from weasyprint import HTML, CSS
from pygments.formatters import HtmlFormatter


def get_default_css():
    """Return default CSS styling for the PDF"""
    pygments_css = HtmlFormatter(style='monokai').get_style_defs('.codehilite')

    return f"""
    @page {{
        size: A4;
        margin: 2cm;
    }}

    body {{
        font-family: 'Helvetica Neue', Arial, sans-serif;
        font-size: 12pt;
        line-height: 1.6;
        color: #333;
        max-width: 100%;
    }}

    h1 {{
        color: #2c3e50;
        border-bottom: 2px solid #3498db;
        padding-bottom: 10px;
        font-size: 24pt;
    }}

    h2 {{
        color: #34495e;
        border-bottom: 1px solid #bdc3c7;
        padding-bottom: 8px;
        font-size: 18pt;
    }}

    h3 {{
        color: #7f8c8d;
        font-size: 14pt;
    }}

    code {{
        background-color: #f4f4f4;
        padding: 2px 6px;
        border-radius: 3px;
        font-family: 'Courier New', monospace;
        font-size: 10pt;
    }}

    pre {{
        background-color: #272822;
        color: #f8f8f2;
        padding: 15px;
        border-radius: 5px;
        overflow-x: auto;
        font-size: 10pt;
    }}

    pre code {{
        background-color: transparent;
        padding: 0;
        color: inherit;
    }}

    blockquote {{
        border-left: 4px solid #3498db;
        margin: 1em 0;
        padding: 0.5em 1em;
        background-color: #ecf0f1;
        font-style: italic;
    }}

    table {{
        border-collapse: collapse;
        width: 100%;
        margin: 1em 0;
    }}

    th, td {{
        border: 1px solid #bdc3c7;
        padding: 10px;
        text-align: left;
    }}

    th {{
        background-color: #3498db;
        color: white;
    }}

    tr:nth-child(even) {{
        background-color: #f9f9f9;
    }}

    a {{
        color: #3498db;
        text-decoration: none;
    }}

    a:hover {{
        text-decoration: underline;
    }}

    img {{
        max-width: 100%;
        height: auto;
    }}

    ul, ol {{
        margin: 1em 0;
        padding-left: 2em;
    }}

    li {{
        margin: 0.5em 0;
    }}

    hr {{
        border: none;
        border-top: 1px solid #bdc3c7;
        margin: 2em 0;
    }}

    {pygments_css}
    """


def convert_md_to_pdf(input_file: str, output_file: Optional[str] = None, css_file: Optional[str] = None):
    """
    Convert a Markdown file to PDF

    Args:
        input_file: Path to the input .md file
        output_file: Path to the output .pdf file (optional)
        css_file: Path to custom CSS file (optional)
    """
    input_path = Path(input_file)

    if not input_path.exists():
        print(f"Error: File '{input_file}' tidak ditemukan.")
        sys.exit(1)

    if not input_path.suffix.lower() == '.md':
        print(f"Warning: File '{input_file}' bukan file .md")

    # Set output filename
    if output_file is None:
        output_file = str(input_path.with_suffix('.pdf'))

    # Read markdown content
    with open(input_path, 'r', encoding='utf-8') as f:
        md_content = f.read()

    # Configure markdown extensions
    md_extensions = [
        'extra',
        'codehilite',
        'toc',
        'tables',
        'fenced_code',
        'nl2br',
    ]

    # Convert markdown to HTML
    md = markdown.Markdown(extensions=md_extensions)
    html_content = md.convert(md_content)

    # Wrap in HTML document
    full_html = f"""
    <!DOCTYPE html>
    <html lang="id">
    <head>
        <meta charset="UTF-8">
        <title>{input_path.stem}</title>
    </head>
    <body>
        {html_content}
    </body>
    </html>
    """

    # Get CSS
    if css_file and Path(css_file).exists():
        with open(css_file, 'r', encoding='utf-8') as f:
            css_content = f.read()
    else:
        css_content = get_default_css()

    # Convert to PDF
    try:
        html = HTML(string=full_html, base_url=str(input_path.parent))
        css = CSS(string=css_content)
        html.write_pdf(str(output_file), stylesheets=[css])
        print(f"Berhasil mengkonversi: {input_file} -> {output_file}")
    except Exception as e:
        print(f"Error saat mengkonversi: {e}")
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description='Konversi file Markdown (.md) ke PDF',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Contoh penggunaan:
  python md_to_pdf.py dokumen.md
  python md_to_pdf.py dokumen.md -o output.pdf
  python md_to_pdf.py dokumen.md --css custom.css
        """
    )

    parser.add_argument('input', help='File Markdown yang akan dikonversi')
    parser.add_argument('-o', '--output', help='Nama file PDF output (opsional)')
    parser.add_argument('--css', help='File CSS custom untuk styling (opsional)')

    args = parser.parse_args()

    convert_md_to_pdf(args.input, args.output, args.css)


if __name__ == '__main__':
    main()
