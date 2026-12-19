#!/usr/bin/env python3
"""Generate the personal site from build/content.

Usage:  python3 build/build.py

Content lives in build/content/:
  posts.json          one entry per post (slug, title, description, published, ...);
                      "lede": false keeps the description off the post page itself
  posts/<slug>.html   the post body as HTML
  about.html          the About page body as HTML
To add a post: write posts/<slug>.html, add its entry to posts.json, run this script.
Everything the script writes is plain static HTML; no other tooling is needed.
"""
import html
import json
import os
from datetime import datetime, timezone
from email.utils import format_datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT = os.path.join(ROOT, 'build', 'content')
SITE = 'https://markus-baumann.github.io'
# Keep the existing feed's item IDs stable for readers subscribed at the original URL.
RSS_ID_BASE = 'https://eybmits.github.io'
NAME = 'Markus Baumann'
TAGLINE = ('Researcher at LMU Munich and QAR-Lab. I work on how AI can accelerate science, '
           'above all in the search for breakthroughs in quantum computation and quantum information.')
DESCRIPTION = ('Markus Baumann is a researcher at LMU Munich / QAR-Lab working on how AI can accelerate '
               'science, above all in the search for breakthroughs in quantum computation and quantum information.')

LINKS = [  # order as shown on the site
    ('GitHub', 'https://github.com/eybmits'),
    ('Google Scholar', 'https://scholar.google.com/citations?hl=en&user=gjjgrw0AAAAJ'),
    ('LMU', 'https://www.ifi.lmu.de/mvs/de/team/kontaktseite/markus-baumann-eb504667.html'),
    ('QAR-Lab', 'https://qarlab.de/en/'),
    ('Email', 'mailto:markus.baumann@campus.lmu.de'),
]

# Posts taken off the site; their old URLs forward to the writing index.
REMOVED_POSTS = ['2026/what-2073-reddit-brain-fog-threads-reveal', '2026/longevity-logbook', '2026/brainfog-decision-tree-mvp', '2026/current-stack-and-workflow', '2026/how-i-build-products']

# Posts left off the homepage list (still on the writing page).
HOME_HIDDEN_POSTS = ['welcome-to-my-new-site']

# Top bar, the same on every page.
NAV = [('Projects', '/projects/'), ('Research', '/research/'), ('Stats', '/stats/'), ('Writing', '/posts/'), ('About', '/about/')]

ROLE = 'PhD student in quantum computing at LMU Munich'
PREVIOUSLY = []  # e.g. ['Role A', 'Role B']; shown under the Now entry when not empty

e = html.escape

# ---- Homepage blocks ------------------------------------------------------
SCHOLAR = 'https://scholar.google.com/citations?hl=en&amp;user=gjjgrw0AAAAJ'

SELECTED_WORK = f'''<section id="work" class="selected">
<div class="selected-head">
<h2>Selected work</h2>
</div>
<article class="feature">
<div class="feature-text">
<div class="kicker">Paper · IEEE QAI 2026</div>
<h3><a href="https://arxiv.org/abs/2607.01187">Exploiting Symmetry in Quantum Reservoir Computing</a></h3>
<div class="award">Best Paper Award, ranked #1 of all papers</div>
<p>An analysis of symmetry in quantum reservoir computing. When the encoding, the circuit and the readout all respect the symmetry of the data, the reservoir forecasts better: in noisy simulation, on IBM hardware and on real weather data.</p>
<div class="meta">with M. Poppel, T. Gabor, M. Zorn, C. Linnhoff-Popien and J. Stein · <a href="https://arxiv.org/abs/2607.01187">arXiv</a> · <a href="https://github.com/eybmits/qrc-symmetry">code</a></div>
</div>
<div class="feature-fig"><img src="/assets/figures/qrc-symmetry-ring.svg" alt="Figure from the paper: one sensor's readings over time on a ring of sensors" width="1272" height="930" loading="lazy"></div>
</article>
</section>
'''

