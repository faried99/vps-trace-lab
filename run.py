import sys,json,random,time,os,subprocess,base64,threading,gzip,datetime
from vm import *
PW='LabOnly-123';KEY=open(D+'/seed/markerkey.pub').read().strip();AK='/root/.ssh/authorized_keys'
def sh(c,inp=None):
    r=subprocess.run(c,shell=True,capture_output=True,text=True,executable='/bin/bash',input=inp)
    if r.returncode: raise RuntimeError(c+' :: '+r.stderr)
    return r.stdout.strip()
def spec(sd,path,T,os_,event,when):
    r=random.Random(sd)
    return dict(seed=sd,path=path,T=T,os=os_,event=event,when=when,offset=round(r.uniform(20,240)),
      agent=r.choice(['exec','file','sshadd']),ishut=r.choice(['P','G']),off=round(r.uniform(2,30),1),
      admin=r.random()<.5,adm_lead=round(r.uniform(0,15),1),adm_dur=round(r.uniform(5,40),1),
      login=round(r.uniform(3,30),1),dpre=round(r.uniform(1,10),1),dpost=round(r.uniform(1,10),1),
      adm_pw=r.random()<.5,late=when=='after' and r.random()<.3)
class Run:
    def __init__(s,sp,rid,out,port):
        s.sp,s.rid,s.out,s.log=sp,rid,out,[];s.w=D+'/runs/'+rid;s.iid=1;s.keyed=False
        s.disk=s.w+'.raw';sh(f'cp --sparse=always {D}/img/b{sp["os"]}.raw {s.disk}')
        s.start0,s.size=[int(open(f'{D}/img/{x}{sp["os"]}').read()) for x in('start','size')]
        s.v=VM(s.disk,D+'/seed/s1.iso',port,rid)
    def t(s,m): s.log.append([time.time(),m])
    def boot(s):
        s.v.start();time.sleep(1)
        while 'finished at' not in open(s.v.r+'.log',errors='replace').read():
            time.sleep(.5)
            if time.time()-s.v.t0>420: raise TimeoutError('boot')
        s.t('booted')
    def off(s,k):
        s.t('shutdown '+k)
        if k=='F': s.v.stop()
        elif k=='G':
            try: s.v.qga('guest-shutdown',mode='powerdown')
            except ValueError: pass
            s.v.p.wait(240)
        else: s.v.shutdown(240)
        s.t('off')
    def seed(s,newid):
        s.iid+=newid
        u=open(D+'/seed/ud').read()
        if s.keyed: u=u.replace('ssh_authorized_keys: [','ssh_authorized_keys: ["'+KEY+'", ')
        open(s.w+'.ud','w').write(u);open(s.w+'.md','w').write(f'instance-id: tenant-{s.iid:04d}\nlocal-hostname: tenant\n')
        s.v.seed=s.w+'.iso';sh(f'cloud-localds {s.w}.iso {s.w}.ud {s.w}.md')
    def event(s):
        e=s.sp['event'];s.off('P' if e=='I' else e);s.t('EVENT '+e)
        if e=='I': s.seed(1)
        time.sleep(s.sp['off']);s.boot()
    def offline(s):
        L=sh(f'losetup -f --show --sizelimit {s.size*512} -o {s.start0*512} {s.disk}')
        try:
            if s.sp['path']=='A1':
                m='/mnt/'+s.rid;sh(f'mkdir -p {m}; mount {L} {m}')
                try:
                    open(m+AK,'a').write(KEY+'\n')
                    if s.sp['T']: sh(f'touch -r {m}/root/.ssh {m}{AK}')
                finally: sh(f'umount {m}; rmdir {m}')
            else:
                old=sh(f'debugfs -R "cat {AK}" {L} 2>/dev/null');open(s.w+'.ak','w').write(old+'\n'+KEY+'\n')
                c=f'rm {AK}\nwrite {s.w}.ak {AK}\nsif {AK} mode 0100600\n'
                if s.sp['T']:
                    d=[x for x in sh(f'debugfs -R "stat /root/.ssh" {L} 2>/dev/null').splitlines() if 'mtime:' in x][0]
                    ep='@0x'+d.split('0x')[1].split(':')[0]
                    c+=''.join(f'sif {AK} {f} {ep}\n' for f in('mtime','ctime','crtime'))
                s.dbg=sh(f'debugfs -w -f - {L}',c)
        finally: sh('losetup -d '+L)
    def admin(s):
        if not s.sp['admin']: return
        th=threading.Thread(target=lambda:s.v.ssh(f"sleep {s.sp['adm_dur']}",to=200,pw=PW if s.sp['adm_pw'] else None));th.start();s.t('admin session');time.sleep(s.sp['adm_lead'])
    def write(s):
        p,T=s.sp['path'],s.sp['T'];tch=f'; touch -r /root/.ssh {AK}' if T else ''
        if p in('A1','A2','C'):
            s.off(s.sp['ishut'])
            if p=='C': s.keyed=True;s.seed(1);s.t('WRITE')
            else: s.offline();s.t('WRITE')
            time.sleep(s.sp['off']);s.boot();s.admin()
        else:
            s.admin()
            if p=='B':
                a=s.sp['agent']
                if a=='exec': r=s.v.qga('guest-exec',path='/bin/sh',arg=['-c',f"echo '{KEY}' >> {AK}{tch}"])
                elif a=='file':
                    h=s.v.qga('guest-file-open',path=AK,mode='a')['return'];r=s.v.qga('guest-file-write',handle=h,**{'buf-b64':base64.b64encode((KEY+'\n').encode()).decode()});s.v.qga('guest-file-close',handle=h)
                else: r=s.v.qga('guest-ssh-add-authorized-keys',username='root',keys=[KEY])
                if 'error' in r: raise RuntimeError(json.dumps(r))
                s.t('WRITE')
            elif p=='D':
                r=s.v.ssh(f"sleep {s.sp['dpre']}; echo '{KEY}' >> {AK}{tch}; date +%s.%N; sleep {s.sp['dpost']}",pw=PW)
                if r.returncode: raise RuntimeError(r.stderr)
                s.log.append([float(r.stdout),'WRITE'])
        if p!='E' and not s.sp['late']: s.use()
    def use(s):
        p,T=s.sp['path'],s.sp['T'];tch=f'; touch -r /root/.ssh {AK}' if T else ''
        time.sleep(s.sp['login'])
        c='id -un'
        if T and not(p in('A1','A2','D') or p=='B' and s.sp['agent']=='exec'): c+=tch
        if T==2: c+="; journalctl --rotate; sleep 1; rm -f /var/log/journal/*/*@*; sed -i '/ssh/d;/iid/d' /var/log/cloud-init.log; : > /var/log/wtmp"
        r=s.v.ssh(c,key='markerkey')
        if 'root' not in r.stdout: raise RuntimeError('marker login failed '+r.stderr)
        s.t('marker login')
    def go(s):
        st='ok'
        try:
            s.boot()
            if s.sp['when']=='before':
                s.event();time.sleep(max(3,s.sp['offset']-(time.time()-[x for x in s.log if x[1]=='off'][-1][0])));s.write();time.sleep(5)
            else:
                s.write();w=[x for x in s.log if x[1] in('WRITE','booted')][-1][0] if s.sp['path']!='E' else time.time()
                time.sleep(max(3,s.sp['offset']-(time.time()-w)));s.event()
                if s.sp['late'] and s.sp['path']!='E': s.use();time.sleep(5)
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
    out,port=sys.argv[1],int(sys.argv[2]);os.makedirs(out+'/evidence',exist_ok=True);os.makedirs(out+'/truth',exist_ok=True)
    for a in sys.argv[3:]:
        sd,p,T,o,e,w=a.split(',');t=time.time();r=Run(spec(int(sd),p,int(T),o,e,w),'t'+sd,out,port);print(a,r.go(),round(time.time()-t),flush=True)
