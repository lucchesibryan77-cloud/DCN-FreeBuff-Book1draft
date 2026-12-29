import re, os, sys, collections

ROOT = os.path.dirname(os.path.abspath(__file__))
CH = os.path.join(ROOT, 'Chapters')
ORDER = ['00-prologue.md'] + [f'ch{i:02d}.md' for i in range(1, 22)] + [f'interlude-{i:02d}.md' for i in range(1, 6)]
FILES = [os.path.join(CH, n) for n in ORDER]

PHRASES = [
    'the way a', 'the way you', 'the way someone', 'the way he', 'the way she', 'the way it',
    'as though', 'as if', 'like a man', 'like a woman', 'like someone', 'like a child',
    'said it like', 'said it as', 'for a long moment', 'for a moment', 'let out a breath',
    'let out the breath', 'drew a breath', 'exhaled', 'blinked', 'swallowed', 'nodded',
    'the particular', 'in a way that', 'something that', 'the kind of', 'the way',
    'almost', 'quite', 'very', 'really', 'just', 'simply', 'somehow', 'half a',
    'a long beat', 'a beat', 'the sort of', 'as much as', 'more than', 'one of those',
]

def norm(s):
    return re.sub(r'\s+', ' ', s)

def check_docs(texts):
    print('=== FILE STATS ===')
    for n, p in zip(ORDER, FILES):
        t = texts[p]
        words = len(re.findall(r"[A-Za-z0-9’'\-]+", t))
        lines = t.count('\n') + 1
        heads = [l for l in t.splitlines() if l.startswith('# ')]
        print(f'{n:22s} words={words:5d} lines={lines:4d} h1={len(heads)} {heads[0] if heads else "NO H1"}')

    print('\n=== DOUBLED WORDS ===')
    for n, p in zip(ORDER, FILES):
        t = texts[p]
        for m in re.finditer(r"\b([A-Za-z’']+)\s+\1\b", t, flags=re.I):
            line = t.count('\n', 0, m.start()) + 1
            s = max(0, m.start() - 40); e = min(len(t), m.end() + 40)
            print(f'{n}:{line}: ...{norm(t[s:e])}...')

    print('\n=== PUNCTUATION / SPACING ===')
    for n, p in zip(ORDER, FILES):
        t = texts[p]
        for i, line in enumerate(t.splitlines(), 1):
            if line.startswith('#') or line.startswith('|'):
                continue
            for m in re.finditer(r'\S {2,}\S', line):
                print(f'{n}:{i}: DOUBLE SPACE: {line[max(0,m.start()-30):m.end()+30]!r}')
            for m in re.finditer(r'\s+[,.;:!?](?=\s|$)', line):
                print(f'{n}:{i}: SPACE BEFORE PUNCT: {line[max(0,m.start()-30):m.end()+30]!r}')
            for m in re.finditer(r'[a-z]["”’)]?\.(?=[A-Z][a-z])', line):
                print(f'{n}:{i}: NO SPACE AFTER PERIOD: {line[max(0,m.start()-30):m.end()+30]!r}')
            if '"' in line and line.count('"') % 2 == 1:
                print(f'{n}:{i}: ODD STRAIGHT QUOTES: {line[:110]!r}')

    print('\n=== PHRASE COUNTS (per file, listed only if >= threshold) ===')
    thresh = {'the way a': 2, 'the way you': 3, 'the way someone': 2, 'the way he': 4, 'the way she': 4,
              'the way it': 4, 'as though': 4, 'as if': 3, 'like a man': 2, 'like a woman': 2,
              'like someone': 2, 'like a child': 2, 'said it like': 2, 'said it as': 2,
              'for a long moment': 2, 'for a moment': 3, 'let out a breath': 1, 'let out the breath': 1,
              'drew a breath': 1, 'blinked': 6, 'swallowed': 6, 'nodded': 8, 'the particular': 2,
              'in a way that': 2, 'something that': 4, 'the kind of': 4, 'the way': 10, 'almost': 10,
              'quite': 10, 'very': 10, 'really': 10, 'just': 25, 'simply': 4, 'somehow': 3, 'half a': 4,
              'a long beat': 2, 'a beat': 4, 'the sort of': 3, 'as much as': 3, 'more than': 10,
              'one of those': 2}
    for n, p in zip(ORDER, FILES):
        t = texts[p]
        low = t.lower()
        hits = []
        for ph in PHRASES:
            c = low.count(ph)
            if c >= thresh.get(ph, 2):
                hits.append(f'{ph}={c}')
        if hits:
            print(f'{n}: ' + '; '.join(hits))

    print('\n=== REPEATED 4-WORD NGRAMS IN ONE FILE (>=3, non-dialogue-ish filter) ===')
    for n, p in zip(ORDER, FILES):
        words = re.findall(r"[a-z’']+", texts[p].lower())
        cnt = collections.Counter(tuple(words[i:i+4]) for i in range(len(words)-3))
        reps = [(c, ' '.join(g)) for g, c in cnt.items() if c >= 3]
        reps.sort(reverse=True)
        if reps:
            print(f'-- {n}')
            for c, g in reps[:12]:
                print(f'   {c}x  {g}')

    print('\n=== ' + '"..." vs ellipsis char ===')
    for n, p in zip(ORDER, FILES):
        t = texts[p]
        c3 = t.count('...')
        if c3:
            print(f'{n}: literal "..." x{c3}')

    print('\n=== LINE BANK VERBATIM CHECK ===')
    lb = open(os.path.join(ROOT, 'Archive', 'line-bank.md'), encoding='utf-8').read()
    sec = None
    entries = []
    for line in lb.splitlines():
        m = re.match(r'^## (Chapter (\d+)|Other)', line)
        if m:
            sec = int(m.group(2)) if m.group(2) else None
            in_other = line.startswith('## Other')
            continue
        if line.startswith('| "') and sec:
            cell = line.split('|')[1].strip()
            if cell.startswith('"') and cell.endswith('"'):
                entries.append((sec, cell[1:-1]))
    # chapter file map for ch 17 etc.
    pool = ''
    for n, p in zip(ORDER, FILES):
        pool += '\n' + texts[p]
    def variants(q):
        v = [q]
        v.append(q.replace('’', "'").replace('“', '"').replace('”', '"'))
        v.append(norm(v[-1]))
        return v
    pool_v = [pool, pool.replace('’', "'").replace('“', '"').replace('”', '"'), norm(pool.replace('’', "'").replace('“', '"').replace('”', '"'))]
    missing = 0
    for sec, q in entries:
        ok = any(any(v in pv for pv in pool_v) for v in variants(q))
        if not ok:
            missing += 1
            print(f'MISSING (Ch {sec}): {q!r}')
    print(f'line-bank quoted entries checked: {len(entries)}, missing: {missing}')

def load(base):
    texts = {}
    for n, p in zip(ORDER, FILES):
        fp = os.path.join(base, n)
        texts[p] = open(fp, encoding='utf-8').read()
    return texts

if __name__ == '__main__':
    base = sys.argv[1] if len(sys.argv) > 1 else CH
    texts = load(base)
    check_docs(texts)
