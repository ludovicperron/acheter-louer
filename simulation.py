import numpy as np

from cout import comparer


def trajectoires_taux(rng, n, annees, depart=0.018, volatilite=0.004, mini=0.005, maxi=0.07):
    """Crée n trajectoires de taux : chaque année, le taux bouge un peu au hasard."""
    chocs = rng.normal(0, volatilite, size=(n, annees))
    taux = depart + np.cumsum(chocs, axis=1)
    return np.clip(taux, mini, maxi)  # on garde les taux entre 0,5 % et 7 %


def simuler(
    n=500,
    annees=15,
    taux_depart=0.018,
    taux_volatilite=0.004,
    immo_moyenne=0.02,
    immo_volatilite=0.03,
    seed=42,
    **params,
):
    """Lance n scénarios. Renvoie l'avance de l'achat à la fin de chacun, et les taux utilisés."""
    rng = np.random.default_rng(seed)
    taux = trajectoires_taux(rng, n, annees, depart=taux_depart, volatilite=taux_volatilite)

    avances = []
    for i in range(n):
        hausse_immo = rng.normal(immo_moyenne, immo_volatilite, size=annees)
        df = comparer(annees=annees, taux_hypo=taux[i], hausse_immo=hausse_immo, **params)
        fin = df.iloc[-1]
        avances.append(fin["patrimoine_acheteur"] - fin["patrimoine_locataire"])

    return np.array(avances), taux