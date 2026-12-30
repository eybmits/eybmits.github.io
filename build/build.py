#!/usr/bin/env python3
"""Generate the personal site from build/content.

Usage:  python3 build/build.py

Content lives in build/content/:
  posts.json          one entry per post (slug, title, description, published, ...);
                      "lede": false keeps the description off the post page itself
  posts/<slug>.html   the post body as HTML
  projects/<slug>.html  optional project notes linked from PROJECT_DOCS
  about.html          the About page body as HTML
To add a post: write posts/<slug>.html, add its entry to posts.json, run this script.
Everything the script writes is plain static HTML; no other tooling is needed.
"""
import html
import json
import os
from datetime import datetime, timezone
from email.utils import format_datetime
from pathlib import Path

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT = os.path.join(ROOT, 'build', 'content')
# Inline the listeners so they are registered before the browser reveals the page.
TRANSITIONS = (Path(ROOT) / 'build' / 'transitions.js').read_text(encoding='utf-8')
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
REMOVED_POSTS = ['2026/what-2073-reddit-brain-fog-threads-reveal', '2026/longevity-logbook', '2026/brainfog-decision-tree-mvp', '2026/current-stack-and-workflow', '2026/how-i-build-products', '2026/welcome-to-my-new-site']

# Posts moved to Projects; their old URLs forward directly to the new project page.
MOVED_POSTS = {
    '2026/the-emptiest-spot-in-germany': '/projects/the-emptiest-spot-in-germany/',
    '2026/speedrunning-germany': '/projects/speedrunning-germany/',
}

# Entries per homepage section. Research pins one paper before the other recent papers.
HOME_COUNT = 3
HOME_PINNED_PAPER = 'clock'

# Top bar, the same on every page.
NAV = [('Projects', '/projects/'), ('Research', '/research/'), ('Writing', '/posts/'), ('About', '/about/')]

ROLE = 'PhD student in quantum computing at LMU Munich'
PREVIOUSLY = []  # e.g. ['Role A', 'Role B']; shown under the Now entry when not empty

e = html.escape

# ---- Homepage blocks ------------------------------------------------------
SCHOLAR = 'https://scholar.google.com/citations?hl=en&amp;user=gjjgrw0AAAAJ'
OPENALEX = 'https://openalex.org/authors/A5120324750'

SELECTED_WORK = f'''<section id="work" class="selected">
<div class="selected-head">
<h2>Selected work</h2>
</div>
<article class="feature">
<div class="feature-text">
<div class="kicker">Paper · IEEE QAI 2026</div>
<h3><a href="https://arxiv.org/abs/2607.01187">Exploiting Symmetry in Quantum Reservoir Computing</a></h3>
<div class="award">
<svg aria-hidden="true" width="17" height="19" viewBox="0 0 18 20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round">
<path d="M5 11 3 19l6-3 6 3-2-8"/>
<circle cx="9" cy="7" r="6" fill="var(--gold-bg)"/>
<path d="m9 3.2 1.1 2.4 2.7.3-2 1.9.5 2.6L9 9.1l-2.3 1.3.5-2.6-2-1.9 2.7-.3Z" fill="currentColor" stroke="none"/>
</svg>
<span>Best Paper Award · 1st&nbsp;Place</span>
</div>
<p>An analysis of symmetry in quantum reservoir computing. When the encoding, the circuit and the readout all respect the symmetry of the data, the reservoir forecasts better: in noisy simulation, on IBM hardware and on real weather data.</p>
<div class="meta">with M. Poppel, T. Gabor, M. Zorn, C. Linnhoff-Popien and J. Stein · <a href="https://arxiv.org/abs/2607.01187">arXiv</a> · <a href="https://github.com/eybmits/qrc-symmetry">code</a></div>
</div>
<div class="feature-fig"><img src="/assets/figures/qrc-symmetry-ring.svg" alt="Figure from the paper: one sensor's readings over time on a ring of sensors" width="1272" height="930" loading="lazy"></div>
</article>
</section>
'''

