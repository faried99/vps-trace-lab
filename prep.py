import sys,time,os
from vm import *
n=sys.argv[1]
v=VM(f'{D}/img/b{n}.raw',f'{D}/seed/s1.iso',int('22'+n),'prep'+n)
if os.path.exists(v.r+'.log'): os.remove(v.r+'.log')
v.start();time.sleep(2)
while 'finished at' not in open(v.r+'.log',errors='replace').read():
    time.sleep(1)
    if time.time()-v.t0>420: print('TIMEOUT');v.stop();sys.exit(1)
print(n,'ready',time.time()-v.t0)
r=v.ssh('systemd-analyze blame|head -16; systemd-analyze; systemctl is-active qemu-guest-agent ssh cron rsyslog; ls /var/log; journalctl --list-boots; cat /root/.ssh/authorized_keys; dumpe2fs -h $(findmnt -no SOURCE /) 2>/dev/null|grep -E "Mount count|state"');print(r.stdout,r.stderr)
t=time.time();v.shutdown();print('off',time.time()-t, 'cpu',os.times().children_user)
