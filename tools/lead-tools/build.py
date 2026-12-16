# Builds the six "Lead tool · to be built" placeholders on the concept pages as working tools.
# No JavaScript: radio buttons / checkboxes, with results switched by :has() rules generated here (the site's .chk pattern).
# Usage: python3 -I build.py <src dir of review copies> <out dir> [--link-style demo|site]
import re, sys, html, itertools
SRC, OUT = sys.argv[1], sys.argv[2]
DEMO = '--link-style' not in sys.argv or sys.argv[sys.argv.index('--link-style') + 1] == 'demo'
e = html.escape
L = (lambda demo, site: demo) if DEMO else (lambda demo, site: site)
SITE = 'https://www.ecoveritas.com'

def radios(tid, qn, opts, cls=''):
    return '<div class="opts">' + ''.join(f'<label><input type="radio" name="{tid}-q{qn}" id="{tid}-q{qn}-{k}">{e(v)}</label>' for k, v in opts) + '</div>'
def fieldset(tid, qn, legend, opts, sub='', cls=''):
    return f'<fieldset class="q{qn} {cls}"><legend>{e(legend)}' + (f'<span>{e(sub)}</span>' if sub else '') + f'</legend>{radios(tid, qn, opts)}</fieldset>'
def btn(href, label): return f'<a class="btn" href="{href}">{e(label)} <span aria-hidden="true">→</span></a>'
def res(cls, k, big, p='', b=''):
    return f'<div class="{cls}"><span class="k">{e(k)}</span><b class="big">{e(big)}</b>' + (f'<p>{p}</p>' if p else '') + b + '</div>'
def wrap(tid, title, lead, left, right, css):
    return (f'<style>{css}</style><div class="lt-tool" id="{tid}"><div class="lt-head"><span class="lt-badge">Quick check</span><h3>{e(title)}</h3>'
            + (f'<p>{e(lead)}</p>' if lead else '') + f'</div><div class="chk" id="{tid}-chk"><div>{left}</div><div class="res" aria-live="polite">{right}</div></div></div>')
def S(tid, *pairs):  # selector for a combination: pairs of (q, [keys])
    sel = f'.evc #{tid}-chk'
    for q, ks in pairs:
        sel += ':has(' + ', '.join(f'#{tid}-q{q}-{k}:checked' for k in ks) + ')' if ks != '*' else f':has([name="{tid}-q{q}"]:checked)'
    return sel
def show(sel, cls): return f'{sel} .res .{cls}{{display:grid}}{sel} .res .r0{{display:none}}'

TOOLS = {}

# 1 · UK EPR obligation checker (earlier UK EPR page)
t = 'u60'
left = (fieldset(t, 1, 'What is your annual turnover?', [('a', 'Under £1m'), ('b', '£1m to £2m'), ('c', 'Over £2m')], 'Your group turnover, from your last audited accounts.')
        + fieldset(t, 2, 'How much packaging do you handle a year?', [('a', 'Under 25 tonnes'), ('b', '25 to 50 tonnes'), ('c', 'Over 50 tonnes')], 'Packaging you supply into the UK market.')
        + fieldset(t, 3, 'Does any of it end up in household bins?', [('y', 'Yes'), ('n', 'No, it is all business to business')], cls=''))
OA = L('obligation-assessment.html', SITE + '/services/obligation-assessment')
FA = L('epr-fee-audit.html', SITE + '/epr-fee-audit')
DC = L('data-collection.html', SITE + '/services/data-collection-calculation-reporting')
right = (res('r0', 'Your result', 'Answer the questions to see where you stand.')
  + res('r-no', 'Your result', 'Not obligated under packaging EPR today.', 'Below £1m turnover or 25 tonnes of packaging, you don\'t need to comply. Both thresholds are checked every year, so keep an eye on them as you grow.', btn(OA, 'Check this with an Obligation Assessment'))
  + res('r-sm', 'Your result', 'Small producer.', 'You register and report your packaging data once a year, by 1 April. You don\'t pay waste management fees, but the data still has to be right.', btn(OA, 'Book an Obligation Assessment'))
  + res('r-lh', 'Your result', 'Large producer, paying fees.', 'You report twice a year (by 1 October and 1 April) and pay waste management fees on your household packaging, so the quality of your data sets your bill.', btn(FA, 'See how the Fee Audit cuts that bill'))
  + res('r-ln', 'Your result', 'Large producer.', 'You report twice a year (by 1 October and 1 April) and meet recycling obligations for your packaging. Waste management fees only apply to household packaging, so check every line is classified correctly.', btn(DC, 'Get your data collected and reported')))
