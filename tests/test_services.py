"""Tests pour les services métier."""

import pytest
from datetime import datetime, timedelta
from unittest.mock import patch

from src.models.stock import Stock, Consumption
from src.services.stock_manager import StockManager, InsufficientStockError, InvalidDataError
from src.services.calculator import StockCalculator, InsufficientDataError


class TestStockManager:
    """Tests pour la classe StockManager."""

    def setup_method(self):
        """Initialise les tests."""
        self.manager = StockManager()

    def test_initialize_stock(self):
        """Test l'initialisation d'un stock."""
        stock = self.manager.initialize_stock(1000.0)

        assert stock.total_kg == 1000.0
        assert stock.remaining_kg == 1000.0
        assert len(stock.consumptions) == 0
        assert self.manager.get_stock() == stock

    def test_initialize_stock_negative(self):
        """Test qu'un stock négatif est refusé."""
        with pytest.raises(InvalidDataError, match="positive"):
            self.manager.initialize_stock(-100.0)

    def test_initialize_stock_too_large(self):
        """Test qu'un stock trop grand est refusé."""
        with pytest.raises(InvalidDataError, match="trop élevée"):
            self.manager.initialize_stock(20000.0)

    def test_consume_sac_success(self):
        """Test la consommation réussie d'un sac."""
        self.manager.initialize_stock(1000.0)
        consumption = self.manager.consume_sac()

        assert consumption.weight_kg == 15.0
        assert isinstance(consumption.date, datetime)

        stock = self.manager.get_stock()
        assert stock.remaining_kg == 985.0
        assert len(stock.consumptions) == 1

    def test_consume_sac_custom_weight(self):
        """Test la consommation avec poids personnalisé."""
        self.manager.initialize_stock(1000.0)
        consumption = self.manager.consume_sac(weight_kg=20.0)

        assert consumption.weight_kg == 20.0
        stock = self.manager.get_stock()
        assert stock.remaining_kg == 980.0

    def test_consume_sac_insufficient_stock(self):
        """Test la consommation avec stock insuffisant."""
        self.manager.initialize_stock(10.0)  # Moins qu'un sac

        with pytest.raises(InsufficientStockError, match="Stock insuffisant"):
            self.manager.consume_sac()

    def test_consume_sac_no_stock_initialized(self):
        """Test la consommation sans stock initialisé."""
        with pytest.raises(InvalidDataError, match="n'a pas été initialisé"):
            self.manager.consume_sac()

    def test_restock_success(self):
        """Test le réapprovisionnement réussi."""
        self.manager.initialize_stock(1000.0)
        self.manager.consume_sac()  # 985 kg restants

        self.manager.restock(5)  # +5 sacs = +75 kg

        stock = self.manager.get_stock()
        assert stock.total_kg == 1075.0
        assert stock.remaining_kg == 1060.0

    def test_restock_negative_sacs(self):
        """Test qu'un nombre négatif de sacs est refusé."""
        self.manager.initialize_stock(1000.0)

        with pytest.raises(InvalidDataError, match="doit être positif"):
            self.manager.restock(-5)

    def test_restock_no_stock_initialized(self):
        """Test le réapprovisionnement sans stock initialisé."""
        with pytest.raises(InvalidDataError, match="n'a pas été initialisé"):
            self.manager.restock(5)

    def test_get_consumption_history(self):
        """Test la récupération de l'historique des consommations."""
        self.manager.initialize_stock(1000.0)

        # Ajouter quelques consommations
        dates = [
            datetime.now() - timedelta(days=3),
            datetime.now() - timedelta(days=2),
            datetime.now() - timedelta(days=1),
        ]

        for i, date in enumerate(dates):
            with patch('datetime.datetime') as mock_datetime:
                mock_datetime.now.return_value = date
                self.manager.consume_sac()

        history = self.manager.get_consumption_history()
        assert len(history) == 3

        # Test avec limite
        limited_history = self.manager.get_consumption_history(limit=2)
        assert len(limited_history) == 2

        # Vérifier que les plus récents sont en premier
        assert limited_history[0].date >= limited_history[1].date

    def test_get_consumption_history_no_stock(self):
        """Test l'historique sans stock initialisé."""
        history = self.manager.get_consumption_history()
        assert history == []

    def test_validate_quantity_warning(self):
        """Test l'avertissement pour une quantité non multiple de 15."""
        self.manager.initialize_stock(1000.0)

        with patch('src.services.stock_manager.logger') as mock_logger:
            self.manager.consume_sac(weight_kg=16.0)
            mock_logger.warning.assert_called()

    def test_set_stock(self):
        """Test la définition d'un stock."""
        stock = Stock(total_kg=500.0, remaining_kg=450.0)
        self.manager.set_stock(stock)

        assert self.manager.get_stock() == stock


