from capacite import capacite_financiere

# Cas 1 : le ménage passe
r = capacite_financiere(prix=1_000_000, fonds_propres=200_000, revenu_brut=180_000, age=40)
assert round(r["amortissement"]) == 8_889, r
assert round(r["charges"]) == 58_889, r
assert r["accepte"], r

# Cas 2 : même bien, revenu trop faible
r = capacite_financiere(prix=1_000_000, fonds_propres=200_000, revenu_brut=150_000, age=40)
assert not r["accepte"], r

# Cas 3 : même revenu qu'au cas 1, mais à 55 ans → 10 ans pour amortir
r = capacite_financiere(prix=1_000_000, fonds_propres=200_000, revenu_brut=180_000, age=55)
assert round(r["amortissement"]) == 13_333, r
assert not r["accepte"], r

# Cas 4 : beaucoup de fonds propres → pas de 2e hypothèque
r = capacite_financiere(prix=1_000_000, fonds_propres=400_000, revenu_brut=125_000, age=40)
assert r["amortissement"] == 0, r
assert r["accepte"], r

# Cas 5 : seulement 15 % de fonds propres
r = capacite_financiere(prix=1_000_000, fonds_propres=150_000, revenu_brut=300_000, age=40)
assert not r["fonds_propres_ok"], r
assert not r["accepte"], r

# Cas 6 : 20 % au total, mais 150'000 viennent du 2e pilier → seulement 5 % de durs
r = capacite_financiere(prix=1_000_000, fonds_propres=200_000, revenu_brut=180_000, age=40, dont_2e_pilier=150_000)
assert not r["accepte"], r

# Cas 7 : 100'000 du 2e pilier → 10 % de durs, c'est accepté
r = capacite_financiere(prix=1_000_000, fonds_propres=200_000, revenu_brut=180_000, age=40, dont_2e_pilier=100_000)
assert r["accepte"], r

print("Tous les tests passent ✅")
