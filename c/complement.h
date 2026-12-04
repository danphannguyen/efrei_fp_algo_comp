#ifndef COMPLEMENT
#define COMPLEMENT

/*
 * Algorithme complement : solution unique suivant une structure précise
 */

/* Résultats de la recherche, lus par main.c pour l'affichage. */
extern int* colonnes_camera;   /* colonne de la caméra de chaque ligne */
extern int camera_compteur;    /* NOEUDS : caméras posées pendant la recherche */
extern int solution_compteur;  /* 1 si un placement a été construit */

void initialiser_complement(void);
void placer_complement(void);

#endif
