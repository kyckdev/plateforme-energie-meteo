"""Fonctions partagées par les scripts de collecte : appels d'API et connexion à la base."""

import os
import time
import json
from pathlib import Path

import psycopg
import requests
from dotenv import load_dotenv

# Lit le fichier .env et place ses réglages dans les variables d'environnement
load_dotenv()

# Codes de réponse qui signalent un problème passager du serveur
ERREURS_TEMPORAIRES = {429, 500, 502, 503, 504}


def appeler_api(url: str, params: dict, tentatives: int = 3) -> dict:
    """Appelle une API et réessaie en cas d'erreur temporaire. Renvoie la réponse JSON complète."""
    for tentative in range(1, tentatives + 1):
        try:
            reponse = requests.get(url, params=params, timeout=30)
        except (requests.ConnectionError, requests.Timeout) as erreur:
            probleme = f"connexion impossible ({type(erreur).__name__})"
        else:
            if reponse.status_code not in ERREURS_TEMPORAIRES:
                reponse.raise_for_status()
                return reponse.json()
            probleme = f"erreur temporaire {reponse.status_code}"

        if tentative == tentatives:
            raise RuntimeError(f"Échec après {tentatives} tentatives : {probleme}")
        attente = 2**tentative
        print(f"Tentative {tentative} échouée : {probleme}. Nouvel essai dans {attente} s.")
        time.sleep(attente)


def connexion() -> psycopg.Connection:
    """Ouvre une connexion à la base PostgreSQL du projet."""
    return psycopg.connect(
        host="localhost",
        port=5432,
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
    )
# Dossier où l'on garde une copie exacte de chaque réponse d'API
DOSSIER_BRUT = Path("data/raw")


def sauvegarder_brut(source: str, jour: str, nom: str, contenu: dict) -> Path:
    """Enregistre la réponse d'une API telle quelle, dans data/raw/<source>/<jour>/<nom>.json."""
    dossier = DOSSIER_BRUT / source / jour
    dossier.mkdir(parents=True, exist_ok=True)
    chemin = dossier / f"{nom}.json"
    chemin.write_text(json.dumps(contenu, ensure_ascii=False, indent=2), encoding="utf-8")
    return chemin