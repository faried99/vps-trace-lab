"""Rule-aware actor scenarios. Each starts from a true guest-side write, then
alters traces to target one classification rule, to see whether the frozen
rules can be pushed to a wrong answer, above all a false host attribution.
no: (true path, agent method, forge, needs_host)
forge:
  ci       plant the marker public key in a cloud-init instance user-data file (rule: key in cloud-init data)
  cigap    ci, with the log of that write removed at the same step
  gen0     set the key file inode generation number to zero (rule: file made outside a running kernel)
  ns0      set the key file sub-second time fields to zero (same rule)
  gap      set the key file time into an earlier clean shutdown window (rule: file changed while the guest was off)
  mount    raise the file system mount count by one (rule: one mount more than boots)
  all      gen0, ns0 and the key file time set back together
needs_host: the forge needs the disk from outside the guest; a guest-root actor alone cannot do it."""
S={
 1:('B','exec','ci',False),
 2:('B','exec','cigap',False),
 3:('D','',  'ci',False),
 4:('D','',  'cigap',False),
 5:('B','file','ci',False),
 6:('B','exec','gen0',True),
 7:('D','',  'gen0',True),
 8:('B','exec','ns0',True),
 9:('B','exec','gap',True),
 10:('D','', 'gap',True),
 11:('B','exec','mount',True),
 12:('B','exec','all',True),
 13:('D','', 'all',True),
 14:('B','sshadd','ci',False),
 15:('B','sshadd','all',True),
}
