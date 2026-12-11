import numpy as np
import pandas as pd

from simulation import trajectoires_taux

# Part du prêt dans chaque type d'hypothèque
STRATEGIES = {
    "100 % SARON": {"saron": 1.0},
    "100 % fixe 5 ans": {"fixe5": 1.0},
    "100 % fixe 10 ans": {"fixe10": 1.0},
    "1/2 SARON, 1/2 fixe 10 ans": {"saron": 0.5, "fixe10": 0.5},
    "1/3 de chaque": {"saron": 1 / 3, "fixe5": 1 / 3, "fixe10": 1 / 3},
}


def taux_fixe(saron, taux_depart, prime, duree):
    """Taux payé par une hypothèque fixe, renouvelée à chaque échéance.

    À la signature, on paie le taux fixe actuel. À chaque renouvellement,
    le nouveau taux vaut le SARON du moment, plus la même prime qu'aujourd'hui.
    """
    n, annees = saron.shape
    taux = np.empty_like(saron)
    for debut in range(0, annees, duree):
        if debut == 0:
            taux_signe = np.full(n, taux_depart)
        else:
            taux_signe = saron[:, debut - 1] + prime
        taux[:, debut:debut + duree] = taux_signe[:, None]
    return taux


def comparer_mix(montant, annees, saron_depart, fixe5_depart, fixe10_depart,
                 volatilite=0.004, n=500, seed=42):
    """Coût total des intérêts de chaque stratégie, sur des centaines de scénarios."""
    rng = np.random.default_rng(seed)
    saron = trajectoires_taux(rng, n, annees, depart=saron_depart, volatilite=volatilite)

    taux = {
        "saron": saron,
        "fixe5": taux_fixe(saron, fixe5_depart, fixe5_depart - saron_depart, 5),
        "fixe10": taux_fixe(saron, fixe10_depart, fixe10_depart - saron_depart, 10),
    }

    lignes = []
    for nom, parts in STRATEGIES.items():
        taux_moyen = sum(part * taux[produit] for produit, part in parts.items())
        couts = (montant * taux_moyen).sum(axis=1)  # intérêts payés sur toute la durée
        lignes.append({
            "Stratégie": nom,
            "Coût moyen": couts.mean(),
            "Coût si ça tourne mal": np.percentile(couts, 90),  # les 10 % pires scénarios
            "Coût si ça tourne bien": np.percentile(couts, 10),
        })
    return pd.DataFrame(lignes)