"""Tests pour les modèles de données."""

import pytest
from datetime import datetime, timedelta

from src.models.stock import Stock, Consumption, EstimationResult, StockModel, ConsumptionModel


class TestConsumption:
    """Tests pour la classe Consumption."""

    def test_consumption_creation(self):
        """Test la création d'une consommation."""
        date = datetime.now()
        consumption = Consumption(date=date)

        assert consumption.date == date
        assert consumption.weight_kg == 15.0

    def test_consumption_custom_weight(self):
        """Test la création d'une consommation avec poids personnalisé."""
        date = datetime.now()
        consumption = Consumption(date=date, weight_kg=20.0)

        assert consumption.date == date
        assert consumption.weight_kg == 20.0

    def test_consumption_negative_weight(self):
        """Test qu'un poids négatif est refusé."""
        date = datetime.now()
        with pytest.raises(ValueError, match="Le poids doit être positif"):
            Consumption(date=date, weight_kg=-5.0)

    def test_consumption_future_date(self):
        """Test qu'une date future est refusée."""
        future_date = datetime.now() + timedelta(days=1)
        with pytest.raises(ValueError, match="dans le futur"):
            Consumption(date=future_date)


class TestStock:
    """Tests pour la classe Stock."""

    def test_stock_creation(self):
        """Test la création d'un stock."""
        stock = Stock(total_kg=1000.0, remaining_kg=800.0)

        assert stock.total_kg == 1000.0
        assert stock.remaining_kg == 800.0
        assert stock.consumed_kg == 200.0
        assert stock.consumed_sacs == 0
        assert stock.remaining_sacs == 800.0 / 15.0

    def test_stock_with_consumptions(self):
        """Test un stock avec des consommations."""
        consumptions = [
            Consumption(datetime.now() - timedelta(days=2)),
            Consumption(datetime.now() - timedelta(days=1)),
        ]
        stock = Stock(total_kg=1000.0, remaining_kg=970.0, consumptions=consumptions)

        assert stock.consumed_sacs == 2
        assert stock.consumed_kg == 30.0

    def test_stock_negative_total(self):
        """Test qu'un stock total négatif est refusé."""
        with pytest.raises(ValueError, match="Le stock total doit être positif"):
            Stock(total_kg=-100.0, remaining_kg=50.0)

    def test_stock_negative_remaining(self):
        """Test qu'un stock restant négatif est refusé."""
        with pytest.raises(ValueError, match="Le stock restant doit être positif"):
            Stock(total_kg=100.0, remaining_kg=-50.0)

    def test_stock_remaining_greater_than_total(self):
        """Test que le stock restant ne peut pas dépasser le total."""
        with pytest.raises(ValueError, match="ne peut pas dépasser le stock total"):
            Stock(total_kg=100.0, remaining_kg=150.0)

    def test_stock_properties(self):
        """Test les propriétés calculées du stock."""
        consumptions = [
            Consumption(datetime.now() - timedelta(days=3)),
            Consumption(datetime.now() - timedelta(days=2)),
            Consumption(datetime.now() - timedelta(days=1)),
        ]
        stock = Stock(total_kg=1000.0, remaining_kg=955.0, consumptions=consumptions)

        assert stock.consumed_kg == 45.0
        assert stock.consumed_sacs == 3
        assert abs(stock.remaining_sacs - (955.0 / 15.0)) < 0.001


class TestEstimationResult:
    """Tests pour la classe EstimationResult."""

    def test_estimation_result_creation(self):
        """Test la création d'un résultat d'estimation."""
        end_date = datetime.now() + timedelta(days=30)
        result = EstimationResult(
            end_date=end_date,
            days_remaining=30,
            frequency_days_per_sac=2.5,
            remaining_sacs=20.0,
            confidence_level="medium"
        )

        assert result.end_date == end_date
        assert result.days_remaining == 30
        assert result.frequency_days_per_sac == 2.5
        assert result.remaining_sacs == 20.0
        assert result.confidence_level == "medium"

    def test_estimation_result_str(self):
        """Test la représentation textuelle."""
        end_date = datetime(2024, 12, 25)
        result = EstimationResult(
            end_date=end_date,
            days_remaining=30,
            frequency_days_per_sac=2.5,
            remaining_sacs=20.0,
            confidence_level="high"
        )

        str_result = str(result)
        assert "25/12/2024" in str_result
        assert "30" in str_result
        assert "2.5" in str_result
        assert "20.0" in str_result
        assert "Élevée" in str_result


class TestStockModel:
    """Tests pour le modèle Pydantic StockModel."""

    def test_valid_stock_model(self):
        """Test un modèle de stock valide."""
        consumptions = [
            ConsumptionModel(date=datetime.now() - timedelta(days=1)),
            ConsumptionModel(date=datetime.now()),
        ]

        model = StockModel(
            total_stock_kg=1000.0,
            remaining_stock_kg=970.0,
            consumptions=consumptions
        )

        assert model.total_stock_kg == 1000.0
        assert model.remaining_stock_kg == 970.0
        assert len(model.consumptions) == 2

    def test_negative_total_stock(self):
        """Test qu'un stock total négatif est refusé."""
        with pytest.raises(ValueError, match="positives"):
            StockModel(total_stock_kg=-100.0, remaining_stock_kg=50.0)

    def test_negative_remaining_stock(self):
        """Test qu'un stock restant négatif est refusé."""
        with pytest.raises(ValueError, match="positives"):
            StockModel(total_stock_kg=100.0, remaining_stock_kg=-50.0)

    def test_remaining_greater_than_total(self):
        """Test que le stock restant ne peut pas dépasser le total."""
        with pytest.raises(ValueError, match="dépasser le stock total"):
            StockModel(total_stock_kg=100.0, remaining_stock_kg=150.0)

    def test_default_consumptions(self):
        """Test que les consommations ont une valeur par défaut."""
        model = StockModel(total_stock_kg=1000.0, remaining_stock_kg=1000.0)
        assert model.consumptions == []


class TestConsumptionModel:
    """Tests pour le modèle Pydantic ConsumptionModel."""

    def test_valid_consumption_model(self):
        """Test un modèle de consommation valide."""
        date = datetime.now() - timedelta(hours=1)
        model = ConsumptionModel(date=date)

        assert model.date == date

    def test_future_date_consumption(self):
        """Test qu'une consommation future est refusée."""
        future_date = datetime.now() + timedelta(hours=1)
        with pytest.raises(ValueError, match="dans le futur"):
            ConsumptionModel(date=future_date)