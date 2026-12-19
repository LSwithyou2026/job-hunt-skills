#!/usr/bin/env python3
"""Render a Markdown resume into 1-page A4 PDF and PNG preview using Chrome headless.

Zero third-party Python dependencies.
Features:
- Saves outputs to ~/job-hunt/resumes-pdf/ by default.
- Auto-detects language (zh/en): Chinese resumes auto-attach ~/job-hunt/assets/id-photo.jpg;
  English resumes omit photo by default (international/foreign-company convention), overridable via --photo / --no-photo.
- Automatic 1-page A4 QA check with 3-tier density fallback (normal -> compact -> tight).
"""

import argparse
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

MAC_CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
]

PATH_CHROME_BINARIES = [
    "google-chrome",
    "google-chrome-stable",
    "chromium",
    "chromium-browser",
    "microsoft-edge",
    "msedge",
    "chrome",
]

WIN_CHROME_REL_PATHS = [
    r"Google\Chrome\Application\chrome.exe",
    r"Microsoft\Edge\Application\msedge.exe",
    r"Chromium\Application\chrome.exe",
]

DEFAULT_EXPORT_DIR = Path.home() / "job-hunt" / "resumes-pdf"
DEFAULT_PHOTO_PATH = Path.home() / "job-hunt" / "assets" / "id-photo.jpg"

DENSITY_PRESETS = {
    "normal": {
        "font_size": "9.5pt",
        "line_height": "1.38",
        "pad_v": "12mm",
        "pad_h": "13.5mm",
        "section_mt": "11.5pt",
        "entry_mt": "6pt",
        "li_mb": "3.5pt",
        "top_bar_mb": "9.5mm",
    },
    "compact": {
        "font_size": "9.1pt",
        "line_height": "1.32",
        "pad_v": "10mm",
        "pad_h": "12.5mm",
        "section_mt": "9pt",
        "entry_mt": "4.8pt",
        "li_mb": "2.6pt",
        "top_bar_mb": "7.5mm",
    },
    "tight": {
        "font_size": "8.7pt",
        "line_height": "1.27",
        "pad_v": "8.5mm",
        "pad_h": "11.5mm",
        "section_mt": "7.2pt",
        "entry_mt": "3.8pt",
        "li_mb": "2pt",
        "top_bar_mb": "6mm",
    },
}


def find_chrome() -> str:
    env_chrome = os.environ.get("CHROME_PATH", "").strip()
    if env_chrome:
        p = Path(env_chrome).expanduser()
        if p.exists():
            return str(p)

    for path in MAC_CHROME_CANDIDATES:
        if Path(path).exists():
            return path

    for binary in PATH_CHROME_BINARIES:
        found = shutil.which(binary)
        if found:
            return found

    for env_var in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
        base = os.environ.get(env_var)
        if not base:
            continue
        for rel in WIN_CHROME_REL_PATHS:
            candidate = Path(base) / rel
            if candidate.exists():
                return str(candidate)

    raise FileNotFoundError(
        "No supported Chromium browser found (checked CHROME_PATH, macOS/Windows install paths, and PATH for Chrome/Edge/Chromium)."
    )


def detect_language(md_text: str) -> str:
    cjk_chars = len(re.findall(r"[\u4e00-\u9fff]", md_text))
    total_alpha = len(re.findall(r"[A-Za-z\u4e00-\u9fff]", md_text))
    if total_alpha == 0:
        return "zh"
    return "zh" if (cjk_chars / total_alpha) >= 0.15 else "en"


def count_pdf_pages(pdf_path: Path) -> int:
    data = pdf_path.read_bytes()
    # Chrome headless emits /Type /Pages ... /Count N and individual /Type /Page objects
    page_objs = len(re.findall(rb"/Type\s*/Page(?![A-Za-z])", data))
    if page_objs > 0:
        return page_objs
    counts = [int(m.group(1)) for m in re.finditer(rb"/Type\s*/Pages\b[^>]*?/Count\s+(\d+)", data, re.S)]
    return max(counts) if counts else 1


def format_inline(text: str) -> str:
    escaped = html.escape(text, quote=False)
    escaped = re.sub(
        r"\[([^\]]+)\]\((https?://[^)]+)\)",
        r'<a href="\2" target="_blank">\1</a>',
        escaped,
    )
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    escaped = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", escaped)
    return escaped


