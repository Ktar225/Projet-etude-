"""Flows Prefect de l'axe 1 et point d'entrée en ligne de commande.

python -m pipelines.flows ingest-saison   # S1 (prélèvements) puis S4 (profils)
python -m pipelines.flows ingest-jour     # S2 (météo) + S3 (Hub'Eau)
python -m pipelines.flows transform       # Bronze → Silver → Gold + contrôles qualité
python -m pipelines.flows backfill        # tout, historique complet
python -m pipelines.flows serve           # planifie les flows (worker Docker)
"""

from __future__ import annotations

import argparse
import logging
from datetime import date, timedelta

from prefect import flow, task

from pipelines.config import Config, get_config, normaliser_departement
from pipelines.ingestion import hubeau, meteo, sante, scraping
from pipelines.quality import checks
from pipelines.storage import derniers_fichiers_bronze, ecrire_table, lire_table
from pipelines.transform import gold, silver

log = logging.getLogger(__name__)


# --------------------------------------------------------------------------- ingestion


@task(retries=2, retry_delay_seconds=60)
def t_sante(cfg: Config):
    return sante.ingerer(cfg)


@task(retries=2, retry_delay_seconds=60)
def t_meteo(cfg: Config):
    return meteo.ingerer(cfg)


@task(retries=2, retry_delay_seconds=60)
def t_hubeau(cfg: Config, debut: date | None = None):
    return hubeau.ingerer(cfg, debut=debut)


@task
def t_profils(cfg: Config):
    return scraping.ingerer(cfg, lire_table(cfg, "silver", "site_baignade"))


@flow(name="ingest_seasonal")
def ingest_seasonal(avec_profils: bool = True):
    cfg = get_config()
    t_sante(cfg)
    if avec_profils:
        transform_silver_sites(cfg)
        t_profils(cfg)


@flow(name="ingest_daily")
def ingest_daily(backfill: bool = False):
    cfg = get_config()
    t_meteo(cfg)
    # En routine, on ne redemande à Hub'Eau que les 10 derniers jours
    t_hubeau(cfg, debut=None if backfill else date.today() - timedelta(days=10))


# --------------------------------------------------------------------------- transformation


def fichiers(cfg: Config, source: str, motif: str):
    return derniers_fichiers_bronze(cfg, source, motif)


def transform_silver_sites(cfg: Config):
    sites = silver.silver_sites(
        fichiers(cfg, "sante", "sites_*.csv"), fichiers(cfg, "sante", "caracteristiques_*.csv")
    )
    ecrire_table(cfg, sites, "silver", "site_baignade")
    return sites


@flow(name="transform")
def transform():
    cfg = get_config()
    prel = silver.appliquer_correspondance(
        silver.silver_prelevements(fichiers(cfg, "sante", "resultats_*.csv")),
        silver.correspondance_codes(fichiers(cfg, "sante", "sites_*.csv")),
    )
    sites = transform_silver_sites(cfg)
    st_meteo, meteo_jour = silver.silver_meteo(fichiers(cfg, "meteo", "*.csv.gz"))
    st_hydro, hydro_jour = silver.silver_hydro(
        fichiers(cfg, "hydro", "stations_*.json"), fichiers(cfg, "hydro", "debits_*.json")
    )
    if cfg.departements:
        deps = set(cfg.departements)
        sites_demo = sites[sites["departement"].map(normaliser_departement).isin(deps)]
    else:
        sites_demo = sites

    resultats = checks.controler_silver(prel, sites, meteo_jour, hydro_jour)
    for df, table in (
        (prel, "prelevement"),
        (st_meteo, "station_meteo"),
        (meteo_jour, "meteo_jour"),
        (st_hydro, "station_hydro"),
        (hydro_jour, "hydro_jour"),
    ):
        ecrire_table(cfg, df, "silver", table)

    rattachement = gold.rattacher_stations(
        sites_demo,
        gold.stations_avec_pluie(st_meteo, meteo_jour),
        st_hydro,
        cfg.distance_max_meteo_km,
        cfg.distance_max_hydro_km,
    )
    prel_demo = prel[prel["site_id"].isin(sites_demo["site_id"])]
    var_meteo, var_hydro = gold.variables_meteo(meteo_jour), gold.variables_hydro(hydro_jour)
    feat_prel = gold.features_prelevement(prel_demo, sites_demo, rattachement, var_meteo, var_hydro)
    feat_jour = gold.features_site_jour(
        sites_demo,
        rattachement,
        var_meteo,
        var_hydro,
        feat_prel,
        f"{min(cfg.saisons)}-01-01",
        date.today().isoformat(),
    )
    resultats += checks.controler_gold(rattachement, feat_prel)
    ecrire_table(cfg, rattachement, "gold", "site_station")
    ecrire_table(cfg, feat_prel, "gold", "features_prelevement")
    ecrire_table(cfg, feat_jour, "gold", "features_site_jour")
    chemin = checks.rapport(resultats, cfg.data_dir / "qualite")
    log.info("Rapport qualité : %s", chemin)


@flow(name="backfill")
def backfill():
    ingest_seasonal(avec_profils=False)
    ingest_daily(backfill=True)
    transform()


def serve():
    from prefect import serve as prefect_serve

    prefect_serve(
        ingest_daily.to_deployment("ingest-daily", cron="0 6 * * *"),
        ingest_seasonal.to_deployment("ingest-seasonal", cron="0 5 * * 1"),
        transform.to_deployment("transform", cron="30 7 * * *"),
        backfill.to_deployment("backfill"),
    )


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
    actions = {
        "ingest-saison": ingest_seasonal,
        "ingest-jour": ingest_daily,
        "transform": transform,
        "backfill": backfill,
        "serve": serve,
    }
    parser = argparse.ArgumentParser(description="Pipelines de données – axe 1")
    parser.add_argument("action", choices=actions)
    actions[parser.parse_args().action]()


if __name__ == "__main__":
    main()
