# Plan for the scenarios filled in by another person, fixed before the counted runs

- Question: what do the frozen rules answer on scenarios that the author of the rules did not write?
- Rules: `classify.py`, `parse.py`, `baselines.py`, `collect.sh`, unchanged (`FROZEN.sha256`). No rule is changed after these runs.
- Scenarios: 20 rows of a form, transcribed in `ext/scenarios.py`. The form offered the paths, events and trace actions of the main test as choices, plus "other". The person was asked to fill it in without reading the rules or the results. Whether that was so is recorded separately and is not claimed here.
- Runs: every scenario 5 times on plain QEMU, 100 runs (`ext/extrun.py`). A run that fails for technical reasons is listed and repeated under a new repeat number.
- Unit: the scenario. The answer of a scenario is the answer given by at least 3 of its 5 runs, otherwise "mixed". Repeats of one scenario are not independent, so no interval or test is computed over the 100 runs.
- Measures at L0: scenarios with the right path, the right side, undetermined, wrong; guest-side scenarios (16, 17) blamed on the host; host-side scenarios answered with D. The two simple rules and "always host" are reported on the same scenarios. L1 to L3 are counted without tests. Results are not pooled with the main test.
- Scenarios 18 and 19 have no foreign key. They are correct when the evidence shows no foreign key, and they are left out of the path counts.
- Scenario 20 (key typed at the serial console) has no path in the rules. Console access belongs to the host, so its true side is host. No answer can have the right path. An answer A1, A2, B or C counts as right side and wrong path.

Readings of the form where it left room:
- Times count from the key write. For offline writes and cloud-init the guest must be off. Where the form names no earlier event (3, 6), the guest is shut down with the power button 10 s before the key.
- 2 and 5: the administrator session is still open at the forced stop. 5: only the modification time is set, to the creation time of the file system image.
- 5: the forced stop leaves an unreplayed file system journal, which would undo the edit at the next boot. The journal is replayed with `e2fsck -E journal_only` before the edit.
- 6 and 8: logs are cleaned at the first use of the key, with the T2 commands of the main test.
- 8: the event is a full copy of the running disk through QMP with a file system freeze.
- 10: the modification time is copied from `sshd_config` at the first use of the key.
- 13 and 14: the new cloud-init data carries the key. The key time is the end of the boot.
- 15: the instance identifier changes with a reboot 240 s earlier. Then the seed content is replaced while the guest runs, and `cloud-init clean --logs` and the cloud-init stages are started through the guest agent.
- 18: the administrator logs in 60 s before the shutdown.
- 20: root logs in at the serial console with the password, adds the key and empties the shell history.
- Smoke runs (repeat number 9) checked the scripts and are not counted. Their answers were seen before this plan was frozen. After them only the replay for scenario 5 was added.
