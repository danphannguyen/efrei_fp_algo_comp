"""
mesurer_e3.py - Compare la durée de E3 (min-conflits) entre plusieurs langages
en fonction du nombre de noeuds (NOEUDS = déplacements effectués).

Pourquoi un script à part ?
  E3 est aléatoire : avec la même graine, C (rand) et Go (math/rand) n'ont pas
  le même générateur, donc pour un même N ils ne font pas le même nombre de
  déplacements. Comparer les durées N par N n'a donc pas de sens. Ce script
  relève, pour chaque N, la durée ET le nombre de noeuds de chaque langage,
  puis compare le temps par noeud (µs / noeud).

Pour chaque langage et chaque N, le script :
  1. lance "E3 N" plusieurs fois (5 par défaut) et garde la médiane de TEMPS_MS
     (affiché par le programme sur stderr, il ne mesure que l'algorithme) ;
  2. lit NOEUDS sur la sortie standard et vérifie que le placement est valide
     (même contrôle que scripts/verifier.py) ;
  3. calcule le temps par noeud = TEMPS_MS / NOEUDS.
  Si un programme n'affiche pas TEMPS_MS, le script prend la durée totale du
  processus moins son coût de démarrage (mesuré avec "E3 1", 0 noeud).

Résultats :
  - un tableau dans le terminal (ratio de chaque langage par rapport au premier) ;
  - un fichier CSV (une ligne par langage et par N) ;
  - une page HTML (graphes + tableau) et les graphes en .svg pour le rapport.

Lancement (depuis le dossier principal du projet, après "make" dans c/ et go/) :

    python3 scripts/mesurer_e3.py

Options utiles :
    --programme C c/main --programme Go go/main   langages à comparer (défaut : ces deux-là)
    --n 1000 5000 10000                           valeurs de N (défaut : 500 à 40000)
    --repetitions 5                               exécutions mesurées par N
    --timeout 120                                 limite en secondes par exécution
    --csv results/mesures_e3.csv
    --html results/graphes_e3.html
    --svg results/svg                             dossier des graphes .svg
"""

import argparse
import csv
import html
import os
import re
import shlex
import statistics
import subprocess
import sys
import time

from graphique import ecrire_page, ecrire_svg, graphe_svg, tableau_html
from verifier import verifier_sortie

MOTIF_TEMPS = re.compile(r"^TEMPS_MS\s+(-?[0-9]+(?:\.[0-9]+)?)\s*$")
N_PAR_DEFAUT = [500, 1000, 2000, 5000, 10000, 20000, 40000]
STATUTS_MESURABLES = ("OK", "AUCUNE_SOLUTION")


# ------------------------------------------------------------------ #
# Exécution                                                           #
# ------------------------------------------------------------------ #

def decouper_commande(texte):
    return shlex.split(texte, posix=(os.name != "nt"))


def executer(commande, n, limite):
    """Lance "commande E3 n" une fois.
    Renvoie un dictionnaire : statut, duree_ms, temps_ms, noeuds."""
    debut = time.perf_counter()
    try:
        resultat = subprocess.run(commande + ["E3", str(n)], capture_output=True, timeout=limite)
    except subprocess.TimeoutExpired:
        return {"statut": "DEPASSEMENT"}
    except OSError as e:
        print(f"Impossible de lancer {commande[0]} : {e}")
        sys.exit(2)
    duree_ms = (time.perf_counter() - debut) * 1000
    if resultat.returncode != 0:
        return {"statut": f"ERREUR(code {resultat.returncode})"}

    sortie = resultat.stdout.decode("utf-8", errors="replace")
    noeuds = None
    for ligne in sortie.splitlines():
        mots = ligne.split()
        if len(mots) == 2 and mots[0] == "NOEUDS":
            noeuds = int(mots[1])
    temps_ms = None
    for ligne in resultat.stderr.decode("utf-8", errors="replace").splitlines():
        correspondance = MOTIF_TEMPS.match(ligne.strip())
        if correspondance:
            temps_ms = float(correspondance.group(1))

    valide, _ = verifier_sortie(sortie, n)
    if noeuds is None or not valide:
        statut = "SORTIE_INVALIDE"
    elif sortie.startswith("AUCUNE_SOLUTION"):
        statut = "AUCUNE_SOLUTION"
    else:
        statut = "OK"
    return {"statut": statut, "duree_ms": duree_ms, "temps_ms": temps_ms, "noeuds": noeuds}


