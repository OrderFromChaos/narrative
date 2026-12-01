"""Rate of `the` per 100 words in the prose of each rule file, code and inline code left out."""
import re, sys, glob
groups = {'core': 'core/rules/*.md', 'page': 'page/rules/*.md', 'categories': 'page/categories/*.md',
          'python': 'lang/python/rules/*.md lang/python/architecture.md lang/python/tooling.md'}
tot_w = tot_t = 0
for g, pats in groups.items():
    w = t = 0
    for pat in pats.split():
        for f in glob.glob(pat):
            s = open(f).read()
            s = re.sub(r'```.*?```', '', s, flags=re.S); s = re.sub(r'`[^`]*`', '', s)
            ws = re.findall(r"[A-Za-z']+", s); w += len(ws); t += sum(x.lower() == 'the' for x in ws)
    tot_w += w; tot_t += t
    print(f'{g:11} {w:6} words  {t/w*100:5.1f} the/100')
print(f'{"all":11} {tot_w:6} words  {tot_t/tot_w*100:5.1f} the/100')
