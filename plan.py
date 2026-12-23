"""Run list: python3 plan.py dev|main|control SHARD SHARDS"""
import random,sys,itertools
def plan(kind):
    base,reps={'dev':(1000,8),'main':(20000,30),'control':(90000,30)}[kind];r=random.Random(base);o=[]
    combos=list(itertools.product(['22','24'],'PGFI',['before','after']))
    cells=[('E',0)] if kind=='control' else [(p,t) for p in('A1','A2','B','C','D') for t in(0,1,2)]
    pool=[]
    for p,t in cells:
        for _ in range(reps):
            if not pool: pool=combos[:];r.shuffle(pool)
            o.append((p,t)+pool.pop())
    r.shuffle(o);return [f'{base+i},{p},{t},{s},{e},{w}' for i,(p,t,s,e,w) in enumerate(o)]
if __name__=='__main__': print('\n'.join(plan(sys.argv[1])[int(sys.argv[2])::int(sys.argv[3])]))
