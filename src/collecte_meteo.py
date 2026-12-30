"""Collecte la météo horaire des 12 régions depuis Open-Meteo et l'enregistre dans PostgreSQL."""

from commun import appeler_api, connexion, sauvegarder_brut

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
    reponse = appeler_api(URL_METEO, params)
    sauvegarder_brut("meteo", jour, region, reponse)
    horaire = reponse["hourly"]

    # Transforme les colonnes (une liste par mesure) en lignes (un dictionnaire par heure)
    return [
        {
            "region": region,
            "date_heure": f"{heure}+00:00",
            "temperature_c": temperature,
            "vent_kmh": vent,
            "rayonnement_wm2": rayonnement,
        }
        for heure, temperature, vent, rayonnement in zip(
            horaire["time"],
            horaire["temperature_2m"],
            horaire["wind_speed_10m"],
            horaire["shortwave_radiation"],
        )
    ]


def enregistrer(lignes: list[dict]) -> int:
    """Insère ou met à jour la météo dans meteo_horaire et renvoie le nombre de lignes envoyées."""
    requete = """
        INSERT INTO meteo_horaire
            (region, date_heure, temperature_c, vent_kmh, rayonnement_wm2)
        VALUES
            (%(region)s, %(date_heure)s, %(temperature_c)s, %(vent_kmh)s, %(rayonnement_wm2)s)
        ON CONFLICT (region, date_heure) DO UPDATE SET
            temperature_c   = EXCLUDED.temperature_c,
            vent_kmh        = EXCLUDED.vent_kmh,
            rayonnement_wm2 = EXCLUDED.rayonnement_wm2,
            collecte_le     = now()
    """
    with connexion() as conn:
        with conn.cursor() as cur:
            cur.executemany(requete, lignes)
    return len(lignes)


if __name__ == "__main__":
    total = 0
    for region in VILLES:
        lignes = recuperer_meteo(region, "2026-12-22")
        nombre = enregistrer(lignes)
        print(f"{region} ({VILLES[region][0]}) : {nombre} lignes")
        total += nombre

    print(f"Total enregistré : {total}")