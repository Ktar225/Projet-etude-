"""Bronze → Silver : lecture des fichiers bruts, typage, normalisation, dédoublonnage.

Règles appliquées (livrable 04, §6) :
- T1 : valeurs sous la limite de détection (« <15 » ou statut « Limite de détection »)
  remplacées par la moitié du seuil, avec un indicateur `*_sous_ld` ;
- T2 : identifiants de site normalisés (majuscules, sans espaces) pour toutes les saisons.
"""

from __future__ import annotations

import gzip
import io
import json
import logging
import re
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd

from pipelines.config import normaliser_departement

log = logging.getLogger(__name__)

FACTEUR_LD = 0.5  # T1 : valeur retenue = FACTEUR_LD × limite de détection


# --------------------------------------------------------------------------- outils


def normaliser(texte: str) -> str:
    """« Résultat "Escherichia coli" » → « resultat escherichia coli »."""
    sans_accent = unicodedata.normalize("NFKD", str(texte)).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", " ", sans_accent.lower()).strip()


def lire_csv_sante(source: Path | bytes) -> pd.DataFrame:
    """CSV du ministère : Latin-1 (repli UTF-8), séparateur « ; », tout en texte."""
    brut = source.read_bytes() if isinstance(source, Path) else source
    for encodage in ("utf-8-sig", "latin-1"):
        try:
            texte = brut.decode(encodage)
            break
        except UnicodeDecodeError:
            continue
    return pd.read_csv(io.StringIO(texte), sep=";", dtype=str, keep_default_na=False)


def renommer(df: pd.DataFrame, regles: list[tuple[str, callable]]) -> pd.DataFrame:
    """Renomme les colonnes selon des règles sur le nom normalisé (première règle gagnante).

    Les intitulés varient d'une saison à l'autre ; on s'appuie donc sur des mots-clés.
    """
    correspondance: dict[str, str] = {}
    for col in df.columns:
        n = normaliser(col)
        for cible, test in regles:
            if cible not in correspondance.values() and test(n):
                correspondance[col] = cible
                break
    return df.rename(columns=correspondance)[list(correspondance.values())]


def en_nombre(valeur: str) -> tuple[float, bool]:
    """« 1 234,5 » → (1234.5, False) ; « <15 » → (15.0, True) ; vide → (nan, False)."""
    v = str(valeur).strip().replace(" ", "").replace(" ", "").replace(",", ".")
    sous_ld = v.startswith("<")
    v = v.lstrip("<>=≤≥")
    try:
        return float(v), sous_ld
    except ValueError:
        return np.nan, False


def date_ingestion(fichier: Path) -> str | None:
    """Horodatage d'ingestion lu dans le fichier .meta.json écrit en Bronze."""
    meta = fichier.with_name(fichier.name + ".meta.json")
    if meta.exists():
        return json.loads(meta.read_text(encoding="utf-8")).get("ingere_le")
    return None


def normaliser_site_id(s: pd.Series) -> pd.Series:  # T2
    return s.astype(str).str.upper().str.replace(r"\s+", "", regex=True)


# --------------------------------------------------------------------------- S1


REGLES_RESULTATS = [
    ("saison", lambda n: n == "saison" or n.startswith("saison")),
    ("region", lambda n: n.startswith("region")),
    ("departement", lambda n: n.startswith("departement") or n.startswith("code departement")),
    ("site_id", lambda n: "code" in n and ("unique" in n or "site" in n)),
    ("date_prelevement", lambda n: "date" in n and "prelevement" in n),
    (
        "statut_ec",
        lambda n: "statut" in n and "resultat" in n and (n.endswith(" ec") or "coli" in n),
    ),
    (
        "statut_ei",
        lambda n: "statut" in n and "resultat" in n and (n.endswith(" ei") or "entero" in n),
    ),
    ("statut_prelevement", lambda n: "statut" in n and "prelevement" in n),
    ("e_coli", lambda n: "coli" in n and "statut" not in n),
    ("enterocoques", lambda n: "entero" in n and "statut" not in n),
    ("remarques", lambda n: n.startswith("remarque")),
]

