# Plan for the repeat on Proxmox VE, fixed before the runs

- Question: do the frozen rules give the same kind of answer when the host is operated with the tools of Proxmox VE?
- Rules: `classify.py`, `parse.py`, `baselines.py` and `evaluate.py`, unchanged (`FROZEN.sha256`). No rule is changed after these runs.
- Host: Proxmox VE installed on Debian 13 in a virtual machine (`pve/host.sh`), with the Proxmox kernel. The tenant guests run inside it. This adds one level of virtualisation and makes boots slower.
- Actions: `qm` and `pvesh` for start, stop, shutdown, cloud-init keys, guest command execution and guest file writing. The agent function for adding SSH keys is sent through the agent socket of the guest on the host, because `qm guest cmd` does not offer it. Paths A1 and A2 work on the raw disk file of the stopped guest.
- Ordinary event I: the name server in the Proxmox cloud-init settings is changed, which makes Proxmox VE generate a new instance identifier.
- Runs: `pve/plan.py pve`, 90 runs, 5 paths x 3 manipulation levels x 6. A run that fails for technical reasons is listed and repeated with a new seed. The scenarios come from the same author as the rules.
- Measures at L0: share of runs with the right path; path D runs blamed on the host; host-side runs answered with D; undetermined runs. Exact 95% intervals. The two simple rules are reported for comparison. L1 to L3 are reported without tests.
- The runs are too few for a test against the main runs. Results are reported separately and are not pooled.
- The smoke tests (`pve/plan.py smoke`) checked the scripts only and are not counted.