PROJECT_DOCS = [  # cards on /projects/, newest first; the newest three also on the homepage
    {
        'name': 'QRC learning platform',
        'date': '2026-12-30',
        'tagline': 'A five-part interactive book on quantum reservoir computing, with live physics animations and spaced repetition',
        'url': 'https://eybmits.github.io/qrc-learning-platform/',
        'code': 'https://github.com/eybmits/qrc-learning-platform',
        'kicker': 'Learning platform · JavaScript and HTML5 Canvas',
        'summary': ('A five-part interactive path through quantum reservoir computing, rebuilt as short essays '
                    'with six live physics animations—from a 3D Bloch sphere and a 3-qubit QELM-vs-QRC simulator '
                    'to hardware pulse propagation and finite-shot sampling. Seventy review cards inside the essays '
                    'feed a spaced-repetition deck saved in your browser.'),
        'open': 'Open the platform',
        'shot': ('/assets/projects/qrc-learning.webp', 1200, 760, 'The QRC learning platform: Introduction to quantum reservoir computing with an interactive 5-qubit reservoir animation'),
    },
    {
        'name': 'The Most Average Town in Germany',
        'date': '2026-12-29',
        'tagline': 'Which of Germany\u2019s 10,625 towns sits closest to the national average\u2014and what is there when you go?',
        'lede': 'Which of Germany\u2019s 10,625 municipalities sits closest to the national average in age, size, weather, and election results\u2014and what is there when you go?',
        'url': '/projects/the-most-average-town-in-germany/',
        'kicker': 'Data atlas · Python, Canvas and Leaflet',
        'summary': ('We merged four official German datasets across all 10,625 municipalities—Zensus 2022 age, '
                    'Destatis population and area, DWD 1991–2020 climate grids, and 2025 federal election results '
                    'with mail-in reallocation—to find Germany\u2019s most average town and inspect it on the ground.'),
        'open': 'Explore the atlas',
        'shot': ('/assets/projects/most-average-town.webp', 1200, 800, 'Map of Germany showing all 10,625 municipalities scored by averageness with Bad Schwalbach ranked #1'),
    },
    {
        'name': 'The Emptiest Spot in Germany',
        'date': '2026-12-29',
        'tagline': 'Finding the point furthest from everything on a map\u2014and driving there',
        'lede': 'Which point in Germany is furthest from everything drawn on a map\u2014and where can you actually drive to take a photo?',
        'url': '/projects/the-emptiest-spot-in-germany/',
        'kicker': 'Geospatial analysis · C99, Python and Leaflet',
        'summary': ('We rasterized 21.5 million OpenStreetMap nodes and 65.7 million ways onto an exact 25 m grid '
                    'covering all 357,167 km² of Germany, solved every top void to 1 cm precision, cross-checked '
                    'official BKG maps and satellite imagery, and mapped the legal driving routes to photograph them.'),
        'open': 'Explore the atlas',
        'shot': ('/assets/projects/emptiest-spot.webp', 1200, 800, 'Germany 25-meter emptiness heatmap with a kissing-circle inset of Oschersleben on official BKG and satellite maps'),
    },
    {
        'name': 'Speedrunning Germany: Train vs. Car',
        'date': '2026-12-28',
        'tagline': 'Visiting all 16 German state capitals by Autobahn vs. Deutsche Bahn',
        'lede': 'Visiting all 16 German state capitals: real Deutsche Bahn delays vs. the Autobahn, and the optimal route and strategy for each.',
        'url': '/projects/speedrunning-germany/',
        'kicker': 'Routing & simulation · C99, Python and Leaflet',
        'summary': ('Visiting all 16 German state capitals in one continuous run: exact timetable optimization '
                    'over real Deutsche Bahn delay data versus the optimal Autobahn loop with live roadworks, '
                    'plus interactive route replays and strategy breakdowns.'),
        'open': 'Explore the speedrun',
        'shot': ('/assets/projects/speedrunning-germany.webp', 1200, 800, 'Map of Germany comparing the 28.4-hour Autobahn loop and 41.0-hour Deutsche Bahn rail route through all 16 state capitals'),
    },
    {
        'name': 'Paper Arena',
        'date': '2026-12',
        'tagline': 'Compare a research draft with 99 ICML papers',
        'replay': 'arena-replay.html',
        'url': '/projects/paper-arena/',
        'kicker': 'Research service · Python and JavaScript',
        'summary': ('I built Paper Arena to help researchers find the strongest machine learning papers and '
                    'compare their own drafts with 99 ICML papers. One AI judge answers the same question in every match. '
                    'Replay two simulated runs to see why two drafts with six wins each finished 64 places apart.'),
        'open': 'Explore Paper Arena',
        'status': 'Private prototype',
        'shot': ('/assets/projects/paper-arena.webp', 4968, 2898, 'Paper Arena comparing two fictional weather forecasting papers in match seven of twelve'),
        'thumbnail': ('/assets/projects/paper-arena-preview.webp', 1656, 966),
    },
    {
        'name': 'Fernweh',
        'date': '2026-12',
        'tagline': 'A road-trip atlas of Germany\u2019s 10,000 best places',
        'url': 'https://eybmits.github.io/fernweh-germany/',
        'code': 'https://github.com/eybmits/fernweh-germany',
        'kicker': 'Web app \u00b7 React, TypeScript and Leaflet',
        'summary': ('A road-trip and date atlas of Germany\u2019s 10,000 best places, from castles and lakes to viewpoints, '
                    'gorges and spas, across all 16 states. Live Google ratings put the places rated 4.5 stars and up first. '
                    'Pick an area by radius or by drawing it, swipe through photos, and open the spots you save in Google Maps '
                    'as one driving route.'),
        'open': 'Open the atlas',
        'shot': ('/assets/projects/fernweh.webp', 1200, 800, 'The Fernweh atlas, with a photo of Schloss Neuschwanstein'),
    },
    {
        'name': '100x100 Pomodoro',
        'date': '2026-03',  # when the project started; the homepage shows the newest three
        'tagline': '100 focused sessions in each of 100 skills',
        'url': 'https://eybmits.github.io/pomodoro-100x100/#/',
        'code': 'https://github.com/eybmits/pomodoro-100x100',
        'kicker': 'Web app · React and TypeScript',
        'summary': ('Pick up to 100 skills and give each one 100 focused sessions, up to 10,000 in all. '
                    'A built-in 25/5 timer counts every session by itself, and each skill keeps its own notes. '
                    'Everything is saved in your browser, with no account.'),
        'open': 'Open the app',
        'shot': ('/assets/projects/pomodoro.webp', 1200, 800, 'The 100x100 Pomodoro app with its 25:00 timer'),
    },
]

