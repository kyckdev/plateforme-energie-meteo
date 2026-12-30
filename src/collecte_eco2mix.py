"""Collecte une journée de données éCO2mix pour les 12 régions et l'enregistre dans PostgreSQL."""

from commun import appeler_api, connexion, sauvegarder_brut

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
    reponse = appeler_api(URL, params)
    sauvegarder_brut("eco2mix", jour, region, reponse)
    return reponse["results"]


def lister_regions() -> list[str]:
    """Demande à l'API la liste des régions présentes dans le dataset."""
    params = {
        "select": "libelle_region",
        "group_by": "libelle_region",
        "limit": 100,
    }
    lignes = appeler_api(URL, params)["results"]
    return [ligne["libelle_region"] for ligne in lignes]


def enregistrer(region: str, lignes: list[dict]) -> int:
    """Insère ou met à jour les mesures dans mesures_eco2mix et renvoie le nombre de lignes envoyées."""
    requete = """
        INSERT INTO mesures_eco2mix
            (region, date_heure, consommation, eolien, solaire, hydraulique, thermique, bioenergies)
        VALUES
            (%(region)s, %(date_heure)s, %(consommation)s, %(eolien)s,
             %(solaire)s, %(hydraulique)s, %(thermique)s, %(bioenergies)s)
        ON CONFLICT (region, date_heure) DO UPDATE SET
            consommation = EXCLUDED.consommation,
            eolien       = EXCLUDED.eolien,
            solaire      = EXCLUDED.solaire,
            hydraulique  = EXCLUDED.hydraulique,
            thermique    = EXCLUDED.thermique,
            bioenergies  = EXCLUDED.bioenergies,
            collecte_le  = now()
    """
    donnees = [{**ligne, "region": region} for ligne in lignes]
    with connexion() as conn:
        with conn.cursor() as cur:
            cur.executemany(requete, donnees)
    return len(donnees)


if __name__ == "__main__":
    regions = lister_regions()
    print(f"{len(regions)} régions trouvées : {regions}")

    total = 0
    for region in regions:
        lignes = recuperer_journee(region, "2026-12-22", "2026-12-23")
        nombre = enregistrer(region, lignes)
        print(f"{region} : {nombre} lignes")
        total += nombre

    print(f"Total enregistré : {total}")