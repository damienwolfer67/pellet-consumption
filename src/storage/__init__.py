"""Système de persistance pour le stock de pellets."""

from .json_storage import JSONStorage, StorageError
from .backup_manager import BackupManager

__all__ = ["JSONStorage", "StorageError", "BackupManager"]