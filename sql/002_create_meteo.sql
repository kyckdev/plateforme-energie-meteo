-- Table qui reçoit la météo horaire, une heure par ligne et par région
CREATE TABLE IF NOT EXISTS meteo_horaire (
    region            TEXT        NOT NULL,
    date_heure        TIMESTAMPTZ NOT NULL,
    temperature_c     REAL,
    vent_kmh          REAL,
    rayonnement_wm2   REAL,
    collecte_le       TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (region, date_heure)
);