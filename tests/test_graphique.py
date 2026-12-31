"""Tests du graphique (ignorés si matplotlib n'est pas installé)."""

import pytest

pytest.importorskip("matplotlib")

from vitesse_limite.__main__ import main
from vitesse_limite.graphique import tracer
from vitesse_limite.solveur import calculer_vitesse_limite

ARGUMENTS = ["--d", "0.02", "--rho-f", "1000", "--mu", "1e-3"]


def test_point_place_au_bon_endroit():
    resultat = calculer_vitesse_limite(d=0.02, rho_s=2700, rho_f=1000, mu=1e-3)
    axes = tracer(resultat).axes[0]
    point = axes.lines[2]
    assert point.get_xdata()[0] == resultat.reynolds
    assert point.get_ydata()[0] == resultat.cd


def test_option_graphique_cree_l_image(tmp_path):
    fichier = tmp_path / "cd.png"
    main([*ARGUMENTS, "--rho-s", "2700", "--graphique", str(fichier)])
    assert fichier.stat().st_size > 0


@pytest.mark.parametrize("rho_s, nom", [("1000", "cd.png"), ("2700", "cd.inconnu")])
def test_graphique_impossible_sans_traceback(tmp_path, capsys, rho_s, nom):
    with pytest.raises(SystemExit):
        main([*ARGUMENTS, "--rho-s", rho_s, "--graphique", str(tmp_path / nom)])
    assert "graphique non enregistré" in capsys.readouterr().err
