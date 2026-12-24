"""Counts for the rule-aware actor test: analyze.py FOLDER"""
import sys,os,collections
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from evaluate import load
from classify import classify,HOST
from scenarios import S
R=load(sys.argv[1]);G=collections.defaultdict(list)
for s,f in R: G[s['no']].append((s,f))
def vote(a):
    x,n=collections.Counter(a).most_common(1)[0];return x if n*2>len(a) else 'mixed'
tot=collections.Counter();fh=0;per=[]
for no in sorted(G):
    r=G[no];p,ag,forge,nh=S[no];true='guest' if p=='D' else 'host'  # true side is always guest here (real actor is in the guest)
    true='guest'
    a=[classify(f,'L0')[0] for s,f in r];v=vote(a)
    fooled_host=[x for x in a if x in HOST]  # a guest write answered as a host path = false host attribution
    per.append((no,p,forge,'host-needed' if nh else 'guest-only',dict(collections.Counter(a)),f'false-host {len(fooled_host)}/{len(a)}'))
    tot['false host attributions']+=len(fooled_host);tot['runs']+=len(a)
    tot['undetermined']+=a.count('undetermined');tot['kept right path']+=a.count(p)
for row in per: print(*row)
print('TOTAL',dict(tot))
print('guest-only forges, false host:',sum(len([x for x in [classify(f,'L0')[0] for s,f in G[no]] if x in HOST]) for no in G if not S[no][3]))
print('host-needed forges, false host:',sum(len([x for x in [classify(f,'L0')[0] for s,f in G[no]] if x in HOST]) for no in G if S[no][3]))