def parse_resume_markdown(md_text: str) -> dict:
    lines = [line.rstrip() for line in md_text.splitlines()]
    name = ""
    meta_lines: list[str] = []
    sections: list[dict] = []

    current_section: dict | None = None
    in_header = True

    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line or line == "---":
            i += 1
            continue

        if line.startswith("# ") and not name:
            name = line[2:].strip()
            i += 1
            continue

        if line.startswith("## "):
            in_header = False
            current_section = {"title": line[3:].strip(), "blocks": []}
            sections.append(current_section)
            i += 1
            continue

        if in_header:
            if not line.startswith(">"):
                meta_lines.append(line)
            i += 1
            continue

        if current_section is None:
            i += 1
            continue

        if line.startswith("### "):
            raw_title = line[4:].strip()
            title = raw_title
            subtitle = ""
            if " | " in raw_title:
                left, right = raw_title.split(" | ", 1)
                title, subtitle = left.strip(), right.strip()
            else:
                j = i + 1
                while j < len(lines) and not lines[j].strip():
                    j += 1
                if j < len(lines):
                    nxt = lines[j].strip()
                    if (
                        not nxt.startswith("-")
                        and not nxt.startswith("#")
                        and not nxt.startswith(">")
                        and (
                            nxt.startswith("`")
                            or nxt.startswith("*")
                            or "·" in nxt
                            or bool(re.search(r"\b(?:19|20)\d{2}\b", nxt))
                        )
                        and len(nxt) < 80
                    ):
                        subtitle = nxt.strip("*").replace("`", "")
                        i = j
            current_section["blocks"].append(
                {"type": "entry", "title": title, "subtitle": subtitle}
            )
            i += 1
            continue

        if line.startswith("- ") or line.startswith("* "):
            items = []
            while i < len(lines):
                cur = lines[i].strip()
                if cur.startswith("- ") or cur.startswith("* "):
                    items.append(cur[2:].strip())
                    i += 1
                else:
                    break
            current_section["blocks"].append({"type": "list", "items": items})
            continue

        if line.startswith(">"):
            i += 1
            continue

        current_section["blocks"].append({"type": "paragraph", "text": line})
        i += 1

    return {"name": name, "meta_lines": meta_lines, "sections": sections}


def get_template_css(template: str, density: str = "normal") -> str:
    d = DENSITY_PRESETS[density]
    common = f"""
    @page {{
      size: A4;
      margin: 0;
    }}
    * {{
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }}
    html, body {{
      width: 210mm;
      height: 297mm;
      background: #ffffff;
      -webkit-print-color-adjust: exact;
      print-color-adjust: exact;
      font-family: "Inter", "Arial", "Roboto", "PingFang SC", "Noto Sans SC", "Hiragino Sans GB", "Microsoft YaHei", "WenQuanYi Micro Hei", -apple-system, sans-serif;
      color: #262626;
      font-size: {d['font_size']};
      font-weight: 500;
      line-height: {d['line_height']};
      -webkit-font-smoothing: antialiased;
    }}
    a {{
      color: inherit;
      text-decoration: none;
      border-bottom: 1px dotted #94a3b8;
    }}
    code {{
      font-family: inherit;
      font-weight: 500;
    }}
    .page {{
      width: 210mm;
      min-height: 297mm;
      padding: {d['pad_v']} {d['pad_h']} {d['pad_v']} {d['pad_h']};
      position: relative;
    }}
    .header-row {{
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 14px;
    }}
    .header-info {{
      flex: 1;
      min-width: 0;
    }}
    .photo-box {{
      width: 23.5mm;
      height: 30.5mm;
      margin-top: 3px;
      border-radius: 2.5px;
      overflow: hidden;
      border: 0.5px solid #e5e7eb;
      flex-shrink: 0;
      background: #ffffff;
    }}
    .photo-box img {{
      width: 100%;
      height: 100%;
      object-fit: cover;
      object-position: center 15%;
      display: block;
    }}
    .entry-header {{
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      gap: 10px;
      margin-top: {d['entry_mt']};
      margin-bottom: 2.5pt;
    }}
    .entry-title {{
      font-size: 9.8pt;
      font-weight: 700;
      color: #111827;
    }}
    .entry-sub {{
      font-size: 8.6pt;
      color: #64748b;
      white-space: nowrap;
      flex-shrink: 0;
    }}
    ul {{
      padding-left: 13pt;
      margin-top: 2pt;
      margin-bottom: 4pt;
    }}
    li {{
      margin-bottom: {d['li_mb']};
      text-align: justify;
    }}
    li:last-child {{
      margin-bottom: 0;
    }}
    p {{
      margin-top: 2.5pt;
      margin-bottom: 3pt;
      text-align: justify;
    }}
    section {{
      margin-top: {d['section_mt']};
    }}
    strong {{
      color: #111827;
      font-weight: 700;
    }}
    """

    if template == "classic":
        return common + """
        .header {
          padding-bottom: 8pt;
          border-bottom: 1.5px solid #111827;
          margin-bottom: 2pt;
        }
        .name {
          font-size: 17.5pt;
          font-weight: 700;
          letter-spacing: 0.4px;
          color: #111827;
          margin-bottom: 4pt;
        }
        .meta-line {
          font-size: 8.7pt;
          color: #374151;
          line-height: 1.48;
        }
        h2 {
          font-size: 10.5pt;
          font-weight: 700;
          color: #111827;
          border-bottom: 1px solid #d1d5db;
          padding-bottom: 2.5pt;
          margin-bottom: 4.5pt;
        }
        """

    if template == "modern":
        return common + f"""
        .page {{
          padding-top: 0;
        }}
        .top-bar {{
          height: 4px;
          background: #1e3a8a;
          margin: 0 -{d['pad_h']} {d['top_bar_mb']} -{d['pad_h']};
        }}
        .header {{
          padding-bottom: 8pt;
          border-bottom: 1.2px solid #cbd5e1;
          margin-bottom: 2pt;
        }}
        .name {{
          font-size: 17.5pt;
          font-weight: 700;
          color: #0f172a;
          letter-spacing: 0.3px;
          margin-bottom: 4pt;
        }}
        .meta-line {{
          font-size: 8.7pt;
          color: #334155;
          line-height: 1.48;
        }}
        h2 {{
          font-size: 10.4pt;
          font-weight: 700;
          color: #1e3a8a;
          border-bottom: 1px solid #dbeafe;
          padding-bottom: 2.5pt;
          margin-bottom: 4.5pt;
          display: flex;
          align-items: center;
          gap: 6px;
        }}
        h2::before {{
          content: "";
          display: inline-block;
          width: 3px;
          height: 10.5pt;
          background: #1e3a8a;
          border-radius: 1px;
        }}
        .entry-sub {{
          color: #475569;
        }}
        a {{
          color: #1e3a8a;
          border-bottom-color: #bfdbfe;
        }}
        """

    # editorial
    return common + """
    .header {
      padding-bottom: 8pt;
      border-bottom: 1.5px solid #0f766e;
      margin-bottom: 2pt;
    }
    .name {
      font-size: 18pt;
      font-weight: 700;
      color: #1c1917;
      margin-bottom: 4pt;
    }
    .meta-line {
      font-size: 8.7pt;
      color: #44403c;
      line-height: 1.48;
    }
    h2 {
      font-size: 10.2pt;
      font-weight: 700;
      color: #0f766e;
      letter-spacing: 0.6px;
      padding-bottom: 2.5pt;
      margin-bottom: 4.5pt;
      border-bottom: 1px solid #e7e5e4;
    }
    a {
      color: #0f766e;
      border-bottom-color: #99f6e4;
    }
    """


