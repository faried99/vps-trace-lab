set -e
cd "$(dirname "$0")"; n=$1; src=$2; raw=img/b$n.raw; M=/mnt/b$n
qemu-img convert -O raw img/$src $raw; qemu-img resize -f raw $raw $3; growpart $raw 1
S=$(sfdisk -J $raw | python3 -c "import json,sys;p=json.load(sys.stdin)['partitiontable']['partitions'];print([x['start'] for x in p if x['node'].endswith('raw1')][0])")
Z=$(sfdisk -J $raw | python3 -c "import json,sys;p=json.load(sys.stdin)['partitiontable']['partitions'];print([x['size'] for x in p if x['node'].endswith('raw1')][0])")
echo $S > img/start$n; echo $Z > img/size$n
L=$(losetup -f --show --sizelimit $((Z*512)) -o $((S*512)) $raw); e2fsck -fy $L||true; resize2fs $L; mkdir -p $M; mount $L $M
sfdisk -l $raw; ls $M/boot; 
mount --bind /dev $M/dev; mount -t proc p $M/proc; mount -t sysfs s $M/sys
cp -L --remove-destination /etc/resolv.conf $M/etc/resolv.conf.lab; mv $M/etc/resolv.conf $M/etc/resolv.conf.orig; mv $M/etc/resolv.conf.lab $M/etc/resolv.conf
printf '#!/bin/sh\nexit 101\n' > $M/usr/sbin/policy-rc.d; chmod +x $M/usr/sbin/policy-rc.d
P=${HTTP_PROXY:+-o Acquire::http::Proxy=$HTTP_PROXY}; chroot $M sh -c "apt-get $P update -q && DEBIAN_FRONTEND=noninteractive apt-get $P install -yq --no-install-recommends openssh-server qemu-guest-agent cron e2fsprogs" 2>&1 | tail -5
rm $M/usr/sbin/policy-rc.d; mv $M/etc/resolv.conf.orig $M/etc/resolv.conf
for u in snapd.service snapd.socket snapd.seeded.service snapd.apparmor.service apparmor.service pollinate.service apport.service e2scrub_reap.service lvm2-monitor.service networkd-dispatcher.service grub-common.service grub-initrd-fallback.service systemd-timesyncd.service systemd-binfmt.service ubuntu-advantage.service ua-timer.timer apt-daily.timer apt-daily-upgrade.timer motd-news.timer unattended-upgrades.service fstrim.timer e2scrub_all.timer man-db.timer; do ln -sf /dev/null $M/etc/systemd/system/$u; done
mkdir -p $M/var/log/journal
umount $M/sys $M/proc $M/dev $M; tune2fs -C 0 $L; losetup -d $L
