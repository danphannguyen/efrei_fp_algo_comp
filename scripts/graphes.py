"""
graphes.py - Trace les graphes du rapport à partir du CSV écrit par mesurer.py.

Le CSV de mesurer.py contient le temps (TEMPS_MS) et la mémoire, mais pas le
nombre de noeuds (mesurer.py ignore la sortie standard). Ce script relance donc
une fois chaque cas avec le programme C pour lire NOEUDS (il ne dépend pas du
langage pour E1 et E2), et les enregistre dans results/noeuds.csv.

Graphes produits (page HTML + un fichier .svg par graphe pour le rapport) :
  1. placement : NOEUDS en fonction de N (E1 et E2) ;
  2. placement : temps en fonction de N, par approche et par langage, avec le seuil d'1 s ;
  3. tous les placements : NOEUDS en fonction de N ;
  4. tous les placements : temps en fonction de N ;
  5. tous les placements : temps par noeud (le gain de E2 vient-il de noeuds plus rapides ?) ;
  6. un placement avec E2 et E3, dans chaque langage (quelle approche pour quelle taille ?) ;
  + tableaux, dont le pic de mémoire.

Lancement (depuis le dossier principal du projet, après les mesures) :

    python3 scripts/graphes.py

Options :
    --mesures results/mesures.csv   CSV écrit par mesurer.py
    --noeuds-cmd c/main             programme utilisé pour lire NOEUDS
    --html results/graphes.html
    --svg results/svg
"""

import argparse
import csv
import html
import os
import shlex
import subprocess
import sys

from graphique import ecrire_page, ecrire_svg, graphe_svg, tableau_html


def lire_mesures(chemin):
    """Renvoie {(langage, algorithme, n, tout): {"ms": ..., "memoire_ko": ...}}.
    Si un cas a été mesuré plusieurs fois, la dernière mesure l'emporte."""
    mesures = {}
    with open(chemin, encoding="utf-8") as fichier:
        for ligne in csv.DictReader(fichier):
            if ligne["statut"] != "OK" or ligne["mesure"] != "TEMPS_MS":
                continue
            mots = ligne["cas"].split()
            if len(mots) < 2:
                continue
            cle = (ligne["langage"], mots[0], int(mots[1]), len(mots) == 3)
            mesures[cle] = {"ms": float(ligne["mediane_ms"]),
                            "memoire_ko": int(ligne["memoire_pic_ko"]) if ligne["memoire_pic_ko"] else None}
    return mesures


def lire_noeuds(cles, commande, chemin_cache):
    """NOEUDS de chaque (algorithme, n, tout), lus en lançant le programme une fois.
    Les valeurs déjà présentes dans le fichier cache ne sont pas recalculées."""
    noeuds = {}
    if os.path.exists(chemin_cache):
        with open(chemin_cache, encoding="utf-8") as fichier:
            for l in csv.DictReader(fichier):
                noeuds[(l["algorithme"], int(l["n"]), l["tout"] == "1")] = int(l["noeuds"])

    for algorithme, n, tout in sorted(cles):
        if (algorithme, n, tout) in noeuds:
            continue
        arguments = [algorithme, str(n)] + (["tout"] if tout else [])
        print(f"NOEUDS | {' '.join(arguments)} ...", end=" ", flush=True)
        resultat = subprocess.run(commande + arguments, capture_output=True)
        for ligne in resultat.stdout.decode().splitlines():
            if ligne.startswith("NOEUDS "):
                noeuds[(algorithme, n, tout)] = int(ligne.split()[1])
        print(noeuds.get((algorithme, n, tout), "introuvable"))

    with open(chemin_cache, "w", newline="", encoding="utf-8") as fichier:
        ecrivain = csv.writer(fichier)
        ecrivain.writerow(["algorithme", "n", "tout", "noeuds"])
        for (algorithme, n, tout), valeur in sorted(noeuds.items()):
            ecrivain.writerow([algorithme, n, int(tout), valeur])
    return noeuds