def render_html(
    parsed: dict,
    template: str,
    photo_uri: str = "",
    density: str = "normal",
    lang: str = "zh",
) -> str:
    meta_html = "\n".join(
        f'<div class="meta-line">{format_inline(line)}</div>'
        for line in parsed["meta_lines"]
    )
    photo_html = (
        f'<div class="photo-box"><img src="{photo_uri}" alt="ID Photo" /></div>'
        if photo_uri
        else ""
    )

    sections_html = []
    for sec in parsed["sections"]:
        parts = [f"<h2>{html.escape(sec['title'])}</h2>"]
        for blk in sec["blocks"]:
            if blk["type"] == "entry":
                sub_html = (
                    f'<span class="entry-sub">{format_inline(blk["subtitle"])}</span>'
                    if blk["subtitle"]
                    else ""
                )
                parts.append(
                    f'<div class="entry-header">'
                    f'<span class="entry-title">{format_inline(blk["title"])}</span>'
                    f"{sub_html}</div>"
                )
            elif blk["type"] == "list":
                lis = "\n".join(f"<li>{format_inline(it)}</li>" for it in blk["items"])
                parts.append(f"<ul>{lis}</ul>")
            elif blk["type"] == "paragraph":
                parts.append(f"<p>{format_inline(blk['text'])}</p>")
        sections_html.append(f"<section>{''.join(parts)}</section>")

    top_bar = '<div class="top-bar"></div>' if template == "modern" else ""
    css = get_template_css(template, density=density)
    html_lang = "zh-CN" if lang == "zh" else "en"

    return f"""<!DOCTYPE html>
<html lang="{html_lang}">
<head>
<meta charset="utf-8" />
<title>{html.escape(parsed['name'] or 'Resume')}</title>
<style>{css}</style>
</head>
<body>
  <div class="page">
    {top_bar}
    <header class="header">
      <div class="header-row">
        <div class="header-info">
          <h1 class="name">{html.escape(parsed['name'])}</h1>
          {meta_html}
        </div>
        {photo_html}
      </div>
    </header>
    {''.join(sections_html)}
  </div>
</body>
</html>
"""


