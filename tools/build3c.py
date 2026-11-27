"""Third pass for marshall-islands-caselaw (2026-11-27).

1. Correction: two High Court decisions were dated by the day they were read (2026-11-26). Both print their own
   date; they are removed from high-court/2026/ and added again under the year of that date, dated by it.
2. Decisions the Judiciary once posted on rmicourts.org: read live where the file is still served, else from the
   Internet Archive's capture (the live site answers 404 for them). Dated by the yymmdd / yyyy.mm.dd date the
   Judiciary puts on the file name, else the date printed at the end of the decision, else the FILED stamp;
   undated decisions are held. Protected cases (juvenile, adoption, custody, sexual offences, domestic violence)
   are excluded. Briefs, records and notices filed by parties are not decisions and were not fetched.
Usage: build3c.py <scratch> <repo.git> <out.fi>
"""
import hashlib
import json
import os
import re
import subprocess
import sys
from collections import Counter
from datetime import datetime

ROOT, GITDIR, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
sys.argv = [sys.argv[0], ROOT, OUT]
sys.path.insert(0, r'C:\Users\alany\Documents\marshall-islands-law-rot\tools\rmiparliament')
from caselaw_build import pdf_text, PROTECTED, COURTS, MONTHS  # noqa: E402

RETRIEVED = '2026-11-27'
TODAY_NOON = int(datetime.fromisoformat('2026-11-27T12:00:00+12:00').timestamp())


def git(*a):
    return subprocess.run(['git', '--git-dir', GITDIR] + list(a), capture_output=True, text=True, encoding='utf-8').stdout


tree = [p for p in git('ls-tree', '-r', '--name-only', 'refs/heads/main').split('\n') if p]
have_stems = {re.sub(r'[^a-z0-9]', '', p.rsplit('/', 1)[1][:-3].replace('-updates', '')) for p in tree if p.endswith('.md') and '/' in p}


def parse_date(s):
    for fmt in ('%B %d %Y', '%d %B %Y', '%b %d %Y'):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    return None


def date_of(stem, paras):
    m = re.match(r'(\d{2})(\d{2})(\d{2})-', stem)
    if m:
        try:
            return datetime(2000 + int(m.group(1)), int(m.group(2)), int(m.group(3))).date().isoformat(), \
                "file name: the yymmdd date the Judiciary puts on the file"
        except ValueError:
            pass
    m = re.match(r'(20\d\d)\.(\d\d)\.(\d\d)', stem)
    if m:
        return f'{m.group(1)}-{m.group(2)}-{m.group(3)}', "file name: the yyyy.mm.dd date the Judiciary puts on the file"
    tail = ' '.join(paras[-15:])
    pat = (r'(?:DATED|Dated|ENTERED|Entered|Date)[^A-Za-z0-9]{0,6}(?:this\s+)?(?:(\d{1,2})(?:st|nd|rd|th)?\s+day\s+of\s+(' + MONTHS +
           r'),?\s+(\d{4})|((?:' + MONTHS + r')\s+\d{1,2},?\s+\d{4})|(\d{1,2}\s+(?:' + MONTHS + r')\s+\d{4}))')
    ds = list(re.finditer(pat, tail, re.I))
    if ds:
        m = ds[-1]
        if m.group(1):
            d = parse_date(f'{m.group(2).title()} {m.group(1)} {m.group(3)}')
        else:
            d = parse_date(re.sub(r',', '', (m.group(4) or m.group(5))).title())
        if d and 1979 <= d.year <= 2026:
            return d.isoformat(), 'text: the date at the end of the decision'
    return None, None


commits = []
held = []

# 1. Corrections
CORR = {'high-court/2026/order-2010-207-2011-022.md': ('2011-08-02', 'high-court/2011/order-2010-207-2011-022.md', 'Order-2010-207-2011-022', 'c772b11'),
        'high-court/2026/niedenthal-v-ceo-ca-2014-263-updates.md': ('2015-02-25', 'high-court/2015/niedenthal-v-ceo-ca-2014-263-updates.md', 'Niedenthal-v-CEO-CA-2014-263-Updates', '6a35a6c')}
