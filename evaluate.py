import sys,glob,json,collections
from parse import parse
from classify import classify,HOST
from baselines import proximity,login
def load(d):
    o=[]
    for t in sorted(glob.glob(d+'/truth/*.json')):
        s=json.load(open(t))
        if s['status']!='ok': print('failed run',s['rid'],s['path'],s['status']);continue
        o.append((s,parse(t.replace('/truth/','/evidence/').replace('.json','.txt.gz'))))
    return o
if __name__=='__main__':
    R=load(sys.argv[1])
    for L in('L0','L1','L2','L3'):
        c=collections.Counter()
        for s,f in R: 
            a,why=classify(f,L);c[s['path'],s['T'],a]+=1
            if L=='L0' and a!=s['path']: print(s['rid'],s['path'],s['agent'] if s['path']=='B' else '',*[s[k] for k in('T','os','event','when','late','admin','adm_pw')],'->',a,why)
        print(L)
        for p in('A1','A2','B','C','D'):
            print(' ',p,*[f"T{t}:"+' '.join(f"{a}={c[p,t,a]}" for a in('A1','A2','B','C','D','undetermined') if c[p,t,a]) for t in(0,1,2)],sep=' | ')
    side=lambda p:'guest' if p=='D' else 'host'
    for n,b in(('proximity',proximity),('login',login)): print(n,collections.Counter((side(s['path']),b(f)) for s,f in R))