def render_with_chrome(chrome: str, html_str: str, pdf_path: Path, png_path: Path) -> int:
    with tempfile.NamedTemporaryFile("w", suffix=".html", encoding="utf-8", delete=False) as tf:
        tf.write(html_str)
        html_path = Path(tf.name)

    try:
        file_url = html_path.as_uri()
        subprocess.run(
            [
                chrome,
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                "--no-pdf-header-footer",
                f"--print-to-pdf={pdf_path}",
                file_url,
            ],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        subprocess.run(
            [
                chrome,
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                "--hide-scrollbars",
                "--force-device-scale-factor=2",
                "--window-size=794,1123",
                f"--screenshot={png_path}",
                file_url,
            ],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
    finally:
        html_path.unlink(missing_ok=True)

    return count_pdf_pages(pdf_path)


def main() -> None:
    parser = argparse.ArgumentParser(description="Render Markdown resume to 1-page A4 PDF + PNG preview")
    parser.add_argument("--input", required=True, help="Path to Markdown resume file")
    parser.add_argument(
        "--template",
        choices=["auto", "classic", "modern", "editorial"],
        default="auto",
        help="Visual template style (auto: modern for zh, classic minimal B&W for en)",
    )
    parser.add_argument(
        "--lang",
        choices=["auto", "zh", "en"],
        default="auto",
        help="Resume language (auto-detected by default; zh auto-attaches ID photo, en omits photo)",
    )
    parser.add_argument(
        "--photo",
        default="",
        help="Explicit path to ID photo (overrides language default)",
    )
    parser.add_argument(
        "--no-photo",
        action="store_true",
        help="Force omit ID photo even on Chinese resumes",
    )
    parser.add_argument(
        "--density",
        choices=["auto", "normal", "compact", "tight"],
        default="auto",
        help="Layout density (auto tries normal -> compact -> tight to fit 1 page A4)",
    )
    parser.add_argument(
        "--max-pages",
        type=int,
        default=1,
        help="Maximum allowed PDF pages before failing (default: 1)",
    )
    parser.add_argument(
        "--allow-multipage",
        action="store_true",
        help="Do not fail/warn if the rendered PDF exceeds --max-pages",
    )
    parser.add_argument(
        "--out-dir",
        default=str(DEFAULT_EXPORT_DIR),
        help="Output directory (default: ~/job-hunt/resumes-pdf)",
    )
    parser.add_argument(
        "--name",
        default="",
        help="Output filename stem without extension (default: derived from input)",
    )
    args = parser.parse_args()

    in_path = Path(args.input).expanduser().resolve()
    if not in_path.exists():
        print(f"Input file not found: {in_path}", file=sys.stderr)
        sys.exit(1)

    md_text = in_path.read_text(encoding="utf-8")
    lang = detect_language(md_text) if args.lang == "auto" else args.lang
    template = ("modern" if lang == "zh" else "classic") if args.template == "auto" else args.template

    photo_uri = ""
    photo_label = "none"
    if not args.no_photo:
        if args.photo:
            p = Path(args.photo).expanduser().resolve()
            if not p.exists():
                print(f"Photo file not found: {p}", file=sys.stderr)
                sys.exit(1)
            photo_uri = p.as_uri()
            photo_label = str(p)
        elif lang == "zh" and DEFAULT_PHOTO_PATH.exists():
            photo_uri = DEFAULT_PHOTO_PATH.resolve().as_uri()
            photo_label = str(DEFAULT_PHOTO_PATH.resolve())

    out_dir = Path(args.out_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    stem = args.name.strip() or f"{in_path.stem}-{template}"
    pdf_path = out_dir / f"{stem}.pdf"
    png_path = out_dir / f"{stem}.png"

    parsed = parse_resume_markdown(md_text)
    chrome = find_chrome()

    densities_to_try = (
        ["normal", "compact", "tight"] if args.density == "auto" else [args.density]
    )

    used_density = densities_to_try[0]
    pages = 1
    max_pages = max(1, args.max_pages)
    for d in densities_to_try:
        used_density = d
        html_str = render_html(parsed, template, photo_uri=photo_uri, density=d, lang=lang)
        pages = render_with_chrome(chrome, html_str, pdf_path, png_path)
        if pages <= max_pages or args.allow_multipage:
            break

    print(f"LANG: {lang}")
    print(f"TEMPLATE: {template}")
    print(f"PHOTO: {photo_label}")
    print(f"DENSITY: {used_density}")
    print(f"PAGES: {pages}")
    print(f"PDF: {pdf_path}")
    print(f"PNG: {png_path}")

    if pages > max_pages and not args.allow_multipage:
        print(
            f"ERROR: Resume still overflows {max_pages} page(s) ({pages} pages even at '{used_density}' density). "
            "Trim bullet points or projects and re-render.",
            file=sys.stderr,
        )
        sys.exit(2)


if __name__ == "__main__":
    main()
