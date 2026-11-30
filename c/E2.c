#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdbool.h>

#include "commun.h"
#include "E2.h"

bool* colonne_occupee = NULL;
bool* diag1_occupee = NULL;
bool* diag2_occupee = NULL;

void initialiser_e2(void)
{
    colonnes_camera = allouer((size_t) n, sizeof(int));
    colonne_occupee = allouer((size_t) n, sizeof(bool));
    diag1_occupee = allouer(2 * (size_t) n - 1, sizeof(bool));
    diag2_occupee = allouer(2 * (size_t) n - 1, sizeof(bool));
}

void liberer_e2(void)
{
    free(colonne_occupee);
    free(diag1_occupee);
    free(diag2_occupee);
}

void placer_e2(int ligne){
    if(ligne == n){
        solution_compteur++;
        return;
    }
    for(int colonne = 0; colonne <= n-1; colonne++){
        int d1 = ligne + colonne;
        int d2 = ligne - colonne + n - 1;
        if(!colonne_occupee[colonne] && !diag1_occupee[d1] && !diag2_occupee[d2]){
            colonne_occupee[colonne] = true;
            diag1_occupee[d1] = true;
            diag2_occupee[d2] = true;
            colonnes_camera[ligne] = colonne;
            camera_compteur++;
            placer_e2(ligne + 1);
            colonne_occupee[colonne] = false;
            diag1_occupee[d1] = false;
            diag2_occupee[d2] = false;

            if (!mode_tout && solution_compteur > 0) return;
        }
    }
}