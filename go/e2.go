package main

/*
 * Algorithme E2 : backtracking avec tableaux d'occupation (équivalent de c/E2.c).
 * Utilise les globales n et modeTout (voir commun.go), et partage avec E1
 * colonnesCamera, cameraCompteur et solutionCompteur (voir e1.go).
 */
var (
	colonneOccupee []bool
	diag1Occupee   []bool
	diag2Occupee   []bool
)

func initialiserE2() {
	colonnesCamera = make([]int, n)
	colonneOccupee = make([]bool, n)
	diag1Occupee = make([]bool, 2*n-1)
	diag2Occupee = make([]bool, 2*n-1)
	cameraCompteur = 0
	solutionCompteur = 0
}

func placerE2(ligne int) {
	if ligne == n {
		solutionCompteur++
		return
	}

	for colonne := 0; colonne < n; colonne++ {
		d1 := ligne + colonne
		d2 := ligne - colonne + n - 1
		if !colonneOccupee[colonne] && !diag1Occupee[d1] && !diag2Occupee[d2] {
			colonneOccupee[colonne] = true
			diag1Occupee[d1] = true
			diag2Occupee[d2] = true
			colonnesCamera[ligne] = colonne
			cameraCompteur++
			placerE2(ligne + 1)
			colonneOccupee[colonne] = false
			diag1Occupee[d1] = false
			diag2Occupee[d2] = false

			if !modeTout && solutionCompteur > 0 {
				return
			}
		}
	}
}
