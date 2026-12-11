import numpy as np
import plotly.express as px
import streamlit as st

from capacite import capacite_financiere
from cout import comparer
from simulation import simuler
from taux_bns import telecharger_taux_hypo
from mix_hypo import comparer_mix

st.set_page_config(page_title="Acheter ou louer ?", layout="wide")
st.title("Acheter ou louer un bien en Suisse?")
st.caption("Simulateur selon les règles de financement des banques suisses. ")
with st.expander("Comment utiliser ce simulateur", expanded=True):
    st.markdown(
        """
**Ce que fait l'outil, en quatre questions**

1. **La banque accepte-t-elle ?** Elle ne calcule pas avec le taux réel, mais avec un taux
   théorique de 5 %. Elle ajoute 1 % du prix pour l'entretien et l'amortissement de la part
   du prêt au-delà des deux tiers du prix (sur 15 ans au plus, et au plus tard à 65 ans).
   Le total ne doit pas dépasser un tiers du revenu brut. Il faut aussi au moins 20 % de fonds
   propres, dont au moins 10 % du prix hors 2e pilier.
2. **Qu'est-ce qui rapporte le plus si les hypothèses se réalisent ?** On compare ce que
   possèdent l'acheteur et le locataire au fil des années. Le locataire place les fonds propres
   qu'il n'a pas mis dans le bien, et chaque année, celui qui dépense le moins place la différence.
3. **Et si l'avenir est différent ?** On rejoue des centaines de futurs où les taux et les prix
   de l'immobilier varient au hasard, et on compte dans combien de cas l'achat gagne.
4. **Quel mix d'hypothèques choisir ?** On compare le SARON, les taux fixes et des combinaisons
   des deux : coût moyen, et coût si les taux montent.

**Ce que vous devez remplacer** (dans le panneau de gauche)

- **Votre situation** : le prix du bien visé, vos fonds propres, votre revenu, votre âge.
- **Le loyer** : celui d'un logement *comparable* au bien (même taille, même quartier),
  et non votre loyer actuel s'il est très différent.
- **Le taux hypothécaire** : le taux réel proposé par ta banque aujourd'hui.
- **Les frais d'achat** : ils dépendent du canton (droits de mutation, notaire, registre foncier).
- **Les hausses de l'immobilier et des loyers, et le rendement des placements** : ce sont
  des paris sur l'avenir. Testez plusieurs valeurs, surtout pour l'immobilier : c'est
  l'hypothèse qui pèse le plus sur le résultat.

**Les impôts** : l'outil tient compte de la valeur locative jusqu'à fin 2028, puis de sa
suppression dès 2029. Remplace le taux marginal par le tien (calculateur d'impôts de ton canton).

**Ce que l'outil ne prend pas en compte** : l'impôt sur la fortune, l'impôt sur les revenus
des placements du locataire, l'inflation et les frais de vente du bien. Les résultats sont des ordres de grandeur, pas un conseil financier."""
    )

# --- Taux actuels de la BNS (gardés 12 h en mémoire) ---
@st.cache_data(ttl=12 * 60 * 60)
def charger_taux():
    return telecharger_taux_hypo()


try:
    historique_taux = charger_taux()
except Exception:
    historique_taux = None

# --- Curseurs ---
with st.sidebar:
    st.header("Ta situation")
    prix = st.slider("Prix du bien (CHF)", 300_000, 3_000_000, 1_000_000, step=50_000)
    fonds_propres = st.slider("Fonds propres (CHF)", 0, 1_500_000, 200_000, step=10_000)
    # max(..., 10_000) évite un curseur vide quand les fonds propres sont à 0
    dont_2e_pilier = st.slider("dont 2e pilier (CHF)", 0, max(fonds_propres, 10_000), 0, step=10_000)
    dont_2e_pilier = min(dont_2e_pilier, fonds_propres)
    revenu_brut = st.slider("Revenu brut du ménage (CHF/an)", 50_000, 500_000, 180_000, step=5_000)
    age = st.slider("Âge", 20, 70, 40)
    loyer_mensuel = st.slider("Loyer d'un logement équivalent (CHF/mois)", 1_000, 8_000, 3_000, step=100)

    st.header("Hypothèses")
    annees = st.slider("Durée de la comparaison (ans)", 5, 30, 15)
    taux_depart = 1.8  # valeur de secours si la BNS ne répond pas
    if historique_taux is not None:
        produit = st.selectbox("Type d'hypothèque", ["Fixe 10 ans", "Fixe 5 ans", "SARON (3 ans)"])
        dernier = historique_taux[historique_taux["Produit"] == produit].iloc[-1]
        taux_depart = round(min(max(dernier["Value"], 0.5), 7.0), 1)
        st.caption(f"Taux moyen BNS ({dernier['Date']:%m.%Y}) : {dernier['Value']:.2f} %")
    else:
        st.warning("Taux BNS indisponibles : valeur par défaut de 1,8 %.")
    taux_hypo = st.slider("Taux hypothécaire (%)", 0.5, 7.0, taux_depart, step=0.1) / 100
    hausse_immo = st.slider("Hausse de l'immobilier (%/an)", -3.0, 6.0, 2.0, step=0.5) / 100
    hausse_loyer = st.slider("Hausse des loyers (%/an)", 0.0, 4.0, 1.5, step=0.25) / 100
    rendement = st.slider("Rendement des placements (%/an)", 0.0, 8.0, 4.0, step=0.5) / 100
    frais_achat = st.slider("Frais d'achat (% du prix)", 0.0, 6.0, 3.0, step=0.5) / 100


    st.header("Impôts")
    taux_marginal = st.slider(
        "Taux marginal d'imposition (%)", 0, 45, 25,
        help="L'impôt payé sur 100 CHF de revenu en plus. Il dépend du canton, de la commune et du revenu.",
    ) / 100
    annee_achat = st.slider("Année d'achat", 2026, 2035, 2027)
    primo_accedant = st.checkbox("Premier logement", value=True)
    couple = st.checkbox("Couple marié", value=True)
    part_valeur_locative = st.slider(
        "Valeur locative (% du loyer du marché)", 50, 90, 70, step=5,
        help="Seulement jusqu'à fin 2028. Elle varie selon le canton.",
    ) / 100

