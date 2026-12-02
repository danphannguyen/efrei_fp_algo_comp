"""
verifier.py - Programme vérificateur du sujet D (demandé pour l'approfondissement E3).

E3 (min-conflits) est aléatoire : C et Go n'ont pas le même générateur de hasard,
ils ne trouvent donc pas le même placement. On ne peut pas comparer leurs sorties
mot à mot avec comparer.py : on vérifie à la place que chaque placement est valide.

Un placement "SOLUTION c0 c1 ... c(N-1)" est valide si :
  - il contient exactement N colonnes, toutes entre 0 et N - 1 ;
  - deux caméras ne sont jamais sur la même colonne ;
  - deux caméras ne sont jamais sur la même diagonale (ligne + colonne,
    ou ligne - colonne, identiques).
"AUCUNE_SOLUTION" n'est correct que pour N = 2 et N = 3.

Deux façons de l'utiliser (depuis le dossier principal du projet) :

  1. Vérifier une sortie, lue sur l'entrée standard :
         ./c/main E3 100 | python3 scripts/verifier.py 100

  2. Lancer un ou plusieurs programmes sur une liste de cas :
         python3 scripts/verifier.py --cmd c/main --cmd go/main --cas tests/cas_tests_e3.txt

Le script se termine avec le code 0 si tout est valide, 1 sinon.
"""

import argparse
import os
import shlex
import subprocess
import sys

N_SANS_SOLUTION = (2, 3)


def solution_valide(colonnes, n):
    """Vrai si les n caméras ne partagent ni colonne ni diagonale."""
    if len(colonnes) != n or any(c < 0 or c >= n for c in colonnes):
        return False
    diag1 = {l + c for l, c in enumerate(colonnes)}
    diag2 = {l - c for l, c in enumerate(colonnes)}
    return len(set(colonnes)) == n and len(diag1) == n and len(diag2) == n


def verifier_sortie(texte, n):
    """Vérifie la sortie standard d'un programme pour un N donné.
    Renvoie (valide, message)."""
    lignes = [l.split() for l in texte.splitlines() if l.strip()]
    if not lignes:
        return False, "sortie vide"
    premiere = lignes[0]
    if not any(l[0] == "NOEUDS" for l in lignes):
        return False, "ligne NOEUDS absente"

    if premiere[0] == "AUCUNE_SOLUTION":
        if n in N_SANS_SOLUTION:
            return True, "AUCUNE_SOLUTION (correct : pas de placement pour ce N)"
        return False, f"AUCUNE_SOLUTION alors qu'un placement existe pour N = {n}"

    if premiere[0] != "SOLUTION":
        return False, f"première ligne inattendue : {' '.join(premiere)[:60]}"
    try:
        colonnes = [int(m) for m in premiere[1:]]
    except ValueError:
        return False, "SOLUTION contient autre chose que des entiers"
    if not solution_valide(colonnes, n):
        return False, "placement invalide (colonne ou diagonale partagée, ou mauvaise taille)"
    return True, "placement valide"


def lire_cas(chemin):
    cas = []
    with open(chemin, encoding="utf-8") as fichier:
        for ligne in fichier:
            ligne = ligne.strip()
            if ligne and not ligne.startswith("#"):
                cas.append(ligne)
    return cas


def decouper_commande(texte):
    return shlex.split(texte, posix=(os.name != "nt"))


def verifier_programmes(commandes, chemin_cas, limite):
    """Mode 2 : lance chaque commande sur chaque cas et vérifie sa sortie."""
    liste_cas = lire_cas(chemin_cas)
    total = valides = 0
    for texte_commande in commandes:
        commande = decouper_commande(texte_commande)
        for texte_cas in liste_cas:
            arguments = decouper_commande(texte_cas)
            total += 1
            etiquette = f"{texte_commande} {texte_cas}"
            try:
                n = int(arguments[1])
            except (IndexError, ValueError):
                print(f"[IGNORE]    {etiquette} (N introuvable dans le cas)")
                total -= 1
                continue
            try:
                resultat = subprocess.run(commande + arguments, capture_output=True, timeout=limite)
            except subprocess.TimeoutExpired:
                print(f"[DEPASSEMENT] {etiquette}")
                continue
            if resultat.returncode != 0:
                print(f"[INVALIDE]  {etiquette} : code de sortie {resultat.returncode}")
                continue
            ok, message = verifier_sortie(resultat.stdout.decode("utf-8", errors="replace"), n)
            print(f"[{'OK' if ok else 'INVALIDE'}]{' ' * (8 if ok else 2)}{etiquette} : {message}")
            valides += ok
    print()
    print(f"Bilan : {valides} sorties valides sur {total}.")
    return valides == total


def main():
    parseur = argparse.ArgumentParser(description="Vérifie que les placements du sujet D sont valides.")
    parseur.add_argument("n", type=int, nargs="?", help="N, pour vérifier une sortie lue sur l'entrée standard")
    parseur.add_argument("--cmd", action="append", help='programme à lancer, ex. "c/main" (répétable)')
    parseur.add_argument("--cas", help="fichier listant les cas (avec --cmd)")
    parseur.add_argument("--timeout", type=float, default=60)
    options = parseur.parse_args()

    if options.cmd:
        if not options.cas:
            parseur.error("--cmd demande aussi --cas")
        sys.exit(0 if verifier_programmes(options.cmd, options.cas, options.timeout) else 1)

    if options.n is None:
        parseur.error("donnez N (sortie lue sur l'entrée standard) ou --cmd et --cas")
    ok, message = verifier_sortie(sys.stdin.read(), options.n)
    print(f"{'VALIDE' if ok else 'INVALIDE'} : {message}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
