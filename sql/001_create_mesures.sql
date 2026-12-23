-- Table qui reçoit les mesures éCO2mix, un quart d'heure par ligne et par région
CREATE TABLE IF NOT EXISTS mesures_eco2mix (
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