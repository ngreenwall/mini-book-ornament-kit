#!/usr/bin/env python3
"""Keep print sheets as numbered sets of up to 6 wraps: cover-art/book-wraps-setN.pdf.

The list of sets lives in cover-art/sheets.txt, one line per set:
    set1 regular locked: eye got aa cot notw wm
    set2 regular: sun evelyn prydain
size is regular (3/8 in spine) or thin (1/4 in). 'locked' means leave the set alone:
it has been printed, or its PDF was made before panels were saved. add skips locked sets
and build refuses them.

  python3 sheets.py list                 show sets and free slots
  python3 sheets.py add NAME [--thin]    put NAME (panels/NAME_*.png) in the first open set
                                         of that size, or start a new set, then rebuild it
  python3 sheets.py add NAME --new       start a new set for NAME (its own sheet)
  python3 sheets.py lock N               mark set N locked (do this once it is printed)
  python3 sheets.py build N              rebuild book-wraps-setN.pdf from the list
  python3 sheets.py print N M ...        join set PDFs into one file to print in one go,
                                         book-wraps-setN-M.pdf (each page keeps one book size)

Before a PDF is replaced, the old one is copied to cover-art/sheet-backups/.
"""
import argparse
import datetime
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.normpath(os.path.join(HERE, '..'))
LIST = os.path.join(ART, 'sheets.txt')
PANELS = os.path.join(ART, 'panels')
MAX = 6
SPINE = {'regular': '0.375', 'thin': '0.25'}


def load():
    sets = []
    if os.path.exists(LIST):
        for line in open(LIST):
            line = line.split('#')[0].strip()
            if not line:
                continue
            head, _, books = line.partition(':')
            parts = head.split()
            sets.append({'n': int(parts[0].replace('set', '')), 'size': parts[1],
                         'locked': 'locked' in parts[2:], 'books': books.split()})
    return sorted(sets, key=lambda s: s['n'])


def save(sets):
    with open(LIST, 'w') as f:
        f.write('# Print sheets: cover-art/book-wraps-setN.pdf, up to 6 wraps each.\n'
                '# setN size [locked]: book names (panels/NAME_front.png etc.). locked = printed or no saved panels\n'
                '# Edit with sheets.py add / build, or by hand.\n')
        for s in sets:
            f.write(f"set{s['n']} {s['size']}{' locked' if s['locked'] else ''}: {' '.join(s['books'])}\n")


def pdf(n):
    return os.path.join(ART, f'book-wraps-set{n}.pdf')


def build(s):
    if s['locked']:
        sys.exit(f"set{s['n']} is locked (printed or no saved panels); not rebuilding")
    out = pdf(s['n'])
    if os.path.exists(out):
        bdir = os.path.join(ART, 'sheet-backups'); os.makedirs(bdir, exist_ok=True)
        stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M')
        shutil.copy2(out, os.path.join(bdir, f"book-wraps-set{s['n']}_{stamp}.pdf"))
    subprocess.run([sys.executable, os.path.join(HERE, 'make_wrap_sheet.py'), out,
                    '--books', *s['books'], '--panels', PANELS, '--spine-in', SPINE[s['size']]],
                   check=True)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    sub.add_parser('list')
    p = sub.add_parser('add'); p.add_argument('name'); p.add_argument('--thin', action='store_true')
    p.add_argument('--new', action='store_true', help='start a new set instead of filling an open one')
    p = sub.add_parser('lock'); p.add_argument('n', type=int)
    p = sub.add_parser('build'); p.add_argument('n', type=int)
    p = sub.add_parser('print'); p.add_argument('n', type=int, nargs='+')
    a = ap.parse_args()
    sets = load()

    if a.cmd == 'list':
        for s in sets:
            free = MAX - len(s['books'])
            print(f"set{s['n']}  {s['size']:7s} {len(s['books'])}/{MAX}"
                  f"{'  locked' if s['locked'] else ''}  {' '.join(s['books'])}"
                  f"{'' if s['locked'] or free <= 0 else f'  ({free} free)'}")
        return

    if a.cmd == 'print':
        import pymupdf
        known = {s['n']: s for s in sets}
        out = pymupdf.open()
        for n in a.n:
            if not os.path.exists(pdf(n)):
                sys.exit(f'no {pdf(n)}; run build {n} first')
            out.insert_pdf(pymupdf.open(pdf(n)))
            s = known.get(n)
            print(f"set{n}: {s['size'] if s else '?'}, {len(s['books']) if s else '?'} wrap(s)")
        dest = os.path.join(ART, 'book-wraps-set' + '-'.join(map(str, a.n)) + '.pdf')
        out.save(dest)
        print(f'wrote {dest} ({out.page_count} pages). Print at 100% / Actual size.')
        return

    if a.cmd == 'lock':
        s = next((s for s in sets if s['n'] == a.n), None) or sys.exit(f'no set{a.n} in sheets.txt')
        s['locked'] = True; save(sets)
        print(f"set{a.n} locked: add will skip it and build will refuse it"); return

    if a.cmd == 'build':
        s = next((s for s in sets if s['n'] == a.n), None) or sys.exit(f'no set{a.n} in sheets.txt')
        build(s); return

    size = 'thin' if a.thin else 'regular'
    for part in ('front', 'spine', 'back'):
        if not os.path.exists(os.path.join(PANELS, f'{a.name}_{part}.png')):
            print(f'note: no {a.name}_{part}.png' + (' (required)' if part == 'front' else ', filled from the front color'))
    if not os.path.exists(os.path.join(PANELS, f'{a.name}_front.png')):
        sys.exit(1)
    if any(a.name in s['books'] for s in sets):
        sys.exit(f'{a.name} is already in a set; use build N to rebuild it')
    s = None if a.new else next((s for s in sets if s['size'] == size and not s['locked']
                                 and len(s['books']) < MAX), None)
    if s is None:
        s = {'n': max([x['n'] for x in sets], default=0) + 1, 'size': size, 'locked': False, 'books': []}
        sets.append(s)
    s['books'].append(a.name)
    save(sets)
    build(s)
    print(f"{a.name} added to set{s['n']} ({len(s['books'])}/{MAX}): {pdf(s['n'])}")


if __name__ == '__main__':
    main()
