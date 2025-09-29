#!/usr/bin/env python3

from __future__ import annotations
import argparse
import base64
import html
import mimetypes
import sys
from pathlib import Path
from typing import Iterable
from bs4 import BeautifulSoup  # type: ignore
import markdown  # type: ignore
import re

DEFAULT_CSS = """
body { font-family: "Segoe UI", Arial, sans-serif; margin: 60px auto; max-width:1200px; line-height: 1.6; color: #222; }
h1, h2, h3, h4 { color: #0B3D91; }
code, pre { font-family: "Fira Code", "Courier New", monospace; background: #f5f5f5; }
pre { padding: 1em; border-radius: 4px; overflow: auto; }
img, video, audio { max-width: 100%; display: block; margin: 12px auto; }
a { color: #0B3D91; }
hr { border: none; border-top: 1px solid #ddd; margin: 2rem 0; }
#sidebar {
  position: fixed;
  right: 16px;
  top: 80px;
  width: 260px;
  max-height: calc(100vh - 120px);
  overflow: auto;
  padding: 12px;
  background: rgba(255,255,255,0.95);
  border: 1px solid #eee;
  border-radius: 6px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.06);
  font-size: 14px;
  z-index: 999;
}
#sidebar h2 { margin: 0 0 8px 0; font-size: 15px; color: #0B3D91; } 
#sidebar ul { list-style: none; padding: 0; margin: 0; }
#sidebar li { margin: 6px 0; }
#sidebar a { text-decoration: none; color: #0B3D91; }
#sidebar a.active { font-weight: 700; color: #072b6c; }
.toc-level-1 { margin-left: 0; }
.toc-level-2 { margin-left: 8px; }
.toc-level-3 { margin-left: 16px; }
.toc-level-4 { margin-left: 24px; }
.toc-level-5 { margin-left: 32px; }
.toc-level-6 { margin-left: 40px; }
.back-to-top {
  display: inline-block;
  margin-left: 8px;
  font-size: 0.9em;
  color: #666;
  text-decoration: none;
  padding: 2px 6px;
  border-radius: 4px;
  border: 1px solid transparent;
}
.back-to-top:hover {
  border-color: #ddd;
  background: #fafafa;
}
html { scroll-behavior: smooth; }
#current-title {
  position: fixed;
  left: 16px;
  top: 16px;
  background: rgba(255,255,255,0.95);
  padding: 8px 12px;
  border-radius: 6px;
  border: 1px solid #eee;
  box-shadow: 0 4px 12px rgba(0,0,0,0.06);
  font-weight: 700;
  z-index: 1000;
  max-width: calc(100% - 340px);
  max-height: 56px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
#sidebar-toggle {
  position: fixed;
  right: 16px;
  top: 16px;
  background: #0B3D91;
  color: white;
  border: none;
  padding: 8px 12px;
  border-radius: 4px;
  cursor: pointer;
  z-index: 1000;
  font-size: 14px;
}
#sidebar-toggle:hover {
  background: #072b6c;
}
#sidebar.collapsed {
  width: 40px;
  overflow: hidden;
}
#sidebar.collapsed h2,
#sidebar.collapsed ul {
  display: none;
}
@media (max-width: 900px) {
  #sidebar { display: none; }
  #current-title { display: none; right: 16px; }
}
#test-summary {
  background: #f5f7fa;
  border: 1px solid #e0e3e8;
  border-radius: 8px;
  padding: 12px 16px;
  margin-bottom: 24px;
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  align-items: center;
}
#test-summary strong {
  font-size: 16px;
  margin-right: 8px;
}
.filter-btn {
  background: #e0e3e8;
  border: none;
  border-radius: 4px;
  padding: 6px 10px;
  cursor: pointer;
  font-size: 14px;
}
.filter-btn.active {
  background: #0B3D91;
  color: white;
}
"""

