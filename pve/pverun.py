"""The same runs as run.py, carried out with the tools of a Proxmox VE host. Runs on that host, as root."""
import sys,os,json,time,socket,subprocess,glob
D='/root/lab';sys.path.insert(0,D)
import run
from run import KEY,PW,sh,spec
AK=run.AK
class Proc:
    def __init__(s,v): s.v=v
    def wait(s,to=240):
        t=time.time()
        while 'stopped' not in sh(f'qm status {s.v.id}'):
            if time.time()-t>to: raise TimeoutError('off')
            time.sleep(.3)
class PVM:
    def __init__(s,vmid): s.id=vmid;s.ip=f'10.9.0.{vmid-100}';s.r=f'/tmp/{vmid}';s.p=Proc(s)
    def start(s): sh(f'qm start {s.id} --timeout 300');s.t0=time.time()
    def stop(s): sh(f'qm stop {s.id}')
    def shutdown(s,to=240): sh(f'qm monitor {s.id}','system_powerdown\n');s.p.wait(to)
    def raw(s,c,a):
        k=socket.socket(socket.AF_UNIX);k.settimeout(60);k.connect(f'/var/run/qemu-server/{s.id}.qga');f=k.makefile('rw')
        f.write(json.dumps({'execute':c,'arguments':a})+'\n');f.flush();o=json.loads(f.readline());k.close();return o
    def qga(s,c,**a):
        q=lambda *x:subprocess.run(x,capture_output=True,text=True)
        if c=='guest-shutdown': sh(f'qm shutdown {s.id} --timeout 240');return {}
        if c=='guest-exec':
            r=q('qm','guest','exec',str(s.id),'--',a['path'],*a['arg'])
            return {} if r.returncode==0 and '"exitcode" : 0' in r.stdout else {'error':r.stdout+r.stderr}
        if c=='guest-file-open': return {'return':1}
        if c=='guest-file-close': return {}
        if c=='guest-file-write':
            n=f'/nodes/pve/qemu/{s.id}/agent/';r=q('pvesh','get',n+'file-read','--file',AK,'--output-format','json')
            if r.returncode: return {'error':r.stderr}
            r=q('pvesh','create',n+'file-write','--file',AK,'--content',json.loads(r.stdout)['content']+KEY+'\n')
            return {'error':r.stderr} if r.returncode else {}
        return s.raw(c,a)
    def ssh(s,cmd,key='collector',pw=None,to=120):
        b=['-o','StrictHostKeyChecking=no','-o','UserKnownHostsFile=/dev/null','-o','LogLevel=ERROR','-o','ConnectTimeout=20','root@'+s.ip,cmd]
        c=['sshpass','-p',pw,'ssh','-o','PubkeyAuthentication=no']+b if pw else ['ssh','-o','BatchMode=yes','-o','IdentitiesOnly=yes','-i',f'{D}/seed/{key}']+b
        return subprocess.run(c,capture_output=True,text=True,timeout=to)
class PRun(run.Run):
    def __init__(s,sp,rid,out,vmid):
        s.sp,s.rid,s.out,s.log=sp,rid,out,[];s.w=D+'/runs/'+rid;s.iid=1;s.keyed=False;i=s.id=vmid;s.v=PVM(i)
        s.start0,s.size=[int(open(f'{D}/img/{x}{sp["os"]}').read()) for x in('start','size')]
        d=f'/var/lib/vz/images/{i}';s.disk=f'{d}/vm-{i}-disk-0.raw';s.drop()
        sh(f'qm create {i} --name tenant --memory 768 --balloon 0 --cores 1 --cpu host --vga none --tablet 0 --ostype l26 --agent 1 --scsihw virtio-scsi-pci --net0 virtio,bridge=vmbr0 --args "-serial file:/tmp/{i}.log"')
        sh(f'mkdir -p {d}; cp --sparse=always {D}/img/b{sp["os"]}.raw {s.disk}')
        open(s.w+'.keys','w').write(open(D+'/seed/collector.pub').read())
        sh(f'qm set {i} --scsi0 local:{i}/vm-{i}-disk-0.raw,cache=unsafe --boot order=scsi0 --scsi1 local:cloudinit --ciuser root --cipassword {PW} --ciupgrade 0 --ipconfig0 ip=10.9.0.{i-100}/16,gw=10.9.255.254 --nameserver 10.9.255.254 --sshkeys {s.w}.keys')
    def drop(s): subprocess.run(f'qm stop {s.id}; qm destroy {s.id} --purge; rm -rf /var/lib/vz/images/{s.id}',shell=True,capture_output=True)
    def seed(s,newid):
        s.iid+=newid
        if s.keyed: open(s.w+'.keys','w').write(open(D+'/seed/collector.pub').read()+KEY+'\n');sh(f'qm set {s.id} --sshkeys {s.w}.keys')
        else: sh(f'qm set {s.id} --nameserver 10.9.255.{s.iid}')
    def deploy(s):
        # First boot applies the Proxmox cloud-init data to the image. The run starts from the next boot, as in run.py.
        s.boot();s.v.shutdown(240);s.log=[]
    def go(s):
        s.deploy();r=super().go()
        if r!='ok': subprocess.run(f'cp /tmp/{s.id}.log {s.out}/{s.rid}.console',shell=True)
        s.drop();return r
if __name__=='__main__':
    out,vmid=sys.argv[1],int(sys.argv[2])
    for x in(out+'/evidence',out+'/truth',D+'/runs'): os.makedirs(x,exist_ok=True)
    for a in sys.argv[3:]:
        sd,p,T,o,e,w=a.split(',');t=time.time()
        try: r=PRun(spec(int(sd),p,int(T),o,e,w),'t'+sd,out,vmid).go()
        except Exception as x: r='FAIL setup '+repr(x)
        print(a,r,round(time.time()-t),flush=True)
