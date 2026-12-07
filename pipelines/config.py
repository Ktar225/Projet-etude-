"""Paramètres communs des pipelines, lus dans l'environnement (fichier .env)."""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from pathlib import Path

try:  # python-dotenv est facultatif (absent dans certains tests)
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:  # pragma: no cover
    pass


def normaliser_departement(valeur) -> str:
    """« 029 », « 29 », « 29.0 » → « 29 » ; « 02A » → « 2A » ; « 971 » → « 971 »."""
    v = str(valeur).strip().upper()
    if v.endswith(".0"):
        v = v[:-2]
    if v.isdigit():
        return str(int(v)).zfill(2)
    m = re.fullmatch(r"0?(2[AB])", v)
    return m.group(1) if m else v


def _liste(nom: str, defaut: str = "") -> list[str]:
    return [v.strip() for v in os.getenv(nom, defaut).split(",") if v.strip()]


# Règle métier RM1 (PROVISOIRE, action A2 bis de Mathis) : seuils par prélèvement,
# en UFC ou NPP / 100 mL, au-delà desquels un prélèvement est « non conforme ».
SEUILS_RM1: dict[str, dict[str, float]] = {
    "mer": {"e_coli": 1000, "enterocoques": 370},  # eau côtière et de transition
    "douce": {"e_coli": 1800, "enterocoques": 660},  # lac et rivière
}


@dataclass(frozen=True)
class Config:
    data_dir: Path = field(default_factory=lambda: Path(os.getenv("DATA_DIR", "data")))
    postgres_url: str = field(default_factory=lambda: os.getenv("POSTGRES_URL", ""))
    departements: list[str] = field(
        default_factory=lambda: [normaliser_departement(d) for d in _liste("DEPARTEMENTS")]
    )
    saisons: list[int] = field(
        default_factory=lambda: [int(s) for s in _liste("SAISONS", "2020,2021,2022,2023,2024,2025")]
    )
    user_agent: str = field(
        default_factory=lambda: os.getenv("USER_AGENT", "projet-etude-baignade/0.1")
    )
    # Distance maximale site ↔ station (règle T3)
    distance_max_meteo_km: float = 20.0
    distance_max_hydro_km: float = 15.0

    def dossier(self, couche: str, source: str = "") -> Path:
        """Chemin d'une couche (bronze, silver, gold), créé au besoin."""
        chemin = self.data_dir / couche / source if source else self.data_dir / couche
        chemin.mkdir(parents=True, exist_ok=True)
        return chemin


def get_config() -> Config:
    return Config()
