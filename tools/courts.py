"""List decision PDFs in the content area of rmicourts.org's decision pages -> courts.json.

Each record: court, url, language, case name, case number, decision date, summary, protected flag.
"""
import html as H
import json
import re
import sys
from collections import Counter

ROOT = sys.argv[1]
pages = {'supreme-court': ['raw/court_recent-supreme.html', 'raw/court_supreme-court-decisions.html'],
         'high-court': ['raw/court_selected-high-court-decisions.html'],
         'traditional-rights-court': ['raw/court_traditional-rights-court-decisions.html']}
PROTECTED = re.compile(r'juvenile|adoption|adopt|minor\b|minors\b|custody|guardian|child|children|sexual|rape|incest|'
                       r'mental|domestic violence|paternity|divorce|in the interest of|\bJ\.?C\.?\b', re.I)


def content(h):
    # strip menus and sidebars
    h = re.sub(r'<(nav|header|footer|aside)\b.*?</\1>', ' ', h, flags=re.S | re.I)
    h = re.sub(r'<ul[^>]*class="[^"]*(sub-)?menu[^"]*".*?</ul>', ' ', h, flags=re.S | re.I)
    h = re.sub(r'<li[^>]*class="[^"]*menu-item[^"]*".*?</li>', ' ', h, flags=re.S | re.I)
    m = re.search(r'class="entry-content[^"]*"', h)
    return h[m.start():] if m else h


def text(s):
    return re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()


menu = None
recs = []
for court, files in pages.items():
    for f in files:
        h = open(f'{ROOT}/{f}', encoding='utf-8', errors='replace').read()
        body = content(h)
        # walk the pdf links in order; each takes its case from the text since the previous link
        last = 0
        ctx = {'name': None, 'num': None, 'd': None, 't': ''}
        for a in re.finditer(r'<a[^>]+href="([^"]+\.pdf)"[^>]*>(.*?)</a>', body, re.S | re.I):
            seg = text(body[last:a.start()])
            after = text(body[a.end():a.end() + 3000])
            last = a.end()
            links = [(a.group(1), a.group(2))]
            cands = list(re.finditer(r'([A-Z][^:()\[\]]{2,160}?),?\s*((?:S\.?\s?Ct\.?|SCT|CA|C\.A\.|Civ\.?|Crim\.?|CR|CC|TRC)\s*(?:No\.?\s*)?[\d][\d\- ,&/A-Za-z.]{0,30}?)\s*\((\d{1,2})/(\d{1,2})/(\d{2,4})\)', seg))
            if not cands and len(seg) > 120:
                ctx = {'name': None, 'num': None, 'd': None, 't': ''}
            t = (seg[-600:] + ' ' + after[:900]) if cands else ctx['t']
            m = cands[-1] if cands else None
            name = num = d = None
            if not m and ctx['name']:
                name, num, d = ctx['name'], ctx['num'], ctx['d']
            if m:
                name, num = m.group(1).strip(' .,:;'), m.group(2).strip(' ,')
                y = int(m.group(5))
                y = y + (1900 if y > 50 else 2000) if y < 100 else y
                try:
                    d = f'{y:04d}-{int(m.group(3)):02d}-{int(m.group(4)):02d}'
                except ValueError:
                    d = None
                name = re.sub(r'^\d{4}\s+', '', name)
                name = re.sub(r'^.*?(?:\.|\]|\))\s+(?=[A-Z][^.]*\bv\.?\s)', '', name)
                ctx = {'name': name, 'num': num, 'd': d, 't': t}
            for url, lt in links:
                url = url.strip().replace('http://52.69.164.16/', 'https://rmicourts.org/')
                if url.startswith('/'):
                    url = 'https://rmicourts.org' + url
                lt = text(lt)
                lang = 'mh' if ('Marshallese' in lt or url.lower().endswith('_mar.pdf')) else 'en'
                recs.append({'court': court, 'url': url, 'link': lt, 'lang': lang, 'name': name, 'number': num,
                             'date': d, 'summary': t[:1500], 'protected': bool(PROTECTED.search((name or '') + ' ' + t[:400]))})
seen = set()
res = []
for r in recs:
    if r['url'] in seen:
        continue
    seen.add(r['url'])
    res.append(r)
json.dump(res, open(f'{ROOT}/courts.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print(len(res), Counter(r['court'] for r in res), 'dated', sum(1 for r in res if r['date']),
      'protected', sum(r['protected'] for r in res))
for r in res[:4] + [x for x in res if not x['date']][:6]:
    print({k: r[k] for k in ('court', 'url', 'name', 'number', 'date', 'lang', 'protected')})
