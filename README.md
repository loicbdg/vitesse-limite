# Vitesse limite d'une sphère dans un fluide visqueux

Terminal velocity of a sphere in a viscous fluid: a tested Python solver (Stokes, Schiller-Naumann and Newton drag), using Brent's method.

Calcule la vitesse limite d'une sphère en chute (ou en montée) dans un fluide au
repos, ainsi que le nombre de Reynolds, le coefficient de traînée et le régime
d'écoulement.

![Courbe Cd(Re) et point de fonctionnement du cas de référence](docs/cd.png)

## Modèle

À la vitesse limite, la traînée équilibre le poids apparent :

$$\frac{1}{2} \rho_f v_t^2 C_d \frac{\pi d^2}{4} = \frac{\pi d^3}{6} |\rho_s-\rho_f| g$$

Avec $Re = \rho_f v_t d/\mu$, il reste une seule inconnue, $Re$ :

$$C_d(Re) Re^2 = \frac{4}{3} Ar, \qquad Ar = \frac{\rho_f |\rho_s-\rho_f| g d^3}{\mu^2}$$

| Régime | Domaine | $C_d$ |
|---|---|---|
| Stokes | $Re < 0.1$ | $\frac{24}{Re} (1 + 0.15 Re^{0.687})$ (Schiller-Naumann) |
| Intermédiaire | $0.1 \le Re < 1000$ | même formule |
| Newton | $Re \ge 1000$ | $0.44$ |

L'équation est résolue par la méthode de Brent (`scipy.optimize.brentq`) sur
l'intervalle $[0,\ 2\sqrt{(4/3) Ar/0.438}]$. Comme $C_d \ge 0.438$ partout, la
solution, quand elle existe, vérifie $Re \le \sqrt{(4/3) Ar/0.438}$ : elle est donc
encadrée. Le cas sans solution exacte est décrit dans les [limites](#limites).

## Installation

Python 3.9 ou plus récent. Depuis la racine du projet :

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev,graphique]"
```

`dev` installe pytest et `graphique` installe matplotlib ; le calcul seul ne
demande que scipy.

## Utilisation

Toutes les grandeurs sont en unités SI.

```bash
python -m vitesse_limite --d 0.02 --rho-s 2700 --rho-f 1000 --mu 1e-3
```

```
Sens du mouvement  : chute
Vitesse limite     : 1.005 m/s
Nombre de Reynolds : 2.011e+04
Coefficient Cd     : 0.44
Régime             : Newton
Itérations         : 9
Résidu relatif     : 0.0e+00
```

Le résidu mesure l'erreur numérique, pas la précision physique du résultat.

Options : `--g` change la pesanteur (9.81 m/s² par défaut) et
`--graphique cd.png` enregistre la courbe $C_d(Re)$ avec le point de fonctionnement.

Depuis Python :

```python
from vitesse_limite.solveur import calculer_vitesse_limite

resultat = calculer_vitesse_limite(d=0.02, rho_s=2700, rho_f=1000, mu=1e-3)
print(resultat.vitesse, resultat.regime)
```

## Tests

```bash
python -m pytest
```

Ils comparent le solveur aux solutions analytiques de Stokes et de Newton et à des
cas calculés à la main, puis vérifient l'équilibre des forces et les cas limites.

Ils vérifient la résolution du modèle, pas son accord avec l'expérience : aucune
comparaison à des mesures n'a été faite.

## Limites

- La corrélation de Schiller-Naumann est précise à environ 5 %.
- Dans le régime de Newton, $C_d = 0.44$ est une valeur moyenne : l'écart au $C_d$
  réel peut atteindre environ 15 %, soit 7 % sur la vitesse.
- $C_d$ saute de 0.4 % à $Re = 1000$. Si l'équilibre tombe dans ce saut, il n'y a pas
  de solution exacte : le programme renvoie $Re = 1000$, avec 0 itération et un
  résidu d'au plus 0.4 %.
- Au-delà de $Re = 2 \times 10^5$ (crise de traînée), le résultat est affiché avec un
  avertissement, mais il n'est plus valable.
- Une sphère légère qui monte peut osciller et aller moins vite que prévu.
- La sphère est supposée lisse, rigide et isolée, loin de toute paroi.
