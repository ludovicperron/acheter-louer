from cout import effet_fiscal

# 2027, système actuel : valeur locative 25'200 − intérêts 14'400 − entretien 10'000 = 800 de revenu en plus
impot = effet_fiscal(2027, 1, 36_000, 14_400, 10_000, 0.25, 0.70, True, True)
assert round(impot) == 200, impot

# 2029, 3e année, primo-accédant en couple : plafond 10'000 − 20 % = 8'000 déduits
impot = effet_fiscal(2029, 3, 36_000, 14_080, 10_000, 0.25, 0.70, True, True)
assert round(impot) == -2_000, impot

# 2029, pas un premier logement : aucun effet
assert effet_fiscal(2029, 3, 36_000, 14_080, 10_000, 0.25, 0.70, False, True) == 0

# 11e année après l'achat : la déduction primo-accédant est terminée
assert effet_fiscal(2037, 11, 36_000, 14_080, 10_000, 0.25, 0.70, True, True) == 0

print("Tests fiscaux OK ✅")