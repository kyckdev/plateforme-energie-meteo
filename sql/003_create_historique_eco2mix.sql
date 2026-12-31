-- Historique d'éCO2mix : une ligne par demi-heure et par région
CREATE TABLE IF NOT EXISTS historique_eco2mix (
    region        TEXT        NOT NULL,
    date_heure    TIMESTAMPTZ NOT NULL,
    consommation  INTEGER,
    eolien        INTEGER,
    solaire       INTEGER,
    hydraulique   INTEGER,
    thermique     INTEGER,
    bioenergies   INTEGER,
    collecte_le   TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (region, date_heure)
);