if historique_taux is not None:
    with st.expander("📈 Historique des taux hypothécaires (BNS)"):
        fig = px.line(
            historique_taux, x="Date", y="Value", color="Produit",
            labels={"Value": "%", "Date": "", "Produit": ""},
        )
        st.plotly_chart(fig, width="stretch")
        st.caption("Source : Banque nationale suisse, taux moyens publiés par les banques pour les nouvelles hypothèques.")

# --- 1. La banque accepte-t-elle ? ---
st.header("1. La banque accepte-t-elle ?")
cap = capacite_financiere(prix, fonds_propres, revenu_brut, age, dont_2e_pilier)

col1, col2, col3 = st.columns(3)
col1.metric("Prêt hypothécaire", f"{cap['pret']:,.0f} CHF")
col2.metric("Charges théoriques", f"{cap['charges']:,.0f} CHF/an")
col3.metric("Part du revenu", f"{cap['ratio']:.1%}", help="Maximum accepté : 33,3 %")

if cap["accepte"]:
    st.success("✅ Financement accepté selon la règle du tiers.")
else:
    if not cap["fonds_propres_ok"]:
        st.error("❌ Fonds propres insuffisants : il faut au moins 20 % du prix, dont 10 % hors 2e pilier.")
    if cap["ratio"] > 1 / 3:
        revenu_minimum = cap["charges"] * 3
        st.error(f"❌ Charges trop élevées : il faudrait un revenu d'au moins {revenu_minimum:,.0f} CHF.")
    st.info("Les sections suivantes restent affichées pour comparaison, mais la banque ne financerait pas cet achat.")

with st.expander("Détail du calcul de la banque"):
    st.write(f"- Intérêts théoriques à 5 % : **{cap['interets']:,.0f} CHF**")
    st.write(f"- Entretien à 1 % du prix : **{cap['entretien']:,.0f} CHF**")
    st.write(f"- Amortissement de la 2e hypothèque : **{cap['amortissement']:,.0f} CHF**")

# Les paramètres communs aux deux calculs suivants
base = dict(
    prix=prix,
    fonds_propres=fonds_propres,
    revenu_brut=revenu_brut,
    age=age,
    loyer_mensuel=loyer_mensuel,
    hausse_loyer=hausse_loyer,
    rendement=rendement,
    frais_achat=frais_achat,
    taux_marginal=taux_marginal,
    annee_achat=annee_achat,
    part_valeur_locative=part_valeur_locative,
    primo_accedant=primo_accedant,
    couple=couple,
)

# --- 2. Scénario unique ---
st.header("2. Patrimoine si les hypothèses se réalisent")
df = comparer(annees=annees, taux_hypo=taux_hypo, hausse_immo=hausse_immo, **base)
fin = df.iloc[-1]
ecart = fin["patrimoine_acheteur"] - fin["patrimoine_locataire"]
gagnant = "L'achat" if ecart > 0 else "La location"
st.metric(f"Après {annees} ans", f"{gagnant} gagne de {abs(ecart):,.0f} CHF")

graphique = df.rename(columns={"patrimoine_acheteur": "Acheteur", "patrimoine_locataire": "Locataire"})
fig = px.line(
    graphique, x="annee", y=["Acheteur", "Locataire"],
    labels={"annee": "Année", "value": "Patrimoine (CHF)", "variable": ""},
)
st.plotly_chart(fig, width="stretch")

