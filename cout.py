import pandas as pd

from capacite import capacite_financiere

def valeur_annee(parametre, annee):
    """Accepte un nombre fixe, ou une liste avec une valeur par année."""
    if isinstance(parametre, (int, float)):
        return parametre
    return parametre[annee - 1]

ANNEE_REFORME = 2029  # fin de la valeur locative


def effet_fiscal(annee_civile, annees_depuis_achat, loyer_marche, interets, entretien,
                 taux_marginal, part_valeur_locative, primo_accedant, couple):
    """Impôt en plus (positif) ou économisé (négatif) par l'acheteur, par rapport au locataire."""
    if annee_civile < ANNEE_REFORME:
        # Système actuel : on déclare une valeur locative, on déduit intérêts et entretien
        valeur_locative = loyer_marche * part_valeur_locative
        revenu_en_plus = valeur_locative - interets - entretien
        return revenu_en_plus * taux_marginal

    # Dès 2029 : plus de valeur locative, plus de déductions...
    if not primo_accedant or annees_depuis_achat > 10:
        return 0.0
    # ... sauf pour un premier logement : plafond qui baisse de 10 % par an pendant 10 ans
    plafond_initial = 10_000 if couple else 5_000
    plafond = plafond_initial * (1 - 0.10 * (annees_depuis_achat - 1))
    return -min(interets, plafond) * taux_marginal

def comparer(
    prix,
    fonds_propres,
    revenu_brut,
    age,
    loyer_mensuel,
    annees=15,
    taux_hypo=0.018,
    hausse_loyer=0.015,
    hausse_immo=0.02,
    rendement=0.04,
    frais_achat=0.03,
    taux_entretien=0.01,
    taux_marginal=0.0,
    annee_achat=2027,
    part_valeur_locative=0.70,
    primo_accedant=True,
    couple=True,
):

    """Compare, année après année, le patrimoine d'un acheteur et d'un locataire."""
    cap = capacite_financiere(prix, fonds_propres, revenu_brut, age)
    dette = cap["pret"]
    amortissement_annuel = cap["amortissement"]
    plancher = prix * 2 / 3  # on n'amortit plus une fois la dette sous les 2/3

    valeur_bien = prix
    loyer = loyer_mensuel * 12

    # Le locataire place l'argent que l'acheteur a mis dans le bien
    placement_locataire = fonds_propres + prix * frais_achat
    placement_acheteur = 0

    lignes = []
    for annee in range(1, annees + 1):
        # 1. Ce que chacun paie cette année
        amortissement = min(amortissement_annuel, max(0, dette - plancher))
        interets = dette * valeur_annee(taux_hypo, annee)
        entretien = prix * taux_entretien
        impots = effet_fiscal(
            annee_achat + annee - 1, annee, loyer, interets, entretien,
            taux_marginal, part_valeur_locative, primo_accedant, couple,
        )
        cout_achat = interets + entretien + amortissement + impots

        # 2. Les placements rapportent
        placement_locataire *= 1 + rendement
        placement_acheteur *= 1 + rendement

        # 3. Celui qui dépense le moins place la différence
        ecart = cout_achat - loyer
        if ecart > 0:
            placement_locataire += ecart
        else:
            placement_acheteur += -ecart

        # 4. La dette baisse, le bien prend de la valeur
        dette -= amortissement
        valeur_bien *= 1 + valeur_annee(hausse_immo, annee)

        lignes.append({
            "annee": annee,
            "cout_achat": cout_achat,
            "impots": impots,
            "loyer": loyer,
            "patrimoine_acheteur": valeur_bien - dette + placement_acheteur,
            "patrimoine_locataire": placement_locataire,
        })

        loyer *= 1 + hausse_loyer  # le loyer augmente pour l'année suivante

    return pd.DataFrame(lignes)
