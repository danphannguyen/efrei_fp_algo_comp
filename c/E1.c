#include <stdlib.h>

#include "E1.h"

static int taille_n;
static int option_tout;
static int trouve;
static int *colonne_de;
static long long nb_solutions;
static long long nb_noeuds;

/*
 * Vérifie si la case (ligne, colonne) est attaquée par une caméra déjà posée
 * sur une ligne précédente (0 .. ligne - 1).
 */
static int est_attaquee(int ligne, int colonne)
{
    for (int l = 0; l < ligne; l++) {
        int c = colonne_de[l];
        if (c == colonne || abs(c - colonne) == ligne - l) {
            return 1;
        }
    }
    return 0;
}

/*
 * Place récursivement une caméra sur chaque ligne de haut en bas,
 * en testant les colonnes de 0 à taille_n - 1 dans l'ordre croissant.
 */
static void placer(int ligne)
{
    if (ligne == taille_n) {
        nb_solutions++;
        if (!option_tout) {
            trouve = 1;
        }
        return;
    }

    for (int colonne = 0; colonne < taille_n; colonne++) {
        if (!est_attaquee(ligne, colonne)) {
            colonne_de[ligne] = colonne;
            nb_noeuds++;
            placer(ligne + 1);
            if (trouve) {
                return;
            }
        }
    }
}

void resoudre_E1(int n, int mode_tout, int *solution,
                 long long *nombre_solutions, long long *noeuds)
{
    taille_n = n;
    option_tout = mode_tout;
    trouve = 0;
    colonne_de = solution;
    nb_solutions = 0;
    nb_noeuds = 0;

    placer(0);

    *nombre_solutions = nb_solutions;
    *noeuds = nb_noeuds;
}