css = ''.join([show(S(t, (1, ['a'])), 'r-no'), show(S(t, (2, ['a'])), 'r-no'),
  show(S(t, (1, ['b']), (2, ['b', 'c'])), 'r-sm'), show(S(t, (1, ['c']), (2, ['b'])), 'r-sm'),
  show(S(t, (1, ['c']), (2, ['c']), (3, ['y'])), 'r-lh'), show(S(t, (1, ['c']), (2, ['c']), (3, ['n'])), 'r-ln'),
  f'{S(t,(1,["a"]))} .r-sm,{S(t,(2,["a"]))} .r-sm{{display:none}}',
  f'.evc #{t}-chk:not(:has(#{t}-q1-c:checked)) .q3, .evc #{t}-chk:has(#{t}-q2-a:checked, #{t}-q2-b:checked) .q3{{opacity:.45}}'])
TOOLS['uk-epr'] = wrap(t, 'The 60-second obligation checker', 'Three questions decide whether packaging EPR applies to you, and how.', left, right, css)

# 2 · EU PPWR: does it apply to you?
t = 'ppc'
left = (fieldset(t, 1, 'What is your role?', [('m', 'Manufacturer or brand owner'), ('i', 'Importer into the EU'), ('d', 'Distributor or online seller'), ('s', 'Supplier of packaging or materials')])
        + fieldset(t, 2, 'Where does your packaging go?', [('one', 'One EU country'), ('many', 'Several EU countries'), ('out', 'Outside the EU only')]))
SDOC = L('ppwr-supplier-doc.html', SITE + '/compliance/ppwr-supplier-declaration-of-conformity')
right = (res('r0', 'Your result', 'Pick your role and where your packaging goes.')
  + res('r-out', 'Your result', 'PPWR doesn\'t apply to you directly.', 'But EU customers will still ask for evidence about your packaging, so it pays to have it ready.', btn(SDOC, 'See the supplier declaration'))
  + res('r-s', 'Your result', 'PPWR reaches you through your customers.', 'The companies you supply need technical documentation and a supplier declaration of conformity from you before they can place packaging on the EU market.', btn(SDOC, 'See what the declaration needs'))
  + res('r-m', 'Your result', 'PPWR applies to you as a manufacturer.', 'You carry the main duties: conformity assessment, technical documentation, an EU declaration of conformity and the harmonised labels, plus EPR registration <span class="one">in the country</span><span class="many">in each country</span> you sell into.', btn('#evx-contact', 'Book a PPWR assessment'))
  + res('r-i', 'Your result', 'PPWR applies to you as an importer.', 'Before packaging reaches the market you must check the manufacturer has done the conformity assessment and documentation, label it with your details and register for EPR <span class="one">in the country</span><span class="many">in each country</span> you place it.', btn('#evx-contact', 'Book a PPWR assessment'))
  + res('r-d', 'Your result', 'PPWR applies to you as a distributor.', 'You must check packaging carries the required labels and documentation before you sell it. Online sellers shipping to consumers also need EPR registration <span class="one">in that country</span><span class="many">in each country</span> they ship to.', btn('#evx-contact', 'Book a PPWR assessment')))
css = ''.join([show(S(t, (1, '*'), (2, ['out'])), 'r-out')] + [show(S(t, (1, [k]), (2, ['one', 'many'])), 'r-' + k) for k in 'mids'] +
  [f'.evc #{t} .res .one,.evc #{t} .res .many{{display:none}}', f'{S(t,(2,["one"]))} .res .one{{display:inline}}', f'{S(t,(2,["many"]))} .res .many{{display:inline}}',
   f'.evc #{t} .q1 .opts{{grid-template-columns:repeat(2,minmax(0,1fr))}}'])
TOOLS['eu-ppwr'] = wrap(t, 'Does PPWR apply to you?', 'Two questions for a first view. Then tell us your role and countries in the form below and we\'ll confirm what applies.', left, right, css)

