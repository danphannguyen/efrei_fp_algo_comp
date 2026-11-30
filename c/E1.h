#ifndef E1_H
#define E1_H

/*
 * Algorithme E1 : backtracking naïf.
 * Utilise les globales n et mode_tout (voir commun.h).
 */

/* Résultats de la recherche, lus par main.c pour l'affichage. */
extern int* colonnes_camera;   /* colonne de la caméra de chaque ligne */
extern int camera_compteur;    /* NOEUDS : caméras posées pendant la recherche */
extern int solution_compteur;  /* nombre de solutions trouvées */

void initialiser_e1(void);
void placer_e1(int ligne);
int est_attaquee(int ligne, int colonne);

#endif
