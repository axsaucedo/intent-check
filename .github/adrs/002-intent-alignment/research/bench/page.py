"""Makes the phactory page of the bench: the ten rows drawn at random, and up to ten more whose tests say `ref: tmux`. page.py PHACTORY OUT, with ten.md beside OUT.

The key: of the tests named here that say tmux, only c02 asks tmux."""
import re,sys
ph,out=sys.argv[1:]
from pathlib import Path
rows=[l for l in (Path(ph)/'adrs/features.md').read_text().split('\n') if l.startswith('| ') and '`' in l]
wf={p.name.split('-')[0]:p for p in (Path(ph)/'tests/workflows').glob('*.wf')}
tmux={k for k,p in wf.items() if re.search(r'^ref:.*tmux',p.read_text(),re.M)}
print(len(tmux),sorted(tmux))
ten=[l.split(' | ',1)[1] for l in Path(sys.argv[2]).with_name('ten.md').read_text().split('\n') if re.match(r'\| \d+ \|',l)]
def ids(l): return set(re.findall(r'`([a-z]\d+[a-z]?)`',l.rsplit('|',2)[1]))&set(wf)
more=[l[2:] for l in rows if '`c02`' in l]
got=set().union(*map(ids,ten))&tmux
for l in rows:
    new=(ids(l)&tmux)-got
    if new and l[2:] not in ten and len(more)<10: more.append(l[2:]); got|=new
print(len(ten),len(more),sorted(got))
Path(out).write_text('# Things you can do with ph\n\n| # | What you can do, and why | How | Proof |\n|---|---|---|---|\n'+''.join(f'| {i} | {l}\n' for i,l in enumerate(ten+more,1)))
