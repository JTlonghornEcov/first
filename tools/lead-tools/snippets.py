"""Cut each lead tool out of a built page as one self-contained Custom HTML block for the live site.

Usage: python3 -I snippets.py <built pages dir (from build.py --link-style site)> <out dir>
Each <out>/<page>.html is <style> + markup, scoped to .lt-embed, no JavaScript. Paste it into a
Custom HTML (htmlBlock) field. It brings its own colours and layout and takes fonts from the site.
"""
import re, sys, os
SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
VARS = ('--r:8px;--ink:#29454F;--body:#3A4A52;--muted:#5E6F77;--slate:#29454F;--slate-2:#355865;--slate-3:#4A6B78;'
        '--teal:#006377;--teal-2:#E2EFF2;--yellow:#FFCE00;--yellow-2:#FFF8DB;--grey:#F3F6F7;--line:#E3E9EC;--mist:#86A9B9;'
        '--ok:#64BDA1;--ok-ink:#1D6B53;--ok-bg:#E6F5EF;--caution:#F4B685;--caution-ink:#8A4614;--caution-bg:#FDF0E5;--rv-yellow:#FFCE00;'
        '--shadow:0 1px 2px rgba(41,69,79,.06),0 2px 8px rgba(41,69,79,.05);--shadow-h:0 12px 28px rgba(41,69,79,.14);')
RESET = ('.lt-embed{all:initial;display:block}.lt-embed .evc{' + VARS + 'display:block;color:var(--ink);font-family:inherit;font-size:16px;line-height:1.6;'
         'max-width:1200px;margin:0 auto;padding:clamp(32px,5vw,64px) clamp(16px,4vw,40px);box-sizing:border-box}'
         '.lt-embed *,.lt-embed *::before,.lt-embed *::after{box-sizing:border-box}.lt-embed h3,.lt-embed p{margin:0}'
         '.lt-embed .evc{font-family:"Montserrat",system-ui,sans-serif}.lt-embed a{color:inherit}')

def element(h, start):
    depth = 0
    for m in re.finditer(r'<div\b|</div>', h[start:]):
        depth += 1 if m.group(0) == '<div' else -1
        if depth == 0: return h[start:start + m.end()]

def rules(css):
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    out, i = [], 0
    while i < len(css):  # top-level rules and @media blocks
        j = css.find('{', i)
        if j < 0: break
        sel = css[i:j].strip()
        if sel.startswith('@'):
            depth, k = 1, j + 1
            while depth: depth += {'{': 1, '}': -1}.get(css[k], 0); k += 1
            out.append((sel, css[j + 1:k - 1])); i = k
        else:
            k = css.find('}', j); out.append((sel, css[j + 1:k])); i = k + 1
    return out

def want(sel, classes, ids):
    if '.evc' not in sel: return False
    toks = set(re.findall(r'\.([A-Za-z0-9_-]+)', sel)) - {'evc'}
    hid = set(re.findall(r'#([A-Za-z0-9_-]+)', sel))
    return bool(hid & ids) or (not hid and toks and toks <= classes)

def split_top(sel):
    parts, depth, cur = [], 0, ''
    for ch in sel:
        depth += (ch == '(') - (ch == ')')
        if ch == ',' and depth == 0: parts.append(cur); cur = ''
        else: cur += ch
    return parts + [cur]

def scope(sel): return ','.join('.lt-embed ' + s.strip() for s in split_top(sel))

for page in ['uk-epr', 'eu-ppwr', 'americas', 'global-epr', 'ram', 'veolia']:
    h = open(f'{SRC}/{page}.html').read()
    i = h.find('<div class="lt-tool"')
    s = h.rfind('<style>', 0, i); own = h[s:i]  # the tool's own <style>, placed just before it
    markup = element(h, i)
    classes = set(c for cl in re.findall(r'class="([^"]+)"', markup) for c in cl.split()) | {'chk', 'res', 'btn'}
    ids = set(re.findall(r'id="([^"]+)"', markup)) | {re.sub(r'-q\d.*', '', x) for x in re.findall(r'id="([^"]+)"', markup)}
    css = []
    head = ' '.join(re.findall(r'<style[^>]*>(.*?)</style>', h[:h.find('</head>') + 7] + own, re.S))
    for sel, body in rules(head):
        if sel.startswith('@media'):
            inner = [f'{scope(a)}{{{b}}}' for a, b in rules(body) if want(a, classes, ids)]
            if inner: css.append(f'{sel}{{{"".join(inner)}}}')
        elif sel.startswith('@container'):
            inner = [f'{scope(a)}{{{b}}}' for a, b in rules(body) if want(a, classes, ids)]
            if inner: css.append(f'{sel}{{{"".join(inner)}}}')
        elif not sel.startswith('@') and want(sel, classes, ids) and sel.strip() != '.evc':
            css.append(f'{scope(sel)}{{{body}}}')
    snippet = f'<style>{RESET}{"".join(css)}</style>\n<div class="lt-embed"><div class="evc">{markup}</div></div>\n'
    if re.search(r'<script|\son[a-z]+\s*=|javascript:', snippet, re.I): sys.exit(f'{page}: JavaScript found')
    if 'href="' in snippet and re.search(r'href="(?!https://|#)', snippet): sys.exit(f'{page}: relative link found')
    open(f'{OUT}/{page}.html', 'w').write(snippet)
    print(page, len(snippet))
