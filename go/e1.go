package main

/*
 * Algorithme E1 : backtracking naïf (équivalent de c/E1.c).
 * Utilise les globales n et modeTout (voir commun.go).
 */
var (
	colonnesCamera   []int
	cameraCompteur   int64
	solutionCompteur int64
)

func initialiserE1() {
	colonnesCamera = make([]int, n)
	cameraCompteur = 0
	solutionCompteur = 0
}

func estAttaquee(ligne, colonne int) bool {
	for l := 0; l < ligne; l++ {
		c := colonnesCamera[l]
		ecart := c - colonne
		if ecart < 0 {
			ecart = -ecart
		}
		if c == colonne || ecart == ligne-l {
			return true
		}
	}
	return false
}

func placerE1(ligne int) {
	if ligne == n {
		solutionCompteur++
		return
	}

	for colonne := 0; colonne < n; colonne++ {
		if !estAttaquee(ligne, colonne) {
			colonnesCamera[ligne] = colonne
			cameraCompteur++
			placerE1(ligne + 1)

			if !modeTout && solutionCompteur > 0 {
				return
			}
		}
	}
}