CONTACT = '''<section id="contact" class="contact">
<div class="contact-text">
<h2>Get in touch</h2>
<p>I'm always open to a chat, whether it's about research, an idea or something you're curious about. Feel free to reach out.</p>
<div class="links top">
<a href="mailto:markus.baumann@campus.lmu.de">Email</a>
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


def asset_version(filename='site.css'):
    """Short content hash so browsers fetch a new copy when an asset changes."""
    import hashlib
    with open(os.path.join(ROOT, 'assets', filename), 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()[:10]


def page(title, description, path, main, og_image='/avatar.png', og_type='website', extra_head='', bar=True, wrap_cls=''):
    url = SITE + path
    full_title = NAME if title == NAME else f'{title} · {NAME}'
    links = []
    for label, href in NAV:
        here = path == href or (href in ('/posts/', '/projects/') and path.startswith(href))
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
<meta name="color-scheme" content="only light">
<meta name="theme-color" content="#ffffff">
<meta name="format-detection" content="telephone=no">
<title>{e(full_title)}</title>
<meta name="description" content="{e(description)}">
<meta name="author" content="{NAME}">
<link rel="canonical" href="{url}">
<link rel="icon" href="/favicon.ico?v=746273c6" sizes="48x48">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/icon-32.png?v=746273c6">
<link rel="apple-touch-icon" href="/apple-touch-icon.png?v=b8cd889c">
<link rel="manifest" href="/site.webmanifest">
<link rel="alternate" type="application/rss+xml" title="{NAME}" href="/rss.xml">
<link rel="preload" href="/assets/fonts/newsreader.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css?v={asset_version()}">
<script>{TRANSITIONS}</script>
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{e(full_title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}{og_image}">
<meta name="twitter:card" content="summary">
{extra_head}</head>
<body id="top" data-section="{path.strip('/').split('/')[0] or 'home'}">
{nav}<div class="wrap{(' ' + wrap_cls) if wrap_cls else ''}">
{main}
<footer class="endnote">
<a href="#top">Back to top ↑</a>
</footer>
</div>
</body>
</html>
'''


