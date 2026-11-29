"""Règles métier du catalogue de formations (fil rouge des TP)."""

FORMATIONS = [
    {"code": "MG708", "titre": "DevOps : démarche et outils", "prix": 1890},
    {"code": "DOC01", "titre": "Docker : les fondamentaux", "prix": 1490},
    {"code": "ANS01", "titre": "Ansible : automatiser l'exploitation", "prix": 1690},
]

SEUIL_GROUPE = 3      # remise à partir de 3 participants
REMISE_GROUPE = 15    # pourcentage de remise de groupe


def trouver(code, formations=FORMATIONS):
    """Renvoie la formation correspondant au code, ou None."""
    for f in formations:
        if f["code"] == code:
            return f
    return None


def prix_total(prix_unitaire, participants):
    """Prix total d'une inscription, avec remise de groupe."""
    if prix_unitaire < 0:
        raise ValueError("Le prix unitaire doit être positif")
    if participants < 1:
        raise ValueError("Il faut au moins un participant")
    total = prix_unitaire * participants
    if participants >= SEUIL_GROUPE:
        total = total * (100 - REMISE_GROUPE) / 100
    return round(total, 2)
