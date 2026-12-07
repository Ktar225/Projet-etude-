"""Contrôles qualité simples, sans dépendance supplémentaire.

Chaque contrôle renvoie un `Resultat`. Un contrôle « bloquant » en échec arrête le
pipeline ; les autres sont signalés dans le rapport (data/qualite/rapport_<date>.json).
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path

import pandas as pd


@dataclass
class Resultat:
    controle: str
    table: str
    valeur: float
    seuil: float
    ok: bool
    bloquant: bool = False


class QualiteBloquante(Exception):
    pass


def taux_manquants(df: pd.DataFrame, table: str, colonnes: list[str], seuil=0.10):
    return [
        Resultat(
            f"manquants:{c}",
            table,
            float(df[c].isna().mean()),
            seuil,
            bool(df[c].isna().mean() <= seuil),
        )
        for c in colonnes
    ]


def doublons(df: pd.DataFrame, table: str, cle: list[str]) -> Resultat:
    n = int(df.duplicated(cle).sum())
    return Resultat(f"doublons:{'+'.join(cle)}", table, n, 0, n == 0, bloquant=True)


def hors_plage(df: pd.DataFrame, table: str, col: str, mini=None, maxi=None) -> Resultat:
    s = df[col].dropna()
    masque = pd.Series(False, index=s.index)
    if mini is not None:
        masque |= s < mini
    if maxi is not None:
        masque |= s > maxi
    n = int(masque.sum())
    return Resultat(f"hors_plage:{col}", table, n, 0, n == 0)


def controler_silver(prel: pd.DataFrame, sites: pd.DataFrame, meteo=None, hydro=None):
    res = [
        doublons(prel, "prelevement", ["prelevement_id"]),
        doublons(sites, "site_baignade", ["site_id"]),
        hors_plage(prel, "prelevement", "e_coli", mini=0),
        hors_plage(prel, "prelevement", "enterocoques", mini=0),
        # Coordonnées plausibles (métropole et outre-mer, Pacifique compris)
        hors_plage(sites, "site_baignade", "latitude", mini=-50, maxi=52),
        hors_plage(sites, "site_baignade", "longitude", mini=-180, maxi=180),
        *taux_manquants(sites, "site_baignade", ["type_eau", "latitude", "longitude"]),
    ]
    sans_site = float((~prel["site_id"].isin(sites["site_id"])).mean())
    res.append(
        Resultat("prelevements_sans_site", "prelevement", sans_site, 0.05, sans_site <= 0.05)
    )
    if meteo is not None:
        res += [
            doublons(meteo, "meteo_jour", ["station_id", "date"]),
            hors_plage(meteo, "meteo_jour", "pluie_mm", mini=0, maxi=500),
            hors_plage(meteo, "meteo_jour", "temp_max", mini=-30, maxi=50),
        ]
    if hydro is not None:
        res += [
            doublons(hydro, "hydro_jour", ["station_hydro_id", "date"]),
            hors_plage(hydro, "hydro_jour", "debit_m3s", mini=0),
        ]
    return res


def controler_gold(rattachement: pd.DataFrame, ml: pd.DataFrame):
    vide = Resultat(
        "table_non_vide", "features_prelevement", len(ml), 1, len(ml) > 0, bloquant=True
    )
    if ml.empty or rattachement.empty:
        # Typiquement : aucun site ne correspond à DEPARTEMENTS
        return [vide]
    sans_meteo = float(rattachement["station_id"].isna().mean())
    return [
        vide,
        Resultat("sites_sans_station_meteo", "site_station", sans_meteo, 0.05, sans_meteo <= 0.05),
        doublons(ml, "features_prelevement", ["prelevement_id"]),
        *taux_manquants(ml, "features_prelevement", ["pluie_72h"], seuil=0.10),
    ]


def rapport(resultats: list[Resultat], dossier: Path) -> Path:
    dossier.mkdir(parents=True, exist_ok=True)
    chemin = dossier / f"rapport_{date.today().isoformat()}.json"
    chemin.write_text(
        json.dumps([asdict(r) for r in resultats], ensure_ascii=False, indent=2, default=float),
        encoding="utf-8",
    )
    bloquants = [r for r in resultats if r.bloquant and not r.ok]
    if bloquants:
        raise QualiteBloquante(", ".join(f"{r.table}:{r.controle}={r.valeur}" for r in bloquants))
    return chemin
