"""Modèle physique d'une sphère en mouvement dans un fluide (unités SI)."""

import math

G = 9.81  # accélération de la pesanteur [m/s²]

RE_STOKES = 0.1  # en dessous : étiquette « Stokes »
RE_NEWTON = 1000.0  # à partir d'ici : Cd constant
RE_MAX = 2e5  # au-delà : crise de traînée, modèle non valable
CD_NEWTON = 0.44


def coefficient_trainee(re):
    """Cd(Re) : Schiller-Naumann si Re < 1000, puis 0.44."""
    if re <= 0:
        raise ValueError("Cd n'est défini que pour Re > 0")
    if re < RE_NEWTON:
        return 24 / re * (1 + 0.15 * re**0.687)
    return CD_NEWTON


def regime(re):
    """Étiquette du régime ; n'influence pas le calcul de Cd."""
    if re < RE_STOKES:
        return "Stokes"
    if re < RE_NEWTON:
        return "intermédiaire"
    return "Newton"


def nombre_reynolds(v, d, rho_f, mu):
    """Re = rho_f v d / mu : rapport entre effets d'inertie et de viscosité."""
    return rho_f * v * d / mu


def nombre_archimede(d, rho_s, rho_f, mu, g=G):
    """Ar = rho_f |rho_s - rho_f| g d³ / mu² ; connu sans connaître v."""
    return rho_f * abs(rho_s - rho_f) * g * d**3 / mu**2


def poids_apparent(d, rho_s, rho_f, g=G):
    """Norme de (poids - poussée d'Archimède) [N]."""
    volume = math.pi / 6 * d**3
    return volume * abs(rho_s - rho_f) * g


def force_trainee(v, d, rho_f, cd):
    """Traînée [N], rapportée à la section frontale pi d² / 4."""
    section = math.pi * d**2 / 4
    return 0.5 * rho_f * v**2 * cd * section