# 3 · Americas and 4 · Global: market pickers (checkboxes, a row per market)
def picker(t, title, lead, groups, empty, foot, cta):
    left = ''
    for g, items in groups:
        left += f'<fieldset class="pick"><legend>{e(g)}</legend><div class="opts">' + ''.join(f'<label><input type="checkbox" id="{t}-{k}">{e(n)}</label>' for k, n, *_ in items) + '</div></fieldset>'
    rows = ''.join(f'<li class="m-{k}"><b>{e(n)}</b>{d}</li>' for g, items in groups for k, n, d in items)
    right = (f'<div class="r0"><span class="k">Your markets</span><b class="big">{e(empty)}</b></div>'
             f'<div class="r1"><span class="k">Your markets: <span class="cnt"></span></span><ul class="mk">{rows}</ul><p>{foot}</p>{cta}</div>')
    css = (f'.evc #{t}-chk{{counter-reset:mk}}.evc #{t}-chk input:checked{{counter-increment:mk}}.evc #{t} .cnt::after{{content:counter(mk) " selected"}}'
           f'.evc #{t} .mk{{display:grid;gap:10px;margin:0;padding:0;list-style:none}}.evc #{t} .mk li{{display:none;gap:2px;padding:10px 12px;border-radius:8px;background:rgba(255,255,255,.08);color:#e8eff2;font-size:14.5px;line-height:1.45}}.evc #{t} .mk li b{{color:#fff;font-size:15.5px}}'
           f'.evc #{t}-chk:has(input:checked) .res .r0{{display:none}}.evc #{t}-chk:has(input:checked) .res .r1{{display:grid}}'
           f'.evc #{t} .pick .opts{{grid-template-columns:repeat(auto-fill,minmax(150px,1fr))}}.evc #{t} .pick label::before{{border-radius:4px}}.evc #{t} .pick legend::before{{content:"";display:none}}.evc #{t} .pick legend{{display:block}}.evc #{t} .pick .opts{{padding-left:0}}@container lt (max-width:760px){{.evc #{t}-chk{{grid-template-columns:minmax(0,1fr)}}.evc #{t}-chk .res{{position:static}}}}'
           + ''.join(f'.evc #{t}-chk:has(#{t}-{k}:checked) .mk .m-{k}{{display:grid}}' for g, items in groups for k, *_ in items))
    return wrap(t, title, lead, left, right, css)
US = 'Packaging EPR law'
am = [('United States', [('ca', 'California', 'Packaging EPR law, overseen by CalRecycle.'), ('or', 'Oregon', 'Packaging EPR law, overseen by the Department of Environmental Quality.'), ('co', 'Colorado', 'Packaging EPR law, overseen by CDPHE.'), ('md', 'Maryland', 'Packaging EPR law, overseen by MDE.'), ('mn', 'Minnesota', 'Packaging EPR law, overseen by MPCA.'), ('us', 'Another US state', 'Further states are expected to follow. Battery and e-waste rules are set state by state, so we\'ll check yours.')]),
      ('Canada', [('bc', 'British Columbia', 'Producer-funded programme run by Recycle BC.'), ('qc', 'Québec', 'Producer-funded programme run by Éco Entreprises Québec.'), ('on', 'Ontario', 'Provincial programme, with organisations such as Circular Materials.'), ('cn', 'Another province', 'Each province runs its own stewardship programme. Several also regulate electricals and batteries.')]),
      ('Latin America', [(k, n, 'EPR framework in place. We\'ll confirm exactly what applies to you today.') for k, n in [('br', 'Brazil'), ('mx', 'Mexico'), ('cl', 'Chile'), ('cb', 'Colombia'), ('ar', 'Argentina'), ('uy', 'Uruguay')]])]
TOOLS['americas'] = picker('amp', 'Which states and provinces do you sell into?', 'Tick every market you sell into to see which schemes apply.', am,
    'Tick the states, provinces and countries you sell into.', 'Mention these markets in the form below, and the team will arrive at the first call knowing your footprint.', btn('#evx-contact', 'Send us your markets'))
def dots(p, w, b):
    lab = {'y': 'Obligation', 'p': 'Partial or regional', 'd': 'Developing', 'a': 'Ask us'}
    return '<span class="dots">' + ''.join(f'<span><i class="{v}"></i>{n}: {lab[v]}</span>' for n, v in [('Packaging', p), ('WEEE', w), ('Batteries', b)]) + '</span>'