RESEARCH = f'''<div class="item">
<a class="strong" href="https://arxiv.org/abs/2607.01187">Exploiting Symmetry in Quantum Reservoir Computing</a>
<div class="meta"><span class="award">Best Paper Award, IEEE QAI 2026, ranked #1 of all papers</span></div>
<div class="meta">with M. Poppel, T. Gabor, M. Zorn, C. Linnhoff-Popien and J. Stein · <a href="https://arxiv.org/abs/2607.01187">arXiv</a> · <a href="https://github.com/eybmits/qrc-symmetry">code</a></div>
</div>
<div class="item">
<a class="strong" href="https://arxiv.org/abs/2611.10252">Can One Hear the Size of a Clock?</a>
<div class="meta">with C. Linnhoff-Popien · submitted to PRL, 2026 · <a href="https://arxiv.org/abs/2611.10252">arXiv</a> · <a href="https://github.com/eybmits/can-one-hear-the-size-of-a-clock-code">code</a></div>
</div>
<div class="item">
<a class="strong" href="https://arxiv.org/abs/2612.10800">Sampling the Excess: Faster Quantum Algorithms for Pigeonhole Equal Subset Sum</a>
<div class="meta">with C. Linnhoff-Popien · preprint, 2026 · <a href="https://arxiv.org/abs/2612.10800">arXiv</a> · <a href="https://github.com/eybmits/pess-quantum">code</a></div>
</div>
<div class="more"><a href="/research/">All research</a> · all papers on <a href="{SCHOLAR}">Google Scholar</a> · all code on <a href="https://github.com/eybmits">GitHub</a></div>'''

PROJECT_DOCS = [  # shown as cards on /projects/
    {
        'name': '100x100 Pomodoro',
        'url': 'https://eybmits.github.io/pomodoro-100x100/#/',
        'code': 'https://github.com/eybmits/pomodoro-100x100',
        'kicker': 'Web app · React and TypeScript',
        'summary': ('Pick up to 100 skills and give each one 100 focused sessions, up to 10,000 in all. '
                    'A built-in 25/5 timer counts every session by itself, and each skill keeps its own notes. '
                    'Everything is saved in your browser, with no account.'),
        'open': 'Open the app',
        'shot': ('/assets/projects/pomodoro.webp', 1200, 800, 'The 100x100 Pomodoro app with its 25:00 timer'),
    },
    {
        'name': 'QRC learning platform',
        'url': 'https://eybmits.github.io/qrc-learning-platform/',
        'code': 'https://github.com/eybmits/qrc-learning-platform',
        'kicker': 'Learning platform · Next.js and TypeScript',
        'summary': ('A five-part path through quantum reservoir computing, written as long-form essays. '
                    'Review cards inside the essays feed a review hub that schedules them with spaced repetition, as in Anki.'),
        'open': 'Open the platform',
        'shot': ('/assets/projects/qrc-learning.webp', 1200, 760, 'The QRC learning platform: Introduction to quantum reservoir computing'),
    },
]

PROJECTS = '''<div><a href="https://eybmits.github.io/pomodoro-100x100/#/">100x100 Pomodoro</a> <span class="muted">— 100 focused sessions in each of 100 skills</span></div>
<a class="more" href="/projects/">All projects</a>'''

CONTACT = f'''<section id="contact" class="contact">
<div class="contact-text">
<h2>Get in touch</h2>
<p>I'm always open to a chat, whether it's about research, an idea or something you're curious about. Feel free to reach out.</p>
<div class="links top">
<a href="mailto:markus.baumann@campus.lmu.de">Email</a>
<a href="https://github.com/eybmits">GitHub</a>
<a href="{SCHOLAR}">Google Scholar</a>
<a href="https://www.ifi.lmu.de/mvs/de/team/kontaktseite/markus-baumann-eb504667.html">LMU</a>
</div>
</div>
</section>
'''



def load_posts():
    with open(os.path.join(CONTENT, 'posts.json')) as f:
        posts = json.load(f)
    for p in posts:
        p['date'] = datetime.fromisoformat(p['published'].replace('Z', '+00:00'))
        p['url'] = f"/posts/{p['date'].year}/{p['slug']}/"
        with open(os.path.join(CONTENT, 'posts', p['slug'] + '.html')) as f:
            p['body'] = f.read()
    posts.sort(key=lambda p: p['date'], reverse=True)
    return posts


def nice_date(d):
    return f"{d.day} {d.strftime('%b')} {d.year}"


def write(path, text):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, 'w') as f:
        f.write(text)


