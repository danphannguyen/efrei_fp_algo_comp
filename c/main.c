#include <stdio.h>
#include <string.h>

#include <stdlib.h>

#include "commun.h"
#include "E1.h"
#include "E2.h"
#include "E3.h"
#include "complement.h"

int main(int argument_compteur, char *argument_valeur[])
{
    if (argument_compteur != 3 && argument_compteur != 4) {
        erreur("utilisation : %s <algorithme> <N> [tout]", argument_valeur[0]);
    }

    n = valider_parametre_N(argument_valeur[2]);

    if (argument_compteur == 4) {
        if (strcmp(argument_valeur[3], "tout") != 0) {
            erreur("option invalide : '%s' (attendu : \"tout\")", argument_valeur[3]);
        }
        mode_tout = 1;
    }

    /* Chronomètre : uniquement l'algorithme (pas la lecture des arguments ni l'affichage). */
    double debut = chrono_ms();

    if (strcmp(argument_valeur[1], "E1") == 0) {
        initialiser_e1();
        placer_e1(0);
    } else if (strcmp(argument_valeur[1], "E2") == 0) {
        initialiser_e2();
        placer_e2(0);
        liberer_e2();
    } else if (strcmp(argument_valeur[1], "E3") == 0) {
        if (mode_tout) {
            erreur("l'option \"tout\" n'est pas disponible avec E3 (min-conflits)");
        }
        initialiser_e3();
        placer_e3();
        liberer_e3();
    } else if (strcmp(argument_valeur[1], "E4") == 0) {
        if (mode_tout) {
            erreur("l'option \"tout\" n'est pas disponible avec E4 (construction directe)");
        }
        initialiser_complement();
        placer_complement();
    } else {
        erreur("algorithme inconnu : '%s'", argument_valeur[1]);
    }

    double duree_ms = chrono_ms() - debut;

    if (mode_tout) {
        printf("SOLUTIONS %d\n", solution_compteur);
    } else if (solution_compteur > 0) {
        printf("SOLUTION");
        for (int l = 0; l < n; l++)
            printf(" %d", colonnes_camera[l]);
        printf("\n");
    } else {
        printf("AUCUNE_SOLUTION\n");
    }
    printf("NOEUDS %d\n", camera_compteur);
    afficher_temps("TEMPS_MS", duree_ms);

    free(colonnes_camera);
    return 0;
}