corr_bodies = {}
for old, (d, new, title, sha) in CORR.items():
    if old not in tree:
        continue
    body = git('show', f'refs/heads/main:{old}')
    corr_bodies[old] = (d, new, title, sha, body.replace('- Date: 2026-11-26', f'- Date: {d}'))

# 2. New decisions
items = json.load(open(os.path.join(ROOT, 'p3c', 'list.json'), encoding='utf-8'))
st = json.load(open(os.path.join(ROOT, 'p3c', 'status.json'), encoding='utf-8'))
used, seen = set(), set()

# 3. The Marshall Islands Law Reports (MILR, the Judiciary's own reports, already here as whole volumes under
#    supreme-court/reports/): each reported decision as its own file, dated by the decision date the report prints
#    in its heading. The volume files stay as they are.
UM = 'JANUARY|FEBRUARY|MARCH|APRIL|MAY|JUNE|JULY|AUGUST|SEPTEMBER|OCTOBER|NOVEMBER|DECEMBER'
existing_sc_dates = set()
for p in tree:
    if re.match(r'supreme-court/\d{4}/', p):
        m = re.search(r'^- Date: (\d{4}-\d\d-\d\d)', git('show', f'refs/heads/main:{p}')[:600], re.M)
        if m:
            existing_sc_dates.add(m.group(1))
MILR = {'milr_vol_1_rev_12_31_07.md': ('1', 'https://rmicourts.org/wp-content/uploads/MILR_Vol_1_Rev_12_31_07.pdf'),
        'milr_vol_2_12_31_07.md': ('2', None), 'milr_vol_3_v231208.md': ('3', None), 'milr_vol_4_ver-250813.md': ('4', None)}
milr_dates = set()
for f, (vol, _) in MILR.items():
    text = git('show', f'refs/heads/main:supreme-court/reports/{f}')
    src = re.search(r'^- Source: (\S+)', text, re.M).group(1)
    paras = text.split('\n\n')
    starts = [i for i, p in enumerate(paras) if re.match(r'\s*IN THE SUPREME COURT', p, re.I)]
    for k, s in enumerate(starts):
        seg = paras[s:(starts[k + 1] if k + 1 < len(starts) else len(paras))]
        head = ' \n '.join(seg[:25])
        if re.search(r'STIPULATION', ' '.join(seg[:10])) and len(seg) < 20:
            continue
        m = (re.search(r'(?:^|\n)\s*(?:Filed|Decided|FILED|DECIDED)?[:\s]*(' + UM + r')\s+(\d{1,2}),?\s+(\d{4})\b', head, re.I)
             or re.search(r'\bFiled\s+(' + UM + r')\s+(\d{1,2}),?\s+(\d{4})', head, re.I))
        fm = re.search(r'\bFiled\s+(' + UM + r')\s+(\d{1,2}),?\s+(\d{4})', head, re.I)
        m = fm or m
        if not m:
            held.append({'url': src, 'why': f'MILR vol {vol}: reported decision without a heading date', 'head': ' | '.join(x[:50] for x in seg[:6])})
            continue
        d = parse_date(f'{m.group(1).title()} {m.group(2)} {m.group(3)}')
        if not d or not (1979 <= d.year <= 2026):
            continue
        d = d.isoformat()
        probe = ' '.join(seg[:30])
        if PROTECTED.search(probe):
            held.append({'url': src, 'why': 'protected: excluded', 'head': ' | '.join(x[:50] for x in seg[:4])})
            continue
        if d in existing_sc_dates:
            held.append({'url': src, 'why': 'already in this repository (same decision date)'})
            continue
        cn = re.search(r'(?:S\.\s?CT\.?|SCT)\s*(?:CIVIL|CRIM(?:INAL)?|CN|CR)?\.?\s*(?:CASE\s+)?(?:NO\.?)?\s*(\d{2,4}\s*-\s*\d{1,4})', head, re.I)
        number = ('S.Ct. ' + re.sub(r'\s+', '', cn.group(1))) if cn else None
        parties = re.sub(r'\s+', ' ', ' '.join(seg[1:4]))[:90]
        slugp = re.sub(r'[^a-z0-9]+', '-', (number or parties).lower()).strip('-')[:60]
        path = f'supreme-court/{d[:4]}/milr-{vol}-{d}-{slugp}.md'
        if path in used:
            continue
        used.add(path)
        milr_dates.add(d)
        title = f'{vol} MILR: ' + re.sub(r'[,;\s]+$', '', parties)
        body = '\n'.join([f'# {title}', '', f'- Court: {COURTS["supreme-court"]}'] + ([f'- Case: {number}'] if number else []) +
                         [f'- Date: {d}', '- Language: English', f'- Reported: Marshall Islands Law Reports, vol. {vol}',
                          f'- Source: {src}']) + '\n\n' + '\n\n'.join(seg).strip() + '\n'
        commits.append({'path': path, 'body': body, 'date': d, 'basis': 'text: the decision date in the report\'s heading',
                        'court': 'supreme-court', 'title': title, 'number': number, 'lang': 'en', 'url': src,
                        'extra': [f'Reported: {vol} MILR (supreme-court/reports/{f})']})

