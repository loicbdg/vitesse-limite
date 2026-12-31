"""Point d'entrée terminal : python -m vitesse_limite --help"""

import argparse

from vitesse_limite import physique
from vitesse_limite.solveur import calculer_vitesse_limite


def lire_arguments(argv=None):
    parser = argparse.ArgumentParser(
        prog="python -m vitesse_limite",
        description="Vitesse limite d'une sphère dans un fluide visqueux (unités SI).",
    )
    parser.add_argument("--d", type=float, required=True, help="diamètre [m]")
    parser.add_argument(
        "--rho-s", type=float, required=True, help="masse volumique de la sphère [kg/m³]"
    )
    parser.add_argument(
        "--rho-f", type=float, required=True, help="masse volumique du fluide [kg/m³]"
    )
    parser.add_argument(
        "--mu", type=float, required=True, help="viscosité dynamique [Pa.s]"
    )
    parser.add_argument(
        "--g", type=float, default=physique.G, help="pesanteur [m/s²] (défaut : 9.81)"
    )
    return parser, parser.parse_args(argv)


def formater(resultat):
    """Texte affiché dans le terminal."""
    if resultat.sens == "équilibre":
        return "Équilibre : rho_s = rho_f, la sphère reste immobile (v = 0, Re = 0)."

    lignes = [
        f"Sens du mouvement  : {resultat.sens}",
        f"Vitesse limite     : {resultat.vitesse:.4g} m/s",
        f"Nombre de Reynolds : {resultat.reynolds:.4g}",
        f"Coefficient Cd     : {resultat.cd:.4g}",
        f"Régime             : {resultat.regime}",
        f"Itérations         : {resultat.iterations}",
        f"Résidu relatif     : {resultat.residu:.1e}",
    ]
    if resultat.sens == "montée":
        lignes.append(
            "Attention : rho_s < rho_f, la sphère monte ; "
            "sa vitesse réelle peut être plus faible."
        )
    if not resultat.modele_valide:
        lignes.append(
            f"Attention : Re > {physique.RE_MAX:.0e}, le modèle n'est plus valable "
            "(crise de traînée)."
        )
    return "\n".join(lignes)


def main(argv=None):
    parser, args = lire_arguments(argv)
    try:
        resultat = calculer_vitesse_limite(**vars(args))
    except ValueError as erreur:
        parser.error(str(erreur))  # message court et code de sortie 2
    print(formater(resultat))


if __name__ == "__main__":
    main()
