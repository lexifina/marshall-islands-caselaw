"""Correction (2026-11-27): decisions dated by the PDF file's creation date.

The first build dated decisions without a listing, file-name or "Dated ..." date by the PDF's creation date, which is
when the file was made, not when the decision was given. This removes them in one `Kind: correction` commit and adds
back each one whose own text gives its date (the last "Dated / Entered / Date" line, including "this Nth day of
Month, YYYY" and "D Month YYYY" forms, or a decision date in the caption); the rest are held.
Usage: fix_pdf_dates.py <repo.git> <out.fi>
"""
import json
import re
import subprocess
import sys
from datetime import datetime

GITDIR, OUT = sys.argv[1], sys.argv[2]
MONTHS = 'January|February|March|April|May|June|July|August|September|October|November|December'


def git(*a):
    return subprocess.run(['git', '--git-dir', GITDIR] + list(a), capture_output=True, text=True, encoding='utf-8').stdout


def pd(s):
    s = re.sub(r'[,\s]+', ' ', s).strip().title()
    for fmt in ('%B %d %Y', '%d %B %Y'):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    return None


PAT = re.compile(r'(?:DATED|ENTERED|DECIDED|ISSUED|Date)\b[^A-Za-z0-9]{0,8}(?:at\s+Majuro[^,]{0,40},\s*)?(?:(?:on\s+)?this\s+)?'
                 r'(?:(\d{1,2})(?:st|nd|rd|th)?\s+day\s+of\s+(' + MONTHS + r'),?\s+(\d{4})|((?:' + MONTHS + r')\s+\d{1,2},?\s+\d{4})|(\d{1,2}\s+(?:' + MONTHS + r'),?\s+\d{4}))', re.I)

log = git('log', '--format=%H%x1f%an%x1f%ae%x1f%B%x1e', 'refs/heads/main')
items = []
for rec in log.split('\x1e'):
    rec = rec.strip('\n')
    if not rec:
        continue
    sha, an, ae, body = rec.split('\x1f')
    if not re.search(r'^Date-basis: pdf', body, re.M):
        continue
    files = git('show', '--name-only', '--format=', sha).split()
    if len(files) != 1:
        continue
    items.append({'sha': sha, 'an': an, 'ae': ae, 'body': body, 'path': files[0]})

tree = set(git('ls-tree', '-r', '--name-only', 'refs/heads/main').split('\n'))
fixed, held = [], []
for it in items:
    if it['path'] not in tree:
        continue
    text = git('show', f'refs/heads/main:{it["path"]}')
    paras = text.split('\n\n')
    tail = ' '.join(paras[-25:])
    d = None
    ms = list(PAT.finditer(tail))
    if ms:
        m = ms[-1]
        d = pd(f'{m.group(2)} {m.group(1)} {m.group(3)}') if m.group(1) else pd(m.group(4) or m.group(5))
    if not d or not (1979 <= d.year <= 2026):
        held.append({'path': it['path'], 'why': 'no decision date in the text'})
        continue
    d = d.isoformat()
    court_dir = it['path'].split('/')[0]
    new = f'{court_dir}/{d[:4]}/' + it['path'].rsplit('/', 1)[1]
    text2 = re.sub(r'^- Date: .*$', f'- Date: {d}', text, count=1, flags=re.M)
    fixed.append(dict(it, date=d, new=new, text=text2))

out = open(OUT, 'wb')
now = int(datetime.fromisoformat('2026-11-27T12:00:00+12:00').timestamp())
msg = (f'Decisions dated by the PDF file\'s creation date: removed, those that print their date added again\n\n'
       f'{len(items)} decisions had been dated by their PDF file\'s creation date, which is when the file was made, not '
       f'when the decision was given. They are removed here. The next {len(fixed)} commits add back those whose text prints '
       f'the decision date; {len(held)} stay out until a date is found.\n\nKind: correction\n'
       'Reason: dated by file creation date, not by decision date\n' + ''.join(f'Corrects: {it["sha"]}\n' for it in items))
m = msg.encode('utf-8')
out.write(b'commit refs/heads/main\n')
out.write(f'author Lexifina <marshall-islands-caselaw@lexifina.com> {now} +1200\n'.encode())
out.write(f'committer Lexifina <marshall-islands-caselaw@lexifina.com> {now} +1200\n'.encode())
out.write(f'data {len(m)}\n'.encode() + m + b'\nfrom refs/heads/main^0\n')
for it in items:
    if it['path'] in tree:
        out.write(f'D {it["path"]}\n'.encode('utf-8'))
out.write(b'\n')
for it in sorted(fixed, key=lambda x: (x['date'], x['new'])):
    when = int(datetime.fromisoformat(it['date'] + 'T12:00:00+12:00').timestamp())
    body = re.sub(r'^Decided: .*$', f'Decided: {it["date"]}', it['body'], flags=re.M)
    body = re.sub(r'^Date-basis: .*$', 'Date-basis: text: the date at the end of the decision', body, flags=re.M)
    body = body.rstrip('\n') + f'\nCorrects: {it["sha"]}\n'
    mm = body.encode('utf-8')
    out.write(b'commit refs/heads/main\n')
    out.write(f'author {it["an"]} <{it["ae"]}> {when} +1200\n'.encode('utf-8'))
    out.write(f'committer Lexifina <marshall-islands-caselaw@lexifina.com> {when} +1200\n'.encode())
    out.write(f'data {len(mm)}\n'.encode() + mm + b'\n')
    t = it['text'].encode('utf-8')
    out.write(f'M 100644 inline {it["new"]}\n'.encode('utf-8') + f'data {len(t)}\n'.encode() + t + b'\n\n')
out.close()
print(len(items), 'pdf-dated;', len(fixed), 're-dated;', len(held), 'held')
for it in fixed[:10]:
    print(it['date'], it['new'])
json.dump(held, open(OUT + '.held.json', 'w', encoding='utf-8'), indent=1)