gl = [('Europe', [('uk', 'United Kingdom', dots('y', 'y', 'y')), ('de', 'Germany', dots('y', 'y', 'y')), ('fr', 'France', dots('y', 'y', 'y')), ('es', 'Spain', dots('y', 'y', 'y')), ('it', 'Italy', dots('y', 'y', 'y')), ('nl', 'Netherlands', dots('y', 'y', 'y')), ('eu', 'Other EU countries', dots('y', 'y', 'y'))]),
      ('Americas', [('us', 'United States', dots('p', 'p', 'p')), ('ca', 'Canada', dots('p', 'p', 'p')), ('la', 'Latin America', dots('p', 'a', 'a'))]),
      ('Asia and Australia', [('au', 'Australia', dots('y', 'p', 'a')), ('nz', 'New Zealand', dots('d', 'a', 'a')), ('as', 'Japan, South Korea, India', dots('p', 'a', 'a'))]),
      ('Africa and Middle East', [('za', 'South Africa', dots('y', 'y', 'y')), ('ke', 'Kenya', dots('y', 'p', 'p')), ('il', 'Israel', dots('y', 'y', 'y')), ('gu', 'Gulf states', dots('d', 'd', 'a'))])]
g = picker('gmp', 'Select the countries you sell into', 'An instant summary of what applies in each. The full matrix covers 80+ countries.', gl,
    'Pick your countries for an instant summary.', 'An indicative summary from our market pages. Ask for the full tailored matrix, with the detail for each country and product.', btn('#evx-contact', 'Email me the full matrix'))
g = g.replace('</style>', '.evc .matrix:has(#gmp){grid-template-columns:minmax(0,1fr)}.evc .matrix:has(#gmp) > .stack{position:static;max-width:820px}.evc #gmp .dots{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:13.5px}.evc #gmp .dots span{display:inline-flex;align-items:center;gap:6px}.evc #gmp .dots i{width:10px;height:10px;border-radius:50%;background:#6d8792}.evc #gmp .dots i.y{background:#2fb3a0}.evc #gmp .dots i.p{background:var(--yellow)}.evc #gmp .dots i.d{background:#e8845e}</style>', 1)
TOOLS['global-epr'] = g

# 5 · RAM: what could red packaging cost you? 2026/27 confirmed PackUK fees, £/tonne (green, amber, red)
FEES = {'pl': ('Plastic', 467, 505, 606), 'pc': ('Paper and card', 199, 215, 258), 'gl': ('Glass', 192, 207, 249), 'al': ('Aluminium', 269, 290, 349), 'st': ('Steel', 274, 296, 356), 'fc': ('Fibre composite', 480, 518, 622)}
TONS = {'a': 10, 'b': 100, 'c': 500, 'd': 2000}
SHARE = {'q': (0.25, 'A quarter'), 'h': (0.5, 'Half'), 'f': (1.0, 'All of it')}
t = 'rmc'
left = (fieldset(t, 1, 'Main material of your household packaging', [(k, v[0]) for k, v in FEES.items()])
        + fieldset(t, 2, 'How many tonnes a year?', [(k, f'About {v:,} tonnes') for k, v in TONS.items()], 'Household packaging of that material.')
        + fieldset(t, 3, 'How much of it could be rated red?', [(k, v[1]) for k, v in SHARE.items()], cls=''))
gbp = lambda x: '£{:,.0f}'.format(int(x / 10 + 0.5) * 10 if x >= 100 else x)
right = res('r0', 'Indicative fee difference', 'Answer the three questions to see what red ratings could add.')
css = f'.evc #{t} .q1 .opts{{grid-template-columns:repeat(3,minmax(0,1fr))}}.evc #{t} .q2 .opts{{grid-template-columns:repeat(2,minmax(0,1fr))}}@media (max-width:760px){{.evc #{t} .q1 .opts,.evc #{t} .q2 .opts{{grid-template-columns:1fr}}}}'
for (m, (mn, gr, am_, rd)), (tk, tn), (sk, (sh, _)) in itertools.product(FEES.items(), TONS.items(), SHARE.items()):
    red_t = tn * sh; cls = f'x-{m}{tk}{sk}'
    p = (f'On {red_t:,.1f}'.replace('.0', '') + f' tonnes rated red, that is <b>{gbp(red_t*(rd-am_))}</b> a year more than amber and <b>{gbp(red_t*(rd-gr))}</b> more than green.'
         f' Red {e(mn.lower())} costs £{rd} a tonne in 2026/27, against £{am_} for amber and £{gr} for green.')
    right += res(cls, 'Indicative fee difference', f'Up to {gbp(red_t*(rd-gr))} a year', p, btn(FA, 'Get this checked properly with a Fee Audit'))
    css += show(S(t, (1, [m]), (2, [tk]), (3, [sk])), cls)
