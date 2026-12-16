#!/usr/bin/env python3
"""Fetch my newest paper from OpenAlex and save it to build/content/latest.json.

Google Scholar has no API and blocks automated access, so this uses OpenAlex,
the open index of research papers (it picks up arXiv preprints within days).
build.py shows the saved paper in the "Now" row of the home page and as
"Latest paper" on the About page. A GitHub Action runs this daily.

Usage:  python3 build/update_latest.py
"""
import json
import os
import re
import sys
import urllib.request

AUTHOR = 'A5120324750'  # my OpenAlex author ID
TYPES = {'preprint', 'article', 'conference-paper', 'book-chapter', 'review', 'letter'}
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'content', 'latest.json')
URL = (f'https://api.openalex.org/works?filter=author.id:{AUTHOR}'
       '&sort=publication_date:desc&per_page=10'
       '&select=title,doi,publication_date,type,primary_location,authorships,abstract_inverted_index')


def first_sentence(inverted):
    """Rebuild the abstract and return its first sentence as safe HTML, or ''."""
    if not inverted:
        return ''
    pos = {p: w for w, ps in inverted.items() for p in ps}
    text = ' '.join(pos[i] for i in sorted(pos))
    m = re.search(r'^(.{40,}?[.!?])\s', text + ' ')
    if not m:
        return ''
    s = m.group(1)
    s = s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    s = re.sub(r'\$([A-Za-z0-9]+)\$', r'<em>\1</em>', s)  # simple maths like $N$
    if '$' in s or '\\' in s:  # anything harder than that: show no summary
        return ''
    return s


def short_name(display):
    parts = display.split()
    return display if len(parts) < 2 else f'{parts[0][0]}. {" ".join(parts[1:])}'


def main():
    req = urllib.request.Request(URL, headers={'User-Agent': 'eybmits.github.io site builder'})
    with urllib.request.urlopen(req, timeout=30) as r:
        works = json.load(r)['results']
    works = [w for w in works if w.get('type') in TYPES and w.get('title')]
    if not works:
        print('no works found; keeping the saved paper')
        return 0
    w = works[0]
    loc = w.get('primary_location') or {}
    doi = w.get('doi') or ''
    m = re.search(r'arxiv\.(\d{4}\.\d{4,5})', doi, re.I)
    link = f'https://arxiv.org/abs/{m.group(1)}' if m else (loc.get('landing_page_url') or doi)
    venue = 'arXiv' if m else ((loc.get('source') or {}).get('display_name') or '')
    coauthors = [short_name(a['author']['display_name']) for a in w.get('authorships', [])
                 if a['author'].get('id', '').rsplit('/', 1)[-1] != AUTHOR]
    latest = {
        'title': w['title'],
        'url': link,
        'date': w['publication_date'],
        'venue': venue,
        'coauthors': coauthors,
        'summary': first_sentence(w.get('abstract_inverted_index')),
    }
    old = None
    if os.path.exists(OUT):
        with open(OUT) as f:
            old = json.load(f)
    if old != latest:
        with open(OUT, 'w') as f:
            json.dump(latest, f, indent=2, ensure_ascii=False)
            f.write('\n')
        print('updated:', latest['title'])
    else:
        print('unchanged:', latest['title'])
    return 0


if __name__ == '__main__':
    sys.exit(main())