REGLES_SITES = [
    ("ancien_site_id", lambda n: "precedent" in n or "ancien" in n),
    ("site_id", lambda n: "code" in n and ("unique" in n or "site" in n) and "insee" not in n),
    ("nom_site", lambda n: n.startswith("nom") and "site" in n),
    ("code_insee", lambda n: "insee" in n),
    ("commune", lambda n: "commune" in n and "insee" not in n),
    ("departement", lambda n: n.startswith("departement") or n.startswith("code departement")),
    ("region", lambda n: n.startswith("region")),
    ("type_eau", lambda n: "type" in n and "eau" in n),
    ("longitude", lambda n: n.startswith("longitude")),
    ("latitude", lambda n: n.startswith("latitude")),
    ("classement", lambda n: n.startswith("classement")),
    ("url_profil", lambda n: "url" in n or "profil" in n),
]

TYPES_EAU = {
    "eau cotiere": "Eau côtière",
    "cotiere": "Eau côtière",
    "mer": "Eau côtière",
    "eau de transition": "Eau de transition",
    "transition": "Eau de transition",
    "lac": "Lac",
    "plan d eau": "Lac",
    "riviere": "Rivière",
    "cours d eau": "Rivière",
}


def silver_prelevements(fichiers: list[Path]) -> pd.DataFrame:
    morceaux = []
    for f in fichiers:
        df = renommer(lire_csv_sante(f), REGLES_RESULTATS)
        df["fichier_source"] = f.name
        df["ingere_le"] = date_ingestion(f)
        morceaux.append(df)
    df = pd.concat(morceaux, ignore_index=True)
    for col in ("statut_ec", "statut_ei", "statut_prelevement", "remarques", "departement"):
        if col not in df:  # le fichier 2020 n'a pas les statuts du résultat
            df[col] = ""

    df["site_id"] = normaliser_site_id(df["site_id"])
    df["departement"] = df["departement"].map(normaliser_departement)
    df["date_prelevement"] = pd.to_datetime(
        df["date_prelevement"], format="%d/%m/%Y", errors="coerce"
    )
    for col, prefixe in (("e_coli", "ec"), ("enterocoques", "ei")):
        valeurs = df[col].map(en_nombre)
        df[col] = valeurs.map(lambda t: t[0])
        sous_ld = valeurs.map(lambda t: t[1]) | df[f"statut_{prefixe}"].map(
            lambda s: "limite" in normaliser(s)
        )
        df[f"{prefixe}_sous_ld"] = sous_ld
        df.loc[sous_ld, col] = df.loc[sous_ld, col] * FACTEUR_LD  # T1

    # Exclusions : dates illisibles, prélèvements manquants, valeurs manquantes
    manquant = df["statut_prelevement"].map(lambda s: "manquant" in normaliser(s))
    valeur_manquante = df["statut_ec"].map(lambda s: "manquante" in normaliser(s)) & df[
        "statut_ei"
    ].map(lambda s: "manquante" in normaliser(s))
    exclus = df["date_prelevement"].isna() | manquant | valeur_manquante
    exclus |= df["e_coli"].isna() & df["enterocoques"].isna()
    if exclus.any():
        log.info("Prélèvements exclus : %d", int(exclus.sum()))
    df = df[~exclus].copy()

    df["saison"] = df["date_prelevement"].dt.year.astype(int)
    df["est_pre_saison"] = df["statut_prelevement"].map(lambda s: "pre saison" in normaliser(s))
    df["prelevement_id"] = df["site_id"] + "_" + df["date_prelevement"].dt.strftime("%Y-%m-%d")
    # Dédoublonnage : un recontrôle le même jour garde la dernière ligne du fichier
    df = df.drop_duplicates("prelevement_id", keep="last")
    colonnes = [
        "prelevement_id", "site_id", "date_prelevement", "saison", "departement",
        "e_coli", "enterocoques", "ec_sous_ld", "ei_sous_ld", "statut_ec", "statut_ei",
        "statut_prelevement", "est_pre_saison", "fichier_source", "ingere_le",
    ]  # fmt: skip
    return df[colonnes].sort_values(["site_id", "date_prelevement"]).reset_index(drop=True)


