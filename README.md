# kiosque

Huit petits sites statiques, écrits par un seul programme.

- `construire.py` : lit les données du jour et écrit `dist/<domaine>/`. `--telecharger` va les chercher d'abord.
- `controles.py` : liens, titres, mots interdits, nombre de pages. En erreur, rien n'est publié.
- `sites/<nom>/` : le rendu, la feuille de style, les polices, les décors et le script d'un site. Les textes sont dans `articles.py` (news, omi), `guides.py` (guide), `textes.py` et `sens.py` (tracker).
- `outils/` : lecture des données, annonces officielles (`flux.py`) et écriture des pages.
- `outils/decors/` : programmes qui ont fabriqué les décors (à lancer à la main ; ils lisent et écrivent dans `/tmp`).
- `mints/` : historique de chaque numéro, calculé une fois à partir des transferts publics (décembre 2021 au 16 juillet 2026).
- `serveur/` : réglage nginx et boucle qui relève la branche `publie`.
- `.github/workflows/construire.yml` : construit deux fois par jour et à chaque modification, puis remplace la branche `publie`.

Ajouter un article : une entrée de plus dans `articles.py` ou `guides.py`, une image du même nom dans le dossier du site, puis pousser.

Aucune clé, aucun jeton, aucun service payant. Seule dépendance : Python 3 (bibliothèque standard).

Essayer sur sa machine : `python3 construire.py --telecharger && python3 -m http.server -d dist/vevetracker.com`.