def cout_demarrage(commande, repetitions, limite):
    """Durée médiane (ms) de "E3 1" : lancement du programme sans calcul."""
    durees = []
    for _ in range(repetitions):
        r = executer(commande, 1, limite)
        if r["statut"] != "OK":
            return 0.0
        durees.append(r["duree_ms"])
    return statistics.median(durees)


def mesurer(langage, commande, n, repetitions, limite, base_ms):
    """Mesure un langage pour un N. Renvoie une ligne de résultats (dictionnaire)."""
    executions = []
    for _ in range(repetitions):
        r = executer(commande, n, limite)
        if r["statut"] not in STATUTS_MESURABLES:
            return {"langage": langage, "n": n, "statut": r["statut"], "repetitions": 0}
        executions.append(r)

    noeuds = {r["noeuds"] for r in executions}
    if len(noeuds) > 1:
        print(f"\n  Attention : NOEUDS varie d'une exécution à l'autre ({sorted(noeuds)}), "
              "la graine n'est pas fixe ?")

    durees = [r["duree_ms"] for r in executions]
    temps = [r["temps_ms"] for r in executions if r["temps_ms"] is not None]
    if len(temps) == len(executions):
        duree_algo, source = statistics.median(temps), "TEMPS_MS"
    else:
        duree_algo, source = statistics.median(durees) - base_ms, "duree_totale - demarrage"

    nb_noeuds = executions[0]["noeuds"]
    us_par_noeud = duree_algo * 1000 / nb_noeuds if nb_noeuds > 0 and duree_algo > 0 else None
    return {
        "langage": langage, "n": n, "statut": executions[0]["statut"], "noeuds": nb_noeuds,
        "duree_algo_ms": duree_algo, "source_temps": source,
        "duree_totale_mediane_ms": statistics.median(durees), "demarrage_ms": base_ms,
        "us_par_noeud": us_par_noeud, "repetitions": len(executions),
    }


# ------------------------------------------------------------------ #
# Résultats                                                           #
# ------------------------------------------------------------------ #

def nombre(valeur):
    return "" if valeur is None else f"{valeur:.3f}"


def ecrire_csv(chemin, lignes):
    colonnes = ["langage", "n", "statut", "noeuds", "duree_algo_ms", "source_temps",
                "duree_totale_mediane_ms", "demarrage_ms", "us_par_noeud", "repetitions"]
    with open(chemin, "w", newline="", encoding="utf-8") as fichier:
        ecrivain = csv.writer(fichier)
        ecrivain.writerow(colonnes)
        for ligne in lignes:
            ecrivain.writerow([nombre(ligne.get(c)) if isinstance(ligne.get(c), float)
                               else ("" if ligne.get(c) is None else ligne.get(c)) for c in colonnes])


def tableau_comparatif(langages, liste_n, resultats):
    """N, puis pour chaque langage noeuds / ms / µs par noeud, puis le ratio
    (µs par noeud) de chaque langage par rapport au premier."""
    entetes = ["N"]
    for l in langages:
        entetes += [f"NOEUDS {l}", f"ms {l}", f"µs/noeud {l}"]
    entetes += [f"{l} / {langages[0]}" for l in langages[1:]]

    lignes = []
    for n in liste_n:
        ligne, par_noeud = [str(n)], {}
        for l in langages:
            r = resultats[(l, n)]
            if r["statut"] in STATUTS_MESURABLES:
                ligne += [str(r["noeuds"]), nombre(r["duree_algo_ms"]), nombre(r["us_par_noeud"])]
                par_noeud[l] = r["us_par_noeud"]
            else:
                ligne += [r["statut"], "", ""]
        for l in langages[1:]:
            a, b = par_noeud.get(langages[0]), par_noeud.get(l)
            ligne.append(f"x{b / a:.2f}" if a and b else "")
        lignes.append(ligne)
    return entetes, lignes


def afficher_tableau(entetes, lignes):
    largeurs = [max(len(entetes[i]), *(len(l[i]) for l in lignes)) for i in range(len(entetes))]
    print("  ".join(e.rjust(w) for e, w in zip(entetes, largeurs)))
    for ligne in lignes:
        print("  ".join(v.rjust(w) for v, w in zip(ligne, largeurs)))


