"""Tests du calcul de la vitesse limite."""

import math

import pytest

from vitesse_limite.solveur import calculer_vitesse_limite

ENTREES_VALIDES = {"d": 0.02, "rho_s": 2700, "rho_f": 1000, "mu": 1e-3, "g": 9.81}


@pytest.mark.parametrize("nom", ["d", "rho_s", "rho_f", "mu", "g"])
@pytest.mark.parametrize("valeur", [0, -1, math.nan, math.inf])
def test_entree_invalide_refusee(nom, valeur):
    entrees = {**ENTREES_VALIDES, nom: valeur}
    # Le message doit nommer la grandeur fautive.
    with pytest.raises(ValueError, match=f"^{nom} doit"):
        calculer_vitesse_limite(**entrees)


def test_flottabilite_neutre():
    resultat = calculer_vitesse_limite(d=0.02, rho_s=1000, rho_f=1000, mu=1e-3)
    assert resultat.vitesse == 0
    assert resultat.reynolds == 0
    assert resultat.cd is None
    assert resultat.regime is None
    assert resultat.sens == "équilibre"
