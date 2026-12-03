"""
graphique.py - Petit module de graphes SVG, sans dépendance (pas besoin de matplotlib).

Utilisé par mesurer_e3.py et graphes.py. Il produit :
  - des graphes SVG en courbes (axes linéaires ou logarithmiques), avec légende,
    utilisables seuls (fichier .svg à insérer dans le rapport) ;
  - une page HTML qui regroupe plusieurs graphes et tableaux, avec bulles au survol
    et thème clair / sombre.

Les couleurs sont des variables CSS avec une valeur de secours : dans un fichier .svg
seul, ce sont les couleurs claires ; dans la page HTML, elles suivent le thème.
"""

import html
import math
import time

# Couleurs des séries (claires / sombres), dans un ordre fixe.
COULEURS_CLAIRES = ["#257de0", "#f47230", "#00b894", "#f2a600"]
COULEURS_SOMBRES = ["#338ced", "#e76624", "#00a888", "#d28e05"]
POLICE = 'system-ui, -apple-system, "Segoe UI", sans-serif'


def couleur(i):
    return f"var(--serie-{i + 1}, {COULEURS_CLAIRES[i]})"


def graduations_log(minimum, maximum):
    """Graduations 1, 2, 5 x 10^k couvrant [minimum, maximum]."""
    valeurs = []
    for k in range(math.floor(math.log10(minimum)), math.ceil(math.log10(maximum)) + 1):
        for m in (1, 2, 5):
            v = m * 10 ** k
            if minimum <= v <= maximum:
                valeurs.append(v)
    return valeurs


def texte_nombre(v):
    if v >= 1_000_000:
        return f"{v / 1_000_000:g}M"
    if v >= 1000:
        return f"{v / 1000:g}k"
    return f"{v:g}"


