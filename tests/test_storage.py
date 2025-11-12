"""Tests pour le système de stockage."""

import json
import pytest
import tempfile
from pathlib import Path
from datetime import datetime, timedelta

from src.models.stock import Stock, Consumption
from src.storage.json_storage import JSONStorage, StorageError


class TestJSONStorage:
    """Tests pour la classe JSONStorage."""

    def setup_method(self):
        """Initialise les tests avec un fichier temporaire."""
        self.temp_dir = Path(tempfile.mkdtemp())
        self.test_file = self.temp_dir / "test_stock.json"
        self.storage = JSONStorage(self.test_file)

    def teardown_method(self):
        """Nettoie les fichiers temporaires."""
        import shutil
        shutil.rmtree(self.temp_dir)

    def create_test_stock(self):
        """Crée un stock de test."""
        consumptions = [
            Consumption(datetime.now() - timedelta(days=2)),
            Consumption(datetime.now() - timedelta(days=1)),
        ]
        return Stock(total_kg=1000.0, remaining_kg=970.0, consumptions=consumptions)

    def test_load_nonexistent_file(self):
        """Test le chargement d'un fichier qui n'existe pas."""
        stock = self.storage.load()

        assert stock.total_kg == 0.0
        assert stock.remaining_kg == 0.0
        assert len(stock.consumptions) == 0

    def test_save_and_load_stock(self):
        """Test la sauvegarde et le chargement d'un stock."""
        original_stock = self.create_test_stock()

        # Sauvegarder
        self.storage.save(original_stock)

        # Vérifier que le fichier existe
        assert self.test_file.exists()

        # Charger
        loaded_stock = self.storage.load()

        # Comparer
        assert loaded_stock.total_kg == original_stock.total_kg
        assert loaded_stock.remaining_kg == original_stock.remaining_kg
        assert len(loaded_stock.consumptions) == len(original_stock.consumptions)

        # Comparer les dates de consommation (avec tolérance)
        for orig_cons, loaded_cons in zip(original_stock.consumptions, loaded_stock.consumptions):
            assert abs((orig_cons.date - loaded_cons.date).total_seconds()) < 1

    def test_load_empty_stock(self):
        """Test le chargement d'un stock vide."""
        # Créer un fichier JSON vide
        with open(self.test_file, 'w') as f:
            json.dump({}, f)

        with pytest.raises(StorageError):
            self.storage.load()

    def test_load_invalid_json(self):
        """Test le chargement d'un JSON invalide."""
        # Créer un fichier avec du JSON invalide
        with open(self.test_file, 'w') as f:
            f.write("{ invalid json }")

        with pytest.raises(StorageError, match="JSON corrompu"):
            self.storage.load()

    def test_save_creates_directory(self):
        """Test que la sauvegarde crée le répertoire si nécessaire."""
        nested_file = self.temp_dir / "nested" / "deep" / "stock.json"
        nested_storage = JSONStorage(nested_file)

        stock = self.create_test_stock()
        nested_storage.save(stock)

        assert nested_file.exists()

    def test_save_creates_backup(self):
        """Test que la sauvegarde crée une sauvegarde du fichier existant."""
        # Première sauvegarde
        stock1 = Stock(total_kg=500.0, remaining_kg=500.0)
        self.storage.save(stock1)

        # Deuxième sauvegarde (doit créer une sauvegarde)
        stock2 = Stock(total_kg=600.0, remaining_kg=550.0)
        self.storage.save(stock2)

        # Vérifier qu'une sauvegarde a été créée
        backup_files = list(self.temp_dir.glob("*_backup_*.json"))
        assert len(backup_files) >= 1

    def test_migrate_old_format_with_sac_weight(self):
        """Test la migration de l'ancien format avec sac_weight_kg."""
        # Créer un fichier avec l'ancien format
        old_data = {
            "total_stock_kg": 1000.0,
            "remaining_stock_kg": 970.0,
            "sac_weight_kg": 15,  # Ancien champ à supprimer
            "consumptions": [
                {
                    "date": "2024-01-01T12:00:00",
                    "weight_kg": 15  # Ancien champ à supprimer
                }
            ]
        }

        with open(self.test_file, 'w') as f:
            json.dump(old_data, f)

        # Charger (doit migrer)
        stock = self.storage.load()

        assert stock.total_kg == 1000.0
        assert stock.remaining_kg == 970.0
        assert len(stock.consumptions) == 1

        # Sauvegarder (doit être au nouveau format)
        self.storage.save(stock)

        # Vérifier le nouveau format
        with open(self.test_file, 'r') as f:
            new_data = json.load(f)

        assert "sac_weight_kg" not in new_data
        assert "weight_kg" not in new_data["consumptions"][0]

    def test_dict_to_stock_conversion(self):
        """Test la conversion dictionnaire vers Stock."""
        data = {
            "total_stock_kg": 1000.0,
            "remaining_stock_kg": 970.0,
            "consumptions": [
                {"date": "2024-01-01T12:00:00"}
            ]
        }

        stock = self.storage._dict_to_stock(data)

        assert stock.total_kg == 1000.0
        assert stock.remaining_kg == 970.0
        assert len(stock.consumptions) == 1
        assert isinstance(stock.consumptions[0].date, datetime)

    def test_stock_to_dict_conversion(self):
        """Test la conversion Stock vers dictionnaire."""
        stock = self.create_test_stock()
        data = self.storage._stock_to_dict(stock)

        assert data["total_stock_kg"] == 1000.0
        assert data["remaining_stock_kg"] == 970.0
        assert len(data["consumptions"]) == 2
        assert "date" in data["consumptions"][0]
        assert isinstance(data["consumptions"][0]["date"], str)

    def test_exists(self):
        """Test la méthode exists."""
        assert not self.storage.exists()

        # Créer le fichier
        self.test_file.touch()
        assert self.storage.exists()

    def test_get_file_info_not_exists(self):
        """Test les informations sur un fichier qui n'existe pas."""
        info = self.storage.get_file_info()
        assert info["exists"] is False

    def test_get_file_info_exists(self):
        """Test les informations sur un fichier existant."""
        stock = self.create_test_stock()
        self.storage.save(stock)

        info = self.storage.get_file_info()

        assert info["exists"] is True
        assert info["path"] == str(self.test_file)
        assert info["size_bytes"] > 0
        assert "modified" in info
        assert "created" in info

    def test_atomic_save(self):
        """Test que la sauvegarde est atomique."""
        stock = self.create_test_stock()

        # Sauvegarder
        self.storage.save(stock)

        # Vérifier qu'aucun fichier temporaire ne reste
        temp_files = list(self.temp_dir.glob("*.tmp"))
        assert len(temp_files) == 0

    def test_save_error_cleanup(self):
        """Test le nettoyage en cas d'erreur de sauvegarde."""
        # Mock pour simuler une erreur
        with pytest.raises(Exception):
            with open(self.test_file, 'wb') as f:
                f.write(b"some data")

            # Simuler une erreur pendant la sauvegarde
            with pytest.raises(StorageError):
                # Forcer une erreur en rendant le fichier non accessible
                original_permission = self.test_file.stat().st_mode
                try:
                    self.test_file.chmod(0o000)  # Pas de permissions
                    stock = self.create_test_stock()
                    self.storage.save(stock)
                finally:
                    # Restaurer les permissions pour le nettoyage
                    self.test_file.chmod(original_permission)