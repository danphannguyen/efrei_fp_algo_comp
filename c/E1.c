#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "commun.h"
#include "E1.h"

int* colonnes_camera = NULL;
int camera_compteur = 0;
int solution_compteur = 0;

void initialiser_e1(void)
{
    colonnes_camera = allouer((size_t) n, sizeof(int));
}

void placer_e1(int ligne)
{
    if (ligne == n)
    {
        solution_compteur++;
        return;
    }
    for (int colonne = 0; colonne < n; colonne++)
    {
        if (!est_attaquee(ligne, colonne))
        {
            colonnes_camera[ligne] = colonne;
            camera_compteur++;
            placer_e1(ligne + 1);

            if (!mode_tout && solution_compteur > 0) return;
        }
    }
}

int est_attaquee(int ligne, int colonne)
{
    int c = 0;
    for (int l = 0; l < ligne; l++)
    {
        c = colonnes_camera[l];
        if (c == colonne || abs(c - colonne) == ligne - l) return 1;
    }
    return 0;
}