#!/usr/bin/env python3
"""Fetch how often my papers are cited and save it to build/content/citations.json.

Google Scholar has no API and blocks automated access, so the counts come from
OpenAlex, the open index of research papers. build.py shows them on the
Research page. A GitHub Action runs this daily.

Usage:  python3 build/update_citations.py
"""
import http.client
import json
import os
import re
import sys
import time
import urllib.request
from datetime import date

AUTHOR = 'A5120324750'  # my OpenAlex author ID
CONTENT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'content')
OUT = os.path.join(CONTENT, 'citations.json')
URL = (f'https://api.openalex.org/works?filter=author.id:{AUTHOR}&per_page=100'
       '&select=id,type,title,doi,locations,cited_by_count,counts_by_year&cursor=')
DATE_EVERY = 7  # days: renew the date on the page at least this often, even if no count changed


def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'eybmits.github.io site builder'})
    for wait in (5, 30, None):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except (OSError, http.client.HTTPException, ValueError) as err:  # no answer, or a cut-off one
            if wait is None:
                raise
            print(f'OpenAlex did not answer ({err}); trying again in {wait} s')
            time.sleep(wait)


def all_works():
    """Every work on my OpenAlex profile, or None if the answer is incomplete."""
    works, cursor, expected = {}, '*', 0
    while cursor:
        page = fetch(URL + cursor)
        expected = page['meta']['count']
        works.update((w['id'], w) for w in page['results'])
        cursor = page['meta'].get('next_cursor') if page['results'] else None
    return list(works.values()) if works and len(works) >= expected else None


def arxiv_ids(text):
    return set(re.findall(r'arxiv(?:\.org/(?:abs|pdf)/|[./])(\d{4}\.\d{4,5})', text, re.I))


def plain(title):
    return re.sub(r'[\W_]+', '', title or '').lower()


def bare_doi(link):
    return (link or '').lower().removeprefix('https://doi.org/')


def is_same(paper, work):
    """Same arXiv ID, same DOI or same title: a preprint and its published version both count."""
    links = list(paper['links'].values())
    places = [work.get('doi') or ''] + [loc.get('landing_page_url') or '' for loc in work.get('locations') or []]
    if arxiv_ids(' '.join(links)) & arxiv_ids(' '.join(places)):
        return True
    if work.get('doi') and bare_doi(work['doi']) in map(bare_doi, links):
        return True
    return work.get('type') not in ('dataset', 'software') and plain(paper['title']) == plain(work.get('title'))


def count(works):
    """Citations of one paper, or None if OpenAlex has no number for it."""
    if not works or any(w.get('cited_by_count') is None for w in works):
        return None
    by_year = {}
    for w in works:
        for y in w.get('counts_by_year') or []:
            if y['cited_by_count']:
                by_year[str(y['year'])] = by_year.get(str(y['year']), 0) + y['cited_by_count']
    return {'count': sum(w['cited_by_count'] for w in works), 'by_year': dict(sorted(by_year.items()))}


def main():
    with open(os.path.join(CONTENT, 'papers.json'), encoding='utf-8') as f:
        papers = json.load(f)
    old = {'as_of': '2000-01-01', 'papers': {}}
    if os.path.exists(OUT):
        with open(OUT, encoding='utf-8') as f:
            old = json.load(f)
    works = all_works()
    if works is None:
        print('OpenAlex sent an incomplete list; keeping the saved counts')
        return 1
    counts, missing = {}, []
    for p in papers:
        saved = old['papers'].get(p['id'], {'count': 0, 'by_year': {}})
        new = count([w for w in works if is_same(p, w)])
        counts[p['id']] = new or saved
        if new is None and saved['count']:
            missing.append(p['id'])
    if len(missing) > 2:
        print('OpenAlex lost several papers; keeping the saved counts:', ', '.join(missing))
        return 1
    today = date.today()
    as_of = today.isoformat()
    if missing:  # their saved counts are older than today, so the date on the page stays
        print('::warning::not found on OpenAlex, saved count kept: ' + ', '.join(missing))
        as_of = old['as_of']
    total = sum(c['count'] for c in counts.values())
    age = (today - date.fromisoformat(old['as_of'])).days
    if counts == old['papers'] and (missing or age < DATE_EVERY):
        print(f'unchanged: {total} citations')
        return 0
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump({'as_of': as_of, 'papers': counts}, f, indent=2)
        f.write('\n')
    print(f'saved: {total} citations of {len(papers)} papers')
    return 0


if __name__ == '__main__':
    sys.exit(main())
