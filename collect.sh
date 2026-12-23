F=/root/.ssh/authorized_keys; R=$(findmnt -no SOURCE /)
echo "##now"; date +%s.%N; uname -r; sync
echo "##stat"; for x in $F /root/.ssh /etc/ssh/ssh_host_ed25519_key /var/log/wtmp /var/log/cloud-init.log /var/log/journal/*/*; do stat -c '%n|%i|%s|%.9Y|%.9Z|%.9W' $x; done
echo "##inode"; debugfs -R "stat <$(stat -c %i $F)>" $R 2>/dev/null
echo "##super"; dumpe2fs -h $R 2>/dev/null
echo "##boots"; journalctl --list-boots --no-pager
echo "##journal"; journalctl -o short-unix --no-pager | grep -E 'kernel: (Linux version|.*EXT4-fs)|systemd-logind|sshd|qemu-ga|systemd-journald|Shutting down|cloud-init.*(ssh|SSH|key)|OpenSSH|(Starting|Finished|Stopping|Stopped).*(loud-init|QEMU)|clock'
echo "##wtmp"; last -F -x
echo "##instances"; stat -c '%n|%.9Y|%.9Z|%.9W' /var/lib/cloud/instances/* /var/lib/cloud/instances/*/sem/config_ssh /var/lib/cloud/instance; cat /var/lib/cloud/data/previous-instance-id /var/lib/cloud/data/instance-id
echo "##cilog"; grep -E 'running .init-local|iid|authorized_keys|Writing to /etc/ssh|ssh_host' /var/log/cloud-init.log | cut -c1-260
echo "##keys"; grep -H . /root/.ssh/authorized_keys /home/*/.ssh/authorized_keys; ssh-keygen -lf $F; grep -Ho "ssh-ed25519 [^\" ]* [a-z]*" /var/lib/cloud/instances/*/user-data.txt
echo "##dirs"; for x in /home/*/.ssh/authorized_keys /var/lib/cloud/instances/*/user-data.txt; do stat -c "%n|%i|%s|%.9Y|%.9Z|%.9W" $x; done
echo "##end"
