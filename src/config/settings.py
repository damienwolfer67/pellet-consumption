"""Configuration et paramètres du système."""

import os
from pathlib import Path
from typing import Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Configuration de l'application avec validation Pydantic."""

    # Configuration du stock
    sac_weight_kg: float = 15.0
    stock_file_path: str = "stock.json"

    # Configuration des sauvegardes
    backup_enabled: bool = True
    max_backup_files: int = 10
    backup_directory: str = "backups"

    # Configuration de l'application
    log_level: str = "INFO"
    log_file: str = "pellet_tracker.log"

    # Validation et limites
    max_stock_kg: float = 10000.0
    min_consumptions_for_estimation: int = 2

    class Config:
        """Configuration Pydantic."""
        env_file = ".env"
        env_prefix = "PELLET_"
        case_sensitive = False


# Instance globale des settings
settings = Settings()

# Constantes pour la compatibilité
SAC_WEIGHT_KG = settings.sac_weight_kg


def get_stock_file_path() -> Path:
    """Retourne le chemin du fichier de stock."""
    # Permet de surcharger via variable d'environnement
    custom_path = os.environ.get('STOCK_FILE')
    if custom_path:
        return Path(custom_path)
    return Path(settings.stock_file_path)


def get_log_file_path() -> Path:
    """Retourne le chemin du fichier de log."""
    return Path(settings.log_file)


def get_backup_directory() -> Path:
    """Retourne le chemin du répertoire de sauvegarde."""
    return Path(settings.backup_directory)