def info(titre, n, lignes):
    return f"<b>{html.escape(titre)}</b> · N = {n}<br>" + "<br>".join(lignes)


def main():
    parseur = argparse.ArgumentParser(description="Trace les graphes du rapport à partir de mesurer.py.")
    parseur.add_argument("--mesures", default="results/mesures.csv")
    parseur.add_argument("--noeuds-cmd", default="c/main")
    parseur.add_argument("--html", default="results/graphes.html")
    parseur.add_argument("--svg", default="results/svg")
    options = parseur.parse_args()

    if not os.path.exists(options.mesures):
        sys.exit(f"{options.mesures} introuvable : lancez d'abord scripts/mesurer.py (voir README.md).")
    os.makedirs(options.svg, exist_ok=True)

    mesures = lire_mesures(options.mesures)
    langages = sorted({c[0] for c in mesures}, key=lambda l: (l != "C", l))
    cles = {(c[1], c[2], c[3]) for c in mesures}
    noeuds = lire_noeuds(cles, shlex.split(options.noeuds_cmd),
                         os.path.join(os.path.dirname(options.mesures) or ".", "noeuds.csv"))

    def valeurs_n(algorithme, tout):
        # "E3 1" ne calcule rien : il ne sert qu'à la mémoire de base (tableau de mémoire)
        return sorted({n for (_, a, n, t) in mesures
                       if a == algorithme and t == tout and not (a == "E3" and n == 1)})

    def serie_temps(langage, algorithme, tout):
        pts = []
        for n in valeurs_n(algorithme, tout):
            m = mesures.get((langage, algorithme, n, tout))
            if m:
                nb = noeuds.get((algorithme, n, tout))
                pts.append((n, m["ms"], info(f"{langage} {algorithme}", n,
                                             [f"{m['ms']:.3f} ms", f"{nb} noeuds" if nb is not None else ""])))
        return (f"{langage} {algorithme}", pts)

    def serie_noeuds(algorithmes, tout):
        noms = " et ".join(algorithmes)
        pts = [(n, noeuds[(algorithmes[0], n, tout)], info(noms, n, [f"{noeuds[(algorithmes[0], n, tout)]} noeuds"]))
               for n in valeurs_n(algorithmes[0], tout) if (algorithmes[0], n, tout) in noeuds]
        return (noms, pts)

    def noeuds_identiques(tout):
        return all(noeuds.get(("E1", n, tout)) == noeuds.get(("E2", n, tout))
                   for n in set(valeurs_n("E1", tout)) & set(valeurs_n("E2", tout)))

    def series_noeuds(tout):
        if noeuds_identiques(tout):
            return [serie_noeuds(["E1", "E2"], tout)], "E1 et E2 posent exactement les mêmes caméras : une seule courbe."
        return [serie_noeuds(["E1"], tout), serie_noeuds(["E2"], tout)], ""

    sections = []

    # 1-2 : un placement
    s_noeuds, note_noeuds = series_noeuds(False)
    g1 = graphe_svg(s_noeuds, "N", "NOEUDS", x_log=False)
    g2 = graphe_svg([serie_temps(l, a, False) for l in langages for a in ("E1", "E2")],
                    "N", "temps de l'algorithme (ms)", x_log=False, ligne_ref=(1000, "1 s"))
    sections += [("Un placement : nombre de noeuds", "Échelle logarithmique en ordonnée. " + note_noeuds, g1),
                 ("Un placement : temps de calcul",
                  "Échelle logarithmique. Pointillés : la limite d'une seconde fixée par le client.", g2)]

    # 3-5 : tous les placements
    s_noeuds, note_noeuds = series_noeuds(True)
    g3 = graphe_svg(s_noeuds, "N", "NOEUDS", x_log=False)
    g4 = graphe_svg([serie_temps(l, a, True) for l in langages for a in ("E1", "E2")],
                    "N", "temps de l'algorithme (ms)", x_log=False, ligne_ref=(1000, "1 s"))
    series_par_noeud = []
    for l in langages:
        for a in ("E1", "E2"):
            pts = []
            for n in valeurs_n(a, True):
                m, nb = mesures.get((l, a, n, True)), noeuds.get((a, n, True))
                # en dessous de ~0,1 ms, la mesure n'est que du bruit
                if m and nb and m["ms"] >= 0.1:
                    ns = m["ms"] * 1e6 / nb
                    pts.append((n, ns, info(f"{l} {a}", n, [f"{ns:.1f} ns / noeud", f"{nb} noeuds"])))
            series_par_noeud.append((f"{l} {a}", pts))
    g5 = graphe_svg(series_par_noeud, "N", "temps par noeud (ns)", x_log=False)
    sections += [("Tous les placements : nombre de noeuds", "Échelle logarithmique en ordonnée. " + note_noeuds, g3),
                 ("Tous les placements : temps de calcul", "Échelle logarithmique.", g4),
                 ("Tous les placements : temps par noeud",
                  "Temps de l'algorithme divisé par NOEUDS (mesures de plus de 0,1 ms seulement). "
                  "À nombre de noeuds égal, l'écart entre E1 et E2 vient uniquement du coût d'un noeud.", g5)]

    # 6 : E2 contre E3
    g6 = graphe_svg([serie_temps(l, a, False) for a in ("E2", "E3") for l in langages],
                    "N", "temps de l'algorithme (ms)", ligne_ref=(1000, "1 s"))
    sections.append(("Un placement : E2 (backtracking) contre E3 (min-conflits)",
                     "Échelles logarithmiques. E3 est aussi mesuré pour N = 100, 1 000 et 10 000.", g6))

    for nom, svg in (("placement_noeuds", g1), ("placement_temps", g2), ("tout_noeuds", g3),
                     ("tout_temps", g4), ("tout_temps_par_noeud", g5), ("e2_e3_temps", g6)):
        ecrire_svg(os.path.join(options.svg, f"{nom}.svg"), svg)

    # tableaux
    for titre, tout, algorithmes in (("Tableau : un placement", False, ("E1", "E2", "E3")),
                                     ("Tableau : tous les placements", True, ("E1", "E2"))):
        entetes = ["N"]
        for a in algorithmes:
            if a != "E3":
                entetes.append(f"NOEUDS {a}")
            entetes += [f"ms {l} {a}" for l in langages]
        lignes = []
        for n in sorted({n for a in algorithmes for n in valeurs_n(a, tout)}):
            ligne = [n]
            for a in algorithmes:
                if a != "E3":
                    ligne.append(noeuds.get((a, n, tout), ""))
                for l in langages:
                    m = mesures.get((l, a, n, tout))
                    ligne.append(f"{m['ms']:.3f}" if m else "")
            lignes.append(ligne)
        sections.append((titre, "Médiane de TEMPS_MS (5 exécutions). Les NOEUDS de E3 dépendent du langage : "
                         "voir graphes_e3.html." if not tout else "Médiane de TEMPS_MS (5 exécutions).",
                         tableau_html(entetes, lignes)))

    entetes = ["cas"] + [f"mémoire {l} (Ko)" for l in langages]
    lignes = []
    for a, n, t in sorted(cles, key=lambda c: (c[0], c[2], c[1])):
        lignes.append([f"{a} {n}{' tout' if t else ''}"] +
                      [mesures.get((l, a, n, t), {}).get("memoire_ko") or "" for l in langages])
    sections.append(("Tableau : pic de mémoire",
                     "Pic mesuré par c/lanceur_memoire, runtime du langage compris. "
                     "E3 1 ne calcule rien : c'est la mémoire de base de chaque langage.",
                     tableau_html(entetes, lignes)))

    ecrire_page(options.html, "N reines : mesures du socle et de E3",
                f"Langages : {', '.join(langages)}. Source : {options.mesures}.", sections)
    print(f"Résultats : {options.html} et {options.svg}/*.svg")


if __name__ == "__main__":
    main()
