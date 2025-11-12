"""Commandes CLI pour le gestionnaire de pellets."""

import logging
import sys
from datetime import datetime
from typing import Optional

from ..cli.formatters import StockFormatter, EstimationFormatter, ErrorFormatter
from ..config.settings import settings, get_stock_file_path
from ..models.stock import Stock
from ..services.stock_manager import StockManager, InsufficientStockError, InvalidDataError
from ..services.calculator import StockCalculator, InsufficientDataError
from ..storage.json_storage import JSONStorage, StorageError

logger = logging.getLogger(__name__)


class PelletTrackerCLI:
    """Interface CLI principale pour le gestionnaire de pellets."""

    def __init__(self, stock_file: Optional[str] = None):
        """
        Initialise l'interface CLI.

        Args:
            stock_file: Chemin du fichier de stockage (optionnel)
        """
        self.storage = JSONStorage(get_stock_file_path() if stock_file is None else stock_file)
        self.stock_manager = StockManager()
        self.calculator = StockCalculator()

        # Charger le stock existant
        self._load_stock()

    def _load_stock(self) -> None:
        """Charge le stock depuis le stockage."""
        try:
            stock = self.storage.load()
            self.stock_manager.set_stock(stock)
            logger.info("Stock chargé avec succès")
        except StorageError as e:
            logger.error(f"Erreur lors du chargement du stock: {e}")
            print(ErrorFormatter.format_error("storage", str(e)))
            sys.exit(1)

    def _save_stock(self) -> None:
        """Sauvegarde le stock actuel."""
        try:
            stock = self.stock_manager.get_stock()
            self.storage.save(stock)
            logger.info("Stock sauvegardé avec succès")
        except StorageError as e:
            logger.error(f"Erreur lors de la sauvegarde: {e}")
            print(ErrorFormatter.format_error("storage", str(e)))
            sys.exit(1)

    def init_stock(self, total_kg: float) -> None:
        """
        Initialise un nouveau stock.

        Args:
            total_kg: Poids total initial en kilogrammes
        """
        try:
            self.stock_manager.initialize_stock(total_kg)
            self._save_stock()
            message = f"Stock initialisé à {total_kg} kg"
            print(ErrorFormatter.format_success(message))
            logger.info(f"Stock initialisé: {total_kg} kg")

        except InvalidDataError as e:
            logger.error(f"Erreur d'initialisation: {e}")
            print(ErrorFormatter.format_error("validation", str(e)))
            sys.exit(1)

    def consume_sac(self, consumption_date: Optional[datetime] = None) -> None:
        """Enregistre la consommation d'un sac."""
        try:
            consumption = self.stock_manager.consume_sac(consumption_date=consumption_date)
            self._save_stock()

            if consumption_date:
                date_str = consumption.date.strftime('%d/%m/%Y %H:%M')
                message = f"Sac consommé (15 kg) le {date_str}"
            else:
                message = f"Sac consommé (15 kg) à {consumption.date.strftime('%H:%M')}"

            print(ErrorFormatter.format_success(message))

            stock = self.stock_manager.get_stock()
            print(f"📦 Stock restant: {stock.remaining_kg:.1f} kg ({stock.remaining_sacs:.1f} sacs)")
            logger.info("Consommation enregistrée")

        except InsufficientStockError as e:
            logger.error(f"Stock insuffisant: {e}")
            print(ErrorFormatter.format_error("insufficient", str(e)))
            sys.exit(1)

        except InvalidDataError as e:
            logger.error(f"Erreur de consommation: {e}")
            print(ErrorFormatter.format_error("validation", str(e)))
            sys.exit(1)

    def restock(self, nb_sacs: int) -> None:
        """
        Ajoute des sacs au stock.

        Args:
            nb_sacs: Nombre de sacs à ajouter
        """
        try:
            self.stock_manager.restock(nb_sacs)
            self._save_stock()

            stock = self.stock_manager.get_stock()
            result = StockFormatter.format_restock_result(nb_sacs, nb_sacs * 15, stock)
            print(result)
            logger.info(f"Réapprovisionnement de {nb_sacs} sacs")

        except InvalidDataError as e:
            logger.error(f"Erreur de réapprovisionnement: {e}")
            print(ErrorFormatter.format_error("validation", str(e)))
            sys.exit(1)

    def show_status(self) -> None:
        """Affiche l'état actuel du stock."""
        try:
            stock = self.stock_manager.get_stock()
            status = StockFormatter.format_status(stock)
            print(status)
            logger.info("Statut affiché")

        except InvalidDataError as e:
            logger.error(f"Erreur d'affichage du statut: {e}")
            print(ErrorFormatter.format_error("general", str(e)))

    def show_estimate(self) -> None:
        """Affiche l'estimation de fin de stock."""
        try:
            stock = self.stock_manager.get_stock()
            estimation = self.calculator.estimate_end_date(stock)
            result = EstimationFormatter.format_estimation(estimation, stock)
            print(result)
            logger.info("Estimation calculée et affichée")

        except InsufficientDataError:
            message = EstimationFormatter.format_insufficient_data_message(
                settings.min_consumptions_for_estimation
            )
            print(message)
            logger.info("Estimation impossible: données insuffisantes")

        except Exception as e:
            logger.error(f"Erreur lors de l'estimation: {e}")
            print(ErrorFormatter.format_error("general", str(e)))

    def show_history(self, limit: int = 20) -> None:
        """
        Affiche l'historique des consommations.

        Args:
            limit: Nombre maximum de consommations à afficher
        """
        try:
            consumptions = self.stock_manager.get_consumption_history()
            history = StockFormatter.format_consumption_history(consumptions, limit)
            print(history)
            logger.info("Historique affiché")

        except Exception as e:
            logger.error(f"Erreur lors de l'affichage de l'historique: {e}")
            print(ErrorFormatter.format_error("general", str(e)))

    def show_info(self) -> None:
        """Affiche des informations sur le système."""
        try:
            stock = self.stock_manager.get_stock()
            file_info = self.storage.get_file_info()

            lines = [
                "ℹ️  Informations système:",
                "-" * 30,
                f"Version: 2.0.0",
                f"Fichier de données: {file_info.get('path', 'Inconnu')}",
                f"Taille du fichier: {file_info.get('size_bytes', 0)} octets",
                f"Poids par sac: {settings.sac_weight_kg} kg",
                f"Sauvegardes activées: {'Oui' if settings.backup_enabled else 'Non'}",
                f"Nombre max de sauvegardes: {settings.max_backup_files}",
                "",
                "📊 Statistiques actuelles:",
                f"  Stock total: {stock.total_kg:.1f} kg",
                f"  Stock restant: {stock.remaining_kg:.1f} kg",
                f"  Consommations totales: {len(stock.consumptions)}",
                f"  Taux de consommation: {(stock.consumed_kg / stock.total_kg * 100):.1f}%" if stock.total_kg > 0 else "Taux de consommation: N/A"
            ]

            if file_info.get('modified'):
                modified_str = file_info['modified'].strftime('%d/%m/%Y %H:%M:%S')
                lines.append(f"Dernière modification: {modified_str}")

            print("\n".join(lines))
            logger.info("Informations système affichées")

        except Exception as e:
            logger.error(f"Erreur lors de l'affichage des informations: {e}")
            print(ErrorFormatter.format_error("general", str(e)))

    def validate_input_numeric(self, value: str, field_name: str,
                             min_val: float = 0, max_val: float = 10000) -> float:
        """
        Valide une entrée numérique.

        Args:
            value: Valeur à valider
            field_name: Nom du champ pour les messages d'erreur
            min_val: Valeur minimale
            max_val: Valeur maximale

        Returns:
            float: Valeur validée

        Raises:
            SystemExit: Si la validation échoue
        """
        try:
            numeric_value = float(value)
        except ValueError:
            error_msg = f"La valeur '{value}' n'est pas un nombre valide pour {field_name}"
            print(ErrorFormatter.format_error("validation", error_msg))
            sys.exit(1)

        if numeric_value < min_val:
            error_msg = f"La valeur pour {field_name} doit être supérieure à {min_val}"
            print(ErrorFormatter.format_error("validation", error_msg))
            sys.exit(1)

        if numeric_value > max_val:
            error_msg = f"La valeur pour {field_name} semble trop élevée (max: {max_val})"
            print(ErrorFormatter.format_error("validation", error_msg))
            sys.exit(1)

        return numeric_value

    def validate_input_integer(self, value: str, field_name: str,
                             min_val: int = 1, max_val: int = 1000) -> int:
        """
        Valide une entrée entière.

        Args:
            value: Valeur à valider
            field_name: Nom du champ pour les messages d'erreur
            min_val: Valeur minimale
            max_val: Valeur maximale

        Returns:
            int: Valeur validée

        Raises:
            SystemExit: Si la validation échoue
        """
        try:
            int_value = int(value)
        except ValueError:
            error_msg = f"La valeur '{value}' n'est pas un entier valide pour {field_name}"
            print(ErrorFormatter.format_error("validation", error_msg))
            sys.exit(1)

        if int_value < min_val:
            error_msg = f"La valeur pour {field_name} doit être supérieure à {min_val}"
            print(ErrorFormatter.format_error("validation", error_msg))
            sys.exit(1)

        if int_value > max_val:
            error_msg = f"La valeur pour {field_name} semble trop élevée (max: {max_val})"
            print(ErrorFormatter.format_error("validation", error_msg))
            sys.exit(1)

        return int_value