def silver_sites(fichiers_sites: list[Path], fichiers_caract: list[Path]) -> pd.DataFrame:
    """Un site par ligne ; on garde la description de la saison la plus récente."""

    def lire(fichiers: list[Path]) -> pd.DataFrame:
        morceaux = []
        for f in sorted(fichiers):
            df = renommer(lire_csv_sante(f), REGLES_SITES)
            annee = re.search(r"(20\d{2})", f.name)
            df["saison_ref"] = int(annee.group(1)) if annee else 0
            morceaux.append(df)
        if not morceaux:
            return pd.DataFrame(columns=["site_id", "saison_ref"])
        df = pd.concat(morceaux, ignore_index=True)
        df["site_id"] = normaliser_site_id(df["site_id"])
        return df.sort_values("saison_ref").drop_duplicates("site_id", keep="last")

    sites = lire(fichiers_sites)
    caract = lire(fichiers_caract)
    garder = ["site_id"] + [c for c in ("classement", "url_profil") if c in caract]
    sites = sites.drop(columns=[c for c in garder[1:] if c in sites]).merge(
        caract[garder], on="site_id", how="left"
    )
    for col in (
        "nom_site",
        "code_insee",
        "commune",
        "type_eau",
        "longitude",
        "latitude",
        "classement",
        "url_profil",
    ):
        if col not in sites:
            sites[col] = ""
    for col in ("longitude", "latitude"):
        sites[col] = sites[col].map(lambda v: en_nombre(v)[0])
    sites["classement"] = pd.to_numeric(sites.get("classement"), errors="coerce").astype("Int64")
    sites["type_eau"] = sites["type_eau"].map(lambda v: TYPES_EAU.get(normaliser(v), v))
    sites["code_insee"] = sites["code_insee"].astype(str).str.zfill(5)
    # Le code INSEE est la source la plus fiable ; la colonne « département » sert de repli
    depuis_insee = sites["code_insee"].map(departement_depuis_insee)
    if "departement" in sites:
        repli = sites["departement"].map(normaliser_departement)
        depuis_insee = depuis_insee.where(depuis_insee != "", repli)
    sites["departement"] = depuis_insee
    sites["url_profil"] = sites.get("url_profil", pd.Series(dtype=str)).replace("", pd.NA)
    colonnes = [
        "site_id", "nom_site", "code_insee", "commune", "departement", "type_eau",
        "longitude", "latitude", "classement", "url_profil", "saison_ref",
    ]  # fmt: skip
    for c in colonnes:
        if c not in sites:
            sites[c] = pd.NA
    return sites[colonnes].reset_index(drop=True)


def correspondance_codes(fichiers_sites: list[Path]) -> dict[str, str]:
    """T2 : ancien code → code actuel, d'après la colonne « précédent code » des listes."""
    table: dict[str, str] = {}
    for f in sorted(fichiers_sites):
        df = renommer(lire_csv_sante(f), REGLES_SITES)
        if "ancien_site_id" not in df:
            continue
        df = df[df["ancien_site_id"].str.strip() != ""]
        anciens = normaliser_site_id(df["ancien_site_id"])
        table.update(dict(zip(anciens, normaliser_site_id(df["site_id"]), strict=True)))
    # Résolution des chaînes A → B → C
    for ancien in list(table):
        vus, code = {ancien}, table[ancien]
        while code in table and code not in vus:
            vus.add(code)
            code = table[code]
        table[ancien] = code
    return table


def appliquer_correspondance(prel: pd.DataFrame, table: dict[str, str]) -> pd.DataFrame:
    if not table:
        return prel
    prel = prel.copy()
    prel["site_id"] = prel["site_id"].replace(table)
    prel["prelevement_id"] = (
        prel["site_id"] + "_" + prel["date_prelevement"].dt.strftime("%Y-%m-%d")
    )
    return prel.drop_duplicates("prelevement_id", keep="last")


