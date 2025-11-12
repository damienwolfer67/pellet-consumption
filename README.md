# 🎯 Pellet Budget Tracker v2.0

**Système moderne de suivi de consommation de pellets avec interface interactive et estimations intelligentes**

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Version](https://img.shields.io/badge/Version-2.0.0-red.svg)](CHANGELOG.md)

## 🌟 Nouveautés de la v2.0

- 🖥️ **Interface CLI interactive** avec menus guidés (idéal pour les débutants)
- 📊 **Architecture moderne** avec tests et validation robuste
- 🔮 **Estimations intelligentes** avec niveaux de confiance
- 💾 **Sauvegardes automatiques** et migration des données
- 🎨 **Interface élégante** avec emojis et couleurs
- ⚡ **Double mode d'utilisation** : interactif OU commandes directes

## 🎯 Objectif

Pellet Budget Tracker v2.0 est un outil complet qui permet de :
- ✅ Suivre précisément votre consommation de pellets (15kg par sac)
- ✅ Estimer la date de fin de stock avec analyse de tendances
- ✅ Gérer facilement les réapprovisionnements
- ✅ Analyser vos habitudes de consommation
- ✅ Planifier vos achats de manière proactive
- ✅ Bénéficier d'une interface adaptée à tous les niveaux

## 📋 Prérequis

- Python 3.8+ installé
- pip (gestionnaire de paquets Python)
- Un système Unix/Linux (macOS, Linux, Windows avec WSL)

## 🚀 Installation Rapide

### 1. Clonez le projet
```bash
git clone <repository-url>
cd pellet-budget
```

### 2. Installation des dépendances
```bash
# Installation manuelle (recommandé)
pip3 install pydantic pydantic-settings python-dotenv

# Ou avec le Makefile (automatique)
make install-dev
```

### 3. Vérification de l'installation
```bash
make check
```

## 📖 Modes d'Utilisation

### 🖥️ Mode Interactif (Recommandé pour les débutants)

Lancez l'interface interactive avec menus guidés :

```bash
# Interface complète avec menus
python3 main.py interactive

# Alias rapides
python3 main.py i
python3 main.py menu

# Via Makefile
make interactive
make i
```

**Avantages du mode interactif :**
- 🎯 Navigation intuitive par menus
- ✅ Validation automatique des entrées
- 💡 Aide contextuelle intégrée
- 🛡️ Moins de risques d'erreurs

### ⌨️ Mode Commandes Directes (Pour utilisateurs expérimentés)

Utilisation directe en ligne de commande :

```bash
# Initialisation
python3 main.py init 1000

# Consommation
python3 main.py consume

# Réapprovisionnement
python3 main.py restock 20

# Statut et estimations
python3 main.py status
python3 main.py estimate
python3 main.py history
python3 main.py info
```

### ⚡ Via Makefile (Le plus pratique)

```bash
# Interface interactive (🌟 recommandé)
make interactive

# Commandes principales
make init STOCK=1000      # Initialiser 1000kg
make consume              # Consommer un sac
make restock SAC=20       # Ajouter 20 sacs
make status               # Voir l'état
make estimate             # Estimer la fin
make history              # Voir l'historique

# Alias rapides
make i                     # Interface interactive
make s                     # Statut
make c                     # Consommer
make e                     # Estimer
make r                     # Réapprovisionner (1 sac)
```

## 🎮 Guide de l'Interface Interactive

### 🏠 Menu Principal
```
🎯 Pellet Budget Tracker v2.0 - Interface Interactive
============================================================
🏠 MENU PRINCIPAL
1. 📊 Gestion du stock
2. 📈 Estimations et statistiques
3. 📅 Historique
4. ℹ️  Informations système
5. ⚙️  Configuration
6. ❌ Quitter
```

### 📊 Gestion du Stock
- **🆕 Initialiser** : Créer un nouveau stock
- **📦 Consommer** : Enregistrer l'utilisation d'un sac
- **🔄 Réapprovisionner** : Ajouter des sacs au stock
- **📋 État actuel** : Voir le détail du stock

### 📈 Estimations et Statistiques
- **🔮 Estimation** : Prédire la date de fin de stock
- **📊 Tendances** : Analyser les habitudes de consommation
- **📈 Statistiques** : Voir les détails et pourcentages

### 📅 Historique
- **📋 Historique complet** : Toutes les consommations
- **🔍 Historique personnalisé** : Filtrer par nombre
- **📊 Historique par période** : Analyse temporelle

### ⚙️ Configuration
- **📁 Informations fichiers** : Détails techniques
- **💾 Sauvegardes** : Créer des backups
- **🗑️ Nettoyage** : Supprimer les fichiers temporaires
- **❓ Aide** : Guide d'utilisation complet

## 📊 Fonctionnalités Avancées

### 🔮 Estimations Intelligentes
Le système analyse votre historique pour fournir :
- **Date de fin de stock** avec niveau de confiance (Élevée/Moyenne/Faible)
- **Fréquence moyenne** de consommation en jours par sac
- **Jours restants** estimés
- **Analyse des tendances** (accélération/stabilité/ralentissement)

### 💾 Gestion des Données
- **Sauvegarde automatique** avant chaque modification
- **Migration transparente** des anciennes versions
- **Validation robuste** des données entrées
- **Fichier JSON** lisible et modifiable manuellement

### 📈 Analyse des Tendances
- **Détection des changements** dans vos habitudes
- **Comparaison** entre consommation récente et historique
- **Alertes** sur les variations inhabituelles
- **Statistiques détaillées** avec pourcentages et moyennes

## 🏗️ Architecture Technique

### 📁 Structure du Projet
```
pellet-budget/
├── src/                          # Code source modulaire
│   ├── models/                   # Modèles de données avec validation
│   ├── services/                 # Logique métier
│   ├── storage/                  # Persistance des données
│   ├── cli/                      # Interface en ligne de commande
│   │   ├── commands.py           # Commandes directes
│   │   └── interactive.py        # Interface interactive
│   └── config/                   # Configuration
├── tests/                        # Tests unitaires complets
├── main.py                       # Point d'entrée principal
├── Makefile                      # Automatisation moderne
├── requirements.txt              # Dépendances Python
├── pyproject.toml               # Configuration du projet
└── README.md                     # Documentation (ce fichier)
```

### 🛠️ Technologies Utilisées
- **Python 3.8+** : Langage principal
- **Pydantic** : Validation des données
- **Python-dotenv** : Configuration environnement
- **pytest** : Tests unitaires
- **Black & isort** : Formatage du code
- **MyPy** : Vérification des types

## 💡 Cas d'Usage Typiques

### 🏠 Pour les Particuliers
1. **Début de saison** : `make init STOCK=1000`
2. **Quotidien** : `make consume` après chaque sac utilisé
3. **Réapprovisionnement** : `make restock SAC=20` lors de la livraison
4. **Planification** : `make estimate` pour anticiper les achats

### 🔧 Pour les Développeurs
```bash
# Configuration complète de l'environnement
make setup

# Tests et qualité
make test              # Lancer les tests
make lint              # Vérifier la qualité
make format            # Formater le code

# Interface interactive pour les tests
make interactive
```

### 📊 Pour les Analyses Avancées
```bash
# Voir les statistiques détaillées
python3 main.py info

# Analyser l'historique complet
python3 main.py history 50

# Estimations avec tendances
make estimate
```

## 📈 Exemples de Sortie

### 📊 État du Stock
```
📊 État du stock:
  Stock total: 1000.0 kg
  Stock restant: 850.0 kg
  Poids par sac: 15 kg
  Nombre de sacs consommés: 10
  Nombre de sacs restants: 56.7
  Poids total consommé: 150.0 kg

📅 Dernières consommations:
  15/11/2025 14:30 - 15 kg
  14/11/2025 09:15 - 15 kg
  13/11/2025 20:45 - 15 kg
```

### 🔮 Estimation de Fin de Stock
```
🔮 Estimation de fin de stock:
----------------------------------------
📅 Date estimée de fin: 25/01/2026
⏳ Jours restants estimés: 45
📊 Fréquence moyenne: 0.8 jours/sac
🎯 Sacs restants: 56.7
📈 Niveau de confiance: 🟢 Élevée

📋 Contexte actuel:
  Stock total: 1000.0 kg
  Stock restant: 850.0 kg
  Consommations enregistrées: 10
```

## 🔧 Configuration

### Variables d'Environnement
Créez un fichier `.env` pour personnaliser :
```bash
# .env
PELLET_SAC_WEIGHT_KG=15.0
PELLET_STOCK_FILE_PATH=stock.json
PELLET_BACKUP_ENABLED=true
PELLET_LOG_LEVEL=INFO
```

### Fichier de Données
Les données sont stockées dans `stock.json` :
```json
{
  "total_stock_kg": 1000.0,
  "remaining_stock_kg": 850.0,
  "consumptions": [
    {"date": "2025-11-15T14:30:00"},
    {"date": "2025-11-14T09:15:00"}
  ]
}
```

## 🧪 Tests et Qualité

### Lancer les Tests
```bash
# Tests complets avec couverture
make test

# Tests rapides
make test-fast

# Tests en continu (développement)
make test-watch
```

### Qualité du Code
```bash
# Vérification complète
make lint

# Formatage automatique
make format

# Vérification du formatage
make format-check
```

## 🐛 Dépannage

### Problèmes Communs

#### **ImportError: No module named 'pydantic'**
```bash
pip3 install pydantic pydantic-settings python-dotenv
```

#### **Permission refusée**
```bash
chmod +x main.py
```

#### **Fichier de données corrompu**
```bash
# Supprimer et réinitialiser
rm stock.json
python3 main.py init 1000
```

#### **Stock insuffisant**
```bash
# Réapprovisionner
make restock SAC=10
```

### 📞 Support et Aide

- **Aide intégrée** : `python3 main.py help` ou `make help`
- **Aide interactive** : Menu `❓ Aide` dans l'interface interactive
- **Logs** : Consultez `pellet_tracker.log` pour les erreurs détaillées
- **Vérification** : `make check` pour diagnostiquer l'installation

## 🔄 Migration depuis l'Ancienne Version

L'ancienne version (`pellet_tracker.py`) reste **totalement compatible** :

```bash
# Ancienne méthode (toujours fonctionnelle)
python3 pellet_tracker.py status

# Nouvelle méthode (recommandée)
make status
# ou
make interactive
```

La migration des données est **automatique** et **transparente**.

## 🤝 Contribuer

### Pour les Développeurs
1. **Fork** le projet
2. **Créer une branche** : `git checkout -b feature/nouvelle-fonctionnalite`
3. **Configurer** : `make setup`
4. **Tester** : `make test`
5. **Proposer** une Pull Request

### Normes de Code
- Utiliser **make format** pour le formatage
- Passer les **tests** avec `make test`
- Suivre les **type hints** et la documentation

## 📜 Licence

Ce projet est sous licence **MIT**. Consultez le fichier `LICENSE` pour plus de détails.

## 🙏 Remerciements

- Merci à tous les contributeurs et utilisateurs
- Système inspiré des besoins rénels de suivi de consommation
- Architecture moderne basée sur les meilleures pratiques Python

---

**🎯 Pellet Budget Tracker v2.0** : *Suivi intelligent de votre consommation de pellets*

**Made with ❤️ pour les utilisateurs de pellets**