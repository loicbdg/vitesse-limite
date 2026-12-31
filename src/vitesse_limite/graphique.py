"""Courbe Cd(Re) avec le point de fonctionnement (nécessite matplotlib)."""

import numpy as np
from matplotlib.figure import Figure

from vitesse_limite import physique

BLEU, ORANGE = "#257de0", "#f47230"
ENCRE, GRIS, GRILLE = "#191919", "#666666", "#e7e7e7"


def tracer(resultat):
    """Construit la figure ; le résultat ne doit pas être à l'équilibre."""
    if resultat.cd is None:
        raise ValueError("pas de point à tracer : Cd n'est pas défini à l'équilibre")

    # Le domaine s'élargit si le point sort de la plage usuelle.
    re_min = min(1e-2, resultat.reynolds / 10)
    re_max = max(1e6, resultat.reynolds * 10)
    # Points répartis régulièrement en log, car Re couvre plusieurs décades.
    re = np.geomspace(re_min, re_max, 1000)
    cd = np.array([physique.coefficient_trainee(x) for x in re])

    figure = Figure(figsize=(9, 5.5), layout="constrained")
    axes = figure.add_subplot()
    axes.set_xscale("log")
    axes.set_yscale("log")
    axes.set_xlim(re_min, re_max)
    axes.set_ylim(0.1, 2 * cd.max())

    axes.plot(re, 24 / re, "--", color=GRIS, lw=1.5, label="Stokes : 24/Re")
    axes.plot(re, cd, color=BLEU, lw=2, label="Modèle utilisé")
    axes.plot(
        resultat.reynolds,
        resultat.cd,
        "o",
        color=ORANGE,
        markersize=11,
        markeredgecolor="white",
        markeredgewidth=2,
        label=(
            f"Point de fonctionnement : Re = {resultat.reynolds:.4g}, "
            f"Cd = {resultat.cd:.3g}, v = {resultat.vitesse:.4g} m/s"
        ),
    )

    # Frontières des régimes, et zone où le modèle n'est plus valable.
    for frontiere in (physique.RE_STOKES, physique.RE_NEWTON):
        axes.axvline(frontiere, color=GRIS, lw=0.8)
    axes.axvspan(physique.RE_MAX, re_max, color=GRILLE, lw=0)

    bornes = [
        ("Stokes", re_min, physique.RE_STOKES),
        ("Intermédiaire", physique.RE_STOKES, physique.RE_NEWTON),
        ("Newton", physique.RE_NEWTON, physique.RE_MAX),
        ("Non valable", physique.RE_MAX, re_max),
    ]
    for nom, gauche, droite in bornes:
        axes.text(
            (gauche * droite) ** 0.5,  # milieu en échelle log
            1.01,
            nom,
            transform=axes.get_xaxis_transform(),
            ha="center",
            va="bottom",
            fontsize=9,
            color=GRIS,
        )

    axes.set_title("Coefficient de traînée d'une sphère", color=ENCRE, pad=22)
    axes.set_xlabel("Nombre de Reynolds Re")
    axes.set_ylabel("Coefficient de traînée Cd")
    axes.grid(color=GRILLE, lw=0.8)
    axes.set_axisbelow(True)
    axes.spines[["top", "right"]].set_visible(False)
    axes.legend(loc="upper right", fontsize=9, framealpha=1, edgecolor=GRILLE)
    return figure


def enregistrer(resultat, chemin):
    """Enregistre la figure ; l'extension (.png, .pdf, .svg) fixe le format."""
    tracer(resultat).savefig(chemin, dpi=150)
