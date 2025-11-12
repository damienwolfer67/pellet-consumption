"""Gestionnaire de sauvegardes pour les données de stock."""

import logging
import shutil
from datetime import datetime, timedelta
from pathlib import Path
from typing import List

from ..config.settings import settings, get_backup_directory

logger = logging.getLogger(__name__)


class BackupManager:
    """Gestionnaire des sauvegardes automatiques."""

    def __init__(self, source_file: Path, backup_dir: Path = None):
        """
        Initialise le gestionnaire de sauvegardes.

        Args:
            source_file: Fichier source à sauvegarder
            backup_dir: Répertoire de sauvegarde (optionnel)
        """
        self.source_file = source_file
        self.backup_dir = backup_dir or get_backup_directory()
        self.backup_dir.mkdir(parents=True, exist_ok=True)

    def create_backup(self) -> Path:
        """
        Crée une nouvelle sauvegarde.

        Returns:
            Path: Chemin du fichier de sauvegarde créé

        Raises:
            FileNotFoundError: Si le fichier source n'existe pas
        """
        if not self.source_file.exists():
            raise FileNotFoundError(f"Fichier source non trouvé: {self.source_file}")

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_filename = f"{self.source_file.stem}_backup_{timestamp}.json"
        backup_path = self.backup_dir / backup_filename

        try:
            shutil.copy2(self.source_file, backup_path)
            logger.info(f"Sauvegarde créée: {backup_path}")
            return backup_path

        except Exception as e:
            logger.error(f"Erreur lors de la création de la sauvegarde: {e}")
            raise

    def list_backups(self) -> List[Path]:
        """
        Liste tous les fichiers de sauvegarde.

        Returns:
            List[Path]: Liste des fichiers de sauvegarde triés par date
        """
        pattern = f"{self.source_file.stem}_backup_*.json"
        backups = list(self.backup_dir.glob(pattern))

        # Trier par date de modification (plus récent en premier)
        backups.sort(key=lambda p: p.stat().st_mtime, reverse=True)

        return backups

    def cleanup_old_backups(self) -> int:
        """
        Supprime les anciennes sauvegardes en excès.

        Returns:
            int: Nombre de fichiers supprimés
        """
        if not settings.backup_enabled:
            logger.info("Sauvegardes désactivées dans la configuration")
            return 0

        backups = self.list_backups()
        excess_backups = backups[settings.max_backup_files:]

        deleted_count = 0
        for backup in excess_backups:
            try:
                backup.unlink()
                deleted_count += 1
                logger.debug(f"Sauvegarde supprimée: {backup}")

            except Exception as e:
                logger.warning(f"Impossible de supprimer {backup}: {e}")

        if deleted_count > 0:
            logger.info(f"{deleted_count} anciennes sauvegardes supprimées")

        return deleted_count

    def restore_backup(self, backup_path: Path) -> None:
        """
        Restaure une sauvegarde.

        Args:
            backup_path: Chemin du fichier de sauvegarde à restaurer

        Raises:
            FileNotFoundError: Si la sauvegarde n'existe pas
        """
        if not backup_path.exists():
            raise FileNotFoundError(f"Sauvegarde non trouvée: {backup_path}")

        # Créer une sauvegarde de l'état actuel avant restauration
        if self.source_file.exists():
            self.create_backup()

        try:
            shutil.copy2(backup_path, self.source_file)
            logger.info(f"Sauvegarde restaurée depuis: {backup_path}")

        except Exception as e:
            logger.error(f"Erreur lors de la restauration: {e}")
            raise

    def get_backup_info(self) -> dict:
        """
        Retourne des informations sur les sauvegardes.

        Returns:
            dict: Informations sur les sauvegardes
        """
        backups = self.list_backups()
        total_size = sum(b.stat().st_size for b in backups if b.exists())

        oldest_backup = None
        newest_backup = None

        if backups:
            oldest_backup = datetime.fromtimestamp(backups[-1].stat().st_mtime)
            newest_backup = datetime.fromtimestamp(backups[0].stat().st_mtime)

        return {
            "backup_directory": str(self.backup_dir),
            "total_backups": len(backups),
            "total_size_bytes": total_size,
            "oldest_backup": oldest_backup,
            "newest_backup": newest_backup,
            "max_backups": settings.max_backup_files,
            "backup_enabled": settings.backup_enabled
        }

    def auto_cleanup(self) -> None:
        """Effectue le nettoyage automatique des sauvegardes."""
        try:
            deleted = self.cleanup_old_backups()
            if deleted > 0:
                logger.info(f"Nettoyage automatique: {deleted} sauvegardes supprimées")
        except Exception as e:
            logger.error(f"Erreur lors du nettoyage automatique: {e}")

    def find_backup_by_date(self, target_date: datetime) -> Path:
        """
        Trouve la sauvegarde la plus proche d'une date donnée.

        Args:
            target_date: Date cible

        Returns:
            Path: Chemin de la sauvegarde la plus proche

        Raises:
            FileNotFoundError: Si aucune sauvegarde n'est trouvée
        """
        backups = self.list_backups()

        if not backups:
            raise FileNotFoundError("Aucune sauvegarde disponible")

        # Trouver la sauvegarde la plus proche
        closest_backup = None
        min_diff = timedelta.max

        for backup in backups:
            backup_date = datetime.fromtimestamp(backup.stat().st_mtime)
            diff = abs(target_date - backup_date)

            if diff < min_diff:
                min_diff = diff
                closest_backup = backup

        return closest_backup