def graphe_svg(series, titre_x, titre_y, x_log=True, y_log=True, ligne_ref=None):
    """Graphe en courbes.
    series    : liste de (nom, [(x, y, info_html), ...]) ; l'ordre fixe la couleur.
    ligne_ref : (valeur_y, texte) pour tracer un seuil horizontal, ou None.
    Les points dont x ou y est <= 0 sont ignorés sur un axe logarithmique."""
    def garder(x, y):
        return (x > 0 or not x_log) and (y > 0 or not y_log)

    series = [(nom, [p for p in pts if garder(p[0], p[1])]) for nom, pts in series]
    points = [(x, y) for _, pts in series for x, y, _ in pts]
    if not points:
        return "<p>Aucune donnée mesurable.</p>"

    largeur, hauteur = 860, 400
    gauche, droite, haut, bas = 70, 80, 40, 46
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    if ligne_ref:
        ys.append(ligne_ref[0])
    xmin, xmax = min(xs), max(xs)
    ymin, ymax = min(ys), max(ys)
    if x_log:
        xmin, xmax = xmin / 1.2, xmax * 1.2
    else:
        marge = (xmax - xmin) * 0.04 or 1
        xmin, xmax = xmin - marge, xmax + marge
    if y_log:
        ymin, ymax = ymin / 1.5, ymax * 1.5
    else:
        ymin, ymax = 0, ymax * 1.1 or 1

    def echelle(v, vmin, vmax, log):
        if log:
            return (math.log10(v) - math.log10(vmin)) / (math.log10(vmax) - math.log10(vmin))
        return (v - vmin) / (vmax - vmin)

    def px(x):
        return gauche + echelle(x, xmin, xmax, x_log) * (largeur - gauche - droite)

    def py(y):
        return hauteur - bas - echelle(y, ymin, ymax, y_log) * (hauteur - haut - bas)

    texte = f'fill="var(--texte-2, #666666)" font-family=\'{POLICE}\' font-size="12"'
    m = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {largeur} {hauteur}" '
         f'role="img" aria-label="{html.escape(titre_y)} en fonction de {html.escape(titre_x)}" '
         f'style="width:100%;height:auto;display:block;overflow:visible">']

    # légende en haut
    x_leg = gauche
    for i, (nom, _) in enumerate(series):
        m.append(f'<circle cx="{x_leg + 5}" cy="14" r="5" fill="{couleur(i)}"/>')
        m.append(f'<text x="{x_leg + 15}" y="18" {texte}>{html.escape(nom)}</text>')
        x_leg += 30 + 7.5 * len(nom)

    # grille et graduations
    if y_log:
        grad_y = graduations_log(ymin, ymax)
    else:
        pas = 10 ** math.floor(math.log10(ymax / 5))
        grad_y = [k * pas for k in range(0, int(ymax / pas) + 1)]
    for v in grad_y:
        y = py(v)
        m.append(f'<line x1="{gauche}" x2="{largeur - droite}" y1="{y:.1f}" y2="{y:.1f}" '
                 f'stroke="var(--grille, #e6e6e6)" stroke-width="1"/>')
        m.append(f'<text x="{gauche - 8}" y="{y + 4:.1f}" text-anchor="end" {texte}>{texte_nombre(v)}</text>')
    if x_log:
        grad_x = graduations_log(xmin, xmax)
    else:
        grad_x = sorted(set(xs))
    for v in grad_x:
        m.append(f'<text x="{px(v):.1f}" y="{hauteur - bas + 18}" text-anchor="middle" {texte}>{texte_nombre(v)}</text>')
    m.append(f'<line x1="{gauche}" x2="{largeur - droite}" y1="{hauteur - bas}" y2="{hauteur - bas}" '
             f'stroke="var(--axe, #b3b3b3)" stroke-width="1"/>')
    centre_y = (haut + hauteur - bas) / 2
    m.append(f'<text x="{(gauche + largeur - droite) / 2}" y="{hauteur - 6}" text-anchor="middle" {texte}>{html.escape(titre_x)}</text>')
    m.append(f'<text x="16" y="{centre_y}" text-anchor="middle" transform="rotate(-90 16 {centre_y})" {texte}>{html.escape(titre_y)}</text>')

    # seuil horizontal
    if ligne_ref:
        y = py(ligne_ref[0])
        m.append(f'<line x1="{gauche}" x2="{largeur - droite}" y1="{y:.1f}" y2="{y:.1f}" '
                 f'stroke="var(--texte-2, #666666)" stroke-width="1" stroke-dasharray="4 4"/>')
        m.append(f'<text x="{largeur - droite + 6}" y="{y + 4:.1f}" {texte}>{html.escape(ligne_ref[1])}</text>')

    # courbes, points et étiquettes
    for i, (nom, pts) in enumerate(series):
        if not pts:
            continue
        pts = sorted(pts)
        trace = " ".join(f"{px(x):.1f},{py(y):.1f}" for x, y, _ in pts)
        m.append(f'<polyline points="{trace}" fill="none" stroke="{couleur(i)}" stroke-width="2" stroke-linejoin="round"/>')
        for x, y, _ in pts:
            m.append(f'<circle cx="{px(x):.1f}" cy="{py(y):.1f}" r="4.5" fill="{couleur(i)}" '
                     f'stroke="var(--surface, #ffffff)" stroke-width="2"/>')
    # zones de survol, plus grandes que les points (utilisées par la page HTML)
    for nom, pts in series:
        for x, y, info in pts:
            m.append(f'<circle class="cible" cx="{px(x):.1f}" cy="{py(y):.1f}" r="12" fill="transparent" '
                     f'data-info="{html.escape(info)}"/>')
    m.append("</svg>")
    return "\n".join(m)


def tableau_html(entetes, lignes):
    t = "<table><thead><tr>" + "".join(f"<th>{html.escape(e)}</th>" for e in entetes) + "</tr></thead><tbody>"
    t += "".join("<tr>" + "".join(f"<td>{html.escape(str(v))}</td>" for v in l) + "</tr>" for l in lignes)
    return t + "</tbody></table>"


def variables_css(couleurs, prefixe=""):
    return "".join(f"{prefixe}--serie-{i + 1}: {c};" for i, c in enumerate(couleurs))


