#!/usr/bin/env python3
"""
WorkBuddy 橙皮书 Markdown → 精美 HTML 转换器
产出单文件 HTML，橙皮书风格，可直接浏览器打印为 PDF
"""

import re
import sys
import html

def md_to_html(md_path, html_path):
    with open(md_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    body_parts = []
    in_code_block = False
    in_table = False
    table_rows = []
    code_lang = ""
    code_lines = []

    def flush_table():
        nonlocal table_rows, in_table
        if not table_rows:
            return ""
        html = '<div class="table-wrap"><table>\n'
        for i, row in enumerate(table_rows):
            tag = 'th' if i == 0 else 'td'
            # row is a list of cell strings
            cells = ''.join(f'<{tag}>{c}</{tag}>' for c in row)
            html += f'<tr>{cells}</tr>\n'
        html += '</table></div>\n'
        table_rows = []
        in_table = False
        return html

    i = 0
    while i < len(lines):
        line = lines[i].rstrip('\n')

        # Fenced code block
        if line.startswith('```'):
            if not in_code_block:
                in_code_block = True
                code_lang = line[3:].strip()
                code_lines = []
            else:
                in_code_block = False
                lang_class = f' class="language-{code_lang}"' if code_lang else ''
                code_content = html.escape('\n'.join(code_lines))
                body_parts.append(f'<pre><code{lang_class}>{code_content}</code></pre>\n')
                code_lang = ""
                code_lines = []
            i += 1
            continue

        if in_code_block:
            code_lines.append(line)
            i += 1
            continue

        # Table detection
        if '|' in line and line.strip().startswith('|'):
            # Check if it's a separator line
            cleaned = line.strip().strip('|')
            if re.match(r'^[\s\-\|:]+$', cleaned):
                # Skip separator line
                i += 1
                continue
            cells = [c.strip() for c in line.strip().strip('|').split('|')]
            # Convert markdown in cells
            cells = [convert_inline_md(c) for c in cells]
            table_rows.append(cells)
            in_table = True
            i += 1
            continue
        else:
            if in_table:
                body_parts.append(flush_table())

        # HTML div blocks (e.g., contact-page, etc.)
        if line.strip().startswith('<div') and not line.strip().startswith('</div>'):
            # Collect until closing div
            div_content = [line]
            i += 1
            depth = 1
            while i < len(lines) and depth > 0:
                l = lines[i].rstrip('\n')
                if '<div' in l and '</div>' not in l:
                    depth += 1
                elif '</div>' in l and '<div' not in l:
                    depth -= 1
                div_content.append(l)
                i += 1
            body_parts.append(''.join(div_content) + '\n')
            continue

        if line.strip() == '</div>':
            body_parts.append(line + '\n')
            i += 1
            continue

        # Image handling: ![alt](path)
        m = re.match(r'^!\[([^\]]*)\]\(([^)]+)\)\s*$', line)
        if m:
            alt = m.group(1)
            src = m.group(2)
            body_parts.append(f'<figure class="img-figure"><img src="{src}" alt="{alt}"><figcaption>{alt}</figcaption></figure>\n')
            i += 1
            continue

        # Horizontal rule
        if re.match(r'^---+$', line.strip()):
            body_parts.append('<hr>\n')
            i += 1
            continue

        # Headings
        m = re.match(r'^(#{1,6})\s+(.*)', line)
        if m:
            level = len(m.group(1))
            text = convert_inline_md(m.group(2))
            anchor = re.sub(r'[^\w\u4e00-\u9fff-]', '', text)
            body_parts.append(f'<h{level} id="{anchor}">{text}</h{level}>\n')
            i += 1
            continue

        # Blockquote
        if line.startswith('> '):
            content = convert_inline_md(line[2:])
            body_parts.append(f'<blockquote>{content}</blockquote>\n')
            i += 1
            continue

        # Unordered list
        if re.match(r'^\s*[-*+]\s+', line):
            content = convert_inline_md(re.sub(r'^\s*[-*+]\s+', '', line))
            body_parts.append(f'<ul><li>{content}</li></ul>\n')
            i += 1
            continue

        # Empty line - skip
        if not line.strip():
            i += 1
            continue

        # Paragraph (merge consecutive normal lines)
        para_lines = [line]
        i += 1
        while i < len(lines) and is_paragraph_line(lines[i].rstrip('\n')):
            para_lines.append(lines[i].rstrip('\n'))
            i += 1
        content = ' '.join(convert_inline_md(l) for l in para_lines)
        body_parts.append(f'<p>{content}</p>\n')

    if in_table:
        body_parts.append(flush_table())

    body = ''.join(body_parts)

    # Cover page HTML (升级版：入门手册)
    cover = """
    <div class="wb-cover">
      <span class="wb-shape wb-shape-1"></span>
      <span class="wb-shape wb-shape-2"></span>
      <span class="wb-shape wb-shape-3"></span>

      <div class="wb-series">橙皮书 · ORANGE BOOK</div>
      <div class="wb-cover-title">WorkBuddy<br><span class="wb-accent">入门手册</span></div>
      <div class="wb-cover-sub">从安装到自动化 · 全链路系统指南</div>

      <div class="wb-hero">
        <svg viewBox="0 0 560 200" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <linearGradient id="wbG1" x1="0" y1="0" x2="1" y2="1">
              <stop offset="0" stop-color="#E64A19"/><stop offset="1" stop-color="#FF7043"/>
            </linearGradient>
            <linearGradient id="wbG2" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#FFF3E0"/>
            </linearGradient>
          </defs>
          <rect x="56" y="28" width="318" height="152" rx="16" fill="url(#wbG2)" stroke="#FFCCBC" stroke-width="2"/>
          <rect x="56" y="28" width="318" height="34" rx="16" fill="#FFE0B2"/>
          <circle cx="80" cy="45" r="5" fill="#FF8A65"/><circle cx="98" cy="45" r="5" fill="#FFB74D"/><circle cx="116" cy="45" r="5" fill="#FFCCBC"/>
          <rect x="76" y="78" width="58" height="86" rx="10" fill="#FFF3E0"/>
          <rect x="88" y="92" width="34" height="8" rx="4" fill="#FFB74D"/>
          <rect x="88" y="108" width="34" height="8" rx="4" fill="#FFCCBC"/>
          <rect x="88" y="124" width="34" height="8" rx="4" fill="#FFCCBC"/>
          <rect x="88" y="140" width="34" height="8" rx="4" fill="#FFCCBC"/>
          <rect x="152" y="82" width="150" height="26" rx="13" fill="#FFE0B2"/>
          <rect x="172" y="116" width="130" height="22" rx="11" fill="#FFCCBC"/>
          <g transform="translate(396,38)">
            <rect width="120" height="66" rx="12" fill="#FFFFFF" stroke="url(#wbG1)" stroke-width="2"/>
            <circle cx="24" cy="24" r="12" fill="url(#wbG1)"/>
            <path d="M18 24 l4 4 l8 -9" stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
            <rect x="44" y="16" width="62" height="7" rx="3.5" fill="#FFB74D"/>
            <rect x="44" y="30" width="48" height="7" rx="3.5" fill="#FFCCBC"/>
            <rect x="16" y="48" width="88" height="7" rx="3.5" fill="#FFF3E0"/>
          </g>
          <path d="M474 132 l6 14 l14 6 l-14 6 l-6 14 l-6 -14 l-14 -6 l14 -6 z" fill="url(#wbG1)"/>
          <g transform="translate(392,150)">
            <rect width="120" height="40" rx="10" fill="#FFFFFF" stroke="#FFCCBC" stroke-width="2"/>
            <circle cx="20" cy="20" r="10" fill="#FFB74D"/>
            <rect x="38" y="14" width="60" height="6" rx="3" fill="#FFCCBC"/>
            <rect x="38" y="26" width="44" height="6" rx="3" fill="#FFF3E0"/>
          </g>
        </svg>
      </div>

      <div class="wb-chapters">
        <span class="wb-chip">01 认识</span>
        <span class="wb-chip">02 安装配置</span>
        <span class="wb-chip">03 核心功能</span>
        <span class="wb-chip">04 工作流</span>
        <span class="wb-chip">05 实战案例</span>
      </div>

      <div class="wb-cover-foot">
        <span>编著 / 武小森</span><span class="wb-dot">·</span>
        <span>v1.0 · 2026</span><span class="wb-dot">·</span>
        <span>非官方开源指南</span>
      </div>
    </div>
    """

    full_html = HTML_TEMPLATE.replace('{{BODY}}', cover + '\n' + body)
    
    with open(html_path, 'w', encoding='utf-8') as f:
        f.write(full_html)

    print(f"✅ 已生成 HTML 文件：{html_path}")
    print(f"   在浏览器中打开后，按 ⌘+P 打印为 PDF")


def is_paragraph_line(line):
    """Return True if this line is a normal paragraph line (not heading, list, etc.)"""
    if not line.strip():
        return False
    if line.startswith('```'):
        return False
    if line.strip().startswith('|') and '|' in line:
        return False
    if line.strip().startswith('<div') or line.strip() == '</div>':
        return False
    if re.match(r'^#{1,6}\s+', line):
        return False
    if line.startswith('> '):
        return False
    if re.match(r'^\s*[-*+]\s+', line):
        return False
    if re.match(r'^---+$', line.strip()):
        return False
    if re.match(r'^!\[', line.strip()):
        return False
    return True


def convert_inline_md(text):
    """Convert inline markdown: bold, italic, code, links, images"""
    text = html.escape(text)
    # Code
    text = re.sub(r'`([^`]+)`', r'<code>\1</code>', text)
    # Images: ![alt](path) -> <img src="path" alt="alt" class="inline-img">
    text = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', r'<img src="\2" alt="\1" class="inline-img">', text)
    # Bold
    text = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', text)
    # Italic
    text = re.sub(r'\*([^*]+)\*', r'<em>\1</em>', text)
    # Links
    text = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', text)
    return text


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>WorkBuddy 入门手册</title>
<style>
  @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@400;700&display=swap');

  * { margin: 0; padding: 0; box-sizing: border-box; }

  body {
    font-family: 'Noto Sans SC', 'PingFang SC', 'Microsoft YaHei', sans-serif;
    font-size: 15px;
    line-height: 1.8;
    color: #2c2c2c;
    background: #fff;
    max-width: 900px;
    margin: 0 auto;
    padding: 40px 50px;
  }

  /* ===== Cover Page ===== */
  .cover {
    text-align: center;
    padding: 60px 20px 40px;
    background: linear-gradient(135deg, #fff3e0 0%, #ffe0b2 100%);
    border-radius: 12px;
    margin-bottom: 40px;
    page-break-after: always;
  }
  .cover-sub {
    font-size: 13px;
    color: #e65100;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-bottom: 30px;
  }
  .cover-title {
    font-size: 72px;
    font-weight: 900;
    color: #e65100;
    letter-spacing: -2px;
    line-height: 1.1;
    margin-bottom: 16px;
  }
  .cover-sub2 {
    font-size: 18px;
    color: #bf360c;
    margin-bottom: 30px;
  }
  .cover-line {
    width: 80px;
    height: 4px;
    background: #e65100;
    margin: 0 auto 30px;
    border-radius: 2px;
  }
  .cover-book {
    font-size: 42px;
    font-weight: 900;
    color: #e65100;
    letter-spacing: 12px;
    margin-bottom: 10px;
  }
  .cover-desc {
    font-size: 20px;
    color: #333;
    margin-bottom: 6px;
  }
  .cover-desc2 {
    font-size: 15px;
    color: #666;
    margin-bottom: 40px;
  }
  .cover-author {
    font-size: 16px;
    color: #e65100;
    letter-spacing: 4px;
    margin-bottom: 50px;
  }
  .cover-sections {
    display: flex;
    justify-content: center;
    gap: 30px;
    flex-wrap: wrap;
    margin-bottom: 50px;
  }
  .cover-section {
    font-size: 13px;
    color: #555;
    text-align: center;
  }
  .cover-section .cs-num {
    display: block;
    font-size: 22px;
    font-weight: 900;
    color: #e65100;
    margin-bottom: 4px;
  }
  .cover-footer {
    font-size: 14px;
    color: #999;
    letter-spacing: 2px;
  }

  /* ===== Typography ===== */
  h1 {
    font-size: 28px;
    font-weight: 900;
    color: #e65100;
    border-bottom: 3px solid #ff9800;
    padding-bottom: 10px;
    margin: 48px 0 20px;
    page-break-after: avoid;
  }
  h2 {
    font-size: 22px;
    font-weight: 700;
    color: #f57c00;
    border-left: 5px solid #ff9800;
    padding-left: 14px;
    margin: 36px 0 14px;
    page-break-after: avoid;
  }
  h3 {
    font-size: 18px;
    font-weight: 700;
    color: #ef6c00;
    margin: 28px 0 10px;
    page-break-after: avoid;
  }
  h4 {
    font-size: 16px;
    font-weight: 700;
    color: #e65100;
    margin: 20px 0 8px;
  }

  p { margin: 10px 0; }

  strong { color: #e65100; font-weight: 700; }

  blockquote {
    border-left: 4px solid #ff9800;
    background: #fff8e1;
    margin: 16px 0;
    padding: 12px 18px;
    border-radius: 0 8px 8px 0;
    color: #5d4037;
    font-style: italic;
  }

  code {
    background: #f5f5f5;
    border: 1px solid #e0e0e0;
    border-radius: 4px;
    padding: 1px 6px;
    font-size: 13px;
    font-family: 'Fira Code', 'Consolas', monospace;
    color: #d84315;
  }

  pre {
    background: #263238;
    color: #eceff1;
    border-radius: 8px;
    padding: 16px 20px;
    margin: 16px 0;
    overflow-x: auto;
    font-size: 13px;
    line-height: 1.6;
    page-break-inside: avoid;
  }
  pre code {
    background: none;
    border: none;
    padding: 0;
    color: inherit;
    font-size: inherit;
  }

  /* ===== Tables ===== */
  .table-wrap {
    overflow-x: auto;
    margin: 16px 0;
    page-break-inside: avoid;
  }
  table {
    width: 100%;
    border-collapse: collapse;
    font-size: 14px;
  }
  th {
    background: linear-gradient(135deg, #ff9800, #f57c00);
    color: white;
    padding: 10px 14px;
    text-align: left;
    font-weight: 700;
  }
  td {
    padding: 9px 14px;
    border-bottom: 1px solid #eee;
  }
  tr:nth-child(even) td {
    background: #fff8e1;
  }

  /* ===== Lists ===== */
  ul, ol {
    margin: 10px 0 10px 24px;
  }
  li { margin: 5px 0; }

  /* ===== Horizontal Rule ===== */
  hr {
    border: none;
    height: 2px;
    background: linear-gradient(90deg, #ff9800, transparent);
    margin: 36px 0;
  }

  /* ===== Page Break ===== */
  .page-break {
    page-break-after: always;
  }

  /* ===== Inline Images (in tables, blockquotes, etc.) ===== */
  img.inline-img {
    max-width: 100%;
    max-height: 180px;
    border-radius: 6px;
    vertical-align: middle;
  }

  /* ===== Print Styles ===== */
  @media print {
    @page { size: A4; margin: 12mm; }
    body { padding: 0; }
    .cover { page-break-after: always; padding: 40px 20px; }
    .contact-page { page-break-after: always; padding: 30px 20px; }
    pre, table, blockquote { page-break-inside: avoid; }
    h1, h2, h3 { page-break-after: avoid; }
    figure.img-figure img { max-width: 100%; }
  }

  /* ===== TOC (if present) ===== */
  .toc { margin: 20px 0 40px; }
  .toc h2 { border-left: none; padding-left: 0; }

  /* ===== Contact Page ===== */
  .contact-page {
    text-align: center;
    padding: 50px 30px 40px;
    background: linear-gradient(135deg, #fff8e1 0%, #fff3e0 100%);
    border-radius: 12px;
    margin: 20px 0 40px;
    page-break-after: always;
  }
  .contact-page h2 {
    font-size: 26px;
    border-left: none;
    padding-left: 0;
    color: #e65100;
    margin-bottom: 16px;
    text-align: center;
  }
  .contact-page h3 {
    font-size: 18px;
    color: #f57c00;
    margin-top: 28px;
    margin-bottom: 10px;
    text-align: left;
  }
  .contact-page p,
  .contact-page blockquote {
    text-align: left;
  }
  .contact-page blockquote {
    margin: 12px auto;
    max-width: 500px;
  }
  .contact-page table {
    width: 100%;
    max-width: 680px;
    margin: 16px auto;
  }
  .contact-page td {
    text-align: center;
    vertical-align: top;
    padding: 8px;
    border-bottom: none !important;
    background: transparent !important;
  }
  .contact-page img {
    max-width: 160px;
    max-height: 160px;
    border-radius: 8px;
    box-shadow: 0 4px 16px rgba(230,81,0,0.12);
  }
  .contact-page figcaption {
    display: none;
  }

  /* ===== Image Figures ===== */
  figure.img-figure {
    margin: 20px 0;
    text-align: center;
    page-break-inside: avoid;
  }
  figure.img-figure img {
    max-width: 100%;
    max-height: 500px;
    border-radius: 8px;
    box-shadow: 0 4px 20px rgba(0,0,0,0.08);
    border: 1px solid #eee;
  }
  figure.img-figure figcaption {
    font-size: 13px;
    color: #888;
    margin-top: 8px;
    font-style: italic;
  }

  /* ===== 升级版视觉：入门手册 ===== */
  .wb-accent { color: #E64A19; }

  /* 封面 */
  .wb-cover {
    position: relative;
    text-align: center;
    padding: 60px 44px 54px;
    background:
      radial-gradient(120% 80% at 85% 0%, #FFCCBC 0%, rgba(255,204,188,0) 60%),
      radial-gradient(100% 70% at 8% 100%, #FFE0B2 0%, rgba(255,224,178,0) 55%),
      linear-gradient(160deg, #FFF6EC 0%, #FFE8D6 100%);
    border: 1px solid #FFD7B0;
    border-radius: 18px;
    margin-bottom: 40px;
    overflow: hidden;
    page-break-after: always;
  }
  .wb-cover .wb-shape { position: absolute; border-radius: 50%; }
  .wb-shape-1 { width: 190px; height: 190px; top: -64px; right: -46px; background: radial-gradient(circle, #FF8A65 0%, rgba(255,138,101,0) 70%); opacity: .55; }
  .wb-shape-2 { width: 150px; height: 150px; bottom: -54px; left: -34px; background: radial-gradient(circle, #FFB74D 0%, rgba(255,183,77,0) 70%); opacity: .5; }
  .wb-shape-3 { width: 96px; height: 96px; top: 44%; left: 7%; background: radial-gradient(circle, #FF7043 0%, rgba(255,112,67,0) 70%); opacity: .3; }
  .wb-series {
    position: relative; z-index: 2;
    display: inline-block; font-size: 13px; letter-spacing: 4px; font-weight: 700;
    color: #fff; background: linear-gradient(135deg,#E64A19,#FF7043);
    padding: 7px 20px; border-radius: 999px; margin-bottom: 26px;
  }
  .wb-cover-title {
    position: relative; z-index: 2;
    font-size: 64px; font-weight: 900; line-height: 1.06; color: #2C2C2C;
    letter-spacing: -1px; margin-bottom: 14px;
  }
  .wb-cover-sub {
    position: relative; z-index: 2;
    font-size: 18px; color: #BF360C; font-weight: 700; letter-spacing: 1px; margin-bottom: 28px;
  }
  .wb-hero { position: relative; z-index: 2; margin: 0 auto 28px; max-width: 560px; }
  .wb-hero svg { width: 100%; height: auto; display: block; }
  .wb-chapters { position: relative; z-index: 2; display: flex; flex-wrap: wrap; justify-content: center; gap: 10px; margin-bottom: 32px; }
  .wb-chip {
    font-size: 13px; font-weight: 700; color: #C2410C;
    background: rgba(255,255,255,.78); border: 1px solid #FFD7B0;
    padding: 7px 15px; border-radius: 999px;
  }
  .wb-cover-foot { position: relative; z-index: 2; font-size: 13px; color: #8D6E63; letter-spacing: 1px; }
  .wb-cover-foot .wb-dot { margin: 0 10px; color: #FFB74D; }

  /* 扉页 */
  .titlepage { text-align: center; padding: 26px 10px 12px; page-break-after: always; }
  .tp-kicker { font-size: 13px; letter-spacing: 3px; color: #E64A19; font-weight: 700; margin-bottom: 18px; }
  .tp-title { font-size: 42px; font-weight: 900; color: #2C2C2C; letter-spacing: -1px; margin: 0 0 12px; border: none; padding: 0; }
  .tp-sub { font-size: 16px; color: #5D4037; margin-bottom: 22px; }
  .tp-rule { width: 64px; height: 4px; background: linear-gradient(90deg,#E64A19,#FF7043); border-radius: 2px; margin: 0 auto 22px; }
  .tp-intro { max-width: 560px; margin: 0 auto 28px; font-size: 15px; color: #555; line-height: 1.9; }
  .tp-meta { display: inline-flex; gap: 30px; justify-content: center; }
  .tp-meta > div { text-align: center; }
  .tp-meta-k { display: block; font-size: 12px; color: #FF7043; letter-spacing: 2px; margin-bottom: 4px; }
  .tp-meta-v { display: block; font-size: 16px; font-weight: 700; color: #2C2C2C; }

  /* 联系方式（卡片化重做） */
  .contact-page { text-align: center; padding: 44px 30px 40px; background: linear-gradient(160deg,#FFF8F0 0%, #FFF1E2 100%); border: 1px solid #FFE0B2; border-radius: 16px; margin: 20px 0 40px; page-break-after: always; }
  .cp-head { font-size: 26px; font-weight: 900; color: #E64A19; margin-bottom: 12px; border-left: none; padding-left: 0; }
  .cp-intro { max-width: 620px; margin: 0 auto 24px; font-size: 14px; color: #5D4037; text-align: center; line-height: 1.8; }
  .wb-em { color: #E64A19; font-weight: 700; }
  .cp-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; max-width: 760px; margin: 0 auto 26px; }
  .cp-card { background: #fff; border: 1px solid #FFE0B2; border-radius: 14px; padding: 18px 14px; }
  .cp-card.cp-feature { grid-column: 1 / -1; display: flex; align-items: center; gap: 22px; text-align: left; padding: 20px 24px; }
  .cp-card.cp-feature .cp-qr-lg { width: 110px; height: 110px; flex: 0 0 110px; border-radius: 10px; box-shadow: 0 4px 16px rgba(230,81,0,.14); }
  .cp-card.cp-feature .cp-feature-body { flex: 1; }
  .cp-card-title { font-size: 16px; font-weight: 800; color: #2C2C2C; margin-bottom: 10px; }
  .cp-qr { width: 96px; height: 96px; border-radius: 8px; box-shadow: 0 4px 16px rgba(230,81,0,.12); margin-bottom: 8px; }
  .cp-card-desc { font-size: 12.5px; color: #8D6E63; line-height: 1.6; }
  .cp-note { display: inline-block; margin-top: 8px; font-size: 11.5px; color: #BF360C; background: #FFF3E0; border: 1px dashed #FFB74D; border-radius: 8px; padding: 4px 10px; }
  .cp-github { max-width: 680px; margin: 4px auto 0; }
  .cp-github-text { font-size: 13px; color: #8D6E63; margin-bottom: 10px; }
  .cp-btn { display: inline-block; padding: 11px 28px; background: linear-gradient(135deg,#E64A19,#FF7043); color: #fff; text-decoration: none; border-radius: 999px; font-weight: 700; font-size: 15px; }

  /* 目录卡片网格 */
  .toc-wrap { page-break-before: always; }
  .toc-cap { font-size: 13px; letter-spacing: 3px; color: #E64A19; font-weight: 700; text-align: center; margin-bottom: 6px; }
  .toc-cap-sub { text-align: center; font-size: 15px; color: #5D4037; margin-bottom: 22px; }
  .toc-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin-bottom: 18px; }
  .toc-card { display: flex; gap: 13px; align-items: flex-start; background: linear-gradient(135deg,#FFF8F0,#FFF3E0); border: 1px solid #FFE0B2; border-radius: 12px; padding: 15px 17px; page-break-inside: avoid; }
  .toc-num { flex: 0 0 40px; height: 40px; border-radius: 10px; background: linear-gradient(135deg,#E64A19,#FF7043); color: #fff; font-weight: 900; font-size: 18px; display: flex; align-items: center; justify-content: center; }
  .toc-body { flex: 1; }
  .toc-title { font-size: 16px; font-weight: 800; color: #2C2C2C; margin-bottom: 3px; }
  .toc-items { font-size: 12.5px; color: #8D6E63; line-height: 1.65; }
  .toc-card.toc-appendix { grid-column: 1 / -1; background: linear-gradient(135deg,#FFF0E0,#FFE4CC); }

  /* 阅读路线视觉条 */
  .route-block { background: linear-gradient(135deg,#FFF8F0,#FFF3E0); border: 1px solid #FFE0B2; border-radius: 12px; padding: 16px 18px; margin: 14px 0; page-break-inside: avoid; }
  .route-block .rb-title { font-size: 14px; font-weight: 800; color: #E64A19; margin-bottom: 10px; }
  .route-strip { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
  .route-step { font-size: 12.5px; font-weight: 700; color: #C2410C; background: #fff; border: 1px solid #FFD7B0; padding: 6px 12px; border-radius: 8px; }
  .route-arrow { color: #FF7043; font-weight: 700; }
</style>
</head>
<body>
{{BODY}}
</body>
</html>
"""

if __name__ == '__main__':
    if len(sys.argv) >= 3:
        md_to_html(sys.argv[1], sys.argv[2])
    else:
        md_to_html(
            "/Users/wangxiaoxian/wuyan/WorkBuddy橙皮书.md",
            "/Users/wangxiaoxian/wuyan/WorkBuddy橙皮书.html"
        )
