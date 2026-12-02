package main

import "math/rand"

/*
 * Algorithme E3 : min-conflits, recherche locale (équivalent de c/E3.c).
 * Utilise la globale n (voir commun.go). Ne fonctionne pas avec l'option "tout".
 * Partage colonnesCamera, cameraCompteur et solutionCompteur avec E1 (voir e1.go).
 */
const (
	graine                   = 67
	maxRedemarrages          = 100
	maxDeplacementsParCamera = 100
)

var (
	cameraParColonne []int
	cameraParDiag1   []int // indice = ligne + colonne
	cameraParDiag2   []int // indice = ligne - colonne + n - 1

	colonnesMinimum []int
	pairesEnConflit int64

	aleatoire *rand.Rand
)

func initialiserE3() {
	colonnesCamera = make([]int, n)
	cameraParColonne = make([]int, n)
	cameraParDiag1 = make([]int, 2*n-1)
	cameraParDiag2 = make([]int, 2*n-1)
	colonnesMinimum = make([]int, n+1)
	cameraCompteur = 0
	solutionCompteur = 0
	aleatoire = rand.New(rand.NewSource(graine))
}

func poserCamera(ligne, colonne int) {
	colonnesCamera[ligne] = colonne
	pairesEnConflit += int64(cameraParColonne[colonne] + cameraParDiag1[ligne+colonne] + cameraParDiag2[ligne-colonne+n-1])
	cameraParColonne[colonne]++
	cameraParDiag1[ligne+colonne]++
	cameraParDiag2[ligne-colonne+n-1]++
}

func retirerCamera(ligne int) {
	colonne := colonnesCamera[ligne]
	cameraParColonne[colonne]--
	cameraParDiag1[ligne+colonne]--
	cameraParDiag2[ligne-colonne+n-1]--
	pairesEnConflit -= int64(cameraParColonne[colonne] + cameraParDiag1[ligne+colonne] + cameraParDiag2[ligne-colonne+n-1])
}

func nombreDeConflits(ligne, colonne int) int {
	total := cameraParColonne[colonne] +
		cameraParDiag1[ligne+colonne] +
		cameraParDiag2[ligne-colonne+n-1]
	if colonnesCamera[ligne] == colonne {
		total -= 3
	}
	return total
}

func placementAuHasard() {
	for c := range cameraParColonne {
		cameraParColonne[c] = 0
	}
	for d := range cameraParDiag1 {
		cameraParDiag1[d] = 0
		cameraParDiag2[d] = 0
	}
	pairesEnConflit = 0

	for ligne := 0; ligne < n; ligne++ {
		poserCamera(ligne, aleatoire.Intn(n))
	}
}

func recupererLigneEnConflit() int {
	ligne := aleatoire.Intn(n)
	for nombreDeConflits(ligne, colonnesCamera[ligne]) == 0 {
		ligne = aleatoire.Intn(n)
	}
	return ligne
}

func meilleureColonne(ligne int) int {
	conflitsMinimum := nombreDeConflits(ligne, 0)
	colonnesMinimum[0] = 0
	compteurConflitsMinimum := 1

	for colonne := 0; colonne < n; colonne++ {
		conflits := nombreDeConflits(ligne, colonne)
		if conflits < conflitsMinimum {
			conflitsMinimum = conflits
			colonnesMinimum[0] = colonne
			compteurConflitsMinimum = 1
		} else if conflits == conflitsMinimum {
			colonnesMinimum[compteurConflitsMinimum] = colonne
			compteurConflitsMinimum++
		}
	}

	return colonnesMinimum[aleatoire.Intn(compteurConflitsMinimum)]
}

func placerE3() {
	maxDeplacements := int64(maxDeplacementsParCamera) * int64(n)

	for essai := 0; essai <= maxRedemarrages; essai++ {
		placementAuHasard()

		for deplacement := int64(0); deplacement < maxDeplacements && pairesEnConflit != 0; deplacement++ {
			ligne := recupererLigneEnConflit()
			colonne := meilleureColonne(ligne)

			retirerCamera(ligne)
			poserCamera(ligne, colonne)

			cameraCompteur++
		}

		if pairesEnConflit == 0 {
			solutionCompteur = 1
			return
		}
	}
}
