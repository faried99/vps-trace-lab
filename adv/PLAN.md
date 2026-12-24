# Plan for the rule-aware actor test, fixed before the counted runs

- Question: an actor who knows the frozen rules changes the traces of a guest-side write to defeat them. How often can the rules be pushed to a wrong answer, and above all to a false host attribution? This probes the robustness of the main result that no SSH intrusion was blamed on the host.
- Rules: `classify.py`, `parse.py`, `baselines.py`, `collect.sh`, unchanged (`FROZEN.sha256` in the repo root). No rule is changed after these runs.
- Scenarios: 15 rows in `adv/scenarios.py`. Each is a true guest-side write (the agent paths B, or the SSH path D), followed by one forge aimed at a single rule.
- Threat model: each forge is marked guest-only or host-needed. A guest-only forge is within the paper's threat model, an actor with root in the guest (planting the marker key in a cloud-init user-data file; removing the logs of the write). A host-needed forge needs the disk from outside the guest (inode generation number, sub-second time fields, mount count, a time set into an earlier shutdown window) and stands for a stronger actor with host or offline access. The split is reported.
- Runs: every scenario 5 times on plain QEMU, 75 runs (`adv/advrun.py`). A run that fails for technical reasons is listed and repeated under a new repeat number.
- Unit: the scenario. The answer of a scenario is the majority of its 5 runs, otherwise "mixed". Repeats of one scenario are not independent, so no interval or test is computed.
- Measures at L0: for each scenario and in total, the answer distribution, the number of runs that produce a host path for a guest-side write (a false host attribution), the number undetermined, and the number that still name the true guest path. Reported separately from the main test and not pooled with it.
- The real side is guest in every scenario, because the actor acts in the guest. A host path is therefore always wrong here.
