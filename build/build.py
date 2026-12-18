#!/usr/bin/env python3
"""Generate the personal site from build/content.

Usage:  python3 build/build.py

Content lives in build/content/:
  posts.json          one entry per post (slug, title, description, published, ...)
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
NAV = [('Projects', '/projects/'), ('Research', '/research/'), ('Writing', '/posts/'), ('About', '/about/')]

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

PROJECT_LIST = [
    ('100x100 Pomodoro', 'https://eybmits.github.io/pomodoro-100x100/#/', '100 focused sessions in each of 100 skills'),
    ('QRC learning platform', 'https://eybmits.github.io/qrc-learning-platform/', 'learn quantum reservoir computing with flashcards'),
    ('Spaced-repetition tutor', 'https://github.com/eybmits/spaced-repetition-tutor', 'spaced repetition with LLM tutoring loops'),
    ('Vibe Shuffle', 'https://github.com/eybmits/vibe-shuffle', 'choosing the next song from mood and listening context'),
    ('Writing assistant', 'https://github.com/eybmits/writing-assistant-macos', 'a macOS menu-bar tool that corrects German and English sentences'),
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
    nav = f'''<header class="topnav">
<nav aria-label="Main">{"".join(links)}</nav>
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
<p class="lede">{e(p["description"])}</p>
<div class="prose">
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


def build_research():
    papers = RESEARCH.rsplit('<div class="more">', 1)[0].rstrip()
    lp = load_latest()
    rows = ''
    if lp:
        rows += row('Working on', latest_html(lp))
    rows += row('Papers', papers)
    rows += row('Everything', f'''<p>Every result comes with its code and data. The full and current list of papers is on <a href="{SCHOLAR}" rel="me">Google Scholar</a>, and all code and reproduction packages are on <a href="https://github.com/eybmits" rel="me">GitHub</a>.</p>''', 'last')
    main = f'''<header class="row hero small">
<div class="label"></div>
<div class="body"><h1>Research</h1><p class="lede">Quantum computation and quantum information: reservoir computing, quantum algorithms and stochastic clocks.</p></div>
</header>
''' + rows
    write('research/index.html', page('Research', 'Research by Markus Baumann: papers with code and data.', '/research/', main))


def build_projects():
    items = '\n'.join(f'''<div class="entry">
<div class="line"><a class="strong" href="{e(url)}">{e(name)}</a></div>
<p class="meta">{e(desc[0].upper() + desc[1:])}.</p>
</div>''' for name, url, desc in PROJECT_LIST)
    main = f'''<header class="row hero small">
<div class="label"></div>
<div class="body"><h1>Projects</h1><p class="lede">Small tools I build for focus, training and learning. The code for each is on <a href="https://github.com/eybmits">GitHub</a>.</p></div>
</header>
''' + row('Tools', items, 'last')
    write('projects/index.html', page('Projects', 'Small tools by Markus Baumann for focus, training and learning.', '/projects/', main))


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
    urls = ['/', '/research/', '/projects/', '/about/', '/posts/'] + [p['url'] for p in posts]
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
