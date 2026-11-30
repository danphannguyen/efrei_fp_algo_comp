#ifndef E1_H
#define E1_H

/*
 * Résout le problème des N reines par backtracking naïf (Fiche E1).
 *
 * Paramètres :
 *   n                : taille du parking (N >= 1)
 *   mode_tout        : 0 pour chercher un seul placement,
 *                      1 pour compter tous les placements possibles
 *   solution         : tableau de taille n (alloué par l'appelant) utilisé
 *                      pendant la recherche et contenant la solution trouvée
 *                      en mode un placement
 *   nombre_solutions : reçoit le nombre de solutions trouvées (0 ou 1 en mode
 *                      normal, total en mode tout)
 *   noeuds           : reçoit le nombre de caméras posées pendant la recherche
 */
void resoudre_E1(int n, int mode_tout, int *solution,
                 long long *nombre_solutions, long long *noeuds);

#endif
