"""Carries out ext/scenarios.py on plain QEMU with the parts of run.py: extrun.py OUT PORT NO,REP"""
import sys,os,time,json,threading,socket,subprocess,gzip
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import run
from run import KEY,PW,AK,D,sh
from vm import VM
from scenarios import S
class SVM(VM):
    def start(s):
        P=subprocess.Popen
        def p(a,**k):
            a=list(a);i=a.index('-serial');a[i:i+2]=['-chardev',f'socket,id=con,path={s.r}.con,server=on,wait=off,logfile={s.r}.log','-serial','chardev:con'];return P(a,**k)
        subprocess.Popen=p
        try: super().start()
        finally: subprocess.Popen=P
class X(run.Run):
    def __init__(s,no,rep,out,port):
        p,o,ev,et,am,a0,al,use,tr,ag=S[no]
        sp=dict(no=no,rep=rep,seed=no*100+rep,path=p,os=o,event=ev,et=et,when='' if not ev else 'after' if et>0 else 'before',admin=bool(am),adm_pw=am=='pw',a0=a0,adm_dur=al,use=use,trace=tr,agent=ag,
          T={'T1':1,'T2':2}.get(tr,0),off=5,late=True,login=0,dpre=3,dpost=3,adm_lead=0)
        s.cut=ev=='F' and am and a0+al==et
        super().__init__(sp,f's{no:02d}{rep}',out,port)
        if p=='X': s.v=SVM(s.disk,D+'/seed/s1.iso',port,s.rid)
    def at(s,t):
        d=s.K+t-time.time()
        if d>0: time.sleep(d)
    def admin(s): pass
    def adm(s): threading.Thread(target=s._adm,daemon=True).start()
    def _adm(s):
        s.t('admin session');s.v.ssh(f"sleep {s.sp['adm_dur']+(20 if s.cut else 0)}",to=400,pw=PW if s.sp['adm_pw'] else None);s.t('admin end')
    def ev(s):
        if s.sp['event']!='S': return s.event()
        s.t('EVENT S');s.v.qga('guest-fsfreeze-freeze');f=s.w+'.bak'
        r=s.v.qmp('drive-backup',device='virtio0',target=f,sync='full',format='raw');s.v.qga('guest-fsfreeze-thaw')
        if 'error' in r: raise RuntimeError(json.dumps(r))
        while s.v.qmp('query-block-jobs')['return']: time.sleep(1)
        os.remove(f);s.t('backup done')
    def key(s):
        p=s.sp['path']
        if p in('A1','A2'):
            if p=='A2' and s.sp['event']=='F':
                L=sh(f'losetup -f --show --sizelimit {s.size*512} -o {s.start0*512} {s.disk}')
                try: sh(f'e2fsck -p -E journal_only {L} || [ $? -eq 1 ]')
                finally: sh('losetup -d '+L)
            s.offline()
            if s.sp['trace']=='mtime-install':
                L=sh(f'losetup -f --show --sizelimit {s.size*512} -o {s.start0*512} {s.disk}')
                try:
                    d=[x for x in sh(f'debugfs -R "stat /lost+found" {L} 2>/dev/null').splitlines() if 'crtime:' in x or 'mtime:' in x][0]
                    sh(f'debugfs -w -f - {L}',f"sif {AK} mtime @0x{d.split('0x')[1].split(':')[0]}\n")
                finally: sh('losetup -d '+L)
            s.t('WRITE')
        elif p=='X': s.console();s.t('WRITE')
        elif p=='C':
            f=open(s.old,'r+b');n=os.fstat(f.fileno()).st_size;s.keyed=True;s.seed(1);data=open(s.v.seed,'rb').read()
            if len(data)>n: raise RuntimeError('seed size')
            f.seek(0);f.write(data.ljust(n,b'\0'));f.close()
            c='umount /dev/vdb 2>/dev/null; blockdev --flushbufs /dev/vdb; cloud-init clean --logs; cloud-init init --local; cloud-init init; cloud-init modules --mode=config'
            r=s.v.qga('guest-exec',path='/bin/sh',arg=['-c',c])
            if 'error' in r: raise RuntimeError(json.dumps(r))
            s.t('WRITE')
        else: s.write()
    def console(s):
        k=socket.socket(socket.AF_UNIX);k.connect(s.v.r+'.con');k.settimeout(40);b=''
        def ask(x,w):
            nonlocal b
            b='';k.sendall((x+'\r').encode());t=time.time()
            while w not in b:
                b+=k.recv(4096).decode(errors='replace')
                if time.time()-t>40: raise TimeoutError('console '+w)
        ask('','login:');ask('root','assword:');ask(PW,'# ')
        ask(f"echo '{KEY}' >> {AK}; echo do''ne",'done');ask("history -c; unset HISTFILE; : > /root/.bash_history; echo cl''r",'clr');k.sendall(b'exit\r');time.sleep(1);k.close()
    def first(s):
        s.use()
        if s.sp['trace']=='mtime-sshd':
            r=s.v.ssh(f'touch -r /etc/ssh/sshd_config {AK}',key='markerkey')
            if r.returncode: raise RuntimeError(r.stderr)
    def play(s):
        q=s.sp;p,e,et=q['path'],q['event'],q['et'];off=p in('A1','A2') or p=='C' and q['agent']!='rerun'
        s.boot();s.K=time.time()+25+max([0]+[-t for t in(et,q['a0'])]);todo=[]
        if q['admin']: todo.append((q['a0'],s.adm))
        if off:
            before=et if e and et<0 else -10;kind=e if e and et<0 and e!='I' else 'P'
            todo.append((before-(0 if kind=='F' else 3),lambda:s.off(kind)))
            if p=='C':
                def w(): s.keyed=True;s.seed(1);s.t('WRITE')
                todo+=[(before+2,w),(-8,s.boot)]
            else: todo+=[(0,s.key),(1,s.boot)]
        else:
            if e and et<=0: todo.append((et-(0 if e in 'FS' else 3),s.ev))
            if p!='E': todo.append((-4 if p=='D' else -2 if p=='X' else 0,s.key))
        if q['use'] is not None: todo.append((q['use'],s.first))
        if e and et>0: todo.append((et,s.ev))
        for t,f in sorted(todo,key=lambda a:a[0]):
            s.at(t)
            if p=='C' and q['agent']=='rerun' and f==s.key: s.old=s.v.seed
            f()
        if q['admin']: s.at(q['a0']+q['adm_dur']+3)
        time.sleep(5)
    def go(s):
        st='ok'
        try:
            s.play();r=s.v.ssh(open(D+'/collect.sh').read());s.t('collected')
            if '##end' not in r.stdout: raise RuntimeError('collect '+r.stderr)
            gzip.open(f'{s.out}/evidence/{s.rid}.txt.gz','wt').write(r.stdout)
        except Exception as e: st='FAIL '+repr(e)
        try: s.v.stop()
        except Exception: pass
        k=getattr(s,'K',0);json.dump(dict(s.sp,rid=s.rid,status=st,K=k,log=s.log),open(f'{s.out}/truth/{s.rid}.json','w'))
        for x in('.raw','.iso','.ud','.md','.ak','.bak'):
            if os.path.exists(s.w+x): os.remove(s.w+x)
        return st
if __name__=='__main__':
    out,port=sys.argv[1],int(sys.argv[2])
    for x in('evidence','truth'): os.makedirs(f'{out}/{x}',exist_ok=True)
    for a in sys.argv[3:]:
        n,r=map(int,a.split(','));t=time.time();print(a,X(n,r,out,port).go(),round(time.time()-t),flush=True)