DEFAULT_JS = """
document.getElementById('sidebar-toggle').addEventListener('click', function() {
  const sidebar = document.getElementById('sidebar');
  sidebar.classList.toggle('collapsed');
  this.textContent = sidebar.classList.contains('collapsed') ? '≡' : '×';
});
(function () {
  try {
    let current = document.createElement('div');
    current.id = 'current-title';
    current.textContent = document.title || '';
    document.body.appendChild(current);
    const tocLinks = Array.from(document.querySelectorAll('#sidebar a'));
    const idToLink = {};
    tocLinks.forEach(a => {
      const href = a.getAttribute('href');
      if (href && href.startsWith('#')) idToLink[href.slice(1)] = a;
    });
    const headings = Array.from(document.querySelectorAll('h1[id], h2[id], h3[id], h4[id], h5[id], h6[id]'));
    if (!headings.length) return;
    const OFFSET = 100;
    let ticking = false;
    function updateCurrentFromPositions() {
      let currentHeading = null;
      for (const h of headings) {
        const top = h.getBoundingClientRect().top;
        if (top <= OFFSET) {
          if (!currentHeading || top > currentHeading.getBoundingClientRect().top) {
            currentHeading = h;
          }
        }
      }
      if (!currentHeading) {
        current.textContent = document.title || '';
        tocLinks.forEach(l => l.classList.remove('active'));
        return;
      }
      const id = currentHeading.id;
      tocLinks.forEach(l => l.classList.remove('active'));
      const link = idToLink[id];
      if (link) link.classList.add('active');
      current.textContent = currentHeading.textContent.trim();
    }
    function onScrollOrResize() {
      if (!ticking) {
        ticking = true;
        requestAnimationFrame(() => {
          try { updateCurrentFromPositions(); } finally { ticking = false; }
        });
      }
    }
    updateCurrentFromPositions();
    window.addEventListener('scroll', onScrollOrResize, { passive: true });
    window.addEventListener('resize', onScrollOrResize);
  } catch (err) {
    console.error(err);
  }
})();
"""

def slugify(text: str) -> str:
    text = text.strip().lower()
    text = re.sub(r'\s+', '-', text)
    text = re.sub(r'[^a-z0-9\-_]', '', text)
    text = re.sub(r'-+', '-', text)
    return text.strip('-')

def enhance_with_toc(body_html: str, verbose: bool = True) -> str:
    wrapper = BeautifulSoup(f'<div id="md-content">{body_html}</div>', "html.parser")
    top_div = wrapper.new_tag("div", id="top")
    wrapper.insert(0, top_div)
    headings = wrapper.find_all(re.compile(r'^h[1-6]$'))
    if not headings:
        return str(wrapper)
    toc_ul = wrapper.new_tag("ul", id="toc-list")
    used_ids = set()
    for h in headings:
        level = int(h.name[1])
        text = h.get_text().strip()
        existing_id = h.get("id")
        if existing_id:
            nid = existing_id
        else:
            base = slugify(text) or f"heading-{len(used_ids)+1}"
            nid = base
            i = 1
            while nid in used_ids or wrapper.find(id=nid):
                nid = f"{base}-{i}"
                i += 1
            h["id"] = nid
        used_ids.add(nid)
        li = wrapper.new_tag("li")
        li["class"] = f"toc-level-{level}"
        a = wrapper.new_tag("a", href=f"#{nid}")
        a.string = text
        li.append(a)
        toc_ul.append(li)
    aside = wrapper.new_tag("aside", id="sidebar")
    toggle_btn = wrapper.new_tag("button", id="sidebar-toggle")
    toggle_btn.string = "×"
    wrapper.append(toggle_btn)
    h2 = wrapper.new_tag("h2")
    h2.string = "Índice"
    aside.append(h2)
    aside.append(toc_ul)
    final_html = str(aside) + str(wrapper)
    if verbose:
        print(f"[ok] Índice gerado com {len(headings)} títulos")
    return final_html

