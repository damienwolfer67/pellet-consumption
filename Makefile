# Makefile pour Pellet Budget Tracker v2.0
# Architecture moderne avec tests et qualité de code

# Variables
PYTHON = python3
MAIN_SCRIPT = main.py
LEGACY_SCRIPT = pellet_tracker.py

# Valeurs par défaut
STOCK ?= 1000
SAC ?= 1

# Environnement
VENV_DIR = venv
VENV_ACTIVATE = $(VENV_DIR)/bin/activate
PYTHON_VENV = $(VENV_DIR)/bin/python3

# Couleurs pour une meilleure lisibilité
YELLOW = \033[1;33m
GREEN = \033[1;32m
BLUE = \033[1;34m
RED = \033[1;31m
CYAN = \033[1;36m
MAGENTA = \033[1;35m
NC = \033[0m # No Color

# Vérifier si nous utilisons l'environnement virtuel
ifneq ($(wildcard $(VENV_ACTIVATE)),)
    PYTHON = $(PYTHON_VENV)
    VENV_PREFIX = source $(VENV_ACTIVATE) &&
else
    VENV_PREFIX =
endif

# Cible par défaut
.PHONY: help
help: ## Affiche ce message d'aide
	@echo "$(BLUE)=== Pellet Budget Tracker v2.0 - Aide ===$(NC)"
	@echo ""
	@echo "$(CYAN)🚀 Commandes principales :$(NC)"
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  $(GREEN)%-18s$(NC) %s\n", $$1, $$2}' $(MAKEFILE_LIST) | grep -E "(init|consume|restock|status|estimate|history|info|interactive)"
	@echo ""
	@echo "$(CYAN)🔧 Commandes de développement :$(NC)"
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  $(GREEN)%-18s$(NC) %s\n", $$1, $$2}' $(MAKEFILE_LIST) | grep -E "(setup|test|lint|format|clean|install)"
	@echo ""
	@echo "$(CYAN)💾 Commandes de données :$(NC)"
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  $(GREEN)%-18s$(NC) %s\n", $$1, $$2}' $(MAKEFILE_LIST) | grep -E "(backup|data|reset)"
	@echo ""
	@echo "$(YELLOW)Exemples d'utilisation :$(NC)"
	@echo "  make interactive       $(NC)# Lance l'interface interactive (🌟)"
	@echo "  make init STOCK=990    $(NC)# Initialise avec 990kg"
	@echo "  make consume           $(NC)# Consomme un sac"
	@echo "  make restock SAC=10    $(NC)# Ajoute 10 sacs"
	@echo "  make status            $(NC)# Affiche l'état"
	@echo "  make estimate          $(NC)# Estime la fin de stock"
	@echo "  make test              $(NC)# Lance les tests"
	@echo "  make setup             $(NC)# Configure l'environnement"

# Commandes principales (utilisent main.py)
.PHONY: init
init: ## Initialise le stock (usage: make init STOCK=<kg>)
	@if [ -z "$(STOCK)" ]; then \
		echo "$(RED)Erreur: Veuillez spécifier la quantité en kg$(NC)"; \
		echo "$(YELLOW)Usage: make init STOCK=<kilogrammes>$(NC)"; \
		exit 1; \
	fi
	@echo "$(BLUE)Initialisation du stock de $(STOCK)kg...$(NC)"
	$(VENV_PREFIX) $(PYTHON) $(MAIN_SCRIPT) init $(STOCK)

.PHONY: consume
consume: ## Enregistre la consommation d'un sac
	@echo "$(BLUE)Enregistrement de la consommation d'un sac...$(NC)"
	$(VENV_PREFIX) $(PYTHON) $(MAIN_SCRIPT) consume

# Réapprovisionner
.PHONY: restock
restock: ## Ajoute des sacs au stock (usage: make restock SAC=<nombre>)
	@if [ -z "$(SAC)" ]; then \
		echo "$(RED)Erreur: Veuillez spécifier le nombre de sacs$(NC)"; \
		echo "$(YELLOW)Usage: make restock SAC=<nombre>$(NC)"; \
		exit 1; \
	fi
	@echo "$(BLUE)Réapprovisionnement de $(SAC) sac(s)...$(NC)"
	$(VENV_PREFIX) $(PYTHON) $(MAIN_SCRIPT) restock $(SAC)

# Afficher le statut
.PHONY: status
status: ## Affiche l'état actuel du stock
	@echo "$(BLUE)État actuel du stock :$(NC)"
	$(VENV_PREFIX) $(PYTHON) $(MAIN_SCRIPT) status

# Estimer la fin de stock
.PHONY: estimate
estimate: ## Calcule la date estimée de fin de stock
	@echo "$(BLUE)Calcul de l'estimation de fin de stock...$(NC)"
	$(VENV_PREFIX) $(PYTHON) $(MAIN_SCRIPT) estimate

# Afficher l'historique
.PHONY: history
history: ## Affiche l'historique des consommations
	@echo "$(BLUE)Historique des consommations :$(NC)"
	$(VENV_PREFIX) $(PYTHON) $(MAIN_SCRIPT) history

# Afficher les informations système
.PHONY: info
info: ## Affiche des informations sur le système
	@echo "$(BLUE)Informations système :$(NC)"
	$(VENV_PREFIX) $(PYTHON) $(MAIN_SCRIPT) info

# Lancer l'interface interactive
.PHONY: interactive
interactive: ## Lance l'interface CLI interactive (recommandé)
	@echo "$(BLUE)Lancement de l'interface interactive...$(NC)"
	$(VENV_PREFIX) $(PYTHON) $(MAIN_SCRIPT) interactive

# Alias rapides
.PHONY: s c e r i menu
s: status ## Alias rapide pour 'status'
c: consume ## Alias rapide pour 'consume'
e: estimate ## Alias rapide pour 'estimate'
r: ## Alias rapide pour 'restock' (1 sac par défaut)
	@echo "$(BLUE)Réapprovisionnement de 1 sac...$(NC)"
	$(VENV_PREFIX) $(PYTHON) $(MAIN_SCRIPT) restock 1
i: interactive ## Alias rapide pour 'interactive'
menu: interactive ## Alias pour 'interactive'

# Commandes de développement
.PHONY: setup
setup: ## Configure l'environnement de développement
	@echo "$(BLUE)Configuration de l'environnement de développement...$(NC)"
	@if [ ! -d "$(VENV_DIR)" ]; then \
		echo "$(CYAN)Création de l'environnement virtuel...$(NC)"; \
		$(PYTHON) -m venv $(VENV_DIR); \
	fi
	@echo "$(CYAN)Installation des dépendances...$(NC)"
	$(VENV_PREFIX) pip install --upgrade pip
	$(VENV_PREFIX) pip install -e .[dev]
	@echo "$(CYAN)Installation du package en mode développement...$(NC)"
	$(VENV_PREFIX) pip install -e .
	@echo "$(CYAN)Configuration des fichiers par défaut...$(NC)"
	@if [ ! -f ".env" ]; then \
		cp .env.example .env; \
		echo "$(YELLOW)✓ Fichier .env créé à partir de .env.example$(NC)"; \
	fi
	@echo "$(GREEN)✅ Environnement configuré avec succès!$(NC)"
	@echo ""
	@echo "$(YELLOW)Prochaines étapes :$(NC)"
	@echo "  source $(VENV_ACTIVATE)  $(NC)# Activer l'environnement"
	@echo "  make test                $(NC)# Lancer les tests"
	@echo "  make run                 $(NC)# Démarrer l'application"

.PHONY: test
test: ## Lance les tests unitaires
	@echo "$(BLUE)Lancement des tests...$(NC)"
	$(VENV_PREFIX) python -m pytest tests/ -v --cov=src --cov-report=html --cov-report=term-missing
	@echo "$(GREEN)✅ Tests terminés!$(NC)"

.PHONY: test-watch
test-watch: ## Lance les tests en continu (watchdog)
	@echo "$(BLUE)Lancement des tests en continu...$(NC)"
	$(VENV_PREFIX) python -m pytest-watch tests/ -v --cov=src

.PHONY: test-fast
test-fast: ## Lance les tests sans couverture de code
	@echo "$(BLUE)Lancement des tests rapides...$(NC)"
	$(VENV_PREFIX) python -m pytest tests/ -x -v

.PHONY: lint
lint: ## Vérifie la qualité du code avec les linters
	@echo "$(BLUE)Vérification de la qualité du code...$(NC)"
	$(VENV_PREFIX) python -m flake8 src tests main.py
	$(VENV_PREFIX) python -m mypy src
	@echo "$(GREEN)✅ Code de bonne qualité!$(NC)"

.PHONY: format
format: ## Formate le code avec black et isort
	@echo "$(BLUE)Formatage du code...$(NC)"
	$(VENV_PREFIX) python -m black src tests main.py
	$(VENV_PREFIX) python -m isort src tests main.py
	@echo "$(GREEN)✅ Code formaté!$(NC)"

.PHONY: format-check
format-check: ## Vérifie le formatage du code
	@echo "$(BLUE)Vérification du formatage...$(NC)"
	$(VENV_PREFIX) python -m black --check src tests main.py
	$(VENV_PREFIX) python -m isort --check-only src tests main.py

.PHONY: type-check
type-check: ## Vérifie les types avec mypy
	@echo "$(BLUE)Vérification des types...$(NC)"
	$(VENV_PREFIX) python -m mypy src

.PHONY: security-check
security-check: ## Vérifie la sécurité avec bandit
	@echo "$(BLUE)Vérification de la sécurité...$(NC)"
	$(VENV_PREFIX) python -m bandit -r src main.py

.PHONY: run
run: ## Démarre l'application principale
	@echo "$(BLUE)Démarrage de Pellet Budget Tracker v2.0...$(NC)"
	$(VENV_PREFIX) python $(MAIN_SCRIPT)

.PHONY: install-dev
install-dev: setup ## Alias pour setup

# Commandes de données
.PHONY: data
data: ## Affiche le contenu du fichier stock.json
	@if [ -f "stock.json" ]; then \
		echo "$(BLUE)Contenu du fichier stock.json :$(NC)"; \
		cat stock.json; \
	else \
		echo "$(RED)Le fichier stock.json n'existe pas encore.$(NC)"; \
		echo "$(YELLOW)Utilisez 'make init STOCK=<kg>' pour créer un stock.$(NC)"; \
	fi

.PHONY: backup
backup: ## Crée une sauvegarde de stock.json
	@if [ -f "stock.json" ]; then \
		BACKUP_FILE="stock_backup_$$(date +%Y%m%d_%H%M%S).json"; \
		cp stock.json "$$BACKUP_FILE"; \
		echo "$(GREEN)Sauvegarde créée : $$BACKUP_FILE$(NC)"; \
	else \
		echo "$(RED)Le fichier stock.json n'existe pas.$(NC)"; \
	fi

.PHONY: clean
clean: ## Nettoie les fichiers temporaires
	@echo "$(BLUE)Nettoyage des fichiers temporaires...$(NC)"
	@rm -f stock_backup_*.json
	@rm -f stock_demo.json
	@rm -f *.log
	@rm -f *.tmp
	@rm -f *.pyc
	@rm -rf __pycache__/
	@rm -rf .pytest_cache/
	@rm -rf htmlcov/
	@rm -rf .coverage
	@rm -rf .mypy_cache/
	@echo "$(GREEN)✅ Nettoyage terminé!$(NC)"

.PHONY: clean-all
clean-all: clean ## Nettoyage complet (y compris l'environnement virtuel)
	@echo "$(RED)Suppression de l'environnement virtuel...$(NC)"
	@rm -rf $(VENV_DIR)
	@echo "$(GREEN)✅ Nettoyage complet terminé!$(NC)"

# Vérifications
.PHONY: check
check: ## Vérifie l'installation complète
	@echo "$(BLUE)Vérification de l'installation...$(NC)"
	@if command -v $(PYTHON) >/dev/null 2>&1; then \
		echo "$(GREEN)✓ Python 3 est disponible$(NC)"; \
	else \
		echo "$(RED)✗ Python 3 n'est pas installé$(NC)"; \
		exit 1; \
	fi
	@if [ -f "$(MAIN_SCRIPT)" ]; then \
		echo "$(GREEN)✓ Le script principal existe$(NC)"; \
		if [ -x "$(MAIN_SCRIPT)" ]; then \
			echo "$(GREEN)✓ Le script principal est exécutable$(NC)"; \
		else \
			echo "$(YELLOW)⚠ Le script n'est pas exécutable, exécutez: chmod +x $(MAIN_SCRIPT)$(NC)"; \
		fi; \
	else \
		echo "$(RED)✗ Le script principal n'existe pas$(NC)"; \
		exit 1; \
	fi
	@if [ -d "src" ]; then \
		echo "$(GREEN)✓ Le répertoire src existe$(NC)"; \
	else \
		echo "$(RED)✗ Le répertoire src n'existe pas$(NC)"; \
		exit 1; \
	fi
	@if [ -f "requirements.txt" ]; then \
		echo "$(GREEN)✓ Le fichier requirements.txt existe$(NC)"; \
	else \
		echo "$(YELLOW)⚠ Le fichier requirements.txt n'existe pas$(NC)"; \
	fi
	@echo "$(GREEN)✅ Vérification terminée avec succès!$(NC)"

# Réinitialisation
.PHONY: reset
reset: ## Supprime toutes les données (DANGER!)
	@echo "$(RED)ATTENTION: Cette commande va supprimer toutes vos données!$(NC)"
	@read -p "Êtes-vous sûr de vouloir continuer? (o/N): " confirm && [ "$$confirm" = "o" ] || exit 1
	@rm -f stock.json
	@echo "$(GREEN)Données supprimées. Utilisez 'make init' pour recommencer.$(NC)"

# Démonstration (compatible v2.0)
.PHONY: demo
demo: ## Démontre un flux d'utilisation complet (utilise un fichier temporaire)
	@echo "$(BLUE)=== Démonstration du flux d'utilisation v2.0 ===$(NC)"
	@echo "$(YELLOW)Note: Utilisation d'un fichier de démonstration temporaire$(NC)"
	@echo "$(YELLOW)Vos données actuelles ne seront pas affectées$(NC)"
	@echo ""
	@echo "$(YELLOW)1. Initialisation d'un stock de 150kg...$(NC)"
	STOCK_FILE="stock_demo.json" $(VENV_PREFIX) python $(MAIN_SCRIPT) init 150
	@echo ""
	@echo "$(YELLOW)2. Consommation de 2 sacs...$(NC)"
	STOCK_FILE="stock_demo.json" $(VENV_PREFIX) python $(MAIN_SCRIPT) consume
	sleep 1
	STOCK_FILE="stock_demo.json" $(VENV_PREFIX) python $(MAIN_SCRIPT) consume
	@echo ""
	@echo "$(YELLOW)3. Réapprovisionnement de 5 sacs...$(NC)"
	STOCK_FILE="stock_demo.json" $(VENV_PREFIX) python $(MAIN_SCRIPT) restock 5
	@echo ""
	@echo "$(YELLOW)4. Affichage de l'état actuel...$(NC)"
	STOCK_FILE="stock_demo.json" $(VENV_PREFIX) python $(MAIN_SCRIPT) status
	@echo ""
	@echo "$(YELLOW)5. Estimation de la fin de stock...$(NC)"
	STOCK_FILE="stock_demo.json" $(VENV_PREFIX) python $(MAIN_SCRIPT) estimate
	@echo ""
	@echo "$(YELLOW)6. Affichage de l'historique...$(NC)"
	STOCK_FILE="stock_demo.json" $(VENV_PREFIX) python $(MAIN_SCRIPT) history
	@echo ""
	@echo "$(YELLOW)7. Informations système...$(NC)"
	STOCK_FILE="stock_demo.json" $(VENV_PREFIX) python $(MAIN_SCRIPT) info
	@echo ""
	@echo "$(YELLOW)8. Nettoyage du fichier de démonstration...$(NC)"
	@rm -f stock_demo.json
	@echo "$(GREEN)Démonstration terminée!$(NC)"
	@echo "$(BLUE)Le fichier de démonstration a été supprimé.$(NC)"

# Commandes pour la compatibilité avec l'ancienne version
.PHONY: legacy
legacy: ## Utilise l'ancienne version du script
	@if [ -f "$(LEGACY_SCRIPT)" ]; then \
		echo "$(YELLOW)Utilisation de l'ancienne version...$(NC)"; \
		python3 $(LEGACY_SCRIPT) $(ARGS); \
	else \
		echo "$(RED)L'ancien script $(LEGACY_SCRIPT) n'existe pas.$(NC)"; \
		echo "$(BLUE)Utilisez les commandes modernes avec main.py$(NC)"; \
	fi