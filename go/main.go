package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"time"
)

func main() {
	if len(os.Args) != 3 && len(os.Args) != 4 {
		erreur("utilisation : %s <algorithme> <N> [tout]", os.Args[0])
	}

	n = validerParametreN(os.Args[2])

	if len(os.Args) == 4 {
		if os.Args[3] != "tout" {
			erreur("option invalide : '%s' (attendu : \"tout\")", os.Args[3])
		}
		modeTout = true
	}

	// Chronomètre : uniquement l'algorithme (pas la lecture des arguments ni l'affichage).
	debut := time.Now()

	switch os.Args[1] {
	case "E1":
		initialiserE1()
		placerE1(0)
	case "E2":
		initialiserE2()
		placerE2(0)
	case "E3":
		if modeTout {
			erreur("l'option \"tout\" n'est pas disponible avec E3 (min-conflits)")
		}
		initialiserE3()
		placerE3()
	default:
		erreur("algorithme inconnu : '%s'", os.Args[1])
	}

	duree := time.Since(debut)

	sortie := bufio.NewWriter(os.Stdout)
	if modeTout {
		fmt.Fprintf(sortie, "SOLUTIONS %d\n", solutionCompteur)
	} else if solutionCompteur > 0 {
		sortie.WriteString("SOLUTION")
		for l := 0; l < n; l++ {
			sortie.WriteByte(' ')
			sortie.WriteString(strconv.Itoa(colonnesCamera[l]))
		}
		sortie.WriteByte('\n')
	} else {
		sortie.WriteString("AUCUNE_SOLUTION\n")
	}
	fmt.Fprintf(sortie, "NOEUDS %d\n", cameraCompteur)
	sortie.Flush()
	afficherTemps("TEMPS_MS", duree)
}
