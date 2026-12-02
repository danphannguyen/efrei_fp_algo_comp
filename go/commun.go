package main

import (
	"fmt"
	"math"
	"os"
	"strconv"
	"time"
)

/*
 * Paramètres globaux de la ligne de commande, partagés par tous les fichiers
 * du package main (équivalent de commun.c / commun.h en C).
 */
var (
	n        int
	modeTout bool
)

/*
 * Affiche "ERREUR " suivi du message sur stderr,
 * puis arrête le programme avec le code 1.
 */
func erreur(format string, args ...any) {
	fmt.Fprintf(os.Stderr, "ERREUR "+format+"\n", args...)
	os.Exit(1)
}

/*
 * Affiche une durée en millisecondes sur stderr,
 * au format attendu par scripts/mesurer.py (ex. "TEMPS_MS 12.345").
 */
func afficherTemps(cle string, duree time.Duration) {
	dureeMs := float64(duree.Nanoseconds()) / 1e6
	fmt.Fprintf(os.Stderr, "%s %.3f\n", cle, dureeMs)
}

/*
 * Valide et convertit le paramètre N (chaîne issue de os.Args) :
 * - N doit être un entier valide (pas de texte, flottant ou dépassement) ;
 * - N doit être supérieur ou égal à 1 (et tenir dans un int32, comme int en C).
 */
func validerParametreN(texte string) int {
	valeur, err := strconv.ParseInt(texte, 10, 64)
	if err != nil {
		erreur("N doit etre un entier valide (recu : '%s')", texte)
	}
	if valeur < 1 || valeur > math.MaxInt32 {
		erreur("N doit etre un entier superieur ou egal a 1 (recu : %d)", valeur)
	}
	return int(valeur)
}