for it in items:
    if it['kind'] != 'decision':
        continue
    s = st.get(it['path'])
    if not s or s['result'] not in ('live', 'wayback'):
        held.append({'url': it['live'], 'why': 'not fetched'})
        continue
    stem = os.path.splitext(it['name'])[0]
    if re.search(r'legal-aid', stem, re.I):
        continue
    key = re.sub(r'[^a-z0-9]', '', stem.lower())
    if any(key == h or (len(key) > 12 and (h.startswith(key) or key.startswith(h))) for h in have_stems):
        held.append({'url': it['live'], 'why': 'already in this repository'})
        continue
    try:
        paras, created = pdf_text(s['out'])
    except Exception as e:
        held.append({'url': it['live'], 'why': f'unreadable: {e!r}'})
        continue
    if sum(len(x) for x in paras) < 300:
        held.append({'url': it['live'], 'why': 'no text layer (image-only; OCR not used)'})
        continue
    h = hashlib.sha1('\n'.join(paras).encode()).hexdigest()
    if h in seen:
        continue
    seen.add(h)
    probe = ' '.join([stem.replace('-', ' ')] + paras[:25])
    if PROTECTED.search(probe):
        held.append({'url': it['live'], 'why': 'protected: excluded'})
        continue
    head = ' '.join(paras[:12]).upper()
    if 'TRADITIONAL RIGHTS' in head or stem.upper().startswith('TRC'):
        court = 'traditional-rights-court'
    elif re.search(r'SUPREME|SUPRE|UPREME', head) or re.search(r'sct', stem, re.I):
        court = 'supreme-court'
    elif 'HIGH COURT' in head or 'IDGH COURT' in head:
        court = 'high-court'
    else:
        held.append({'url': it['live'], 'why': 'court not identified'})
        continue
    d, basis = date_of(stem, paras)
    if not d:
        held.append({'url': it['live'], 'why': 'no decision date on the file name or in the text'})
        continue
    if court == 'supreme-court' and (d in milr_dates or d in existing_sc_dates):
        held.append({'url': it['live'], 'why': 'already in this repository (reported in MILR or a decision of the same date)'})
        continue
    lang = 'mh' if stem.endswith('MHL') else 'en'
    path = f'{court}/{d[:4]}/{re.sub(r"[^a-z0-9]+", "-", stem.lower()).strip("-")}.md'
    if path in used or path in tree:
        continue
    used.add(path)
    m = re.search(r'(?:Supreme\s+Court|S\.\s?Ct\.?)\s*(?:Case|Appeal)?\s*No\.?\s*([0-9 ]{4,6}\s*-\s*[0-9]{1,4})', ' '.join(paras[:20]), re.I)
    number = ('S.Ct. ' + re.sub(r'\s+', '', m.group(1))) if m and court == 'supreme-court' else None
    meta = [f'# {stem}', '', f'- Court: {COURTS[court]}'] + ([f'- Case: {number}'] if number else []) + \
           [f'- Date: {d}', f"- Language: {'Marshallese' if lang == 'mh' else 'English'}", f"- Source: {it['live']}"]
    body = '\n'.join(meta) + '\n\n' + '\n\n'.join(paras) + '\n'
    extra = []
    if s['result'] == 'wayback':
        extra.append(f"Source-status: secondary copy (Internet Archive capture of the Judiciary's file, which rmicourts.org no longer serves, {s['capture']})")
    commits.append({'path': path, 'body': body, 'date': d, 'basis': basis, 'court': court, 'title': stem,
                    'number': number, 'lang': lang, 'url': it['live'], 'extra': extra})

