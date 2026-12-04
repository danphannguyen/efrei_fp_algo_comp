Explication de l'algorithme E4 (construction directe en escalier, O(N))

Contrairement à E1/E2 (backtracking) et E3 (recherche locale min-conflits),
E4 ne fait aucune recherche ni tirage aléatoire : elle construit directement une
solution valide en une seule passe sur les N lignes.

L'idée repose sur deux escaliers de pas +2 (pente 1/2), qui ne peuvent jamais
partager de colonne ni de diagonale (pente ±1) au sein d'un même bloc :
- bloc du haut : colonnes impaires ;
- bloc du bas  : colonnes paires.

Cas limites :
- N = 1      -> SOLUTION 0 (NOEUDS 1)
- N = 2 ou 3 -> AUCUNE_SOLUTION (NOEUDS 0)

Pour N >= 4, on distingue trois cas selon N mod 6 afin d'éviter les conflits de
diagonales entre le bloc du haut et le bloc du bas :

1) Cas général (N mod 6 != 2 et N mod 6 != 3) :
   Colonnes impaires (1, 3, 5, ...) puis colonnes paires (0, 2, 4, ...).
   Exemple N = 7 -> 1 3 5 0 2 4 6

2) Cas N mod 6 == 2 (ex. 8, 14, 20) :
   Colonnes impaires, puis 2, 0 inversés, puis paires à partir de 6, puis 4 en dernier.
   Exemple N = 8 -> 1 3 5 7 2 0 6 4

3) Cas N mod 6 == 3 (ex. 9, 15, 21) :
   Colonnes impaires dès 3 suivies de 1, puis colonnes paires dès 4 suivies de 0, 2.
   Exemple N = 9 -> 3 5 7 1 4 6 8 0 2

Complexité :
- Temps   : O(N) strict (chaque case de colonnes_camera est écrite une seule fois).
- Mémoire : O(N) (un seul tableau d'entiers de taille N).

Limites :
- Fournit toujours exactement la même structure en escalier pour un N donné.
- Ne supporte pas l'option "tout" (renvoie une erreur code 1).
- Implémentée en C uniquement (non portée en Go).
