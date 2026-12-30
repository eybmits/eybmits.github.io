#!/usr/bin/env python3
"""Fetch my newest paper from OpenAlex and save it to build/content/latest.json.

Google Scholar has no API and blocks automated access, so this uses OpenAlex,
the open index of research papers (it picks up arXiv preprints within days).
The homepage and Research use this card until it is in papers.json.
A GitHub Action runs this daily.

Usage:  python3 build/update_latest.py
"""
import html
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


def abstract_copy(inverted):
    """Use complete sentences from OpenAlex until a hand-written summary is available."""
    pos = {p: w for w, ps in (inverted or {}).items() for p in ps}
    text = ' '.join(pos[i] for i in sorted(pos))
    # A repository description can contain a question mark in a quoted title.
    if re.match(r'^(?:notebooks|code|data|supplementary material)\b', text, re.I) and ' for "' in text:
        return '', ''
    sentences = []
    start = 0
    for end in re.finditer(r'[.!?](?=\s|$)', text):
        if end.end() > 550 or len(sentences) == 3:
            break
        sentence = text[start:end.end()].strip()
        sentence = re.sub(r'\$([\w()+*/. -]+)\$', r'\1', sentence)
        if '$' in sentence or '\\' in sentence:
            break  # leave complex TeX to the paper
        sentences.append(sentence)
        start = end.end()
    takeaway = sentences.pop(0) if len(sentences) > 1 else ''
    return takeaway, html.escape(' '.join(sentences))


def short_name(display):
    parts = display.replace('–', '-').split()
    return display if len(parts) < 2 else f'{parts[0][0]}. {" ".join(parts[1:])}'


def paper_from_work(w):
    loc = w.get('primary_location') or {}
    doi = w.get('doi') or ''
    m = re.search(r'arxiv\.(\d{4}\.\d{4,5})', doi, re.I)
    link = f'https://arxiv.org/abs/{m.group(1)}' if m else (loc.get('landing_page_url') or doi)
    venue = (loc.get('source') or {}).get('display_name') or 'Paper'
    link_type = 'paper'
    if m:
        link_type, venue = 'arxiv', 'Preprint'
    elif 'doi.org/10.5281/zenodo.' in link.lower():
        link_type, venue = 'code', 'Zenodo'
    authors = [a['author'] for a in w.get('authorships', []) if (a.get('author') or {}).get('display_name')]
    if not link.startswith(('https://', 'http://')) or not authors:
        return None
    takeaway, summary = abstract_copy(w.get('abstract_inverted_index'))
    return {
        'id': 'latest',
        'title': w['title'],
        'date': w['publication_date'],
        'status': 'preprint' if m else w['type'],
        'venue': venue,
        'authors': ['M. Baumann' if (a.get('id') or '').rsplit('/', 1)[-1] == AUTHOR
                    else short_name(a['display_name']) for a in authors],
        'takeaway': takeaway,
        'summary': summary,
        'links': {link_type: link},
        'award': '',
    }


def main():
    req = urllib.request.Request(URL, headers={'User-Agent': 'eybmits.github.io site builder'})
    with urllib.request.urlopen(req, timeout=30) as r:
        works = json.load(r)['results']
    works = [w for w in works if w.get('type') in TYPES and w.get('title')]
    latest = paper_from_work(works[0]) if works else None
    if not latest:
        print('no complete record found; keeping the saved paper')
        return 0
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
