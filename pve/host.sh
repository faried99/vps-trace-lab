#!/bin/bash
# Build a Proxmox VE host as a virtual machine. Runs on the build machine, as root, after setup.sh.
set -ex
cd "$(dirname "$0")/.."; mkdir -p pvehost; cd pvehost
B=https://cloud.debian.org/images/cloud/trixie/latest; I=debian-13-genericcloud-amd64.qcow2
curl -sfLO $B/$I; curl -sfL $B/SHA512SUMS | grep " $I\$" | tee image.sha512 | sha512sum -c -
qemu-img create -q -f qcow2 -F qcow2 -b $I disk.qcow2 60G
[ -f k ] || ssh-keygen -q -t ed25519 -N '' -f k
cat > ud <<U
#cloud-config
hostname: pve
manage_etc_hosts: false
disable_root: false
ssh_authorized_keys: ["$(cat k.pub)"]
write_files:
- path: /etc/hosts
  content: "127.0.0.1 localhost\n10.0.2.15 pve.lab.local pve\n"
U
printf 'instance-id: pvehost\nlocal-hostname: pve\n' > md; cloud-localds s.iso ud md
cat > start.sh <<'S'
cd "$(dirname "$0")"
qemu-system-x86_64 -machine q35 -accel kvm -cpu host -smp $(nproc) -m ${PVEMEM:-11000} -display none -daemonize -pidfile pid \
 -drive file=disk.qcow2,if=virtio,cache=unsafe,discard=unmap -drive file=s.iso,if=virtio,format=raw,readonly=on \
 -nic user,model=virtio-net-pci,hostfwd=tcp:127.0.0.1:2200-:22 -serial file:console.log
S
cat > p <<S
#!/bin/bash
exec ssh -i $PWD/k -p 2200 -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o LogLevel=ERROR -o ConnectTimeout=10 -o ServerAliveInterval=20 root@127.0.0.1 "\$@"
S
chmod +x p; bash start.sh
up(){ for i in $(seq 90); do ./p true 2>/dev/null && return 0; sleep 4; done; tail -40 console.log; return 1; }
up; ./p 'cloud-init status --wait >/dev/null; hostname --ip-address; ls -l /dev/kvm'
./p bash -s <<'R' > install.log 2>&1 || { tail -60 install.log; exit 1; }
set -ex
export DEBIAN_FRONTEND=noninteractive
apt-get update -q; apt-get install -yq curl
curl -sfL -o /usr/share/keyrings/proxmox-archive-keyring.gpg https://enterprise.proxmox.com/debian/proxmox-archive-keyring-trixie.gpg
echo "136673be77aba35dcce385b28737689ad64fd785a797e57897589aed08db6e45  /usr/share/keyrings/proxmox-archive-keyring.gpg" | sha256sum -c -
printf 'Types: deb\nURIs: http://download.proxmox.com/debian/pve\nSuites: trixie\nComponents: pve-no-subscription\nSigned-By: /usr/share/keyrings/proxmox-archive-keyring.gpg\n' > /etc/apt/sources.list.d/pve-install-repo.sources
echo 'postfix postfix/main_mailer_type select Local only' | debconf-set-selections
echo 'postfix postfix/mailname string pve.lab.local' | debconf-set-selections
echo 'grub-pc grub-pc/install_devices multiselect /dev/vda' | debconf-set-selections
apt-get update -q; apt-get -yq -o Dpkg::Options::=--force-confold full-upgrade
apt-get install -yq proxmox-default-kernel
echo 'GRUB_CMDLINE_LINUX_DEFAULT="$GRUB_CMDLINE_LINUX_DEFAULT mitigations=off"' > /etc/default/grub.d/90-lab.cfg; update-grub
R
./p 'systemctl reboot' || true; sleep 15; up
./p bash -s <<'R' >> install.log 2>&1 || { tail -60 install.log; exit 1; }
set -ex
export DEBIAN_FRONTEND=noninteractive
apt-get install -yq -o Dpkg::Options::=--force-confold proxmox-ve postfix open-iscsi chrony sshpass python3
R
./p 'uname -r; pveversion -v; ls -l /dev/kvm; pvesm status; systemctl is-active pve-cluster pvedaemon pvestatd qmeventd; free -m; df -h /'
