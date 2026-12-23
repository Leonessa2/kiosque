# kiosque

Huit petits sites statiques, écrits par un seul programme.

- `construire.py` : lit les données du jour et écrit `dist/<domaine>/`. `--telecharger` va les chercher d'abord.
- `controles.py` : liens, titres, mots interdits, nombre de pages. En erreur, rien n'est publié.
- `sites/<nom>/` : le rendu, la feuille de style, les polices et le script d'un site.
- `outils/` : lecture des données et écriture des pages.
- `serveur/` : réglage nginx et boucle qui relève la branche `publie`.
- `.github/workflows/construire.yml` : construit deux fois par jour et à chaque modification, puis remplace la branche `publie`.

Aucune clé, aucun jeton, aucun service payant. Seule dépendance : Python 3 (bibliothèque standard).

Essayer sur sa machine : `python3 construire.py --telecharger && python3 -m http.server -d dist/vevetracker.com`.
