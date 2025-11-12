"""Stockage JSON pour les données de pellets."""

import json
import logging
import shutil
from datetime import datetime
from pathlib import Path
from typing import Dict, Any

from ..config.settings import get_stock_file_path
from ..models.stock import Stock, Consumption, StockModel, ConsumptionModel

logger = logging.getLogger(__name__)


class StorageError(Exception):
    """Exception pour les erreurs de stockage."""
    pass


class JSONStorage:
    """Gestionnaire de stockage JSON pour les données de stock."""

    def __init__(self, file_path: Path = None):
        """
        Initialise le gestionnaire de stockage.

        Args:
            file_path: Chemin du fichier de stockage (optionnel)
        """
        self.file_path = file_path or get_stock_file_path()
        self._ensure_directory()

    def load(self) -> Stock:
        """
        Charge les données depuis le fichier JSON.

        Returns:
            Stock: Les données de stock chargées

        Raises:
            StorageError: Si le chargement échoue
        """
        if not self.file_path.exists():
            logger.info(f"Fichier {self.file_path} non trouvé, création d'un nouveau stock")
            return Stock(total_kg=0.0, remaining_kg=0.0, consumptions=[])

        try:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # Valider et migrer les données
            validated_data = self._validate_and_migrate(data)

            # Convertir en objets métier
            stock = self._dict_to_stock(validated_data)

            logger.info(f"Données chargées: {stock.total_kg} kg total, "
                       f"{len(stock.consumptions)} consommations")
            return stock

        except json.JSONDecodeError as e:
            logger.error(f"Erreur JSON dans le fichier {self.file_path}: {e}")
            raise StorageError(f"Fichier JSON corrompu: {e}")

        except Exception as e:
            logger.error(f"Erreur lors du chargement: {e}")
            raise StorageError(f"Impossible de charger les données: {e}")

    def save(self, stock: Stock) -> None:
        """
        Sauvegarde les données dans le fichier JSON.

        Args:
            stock: Les données de stock à sauvegarder

        Raises:
            StorageError: Si la sauvegarde échoue
        """
        try:
            # Créer une sauvegarde avant modification
            self._create_backup()

            # Convertir en dictionnaire
            data = self._stock_to_dict(stock)

            # Écriture atomique
            temp_path = self.file_path.with_suffix('.json.tmp')
            try:
                with open(temp_path, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)

                # Renommage atomique
                temp_path.replace(self.file_path)

            except Exception as e:
                # Nettoyer le fichier temporaire en cas d'erreur
                if temp_path.exists():
                    temp_path.unlink()
                raise e

            logger.info(f"Données sauvegardées: {stock.total_kg} kg total, "
                       f"{len(stock.consumptions)} consommations")

        except Exception as e:
            logger.error(f"Erreur lors de la sauvegarde: {e}")
            raise StorageError(f"Impossible de sauvegarder les données: {e}")

    def _ensure_directory(self) -> None:
        """S'assure que le répertoire du fichier existe."""
        self.file_path.parent.mkdir(parents=True, exist_ok=True)

    def _validate_and_migrate(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Valide et migre les données si nécessaire.

        Args:
            data: Données brutes du JSON

        Returns:
            Dict[str, Any]: Données validées et migrées
        """
        # Détecter l'ancien format avec sac_weight_kg
        if "sac_weight_kg" in data:
            logger.info("Migration: suppression du champ sac_weight_kg")
            del data["sac_weight_kg"]

        # Migrer les consommations avec weight_kg
        if "consumptions" in data:
            for cons in data["consumptions"]:
                if "weight_kg" in cons:
                    logger.info("Migration: suppression du champ weight_kg des consommations")
                    del cons["weight_kg"]

        # Validation avec Pydantic
        try:
            # Convertir les dates en objets datetime pour la validation
            for cons in data.get("consumptions", []):
                if isinstance(cons.get("date"), str):
                    cons["date"] = datetime.fromisoformat(cons["date"])

            validated = StockModel(**data)
            return validated.dict()

        except Exception as e:
            logger.warning(f"Validation échouée, utilisation des données brutes: {e}")
            return data

    def _dict_to_stock(self, data: Dict[str, Any]) -> Stock:
        """
        Convertit un dictionnaire en objet Stock.

        Args:
            data: Dictionnaire de données

        Returns:
            Stock: Objet Stock correspondant
        """
        consumptions = []
        for cons_data in data.get("consumptions", []):
            # Gérer différents formats de date
            if isinstance(cons_data.get("date"), str):
                date = datetime.fromisoformat(cons_data["date"])
            else:
                date = cons_data.get("date", datetime.now())

            consumptions.append(Consumption(date=date))

        return Stock(
            total_kg=data.get("total_stock_kg", 0.0),
            remaining_kg=data.get("remaining_stock_kg", 0.0),
            consumptions=consumptions
        )

    def _stock_to_dict(self, stock: Stock) -> Dict[str, Any]:
        """
        Convertit un objet Stock en dictionnaire.

        Args:
            stock: Objet Stock à convertir

        Returns:
            Dict[str, Any]: Dictionnaire sérialisable
        """
        return {
            "total_stock_kg": stock.total_kg,
            "remaining_stock_kg": stock.remaining_kg,
            "consumptions": [
                {
                    "date": consumption.date.isoformat()
                }
                for consumption in stock.consumptions
            ]
        }

    def _create_backup(self) -> None:
        """Crée une sauvegarde du fichier actuel."""
        if not self.file_path.exists():
            return

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = self.file_path.parent / f"{self.file_path.stem}_backup_{timestamp}.json"

        try:
            shutil.copy2(self.file_path, backup_path)
            logger.debug(f"Sauvegarde créée: {backup_path}")
        except Exception as e:
            logger.warning(f"Impossible de créer la sauvegarde: {e}")

    def exists(self) -> bool:
        """
        Vérifie si le fichier de stockage existe.

        Returns:
            bool: True si le fichier existe
        """
        return self.file_path.exists()

    def get_file_info(self) -> Dict[str, Any]:
        """
        Retourne des informations sur le fichier de stockage.

        Returns:
            Dict[str, Any]: Informations sur le fichier
        """
        if not self.exists():
            return {"exists": False}

        stat = self.file_path.stat()
        return {
            "exists": True,
            "path": str(self.file_path),
            "size_bytes": stat.st_size,
            "modified": datetime.fromtimestamp(stat.st_mtime),
            "created": datetime.fromtimestamp(stat.st_ctime)
        }