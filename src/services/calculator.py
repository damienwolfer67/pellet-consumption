"""Service de calcul pour les estimations de stock."""

import logging
from datetime import datetime, timedelta
from typing import List, Optional

from ..config.settings import settings
from ..models.stock import Stock, Consumption, EstimationResult

logger = logging.getLogger(__name__)


class InsufficientDataError(Exception):
    """Exception levée quand il n'y a pas assez de données pour une estimation."""
    pass


class StockCalculator:
    """Service de calcul pour les estimations de fin de stock."""

    def __init__(self):
        """Initialise le calculateur."""
        logger.info("StockCalculator initialisé")

    def calculate_consumption_frequency(self, consumptions: List[Consumption]) -> float:
        """
        Calcule la fréquence moyenne de consommation en jours par sac.

        Args:
            consumptions: Liste des consommations

        Returns:
            float: Fréquence moyenne en jours par sac

        Raises:
            InsufficientDataError: Si pas assez de données
        """
        if len(consumptions) < settings.min_consumptions_for_estimation:
            raise InsufficientDataError(
                f"Il faut au moins {settings.min_consumptions_for_estimation} "
                f"consommations pour calculer la fréquence"
            )

        # Trier par date
        sorted_consumptions = sorted(consumptions, key=lambda c: c.date)

        # Calculer les intervalles
        intervals = []
        for i in range(1, len(sorted_consumptions)):
            prev_date = sorted_consumptions[i-1].date
            curr_date = sorted_consumptions[i].date
            interval = (curr_date - prev_date).days
            if interval > 0:  # Ignorer les intervalles négatifs ou nuls
                intervals.append(interval)

        if not intervals:
            raise InsufficientDataError("Aucun intervalle valide trouvé")

        # Utiliser la médiane pour éviter les valeurs extrêmes
        intervals.sort()
        median_index = len(intervals) // 2

        if len(intervals) % 2 == 0:
            # Moyenne des deux valeurs centrales
            frequency = (intervals[median_index - 1] + intervals[median_index]) / 2
        else:
            frequency = intervals[median_index]

        logger.info(f"Fréquence calculée: {frequency:.1f} jours/sac")
        return frequency

    def estimate_end_date(self, stock: Stock) -> EstimationResult:
        """
        Estime la date de fin de stock.

        Args:
            stock: État actuel du stock

        Returns:
            EstimationResult: Résultat détaillé de l'estimation

        Raises:
            InsufficientDataError: Si pas assez de données
        """
        if len(stock.consumptions) < settings.min_consumptions_for_estimation:
            raise InsufficientDataError(
                f"Pas assez de données pour estimer la fin de stock "
                f"(minimum: {settings.min_consumptions_for_estimation} consommations)"
            )

        try:
            frequency = self.calculate_consumption_frequency(stock.consumptions)
        except InsufficientDataError:
            raise

        remaining_sacs = stock.remaining_sacs

        # Estimer la date de fin
        last_consumption = max(stock.consumptions, key=lambda c: c.date)
        estimated_end = last_consumption.date + timedelta(days=frequency * remaining_sacs)

        # Calculer les jours restants
        days_remaining = (estimated_end - datetime.now()).days

        # Calculer le niveau de confiance
        confidence_level = self._calculate_confidence_level(stock.consumptions, frequency)

        result = EstimationResult(
            end_date=estimated_end,
            days_remaining=days_remaining,
            frequency_days_per_sac=frequency,
            remaining_sacs=remaining_sacs,
            confidence_level=confidence_level
        )

        logger.info(
            f"Estimation calculée: fin le {estimated_end.strftime('%d/%m/%Y')}, "
            f"confiance {confidence_level}"
        )

        return result

    def calculate_consumption_trends(self, consumptions: List[Consumption],
                                   window_days: int = 30) -> dict:
        """
        Analyse les tendances de consommation récentes.

        Args:
            consumptions: Liste des consommations
            window_days: Fenêtre d'analyse en jours

        Returns:
            dict: Informations sur les tendances
        """
        if not consumptions:
            return {"trend": "unknown", "recent_frequency": 0, "comparison": 0}

        cutoff_date = datetime.now() - timedelta(days=window_days)
        recent_consumptions = [c for c in consumptions if c.date >= cutoff_date]

        if len(recent_consumptions) < 2:
            return {"trend": "insufficient_data", "recent_frequency": 0, "comparison": 0}

        try:
            recent_frequency = self.calculate_consumption_frequency(recent_consumptions)
        except InsufficientDataError:
            return {"trend": "insufficient_data", "recent_frequency": 0, "comparison": 0}

        # Comparer avec la fréquence globale
        try:
            global_frequency = self.calculate_consumption_frequency(consumptions)
            comparison = recent_frequency / global_frequency if global_frequency > 0 else 1

            if comparison < 0.8:
                trend = "accelerating"  # Consommation plus fréquente
            elif comparison > 1.2:
                trend = "slowing"  # Consommation moins fréquente
            else:
                trend = "stable"
        except InsufficientDataError:
            trend = "unknown"
            comparison = 0

        return {
            "trend": trend,
            "recent_frequency": recent_frequency,
            "comparison": comparison,
            "recent_consumptions": len(recent_consumptions),
            "total_consumptions": len(consumptions)
        }

    def _calculate_confidence_level(self, consumptions: List[Consumption],
                                  frequency: float) -> str:
        """
        Calcule le niveau de confiance de l'estimation.

        Args:
            consumptions: Liste des consommations
            frequency: Fréquence calculée

        Returns:
            str: Niveau de confiance ("low", "medium", "high")
        """
        # Facteurs influençant la confiance
        num_consumptions = len(consumptions)
        time_span_days = (max(c.date for c in consumptions) -
                         min(c.date for c in consumptions)).days

        # Plus de données = plus de confiance
        if num_consumptions >= 20 and time_span_days >= 60:
            # Stabilité de la fréquence
            if self._is_frequency_stable(consumptions):
                return "high"
            else:
                return "medium"

        elif num_consumptions >= 10 and time_span_days >= 30:
            return "medium"

        else:
            return "low"

    def _is_frequency_stable(self, consumptions: List[Consumption],
                           tolerance: float = 0.3) -> bool:
        """
        Vérifie si la fréquence de consommation est stable.

        Args:
            consumptions: Liste des consommations
            tolerance: Tolérance de variation (30% par défaut)

        Returns:
            bool: True si la fréquence est stable
        """
        if len(consumptions) < 6:
            return False

        # Calculer les fréquences par fenêtres glissantes
        sorted_consumptions = sorted(consumptions, key=lambda c: c.date)

        # Diviser en deux périodes
        mid_point = len(sorted_consumptions) // 2
        first_half = sorted_consumptions[:mid_point]
        second_half = sorted_consumptions[mid_point:]

        try:
            freq_first = self.calculate_consumption_frequency(first_half)
            freq_second = self.calculate_consumption_frequency(second_half)

            # Comparer les fréquences
            if freq_first > 0:
                variation = abs(freq_second - freq_first) / freq_first
                return variation <= tolerance

        except InsufficientDataError:
            return False

        return False