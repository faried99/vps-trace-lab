"""python3 analyze.py DIR : tables for RQ1 to RQ3 (see PLAN.md)."""
import sys,json,collections
import numpy as np
from scipy.stats import beta,binomtest
from evaluate import load
from classify import classify,view,inside,HOST
from baselines import proximity,login
P=['A1','A2','B','C','D'];side=lambda p:'guest' if p=='D' else 'host' if p in HOST else '?'
def ci(k,n): return (0 if k==0 else beta.ppf(.025,k,n-k+1),1 if k==n else beta.ppf(.975,k+1,n-k))
def s(k,n): a,b=ci(k,n);return f'{k}/{n} = {100*k/n:.1f}% ({100*a:.1f} to {100*b:.1f})'
def mcn(a,b):
    x=int(sum(a&~b));y=int(sum(~a&b));return x,y,binomtest(x,x+y).pvalue if x+y else 1.
def holm(ps):
    o=np.argsort(ps);r=np.empty(len(ps));m=0
    for i,j in enumerate(o): m=max(m,(len(ps)-i)*ps[j]);r[j]=min(1,m)
    return r
R=load(sys.argv[1]);T=np.array([x['path'] for x,_ in R]);M=np.array([x['T'] for x,_ in R]);print('runs',len(R))
A={L:np.array([classify(f,L)[0] for _,f in R]) for L in('L0','L1','L2','L3')}
print('\nRQ1 traces');tr=collections.defaultdict(list)
for x,f in R:
    v=view(f,'L0');k=f['key']
    tr['key file time in a clean shutdown gap'].append(any(inside(v['c'],a,b) for a,b in v['gaps']))
    tr['zero fractions of a second'].append(v['ns0']);tr['inode generation zero'].append(v['gen']==0)
    tr['one mount more than recorded boots'].append(bool(v['ci']) and v['mounts']-len(v['ci'])==1)
    tr['agent log names the key file'].append(bool(v['agent']))
    tr['key in cloud-init data'].append(v['cloudkey'])
    tr['other SSH session open at the change'].append(any(q[0]-1<=v['c'][0]<=q[1]+1 for q in v['other']))
    tr['modification time differs from change time by over 1 s'].append(abs(k['m']-k['c'])>1)
for n,a in tr.items():
    a=np.array(a);print(' ',n)
    for p in P: print('    ',p,*[f'T{t} {int(a[(T==p)&(M==t)].sum())}/{int(((T==p)&(M==t)).sum())}' for t in(0,1,2)])
print('\nRQ2');ok=A['L0']==T;und=A['L0']=='undetermined'
print('right',s(ok.sum(),len(T)),'| undetermined',s(und.sum(),len(T)),'| wrong',s((~ok&~und).sum(),len(T)))
D=T=='D';print('D blamed on host',s(sum(a in HOST for a in A['L0'][D]),D.sum()));H=~D
print('host paths blamed on guest',s((A['L0'][H]=='D').sum(),H.sum()))
S=np.array([side(p) for p in T]);sr=np.array([side(a) for a in A['L0']]);B={'proximity':np.array([proximity(f) for _,f in R]),'login':np.array([login(f) for _,f in R])}
print('rules side right',s((sr==S).sum(),len(S)),'side wrong',s(((sr!=S)&(sr!='?')).sum(),len(S)));pv=[]
for n,b in B.items():
    x,y,p=mcn(sr==S,b==S);pv.append(p);print(n,'side right',s((b==S).sum(),len(S)),'D blamed on host',s((b[D]=='host').sum(),D.sum()),'discordant',x,y,'p',p)
print('holm',holm(pv))
for p in P: print(' ',p,*[f"T{t}: right {int((ok&(T==p)&(M==t)).sum())} und {int((und&(T==p)&(M==t)).sum())} n {int(((T==p)&(M==t)).sum())} |" for t in(0,1,2)])
print('\nRQ3');rng=np.random.default_rng(1);ix=rng.integers(0,len(T),(10000,len(T)));pv=[]
for L in A:
    o=A[L]==T;u=A[L]=='undetermined';w=~o&~u;print(L,'right',s(o.sum(),len(T)),'und',s(u.sum(),len(T)),'wrong',s(w.sum(),len(T)),'D->host',s(sum(a in HOST for a in A[L][D]),D.sum()))
    print('    right by T',*[f'T{t} {int(o[M==t].sum())}/{int((M==t).sum())}' for t in(0,1,2)],'wrong by T',*[int(w[M==t].sum()) for t in(0,1,2)])
    if L!='L0':
        d=ok.astype(float)-o;q=np.percentile(d[ix].mean(1),[2.5,97.5])*100;x,y,p=mcn(ok,o);pv.append(p);print(f'    drop {100*d.mean():.1f} points ({q[0]:.1f} to {q[1]:.1f}) discordant {x} {y} p {p:.3g}')
print('holm',holm(pv));json.dump({L:A[L].tolist() for L in A}|{'rid':[x['rid'] for x,_ in R]},open(sys.argv[1]+'/answers.json','w'))
