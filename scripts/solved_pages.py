#!/usr/bin/env python3
"""Write SOLVED_PAGES.md: every solved Liber Primus page, decrypted, with how.

For each page: where it came from, the method and key, how solvers found it,
a rune-by-rune worked example you can follow by hand, the page as printed,
and the English. Every decryption here is computed (and checked against the
known answer) by this repo's code, not copied.

Usage:  python3 -I scripts/solved_pages.py [--sources DIR] [--out SOLVED_PAGES.md]
                                           [--pages-dir DIR]   # also write one .txt per page
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from lp import keystream                               # noqa: E402
from lp.alphabet import LETTERS, PRIMES, RUNES, N, to_letters   # noqa: E402
from lp.runetext import RuneText                       # noqa: E402
from verify_ground_truth import SOLUTIONS, decrypt     # noqa: E402

# Book page numbers follow rtkd/iddqd's index (0 = the "Liber Primus" cover,
# 2 = the "Intus" title page); image files are 00.jpg..74.jpg in iddqd.
PAGES = [
    dict(name='0_warning', title='A WARNING', where='book page 1 (image 01.jpg)',
         released='January 2014, the second onion of that year\'s puzzle. A growing hex '
                  'string, bit-flipped, held three JPEGs: "Liber Primus", "Intus" and '
                  '"Runes". "Runes" is this page.',
         method='**Atbash** — reverse the alphabet. Rune number *i* becomes rune 28 − *i* '
                '(ᚠ↔ᛠ, ᚢ↔ᛡ, ᚦ↔ᚣ …). No key.',
         found='Read straight through the Gematria Primus, the runes were gibberish. '
               'Solvers rearranged Cicada\'s 2013 Gematria Primus table so it ran '
               'backwards, and the page read as English. They then noticed most lines '
               'add up to prime numbers.'),
    dict(name='0_welcome', title='WELCOME (+ WISDOM, AN INSTRUCTION)',
         where='book pages 3–4',
         released='January 11, 2014, the third onion. Its leaked Apache "server-status" '
                  'page changed to a hex string holding two JPEGs.',
         method='**Vigenère** with the key **DIVINITY** (shifts 23, 10, 1, 10, 9, 10, 16, 26): '
                'subtract the key from each rune, cycling through the key. **Every plaintext '
                'ᚠ (F) was left unencrypted and does not use up a key letter.**',
         found='Found by trial and error. The word comes from the 2013 Parable — '
               '*"find the divinity within and emerge"* — published a year earlier. '
               'The F rule was spotted because the decryption kept going off the rails '
               'right after certain ᚠ runes.'),
    dict(name='0_wisdom', title='SOME WISDOM + KNOW THIS', where='book page 5',
         released='January 2014, the third onion, as an image alongside a magic square '
                  'hidden in leaked server data.',
         method='**Not encrypted.** Read each rune as its letter.',
         found='Read directly. The "KNOW THIS" table mixes numbers and words; replacing '
               'each word with its gematria value gives a perfect magic square (constant '
               '1033), matching numbers solvers had already pulled out of the server leak.'),
    dict(name='0_koan_1', title='A KOAN (+ AN INSTRUCTION)', where='book pages 6–9',
         released='January 2014, the fourth onion: a gzip file holding four images.',
         method='**Atbash, then shift +3**: reverse the alphabet, then move every rune 3 '
                'places forward (written in the code as "subtract 26", the same thing mod 29). '
                'No key word.',
         found='"A similar substitution to the one used in Onion 2" — solvers tried the '
               'Warning\'s reversed alphabet again, and the one-rune shift on top.'),
    dict(name='0_loss_of_divinity', title='THE LOSS OF DIVINITY (+ SOME WISDOM, AN INSTRUCTION)',
         where='book pages 10–13',
         released='January 2014, the sixth onion: a hexdump containing four JPEGs.',
         method='**Not encrypted.**',
         found='Read directly. Hidden messages in the same images asked solvers to submit '
               '"the three magic squares" and to set up their own hidden service before the '
               'next pages would be released.'),
    dict(name='jpg107-167', title='A KOAN (2)', where='book pages 14–15 (107.jpg, 167.jpg)',
         released='January 2014, the sixth onion, after solvers submitted the three magic '
                  'squares (3301, 1033, and a 1033 7×7 hidden in an MP3) and their hidden '
                  'service address.',
         method='**Vigenère** with **FIRFUMFERENFE** — CIRCUMFERENCE with every C replaced '
                'by F. F is a shift of 0, so 4 of every 13 runes come through unchanged. '
                '**Plaintext ᚠ left unencrypted** again (the F\'s in "OF" and in '
                '"CIRCUMFERENCE").',
         found='Frequency analysis looked almost like English except for A, R, S and T '
               '— a giveaway that some runes were not being shifted. The key word is the '
               'other key from the 2013 Parable — *"we must shed our own circumferences"* — '
               'and the page\'s own text says *"the I is the voice of the circumference"*.'),
    dict(name='jpg229', title='AN INSTRUCTION + KNOW THIS', where='book page 16 (229.jpg)',
         released='Delivered with the koan above.',
         method='**Not encrypted.**',
         found='Read directly. "KNOW THIS" is the 5×5 magic square whose rows, columns '
               'and diagonals all add up to 3301.'),
    dict(name='p56_an_end', title='AN END', where='book page 73 (main book page 56, 56.jpg)',
         released='May 2, 2014. Cicada contacted every solver\'s hidden service and pointed '
                  'them to a seventh onion holding the main book: 58 pages, 0.jpg–57.jpg.',
         method='**Stream cipher**: subtract φ(p) = p − 1 for successive primes '
                'p = 2, 3, 5, 7, 11 … (the "totient" of each prime), mod 29. The 4th of '
                'the page\'s five ᚠ runes is a plaintext F, left unencrypted.',
         found='SOME WISDOM had said *"THE PRIMES ARE SACRED. THE TOTIENT FUNCTION IS '
               'SACRED."* Solvers applied exactly that.'),
    dict(name='p57_parable', title='PARABLE', where='book page 74 (main book page 57, 57.jpg)',
         released='May 2014 with the main book — but its text first appeared in 2013, in '
                  'the ID tag of `761.mp3` ("The Instar Emergence").',
         method='**Not encrypted.**',
         found='Read directly. Its three lines add up to 1259, 1031 and 1229 — all prime — '
               'and their product is 1,595,277,641, the number printed with it in 2013.'),
]

KEYWORD_NAMES = {(23, 10, 1, 10, 9, 10, 16, 26): 'DIVINITY',
                 (0, 10, 4, 0, 1, 19, 0, 18, 4, 18, 9, 0, 18): 'FIRFUMFERENFE'}


def trace(indices, spec, limit):
    """Re-run the decryption step by step, recording each rune."""
    rows = []
    interrupts = spec.get('interrupts') or set()
    key = spec.get('key') or []
    primes = list(keystream.primes(len(indices) + 5))
    f_seen = 0
    k = 0
    for pos, c in enumerate(indices):
        is_irp = False
        if c == 0:
            f_seen += 1
            is_irp = f_seen in interrupts
        x = (28 - c) % N if spec.get('invert') else c
        if is_irp:
            p, op = c, 'plain F, left as is (key not used)'
        elif spec['kind'] == 'sequence':
            sh = (primes[k] - 1) % N
            p, op = (x - sh) % N, f'prime {primes[k]}: − φ = {primes[k] - 1} ≡ {sh}'
            k += 1
        elif key:
            sh = key[k % len(key)]
            p = (x - sh) % N
            pre = f'reverse → {x}, ' if spec.get('invert') else ''
            op = f'{pre}− key {RUNES[sh]} ({sh})'
            k += 1
        elif spec.get('invert'):
            p, op = x, f'28 − {c}'
        else:
            p, op = c, 'as is'
        rows.append((RUNES[c], c, op, p, RUNES[p], LETTERS[RUNES[p]]))
        if len(rows) >= limit:
            break
    return rows


def wrap(s, width=60):
    words, lines, cur = s.split(' '), [], ''
    for w in words:
        if len(cur) + len(w) + 1 > width and cur:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + ' ' + w).strip()
    if cur:
        lines.append(cur)
    return '\n'.join(lines)


def rune_text(path):
    raw = open(path, encoding='utf-8').read()
    return '\n'.join(line.rstrip() for line in raw.strip().splitlines())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--sources', default='/home/user/relikd/LiberPrayground')
    ap.add_argument('--out', default=os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'SOLVED_PAGES.md'))
    ap.add_argument('--pages-dir', default=None)
    args = ap.parse_args()

    out = []
    w = out.append
    w('# The solved pages of the Liber Primus — and how each was solved\n')
    w('Generated by `scripts/solved_pages.py`. Every decryption below is computed by this '
      "repo's code and checked rune-for-rune against the known answer; the history comes "
      'from the solvers\' 2014 write-ups and Cicada\'s signed messages (see RESEARCH.md).\n')
    w('## At a glance\n')
    w('| # | page | method | key |')
    w('|---|---|---|---|')
    for i, pg in enumerate(PAGES, 1):
        spec = SOLUTIONS[pg['name']]
        key = spec.get('key')
        kname = KEYWORD_NAMES.get(tuple(key), '') if key else ''
        if spec['kind'] == 'sequence':
            kname = 'φ(prime) = p − 1, for p = 2, 3, 5, 7 …'
        elif spec['kind'] == 'atbash+vigenere':
            kname = 'reverse alphabet, then +3'
        elif spec['kind'] == 'atbash':
            kname = 'reverse alphabet'
        method = {'plain': 'not encrypted', 'atbash': 'atbash',
                  'atbash+vigenere': 'atbash + shift', 'vigenere': 'Vigenère + F rule',
                  'sequence': 'prime-totient stream + F rule'}[spec['kind']]
        w(f'| {i} | {pg["title"]} | {method} | {kname or "—"} |')
    w('')
    w('Four of the nine are not encrypted at all. Of the five that are, every key was '
      'announced in plain English before it was needed: DIVINITY and CIRCUMFERENCE in a '
      '2013 parable, the totient in the book\'s own SOME WISDOM page.\n')

    w('## The alphabet: 29 runes, each worth a prime\n')
    w('Decrypting means doing arithmetic on rune *numbers* 0–28, wrapping around at 29.\n')
    w('| # | rune | letter | prime | | # | rune | letter | prime |')
    w('|---|---|---|---|---|---|---|---|---|')
    for i in range(15):
        right = (f'| {i + 15} | {RUNES[i + 15]} | {LETTERS[RUNES[i + 15]]} | {PRIMES[i + 15]} |'
                 if i + 15 < N else '| | | | |')
        w(f'| {i} | {RUNES[i]} | {LETTERS[RUNES[i]]} | {PRIMES[i]} | {right}')
    w('')
    w('*Subtracting a key*: rune number minus shift, plus 29 if it goes negative. '
      'Example: ᛞ (23) − ᛁ (10) = 13 = ᛈ.\n')

    for i, pg in enumerate(PAGES, 1):
        spec = SOLUTIONS[pg['name']]
        page = RuneText.from_page(args.sources, pg['name'])
        plain = decrypt(page, spec)
        expect = RuneText.from_page(args.sources, 'solved_' + pg['name']).indices
        assert plain == expect, pg['name']
        steps_all = trace(page.indices, spec, len(page.indices))
        assert [s[3] for s in steps_all] == plain, pg['name']
        steps = steps_all[:16]
        english = ' '.join(page.with_indices(plain).render().split())

        w(f'---\n\n## {i}. {pg["title"]}\n')
        w(f'**Where:** {pg["where"]}  ')
        w(f'**Released:** {pg["released"]}  ')
        w(f'**Method:** {pg["method"]}  ')
        w(f'**How it was found:** {pg["found"]}\n')
        if spec['kind'] != 'plain':
            w('**Do it yourself** — the first runes, step by step:\n')
            w('| # | printed rune | number | operation | result | rune | letter |')
            w('|---|---|---|---|---|---|---|')
            for n, (cr, ci, op, pi, pr, pl) in enumerate(steps, 1):
                w(f'| {n} | {cr} | {ci} | {op} | {pi} | {pr} | {pl} |')
            w('')
            first_f = next((k for k, st in enumerate(steps_all) if st[2].startswith('plain F')), None)
            if first_f is not None:
                lo = max(0, first_f - 3)
                w(f'**The F rule in action** — runes {lo + 1}–{first_f + 4}. The ᚠ at rune '
                  f'{first_f + 1} is a real plaintext F: it is copied as is, and the key does not '
                  'move on for it, so the next rune uses the key letter the F would have used:\n')
                w('| # | printed rune | number | operation | result | rune | letter |')
                w('|---|---|---|---|---|---|---|')
                for n in range(lo, min(first_f + 4, len(steps_all))):
                    cr, ci, op, pi, pr, pl = steps_all[n]
                    mark = '**' if n == first_f else ''
                    w(f'| {n + 1} | {mark}{cr}{mark} | {ci} | {mark}{op}{mark} | {pi} | {pr} | {pl} |')
                w('')
        w('**As printed:**\n')
        w('```')
        w(rune_text(os.path.join(args.sources, 'pages', pg['name'] + '.txt')))
        w('```\n')
        w('**Decrypted:**\n')
        w('> ' + wrap(english, 90).replace('\n', '\n> ') + '\n')

        if args.pages_dir:
            os.makedirs(args.pages_dir, exist_ok=True)
            with open(os.path.join(args.pages_dir, f'{i:02d}_{pg["name"]}.txt'), 'w',
                      encoding='utf-8') as f:
                f.write(f'{pg["title"]}\n{"=" * len(pg["title"])}\n\n')
                f.write(f'Where:    {pg["where"]}\nReleased: {pg["released"]}\n')
                f.write(f'Method:   {pg["method"].replace("**", "")}\n')
                f.write(f'Found:    {pg["found"].replace("*", "")}\n\n')
                f.write('AS PRINTED (runes)\n------------------\n')
                f.write(rune_text(os.path.join(args.sources, 'pages', pg['name'] + '.txt')))
                f.write('\n\nDECRYPTED (runes)\n-----------------\n')
                f.write(''.join(RUNES[v] for v in plain) + '\n\n')
                f.write('DECRYPTED (English)\n-------------------\n')
                f.write(wrap(english, 78) + '\n')

    w('---\n\n## A bonus solve: the next address was hidden with the book\'s own words\n')
    w('A small image hidden inside the WELCOME page (via OutGuess) held more runes. They '
      'were Vigenère-encrypted with a *running key* — the opening words of the WELCOME page '
      'itself, "WELCOME PILGRIM TO THE" — and decrypted to `avowyfgl5lkzfj3n.onion`, the '
      'address of the next onion. Once more, the key was text the solvers had just read.\n')
    w('## The 56 that are still unsolved\n')
    w('Main-book pages 0–55 (book pages 17–72), 12,956 runes in nine illustrated sections. '
      'They use the same 29 runes in real words, but each rune\'s meaning changes with its '
      'position, under a key that never repeats and an encoder that skips ahead in that key '
      'rather than repeat a rune. See THEMES.md, FINDINGS.md and HYPOTHESES.md for '
      'everything tested so far.\n')

    with open(args.out, 'w', encoding='utf-8') as f:
        f.write('\n'.join(out))
    print(f'wrote {args.out}')
    if args.pages_dir:
        print(f'wrote {len(PAGES)} page files to {args.pages_dir}')


if __name__ == '__main__':
    sys.exit(main())