def departement_depuis_insee(code: str) -> str:
    code = str(code).strip().upper()
    if not re.fullmatch(r"[0-9][0-9AB][0-9]{3}", code) or code == "00000":
        return ""
    return code[:3] if code.startswith("97") else code[:2]


# --------------------------------------------------------------------------- S2


def silver_meteo(fichiers: list[Path]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Renvoie (stations, mesures quotidiennes) à partir des .csv.gz Météo-France."""
    colonnes = ["NUM_POSTE", "NOM_USUEL", "LAT", "LON", "ALTI", "AAAAMMJJ", "RR", "TN", "TX"]
    morceaux = []
    for f in fichiers:
        with gzip.open(f, "rt", encoding="utf-8", errors="replace") as flux:
            morceaux.append(
                pd.read_csv(flux, sep=";", usecols=lambda c: c.strip() in colonnes, dtype=str)
            )
    df = pd.concat(morceaux, ignore_index=True)
    df.columns = [c.strip() for c in df.columns]
    df["NUM_POSTE"] = df["NUM_POSTE"].str.strip().str.zfill(8)
    stations = (
        df.drop_duplicates("NUM_POSTE", keep="last")
        .rename(
            columns={
                "NUM_POSTE": "station_id",
                "NOM_USUEL": "nom_station",
                "LAT": "latitude",
                "LON": "longitude",
                "ALTI": "altitude",
            }
        )[["station_id", "nom_station", "latitude", "longitude", "altitude"]]
        .reset_index(drop=True)
    )
    for c in ("latitude", "longitude", "altitude"):
        stations[c] = pd.to_numeric(stations[c], errors="coerce")

    mesures = pd.DataFrame(
        {
            "station_id": df["NUM_POSTE"],
            "date": pd.to_datetime(df["AAAAMMJJ"], format="%Y%m%d", errors="coerce"),
            "pluie_mm": pd.to_numeric(df["RR"], errors="coerce"),
            "temp_min": pd.to_numeric(df["TN"], errors="coerce"),
            "temp_max": pd.to_numeric(df["TX"], errors="coerce"),
        }
    ).dropna(subset=["date"])
    mesures = mesures.drop_duplicates(["station_id", "date"], keep="last")
    return stations, mesures.sort_values(["station_id", "date"]).reset_index(drop=True)


# --------------------------------------------------------------------------- S3


def silver_hydro(fichiers_stations: list[Path], fichiers_debits: list[Path]):
    """Renvoie (stations hydrométriques, débits moyens journaliers en m³/s)."""
    stations = pd.DataFrame(
        [s for f in fichiers_stations for s in json.loads(f.read_text(encoding="utf-8"))]
    )
    stations = stations.rename(
        columns={
            "code_station": "station_hydro_id",
            "libelle_station": "nom_station",
            "latitude_station": "latitude",
            "longitude_station": "longitude",
        }
    )
    garder = ["station_hydro_id", "nom_station", "latitude", "longitude"]
    stations = stations[[c for c in garder if c in stations]].drop_duplicates("station_hydro_id")

    debits = pd.DataFrame(
        [o for f in fichiers_debits for o in json.loads(f.read_text(encoding="utf-8"))]
    )
    if debits.empty:
        return stations, pd.DataFrame(columns=["station_hydro_id", "date", "debit_m3s"])
    debits = pd.DataFrame(
        {
            "station_hydro_id": debits["code_station"],
            "date": pd.to_datetime(debits["date_obs_elab"], errors="coerce"),
            # QmnJ est publié en l/s : conversion en m³/s
            "debit_m3s": pd.to_numeric(debits["resultat_obs_elab"], errors="coerce") / 1000,
        }
    ).dropna(subset=["date"])
    debits = debits.drop_duplicates(["station_hydro_id", "date"], keep="last")
    return stations.reset_index(drop=True), debits.sort_values(
        ["station_hydro_id", "date"]
    ).reset_index(drop=True)
