"""Tests des formules physiques, sans résolution numérique."""

import math

import pytest

from vitesse_limite import physique


def test_cd_tend_vers_stokes():
    re = 1e-6
    assert physique.coefficient_trainee(re) * re == pytest.approx(24, rel=1e-4)


def test_cd_calcule_a_la_main():
    # Re = 100 : 100^0.687 = 23.66, donc Cd = 0.24 * (1 + 0.15 * 23.66)
    assert physique.coefficient_trainee(100) == pytest.approx(1.0917, rel=1e-3)


@pytest.mark.parametrize("re", [1000, 20_100, 1e5])
def test_cd_constant_en_newton(re):
    assert physique.coefficient_trainee(re) == 0.44


def test_saut_de_cd_a_1000_est_faible():
    avant = physique.coefficient_trainee(1000 - 1e-6)
    apres = physique.coefficient_trainee(1000)
    assert 0 < (apres - avant) / apres < 0.005


@pytest.mark.parametrize("re", [0, -1])
def test_cd_refuse_re_non_positif(re):
    with pytest.raises(ValueError):
        physique.coefficient_trainee(re)


@pytest.mark.parametrize(
    "re, attendu",
    [
        (0.099, "Stokes"),
        (0.1, "intermédiaire"),
        (999.9, "intermédiaire"),
        (1000, "Newton"),
    ],
)
def test_etiquettes_aux_frontieres(re, attendu):
    assert physique.regime(re) == attendu


def test_trainee_redonne_la_loi_de_stokes():
    # Avec Cd = 24/Re, la traînée doit valoir 3 pi mu d v.
    v, d, rho_f, mu = 1e-3, 2e-3, 900, 1.5
    re = physique.nombre_reynolds(v, d, rho_f, mu)
    trainee = physique.force_trainee(v, d, rho_f, 24 / re)
    assert trainee == pytest.approx(3 * math.pi * mu * d * v)


def test_grandeurs_du_cas_de_reference():
    # Valeurs calculées à la main.
    d, rho_s, rho_f, mu = 0.02, 2700, 1000, 1e-3
    assert physique.nombre_archimede(d, rho_s, rho_f, mu) == pytest.approx(1.33416e8)
    assert physique.poids_apparent(d, rho_s, rho_f) == pytest.approx(0.06986, rel=1e-3)
    assert physique.force_trainee(1.00535, d, rho_f, 0.44) == pytest.approx(
        0.06986, rel=1e-3
    )
