#!/bin/bash
# fetch.sh KIND RUNNUMBER DEST : merge result branches into one folder
mkdir -p $3/evidence $3/truth $3/host
git fetch -q origin "+refs/heads/results/$1-$2-*:refs/remotes/origin/results/$1-$2-*"
for b in $(git for-each-ref --format='%(refname)' "refs/remotes/origin/results/$1-$2-*"); do t=$(mktemp -d); git archive $b | tar xf - -C $t; cp $t/out/evidence/* $3/evidence/; cp $t/out/truth/* $3/truth/; cp $t/host.txt $3/host/${b##*-}.txt; done