def inline_media(html_text: str, base_dir: Path, verbose: bool = True) -> str:
    soup = BeautifulSoup(html_text, "html.parser")
    def should_skip(url: str) -> bool:
        if not url:
            return True
        url = url.strip()
        return url.startswith("data:") or url.startswith("http://") or url.startswith("https://") or url.startswith("//")
    def inline_file_attr(tag, attr="src"):
        src = tag.get(attr)
        if not src or should_skip(src):
            return
        clean_src = src.split("#", 1)[0].split("?", 1)[0]
        path = (base_dir / clean_src).resolve()
        if not path.exists():
            if verbose:
                print(f"[warn] Arquivo não encontrado para inlining: {src} -> {path}")
            return
        try:
            data = path.read_bytes()
            mime, _ = mimetypes.guess_type(str(path))
            mime = mime or "application/octet-stream"
            b64 = base64.b64encode(data).decode("ascii")
            tag[attr] = f"data:{mime};base64,{b64}"
            if verbose:
                print(f"[ok] Inlined {src} as data:{mime} ({path.name})")
        except Exception as e:
            if verbose:
                print(f"[erro] Falha ao inliner {path}: {e}")
    for tag_name in ("img", "audio", "video", "iframe", "embed", "object"):
        for tag in soup.find_all(tag_name):
            if tag_name == "object":
                inline_file_attr(tag, attr="data")
            else:
                inline_file_attr(tag, attr="src")
    for tag in soup.find_all("source"):
        inline_file_attr(tag, attr="src")
    for img in soup.find_all("img"):
        srcset = img.get("srcset")
        if srcset and not should_skip(srcset):
            first = srcset.split(",")[0].strip().split(" ")[0]
            if first:
                clean_first = first.split("#", 1)[0].split("?", 1)[0]
                path = (base_dir / clean_first).resolve()
                if path.exists():
                    try:
                        data = path.read_bytes()
                        mime, _ = mimetypes.guess_type(str(path))
                        mime = mime or "application/octet-stream"
                        b64 = base64.b64encode(data).decode("ascii")
                        img["srcset"] = img["srcset"].replace(first, f"data:{mime};base64,{b64}")
                        if verbose:
                            print(f"[ok] Inlined srcset {first} -> data:{mime}")
                    except Exception as e:
                        if verbose:
                            print(f"[erro] Falha ao inliner srcset {path}: {e}")
    return str(soup)

def build_html_document(body: str, title: str | None) -> str:
    safe_title = html.escape(title or "Documento Inline")
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <title>{safe_title}</title>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <style>{DEFAULT_CSS}</style>
</head>
<body>
{body}
<script>{DEFAULT_JS}</script>
</body>
</html>
"""

def convert_markdown(md_path: Path, output_path: Path, title: str | None, verbose: bool) -> None:
    md_text = md_path.read_text(encoding="utf-8-sig")
    html_body = markdown.markdown(
        md_text,
        extensions=[
            "extra",
            "toc",
            "sane_lists",
            "tables",
            "fenced_code",
        ],
        output_format="html5",
    )
    md_dir = md_path.parent
    inlined_body = inline_media(html_body, md_dir, verbose=verbose)
    enhanced_body = enhance_with_toc(inlined_body, verbose=verbose)
    final_html = build_html_document(enhanced_body, title or md_path.stem)
    output_path.write_text(final_html, encoding="utf-8")
    if verbose:
        print(f"[ok] HTML inline gerado em: {output_path}")

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Converte Markdown em HTML inline (Base64).")
    parser.add_argument("markdown", type=Path, help="Caminho do arquivo .md de origem")
    parser.add_argument("-o", "--output", type=Path, help="Arquivo HTML de saída (default: mesmo nome)")
    parser.add_argument("--title", help="Título do documento HTML")
    parser.add_argument("--quiet", action="store_true", help="Suprime mensagens de status")
    return parser.parse_args()

def main() -> int:
    args = parse_args()
    md_path: Path = args.markdown
    if not md_path.exists():
        print(f"[erro] Markdown não encontrado: {md_path}", file=sys.stderr)
        return 1
    output_path = args.output or md_path.with_suffix(".inline.html")
    convert_markdown(
        md_path=md_path,
        output_path=output_path,
        title=args.title,
        verbose=not args.quiet,
    )
    return 0

if __name__ == "__main__":
    sys.exit(main())
