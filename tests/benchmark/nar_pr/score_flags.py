"""Score the round 14 bodies of #3312 against the user's flags of rounds 8 to 12. Written before the bodies exist."""
import re, sys
from pathlib import Path
BASE = Path('/home/order/.local/share/narrative/eval-private/pr/trials/round14')
# automatic checks: (flag, round flagged, regex that finds a recurrence)
AUTO = [
    ('unchanged size range 3 to 15', 8, r'3 to 15|3-15'),
    ('repro steps for a bug with an issue', 8, r'(?i)to reproduce'),
    ('request to the reviewer', 9, r'(?i)please (rule|review|confirm)|rule on the'),
    ('negative form for EV glass', 9, r"(?i)doesn't need an entry|without an entry|counts without"),
    ('restart sentence', 10, r'(?i)restart'),
    ('Range cell of a list option', 10, r"\|\s*`?allowedBlocks`?\s*\|[^|\n]*\|[^|\n]*\|\s*`?<"),
    ('long plascrete phrase', 7, r'(?i)other than plascrete|in place of plascrete|replace plascrete in place'),
    ('default entry names listed', 11, r'tile\.openblocks|BW_GlasBlocks|tile\.blockTravelAnchor'),
    ('door half wording', 11, r'(?i)top half|bottom half'),
]
def words(t):
    nc = re.sub(r'```.*?```', '', t, flags=re.S)
    return nc, len(re.findall(r"[A-Za-z']+", nc))
for run in ['runA', 'runB', 'runC']:
    f = BASE / run / 'GT5-Unofficial_3312.md'
    if not f.exists():
        print(run, 'missing'); continue
    t = f.read_text()
    nc, n = words(t)
    w = re.findall(r"[A-Za-z']+", re.sub(r'`[^`]*`', '', nc))
    print(f'== {run}: {n} words, the/100 {sum(x.lower()=="the" for x in w)/len(w)*100:.1f}')
    for name, rnd, pat in AUTO:
        hits = re.findall(pat, t)
        print(f'   {"RECUR" if hits else "ok   "} r{rnd} {name} ({len(hits)})')
    print('   headings:', [l for l in t.splitlines() if l.startswith('## ')])