def row(label, body, cls='', id=''):
    heading = f'<h2 class="label">{label}</h2>' if label else '<div class="label"></div>'
    return f'''<section{f' id="{id}"' if id else ''} class="row{(' ' + cls) if cls else ''}">
{heading}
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


def latest_byline(lp):
    who = ('with ' + ', '.join(lp['coauthors'][:-1]) + (' and ' if len(lp['coauthors']) > 1 else '') + lp['coauthors'][-1]) if lp['coauthors'] else ''
    return ' · '.join(x for x in (who, lp.get('venue')) if x)


def latest_html(lp):
    d = datetime.fromisoformat(lp['date'])
    meta = ' · '.join(filter(None, (f'New paper, {nice_date(d)}', latest_byline(lp))))
    out = f'''<div class="item">
<a class="strong" href="{e(lp["url"])}">{e(lp["title"])}</a>
<div class="meta">{e(meta)}</div>
</div>'''
    if lp.get('summary'):
        out += f'\n<p>{lp["summary"]}</p>'  # already escaped by update_latest.py
    return out


def home_status(p):
    when = datetime.fromisoformat(p['date']).strftime('%b %Y')
    if p['status'] == 'preprint':
        return f'preprint, {when}'
    if p['status'] == 'submitted':
        return f"{p['venue'][0].lower()}{p['venue'][1:]}, {when}"
    return p['venue']


def home_item(url, title, meta_html, award=''):
    award_html = f'\n<div class="meta"><span class="award">{e(award)}</span></div>' if award else ''
    return f'''<div class="item">
<a class="strong" href="{e(url)}">{e(title)}</a>{award_html}
<div class="meta">{meta_html}</div>
</div>'''


def home_paper(p):
    others = [a for a in p['authors'] if a != ME]
    who = ('with ' + (', '.join(others[:-1]) + ' and ' if len(others) > 1 else '') + others[-1]) if others else ''
    links = p['links']
    meta = [e(x) for x in (who, home_status(p)) if x]
    meta += [f'<a href="{e(links[k])}">{label}</a>' for k, label in (('arxiv', 'arXiv'), ('paper', 'paper'), ('code', 'code')) if links.get(k)]
    return home_item(paper_url(p), p['title'], ' · '.join(meta), p['award'])


def home_research():
    papers = sorted(load_content_json('papers.json'),
                    key=lambda p: (p['id'] == HOME_PINNED_PAPER, p['date']), reverse=True)
    items = [home_paper(p) for p in papers[:HOME_COUNT]]
    return '\n'.join(items) + '\n<a class="more" href="/research/">All research</a>'


def home_projects():
    newest = sorted(PROJECT_DOCS, key=lambda pr: pr['date'], reverse=True)[:HOME_COUNT]
    items = [home_item(pr['url'], pr['name'], e(pr['tagline'])) for pr in newest]
    return '\n'.join(items) + '\n<a class="more" href="/projects/">All projects</a>'


# Short homepage copy for these specific entries. Newer work falls back to its own metadata.
NOW_COPY = {
    'https://doi.org/10.5281/zenodo.25527633': (
        'Training quantum circuits', 'Which changes help a quantum circuit start learning again?'),
    '/projects/the-most-average-town-in-germany/': (
        'Germany’s most average town', 'I compared 10,625 towns by age, size, weather and election results.'),
    '/posts/2026/lying-with-the-chess-clock/': (
        'Lying With the Chess Clock', 'Can playing instantly in a bad position make your opponent blunder?'),
}


def now_branch(label, url, title, summary):
    title, summary = NOW_COPY.get(url, (title, summary))
    return f'''<details class="branch {label.lower()}" name="current-work"{' open' if label == 'Research' else ''}>
<summary><span class="topic">{label}</span><span class="subject">{e(title)}</span></summary>
<a class="detail" href="{e(url)}">{e(summary)} <span aria-hidden="true">↗</span></a>
</details>'''


def home_now(posts):
    branches = []
    paper = load_latest()
    if paper:
        branches.append(now_branch('Research', paper['url'] or '/research/', paper['title'],
                                   'Read the paper · ' + nice_date(datetime.fromisoformat(paper['date']))))
    if PROJECT_DOCS:
        project = max(PROJECT_DOCS, key=lambda pr: pr['date'])
        branches.append(now_branch('Project', project['url'], project['name'], project['tagline']))
    if posts:
        post = posts[0]
        branches.append(now_branch('Writing', post['url'], post['title'], post['description']))
    previous = ''
    if PREVIOUSLY:
        previous = f'<h3 class="tl-label">Previously</h3><div class="tl-past">{" · ".join(e(x) for x in PREVIOUSLY)}</div>'
    return f'''<section class="now-tree" aria-labelledby="now-title">
