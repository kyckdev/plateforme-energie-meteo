"""Collecte la météo horaire d'une région depuis l'API historique d'Open-Meteo."""

import requests

URL_METEO = "https://archive-api.open-meteo.com/v1/archive"

# Point représentatif de chaque région : sa capitale (ville, latitude, longitude)
VILLES = {
    "Auvergne-Rhône-Alpes": ("Lyon", 45.76, 4.84),
    "Bourgogne-Franche-Comté": ("Dijon", 47.32, 5.04),
    "Bretagne": ("Rennes", 48.11, -1.68),
    "Centre-Val de Loire": ("Orléans", 47.90, 1.90),
    "Grand Est": ("Strasbourg", 48.57, 7.75),
    "Hauts-de-France": ("Lille", 50.63, 3.06),
    "Normandie": ("Rouen", 49.44, 1.10),
    "Nouvelle-Aquitaine": ("Bordeaux", 44.84, -0.58),
    "Occitanie": ("Toulouse", 43.60, 1.44),
    "Pays de la Loire": ("Nantes", 47.22, -1.55),
    "Provence-Alpes-Côte d'Azur": ("Marseille", 43.30, 5.37),
    "Île-de-France": ("Paris", 48.86, 2.35),
}


def recuperer_meteo(region: str, jour: str) -> list[dict]:
    """Renvoie la météo heure par heure d'une région pour un jour donné (heures en UTC)."""
    ville, latitude, longitude = VILLES[region]
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": jour,
        "end_date": jour,
        "hourly": "temperature_2m,wind_speed_10m,shortwave_radiation",
        "timezone": "UTC",
    }
    reponse = requests.get(URL_METEO, params=params, timeout=30)
    reponse.raise_for_status()
    horaire = reponse.json()["hourly"]

    # Transforme les colonnes (une liste par mesure) en lignes (un dictionnaire par heure)
    return [
        {
            "date_heure": f"{heure}+00:00",
            "temperature": temperature,
            "vent": vent,
            "rayonnement": rayonnement,
        }
        for heure, temperature, vent, rayonnement in zip(
            horaire["time"],
            horaire["temperature_2m"],
            horaire["wind_speed_10m"],
            horaire["shortwave_radiation"],
        )
    ]


if __name__ == "__main__":
    lignes = recuperer_meteo("Bretagne", "2026-12-15")
    print(f"Nombre de lignes : {len(lignes)}")
    for ligne in lignes[:3]:
        print(ligne)