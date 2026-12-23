#!/bin/bash
set -e
cd "$(dirname "$0")"; mkdir -p img seed runs
while read n f size url sha; do
  curl -sfL -o img/$f "$url"; echo "$sha  img/$f" | sha256sum -c -
done < images.txt
for k in collector markerkey; do [ -f seed/$k ] || ssh-keygen -q -t ed25519 -N '' -C $k -f seed/$k; done
sed "s#COLLECTOR_KEY#$(cat seed/collector.pub)#" user-data.tpl > seed/ud
printf 'instance-id: tenant-0001\nlocal-hostname: tenant\n' > seed/md1; cloud-localds seed/s1.iso seed/ud seed/md1
while read n f size url sha; do bash build.sh $n $f $size > img/build$n.log 2>&1 || { tail -30 img/build$n.log; exit 1; }; done < images.txt
for n in 22 24; do python3 prep.py $n > runs/prep$n.log 2>&1 & done; wait
grep -H "^off" runs/prep22.log runs/prep24.log || { cat runs/prep*.log; exit 1; }