<header>
<h2 class="tl-label now" id="now-title"><span class="tl-dot live" aria-hidden="true"></span>Now</h2>
<p>{e(ROLE)}</p>
</header>
{''.join(branches)}
{previous}
</section>'''


def build_home(posts):
    writing = '\n'.join(
        home_item(p['url'], p['title'], ' · '.join(post_meta(p)))
        for p in posts[:HOME_COUNT])
    person = {
        '@context': 'https://schema.org', '@type': 'Person', '@id': SITE + '/#person', 'name': NAME,
        'url': SITE + '/', 'image': SITE + '/avatar.png', 'jobTitle': 'Researcher',
        'affiliation': {'@type': 'Organization', 'name': 'LMU Munich / QAR-Lab'},
        'sameAs': [u for _, u in LINKS if not u.startswith('mailto')],
    }
    main = f'''<section class="intro">
<div class="intro-text">
<a class="portrait-link" href="https://github.com/eybmits" title="GitHub: eybmits"><img class="portrait" src="/assets/portrait.jpg" alt="Markus Baumann on GitHub" width="144" height="144"></a>
<h1>{NAME}</h1>
<p class="lede">{TAGLINE}</p>
<div class="links top">
{links_html()}
</div>
</div>
{home_now(posts)}
</section>
''' + SELECTED_WORK + row('<a href="/research/"><span>Research</span></a>', home_research(), 'spaced', 'research') \
      + row('<a href="/projects/"><span>Projects</span></a>', home_projects(), id='projects') \
      + row('<a href="/posts/"><span>Writing</span></a>', writing + '\n<a class="more" href="/posts/">All writing</a>', id='writing') + CONTACT
    head = f'<link rel="stylesheet" href="/assets/home-prints.css?v={asset_version("home-prints.css")}">\n'
    head += f'<script type="application/ld+json">{json.dumps(person)}</script>\n'
    write('index.html', page(NAME, DESCRIPTION, '/', main, extra_head=head, bar=False, wrap_cls='home'))


def build_posts_index(posts):
    years = {}
    for p in posts:
        years.setdefault(p['date'].year, []).append(p)
    rows = ''
    for y in sorted(years, reverse=True):
        items = '\n'.join(f'''<div class="entry">
<div class="line"><a class="strong" href="{p["url"]}">{e(p["title"])}</a></div>
<p class="meta">{e(p["description"])}</p>
<div class="reading-time"><time datetime="{p['published']}">{p['date'].day} {p['date'].strftime('%b')}</time>{' · ' + reading_time(p) if reading_time(p) else ''}</div>
</div>''' for p in years[y])
        rows += row(str(y), items)
    main = f'''<header class="row hero small">
<div class="label"></div>
<div class="body"><h1>Writing</h1></div>
</header>
''' + rows
    write('posts/index.html', page('Writing', 'All writing by Markus Baumann.', '/posts/', main))


def reading_time(p):
    return f'{p["minutes"]} min read' if p.get("minutes") else ''


def post_meta(p):
    meta = [f'<time datetime="{p["published"]}">{nice_date(p["date"])}</time>']
    if p.get('minutes'):
        meta.append(reading_time(p))
    return meta


def related_posts(post, posts):
    # Prefer shared subjects, then pieces published around the same time.
    tags = set(post.get('tags', [])) - {'writing'}
    others = [p for p in posts if p['url'] != post['url']]
    others.sort(key=lambda p: (-len(tags.intersection(p.get('tags', []))), abs(p['date'] - post['date'])))
    if not others:
        return ''
    links = ''.join(f'<li><a href="{p["url"]}">{e(p["title"])}</a>'
                    f'<span class="reading-time">{reading_time(p)}</span></li>' for p in others[:2])
    return f'<nav class="related" aria-label="Related writing"><h2>Related writing</h2><ul>{links}</ul></nav>'


def build_post(p, posts):
    meta = post_meta(p)
    if p.get('updated'):
        u = datetime.fromisoformat(p['updated'].replace('Z', '+00:00'))
        meta.append(f'Updated {nice_date(u)}')
    main = f'''<div class="reading-progress" aria-hidden="true"></div>
