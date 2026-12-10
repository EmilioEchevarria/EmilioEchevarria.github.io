"""Summarise books.csv and check it for mistakes before publishing.

    python check_books.py              summary + checks
    python check_books.py borges       also list the books matching a word
                                       (country, author or title)

The map page reads books.csv directly, so this script is optional: it only
tells you what is in the file and catches mistakes the map would hide, such
as a country name it can't place (that country would just not be drawn).
Only the standard library is used. Exit code 1 means there were errors.
"""
import csv
import difflib
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
CSV = HERE / 'books.csv'


def fold(s):
    """Lower-case, accents removed: 'Cortázar' -> 'cortazar'."""
    return ''.join(c for c in unicodedata.normalize('NFD', s.casefold()) if not unicodedata.combining(c))


def map_names():
    """Country names the map can place: Natural Earth names plus the aliases in books-map.js."""
    topo = json.loads((HERE / 'world.json').read_text(encoding='utf-8'))
    names = {g['properties']['name'].casefold() for g in topo['objects']['countries']['geometries']}
    js = (HERE / 'books-map.js').read_text(encoding='utf-8')
    m = re.search(r'/\* aliases-start \*/(.*?)/\* aliases-end \*/', js, re.S)
    aliases = {k.casefold(): v for k, v in json.loads(m.group(1)).items()} if m else {}
    return names, aliases


def main():
    try:
        text = CSV.read_text(encoding='utf-8-sig')
    except UnicodeDecodeError:
        sys.exit('books.csv is not saved as UTF-8, so accents would break on the website.\n'
                 'In Excel use File > Save As > "CSV UTF-8 (Comma delimited)".')
    reader = csv.DictReader(text.splitlines())
    missing_cols = {'country', 'author', 'title'} - set(reader.fieldnames or [])
    if missing_cols:
        sys.exit('books.csv needs the columns country, author, title (missing: %s)' % ', '.join(sorted(missing_cols)))

    rows, errors, warnings = [], [], []
    for line, r in enumerate(reader, start=2):
        r = {k: (v or '').strip() for k, v in r.items() if k}
        if not (r['country'] and r['author'] and r['title']):
            errors.append('line %d: country, author and title are all needed: %s' % (line, ','.join(r.values())))
            continue
        r['line'] = line
        rows.append(r)

    # Countries the map can't place
    names, aliases = map_names()
    for country in sorted({r['country'] for r in rows}):
        if country.casefold() not in names and aliases.get(country.casefold(), '').casefold() not in names:
            close = difflib.get_close_matches(country.casefold(), list(names) + list(aliases), n=1, cutoff=0.6)
            hint = ' (did you mean "%s"?)' % close[0].title() if close else ''
            lines = ', '.join(str(r['line']) for r in rows if r['country'] == country)
            errors.append('"%s" is not a country the map knows%s; line %s. '
                          'Use the English name, or add a spelling to ALIASES in books-map.js.' % (country, hint, lines))

    # The same book twice
    seen = {}
    for r in rows:
        key = (fold(r['author']), fold(r['title']))
        if key in seen:
            warnings.append('line %d repeats line %d: %s, %s' % (r['line'], seen[key], r['title'], r['author']))
        else:
            seen[key] = r['line']

    # One author under two countries
    countries_of = defaultdict(set)
    for r in rows:
        countries_of[r['author']].add(r['country'])
    for author, cs in sorted(countries_of.items()):
        if len(cs) > 1:
            warnings.append('%s is listed under %s' % (author, ' and '.join(sorted(cs))))

    # Probably the same author spelled two ways (Chekhov / Checkhov, Tolstoy / Tolstoi)
    authors = sorted(countries_of)
    for i, a in enumerate(authors):
        for b in authors[i + 1:]:
            if difflib.SequenceMatcher(None, fold(a), fold(b)).ratio() > 0.85:
                warnings.append('"%s" and "%s" look like the same author' % (a, b))

    # ---- Summary ----
    per_country = Counter(r['country'] for r in rows)
    per_author = Counter((r['author'], r['country']) for r in rows)
    print('%d books, %d authors, %d countries\n' % (len(rows), len(countries_of), len(per_country)))
    print('Books per country')
    top = max(per_country.values(), default=1)
    width = max((len(c) for c in per_country), default=0)
    for country, n in sorted(per_country.items(), key=lambda kv: (-kv[1], kv[0])):
        print('  %-*s %3d  %s' % (width, country, n, '#' * max(1, round(30 * n / top))))
    several = [(a, c, n) for (a, c), n in per_author.most_common() if n > 1]
    if several:
        print('\nAuthors with more than one book')
        for a, c, n in several:
            print('  %d  %s (%s)' % (n, a, c))
    notes = [(r['author'], r['note']) for r in rows if r.get('note')]
    if notes:
        print('\nNotes')
        for a, note in dict(notes).items():
            print('  %s: %s' % (a, note))

    # ---- Search ----
    if len(sys.argv) > 1:
        q = fold(' '.join(sys.argv[1:]))
        hits = [r for r in rows if q in fold(r['country']) or q in fold(r['author']) or q in fold(r['title'])]
        print('\nMatching "%s" (%d)' % (' '.join(sys.argv[1:]), len(hits)))
        for r in hits:
            print('  %s, %s (%s)' % (r['title'], r['author'], r['country']))

    # ---- Problems ----
    print()
    for w in warnings:
        print('warning: ' + w)
    for e in errors:
        print('ERROR: ' + e)
    if not warnings and not errors:
        print('No problems found.')
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
