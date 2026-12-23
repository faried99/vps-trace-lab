"""Two simple readings a tenant might use. Both answer only 'host' or 'guest'."""
import re
def off(f): 
    return [t for t,n,p,x in f['J'] if 'Journal stopped' in x]+[b for a,b in f['boots'][:-1]]
def proximity(f,win=120):
    m=f['key']['m'];return 'host' if any(abs(m-t)<=win for t in off(f)) else 'guest'
def login(f,win=120):
    m=f['key']['m'];return 'guest' if any(re.match('Accepted',x) and 0<=m-t<=win for t,n,p,x in f['J']) else 'host'
