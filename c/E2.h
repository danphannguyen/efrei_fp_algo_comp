#ifndef E2_H
#define E2_H

/*
 * Algorithme E2 : Backtracking avec tableaux d'occupation.
 * Utilise les globales n et mode_tout (voir commun.h).
 */

/* Résultats de la recherche, lus par main.c pour l'affichage.
   Définis dans E1.c et partagés avec E2. */
extern int* colonnes_camera;   /* colonne de la caméra de chaque ligne */
extern int camera_compteur;    /* NOEUDS : caméras posées pendant la recherche */
extern int solution_compteur;  /* nombre de solutions trouvées */

void initialiser_e2(void);
void placer_e2(int ligne);
void liberer_e2(void);

#endif
