"""Lecture et écriture des couches.

- Bronze : fichiers bruts tels que téléchargés, rangés par source et date d'ingestion
  (data/bronze/<source>/<AAAA-MM-JJ>/...). Aucune transformation.
- Silver et Gold : Parquet dans data/<couche>/<table>.parquet, et copie dans Postgres
  (schémas silver.* et gold.*) quand POSTGRES_URL est renseignée.
"""

from __future__ import annotations

import json
import logging
from datetime import UTC, date, datetime
from pathlib import Path

import pandas as pd

from pipelines.config import Config

log = logging.getLogger(__name__)


def dossier_bronze(cfg: Config, source: str, jour: date | None = None) -> Path:
    jour = jour or date.today()
    return cfg.dossier("bronze", f"{source}/{jour.isoformat()}")


def ecrire_bronze(cfg: Config, source: str, nom: str, contenu: bytes, meta: dict) -> Path:
    """Écrit un fichier brut et son fichier de métadonnées (URL, horodatage d'ingestion)."""
    chemin = dossier_bronze(cfg, source) / nom
    chemin.write_bytes(contenu)
    meta = {**meta, "ingere_le": datetime.now(UTC).isoformat(), "octets": len(contenu)}
    chemin.with_name(chemin.name + ".meta.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    log.info("Bronze %s/%s (%d octets)", source, nom, len(contenu))
    return chemin


def derniers_fichiers_bronze(cfg: Config, source: str, motif: str = "*") -> list[Path]:
    """Fichiers de la dernière ingestion d'une source (hors métadonnées)."""
    racine = cfg.data_dir / "bronze" / source
    if not racine.exists():
        return []
    jours = sorted(p for p in racine.iterdir() if p.is_dir())
    if not jours:
        return []
    return sorted(p for p in jours[-1].glob(motif) if not p.name.endswith(".meta.json"))


def ecrire_table(cfg: Config, df: pd.DataFrame, couche: str, table: str) -> Path:
    chemin = cfg.dossier(couche) / f"{table}.parquet"
    df.to_parquet(chemin, index=False)
    log.info("%s.%s : %d lignes", couche, table, len(df))
    if cfg.postgres_url:
        from sqlalchemy import create_engine

        moteur = create_engine(cfg.postgres_url)
        with moteur.begin() as cnx:
            df.to_sql(table, cnx, schema=couche, if_exists="replace", index=False, chunksize=10_000)
    return chemin


def lire_table(cfg: Config, couche: str, table: str) -> pd.DataFrame:
    return pd.read_parquet(cfg.data_dir / couche / f"{table}.parquet")
