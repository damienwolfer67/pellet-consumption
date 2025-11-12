"""Pellet Budget Tracker - Un système moderne de suivi de consommation de pellets."""

__version__ = "2.0.0"
__author__ = "Pellet Budget Team"
__description__ = "Système de suivi de consommation de pellets avec estimation de fin de stock"

from .models.stock import Stock, Consumption
from .services.stock_manager import StockManager
from .services.calculator import StockCalculator

__all__ = [
    "Stock",
    "Consumption",
    "StockManager",
    "StockCalculator",
]