def graphes(langages, liste_n, resultats):
    """Renvoie (svg durée en fonction des noeuds, svg µs par noeud en fonction de N)."""
    serie_duree, serie_noeud = [], []
    for l in langages:
        pts_duree, pts_noeud = [], []
        for n in liste_n:
            r = resultats[(l, n)]
            if r["statut"] not in STATUTS_MESURABLES or r["us_par_noeud"] is None:
                continue
            info = (f"<b>{html.escape(l)}</b> · N = {n}<br>{r['noeuds']} noeuds<br>"
                    f"{r['duree_algo_ms']:.3f} ms<br>{r['us_par_noeud']:.3f} µs / noeud")
            pts_duree.append((r["noeuds"], r["duree_algo_ms"], info))
            pts_noeud.append((n, r["us_par_noeud"], info))
        serie_duree.append((l, pts_duree))
        serie_noeud.append((l, pts_noeud))
    return (graphe_svg(serie_duree, "NOEUDS (déplacements)", "durée de l'algorithme (ms)"),
            graphe_svg(serie_noeud, "N", "µs par noeud"))


def main():
    parseur = argparse.ArgumentParser(description="Compare E3 entre langages en fonction du nombre de noeuds.")
    parseur.add_argument("--programme", nargs=2, action="append", metavar=("LANGAGE", "COMMANDE"),
                         help='langage et commande, ex. --programme Go "go/main" (répétable)')
    parseur.add_argument("--n", type=int, nargs="+", default=N_PAR_DEFAUT, help="valeurs de N à mesurer")
    parseur.add_argument("--repetitions", type=int, default=5)
    parseur.add_argument("--timeout", type=float, default=120)
    parseur.add_argument("--csv", default="results/mesures_e3.csv")
    parseur.add_argument("--html", default="results/graphes_e3.html")
    parseur.add_argument("--svg", default="results/svg", help="dossier des graphes .svg")
    options = parseur.parse_args()

    programmes = options.programme or [["C", "c/main"], ["Go", "go/main"]]
    if len(programmes) > 4:
        parseur.error("au plus 4 programmes (au-delà, le graphe n'est plus lisible)")
    langages = [p[0] for p in programmes]
    liste_n = sorted(set(options.n))
    if any(n < 1 for n in liste_n) or options.repetitions < 1:
        parseur.error("N et --repetitions doivent être supérieurs ou égaux à 1")

    resultats = {}
    for langage, texte_commande in programmes:
        commande = decouper_commande(texte_commande)
        base_ms = cout_demarrage(commande, options.repetitions, options.timeout)
        for n in liste_n:
            print(f"{langage} | E3 {n} ...", end=" ", flush=True)
            r = mesurer(langage, commande, n, options.repetitions, options.timeout, base_ms)
            resultats[(langage, n)] = r
            if r["statut"] in STATUTS_MESURABLES:
                print(f"{r['statut']}  {r['noeuds']} noeuds  {r['duree_algo_ms']:.3f} ms")
            else:
                print(r["statut"])

    for dossier in (os.path.dirname(options.csv), os.path.dirname(options.html), options.svg):
        if dossier:
            os.makedirs(dossier, exist_ok=True)

    ecrire_csv(options.csv, [resultats[(l, n)] for l in langages for n in liste_n])
    entetes, lignes = tableau_comparatif(langages, liste_n, resultats)
    svg_duree, svg_noeud = graphes(langages, liste_n, resultats)
    ecrire_svg(os.path.join(options.svg, "e3_duree_noeuds.svg"), svg_duree)
    ecrire_svg(os.path.join(options.svg, "e3_temps_par_noeud.svg"), svg_noeud)

    sources = sorted({r["source_temps"] for r in resultats.values() if "source_temps" in r})
    ecrire_page(options.html, "E3 (min-conflits) : comparaison par nombre de noeuds",
                f"{len(liste_n)} valeurs de N, {options.repetitions} exécutions par N (médiane). "
                f"Durée de l'algorithme : {', '.join(sources)}. Langages : {', '.join(langages)}.",
                [("Durée de l'algorithme en fonction du nombre de noeuds",
                  "Échelles logarithmiques. Chaque point est un N.", svg_duree),
                 ("Temps par noeud en fonction de N",
                  "Chaque déplacement parcourt les N colonnes : le coût d'un noeud grandit avec N. "
                  "L'écart vertical entre les courbes est l'écart de vitesse entre les langages.", svg_noeud),
                 ("Tableau", "", tableau_html(entetes, lignes))])

    print()
    afficher_tableau(entetes, lignes)
    print()
    if any(r.get("source_temps", "").startswith("duree_totale") for r in resultats.values()):
        print("Note : pas de TEMPS_MS sur stderr, durée de l'algorithme = durée totale - démarrage.")
    print(f"Résultats : {options.csv}, {options.html} et {options.svg}/e3_*.svg")


if __name__ == "__main__":
    main()
