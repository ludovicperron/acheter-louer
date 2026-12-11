import io

import pandas as pd
import requests

# Taux moyens publiés par les banques pour les nouvelles hypothèques (cube BNS « zikrepro »)
PRODUITS = {
    "10": "Fixe 10 ans",
    "50": "Fixe 5 ans",
    "SARJ03": "SARON (3 ans)",
}

URL = (
    "https://data.snb.ch/api/cube/zikrepro/data/csv/fr"
    "?fromDate=2008-01&dimSel=D0(M),D1(10,50,SARJ03)"
)


def telecharger_taux_hypo():
    """Télécharge l'historique mensuel des taux hypothécaires depuis la BNS."""
    reponse = requests.get(URL, timeout=30)
    reponse.raise_for_status()

    texte = reponse.content.decode("utf-8-sig")  # retire le caractère invisible du début
    df = pd.read_csv(io.StringIO(texte), sep=";", skiprows=3, dtype={"D1": str})

    df = df.dropna(subset=["Value"])
    df["Date"] = pd.to_datetime(df["Date"])
    df["Produit"] = df["D1"].map(PRODUITS)
    return df[["Date", "Produit", "Value"]]


if __name__ == "__main__":
    taux = telecharger_taux_hypo()
    print(taux.groupby("Produit").tail(1).to_string(index=False))