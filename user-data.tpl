#cloud-config
hostname: tenant
disable_root: false
ssh_pwauth: true
chpasswd: {expire: false, list: ["root:LabOnly-123"]}
write_files:
- path: /etc/ssh/sshd_config.d/10-lab.conf
  content: "PermitRootLogin yes\nPasswordAuthentication yes\n"
runcmd: [systemctl restart ssh, systemctl enable --now qemu-guest-agent]
ssh_authorized_keys: ["COLLECTOR_KEY"]
