"""Frozen rules. classify(facts, level) -> path label or 'undetermined'. Reads evidence only.
Levels: L0 all evidence; L1 key-file times cut to the minute; L2 no system journal; L3 stat output and boot list only."""
import re,datetime
HOST={'A1','A2','B','C'}
def bad(f):
    """The suspicious key (known to the tenant) and its fingerprint."""
    fp=[l.split()[1] for l in f['sec']['keys'] if l.startswith('256 ') and 'markerkey' in l]
    return fp[0] if fp else None
def view(f,level):
    k=f['key'];w=60 if level=='L1' else 0
    iv=lambda t:(t//60*60,t//60*60+60) if w else (t,t)
    v=dict(m=iv(k['m']),c=iv(k['c']),b=iv(k['b']),dirb=f['stat']['/root/.ssh']['b'],ns0=not w and k['c']%1==0 and k['b']%1==0,level=level)
    J=[] if level in('L2','L3') else f['J']
    ci=[]
    if level!='L3':
        for l in f['sec']['cilog']:
            m=re.search(r"running 'init-local' at \w+, (\d+ \w+ \d+ \d+:\d+:\d+)",l)
            if m: ci.append(datetime.datetime.strptime(m[1],'%d %b %Y %H:%M:%S').replace(tzinfo=datetime.timezone.utc).timestamp())
    v['ci']=ci;v['mounts']=None if level=='L3' else f['mounts'];v['gen']=None if level=='L3' else f['gen']
    v['cloudkey']=level!='L3' and any('markerkey' in l and not l.startswith(('/root/','256 ')) for l in f['sec']['keys'])
    boots=[] if level=='L2' else f['boots'];gaps=[];unclean=0
    for (a,b),(c,d) in zip(boots,boots[1:]):
        clean=True
        if J:
            clean=any(b-6<=t<=b+2 and ('Journal stopped' in x or 'Shutting down' in x) for t,_,_,x in J)
            unclean+=not clean
        if any(b+1<x<c-1 for x in ci): clean=False
        if clean: gaps.append((b,c+1))
    if not boots:
        pass
    unclean+=sum('recovery complete' in x for _,_,_,x in J)
    v['wiped']=bool(J) and len(boots)<len(ci) or not J
    v['gaps'],v['unclean'],v['boots']=gaps,unclean,boots
    op={};S=[]
    for t,n,p,x in J:
        m=re.match(r'Accepted (\w+) for root .*?(SHA256:\S+)?$',x)
        if m and n.startswith('sshd'): op[p]=[t,None,m[2]];S.append(op[p])
        elif 'session closed for user root' in x and p in op: op[p][1]=t
    ends=[b for a,b in boots]
    for s in S:
        if s[1] is None: s[1]=min([e for e in ends if e>=s[0]] or [f['now']])
    v['mine']=[s for s in S if s[2]==bad(f)];v['other']=[s for s in S if s[2]!=bad(f)]
    v['ciw']=[] if level=='L3' else [float(l.split('|')[1]) for l in f['sec']['instances'] if l.split('|')[0].endswith('config_ssh')]
    v['agent']=[t for t,n,p,x in J if n=='qemu-ga' and 'guest-' in x and 'authorized_keys' in x]
    return v
def inside(iv,a,b): return a<=iv[0] and iv[1]<=b
def classify(f,level='L0'):
    v=view(f,level)
    if v['cloudkey']: return 'C','key in cloud-init data'
    if v['gen']==0 or v['ns0']: return 'A2','file made outside a running kernel'
    if v['agent']: return 'B','agent command names the key file'
    for n in('c','b'):
        if n=='b' and v['b'][0]<=v['dirb']+1: continue
        if any(inside(v[n],a,b) for a,b in v['gaps']): return 'A1','file changed while the guest was off'
    extra=v['mounts'] is not None and v['ci'] and not v['unclean'] and v['mounts']-len(v['ci'])==1 and (not v['wiped'] or any(0<t-v['c'][0]<=60 for t in v['ci']))
    more=('A1','one mount more than boots') if extra else None
    if v['level']=='L3' or not v['other']: return more or ('undetermined','no session records')
    first=min([s[0] for s in v['mine']] or [9e9])
    for n in('c','b'):
        t=v[n]
        if any(t[0]-3<=x<=t[1]+3 for x in v['ciw']): continue
        if any(t[0]<b and a<t[1] for a,b in v['gaps']): continue
        if n=='b' and t[0]<=v['dirb']+1: continue
        if t[0]>first: continue
        hit=[s for s in v['other'] if s[0]-1<=t[1] and t[0]<=s[1]+1]
        if hit: return 'D','session open at the change'
        if more: return more
        if any(a<=t[0]<=b for a,b in v['boots']): return 'B','changed while running, no session open'
    return more or ('undetermined','change time overwritten')
