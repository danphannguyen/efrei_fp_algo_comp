# Projet final — Algorithmie comparative (Sujet D : problème des N reines)

## Compilation (C)

Depuis la racine du dossier `efrei_fp_algo_comp/` :

```sh
# Compiler le programme principal
gcc -std=c11 -O2 -Wall -Wextra -o c/main c/main.c c/E1.c c/commun.c

make -C c main

# Compiler le lanceur de mesure mémoire (macOS / Linux / WSL)
gcc -std=c11 -O2 -Wall -Wextra -o c/lanceur_memoire c/lanceur_memoire.c
```

Ou via le `Makefile` dans `c/` (compile `exemple` et `lanceur_memoire`) :

```sh
cd c && make
cd c && make clean
```

## Exécution

```sh
# Chercher un seul placement
./c/main <algorithme> <N>

# Compter tous les placements possibles
./c/main <algorithme> <N> tout
```

Exemples :

```sh
./c/main e1 8
./c/main e1 8 tout
```
