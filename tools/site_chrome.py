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
    ('/peo-pricing-explained', 'Pricing, explained'),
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
      <li><a href="/#cost-lab" class="nav-cta">Open the Cost Lab</a></li>
    </ul>
    <details class="nav-menu"><summary>Menu</summary><ul>
{items}
      <li><a href="/survey">Survey</a></li>
      <li><a href="/#cost-lab">Cost Lab</a></li>
    </ul></details>
  </div>
</nav>"""


FOOTER = """<footer class="footer">
  <div><span class="footer-brand">PEO<span class="accent">nomics</span></span><br>Free PEO cost comparison and research. Estimates are not quotes or advice.</div>
  <div>
    <a href="/#cost-lab">Cost Lab</a>
    <a href="/compare">Compare quotes</a>
    <a href="/peo-rankings">PEO rankings</a>
    <a href="/white-paper">White paper</a>
    <a href="/client-retention">Client retention study</a>
    <a href="/survey">Survey</a>
    <a href="/data-library">Data library</a>
    <a href="/states/">State rates</a>
    <a href="/dmv-employer-cost-index">DMV cost index</a>
    <a href="/maryland-famli-calculator">MD FAMLI calculator</a>
    <a href="/peo-pricing-explained">Pricing, explained</a>
    <a href="/hidden-costs">Hidden costs</a>
    <a href="/insights">Guides</a>
    <a href="/methodology">Ranking methodology</a>
    <a href="/about">About</a>
    <a href="/privacy">Privacy</a>
  </div>
  <p class="footer-disclosure">The Cost Lab, Quote Comparator and Data Library assume no PEO savings, favor no provider, and send nothing to any PEO.</p>
</footer>"""



def footer():
    return FOOTER
