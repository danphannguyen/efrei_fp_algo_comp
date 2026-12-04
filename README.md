# Projet final — Algorithmie comparative (Sujet D : problème des N reines)

Placement de N caméras sur un parking N × N sans brouillage (ligne, colonne, diagonale),
codé en **C** et en **Go** avec trois approches principales et un complément en C :

| Algorithme | Approche | Langages |
|---|---|---|
| `E1` | backtracking naïf (parcourt les caméras déjà posées) | C, Go |
| `E2` | backtracking avec tableaux d'occupation (colonnes et diagonales) | C, Go |
| `E3` | min-conflits : recherche locale, graine fixe (67) | C, Go |
| `E4` | complément : construction directe en escalier en O(N) | C uniquement |

## Organisation du dépôt

```
c/          sources C (E1, E2, E3, complement), commun.c / commun.h (kit), Makefile, lanceur_memoire.c
go/         sources Go (E1, E2, E3), Makefile
tests/      cas de test (cas_tests.txt pour comparer.py, cas_tests_e3.txt et cas_tests_e4.txt pour verifier.py)
bench/      cas de mesure (placement, tous les placements, E3, E4)
scripts/    comparer.py et mesurer.py (kit), verifier.py, mesurer_e3.py, graphes.py, graphique.py
results/    mesures (CSV) et graphiques (HTML + SVG)
docs/       rapport d'analyse (rapport.pdf), complément E4 (complement.pdf) et support d'oral
```

Pas de dossier `data/` : le sujet D n'a pas de fichier d'entrée (seulement N).

## Prérequis

- `gcc` et `make` (macOS : `xcode-select --install` ; Linux / WSL : `sudo apt install gcc make`) ;
- Go 1.21 ou plus récent (<https://go.dev/dl/>) ;
- Python 3 (aucune bibliothèque à installer). Selon le système, la commande est `python3` ou `python`.

## Compilation

```sh
cd c  && make && cd ..     # c/main, c/lanceur_memoire  (gcc -std=c11 -O2 -Wall -Wextra)
cd go && make && cd ..     # go/main  (compile tous les .go du dossier)
```

`make clean` dans chaque dossier supprime les binaires.

## Exécution

```sh
./c/main <algorithme> <N> [tout]
./go/main <algorithme> <N> [tout]
```

- `<algorithme>` : `E1`, `E2`, `E3` (C et Go) ou `E4` (C uniquement, en majuscules) ;
- sans option : cherche un placement ; avec `tout` : compte tous les placements (uniquement `E1` et `E2`).

```sh
./c/main E1 8          # SOLUTION 0 4 7 5 2 6 1 3 / NOEUDS 113
./go/main E2 8 tout    # SOLUTIONS 92 / NOEUDS 2056
./c/main E3 1000       # placement trouvé par min-conflits
./c/main E4 10000      # construction directe en escalier (C uniquement)
```

Le résultat est sur la sortie standard, le temps de l'algorithme sur la sortie d'erreur
(`TEMPS_MS 0.123`). Une entrée invalide affiche `ERREUR <explication>` et renvoie le code 1.

## Tests

Toutes les commandes se lancent depuis ce dossier, après la compilation.

```sh
# E1 et E2 (+ cas limites et entrées invalides) : C et Go doivent afficher exactement la même sortie
python3 scripts/comparer.py --cmd1 c/main --cmd2 go/main --cas tests/cas_tests.txt

# E3 : C et Go n'ont pas le même générateur de hasard, on vérifie que chaque placement est valide
python3 scripts/verifier.py --cmd c/main --cmd go/main --cas tests/cas_tests_e3.txt

# E4 (complément en C uniquement) : vérification des 3 cas N mod 6 et des cas limites
python3 scripts/verifier.py --cmd c/main --cas tests/cas_tests_e4.txt

# Vérifier une seule sortie
./c/main E3 100 | python3 scripts/verifier.py 100
```

## Mesures

`mesurer.py` lance chaque cas 5 fois, garde la médiane de `TEMPS_MS` et mesure le pic de mémoire
(avec `c/lanceur_memoire`, Linux / macOS / WSL). Les deux langages s'ajoutent au même CSV :
supprimez `results/mesures.csv` avant de tout remesurer.

```sh
rm -f results/mesures.csv results/noeuds.csv
for f in placement tout e3; do
  python3 scripts/mesurer.py --cmd c/main  --langage C  --cas bench/cas_$f.txt --sortie results/mesures.csv
  python3 scripts/mesurer.py --cmd go/main --langage Go --cas bench/cas_$f.txt --sortie results/mesures.csv
done
```

Durée : environ 10 minutes, surtout à cause de `E1 32` (plus de 10 s par exécution).

Comparaison C / Go de E3 à nombre de noeuds égal (N de 500 à 40 000) :

```sh
python3 scripts/mesurer_e3.py
```

Mesures du complément E4 (C uniquement, N jusqu'à 1 000 000) :

```sh
rm -f results/mesures_e4.csv
python3 scripts/mesurer.py --cmd c/main --langage C --cas bench/cas_e4.txt --sortie results/mesures_e4.csv
```

## Graphiques

```sh
python3 scripts/graphes.py
```

| Fichier | Contenu |
|---|---|
| `results/graphes.html` | graphes et tableaux de E1, E2, E3 (à ouvrir dans un navigateur) |
| `results/graphes_e3.html` | comparaison C / Go de E3 en fonction du nombre de noeuds |
| `results/svg/*.svg` | chaque graphe seul, à insérer dans le rapport |
| `results/mesures.csv`, `results/mesures_e3.csv`, `results/mesures_e4.csv`, `results/noeuds.csv` | données brutes |
