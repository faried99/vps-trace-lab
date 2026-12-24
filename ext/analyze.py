"""Counts for the filled-in scenarios: analyze.py FOLDER"""
import sys,os,collections
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from evaluate import load
from classify import classify,bad,HOST
from baselines import proximity,login
true=lambda p:'guest' if p=='D' else 'host'
R=load(sys.argv[1]);G=collections.defaultdict(list)
for s,f in R: G[s['no']].append((s,f))
def vote(a):
    x,n=collections.Counter(a).most_common(1)[0];return x if n>=3 else 'mixed'
T=collections.defaultdict(collections.Counter)
for no in sorted(G):
    r=G[no];p=r[0][0]['path']
    if p=='E': print(no,'control, foreign key seen in',sum(bad(f) is not None for s,f in r),'of',len(r));continue
    o=[]
    for L in('L0','L1','L2','L3'):
        a=[classify(f,L)[0] for s,f in r];v=vote(a) if len(a)>=3 else a[0];o.append(v)
        T[L]['undetermined' if v=='undetermined' else 'mixed' if v=='mixed' else 'right path' if v==p else 'right side' if true(v)==true(p) else 'wrong side']+=1
        if L=='L0': c=dict(collections.Counter(classify(f,L) for s,f in r))
    b=[]
    for n,g in(('proximity',proximity),('login',login)):
        a=[g(f) for s,f in r];v=vote(a) if len(a)>=3 else a[0];b.append(v);T[n]['right' if v==true(p) else 'wrong']+=1
    T['always host']['right' if p!='D' else 'wrong']+=1
    print(no,p,r[0][0]['agent'],c,o,b)
for k,v in T.items(): print(k,dict(v))