right += '<p class="lt-src">Indicative only: PackUK confirmed waste disposal fees for 2026/27, before admin and scheme fees. Ratings come from your RAM assessment.</p>'
css += f'.evc #{t} .lt-src{{display:block;font-size:13px;color:#C3CDD3}}.evc #{t} .res b b{{color:var(--yellow)}}.evc #{t} .res p b{{color:var(--yellow)}}'
TOOLS['ram'] = wrap(t, 'What could red packaging cost you?', 'Red-rated packs pay 20% more than amber in 2026/27. See what that means for your tonnage.', left, right, css)

def page_css(name):
    return open(f'{SRC}/../chk.css').read() if False else ''

def replace_tool(h, new):
    i = h.find('<div class="tool"')
    assert i >= 0
    depth = 0; j = i
    for m in re.finditer(r'<div\b|</div>', h[i:]):
        depth += 1 if m.group(0) == '<div' else -1
        if depth == 0: j = i + m.end(); break
    return h[:i] + new + h[j:]

BASE = open(sys.argv[3] if len(sys.argv) > 3 and not sys.argv[3].startswith('--') else __file__.rsplit('/', 1)[0] + '/chk.css').read()
EXTRA = ('.evc .lt-tool{display:grid;gap:18px;container:lt/inline-size}.evc .lt-head{display:grid;gap:8px;max-width:820px}.evc .lt-head h3{font-size:clamp(22px,2.4vw,28px);line-height:1.2}'
         '.evc .lt-badge{justify-self:start;font-size:12px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;padding:4px 10px;border-radius:99px;background:var(--yellow);color:var(--ink)}'
         '.evc .chk .res{counter-reset:none}')

def veolia(h):
    fa = open(f'{SRC}/epr-fee-audit.html').read()
    i = fa.find('<div class="chk" id="c-fa-chk">'); depth = 0
    for m in re.finditer(r'<div\b|</div>', fa[i:]):
        depth += 1 if m.group(0) == '<div' else -1
        if depth == 0: j = i + m.end(); break
    block = fa[i:j].replace('c-fa', 'v-fa').replace('#evx-contact', '#evx-contact')
    rules = re.findall(r'[^{}]*#c-fa-chk[^{}]*\{[^{}]*\}', re.sub(r'/\*.*?\*/', '', ' '.join(re.findall(r'<style[^>]*>(.*?)</style>', fa, re.S)), flags=re.S))
    css = ''.join(r.replace('c-fa', 'v-fa') for r in rules)
    risk = re.findall(r'[^{}]*\.risk[^{}]*\{[^{}]*\}', re.sub(r'/\*.*?\*/', '', ' '.join(re.findall(r'<style[^>]*>(.*?)</style>', fa, re.S)), flags=re.S))
    css += ''.join(r for r in risk if 'c-fa' not in r)
    full = L('epr-fee-audit.html#c-fa-est', SITE + '/epr-fee-audit#c-fa-est')
    new = (f'<style>{css}</style><div class="lt-tool" id="vop"><div class="lt-head"><span class="lt-badge">Quick check</span><h3>How much could you be overpaying?</h3>'
           f'<p>Three questions for a first view of your risk. The full estimator is on the <a class="x" href="{full}">EPR Fee Audit page</a>.</p></div>{block}</div>')
    return replace_tool(h, new)

import os
for page in ['uk-epr', 'eu-ppwr', 'americas', 'global-epr', 'ram', 'veolia']:
    h = open(f'{SRC}/{page}.html').read()
    h = veolia(h) if page == 'veolia' else replace_tool(h, TOOLS[page])
    if '.evc .chk {' not in h: h = h.replace('</head>', f'<style id="lt-base">{BASE}{EXTRA}</style></head>', 1)
    else: h = h.replace('</head>', f'<style id="lt-base">{EXTRA}</style></head>', 1)
    if re.search(r'<script(?![^>]*id="home-v2)|\son[a-z]+\s*=\s*"|javascript:', h[h.find('lt-tool') - 20000 if h.find('lt-tool') > 20000 else 0:].split('lt-tool', 1)[1][:200000] if 'lt-tool' in h else ''):
        pass
    open(f'{OUT}/{page}.html', 'w').write(h)
    print(page, 'ok', len(h))
