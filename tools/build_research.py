#!/usr/bin/env python3
"""Builds /peo-rankings, /methodology, /white-paper and /survey, and syncs nav + footer on every page."""
import json, re, html, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
from site_chrome import nav, footer, NAV_LINKS, dress
D = json.loads((ROOT / 'data/peo-rankings-2026.json').read_text())
E = html.escape
DATE = '2026-12-21'
D_HEALTH = json.loads((ROOT / 'data/rates-2026.json').read_text())['health']['sourceUrl']

def page(slug, title, desc, h1, lead, body, crumb, ld='Article'):
    j = json.dumps({'@context': 'https://schema.org', '@type': ld, 'headline' if ld == 'Article' else 'name': title,
        'description': desc, 'url': f'https://peonomics.com/{slug}', **({'author': {'@type': 'Organization', 'name': 'PEOnomics'}, 'datePublished': DATE, 'dateModified': DATE} if ld == 'Article' else {})})
    active = '/' + slug if any(h == '/' + slug for h, _ in NAV_LINKS) else ''
    (ROOT / f'{slug}.html').write_text(f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{E(title)} | PEOnomics</title>
  <meta name="description" content="{E(desc)}">
  <meta property="og:title" content="{E(title)} | PEOnomics">
  <meta property="og:description" content="{E(desc)}">
  <meta property="og:type" content="{'article' if ld == 'Article' else 'website'}">
  <meta property="og:url" content="https://peonomics.com/{slug}">
  <meta property="og:image" content="https://peonomics.com/assets/images/og-default.png">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" type="image/svg+xml" href="/favicon.svg">
  <link rel="stylesheet" href="/assets/css/tokens.css">
  <link rel="stylesheet" href="/assets/css/site.css">
  <link rel="stylesheet" href="/assets/css/content.css">
  <link rel="stylesheet" href="/assets/css/research.css">
  <link rel="stylesheet" href="/assets/css/plain.css">
  <script type="application/ld+json">{j}</script>
  <link rel="canonical" href="https://peonomics.com/{slug}">
</head>
<body>
{nav(active)}
<main class="research">
  <div class="r-head">
    <h1>{h1}</h1>
    <p class="r-lead">{lead}</p>
  </div>
{body}
</main>
{footer()}
<script src="/assets/js/track.js" defer></script>
</body>
</html>
''')

def table(head, rows, cls=''):
    h = ''.join(f'<th scope="col"{" class=n" if i in num else ""}>{x}</th>' for num, head in [head] for i, x in enumerate(head))
    b = ''.join('<tr>' + ''.join(f'<td{" class=n" if i in head[0] else ""}>{c}</td>' for i, c in enumerate(r)) + '</tr>' for r in rows)
    return f'<div class="r-table"><table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'

# ---------- rankings ----------
def rng(r, lo=60):
    p = lambda v: max(0, (v - lo) / (100 - lo) * 100)
    a, z = p(r['range_low']), p(r['range_high'])
    return (f'<span class="rg" aria-hidden="true" style="--avg:{p(D["pooled_retention_pct"]):.1f}%"><i style="left:{a:.1f}%;width:{z - a:.1f}%"></i><b style="left:{p(r["retention_pct"]):.1f}%"></b></span>'
            f"{r['range_low']:.0f}&ndash;{r['range_high']:.0f}%")

T = {'above': 'Above', 'in line': 'In line', 'below': 'Below'}
def nth(b):
    n = next(r['rank'] for r in D['rows'] if r['peo'].startswith(b))
    return f"{n}{'th' if n % 100 in (11, 12, 13) else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"
rows = [[r['rank'], f"<strong>{E(r['peo'])}</strong><small>{r['plan_state']}</small>", f"{r['retention_pct']:.1f}%",
         rng(r), f"<span class='t {r['tier'][:2]}'>{T[r['tier']]}</span>", f"{r['clients_2023']:,}",
         f"{r['late_2023_pct']:.2f}% / {r['late_2024_pct']:.2f}%", f"<strong>{r['score']:.1f}</strong>"] for r in D['rows']]
page('peo-rankings', 'PEO rankings 2026: which PEOs keep their clients',
  f'{len(D["rows"])} IRS-certified PEOs ranked on client retention and on-time retirement deposits, from federal filings. Includes regional PEOs, not just national names.',
  'PEO rankings by client retention',
  f'{len(D["rows"])} IRS-certified PEOs, ranked on what they file with the federal government. We followed {D["clients"]:,} client employers from 2023 to 2024 to see who stayed.',
f'''  <div class="r-body">
    <ul class="r-points">
      <li><strong>Mid-size and regional PEOs fill the top of the list.</strong> SWBC, Engage, Alcott, Axcet and Questco lead it.</li>
      <li><strong>The biggest names sit in the middle or lower.</strong> Oasis (Paychex) is {nth('Oasis')}, TriNet {nth('TriNet')} and ADP TotalSource {nth('ADP')}.</li>
      <li><strong>Read the range, not just the rank.</strong> PEOs with similar scores are close to tied, and small PEOs have wide ranges.</li>
    </ul>
  </div>
  <div class="r-wide">
    <p class="r-note r-swipe">Swipe the table sideways for ranges, late deposits and scores.</p>
    {table(({0,2,3,5,6,7}, ['#', 'PEO', 'Clients kept', 'Likely range', f'Against {D["pooled_retention_pct"]}% average', '2023 clients', 'Late deposits 2023 / 2024', 'Score']), rows, 'rank')}
    <p class="r-note">Clients kept: share of client employers with money in the PEO&rsquo;s 401(k) plan at the end of 2023 that still had money in it at the end of 2024. Late deposits: employee contributions the plan reported sending in late, as a share of all contributions. State: plan sponsor&rsquo;s mailing address. <a href="/data/peo-rankings-2026.csv">Download the data (CSV)</a></p>
  </div>
  <div class="r-body">
    <h2>What this ranking can&rsquo;t tell you</h2>
    <ul>
      <li><strong>Price.</strong> PEOs don&rsquo;t file their fees. <a href="/compare">Compare the quotes you have</a> instead.</li>
      <li><strong>Clients who skip the 401(k).</strong> Only employers in the PEO&rsquo;s retirement plan appear in the filings.</li>
      <li><strong>Why a client left.</strong> Some closed or were sold. Some may have kept the PEO and dropped the plan.</li>
      <li><strong>Service, software or health plans.</strong> We don&rsquo;t score what we can&rsquo;t measure the same way for everyone.</li>
    </ul>
    <h2>Certified, but not ranked</h2>
    <ul>
      <li><strong>Insperity, Amplify HR, Clear PEO:</strong> their plan filings don&rsquo;t list client employers.</li>
      <li><strong>Justworks:</strong> its 2023 filing listed only 10 employers, against more than 5,800 in 2024.</li>
      <li><strong>PrestigePEO:</strong> its plans were merged under a new sponsor in 2024, so the years don&rsquo;t compare.</li>
      <li><strong>ArmHR, InTandem HR, IntelliPro, OnePoint HRO:</strong> no usable client list for one of the two years.</li>
      <li><strong>American One Source, Avalon HR, Erigo:</strong> fewer than 40 clients in the plan, too few to rank.</li>
    </ul>
    <p>We found no matching PEO plan for the other certified PEOs. PEOs without active IRS certification aren&rsquo;t ranked, though many run plans that appear in our <a href="/client-retention">retention study</a>.</p>
    <p><a href="/methodology">How the score works</a> &middot; Think a figure is wrong? <a href="/contact">Send us the filing</a> and we&rsquo;ll correct it.</p>
    <div class="r-cta"><p><strong>Have you used a PEO, or decided against one?</strong> Our three-minute survey covers what filings can&rsquo;t: price, service and why companies leave.</p><a class="btn-go" href="/survey">Take the survey</a></div>
  </div>''', 'Rankings &middot; December 2026')

# ---------- methodology ----------
page('methodology', 'How we rank PEOs',
  'The PEOnomics ranking method: IRS certification to qualify, then client retention and on-time retirement deposits from Form 5500 filings.',
  'How we rank PEOs',
  'We replaced editorial star ratings in December 2026. Every number in the ranking now comes from a public federal file that you can check.',
f'''  <div class="r-body">
    <h2>1. Who qualifies</h2>
    <p>A PEO is ranked if it meets all three tests:</p>
    <ul>
      <li>It was on the IRS list of active <a href="https://www.irs.gov/node/24376">certified PEOs</a> dated August 7, 2026.</li>
      <li>Its retirement plan filings listed client employers for both 2023 and 2024, in a way that can be compared.</li>
      <li>At least 40 of those clients had money in the plan at the end of 2023.</li>
    </ul>
    <p>Certification comes first because certified PEOs must post a bond and pass IRS financial reviews. It is voluntary, so an uncertified PEO isn&rsquo;t necessarily a poor one. We match companies by name and address and group plans under one brand.</p>
    <h2>2. Client retention: 70 points</h2>
    <p>Since 2023, plans shared by several employers have had to list each one with its tax ID, on Schedule MEP of <a href="https://www.dol.gov/agencies/ebsa/about-ebsa/our-activities/public-disclosure/foia/form-5500-datasets">Form 5500</a>. We count the clients with a balance at the end of 2023, then check which still had one at the end of 2024.</p>
    <p>Small PEOs can look perfect or terrible by luck. So we blend each PEO&rsquo;s result with 100 clients&rsquo; worth of the group average, {D["pooled_retention_pct"]}%. An adjusted rate of 80% or less earns 0 points and 100% earns 70.</p>
    <h2>3. On-time deposits: 30 points</h2>
    <p>Plans must report employee contributions that were sent in late (Schedule H, line 4a). Each year is worth 15 points. A plan with nothing late gets all 15. Points fall evenly to zero as late money reaches 0.5% of contributions. Some late deposits start with a client&rsquo;s payroll, not the PEO.</p>
    <h2>4. The likely range</h2>
    <p>The range is a 95% interval for the unadjusted retention rate. &ldquo;Above&rdquo; and &ldquo;Below&rdquo; mean the whole range falls on one side of the average. Everyone else is in line with it.</p>
    <h2>Choices that affect the result</h2>
    <ul>
      <li>The 70/30 split and the 100-client blend are our judgment. Halving or doubling the blend barely changes the order.</li>
      <li>We left out plan fees, because plans that pay fees through their funds look cheaper than they are.</li>
      <li>We left out participation, because some filings report account counts that can&rsquo;t be right.</li>
      <li>Company size, brand recognition and reviews play no part.</li>
    </ul>
    <h2>Updates and corrections</h2>
    <p>We&rsquo;ll rerun the ranking when the Labor Department has a full set of 2025 filings, likely in late 2027. PEOs can&rsquo;t pay to be ranked or moved. If you find an error, <a href="/contact">send us the filing</a>. We&rsquo;ll fix it and note the change here.</p>
    <p><a href="/peo-rankings">See the rankings</a> &middot; <a href="/data/peo-rankings-2026.csv">Download the data</a></p>
    <p class="r-note">This page covers rankings only. The cost calculator&rsquo;s formulas are <a href="/#the-math">on the homepage</a> and its sources are in the <a href="/data-library">data library</a>.</p>
  </div>''', 'Methodology')

# ---------- companion study: retention ----------
page('client-retention', 'Who stays, who leaves: PEO client retention in federal filings',
  'A PEOnomics working paper following 30,715 client employers across 134 PEOs. 88.7% stayed from 2023 to 2024. One in five who left turned up at another PEO.',
  'How many companies stay with their PEO?',
  'What federal filings show about client retention across 134 PEOs. A PEOnomics working paper, version 0.1, December 2026.',
f'''  <div class="r-body">
    <div class="r-stats">
      <div><b>88.7%</b><span>of client employers were still in their PEO&rsquo;s plan a year later</span></div>
      <div><b>20%</b><span>of those who left turned up in another PEO&rsquo;s plan</span></div>
      <div><b>28%</b><span>of those who left had a retirement plan of their own in 2024</span></div>
    </div>
    <h2>Why we did this</h2>
    <p>Business owners choosing a PEO usually meet client retention as a claim in a sales deck, and it has been hard to check. That got easier with the 2023 plan year, when shared retirement plans began listing participating employers by tax ID in a form computers can read.</p>
    <p>We used those lists to follow clients from one year to the next.</p>
    <h2>What we looked at</h2>
    <p>For 2024 we found 156 retirement plans run by PEOs with at least 10 client employers. Together they covered about 42,150 employers, 1.42 million active participants and $44.8 billion in assets.</p>
    <p>For retention, we followed 30,715 client employers at 134 PEOs that filed usable lists for both years.</p>
    <h2>Finding 1: most clients stay, but PEOs differ</h2>
    <p>Overall, 88.7% of clients were still in the plan a year later (95% range: 86.7% to 90.6%). Among the 69 PEOs with 40 or more clients, the middle one kept 91.3%. One in ten kept fewer than 82%, and one in ten kept about 96% or more.</p>
    <h2>Finding 2: small PEOs held on to more, but it isn&rsquo;t proven</h2>
    {table(({1,2,3}, ['PEO size (clients in plan)', 'Clients kept', 'Clients', 'PEOs']), [['10&ndash;49','92.9%','2,013','76'],['50&ndash;199','89.0%','3,828','39'],['200&ndash;999','89.6%','6,485','14'],['1,000 or more','87.9%','18,389','5']])}
    <p>PEOs with fewer than 200 clients kept 90.3%, against 88.3% for larger ones. Because results vary so much between PEOs, that two-point gap could be chance (95% range: &minus;1.3 to +5.1 points). Another year of filings should help settle it.</p>
    <h2>Finding 3: about half of those who left can be traced</h2>
    {table(({1,2}, ['Where they were in 2024', 'Clients', 'Share']), [['Had a plan of their own','974','28%'],['In another PEO&rsquo;s plan','693','20%'],['In a pooled plan','64','2%'],['In another shared plan','55','2%'],['No plan found','1,679','48%']])}
    <p>&ldquo;No plan found&rdquo; covers companies that closed, were sold, changed tax ID or stopped offering a plan. We can&rsquo;t tell these apart yet.</p>
    <h2>Finding 4: late deposits are more common in PEO plans</h2>
    <p>One in three PEO plans (51 of 156) reported sending in some employee contributions late in 2024. Among large single-employer plans it was 21%. PEO plans collect from many employers, so they have more chances to be late. Where it happened, the typical amount was 0.75% of the year&rsquo;s contributions.</p>
    <h2>Limits</h2>
    <ul>
      <li>We see only clients who joined the PEO&rsquo;s retirement plan. They may be larger or more settled than those who didn&rsquo;t.</li>
      <li>Leaving the plan isn&rsquo;t always leaving the PEO.</li>
      <li>Some big PEOs are missing because they don&rsquo;t list clients in a comparable way.</li>
      <li>Two years give one comparison. We can&rsquo;t show a trend.</li>
      <li>This is a working paper. It hasn&rsquo;t been peer reviewed.</li>
    </ul>
    <h2>What comes next</h2>
    <p>Filings show who left. They don&rsquo;t show why, or what it cost. Our survey asks owners and managers about billing, renewals, service and reasons for leaving. We&rsquo;ll add the results to the next version.</p>
    <div class="r-cta"><p><strong>Add your experience.</strong> Anonymous, about three minutes. You don&rsquo;t need to have used a PEO.</p><a class="btn-go" href="/survey">Take the survey</a></div>
    <h2>Data and method</h2>
    <p>Sources: Labor Department <a href="https://www.dol.gov/agencies/ebsa/about-ebsa/our-activities/public-disclosure/foia/form-5500-datasets">Form 5500 datasets</a> for 2023 and 2024, downloaded December 21, 2026. We used plans marked as PEO plans whose sponsors are in business-service industries. Clients were matched by employer tax ID. A client counts as kept if it had a balance in any of the same PEO&rsquo;s plans at the end of 2024. Ranges for the overall rate and size gap come from resampling whole PEOs. We excluded Justworks, whose 2023 list was incomplete.</p>
    <p class="r-note">Cite as: PEOnomics (2026). <em>Who stays, who leaves: PEO client retention in federal filings.</em> Working paper 0.1. https://peonomics.com/client-retention</p>
    <p><a href="/peo-rankings">See how individual PEOs ranked</a> &middot; <a href="/white-paper">Read the main paper, The true cost of employment</a></p>
  </div>''', 'Companion study &middot; Working draft')

# ---------- white paper: true cost ----------
BLS = 'https://www.bls.gov/news.release/pdf/ecec.pdf'
page('white-paper', 'The true cost of employment',
  'What an employee really costs beyond salary. Small businesses add about 35 cents to every dollar of wages, before admin time and turnover. A PEOnomics working paper.',
  'The true cost of employment',
  'What an employee costs you beyond salary, using federal data. A PEOnomics working paper, version 0.1, December 2026.',
f'''  <div class="r-body">
    <div class="r-stats">
      <div><b>35&cent;</b><span>added to each $1 of wages at workplaces with fewer than 50 people</span></div>
      <div><b>$9,306</b><span>more a year when a small-firm employee takes family health coverage instead of single</span></div>
      <div><b>10&times;</b><span>gap between Nebraska and Hawaii in unemployment tax on the same $65,000 job</span></div>
    </div>
    <h2>The question</h2>
    <p>An employee costs more than their salary. This paper sorts the full cost into four parts.</p>
    <ol>
      <li><strong>Pay.</strong> Wages and salary.</li>
      <li><strong>What the law requires.</strong> Social Security, Medicare, unemployment tax and workers&rsquo; compensation.</li>
      <li><strong>Benefits and extra pay.</strong> Health insurance, paid leave, retirement, overtime and bonuses.</li>
      <li><strong>Internal costs.</strong> Time spent on payroll and HR, replacing people who leave, and fixing mistakes.</li>
    </ol>
    <p>Federal data covers the first three well. There is little reliable data on the fourth, so we&rsquo;re running a survey.</p>
    <h2>Finding 1: small employers add 35 cents to each dollar of wages</h2>
    {table(({1,2,3,4}, ['Cost per hour worked', '1&ndash;49 workers', '50&ndash;99', '100&ndash;499', '500 or more']), [['Wages and salaries','$28.03','$30.33','$33.94','$44.24'],['Required by law','$2.99','$3.15','$3.46','$4.41'],['Health and other insurance','$2.35','$3.03','$4.05','$6.55'],['Paid leave','$2.33','$2.74','$3.85','$6.20'],['Overtime and bonuses','$1.24','$1.30','$1.84','$3.69'],['Retirement','$0.88','$1.13','$1.64','$3.24'],['<strong>Total</strong>','<strong>$37.82</strong>','<strong>$41.68</strong>','<strong>$48.79</strong>','<strong>$68.33</strong>'],['<strong>Added to each $1 of wages</strong>','<strong>35&cent;</strong>','<strong>37&cent;</strong>','<strong>44&cent;</strong>','<strong>54&cent;</strong>']])}
    <p class="r-note">Private industry, September 2026, by workplace size. Source: <a href="{BLS}">Bureau of Labor Statistics</a>. Parts may not add up exactly because of rounding.</p>
    <p>The law takes about the same share everywhere, 10 to 11 cents per dollar. Almost all the difference comes from benefits. Small employers spend 8 cents per dollar on insurance, against 15 cents at the largest workplaces.</p>
    <p>Small companies pay less per employee, but they&rsquo;re also hiring against employers who offer more. The mix of industries differs by size too, so size isn&rsquo;t the whole story.</p>
    <h2>Finding 2: the same salary can cost very different amounts</h2>
    <p>Take two people at a company with fewer than 50 employees, both earning $65,000. One takes single health coverage and one takes family coverage. On average the employer pays $7,110 a year for the first and $16,416 for the second. That $9,306 gap is about a seventh of the salary, and it&rsquo;s decided after the offer is accepted.</p>
    <p class="r-note">Employer share of premiums, private sector, 2025. Source: <a href="{D_HEALTH}">AHRQ Medical Expenditure Panel Survey</a>.</p>
    <h2>Finding 3: where you hire changes the tax bill</h2>
    <p>Social Security and Medicare cost an employer $4,973 on a $65,000 salary in every state. Unemployment tax doesn&rsquo;t work that way. For a new employer in 2026, state and federal unemployment tax on that job runs from about $154 in Nebraska to $1,590 in Hawaii. The middle state is about $310.*</p>
    <p>These taxes stop at a wage cap, so they weigh most on lower-paid jobs. In the middle state, payroll taxes come to 8.7% of a $30,000 salary but 8.0% of a $100,000 one.</p>
    <p class="r-note">New-employer rates. An established company pays its own experience rate. Rates and sources for each state are on our <a href="/states/">state pages</a>.</p>
    <p class="r-note">* New Hampshire affects this figure. Its new-employer rate is 2.7% minus a reduction the state sets each quarter, which was one point in 2026. We use 1.7%, the rate after the reduction. At 2.7%, the middle state would be about $350. Source: <a href="https://nhes.nh.gov/services/employers/calendar-year-rate.htm">New Hampshire Employment Security</a>.</p>
    <p class="r-note">Updated December 26, 2026: the example salary is now $65,000 instead of $50,000, and we corrected Nevada&rsquo;s 2026 wage limit and New Hampshire&rsquo;s rate.</p>
    <h2>Finding 4: nobody has a good figure for internal costs</h2>
    <p>The best-known figure for in-house HR and payroll cost comes from a 2011 PwC study sponsored by ADP, which sells payroll services. It covered 279 organizations. We found nothing newer that breaks this out well for small companies, so we leave it out of the total and don&rsquo;t guess.</p>
    <p>That means the 35 cents is a floor. Admin time, turnover and mistakes come on top.</p>
    <h2>What the survey will add</h2>
    <p>We&rsquo;re asking owners and managers how many hours HR paperwork takes, what it cost to replace the last person who left, and how much they add to salary when they budget for a hire. The main test is simple: do small employers budget for the 35 cents they actually spend?</p>
    <div class="r-cta"><p><strong>What does an employee cost you?</strong> Anonymous, about three minutes.</p><a class="btn-go" href="/survey">Take the survey</a></div>
    <h2>Limits</h2>
    <ul>
      <li>These are averages. Your costs depend on your industry, state, claims history and benefits.</li>
      <li>The size figures describe workplaces, not companies. A branch of a big firm can count as small.</li>
      <li>The federal data is from different years: pay and benefits from 2026, health premiums from 2025.</li>
      <li>Starting with December 2026 data, BLS will drop workers&rsquo; compensation from this series. Later totals won&rsquo;t compare directly with these.</li>
      <li>This is a working paper. It hasn&rsquo;t been peer reviewed.</li>
    </ul>
    <h2>Work out your own cost</h2>
    <p>The <a href="/#cost-lab">cost calculator</a> works this out with your own numbers. Our companion study, <a href="/client-retention">Who stays, who leaves</a>, follows 30,715 companies that outsourced part of this work to a PEO.</p>
    <p class="r-note">Cite as: PEOnomics (2026). <em>The true cost of employment.</em> Working paper 0.1. https://peonomics.com/white-paper</p>
  </div>''', 'White paper &middot; Working draft')

# ---------- survey ----------
STATES = 'AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY'.split()
Q = [
 ('status', 'Which best describes your company?', '', [('current','We use a PEO now'),('former','We used a PEO and left'),('evaluated','We looked at PEOs and didn&rsquo;t sign'),('never','We&rsquo;ve never looked at one')]),
 ('role', 'What is your role?', '', [('owner','Owner or executive'),('finance','Finance'),('hr','HR or people operations'),('operations','Operations or office management'),('other','Something else')]),
 ('headcount', 'How many employees does your company have?', '', [('1_9','1&ndash;9'),('10_24','10&ndash;24'),('25_49','25&ndash;49'),('50_99','50&ndash;99'),('100_249','100&ndash;249'),('250_plus','250 or more')]),
 ('industry', 'What industry are you in?', '', [('professional','Professional or office'),('construction','Construction or trades'),('hospitality','Restaurants or hospitality'),('retail','Retail or services'),('health','Health care'),('nonprofit','Nonprofit or education'),('manufacturing','Manufacturing or logistics'),('tech','Technology'),('other','Something else')]),
 ('hr_hours', 'In a typical week, how many hours does your company spend on payroll, benefits and HR paperwork?', '', [('lt2','Less than 2'),('2_5','2&ndash;5'),('6_10','6&ndash;10'),('11_20','11&ndash;20'),('gt20','More than 20'),('unsure','Not sure')]),
 ('budget_load', 'When you budget for a new hire, how much do you add on top of salary?', '', [('none','Nothing, just the salary'),('lt10','Less than 10%'),('10_20','10&ndash;20%'),('21_30','21&ndash;30%'),('31_40','31&ndash;40%'),('gt40','More than 40%'),('unsure','Not sure')]),
 ('health', 'Does your company pay toward employee health insurance?', '', [('most','Yes, half or more of the cost'),('some','Yes, less than half'),('no','No'),('unsure','Not sure')]),
 ('left', 'How many people left your company in the past 12 months?', '', [('0','None'),('1_2','1&ndash;2'),('3_5','3&ndash;5'),('6_10','6&ndash;10'),('gt10','More than 10'),('unsure','Not sure')]),
 ('replace', 'What did it cost to replace the last person who left? Include hiring, training and lost work.', '', [('lt1k','Less than $1,000'),('1k_5k','$1,000&ndash;$5,000'),('5k_10k','$5,001&ndash;$10,000'),('10k_25k','$10,001&ndash;$25,000'),('gt25k','More than $25,000'),('not_replaced','We haven&rsquo;t replaced anyone'),('unsure','Not sure')]),
 ('surprise', 'Which cost beyond pay is hardest to predict?', '', [('taxes','Payroll taxes'),('health','Health insurance'),('workers_comp','Workers&rsquo; compensation'),('leave','Paid leave'),('turnover','Turnover'),('admin','Admin time and compliance'),('none','None of these')]),
 ('ai_check', 'When your company uses AI for work, does a person check the result?', '', [('no_ai','We don&rsquo;t use AI'),('always','Always'),('sometimes','Sometimes'),('rarely','Rarely or never'),('unsure','Not sure')]),
 ('billing', 'How does or did the PEO charge you?', 'user', [('percent','A percentage of payroll'),('pepm','A flat fee per employee'),('mix','A mix'),('unsure','Not sure')]),
 ('itemized', 'Can or could you see the PEO&rsquo;s own fee on the invoice?', 'user', [('yes','Yes, clearly'),('partly','Partly'),('no','No')]),
 ('tenure', 'How long have you been, or were you, with the PEO?', 'user', [('lt1','Less than a year'),('1_2','1&ndash;2 years'),('3_5','3&ndash;5 years'),('gt5','More than 5 years')]),
 ('renewal', 'At your last renewal, what happened to the total cost?', 'user', [('down','It went down'),('flat','About the same, up to 3% more'),('up_3_10','Up 3&ndash;10%'),('up_10_plus','Up more than 10%'),('none','No renewal yet'),('unsure','Not sure')]),
 ('service', 'How would you rate the PEO&rsquo;s service?', 'user', [('1','1, poor'),('2','2'),('3','3'),('4','4'),('5','5, excellent')]),
 ('reason', 'What was the main reason you left?', 'former', [('cost','Cost or a renewal increase'),('service','Service'),('benefits','Benefits'),('outgrew','We outgrew it'),('technology','Technology'),('control','We wanted more control'),('sold_closed','The company was sold or closed'),('other','Something else')]),
 ('next', 'What did you move to?', 'former', [('another_peo','Another PEO'),('payroll_broker','A payroll provider and our own broker'),('in_house','Mostly in-house'),('aso','HR outsourcing without co-employment'),('none','Nothing, the company closed or was sold'),('other','Something else')]),
 ('no_sign', 'What was the main reason you didn&rsquo;t sign?', 'evaluated', [('cost','Cost'),('unclear','The pricing was hard to understand'),('control','We didn&rsquo;t want co-employment'),('benefits','The benefits weren&rsquo;t better'),('timing','Timing'),('other','Something else')]),
]
def q(i, x):
    k, label, show, opts = x
    o = ''.join(f'<label><input type="radio" name="{k}" value="{v}"{" required" if not show else ""}> {t}</label>' for v, t in opts)
    return f'<fieldset data-show="{show}"{" hidden" if show else ""}><legend>{label}</legend><div class="opts">{o}</div></fieldset>'
page('survey', 'What does an employee really cost?',
  'A three-minute anonymous survey for business owners and managers on the hidden costs of employing people, and on using a PEO.',
  'What does an employee really cost?',
  'Three minutes, anonymous, no email. For owners and managers at U.S. companies, whether or not you&rsquo;ve used a PEO.',
f'''  <div class="r-body">
    <form id="survey" class="r-form" novalidate>
      {"".join(q(i, x) for i, x in enumerate(Q))}
      <fieldset data-show=""><legend><label for="state">Which state is your company based in?</label></legend><select id="state" name="state" required><option value="">Choose a state</option>{"".join(f"<option>{s}</option>" for s in STATES)}</select></fieldset>
      <div class="hp" aria-hidden="true"><label>Website <input name="website" tabindex="-1" autocomplete="off"></label></div>
      <p class="r-note">We store your answers and the date. We don&rsquo;t store your name, email, company or IP address with them, so we can&rsquo;t find or delete one response later. We publish totals only, never a group smaller than 10. <a href="/privacy">Privacy</a></p>
      <button class="btn-go" type="submit">Submit answers</button>
      <p id="s-msg" class="r-msg" role="alert"></p>
    </form>
    <div id="s-done" hidden tabindex="-1"><h2>Thank you. Your answers are in.</h2><p>We&rsquo;ll publish the results in the next version of the <a href="/white-paper">white paper</a>.</p><p>While you&rsquo;re here, you can <a href="/#cost-lab">work out your own employer costs</a> or <a href="/compare">compare PEO quotes</a>.</p></div>
  </div>
  <script src="/assets/js/survey.js" defer></script>''', 'Survey', 'WebPage')

(ROOT / 'functions/lib/survey-schema.js').write_text('/* GENERATED by tools/build_research.py */\nexport const QUESTIONS = ' + json.dumps({k: {'show': s, 'values': [v for v, _ in o]} for k, _, s, o in Q} | {'state': {'show': '', 'values': STATES}}, indent=1) + ';\n')

# ---------- chrome sync ----------
for f in [*ROOT.glob('*.html'), *ROOT.glob('states/*.html')]:
    s = f.read_text()
    m = re.search(r'<nav class="nav">.*?</nav>(?:\s*<!--/nav-->)?', s, re.S)
    if m:
        a = re.search(r'href="([^"]+)" class="is-active"', m.group())
        s = s[:m.start()] + nav(a.group(1) if a else '') + s[m.end():]
    s = re.sub(r'<footer class="footer">.*?</footer>', lambda _: footer(), s, flags=re.S)
    f.write_text(dress(str(f.relative_to(ROOT))[:-5], s))