<article class="row post">
<div class="label">{'<br>'.join(meta)}</div>
<div class="body">
<h1>{e(p["title"])}</h1>
{f'<p class="lede">{e(p["description"])}</p>' + chr(10) if p.get('lede', True) else ''}<div class="prose">
{p["body"]}</div>
{related_posts(p, posts)}
<nav class="pager"><a href="/posts/">← All writing</a></nav>
</div>
</article>
'''
    og = p['url'] + 'index.png' if os.path.exists(os.path.join(ROOT, p['url'].strip('/'), 'index.png')) else '/avatar.png'
    progress = f'<script defer src="/assets/reading.js?v={asset_version("reading.js")}"></script>'
    write(p['url'].strip('/') + '/index.html', page(p['title'], p['description'], p['url'], main,
                                                    og_image=og, og_type='article', extra_head=progress))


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


def paper_actions(p):
    links = p['links']
    parts = [f'<a href="{e(links[k])}">{label}</a>' for k, label in (('arxiv', 'arXiv'), ('paper', 'Paper'), ('code', 'Code')) if links.get(k)]
    if p['cited']['count']:
        parts.append(f"<span>Cited by {p['cited']['count']}</span>")
    return ''.join(parts)


def paper_kicker(p):
    if p['status'] in ('preprint', 'submitted'):
        d = datetime.fromisoformat(p['date'])
        return f"{p['venue']} \u00b7 {d.strftime('%b')} {d.year}"
    return p['venue']


def paper_card(p):
    fig = p.get('figure')
    award = f'<span class="award">{e(p["award"])}</span>' if p['award'] else ''
    takeaway = f'<p>{e(p["takeaway"])}</p>' if p.get('takeaway') else ''
    figure = (f'<a class="feature-fig" href="{fig["src"]}" title="Open the figure"><img src="{fig["src"]}" alt="{e(fig["alt"])}" '
              f'width="{fig["w"]}" height="{fig["h"]}" loading="lazy"></a>\n') if fig else ''
    return f'''<article class="feature paper{'' if fig else ' nofig'}" id="{p['id']}">
<div class="feature-text">
<div class="kicker">{e(paper_kicker(p))}{award}</div>
<h3><a href="{e(paper_url(p))}">{e(p['title'])}</a></h3>
{takeaway}
<div class="meta">{authors_html(p['authors'])}</div>
<div class="paper-actions">
<details><summary>Short abstract</summary><p>{p['summary']}</p></details>
{paper_actions(p)}
</div>
</div>
{figure}</article>'''


def latest_card(lp):
    date = nice_date(datetime.fromisoformat(lp['date']))
    summary = lp.get('summary') or ''  # already escaped by update_latest.py
    # The abstract excerpt can stop at a question mark in the quoted paper title.
    lead, _, quote = summary.rpartition(' for "')
    if lead and quote and lp['title'].startswith(quote):
        summary = lead + ' for this paper.'
    byline = latest_byline(lp)
    description = f'<p>{summary}</p>\n' if summary else ''
    meta = (f'<details><summary>Publication details</summary><p>{e(byline)}</p></details>'
            if byline else '')
    return f'''<article class="feature paper nofig">
<div class="feature-text">
<div class="kicker">New paper · {date}</div>
<h3><a href="{e(lp['url'])}">{e(lp['title'])}</a></h3>
{description}{meta}</div>
</article>'''


def glance(items):
    return '<div class="glance">' + ''.join(f'<div><b>{v}</b><span>{e(l)}</span></div>' for v, l in items) + '</div>'


def latest_if_new(papers):
    """The newest paper found by update_latest.py, if papers.json does not list it yet."""
    lp = load_latest()
    if not lp:
        return None
    ids = {p['links'].get('arxiv', '').rsplit('/', 1)[-1] for p in papers} - {''}
    titles = {p['title'].lower() for p in papers}
    if lp.get('url', '').rsplit('/', 1)[-1] in ids or lp['title'].lower() in titles:
        return None
    return lp


def cites_by_year(by_year):
    """Citations per year as small columns, as on a Google Scholar profile."""
    years = sorted(by_year)
    top = max(by_year.values()) or 1
    said = '; '.join(f'{y}: {by_year[y]}' for y in years)
    cols = ''.join(
        f'<div class="cy" style="--f:{by_year[y] / top:.3f};--index:{i}" '
        f'title="{y}: {by_year[y]} citation{"" if by_year[y] == 1 else "s"}"><b>{by_year[y]}</b><i></i></div>'
        for i, y in enumerate(years))
    labels = ''.join(f'<span>{y}</span>' for y in years)
    return (f'<figure class="cites" role="img" aria-label="Citations per year: {said}">'
            f'<div class="cy-plot">{cols}</div><div class="cy-years">{labels}</div>'
            '''<figcaption>Citations per year</figcaption></figure>