class TestStockCalculator:
    """Tests pour la classe StockCalculator."""

    def setup_method(self):
        """Initialise les tests."""
        self.calculator = StockCalculator()

    def create_test_consumptions(self, count, interval_days=2):
        """Crée des consommations de test."""
        base_date = datetime.now() - timedelta(days=count * interval_days)
        consumptions = []

        for i in range(count):
            date = base_date + timedelta(days=i * interval_days)
            consumptions.append(Consumption(date=date))

        return consumptions

    def test_calculate_frequency_sufficient_data(self):
        """Test le calcul de fréquence avec suffisamment de données."""
        consumptions = self.create_test_consumptions(5, interval_days=2)
        frequency = self.calculator.calculate_consumption_frequency(consumptions)

        assert frequency == 2.0

    def test_calculate_frequency_insufficient_data(self):
        """Test le calcul de fréquence avec données insuffisantes."""
        consumptions = self.create_test_consumptions(1)

        with pytest.raises(InsufficientDataError, match="consommations"):
            self.calculator.calculate_consumption_frequency(consumptions)

    def test_calculate_frequency_uneven_intervals(self):
        """Test le calcul de fréquence avec intervalles inégaux."""
        consumptions = [
            Consumption(datetime.now() - timedelta(days=5)),
            Consumption(datetime.now() - timedelta(days=3)),
            Consumption(datetime.now() - timedelta(days=1)),
        ]
        frequency = self.calculator.calculate_consumption_frequency(consumptions)

        # Médiane de [2, 2] = 2
        assert frequency == 2.0

    def test_calculate_frequency_median_calculation(self):
        """Test le calcul de la médiane pour un nombre pair d'intervalles."""
        consumptions = [
            Consumption(datetime.now() - timedelta(days=7)),
            Consumption(datetime.now() - timedelta(days=5)),
            Consumption(datetime.now() - timedelta(days=2)),
            Consumption(datetime.now() - timedelta(days=1)),
        ]
        frequency = self.calculator.calculate_consumption_frequency(consumptions)

        # Intervalles: [2, 1, 3] -> triés: [1, 2, 3] -> médiane: 2
        assert frequency == 2.0

    def test_estimate_end_date_success(self):
        """Test l'estimation de fin de réussie."""
        consumptions = self.create_test_consumptions(5, interval_days=3)
        stock = Stock(total_kg=1000.0, remaining_kg=460.0, consumptions=consumptions)  # 36 sacs restants

        result = self.calculator.estimate_end_date(stock)

        assert result.remaining_sacs == 460.0 / 15.0
        assert result.frequency_days_per_sac == 3.0
        assert result.confidence_level in ["low", "medium", "high"]
        assert isinstance(result.end_date, datetime)
        assert isinstance(result.days_remaining, int)

    def test_estimate_end_date_insufficient_data(self):
        """Test l'estimation avec données insuffisantes."""
        consumptions = self.create_test_consumptions(1)
        stock = Stock(total_kg=1000.0, remaining_kg=985.0, consumptions=consumptions)

        with pytest.raises(InsufficientDataError, match="Pas assez de données"):
            self.calculator.estimate_end_date(stock)

    def test_calculate_consumption_trends_sufficient_data(self):
        """Test l'analyse des tendances avec suffisamment de données."""
        # Créer des consommations sur 60 jours
        consumptions = []
        base_date = datetime.now() - timedelta(days=60)
        for i in range(20):
            date = base_date + timedelta(days=i * 3)  # Un sac tous les 3 jours
            consumptions.append(Consumption(date=date))

        trends = self.calculator.calculate_consumption_trends(consumptions, window_days=30)

        assert "trend" in trends
        assert "recent_frequency" in trends
        assert "comparison" in trends
        assert trends["recent_consumptions"] > 0

    def test_calculate_consumption_trends_insufficient_recent_data(self):
        """Test l'analyse des tendances avec peu de données récentes."""
        consumptions = self.create_test_consumptions(5, interval_days=10)
        trends = self.calculator.calculate_consumption_trends(consumptions, window_days=30)

        assert trends["trend"] == "insufficient_data"
        assert trends["recent_frequency"] == 0

    def test_calculate_consumption_trends_no_data(self):
        """Test l'analyse des tendances sans données."""
        trends = self.calculator.calculate_consumption_trends([])

        assert trends["trend"] == "unknown"
        assert trends["recent_frequency"] == 0

    def test_calculate_confidence_level_high(self):
        """Test le calcul de confiance élevée."""
        # Créer beaucoup de données sur une longue période
        consumptions = []
        base_date = datetime.now() - timedelta(days=100)
        for i in range(30):
            date = base_date + timedelta(days=i * 3)
            consumptions.append(Consumption(date=date))

        confidence = self.calculator._calculate_confidence_level(consumptions, 3.0)
        assert confidence == "high"

    def test_calculate_confidence_level_medium(self):
        """Test le calcul de confiance moyenne."""
        consumptions = self.create_test_consumptions(15, interval_days=2)
        confidence = self.calculator._calculate_confidence_level(consumptions, 2.0)
        assert confidence == "medium"

    def test_calculate_confidence_level_low(self):
        """Test le calcul de confiance faible."""
        consumptions = self.create_test_consumptions(5, interval_days=2)
        confidence = self.calculator._calculate_confidence_level(consumptions, 2.0)
        assert confidence == "low"

    def test_is_frequency_stable_true(self):
        """Test la détection de stabilité avec fréquence stable."""
        # Créer des consommations très régulières
        consumptions = []
        base_date = datetime.now() - timedelta(days=20)
        for i in range(10):
            date = base_date + timedelta(days=i * 2)  # Exactement 2 jours d'intervalle
            consumptions.append(Consumption(date=date))

        stable = self.calculator._is_frequency_stable(consumptions)
        assert stable == True

    def test_is_frequency_stable_false(self):
        """Test la détection de stabilité avec fréquence variable."""
        # Créer des consommations très irrégulières
        consumptions = [
            Consumption(datetime.now() - timedelta(days=10)),
            Consumption(datetime.now() - timedelta(days=2)),  # 8 jours d'écart
            Consumption(datetime.now() - timedelta(days=1)),  # 1 jour d'écart
            Consumption(datetime.now() - timedelta(days=8)),  # 7 jours d'écart
            Consumption(datetime.now() - timedelta(days=7)),  # 1 jour d'écart
            Consumption(datetime.now() - timedelta(days=6)),  # 1 jour d'écart
        ]

        stable = self.calculator._is_frequency_stable(consumptions)
        assert stable == False

    def test_is_frequency_stable_insufficient_data(self):
        """Test la détection de stabilité avec peu de données."""
        consumptions = self.create_test_consumptions(3)
        stable = self.calculator._is_frequency_stable(consumptions)
        assert stable == False