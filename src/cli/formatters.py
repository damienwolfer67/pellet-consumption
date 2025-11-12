"""Formateurs pour l'affichage des données dans l'interface CLI."""

from datetime import datetime
from typing import List

from ..models.stock import Stock, Consumption, EstimationResult


class StockFormatter:
    """Formateur pour l'affichage des informations de stock."""

    @staticmethod
    def format_status(stock: Stock) -> str:
        """
        Formate l'état actuel du stock pour l'affichage.

        Args:
            stock: État du stock

        Returns:
            str: État formaté
        """
        lines = [
            "📊 État du stock:",
            f"  Stock total: {stock.total_kg:.1f} kg",
            f"  Stock restant: {stock.remaining_kg:.1f} kg",
            f"  Poids par sac: 15 kg",
            f"  Nombre de sacs consommés: {stock.consumed_sacs}",
            f"  Nombre de sacs restants: {stock.remaining_sacs:.1f}",
            f"  Poids total consommé: {stock.consumed_kg:.1f} kg"
        ]

        if stock.consumptions:
            lines.append("\n📅 Dernières consommations:")
            recent_consumptions = sorted(stock.consumptions,
                                       key=lambda c: c.date, reverse=True)[:5]
            for cons in recent_consumptions:
                date_str = cons.date.strftime('%d/%m/%Y %H:%M')
                lines.append(f"  {date_str} - 15 kg")

        return "\n".join(lines)

    @staticmethod
    def format_consumption_history(consumptions: List[Consumption],
                                 limit: int = 10) -> str:
        """
        Formate l'historique des consommations.

        Args:
            consumptions: Liste des consommations
            limit: Nombre maximum à afficher

        Returns:
            str: Historique formaté
        """
        if not consumptions:
            return "📋 Aucune consommation enregistrée"

        sorted_consumptions = sorted(consumptions, key=lambda c: c.date, reverse=True)
        display_consumptions = sorted_consumptions[:limit]

        lines = [
            f"📋 Historique des consommations ({len(display_consumptions)} plus récentes):",
            "-" * 50
        ]

        for i, cons in enumerate(display_consumptions, 1):
            date_str = cons.date.strftime('%d/%m/%Y %H:%M')
            days_ago = (datetime.now() - cons.date).days
            lines.append(f"  {i:2d}. {date_str} - 15 kg (il y a {days_ago} jours)")

        if len(consumptions) > limit:
            lines.append(f"\n... et {len(consumptions) - limit} plus anciennes")

        return "\n".join(lines)

    @staticmethod
    def format_restock_result(nb_sacs: int, total_weight: float,
                            stock: Stock) -> str:
        """
        Formate le résultat d'un réapprovisionnement.

        Args:
            nb_sacs: Nombre de sacs ajoutés
            total_weight: Poids total ajouté
            stock: Nouvel état du stock

        Returns:
            str: Résultat formaté
        """
        lines = [
            "📦 Réapprovisionnement effectué:",
            f"  Sac(s) ajouté(s): {nb_sacs}",
            f"  Poids total ajouté: {total_weight:.1f} kg",
            f"  Nouveau stock total: {stock.total_kg:.1f} kg",
            f"  Nouveau stock restant: {stock.remaining_kg:.1f} kg",
            f"  Total de sacs disponibles: {stock.remaining_sacs:.1f}"
        ]

        return "\n".join(lines)


class EstimationFormatter:
    """Formateur pour l'affichage des estimations."""

    @staticmethod
    def format_estimation(estimation: EstimationResult, stock: Stock) -> str:
        """
        Formate une estimation de fin de stock.

        Args:
            estimation: Résultat de l'estimation
            stock: État actuel du stock

        Returns:
            str: Estimation formatée
        """
        confidence_map = {
            "low": "🔴 Faible",
            "medium": "🟡 Moyenne",
            "high": "🟢 Élevée"
        }

        confidence_emoji = confidence_map.get(estimation.confidence_level, "❓ Inconnue")

        lines = [
            "🔮 Estimation de fin de stock:",
            "-" * 40,
            f"📅 Date estimée de fin: {estimation.end_date.strftime('%d/%m/%Y')}",
            f"⏳ Jours restants estimés: {estimation.days_remaining}",
            f"📊 Fréquence moyenne: {estimation.frequency_days_per_sac:.1f} jours/sac",
            f"🎯 Sacs restants: {estimation.remaining_sacs:.1f}",
            f"📈 Niveau de confiance: {confidence_emoji}",
            "",
            "📋 Contexte actuel:",
            f"  Stock total: {stock.total_kg:.1f} kg",
            f"  Stock restant: {stock.remaining_kg:.1f} kg",
            f"  Consommations enregistrées: {len(stock.consumptions)}"
        ]

        if estimation.days_remaining < 0:
            lines.append("\n⚠️  Attention: Le stock semble épuisé !")
        elif estimation.days_remaining < 7:
            lines.append("\n⚠️  Attention: Stock faible, pensez à réapprovisionner !")
        elif estimation.days_remaining < 30:
            lines.append("\n💡 Info: Stock moyen, surveillez les consommations.")

        return "\n".join(lines)

    @staticmethod
    def format_insufficient_data_message(min_consumptions: int) -> str:
        """
        Formate un message pour données insuffisantes.

        Args:
            min_consumptions: Nombre minimum de consommations requises

        Returns:
            str: Message formaté
        """
        lines = [
            "📊 Estimation impossible:",
            f"  Il faut au moins {min_consumptions} consommations pour calculer une estimation",
            "  Continuez à enregistrer vos consommations pour obtenir des prédictions",
            "",
            "💡 Conseil: Utilisez la commande 'consume' après chaque sac utilisé"
        ]

        return "\n".join(lines)


class ErrorFormatter:
    """Formateur pour l'affichage des erreurs."""

    @staticmethod
    def format_error(error_type: str, message: str) -> str:
        """
        Formate un message d'erreur.

        Args:
            error_type: Type d'erreur
            message: Message d'erreur

        Returns:
            str: Erreur formatée
        """
        emoji_map = {
            "validation": "⚠️",
            "storage": "💾",
            "insufficient": "📦",
            "general": "❌"
        }

        emoji = emoji_map.get(error_type, "❌")
        return f"{emoji} Erreur: {message}"

    @staticmethod
    def format_success(message: str) -> str:
        """
        Formate un message de succès.

        Args:
            message: Message de succès

        Returns:
            str: Message formaté
        """
        return f"✅ {message}"

    @staticmethod
    def format_info(message: str) -> str:
        """
        Formate un message d'information.

        Args:
            message: Message d'information

        Returns:
            str: Message formaté
        """
        return f"ℹ️  {message}"

    @staticmethod
    def format_warning(message: str) -> str:
        """
        Formate un message d'avertissement.

        Args:
            message: Message d'avertissement

        Returns:
            str: Message formaté
        """
        return f"⚠️  {message}"