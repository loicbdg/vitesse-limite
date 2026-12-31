"""Tests de l'interface terminal."""

import pytest

from vitesse_limite.__main__ import main


def lancer(capsys, d="0.02", rho_s="2700", rho_f="1000", mu="1e-3"):
    main(["--d", d, "--rho-s", rho_s, "--rho-f", rho_f, "--mu", mu])
    return capsys.readouterr().out


def test_affiche_le_cas_de_reference(capsys):
    sortie = lancer(capsys)
    assert "chute" in sortie
    assert "1.005 m/s" in sortie
    assert "Newton" in sortie
    assert "Attention" not in sortie


def test_avertit_si_la_sphere_monte(capsys):
    assert "la sphère monte" in lancer(capsys, rho_s="500")


def test_avertit_hors_validite(capsys):
    assert "plus valable" in lancer(capsys, d="0.1", rho_s="7850")


def test_affiche_l_equilibre(capsys):
    assert "immobile" in lancer(capsys, rho_s="1000")


def test_entree_invalide_sans_traceback(capsys):
    with pytest.raises(SystemExit) as sortie:
        lancer(capsys, d="-1")
    assert sortie.value.code == 2
    assert "d doit être" in capsys.readouterr().err
