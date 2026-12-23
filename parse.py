"""Turn one evidence file into facts. Never reads the truth folder."""
import gzip,re
def ts(s):
    m=re.search(r'0x([0-9a-f]+):([0-9a-f]+)',s);a=int(m[1],16);x=int(m[2],16);return a+((x&3)<<32)+(x>>2)/1e9
def parse(path):
    sec={};k=None
    for l in gzip.open(path,'rt',errors='replace'):
        if l.startswith('##'): k=l[2:].strip();sec[k]=[]
        else: sec[k].append(l.rstrip('\n'))
    f={'now':float(sec['now'][0]),'stat':{}}
    for l in sec['stat']:
        p=l.split('|');f['stat'][p[0]]=dict(ino=int(p[1]),m=float(p[3]),c=float(p[4]),b=float(p[5]))
    f['key']=f['stat']['/root/.ssh/authorized_keys']
    ino='\n'.join(sec['inode']);f['gen']=int(re.search(r'Generation: (\d+)',ino)[1])
    sup='\n'.join(sec['super']);f['mounts']=int(re.search(r'Mount count:\s+(\d+)',sup)[1])
    import datetime
    d=lambda n:datetime.datetime.strptime(re.search(n+r':\s+\w+ (.*)',sup)[1],'%b %d %H:%M:%S %Y').replace(tzinfo=datetime.timezone.utc).timestamp()
    f['swrite'],f['smount']=d('Last write time'),d('Last mount time')
    J=[]
    for l in sec['journal']:
        m=re.match(r'(\d+\.\d+) (\S+) ([^:\[]+)(?:\[(\d+)\])?: (.*)',l)
        if m: J.append((float(m[1]),m[3],m[4],m[5]))
    f['J']=J
    f['boots']=[]
    for l in sec['boots']:
        t=re.findall(r'(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d) UTC',l)
        if len(t)==2: f['boots'].append(tuple(datetime.datetime.strptime(x,'%Y-%m-%d %H:%M:%S').replace(tzinfo=datetime.timezone.utc).timestamp() for x in t))
    f['sec']=sec;return f
