"""Silver → Gold : rattachement site ↔ stations, variables explicatives, cible, schéma en étoile.

Règles (livrable 04, §6) :
- T3 : chaque site est rattaché à la station météo la plus proche (≤ 20 km) et, pour
  les eaux douces, à la station hydrométrique la plus proche (≤ 15 km). « La plus
  proche » est une approximation de « en amont », à affiner avec le réseau hydrographique ;
- T4 : cumuls de pluie 24 / 48 / 72 h et variation de débit, calculés uniquement avec
  des données disponibles AVANT le prélèvement (pas de fuite d'information) ;
- T5 : cible `non_conforme` selon les seuils provisoires RM1 (pipelines.config).

Fenêtres temporelles : le cumul quotidien Météo-France (RR) du jour J couvre en principe
J 06 h UTC → J+1 06 h UTC. Un prélèvement fait le matin de J ne voit donc que les cumuls
jusqu'à J-1 : pluie_24h = RR(J-1), pluie_48h = RR(J-1) + RR(J-2), pluie_72h = + RR(J-3).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from pipelines.config import SEUILS_RM1

RAYON_TERRE_KM = 6371.0
EAU_DOUCE = {"Lac", "Rivière"}


# --------------------------------------------------------------------------- T3


def distances_km(lat1, lon1, lat2, lon2) -> np.ndarray:
    """Matrice des distances (formule de haversine) entre deux ensembles de points."""
    lat1, lon1 = (
        np.radians(np.asarray(lat1, float))[:, None],
        np.radians(np.asarray(lon1, float))[:, None],
    )
    lat2, lon2 = (
        np.radians(np.asarray(lat2, float))[None, :],
        np.radians(np.asarray(lon2, float))[None, :],
    )
    a = (
        np.sin((lat2 - lat1) / 2) ** 2
        + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    )
    return 2 * RAYON_TERRE_KM * np.arcsin(np.sqrt(a))


def plus_proche(
    sites: pd.DataFrame, stations: pd.DataFrame, id_station: str, distance_max: float
) -> pd.DataFrame:
    """Pour chaque site, la station la plus proche à moins de `distance_max` km."""
    stations = stations.dropna(subset=["latitude", "longitude"]).reset_index(drop=True)
    sites = sites.dropna(subset=["latitude", "longitude"]).reset_index(drop=True)
    if stations.empty or sites.empty:
        return pd.DataFrame(columns=["site_id", id_station, "distance_km"])
    d = distances_km(
        sites["latitude"], sites["longitude"], stations["latitude"], stations["longitude"]
    )
    idx = d.argmin(axis=1)
    dist = d[np.arange(len(sites)), idx]
    res = pd.DataFrame(
        {
            "site_id": sites["site_id"],
            id_station: stations.loc[idx, id_station].values,
            "distance_km": dist,
        }
    )
    res.loc[res["distance_km"] > distance_max, id_station] = pd.NA
    return res


def stations_avec_pluie(
    stations: pd.DataFrame, meteo: pd.DataFrame, couverture_min: float = 0.8
) -> pd.DataFrame:
    """Garde les stations dont la pluie quotidienne est renseignée au moins 80 % des jours.

    Une partie des postes Météo-France ne mesure que la température : les rattacher
    laisserait les cumuls de pluie vides.
    """
    couverture = meteo.groupby("station_id")["pluie_mm"].apply(lambda s: s.notna().mean())
    retenues = couverture[couverture >= couverture_min].index
    return stations[stations["station_id"].isin(retenues)]


def rattacher_stations(
    sites: pd.DataFrame,
    stations_meteo: pd.DataFrame,
    stations_hydro: pd.DataFrame,
    max_meteo_km: float = 20.0,
    max_hydro_km: float = 15.0,
) -> pd.DataFrame:
    meteo = plus_proche(sites, stations_meteo, "station_id", max_meteo_km).rename(
        columns={"distance_km": "distance_meteo_km"}
    )
    douce = sites[sites["type_eau"].isin(EAU_DOUCE)]
    hydro = plus_proche(douce, stations_hydro, "station_hydro_id", max_hydro_km).rename(
        columns={"distance_km": "distance_hydro_km"}
    )
    return (
        sites[["site_id"]]
        .merge(meteo, on="site_id", how="left")
        .merge(hydro, on="site_id", how="left")
    )


# --------------------------------------------------------------------------- T4


def variables_meteo(meteo: pd.DataFrame) -> pd.DataFrame:
    """Par station et par jour J : cumuls de pluie connus le matin de J."""
    m = meteo.sort_values(["station_id", "date"]).copy()
    # Calendrier continu par station, pour que les décalages comptent bien des jours
    m = (
        m.set_index("date")
        .groupby("station_id")[["pluie_mm", "temp_max"]]
        .resample("D")
        .mean()
        .reset_index()
    )
    g = m.groupby("station_id")
    veille = g["pluie_mm"].shift(1)
    m["pluie_24h"] = veille
    m["pluie_48h"] = veille + g["pluie_mm"].shift(2)
    m["pluie_72h"] = m["pluie_48h"] + g["pluie_mm"].shift(3)
    m["pluie_7j"] = g["pluie_mm"].transform(lambda s: s.shift(1).rolling(7, min_periods=5).sum())
    m["temp_max_veille"] = g["temp_max"].shift(1)
    return m[
        ["station_id", "date", "pluie_24h", "pluie_48h", "pluie_72h", "pluie_7j", "temp_max_veille"]
    ]


def variables_hydro(hydro: pd.DataFrame) -> pd.DataFrame:
    """Par station hydrométrique et par jour J : débit de la veille et sa variation."""
    h = (
        hydro.set_index("date")
        .groupby("station_hydro_id")[["debit_m3s"]]
        .resample("D")
        .mean()
        .reset_index()
        .sort_values(["station_hydro_id", "date"])
    )
    g = h.groupby("station_hydro_id")["debit_m3s"]
    h["debit_veille"] = g.shift(1)
    h["debit_var_72h"] = h["debit_veille"] - g.shift(4)
    # Débit relatif : débit de la veille / médiane de la station (crue si >> 1)
    h["debit_relatif"] = h["debit_veille"] / g.transform("median")
    return h[["station_hydro_id", "date", "debit_veille", "debit_var_72h", "debit_relatif"]]


# --------------------------------------------------------------------------- T5


def cible_non_conforme(prelevements: pd.DataFrame, type_eau: pd.Series) -> pd.Series:
    groupe = np.where(type_eau.isin(EAU_DOUCE), "douce", "mer")
    seuil_ec = pd.Series(groupe, index=prelevements.index).map(lambda g: SEUILS_RM1[g]["e_coli"])
    seuil_ei = pd.Series(groupe, index=prelevements.index).map(
        lambda g: SEUILS_RM1[g]["enterocoques"]
    )
    return (prelevements["e_coli"] > seuil_ec) | (prelevements["enterocoques"] > seuil_ei)


def historique_site(df: pd.DataFrame) -> pd.Series:
    """Taux de non-conformité du site sur les saisons PRÉCÉDENTES (pas de fuite)."""
    par_saison = df.groupby(["site_id", "saison"])["non_conforme"].agg(["sum", "count"])
    cumul = par_saison.groupby(level="site_id").cumsum().groupby(level="site_id").shift(1)
    taux = (cumul["sum"] / cumul["count"]).rename("taux_nc_saisons_prec")
    return df.join(taux, on=["site_id", "saison"])["taux_nc_saisons_prec"]


# --------------------------------------------------------------------------- contrat Gold
# Tables à figer avec Mathis (synchronisation fin S5 de la feuille de route) :
# - gold.features_prelevement : 1 ligne = 1 prélèvement, variables + cible (entraînement) ;
# - gold.features_site_jour : 1 ligne = 1 site × 1 jour de saison, mêmes variables, sans
#   cible (prédiction quotidienne).

COLONNES_SITE = ["site_id", "type_eau", "departement", "latitude", "longitude"]


def _ajouter_variables(df, rattachement, var_meteo, var_hydro):
    df = df.merge(rattachement, on="site_id", how="left")
    df = df.merge(var_meteo, on=["station_id", "date"], how="left")
    df = df.merge(var_hydro, on=["station_hydro_id", "date"], how="left")
    df["mois"] = df["date"].dt.month
    df["jour_annee"] = df["date"].dt.day_of_year
    return df


def features_prelevement(
    prelevements: pd.DataFrame,
    sites: pd.DataFrame,
    rattachement: pd.DataFrame,
    var_meteo: pd.DataFrame,
    var_hydro: pd.DataFrame,
) -> pd.DataFrame:
    df = prelevements.merge(sites[COLONNES_SITE], on="site_id", how="left", suffixes=("_prel", ""))
    df["departement"] = df["departement"].fillna(df.pop("departement_prel"))
    df["date"] = df["date_prelevement"]
    df = _ajouter_variables(df, rattachement, var_meteo, var_hydro)
    df["non_conforme"] = cible_non_conforme(df, df["type_eau"])
    df["taux_nc_saisons_prec"] = historique_site(df)
    return df.drop(columns=["date"])


def features_site_jour(
    sites: pd.DataFrame,
    rattachement: pd.DataFrame,
    var_meteo: pd.DataFrame,
    var_hydro: pd.DataFrame,
    features_prel: pd.DataFrame,
    debut: str,
    fin: str,
    mois_saison: tuple[int, ...] = (6, 7, 8, 9),
) -> pd.DataFrame:
    """Grille site × jour (mois de saison) avec les variables connues le matin du jour."""
    jours = pd.date_range(debut, fin, freq="D")
    jours = jours[jours.month.isin(mois_saison)]
    grille = sites[COLONNES_SITE].merge(pd.DataFrame({"date": jours}), how="cross")
    df = _ajouter_variables(grille, rattachement, var_meteo, var_hydro)
    df["saison"] = df["date"].dt.year
    # Historique : taux des saisons strictement antérieures, même valeur toute la saison
    par_saison = features_prel.groupby(["site_id", "saison"])["non_conforme"].agg(["sum", "count"])
    hist = []
    for saison in df["saison"].unique():
        passe = par_saison[par_saison.index.get_level_values("saison") < saison]
        cumul = passe.groupby(level="site_id").sum()
        hist.append(
            pd.DataFrame(
                {"saison": saison, "taux_nc_saisons_prec": cumul["sum"] / cumul["count"]}
            ).reset_index()
        )
    if hist:
        df = df.merge(pd.concat(hist), on=["site_id", "saison"], how="left")
    else:
        df["taux_nc_saisons_prec"] = np.nan
    return df
