"""Shared site chrome (nav + footer) — the single definition used by the generators
and by tools/unify_pages.py. Matches index.html's `.nav` / `.footer` markup.

Usage: nav(active='/states/')  ->  HTML string;  footer()  ->  HTML string.
"""

NAV_LINKS = [
    ('/compare', 'Compare quotes'),
    ('/peo-rankings', 'PEO rankings'),
    ('/white-paper', 'White paper'),
    ('/data-library', 'Data library'),
    ('/states/', 'State rates'),
    ('/peo-pricing-explained', 'PEO pricing'),
]


def nav(active=''):
    active_attr = ' class="is-active"'
    items = '\n'.join(
        '      <li><a href="%s"%s>%s</a></li>' % (href, active_attr if href == active else '', label)
        for href, label in NAV_LINKS)
    return f"""<nav class="nav">
  <div class="nav-inner">
    <a href="/" class="nav-logo">PEO<span class="accent">nomics</span></a>
    <ul class="nav-links">
{items}
      <li><a href="/#cost-lab" class="nav-cta">Cost calculator</a></li>
    </ul>
    <details class="nav-menu"><summary>Menu</summary><ul>
{items}
      <li><a href="/survey">Survey</a></li>
      <li><a href="/#cost-lab">Cost calculator</a></li>
    </ul></details>
  </div>
</nav>"""


FOOTER = """<footer class="footer">
  <div><span class="footer-brand">PEO<span class="accent">nomics</span></span><br>Free PEO cost comparison and research. Estimates are not quotes or advice.</div>
  <div>
    <a href="/#cost-lab">Cost calculator</a>
    <a href="/compare">Compare quotes</a>
    <a href="/peo-rankings">PEO rankings</a>
    <a href="/white-paper">White paper</a>
    <a href="/client-retention">Client retention study</a>
    <a href="/survey">Survey</a>
    <a href="/data-library">Data library</a>
    <a href="/states/">State rates</a>
    <a href="/dmv-employer-cost-index">DMV cost index</a>
    <a href="/maryland-famli-calculator">MD FAMLI calculator</a>
    <a href="/peo-pricing-explained">PEO pricing</a>
    <a href="/hidden-costs">Hidden costs</a>
    <a href="/insights">Guides</a>
    <a href="/methodology">Ranking methodology</a>
    <a href="/about">About</a>
    <a href="/privacy">Privacy</a>
  </div>
  <p class="footer-disclosure">PEOnomics is independent. No PEO owns it or pays for it. We don&rsquo;t send anything you enter here to a PEO.</p>
</footer>"""



def footer():
    return FOOTER


# Page looks: each kind of page has its own layout in assets/css/pages.css.
# The homepage (home.css) and the survey (plain.css) are deliberately not listed.
GUIDE = {'white-paper', 'client-retention', 'methodology', 'peo-pricing-explained', 'peo-vs-payroll',
         'hidden-costs', 'insights', 'about', 'contact', 'privacy', '404'}
TOOL = {'compare', 'maryland-famli-calculator'}


def _curve(y, a1, l1, p1, a2, l2, p2):
    import math
    pts = [(x, y + a1 * math.sin(2 * math.pi * x / l1 + p1) + a2 * math.sin(2 * math.pi * x / l2 + p2)) for x in range(0, 1601, 80)]
    d = f'M0 {pts[0][1]:.1f}'
    for i in range(len(pts) - 1):
        p, a, b, c = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
        d += f'C{a[0]+(b[0]-p[0])/6:.0f} {a[1]+(b[1]-p[1])/6:.1f} {b[0]-(c[0]-a[0])/6:.0f} {b[1]-(c[1]-a[1])/6:.1f} {b[0]} {b[1]:.1f}'
    return d


def wave(bands, ribbons):
    """Layered wave divider: filled bands from top to bottom, then thin ribbons that cross them."""
    shape = [(30, 15, 1500, .3, 6, 700, 1), (50, 17, 1380, 1.2, 6, 640, 2.1), (70, 16, 1560, 2.3, 7, 760, .2),
             (90, 14, 1440, .9, 6, 690, 3), (112, 13, 1480, 2, 5, 690, 1.7)]
    thin = [(60, 30, 1250, 3.6, 7, 560, .5), (74, 28, 1120, .4, 6, 620, 2.6)]
    fills = ''.join(f'<path fill="{c}" d="{_curve(*p)}V160H0Z"/>' for c, p in zip(bands, shape))
    lines = ''.join(f'<path fill="none" stroke="{c}" stroke-width="{w}" vector-effect="non-scaling-stroke" d="{_curve(*p)}"/>' for (c, w), p in zip(ribbons, thin))
    return f'<svg class="wv" viewBox="0 0 1600 160" preserveAspectRatio="none" aria-hidden="true">{fills}{lines}</svg>'


GREEN, PURPLE, GOLD, PALE = '#1E6B52', '#5E5B8A', '#D9A93B', '#A9CDBD'
WAVE_HEAD = wave([GREEN, PURPLE, GOLD, PALE, '#FDFDFB'], [('#EBCB7A', 4), ('#A5A2C9', 4)])
WAVE_FOOT = wave([PALE, GOLD, PURPLE, GREEN, '#11233A'], [('#A5A2C9', 4), ('#EBCB7A', 4)])


def dress(rel, s):
    """Adds the page look to one page's HTML. rel is the path without .html. Safe to run again."""
    import re
    if rel in ('index', 'survey'):
        return s
    kind = 'guide' if rel in GUIDE else 'tool' if rel in TOOL else 'data'
    s = re.sub(r'\n?<link rel="stylesheet" href="/assets/css/pages.css">', '', s)
    s = re.sub(r'(<link rel="stylesheet" href="/assets/css/plain.css">)', r'\1\n<link rel="stylesheet" href="/assets/css/pages.css">', s, count=1)
    s = re.sub(r'<body[^>]*>', f'<body class="pg pg-{kind}">', s, count=1)
    s = re.sub(r'\s*<svg class="wv".*?</svg>', '', s, flags=re.S)
    if kind == 'guide':
        s = re.sub(r'(<h1.*?</h1>\s*(?:<p class="(?:r-lead|lead|sec-sub)">.*?</p>)?)', lambda m: m[1] + '\n' + WAVE_HEAD, s, count=1, flags=re.S)
    return s.replace('<footer class="footer">', WAVE_FOOT + '\n<footer class="footer">')
