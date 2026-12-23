#!/bin/bash
# Reconstruit tout le contenu depuis Blender : ./build.sh [world kit char tex]
cd "$(dirname "$0")/blender"; PY=${PY:-python3}   # un Python où « pip install bpy numpy scipy pillow » a été fait
for t in "${@:-tex kit world char}"; do for s in $t; do case $s in
 tex) $PY tex_brush.py & $PY tex_leaves.py & wait; for i in 0 1 2 3 4 5; do $PY tex_clouds.py $i; done; $PY tex_atlas.py; $PY tex_sea.py;;
 kit) $PY kit.py;; world) $PY world.py;; char) $PY char.py;; esac; done; done
