"""Modèles de données pour la gestion du stock de pellets."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List

from pydantic import BaseModel, validator


@dataclass
class Consumption:
    """Représente une consommation de sac de pellets."""
    date: datetime
    weight_kg: float = 15.0  # Poids fixe par défaut

    def __post_init__(self):
        """Validation post-initialisation."""
        if self.weight_kg <= 0:
            raise ValueError("Le poids doit être positif")
        if self.date > datetime.now():
            raise ValueError("La date de consommation ne peut pas être dans le futur")


class ConsumptionModel(BaseModel):
    """Modèle Pydantic pour la validation des consommations."""
    date: datetime

    @validator('date')
    def date_not_in_future(cls, v):
        if v > datetime.now():
            raise ValueError('La date de consommation ne peut pas être dans le futur')
        return v


class StockModel(BaseModel):
    """Modèle Pydantic pour la validation des données de stock."""
    total_stock_kg: float
    remaining_stock_kg: float
    consumptions: List[ConsumptionModel] = []

    @validator('total_stock_kg', 'remaining_stock_kg')
    def validate_positive_values(cls, v):
        if v < 0:
            raise ValueError('Les valeurs de stock doivent être positives')
        return v

    @validator('remaining_stock_kg')
    def remaining_not_greater_than_total(cls, v, values):
        if 'total_stock_kg' in values and v > values['total_stock_kg']:
            raise ValueError('Le stock restant ne peut pas dépasser le stock total')
        return v


@dataclass
class Stock:
    """Représente l'état complet du stock de pellets."""
    total_kg: float
    remaining_kg: float
    consumptions: List[Consumption] = field(default_factory=list)

    def __post_init__(self):
        """Validation post-initialisation."""
        if self.total_kg < 0:
            raise ValueError("Le stock total doit être positif")
        if self.remaining_kg < 0:
            raise ValueError("Le stock restant doit être positif")
        if self.remaining_kg > self.total_kg:
            raise ValueError("Le stock restant ne peut pas dépasser le stock total")

    @property
    def consumed_kg(self) -> float:
        """Calcule le poids total consommé."""
        return self.total_kg - self.remaining_kg

    @property
    def consumed_sacs(self) -> int:
        """Calcule le nombre de sacs consommés."""
        return len(self.consumptions)

    @property
    def remaining_sacs(self) -> float:
        """Calcule le nombre de sacs restants."""
        return self.remaining_kg / 15.0  # Poids fixe de 15kg par sac


@dataclass
class EstimationResult:
    """Résultat d'une estimation de fin de stock."""
    end_date: datetime
    days_remaining: int
    frequency_days_per_sac: float
    remaining_sacs: float
    confidence_level: str  # "low", "medium", "high"

    def __str__(self) -> str:
        """Représentation textuelle de l'estimation."""
        confidence_map = {
            "low": "Faible",
            "medium": "Moyenne",
            "high": "Élevée"
        }
        return (
            f"Date estimée de fin: {self.end_date.strftime('%d/%m/%Y')}\n"
            f"Jours restants: {self.days_remaining}\n"
            f"Fréquence: {self.frequency_days_per_sac:.1f} jours/sac\n"
            f"Sacs restants: {self.remaining_sacs:.1f}\n"
            f"Confiance: {confidence_map.get(self.confidence_level, 'Inconnue')}"
        )