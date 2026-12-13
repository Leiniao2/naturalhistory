#!/bin/zsh
# render.sh <picked.tsv> <outdir> : renders every picked species with the editor's
# SpeciesShotOnRequest (the map's material and lighting, as the game draws it) into
# <outdir>/renders/<id>_{quarter,side,top}.png. Needs the Unity editor open on the project.
set -u
cd ~/Personal/naturalhistory
list=$1 out=$2
mkdir -p $out/renders
while IFS=$'\t' read -r age id model name sci why zh; do
  [[ -z $id ]] && continue
  [[ -f $out/renders/${id}_quarter.png ]] && continue        # resume: done already
  until mkdir Temp/nh_species.lock 2>/dev/null; do sleep 2; done # one shot at a time, across sessions
  rm -f Temp/nh_species.txt Temp/nh_species_{quarter,side,top,head}.png
  echo "$model" > Temp/nh_species.request
  for i in $(seq 1 120); do sleep 1; [[ -f Temp/nh_species.txt ]] && break; done
  for v in quarter side top; do cp Temp/nh_species_$v.png $out/renders/${id}_$v.png 2>/dev/null; done
  rmdir Temp/nh_species.lock
  [[ -f $out/renders/${id}_quarter.png ]] && echo "ok   $age $id" || echo "FAIL $age $id ($(head -c 200 Temp/nh_species.txt 2>/dev/null))"
done < $list
