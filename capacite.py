TAUX_THEORIQUE = 0.05
TAUX_ENTRETIEN = 0.01
AGE_RETRAITE = 65
DUREE_AMORTISSEMENT_MAX = 15


def capacite_financiere(prix, fonds_propres, revenu_brut, age, dont_2e_pilier=0):
    """Calcule si la banque accepte le financement (regle du tiers)."""
    pret = prix - fonds_propres
    interets = pret * TAUX_THEORIQUE
    entretien = prix * TAUX_ENTRETIEN

    # Amortissement : seule la part au-dela des 2/3 du prix est remboursée
    deuxieme_hypotheque = max(0, pret - prix * 2 / 3)
    duree = max(1, min(DUREE_AMORTISSEMENT_MAX, AGE_RETRAITE - age))
    amortissement = deuxieme_hypotheque / duree

    charges = interets + entretien + amortissement
    ratio = charges / revenu_brut
    fonds_propres_durs = fonds_propres - dont_2e_pilier
    fonds_propres_ok = (
        fonds_propres >= 0.20 * prix
        and fonds_propres_durs >= 0.10 * prix
    )

    return {
        "pret": pret,
        "interets": interets,
        "entretien": entretien,
        "amortissement": amortissement,
        "charges": charges,
        "ratio": ratio,
        "fonds_propres_ok": fonds_propres_ok,
        "accepte": ratio <= 1 / 3 and fonds_propres_ok,
    }

        