<script>
// On short screens, wait until the chart scrolls into view.
if ('IntersectionObserver' in window && matchMedia('(prefers-reduced-motion: no-preference)').matches) {
  const plot = document.querySelector('.cy-plot')
  const observer = new IntersectionObserver(([entry]) => {
    if (entry.intersectionRatio < 0.9) return
    plot.classList.remove('waiting')
    observer.disconnect()
  }, {threshold: 0.9})
  plot.classList.add('waiting')
  observer.observe(plot)
}
</script>
''')


def build_research():
    papers = load_content_json('papers.json')
    cites = load_content_json('citations.json')  # saved by update_citations.py
    for p in papers:
        p['cited'] = cites['papers'].get(p['id'], {'count': 0, 'by_year': {}})
    first = [p for p in papers if p['authors'][0] == ME]
    co = [p for p in papers if p['authors'][0] != ME]
    as_of = datetime.fromisoformat(cites['as_of'])
    counts = sorted((p['cited']['count'] for p in papers), reverse=True)
    h_index = sum(n > i for i, n in enumerate(counts))
    since = min(datetime.fromisoformat(p['date']).year for p in papers)
    by_year = {y: sum(p['cited']['by_year'].get(str(y), 0) for p in papers) for y in range(since, as_of.year + 1)}
    numbers = glance([(len(papers), 'Papers'), (sum(counts), 'Citations'), (h_index, 'h-index'), (len(first), 'First author')])
    per_year = cites_by_year(by_year)
    note = (f'<div class="sources"><span><a href="{OPENALEX}">OpenAlex</a> &nbsp; · &nbsp; '
            f'<time datetime="{as_of.date()}">{nice_date(as_of)}</time></span>'
            f'<a href="{SCHOLAR}" rel="me">Google Scholar</a></div>')
    rows = row('At a glance', f'<div class="glance-wrap">{numbers}{per_year}</div>{note}', 'overview')
    lp = latest_if_new(papers)
    if lp:
        rows += row('Newest', '<div class="cards">' + latest_card(lp) + '</div>')
    rows += row('First author', '<div class="cards">\n' + '\n'.join(paper_card(p) for p in first) + '\n</div>')
    rows += row('Co-author', '<div class="cards">\n' + '\n'.join(paper_card(p) for p in co) + '\n</div>', 'last')
    main = hero('Research', 'All my papers in quantum computation, information theory and physics, each with a short summary and links to the paper and its code.') + rows
    write('research/index.html', page('Research', 'All papers by Markus Baumann in quantum computation, information theory and physics, with summaries, code and data.',
                                      '/research/', main, wrap_cls='wide',
                                      extra_head=f'<link rel="stylesheet" href="/assets/research.css?v={asset_version("research.css")}">'))


def project_card(pr, eager=False):
    src, w, h, alt = pr['shot']
    if pr.get('thumbnail'):
        src, w, h = pr['thumbnail']
    src_v = f"{src}?v={asset_version(src.removeprefix('/assets/'))}"
    links = [f'<a href="{e(pr["url"])}">{e(pr["open"])}</a>']
    if pr.get('code'):
        links.append(f'<a href="{e(pr["code"])}">Code on GitHub</a>')
    if pr.get('status'):
        links.append(e(pr['status']))
    return f'''<article class="feature project">
