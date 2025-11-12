"""Interface CLI interactive pour Pellet Budget Tracker."""

import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

from ..cli.commands import PelletTrackerCLI
from ..cli.formatters import StockFormatter, EstimationFormatter, ErrorFormatter


class InteractiveMenu:
    """Interface CLI interactive avec menus structurés."""

    def __init__(self, stock_file: Optional[str] = None):
        """
        Initialise l'interface interactive.

        Args:
            stock_file: Chemin du fichier de stockage (optionnel)
        """
        self.cli = PelletTrackerCLI(stock_file)
        self.running = True

    def run(self) -> None:
        """Démarre l'interface interactive."""
        self.show_welcome()
        while self.running:
            self.show_main_menu()

    def show_welcome(self) -> None:
        """Affiche le message de bienvenue."""
        print("\n" + "="*60)
        print("🎯 Pellet Budget Tracker v2.0 - Interface Interactive")
        print("="*60)
        print("📋 Suivi intelligent de votre consommation de pellets")
        print("💡 Utilisez les menus pour naviguer ou entrez 'q' pour quitter")
        print("="*60 + "\n")

    def show_main_menu(self) -> None:
        """Affiche le menu principal."""
        print("\n🏠 MENU PRINCIPAL")
        print("-" * 40)
        print("1. 📊 Gestion du stock")
        print("2. 📈 Estimations et statistiques")
        print("3. 📅 Historique")
        print("4. ℹ️  Informations système")
        print("5. ⚙️  Configuration")
        print("6. ❌ Quitter")
        print("-" * 40)

        choice = self.get_user_input("Choisissez une option (1-6): ",
                                   valid_choices=['1', '2', '3', '4', '5', '6', 'q', 'Q'])

        if choice in ['q', 'Q']:
            self.running = False
            return

        menu_actions = {
            '1': self.stock_management_menu,
            '2': self.estimations_menu,
            '3': self.history_menu,
            '4': self.show_system_info,
            '5': self.configuration_menu,
            '6': self.quit_application
        }

        action = menu_actions.get(choice)
        if action:
            action()

    def stock_management_menu(self) -> None:
        """Menu de gestion du stock."""
        while True:
            print("\n📊 GESTION DU STOCK")
            print("-" * 40)
            print("1. 🆕 Initialiser un nouveau stock")
            print("2. 📦 Consommer un sac")
            print("3. 🔄 Réapprovisionner")
            print("4. 📋 Afficher l'état actuel")
            print("5. 🔙 Retour au menu principal")
            print("-" * 40)

            choice = self.get_user_input("Choisissez une option (1-5): ",
                                       valid_choices=['1', '2', '3', '4', '5', 'q', 'Q'])

            if choice in ['q', 'Q', '5']:
                break

            if choice == '1':
                self.initialize_stock_interactive()
            elif choice == '2':
                self.consume_sac_interactive()
            elif choice == '3':
                self.restock_interactive()
            elif choice == '4':
                self.show_status()

    def estimations_menu(self) -> None:
        """Menu des estimations et statistiques."""
        while True:
            print("\n📈 ESTIMATIONS ET STATISTIQUES")
            print("-" * 40)
            print("1. 🔮 Estimer la fin de stock")
            print("2. 📊 Voir les tendances de consommation")
            print("3. 📈 Statistiques détaillées")
            print("4. 🔙 Retour au menu principal")
            print("-" * 40)

            choice = self.get_user_input("Choisissez une option (1-4): ",
                                       valid_choices=['1', '2', '3', '4', 'q', 'Q'])

            if choice in ['q', 'Q', '4']:
                break

            if choice == '1':
                self.show_estimate()
            elif choice == '2':
                self.show_trends()
            elif choice == '3':
                self.show_detailed_statistics()

    def history_menu(self) -> None:
        """Menu de l'historique."""
        while True:
            print("\n📅 HISTORIQUE")
            print("-" * 40)
            print("1. 📋 Voir l'historique complet")
            print("2. 🔍 Historique personnalisé")
            print("3. 📊 Historique par période")
            print("4. 🔙 Retour au menu principal")
            print("-" * 40)

            choice = self.get_user_input("Choisissez une option (1-4): ",
                                       valid_choices=['1', '2', '3', '4', 'q', 'Q'])

            if choice in ['q', 'Q', '4']:
                break

            if choice == '1':
                self.show_history_full()
            elif choice == '2':
                self.show_history_custom()
            elif choice == '3':
                self.show_history_by_period()

    def configuration_menu(self) -> None:
        """Menu de configuration."""
        while True:
            print("\n⚙️ CONFIGURATION")
            print("-" * 40)
            print("1. 📁 Informations sur les fichiers")
            print("2. 💾 Créer une sauvegarde")
            print("3. 🗑️  Nettoyer les données temporaires")
            print("4. ❓ Aide sur l'utilisation")
            print("5. 🔙 Retour au menu principal")
            print("-" * 40)

            choice = self.get_user_input("Choisissez une option (1-5): ",
                                       valid_choices=['1', '2', '3', '4', '5', 'q', 'Q'])

            if choice in ['q', 'Q', '5']:
                break

            if choice == '1':
                self.show_file_info()
            elif choice == '2':
                self.create_backup()
            elif choice == '3':
                self.cleanup_temporary_files()
            elif choice == '4':
                self.show_help()

    def initialize_stock_interactive(self) -> None:
        """Initialise un stock de manière interactive."""
        print("\n🆕 INITIALISATION DU STOCK")
        print("-" * 40)
        print("Cette action va créer un nouveau stock et remplacer les données existantes.")

        # Afficher l'état actuel s'il existe
        try:
            stock = self.cli.stock_manager.get_stock()
            if stock.total_kg > 0:
                print(f"⚠️  Stock actuel: {stock.total_kg} kg total, {stock.remaining_kg} kg restant")
                confirm = self.get_user_input("Êtes-vous sûr de vouloir continuer? (o/N): ",
                                            valid_choices=['o', 'O', 'n', 'N', ''])
                if confirm.lower() not in ['o', 'oui', 'y', 'yes']:
                    print("❌ Opération annulée")
                    return
        except:
            pass

        total_kg = self.get_numeric_input("Entrez le poids total initial en kg (ex: 1000): ",
                                        min_val=10, max_val=10000)

        try:
            self.cli.init_stock(total_kg)
            print(f"✅ Stock initialisé avec succès à {total_kg} kg")
            self.pause()
        except Exception as e:
            print(f"❌ Erreur lors de l'initialisation: {e}")
            self.pause()

    def consume_sac_interactive(self) -> None:
        """Consomme un sac de manière interactive."""
        print("\n📦 CONSOMMATION D'UN SAC")
        print("-" * 40)

        try:
            stock = self.cli.stock_manager.get_stock()
            if stock.remaining_kg < 15:
                print("❌ Stock insuffisant! Il reste moins d'un sac.")
                print(f"Stock actuel: {stock.remaining_kg:.1f} kg")
                suggestion = f"Utilisez 'Réapprovisionner' dans le menu pour ajouter des sacs."
                print(f"💡 {suggestion}")
                self.pause()
                return

            print(f"Stock actuel: {stock.remaining_kg:.1f} kg ({stock.remaining_sacs:.1f} sacs)")

            # Demander si l'utilisateur veut spécifier une date
            use_custom_date = self.get_user_input("Spécifier une date/heure? ( laisser vide pour maintenant) (O/n): ",
                                                valid_choices=['o', 'O', 'n', 'N', ''])

            consumption_date = None
            if use_custom_date.lower() in ['o', 'oui', 'y', 'yes']:
                date_input = self.get_user_input("Date et heure (format: YYYY-MM-DD HH:MM) : ")
                try:
                    consumption_date = self.cli.stock_manager.parse_datetime(date_input)
                    print(f"📅 Date sélectionnée: {consumption_date.strftime('%d/%m/%Y %H:%M')}")
                except Exception as e:
                    print(f"❌ Erreur de date: {e}")
                    print("💡 Utilisation de l'heure actuelle à la place")
                    consumption_date = None
            else:
                print("🕐 Utilisation de l'heure actuelle")

            confirm = self.get_user_input("Confirmer la consommation d'un sac de 15kg? (O/n): ",
                                        valid_choices=['o', 'O', 'n', 'N', ''])
            if confirm.lower() in ['n', 'non']:
                print("❌ Opération annulée")
                return

            self.cli.consume_sac(consumption_date=consumption_date)
            print("✅ Sac consommé avec succès")
            self.pause()

        except Exception as e:
            print(f"❌ Erreur lors de la consommation: {e}")
            self.pause()

    def restock_interactive(self) -> None:
        """Réapprovisionne de manière interactive."""
        print("\n🔄 RÉAPPROVISIONNEMENT")
        print("-" * 40)

        try:
            stock = self.cli.stock_manager.get_stock()
            print(f"Stock actuel: {stock.total_kg:.1f} kg total, {stock.remaining_kg:.1f} kg restant")

            nb_sacs = self.get_numeric_input("Entrez le nombre de sacs à ajouter (ex: 10): ",
                                           min_val=1, max_val=1000, integer_only=True)

            total_weight = nb_sacs * 15
            new_total = stock.total_kg + total_weight
            new_remaining = stock.remaining_kg + total_weight

            print(f"\n📋 Récapitulatif:")
            print(f"  • Nombre de sacs: {nb_sacs}")
            print(f"  • Poids total: +{total_weight} kg")
            print(f"  • Nouveau stock total: {new_total:.1f} kg")
            print(f"  • Nouveau stock restant: {new_remaining:.1f} kg")

            confirm = self.get_user_input("Confirmer le réapprovisionnement? (O/n): ",
                                        valid_choices=['o', 'O', 'n', 'N', ''])
            if confirm.lower() in ['n', 'non']:
                print("❌ Opération annulée")
                return

            self.cli.restock(nb_sacs)
            print("✅ Réapprovisionnement effectué avec succès")
            self.pause()

        except Exception as e:
            print(f"❌ Erreur lors du réapprovisionnement: {e}")
            self.pause()

    def show_status(self) -> None:
        """Affiche l'état actuel du stock."""
        print("\n📊 ÉTAT ACTUEL DU STOCK")
        print("-" * 40)
        try:
            self.cli.show_status()
        except Exception as e:
            print(f"❌ Erreur: {e}")
        self.pause()

    def show_estimate(self) -> None:
        """Affiche l'estimation de fin de stock."""
        print("\n🔮 ESTIMATION DE FIN DE STOCK")
        print("-" * 40)
        try:
            self.cli.show_estimate()
        except Exception as e:
            print(f"❌ Erreur: {e}")
        self.pause()

    def show_trends(self) -> None:
        """Affiche les tendances de consommation."""
        print("\n📈 TENDANCES DE CONSOMMATION")
        print("-" * 40)
        try:
            stock = self.cli.stock_manager.get_stock()
            if len(stock.consumptions) < 2:
                print("❌ Pas assez de données pour analyser les tendances.")
                print("💡 Consommez au moins 2 sacs pour voir les tendances.")
                self.pause()
                return

            # Analyse des tendances (version simplifiée)
            trends = self.cli.calculator.calculate_consumption_trends(stock.consumptions)

            print(f"📊 Analyse des tendances:")
            print(f"  • Tendance: {trends.get('trend', 'inconnue')}")
            print(f"  • Fréquence récente: {trends.get('recent_frequency', 0):.1f} jours/sac")
            if trends.get('comparison'):
                comp = trends['comparison']
                if comp < 0.8:
                    print(f"  • Évolution: ⚠️ Accélération de la consommation")
                elif comp > 1.2:
                    print(f"  • Évolution: ✅ Ralentissement de la consommation")
                else:
                    print(f"  • Évolution: ➡️ Consommation stable")

        except Exception as e:
            print(f"❌ Erreur: {e}")
        self.pause()

    def show_detailed_statistics(self) -> None:
        """Affiche des statistiques détaillées."""
        print("\n📈 STATISTIQUES DÉTAILLÉES")
        print("-" * 40)
        try:
            stock = self.cli.stock_manager.get_stock()

            print(f"📊 Statistiques générales:")
            print(f"  • Stock total: {stock.total_kg:.1f} kg")
            print(f"  • Stock restant: {stock.remaining_kg:.1f} kg")
            print(f"  • Poids consommé: {stock.consumed_kg:.1f} kg ({stock.consumed_kg/stock.total_kg*100:.1f}%)")
            print(f"  • Nombre de sacs consommés: {stock.consumed_sacs}")
            print(f"  • Nombre de sacs restants: {stock.remaining_sacs:.1f}")

            if stock.consumptions:
                print(f"\n📅 Statistiques de consommation:")
                print(f"  • Première consommation: {min(c.date for c in stock.consumptions).strftime('%d/%m/%Y %H:%M')}")
                print(f"  • Dernière consommation: {max(c.date for c in stock.consumptions).strftime('%d/%m/%Y %H:%M')}")

                if len(stock.consumptions) >= 2:
                    # Calculer la durée totale
                    duration_days = (max(c.date for c in stock.consumptions) -
                                   min(c.date for c in stock.consumptions)).days
                    print(f"  • Période d'analyse: {duration_days} jours")
                    print(f"  • Moyenne par jour: {stock.consumed_kg/duration_days:.2f} kg/jour")

        except Exception as e:
            print(f"❌ Erreur: {e}")
        self.pause()

    def show_history_full(self) -> None:
        """Affiche l'historique complet."""
        print("\n📋 HISTORIQUE COMPLET")
        print("-" * 40)
        try:
            self.cli.show_history(50)  # Limiter à 50 pour la lisibilité
        except Exception as e:
            print(f"❌ Erreur: {e}")
        self.pause()

    def show_history_custom(self) -> None:
        """Affiche un historique personnalisé."""
        print("\n🔍 HISTORIQUE PERSONNALISÉ")
        print("-" * 40)

        limit = self.get_numeric_input("Nombre d'entrées à afficher (1-100, défaut: 20): ",
                                     min_val=1, max_val=100, integer_only=True, default=20)

        try:
            self.cli.show_history(limit)
        except Exception as e:
            print(f"❌ Erreur: {e}")
        self.pause()

    def show_history_by_period(self) -> None:
        """Affiche l'historique par période."""
        print("\n📊 HISTORIQUE PAR PÉRIODE")
        print("-" * 40)
        print("Cette fonctionnalité sera disponible dans une prochaine version!")
        print("💡 Utilisez 'Historique personnalisé' pour filtrer les résultats.")
        self.pause()

    def show_system_info(self) -> None:
        """Affiche les informations système."""
        print("\nℹ️ INFORMATIONS SYSTÈME")
        print("-" * 40)
        try:
            self.cli.show_info()
        except Exception as e:
            print(f"❌ Erreur: {e}")
        self.pause()

    def show_file_info(self) -> None:
        """Affiche des informations sur les fichiers."""
        print("\n📁 INFORMATIONS SUR LES FICHIERS")
        print("-" * 40)
        try:
            file_info = self.cli.storage.get_file_info()

            if file_info['exists']:
                print(f"✅ Fichier de données: {file_info['path']}")
                print(f"   • Taille: {file_info['size_bytes']} octets")
                print(f"   • Modifié: {file_info['modified'].strftime('%d/%m/%Y %H:%M:%S')}")
            else:
                print("❌ Aucun fichier de données trouvé")

            # Vérifier les sauvegardes
            from pathlib import Path
            backup_files = list(Path('.').glob('*_backup_*.json'))
            if backup_files:
                print(f"\n💾 Sauvegardes trouvées: {len(backup_files)}")
                for backup in sorted(backup_files)[-5:]:  # 5 plus récentes
                    stat = backup.stat()
                    size = stat.st_size
                    modified = datetime.fromtimestamp(stat.st_mtime)
                    print(f"   • {backup.name}: {size} octets, {modified.strftime('%d/%m/%Y %H:%M')}")
            else:
                print("\n💾 Aucune sauvegarde trouvée")

        except Exception as e:
            print(f"❌ Erreur: {e}")
        self.pause()

    def create_backup(self) -> None:
        """Crée une sauvegarde."""
        print("\n💾 CRÉATION DE SAUVEGARDE")
        print("-" * 40)
        try:
            import shutil
            from datetime import datetime

            if not Path('stock.json').exists():
                print("❌ Aucun fichier de données à sauvegarder")
                self.pause()
                return

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_file = f"stock_backup_{timestamp}.json"
            shutil.copy2('stock.json', backup_file)

            print(f"✅ Sauvegarde créée: {backup_file}")
            print(f"   • Taille: {Path(backup_file).stat().st_size} octets")

        except Exception as e:
            print(f"❌ Erreur lors de la sauvegarde: {e}")
        self.pause()

    def cleanup_temporary_files(self) -> None:
        """Nettoie les fichiers temporaires."""
        print("\n🗑️ NETTOYAGE DES FICHIERS TEMPORAIRES")
        print("-" * 40)

        confirm = self.get_user_input("Ceci va supprimer les fichiers temporaires. Continuer? (o/N): ",
                                    valid_choices=['o', 'O', 'n', 'N', ''])
        if confirm.lower() not in ['o', 'oui', 'y', 'yes']:
            print("❌ Opération annulée")
            self.pause()
            return

        try:
            import glob
            import os

            patterns = ['*.tmp', '*.temp', '*_backup_*.json', '*.log', '*.pyc']
            deleted_count = 0

            for pattern in patterns:
                files = glob.glob(pattern)
                for file in files:
                    try:
                        os.remove(file)
                        deleted_count += 1
                        print(f"   • Supprimé: {file}")
                    except:
                        pass

            # Nettoyer les répertoires temporaires
            temp_dirs = ['__pycache__', '.pytest_cache', 'htmlcov']
            for dir_name in temp_dirs:
                if Path(dir_name).exists():
                    import shutil
                    shutil.rmtree(dir_name)
                    deleted_count += 1
                    print(f"   • Supprimé: {dir_name}/")

            print(f"✅ Nettoyage terminé: {deleted_count} fichiers/répertoires supprimés")

        except Exception as e:
            print(f"❌ Erreur lors du nettoyage: {e}")
        self.pause()

    def show_help(self) -> None:
        """Affiche l'aide."""
        print("\n❓ AIDE - GUIDE D'UTILISATION")
        print("-" * 40)
        print("🎯 Objectif de l'application:")
        print("   Suivre votre consommation de pellets et estimer la fin de stock")
        print()
        print("📋 Guide d'utilisation:")
        print("   1. Initialisez votre stock avec la quantité totale en kg")
        print("   2. Enregistrez chaque sac consommé (15kg par défaut)")
        print("   3. Réapprovisionnez lorsque nécessaire")
        print("   4. Consultez les estimations pour planifier vos achats")
        print()
        print("🔧 Commandes directes (hors interface interactive):")
        print("   python3 main.py init <kg>     # Initialiser")
        print("   python3 main.py consume       # Consommer")
        print("   python3 main.py restock <n>   # Réapprovisionner")
        print("   python3 main.py status        # Voir l'état")
        print("   python3 main.py estimate      # Estimer")
        print("   python3 main.py help          # Aide")
        print()
        print("⚙️ Makefile (pour les développeurs):")
        print("   make init STOCK=1000          # Initialiser via Make")
        print("   make consume                   # Consommer via Make")
        print("   make status                    # Statut via Make")
        print("   make help                      # Aide Make")
        print()
        print("💡 Conseils:")
        print("   • Consommez un sac = utilisez la commande 'consume'")
        print("   • 1 sac = 15kg (fixe dans l'application)")
        print("   • Les estimations deviennent précises après 2+ consommations")
        print("   • Créez des sauvegardes régulièrement")
        print()
        print("📞 Support:")
        print("   • Consultez les logs dans pellet_tracker.log")
        print("   • Utilisez 'make check' pour vérifier l'installation")

        self.pause()

    def quit_application(self) -> None:
        """Quitte l'application."""
        print("\n👋 AU REVOIR!")
        print("-" * 40)
        print("Merci d'utiliser Pellet Budget Tracker v2.0")
        print("📊 Vos données sont automatiquement sauvegardées")
        print("💡 N'hésitez pas à consulter les logs pour plus d'informations")
        print("="*60)
        self.running = False

    def get_user_input(self, prompt: str, valid_choices: list = None) -> str:
        """
        Récupère une entrée utilisateur avec validation.

        Args:
            prompt: Message à afficher
            valid_choices: Liste des choix valides (optionnel)

        Returns:
            str: Entrée utilisateur validée
        """
        while True:
            try:
                user_input = input(prompt).strip()

                if valid_choices and user_input not in valid_choices:
                    valid_str = ", ".join(valid_choices)
                    print(f"❌ Choix invalide. Options valides: {valid_str}")
                    continue

                return user_input

            except KeyboardInterrupt:
                print("\n\n⚠️  Interruption détectée")
                confirm = input("Quitter l'application? (O/n): ").strip().lower()
                if confirm in ['', 'o', 'oui', 'y', 'yes']:
                    self.quit_application()
                    sys.exit(0)
                else:
                    continue
            except EOFError:
                print("\n\n👋 Au revoir!")
                sys.exit(0)

    def get_numeric_input(self, prompt: str, min_val: float = 0, max_val: float = 10000,
                         integer_only: bool = False, default: int = None) -> float:
        """
        Récupère une entrée numérique avec validation.

        Args:
            prompt: Message à afficher
            min_val: Valeur minimale
            max_val: Valeur maximale
            integer_only: Si True, n'accepte que des entiers
            default: Valeur par défaut si l'utilisateur entre juste

        Returns:
            float: Valeur numérique validée
        """
        while True:
            try:
                user_input = input(prompt).strip()

                if default is not None and user_input == '':
                    return default

                # Validation numérique
                if integer_only:
                    value = int(user_input)
                else:
                    value = float(user_input)

                # Validation des bornes
                if value < min_val:
                    print(f"❌ Valeur trop petite. Minimum: {min_val}")
                    continue
                if value > max_val:
                    print(f"❌ Valeur trop grande. Maximum: {max_val}")
                    continue

                return value

            except ValueError:
                type_str = "entier" if integer_only else "numérique"
                print(f"❌ Veuillez entrer une valeur {type_str} valide")
            except KeyboardInterrupt:
                print("\n⚠️  Opération annulée")
                return None

    def pause(self) -> None:
        """Fait une pause en attendant que l'utilisateur appuie sur Entrée."""
        try:
            input("\nAppuyez sur Entrée pour continuer...")
        except (KeyboardInterrupt, EOFError):
            print("\n")
            self.running = False