"""Run list for Proxmox VE: python3 pve/plan.py smoke|pve SHARD SHARDS"""
import random,sys,itertools
def plan(kind):
    base,reps={'smoke':(40000,1),'pve':(50000,6)}[kind];r=random.Random(base);o=[];pool=[]
    combos=list(itertools.product(['22','24'],'PGFI',['before','after']))
    cells=[(p,t) for p in('A1','A2','B','C','D') for t in((0,) if kind=='smoke' else (0,1,2))]
    for p,t in cells:
        for _ in range(reps):
            if not pool: pool=combos[:];r.shuffle(pool)
            o.append((p,t)+pool.pop())
    r.shuffle(o);return [f'{base+i},{p},{t},{s},{e},{w}' for i,(p,t,s,e,w) in enumerate(o)]
if __name__=='__main__': print('\n'.join(plan(sys.argv[1])[int(sys.argv[2])::int(sys.argv[3])]))
