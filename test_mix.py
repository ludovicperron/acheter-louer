from mix_hypo import comparer_mix

# Si les taux ne bougent jamais (volatilité 0), on peut tout calculer à la main
df = comparer_mix(
    montant=800_000, annees=15,
    saron_depart=0.011, fixe5_depart=0.019, fixe10_depart=0.021,
    volatilite=0,
).set_index("Stratégie")

# SARON : 800'000 × 1,1 % × 15 ans = 132'000
assert round(df.loc["100 % SARON", "Coût moyen"]) == 132_000
# Fixe 10 ans : 2,1 % pendant 15 ans (renouvelé au même taux) = 252'000
assert round(df.loc["100 % fixe 10 ans", "Coût moyen"]) == 252_000
# Sans variation des taux, le pire et le meilleur cas sont identiques
assert round(df.loc["1/3 de chaque", "Coût si ça tourne mal"]) == round(df.loc["1/3 de chaque", "Coût si ça tourne bien"])

print("Tests du mix OK ✅")
