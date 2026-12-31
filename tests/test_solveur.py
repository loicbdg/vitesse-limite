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


STOKES = {"d": 1e-3, "rho_s": 2700, "rho_f": 1000, "mu": 1}
NEWTON_AIR = {"d": 5e-3, "rho_s": 1000, "rho_f": 1.2, "mu": 1.8e-5}
REFERENCE = {"d": 0.02, "rho_s": 2700, "rho_f": 1000, "mu": 1e-3}
INTERMEDIAIRE = {"d": 1e-3, "rho_s": 2700, "rho_f": 1000, "mu": 1e-3}
SPHERE_LEGERE = {"d": 0.02, "rho_s": 500, "rho_f": 1000, "mu": 1e-3}
HORS_VALIDITE = {"d": 0.1, "rho_s": 7850, "rho_f": 1000, "mu": 1e-3}


def test_stokes_analytique():
    # v = (rho_s - rho_f) g d² / (18 mu)
    resultat = calculer_vitesse_limite(**STOKES)
    assert resultat.vitesse == pytest.approx(1700 * 9.81 * 1e-6 / 18, rel=0.01)
    assert resultat.regime == "Stokes"


def test_newton_analytique_dans_l_air():
    # v = sqrt(4 g d (rho_s - rho_f) / (3 * 0.44 * rho_f))
    attendu = math.sqrt(4 * 9.81 * 5e-3 * 998.8 / (3 * 0.44 * 1.2))
    resultat = calculer_vitesse_limite(**NEWTON_AIR)
    assert resultat.vitesse == pytest.approx(attendu, rel=1e-6)
    assert resultat.regime == "Newton"
    assert resultat.cd == 0.44


def test_cas_de_reference():
    resultat = calculer_vitesse_limite(**REFERENCE)
    assert resultat.vitesse == pytest.approx(1.005, rel=1e-3)
    assert resultat.reynolds == pytest.approx(20_100, rel=1e-3)
    assert resultat.regime == "Newton"
    assert resultat.sens == "chute"
    assert resultat.modele_valide


def test_intermediaire_calcule_a_la_main():
    # Valeurs obtenues à la main par point fixe, avant d'exécuter le solveur.
    resultat = calculer_vitesse_limite(**INTERMEDIAIRE)
    assert resultat.vitesse == pytest.approx(0.158, rel=0.01)
    assert resultat.reynolds == pytest.approx(158, rel=0.01)
    assert resultat.cd == pytest.approx(0.89, rel=0.01)
    assert resultat.regime == "intermédiaire"


def test_sphere_legere_monte():
    resultat = calculer_vitesse_limite(**SPHERE_LEGERE)
    assert resultat.vitesse > 0
    assert resultat.sens == "montée"


def test_hors_validite_signale():
    resultat = calculer_vitesse_limite(**HORS_VALIDITE)
    assert resultat.reynolds == pytest.approx(4.5e5, rel=0.01)
    assert not resultat.modele_valide


@pytest.mark.parametrize(
    "cas",
    [STOKES, NEWTON_AIR, REFERENCE, INTERMEDIAIRE, SPHERE_LEGERE, HORS_VALIDITE],
)
def test_poids_apparent_egale_trainee(cas):
    # Forces réécrites ici, sans utiliser ni physique.py ni le résidu du solveur.
    d, rho_s, rho_f = cas["d"], cas["rho_s"], cas["rho_f"]
    resultat = calculer_vitesse_limite(**cas)
    poids = math.pi / 6 * d**3 * abs(rho_s - rho_f) * 9.81
    trainee = 0.5 * rho_f * resultat.vitesse**2 * resultat.cd * math.pi * d**2 / 4
    assert trainee == pytest.approx(poids, rel=1e-9)
    assert resultat.residu < 1e-9


def test_cible_dans_le_saut_de_cd():
    # (4/3) Ar = 439 000 tombe dans le saut : pas de solution exacte.
    d = (0.75 * 439_000 * 1e-3**2 / (1000 * 1700 * 9.81)) ** (1 / 3)
    resultat = calculer_vitesse_limite(d=d, rho_s=2700, rho_f=1000, mu=1e-3)
    assert resultat.reynolds == pytest.approx(1000, rel=1e-6)
    assert 0 < resultat.residu < 0.005
