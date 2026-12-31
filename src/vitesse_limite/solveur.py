"""Calcul de la vitesse limite : validation, résolution, résultat."""

import math
from dataclasses import dataclass
from typing import Optional

from vitesse_limite import physique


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

    raise NotImplementedError("Résolution ajoutée à l'étape 4")