def css_version():
    """Short hash of the stylesheet, so browsers fetch it again whenever it changes."""
    import hashlib
    with open(os.path.join(ROOT, 'assets', 'site.css'), 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()[:10]


def page(title, description, path, main, og_image='/avatar.png', og_type='website', extra_head='', bar=True, wrap_cls=''):
    url = SITE + path
    full_title = NAME if title == NAME else f'{title} · {NAME}'
    links = []
    for label, href in NAV:
        here = path == href or (href == '/posts/' and path.startswith('/posts/'))
        links.append(f'<a href="{href}"' + (' aria-current="page"' if here else '') + f'>{label}</a>')
    back = '' if path == '/' else '<a class="back" href="/">← Home</a>\n'
    nav = f'''<header class="topnav">
{back}<nav aria-label="Main">{"".join(links)}</nav>
</header>
'''
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full_title)}</title>
<meta name="description" content="{e(description)}">
<meta name="author" content="{NAME}">
<link rel="canonical" href="{url}">
<link rel="icon" href="/favicon.ico?v=746273c6" sizes="48x48">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/icon-32.png?v=746273c6">
<link rel="apple-touch-icon" href="/apple-touch-icon.png?v=746273c6">
<link rel="manifest" href="/site.webmanifest">
<link rel="alternate" type="application/rss+xml" title="{NAME}" href="/rss.xml">
<link rel="preload" href="/assets/fonts/newsreader.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css?v={css_version()}">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{e(full_title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}{og_image}">
<meta name="twitter:card" content="summary">
{extra_head}</head>
<body>
{nav}<div class="wrap{(' ' + wrap_cls) if wrap_cls else ''}">
{main}
</div>
</body>
</html>
'''


def row(label, body, cls='', id=''):
    return f'''<section{f' id="{id}"' if id else ''} class="row{(' ' + cls) if cls else ''}">
<h2 class="label">{label}</h2>
<div class="body">
{body}
</div>
</section>
'''


def links_html():
    out = []
    for n, u in LINKS:
        rel = '' if u.startswith('mailto') else ' rel="me"'
        out.append(f'<a href="{e(u)}"{rel}>{n}</a>')
    return '\n'.join(out)


def load_latest():
    """The newest paper, saved by update_latest.py; None if never fetched."""
    path = os.path.join(CONTENT, 'latest.json')
    if not os.path.exists(path):
        return None
    with open(path) as f:
        return json.load(f)


def latest_html(lp, summary=True):
    d = datetime.fromisoformat(lp['date'])
    who = ('with ' + ', '.join(lp['coauthors'][:-1]) + (' and ' if len(lp['coauthors']) > 1 else '') + lp['coauthors'][-1]) if lp['coauthors'] else ''
    meta = ' · '.join(x for x in [f'New paper, {nice_date(d)}', who, lp.get('venue')] if x)
    out = f'''<div class="item">
<a class="strong" href="{e(lp["url"])}">{e(lp["title"])}</a>
<div class="meta">{e(meta)}</div>
</div>'''
    if summary and lp.get('summary'):
        out += f'\n<p>{lp["summary"]}</p>'  # already escaped by update_latest.py
    return out


def build_home(posts):
    writing = '\n'.join(
        f'<div class="line"><a href="{p["url"]}">{e(p["title"])}</a><span class="meta">{p["date"].year}</span></div>'
        for p in [p for p in posts if p['slug'] not in HOME_HIDDEN_POSTS][:5])
    person = {
        '@context': 'https://schema.org', '@type': 'Person', '@id': SITE + '/#person', 'name': NAME,
        'url': SITE + '/', 'image': SITE + '/avatar.png', 'jobTitle': 'Researcher',
        'affiliation': {'@type': 'Organization', 'name': 'LMU Munich / QAR-Lab'},
        'sameAs': [u for _, u in LINKS if not u.startswith('mailto')],
    }
    lp = load_latest()
    working = ''
    if lp:
        d = datetime.fromisoformat(lp['date'])
        working = (f'<div class="tl-meta">Working on <a href="{e(lp["url"])}">{e(lp["title"])}</a>'
                   f'<br>{nice_date(d)}</div>')
    prev = ''
    if PREVIOUSLY:
        prev = f'''<li class="tl-item">
<span class="tl-dot past" aria-hidden="true"></span>
<h2 class="tl-label">Previously</h2>
<div class="tl-past">{" · ".join(e(x) for x in PREVIOUSLY)}</div>
</li>'''
    now_html = f'''<ol class="timeline">
<li class="tl-item">
<span class="tl-dot live" aria-hidden="true"></span>
<h2 class="tl-label now">Now</h2>
<div class="tl-role">{e(ROLE)}</div>
{working}
</li>
{prev}
</ol>'''
    main = f'''<section class="intro">
<div class="intro-text">
<a class="portrait-link" href="https://github.com/eybmits" title="GitHub: eybmits"><img class="portrait" src="/assets/portrait.jpg" alt="Markus Baumann on GitHub" width="144" height="144"></a>
<h1>{NAME}</h1>
<p class="lede">{TAGLINE}</p>
<div class="links top">
{links_html()}
</div>
</div>
{now_html}
</section>
''' + SELECTED_WORK + row('Research', RESEARCH, 'spaced', 'research') \
      + row('Projects', PROJECTS, id='projects') \
      + row('Writing', writing + '\n<a class="more" href="/posts/">All writing</a>', id='writing') + CONTACT
    head = f'<script type="application/ld+json">{json.dumps(person)}</script>\n'
    write('index.html', page(NAME, DESCRIPTION, '/', main, extra_head=head, bar=False, wrap_cls='home'))


def build_posts_index(posts):
    years = {}
    for p in posts:
        years.setdefault(p['date'].year, []).append(p)
    rows = ''
    for y in sorted(years, reverse=True):
        items = '\n'.join(f'''<div class="entry">
<div class="line"><a class="strong" href="{p["url"]}">{e(p["title"])}</a><span class="meta">{p["date"].day} {p["date"].strftime("%b")}</span></div>
<p class="meta">{e(p["description"])}</p>
</div>''' for p in years[y])
        rows += row(str(y), items)
    main = f'''<header class="row hero small">
<div class="label"></div>
<div class="body"><h1>Writing</h1><p class="lede">Everything I have written here, newest first. <a href="/rss.xml">RSS</a></p></div>
</header>
''' + rows
    write('posts/index.html', page('Writing', 'All writing by Markus Baumann.', '/posts/', main))


def build_post(p, posts):
    meta = [f'<time datetime="{p["published"]}">{nice_date(p["date"])}</time>']
    if p.get('minutes'):
        meta.append(f'{p["minutes"]} min read')
    if p.get('updated'):
        u = datetime.fromisoformat(p['updated'].replace('Z', '+00:00'))
        meta.append(f'Updated {nice_date(u)}')
    main = f'''<article class="row post">
<div class="label">{'<br>'.join(meta)}</div>
<div class="body">
<h1>{e(p["title"])}</h1>
{f'<p class="lede">{e(p["description"])}</p>' + chr(10) if p.get('lede', True) else ''}<div class="prose">
{p["body"]}</div>
<nav class="pager"><a href="/posts/">← All writing</a></nav>
</div>
</article>
'''
    og = p['url'] + 'index.png' if os.path.exists(os.path.join(ROOT, p['url'].strip('/'), 'index.png')) else '/avatar.png'
    write(p['url'].strip('/') + '/index.html', page(p['title'], p['description'], p['url'], main, og_image=og, og_type='article'))


def build_about():
    with open(os.path.join(CONTENT, 'about.html')) as f:
        body = f.read()
    lp = load_latest()
    if lp:
        body = body.replace('<!--LATEST-->', latest_html(lp))
    main = f'''<header class="row hero small">
<div class="label"><a class="portrait-link" href="https://github.com/eybmits" title="GitHub: eybmits"><img class="portrait" src="/assets/me.jpg" alt="Markus Baumann on GitHub" width="136" height="136"></a></div>
<div class="body"><h1>About</h1></div>
</header>
''' + body
    write('about/index.html', page('About', DESCRIPTION, '/about/', main))


def hero(title, lede):
    return f'''<header class="row hero small">
<div class="label"></div>
<div class="body"><h1>{title}</h1><p class="lede">{lede}</p></div>
</header>
'''


# ---- Research data (build/content/papers.json, copied from Google Scholar) ----
ME = 'M. Baumann'


def load_content_json(name):
    with open(os.path.join(CONTENT, name)) as f:
        return json.load(f)


def authors_html(names):
    out = [f'<span class="self">{e(n)}</span>' if n == ME else e(n) for n in names]
    return out[0] if len(out) == 1 else ', '.join(out[:-1]) + ' and ' + out[-1]


def paper_url(p):
    links = p['links']
    return links.get('arxiv') or links.get('paper') or links.get('code')


def cites_text(p):
    n = p['citations']
    return f"{n}{'*' if p.get('cites_other_version') else ''}"


def paper_meta(p):
    links = p['links']
    parts = [authors_html(p['authors'])]
    parts += [f'<a href="{e(links[k])}">{label}</a>' for k, label in (('arxiv', 'arXiv'), ('paper', 'paper'), ('code', 'code')) if links.get(k)]
    if p['citations']:
        parts.append(f'cited by {cites_text(p)}')
    return ' \u00b7 '.join(parts)


def paper_kicker(p):
    if p['status'] in ('preprint', 'submitted'):
        d = datetime.fromisoformat(p['date'])
        return f"{p['venue']} \u00b7 {d.strftime('%b')} {d.year}"
    return p['venue']


def paper_card(p):
    fig = p.get('figure')
    award = f'<div class="award">{e(p["award"])}</div>\n' if p['award'] else ''
    figure = (f'<a class="feature-fig" href="{fig["src"]}" title="Open the figure"><img src="{fig["src"]}" alt="{e(fig["alt"])}" '
              f'width="{fig["w"]}" height="{fig["h"]}" loading="lazy"></a>\n') if fig else ''
    return f'''<article class="feature paper{'' if fig else ' nofig'}" id="{p['id']}">
<div class="feature-text">
<div class="kicker">{e(paper_kicker(p))}</div>
<h3><a href="{e(paper_url(p))}">{e(p['title'])}</a></h3>
{award}<p>{p['summary']}</p>
<div class="meta">{paper_meta(p)}</div>
</div>
{figure}</article>'''


def glance(items):
    return '<div class="glance">' + ''.join(f'<div><b>{v}</b><span>{e(l)}</span></div>' for v, l in items) + '</div>'


def build_research():
    papers = load_content_json('papers.json')
    sch = load_content_json('scholar.json')
    first = [p for p in papers if p['authors'][0] == ME]
    co = [p for p in papers if p['authors'][0] != ME]
    as_of = nice_date(datetime.fromisoformat(sch['as_of']))
    rows = row('At a glance', glance([(len(papers), 'papers'), (sch['citations'], 'citations'), (sch['h_index'], 'h-index'),
                                      (len(first), 'as first author')])
               + f'\n<div class="more"><a href="/stats/">All stats</a> \u00b7 citations from <a href="{SCHOLAR}" rel="me">Google Scholar</a>, {as_of}</div>')
    # A paper newer than this list (update_latest.py finds it) still shows up.
    lp = load_latest()
    ids = {p['links'].get('arxiv', '').rsplit('/', 1)[-1] for p in papers} - {''}
    titles = {p['title'].lower() for p in papers}
    if lp and lp.get('url', '').rsplit('/', 1)[-1] not in ids and lp['title'].lower() not in titles:
        rows += row('Newest', latest_html(lp))
    rows += row('First author', '<div class="cards">\n' + '\n'.join(paper_card(p) for p in first) + '\n</div>')
    note = '\n<p class="note">* Google Scholar may count citations of another version of the paper.</p>' if any(p.get('cites_other_version') for p in co) else ''
    rows += row('Co-author', '<div class="cards">\n' + '\n'.join(paper_card(p) for p in co) + '\n</div>' + note)
    rows += row('Everything', f'''<p>Every result comes with its code and data. The current list of papers is on <a href="{SCHOLAR}" rel="me">Google Scholar</a>, and all code and reproduction packages are on <a href="https://github.com/eybmits" rel="me">GitHub</a>.</p>''', 'last')
    main = hero('Research', 'All my papers in quantum computation and quantum information, each with a short summary and links to the paper and its code.') + rows
    write('research/index.html', page('Research', 'All papers by Markus Baumann in quantum computation and quantum information, with summaries, code and data.',
                                      '/research/', main, wrap_cls='wide'))


def project_card(pr):
    src, w, h, alt = pr['shot']
    return f'''<article class="feature project">
<div class="feature-text">
<div class="kicker">{e(pr['kicker'])}</div>
<h3><a href="{e(pr['url'])}">{e(pr['name'])}</a></h3>
<p>{e(pr['summary'])}</p>
<div class="meta"><a href="{e(pr['url'])}">{e(pr['open'])}</a> \u00b7 <a href="{e(pr['code'])}">Code on GitHub</a></div>
</div>
<div class="feature-fig"><img src="{src}" alt="{e(alt)}" width="{w}" height="{h}" loading="lazy"></div>
</article>'''


def build_projects():
    cards = '\n'.join(project_card(pr) for pr in PROJECT_DOCS)
    main = hero('Projects', 'Real-world projects I\u2019ve built, documented here: what each one does, how it works and where to find the code.') \
        + row('Apps', f'<div class="cards">\n{cards}\n</div>', 'last')
    write('projects/index.html', page('Projects', 'Real-world projects by Markus Baumann, documented with screenshots and code.',
                                      '/projects/', main, wrap_cls='wide'))


# ---- Stats page: HTML/CSS charts, each with a hover/focus tooltip and a table view ----
SERIES = [('First author', '#257de0'), ('Co-author', '#f47230')]  # categorical slots 1 and 2


def hbars(rows, vmax, ticks):
    """Ranked horizontal bars. rows: (name, value, href, tip value, tip label); only the top bar is labelled."""
    out = []
    for i, (name, v, href, tip_v, tip_l) in enumerate(rows):
        nm = f'<a href="{e(href)}">{e(name)}</a>' if href else e(name)
        end = f'<span class="v">{e(tip_v.split(" ")[0])}</span>' if i == 0 else ''
        out.append(f'<div class="hbar" tabindex="0" data-v="{e(tip_v)}" data-l="{e(tip_l)}" aria-label="{e(tip_l)}: {e(tip_v)}">'
                   f'<span class="name">{nm}</span><span class="track"><span class="fill" style="--f:{v / vmax:.4f}"></span>{end}</span></div>')
    grid = ''.join(f'<span class="gl" style="--f:{t / vmax:.4f}"></span>' for t in ticks)
    axis = ''.join(f'<span style="--f:{t / vmax:.4f}">{t}</span>' for t in ticks)
    return f'<div class="hbars"><div class="plot">{grid}{"".join(out)}</div><div class="axis" aria-hidden="true">{axis}</div></div>'


def stacked_cols(cols, vmax, ticks):
    """Stacked columns. cols: (label, [value per SERIES]); only the last column's total is labelled."""
    out, xs = [], []
    for i, (label, vals) in enumerate(cols):
        total = sum(vals)
        segs = ''.join(f'<span class="seg" style="--f:{v / vmax:.4f};background:{c}"></span>'
                       for (n, c), v in reversed(list(zip(SERIES, vals))) if v)
        top = f'<b class="v">{total}</b>' if i == len(cols) - 1 else ''
        rows_attr = ';'.join(f'{c}|{n}|{v}' for (n, c), v in zip(SERIES, vals))
        words = ', '.join(f'{v} {n.lower()}' for (n, c), v in zip(SERIES, vals))
        papers = f'{total} paper' + ('' if total == 1 else 's')
        out.append(f'<div class="col" tabindex="0" data-v="{papers}" data-l="{e(label)}" data-rows="{e(rows_attr)}" '
                   f'aria-label="{e(label)}: {papers} ({words})"><span class="stack">{top}{segs}</span></div>')
        xs.append(f'<span>{e(label)}</span>')
    grid = ''.join(f'<span class="gl" style="--f:{t / vmax:.4f}"><i>{t}</i></span>' for t in ticks)
    legend = ''.join(f'<span><i style="background:{c}"></i>{e(n)}</span>' for n, c in SERIES)
    return (f'<div class="legend">{legend}</div><div class="cols"><div class="cplot">{grid}{"".join(out)}</div>'
            f'<div class="xaxis" aria-hidden="true">{"".join(xs)}</div></div>')


def table_view(head, rows):
    num = ' class="n"'
    th = ''.join(f'<th scope="col"{num if i else ""}>{e(h)}</th>' for i, h in enumerate(head))
    trs = ''.join('<tr>' + ''.join(f'<td{num if i else ""}>{c}</td>' for i, c in enumerate(r)) + '</tr>' for r in rows)
    return f'<details class="tv"><summary>Show as table</summary><table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></details>'


def chart(title, sub, body, note, table):
    note = f'<p class="note">{note}</p>\n' if note else ''
    return f'''<figure class="chart">
<figcaption><h3>{title}</h3><p class="sub">{sub}</p></figcaption>
{body}
{note}{table}
</figure>'''


TOOLTIP_JS = '''<div class="tip" role="tooltip" hidden></div>
<script>
(() => {
  const tip = document.querySelector('.tip');
  const show = (el, x, y) => {
    tip.replaceChildren();
    const v = document.createElement('strong');
    v.textContent = el.dataset.v;
    tip.append(v);
    if (el.dataset.l) { const l = document.createElement('span'); l.textContent = el.dataset.l; tip.append(l); }
    for (const r of (el.dataset.rows || '').split(';').filter(Boolean)) {
      const [color, name, val] = r.split('|');
      const row = document.createElement('span'); row.className = 'tr';
      const key = document.createElement('i'); key.style.background = color;
      const num = document.createElement('b'); num.textContent = val;
      row.append(key, document.createTextNode(name + ' '), num);
      tip.append(row);
    }
    tip.hidden = false;
    const r = tip.getBoundingClientRect();
    let left = x + 14, top = y + 14;
    if (left + r.width > innerWidth - 8) left = x - r.width - 14;
    if (top + r.height > innerHeight - 8) top = y - r.height - 14;
    tip.style.left = Math.max(8, left) + 'px';
    tip.style.top = Math.max(8, top) + 'px';
  };
  const hide = () => { tip.hidden = true; };
  for (const el of document.querySelectorAll('[data-v]')) {
    el.addEventListener('pointermove', ev => show(el, ev.clientX, ev.clientY));
    el.addEventListener('pointerleave', hide);
    el.addEventListener('focus', () => { const b = el.getBoundingClientRect(); show(el, b.left + Math.min(b.width, 240) / 2, b.top + b.height / 2); });
    el.addEventListener('blur', hide);
  }
})();
</script>'''


def build_stats():
    papers = load_content_json('papers.json')
    sch = load_content_json('scholar.json')
    as_of = nice_date(datetime.fromisoformat(sch['as_of']))
    first = [p for p in papers if p['authors'][0] == ME]
    peer = [p for p in papers if p['status'] in ('accepted', 'published')]
    coauthors = {}
    for p in papers:
        for a in p['authors']:
            if a != ME:
                coauthors[a] = coauthors.get(a, 0) + 1

    def ceil_to(v, step):
        return -(-v // step) * step

    # Citations per paper (only cited papers; ranked)
    cited = sorted([p for p in papers if p['citations']], key=lambda p: p['date'], reverse=True)
    cited.sort(key=lambda p: -p['citations'])  # most cited first, newest first among equals
    cmax = max(p['citations'] for p in cited)
    c_rows = [(p['short'], p['citations'], f"/research/#{p['id']}",
               f"{cites_text(p)} citation{'' if p['citations'] == 1 else 's'}", p['title']) for p in cited]
    uncited = len(papers) - len(cited)
    c_chart = chart('Citations per paper', f'{len(cited)} papers with at least one citation',
                    hbars(c_rows, cmax, list(range(0, cmax + 1))),
                    f'{uncited} more papers have no citations yet. * Google Scholar may count citations of another version.',
                    table_view(['Paper', 'Citations'], [[e(p['title']), cites_text(p)] for p in cited]))

    # arXiv preprints per quarter, first author vs co-author
    on_arxiv = [p for p in papers if p['links'].get('arxiv')]
    q_of = lambda p: (int(p['date'][:4]), (int(p['date'][5:7]) - 1) // 3 + 1)
    qs = sorted({q_of(p) for p in on_arxiv})
    quarters, (y, q) = [], qs[0]
    while (y, q) <= qs[-1]:
        quarters.append((y, q))
        y, q = (y, q + 1) if q < 4 else (y + 1, 1)
    cols = []
    for yq in quarters:
        ps = [p for p in on_arxiv if q_of(p) == yq]
        cols.append((f'Q{yq[1]} {yq[0]}', [sum(p['authors'][0] == ME for p in ps), sum(p['authors'][0] != ME for p in ps)]))
    qmax = ceil_to(max(sum(v) for _, v in cols), 2)
    q_chart = chart('New papers per quarter', 'By the date each paper first appeared on arXiv',
                    stacked_cols(cols, qmax, list(range(0, qmax + 1, 2))),
                    f'{len(papers) - len(on_arxiv)} papers are not on arXiv and are left out.',
                    table_view(['Quarter', 'First author', 'Co-author', 'Total'], [[e(l), v[0], v[1], sum(v)] for l, v in cols]))

    # Where the papers appeared
    groups = {}
    for p in papers:
        groups[p['group']] = groups.get(p['group'], 0) + 1
    g_sorted = sorted(groups.items(), key=lambda kv: (-kv[1], kv[0]))
    gmax = ceil_to(g_sorted[0][1], 2)
    g_rows = [(g, n, None, f"{n} paper{'' if n == 1 else 's'}", g) for g, n in g_sorted]
    g_chart = chart('Where the papers appeared', f'{len(peer)} of {len(papers)} accepted or published, the rest on arXiv',
                    hbars(g_rows, gmax, list(range(0, gmax + 1, 2))), '',
                    table_view(['Venue', 'Papers'], [[e(g), n] for g, n in g_sorted]))

    # Most frequent co-authors
    top = sorted(coauthors.items(), key=lambda kv: (-kv[1], kv[0].split(' ')[-1]))[:10]
    amax = ceil_to(top[0][1], 5)
    a_rows = [(a, n, None, f"{n} joint paper{'' if n == 1 else 's'}", a) for a, n in top]
    a_chart = chart('Most frequent co-authors', f'{len(coauthors)} co-authors in all; the top 10 by joint papers',
                    hbars(a_rows, amax, list(range(0, amax + 1, 5))),
                    f'{len(coauthors) - len(top)} more co-authors share one or two papers.',
                    table_view(['Co-author', 'Joint papers'], [[e(a), n] for a, n in sorted(coauthors.items(), key=lambda kv: (-kv[1], kv[0].split(' ')[-1]))]))

    rows = row('Google Scholar', glance([(sch['citations'], 'citations'), (sch['h_index'], 'h-index'), (sch['i10_index'], 'i10-index')])
               + f'\n<div class="more">From <a href="{SCHOLAR}" rel="me">Google Scholar</a>, {as_of}</div>')
    rows += row('Papers', glance([(len(papers), 'papers'), (len(first), 'as first author'), (len(peer), 'accepted or published'),
                                  (len(coauthors), 'co-authors')]) + '\n<div class="more"><a href="/research/">All papers</a></div>')
    rows += row('Citations', c_chart)
    rows += row('Over time', q_chart)
    rows += row('Venues', g_chart)
    rows += row('Co-authors', a_chart, 'last')
    main = hero('Stats', 'My papers and citations at a glance. Citation counts come from Google Scholar.') + rows + TOOLTIP_JS
    write('stats/index.html', page('Stats', 'Papers and citations of Markus Baumann at a glance.', '/stats/', main, wrap_cls='wide'))


def build_404():
    main = '''<header class="row hero small">
<div class="label"></div>
<div class="body"><h1>Page not found</h1><p class="lede">This page does not exist. Try <a href="/posts/">all writing</a> or go <a href="/">home</a>.</p></div>
</header>
'''
    write('404.html', page('Not found', 'Page not found.', '/404.html', main))


REDIRECT = '''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Moved</title>
<link rel="canonical" href="{to}"><meta name="robots" content="noindex">
<meta http-equiv="refresh" content="0; url={to}"></head>
<body><p>This page moved to <a href="{to}">{to}</a>.</p></body></html>
'''


def build_redirects():
    """Old URLs (archives, search, tag pages) now point at the writing index."""
    targets = ['archives/index.html', 'search/index.html', 'tags/index.html']
    tags_dir = os.path.join(ROOT, 'tags')
    if os.path.isdir(tags_dir):
        targets += [f'tags/{t}/index.html' for t in os.listdir(tags_dir) if os.path.isdir(os.path.join(tags_dir, t))]
    targets += [f'posts/{slug}/index.html' for slug in REMOVED_POSTS]
    for t in targets:
        write(t, REDIRECT.format(to='/posts/'))


def build_feeds(posts):
    now = max(p['date'] for p in posts)  # stable: rebuilds without new posts change nothing
    items = ''.join(f'''<item><title>{e(p["title"])}</title><link>{SITE}{p["url"]}</link><guid>{RSS_ID_BASE}{p["url"]}</guid><description>{e(p["description"])}</description><pubDate>{format_datetime(p["date"])}</pubDate></item>'''
                    for p in posts)
    write('rss.xml', f'''<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>{NAME}</title><description>{e(DESCRIPTION)}</description><link>{SITE}/</link><lastBuildDate>{format_datetime(now)}</lastBuildDate>{items}</channel></rss>
''')
    urls = ['/', '/research/', '/projects/', '/stats/', '/about/', '/posts/'] + [p['url'] for p in posts]
    write('sitemap-0.xml', '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
          + ''.join(f'<url><loc>{SITE}{u}</loc></url>' for u in urls) + '</urlset>\n')
    md = '# All Posts\n\n' + ''.join(f'- {nice_date(p["date"])}: [{p["title"]}]({p["url"]})\n' for p in posts) + '\n---\n\n[Back to Home](/index.md)\n'
    write('posts.md', md)


def main():
    posts = load_posts()
    build_home(posts)
    build_posts_index(posts)
    for p in posts:
        build_post(p, posts)
    build_about()
    build_research()
    build_projects()
    build_stats()
    build_404()
    build_redirects()
    build_feeds(posts)
    print(f'built home, research, projects, stats, about, writing index, {len(posts)} posts, 404, redirects, rss, sitemap')


if __name__ == '__main__':
    main()
