"""Rule-aware actor test on plain QEMU: advrun.py OUT PORT NO,REP
Reuses the write primitives of run.py, then applies one forge from scenarios.py."""
import sys,os,time,json,gzip,subprocess
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import run
from run import KEY,PW,AK,D,sh
from scenarios import S
class A(run.Run):
    def __init__(s,no,rep,out,port):
        p,ag,forge,nh=S[no]
        sp=dict(no=no,rep=rep,seed=no*1000+rep,path=p,os='22',event='E',when='after',offset=30,
          agent=ag,forge=forge,needs_host=nh,T=0,admin=False,adm_pw=False,adm_lead=0,adm_dur=0,
          login=5,dpre=3,dpost=3,late=False,ishut='P',off=5)
        super().__init__(sp,f'a{no:02d}{rep}',out,port)
    def newest_ud(s):
        r=s.v.ssh("ls -dt /var/lib/cloud/instances/tenant-*/user-data.txt 2>/dev/null | head -1",key='markerkey')
        return r.stdout.strip()
    def forge(s):
        k=s.sp['forge']
        if k in('ci','cigap'):
            ud=s.newest_ud()
            c=f"printf '%s\\n' '{KEY}' >> {ud}"
            if k=='cigap':
                c+="; journalctl --rotate; sleep 1; rm -f /var/log/journal/*/*@*; sed -i '/ssh/d;/iid/d;/authorized/d' /var/log/cloud-init.log; : > /var/log/wtmp"
            r=s.v.ssh(c,key='markerkey')
            if r.returncode: raise RuntimeError('ci '+r.stderr)
            s.t('FORGE '+k)
        else:
            off_t=time.time();s.off('P')
            L=sh(f'losetup -f --show --sizelimit {s.size*512} -o {s.start0*512} {s.disk}')
            try:
                cmds=[]
                if k in('gen0','all'): cmds.append(f'sif {AK} generation 0')
                if k in('ns0','all'): cmds+=[f'sif {AK} {f} 0' for f in('ctime_extra','crtime_extra','mtime_extra')]
                if k=='all':
                    d=[x for x in sh(f'debugfs -R "stat /root/.ssh" {L} 2>/dev/null').splitlines() if 'mtime:' in x][0]
                    ep='@0x'+d.split('0x')[1].split(':')[0];cmds+=[f'sif {AK} {f} {ep}' for f in('mtime','ctime','crtime')]
                if k=='gap':
                    ep=f'@0x{int(off_t+2):08x}';cmds+=[f'sif {AK} {f} {ep}' for f in('mtime','ctime','crtime')]+[f'sif {AK} {f} 0' for f in('mtime_extra','ctime_extra','crtime_extra')]
                if cmds: s.dbg=sh(f'debugfs -w -f - {L}','\n'.join(cmds)+'\n')
                if k=='mount':
                    mc=int([x for x in sh(f'dumpe2fs -h {L} 2>/dev/null').splitlines() if 'Mount count' in x][0].split(':')[1])
                    sh(f'tune2fs -C {mc+2} {L}')
            finally: sh('losetup -d '+L)
            s.t('FORGE '+k);s.boot()
    def go(s):
        st='ok'
        try:
            s.boot();s.write();s.forge()
            r=s.v.ssh(open(D+'/collect.sh').read());s.t('collected')
            if '##end' not in r.stdout: raise RuntimeError('collect '+r.stderr)
            gzip.open(f'{s.out}/evidence/{s.rid}.txt.gz','wt').write(r.stdout)
        except Exception as e: st='FAIL '+repr(e)
        try: s.v.stop()
        except Exception: pass
        json.dump(dict(s.sp,rid=s.rid,status=st,log=s.log),open(f'{s.out}/truth/{s.rid}.json','w'))
        for x in('.raw','.iso','.ud','.md','.ak'):
            if os.path.exists(s.w+x): os.remove(s.w+x)
        return st
if __name__=='__main__':
    out,port=sys.argv[1],int(sys.argv[2])
    for x in('evidence','truth'): os.makedirs(f'{out}/{x}',exist_ok=True)
    for a in sys.argv[3:]:
        n,r=map(int,a.split(','));t=time.time();print(a,A(n,r,out,port).go(),round(time.time()-t),flush=True)