<div class="feature-text">
<h2><a href="{e(pr['url'])}">{e(pr['name'])}</a></h2>
<p>{e(pr['tagline'])}</p>
<details><summary>About this project</summary>
<p>{e(pr['summary'])}</p>
<p class="meta">{e(pr['kicker'])}</p>
</details>
<div class="meta">{' · '.join(links)}</div>
</div>
<a class="feature-fig" href="{e(pr['url'])}" aria-label="{e(pr['name'])}"><img src="{src_v}" alt="{e(alt)}" width="{w}" height="{h}"{'' if eager else ' loading="lazy"'}></a>
</article>'''


def project_notes():
    return [pr for pr in PROJECT_DOCS if pr['url'].startswith('/projects/')]


def build_projects():
    cards = '\n'.join(project_card(pr, eager=(i < 2)) for i, pr in enumerate(sorted(PROJECT_DOCS, key=lambda pr: pr['date'], reverse=True)))
    main = hero('Projects', 'Apps and experiments I’ve built, with screenshots, notes on how they work and links to the code where it’s public.') \
        + row('', f'<div class="cards">\n{cards}\n</div>', 'last')
    write('projects/index.html', page('Projects', 'Apps and research projects by Markus Baumann, with screenshots and notes on how they work.',
                                      '/projects/', main, wrap_cls='wide'))
    for pr in project_notes():
        slug = pr['url'].strip('/').split('/')[-1]
        with open(os.path.join(CONTENT, 'projects', slug + '.html')) as f:
            notes = f.read()
        if pr.get('replay'):
            with open(os.path.join(CONTENT, pr['replay'])) as f:
                notes = notes.replace('<!--REPLAY-->', f.read())
        src, w, h, alt = pr['shot']
        src += '?v=' + asset_version(src.removeprefix('/assets/'))
        responsive = ''
        if pr.get('thumbnail'):
            preview, pw, _ = pr['thumbnail']
            responsive = (f' srcset="{preview} {pw}w, {src} {w}w"'
                          ' sizes="(max-width: 640px) calc(100vw - 44px), 608px"')
        image = (f'<a href="{src}" title="Open full resolution ({w:,} × {h:,})">'
                 f'<img src="{src}"{responsive} alt="{e(alt)}" width="{w}" height="{h}"></a>')
        status = f'<br>{e(pr["status"])}' if pr.get('status') else ''
        lede = f'<p class="lede">{e(pr["lede"])}</p>\n' if pr.get('lede') else ''
        main = f'''<article class="row post">
<div class="label"><a href="/projects/">Projects</a>{status}</div>
<div class="body">
<h1>{e(pr['name'])}</h1>
{lede}<div class="prose">
{notes.replace('<!--SCREENSHOT-->', image)}
</div>
<nav class="pager"><a href="/projects/">← All projects</a></nav>
</div>
</article>
'''
        write(pr['url'].strip('/') + '/index.html', page(pr['name'], pr['summary'], pr['url'], main, og_image=src))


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
    """Old URLs: archives, search and tag pages point at the writing index, the old Stats page at Research."""
    targets = ['archives/index.html', 'search/index.html', 'tags/index.html']
    tags_dir = os.path.join(ROOT, 'tags')
    if os.path.isdir(tags_dir):
        targets += [f'tags/{t}/index.html' for t in os.listdir(tags_dir) if os.path.isdir(os.path.join(tags_dir, t))]
    targets += [f'posts/{slug}/index.html' for slug in REMOVED_POSTS]
    for t in targets:
        write(t, REDIRECT.format(to='/posts/'))
    write('stats/index.html', REDIRECT.format(to='/research/'))  # the Stats page was folded into Research
    for slug, to in MOVED_POSTS.items():
        write(f'posts/{slug}/index.html', REDIRECT.format(to=to))


def build_feeds(posts):
    now = max(p['date'] for p in posts)  # stable: rebuilds without new posts change nothing
    items = ''.join(f'''<item><title>{e(p["title"])}</title><link>{SITE}{p["url"]}</link><guid>{RSS_ID_BASE}{p["url"]}</guid><description>{e(p["description"])}</description><pubDate>{format_datetime(p["date"])}</pubDate></item>'''
                    for p in posts)
    write('rss.xml', f'''<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>{NAME}</title><description>{e(DESCRIPTION)}</description><link>{SITE}/</link><lastBuildDate>{format_datetime(now)}</lastBuildDate>{items}</channel></rss>
''')
    urls = ['/', '/research/', '/projects/', '/about/', '/posts/'] + [pr['url'] for pr in project_notes()] + [p['url'] for p in posts]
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
    build_404()
    build_redirects()
    build_feeds(posts)
    print(f'built home, research, projects, about, writing index, {len(posts)} posts, 404, redirects, rss, sitemap')


if __name__ == '__main__':
    main()
