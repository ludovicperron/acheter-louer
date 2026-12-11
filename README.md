# Acheter ou louer ? Simulateur immobilier suisse

Une application qui répond à la question que se posent beaucoup de ménages en Suisse : **vaut-il mieux acheter son logement ou rester locataire ?**

Elle reprend le raisonnement d'un conseiller hypothécaire, en quatre étapes :

1. **La banque accepte-t-elle de financer l'achat ?**
2. **Qu'est-ce qui rapporte le plus sur 10 à 30 ans, si les hypothèses se réalisent ?**
3. **Et si l'avenir est différent ?** Simulation de centaines de scénarios de taux et de prix.
4. **Quel mix d'hypothèques choisir ?** SARON, taux fixe ou un mélange des deux.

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
- **Mix d'hypothèques** : comparaison du SARON, des taux fixes à 5 et 10 ans et de combinaisons des deux, avec le coût moyen et le coût dans les scénarios défavorables.
- **Interface interactive** : tous les paramètres se règlent avec des curseurs.

## Installation

Il faut Python 3.

```bash
git clone https://github.com/ludovicperron/acheter-louer.git
cd acheter-louer
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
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
python test_mix.py
```

## Organisation du code

| Fichier | Rôle |
|---|---|
| `capacite.py` | Calcul de la capacité financière (règle du tiers, fonds propres) |
| `cout.py` | Comparaison du patrimoine acheteur / locataire, effet des impôts |
| `simulation.py` | Simulation de centaines de scénarios de taux et de prix |
| `taux_bns.py` | Téléchargement des taux hypothécaires de la BNS |
| `mix_hypo.py` | Comparaison des stratégies d'hypothèques (SARON, fixe, mix) |
| `app.py` | Application Streamlit |
| `test_capacite.py`, `test_cout.py`, `test_mix.py` | Tests automatiques des calculs |
| `essai_cout.py` | Exemple de comparaison achat / location dans le terminal |
| `essai_simulation.py` | Exemple de simulation avec histogramme |

## Hypothèses et limites

Les résultats sont des **ordres de grandeur**, pas un conseil financier.

- Les hausses de l'immobilier et des loyers, ainsi que le rendement des placements, sont des hypothèses à régler soi-même. La hausse de l'immobilier est celle qui pèse le plus sur le résultat.
- Le taux hypothécaire évolue chaque année dans la simulation, comme pour une hypothèque SARON. Une hypothèque à taux fixe ne serait renégociée qu'à son échéance.
- Les impôts sont calculés avec un taux marginal unique, à adapter à son canton et à son revenu.
- Les taux simulés évoluent au hasard, sans tendance à la hausse ni à la baisse, entre 0,5 % et 7 %. Un scénario de hausse durable des taux n'est donc pas modélisé en tant que tel.
- Les frais d'entretien sont estimés à 1 % du prix du bien par an, comme dans le calcul de la banque.
- Les taux de la BNS sont des moyennes des taux affichés par les banques. Un bon dossier obtient souvent un peu moins.
- Pour le mix d'hypothèques, l'écart entre les taux fixes et le SARON reste le même qu'aujourd'hui à chaque renouvellement, et l'amortissement n'est pas pris en compte.
- Pour la déduction liée à un premier logement, les 10 ans sont comptés depuis l'année d'achat. Les modalités de la réforme de 2029 n'étant pas encore définitives, ce point pourrait changer.
- Ne sont pas pris en compte : l'impôt sur la fortune, l'impôt sur les revenus des placements du locataire, l'inflation et les frais de vente du bien.

## Sources

- Banque nationale suisse, portail de données : [data.snb.ch](https://data.snb.ch) (cube `zikrepro`, taux d'intérêt des nouvelles hypothèques)
- Administration fédérale des contributions : réforme de l'imposition de la propriété du logement, en vigueur au 1er janvier 2029

## Technologies

Python · pandas · NumPy · Plotly · Streamlit


## Auteur

Ludovic Perron
