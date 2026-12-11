from cout import comparer

df = comparer(
    prix=1_000_000,
    fonds_propres=200_000,
    revenu_brut=180_000,
    age=40,
    loyer_mensuel=3_000,
)
print(df.round(0).to_string(index=False))

fin = df.iloc[-1]
ecart = fin["patrimoine_acheteur"] - fin["patrimoine_locataire"]
gagnant = "l'achat" if ecart > 0 else "la location"
print(f"\nAprès {int(fin['annee'])} ans, {gagnant} est gagnant de {abs(ecart):,.0f} CHF")