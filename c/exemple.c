/*
 * exemple.c - Programme d'exemple qui montre comment utiliser le kit
 *
 * Ce programme ne correspond à AUCUN sujet. Il fait une chose simple :
 * il additionne une liste de nombres lue dans un fichier.
 * Servez-vous-en comme modèle pour organiser votre propre programme.
 *
 * Format du fichier d'entrée :
 *     ligne 1         : le nombre N de valeurs
 *     lignes 2 à N+1  : une valeur entière par ligne
 *
 * Sortie attendue (sur stdout) :
 *     SOMME <total>
 *     OPERATIONS <nombre d'additions effectuées>
 *
 * Lancement :
 *     ./exemple somme <fichier>
 *
 * Compilation (depuis le dossier c/) :
 *     gcc -std=c11 -O2 -Wall -Wextra -o exemple exemple.c commun.c
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "commun.h"

/* Taille maximale d'une ligne du fichier, en caractères. */
#define TAILLE_LIGNE 256

/* ------------------------------------------------------------------ */
/* Étape 1 : la lecture des données                                    */
/* On lit TOUT le fichier avant de lancer le chronomètre :             */
/* le temps de lecture ne doit pas compter dans la mesure.             */
/* ------------------------------------------------------------------ */

/* Lit le fichier et renvoie un tableau de valeurs.
   Le nombre de valeurs est rangé dans *nombre. */
static long long *lire_donnees(const char *chemin, long long *nombre)
{
    char ligne[TAILLE_LIGNE];
    char *mots[2];
    long long n, i;
    long long *valeurs;
    FILE *fichier = ouvrir_fichier(chemin);

    /* Première ligne : le nombre de valeurs. */
    if (!lire_ligne(fichier, ligne, sizeof ligne)) {
        erreur("fichier vide");
    }
    if (decouper(ligne, mots, 2) != 1 || !texte_vers_entier(mots[0], &n) || n < 0) {
        erreur("la ligne 1 doit contenir un entier positif ou nul");
    }

    /* On réserve un tableau de n valeurs (au moins 1 case pour éviter
       une réservation de taille 0). */
    valeurs = allouer((size_t)(n > 0 ? n : 1), sizeof(long long));

    /* Lignes suivantes : une valeur par ligne. */
    for (i = 0; i < n; i++) {
        if (!lire_ligne(fichier, ligne, sizeof ligne)) {
            erreur("il manque des valeurs : %lld annoncees, %lld lues", n, i);
        }
        if (decouper(ligne, mots, 2) != 1 || !texte_vers_entier(mots[0], &valeurs[i])) {
            erreur("la ligne %lld ne contient pas un entier valide", i + 2);
        }
    }

    fclose(fichier);
    *nombre = n;
    return valeurs;
}

/* ------------------------------------------------------------------ */
/* Étape 2 : l'algorithme                                              */
/* Dans votre projet, vous écrirez ici une fonction par approche.      */
/* ------------------------------------------------------------------ */

static long long somme(const long long *valeurs, long long n, long long *operations)
{
    long long total = 0;
    long long i;

    for (i = 0; i < n; i++) {
        total += valeurs[i];
        (*operations)++;      /* on compte chaque addition */
    }
    return total;
}

/* ------------------------------------------------------------------ */
/* Étape 3 : le programme principal                                    */
/* ------------------------------------------------------------------ */

int main(int argc, char *argv[])
{
    long long n, total = 0, operations = 0;
    long long *valeurs;
    double debut, duree;

    /* argv[0] = nom du programme, argv[1] = algorithme, argv[2] = fichier */
    if (argc != 3) {
        erreur("utilisation : %s <algorithme> <fichier>", argv[0]);
    }

    /* On vérifie que l'algorithme demandé existe AVANT de lire le fichier. */
    if (strcmp(argv[1], "somme") != 0) {
        erreur("algorithme inconnu : %s", argv[1]);
    }

    valeurs = lire_donnees(argv[2], &n);

    /* Le chronomètre entoure UNIQUEMENT l'algorithme. */
    debut = chrono_ms();
    total = somme(valeurs, n, &operations);
    duree = chrono_ms() - debut;

    /* Le résultat va sur stdout, le temps sur stderr. */
    printf("SOMME %lld\n", total);
    printf("OPERATIONS %lld\n", operations);
    afficher_temps("TEMPS_MS", duree);

    free(valeurs);
    return 0;
}
