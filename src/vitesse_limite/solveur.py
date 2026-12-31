"""Calcul de la vitesse limite : validation, résolution, résultat."""

import math
from dataclasses import dataclass
from typing import Optional

from scipy.optimize import brentq

from vitesse_limite import physique

TOLERANCE = 1e-12  # tolérance relative sur Re


@dataclass(frozen=True)
class Resultat:
    """Point de fonctionnement de la sphère (unités SI)."""

    vitesse: float  # norme de la vitesse limite, toujours >= 0 [m/s]
    reynolds: float
    cd: Optional[float]  # None à l'équilibre : Cd n'est pas défini pour Re = 0
    regime: Optional[str]  # None à l'équilibre : pas d'écoulement
    sens: str  # « chute », « montée » ou « équilibre »
    iterations: int
    residu: float  # |traînée - poids apparent| / poids apparent
    modele_valide: bool  # False si Re > 2e5


def valider_entrees(**grandeurs):
    """Lève ValueError si une grandeur n'est pas finie et strictement positive."""
    for nom, valeur in grandeurs.items():
        if not math.isfinite(valeur) or valeur <= 0:
            raise ValueError(
                f"{nom} doit être un nombre fini strictement positif (reçu : {valeur})"
            )


def resoudre_reynolds(ar):
    """Résout Cd(Re) Re² = (4/3) Ar ; renvoie (Re, nombre d'itérations)."""
    cible = 4 / 3 * ar

    def ecart(re):
        if re == 0:
            return -cible  # Cd diverge en 0, mais Cd Re² tend vers 0
        return physique.coefficient_trainee(re) * re**2 - cible

    # Ar/18 est la solution de Stokes, qui majore Re. La marge de 1 % évite
    # qu'un arrondi ne rende l'écart négatif à cette borne quand Re est minuscule.
    re_max = 1.01 * ar / 18

    # xtol (tolérance absolue) est négligeable : seule rtol fixe la précision.
    re, bilan = brentq(
        ecart, 0, re_max, xtol=1e-300, rtol=TOLERANCE, full_output=True
    )
    return re, bilan.iterations


def resoudre_reynolds(ar):
    """Résout Cd(Re) Re² = (4/3) Ar ; renvoie (Re, nombre d'itérations)."""
    cible = 4 / 3 * ar

    def ecart(re):
        if re == 0:
            return -cible  # Cd diverge en 0, mais Cd Re² tend vers 0
        return physique.coefficient_trainee(re) * re**2 - cible

    # Ar/18 est la solution de Stokes, qui majore Re. La marge de 1 % évite
    # qu'un arrondi ne rende l'écart négatif à cette borne quand Re est minuscule.
    re_max = 1.01 * ar / 18

    # xtol (tolérance absolue) est négligeable : seule rtol fixe la précision.
    re, bilan = brentq(
        ecart, 0, re_max, xtol=1e-300, rtol=TOLERANCE, full_output=True
    )
    return re, bilan.iterations


def calculer_vitesse_limite(d, rho_s, rho_f, mu, g=physique.G):
    """Vitesse limite d'une sphère de diamètre d et de masse volumique rho_s."""
    valider_entrees(d=d, rho_s=rho_s, rho_f=rho_f, mu=mu, g=g)

    if rho_s == rho_f:
        return Resultat(
            vitesse=0.0,
            reynolds=0.0,
            cd=None,
            regime=None,
            sens="équilibre",
            iterations=0,
            residu=0.0,
            modele_valide=True,
        )

    ar = physique.nombre_archimede(d, rho_s, rho_f, mu, g)
    re, iterations = resoudre_reynolds(ar)
    vitesse = re * mu / (rho_f * d)
    cd = physique.coefficient_trainee(re)

    # Contrôle en newtons, à partir des forces et non de l'équation résolue.
    poids = physique.poids_apparent(d, rho_s, rho_f, g)
    trainee = physique.force_trainee(vitesse, d, rho_f, cd)

    return Resultat(
        vitesse=vitesse,
        reynolds=re,
        cd=cd,
        regime=physique.regime(re),
        sens="chute" if rho_s > rho_f else "montée",
        iterations=iterations,
        residu=abs(trainee - poids) / poids,
        modele_valide=re <= physique.RE_MAX,
    )
