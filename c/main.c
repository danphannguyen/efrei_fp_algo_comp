#include <stdio.h>
#include <string.h>

#include "commun.h"

int main(int argument_compteur, char *argument_valeur[])
{
    int n;
    int mode_tout = 0;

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

    printf("OK algorithme=%s N=%d mode_tout=%d\n", argument_valeur[1], n, mode_tout);
    return 0;
}
