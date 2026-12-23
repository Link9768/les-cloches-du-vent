#!/bin/bash
# Met à jour le site GitHub Pages : copie le jeu seul (sans les modèles .glb ni les pages de travail) sur la branche gh-pages.
# Usage : outils/publier.sh          envoie sur GitHub
#         outils/publier.sh dossier  prépare seulement les fichiers dans ce dossier
set -euo pipefail; cd "$(dirname "$0")/.."
D=${1:-$(mktemp -d)}; mkdir -p "$D"/{js,lib,assets}
cp game/index.html "$D"/; cp game/js/*.js "$D"/js/; cp game/lib/{three,addons}.js "$D"/lib/
cp game/assets/{brush,leaves,clouds,sea,vue-1,vue-2,vue-3,vue-4}.webp game/assets/{world,kit,col,level}{,_2,_3,_4}.json game/assets/{mina,bud}.json "$D"/assets/; touch "$D"/.nojekyll
[ $# -gt 0 ] && exit 0
trap 'rm -rf "$D" "$I"' EXIT; I=$(mktemp -u)
git fetch -q origin; P=$(git rev-parse -q --verify refs/remotes/origin/gh-pages || true)
T=$(export GIT_INDEX_FILE="$I"; G=$(git rev-parse --absolute-git-dir); cd "$D"; git --git-dir="$G" --work-tree="$D" add -A -f .; git --git-dir="$G" write-tree)
[ -n "$P" ] && [ "$(git rev-parse "$P^{tree}")" = "$T" ] && { echo "Le site est déjà à jour."; exit 0; }
C=$(git commit-tree "$T" ${P:+-p "$P"} -m "${MSG:-Site : version $(git rev-parse --short HEAD)}")
git push origin "$C:refs/heads/gh-pages"
