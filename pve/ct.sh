#!/bin/bash
# Build a Proxmox VE host as a system container that shares the kernel of the build machine. Runs as root, after setup.sh.
set -ex
cd "$(dirname "$0")/.."; mkdir -p pvehost; cd pvehost; R=/mnt/pveroot
apt-get install -yq debootstrap debian-archive-keyring systemd-container >/dev/null
modprobe loop; modprobe fuse; modprobe tun; modprobe vhost_net; modprobe bridge
for i in $(seq 0 31); do [ -b /dev/loop$i ] || mknod /dev/loop$i b 7 $i; done
debootstrap --include=systemd,systemd-sysv,dbus,openssh-server,curl,ca-certificates,sshpass,python3,debconf-utils,iproute2 trixie $R http://deb.debian.org/debian > bootstrap.log 2>&1 || { tail -30 bootstrap.log; exit 1; }
[ -f k ] || ssh-keygen -q -t ed25519 -N '' -f k
mkdir -p $R/root/.ssh; cp k.pub $R/root/.ssh/authorized_keys; chmod 700 $R/root/.ssh; echo 'Port 2200' > $R/etc/ssh/sshd_config.d/lab.conf
echo pve > $R/etc/hostname; printf '127.0.0.1 localhost\n%s pve.lab.local pve\n' "$(hostname -I | cut -d' ' -f1)" > $R/etc/hosts
for u in systemd-timesyncd chrony chronyd open-iscsi iscsid multipathd systemd-networkd systemd-resolved lvm2-monitor; do ln -sf /dev/null $R/etc/systemd/system/$u.service; done
L=$(for i in $(seq 0 31); do echo "--bind=/dev/loop$i"; done)
export SYSTEMD_NSPAWN_API_VFS_WRITABLE=yes SYSTEMD_NSPAWN_LOCK=0
setsid nohup systemd-nspawn -b -M pve -D $R --capability=all --system-call-filter='@known' --resolv-conf=copy-host --bind=/dev/kvm --bind=/dev/fuse --bind=/dev/net/tun --bind=/dev/vhost-net --bind=/dev/loop-control $L \
  --property=DevicePolicy=auto --property=DeviceAllow='block-loop rwm' --property=DeviceAllow='/dev/kvm rwm' --property=DeviceAllow='/dev/fuse rwm' --property=DeviceAllow='/dev/net/tun rwm' --property=DeviceAllow='/dev/vhost-net rwm' --property=DeviceAllow='/dev/loop-control rwm' > console.log 2>&1 < /dev/null &
cat > p <<S
#!/bin/bash
exec ssh -i $PWD/k -p 2200 -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o LogLevel=ERROR -o ConnectTimeout=10 -o ServerAliveInterval=20 root@127.0.0.1 "\$@"
S
chmod +x p; for i in $(seq 40); do ./p true 2>/dev/null && break; sleep 2; done; ./p true || { tail -40 console.log; exit 1; }
./p bash -s <<'X' > install.log 2>&1 || { tail -60 install.log; exit 1; }
set -ex
export DEBIAN_FRONTEND=noninteractive
curl -sfL -o /usr/share/keyrings/proxmox-archive-keyring.gpg https://enterprise.proxmox.com/debian/proxmox-archive-keyring-trixie.gpg
echo "136673be77aba35dcce385b28737689ad64fd785a797e57897589aed08db6e45  /usr/share/keyrings/proxmox-archive-keyring.gpg" | sha256sum -c -
printf 'Types: deb\nURIs: http://download.proxmox.com/debian/pve\nSuites: trixie\nComponents: pve-no-subscription\nSigned-By: /usr/share/keyrings/proxmox-archive-keyring.gpg\n' > /etc/apt/sources.list.d/pve-install-repo.sources
echo 'postfix postfix/main_mailer_type select Local only' | debconf-set-selections
echo 'postfix postfix/mailname string pve.lab.local' | debconf-set-selections
apt-get update -q; apt-get -yq -o Dpkg::Options::=--force-confold full-upgrade
apt-get install -yq -o Dpkg::Options::=--force-confold pve-manager qemu-server pve-cluster ifupdown2 postfix e2fsprogs
X
sleep 5; ./p 'uname -r; pveversion -v | head -3; ls -l /dev/kvm; pvesm status; systemctl is-active pve-cluster pvedaemon pvestatd qmeventd; systemctl --failed --no-pager; df -h /' || true
./p 'pvesm status'
