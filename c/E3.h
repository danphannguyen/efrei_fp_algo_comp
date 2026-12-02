#ifndef E3_H
#define E3_H

/*
 * Algorithme E3 : min-conflits (recherche locale).
 * Utilise la globale n (voir commun.h). Ne fonctionne pas avec l'option "tout".
 */

/* Résultats de la recherche, lus par main.c pour l'affichage.
   Définis dans E1.c et partagés avec E3. */
extern int* colonnes_camera;   /* colonne de la caméra de chaque ligne */
extern int camera_compteur;    /* NOEUDS : ici, nombre de déplacements */
extern int solution_compteur;  /* 1 si un placement sans conflit a été trouvé */

void initialiser_e3(void);
void placer_e3(void);
void liberer_e3(void);

#endif
