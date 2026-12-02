#include <stdio.h>
#include <stdlib.h>

#include "commun.h"
#include "E3.h"

#define GRAINE 67
#define MAX_REDEMARRAGES 100
#define MAX_DEPLACEMENTS_PAR_CAMERA 100

int* camera_par_colonne = NULL;
int* camera_par_diag1 = NULL;   // indice = ligne + colonne
int* camera_par_diag2 = NULL;   // indice = ligne - colonne + n - 1

int* colonnes_minimum = NULL;
long long paires_en_conflit = 0;

void initialiser_e3(void)
{
    colonnes_camera = allouer((size_t) n, sizeof(int));
    camera_par_colonne = allouer((size_t) n, sizeof(int));
    camera_par_diag1 = allouer(2 * (size_t) n - 1, sizeof(int));
    camera_par_diag2 = allouer(2 * (size_t) n - 1, sizeof(int));
    colonnes_minimum = allouer((size_t) n, sizeof(int));
    srand(GRAINE);
}

void liberer_e3(void)
{
    free(camera_par_colonne);
    free(camera_par_diag1);
    free(camera_par_diag2);
    free(colonnes_minimum);
}

void poser_camera(int ligne, int colonne)
{
    colonnes_camera[ligne] = colonne;
    paires_en_conflit += camera_par_colonne[colonne] + camera_par_diag1[ligne + colonne] + camera_par_diag2[ligne - colonne + n - 1];
    camera_par_colonne[colonne]++;
    camera_par_diag1[ligne + colonne]++;
    camera_par_diag2[ligne - colonne + n - 1]++;
}

void retirer_camera(int ligne)
{
    int colonne = colonnes_camera[ligne];
    camera_par_colonne[colonne]--;
    camera_par_diag1[ligne + colonne]--;
    camera_par_diag2[ligne - colonne + n - 1]--;
    paires_en_conflit -= camera_par_colonne[colonne] + camera_par_diag1[ligne + colonne] + camera_par_diag2[ligne - colonne + n - 1];
}

int nombre_de_conflits(int ligne, int colonne)
{
    int total = camera_par_colonne[colonne]
              + camera_par_diag1[ligne + colonne]
              + camera_par_diag2[ligne - colonne + n - 1];
    if (colonnes_camera[ligne] == colonne) total -= 3;
    return total;
}

void placement_au_hasard(void)
{
    for (int c = 0; c < n; c++) camera_par_colonne[c] = 0;
    for (int d = 0; d < 2 * n - 1; d++)
    {
        camera_par_diag1[d] = 0;
        camera_par_diag2[d] = 0;
    }
    paires_en_conflit = 0;

    for (int ligne = 0; ligne < n; ligne++)
        poser_camera(ligne, rand() % n);
}

int recuperer_ligne_en_conflit(void)
{
    int ligne = rand() % n;
    while (nombre_de_conflits(ligne, colonnes_camera[ligne]) == 0)
    {
        ligne = rand() % n;
    } 
    return ligne;
}

int meilleure_colonne(int ligne)
{
    int colonne = 0;
    int conflits_minimum = nombre_de_conflits(ligne, colonne);
    int compteur_conflits_minimum = 0;
    colonnes_minimum[compteur_conflits_minimum] = colonne;
    compteur_conflits_minimum++;

    for (; colonne < n; colonne++)
    {
        int conflits = nombre_de_conflits(ligne, colonne);
        if (conflits < conflits_minimum)
        {
            conflits_minimum = conflits;
            compteur_conflits_minimum = 0;
            colonnes_minimum[compteur_conflits_minimum] = colonne;
            compteur_conflits_minimum++;
        }
        else if (conflits == conflits_minimum)
        {
            colonnes_minimum[compteur_conflits_minimum] = colonne;
            compteur_conflits_minimum++;
        }
    }

    return colonnes_minimum[rand() % compteur_conflits_minimum];
}

void placer_e3(void)
{
    long long max_deplacements = (long long) MAX_DEPLACEMENTS_PAR_CAMERA * n;

    for (int essai = 0; essai <= MAX_REDEMARRAGES; essai++)
    {
        placement_au_hasard();

        for (long long deplacement = 0; deplacement < max_deplacements && paires_en_conflit != 0; deplacement++)
        {
            int ligne = recuperer_ligne_en_conflit();
            int colonne = meilleure_colonne(ligne);

            retirer_camera(ligne);
            poser_camera(ligne, colonne);

            camera_compteur++;
        }

        if (paires_en_conflit == 0)
        {
            solution_compteur = 1;
            return;
        }
    }
}
