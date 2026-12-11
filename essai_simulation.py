import numpy as np
import plotly.express as px

from simulation import simuler

avances, taux = simuler(
    prix=1_000_000,
    fonds_propres=200_000,
    revenu_brut=180_000,
    age=40,
    loyer_mensuel=3_000,
)

part_achat = (avances > 0).mean()
print(f"L'achat gagne dans {part_achat:.0%} des scénarios")
print(f"Résultat médian : {np.median(avances):+,.0f} CHF pour l'achat")
print(f"1 fois sur 10, moins bien que : {np.percentile(avances, 10):+,.0f} CHF")
print(f"1 fois sur 10, mieux que :      {np.percentile(avances, 90):+,.0f} CHF")
print(f"Taux après 15 ans : entre {np.percentile(taux[:, -1], 10):.1%} et {np.percentile(taux[:, -1], 90):.1%} dans 8 cas sur 10")

fig = px.histogram(
    x=avances / 1000,
    nbins=50,
    title=f"Achat contre location après 15 ans : l'achat gagne dans {part_achat:.0%} des cas",
    labels={"x": "Avance de l'achat (milliers de CHF)"},
)
fig.add_vline(x=0, line_dash="dash", annotation_text="égalité")
fig.show()