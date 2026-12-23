"""Collecte une journée de données éCO2mix pour une région."""

import requests

# Adresse de l'API : le dataset éCO2mix régional en temps réel
URL = "https://odre.opendatasoft.com/api/explore/v2.1/catalog/datasets/eco2mix-regional-tr/records"


def recuperer_journee(region: str, jour: str, lendemain: str) -> list[dict]:
    """Renvoie les mesures d'une région entre minuit du jour et minuit du lendemain (UTC)."""
    params = {
        "select": "date_heure,consommation,eolien,solaire,hydraulique,thermique,bioenergies",
        "where": (
            f'libelle_region="{region}" '
            f"and date_heure >= date'{jour}' and date_heure < date'{lendemain}' "
            "and consommation is not null"
        ),
        "order_by": "date_heure",
        "limit": 100,
    }
    reponse = requests.get(URL, params=params, timeout=30)
    reponse.raise_for_status()
    return reponse.json()["results"]


if __name__ == "__main__":
    lignes = recuperer_journee("Bretagne", "2026-12-22", "2026-12-23")
    print(f"Nombre de lignes reçues : {len(lignes)}")
    print("Première ligne :", lignes[0])
    print("Dernière ligne :", lignes[-1])