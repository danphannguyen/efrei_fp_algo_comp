#include <stdio.h>
#include <stdlib.h>

#include "commun.h"
#include "complement.h"

void initialiser_complement(void)
{
    colonnes_camera = allouer((size_t) n, sizeof(int));
}

void placer_complement(void)
{
    int last_odd_col = (n/2);
    last_odd_col = last_odd_col*2 - 1;
    for (int i = 0; i < (n/2); i++)
    {
        colonnes_camera[i] = i*2;
        colonnes_camera[n-1-i] = last_odd_col - i*2;
        camera_compteur++;
    }
    solution_compteur = 1;
    return;
}