GABARIT = """<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@TITRE@@</title>
<style>
:root { color-scheme: light; --surface: #ffffff; --texte: #191919; --texte-2: #666666;
  --grille: #e6e6e6; --axe: #b3b3b3; @@CLAIR@@ }
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) { color-scheme: dark; --surface: #191919; --texte: #efefef;
    --texte-2: #9c9c9c; --grille: #2e2e2e; --axe: #555555; @@SOMBRE@@ }
}
:root[data-theme="dark"] { color-scheme: dark; --surface: #191919; --texte: #efefef;
  --texte-2: #9c9c9c; --grille: #2e2e2e; --axe: #555555; @@SOMBRE@@ }
body { margin: 0; background: var(--surface); color: var(--texte);
  font: 14px/1.45 system-ui, -apple-system, "Segoe UI", sans-serif; }
main { max-width: 900px; margin: 0 auto; padding: 24px 16px 48px; }
h1 { font-size: 22px; margin: 0 0 4px; }
h2 { font-size: 16px; margin: 36px 0 4px; }
p.note { color: var(--texte-2); margin: 0 0 12px; }
.cible { cursor: pointer; }
#bulle { position: fixed; pointer-events: none; display: none; padding: 6px 8px; border-radius: 6px;
  background: var(--surface); color: var(--texte); border: 1px solid var(--axe);
  box-shadow: 0 2px 8px rgba(0,0,0,.15); font-size: 12px; white-space: nowrap; }
.table-bloc { overflow-x: auto; }
table { border-collapse: collapse; font-variant-numeric: tabular-nums; font-size: 13px; }
th, td { padding: 4px 10px; text-align: right; border-bottom: 1px solid var(--grille); white-space: nowrap; }
th { color: var(--texte-2); font-weight: 600; }
</style>
</head>
<body>
<main>
<h1>@@TITRE@@</h1>
<p class="note">@@SOUS_TITRE@@</p>
@@SECTIONS@@
</main>
<div id="bulle"></div>
<script>
const bulle = document.getElementById("bulle");
document.querySelectorAll(".cible").forEach(function (c) {
  c.addEventListener("mouseenter", function () { bulle.innerHTML = c.dataset.info; bulle.style.display = "block"; });
  c.addEventListener("mousemove", function (e) {
    const x = Math.min(e.clientX + 12, window.innerWidth - bulle.offsetWidth - 8);
    bulle.style.left = x + "px"; bulle.style.top = (e.clientY + 12) + "px";
  });
  c.addEventListener("mouseleave", function () { bulle.style.display = "none"; });
});
</script>
</body>
</html>
"""


def ecrire_page(chemin, titre, sous_titre, sections):
    """sections : liste de (titre_h2, note, contenu_html)."""
    corps = ""
    for titre_section, note, contenu in sections:
        corps += f"<h2>{html.escape(titre_section)}</h2>\n"
        if note:
            corps += f'<p class="note">{html.escape(note)}</p>\n'
        if contenu.startswith("<table"):
            contenu = f'<div class="table-bloc">{contenu}</div>'
        corps += contenu + "\n"
    sous_titre += f" Généré le {time.strftime('%Y-%m-%d %H:%M')}."
    page = (GABARIT.replace("@@TITRE@@", html.escape(titre))
            .replace("@@SOUS_TITRE@@", html.escape(sous_titre))
            .replace("@@CLAIR@@", variables_css(COULEURS_CLAIRES))
            .replace("@@SOMBRE@@", variables_css(COULEURS_SOMBRES))
            .replace("@@SECTIONS@@", corps))
    with open(chemin, "w", encoding="utf-8") as fichier:
        fichier.write(page)


def ecrire_svg(chemin, svg):
    """Fichier .svg seul (couleurs claires, fond blanc), pour le rapport."""
    svg = svg.replace('style="width:100%;height:auto;display:block;overflow:visible">',
                      'style="background:#ffffff">', 1)
    with open(chemin, "w", encoding="utf-8") as fichier:
        fichier.write('<?xml version="1.0" encoding="UTF-8"?>\n' + svg + "\n")
