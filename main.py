#!/usr/bin/env python3
"""Point d'entrée principal pour Pellet Budget Tracker v2.0."""

import logging
import os
import sys
from pathlib import Path

# Ajouter le répertoire src au Python path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.cli.commands import PelletTrackerCLI
from src.cli.interactive import InteractiveMenu
from src.config.settings import get_log_file_path
from typing import Optional


def setup_logging():
    """Configure le système de logging."""
    log_file = get_log_file_path()

    # Créer le répertoire des logs si nécessaire
    log_file.parent.mkdir(parents=True, exist_ok=True)

    # Configuration du logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler(sys.stdout)  # Afficher les logs dans la console aussi
        ]
    )

    logger = logging.getLogger(__name__)
    logger.info("Pellet Budget Tracker v2.0 démarré")


def show_help():
    """Affiche l'aide complète."""
    help_text = """
🎯 Pellet Budget Tracker v2.0 - Système moderne de suivi de pellets

📋 Modes d'utilisation:

🖥️  MODE INTERACTIF (Recommandé):
  python3 main.py interactive     # Lance l'interface avec menus
  python3 main.py i               # Alias rapide
  python3 main.py menu            # Alias

⌨️  MODE COMMANDES DIRECTES:
  init <kg>              Initialise le stock avec le poids total en kg
  consume [date]          Enregistre la consommation d'un sac (15kg)
  restock <nb_sacs>      Ajoute des sacs au stock existant
  status                 Affiche l'état actuel du stock
  estimate               Calcule la date estimée de fin de stock
  history [limit]        Affiche l'historique des consommations
  info                   Affiche des informations sur le système
  help                   Affiche cette aide

📖 Exemples d'utilisation:
  python3 main.py interactive                 # Interface interactive
  python3 main.py init 1000                   # Initialiser 1000kg
  python3 main.py consume                     # Consommer maintenant
  python3 main.py consume "2025-11-09 14:30" # Consommer à une date précise
  python3 main.py consume "09/11/2025 08:00" # Autre format de date
  python3 main.py restock 20                  # Ajouter 20 sacs
  python3 main.py status                      # Voir l'état
  python3 main.py estimate                    # Estimer la fin

💡 Formats de date acceptés:
  - YYYY-MM-DD HH:MM    (2025-11-09 14:30)
  - DD/MM/YYYY HH:MM    (09/11/2025 14:30)
  - YYYY-MM-DD          (2025-11-09 minuit)
  - DD/MM/YYYY          (09/11/2025 minuit)

💡 Astuces:
  • Mode interactif: idéal pour les débutants, navigation par menus
  • Mode commandes: rapide pour les utilisateurs expérimentés
  • Utilisez 'consume' après chaque sac utilisé
  • Les données sont automatiquement sauvegardées
  • Les estimations deviennent précises après 2+ consommations

🔧 Configuration:
  • Logs: pellet_tracker.log
  • Données: stock.json
  • Sauvegardes: backups/ (automatique)

⚡ Makefile (développeurs):
  make interactive                 # Lance l'interface interactive
  make init STOCK=1000            # Initialiser via Make
  make status                     # Statut via Make
"""
    print(help_text)


def run_interactive_mode(stock_file: Optional[str] = None):
    """Lance le mode interactif."""
    try:
        interactive_menu = InteractiveMenu(stock_file)
        interactive_menu.run()
    except KeyboardInterrupt:
        print("\n\n👋 Au revoir!")
    except Exception as e:
        logger.error(f"Erreur dans le mode interactif: {e}", exc_info=True)
        print(f"❌ Erreur: {e}")
        print("Consultez les logs pour plus de détails")


def main():
    """Fonction principale du programme."""
    setup_logging()
    logger = logging.getLogger(__name__)

    try:
        # Récupérer le fichier de stock depuis les variables d'environnement
        stock_file = os.environ.get('STOCK_FILE')
        cli = PelletTrackerCLI(stock_file)

        if len(sys.argv) < 2:
            show_help()
            return

        command = sys.argv[1].lower()

        # Mode interactif
        if command in ["interactive", "i", "menu", "-i", "--interactive"]:
            run_interactive_mode(stock_file)
            return

        if command == "help" or command == "-h" or command == "--help":
            show_help()

        elif command == "init":
            if len(sys.argv) != 3:
                print("❌ Usage: python3 main.py init <kg>")
                sys.exit(1)
            total_kg = cli.validate_input_numeric(sys.argv[2], "stock total")
            cli.init_stock(total_kg)

        elif command == "consume":
            date_arg = None
            if len(sys.argv) > 2:
                date_arg = sys.argv[2]

            try:
                if date_arg:
                    consumption_date = cli.stock_manager.parse_datetime(date_arg)
                    cli.consume_sac(consumption_date=consumption_date)
                else:
                    cli.consume_sac()
            except Exception as e:
                print(f"❌ Erreur: {e}")
                print("💡 Formats acceptés: YYYY-MM-DD HH:MM, DD/MM/YYYY HH:MM, ou YYYY-MM-DD")
                print("   Exemple: python3 main.py consume '2025-11-09 14:30'")
                sys.exit(1)

        elif command == "restock":
            if len(sys.argv) != 3:
                print("❌ Usage: python3 main.py restock <nb_sacs>")
                sys.exit(1)
            nb_sacs = cli.validate_input_integer(sys.argv[2], "nombre de sacs")
            cli.restock(nb_sacs)

        elif command == "status":
            cli.show_status()

        elif command == "estimate":
            cli.show_estimate()

        elif command == "history":
            limit = 20  # Valeur par défaut
            if len(sys.argv) > 2:
                limit = cli.validate_input_integer(sys.argv[2], "limite d'historique", 1, 100)
            cli.show_history(limit)

        elif command == "info":
            cli.show_info()

        else:
            print(f"❌ Commande inconnue: {command}")
            print("Utilisez 'python3 main.py help' pour voir les commandes disponibles")
            sys.exit(1)

    except KeyboardInterrupt:
        print("\n\n⚠️  Opération annulée par l'utilisateur")
        sys.exit(130)  # Code standard pour interruption

    except Exception as e:
        logger.error(f"Erreur inattendue: {e}", exc_info=True)
        print(f"❌ Erreur inattendue: {e}")
        print("Consultez les logs pour plus de détails")
        sys.exit(1)


if __name__ == "__main__":
    main()