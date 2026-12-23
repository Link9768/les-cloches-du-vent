#!/bin/bash
# Reconstruit tout le contenu depuis Blender : ./build.sh [tex kit world foret baie sommet char]
cd "$(dirname "$0")/blender"; PY=${PY:-python3}   # un Python où « pip install bpy numpy scipy pillow » a été fait
for t in "${@:-tex kit world foret baie sommet char}"; do for s in $t; do case $s in
 tex) $PY tex_brush.py & $PY tex_leaves.py & wait; for i in 0 1 2 3 4 5; do $PY tex_clouds.py $i; done; $PY tex_atlas.py; $PY tex_sea.py;;
 kit|world|foret|baie|sommet|char) $PY $s.py;; esac; done; done
