#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "E1.h"
#include "commun.h"

int main(int argument_compteur, char *argument_valeur[]) {

  // Renvoie une erreur si la longueur de la commande n'est pas = à 3 ou 4
  if (argument_compteur != 3 && argument_compteur != 4) {
    erreur("utilisation : %s <algorithme> <N> [tout]", argument_valeur[0]);
  }

  const char *algorithme = argument_valeur[1];
  int n = valider_parametre_N(argument_valeur[2]);
  int mode_tout = 0;

  // Mode "tout"
  if (argument_compteur == 4) {
    if (strcmp(argument_valeur[3], "tout") != 0) {
      erreur("option invalide : '%s' (attendu : \"tout\")", argument_valeur[3]);
    }
    mode_tout = 1;
  }

  // Vérification de l'approche demandée
  if (strcmp(algorithme, "E1") != 0 && strcmp(algorithme, "e1") != 0) {
    erreur("algorithme inconnu : '%s'", algorithme);
  }

  
  int *solution = allouer((size_t)n, sizeof(int));
  long long nombre_solutions = 0;
  long long noeuds = 0;

  double debut = chrono_ms();
  resoudre_E1(n, mode_tout, solution, &nombre_solutions, &noeuds);
  double duree = chrono_ms() - debut;

  if (mode_tout) {
    printf("SOLUTIONS %lld\n", nombre_solutions);
  } else if (nombre_solutions == 0) {
    printf("AUCUNE_SOLUTION\n");
  } else {
    printf("SOLUTION");
    for (int i = 0; i < n; i++) {
      printf(" %d", solution[i]);
    }
    printf("\n");
  }

  printf("NOEUDS %lld\n", noeuds);
  afficher_temps("TEMPS_MS", duree);

  free(solution);
  return 0;
}
