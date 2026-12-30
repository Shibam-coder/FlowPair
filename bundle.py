"""Produce a single-file offline demo from the checked-in browser sources.

Inlines the stylesheet (with fonts converted to data URLs so the demo needs
no external files), the JavaScript modules, and writes FlowPair-Demo.html.
"""
import base64, re
from pathlib import Path

r = Path(__file__).resolve().parent
css = (r / 'style.css').read_text(encoding='utf-8')

# turn relative font urls into inline data urls so the demo is one file
def _font(m):
    p = r / 'fonts' / m.group(1)
    if not p.exists():
        return m.group(0)
    b = base64.b64encode(p.read_bytes()).decode('ascii')
    return f'url(data:font/woff2;base64,{b})'
css = re.sub(r'url\(fonts/([^)]+)\)', _font, css)

s = (r / 'index.html').read_text(encoding='utf-8').replace('<link rel="stylesheet" href="style.css">', '<style>' + css + '</style>')
for name in ('core.js', 'triage.js', 'samples.js', 'viz.js', 'ui.js'):
    s = s.replace(f'<script src="{name}"></script>', '<script>' + (r / name).read_text(encoding='utf-8') + '</script>')
(r / 'FlowPair-Demo.html').write_text(s, encoding='utf-8')
print('wrote FlowPair-Demo.html (%.1f KB)' % (len(s) / 1024))
