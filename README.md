# Acheter ou louer ? Simulateur immobilier suisse

Une application qui répond à la question que se posent beaucoup de ménages en Suisse : **vaut-il mieux acheter son logement ou rester locataire ?**

Elle reprend le raisonnement d'un conseiller hypothécaire, en trois étapes :

1. **La banque accepte-t-elle de financer l'achat ?**
2. **Qu'est-ce qui rapporte le plus sur 10 à 30 ans, si les hypothèses se réalisent ?**
3. **Et si l'avenir est différent ?** Simulation de centaines de scénarios de taux et de prix.

![Capture d'écran de l'application](capture.png)

## Fonctionnalités

- **Capacité financière** selon les règles appliquées par les banques suisses :
  - taux théorique de 5 % pour les intérêts ;
  - frais d'entretien de 1 % de la valeur du bien par an ;
  - amortissement de la 2e hypothèque (part au-delà des 2/3 du prix) en 15 ans au plus, et au plus tard à la retraite ;
  - charges limitées à un tiers du revenu brut ;
  - au moins 20 % de fonds propres, dont au moins 10 % du prix hors 2e pilier.
- **Comparaison du patrimoine** de l'acheteur et du locataire, année par année. Le locataire place les fonds propres qu'il n'a pas investis dans le bien, et chaque année, celui qui dépense le moins place la différence.
- **Taux hypothécaires réels** téléchargés automatiquement depuis la Banque nationale suisse (taux fixes à 5 et 10 ans, SARON).
- **Simulation de Monte-Carlo** : des centaines de trajectoires aléatoires pour les taux et les prix de l'immobilier, avec la part des scénarios où l'achat est gagnant.

![Simulation de centaines de scénarios](capture2.png)

- **Impôts** : valeur locative et déductions jusqu'à fin 2028, puis suppression de la valeur locative dès 2029, avec la déduction limitée prévue pour un premier logement.
- **Interface interactive** : tous les paramètres se règlent avec des curseurs.

## Installation

Il faut Python 3.

```bash
<<<<<<< HEAD
git clone https://github.com/ludovicperron/acheter-louer.git
=======
git clone <https://github.com/ludovicperron/acheter-louer.git>
>>>>>>> fdbe580 (Add mortgage mix comparison)
cd acheter-louer
python3 -m venv .venv
source .venv/bin/activate
python -m pip install pandas numpy plotly streamlit requests
```

## Lancer l'application

```bash
streamlit run app.py
```

L'application s'ouvre dans le navigateur, à l'adresse `localhost:8501`.

## Lancer les tests

```bash
python test_capacite.py
python test_cout.py
```

## Organisation du code

| Fichier | Rôle |
|---|---|
| `capacite.py` | Calcul de la capacité financière (règle du tiers, fonds propres) |
| `cout.py` | Comparaison du patrimoine acheteur / locataire, effet des impôts |
| `simulation.py` | Simulation de centaines de scénarios de taux et de prix |
| `taux_bns.py` | Téléchargement des taux hypothécaires de la BNS |
| `app.py` | Application Streamlit |
| `test_capacite.py`, `test_cout.py` | Tests automatiques des calculs |

## Hypothèses et limites

Les résultats sont des **ordres de grandeur**, pas un conseil financier.

- Les hausses de l'immobilier et des loyers, ainsi que le rendement des placements, sont des hypothèses à régler soi-même. La hausse de l'immobilier est celle qui pèse le plus sur le résultat.
- Le taux hypothécaire évolue chaque année dans la simulation, comme pour une hypothèque SARON. Une hypothèque à taux fixe ne serait renégociée qu'à son échéance.
- Les impôts sont calculés avec un taux marginal unique, à adapter à son canton et à son revenu.
- Ne sont pas pris en compte : l'impôt sur la fortune, l'impôt sur les revenus des placements du locataire, l'inflation et les frais de vente du bien.

## Sources

- Banque nationale suisse, portail de données : [data.snb.ch](https://data.snb.ch) (cube `zikrepro`, taux d'intérêt des nouvelles hypothèques)
- Administration fédérale des contributions : réforme de l'imposition de la propriété du logement, en vigueur au 1er janvier 2029

## Technologies

Python · pandas · NumPy · Plotly · Streamlit
