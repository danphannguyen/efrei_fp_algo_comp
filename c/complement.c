#include <stdio.h>
#include <stdlib.h>

#include "commun.h"
#include "complement.h"

void initialiser_complement(void)
{
    colonnes_camera = allouer((size_t) n, sizeof(int));
}

/*
 * Construction explicite en O(N)
 * Place les caméras selon deux escaliers de pas +2 (colonnes impaires puis paires),
 * avec un ajustement aux extrémités pour N mod 6 == 2 et N mod 6 == 3 afin
 * d'éviter tout conflit de diagonale.
 */
void placer_complement(void)
{
    if (n == 2 || n == 3) {
        solution_compteur = 0;
        return;
    }
    if (n == 1) {
        colonnes_camera[0] = 0;
        camera_compteur = 1;
        solution_compteur = 1;
        return;
    }

    int ligne = 0;
    int reste = n % 6;

    if (reste == 2) {
        for (int c = 1; c < n; c += 2) colonnes_camera[ligne++] = c;
        colonnes_camera[ligne++] = 2;
        colonnes_camera[ligne++] = 0;
        for (int c = 6; c < n; c += 2) colonnes_camera[ligne++] = c;
        colonnes_camera[ligne++] = 4;
    } else if (reste == 3) {
        for (int c = 3; c < n; c += 2) colonnes_camera[ligne++] = c;
        colonnes_camera[ligne++] = 1;
        for (int c = 4; c < n; c += 2) colonnes_camera[ligne++] = c;
        colonnes_camera[ligne++] = 0;
        colonnes_camera[ligne++] = 2;
    } else {
        for (int c = 1; c < n; c += 2) colonnes_camera[ligne++] = c;
        for (int c = 0; c < n; c += 2) colonnes_camera[ligne++] = c;
    }

    camera_compteur = ligne;
    solution_compteur = 1;
}