commits.sort(key=lambda c: (c['date'], c['path']))
out = open(OUT, 'wb')
first = True


def head_commit(author, when, msg):
    global first
    out.write(b'commit refs/heads/main\n')
    out.write(f'author {author} {when} +1200\n'.encode('utf-8'))
    out.write(f'committer Lexifina <marshall-islands-caselaw@lexifina.com> {when} +1200\n'.encode())
    m = msg.encode('utf-8')
    out.write(f'data {len(m)}\n'.encode() + m + b'\n')
    if first:
        out.write(b'from refs/heads/main^0\n')
        first = False


def put(path, body):
    b = body.encode('utf-8')
    out.write(f'M 100644 inline {path}\n'.encode('utf-8') + f'data {len(b)}\n'.encode() + b + b'\n\n')


if corr_bodies:
    msg = ('Two High Court decisions dated by the day they were read: removed, to be added again under their own date\n\n'
           'The commits that added these two decisions dated them 2026-11-26, the day they were read, which is not a '
           'decision date. Both print their own date at the end ("DATED this 2nd day of August 2011"; "Dated: 25 February '
           '2015"). The next two commits add them again under that date.\n\nKind: correction\n' +
           ''.join(f'Corrects: {v[3]}\n' for v in corr_bodies.values()) +
           'Reason: dated by retrieval day; the decisions print their own dates\n')
    head_commit('Lexifina <marshall-islands-caselaw@lexifina.com>', TODAY_NOON, msg)
    for old in corr_bodies:
        out.write(f'D {old}\n'.encode('utf-8'))
    out.write(b'\n')
    for old, (d, new, title, sha, body) in corr_bodies.items():
        when = int(datetime.fromisoformat(d + 'T12:00:00+12:00').timestamp())
        court = COURTS['high-court']
        msg = (f'High Court: {title}\n\nKind: decision\nDecided: {d}\nDate-basis: text: the date at the end of the decision\n'
               f'Court: {court}\nLanguage: en\nCorrects: {sha}\nSource: {re.search(r"- Source: (\S+)", body).group(1)}\nRetrieved: 2026-11-26\n')
        head_commit(f'{court} <high-court@rmicourts-org.invalid>', when, msg)
        put(new, body)

for c in commits:
    when = int(datetime.fromisoformat(c['date'] + 'T12:00:00+12:00').timestamp())
    court = COURTS[c['court']]
    subj = (f"{court.split(' of the')[0]}: {c['title']}" + (f", {c['number']}" if c['number'] else ''))[:200]
    tr = ['Kind: decision', f'Decided: {c["date"]}', f'Date-basis: {c["basis"]}', f'Court: {court}'] + \
         ([f"Case: {c['number']}"] if c['number'] else []) + [f"Language: {c['lang']}"] + c['extra'] + \
         [f"Source: {c['url']}", f'Retrieved: {RETRIEVED}']
    head_commit(f"{court} <{c['court']}@rmicourts-org.invalid>", when, subj + '\n\n' + '\n'.join(tr) + '\n')
    put(c['path'], c['body'])
out.close()
json.dump(held, open(os.path.join(ROOT, 'build3c-held.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print(len(commits), 'decisions', Counter(c['court'] for c in commits), 'corrections', len(corr_bodies), len(held), 'held',
      Counter(h['why'][:30] for h in held))