# --- 3. Des centaines de futurs possibles ---
with st.expander("🧾 Effet des impôts pour l'acheteur, année par année"):
    tableau = df[["annee", "impots"]].copy()
    tableau["annee"] = tableau["annee"] + annee_achat - 1
    tableau.columns = ["Année", "Impôt en plus (+) ou économisé (−), CHF"]
    st.dataframe(tableau.round(0), hide_index=True)
    st.caption(
        "Jusqu'en 2028, le propriétaire déclare une valeur locative et déduit ses intérêts et son entretien. "
        "Dès 2029, la valeur locative est supprimée et ces déductions aussi, sauf une déduction limitée "
        "des intérêts pendant 10 ans pour un premier logement. "
        "Hypothèse : ces 10 ans comptent depuis l'année d'achat, les modalités de la réforme n'étant pas encore définitives."
    )

st.header("3. Et si l'avenir est différent ?")
col1, col2, col3 = st.columns(3)
n = col1.select_slider("Nombre de scénarios", [100, 250, 500, 1000], value=500)
taux_volatilite = col2.slider("Variation des taux (points/an)", 0.0, 1.0, 0.4, step=0.1) / 100
immo_volatilite = col3.slider("Variation de l'immobilier (points/an)", 0.0, 8.0, 3.0, step=0.5) / 100


@st.cache_data  # évite de relancer la simulation si rien n'a changé
def lancer_simulation(n, annees, taux_depart, taux_volatilite, immo_moyenne, immo_volatilite, base):
    return simuler(
        n=n, annees=annees,
        taux_depart=taux_depart, taux_volatilite=taux_volatilite,
        immo_moyenne=immo_moyenne, immo_volatilite=immo_volatilite,
        **base,
    )


avances, taux = lancer_simulation(n, annees, taux_hypo, taux_volatilite, hausse_immo, immo_volatilite, base)
part_achat = (avances > 0).mean()

col1, col2, col3 = st.columns(3)
col1.metric("L'achat gagne dans", f"{part_achat:.0%} des cas")
col2.metric("Résultat médian pour l'achat", f"{np.median(avances):+,.0f} CHF")
col3.metric("Taux final (8 cas sur 10)", f"{np.percentile(taux[:, -1], 10):.1%} à {np.percentile(taux[:, -1], 90):.1%}")

fig = px.histogram(
    x=avances / 1000, nbins=50,
    labels={"x": "Avance de l'achat (milliers de CHF)"},
)
fig.add_vline(x=0, line_dash="dash", annotation_text="égalité")
fig.update_layout(yaxis_title="Nombre de scénarios")
st.plotly_chart(fig, width="stretch")

# --- 4. Quel mix d'hypothèques ? ---
st.header("4. Quel mix d'hypothèques ?")
st.write(
    "Faut-il tout mettre en SARON, tout en taux fixe, ou découper le prêt en tranches ? "
    "On compare les intérêts payés sur toute la durée, dans les mêmes scénarios de taux qu'à la section 3."
)

# Taux de départ : les derniers taux BNS, ou des valeurs de secours
taux_actuels = {"SARON (3 ans)": 1.1, "Fixe 5 ans": 1.9, "Fixe 10 ans": 2.1}
if historique_taux is not None:
    for produit in taux_actuels:
        taux_actuels[produit] = historique_taux[historique_taux["Produit"] == produit].iloc[-1]["Value"]

mix = comparer_mix(
    montant=cap["pret"],
    annees=annees,
    saron_depart=taux_actuels["SARON (3 ans)"] / 100,
    fixe5_depart=taux_actuels["Fixe 5 ans"] / 100,
    fixe10_depart=taux_actuels["Fixe 10 ans"] / 100,
    volatilite=taux_volatilite,
    n=n,
)

fig = px.scatter(
    mix, x="Coût moyen", y="Coût si ça tourne mal", text="Stratégie",
    labels={"Coût moyen": "Coût moyen des intérêts (CHF)", "Coût si ça tourne mal": "Coût dans les 10 % pires scénarios (CHF)"},
)
fig.update_traces(textposition="top center", marker_size=12)
st.plotly_chart(fig, width="stretch")
st.caption("En bas à gauche : moins cher et moins risqué. Plus un point est haut, plus la facture peut grimper si les taux montent.")

st.dataframe(
    mix.style.format({col: "{:,.0f} CHF" for col in mix.columns if col != "Stratégie"}),
    hide_index=True,
)
st.caption(
    f"Taux de départ : SARON {taux_actuels['SARON (3 ans)']:.2f} %, fixe 5 ans {taux_actuels['Fixe 5 ans']:.2f} %, "
    f"fixe 10 ans {taux_actuels['Fixe 10 ans']:.2f} %. À chaque échéance, un taux fixe est renouvelé au SARON du moment "
    "plus la même prime qu'aujourd'hui. Les taux évoluent au hasard, sans tendance à la hausse ni à la baisse, "
    "entre 0,5 % et 7 %. L'amortissement n'est pas pris en compte ici."

)