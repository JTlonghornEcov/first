# Assemble one self-contained HTML block for Craig's site: scoped CSS + icon sprite + rendered sections.
# python3 -I assemble.py <repo> <slug> <body.html> <out.html>
import re, sys
repo, slug, body, out = sys.argv[1:5]
site = open(f'{repo}/web/css/site.css').read()
site = site[site.index('/* ===================================================================== 2. Design system'):]
page = open(f'{repo}/web/css/pages/{slug}.css').read()
scope = '.evx-' + slug
page = page.replace(f'body.pg-{slug}', scope)
# The old-site negative margins pulled the concept under the old header; Craig's template has its own spacing.
page = re.sub(r'margin:-44px 0 -72px;', '', page)
page = re.sub(r'\{\s*' + re.escape(scope) + r' \.rid-home2 \{ margin:-112px 0; \}\s*\}', '{}', page)
page = page.replace(f'{scope} main > section.hero {{ display:none; }}', '')
css = site.replace('html, body { overflow-x:clip; }', '') + '\n' + (open(sys.argv[5]).read() if len(sys.argv) > 5 else '') + '\n' + page
css += "\n.evx-" + slug + " .hx-pause { display:none; }\n.evx-" + slug + " .duo > * { min-width:0; }\n.evx-" + slug + " .duo :is(img,svg) { max-width:100%; }\n.evx-" + slug + " > .evx-in { max-width:1280px; margin:0 auto; padding-left:max(16px,env(safe-area-inset-left,0px)); padding-right:max(16px,env(safe-area-inset-right,0px)); box-sizing:border-box; }\n"
css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
css = re.sub(r'\n\s*\n+', '\n', css)
sprite = ('<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false">'
  '<symbol id="h2-arrow" viewBox="0 0 24 24"><path d="M5 12h14M13 6l6 6-6 6"/></symbol>'
  '<symbol id="icon-arrow" viewBox="0 0 24 24"><path d="M5 12h14M13 6l6 6-6 6"/></symbol>'
  '<symbol id="h2-bulb" viewBox="0 0 24 24"><path d="M9 18h6M10 21h4"/><path d="M12 3a6 6 0 0 0-4 10.5c.7.7 1 1.5 1 2.5h6c0-1 .3-1.8 1-2.5A6 6 0 0 0 12 3z"/></symbol>'
  '<symbol id="h2-leaf" viewBox="0 0 24 24"><path d="M5 19c0-8 5-13 14-14 0 9-5 14-13 14z"/><path d="M5 19 13 11"/></symbol>'
  '<symbol id="h2-pound" viewBox="0 0 24 24"><path d="M17 20H7c2-2 2.5-4 2-7M6 13h8M16 7.5A4 4 0 0 0 9 9.5c0 1.5.5 2.5 1 3.5"/></symbol></svg>')
html = open(body).read()
snippet = f'<style>\n{css}</style>\n<div class="evx-{slug}">{sprite}<div class="evx-in"><div class="evc">\n{html}</div></div></div>\n'
if re.search(r'<script|\son[a-z]+\s*=|javascript:', snippet, re.I): sys.exit('JavaScript found')
open(out, 'w').write(snippet)
print(len(snippet), 'bytes; css', len(css))
