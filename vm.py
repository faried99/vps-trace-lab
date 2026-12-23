import subprocess,socket,json,time,os,base64
D=os.path.dirname(os.path.abspath(__file__))
KVM=os.access('/dev/kvm',os.W_OK)
class VM:
    def __init__(s,disk,seed=D+'/seed/seed.iso',port=2222,name='v'):
        s.smp=1;s.cpu='host' if KVM else 'max';s.acc='kvm' if KVM else 'tcg,thread=multi';s.fmt='qcow2' if disk.endswith('qcow2') else 'raw';s.disk,s.seed,s.port,s.r=disk,seed,port,f'/tmp/{name}'
    def start(s):
        for x in('.qmp','.qga'):
            if os.path.exists(s.r+x): os.remove(s.r+x)
        s.p=subprocess.Popen(['qemu-system-x86_64','-machine','q35','-accel',s.acc,'-cpu',s.cpu,'-smp',str(s.smp),'-m','768','-display','none',
          '-drive',f'file={s.disk},if=virtio,format={s.fmt},cache=unsafe','-drive',f'file={s.seed},if=virtio,format=raw,readonly=on',
          '-nic',f'user,model=virtio-net-pci,hostfwd=tcp:127.0.0.1:{s.port}-:22','-device','virtio-serial',
          '-chardev',f'socket,path={s.r}.qga,server=on,wait=off,id=q','-device','virtserialport,chardev=q,name=org.qemu.guest_agent.0',
          '-qmp',f'unix:{s.r}.qmp,server=on,wait=off','-serial',f'file:{s.r}.log'],stderr=open(s.r+'.err','w'))
        s.t0=time.time()
    def _rpc(s,ext,msgs,to=60):
        k=socket.socket(socket.AF_UNIX);k.settimeout(to);k.connect(s.r+ext);f=k.makefile('rw')
        if ext=='.qmp': f.readline();msgs=[{'execute':'qmp_capabilities'}]+msgs
        o=[]
        for m in msgs:
            f.write(json.dumps(m)+'\n');f.flush()
            while True:
                a=json.loads(f.readline())
                if 'event' in a: continue
                o.append(a);break
        k.close();return o
    def qmp(s,c,**a): return s._rpc('.qmp',[{'execute':c,'arguments':a}])[-1]
    def qga(s,c,to=60,**a): return s._rpc('.qga',[{'execute':c,'arguments':a}],to)[-1]
    def ssh(s,cmd,key='collector',pw=None,to=120):
        b=['-p',str(s.port),'-o','StrictHostKeyChecking=no','-o','UserKnownHostsFile=/dev/null','-o','LogLevel=ERROR','-o','ConnectTimeout=20','root@127.0.0.1',cmd]
        c=['sshpass','-p',pw,'ssh','-o','PubkeyAuthentication=no']+b if pw else ['ssh','-o','BatchMode=yes','-o','IdentitiesOnly=yes','-i',f'{D}/seed/{key}']+b
        return subprocess.run(c,capture_output=True,text=True,timeout=to)
    def wait(s,limit=400,**k):
        while time.time()-s.t0<limit:
            try:
                if s.ssh('cloud-init status --wait >/dev/null; echo ok',**k).stdout.strip().endswith('ok'): return time.time()-s.t0
            except subprocess.TimeoutExpired: pass
            time.sleep(2)
        raise TimeoutError
    def shutdown(s,to=180):
        s.qmp('system_powerdown'); s.p.wait(to)
    def stop(s): s.p.kill();s.p.wait()
