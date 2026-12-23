#!/bin/sh
# Demarre nginx, puis regarde toutes les 20 minutes si une nouvelle version est publiee.
# Une version incomplete n'est jamais mise en service : l'ancienne reste.
D=https://github.com/Leonessa2/kiosque
S=/srv/site
mkdir -p $S
relever() {
  v=$(wget -q -T 20 -O - "https://raw.githubusercontent.com/Leonessa2/kiosque/publie/version.txt" | tr -cd '0-9A-Za-z_-' | cut -c1-60)
  [ -n "$v" ] || { echo "releve : version illisible, on garde l'actuelle"; return; }
  [ "$(cat $S/courant/version.txt 2>/dev/null)" = "$v" ] && return
  rm -rf $S/arrive; mkdir -p $S/arrive
  if wget -q -T 60 -O $S/arrive.tgz "$D/archive/refs/heads/publie.tar.gz" && tar -xzf $S/arrive.tgz -C $S/arrive --strip-components 1; then
    n=0
    for d in vevetracker.com vevemarket.com veveguide.com vevenft.com vevecoach.com vevenews.com omifrance.fr vevemightys.com; do
      [ -s "$S/arrive/$d/index.html" ] && [ -s "$S/arrive/$d/sitemap.xml" ] && n=$((n+1))
    done
    w=$(cat $S/arrive/version.txt)
    if [ $n -eq 8 ] && [ -n "$w" ]; then
      rm -rf "$S/v-$w"; mv $S/arrive "$S/v-$w"
      ln -sfn "v-$w" $S/nouveau && mv -T $S/nouveau $S/courant 2>/dev/null || ln -sfn "v-$w" $S/courant
      echo "releve : $w en ligne"
      ls -d $S/v-* | sort -r | tail -n +4 | xargs -r rm -rf
    else
      echo "releve : version incomplete ($n sites sur 8), on garde l'actuelle"
    fi
  else
    echo "releve : telechargement rate, on garde l'actuelle"
  fi
  rm -rf $S/arrive $S/arrive.tgz
}
# le reglage nginx vient du meme commit que cette boucle ; sans reseau, on reprend la copie gardee
wget -q -T 20 -O $S/nginx.neuf "https://raw.githubusercontent.com/Leonessa2/kiosque/$REV/serveur/nginx.conf" && [ -s $S/nginx.neuf ] && mv $S/nginx.neuf $S/nginx.conf
cp $S/nginx.conf /etc/nginx/conf.d/default.conf
nginx -t || exit 1
relever
( while :; do sleep 1200; relever; done ) &
exec nginx -g 'daemon off;'
