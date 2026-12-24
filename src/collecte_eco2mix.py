"""Collecte une journée de données éCO2mix pour une région et l'enregistre dans PostgreSQL."""

import os
import time
import psycopg
import requests
from dotenv import load_dotenv

# Lit le fichier .env et place ses réglages dans les variables d'environnement
load_dotenv()

# Adresse de l'API : le dataset éCO2mix régional en temps réel
URL = "https://odre.opendatasoft.com/api/explore/v2.1/catalog/datasets/eco2mix-regional-tr/records"
# Codes de réponse qui signalent un problème passager du serveur
ERREURS_TEMPORAIRES = {429, 500, 502, 503, 504}


def appeler_api(params: dict, tentatives: int = 3) -> list[dict]:
    """Appelle l'API et réessaie en cas d'erreur temporaire, en attendant de plus en plus longtemps."""
    for tentative in range(1, tentatives + 1):
        try:
            reponse = requests.get(URL, params=params, timeout=30)
        except (requests.ConnectionError, requests.Timeout) as erreur:
            probleme = f"connexion impossible ({type(erreur).__name__})"
        else:
            if reponse.status_code not in ERREURS_TEMPORAIRES:
                reponse.raise_for_status()
                return reponse.json()["results"]
            probleme = f"erreur temporaire {reponse.status_code}"

        if tentative == tentatives:
            raise RuntimeError(f"Échec après {tentatives} tentatives : {probleme}")
        attente = 2**tentative
        print(f"Tentative {tentative} échouée : {probleme}. Nouvel essai dans {attente} s.")
        time.sleep(attente)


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
    return appeler_api(params)
def lister_regions() -> list[str]:
    """Demande à l'API la liste des régions présentes dans le dataset."""
    params = {
        "select": "libelle_region",
        "group_by": "libelle_region",
        "limit": 100,
    }
    lignes = appeler_api(params)
    return [ligne["libelle_region"] for ligne in lignes]

def connexion() -> psycopg.Connection:
    """Ouvre une connexion à la base PostgreSQL du projet."""
    return psycopg.connect(
        host="localhost",
        port=5432,
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
    )


def enregistrer(region: str, lignes: list[dict]) -> int:
    """Insère les mesures dans la table mesures_eco2mix et renvoie le nombre de lignes envoyées."""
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