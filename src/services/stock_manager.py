"""Service de gestion du stock de pellets."""

import logging
from datetime import datetime
from typing import List, Optional

from ..config.settings import SAC_WEIGHT_KG
from ..models.stock import Stock, Consumption

logger = logging.getLogger(__name__)


class InsufficientStockError(Exception):
    """Exception levée quand le stock est insuffisant pour une consommation."""
    pass


class InvalidDataError(Exception):
    """Exception levée quand les données sont invalides."""
    pass


class StockManager:
    """Service principal de gestion du stock de pellets."""

    def __init__(self):
        """Initialise le gestionnaire de stock."""
        self._stock: Optional[Stock] = None
        logger.info("StockManager initialisé")

    def initialize_stock(self, total_kg: float) -> Stock:
        """
        Initialise un nouveau stock.

        Args:
            total_kg: Poids total initial en kilogrammes

        Returns:
            Stock: Le nouveau stock initialisé

        Raises:
            InvalidDataError: Si la quantité est invalide
        """
        self._validate_quantity(total_kg)

        self._stock = Stock(
            total_kg=total_kg,
            remaining_kg=total_kg,
            consumptions=[]
        )

        logger.info(f"Stock initialisé avec {total_kg} kg")
        return self._stock

    def consume_sac(self, weight_kg: float = SAC_WEIGHT_KG,
                   consumption_date: Optional[datetime] = None) -> Consumption:
        """
        Enregistre la consommation d'un sac.

        Args:
            weight_kg: Poids du sac consommé
            consumption_date: Date et heure de la consommation (None = maintenant)

        Returns:
            Consumption: La consommation enregistrée

        Raises:
            InsufficientStockError: Si le stock est insuffisant
            InvalidDataError: Si les données sont invalides
        """
        self._validate_quantity(weight_kg)

        if not self._stock:
            raise InvalidDataError("Le stock n'a pas été initialisé")

        if self._stock.remaining_kg < weight_kg:
            raise InsufficientStockError(
                f"Stock insuffisant: {self._stock.remaining_kg} kg disponible, "
                f"{weight_kg} kg demandé"
            )

        # Utiliser la date fournie ou l'heure actuelle
        if consumption_date is None:
            consumption_date = datetime.now()

        # Valider que la date n'est pas trop dans le futur (max 1h)
        time_diff = consumption_date - datetime.now()
        if time_diff.total_seconds() > 3600:  # Plus d'une heure dans le futur
            raise InvalidDataError("La date de consommation ne peut pas être plus d'une heure dans le futur")

        consumption = Consumption(date=consumption_date, weight_kg=weight_kg)

        self._stock.consumptions.append(consumption)
        self._stock.remaining_kg -= weight_kg

        logger.info(
            f"Sac consommé: {weight_kg} kg à {consumption_date.strftime('%d/%m/%Y %H:%M')}, "
            f"stock restant: {self._stock.remaining_kg} kg"
        )

        return consumption

    def restock(self, nb_sacs: int, weight_per_sac: float = SAC_WEIGHT_KG) -> None:
        """
        Ajoute des sacs au stock existant.

        Args:
            nb_sacs: Nombre de sacs à ajouter
            weight_per_sac: Poids par sac

        Raises:
            InvalidDataError: Si les données sont invalides
        """
        if nb_sacs <= 0:
            raise InvalidDataError("Le nombre de sacs doit être positif")

        self._validate_quantity(weight_per_sac)

        if not self._stock:
            raise InvalidDataError("Le stock n'a pas été initialisé")

        total_weight_added = nb_sacs * weight_per_sac

        self._stock.total_kg += total_weight_added
        self._stock.remaining_kg += total_weight_added

        logger.info(
            f"Réapprovisionnement: {nb_sacs} sacs ajoutés, "
            f"+{total_weight_added} kg, "
            f"nouveau total: {self._stock.total_kg} kg"
        )

    def get_stock(self) -> Stock:
        """
        Retourne l'état actuel du stock.

        Returns:
            Stock: L'état actuel du stock

        Raises:
            InvalidDataError: Si le stock n'a pas été initialisé
        """
        if not self._stock:
            raise InvalidDataError("Le stock n'a pas été initialisé")
        return self._stock

    def set_stock(self, stock: Stock) -> None:
        """
        Définit l'état du stock (utilisé pour le chargement depuis la persistence).

        Args:
            stock: L'état du stock à définir
        """
        self._stock = stock
        logger.info(f"Stock chargé: {stock.total_kg} kg total, {stock.remaining_kg} kg restant")

    def get_consumption_history(self, limit: Optional[int] = None) -> List[Consumption]:
        """
        Retourne l'historique des consommations.

        Args:
            limit: Nombre maximum de consommations à retourner

        Returns:
            List[Consumption]: La liste des consommations
        """
        if not self._stock:
            return []

        consumptions = sorted(self._stock.consumptions, key=lambda c: c.date, reverse=True)

        if limit:
            consumptions = consumptions[:limit]

        return consumptions

    def _validate_quantity(self, quantity: float) -> None:
        """
        Valide une quantité en kilogrammes.

        Args:
            quantity: La quantité à valider

        Raises:
            InvalidDataError: Si la quantité est invalide
        """
        if quantity <= 0:
            raise InvalidDataError("La quantité doit être positive")
        if quantity > 10000:  # Validation réaliste
            raise InvalidDataError("La quantité semble trop élevée (max: 10000 kg)")

        # Vérifier que c'est un multiple du poids de sac standard
        if abs(quantity % SAC_WEIGHT_KG) > 0.01:  # Tolérance de 10g
            logger.warning(
                f"La quantité {quantity} kg n'est pas un multiple de {SAC_WEIGHT_KG} kg"
            )

    def parse_datetime(self, date_str: str) -> datetime:
        """
        Parse une chaîne de caractères en datetime.

        Args:
            date_str: Chaîne de caractères au format 'Y-m-d H:i' ou 'Y-m-d'

        Returns:
            datetime: L'objet datetime parsé

        Raises:
            InvalidDataError: Si le format est invalide
        """
        if not date_str or date_str.strip() == "":
            return datetime.now()

        date_str = date_str.strip()

        # Formats supportés
        formats = [
            "%Y-%m-%d %H:%M",  # 2025-11-09 14:30
            "%Y-%m-%d %H:%M:%S",  # 2025-11-09 14:30:15
            "%Y-%m-%d",  # 2025-11-09 (utilise minuit)
            "%d/%m/%Y %H:%M",  # 09/11/2025 14:30
            "%d/%m/%Y %H:%M:%S",  # 09/11/2025 14:30:15
            "%d/%m/%Y",  # 09/11/2025
            "%d-%m-%Y %H:%M",  # 09-11-2025 14:30
            "%d-%m-%Y",  # 09-11-2025
        ]

        for fmt in formats:
            try:
                parsed_date = datetime.strptime(date_str, fmt)

                # Si seule la date est fournie, utiliser minuit
                if fmt in ["%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"]:
                    parsed_date = parsed_date.replace(hour=0, minute=0, second=0)

                return parsed_date
            except ValueError:
                continue

        raise InvalidDataError(
            f"Format de date invalide. Formats acceptés: "
            f"YYYY-MM-DD HH:MM, DD/MM/YYYY HH:MM, ou simplement YYYY-MM-DD"
        )